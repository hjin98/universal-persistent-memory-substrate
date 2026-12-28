"""Exercise the read-only recovery-image source checks on a real schema-44 cut."""

from contextlib import ExitStack
from dataclasses import replace
from io import BytesIO
from pathlib import Path
from unittest import mock

import psycopg
from cryptography.exceptions import InvalidTag

from upms import archive, backup, crypto, restore, upgrade, upgrade_source
from upms.capture import capture_direct
from upms.committer import Committer
from upms.db import migrate
from upms.errors import UpmsError
from upms.ids import new_id

from . import base, upgrade_child
from .test_backup import LOG_KEY, PG_BIN, Crash
from .test_restore import RestoreCase, perm_args


class _PredecessorCommitter(Committer):
    def require_schema(self, conn):
        # Keep the real committer and SQL owner while seeding the schema-44 fixture.
        migrate.require_current(conn, restore._source_stage_registry())


class _StartingCutFixture(RestoreCase):
    @classmethod
    def prepare_schema(cls):
        migrate.migrate(cls.super_dsn, restore._source_stage_registry())

    @classmethod
    def setUpClass(cls):
        with mock.patch.object(base, "Committer", _PredecessorCommitter):
            super().setUpClass()
        cls.before_archive()
        native = backup.ArchiveCopy.validate        # release 44 logged no witness of the finished file
        with (upgrade_child.predecessor_looks(),
              mock.patch.object(backup.ArchiveCopy, "validate", lambda op, args: native(
                  op, {k: v for k, v in args.items() if k != "publication"}))):
            cls.archive_path = cls.archive_cls()
        cls.selected = archive.validate(cls.archive_path, cls.kit, cls.tmp + "/image-input",
                                        pg_bin=PG_BIN, bind_file=True)
        db = "upgrade_archive_" + new_id()[:10]
        base.cluster().create_database(db)
        cls.anchor_dsn = base.cluster().conninfo(db)
        cls.load_anchor(cls.anchor_dsn)

    @classmethod
    def before_archive(cls):
        pass

    @classmethod
    def load_anchor(cls, dsn):
        """The cut as archived, like the image's own anchor: the owner's check would go on to newer steps."""
        with mock.patch.object(restore, "_migrate_loaded"):
            loaded = archive.test_restore(cls.selected, scratch_conninfo=dsn, pg_bin=PG_BIN)
        if not loaded["ok"]:
            raise AssertionError("ordinary archive failed its own scratch verification")

    def read(self, raw=None, *, archive_name=None, source_dsn=None, archive_target=None, selected=None):
        if archive_target is None:
            archive_target = self.target["target_id"]
        with ExitStack() as stack:
            source, anchor = (stack.enter_context(psycopg.connect(dsn))
                              for dsn in (source_dsn or self.super_dsn, self.anchor_dsn))
            for conn in (source, anchor):
                conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                conn.execute("SET LOCAL TIME ZONE 'UTC'")
            return upgrade_source.verify_starting_cut(
                source, anchor, selected=self.selected if selected is None else selected,
                archive_name=archive_name or Path(self.archive_path).name,
                original_log=self.local_log.raw() if raw is None else raw, log_key=LOG_KEY,
                instance=self.kit.instance, result_reader=self.committer, store=self.store, archive_target=archive_target)

    def refused(self, check, *args, **kwargs):
        with self.assertRaises(UpmsError) as caught:
            self.read(*args, **kwargs)
        self.assertEqual(caught.exception.fields, {"reason": "recovery_profile_unavailable", "check": check})


