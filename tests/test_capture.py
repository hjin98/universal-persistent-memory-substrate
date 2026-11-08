"""Capture by direct entry (D4 §8.1, §8.2, §8.4; evidence C-1, T10 a and c, S-5)."""
from __future__ import annotations

import os
import tempfile

import psycopg

from upms import crypto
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
        # The payload object is ciphertext that opens to the text under the unit's key.
        ref, size = self.sql("SELECT payload_ref, payload_bytes FROM canonical.event WHERE revision_id = %s",
                             (rev,))[0]
        unit, digest = ref.split(":")
        sealed = open(self.store._committed_path(unit), "rb").read()
        self.assertNotIn(text, sealed)
        k = self.sql("SELECT key_id, key_version, wrapped_key, scope_key_ref FROM canonical.key_inventory"
                     " WHERE subject_ref = %s", (rev,))[0]
        key = self.committer.unwrap(k[0], k[1], rev, bytes(k[2]), k[3])
        self.assertEqual(crypto.open_sealed(key, self.tenant, rev, "payload", sealed), text)
        self.assertEqual(size, len(text))
        # The language tags are a recorded processing output.
        self.assertEqual(self.sql("SELECT processing_kind, outcome FROM canonical.processing"
                                  " WHERE output_ref = %s", (rev,)), [("language_tags", "completed")])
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

    def test_quota(self):
        scope = self.ids["scope"]
        used = self.sql("SELECT coalesce(sum(e.payload_bytes), 0) FROM canonical.event e JOIN canonical.record r"
                        " ON r.revision_id = e.revision_id WHERE r.home_scope = %s", (scope,))[0][0]
        self.sql("INSERT INTO canonical.scope_config (scope_id, revision_no, tenant_id, commit_position,"
                 " committed_at, eligible_processors, narrative_language, quota_bytes, default_session_grant)"
                 " SELECT scope_id, revision_no + 1, tenant_id, commit_position, committed_at,"
                 " eligible_processors, narrative_language, %s, default_session_grant"
                 " FROM canonical.scope_config WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1",
                 (used + 10, scope))
        try:
            self.assertEqual(self.cap(b"0123456789").outcome, "committed")
            r = self.cap(b"x")
            self.assertEqual(r.result, {"error": "quota_exceeded"})
        finally:
            self.sql("DELETE FROM canonical.scope_config WHERE scope_id = %s AND revision_no ="
                     " (SELECT max(revision_no) FROM canonical.scope_config WHERE scope_id = %s)",
                     (scope, scope))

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
