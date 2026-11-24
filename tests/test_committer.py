"""The fenced committer, idempotency, result records, epochs and outbox (D4 §6; evidence T10)."""
from __future__ import annotations

import time

import psycopg
from cryptography.exceptions import InvalidTag

from upms import crypto
from upms.committer import Committer, CommitterBusy
from upms.errors import UpmsError
from upms.ids import new_id

from .base import TenantCase


def ref(committer, principal: str, rid: str) -> bytes:
    """The keyed request reference the idempotency row is keyed by (reading I-13)."""
    return bytes.fromhex(committer.binding(principal, rid, "any", {})["request_ref"])


def allow(txn) -> None:
    """Authorization phase for tests whose principal holds the right."""


def write_note(txn, *, owner: str, scope: str, marker: str) -> dict:
    """A minimal event write: record, event and a sealed context frame."""
    rev = new_id()
    txn.insert("record", {"revision_id": rev, "logical_id": new_id(), "kind": "event",
                          "home_scope": scope, "owner": owner, "schema_version": 1,
                          "source_classes": ["A"]})
    txn.insert("event", {"revision_id": rev, "channel": "direct_entry", "witness_principal": owner,
                         "source_namespace": "test", "observed_at": txn.committed_at,
                         "observed_precision": "exact", "payload_ref": "obj/" + rev,
                         "payload_bytes": len(marker), "declarations_state": "not_required"})
    txn.insert("context_frame", {"revision_id": rev, "session_unknown": True,
                                 "sealed": txn.seal(rev, scope, "context_frame",
                                                    {"speaker": marker})})
    txn.advance_epoch(scope)
    txn.outbox("event_committed", [rev])
    return {"revision_id": rev, "echo": marker}