class StartingCutCase(_StartingCutFixture):
    def test_verified_archive_publication_matches_exact_old_rows(self):
        result = self.read()
        self.assertEqual(result.position, self.selected.manifest["cut"] + 3)
        self.assertEqual(result.log_position, self.selected.manifest["log"]["last"] + 6)
        self.assertEqual(result.archive_id, self.selected.archive_id)
        self.assertEqual([p.unit for p in result.payloads], sorted(self.selected.manifest["payload_units"]))

    def test_p37r3_an_outage_of_the_kms_is_named_beside_the_check(self):
        """D4 §15 (F-B29-09): what passes by itself is told from an archive that does not match."""
        for check, method, error, cause in (
                ("archive_result", "open_result", crypto.KmsUnavailable(), "kms"),
                ("payload_unverified", "unwrap_with_time", crypto.KmsUnavailable(), "kms"),
                ("archive_result", "open_result", crypto.ScopeKeyAbsent(), "key"),              # F-B33-08
                ("payload_unverified", "unwrap_with_time", crypto.ScopeKeyAbsent(), "key"),
                ("payload_unverified", "unwrap_with_time", OSError(5, "input/output error"), "io_error")):
            native = getattr(self.committer, method)

            def away(*args, method=method, native=native, error=error, **options):
                # The results of the publication are opened with the same call as the payloads.
                if method == "unwrap_with_time" and args[2] not in self.selected.manifest["payload_units"]:
                    return native(*args, **options)
                raise error

            with self.subTest(check, cause=cause), mock.patch.object(self.committer, method, away), \
                    self.assertRaises(UpmsError) as caught:
                self.read()
            self.assertEqual(caught.exception.fields,
                             {"reason": "recovery_profile_unavailable", "check": check, "cause": cause})
        self.read()

    def test_p55b_the_check_of_each_text_has_a_time_of_its_own(self):
        """D4 §15 (Amendment 15), U5: a text is refused whose key took the whole time. The checks together may take more."""
        unwrap, now = self.committer.unwrap_with_time, [0.0]
        cache = crypto.KeyCache(clock=lambda: now[0])
        for seconds, refused in ((40, False), (60, True)):
            def slow(*args, seconds=seconds, **options):
                now[0] += seconds * (args[2] in self.selected.manifest["payload_units"])
                return unwrap(*args, **options)

            with (self.subTest(seconds=seconds), mock.patch.object(self.committer, "unwrap_with_time", slow),
                  mock.patch.object(self.committer, "key_cache", cache)):
                if refused:
                    with self.assertRaises(UpmsError) as caught:
                        self.read()
                    self.assertEqual(caught.exception.to_dict(), {"error": "payload_unavailable", "reason": "key_deadline"})
                else:
                    self.assertGreater(len(self.read().payloads), 1)

    def test_p55c_U11_the_check_of_an_upgrade_keeps_a_verdict_and_nothing_opened(self):
        """D4 §15 (Amendment 26, part A). The check takes 40 s for each text, so all of it takes longer than 60 s. What it
        carries on are names, the digest of the sealed bytes and, by its end, that each one opened."""
        opened, units = crypto.open_sealed, set(self.selected.manifest["payload_units"])
        late, refusal = {"error": "payload_unavailable", "reason": "key_deadline"}, "recovery_profile_unavailable"
        for case, expected in (("control", None), ("deleted", None), ("expired", late), ("expired and damaged", late),
                               ("damaged", {"error": "schema_unsupported", "reason": refusal, "check": "payload_unverified"}),
                               ("changed", {"error": "schema_unsupported", "reason": refusal, "check": "payload_unverified"}),
                               ("withdrawn", psycopg.OperationalError)):
            now, alive, seen, done, moved = [0.0], [0], [], [], []

            class Text(bytes):
                def __init__(self, _, alive=alive):
                    alive[0] += 1

                def __del__(self, alive=alive):
                    alive[0] -= 1

            def slow(key, tenant, unit, purpose, sealed, case=case, now=now, seen=seen, done=done, alive=alive, Text=Text,
                     moved=moved):
                if unit not in units:
                    return opened(key, tenant, unit, purpose, sealed)
                seen.append(alive[0])
                now[0] += 60 if case.startswith("expired") and done else 40
                if case.endswith("damaged") and done:
                    raise InvalidTag()
                done.append(unit)
                if len(done) == 1 and case in ("deleted", "changed"):
                    # "changed": the checked bytes are other ones when the same check runs again.
                    path = Path(self.store._committed_path(unit))
                    kept = path.read_bytes()
                    moved.append((path, kept))
                    path.unlink()
                    if case == "changed":
                        path.write_bytes(kept[:-1] + bytes([kept[-1] ^ 1]))
                if case == "withdrawn":
                    self.sql("SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE state = 'idle in transaction'"
                             " AND datname = current_database() AND pid <> pg_backend_pid()")
                return Text(opened(key, tenant, unit, purpose, sealed))

            cache = crypto.KeyCache(clock=lambda now=now: now[0])
            with (self.subTest(case), mock.patch.object(crypto, "open_sealed", slow),
                  mock.patch.object(self.committer, "key_cache", cache)):
                result = None
                for _ in range(1 + (case == "changed")):
                    try:
                        result, found = self.read(), None
                    except UpmsError as error:
                        found = error.to_dict()
                    except psycopg.OperationalError:
                        found = psycopg.OperationalError
                for path, kept in moved:
                    path.unlink(missing_ok=True)
                    path.write_bytes(kept)
                    path.chmod(0o600)
                self.assertEqual(found, expected)
                self.assertEqual((set(seen), alive), ({0}, [0]), "an opened text waited for the next one")
                if expected is None:
                    self.assertGreater(now[0], 60)
                    self.assertEqual({(p.unit, p.digest) for p in result.payloads},
                                     {(unit, self.selected.manifest["parts"][f"payloads/{unit}"]) for unit in units})
                    self.assertEqual(set(vars(result.payloads[0])), {"unit", "digest", "revision_id", "key_id", "key_version"})

    def test_p55c_U8_an_upgrade_that_time_stops_says_so(self):
        """D4 §15: "In `upms upgrade` use `schema_unsupported{reason:key_deadline}` for a pre-commit time refusal"."""
        late = upgrade._as_refusal(crypto.LeaseEnded("key_deadline"))
        self.assertEqual(late.to_dict(), {"error": "schema_unsupported", "reason": "key_deadline"})
        other = upgrade._as_refusal(UpmsError("payload_unavailable", reason="kms"))
        self.assertEqual(other.to_dict(), {"error": "schema_unsupported", "reason": "payload_unavailable", "detail": "kms"})

    def test_authentic_older_prefix_and_wrong_copy_name_refuse(self):
        prefix = Path(self.selected.part("log/log.bin")).read_bytes()
        self.refused("log_rows", prefix)
        self.refused("archive_suffix", archive_name="other.upmsarc")

    def test_selected_log_reread_refuses_before_parsing_changed_bytes(self):
        selected = replace(self.selected, _selection_fd=-1)
        part = "log/log.bin"

        def open_part(name):
            if name == part:
                return BytesIO(b"changed after validation")
            return self.selected.open_part(name)

        with (mock.patch.object(selected, "open_part", side_effect=open_part),
              mock.patch.object(upgrade_source, "_chain", wraps=upgrade_source._chain) as chain):
            with self.assertRaises(UpmsError) as caught:
                self.read(selected=selected)
        self.assertEqual(caught.exception.fields, {"reason": "verification_failed", "part": part, "cause": "digest_mismatch"})
        chain.assert_not_called()

    def test_selected_payload_reread_refuses_before_opening_changed_bytes(self):
        unit = self.selected.manifest["payload_units"][0]
        part = f"payloads/{unit}"
        selected = replace(self.selected, _selection_fd=-1)
        reads = 0

        def open_part(name):
            nonlocal reads
            if name == part:
                reads += 1
                return BytesIO(b"changed after validation")
            return self.selected.open_part(name)

        with (mock.patch.object(selected, "open_part", side_effect=open_part),
              mock.patch.object(archive.crypto, "open_sealed", wraps=archive.crypto.open_sealed) as open_sealed,
              self.assertRaises(UpmsError) as caught):
            archive.check_test_restore(selected, self.anchor_dsn)
        self.assertEqual((caught.exception.code, caught.exception.fields),
                         ("archive_failed", {"reason": "verification_failed", "part": part, "cause": "digest_mismatch"}))
        self.assertEqual(reads, 1)
        self.assertFalse(any(args[2:4] == (unit, "payload") for args, _ in open_sealed.call_args_list))

    def test_configured_target_must_match_authenticated_publication(self):
        self.read(archive_target=self.target["target_id"])
        self.refused("archive_copy", archive_target=new_id())

    def test_matching_head_and_row_count_do_not_hide_changed_old_value(self):
        old = self.sql("SELECT result_id, sealed FROM canonical.result_record WHERE operation <> 'archive_copy'"
                       " AND sealed IS NOT NULL ORDER BY commit_position LIMIT 1")[0]
        self.sql("UPDATE canonical.result_record SET sealed = %s WHERE result_id = %s", (b"changed", old[0]))
        try:
            self.refused("archive_projection")
        finally:
            self.sql("UPDATE canonical.result_record SET sealed = %s WHERE result_id = %s", (old[1], old[0]))
        self.read()

    def test_missing_authenticated_decision_row_and_result_key_refuse(self):
        identity, pos = self.sql("SELECT result_ref, log_position FROM canonical.idempotency"
                                 " WHERE operation = 'archive_copy' ORDER BY log_position LIMIT 1")[0]
        self.sql("UPDATE canonical.idempotency SET log_position = NULL WHERE result_ref = %s", (identity,))
        try:
            self.refused("log_rows")
        finally:
            self.sql("UPDATE canonical.idempotency SET log_position = %s WHERE result_ref = %s", (pos, identity))
        self.sql("UPDATE canonical.key_inventory SET state = 'retired' WHERE subject_ref = %s", (identity,))
        try:
            self.refused("archive_result")
        finally:
            self.sql("UPDATE canonical.key_inventory SET state = 'live' WHERE subject_ref = %s", (identity,))
        self.read()

    def test_cached_archive_result_cannot_validate_a_changed_wrapper(self):
        result_id = self.sql(
            "SELECT result_ref FROM canonical.idempotency WHERE operation = 'archive_copy'"
            " ORDER BY log_position LIMIT 1")[0][0]
        with psycopg.connect(self.super_dsn) as conn:
            self.assertEqual(self.committer.open_result(conn, result_id)["state"], "staged")
        original = self.sql("SELECT wrapped_key FROM canonical.key_inventory WHERE subject_ref = %s", (result_id,))[0][0]
        broken = original[:-1] + bytes([original[-1] ^ 1])
        self.sql("UPDATE canonical.key_inventory SET wrapped_key = %s WHERE subject_ref = %s", (broken, result_id))
        try:
            self.refused("archive_result")
        finally:
            self.sql("UPDATE canonical.key_inventory SET wrapped_key = %s WHERE subject_ref = %s", (original, result_id))

    def test_complete_publication_rows_are_required(self):
        changes = (
            ("archive_copy", "UPDATE canonical.backup_inventory SET key_rewrite_position = 1",
             "UPDATE canonical.backup_inventory SET key_rewrite_position = NULL"),
            ("archive_result", """UPDATE canonical.result_record SET related_revisions = '["fixture"]'
                                  WHERE operation = 'archive_copy'""",
             "UPDATE canonical.result_record SET related_revisions = '[]' WHERE operation = 'archive_copy'"),
            ("archive_result", "UPDATE canonical.key_inventory SET unused_position = 1 WHERE subject_ref IN"
             " (SELECT result_ref FROM canonical.idempotency WHERE operation = 'archive_copy')",
             "UPDATE canonical.key_inventory SET unused_position = NULL WHERE subject_ref IN"
             " (SELECT result_ref FROM canonical.idempotency WHERE operation = 'archive_copy')"),
            ("log_rows", "ALTER TABLE canonical.idempotency ADD COLUMN unexpected boolean DEFAULT true",
             "ALTER TABLE canonical.idempotency DROP COLUMN unexpected"),
        )
        for check, change, undo in changes:
            with self.subTest(change=change):
                self.sql(change)
                try:
                    self.refused(check)
                finally:
                    self.sql(undo)
        self.read()

    def test_policy_filtered_rows_cannot_form_a_source_view(self):
        self.sql("ALTER TABLE canonical.result_record ENABLE ROW LEVEL SECURITY")
        try:
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.result_record", dsn=self.core_dsn), [(0,)])
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                self.read(source_dsn=self.core_dsn)
        finally:
            self.sql("ALTER TABLE canonical.result_record DISABLE ROW LEVEL SECURITY")

    def test_schema_drift_with_nullable_logged_result_cannot_hide_a_row(self):
        result_id, position = self.sql(
            "SELECT result_ref, log_position FROM canonical.idempotency WHERE operation = 'archive_copy'"
            " ORDER BY log_position LIMIT 1"
        )[0]
        self.sql("ALTER TABLE canonical.idempotency ALTER COLUMN result_ref DROP NOT NULL")
        try:
            self.sql("UPDATE canonical.idempotency SET result_ref = NULL WHERE log_position = %s", (position,))
            self.refused("log_rows")
        finally:
            self.sql("UPDATE canonical.idempotency SET result_ref = %s WHERE log_position = %s",
                     (result_id, position))
            self.sql("ALTER TABLE canonical.idempotency ALTER COLUMN result_ref SET NOT NULL")

    def test_missing_or_changed_payload_bytes_refuse(self):
        unit = self.read().payloads[0].unit
        path = Path(self.store._committed_path(unit))
        original = path.read_bytes()
        path.unlink()
        try:
            self.refused("payload_inventory")
            path.write_bytes(b"changed")
            self.refused("payload_unverified")
        finally:
            path.write_bytes(original)
        self.read()

    def test_unowned_object_and_interrupted_publication_refuse(self):
        unit = new_id()
        staged = self.store.stage(new_id(), unit, b"unowned fixture")
        try:
            self.refused("payload_unverified")
            self.store.publish(staged)
            self.refused("payload_inventory")
        finally:
            self.store.purge({unit})
        unowned = Path(self.store.root) / "unexpected"
        unowned.write_bytes(b"unowned fixture")
        try:
            self.refused("payload_unverified")
        finally:
            unowned.unlink()
        self.read()


