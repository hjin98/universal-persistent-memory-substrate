"""Outbox consumers (D4 §6.3; evidence T10 d and f)."""
from __future__ import annotations

import psycopg

from upms.ids import new_id
from upms.outbox import Blocked, Consumer, Delivery

from .base import TenantCase
from .test_committer import allow, write_note


class Outbox(TenantCase):
    def setUp(self):
        self.sql("CREATE TABLE IF NOT EXISTS serving.effects (consumer text, outbox_position bigint,"
                 " ref text)")
        self.sql("GRANT SELECT, INSERT ON serving.effects TO upms_core")
        self.effects_before = self.count_effects()

    def count_effects(self, consumer="indexer"):
        return self.sql("SELECT count(*) FROM serving.effects WHERE consumer = %s", (consumer,))[0][0]

    def notes(self, n):
        owner, scope = self.ids["owner"], self.ids["scope"]
        for _ in range(n):
            self.committer.commit(principal=owner, request_id=new_id(), operation="capture_direct",
                                  logical_args={"n": new_id()}, result_scope=scope, authorize=allow,
                                  apply=lambda t: write_note(t, owner=owner, scope=scope, marker="o"))

    def consumer(self, name="indexer", fail_at=None):
        def handler(conn, d: Delivery):
            if fail_at is not None and d.position in fail_at:
                raise RuntimeError("indexer failure")
            conn.execute("INSERT INTO serving.effects VALUES (%s, %s, %s)", (name, d.position, d.refs[0]))
        return Consumer(self.core_dsn, self.tenant, name, handler)

    def test_duplicate_delivery_has_one_effect(self):                 # T10 (d)
        self.notes(1)
        c = self.consumer()
        c.run()
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            last = conn.execute("SELECT max(outbox_position), max(commit_position), 'event_committed'"
                                " FROM canonical.outbox WHERE tenant_id = %s", (self.tenant,)).fetchone()
            refs = conn.execute("SELECT refs FROM canonical.outbox WHERE outbox_position = %s",
                                (last[0],)).fetchone()[0]
            before = self.count_effects()
            self.assertFalse(c.deliver(conn, Delivery(last[0], last[1], last[2], refs)))
        self.assertEqual(self.count_effects(), before)
        self.assertEqual(self.sql("SELECT count(*) FROM serving.effects WHERE outbox_position = %s",
                                  (last[0],)), [(1,)])

    def test_failed_position_blocks_successors(self):                  # T10 (f)
        c = self.consumer("projection")
        c.run()                                                          # drain earlier positions
        self.notes(3)
        positions = [r[0] for r in self.sql(
            "SELECT outbox_position FROM canonical.outbox WHERE tenant_id = %s"
            " ORDER BY outbox_position DESC LIMIT 3", (self.tenant,))][::-1]
        failing = self.consumer("projection", fail_at={positions[0]})
        with self.assertRaises(Blocked) as e:
            failing.run()
        self.assertEqual(e.exception.position, positions[0])
        # Later positions are not handled while the failed one blocks them.
        self.assertEqual(self.sql("SELECT count(*) FROM serving.effects WHERE consumer = 'projection'"
                                  " AND outbox_position = ANY(%s)", (positions,)), [(0,)])
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            self.assertEqual(failing.watermark(conn), positions[0] - 1 if positions[0] > 1 else 0)
        # Recording it failed with a coverage effect unblocks the successors.
        failing.record_failed(positions[0], {"unindexed": "event", "reason": "indexer failure"})
        self.assertEqual(c.run(), 2)
        self.assertEqual(self.sql("SELECT outbox_position FROM serving.effects WHERE consumer = 'projection'"
                                  " AND outbox_position = ANY(%s) ORDER BY 1", (positions,)),
                         [(positions[1],), (positions[2],)])
        self.assertEqual(self.sql("SELECT result, coverage_effect->>'reason' FROM upms_meta.outbox_done"
                                  " WHERE outbox_position = %s AND consumer = 'projection'", (positions[0],)),
                         [("failed", "indexer failure")])

    def test_retry_after_failure_succeeds_in_order(self):
        c = self.consumer("purge")
        c.run()
        self.notes(2)
        first = self.sql("SELECT min(outbox_position) FROM canonical.outbox WHERE tenant_id = %s"
                         " AND outbox_position > (SELECT coalesce(max(outbox_position), 0) FROM"
                         " upms_meta.outbox_done WHERE consumer = 'purge')", (self.tenant,))[0][0]
        with self.assertRaises(Blocked):
            self.consumer("purge", fail_at={first}).run()
        self.assertEqual(c.run(), 2)                                     # retried, then its successor