class Commits(TenantCase):
    def note(self, request_id: str, marker: str, *, principal: str | None = None):
        owner, scope = self.ids["owner"], self.ids["scope"]
        return self.committer.commit(
            principal=principal or owner, request_id=request_id, operation="capture_direct",
            authorize=allow, logical_args={"text": marker}, result_scope=scope,
            apply=lambda t: write_note(t, owner=owner, scope=scope, marker=marker))

    def count(self, table: str) -> int:
        return self.sql(f"SELECT count(*) FROM canonical.{table}")[0][0]

    def test_positions_strictly_increase(self):
        a = self.note(new_id(), "one")
        b = self.note(new_id(), "two")
        self.assertGreater(b.position, a.position)
        rows = self.sql("SELECT commit_position FROM canonical.event WHERE revision_id = ANY(%s)",
                        ([a.result["revision_id"], b.result["revision_id"]],))
        self.assertEqual(sorted(r[0] for r in rows), [a.position, b.position])

    def test_same_request_returns_first_result(self):          # T10 (a)
        rid, before = new_id(), self.count("event")
        first = self.note(rid, "same")
        again = self.note(rid, "same")
        self.assertEqual(self.count("event"), before + 1)
        self.assertTrue(again.replayed)
        self.assertEqual(again.result, first.result)
        self.assertEqual(again.result_id, first.result_id)

    def test_same_request_other_arguments_conflicts(self):     # T10 (b)
        rid = new_id()
        self.note(rid, "original")
        before = self.count("event")
        with self.assertRaises(UpmsError) as e:
            self.note(rid, "different")
        self.assertEqual(e.exception.code, "idempotency_conflict")
        self.assertEqual(self.count("event"), before)

    def test_epoch_and_outbox_in_the_same_commit(self):
        scope = self.ids["scope"]
        e0 = self.sql("SELECT evidence_epoch FROM canonical.epoch WHERE scope_id = %s", (scope,))[0][0]
        r = self.note(new_id(), "epoch")
        e1, pos = self.sql("SELECT evidence_epoch, commit_position FROM canonical.epoch"
                           " WHERE scope_id = %s", (scope,))[0]
        self.assertEqual((e1, pos), (e0 + 1, r.position))
        out = self.sql("SELECT event_kind, refs FROM canonical.outbox WHERE commit_position = %s",
                       (r.position,))
        self.assertEqual(out, [("event_committed", [r.result["revision_id"]])])

    def test_refusal_rolls_back_and_is_stored_void(self):
        owner, scope = self.ids["owner"], self.ids["scope"]
        rid, before, outbox = new_id(), self.count("event"), self.count("outbox")

        def refuse(t):
            write_note(t, owner=owner, scope=scope, marker="refused")
            raise UpmsError("revision_conflict", current_revision="r-current")

        r = self.committer.commit(principal=owner, request_id=rid, operation="correct",
                                  authorize=allow, logical_args={"x": 1}, result_scope=scope, apply=refuse)
        self.assertEqual((r.outcome, r.result["error"]), ("void", "revision_conflict"))
        self.assertEqual((self.count("event"), self.count("outbox")), (before, outbox))
        again = self.committer.commit(principal=owner, request_id=rid, operation="correct",
                                      authorize=allow, logical_args={"x": 1}, result_scope=scope, apply=refuse)
        self.assertTrue(again.replayed)
        self.assertEqual(again.result, {"error": "revision_conflict", "current_revision": "r-current"})
        self.assertEqual(self.sql("SELECT outcome, error_code FROM canonical.result_record"
                                  " WHERE result_id = %s", (r.result_id,)),
                         [("void", "revision_conflict")])

    def test_unrecorded_error_leaves_retry_open(self):
        owner, scope = self.ids["owner"], self.ids["scope"]
        rid = new_id()

        def unavailable(t):
            raise UpmsError("replica_unavailable")

        with self.assertRaises(UpmsError):
            self.committer.commit(principal=owner, request_id=rid, operation="capture_direct",
                                  authorize=allow, logical_args={"text": "later"}, result_scope=scope, apply=unavailable)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.idempotency WHERE request_ref = %s",
                                  (ref(self.committer, owner, rid),))[0][0], 0)
        self.assertEqual(self.note(rid, "later").outcome, "committed")

    def test_protected_values_sealed(self):                    # S-5, for these tables
        marker = "PLAINTEXT-" + new_id()
        r = self.note(new_id(), marker)
        dump = self.sql("SELECT string_agg(t::text, '|') FROM ("
                        " SELECT row_to_json(c)::text t FROM canonical.context_frame c"
                        " UNION ALL SELECT row_to_json(r)::text FROM canonical.result_record r) x")[0][0]
        self.assertNotIn(marker, dump)
        self.assertNotIn(marker.encode().hex(), dump)
        # The result record opens to the original, with its unit and purpose bound.
        sealed = bytes(self.sql("SELECT sealed FROM canonical.context_frame WHERE revision_id = %s",
                                (r.result["revision_id"],))[0][0])
        with psycopg.connect(self.core_dsn) as c:
            self.assertEqual(self.committer.open_result(c, r.result_id)["echo"], marker)
            k = c.execute("SELECT key_id, key_version, wrapped_key, scope_key_ref"
                          " FROM canonical.key_inventory WHERE subject_ref = %s",
                          (r.result["revision_id"],)).fetchone()
        key = self.committer.unwrap(k[0], k[1], r.result["revision_id"], bytes(k[2]), k[3])
        self.assertIn(marker, crypto.open_sealed(key, self.tenant, r.result["revision_id"],
                                                 "context_frame", sealed).decode())
        with self.assertRaises(InvalidTag):
            crypto.open_sealed(key, self.tenant, r.result_id, "context_frame", sealed)

    def test_one_live_key_per_unit(self):
        rows = self.sql("SELECT subject_ref, count(*) FROM canonical.key_inventory"
                        " WHERE state = 'live' GROUP BY 1 HAVING count(*) > 1")
        self.assertEqual(rows, [])

    def test_replay_with_kms_down_reports_payload_unavailable(self):
        rid = new_id()
        self.note(rid, "kms")
        self.committer.key_cache = crypto.KeyCache()
        self.kms.available = False
        try:
            with self.assertRaises(UpmsError) as e:
                self.note(rid, "kms")
            self.assertEqual((e.exception.code, e.exception.fields), ("payload_unavailable", {"reason": "kms"}))
        finally:
            self.kms.available = True


