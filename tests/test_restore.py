"""Restore from an archive, increment 6 (D4 0.48 §14.4 steps 1 to 4, §14.2 (d), §14.6; evidence 1.50
BK-1 (restore), BK-3 (i), (iv), BK-4 (in part), BK-10 (c) and RETRY-1 (c), in the parts this
increment builds)."""
from __future__ import annotations

import contextlib
import hashlib
import os
import shutil
import stat
import threading
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

import psycopg

from upms import archive, authz, backup, credentials, crypto, logged, recovery_log as rl, release, restore, restore_command
from upms import sessions
from upms import deletion, history, lifecycle, objectstore, opening, reads
from upms.capture import capture_direct, ensure_published, parse_payload_ref
from upms.committer import Committer, CommitResult, derive_request_key
from upms.db import migrate
from upms.errors import UpmsError, restore_diagnostic
from upms.ids import new_id
from upms.logged import LoggedOperations
from upms.objectstore import ObjectStore

from .base import cluster, database_outage
from .test_backup import LOG_KEY, MARKER, PG_BIN, BackupCase, Crash
from .test_recovery_log import failing_open

COMPARED = ("event", "span", "record", "control", "permission_revision", "scope_config", "key_inventory",
            "result_record", "idempotency", "backup_config", "principal")


