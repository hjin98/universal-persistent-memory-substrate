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
            logical_args={"text": marker}, result_scope=scope,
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
                                  logical_args={"x": 1}, result_scope=scope, apply=refuse)
        self.assertEqual((r.outcome, r.result["error"]), ("void", "revision_conflict"))
        self.assertEqual((self.count("event"), self.count("outbox")), (before, outbox))
        again = self.committer.commit(principal=owner, request_id=rid, operation="correct",
                                      logical_args={"x": 1}, result_scope=scope, apply=refuse)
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
                                  logical_args={"text": "later"}, result_scope=scope, apply=unavailable)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.idempotency WHERE request_id = %s",
                                  (rid,))[0][0], 0)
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
        other = Committer(self.core_dsn, self.tenant, self.kms)
        with self.assertRaises(CommitterBusy):
            other.acquire()

    def test_takeover_after_expiry_fences_first(self):
        owner, scope = self.ids["owner"], self.ids["scope"]
        first = Committer(self.core_dsn, self.tenant, self.kms, lease_seconds=1)
        self.committer.close()                 # the class committer steps aside
        first.acquire()
        time.sleep(1.2)                        # first's lease expires without renewal
        second = Committer(self.core_dsn, self.tenant, self.kms)
        gen = second.acquire()
        self.assertEqual(gen, first.generation + 1)
        before = self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                          (self.tenant,))[0][0]
        with self.assertRaises(UpmsError) as e:
            first.commit(principal=owner, request_id=new_id(), operation="capture_direct",
                         logical_args={"text": "stale"}, result_scope=scope,
                         apply=lambda t: write_note(t, owner=owner, scope=scope, marker="stale"))
        self.assertEqual(e.exception.code, "fenced")
        after = self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                         (self.tenant,))[0][0]
        self.assertEqual(after, before)
        ok = second.commit(principal=owner, request_id=new_id(), operation="capture_direct",
                           logical_args={"text": "fresh"}, result_scope=scope,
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