class Fencing(TenantCase):                                       # T10 (e)
    def test_live_lease_blocks_second_committer(self):
        other = Committer(self.core_dsn, self.tenant, self.kms, self.request_key)
        with self.assertRaises(CommitterBusy):
            other.acquire()

    def test_takeover_after_expiry_fences_first(self):
        owner, scope = self.ids["owner"], self.ids["scope"]
        first = Committer(self.core_dsn, self.tenant, self.kms, self.request_key, lease_seconds=1)
        self.committer.close()                 # the class committer steps aside
        first.acquire()
        time.sleep(1.2)                        # first's lease expires without renewal
        second = Committer(self.core_dsn, self.tenant, self.kms, self.request_key)
        gen = second.acquire()
        self.assertEqual(gen, first.generation + 1)
        before = self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                          (self.tenant,))[0][0]
        with self.assertRaises(UpmsError) as e:
            first.commit(principal=owner, request_id=new_id(), operation="capture_direct",
                         authorize=allow, logical_args={"text": "stale"}, result_scope=scope,
                         apply=lambda t: write_note(t, owner=owner, scope=scope, marker="stale"))
        self.assertEqual(e.exception.code, "fenced")
        after = self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                         (self.tenant,))[0][0]
        self.assertEqual(after, before)
        ok = second.commit(principal=owner, request_id=new_id(), operation="capture_direct",
                           authorize=allow, logical_args={"text": "fresh"}, result_scope=scope,
                           apply=lambda t: write_note(t, owner=owner, scope=scope, marker="fresh"))
        self.assertEqual(ok.outcome, "committed")
        first.close()
        type(self).committer = second


class KeyCacheBounds(TenantCase):
    def test_ttl_and_barrier_drop(self):
        now = [0.0]
        cache = crypto.KeyCache(clock=lambda: now[0])
        calls = []

        def unwrap():
            calls.append(1)
            return b"k" * 32

        cache.get("k1", 1, "unit-a", unwrap)
        now[0] = 59.9
        cache.get("k1", 1, "unit-a", unwrap)
        self.assertEqual(len(calls), 1)
        now[0] = 60.0                                  # at 60 s the copy may no longer be used
        cache.get("k1", 1, "unit-a", unwrap)
        self.assertEqual(len(calls), 2)
        cache.drop_subject("unit-a")                   # a barrier on the unit
        cache.get("k1", 1, "unit-a", unwrap)
        self.assertEqual(len(calls), 3)


