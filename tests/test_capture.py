"""Capture by direct entry (D4 §8.1, §8.2, §8.4; evidence C-1, T10 a and c, S-5)."""
from __future__ import annotations

import os
import stat
import tempfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Barrier
from types import SimpleNamespace
from unittest.mock import patch

import psycopg
from psycopg.types.json import Jsonb

from upms import capture, crypto
from upms.capture import ClassRun, capture_direct
from upms.errors import UpmsError
from upms.ids import new_id
from upms.objectstore import ObjectStore

from .base import TenantCase


class Capture(TenantCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.store = ObjectStore(os.path.join(tempfile.mkdtemp(prefix="upmsobj"), "objects"))

    def cap(self, text: bytes, rid: str | None = None, **kw):
        return capture_direct(self.committer, self.store, principal=self.ids["owner"],
                              request_id=rid or new_id(), scope=self.ids["scope"], text=text, **kw)

    def staged_count(self):
        return len(os.listdir(self.store.staging))

    def test_capture_stores_sealed_payload_spans_and_frame(self):
        text = "Recovery log 先写，然后提交。 Then we acknowledge the commit.".encode()
        modes = [ClassRun(0, 13, "A"), ClassRun(13, len(text), "R")]
        r = self.cap(text, input_modes=modes)
        self.assertEqual(r.outcome, "committed")
        rev = r.result["revision_id"]
        spans = self.sql("SELECT byte_start, byte_end, source_class, language FROM canonical.span"
                         " WHERE revision_id = %s ORDER BY span_no", (rev,))
        self.assertEqual(spans[0][0], 0)
        self.assertEqual(spans[-1][1], len(text))
        self.assertTrue(all(a[1] == b[0] for a, b in zip(spans, spans[1:])))   # disjoint, covering
        self.assertIn(13, [s[0] for s in spans])                                # split at the class mark
        self.assertEqual({s[2] for s in spans}, {"A", "R"})
        self.assertIn("zh", {s[3] for s in spans})
        classes = self.sql("SELECT source_classes FROM canonical.record WHERE revision_id = %s", (rev,))
        self.assertEqual(classes, [(["A", "R"],)])
        # The payload is read through the store's own interface from durable metadata only (F-I3-05).
        ref, size = self.sql("SELECT payload_ref, payload_bytes FROM canonical.event WHERE revision_id = %s",
                             (rev,))[0]
        unit, digest, _run = ref.split(":")
        sealed = self.store.get(unit, digest)
        self.assertNotIn(text, sealed)
        k = self.sql("SELECT key_id, key_version, wrapped_key, scope_key_ref FROM canonical.key_inventory"
                     " WHERE subject_ref = %s", (rev,))[0]
        key = self.committer.unwrap(k[0], k[1], rev, bytes(k[2]), k[3])
        self.assertEqual(crypto.open_sealed(key, self.tenant, rev, "payload", sealed), text)
        self.assertEqual(size, len(text))
        # The language tags are a recorded processing output, with an attempt committed before it.
        self.assertEqual(self.sql("SELECT processing_kind, outcome FROM canonical.processing"
                                  " WHERE output_ref = %s", (rev,)), [("language_tags", "completed")])
        self.assertEqual(self.sql(
            "SELECT p.outcome FROM canonical.processing p JOIN canonical.processing o"
            " ON o.input_manifest_ref = p.input_manifest_ref WHERE o.output_ref = %s AND p.output_ref IS NULL",
            (rev,)), [("uncertain",)])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.context_frame WHERE revision_id = %s",
                                  (rev,)), [(1,)])

    def test_no_plaintext_in_canonical_tables(self):                       # S-5
        marker = "PLAINTEXT" + new_id()
        self.cap(f"note with {marker} inside".encode())
        with psycopg.connect(self.super_dsn) as c:
            tables = [r[0] for r in c.execute(
                "SELECT tablename FROM pg_tables WHERE schemaname = 'canonical'")]
            for t in tables:
                dump = c.execute(f"SELECT coalesce(string_agg(x::text, '|'), '') FROM canonical.{t} x").fetchone()[0]
                self.assertNotIn(marker, dump, t)

    def test_limits_refuse_before_storage(self):                           # C-1
        before = self.staged_count()
        cases = [(b"x" * ((1 << 20) + 1), "capture_rejected", {"reason": "too_large"}),
                 (b"\xff\xfe bad", "capture_rejected", {"reason": "invalid_utf8"}),
                 (b"key:\n-----BEGIN OPENSSH PRIVATE KEY-----\nabc", "never_store_match",
                  {"category": "private_key_block"}),
                 (b"token AKIAABCDEFGHIJKLMNOP here", "never_store_match", {"category": "aws_access_key_id"})]
        for text, code, fields in cases:
            with self.subTest(code=code, fields=fields):
                rid = new_id()
                r = self.cap(text, rid)
                self.assertEqual((r.outcome, r.result), ("void", {"error": code, **fields}))
                self.assertEqual(self.cap(text, rid).result, r.result)       # stored: a retry replays it
        self.assertEqual(self.staged_count(), before)

    def test_a_token_beside_a_letter_of_another_script_is_recognized(self):      # D4 §8.2 step 2
        """Chinese and Japanese text has no spaces, and an underscore often joins a token to its name."""
        before = self.staged_count()
        tokens = {"aws_access_key_id": "AKIAABCDEFGHIJKLMNOP", "github_token": "ghp_" + "a1" * 18,
                  "slack_token": "xoxb-1234567890", "openai_style_secret_key": "sk-" + "a1" * 16}
        for category, token in tokens.items():
            for text in ("密钥是{}。", "密钥是{}请保存", "キー{}です", "ключ{}ключ", "KEY_{}", "{}_old", "({})"):
                with self.subTest(category=category, text=text):
                    self.assertEqual(self.cap(text.format(token).encode()).result,
                                     {"error": "never_store_match", "category": category})
            with self.subTest(category=category, text="a longer word"):
                self.assertEqual(self.cap(f"mask{token}".encode()).outcome, "committed")
        self.assertEqual(self.staged_count(), before)

    def test_quota(self):
        with self.room(10):
            self.assertEqual(self.cap(b"0123456789").outcome, "committed")
            self.assertEqual(self.cap(b"x").result, {"error": "quota_exceeded"})

    @contextmanager
    def room(self, size):
        """The scope's quota leaves ``size`` bytes."""
        scope = self.ids["scope"]
        used = self.sql("SELECT coalesce(sum(e.payload_bytes), 0) FROM canonical.event e JOIN canonical.record r"
                        " ON r.revision_id = e.revision_id WHERE r.home_scope = %s", (scope,))[0][0]
        self.sql("INSERT INTO canonical.scope_config (scope_id, revision_no, tenant_id, commit_position,"
                 " committed_at, eligible_processors, narrative_language, quota_bytes, default_session_grant)"
                 " SELECT scope_id, revision_no + 1, tenant_id, commit_position, committed_at,"
                 " eligible_processors, narrative_language, %s, default_session_grant"
                 " FROM canonical.scope_config WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1",
                 (used + size, scope))
        try:
            yield
        finally:
            self.sql("DELETE FROM canonical.scope_config WHERE scope_id = %s AND revision_no ="
                     " (SELECT max(revision_no) FROM canonical.scope_config WHERE scope_id = %s)", (scope, scope))

    def test_quota_is_the_scopes_own_whatever_another_scope_holds(self):   # D4 §8.2 step 3: "the scope's quota"
        model = self.cap(b"a row to copy").result["revision_id"]
        elsewhere = new_id()
        with psycopg.connect(self.super_dsn, autocommit=True) as c:
            c.execute("SET session_replication_role = replica")            # a scope with events and nothing else
            for table, changed in (("record", {"home_scope": "elsewhere"}), ("event", {"payload_bytes": 1 << 40})):
                c.execute(f"INSERT INTO canonical.{table} SELECT (jsonb_populate_record(t, %s)).* FROM canonical.{table} t"
                          " WHERE revision_id = %s", (Jsonb({"revision_id": elsewhere, **changed}), model))
            try:
                with self.room(10):
                    self.assertEqual(self.cap(b"0123456789").outcome, "committed")
                    self.assertEqual(self.cap(b"x").result, {"error": "quota_exceeded"})
            finally:
                for table in ("event", "record"):
                    c.execute(f"DELETE FROM canonical.{table} WHERE revision_id = %s", (elsewhere,))

    def test_quota_holds_for_captures_that_pass_the_first_check_together(self):    # D4 §16: before acknowledgement
        both = Barrier(2, timeout=60)
        with self.room(15), patch.object(self.store, "stage", side_effect=self.store.stage) as stage:
            staged = self.store.stage.side_effect
            stage.side_effect = lambda *args: (both.wait(), staged(*args))[1]
            with ThreadPoolExecutor(2) as pool:
                outcomes = list(pool.map(self.cap, (b"first ten.", b"second ten")))
        self.assertEqual(sorted(r.outcome for r in outcomes), ["committed", "void"])
        self.assertIn({"error": "quota_exceeded"}, [r.result for r in outcomes])

    def test_quota_reads_no_record_of_an_event_while_there_is_room(self):          # annex R13: bounded work
        with psycopg.connect(self.core_dsn, autocommit=True) as c:
            statements = []
            capture._quota(SimpleNamespace(execute=lambda *args: (statements.append(args), c.execute(*args))[1]),
                           self.ids["scope"], 1)
        self.assertEqual([query for query, _ in statements if "canonical.record" in query], [])

    def test_same_request_is_one_event(self):                              # T10 (a)
        rid, before = new_id(), self.sql("SELECT count(*) FROM canonical.event")[0][0]
        a = self.cap(b"once", rid)
        b = self.cap(b"once", rid)
        self.assertTrue(b.replayed)
        self.assertEqual(a.result, b.result)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.event")[0][0], before + 1)

    def test_ingestion_identity(self):                                     # T10 (c)
        mid = "msg-" + new_id()
        a = self.cap(b"original bytes", source_message_id=mid)
        same = self.cap(b"original bytes", source_message_id=mid)
        self.assertEqual(same.result, {"revision_id": a.result["revision_id"], "existing": True})
        other = self.cap(b"different bytes", source_message_id=mid)
        self.assertEqual(other.result, {"error": "capture_rejected", "reason": "ingestion_identity_conflict"})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.event WHERE source_message_id = %s",
                                  (mid,)), [(1,)])

    def test_declarations(self):
        a = self.cap(b"first")
        ok = self.cap(b"second", declarations=[{"kind": "referent", "mention": "first",
                                                "referent_ref": a.result["revision_id"]}])
        self.assertEqual(ok.outcome, "committed")
        bad = self.cap(b"third", declarations=[{"kind": "referent", "mention": "x",
                                                "referent_ref": "no-such-record"}])
        self.assertEqual(bad.result, {"error": "declaration_referent_unreadable"})

    def test_input_mode_marks_must_cover(self):
        r = self.cap(b"abcdef", input_modes=[ClassRun(0, 3, "A")])
        self.assertEqual(r.result, {"error": "capture_rejected", "reason": "input_mode_marks"})
        r = self.cap("日本".encode(), input_modes=[ClassRun(0, 1, "A"), ClassRun(1, 6, "R")])
        self.assertEqual(r.result, {"error": "capture_rejected", "reason": "input_mode_marks"})

    def test_other_owner_cannot_capture_into_scope(self):
        r = capture_direct(self.committer, self.store, principal=self.ids["services"]["cli"],
                           request_id=new_id(), scope=self.ids["scope"], text=b"x")
        self.assertEqual(r.result, {"error": "not_found_or_unauthorized"})
        with self.assertRaises(UpmsError):
            raise UpmsError(r.result["error"])