class UnloggedCutCase(_StartingCutFixture):
    def test_unlogged_direct_capture_cannot_advance_starting_cut(self):
        self.read()
        raw = self.local_log.raw()
        result = capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                scope=self.ids["scope"], text=b"source changed after archive")
        self.assertEqual(result.outcome, "committed")
        self.assertEqual(self.local_log.raw(), raw)
        self.refused("archive_suffix")


class TombstonedPayloadCase(_StartingCutFixture):
    @classmethod
    def before_archive(cls):
        # Retain a committed payload file after adding its historical tombstone.
        # The ordinary archive excludes it, while the upgrade must notice the residue.
        with psycopg.connect(cls.super_dsn) as conn:
            conn.execute(
                "INSERT INTO canonical.tombstone (tenant_id, logical_or_revision_id, commit_position,"
                " committed_at, unit_kind, deleted_at, request_id)"
                " SELECT tenant_id, revision_id, commit_position, committed_at, 'event', committed_at, %s"
                " FROM canonical.event ORDER BY revision_id LIMIT 1", (new_id(),)
            )

    def test_tombstone_with_leftover_committed_payload_refuses(self):
        self.refused("payload_deletion_residue")

    def test_absence_of_payload_does_not_clear_live_tombstoned_key(self):
        ref, = self.sql("SELECT payload_ref FROM canonical.event JOIN canonical.tombstone"
                        " ON logical_or_revision_id = revision_id")[0]
        path = Path(self.store._committed_path(ref.split(":", 1)[0]))
        original = path.read_bytes()
        path.unlink()
        try:
            self.refused("payload_deletion_residue")
        finally:
            path.write_bytes(original)