class ReviewRepairs(TenantCase):
    """Discriminating tests for the findings of the increment 1 review (F-I1-01 to F-I1-09)."""

    def commit(self, rid, *, authorize=allow, apply=None, args=None, result_id=None):
        owner, scope = self.ids["owner"], self.ids["scope"]
        return self.committer.commit(
            principal=owner, request_id=rid, operation="capture_direct",
            logical_args=args if args is not None else {"text": rid}, result_scope=scope,
            authorize=authorize, result_id=result_id,
            apply=apply or (lambda t: write_note(t, owner=owner, scope=scope, marker=rid)))

    def test_f01_no_unkeyed_argument_digest(self):
        from upms import canonical
        text = "one of two guessable texts"
        rid = new_id()
        self.commit(rid, args={"text": text})
        r_ref = ref(self.committer, self.ids["owner"], rid)
        stored = bytes(self.sql("SELECT request_digest FROM canonical.idempotency WHERE request_ref = %s",
                                (r_ref,))[0][0])
        guess = canonical.argument_digest("capture_direct", {"text": text})
        self.assertNotEqual(stored, guess)
        dump = self.sql("SELECT string_agg(encode(request_digest, 'hex'), '|') FROM canonical.idempotency")[0][0]
        self.assertNotIn(guess.hex(), dump)
        # The stored value depends on the tenant's key, not on the arguments alone.
        from upms.committer import request_digest
        self.assertEqual(stored, request_digest(self.request_key, r_ref, guess))
        self.assertNotEqual(stored, request_digest(b"x" * 32, r_ref, guess))
        # Nor is the plaintext request_id stored: the row is keyed by the keyed reference.
        dump = self.sql("SELECT string_agg(row_to_json(i)::text, '|') FROM canonical.idempotency i")[0][0]
        self.assertNotIn(rid, dump)

    def test_f02_unwrap_overlapping_a_barrier_is_redone(self):
        cache = crypto.KeyCache()
        calls = []

        def unwrap():
            calls.append(len(calls))
            if len(calls) == 1:
                cache.drop_subject("unit-a")         # a barrier lands during the first unwrap
                return b"old" * 11 + b"o"
            return b"new" * 11 + b"n"

        key = cache.get("k", 1, "unit-a", unwrap)
        self.assertEqual((key[:3], len(calls)), (b"new", 2))
        self.assertEqual(cache.get("k", 1, "unit-a", lambda: self.fail("cached")), key)

    def test_f02_transaction_copy_expires(self):
        now = [0.0]
        owner, scope = self.ids["owner"], self.ids["scope"]
        rid = new_id()
        self.commit(rid)                                          # creates a unit key
        rev = self.sql("SELECT revision_id FROM canonical.event ORDER BY commit_position DESC LIMIT 1")[0][0]
        saved = self.committer.key_cache
        self.committer.key_cache = crypto.KeyCache(clock=lambda: now[0])

        def reuse_after_expiry(t):
            t.unit_key(rev, scope)                                # unwrap at time 0
            self.kms.available = False                            # the KMS revokes access
            now[0] = 61.0
            t.unit_key(rev, scope)                                # must not reuse the 0 s copy
            return {}

        try:
            with self.assertRaises(UpmsError) as e:
                self.commit(new_id(), apply=reuse_after_expiry)
            self.assertEqual(e.exception.code, "payload_unavailable")
        finally:
            self.kms.available = True
            self.committer.key_cache = saved

    def test_f03_runtime_role_checks_schema(self):
        from upms.db import migrate
        with psycopg.connect(self.core_dsn) as c:
            migrate.require_current(c)                            # as upms_core
        self.sql("INSERT INTO upms_migration.record (version, name, digest, state)"
                 " VALUES (99, 'future', 'x', 'applied')")
        try:
            with self.assertRaises(UpmsError) as e:
                Committer(self.core_dsn, self.tenant, self.kms, self.request_key).acquire()
            self.assertEqual(e.exception.code, "schema_unsupported")
        finally:
            self.sql("DELETE FROM upms_migration.record WHERE version = 99")

    def test_f04_replay_is_authorized_first(self):
        rid, ran = new_id(), []
        first = self.commit(rid)

        def withdrawn(t):
            ran.append(1)
            raise UpmsError("forbidden")

        with self.assertRaises(UpmsError) as e:
            self.commit(rid, authorize=withdrawn)
        self.assertEqual((e.exception.code, ran), ("forbidden", [1]))
        again = self.commit(rid)                                  # the stored result is untouched
        self.assertEqual((again.replayed, again.result), (True, first.result))

    def test_f04_new_request_refused_by_authorization_is_void(self):
        r = self.commit(new_id(), authorize=lambda t: (_ for _ in ()).throw(UpmsError("forbidden")))
        self.assertEqual((r.outcome, r.result), ("void", {"error": "forbidden"}))

    def test_f05_preallocated_result_identity(self):
        rid_ok, rid_void = new_id(), new_id()
        ok = self.commit(new_id(), result_id=rid_ok)
        self.assertEqual(ok.result_id, rid_ok)

        def refuse(t):
            raise UpmsError("revision_conflict")

        void = self.commit(new_id(), apply=refuse, result_id=rid_void)
        self.assertEqual((void.outcome, void.result_id), ("void", rid_void))
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.result_record WHERE result_id IN (%s, %s)",
                                  (rid_ok, rid_void))[0][0], 2)

    def test_f06_pending_and_unknown_outcomes_are_not_stored(self):
        for code in ("barrier_deadline_failed", "recovery_log_unavailable", "replica_unavailable",
                     "disk_reserve", "payload_unavailable"):
            with self.subTest(code=code):
                rid = new_id()

                def pending(t, code=code):
                    raise UpmsError(code)

                with self.assertRaises(UpmsError):
                    self.commit(rid, apply=pending)
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.idempotency WHERE request_ref = %s",
                                          (ref(self.committer, self.ids["owner"], rid),))[0][0], 0)
                self.assertEqual(self.commit(rid).outcome, "committed")   # the retry can complete

    def test_f09_deleted_result_content_keeps_its_receipt(self):
        rid = new_id()

        def refuse(t):
            raise UpmsError("preview_changed", fresh_preview="protected preview text")

        r = self.commit(rid, apply=refuse)
        self.sql("UPDATE canonical.result_record SET sealed = NULL WHERE result_id = %s", (r.result_id,))
        again = self.commit(rid, apply=refuse)
        self.assertEqual(again.result, {"outcome": "void", "error": "preview_changed",
                                        "result_content_deleted": r.result_id})