class CaptureRepairs(TenantCase):
    """Discriminating tests for the third review's capture findings."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.store = ObjectStore(os.path.join(tempfile.mkdtemp(prefix="upmsobj"), "objects"))

    def cap(self, text: bytes, rid: str | None = None, scope: str | None = None, **kw):
        return capture_direct(self.committer, self.store, principal=self.ids["owner"],
                              request_id=rid or new_id(), scope=scope or self.ids["scope"], text=text, **kw)

    @contextmanager
    def refused_by_the_disk(self):
        """D4 §8.2 (F-B33-05): the capture is not acknowledged, and says that its text cannot be written now."""
        with self.assertRaises(UpmsError) as refused:
            yield
        self.assertEqual(refused.exception.to_dict(), {"error": "payload_unavailable", "reason": "payload_io"})

    def perms(self, rights):
        n = self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                     (self.ids["scope"],))[0][0] + 1
        self.sql("INSERT INTO canonical.permission_revision (scope_id, revision_no, tenant_id, commit_position,"
                 " committed_at, entries) VALUES (%s, %s, %s, 1, now(), %s)",
                 (self.ids["scope"], n, self.tenant, f'[{{"who": "owner", "rights": "{rights}"}}]'))
        return n

    def unperm(self, n):
        self.sql("DELETE FROM canonical.permission_revision WHERE scope_id = %s AND revision_no = %s",
                 (self.ids["scope"], n))

    def test_f04_replay_completes_an_unpublished_payload(self):
        from unittest import mock
        rid = new_id()
        with mock.patch.object(ObjectStore, "publish", side_effect=OSError("disk")):
            with self.refused_by_the_disk():
                self.cap(b"committed but not published", rid)
        unit, digest, _ = self.sql("SELECT payload_ref FROM canonical.event ORDER BY commit_position DESC"
                                   " LIMIT 1")[0][0].split(":")
        self.assertFalse(self.store.exists(unit))
        r = self.cap(b"committed but not published", rid)          # same-process retry
        self.assertTrue(r.replayed)
        self.assertTrue(self.store.get(unit, digest))

    def test_p42r2_initial_staging_io_is_a_retryable_payload_refusal(self):
        from unittest import mock

        rid = new_id()
        with mock.patch.object(self.store, "stage", side_effect=OSError(5, "synthetic")), self.refused_by_the_disk():
            self.cap(b"disk staging fixture", rid)
        self.assertEqual(self.cap(b"disk staging fixture", rid).outcome, "committed")

    def test_f04_unrecoverable_payload_is_not_acknowledged(self):
        from unittest import mock
        rid = new_id()
        with mock.patch.object(ObjectStore, "publish", side_effect=OSError("disk")):
            with self.refused_by_the_disk():
                self.cap(b"lost staging", rid)
        for name in os.listdir(self.store.staging):
            os.unlink(os.path.join(self.store.staging, name))
        with self.assertRaises(UpmsError) as e:
            self.cap(b"lost staging", rid)
        self.assertEqual(e.exception.code, "payload_unavailable")

    def test_i4_03_full_quota_replay_still_publishes(self):
        from unittest import mock
        scope, rid = self.ids["scope"], new_id()
        used = self.sql("SELECT coalesce(sum(e.payload_bytes), 0) FROM canonical.event e JOIN canonical.record r"
                        " ON r.revision_id = e.revision_id WHERE r.home_scope = %s", (scope,))[0][0]
        text = b"exactly fills the quota"
        self.sql("INSERT INTO canonical.scope_config (scope_id, revision_no, tenant_id, commit_position,"
                 " committed_at, eligible_processors, narrative_language, quota_bytes, default_session_grant)"
                 " SELECT scope_id, revision_no + 1, tenant_id, commit_position, committed_at,"
                 " eligible_processors, narrative_language, %s, default_session_grant"
                 " FROM canonical.scope_config WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1",
                 (used + len(text), scope))
        try:
            with mock.patch.object(ObjectStore, "publish", side_effect=OSError("disk")):
                with self.refused_by_the_disk():
                    self.cap(text, rid)
            # The quota is now full. The same request is still at work when this one first looks for it.
            stored, looks = self.committer.stored, []

            def first_look_early(*args, **options):
                looks.append(args)
                return None if len(looks) == 1 else stored(*args, **options)

            with mock.patch.object(self.committer, "stored", first_look_early):
                r = self.cap(text, rid)
            self.assertTrue(r.replayed)
            unit, digest, _ = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s",
                                       (r.result["revision_id"],))[0][0].split(":")
            self.assertTrue(self.store.get(unit, digest))
        finally:
            self.sql("DELETE FROM canonical.scope_config WHERE scope_id = %s AND revision_no ="
                     " (SELECT max(revision_no) FROM canonical.scope_config WHERE scope_id = %s)", (scope, scope))

    def test_i4_04_retry_establishes_durability_not_just_readability(self):
        from unittest import mock
        rid, real_fsync, state = new_id(), os.fsync, {"failed": False}

        def fail_after_link(fd):
            # The first sync of a shard directory holding committed objects: the one after the link.
            if not state["failed"] and stat.S_ISDIR(os.fstat(fd).st_mode) \
                    and any(len(n) == 26 for n in os.listdir(fd)):
                state["failed"] = True
                raise OSError("shard fsync failed")
            return real_fsync(fd)

        with mock.patch("upms.objectstore.os.fsync", side_effect=fail_after_link):
            with self.refused_by_the_disk():
                self.cap(b"linked but not synced", rid)
        self.assertTrue(state["failed"])
        inodes = []
        with mock.patch("upms.objectstore.os.fsync",
                        side_effect=lambda fd: (inodes.append(os.fstat(fd).st_ino), real_fsync(fd))):
            r = self.cap(b"linked but not synced", rid)
        unit = r.result["revision_id"]
        committed = os.stat(self.store._committed_path(unit))
        self.assertIn(committed.st_ino, inodes)                        # the object itself
        self.assertIn(os.stat(os.path.dirname(self.store._committed_path(unit))).st_ino, inodes)
        self.assertIn(os.stat(self.store.objects).st_ino, inodes)      # and the parent of its shard

    def test_i4_08_replay_with_deleted_result_content_returns_the_receipt(self):
        rid = new_id()
        r = self.cap(b"result content will be deleted", rid)
        self.sql("UPDATE canonical.result_record SET sealed = NULL WHERE result_id = %s", (r.result_id,))
        again = self.cap(b"result content will be deleted", rid)
        self.assertEqual(again.result, {"outcome": "committed", "result_content_deleted": r.result_id})

    def test_i5_06_ineligible_language_processor_receives_nothing(self):
        from unittest import mock
        scope = self.ids["scope"]
        self.sql("INSERT INTO canonical.scope_config (scope_id, revision_no, tenant_id, commit_position,"
                 " committed_at, eligible_processors, narrative_language, quota_bytes, default_session_grant)"
                 " SELECT scope_id, revision_no + 1, tenant_id, commit_position, committed_at,"
                 " '[]'::jsonb, narrative_language, quota_bytes, default_session_grant"
                 " FROM canonical.scope_config WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (scope,))
        try:
            with mock.patch("upms.capture.spans_for") as tagger, mock.patch("upms.lang.tag") as tag:
                r = self.cap(b"The recovery log is written first.")
            tagger.assert_not_called()
            tag.assert_not_called()
            self.assertEqual(r.result["language_tags"], "processor_ineligible")
            self.assertEqual(self.sql("SELECT DISTINCT language FROM canonical.span WHERE revision_id = %s",
                                      (r.result["revision_id"],)), [("und",)])
        finally:
            self.sql("DELETE FROM canonical.scope_config WHERE scope_id = %s AND revision_no ="
                     " (SELECT max(revision_no) FROM canonical.scope_config WHERE scope_id = %s)", (scope, scope))

    def test_i6_05_exclusion_after_preflight_is_honoured(self):
        from unittest import mock
        import upms.capture as cap_module
        scope, real, calls = self.ids["scope"], cap_module._language_processor_eligible, []

        def eligible_then_excluded(conn, sc):
            out = real(conn, sc)
            if not calls:                                 # the preflight; then the exclusion commits
                calls.append(1)
                self.sql("INSERT INTO canonical.scope_config (scope_id, revision_no, tenant_id, commit_position,"
                         " committed_at, eligible_processors, narrative_language, quota_bytes,"
                         " default_session_grant) SELECT scope_id, revision_no + 1, tenant_id, commit_position,"
                         " committed_at, '[]'::jsonb, narrative_language, quota_bytes, default_session_grant"
                         " FROM canonical.scope_config WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1",
                         (sc,))
            return out

        try:
            with mock.patch.object(cap_module, "_language_processor_eligible", side_effect=eligible_then_excluded), \
                    mock.patch("upms.capture.spans_for") as tagger:
                r = self.cap(b"The recovery log is written first.")
            tagger.assert_not_called()
            self.assertEqual(r.result["language_tags"], "processor_ineligible")
        finally:
            self.sql("DELETE FROM canonical.scope_config WHERE scope_id = %s AND revision_no ="
                     " (SELECT max(revision_no) FROM canonical.scope_config WHERE scope_id = %s)", (scope, scope))

    def test_i7_02_another_tenants_owner_and_scope_are_refused(self):
        from unittest import mock
        from .base import second_tenant
        b = second_tenant(self.core_dsn)
        try:
            manifests = self.sql("SELECT count(*) FROM canonical.input_manifest")[0][0]
            with mock.patch("upms.capture.spans_for") as tagger:
                r = capture_direct(self.committer, self.store, principal=b["owner"], request_id=new_id(),
                                   scope=b["scope"], text=b"cross-tenant")
            tagger.assert_not_called()
            self.assertEqual(r.result, {"error": "not_found_or_unauthorized"})
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.input_manifest")[0][0], manifests)
        finally:
            b["committer"].close()

    def test_i5_07_processing_output_carries_m(self):
        r = self.cap(b"typed text only", input_modes=[ClassRun(0, 15, "A")])
        rev = r.result["revision_id"]
        self.assertEqual(self.sql("SELECT source_classes FROM canonical.record WHERE revision_id = %s",
                                  (rev,)), [(["A"],)])                           # the event keeps A
        self.assertEqual(self.sql("SELECT r.source_classes FROM canonical.record r JOIN canonical.processing p"
                                  " ON p.revision_id = r.revision_id WHERE p.output_ref = %s", (rev,)),
                         [(["A", "M"],)])

    def test_f05_no_plaintext_digest_is_stored(self):
        import hashlib
        text = b"approved"
        self.cap(text, source_message_id="m-" + new_id())
        guess = hashlib.sha256(text).hexdigest()
        with psycopg.connect(self.super_dsn) as c:
            dump = c.execute("SELECT string_agg(row_to_json(e)::text, '|') FROM canonical.event e").fetchone()[0]
        self.assertNotIn(guess, dump)
        self.assertNotIn(hashlib.sha256(text).digest().hex(), dump)

    def test_f06_revoked_write_refuses_direct_entry(self):
        n = self.perms("r---")
        try:
            r = self.cap(b"no write right")
            self.assertEqual(r.result, {"error": "forbidden"})
        finally:
            self.unperm(n)

    def test_f07_unreadable_referents_are_refused(self):
        a = self.cap(b"first").result["revision_id"]
        self.sql("UPDATE canonical.record SET restriction_tags = '{embargo}' WHERE revision_id = %s", (a,))
        r = self.cap(b"second", declarations=[{"kind": "referent", "mention": "x", "referent_ref": a}])
        self.assertEqual(r.result, {"error": "declaration_referent_unreadable"})
        b = self.cap(b"third").result["revision_id"]
        self.sql("INSERT INTO canonical.tombstone (tenant_id, logical_or_revision_id, commit_position, committed_at,"
                 " unit_kind, deleted_at, request_id) VALUES (%s, %s, 1, now(), 'event', now(), 'r')",
                 (self.tenant, b))
        r = self.cap(b"fourth", declarations=[{"kind": "referent", "mention": "y", "referent_ref": b}])
        self.assertEqual(r.result, {"error": "declaration_referent_unreadable"})

    def test_f09_refusal_for_an_absent_scope_is_stored(self):
        rid = new_id()
        r = self.cap(b"somewhere", rid, scope=new_id())
        self.assertEqual((r.outcome, r.result), ("void", {"error": "not_found_or_unauthorized"}))
        self.assertIsNotNone(r.result_id)
        with self.assertRaises(UpmsError) as e:
            self.cap(b"somewhere", rid)                              # changed arguments, same request
        self.assertEqual(e.exception.code, "idempotency_conflict")

    def test_f10_duplicate_delivery_at_full_quota(self):
        scope = self.ids["scope"]
        mid = "m-" + new_id()
        first = self.cap(b"at quota", source_message_id=mid)
        used = self.sql("SELECT coalesce(sum(e.payload_bytes), 0) FROM canonical.event e JOIN canonical.record r"
                        " ON r.revision_id = e.revision_id WHERE r.home_scope = %s", (scope,))[0][0]
        self.sql("INSERT INTO canonical.scope_config (scope_id, revision_no, tenant_id, commit_position,"
                 " committed_at, eligible_processors, narrative_language, quota_bytes, default_session_grant)"
                 " SELECT scope_id, revision_no + 1, tenant_id, commit_position, committed_at,"
                 " eligible_processors, narrative_language, %s, default_session_grant"
                 " FROM canonical.scope_config WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1",
                 (used, scope))
        try:
            same = self.cap(b"at quota", source_message_id=mid)
            self.assertEqual(same.result, {"revision_id": first.result["revision_id"], "existing": True})
            other = self.cap(b"different!", source_message_id=mid)
            self.assertEqual(other.result, {"error": "capture_rejected", "reason": "ingestion_identity_conflict"})
        finally:
            self.sql("DELETE FROM canonical.scope_config WHERE scope_id = %s AND revision_no ="
                     " (SELECT max(revision_no) FROM canonical.scope_config WHERE scope_id = %s)", (scope, scope))

    def test_f13_manifest_commits_before_the_processor_runs(self):
        from unittest import mock
        before = self.sql("SELECT count(*) FROM canonical.input_manifest")[0][0]
        with mock.patch("upms.capture.spans_for", side_effect=RuntimeError("tagger crashed")):
            with self.assertRaises(RuntimeError):
                self.cap(b"crash during tagging")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.input_manifest")[0][0], before + 1)
        self.assertEqual(self.sql("SELECT outcome FROM canonical.processing ORDER BY commit_position DESC LIMIT 1"),
                         [("uncertain",)])