class VoidPrefixCase(_StartingCutFixture):
    @classmethod
    def before_archive(cls):
        scope = cls.ids["scope"]
        with psycopg.connect(cls.super_dsn) as conn:
            current, = conn.execute(
                "SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                (scope,),
            ).fetchone()
        with mock.patch.object(cls.committer, "commit_bound", side_effect=Crash):
            try:
                cls.ops.run(principal=cls.owner, request_id=new_id(), operation="permission_revision",
                            args=perm_args(scope, current, "rw--"))
            except Crash:
                pending = cls.log.head
            else:
                raise AssertionError("the pending operation was not interrupted")
        # Same conflicting-revision control as the ordinary replay fixture.
        with psycopg.connect(cls.super_dsn) as conn:
            conn.execute(
                "INSERT INTO canonical.permission_revision "
                "(scope_id,revision_no,tenant_id,commit_position,committed_at,entries)"
                " SELECT scope_id,revision_no+1,tenant_id,commit_position,committed_at,entries"
                " FROM canonical.permission_revision WHERE scope_id = %s AND revision_no = %s",
                (scope, current),
            )
        if (pending, "void") not in cls.ops.resolve_unresolved():
            raise AssertionError("the log did not record the actual void")

    def test_archived_void_matches_source_and_anchor_rows(self):
        self.read()