class RecordKinds(TenantCase):
    """Every record kind of §5.3 has its common record row and its subtype row (F-I1-07)."""

    def test_each_kind_constructs(self):
        owner, scope = self.ids["owner"], self.ids["scope"]
        made = {}

        def build(t):
            def rec(kind):
                rev = new_id()
                t.insert("record", {"revision_id": rev, "logical_id": rev, "kind": kind,
                                    "home_scope": scope, "owner": owner, "schema_version": 1,
                                    "source_classes": ["A"]})
                made[kind] = rev
                return rev
            ev = write_note(t, owner=owner, scope=scope, marker="kinds")["revision_id"]
            made["event"] = ev
            t.insert("span", {"revision_id": ev, "span_no": 0, "byte_start": 0, "byte_end": 5,
                              "source_class": "A", "language": "en"})
            t.insert("rendering", {"revision_id": rec("rendering"), "of_revision": ev, "of_span": 0,
                                   "sealed": t.seal(made["rendering"], scope, "rendering", {})})
            key_id = new_id()          # a coordination key must name a registry entry (13a)
            t.insert("key_registry_entry", {"key_id": key_id, "revision_id": rec("key_registry_entry"),
                                            "scope": scope, "identifier_hmac": b"h" * 16,
                                            "sealed": t.seal(made["key_registry_entry"], scope, "k", {})})
            t.insert("coordination", {"revision_id": rec("coordination"), "coord_kind": "blocker",
                                      "key_ref": key_id, "author": owner, "scope": scope, "status": "open",
                                      "sealed": t.seal(made["coordination"], scope, "coordination", {})})
            t.insert("control", {"revision_id": rec("control"), "control_kind": "suppression",
                                 "target_refs": [ev], "state": "applied"})
            m = new_id()
            t.insert("input_manifest", {"manifest_id": m, "processor_identity": "lingua",
                                        "input_revisions": [ev], "versions": {}, "snapshot_position": 1,
                                        "input_coverage": {}})
            t.insert("processing", {"revision_id": rec("processing"), "processing_kind": "language_tags",
                                    "invoker": owner, "input_manifest_ref": m, "program_version": "1",
                                    "configuration_ref": "c", "outcome": "completed",
                                    "started_at": t.committed_at})
            t.insert("release", {"release_id": rec("release"), "principal": owner,
                                 "operation": "recall", "released_revisions": [ev]})
            return {}

        self.committer.commit(principal=owner, request_id=new_id(), operation="test_kinds",
                              logical_args={}, result_scope=scope, authorize=allow, apply=build)
        kinds = dict(self.sql("SELECT kind, count(*) FROM canonical.record WHERE revision_id = ANY(%s)"
                              " GROUP BY kind", (list(made.values()),)))
        self.assertEqual(set(kinds), {"event", "rendering", "coordination", "key_registry_entry",
                                      "control", "processing", "release"})

    def test_release_needs_its_record_row(self):
        with self.assertRaises(psycopg.errors.ForeignKeyViolation):
            self.sql("INSERT INTO canonical.release (release_id, tenant_id, commit_position, committed_at,"
                     " principal, operation) VALUES ('orphan', %s, 1, now(), 'p', 'recall')", (self.tenant,))