def perm_args(scope: str, expected: int, other: str) -> dict:
    return {"scope_id": scope, "expected_revision": expected,
            "entries": [{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": other}]}


def owner_answer(key: bytes, raw: bytes, answer: str = "yes", owner: str | None = "fixture-owner"):
    """What the restore holds once it has verified the owner and heard the answer for the log ``raw``."""
    chain = rl.authenticated_prefix(key, rl.read_frames(raw)[0])
    return restore._Answer(owner, restore.log_head(chain), answer)


def live_owner(conninfo: str, kms, credential: bytes, tenant: str) -> restore.LiveOwner:
    """The owner of the instance at ``conninfo``, who gives ``credential``."""
    server_key = credentials.server_key(kms)

    @contextlib.contextmanager
    def instance():
        with psycopg.connect(conninfo, autocommit=True) as conn:
            yield conn, server_key

    return restore.LiveOwner(credential, tenant, instance)


class RestoreCase(BackupCase):
    """A source instance whose request key is derived from its log key, as a restored instance's is."""

    fixed_request_key = derive_request_key(LOG_KEY)

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.target = {"target_id": new_id(), "class": "local", "policy": "dated", "keep_latest": 9,
                      "locator": {"path": os.path.join(cls.tmp, "target")}}
        os.mkdir(cls.target["locator"]["path"], 0o700)
        cls.kit = cls.enable_cls([cls.target])

    @classmethod
    def archive_cls(cls) -> str:
        out = cls.writer(cls).run()
        assert [o.state for o in out] == ["current"], out
        return os.path.join(cls.target["locator"]["path"], out[0].name)

    def validated(self, path: str) -> archive.Validated:
        return archive.validate(path, self.kit, os.path.join(self.dir("work"), "v"), pg_bin=PG_BIN)

    def older_archive(self, version: int, *statements: str, params=None,
                      without=None) -> tuple[archive.Validated, str]:
        """The source's rows in an archive of an earlier schema, and the database it was made from.

        The dumps come from a database that holds only the steps up to ``version``, except
        ``without``, and has the source's rows in the columns of that schema; ``statements`` then
        write what that schema's builds left. The other parts are the source's own archive."""
        dsn, _, _ = self.fresh()
        steps = tuple(step for step in migrate.MIGRATIONS if step.version <= version and step.version != without)
        migrate.migrate(dsn, steps)
        with psycopg.connect(self.super_dsn) as source, psycopg.connect(dsn) as older:
            older.execute("SET session_replication_role = replica")
            columns = ("SELECT table_schema, table_name, column_name FROM information_schema.columns"
                       " JOIN information_schema.tables USING (table_schema, table_name) WHERE table_type = 'BASE TABLE'"
                       " AND (table_schema = 'canonical' OR (table_schema, table_name) = ('upms_meta', 'tenant'))")
            shared = {}
            for schema, table, column in sorted({*source.execute(columns)} & {*older.execute(columns)}):
                shared.setdefault(f'{schema}."{table}"', []).append(f'"{column}"')
            for table, names in shared.items():
                fields = ", ".join(names)
                with source.cursor().copy(f"COPY (SELECT {fields} FROM {table}) TO STDOUT") as rows, \
                        older.cursor().copy(f"COPY {table} ({fields}) FROM STDIN") as into:
                    for data in rows:
                        into.write(data)
            for statement in statements:
                older.execute(statement, params)
        current = self.validated(self.archive_cls())
        root = os.path.join(self.dir("older"), "parts")
        shutil.copytree(current.root, root)
        with psycopg.connect(dsn) as conn:
            snapshot = conn.execute("SELECT pg_export_snapshot()").fetchone()[0]
            archive._dump_canonical_snapshot(PG_BIN, dsn, snapshot, os.path.join(root, "db", "canonical.dump"), 60)
            archive._pg_dump(PG_BIN, dsn, snapshot, os.path.join(root, "db", "tenant.dump"),
                             ["-t", "upms_meta.tenant"], 60)
            tables = {t for t, in conn.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'canonical'")}
            counts = {t: conn.execute(f'SELECT count(*) FROM canonical."{t}"').fetchone()[0]
                      for t in current.manifest["row_counts"] if t in tables}
        parts = {name: hashlib.sha256(Path(root, name).read_bytes()).hexdigest() for name in current.manifest["parts"]}
        return replace(current, root=root, manifest={**current.manifest, "row_counts": counts, "parts": parts, "schema": [
            [step.version, step.digest()] for step in steps]}), dsn

    def fresh(self) -> tuple[str, str, str]:
        name = "restored_" + new_id()[:10]
        cluster().create_database(name)
        return cluster().conninfo(name), cluster().conninfo(name, "upms_core"), \
            os.path.join(self.tmp, "instance-" + new_id()[:6])

    def live_owner(self, credential: bytes | None = None) -> restore.LiveOwner:
        return live_owner(self.super_dsn, self.kms, credential or credentials.read_credential(
            self.credential_places.path("owner")), self.tenant)

    def places(self) -> credentials.CredentialPlaces:
        """The credential places of a new machine (§14.7): where ``upms init`` would put them."""
        d = os.path.join(self.tmp, "machine-" + new_id()[:8])
        return credentials.CredentialPlaces(os.path.join(d, "owner"), os.path.join(d, "services"))

    def entry_at(self, core: str, data: str, places, place: str = "owner") -> dict:
        """Re-authenticated direct entry on a restored instance (reading R-25, §14.7): its start-up
        gate and the credential ``upms`` reads from ``place``."""
        auth = credentials.Authenticator(core, crypto.LocalKeyStore(restore.Places(data).keys))
        auth.start(places)
        return {"auth": auth, "owner_credential": credentials.read_credential(places.path(place))}

    def entry(self, out, place: str = "owner") -> dict:
        return self.entry_at(out["core"], out["data"], out["places"], place)

    def restore(self, path: str, *, surviving: bytes | None = None, in_place: bool = False,
                acknowledge: bool = True, hook=lambda p: None, places=None, trace=None):
        admin, core, data = self.fresh()
        log_path = None
        if surviving is not None:
            log_path = os.path.join(self.dir("surviving"), "local.log")
            with open(log_path, "wb") as f:
                f.write(surviving)
        places = places or self.places()
        with mock.patch("builtins.input", return_value="yes"):
            out = restore.begin(self.validated(path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                                pg_bin=PG_BIN, confirm=lambda info: True, credentials=places, surviving=log_path,
                                owner=self.live_owner() if in_place else None, hook=hook, trace=trace)
        if out["state"] == "restore_unproven" and acknowledge:
            first = out
            out = restore.acknowledge_unproven(out["restore_id"], core_conninfo=core, data_dir=data,
                                               confirm_warning=lambda w: True, hook=hook,
                                               **self.entry_at(core, data, places))
            out["first"] = first
        out.update(admin=admin, core=core, data=data, places=places)
        return out

    def opened(self, out):
        """The restored instance as ``upmsd`` would open it: committer, log and operations."""
        c, kms, log, ops = restore.instance(out["core"], out["data"], self.tenant)
        self.addCleanup(c.close)
        return c, kms, log, ops

    def q(self, dsn: str, query: str, params=()):
        with psycopg.connect(dsn, autocommit=True) as c:
            return c.execute(query, params).fetchall()

    def digest(self, dsn: str, table: str, cut: int, exclude: tuple = ()) -> tuple:
        cols = [r[0] for r in self.q(self.super_dsn,
                "SELECT column_name FROM information_schema.columns WHERE table_schema = 'canonical'"
                " AND table_name = %s ORDER BY ordinal_position", (table,)) if r[0] not in exclude]
        sel = ", ".join(f'"{c}"' for c in cols)
        where = "WHERE commit_position <= %s" if "commit_position" in cols else ""
        params = (cut,) if where else ()
        return tuple(self.q(dsn, f"SELECT count(*), md5(coalesce(string_agg(h, '' ORDER BY h), ''))"
                                 f" FROM (SELECT md5(row({sel})::text) h FROM canonical.\"{table}\" {where}) s",
                            params)[0])


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class SourceVersionStage(RestoreCase):
    """A real archive and authenticated suffix, both produced on schema 44."""

    source_registry = tuple(step for step in migrate.MIGRATIONS if step.version <= 44)

    @classmethod
    def prepare_schema(cls):
        migrate.migrate(cls.super_dsn, cls.source_registry)

    @classmethod
    def setUpClass(cls):
        from .upgrade_child import predecessor_looks

        # This fixture uses the current fixture drivers on schema 44. Override
        # their default registry guard only while creating the source evidence.
        require_current = migrate.require_current
        with (predecessor_looks(),
              mock.patch.object(migrate, "require_current", lambda conn: require_current(conn, cls.source_registry))):
            super().setUpClass()
            cls.scope = cls.ids["scope"]
            opened = cls.ops.run(principal=cls.owner, request_id=new_id(), operation="permission_revision",
                                 args=perm_args(cls.scope, 2, "r---"))
            assert opened.outcome == "committed", opened.result
            cls.path = cls.archive_cls()
            with psycopg.connect(cls.core_dsn) as conn:
                cls.tagged, = conn.execute("SELECT revision_id FROM canonical.span WHERE span_no=0"
                                           " ORDER BY revision_id LIMIT 1").fetchone()
            correction = LoggedOperations(cls.committer, cls.log,
                                          restore.handlers(cls.tenant, committer=cls.committer, store=cls.store))
            with mock.patch.object(opening, "state", return_value=None):
                tagged = correction.run(principal=cls.owner, request_id=new_id(), operation="correction",
                                        args={"target_revision": cls.tagged,
                                              "language_tag": {"span": 0, "tag": "fr"}})
            assert tagged.outcome == "committed", tagged.result
            restricted = cls.ops.run(principal=cls.owner, request_id=new_id(), operation="permission_revision",
                                     args=perm_args(cls.scope, 3, "----"))
            assert restricted.outcome == "committed", restricted.result
        cls.surviving = cls.local_log.raw()
        cls.head = cls.log.head
        cls.head_digest = hashlib.sha256(cls.local_log.frames()[-1]).hexdigest()

    def stage(self, target, *, validated=None, surviving=None, head=None, digest=None, hook=lambda _: None):
        admin, core, data = target
        with mock.patch.object(restore, "restore_remote", side_effect=AssertionError("remote discovery")), \
                mock.patch.object(restore, "_bind_restore_copy", side_effect=AssertionError("remote binding")):
            return restore._stage_archive_at_source(
                validated or self.validated(self.path), admin_conninfo=admin, core_conninfo=core,
                data_dir=data, pg_bin=PG_BIN, surviving=self.surviving if surviving is None else surviving,
                expected_head=self.head if head is None else head,
                expected_head_digest=self.head_digest if digest is None else digest, hook=hook)

    def permission(self, dsn):
        return self.q(dsn, "SELECT revision_no, entries FROM canonical.permission_revision WHERE scope_id = %s"
                           " ORDER BY revision_no DESC LIMIT 1", (self.scope,))

    def test_finalizes_proven_replay_at_source_before_corrected_migration(self):
        target = self.fresh()
        admin, core, data = target
        observed = {}

        def observe(point):
            if point in {"restore.before_log_apply", "restore.after_replay", "restore.after_purge"}:
                with psycopg.connect(admin) as c:
                    version = migrate.current_version(c)
                observed[point] = version, self.permission(core)[0][0]

        out = self.stage(target, hook=observe)
        self.assertEqual(out["state"], "open")
        self.assertEqual(out["proof"], "proven")
        with open(os.path.join(data, restore.SOURCE_STAGE_MARKER), encoding="ascii") as marker:
            self.assertEqual(marker.read(), out["restore_id"])
        self.assertEqual(observed, {"restore.before_log_apply": (44, 3), "restore.after_replay": (44, 4),
                                    "restore.after_purge": (44, 4)})
        self.assertEqual(self.permission(core), self.permission(self.core_dsn))
        self.assertEqual(self.q(core, "SELECT language, language_corrected FROM canonical.span"
                                     " WHERE revision_id=%s AND span_no=0", (self.tagged,)), [("fr", True)])
        custody = ("SELECT backup_id, archive_id, state, covered_positions, claimed_names,"
                   " closure, may_exist, off_machine FROM canonical.backup_inventory ORDER BY backup_id")
        expected_custody = self.q(self.core_dsn, custody)
        self.assertTrue(any(row[2] == "current" for row in expected_custody))
        self.assertEqual(self.q(core, custody), expected_custody)
        self.assertEqual(self.q(core, "SELECT state, proof, log_head FROM upms_meta.restore_state"),
                         [("open", "proven", self.head)])
        self.assertEqual(self.q(core, "SELECT proof FROM canonical.restore_record WHERE restore_id = %s",
                                (out["restore_id"],)), [("proven",)])
        self.assertEqual(self.q(core, "SELECT state FROM canonical.unresolved_copy WHERE restore_id = %s",
                                (out["restore_id"],)), [("open",)])
        local = rl.FileLogCopy.open_local(restore.Places(data).log)
        frames = local.frames()
        self.assertGreater(len(frames), self.head)
        self.assertEqual(b"".join(frames[:self.head]), self.surviving)
        self.assertEqual(self.local_log.raw(), self.surviving)
        staged = credentials.CredentialPlaces(os.path.join(data, "restore-owner"), os.path.join(data, "credentials"))
        for name in staged.places():
            self.assertFalse(os.path.lexists(staged.path(name)))
            self.assertTrue(os.path.isfile(credentials.pending_name(staged.path(name), out["restore_id"])))
        with self.assertRaises(UpmsError) as refused:
            migrate.serve(core)
        self.assertEqual(refused.exception.fields["reason"], "migration_pending")
        self.assertEqual(migrate.migrate(admin).applied, [step.version for step in migrate.MIGRATIONS
                                                           if step.version > self.source_registry[-1].version])
        with migrate.serve(core):
            pass
        with self.assertRaises(UpmsError) as private:
            restore.require_no_source_stage(data)
        self.assertEqual(private.exception.fields["reason"], "maintenance")
        self.assertEqual(self.permission(core), self.permission(self.core_dsn))

    def test_refuses_unbound_head_and_nonexact_registry_before_schema_install(self):
        for bad in ("head_digest", "head_position", "registry"):
            with self.subTest(bad=bad):
                target = self.fresh()
                v = self.validated(self.path)
                if bad == "registry":
                    v.manifest["schema"].pop(1)
                with self.assertRaises(UpmsError) as refused:
                    self.stage(target, validated=v, digest="0" * 64 if bad == "head_digest" else None,
                               head=self.head - 1 if bad == "head_position" else None)
                self.assertEqual(refused.exception.fields["reason"],
                                 "recovery_profile_unavailable" if bad == "registry" else "source_head_mismatch")
                self.assertEqual(self.q(target[0], "SELECT to_regnamespace('upms_migration') IS NULL"),
                                 [(True,)])

    def test_refuses_authenticated_suffix_that_could_require_offsite(self):
        for mode in ({"replica_enabled": True}, {"replica_enabled": None}, {}):
            with self.subTest(mode=mode):
                target = self.fresh()
                local, log = self.copied_log()
                body = next(e.body for e in log.entries() if e.body["kind"] == "backup_config")
                state = {k: v for k, v in body["replayable_state"].items() if k != "replica_enabled"}
                entry = log.append({**body, "replayable_state": {**state, **mode}})
                with self.assertRaises(UpmsError) as refused:
                    self.stage(target, surviving=local.raw(), head=entry.position,
                               digest=hashlib.sha256(entry.framed).hexdigest())
                self.assertEqual(refused.exception.fields["reason"], "stage_requires_offsite")
                self.assertEqual(self.q(target[1], "SELECT state FROM upms_meta.restore_state"), [("replaying",)])
                self.assertEqual(self.permission(target[1])[0][0], 3)
                self.assertEqual(self.local_log.raw(), self.surviving)

    def copied_log(self):
        path = os.path.join(self.dir("suffix"), "log.bin")
        local = rl.FileLogCopy(path)
        local.replace_from(1, self.local_log.frames())
        return local, rl.RecoveryLog(LOG_KEY, local, None)

    def test_unresolved_suffix_refuses_before_the_restore_record(self):
        target = self.fresh()
        local, log = self.copied_log()
        body = next(e.body for e in reversed(log.entries()) if e.body["kind"] == "permission_revision")
        args = perm_args(self.scope, 4, "r---")
        entry = log.append({**body, "request_binding": self.committer.binding(
            self.owner, new_id(), "permission_revision", args)})
        with self.assertRaises(UpmsError) as refused:
            self.stage(target, surviving=local.raw(), head=entry.position,
                       digest=hashlib.sha256(entry.framed).hexdigest())
        self.assertEqual(refused.exception.fields["reason"], "source_state_unproved")
        self.assertEqual(self.q(target[1], "SELECT state FROM upms_meta.restore_state"), [("replaying",)])
        self.assertEqual(self.q(target[1], "SELECT count(*) FROM canonical.restore_record"), [(0,)])
        self.assertEqual(self.local_log.raw(), self.surviving)

    def test_conflicting_archived_outcome_refuses_before_the_restore_record(self):
        target = self.fresh()
        logged = next(e for e in self.log.entries() if e.body["kind"] == "permission_revision")

        def conflicting_row(point):
            if point == "restore.after_load":
                with psycopg.connect(target[0]) as conn:
                    updated = conn.execute("UPDATE canonical.idempotency SET outcome = 'void'"
                                           " WHERE tenant_id = %s AND log_position = %s",
                                           (self.tenant, logged.position)).rowcount
                self.assertEqual(updated, 1)

        with self.assertRaises(UpmsError) as refused:
            self.stage(target, hook=conflicting_row)
        self.assertEqual(refused.exception.fields["reason"], "source_state_unproved")
        self.assertEqual(self.q(target[1], "SELECT count(*) FROM canonical.restore_record"), [(0,)])

    def test_committed_entry_with_missing_reference_refuses_before_the_restore_record(self):
        target = self.fresh()
        local, log = self.copied_log()
        prior = next(e for e in reversed(log.entries()) if e.body["kind"] == "permission_revision")
        decision = log.resolved()[prior.position]
        args = perm_args(self.scope, 4, "----")
        binding = self.committer.binding(self.owner, new_id(), "permission_revision", args)
        entry = log.append({**prior.body, "request_binding": binding, "needed_refs": [new_id()]})
        end = log.append({**decision.body, "decides": entry.position, "result_ref": new_id()})
        with self.assertRaises(UpmsError) as refused:
            self.stage(target, surviving=local.raw(), head=end.position, digest=hashlib.sha256(end.framed).hexdigest())
        self.assertEqual(refused.exception.fields["reason"], "source_state_unproved")
        self.assertEqual(self.q(target[1], "SELECT count(*) FROM canonical.restore_record"), [(0,)])

    def test_archived_replica_configuration_refuses_before_replay(self):
        target = self.fresh()

        def enabled_replica(point):
            if point == "restore.after_load":
                with psycopg.connect(target[0]) as conn:
                    updated = conn.execute("UPDATE canonical.backup_config SET replica_enabled = true"
                                           " WHERE tenant_id = %s", (self.tenant,)).rowcount
                self.assertEqual(updated, 1)

        with self.assertRaises(UpmsError) as refused:
            self.stage(target, hook=enabled_replica)
        self.assertEqual(refused.exception.fields["reason"], "stage_requires_offsite")
        self.assertEqual(self.permission(target[1])[0][0], 3)

    def test_p54l_a_proved_need_of_the_off_site_copy_reads_no_log(self):
        """F-B48-04: the archived configuration proves it alone. Without that proof the log is needed and is named."""
        for archived, expected in ((True, {"error": "restore_incomplete", "step": "replay", "reason": "stage_requires_offsite"}),
                                   (False, {"error": "recovery_log_unavailable"})):
            target, instance = self.fresh(), restore.instance

            def loaded(point):
                if point == "restore.after_load" and archived:
                    with psycopg.connect(target[0]) as conn:
                        conn.execute("UPDATE canonical.backup_config SET replica_enabled = true WHERE tenant_id = %s",
                                     (self.tenant,))

            def then_unreadable(*args, **kw):
                opened = instance(*args, **kw)
                disk.enter_context(failing_open())
                return opened

            with self.subTest(archived=archived), contextlib.ExitStack() as disk, \
                    mock.patch.object(restore, "instance", then_unreadable), self.assertRaises(UpmsError) as refused:
                self.stage(target, hook=loaded)
            self.assertEqual(refused.exception.to_dict(), expected)

    def test_p54l_a_log_that_cannot_be_installed_is_named(self):
        """F-B48-04: the load is over, and the log of the new instance cannot be written."""
        target = self.fresh()
        with failing_open(), self.assertRaises(rl.CopyUnavailable) as refused:
            self.stage(target)
        self.assertEqual(rl.refusal(refused.exception).to_dict(),
                         {"error": "recovery_log_unavailable", "copy": "local", "reason": "io_error"})
        self.assertEqual(self.q(target[1], "SELECT state FROM upms_meta.restore_state"), [("loading",)])

    def test_interruption_after_private_restore_record_leaves_source_and_credentials_intact(self):
        target = self.fresh()
        _admin, core, data = target
        old_token = credentials.read_credential(self.credential_places.path("owner"))
        old_permission = self.permission(self.core_dsn)

        def interrupt(point):
            if point == "restore.after_record":
                raise Crash(point)

        with self.assertRaisesRegex(Crash, "restore.after_record"):
            self.stage(target, hook=interrupt)
        [(rid, state)] = self.q(core, "SELECT restore_id, state FROM upms_meta.restore_state")
        self.assertEqual(state, "replaying")
        self.assertEqual(self.q(core, "SELECT proof FROM canonical.restore_record WHERE restore_id = %s", (rid,)),
                         [("proven",)])
        staged = credentials.CredentialPlaces(os.path.join(data, "restore-owner"), os.path.join(data, "credentials"))
        self.assertFalse(os.path.lexists(staged.path("owner")))
        self.assertTrue(os.path.isfile(credentials.pending_name(staged.path("owner"), rid)))
        self.assertEqual(self.local_log.raw(), self.surviving)
        self.assertEqual(credentials.read_credential(self.credential_places.path("owner")), old_token)
        self.assertEqual(self.permission(self.core_dsn), old_permission)


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class OlderSchemas(RestoreCase):
    """An archive of an earlier schema holds, once loaded, the rows that the later steps make of it."""

    # What each earlier schema's builds could leave: the first schema that can hold it, and the row.
    LEFT = (
        (2, "INSERT INTO canonical.backup_inventory (backup_id, tenant_id, commit_position, committed_at, kind,"
            " covered_positions, location, target, state) VALUES (%(base)s, %(tenant)s, 1, now(), 'base', '[5,6)',"
            " 'x/base.age', 'secondary', 'current')"),
        (3, "INSERT INTO canonical.restore_record (restore_id, tenant_id, commit_position, committed_at, fault_class,"
            " log_position_applied, proof) VALUES (%(restore)s, %(tenant)s, 0, now(), 'corruption', 0, 'proven')"),
        (3, "UPDATE canonical.scope SET containment = %(restore)s"),
        (3, "UPDATE canonical.span SET language = 'und', language_confidence = NULL"),
        (16, "UPDATE canonical.key_inventory SET state = 'destroyed', wrapped_key = '', destroyed_position = 4"
             " WHERE key_kind = 'unit_data' AND subject_ref = %(unit)s"),
        (16, "INSERT INTO canonical.deletion (deletion_id, tenant_id, commit_position, committed_at, request_ref,"
             " target_set_digest, target_revisions, bulk, state, barrier_position, barrier_at, purged_position, units)"
             " VALUES (%(deletion)s, %(tenant)s, 3, now(), 'x', '', '[]', false, 'purged_live', 3, now(), 4,"
             " jsonb_build_array(jsonb_build_object('ref', %(unit)s::text, 'created', 1)))"),
        (26, "INSERT INTO canonical.segment (segment_id, tenant_id, commit_position, committed_at, tier,"
             " embedding_version, covered_watermark, state, scan) VALUES (%(segment)s, %(tenant)s, 1, now(), 'A',"
             " 'e5-2-x', 1, 'published', '{}')"),
        (30, "UPDATE canonical.backup_inventory SET key_rewrite_position = 5 WHERE backup_id = %(base)s"),
    )
    # What a later step makes of it: the step, a question about the rows, and its answer after the step.
    MADE = (
        (5, "SELECT version, state FROM canonical.scope_key_version", (1, "live")),
        (18, "SELECT lower(covered_positions), upper(covered_positions) FROM canonical.backup_inventory"
             " WHERE backup_id = %(base)s", (0, 6)),
        (30, "SELECT wrapped_removed_position FROM canonical.key_inventory WHERE subject_ref = %(unit)s"
             " AND state = 'destroyed'", (4,)),
        (31, "SELECT u.revision_id = %(unit)s, u.pending, d.custody_summary ->> 'legacy_exit' FROM canonical.deletion d"
             " JOIN canonical.deletion_unit u USING (tenant_id, deletion_id)", (True, False, "4")),
        (36, "SELECT scan FROM canonical.segment WHERE segment_id = %(segment)s", (None,)),
        (36, "SELECT DISTINCT language_deferred = %(restore)s FROM canonical.span", (True,)),
        (40, "SELECT key_rewrite_position FROM canonical.backup_inventory WHERE backup_id = %(base)s", (None,)),
    )

    def older(self, version, *statements, without=None):
        (unit,), = self.q(self.super_dsn, "SELECT revision_id FROM canonical.event ORDER BY commit_position LIMIT 1")
        params = {name: new_id() for name in ("base", "restore", "deletion", "segment")}
        params.update(tenant=self.tenant, unit=unit)
        v, dsn = self.older_archive(version, *statements, params=params, without=without)
        return v, dsn, params

    def load(self, v, target=None, **kw):
        with mock.patch.object(self, "validated", return_value=v), \
                mock.patch.object(self, "fresh", return_value=target or self.fresh()):
            return self.restore(None, acknowledge=False, **kw)

    def rows(self, dsn):
        """Every loaded table's rows; a restore replaces the credentials (§14.7)."""
        tables = [t for t, in self.q(dsn, "SELECT 'canonical.' || quote_ident(tablename) FROM pg_tables"
                                          " WHERE schemaname = 'canonical' ORDER BY 1")] + ["upms_meta.tenant"]
        return {t: sorted(r for r, in self.q(dsn, f"SELECT (to_jsonb(t) - 'credential_hmac')::text FROM {t} t"))
                for t in tables}

    def test_an_older_archive_gets_every_change_of_rows_that_a_later_step_makes(self):
        steps = [step.version for step in migrate.MIGRATIONS]
        # The last schema before each step that changes rows, and the lowest that has archives.
        before = [steps[steps.index(step) - 1] for step in sorted({step for step, *_ in self.MADE})]
        for version in (2, *before):
            with self.subTest(schema=version):
                v, dsn, params = self.older(version, *(row for since, row in self.LEFT if since <= version))
                loaded = self.load(v)
                self.assertEqual(loaded["state"], "restore_unproven")
                with psycopg.connect(loaded["admin"]) as conn:
                    migrate.require_current(conn)
                holds = {"base": 2, "restore": 3, "unit": 16, "segment": 26}
                for step, question, answer in self.MADE:
                    since = max((since for name, since in holds.items() if f"%({name})s" in question), default=0)
                    if since <= version < step:
                        self.assertEqual(self.q(loaded["admin"], question, params), [answer], question)
                migrate.migrate(dsn)            # the same rows, step by step on the instance itself
                self.assertEqual(self.rows(loaded["admin"]), self.rows(dsn))

    def test_the_table_of_admitted_registries_decides_which_archive_is_restored(self):
        """D4 0.86 5.4: a branch without step 41 or 43 is admitted, a hole below step 40 is not."""
        for version, without in ((43, 41), (44, 43)):
            with self.subTest(schema=version, without=without):
                v, _, _ = self.older(version, without=without)
                self.assertEqual(self.load(v)["state"], "restore_unproven")
        v, _, _ = self.older(40, without=36)
        with self.assertRaises(UpmsError) as refused:
            self.load(v)
        self.assertEqual((refused.exception.code, refused.exception.fields["schema_version"]), ("schema_unsupported", 40))

    def test_a_step_added_later_changes_the_archive_rows_without_a_word_in_the_restore(self):
        class Added(migrate.Migration):
            def definition(self):
                return b"UPDATE canonical.scope SET config_revision = 99"

        steps = (*migrate.MIGRATIONS, Added(migrate.CODE_VERSION + 1, "added", "ddl"))
        run = migrate.migrate
        with mock.patch.object(migrate, "migrate", side_effect=lambda dsn, registry=steps: run(dsn, registry)):
            loaded = self.load(self.validated(self.archive_cls()))
        self.assertEqual(self.q(loaded["admin"], "SELECT config_revision FROM canonical.scope"), [(99,)])

    def test_a_row_that_a_later_step_refuses_stops_the_restore_closed(self):
        rendering = (
            "UPDATE canonical.record SET kind = 'rendering', source_classes = '{M}' WHERE revision_id <> %(unit)s",
            "INSERT INTO canonical.rendering (revision_id, tenant_id, commit_position, committed_at, of_revision,"
            " of_span, sealed) SELECT revision_id, tenant_id, commit_position, committed_at, %(unit)s, 0, ''"
            " FROM canonical.record WHERE kind = 'rendering'")
        for version, statements, fields in (
                (9, rendering, {"schema_version": 9, "migration_version": 10}),
                (41, ("UPDATE canonical.event SET observed_at = NULL",),
                 {"reason": "observed_precision", "migration_version": 43,
                  "constraint": "event_observed_time_precision"})):
            with self.subTest(schema=version):
                v, _dsn, _ = self.older(version, *statements)
                target = self.fresh()
                with self.assertRaises(UpmsError) as refused:
                    self.load(v, target)
                self.assertEqual((refused.exception.code, refused.exception.fields), ("schema_unsupported", fields))
                self.assertEqual(self.q(target[0], "SELECT state FROM upms_meta.restore_state"), [("loading",)])
                with self.assertRaises(UpmsError):
                    migrate.serve(target[0])
                # The check of the same archive in a scratch database finds the same row at the same step.
                with self.assertRaises(UpmsError) as refused:
                    archive.test_restore(v, scratch_conninfo=self.fresh()[0], pg_bin=PG_BIN)
                self.assertEqual((refused.exception.code, refused.exception.fields), ("schema_unsupported", fields))

    def test_the_scratch_check_runs_the_steps_that_the_restore_runs(self):
        """A step that the archive does not record runs on its rows, in the check as in the restore. D4 §5.4
        (Amendment 8) admits every step up to 40 with or without any of 41, 43 and 44: here 43 alone."""
        v, _dsn, _ = self.older(43, without=41)
        scratch, seen = self.fresh()[0], []
        real = migrate.migrate

        def steps(dsn, registry=migrate.MIGRATIONS, **kw):
            seen.append([step.version for step in registry])
            return real(dsn, registry, **kw)

        with mock.patch.object(migrate, "migrate", steps):
            self.assertTrue(archive.test_restore(v, scratch_conninfo=scratch, pg_bin=PG_BIN)["ok"])
            checked, seen[:] = list(seen), []
            self.load(v)
        self.assertEqual(checked, seen)
        self.assertEqual([step for step in checked[0] if step > 40], [43])
        with psycopg.connect(scratch) as conn:
            migrate.require_current(conn)

    def test_an_archive_that_lacks_an_earlier_step_is_refused_on_both_ways_before_a_load(self):
        """D4 §5.4 (Amendment 8), last row: "Any other set" is refused, by the restore and by its check."""
        v, _dsn, _ = self.older(40, without=36)
        target, scratch = self.fresh(), self.fresh()[0]
        for way, run, dsn in (("restore", lambda: self.load(v, target), target[0]),
                              ("check", lambda: archive.test_restore(v, scratch_conninfo=scratch, pg_bin=PG_BIN),
                               scratch)):
            with self.subTest(way=way):
                with self.assertRaises(UpmsError) as refused:
                    run()
                self.assertEqual((refused.exception.code, refused.exception.fields),
                                 ("schema_unsupported", {"schema_version": 40}))
                self.assertEqual(self.q(dsn, "SELECT to_regnamespace('canonical') IS NULL"), [(True,)])

    def test_a_later_step_is_not_tried_again_after_its_time(self):
        """The wait ends at its limit: the last pause is no longer than what is left, and no try follows it."""
        refusal = UpmsError("schema_unsupported", schema_version=40, reason="migration_snapshot_active")
        clock, slept = [1000.0], []

        def sleep(seconds):
            slept.append(seconds)
            clock[0] += seconds

        def refuse(*_):
            clock[0] += 0.13
            raise refusal

        with mock.patch.object(restore, "SNAPSHOT_WAIT_S", 1.0), \
                mock.patch.object(restore.migrate, "migrate", side_effect=refuse) as tried, \
                mock.patch.object(restore, "time", mock.Mock(monotonic=lambda: clock[0], sleep=sleep)), \
                self.assertRaises(UpmsError) as ended:
            restore._migrate_loaded("", 39)
        self.assertIs(ended.exception, refusal)
        # Tries at 0, 0.33 and 0.66 s; the fourth, at 0.99 s, is refused after the limit.
        self.assertEqual((tried.call_count, [round(s, 6) for s in slept]), (4, [0.2, 0.2, 0.2]))
        for left, pause in ((0.01, 0.01), (0.5, 0.2)):
            with self.subTest(left=left):
                clock[0], slept[:] = 1000.0, []
                with mock.patch.object(restore, "SNAPSHOT_WAIT_S", 0.13 + left), \
                        mock.patch.object(restore.migrate, "migrate", side_effect=refuse) as tried, \
                        mock.patch.object(restore, "time", mock.Mock(monotonic=lambda: clock[0], sleep=sleep)), \
                        self.assertRaises(UpmsError):
                    restore._migrate_loaded("", 39)
                self.assertAlmostEqual(slept[0], pause)
                self.assertEqual(tried.call_count, 1 if left < 0.2 else 2)

    def test_a_later_step_waits_for_a_snapshot_to_pass_and_not_for_ever(self):
        v, _dsn, _ = self.older(39)
        for wait, ended in ((60, ("restore_unproven", True)), (0, ("migration_snapshot_active", False))):
            with self.subTest(wait=wait):
                target = self.fresh()
                with psycopg.connect(target[0]) as other, mock.patch.object(restore, "SNAPSHOT_WAIT_S", wait), \
                        mock.patch.object(restore.time, "sleep", side_effect=lambda _: other.close()) as slept:
                    other.execute("SELECT pg_current_xact_id()")
                    try:
                        outcome = self.load(v, target)["state"]
                    except UpmsError as error:
                        outcome = error.fields["reason"]
                    self.assertEqual((outcome, slept.called), ended)


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class ArchiveOnly(RestoreCase):
    """BK-1's restore and BK-3's unproven branch: the machine and the local log are lost."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.path = cls.archive_cls()
        cls.cut = archive.validate(cls.path, cls.kit, os.path.join(cls.tmp, "cutv"), pg_bin=PG_BIN).manifest["cut"]

    def test_p101_failed_payload_sync_leaves_only_a_closed_load(self):
        """D4 §14.4 steps 1–5. Failed payload durability earns neither a finished load nor a restore record."""
        admin, core, data = self.fresh()
        selection = self.validated(self.path)
        shard_parent = Path(restore.Places(data).objects, "objects")
        sync = os.fsync
        stops = []
        hooks = []

        def syncing(fd):
            if stat.S_ISDIR(os.fstat(fd).st_mode) and Path(os.readlink(f"/proc/self/fd/{fd}")).parent == shard_parent:
                stops.append(fd)
                raise OSError("P101 shard directory sync")
            return sync(fd)

        with mock.patch.object(os, "fsync", syncing):
            with self.assertRaisesRegex(OSError, "P101 shard directory sync"):
                restore.begin(selection, admin_conninfo=admin, core_conninfo=core, data_dir=data, pg_bin=PG_BIN,
                              confirm=lambda _: True, credentials=self.places(), hook=hooks.append)
        self.assertEqual(len(stops), 1)
        self.assertEqual(hooks, ["restore.mid_load"])
        self.assertEqual(self.q(core, "SELECT state FROM upms_meta.restore_state"), [("loading",)])
        self.assertEqual(self.q(core, "SELECT restore_id FROM canonical.restore_record"), [])
        committer = Committer(core, self.tenant, crypto.LocalKeyStore(restore.Places(data).keys), os.urandom(32))
        try:
            with self.assertRaises(UpmsError) as refused:
                committer.acquire()
            self.assertEqual(refused.exception.code, "restore_incomplete")
        finally:
            committer.close()

        fresh = self.restore(self.path, acknowledge=False)
        self.assertEqual(fresh["state"], "restore_unproven")
        expected = {part.split("/")[1]: digest for part, digest in selection.manifest["parts"].items()
                    if part.startswith("payloads/")}
        with contextlib.closing(ObjectStore(restore.Places(fresh["data"]).objects)) as loaded:
            self.assertEqual(loaded.recovery_inventory(), set(expected))
            for unit, digest in expected.items():
                self.assertEqual(loaded.get(unit, digest), Path(selection.part(f"payloads/{unit}")).read_bytes())

    def test_p101_an_archive_part_changed_after_validation_is_refused(self):
        """D4 §14.4 step 1 requires each archived part to match its canonical digest at load."""
        selection = self.validated(self.path)
        part = sorted(name for name in selection.manifest["parts"] if name.startswith("payloads/"))[0]
        path = Path(selection.part(part))
        path.write_bytes(path.read_bytes() + b"damaged")
        admin, core, data = self.fresh()
        with self.assertRaises(UpmsError) as refused, restore_command.checked("load", "archive_load"):
            restore.begin(selection, admin_conninfo=admin, core_conninfo=core, data_dir=data, pg_bin=PG_BIN,
                          confirm=lambda _: True, credentials=self.places())
        self.assertEqual(refused.exception.to_dict(),
                         {"error": "archive_failed", "reason": "verification_failed", "part": part, "cause": "digest_mismatch"})
        self.assertEqual(self.q(core, "SELECT state FROM upms_meta.restore_state"), [("loading",)])
        with contextlib.closing(ObjectStore(restore.Places(data).objects)) as loaded:
            self.assertEqual(loaded.recovery_inventory(), set())

    def test_b81_a_lost_source_a_damaged_source_and_a_bad_destination_have_answers_of_their_own(self):
        """D4 §§14.4 step 1, 18 (F-B81-07): the owner learns which disk to look at, in a restore and in a test restore."""
        def damaged(path):
            path.write_bytes(path.read_bytes() + b"damaged")

        write = ObjectStore._restore_payload

        def spoiled(spoil):
            def writing(store, shard, unit, digest, data):
                write(store, shard, unit, digest, data)
                spoil(Path(store.root, "objects", unit[:2], unit))
            return mock.patch.object(ObjectStore, "_restore_payload", writing)

        source = {"error": "archive_failed", "reason": "verification_failed"}
        target = {"error": "restore_incomplete", "step": "load", "reason": "archive_load", "cause": "io_error"}
        payload = sorted(name for name in self.validated(self.path).manifest["parts"] if name.startswith("payloads/"))[0]
        for name, part, spoil, expected in (
                ("lost", payload, Path.unlink, {**source, "part": payload, "cause": "unreadable"}),
                ("lost log", "log/log.bin", Path.unlink, {**source, "part": "log/log.bin", "cause": "unreadable"}),
                ("damaged", payload, damaged, {**source, "part": payload, "cause": "digest_mismatch"}),
                ("damaged log", "log/log.bin", damaged, {**source, "part": "log/log.bin", "cause": "digest_mismatch"}),
                ("lost dump", "db/canonical.dump", Path.unlink, {**source, "part": "db/canonical.dump", "cause": "unreadable"}),
                ("longer dump", "db/canonical.dump", damaged,       # pg_restore loads it without a word
                 {**source, "part": "db/canonical.dump", "cause": "digest_mismatch"}),
                ("damaged dump", "db/tenant.dump", lambda path: path.write_bytes(path.read_bytes()[:-9]),
                 {**source, "part": "db/tenant.dump", "cause": "digest_mismatch"}),
                ("lost keys", archive.KEYS_PART, Path.unlink, {**source, "part": archive.KEYS_PART, "cause": "unreadable"}),
                ("damaged keys", archive.KEYS_PART, damaged, {**source, "part": archive.KEYS_PART, "cause": "digest_mismatch"}),
                ("does not read back", None, damaged, target), ("is gone again", None, Path.unlink, target)):
            for scratch in (False, True):
                with self.subTest(name, scratch=scratch):
                    selection = self.validated(self.path)
                    if part is not None:
                        spoil(Path(selection.part(part)))
                    admin, core, data = self.fresh()
                    with (self.assertRaises(UpmsError) as refused, spoiled(spoil) if part is None else contextlib.nullcontext(),
                          restore_command.checked("load", "archive_load")):
                        restore.begin(selection, admin_conninfo=admin, core_conninfo=core, data_dir=data, pg_bin=PG_BIN,
                                      confirm=lambda _: True, credentials=self.places(), scratch=scratch)
                    self.assertEqual(refused.exception.to_dict(), expected)
                    self.assertEqual(restore_diagnostic(refused.exception), " ".join(
                        [expected["error"], *(f"{field}={expected[field]}" for field in ("step", "reason", "part", "cause")
                                              if field in expected)]))
        for part in ("db/tenant.dump", "db/canonical.dump"):
            with self.subTest("the check of the database alone", part=part):
                selection = self.validated(self.path)
                damaged(Path(selection.part(part)))
                with self.assertRaises(UpmsError) as refused:
                    archive.test_restore(selection, scratch_conninfo=self.fresh()[0], pg_bin=PG_BIN)
                self.assertEqual(refused.exception.to_dict(), {**source, "part": part, "cause": "digest_mismatch"})
        selection = self.validated(self.path)               # the test restore reads the archive a second time
        admin, core, data = self.fresh()
        restore.begin(selection, admin_conninfo=admin, core_conninfo=core, data_dir=data, pg_bin=PG_BIN,
                      confirm=lambda _: True, credentials=self.places(), scratch=True)
        for part, spoil, cause in (("log/log.bin", damaged, "digest_mismatch"), (payload, damaged, "digest_mismatch"),
                                   (payload, Path.unlink, "unreadable")):
            with self.subTest("second read", part=part, cause=cause):
                spoil(Path(selection.part(part)))
                with self.assertRaises(UpmsError) as refused, restore_command.checked("load", "archive_validation"):
                    archive.check_test_restore(selection, admin)
                self.assertEqual(refused.exception.to_dict(), {**source, "part": part, "cause": cause})

    def test_gb83_a_load_that_fails_is_refused(self):
        """D4 §14.4: the rows do not fit the database, although the archive is whole."""
        for scratch in (False, True):
            with self.subTest(scratch=scratch):
                selection = self.validated(self.path)
                admin, core, data = self.fresh()
                load = archive.load_dump

                def loading(v, part, pg_bin, conninfo):
                    if part == "db/canonical.dump":
                        with psycopg.connect(conninfo) as conn:
                            conn.execute("DROP TABLE canonical.event CASCADE")
                    return load(v, part, pg_bin, conninfo)

                with mock.patch.object(archive, "load_dump", loading), self.assertRaises(UpmsError) as refused:
                    if scratch:
                        archive.test_restore(selection, scratch_conninfo=admin, pg_bin=PG_BIN)
                    else:
                        restore.begin(selection, admin_conninfo=admin, core_conninfo=core, data_dir=data, pg_bin=PG_BIN,
                                      confirm=lambda _: True, credentials=self.places())
                self.assertEqual({k: refused.exception.to_dict().get(k) for k in ("error", "part", "cause")},
                                 {"error": "archive_failed", "part": "db/canonical.dump", "cause": None})

    def test_p101_a_damaged_destination_does_not_accuse_the_archive(self):
        """D4 §14.4 and core §13: what the new disk returns wrongly is no restored payload, and no damage of the archive."""
        selection = self.validated(self.path)
        admin, core, data = self.fresh()
        read = objectstore._read_regular

        def damaged(shard, name):
            sealed = read(shard, name)
            return sealed + b"damage" if name.endswith(".restore") else sealed

        try:
            with (mock.patch.object(objectstore, "_read_regular", damaged), self.assertRaises(UpmsError) as refused,
                  restore_command.checked("load", "archive_load")):
                restore.begin(selection, admin_conninfo=admin, core_conninfo=core, data_dir=data, pg_bin=PG_BIN,
                              confirm=lambda _: True, credentials=self.places())
        except objectstore.ObjectUnavailable:
            self.fail("archive load exposed the private object failure")
        self.assertEqual(refused.exception.to_dict(),
                         {"error": "restore_incomplete", "step": "load", "reason": "archive_load", "cause": "io_error"})
        self.assertEqual(self.q(core, "SELECT state FROM upms_meta.restore_state"), [("loading",)])

    def test_unproven_restore_stays_closed_until_acknowledged(self):
        admin, core, data = self.fresh()
        places = self.places()
        out = restore.begin(self.validated(self.path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                            pg_bin=PG_BIN, confirm=lambda info: True, credentials=places)
        self.assertEqual(out["state"], "restore_unproven")
        self.assertEqual(out["log_source"], "archive")
        # Closed: no committer serves it, and the status says why.
        c = Committer(core, self.tenant, crypto.LocalKeyStore(restore.Places(data).keys), os.urandom(32))
        with self.assertRaises(UpmsError) as e:
            c.acquire()
        self.assertEqual(e.exception.code, "restore_unproven")
        self.assertEqual(e.exception.fields["restore_id"], out["restore_id"])
        with psycopg.connect(core, autocommit=True) as conn:
            st = restore.status(conn, self.tenant)
        self.assertEqual(st["restore_unproven"]["restore_id"], out["restore_id"])
        # Declining the warning changes nothing.
        again = restore.acknowledge_unproven(out["restore_id"], core_conninfo=core, data_dir=data,
                                             confirm_warning=lambda w: False, **self.entry_at(core, data, places))
        self.assertEqual(again["state"], "restore_unproven")
        shown = []
        done = restore.acknowledge_unproven(out["restore_id"], core_conninfo=core, data_dir=data,
                                            confirm_warning=lambda w: shown.append(w) or True,
                                            **self.entry_at(core, data, places))
        self.assertIn("deleted content may return", shown[0])
        self.assertEqual(done["state"], "open")
        self.assertEqual(done["proof"], "unproven_acknowledged")

    def test_declined_confirmation_writes_nothing(self):
        admin, core, data = self.fresh()
        shown = []
        out = restore.begin(self.validated(self.path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                            pg_bin=PG_BIN, confirm=lambda info: shown.append(info) or False,
                            credentials=self.places())
        self.assertEqual(out["state"], "not_confirmed")
        self.assertEqual(set(shown[0]), {"archive_id", "cut", "cut_at", "created_at", "warning"})
        self.assertFalse(os.path.exists(data))
        self.assertEqual(self.q(admin, "SELECT to_regnamespace('upms_migration') IS NULL")[0][0], True)

    def test_restore_matches_the_cut_record_for_record_and_payloads_decrypt(self):
        out = self.restore(self.path)
        self.assertEqual(out["state"], "open")
        for t in COMPARED:
            # §14.7: every principal's credential hash is replaced; every other field is the archive's.
            ex = ("credential_hmac",) if t == "principal" else ()
            self.assertEqual(self.digest(out["core"], t, self.cut, ex), self.digest(self.super_dsn, t, self.cut, ex),
                             t)
        c, kms, log, ops = self.opened(out)
        store = ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)
        src = {r[0]: r[1] for r in self.sql("SELECT revision_id, payload_ref FROM canonical.event"
                                            " WHERE tenant_id = %s", (self.tenant,))}
        for rev, ref in src.items():
            unit, digest, _ = parse_payload_ref(ref)
            data = store.get(unit, digest)
            self.assertEqual(data, self.store.get(unit, digest))
            key_id, ver, wrapped, sref = self.q(out["core"], "SELECT key_id, key_version, wrapped_key, scope_key_ref"
                                               " FROM canonical.key_inventory WHERE subject_ref = %s"
                                               " AND key_kind = 'unit_data'", (unit,))[0]
            key = c.unwrap(key_id, ver, unit, bytes(wrapped), sref)
            self.assertIn(MARKER.encode(), crypto.open_sealed(key, self.tenant, unit, "payload", data))

    def test_acknowledged_restore_opens_under_containment(self):
        out = self.restore(self.path)
        rid = out["restore_id"]
        rows = self.q(out["core"], "SELECT containment FROM canonical.scope WHERE tenant_id = %s", (self.tenant,))
        self.assertTrue(rows and all(r[0] == rid for r in rows))
        rec = self.q(out["core"], "SELECT proof, fault_class, archive_id, backup_position, unresolved_entries"
                                  " FROM canonical.restore_record WHERE restore_id = %s", (rid,))[0]
        self.assertEqual(rec[:2], ("unproven_acknowledged", "machine_loss"))
        self.assertEqual(rec[3], self.cut)
        self.assertEqual(self.q(out["core"], "SELECT state FROM canonical.unresolved_copy WHERE restore_id = %s",
                                (rid,)), [("open",)])
        c, kms, log, ops = self.opened(out)
        with psycopg.connect(out["core"], autocommit=True) as conn:
            st = restore.status(conn, self.tenant, ops)
        self.assertIn(f"(restore {rid})", st["restore_lines"][0])
        self.assertEqual(st["serving_plane"], "not_built")
        # The owner's direct entry captures; tagging is deferred, so nothing is processed.
        store = ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)
        r = capture_direct(c, store, principal=self.owner, request_id=new_id(), scope=self.ids["scope"],
                           text=b"after the restore, plainly English text")
        self.assertEqual(r.outcome, "committed", r.result)
        self.assertEqual(r.result["language_tags"], "deferred_contained")
        langs = self.q(out["core"], "SELECT language FROM canonical.span WHERE revision_id = %s",
                       (r.result["revision_id"],))
        self.assertEqual({l for (l,) in langs}, {"und"})

    def test_a_restore_never_writes_over_a_live_instance_or_data_directory(self):
        admin, core, data = self.fresh()
        os.mkdir(data)
        with self.assertRaises(UpmsError) as e:
            restore.begin(self.validated(self.path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                          pg_bin=PG_BIN, confirm=lambda info: True, credentials=self.places())
        self.assertEqual(e.exception.code, "unsupported_in_slice")
        with self.assertRaises(UpmsError) as e:
            restore.begin(self.validated(self.path), admin_conninfo=self.super_dsn, core_conninfo=self.core_dsn,
                          data_dir=os.path.join(self.tmp, "x-" + new_id()[:5]), pg_bin=PG_BIN,
                          confirm=lambda info: True, credentials=self.places())
        self.assertEqual(e.exception.fields["reason"], "restore_over_live_instance")

    def test_an_interrupted_restore_is_never_served(self):
        for point in ("restore.after_load", "restore.after_proof", "restore.after_replay"):
            def hook(p, point=point):
                if p == point:
                    raise Crash(point)
            admin, core, data = self.fresh()
            places = self.places()
            with self.assertRaises(Crash):
                out = restore.begin(self.validated(self.path), admin_conninfo=admin, core_conninfo=core,
                                    data_dir=data, pg_bin=PG_BIN, confirm=lambda info: True, credentials=places,
                                    hook=hook)
                restore.acknowledge_unproven(out["restore_id"], core_conninfo=core, data_dir=data,
                                             confirm_warning=lambda w: True, hook=hook,
                                             **self.entry_at(core, data, places))
            c = Committer(core, self.tenant, crypto.LocalKeyStore(restore.Places(data).keys), os.urandom(32))
            with self.assertRaises(UpmsError) as e:
                c.acquire()
            self.assertIn(e.exception.code, ("restore_incomplete", "restore_unproven"), point)

    def extended(self, bodies: list[dict]) -> bytes:
        """The source log followed by authenticated entries with these bodies."""
        raw = self.local_log.raw()
        chain = rl.authenticated_prefix(LOG_KEY, rl.read_frames(raw)[0])
        prev, pos, out = chain[-1].digest, len(chain), raw
        for b in bodies:
            pos += 1
            e = rl.frame(LOG_KEY, {**b, "position": pos, "previous_digest": prev, "time": "2026-11-19T00:00:00+00:00"})
            out, prev = out + e.framed, e.digest
        return out

    def test_r06_a_damaged_frame_after_the_archive_head_is_refused_not_read_as_proof(self):
        v = self.validated(self.path)
        archive_log = open(v.part("log/log.bin"), "rb").read()
        good = self.extended([{"kind": "commit", "decides": 1, "canonical_position": 1, "result_ref": new_id(),
                               "created": []}] * 2)
        frames, _ = rl.read_frames(good)
        bad = bytearray(frames[-2]); bad[-1] ^= 1           # frame P+1 fails, P+2 is complete
        damaged = b"".join(frames[:-2]) + bytes(bad) + frames[-1]
        with self.assertRaises(restore.DamagedLog):
            restore._prove(LOG_KEY, archive_log, damaged, owner_answer(LOG_KEY, damaged), archive_last=v.manifest["log"]["last"])
        with self.assertRaises(restore.DamagedLog):
            restore._prove(LOG_KEY, archive_log + b"\x00\x01", None, archive_last=v.manifest["log"]["last"])
        with self.assertRaises(restore.DamagedLog):     # an archive log longer than its manifest says
            restore._prove(LOG_KEY, b"".join(frames[:v.manifest["log"]["last"] + 1]), None,
                          archive_last=v.manifest["log"]["last"])
        said = owner_answer(LOG_KEY, good)
        torn = restore._prove(LOG_KEY, archive_log, good + frames[-1][:9], said,
                             archive_last=v.manifest["log"]["last"])
        self.assertTrue(torn.proven)                      # a torn tail is the supported case
        self.assertTrue(restore._prove(LOG_KEY, archive_log, good + b"\x00\x00", said,
                                      archive_last=v.manifest["log"]["last"]).proven)   # a torn header
        # F-R6R-01: a complete, impossible length header after the archive head is damage.
        n = v.manifest["log"]["last"]
        oversized = (rl.MAX_ENTRY_BYTES + 1).to_bytes(4, "big")
        header_damaged = b"".join(frames[:n]) + oversized + frames[n][4:] + b"".join(frames[n + 1:])
        with self.assertRaises(restore.DamagedLog):
            restore._prove(LOG_KEY, archive_log, header_damaged, owner_answer(LOG_KEY, header_damaged), archive_last=n)
        # And begin refuses before writing anything.
        admin, core, data = self.fresh()
        path = os.path.join(self.dir("damaged"), "local.log")
        with open(path, "wb") as f:
            f.write(damaged)
        with self.assertRaises(restore.DamagedLog):
            restore.begin(v, admin_conninfo=admin, core_conninfo=core, data_dir=data, pg_bin=PG_BIN,
                          confirm=lambda info: True, credentials=self.places(), surviving=path,
                          owner=self.live_owner())
        self.assertFalse(os.path.exists(data))

    def test_r08_a_decided_entry_this_slice_cannot_apply_refuses_the_restore(self):
        binding = {"principal": self.owner, "request_ref": "a" * 64, "request_digest": "b" * 64}
        n = len(rl.authenticated_prefix(LOG_KEY, rl.read_frames(self.local_log.raw())[0]))
        log = self.extended([
            {"kind": "tombstone", "request_binding": binding, "allocated_ids": [], "needed_refs": [],
             "replayable_state": {"scope_id": self.ids["scope"]}, "preconditions": {},
             "result_scope": self.ids["scope"], "result_id": new_id()},
            {"kind": "commit", "decides": n + 1, "canonical_position": 1, "result_ref": new_id(), "created": []}])
        admin, core, data = self.fresh()
        path = os.path.join(self.dir("unapplied"), "local.log")
        with open(path, "wb") as f:
            f.write(log)
        with self.assertRaises(UpmsError) as e:
            with mock.patch("builtins.input", return_value="yes"):
                restore.begin(self.validated(self.path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                              pg_bin=PG_BIN, confirm=lambda info: True, credentials=self.places(), surviving=path,
                              owner=self.live_owner())
        self.assertEqual(e.exception.fields["reason"], "replay_cannot_apply")
        c = Committer(core, self.tenant, crypto.LocalKeyStore(restore.Places(data).keys), os.urandom(32))
        with self.assertRaises(UpmsError) as e:
            c.acquire()
        self.assertEqual(e.exception.code, "restore_incomplete")


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class P41Replacement(RestoreCase):
    def test_p41_retry_restores_with_the_proven_surviving_log(self):
        target = self.local_target()
        self.kit = self.enable([target])
        folder = target["locator"]["path"]
        good, = self.writer().run()

        def missing_final(point):
            if point == "archive.after_move":
                later, = set(os.listdir(folder)) - {good.name}
                os.unlink(os.path.join(folder, later))

        refused, = self.writer(hook=missing_final).run()
        self.assertEqual((refused.state, refused.failure), ("failed", "verification_failed"))
        self.assertEqual(os.listdir(folder), [good.name])
        self.assertEqual(self.restore(os.path.join(folder, good.name), surviving=self.local_log.raw(),
                                      in_place=True)["proof"], "proven")
        replacement, = self.writer().run()
        self.assertEqual((replacement.state, os.listdir(folder)), ("current", [replacement.name]))
        restored = self.restore(os.path.join(folder, replacement.name), surviving=self.local_log.raw(), in_place=True)
        self.assertEqual((restored["state"], restored["proof"]), ("open", "proven"))
        names = self.q(restored["core"], "SELECT name, state, attempt FROM canonical.backup_inventory"
                       " WHERE name IN (%s, %s, %s)", (good.name, refused.name, replacement.name))
        self.assertCountEqual(names, [(good.name, "replaced", "succeeded"), (refused.name, "failed", "failed"),
                                      (replacement.name, "current", "succeeded")])


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class SurvivingLog(RestoreCase):
    """BK-3 (i) and (iv), BK-10 (c), RETRY-1 (c) and §14.2 (d): commits after the archive, and an
    operation entry the crash left without a canonical commit."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.path = cls.archive_cls()
        cls.scope = cls.ids["scope"]
        cur = cls.sql_cls("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                          (cls.scope,))[0][0]
        # After the archive: one committed permission revision (its commit decision is in the log only).
        cls.after_rid = new_id()
        r = cls.ops.run(principal=cls.owner, request_id=cls.after_rid, operation="permission_revision",
                        args=perm_args(cls.scope, cur, "r---"))
        assert r.outcome == "committed", r.result
        cls.after_result = r.result
        # Then a crash after the local append and before the canonical commit (BK-10 (c)).
        cls.pending_rid = new_id()
        with mock.patch.object(cls.committer, "commit_bound", side_effect=Crash("before_commit")):
            try:
                cls.ops.run(principal=cls.owner, request_id=cls.pending_rid, operation="permission_revision",
                            args=perm_args(cls.scope, cur + 1, "rw--"))
            except Crash:
                pass
        cls.pending_position = cls.log.head
        cls.surviving = cls.local_log.raw()
        # A scope-less kind left pending the same way (F-R6A-01): a backup configuration change.
        # Resolve the permission entry first in the source, so this log holds only the new one.
        cls.ops.resolve_unresolved()
        with psycopg.connect(cls.super_dsn, autocommit=True) as conn:
            cfg = backup.current_config(conn, cls.tenant)
        cls.config_rid = new_id()
        cls.config_args = {"replica_enabled": False, "targets": cfg["targets"],
                           "recovery_public_key": cfg["recovery_public_key"],
                           "signing_public_key": cfg["signing_public_key"]}
        with mock.patch.object(cls.committer, "commit_bound", side_effect=Crash("before_commit")):
            try:
                backup.set_config(cls.ops, owner=cls.owner, request_id=cls.config_rid, **cls.config_args)
            except Crash:
                pass
        cls.config_position = cls.log.head
        cls.surviving_config = cls.local_log.raw()

    @classmethod
    def sql_cls(cls, query, params=()):
        with psycopg.connect(cls.super_dsn, autocommit=True) as c:
            return c.execute(query, params).fetchall()

    def test_the_live_log_in_place_proves_and_replays_later_commits(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        self.assertEqual(out["state"], "open")
        self.assertEqual(out["proof"], "proven")
        self.assertNotIn("first", out)                     # never closed
        # The revision committed after the archive is re-established from its log entry.
        rev = self.after_result["revision_no"]
        self.assertEqual(self.q(out["core"], "SELECT entries FROM canonical.permission_revision WHERE scope_id = %s"
                                             " AND revision_no = %s", (self.scope, rev))[0][0][0]["rights"], "r---")
        # The pending entry has no decision and no row: unresolved, its scope contained.
        self.assertEqual(out["unresolved_entries"], [self.pending_position])
        self.assertEqual(out["contained_scopes"], [self.scope])
        rows = self.q(out["core"], "SELECT containment FROM canonical.scope WHERE scope_id = %s", (self.scope,))
        self.assertIsNone(rows[0][0])                      # proven: no §14.6 containment

    def test_a_copy_of_the_log_does_not_prove(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=False)
        self.assertEqual(out["first"]["state"], "restore_unproven")
        self.assertEqual(out["first"]["log_source"], "surviving_copy")
        self.assertEqual(out["proof"], "unproven_acknowledged")
        rev = self.after_result["revision_no"]           # the latest available log is still applied
        self.assertEqual(len(self.q(out["core"], "SELECT 1 FROM canonical.permission_revision WHERE scope_id = %s"
                                                 " AND revision_no = %s", (self.scope, rev))), 1)

    def test_an_altered_log_is_refused(self):
        frames, _ = rl.read_frames(self.surviving)
        other = rl.frame(LOG_KEY, {**rl.parse(LOG_KEY, frames[0]).body, "time": "2000-01-01T00:00:00+00:00"})
        with self.assertRaises(rl.LogError):         # a conflicting entry, or a chain it breaks
            restore._prove(LOG_KEY, b"".join(frames[:2]), other.framed + b"".join(frames[1:]))
        with self.assertRaises(rl.PositionConflict):  # two authenticated chains that disagree
            restore._prove(LOG_KEY, b"".join(frames[:2]), other.framed)

    def test_retry_after_restore_returns_the_result_or_its_receipt(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        # While the scope is restore_unresolved nothing is served on it, retries included.
        with self.assertRaises(UpmsError) as e:
            ops.run(principal=self.owner, request_id=self.after_rid, operation="permission_revision",
                    args=perm_args(self.scope, self.after_result["revision_no"] - 1, "r---"))
        self.assertEqual(e.exception.code, "restore_unresolved")
        restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="set_aside")
        # Committed after the archive: its result record did not survive; the receipt comes back.
        cur = self.after_result["revision_no"] - 1
        r = ops.run(principal=self.owner, request_id=self.after_rid, operation="permission_revision",
                    args=perm_args(self.scope, cur, "r---"))
        self.assertTrue(r.replayed)
        self.assertEqual(r.result["outcome"], "committed")
        self.assertEqual(r.result["result_missing_since_restore"], out["restore_id"])
        with self.assertRaises(UpmsError) as e:             # other arguments under the same request
            ops.run(principal=self.owner, request_id=self.after_rid, operation="permission_revision",
                    args=perm_args(self.scope, cur, "----"))
        self.assertEqual(e.exception.code, "idempotency_conflict")

    def test_startup_never_decides_a_restore_unresolved_entry(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        self.assertEqual(ops.unresolved, {self.pending_position})
        head = log.head
        self.assertEqual(ops.resolve_unresolved(), [(self.pending_position, "restore_unresolved")])
        self.assertEqual(log.head, head)                   # nothing decided, nothing appended
        with self.assertRaises(UpmsError) as e:
            ops.run(principal=self.owner, request_id=new_id(), operation="permission_revision",
                    args=perm_args(self.scope, self.after_result["revision_no"], "r---"))
        self.assertEqual(e.exception.code, "restore_unresolved")

    def test_set_aside_dispositions_without_a_historical_outcome(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        r = restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="set_aside")
        self.assertEqual(r["resolution"].outcome, "committed")
        d = [e.body for e in log.entries() if e.body["kind"] == "disposition"]
        self.assertEqual(len(d), 1)
        self.assertEqual(d[0]["decides"], self.pending_position)
        self.assertNotIn(self.pending_position, {e.body["decides"] for e in log.entries()
                                                 if e.body["kind"] in ("commit", "void")})
        self.assertEqual(ops.contained, {})
        # A retry of the old request returns its receipt, never success.
        old = ops.run(principal=self.owner, request_id=self.pending_rid, operation="permission_revision",
                      args=perm_args(self.scope, self.after_result["revision_no"], "rw--"))
        self.assertEqual(old.outcome, "dispositioned")
        self.assertEqual(old.result["error"], "unresolved_historical")
        # A repeated resolution returns the first disposition and logs nothing.
        head = log.head
        again = restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue")
        self.assertTrue(again["repeated"])
        self.assertEqual(log.head, head)
        # Rebuilt as at a restart, nothing is contained any more.
        ops.reload_restore_state()
        self.assertEqual(ops.unresolved, set())

    def test_reissue_runs_a_new_request_through_the_ordinary_path(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        r = restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue")
        self.assertEqual(r["reissue"].outcome, "committed", r["reissue"].result)
        latest = self.q(out["core"], "SELECT entries FROM canonical.permission_revision WHERE scope_id = %s"
                                     " ORDER BY revision_no DESC LIMIT 1", (self.scope,))[0][0]
        self.assertEqual({e["who"]: e["rights"] for e in latest}["other"], "rw--")
        # F-R6R-02: an identical retry of R returns R's result and N's, without rebuilding N.
        again = restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue")
        self.assertTrue(again["resolution"].replayed)
        self.assertEqual(again["reissue"].result, r["reissue"].result)
        conn = c._connection()
        cur = conn.execute("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                           (self.scope,)).fetchone()[0]
        ops.run(principal=self.owner, request_id=new_id(), operation="permission_revision",
                args=perm_args(self.scope, cur, "r---"))                   # an intervening change
        third = restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue")
        self.assertEqual(third["reissue"].outcome, "committed")
        # The new request is a different request: the old one still returns only its receipt.
        old = ops.run(principal=self.owner, request_id=self.pending_rid, operation="permission_revision",
                      args=perm_args(self.scope, self.after_result["revision_no"], "rw--"))
        self.assertEqual(old.outcome, "dispositioned")

    def test_a_later_restore_keeps_the_unresolved_entry_and_its_disposition(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="set_aside")
        # The restored instance archives with the same kit; restoring that archive keeps the disposition.
        tgt = {"target_id": new_id(), "class": "local", "policy": "single",
               "locator": {"path": self.dir("t2")}}
        conn = c._connection()
        cfg = conn.execute("SELECT revision_no, recovery_public_key, signing_public_key FROM canonical.backup_config"
                           " ORDER BY revision_no DESC LIMIT 1").fetchone()
        backup.set_config(ops, owner=self.owner, replica_enabled=False, targets=[tgt],
                          recovery_public_key=cfg[1], signing_public_key=cfg[2])
        store = ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)
        staging = os.path.join(out["data"], "staging")
        os.mkdir(staging, 0o700)
        w = backup.Writer(ops=ops, store=store, kms=kms, log_key=LOG_KEY, instance=self.instance,
                          data_dir=out["data"], staging_root=staging, pg_bin=PG_BIN,
                          recovery_principal=self.recovery)
        res = w.run()
        self.assertEqual([o.state for o in res], ["current"], res)
        c.close()
        second = self.restore(os.path.join(tgt["locator"]["path"], res[0].name))
        self.assertEqual(second["state"], "open")
        self.assertEqual(second["unresolved_entries"], [])
        c2, _, _, ops2 = self.opened(second)
        self.assertEqual(ops2.unresolved, set())
        self.assertEqual(self.q(second["core"], "SELECT outcome FROM canonical.idempotency WHERE log_position = %s",
                                (self.pending_position,)), [("dispositioned",)])

    # ---------------------------------------------------------------- repairs of Astra's review

    def test_r01_a_retry_of_an_unresolved_entry_without_a_scope_is_never_executed(self):
        out = self.restore(self.path, surviving=self.surviving_config, in_place=True)
        c, kms, log, ops = self.opened(out)
        self.assertIn(self.config_position, ops.unresolved)
        head = log.head
        with self.assertRaises(UpmsError) as e:
            backup.set_config(ops, owner=self.owner, request_id=self.config_rid, **self.config_args)
        self.assertEqual(e.exception.code, "restore_unresolved")
        self.assertEqual(log.head, head)                   # neither executed nor decided
        # A new request of the same scope-less kind is refused while its result scope is contained.
        with self.assertRaises(UpmsError) as e:
            backup.set_config(ops, owner=self.owner, request_id=new_id(), **self.config_args)
        self.assertEqual(e.exception.code, "restore_unresolved")
        self.assertEqual(log.head, head)

    def test_r02_a_resolution_interrupted_before_its_disposition_completes_on_retry_and_at_startup(self):
        def refused(copy, position, framed, append=rl.FileLogCopy.append):
            if rl.parse(LOG_KEY, framed).body["kind"] == "disposition":
                raise rl.CopyUnavailable(copy="local", reason="io_error")
            return append(copy, position, framed)

        for path in ("retry", "startup", "disk"):                # "disk": the disposition cannot be written (F-GP43-02)
            out = self.restore(self.path, surviving=self.surviving, in_place=True)
            c, kms, log, ops = self.opened(out)
            handler = ops.handlers["restore_resolution"]
            fault = (mock.patch.object(rl.FileLogCopy, "append", refused) if path == "disk"
                     else mock.patch.object(handler, "after_commit", side_effect=Crash("before_disposition")))
            with fault:
                with self.assertRaisesRegex(UpmsError, "recovery_log_unavailable") if path == "disk" \
                        else self.assertRaises(Crash):
                    restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="set_aside",
                                    request_id="r-" + path)
            self.assertNotIn(self.pending_position, {e.body["decides"] for e in log.entries()
                                                     if e.body["kind"] == "disposition"})
            if path != "startup":
                restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="set_aside",
                                request_id="r-" + path)
            else:
                c.close()
                c, kms, log, ops = self.opened(out)          # restart
                self.assertIn(self.pending_position, ops.unresolved)
                ops.resolve_unresolved()
            self.assertIn(self.pending_position, {e.body["decides"] for e in log.entries()
                                                  if e.body["kind"] == "disposition"}, path)
            self.assertEqual(ops.contained, {}, path)

    def test_r03_a_repeated_resolution_keeps_authorization_and_request_identity(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="set_aside",
                        request_id="r1")
        with self.assertRaises(UpmsError) as e:              # the same request identity, another meaning
            restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue",
                            request_id="r1")
        self.assertEqual(e.exception.code, "idempotency_conflict")
        with self.assertRaises(UpmsError) as e:              # a service learns nothing
            restore.resolve(ops, **self.entry(out, "mcp"), position=self.pending_position,
                            choice="set_aside")
        self.assertEqual(e.exception.code, "forbidden")

    def test_the_backup_writer_keeps_running_while_a_scope_is_restore_unresolved(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        self.assertTrue(ops.contained)
        store = ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)
        staging = os.path.join(out["data"], "staging")
        os.mkdir(staging, 0o700)
        w = backup.Writer(ops=ops, store=store, kms=kms, log_key=LOG_KEY, instance=self.instance,
                          data_dir=out["data"], staging_root=staging, pg_bin=PG_BIN,
                          recovery_principal=self.recovery, prefix_deadline_s=0.5)
        res = w.run()
        self.assertEqual([o.state for o in res], ["current"], res)
        self.assertEqual(ops.unresolved, {self.pending_position})      # still unresolved
        # The unresolved entry has no decision to wait for: the prefix stays open to its deadline
        # and the archive records it undecided, so a restore of it contains the scope again.
        closure = self.q(out["core"], "SELECT closure FROM canonical.backup_inventory WHERE name = %s",
                         (res[0].name,))[0][0]
        self.assertEqual(closure, {"closure": "undecided", "positions": [self.pending_position]})

    def test_r6s01_a_reissue_interrupted_after_its_commit_or_before_it_completes_on_retry(self):
        for where in ("before_decision", "before_commit"):
            out = self.restore(self.path, surviving=self.surviving, in_place=True)
            c, kms, log, ops = self.opened(out)
            target = ops._decide if where == "before_decision" else c.commit_bound
            real = target

            def crash(*a, **kw):
                kind = (a[0]["kind"] if a else None) if where == "before_decision" else kw.get("operation")
                if kind == "permission_revision":
                    raise Crash(where)
                return real(*a, **kw)
            name = "_decide" if where == "before_decision" else "commit_bound"
            with mock.patch.object(ops if where == "before_decision" else c, name, side_effect=crash):
                with self.assertRaises(Crash):
                    restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue",
                                    request_id="r-" + where)
            n = [e.body for e in log.entries() if e.body["kind"] == "permission_revision"][-1]
            self.assertNotIn(n["position"], log.resolved())
            r = restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue",
                                request_id="r-" + where)
            self.assertEqual(r["reissue"].outcome, "committed", where)
            self.assertEqual(log.resolved()[n["position"]].body["kind"], "commit", where)   # durable first
            c.close()

    def test_r6t01_a_reissue_refused_before_logging_returns_its_result_on_retry(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        refused = UpmsError("revision_conflict", current_revision="9")   # an interleaved revision
        with mock.patch.object(ops.handlers["permission_revision"], "prepare", side_effect=refused):
            first = restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue",
                                    request_id="r-unlogged")
        self.assertEqual(first["reissue"].outcome, "void")
        n_rows = self.q(out["core"], "SELECT log_position FROM canonical.idempotency WHERE result_ref = %s",
                        (first["reissue"].result_id,))
        self.assertEqual(n_rows, [(None,)])                               # stored, never logged
        cur = c._connection().execute("SELECT max(revision_no) FROM canonical.permission_revision"
                                      " WHERE scope_id = %s", (self.scope,)).fetchone()[0]
        ops.run(principal=self.owner, request_id=new_id(), operation="permission_revision",
                args=perm_args(self.scope, cur, "r---"))                  # the revision moves on
        again = restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue",
                                request_id="r-unlogged")
        self.assertTrue(again["resolution"].replayed)
        self.assertEqual(again["reissue"].outcome, "void")
        self.assertEqual(again["reissue"].result_id, first["reissue"].result_id)
        self.assertEqual(again["reissue"].result, first["reissue"].result)
        decision = log.entry(log.resolved()[self.pending_position].body["resolution"]).body
        child = decision["replayable_state"]["reissue_request"]
        lookup = restore._reissue_row
        failures = [database_outage("fixture: first child lookup lost its database session")]

        def interrupted(*args):
            if failures:
                raise failures.pop()
            return lookup(*args)

        # Only the first lookup fails. The outage reply has its own working connection.
        with mock.patch.object(restore, "_reissue_row", side_effect=interrupted):
            with self.assertRaises((UpmsError, psycopg.OperationalError)) as fault:
                restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue",
                                request_id="r-unlogged")
        answer = fault.exception.to_dict() if isinstance(fault.exception, UpmsError) else {}
        self.assertEqual(answer, {"error": "payload_unavailable", "reason": "database", "outcome": "void",
                                  "result_available": False, "request_id": child})
        c.key_cache.drop_subject(first["reissue"].result_id)            # while its key is away, its outcome is known
        with mock.patch.object(c.kms, "unwrap", side_effect=crypto.KmsUnavailable()), self.assertRaises(UpmsError) as e:
            restore.resolve(ops, **self.entry(out), position=self.pending_position, choice="reissue",
                            request_id="r-unlogged")
        self.assertEqual(e.exception.to_dict(), {               # §14.2 (Amendment 14): with the request that it is of
            "error": "payload_unavailable", "reason": "kms", "outcome": "void", "result_available": False,
            "request_id": child})

    def test_r6u01_overlapping_resolutions_deliver_the_reissue_once(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        real, results, errors, state = restore._reissue, {}, [], {"n": 0}
        lock, at_lock = ops.resolution_lock, threading.Event()

        class Observed:                      # the real lock, with B's arrival at it made visible
            def __enter__(self):
                if threading.current_thread().name == "B":
                    at_lock.set()
                return lock.__enter__()

            def __exit__(self, *exc):
                return lock.__exit__(*exc)
        ops.resolution_lock = Observed()

        def call(name):
            try:
                results[name] = restore.resolve(ops, **self.entry(out), position=self.pending_position,
                                                choice="reissue", request_id="r-overlap")
            except Exception as e:           # recorded, then asserted absent
                errors.append((name, e))

        def paused(*a):
            state["n"] += 1
            if state["n"] == 1:              # A has classified N as absent: B arrives meanwhile
                b = threading.Thread(target=call, args=("B",), name="B")
                b.start()
                self.assertTrue(at_lock.wait(10), "B never reached the resolution lock")
                b.join(0.5)
                state["b_waiting"] = b.is_alive()     # B is held at the lock while A is paused
                state["b"] = b
            return real(*a)
        with mock.patch.object(restore, "_reissue", side_effect=paused):
            call("A")
            state["b"].join(30)
        self.assertTrue(state["b_waiting"], "B was not held while A delivered N")
        self.assertFalse(state["b"].is_alive())
        self.assertEqual(errors, [])
        self.assertEqual(results["A"]["reissue"].result_id, results["B"]["reissue"].result_id)
        self.assertEqual(results["B"]["reissue"].outcome, "committed")
        n = [e.body for e in log.entries() if e.body["kind"] == "permission_revision"][-1]
        self.assertEqual(log.resolved()[n["position"]].body["kind"], "commit")

    def test_r6r03_a_resolution_restored_as_a_receipt_retries_without_its_result(self):
        first = self.restore(self.path, surviving=self.surviving, in_place=True)
        c1, kms1, log1, ops1 = self.opened(first)
        restore.resolve(ops1, **self.entry(first), position=self.pending_position, choice="reissue",
                        request_id="r-receipt")
        later_log = log1.local.raw()
        c1.close()
        # The archive predates the resolution; the surviving log holds R, its disposition and N.
        second = self.restore(self.path, surviving=later_log, in_place=True)
        self.assertEqual(second["unresolved_entries"], [])
        c2, kms2, log2, ops2 = self.opened(second)
        r = restore.resolve(ops2, **self.entry(second), position=self.pending_position, choice="reissue",
                            request_id="r-receipt")
        self.assertEqual(r["resolution"].result["result_missing_since_restore"], second["restore_id"])
        self.assertEqual(r["reissue"].outcome, "committed")
        self.assertEqual(r["reissue"].result["result_missing_since_restore"], second["restore_id"])

    def test_r6r04_a_committed_row_without_a_handler_refuses_the_restore(self):
        binding = {"principal": self.owner, "request_ref": "c" * 64, "request_digest": "d" * 64}
        raw = self.surviving
        chain = rl.authenticated_prefix(LOG_KEY, rl.read_frames(raw)[0])
        e = rl.frame(LOG_KEY, {"kind": "tombstone", "request_binding": binding, "allocated_ids": [],
                               "needed_refs": [], "replayable_state": {"scope_id": self.scope},
                               "preconditions": {}, "result_scope": self.scope, "result_id": new_id(),
                               "position": len(chain) + 1, "previous_digest": chain[-1].digest,
                               "time": "2026-11-19T00:00:00+00:00"})
        position = len(chain) + 1

        def plant(point):                  # the restored state holds E's committed row (as archived)
            if point != "restore.after_proof":
                return
            rid = new_id()
            with psycopg.connect(admin, autocommit=True) as conn:
                conn.execute("INSERT INTO canonical.result_record (result_id, tenant_id, commit_position,"
                             " committed_at, operation, outcome, sealed) VALUES (%s, %s, 1, now(), 'tombstone',"
                             " 'committed', NULL)", (rid, self.tenant))
                conn.execute("INSERT INTO canonical.idempotency (tenant_id, principal, request_ref, commit_position,"
                             " committed_at, operation, request_digest, outcome, result_ref, log_position)"
                             " VALUES (%s, %s, %s, 1, now(), 'tombstone', %s, 'committed', %s, %s)",
                             (self.tenant, self.owner, b"c" * 32, b"d" * 32, rid, position))
        admin, core, data = self.fresh()
        path = os.path.join(self.dir("planted"), "local.log")
        with open(path, "wb") as f:
            f.write(raw + e.framed)
        with self.assertRaises(UpmsError) as ex:
            with mock.patch("builtins.input", return_value="yes"):
                restore.begin(self.validated(self.path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                              pg_bin=PG_BIN, confirm=lambda info: True, credentials=self.places(), surviving=path,
                              owner=self.live_owner(), hook=plant)
        self.assertEqual(ex.exception.fields["reason"], "replay_cannot_apply")


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class Containment(RestoreCase):
    """BK-4 in part: who is served while a scope is contained, and the restore review (§14.6)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.before_session = sessions.session_open(
            cls.committer, owner=cls.owner, transmitter=cls.ids["services"]["mcp"], request_id=new_id(),
            integration_name="codex", integration_build="t", binding="conservative").result["session_id"]
        cls.keyed = sessions.session_open(
            cls.committer, owner=cls.owner, transmitter=cls.ids["services"]["mcp"], request_id=new_id(),
            integration_name="codex", integration_build="t", binding="per_session",
            session_key="stable-key-K").result["session_id"]
        cls.path = cls.archive_cls()
        cls.note = cls.sql_cls("SELECT revision_id FROM canonical.event WHERE tenant_id = %s LIMIT 1",
                               (cls.tenant,))[0][0]

    @classmethod
    def sql_cls(cls, query, params=()):
        with psycopg.connect(cls.super_dsn, autocommit=True) as conn:
            return conn.execute(query, params).fetchall()

    def session(self, c) -> str:
        return sessions.session_open(c, owner=self.owner, transmitter=self.ids["services"]["mcp"],
                                     request_id=new_id(), integration_name="codex", integration_build="t",
                                     binding="conservative").result["session_id"]

    def refusal(self, conn, caller, rev) -> str:
        try:
            authz.require(conn, caller, rev, "r")
        except UpmsError as e:
            return e.code
        return "served"

    def test_who_is_served_and_the_review(self):
        out = self.restore(self.path)
        rid = out["restore_id"]
        c, kms, log, ops = self.opened(out)
        conn = c._connection()
        during = self.session(c)
        self.assertEqual(self.refusal(conn, authz.Caller(self.owner), self.note), "served")       # direct entry
        self.assertEqual(self.refusal(conn, authz.Caller(self.owner, during), self.note), "scope_contained")
        self.assertEqual(self.refusal(conn, authz.Caller(self.owner, during), new_id()),
                         "not_found_or_unauthorized")    # an absent identity: indistinguishable
        # Every session that existed before the restore is ended.
        self.assertEqual(self.refusal(conn, authz.Caller(self.owner, self.before_session), self.note),
                         "not_found_or_unauthorized")
        items = restore.review_items(conn, self.ids["scope"])
        self.assertEqual(items["restore_id"], rid)
        self.assertIn("may be missing", items["warning"])
        r = restore.review(ops, **self.entry(out), scope_id=self.ids["scope"], restore_id=rid,
                           eligible_processors=items["eligible_processors"],
                           entries=items["permission_entries"], default_session_grant=items["default_session_grant"])
        self.assertEqual(r.outcome, "committed", r.result)
        self.assertIsNone(conn.execute("SELECT containment FROM canonical.scope WHERE scope_id = %s",
                                       (self.ids["scope"],)).fetchone()[0])
        refs = conn.execute("SELECT restore_ref FROM canonical.scope_config WHERE scope_id = %s"
                            " ORDER BY revision_no DESC LIMIT 1", (self.ids["scope"],)).fetchone()
        self.assertEqual(refs[0], rid)
        # A session from before the review keeps getting scope_contained; a later one is served.
        self.assertEqual(self.refusal(conn, authz.Caller(self.owner, during), self.note), "scope_contained")
        after = self.session(c)
        self.assertEqual(self.refusal(conn, authz.Caller(self.owner, after), self.note), "served")
        self.assertEqual([e.body["kind"] for e in log.entries()][-1], "commit")
        self.assertIn("restore_review", [e.body["kind"] for e in log.entries()])

    def test_an_agent_session_cannot_review(self):
        out = self.restore(self.path)
        c, kms, log, ops = self.opened(out)
        items = restore.review_items(c._connection(), self.ids["scope"])
        r = ops.run(principal=self.ids["services"]["mcp"], request_id=new_id(), operation="restore_review",
                    args={"scope_id": self.ids["scope"], "restore_id": out["restore_id"],
                          "eligible_processors": items["eligible_processors"],
                          "entries": items["permission_entries"],
                          "default_session_grant": items["default_session_grant"]})
        self.assertEqual(r.outcome, "void")
        self.assertIn(r.result["error"], ("forbidden", "not_found_or_unauthorized"))

    def test_r04_a_review_refuses_content_and_mistyped_grants_before_logging(self):
        out = self.restore(self.path)
        c, kms, log, ops = self.opened(out)
        head = log.head
        base = restore.review_items(c._connection(), self.ids["scope"])
        for grant, procs in (({"read": "false", "notes": "private payload text"}, base["eligible_processors"]),
                             ({**base["default_session_grant"], "read": "false"}, base["eligible_processors"]),
                             ({**base["default_session_grant"], "extra": True}, base["eligible_processors"]),
                             (base["default_session_grant"], ["some.other.processor"])):
            r = restore.review(ops, **self.entry(out), scope_id=self.ids["scope"], restore_id=out["restore_id"],
                               eligible_processors=procs, entries=base["permission_entries"],
                               default_session_grant=grant, request_id=new_id())
            self.assertEqual(r.outcome, "void")
            self.assertEqual(r.result["error"], "plan_invalid")
        self.assertEqual(log.head, head)
        self.assertNotIn(b"private payload text", log.local.raw())

    def test_r05_a_stable_session_key_reconnects_after_its_session_was_ended(self):
        out = self.restore(self.path)
        c, kms, log, ops = self.opened(out)
        r = sessions.session_open(c, owner=self.owner, transmitter=self.ids["services"]["mcp"], request_id=new_id(),
                                  integration_name="codex", integration_build="t", binding="per_session",
                                  session_key="stable-key-K")
        self.assertEqual(r.outcome, "committed", r.result)
        self.assertFalse(r.result["resumed"])
        self.assertNotEqual(r.result["session_id"], self.keyed)
        again = sessions.session_open(c, owner=self.owner, transmitter=self.ids["services"]["mcp"],
                                      request_id=new_id(), integration_name="codex", integration_build="t",
                                      binding="per_session", session_key="stable-key-K")
        self.assertEqual(again.result["session_id"], r.result["session_id"])   # the new one resumes

    def test_r07_containment_is_not_disclosed_to_a_write_only_session(self):
        out = self.restore(self.path)
        c, kms, log, ops = self.opened(out)
        s = self.session(c)
        with psycopg.connect(out["admin"], autocommit=True) as conn:   # a grant without read
            conn.execute("INSERT INTO canonical.scope_config (scope_id, revision_no, tenant_id, commit_position,"
                         " committed_at, eligible_processors, narrative_language, quota_bytes, default_session_grant)"
                         " SELECT scope_id, revision_no + 1, tenant_id, commit_position, committed_at,"
                         " eligible_processors, narrative_language, quota_bytes,"
                         " default_session_grant || '{\"read\": false}'::jsonb FROM canonical.scope_config"
                         " WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (self.ids["scope"],))
        conn = c._connection()
        codes = []
        for scope in (self.ids["scope"], new_id()):
            try:
                authz.require_scope(conn, authz.Caller(self.owner, s), scope, "w")
                codes.append("served")
            except UpmsError as e:
                codes.append(e.code)
        self.assertEqual(codes, ["not_found_or_unauthorized", "not_found_or_unauthorized"])


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class ReplayDecisions(RestoreCase):
    """BK-10 (a) and an undecided prefix: a void decided after the archive, and an entry committed
    at the cut whose decision the archive's log does not hold (§14.4 step 3, §14.5 step 4)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        scope = cls.ids["scope"]
        cur = cls.current(scope)
        # A crash after the canonical commit and before the commit decision (RL-1 (g)).
        cls.undecided_rid = new_id()
        real = cls.ops._decide
        state = {"n": 0}

        def crash_once(entry, result, request_id):
            if state["n"] == 0 and entry["kind"] == "permission_revision":
                state["n"] = 1
                raise Crash("before_decision")
            return real(entry, result, request_id)
        with mock.patch.object(cls.ops, "_decide", side_effect=crash_once):
            try:
                cls.ops.run(principal=cls.owner, request_id=cls.undecided_rid, operation="permission_revision",
                            args=perm_args(scope, cur, "r---"))
            except Crash:
                pass
        cls.undecided_position = cls.log.head
        out = cls.writer(cls, prefix_deadline_s=0.2).run()      # the prefix cannot close: undecided
        assert [o.state for o in out] == ["current"], out
        cls.path = os.path.join(cls.target["locator"]["path"], out[0].name)
        # After the archive: an entry appended, then voided at step 3 because the revision it
        # expected changed in between (a revision written directly stands in for that change).
        cur = cls.current(scope)
        cls.void_rid = new_id()
        with mock.patch.object(cls.committer, "commit_bound", side_effect=Crash("before_commit")):
            try:
                cls.ops.run(principal=cls.owner, request_id=cls.void_rid, operation="permission_revision",
                            args=perm_args(scope, cur, "rw--"))
            except Crash:
                pass
        cls.void_position = cls.log.head
        with psycopg.connect(cls.super_dsn, autocommit=True) as c:
            c.execute("INSERT INTO canonical.permission_revision (scope_id, revision_no, tenant_id, commit_position,"
                      " committed_at, entries) SELECT scope_id, revision_no + 1, tenant_id, commit_position,"
                      " committed_at, entries FROM canonical.permission_revision WHERE scope_id = %s"
                      " AND revision_no = %s", (scope, cur))
        decided = cls.ops.resolve_unresolved()
        assert (cls.void_position, "void") in decided, decided
        cls.surviving = cls.local_log.raw()

    @classmethod
    def current(cls, scope):
        with psycopg.connect(cls.super_dsn, autocommit=True) as c:
            return c.execute("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                             (scope,)).fetchone()[0]

    def test_an_entry_committed_at_the_cut_without_its_decision_is_decided_by_its_row(self):
        v = self.validated(self.path)
        self.assertEqual(v.manifest["closure"], {"closure": "undecided", "positions": [self.undecided_position]})
        out = self.restore(self.path)
        self.assertEqual(out["state"], "open")
        self.assertEqual(out["unresolved_entries"], [])
        c, kms, log, ops = self.opened(out)
        decisions = [e.body for e in log.entries() if e.body.get("decides") == self.undecided_position]
        self.assertEqual([d["kind"] for d in decisions], ["commit"])

    def test_p54m_the_off_site_copy_of_a_restore_is_named_without_a_claim_about_a_request(self):
        """F-B55-07, D4 §§14.2, 18 (D-226, D-229): there is no request yet. A copy that does not answer pauses the
        replay; a missing one keeps its own refusal."""
        offsite = {"error": "recovery_log_unavailable", "copy": "offsite"}
        silent = mock.Mock(**{"sync.side_effect": rl.CopyUnavailable()})
        paused = {"error": "restore_incomplete", "restore_id": "fixture", "cause": "log"}
        for remote, alone, in_step_3 in ((None, {**offsite, "reason": "not_configured"}, {**offsite, "reason": "not_configured"}),
                                         (silent, {**offsite, "reason": "unreachable"}, paused)):
            with self.subTest(alone["reason"]):
                with self.assertRaises(UpmsError) as refused:
                    restore._bind_restore_copy(mock.Mock(), remote, True)
                error = refused.exception
                self.assertIs(isinstance(error, rl.CopyUnavailable), remote is not None)
                self.assertEqual((rl.refusal(error) if remote else error).to_dict(), alone)
                with self.assertRaises(UpmsError) as refused, restore._paused_by_a_block("fixture"):
                    restore._bind_restore_copy(mock.Mock(), remote, True)
                self.assertEqual(refused.exception.to_dict(), in_step_3)

    def test_p39_an_outage_during_the_replay_is_said_as_such_and_the_restore_goes_on_after_it(self):
        """D4 §§14.4 step 3, 18 (F-P37R2-02, F-B29-01). The KMS, or the log's copy, does not answer at each place of the replay
        in turn. No entry gets an outcome or a contained scope by that, and the same command goes on."""
        out = self.restore(self.path, acknowledge=False)
        store = restore.Places(out["data"]).keys
        paused = {"error": "restore_incomplete", "restore_id": out["restore_id"]}
        outage = {**paused, "cause": "key_store"}
        away = lambda point: point == "restore.before_log_apply" and os.rename(store, store + ".away")
        copy = UpmsError("recovery_log_unavailable", pending=True, request_id=None)
        fails = lambda owner, name, error: mock.patch.object(owner, name, side_effect=error)
        apply = logged.PermissionRevision.apply_decided

        def undecided_only(handler, txn, entry):
            if entry["position"] == self.undecided_position:
                raise crypto.KmsUnavailable()
            return apply(handler, txn, entry)
        places = (("the stored result", away, contextlib.nullcontext(), outage),
                  ("its effect", lambda point: None,
                   mock.patch.object(logged.PermissionRevision, "apply_decided", undecided_only), outage),
                  ("a decided entry", lambda point: None,
                   fails(logged.PermissionRevision, "apply_decided", crypto.KmsUnavailable()), outage),
                  ("what it implies", lambda point: None, fails(LoggedOperations, "_after_commit", copy),
                   {**paused, "cause": "log"}))

        def acknowledge(hook=lambda point: None):
            return restore.acknowledge_unproven(
                out["restore_id"], core_conninfo=out["core"], data_dir=out["data"], confirm_warning=lambda w: True,
                hook=hook, **self.entry(out))

        for name, hook, failing, expected in places:
            with self.subTest(name):
                with failing, self.assertRaises(UpmsError) as stopped:
                    acknowledge(hook)
                if os.path.exists(store + ".away"):
                    os.rename(store + ".away", store)
                self.assertEqual(stopped.exception.to_dict(), expected)
                self.assertEqual(self.q(out["core"], "SELECT state FROM upms_meta.restore_state"), [("replaying",)])
        opened = acknowledge()
        self.assertEqual((opened["state"], opened["unresolved_entries"], opened["contained_scopes"]), ("open", [], []))

    def test_a_void_decided_after_the_archive_is_not_applied_and_its_receipt_returns(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        self.assertEqual(out["proof"], "proven")
        self.assertEqual(out["unresolved_entries"], [])
        rows = self.q(out["core"], "SELECT outcome FROM canonical.idempotency WHERE log_position = %s",
                      (self.void_position,))
        self.assertEqual(rows, [("void",)])
        rights = {e["who"]: e["rights"] for e in self.q(
            out["core"], "SELECT entries FROM canonical.permission_revision WHERE scope_id = %s"
                         " ORDER BY revision_no DESC LIMIT 1", (self.ids["scope"],))[0][0]}
        self.assertNotEqual(rights["other"], "rw--")            # the voided revision was never applied
        c, kms, log, ops = self.opened(out)
        cur = self.current(self.ids["scope"]) - 1               # the revision the request expected
        r = ops.run(principal=self.owner, request_id=self.void_rid, operation="permission_revision",
                    args=perm_args(self.ids["scope"], cur, "rw--"))
        self.assertEqual(r.outcome, "void")
        self.assertEqual(r.result["error"], "revision_conflict")
        self.assertEqual(r.result["result_missing_since_restore"], out["restore_id"])



@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class BlockedReplay(RestoreCase):
    """W-68 and X17's fourth run (D4 §14.4 step 3, §18; Amendment 17). One archive with a copy of the log, so each
    restore is acknowledged first. The log holds: a redaction before the cut, whose replacement survives; an operation
    with its row at the cut and no decision; and a redaction after the cut, whose original the archive brings back and
    whose replacement is lost with the machine."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        ops = LoggedOperations(cls.committer, cls.log, restore.handlers(cls.tenant, committer=cls.committer, store=cls.store))

        def redact(text):
            event = capture_direct(cls.committer, cls.store, principal=cls.owner, request_id=new_id(),
                                   scope=cls.ids["scope"], text=text).result["revision_id"]
            return event, lambda: ops.run(principal=cls.owner, request_id=new_id(), operation="redaction", args={
                "event_revision": event, "remove_spans": [{"byte_start": 0, "byte_end": 9}], "actor_session": None})
        _, first = redact(b"Synthetic text that is redacted before the archive.")
        cls.purged, second = redact(b"Synthetic text that is redacted after the archive.")
        result = first()
        ops.handlers["redaction"].finish(result)
        cls.survives = result.result["revision_id"]
        cls.request = {"principal": cls.owner, "request_id": new_id(), "operation": "permission_revision",
                       "args": perm_args(cls.ids["scope"], 2, "r---")}
        with mock.patch.object(ops, "_decide", side_effect=Crash("before_decision")), contextlib.suppress(Crash):
            ops.run(**cls.request)
        cls.position = cls.log.head
        with mock.patch.object(LoggedOperations, "_resolve_before", return_value=[]):     # the decision stays missing
            out = cls.writer(cls, prefix_deadline_s=0.2).run()
            result = second()
        assert [o.state for o in out] == ["current"], out
        cls.path = os.path.join(cls.target["locator"]["path"], out[0].name)
        assert result.outcome == "committed", result.result
        cls.lost = result.result["revision_id"]
        cls.lost_control = result.result["control_id"]
        assert cls.position not in cls.log.resolved()
        cls.copy, cls.head = cls.local_log.raw(), cls.log.head

    def acknowledged(self, out, hook=lambda point: None):
        return restore.acknowledge_unproven(out["restore_id"], core_conninfo=out["core"], data_dir=out["data"],
                                            confirm_warning=lambda w: True, hook=hook, **self.entry(out))

    def effects(self, out):
        """What a finished restore leaves, without its own identity."""
        rows = lambda query: self.q(out["admin"], query)
        log = rl.authenticated_prefix(LOG_KEY, rl.read_frames(Path(restore.Places(out["data"]).log).read_bytes())[0])
        with contextlib.closing(ObjectStore(restore.Places(out["data"]).objects)) as store:
            events = [r for r, in rows("SELECT revision_id FROM canonical.event ORDER BY 1")]
            held = [r for r in events if store.exists(r)]
        return {"decisions": [(e.body["kind"], e.body.get("decides")) for e in log],
                "record": rows("SELECT unresolved_entries, missing_references, proof, replacements_not_recovered"
                               " FROM canonical.restore_record"),
                "holds": rows("SELECT scope_id, containment IS NOT NULL FROM canonical.scope ORDER BY 1"),
                "outcomes": rows("SELECT log_position, outcome FROM canonical.idempotency WHERE operation <> 'restore'"
                                 " ORDER BY 1, 2"),
                "permissions": rows("SELECT scope_id, revision_no, entries FROM canonical.permission_revision ORDER BY 1, 2"),
                "tombstones": rows("SELECT logical_or_revision_id, request_id FROM canonical.tombstone ORDER BY 1"),
                "deletions": rows("SELECT deletion_id, state FROM canonical.deletion ORDER BY 1"),
                "events": events, "payloads": held}

    @staticmethod
    def query_blocked(text, *params, reached=lambda: True):
        """The database does not answer one query that replay needs."""
        execute = psycopg.Connection.execute

        def blocked(conn, query, given=None, **kw):
            values = given.values() if isinstance(given, dict) else given or ()
            if text in str(query) and all(p in values for p in params) and reached():
                raise database_outage()
            return execute(conn, query, given, **kw)
        return mock.patch.object(psycopg.Connection, "execute", blocked)

    def blocks(self):
        """Each required check of W-68, what blocks it now, and the established cause."""
        away = OSError(5, "raw diagnostic", "/raw/path")
        append, written, purge = rl.FileLogCopy.append, [], []

        def decision(then):
            def one(log, position, framed):
                body = rl.parse(LOG_KEY, framed).body
                if body.get("decides") != self.position:
                    return append(log, position, framed)
                written.append(position)
                if then == "lost_reply":
                    append(log, position, framed)
                raise rl.CopyUnavailable(copy="local", reason="io_error")
            return mock.patch.object(rl.FileLogCopy, "append", one)

        hook = lambda point: purge.append(point) if point == "restore.after_purge" else None
        yield "the outcome row", "database", self.query_blocked("canonical.idempotency", self.position), 0, None
        yield "the sealed receipt", "key_store", mock.patch.object(
            crypto.LocalKeyStore, "unwrap", side_effect=crypto.KmsUnavailable()), 0, None
        yield "the append of the decision", "log", decision("fails"), 0, None
        yield "the reply of the append", "log", decision("lost_reply"), 1, None
        yield "the surviving replacement", "database", self.query_blocked(
            "SELECT 1 FROM canonical.control c", self.survives), 1, None
        yield "the restriction of a redaction", "database", self.query_blocked("INSERT INTO canonical.tombstone"), 1, None
        yield "the purge", "storage", mock.patch.object(ObjectStore, "remove", side_effect=away), 1, None
        yield "a barrier after the purge", "database", self.query_blocked(
            "FROM canonical.release_right", reached=lambda: purge), 1, hook

    def test_p70_a_restore_does_not_go_on_over_a_log_that_lost_entries(self):
        """F-B62-01, D4 §14.2: the store names the head of the log that this restore placed."""
        out = self.restore(self.path, acknowledge=False)
        log = Path(restore.Places(out["data"]).log)
        whole = log.read_bytes()
        frames = rl.read_frames(whole)[0]
        for damaged in (b"".join(frames[:-1]), whole[:-1], whole[:-1] + bytes([whole[-1] ^ 1])):
            with self.subTest(size=len(damaged)):
                log.write_bytes(damaged)
                with self.assertRaises(UpmsError) as refused:
                    self.acknowledged(out)
                self.assertEqual(refused.exception.code, "recovery_log_unavailable")
                self.assertEqual(log.read_bytes(), damaged)
                self.assertEqual(self.q(out["admin"], "SELECT count(*) FROM canonical.restore_record"), [(0,)])
        log.write_bytes(whole)
        self.assertEqual(self.acknowledged(out)["proof"], "unproven_acknowledged")

    def test_p54l_each_read_of_the_local_log_is_named_and_the_same_restore_goes_on(self):
        """F-B48-04, D4 §§14.2, 14.4 step 3, 18 (Amendment 17): the disk fails at one opening of the log after the other.
        In step 3 the restore pauses with its identity and the log as the cause. Beside it the log refuses."""
        out = self.restore(self.path, surviving=self.copy, acknowledge=False)
        paused = {"error": "restore_incomplete", "restore_id": out["restore_id"], "cause": "log"}
        refused = {"error": "recovery_log_unavailable"}
        answers, number = [], 0
        while True:
            number += 1
            with failing_open(number) as seen:
                try:
                    opened = self.acknowledged(out)
                    break
                except UpmsError as error:
                    answers.append(error.to_dict())
            self.assertGreaterEqual(len(seen), number)
        self.assertLess(len(seen), number)
        self.assertEqual(opened["state"], "open")
        self.assertEqual([a for a in answers if a != paused and a["error"] != refused["error"]], [])
        after = [a["error"] for a in answers].index(refused["error"])
        self.assertGreater(after, 2)
        self.assertEqual([a for a in answers[:after] if a != paused], [])
        self.assertIn(refused, answers)

    def test_W68_a_blocked_check_pauses_the_restore_and_the_same_restore_goes_on(self):
        undisturbed = self.restore(self.path, surviving=self.copy)
        self.assertEqual((undisturbed["state"], undisturbed["first"]["state"]), ("open", "restore_unproven"))
        expected = self.effects(undisturbed)
        self.assertEqual(expected["decisions"][self.head:],
                         [("commit", self.position), ("restore", None), ("commit", self.head + 2)])
        self.assertEqual(expected["record"], [([], [], "unproven_acknowledged",
                                               [{"position": self.log.entry(self.head).body["decides"],
                                                 "ref": self.lost, "control": self.lost_control}])])
        self.assertNotIn(self.purged, expected["payloads"])
        for name, cause, fault, decided, hook in self.blocks():
            with self.subTest(name):
                out = self.restore(self.path, surviving=self.copy, acknowledge=False)
                rid = out["restore_id"]
                self.assertEqual(set(out) & {"state", "restore_id", "interval"}, {"state", "restore_id", "interval"})
                with self.assertRaises(UpmsError) as closed:
                    self.opened(out)
                self.assertEqual((closed.exception.code, closed.exception.fields["restore_id"],
                                  len(closed.exception.fields["interval"])), ("restore_unproven", rid, 2))
                appended, append = [], rl.FileLogCopy.append

                def counted(log, position, framed):
                    if rl.parse(LOG_KEY, framed).body.get("decides") == self.position:
                        appended.append(position)
                    return append(log, position, framed)
                for attempt in range(2):                        # the block lasts: nothing changes by asking again
                    with fault, self.assertRaises(UpmsError) as paused:
                        self.acknowledged(out, hook or (lambda point: None))
                    self.assertEqual(paused.exception.to_dict(),
                                     {"error": "restore_incomplete", "restore_id": rid, "cause": cause})
                    if name == "a barrier after the purge":
                        with contextlib.closing(ObjectStore(restore.Places(out["data"]).objects)) as store:
                            self.assertFalse(store.exists(self.purged), "the purge was not complete")
                    self.assertEqual(self.q(out["core"], "SELECT state FROM upms_meta.restore_state"), [("replaying",)])
                    self.assertEqual(self.q(out["core"], "SELECT count(*) FROM canonical.restore_record"), [(0,)])
                    self.assertEqual(self.q(out["core"], "SELECT count(*) FROM canonical.scope"
                                                         " WHERE containment IS NOT NULL"), [(0,)])
                    raw = Path(restore.Places(out["data"]).log).read_bytes()
                    log = rl.authenticated_prefix(LOG_KEY, rl.read_frames(raw)[0])
                    self.assertEqual([(e.body["kind"], e.body["decides"]) for e in log[self.head:]],
                                     [("commit", self.position)] * decided)
                    with self.assertRaises(UpmsError) as closed:
                        self.opened(out)
                    self.assertEqual(closed.exception.to_dict(), {"error": "restore_incomplete", "restore_id": rid})
                    if name == "the reply of the append":
                        break                                   # the block was the one lost reply
                with mock.patch.object(rl.FileLogCopy, "append", counted):
                    opened = self.acknowledged(out)
                self.assertEqual((opened["state"], opened["restore_id"]), ("open", rid))
                self.assertEqual(len(appended), 1 - decided, "a durable decision was written again")
                self.assertEqual(self.effects(out), expected)

    def older_send(self, out, state, process):
        right = new_id()
        with psycopg.connect(out["admin"], autocommit=True) as conn:
            conn.execute("INSERT INTO canonical.release_right (right_id, tenant_id, commit_position, committed_at,"
                         " send_owner_connection, send_owner_process, release_scope_set, barrier_epochs_at_check, state,"
                         " deadline) VALUES (%s, %s, 1, now(), 'c', %s, jsonb_build_array(%s::text), '{}', %s, now())",
                         (right, self.tenant, process, self.ids["scope"], state))
        return right

    def test_W68_an_older_send_that_may_still_go_out_keeps_the_restore_closed(self):
        """§13.2: a barrier holds only when no older send can go out; §14.4 step 3: the barriers come before step 4."""
        alive, settle = release.process.identity(os.getpid()), release.settle_exited
        ended = alive.rpartition(":")[0] + ":another-boot"

        def busy(committer, *args):
            held, done = threading.Event(), threading.Event()

            def hold():
                with committer._commit_lock:
                    held.set()
                    done.wait(60)
            holder = threading.Thread(target=hold)
            holder.start()
            self.assertTrue(held.wait(60))
            try:
                return settle(committer, *args)
            finally:
                done.set()
                holder.join()
        for name, state, owner, fault in (
                ("it is sending", "sending", alive, contextlib.nullcontext()),
                ("nobody knows whether it was sent", "uncertain", alive, contextlib.nullcontext()),
                ("its process has no provable name", "sending", "no process", contextlib.nullcontext()),
                ("the lock to settle it is not had", "sending", ended, mock.patch.object(release, "settle_exited", busy))):
            with self.subTest(name):
                out = self.restore(self.path, surviving=self.copy, acknowledge=False)
                rid, right = out["restore_id"], self.older_send(out, state, owner)
                settled = self.older_send(out, "uncertain", ended)
                rows = lambda: dict(self.q(out["core"], "SELECT right_id, state FROM canonical.release_right"
                                                        " WHERE right_id = ANY(%s)", ([right, settled],)))
                for attempt in range(2):
                    with (fault, mock.patch.object(release, "BARRIER_DEADLINE_SECONDS", 0.3),
                          self.assertRaises(UpmsError) as paused):
                        self.acknowledged(out)
                    self.assertEqual(paused.exception.to_dict(), {"error": "restore_incomplete", "restore_id": rid})
                    self.assertEqual(rows(), {right: state, settled: "uncertain" if owner == ended else "aborted"})
                    self.assertEqual(self.q(out["core"], "SELECT state FROM upms_meta.restore_state"), [("replaying",)])
                    self.assertEqual(self.q(out["core"], "SELECT count(*) FROM canonical.restore_record"), [(0,)])
                self.q(out["admin"], "UPDATE canonical.release_right SET send_owner_process = %s WHERE right_id = %s"
                                     " RETURNING 1", (ended, right))
                self.assertEqual(self.acknowledged(out)["state"], "open")
                self.assertEqual(rows(), {right: "aborted", settled: "aborted"})

    def test_W68_X17_an_absent_row_and_a_damaged_row_contain_the_scope_without_a_decision(self):
        """The controls: a check that did work and shows absence, or damage, keeps its result. X17's fourth run also
        requires that the replay finds the damaged row present and damaged, not absent."""
        replay = restore.replay
        for name, change in (
                ("absent", "DELETE FROM canonical.idempotency WHERE log_position = %s"),
                ("damaged", "UPDATE canonical.idempotency SET outcome = 'void' WHERE log_position = %s")):
            with self.subTest(name):
                found, out = [], self.restore(self.path, surviving=self.copy, acknowledge=False)

                def seen(*args, **kw):
                    found.append(replay(*args, **kw))
                    return dict(found[0])

                def damage(point):
                    if point == "restore.before_log_apply":
                        entry = self.log.entry(self.position)
                        self.assertEqual((entry.body["kind"], restore.entry_scope(entry.body)),
                                         ("permission_revision", self.ids["scope"]))
                        with psycopg.connect(out["admin"], autocommit=True) as conn:
                            conn.execute("SET session_replication_role = replica")
                            self.assertEqual(conn.execute("SELECT outcome FROM canonical.idempotency WHERE log_position = %s",
                                                          (self.position,)).fetchall(), [("committed",)])
                            self.assertEqual(conn.execute(change, (self.position,)).rowcount, 1)
                with mock.patch.object(restore, "replay", seen):
                    opened = self.acknowledged(out, damage)
                self.assertEqual(found[0]["conditions"], {self.position: name})
                self.assertEqual((opened["unresolved_entries"], opened["contained_scopes"]),
                                 ([self.position], [self.ids["scope"]]))
                c, _, log, ops = self.opened(out)
                self.assertNotIn(self.position, log.resolved())
                for _ in range(2):                                      # and after an ordinary start
                    self.assertEqual(ops.resolve_unresolved(), [(self.position, "restore_unresolved")])
                    self.assertEqual(ops.contained, {self.ids["scope"]: self.position})
                    with self.assertRaises(UpmsError) as refused:
                        ops.run(**self.request)
                    self.assertEqual(refused.exception.code, "restore_unresolved")
                    ops = LoggedOperations(c, log, restore.handlers(self.tenant))


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class SuppressionReplay(RestoreCase):
    def test_p81_a_suppression_holds_over_a_completed_change_and_a_restore(self):
        """Core §6.6, D4 §§12.4 and 14.2 (F-CC-02): neither the log's replay nor a restore lifts a suppression."""
        caller, proactive = authz.Caller(self.owner), authz.Caller(self.owner, None, "proactive")
        ops = LoggedOperations(self.committer, self.log,
                               restore.handlers(self.tenant, committer=self.committer, store=self.store))

        def note():
            revision = capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                      scope=self.ids["scope"], text=b"plain secret other text").result["revision_id"]
            act(self.committer, "suppress", revision)
            return revision

        def act(committer, operation, revision):
            done = lifecycle.set_suppression(committer, caller, operation, new_id(), {"target_revision": revision})
            self.assertEqual(done.outcome, "committed", done.result)

        def change(kind, revision, request):
            args = ({"target_revision": revision, "replacement": "mended text"} if kind == "correction" else
                    {"event_revision": revision, "remove_spans": [{"byte_start": 0, "byte_end": 5}]})
            result = ops.run(principal=self.owner, request_id=request, operation=kind, args=args)
            self.assertEqual(result.outcome, "committed", result.result)
            return result.result["revision_id"]

        def surfaced(dsn, revisions):
            with reads.read_snapshot(dsn) as conn:
                return authz.readable_revisions(conn, proactive, revisions)

        before, changed = {}, {}
        for kind in ("correction", "redaction"):
            first, request = note(), new_id()
            # The change is in the log when the service stops, and is completed from there.
            with mock.patch.object(ops.committer, "commit_bound", side_effect=Crash("before_canonical")):
                with self.assertRaises(Crash):
                    change(kind, first, request)
            changed[kind] = change(kind, first, request)
            ensure_published(self.committer, self.store, changed[kind])
            before[kind] = note()
        self.assertEqual(surfaced(self.core_dsn, list(changed.values())), set())
        path = self.archive_cls()
        missing = [change(kind, revision, new_id()) for kind, revision in before.items()]     # after the cut
        plain = capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                               scope=self.ids["scope"], text=b"not put away").result["revision_id"]
        self.assertEqual(surfaced(self.core_dsn, [plain, *missing]), {plain})
        out = self.restore(path, surviving=self.log.local.raw(), in_place=True)
        committer = self.opened(out)[0]
        asked = [*changed.values(), *before.values(), *missing]
        self.assertEqual(surfaced(out["core"], asked), set())
        for revision in changed.values():
            act(committer, "lift_suppression", revision)
        self.assertEqual(surfaced(out["core"], asked), set(changed.values()))


class RedactionGap(RestoreCase):
    def test_rp64_the_owner_learns_of_a_text_cleaned_twice_or_after_a_correction(self):
        """F-RP64-02, W-42(b): the last replacement is on record, and the entitled history names its loss."""
        ops = LoggedOperations(self.committer, self.log,
                               restore.handlers(self.tenant, committer=self.committer, store=self.store))

        def note():
            return capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                  scope=self.ids["scope"], text=b"plain secret other text").result["revision_id"]

        def run(operation, args):
            result = ops.run(principal=self.owner, request_id=new_id(), operation=operation, args=args)
            self.assertEqual(result.outcome, "committed", result.result)
            return result.result["revision_id"]

        def redact(revision, end):
            return run("redaction", {"event_revision": revision, "remove_spans": [{"byte_start": 0, "byte_end": end}]})

        twice, corrected = note(), note()
        path = self.archive_cls()
        last = redact(redact(twice, 5), 3)
        cleaned = redact(run("correction", {"target_revision": corrected, "replacement": "corrected secret text"}), 5)
        out = self.restore(path, surviving=self.log.local.raw(), in_place=True)
        (gaps, identity), = self.q(out["core"], "SELECT replacements_not_recovered, restore_id FROM canonical.restore_record")
        self.assertEqual({gap["ref"] for gap in gaps}, {last, cleaned})
        committer = self.opened(out)[0]
        caller = authz.Caller(self.owner, None, "inspection")
        with psycopg.connect(out["core"], autocommit=True) as conn:
            for name, revision in (("cleaned twice", twice), ("corrected, then cleaned", corrected)):
                with self.subTest(name):
                    logical, = conn.execute("SELECT logical_id FROM canonical.record WHERE revision_id = %s",
                                            (revision,)).fetchone()
                    rows = history._revisions(conn, committer, None, caller, logical, "index")
                    self.assertEqual([control.get("replacement") for row, *_ in rows for control in row["controls"]],
                                     [f"cleaned text not recovered at restore {identity}"])

    def test_p64_T04_W42b_selected_cuts_and_effective_removals(self):
        scope = self.ids["scope"]
        raw = "Aésecret🙂Z".encode()
        original = capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                  scope=scope, text=raw).result["revision_id"]
        restricted_source = capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                           scope=scope, text=raw).result["revision_id"]
        ops = LoggedOperations(self.committer, self.log,
                               restore.handlers(self.tenant, committer=self.committer, store=self.store))

        def redact(revision, start, end):
            result = ops.run(principal=self.owner, request_id=new_id(), operation="redaction",
                             args={"event_revision": revision, "remove_spans": [{"byte_start": start, "byte_end": end}]})
            self.assertEqual(result.outcome, "committed")
            ops.handlers["redaction"].finish(result)
            ref, control = result.result["revision_id"], result.result["control_id"]
            operation, = [e for e in self.log.entries() if control in e.body.get("allocated_ids", ())]
            self.assertEqual(self.log.resolved()[operation.position].body["kind"], "commit")
            return {"position": operation.position, "ref": ref, "control": control}

        older = self.archive_cls()
        with mock.patch.object(ops.handlers["redaction"], "apply_live", side_effect=UpmsError("revision_conflict")):
            void = ops.run(principal=self.owner, request_id=new_id(), operation="redaction",
                           args={"event_revision": original, "remove_spans": [{"byte_start": 3, "byte_end": 9}]})
        self.assertEqual(void.outcome, "void")
        through_void = self.local_log.raw()
        first = None

        def after_snapshot(point):
            nonlocal first
            if point == "archive.after_snapshot":
                first = redact(original, 3, 9)

        a1, = self.writer(hook=after_snapshot).run()
        self.assertEqual(a1.state, "current")
        before = os.path.join(self.target["locator"]["path"], a1.name)
        clean = self.archive_cls()
        proven = self.local_log.raw()
        validated = self.validated(before)
        archived = rl.authenticated_prefix(LOG_KEY, rl.read_frames(Path(validated.part("log/log.bin")).read_bytes())[0])
        self.assertIn(("commit", first["position"]), [(e.body["kind"], e.body.get("decides")) for e in archived])
        self.assertIn(f"payloads/{first['ref']}", self.validated(clean).manifest["parts"])

        def compare(out, expected, missing=()):
            missing = list(missing)
            self.assertEqual(self.q(out["core"], "SELECT missing_references, replacements_not_recovered"
                                                " FROM canonical.restore_record"), [(missing, expected)])
            self.assertEqual(out["missing_references"], missing)
            self.assertNotIn("replacements_not_recovered", out)

        restored = self.restore(clean, surviving=proven, in_place=True)
        self.assertEqual(restored["proof"], "proven")
        compare(restored, [])
        committer, _, _, _ = self.opened(restored)
        with (contextlib.closing(ObjectStore(restore.Places(restored["data"]).objects)) as store,
              reads.read_snapshot(restored["core"]) as conn):
            target = reads.target(conn, authz.Caller(self.owner), self.tenant, first["ref"])
            self.assertEqual(reads._text(committer, store, target), "Aé🙂Z".encode())
            self.assertTrue(store.remove(first["ref"]))
            self.assertEqual(reads.target(conn, authz.Caller(self.owner), self.tenant, first["ref"]), target)
            with self.assertRaises(UpmsError) as unavailable:
                reads._text(committer, store, target)
            self.assertEqual(unavailable.exception.code, "payload_unavailable")
        compare(restored, [])

        with mock.patch.object(archive, "validate", wraps=archive.validate) as read_archive:
            restored = self.restore(before, surviving=proven, in_place=True)
            self.assertEqual([call.args[0] for call in read_archive.call_args_list], [before])
        self.assertEqual(restored["proof"], "proven")
        self.assertEqual(self.q(restored["core"], "SELECT 1 FROM canonical.record WHERE revision_id = %s",
                                (first["ref"],)), [], "the unselected archive supplied the replacement")
        compare(restored, [first])
        with contextlib.closing(ObjectStore(restore.Places(restored["data"]).objects)) as store:
            self.assertFalse(store.exists(original))
        compare(self.restore(older), [])
        compare(self.restore(older, surviving=through_void, in_place=True), [])
        empty_destination = self.restore(before)
        self.assertEqual(empty_destination["proof"], "unproven_acknowledged")
        compare(empty_destination, [first])

        preview = deletion.preview(self.committer, authz.Caller(self.owner), scope, new_id(),
                                   {"targets": [first["ref"]]}, reissue_request=new_id(), reissue_bulk=True)
        self.assertTrue(self.committer.open_result(self.committer._connection(), preview.result_id)["preview"]["bulk"])
        schedule = ops.run(principal=self.owner, request_id=new_id(), operation="deletion_schedule",
                           args={"preview_id": preview.result_id, "scope_id": scope})
        self.assertEqual(schedule.outcome, "committed")
        compare(self.restore(before, surviving=self.local_log.raw(), in_place=True), [first])

        second = redact(first["ref"], 3, 7)
        prior = {"position": second["position"], "ref": first["ref"]}
        compare(self.restore(before, surviving=self.local_log.raw(), in_place=True), [second], [prior])

        preview = deletion.preview(self.committer, authz.Caller(self.owner), scope, new_id(),
                                   {"targets": [second["ref"]]})
        self.assertFalse(self.committer.open_result(self.committer._connection(), preview.result_id)["preview"]["bulk"])
        barrier = ops.run(principal=self.owner, request_id=new_id(), operation="deletion_barrier",
                          args={"preview_id": preview.result_id, "scope_id": scope})
        self.assertEqual(barrier.outcome, "committed")
        compare(self.restore(before, surviving=self.local_log.raw(), in_place=True), [], [prior])

        restricted = redact(restricted_source, 3, 9)
        tagged = ops.run(principal=self.owner, request_id=new_id(), operation="restriction_tag",
                         args={"target": restricted["ref"], "tag": "fixture-private"})
        self.assertEqual(tagged.outcome, "committed")
        position, = [e.position for e in self.log.entries()
                     if e.body.get("replayable_state", {}).get("tag") == "fixture-private"]
        compare(self.restore(before, surviving=self.local_log.raw(), in_place=True),
                [dict(restricted, restriction_tags=["fixture-private"])],
                [prior, {"position": position, "ref": restricted["ref"]}])


class ReissuedDeletionAnswer(unittest.TestCase):
    def test_p39r_a_reissued_deletion_that_stops_says_what_stands(self):
        """A missing result receipt still waits for its fence and does not enter sealing."""
        result = CommitResult(7, "committed", {"deletion_id": "d", "status": "requested"}, True, "r")
        lost = CommitResult(7, "committed", {"result_missing_since_restore": "x"}, True, "r")
        ops = mock.Mock()
        state = {"deletion_id": "d", "principal": "p", "actor_session": "s"}
        with mock.patch.multiple(restore.deletion, finish=mock.DEFAULT, seal_pending_receipt=mock.DEFAULT) as steps:
            steps["finish"].side_effect = UpmsError("barrier_deadline_failed")
            with self.assertRaises(UpmsError) as blocked:
                restore._finish_reissue(ops, "deletion_barrier", lost, state)
            self.assertEqual(blocked.exception.to_dict(), {"error": "barrier_deadline_failed"})
            steps["seal_pending_receipt"].assert_not_called()
            steps["finish"].side_effect = None
            self.assertIs(restore._finish_reissue(ops, "deletion_barrier", lost, state), lost)
            steps["seal_pending_receipt"].assert_not_called()
            self.assertIs(restore._finish_reissue(ops, "deletion_barrier", result, state, request_id="child"), result)
            steps["seal_pending_receipt"].assert_called_once_with(
                ops, "r", caller=restore.authz.Caller("p", "s"), request_id="child")


class InventoryUnresolved(RestoreCase):
    """F-R6S-02: a backup run while an inventory transition is restore-unresolved."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.path = cls.archive_cls()
        real = cls.committer.commit_bound

        def crash(**kw):
            if kw["operation"] == "archive_copy":
                raise Crash("before_commit")
            return real(**kw)
        with mock.patch.object(cls.committer, "commit_bound", side_effect=crash):
            try:
                cls.writer(cls).run()
            except Crash:
                pass
        cls.position = cls.log.head
        cls.surviving = cls.local_log.raw()

    def test_no_backup_run_touches_targets_or_copies_while_a_transition_is_unresolved(self):
        out = self.restore(self.path, surviving=self.surviving, in_place=True)
        c, kms, log, ops = self.opened(out)
        self.assertIn(self.position, ops.unresolved)
        listing = sorted(os.listdir(self.target["locator"]["path"]))
        rows = self.q(out["core"], "SELECT backup_id, state, attempt FROM canonical.backup_inventory ORDER BY backup_id")
        head = log.head
        store = ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)
        staging = os.path.join(out["data"], "staging")
        os.mkdir(staging, 0o700)
        w = backup.Writer(ops=ops, store=store, kms=kms, log_key=LOG_KEY, instance=self.instance,
                          data_dir=out["data"], staging_root=staging, pg_bin=PG_BIN,
                          recovery_principal=self.recovery, prefix_deadline_s=0.5)
        with self.assertRaises(UpmsError) as e:
            w.run()
        self.assertEqual(e.exception.code, "restore_unresolved")
        self.assertEqual(sorted(os.listdir(self.target["locator"]["path"])), listing)
        self.assertEqual(self.q(out["core"], "SELECT backup_id, state, attempt FROM canonical.backup_inventory"
                                             " ORDER BY backup_id"), rows)
        self.assertEqual(log.head, head)
