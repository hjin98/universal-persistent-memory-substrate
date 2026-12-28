"""D4 0.74 deletion and recovery controls."""
from argparse import Namespace
from contextlib import closing, redirect_stdout
from datetime import datetime, timedelta, timezone
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import time
from unittest import TestCase, mock, skipUnless

from upms import archive, authz, backup, bootstrap, capture, cli, daemon, deletion, delivery, keys, reads, reconcile
from upms import recovery_log as rl, refsize, release, restore
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import REBUILD_QUEUE_LIMIT, table
from upms.logged import LoggedOperations

from .dbclock import InjectedClock
from . import test_archive_ops, test_coordination, test_deletion, test_replica, test_restore, test_restore_assembly
from .test_backup import Crash, FixtureWriter, PG_BIN
from .test_daemon import UNIX
from .test_recovery_log import Unavailable, cut_back
from .test_restore_assembly import released


class PartWireTests(TestCase):
    def test_Q4_1_part_order_digest_and_corruption(self):
        from .test_recovery_log import op

        with TemporaryDirectory() as root, mock.patch.object(rl, "INLINE_OPERATION_BYTES", 4096), \
                mock.patch.object(rl, "PART_BYTES", 2048):
            key = b"A" * 32
            log = rl.RecoveryLog(key, rl.FileLogCopy(str(Path(root) / "log")), None)
            body = op()
            body["result_id"] = new_id()
            body["replayable_state"] = {"refs": [new_id() for _ in range(400)]}
            between = []

            def interleave(_):
                if not between:
                    between.append(log.append(op()).position)

            compact = log.prepare_operation(body, interleave)
            end = log.append(compact)
            self.assertEqual(log.entries()[-1].body["replayable_state"], body["replayable_state"])
            positions = compact["state_parts"]["positions"]
            self.assertGreater(len(positions), 2)
            self.assertLess(positions[0], between[0])
            self.assertLess(between[0], positions[1])
            self.assertTrue(all(len(e.framed) <= rl.MAX_ENTRY_BYTES for e in log.entries()))
            frames = log.local.frames()
            for manifest in ({**compact["state_parts"], "positions": positions[::-1]},
                             {**compact["state_parts"], "positions": positions[:-1]},
                             {**compact["state_parts"], "digest": "0" * 64}):
                bad = rl.frame(key, {**end.body, "state_parts": manifest})
                with self.assertRaises(restore.DamagedLog):
                    restore._prove(key, b"", b"".join(frames[:-1]) + bad.framed)
            self.assertEqual(len(restore._prove(key, b"", b"".join(frames[:-1])).frames),
                             end.position - 1)

    @skipUnless(UNIX, "requires local log-copy socket")
    def test_Q4_1_replica_parts_durable_before_owner_entry(self):
        from .test_recovery_log import op
        from upms.replica_log import LogClient

        with TemporaryDirectory() as root, mock.patch.object(rl, "INLINE_OPERATION_BYTES", 4096), \
                mock.patch.object(rl, "PART_BYTES", 2048):
            key = b"B" * 32
            local = rl.FileLogCopy(str(Path(root) / "local"))
            service = test_replica.Service(root)
            service.start()
            try:
                secondary = Unavailable(LogClient(service.endpoint))
                log = rl.RecoveryLog(key, local, secondary)
                body = {**op(), "result_id": new_id(), "replayable_state": {"refs": [new_id() for _ in range(400)]}}
                with self.assertRaises(rl.CopyUnavailable):
                    log.prepare_operation(body, lambda _: None)
                self.assertEqual([entry.body["kind"] for entry in log.entries()], [rl.PART_KIND])
                self.assertEqual(secondary.frames(), [])
                secondary.up = True
                compact = log.prepare_operation(body, lambda _: None)
                self.assertEqual(secondary.frames(), local.frames())
                self.assertIn(1, compact["state_parts"]["positions"])
                log.append(compact)
                self.assertEqual(secondary.frames(), local.frames())
            finally:
                service.stop()


@skipUnless(PG_BIN, "requires PostgreSQL")
class LargeDeletion(InjectedClock, test_deletion.DeletionFixture):
    def test_BULK1_T84_Q4_1_whole_scope_one_barrier_over_envelope(self):
        count = 100_000
        scope = self.ids["scope"]
        owner = self.ids["owner"]

        def seed(txn):
            # Materialize canonical event identities and metadata with one set insert.
            txn.conn.execute(
                """WITH seeded AS (
                  INSERT INTO canonical.record (tenant_id, revision_id, logical_id, home_scope,
                      kind, owner, commit_position, committed_at, schema_version, source_classes)
                  SELECT %s, ref, ref, %s, 'event', %s, %s, %s, 1, ARRAY['A']
                  FROM (SELECT repeat('z', 20) || translate(lpad(i::text, 6, '0'), '0189', 'abcd') AS ref
                        FROM generate_series(0, %s - 1) AS i) ids
                  RETURNING revision_id, tenant_id, commit_position, committed_at
                )
                INSERT INTO canonical.event (revision_id, tenant_id, commit_position, committed_at,
                      channel, witness_principal, source_namespace, observed_at, observed_precision,
                      payload_ref, payload_bytes, declarations_state)
                SELECT revision_id, tenant_id, commit_position, committed_at, 'direct_entry', %s,
                      'fixture', committed_at, 'exact', revision_id || ':' || repeat('0', 64)
                      || ':' || repeat('a', 26), 0, 'not_required'
                FROM seeded""",
                (txn.tenant_id, scope, owner, txn.position, txn.committed_at, count, owner))

        self.inst.committer.internal(seed)
        token, items, pages = self.preview({"scope": scope})
        self.assertEqual(len(items), count)
        self.assertGreater(pages, 1)
        result = self.envelope(self.confirm(token))
        self.assertIsNone(result["error"])
        self.assertEqual(result["result"]["status"], "scheduled")
        identity = result["result"]["deletion_id"]
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone"), [(0,)])
        self.at(datetime.fromisoformat(result["result"]["execute_at"]) + timedelta(seconds=1))
        self.inst.purge._execute(identity)
        self.assertEqual(self.sql(
            "SELECT count(*), count(DISTINCT commit_position), count(DISTINCT request_id)"
            " FROM canonical.tombstone"), [(count, 1, 1)])
        log = self.inst.logged.log
        barrier, = [entry for entry in log.entries() if entry.body["kind"] == "deletion_barrier"]
        self.assertGreater(barrier.body["state_parts"]["count"], 2)
        self.assertEqual(len(barrier.body["replayable_state"]["units"]), count)
        self.assertEqual(log.resolved()[barrier.position].body["kind"], "commit")
        self.assertTrue(all(len(e.framed) <= rl.MAX_ENTRY_BYTES for e in log.entries()))

    def test_Q4_6_B13_saturated_rebuild_starts_nothing(self):
        scope = self.ids["scope"]
        fixtures = [new_id() for _ in range(REBUILD_QUEUE_LIMIT)]
        queue = table("E1", "rebuild")
        self.sql(f"INSERT INTO {queue} (tenant_id, scope_id, request_id) SELECT %s, %s, unnest(%s::text[])",
                 (self.tenant, scope, fixtures))
        self.addCleanup(self.sql, f"DELETE FROM {queue} WHERE request_id = ANY(%s)", (fixtures,))
        before = self.sql("SELECT count(*) FROM canonical.processing")
        result = self.call(self.connection("cli"), "rebuild", request_id=new_id(), tier="E1")
        self.assertEqual(result, {"id": 7, "error": "processing_deferred", "reason": "queue_saturated"})
        self.assertEqual(self.sql(f"SELECT count(*) FROM {queue}"), [(REBUILD_QUEUE_LIMIT,)])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.processing"), before)


@skipUnless(PG_BIN, "requires PostgreSQL")
class SmallDeletionControls(test_deletion.DeletionFixture):
    decision = test_coordination.DecisionIntegrity.decision
    record_decision = test_coordination.DecisionIntegrity.record_decision

    def test_T84_preview_displays_decision_basis_and_keeps_it(self):
        target = self.direct("Synthetic basis")
        decision = self.record_decision(self.decision([target]))["result"]["revision_id"]
        token, items, _ = self.preview([target])
        self.assertIn({"effect": "decision_basis", "revision_id": decision, "kind_or_label": "input deleted"}, items)
        receipt = self.envelope(self.confirm(token))["result"]
        self.finish_purge(receipt["deletion_id"])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.coordination WHERE revision_id = %s", (decision,)),
                         [(1,)])

    def test_Q4_6_B7_capture_between_quota_check_and_reservation(self):
        from upms import lifecycle

        scope = self.ids["scope"]
        reference = self.direct("Synthetic correction subject")
        (original,), = self.sql("SELECT quota_bytes FROM canonical.scope_config WHERE scope_id = %s", (scope,))
        quota = ("UPDATE canonical.scope_config SET quota_bytes = %s WHERE scope_id = %s")
        self.addCleanup(self.sql, quota, (original, scope))
        used, = self.sql("SELECT sum(payload_bytes) FROM canonical.event")[0]
        self.sql(quota, (used + 4, scope))
        stage = lifecycle.Barrier.stage

        def fill(handler, prepared):
            # This save passed its check before the correction came; a later one would wait for it (D-221).
            with mock.patch.object(self.inst.committer, "barrier_pending", return_value=False):
                other = capture.capture_direct(self.inst.committer, self.inst.store, principal=self.ids["owner"],
                                               request_id=new_id(), scope=scope, text=b"Next")
            self.assertEqual(other.outcome, "committed")
            return stage(handler, prepared)

        head = self.inst.logged.log.head
        with mock.patch.object(lifecycle.Barrier, "stage", autospec=True, side_effect=fill):
            reply = self.mutate("correct", reference, replacement="Edit", conn=self.connection("cli"))
        self.assertEqual(reply["error"], {"error": "quota_exceeded"})
        self.assertEqual(self.inst.logged.log.head, head)
        self.assertTrue(self.inst.store.exists(reference))


def revise_grant_while_stopped(core_dsn, cfg, session, scope, **rights):
    """The fixture that Amendment 6 point 6 (D-216) permits for Q4-1 (c) and for no other branch: upmsd is
    stopped, its deletion entry is durable, and a later revision changes the session's effective grant.
    The committer gives it a commit position and time of its own; the recovery log is not touched."""
    committer, _, _, _ = restore.instance(core_dsn, cfg.data_dir, cfg.tenant, cfg=cfg)
    try:
        committer.internal(lambda txn: txn.insert("session_grant", {
            "session_id": session, "scope_id": scope, "revision_no": 1,
            "grant_rights": {**bootstrap.DEFAULT_SESSION_GRANT, **rights}}))
    finally:
        committer.close()


class Killed(BaseException):
    """upmsd ends at this point: no handler of the product sees it."""


@skipUnless(PG_BIN, "requires PostgreSQL")
class WithdrawnRight(InjectedClock, test_deletion.DeletionFixture):
    """Q4-1 (c) as Amendment 6 point 6 (D-216) has it. This is a witness of recovery only."""

    def test_Q4_1_c_startup_decides_the_pending_entry_by_the_right_to_write_alone(self):
        self.hold(datetime(2031, 3, 1, 12, tzinfo=timezone.utc))
        self.restart()
        from .test_increment16c6a_db import CrossScope

        other, peer = CrossScope.second_scope(self)
        text = b"Synthetic unrelated restart survivor."
        receipt = capture.capture_direct(self.inst.committer, self.inst.store, principal=peer, scope=other,
                                         request_id=new_id(), text=text, input_modes=[capture.ClassRun(0, len(text), "A")])
        self.assertEqual(receipt.outcome, "committed")
        self.survivor = receipt.result["revision_id"]
        self.barriers = []
        # The twins differ in one value: whether the later grant still holds the right to write.
        for write_own, outcome in ((True, "committed"), (False, "void")):
            with self.subTest(write_own=write_own):
                self.mcp = self.session()
                refs, identity, request, position = self.killed_after_the_entry()
                before, frames = self.canonical(), self.inst.logged.log.local.raw()
                grant = self.effective_grant()
                self.assertTrue(grant["write_own"])
                self.hold(self.now() + timedelta(minutes=1))
                revise_grant_while_stopped(self.core_dsn, self.cfg, self.mcp.session_id, self.scope,
                                           write_own=write_own)
                self.assertEqual({name for name, rows in self.canonical().items() if rows != before[name]},
                                 {"session_grant"})
                self.assertEqual(self.effective_grant(), {**grant, "write_own": write_own})
                self.assertEqual(self.sql("SELECT g.commit_position = t.last_position, g.committed_at"
                                          " FROM canonical.session_grant g JOIN upms_meta.tenant t USING (tenant_id)"
                                          " WHERE session_id = %s", (self.mcp.session_id,)), [(True, self.now())])
                self.assertEqual(Path(self.cfg.local_log).read_bytes(), frames)

                self.restart()
                decision = self.assert_decided(identity, position, refs, outcome)
                if outcome == "committed":
                    self.barriers.extend((ref, identity) for ref in refs)
                head = self.inst.logged.log.head
                self.restart()                                  # decided once
                retry = self.inst.logged.run(**request)
                self.assertEqual((retry.outcome, retry.replayed, retry.result_id),
                                 (outcome, True, decision.get("result_ref") or decision["receipt"]["result_ref"]))
                self.assertEqual(self.inst.logged.log.head, head)
                self.assertEqual(self.assert_decided(identity, position, refs, outcome), decision)
                if outcome == "void":
                    self.assertEqual((decision["reason_class"], decision["receipt"]["error"], retry.result["error"]),
                                     ("preview_changed",) * 3)
                    # The controller then sees the change itself: nothing is deleted (D4 12.6).
                    self.inst.purge.tick()
                    self.assertEqual(self.sql("SELECT state, reason_class FROM canonical.deletion"
                                              " WHERE deletion_id = %s", (identity,)), [("cancelled", "preview_changed")])
                    owner = self.connection("cli")
                    for number, ref in enumerate(refs):
                        self.assertIn(f"Synthetic restart fixture {number}.",
                                      self.expand(owner, revision=ref, detail="full")["content"])

    @property
    def scope(self):
        return self.ids["scope"]

    def now(self):
        return self.sql("SELECT clock_timestamp()")[0][0]

    def effective_grant(self):
        with reads.read_snapshot(self.core_dsn) as conn:
            return authz.session_grant(conn, self.mcp.session_id, self.scope, self.ids["owner"])

    def canonical(self):
        """A digest of the rows of every canonical table."""
        return {name: self.sql(f"SELECT md5(string_agg(r::text, '|' ORDER BY r::text)) FROM canonical.{name} r")
                for name, in self.sql("SELECT tablename FROM pg_tables WHERE schemaname = 'canonical'")}

    def killed_after_the_entry(self):
        """A session deletes the whole scope. When it is due, upmsd writes the entry in parts, with another
        operation between two of them, and ends before the entry's canonical commit."""
        refs = [self.own(f"Synthetic restart fixture {number}.") for number in range(4)]
        token, items, _ = self.preview({"plan": {"scope": self.scope}}, self.mcp)
        self.assertEqual({item["revision_id"] for item in items if item["effect"] == "target"}, set(refs))
        receipt = self.envelope(self.confirm(token, self.mcp))["result"]
        self.assertEqual(receipt["status"], "scheduled")
        self.hold(datetime.fromisoformat(receipt["execute_at"]) + timedelta(seconds=1))
        ops, log, between, request = self.inst.logged, self.inst.logged.log, [], {}
        append, run = log.append, ops.run

        def between_parts(name):
            if name == "recovery_log.after_operation_part" and not between:
                between.append(self.ok(self.connection("cli"), "config_apply", request_id=new_id(),
                                       digest=self.cfg.digest)["outcome"])

        def killed_after_append(body, **options):
            entry = append(body, **options)
            if body["kind"] == "deletion_barrier":
                raise Killed
            return entry

        def observed(**fields):
            request.update(fields)
            return run(**fields)

        with mock.patch.object(rl, "INLINE_OPERATION_BYTES", 512), mock.patch.object(rl, "PART_BYTES", 256), \
                mock.patch.object(ops, "hook", between_parts), mock.patch.object(ops, "run", observed), \
                mock.patch.object(log, "append", killed_after_append), self.assertRaises(Killed):
            self.inst.purge.tick()
        self.assertEqual(between, ["committed"])
        entry = log.entry(log.head)
        self.assertEqual((entry.body["kind"], entry.body["replayable_state"]["deletion_id"]),
                         ("deletion_barrier", receipt["deletion_id"]))
        self.assertGreater(entry.body["state_parts"]["count"], 1)
        self.assertNotIn(entry.position, log.resolved())
        self.assertEqual(self.blocked(refs), (0, 0))
        self.inst.close()
        return refs, receipt["deletion_id"], request, entry.position

    def blocked(self, refs):
        """How many of ``refs`` a barrier covers, and by how many commits."""
        return self.sql("SELECT count(*), count(DISTINCT commit_position) FROM canonical.tombstone"
                        " WHERE logical_or_revision_id = ANY(%s)", (refs,))[0]

    def assert_decided(self, identity, position, refs, outcome):
        self.assertEqual(self.sql("SELECT outcome FROM canonical.idempotency WHERE log_position = %s", (position,)),
                         [(outcome,)])
        decision = self.inst.logged.log.resolved()[position].body
        self.assertEqual(decision["kind"], "commit" if outcome == "committed" else "void")
        self.assertEqual(self.blocked(refs), (len(refs), 1) if outcome == "committed" else (0, 0))
        expected = list(self.barriers)
        if outcome == "committed" and (refs[0], identity) not in expected:
            expected.extend((ref, identity) for ref in refs)
        self.assertCountEqual(self.sql("SELECT logical_or_revision_id, request_id FROM canonical.tombstone"), expected)
        self.assertIn("Synthetic unrelated restart survivor.",
                      self.expand(self.connection("cli"), revision=self.survivor, detail="full")["content"])
        self.assertEqual(self.state_of(identity) == "scheduled", outcome == "void")
        return decision


@skipUnless(PG_BIN, "requires PostgreSQL")
class RestoreParts(InjectedClock, test_restore.RestoreCase):
    def _due(self, ops, targets, *, force_due=True):
        scope = self.ids["scope"]
        caller = authz.Caller(self.owner, None, "inspection")
        draft = deletion.preview(self.committer, caller, scope, new_id(), {"targets": targets})
        page = deletion.preview_page(delivery.Delivery(self.committer, refsize.StandInTokens()), b"K" * 32,
                                     caller, scope, new_id(), "fixture", {}, "delete_preview",
                                     draft.result_id)
        release.begin_send(self.committer, page.right_id)
        release.end_send(self.committer, page.right_id)
        schedule = ops.run(principal=self.owner, request_id=new_id(), operation="deletion_schedule",
                           args={"preview_id": draft.result_id, "scope_id": scope, "actor_session": None})
        identity = schedule.result["deletion_id"]
        if force_due:
            (execute_at,), = self.sql("SELECT execute_at FROM canonical.deletion WHERE deletion_id = %s", (identity,))
            self.at(execute_at + timedelta(seconds=1))
        return {"deletion_id": identity, "actor_session": None}

    def _operations(self, log=None):
        return LoggedOperations(self.committer, log or self.log, restore.handlers(
            self.tenant, committer=self.committer, store=self.store))

    def test_Q4_1_restore_part_prefix_undecided_commit_and_corruption(self):
        path = self.archive_cls()
        ops = self._operations()
        peer = self._operations()
        args = self._due(ops, {"scope": self.ids["scope"]})
        orig = self.log.prepare_operation
        commit = self.committer.commit_bound
        interleaved = []
        scope = self.ids["scope"]
        revision, = self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                             (scope,))[0]

        def between_parts(_):
            if interleaved:
                return
            peer_result = peer.run(principal=self.owner, request_id=new_id(), operation="permission_revision",
                                   args=test_restore.perm_args(scope, revision, "rwcm"))
            self.assertEqual(peer_result.outcome, "committed")
            interleaved.append(self.log.head)

        def multipart(body, hook):
            if body["kind"] != "deletion_barrier":
                return orig(body, hook)
            with mock.patch.object(rl, "INLINE_OPERATION_BYTES", 512), mock.patch.object(rl, "PART_BYTES", 256):
                return orig(body, between_parts)

        def crash_before_barrier(**fields):
            if fields["operation"] == "deletion_barrier":
                raise Crash("before_canonical")
            return commit(**fields)

        request = new_id()
        with mock.patch.object(self.log, "prepare_operation", side_effect=multipart), \
                mock.patch.object(self.committer, "commit_bound", side_effect=crash_before_barrier):
            with self.assertRaises(Crash):
                ops.run(principal=self.owner, request_id=request, operation="deletion_barrier", args=args)
        pending_head = self.log.head
        frames = self.log.local.frames()
        pending = self.log.entries()[-1]
        parts = pending.body["state_parts"]["positions"]
        self.assertGreater(len(parts), 1)
        self.assertLess(parts[0], interleaved[0])
        self.assertLess(interleaved[0], parts[1])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone"), [(0,)])
        for head, expected in ((interleaved[0], []), (pending_head, [pending_head])):
            with self.subTest(branch=head == pending_head):
                loaded = self.restore(path, surviving=b"".join(frames[:head]), in_place=True)
                self.assertEqual(loaded["unresolved_entries"], expected)
                self.assertEqual(self.q(loaded["core"], "SELECT count(*) FROM canonical.tombstone"), [(0,)])
                self.assertEqual(self.q(loaded["core"], "SELECT max(revision_no)"
                                                       " FROM canonical.permission_revision WHERE scope_id = %s",
                                        (scope,)), [(revision + 1,)])
        ops.resolve_unresolved()
        self.assertEqual(self.log.resolved()[pending_head].body["kind"], "commit")
        self.assertTrue(ops.run(principal=self.owner, request_id=request,
                                operation="deletion_barrier", args=args).replayed)
        frames = self.log.local.frames()
        loaded = self.restore(path, surviving=b"".join(frames), in_place=True)
        self.assertEqual(self.q(loaded["core"], "SELECT count(*), count(DISTINCT commit_position)"
                                               " FROM canonical.tombstone"), [(3, 1)])
        corrupt = bytearray(frames[parts[0] - 1])
        corrupt[-1] ^= 1
        frames[parts[0] - 1] = bytes(corrupt)
        with self.assertRaises(restore.DamagedLog):
            self.restore(path, surviving=b"".join(frames), in_place=True)

    def test_Q4_1_startup_ignores_orphaned_parts_and_finishes_recorded_outcomes(self):
        for fault in ("first_part", "last_part", "torn_part", "commit_row", "void_row", "preconditions"):
            with self.subTest(fault=fault):
                scope = self.ids["scope"]
                event = capture.capture_direct(self.committer, self.store, principal=self.owner,
                                               request_id=new_id(), scope=scope, text=b"synthetic restart fixture")
                victim = event.result["revision_id"]
                (logical,), = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (victim,))
                ops = self._operations()
                earlier = self.archive_cls() if fault == "void_row" else None
                args = self._due(ops, {"scope": scope, "logical_id": logical})
                request = new_id()
                orig = self.log.prepare_operation

                peer, tagged = self._operations(), []

                def part_hook(_):
                    if fault == "first_part":
                        raise Crash("first_part")
                    if fault in ("void_row", "preconditions") and not tagged:
                        # A restriction that commits between two parts makes the precondition fail. A right
                        # that is withdrawn after the entry is branch (c), see WithdrawnRight.
                        tagged.append(peer.run(principal=self.owner, request_id=new_id(), operation="restriction_tag",
                                               args={"target": victim, "tag": "embargo"}).outcome)

                def prepare(body, hook):
                    if body["kind"] != "deletion_barrier":
                        return orig(body, hook)
                    with mock.patch.object(rl, "INLINE_OPERATION_BYTES", 256), \
                            mock.patch.object(rl, "PART_BYTES", 128):
                        result = orig(body, part_hook)
                    if fault in ("last_part", "torn_part"):
                        raise Crash(fault)
                    return result

                # The crash comes before the canonical commit or before the decision, and spares the peer.
                step = "_resolve" if fault == "preconditions" else "_decide"
                with mock.patch.object(self.log, "prepare_operation", side_effect=prepare), \
                        mock.patch.object(ops, step, side_effect=Crash(step)):
                    with self.assertRaises(Crash):
                        ops.run(principal=self.owner, request_id=request, operation="deletion_barrier", args=args)
                self.assertEqual(tagged, ["committed"] * (fault in ("void_row", "preconditions")))
                if fault == "torn_part":
                    Path(self.log.local.path).write_bytes(self.log.local.raw()[:-7])
                rl.reconcile(self.log.key, self.log.local, None)
                self.log = rl.RecoveryLog(self.log.key, self.log.local, None)
                ops = self._operations()
                type(self).log = self.log
                type(self).ops = ops
                prior = self.log.head
                resolved = ops.resolve_unresolved()
                if fault in ("commit_row", "void_row", "preconditions"):
                    expected = "committed" if fault == "commit_row" else "void"
                    self.assertEqual(resolved, [(prior, expected)])
                    self.assertEqual(ops.resolve_unresolved(), [])
                else:
                    self.assertEqual(resolved, [])
                    self.assertEqual(self.log.head, prior)
                    expected = "committed"
                with mock.patch.object(rl, "INLINE_OPERATION_BYTES", 256), mock.patch.object(rl, "PART_BYTES", 128):
                    outcome = ops.run(principal=self.owner, request_id=request, operation="deletion_barrier",
                                      args=args)
                self.assertEqual(outcome.outcome, expected)
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone"
                                          " WHERE logical_or_revision_id = %s", (victim,)),
                                 [(int(expected == "committed"),)])
                if expected == "void":
                    self.assertEqual(outcome.result["error"], "preview_changed")
                elif fault != "commit_row":
                    entry = next(e for e in self.log.entries()[prior:] if e.body["kind"] == "deletion_barrier")
                    self.assertTrue(all(p > prior for p in entry.body["state_parts"]["positions"]))
                if earlier is not None:
                    restored = self.restore(earlier, surviving=self.log.local.raw(), in_place=True)
                    self.assertEqual(self.q(restored["core"], "SELECT count(*) FROM canonical.tombstone"
                                                             " WHERE logical_or_revision_id = %s", (victim,)), [(0,)])

    def test_X12_schedule_and_cancellation_survive_restore(self):
        scope = self.ids["scope"]
        capture.capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                               scope=scope, text=b"synthetic scheduling fixture")
        path = self.archive_cls()
        ops = self._operations()
        scheduled = self._due(ops, {"scope": scope}, force_due=False)
        cancelled = self._due(ops, {"scope": scope}, force_due=False)
        ops.run(principal=self.owner, request_id=new_id(), operation="deletion_cancel", args=cancelled)
        fetch = "SELECT deletion_id, state, execute_at FROM canonical.deletion WHERE deletion_id = ANY(%s) ORDER BY 1"
        identities = ([scheduled["deletion_id"], cancelled["deletion_id"]],)
        expected = self.sql(fetch, identities)
        self.assertEqual({row[1] for row in expected}, {"scheduled", "cancelled"})
        restored = self.restore(path, surviving=self.log.local.raw(), in_place=True)
        self.assertEqual(self.q(restored["core"], fetch, identities), expected)


@skipUnless(UNIX and PG_BIN, "requires local PostgreSQL and daemon sockets")
class RepairPayloads(test_restore_assembly.ProcessFixture, TestCase):
    setUp = test_restore_assembly.ArchiveRestoreCommands.setUp
    capture = test_restore_assembly.ArchiveRestoreCommands.capture
    backup = test_restore_assembly.ArchiveRestoreCommands.backup
    preview = test_restore_assembly.ArchiveRestoreCommands.preview

    def test_Q4_3_cli_validates_before_repair_and_skips_tombstones(self):
        with self.client() as client:
            live = self.capture(client, "Retained fixture material")
            another = self.capture(client, "Another retained fixture")
            deleted = self.capture(client, "Discarded fixture material")
            redacted = self.capture(client, "Synthetic original")
            source = self.backup(client)
            token = self.preview(client, deleted)
            released(client, client.call("delete_confirm", request_id=new_id(), confirmation_token=token))
            receipt = released(client, client.call("redact", event_revision=redacted, request_id=new_id(),
                                                    remove_spans=[{"byte_start": 0, "byte_end": 9}]))
            self.assertIn("revision_id", receipt)
        kit = archive.Kit.parse(self.kit_file.read_text())
        recovery_key = self.root / "recovery-key"
        archive._write_file(str(recovery_key), kit.recovery_identity.encode())
        other = self.root / "other-kit"
        other_kit, _ = archive.generate_kit(new_id())
        archive._write_file(str(other), other_kit.dumps().encode())
        damaged = self.root / "damaged.upmsarc"
        corrupt = bytearray(source.read_bytes())
        corrupt[len(corrupt) // 2] ^= 1
        damaged.write_bytes(corrupt)

        self.stop()
        from upms.objectstore import ObjectStore

        store = ObjectStore(self.product_cfg.objects)
        self.addCleanup(store.close)
        store.remove(live)
        store.remove(another)
        store.remove(deleted)
        store.remove(redacted)
        self.start()
        self.assertFalse(store.exists(live))
        self.assertFalse(store.exists(deleted))

        def attempt(path, kit_path):
            return self.front("restore", "repair-payloads", "--archive", str(path),
                              "--kit", str(kit_path), "--recovery-key", str(recovery_key))

        for path, kit_path, refusal in ((source, other, "archive_identity_mismatch"),
                                        (damaged, self.kit_file, "archive_signature_invalid")):
            result = attempt(path, kit_path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(refusal, result.stderr)
            self.assertFalse(store.exists(live))
        (reference,), = self.sql_target("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (live,))
        unit, _, run = capture.parse_payload_ref(reference)
        self.sql_target("UPDATE canonical.event SET payload_ref = %s WHERE revision_id = %s RETURNING 1",
                        (f"{unit}:{'0' * 64}:{run}", live))
        self.stop()
        self.start()
        refusal = attempt(source, self.kit_file)
        self.assertNotEqual(refusal.returncode, 0)
        self.assertIn("archive_failed", refusal.stderr)
        self.assertFalse(store.exists(live))
        self.assertFalse(store.exists(another))
        self.sql_target("UPDATE canonical.event SET payload_ref = %s WHERE revision_id = %s RETURNING 1",
                        (reference, live))
        self.stop()
        self.start()
        self.assertEqual(self.result(attempt(source, self.kit_file)), {"repaired": 2})
        self.assertTrue(store.exists(live))
        self.assertTrue(store.exists(another))
        self.assertFalse(store.exists(deleted))
        self.assertFalse(store.exists(redacted))


@skipUnless(PG_BIN, "requires PostgreSQL")
class ContainedRepair(test_restore.RestoreCase):
    def test_Q4_3_repair_leaves_unproven_containment_in_force(self):
        from types import SimpleNamespace

        from upms import objectstore, restore_command, sessions
        from upms.objectstore import ObjectStore

        self.instance = self.tenant
        offer = backup.offer_kit(self.kms, self.tenant)
        offer.activate(self.ops, owner=self.owner, typed_code=offer.code, targets=[self.target])
        self.kit = offer.kit
        capture.capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                               scope=self.ids["scope"], text=b"Synthetic second repair candidate.")
        result, = self.writer().run()
        source = Path(self.target["locator"]["path"]) / result.name
        loaded = self.restore(str(source))
        self.assertEqual(loaded["proof"], "unproven_acknowledged")
        committer, _, log, _ = self.opened(loaded)
        conn = committer._connection()
        scope = self.ids["scope"]
        session = sessions.session_open(
            committer, owner=self.owner, transmitter=self.ids["services"]["mcp"], request_id=new_id(),
            integration_name="fixture", integration_build="1", binding="conservative").result["session_id"]
        (revision, ref), (other, other_ref) = conn.execute(
            "SELECT revision_id, payload_ref FROM canonical.event ORDER BY revision_id LIMIT 2").fetchall()
        actor = authz.Caller(self.owner, session)
        kit_path = Path(self.dir("kit")) / "kit"
        recovery_path = kit_path.with_name("recovery-key")
        archive._write_file(str(kit_path), self.kit.dumps().encode())
        archive._write_file(str(recovery_path), self.kit.recovery_identity.encode())
        cfg = SimpleNamespace(tenant=self.tenant, data_dir=loaded["data"], pg_bin=PG_BIN)
        with (closing(ObjectStore(restore.Places(loaded["data"]).objects)) as store,
              closing(ObjectStore(str(Path(self.dir("mirror")) / "objects"))) as secondary):
            path = next(Path(restore.Places(loaded["data"]).objects).rglob(revision))
            raw = path.read_bytes()
            path.chmod(0o600)
            path.write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))
            unit, digest, run = capture.parse_payload_ref(other_ref)
            now = time.time()
            store.clock = lambda: now                   # the repair comes in the same second (F-B33-05)
            staged = store.stage(run, unit, store.get(unit, digest))
            self.assertTrue(store.remove(other))
            read = objectstore._read_regular

            def reading(fd, name):                      # F-B29-04: neither the start nor the repair ends with it
                if (fd, name) == (store._staging, staged.name):
                    raise OSError(5, "input/output error")
                return read(fd, name)

            self.enterContext(mock.patch.object(objectstore, "_read_regular", reading))
            startup = capture.recover_publishes(committer, store)
            self.assertEqual(startup, {revision: ref, other: other_ref})
            instance = SimpleNamespace(cfg=cfg, committer=committer, core_conninfo=loaded["core"],
                                       store=store, repairs=capture.RepairList(startup))
            head = log.head
            with self.assertRaises(UpmsError) as before:
                authz.require(conn, actor, revision, "r")
            with mock.patch.object(committer, "replica", SimpleNamespace(active=True, mirror=secondary)):
                outcome = restore_command.repair_payloads(instance, archive_name=str(source),
                                                           kit_path=str(kit_path), recovery_key=str(recovery_path))
            self.assertEqual(outcome, {"repaired": 2})
            for payload_ref in (ref, other_ref):
                unit, digest, _ = capture.parse_payload_ref(payload_ref)
                self.assertEqual(store.get(unit, digest), secondary.get(unit, digest))
            self.assertEqual(log.head, head)
            self.assertEqual(authz.containment(conn, actor, scope), loaded["restore_id"])
            with self.assertRaises(UpmsError) as after:
                authz.require(conn, actor, revision, "r")
            self.assertEqual(before.exception.to_dict(), after.exception.to_dict())


@skipUnless(PG_BIN, "requires PostgreSQL")
class SetAsideThenRepair(test_restore.RestoreCase):
    def test_BK10_i_a_refused_reissue_writes_nothing_and_repaired_originals_are_served_and_redactable(self):
        from types import SimpleNamespace

        from upms import restore_command
        from upms.objectstore import ObjectStore

        # The kit names the tenant as its instance, as the command expects.
        self.instance = self.tenant
        offer = backup.offer_kit(self.kms, self.tenant)
        offer.activate(self.ops, owner=self.owner, typed_code=offer.code, targets=[self.target])
        self.kit = offer.kit
        scope, actor = self.ids["scope"], authz.Caller(self.owner)
        texts = ["The first synthetic original, before any change.", "The second synthetic original, before any change."]
        corrected, redacted = originals = [
            capture.capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                   scope=scope, text=text.encode()).result["revision_id"] for text in texts]
        copy, = self.writer().run()
        self.assertEqual(copy.state, "current")
        source = str(Path(self.target["locator"]["path"]) / copy.name)
        cut = self.log.head

        def reset_log():
            cut_back(self.log, cut)

        self.addCleanup(reset_log)
        ops = LoggedOperations(self.committer, self.log, restore.handlers(
            self.tenant, committer=self.committer, store=self.store))
        # Both requests reach the log and nothing more.
        asked = [("correction", {"target_revision": corrected, "replacement": "A replacement that is lost."}),
                 ("redaction", {"event_revision": redacted, "remove_spans": [{"byte_start": 0, "byte_end": 9}]})]
        positions = []
        for kind, args in asked:
            with mock.patch.object(self.committer, "commit_bound", side_effect=Crash("before_canonical")):
                with self.assertRaises(Crash):
                    ops.run(principal=self.owner, request_id=new_id(), operation=kind, args=args)
            positions.append(self.log.head)
        loaded = self.restore(source, surviving=self.log.local.raw(), in_place=True)
        self.assertEqual(loaded["unresolved_entries"], positions)
        committer, _, log, _ = self.opened(loaded)
        entry = self.entry(loaded)
        store = ObjectStore(restore.Places(loaded["data"]).objects)
        self.addCleanup(store.close)
        # The correction's text was never in the archive. The redaction's text comes from its original.
        for revision in originals:
            self.assertTrue(store.remove(revision))
        lost = capture.recover_publishes(committer, store)
        self.assertEqual(set(lost), set(originals))
        restored = LoggedOperations(committer, log, restore.handlers(self.tenant, committer=committer, store=store))
        tables = self.q(loaded["admin"], "SELECT table_schema, table_name FROM information_schema.tables"
                                         " WHERE table_schema IN ('canonical', 'upms_meta', 'serving')"
                                         " AND table_type = 'BASE TABLE'")
        self.assertIn(("canonical", "idempotency"), tables)

        def rows():
            return {f"{schema}.{name}": self.q(
                loaded["admin"], "SELECT count(*), md5(coalesce(string_agg(t::text, chr(10) ORDER BY t::text), ''))"
                                 f' FROM "{schema}"."{name}" t')[0] for schema, name in tables}

        def served(revision):
            """The payload in the owner's own expand: exactly the bytes between the page's heading and its footer."""
            page = reads.expand(delivery.Delivery(committer, refsize.StandInTokens()), store, b"K" * 32,
                                caller=actor, connection_id=new_id(), process_id="fixture",
                                args={"revision": revision, "detail": "full"}, home_scope=scope)
            release.begin_send(committer, page.right_id)
            release.end_send(committer, page.right_id)
            _, heading, rest = page.content.split("\n", 2)
            payload, footer, _ = rest.partition("\n[execution: ")
            self.assertTrue(footer)
            text = json.loads(payload)              # served between quotation marks, on one line
            size = len(text.encode())
            self.assertIn(f"[record {revision} bytes 0-{size} of 0-{size} ", heading)
            return text

        def stored(revision):
            """The bytes that the store holds for the revision, decrypted."""
            with reads.read_snapshot(loaded["core"]) as conn:
                return reads._text(committer, store, reads.target(conn, actor, self.tenant, revision))

        (current,), = self.q(loaded["core"], "SELECT max(revision_no) FROM canonical.permission_revision"
                                             " WHERE scope_id = %s", (scope,))
        before = rows(), log.local.raw()
        for position in positions:
            with self.subTest(refused=position):
                with self.assertRaises(UpmsError) as refused:
                    restore.resolve(restored, position=position, choice="reissue", **entry)
                self.assertEqual((refused.exception.code, refused.exception.fields.get("reason")),
                                 ("payload_unavailable", "reissue_replacement_lost"))
                after = rows(), log.local.raw()
                self.assertEqual({name for name in after[0] if after[0][name] != before[0][name]}, set())
                self.assertTrue(after[1] == before[1], "the refused reissue wrote to the recovery log")
                self.assertEqual(restored.unresolved, set(positions))
                with self.assertRaises(UpmsError) as contained:
                    restored.run(principal=self.owner, request_id=new_id(), operation="permission_revision",
                                 args=test_restore.perm_args(scope, current, "r---"))
                self.assertEqual((contained.exception.code, contained.exception.fields.get("scope")),
                                 ("restore_unresolved", scope))
        # Setting aside, with the owner's own command: the real preview, the prompt, then the real resolution.
        # Only the terminal, the re-authentication of the daemon and the socket are stood in for.
        opened = SimpleNamespace(logged=restored, authenticator=entry["auth"])
        connection = SimpleNamespace(_backup_reauthenticate=lambda args: opened)
        client = SimpleNamespace(call=lambda operation, **args: {
            "restore_resolve": daemon.Connection.op_restore_resolve}[operation](connection, args))
        proof = {"credential": entry["owner_credential"].hex(), "reason": "fixture"}
        for (kind, _), position in zip(asked, positions):
            with self.subTest(set_aside=kind):
                terminal, before_answer = io.StringIO(), []

                def confirm(prompt):
                    self.assertIn("Resolve this entry?", prompt)
                    before_answer.append((terminal.getvalue(), position in restored.unresolved, log.head))
                    return "yes"

                head = log.head
                with (redirect_stdout(terminal), mock.patch.object(cli, "_backup_authorization", return_value=proof),
                      mock.patch("builtins.input", confirm)):
                    self.assertEqual(cli._restore_owner(client, Namespace(
                        action="resolve", subject=str(position), reason="fixture", set_aside=True, reissue=False)), 0)
                (text, open_then, head_then), = before_answer
                offer, _, warning = text.partition("\n")
                self.assertEqual({key: json.loads(offer)[key] for key in ("position", "kind")},
                                 {"position": position, "kind": kind})
                for words in ("applies neither the correction nor the redaction", "original stays in force",
                              "served again once its payload is available",
                              "correct, redact or delete it by a new request"):
                    self.assertIn(words, warning)
                self.assertEqual((open_then, head_then), (True, head))      # nothing was decided before the answer
                self.assertNotIn(position, restored.unresolved)
        self.assertEqual(restored.unresolved, set())
        kit_path = Path(self.dir("kit")) / "kit"
        recovery_path = kit_path.with_name("recovery-key")
        archive._write_file(str(kit_path), self.kit.dumps().encode())
        archive._write_file(str(recovery_path), self.kit.recovery_identity.encode())
        instance = SimpleNamespace(
            cfg=SimpleNamespace(tenant=self.tenant, data_dir=loaded["data"], pg_bin=PG_BIN), committer=committer,
            core_conninfo=loaded["core"], store=store, repairs=capture.RepairList(lost))
        self.assertEqual(restore_command.repair_payloads(instance, archive_name=source, kit_path=str(kit_path),
                                                         recovery_key=str(recovery_path)), {"repaired": 2})
        for revision, text in zip(originals, texts):
            with self.subTest(original=revision):
                self.assertEqual(served(revision), text)
                self.assertEqual(stored(revision), text.encode())
        # A new redaction of an original succeeds, and only what it leaves is served.
        redaction = restored.run(principal=self.owner, request_id=new_id(), operation="redaction", args=asked[1][1])
        self.assertEqual(redaction.outcome, "committed", redaction.result)
        left = texts[1][9:]
        self.assertEqual(served(redaction.result["revision_id"]), left)
        self.assertEqual(stored(redaction.result["revision_id"]), left.encode())
        with self.assertRaises(UpmsError) as gone:
            served(redacted)
        self.assertEqual(gone.exception.code, "not_found_or_unauthorized")
        self.assertEqual(served(corrected), texts[0])


@skipUnless(UNIX and PG_BIN, "needs the real daemon and local PostgreSQL sockets")
class SetAsideAtATerminal(test_restore_assembly.ProcessFixture, TestCase):
    """BK-10 (i) again, with the restored upmsd in its own process, its socket, and the owner's commands at a terminal."""
    setUp = test_restore_assembly.ArchiveRestoreCommands.setUp
    capture = test_restore_assembly.ArchiveRestoreCommands.capture
    archive_command = test_restore_assembly.ArchiveRestoreCommands.archive_command
    undecided_archive = test_restore_assembly.ArchiveRestoreCommands.undecided_archive
    interrupted = False

    def child_env(self):
        return {**super().child_env(), **({"UPMS_TEST_FAILPOINTS": "log.after_local_append=fail"}
                                          if self.interrupted else {})}

    def test_BK10_i_the_owner_resolves_lost_replacements_with_the_commands_of_a_restored_instance(self):
        import shutil

        from upms.crypto import LocalKeyStore
        from upms.objectstore import ObjectStore

        texts = ["The first synthetic original, before any change.", "The second synthetic original, before any change."]
        with self.client() as client:
            corrected, redacted = originals = [self.capture(client, text) for text in texts]
        (scope,), = self.sql_target("SELECT home_scope FROM canonical.record WHERE revision_id=%s", (corrected,))

        def chain():
            key = LocalKeyStore(self.product_cfg.key_store, create=False).get_secret(restore.LOG_KEY_SECRET)
            return restore._chain(key, Path(self.product_cfg.local_log).read_bytes(), torn_tail_allowed=False)

        # Both requests reach the log and nothing more. Then the machine is lost.
        self.stop()
        self.interrupted = True
        self.start()
        head = len(chain())
        with self.client() as client:
            for operation, args in (
                    ("correct", {"target_revision": corrected, "replacement": "A replacement that is lost."}),
                    ("redact", {"event_revision": redacted, "remove_spans": [{"byte_start": 0, "byte_end": 9}]})):
                refusal = json.loads(client.call(operation, request_id=new_id(), **args)["envelope"])["error"]
                self.assertEqual(refusal["reason"], "interrupted")
        asked = chain()[head:]
        self.assertEqual([entry.body["kind"] for entry in asked], ["correction", "redaction"])
        positions = [entry.position for entry in asked]
        source = self.undecided_archive(positions)
        self.stop()
        self.interrupted = False
        shutil.rmtree(self.product_cfg.data_dir)
        rid = self.result(self.archive_command(source, input_text="yes\n"))["restore_id"]
        # The correction's text was never in the archive. The redaction's text comes from its original.
        with closing(ObjectStore(self.product_cfg.objects)) as store:
            for revision in originals:
                self.assertTrue(store.remove(revision))
        self.start()
        with self.client() as client:
            self.assertEqual(client.call("restore_acknowledge", restore_id=rid, confirmed=True,
                                         **self.authorization())["proof"], "unproven_acknowledged")
        self.assertEqual(self.sql_target("SELECT unresolved_entries FROM canonical.restore_record"), [(positions,)])

        def served(revision):
            with self.client() as client:
                reply = client.call("expand", revision=revision, detail="full")
                error = json.loads(reply["envelope"])["error"]
                if reply.get("right_id") is not None:
                    client.call("begin_send", right_id=reply["right_id"])
                    client.call("end_send", right_id=reply["right_id"])
                return error["error"] if error else reply["content"]

        def decisions():
            """What the log decides about the two entries."""
            return {entry.body["decides"]: entry.body["kind"] for entry in chain()
                    if entry.body.get("decides") in positions}

        def state():
            """Every canonical row and the recovery log."""
            return ({name: self.sql_target("SELECT count(*), md5(coalesce(string_agg(t::text, chr(10) ORDER BY t::text),"
                                           f" '')) FROM canonical.\"{name}\" t")
                     for name, in self.sql_target("SELECT table_name FROM information_schema.tables WHERE table_schema"
                                                  " = 'canonical' AND table_type = 'BASE TABLE' ORDER BY 1")},
                    Path(self.product_cfg.local_log).read_bytes())

        def contained():
            (current,), = self.sql_target("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                                          (scope,))
            with self.client() as client, self.assertRaises(UpmsError) as refused:
                client.call("set_permissions", request_id=new_id(), scope_id=scope, expected_revision=current,
                            entries=[{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "r---"}])
            self.assertEqual((refused.exception.code, refused.exception.fields.get("scope")),
                             ("restore_unresolved", scope))

        def resolve(position, choice, answer, on_the_screen):
            return self.owner_at_a_terminal("restore", "resolve", str(position), "--" + choice, "--reason", "fixture",
                                            question="Resolve this entry?", answer=answer, before_answer=on_the_screen)

        contained()
        before = state()

        def unchanged():
            after = state()
            # The refusal's own size-only entry (D4 §13.1) is all that is new.
            self.assertLessEqual({name for name in after[0] if after[0][name] != before[0][name]}, {"release", "record"})
            self.assertTrue(after[1] == before[1], "the command wrote to the recovery log")

        for position in positions:
            with self.subTest(refused=position):
                status, errors = resolve(position, "reissue", "yes", lambda screen: None)
                self.assertNotEqual(status, 0)
                for words in ("payload_unavailable", "reissue_replacement_lost"):
                    self.assertIn(words, errors)
                unchanged()
                contained()
        for position, kind in zip(positions, ("correction", "redaction")):
            for answer in ("no", "yes"):
                with self.subTest(set_aside=kind, answer=answer):
                    screens = []

                    def on_the_screen(screen):
                        screens.append(screen)
                        self.assertNotIn(position, decisions())         # nothing was decided before the answer

                    status, _ = resolve(position, "set-aside", answer, on_the_screen)
                    self.assertEqual((status, len(screens)), (0, 1))
                    offer, _, warning = screens[0].partition("\n")
                    self.assertEqual({name: json.loads(offer)[name] for name in ("position", "kind")},
                                     {"position": position, "kind": kind})
                    original = corrected if kind == "correction" else redacted
                    replacement = asked[positions.index(position)].body["replayable_state"]["replacement"]
                    self.assertEqual(json.loads(offer)["targets"], [original, replacement])
                    for words in ("applies neither the correction nor the redaction", "original stays in force",
                                  "served again once its payload is available",
                                  "correct, redact or delete it by a new request"):
                        self.assertIn(words, warning)
                    self.assertEqual(decisions().get(position), "disposition" if answer == "yes" else None)
        self.assertEqual([served(revision) for revision in originals], ["payload_unavailable"] * 2)
        with self.client() as client:                       # the owner's review after a restore without a proof
            offer = client.call("restore_review", scope=scope, **self.authorization())
            self.assertEqual(client.call(
                "restore_review", scope=scope, restore_id=rid, request_id=new_id(), entries=offer["permission_entries"],
                eligible_processors=offer["eligible_processors"], default_session_grant=offer["default_session_grant"],
                language_binding=offer.get("language_binding"), **self.authorization())["outcome"], "committed")
        recovery_key = Path(self.root) / "recovery-key"
        archive._write_file(str(recovery_key),
                            archive.Kit.parse(self.kit_file.read_text()).recovery_identity.encode())
        self.assertEqual(self.result(self.front("restore", "repair-payloads", "--archive", str(source), "--kit",
                                                str(self.kit_file), "--recovery-key", str(recovery_key))), {"repaired": 2})
        for revision, text in zip(originals, texts):
            self.assertIn(f"\n{json.dumps(text)}\n", served(revision))
        # A new redaction of an original succeeds, and only what it leaves is served.
        with self.client() as client:
            redaction = released(client, client.call("redact", request_id=new_id(), event_revision=redacted,
                                                     remove_spans=[{"byte_start": 0, "byte_end": 9}]))
        self.assertIn(f"\n{json.dumps(texts[1][9:])}\n", served(redaction["revision_id"]))
        self.assertEqual(served(redacted), "not_found_or_unauthorized")


@skipUnless(PG_BIN, "requires PostgreSQL")
class ArchiveKeyExit(test_deletion.DeletionFixture):
    local = test_archive_ops.ArchiveDeletion.local
    configure = test_archive_ops.ArchiveDeletion.configure
    clear_backup_targets = test_archive_ops.ArchiveDeletion.clear_backup_targets

    def test_Q4_2_stalls_keep_wrapped_key_and_later_archives_rotate(self):
        scope = self.ids["scope"]
        victim = self.direct("Synthetic archived deletion fixture")
        self.direct("Undeleted fixture")
        self.build()
        target = self.local()
        kit = self.configure([target])
        select_key = ("SELECT state, wrapped_key FROM canonical.key_inventory"
                      " WHERE subject_ref = %s AND key_kind = 'unit_data'")
        (_, wrapped), = self.sql(select_key, (victim,))
        first, = self.inst.archives.run()
        self.assertEqual(first["state"], "current")
        identity = self.drop([victim])["deletion_id"]

        def held():
            (state, material), = self.sql(select_key, (victim,))
            self.assertEqual(state, "live")
            self.assertTrue(material == wrapped)

        with mock.patch("upms.purge.archive.pinned", return_value=True):
            self.inst.purge.tick()
            self.inst.purge.tick()
            held()

        with mock.patch("upms.purge._rewrite", side_effect=OSError):
            self.inst.purge.tick()
            self.assertEqual(self.state_of(identity), "purge_failed")
            held()
        self.inst.purge.tick()
        held()  # a completed rewrite still requires the remaining surfaces
        self.finish_purge(identity, states=("purged_live",))
        self.assertEqual(self.sql(select_key, (victim,)), [("destroy_pending", b"")])

        for _ in range(3):
            later, = self.inst.archives.run()
            self.assertEqual(later["state"], "current")
            with TemporaryDirectory(dir=self.root) as directory:
                source = Path(target["locator"]["path"]) / later["name"]
                verified = archive.validate(str(source), kit, str(Path(directory) / "verified"), pg_bin=PG_BIN)
                archived = archive._copy_column(PG_BIN, verified.part("db/canonical.dump"), "key_inventory",
                                                 ["subject_ref", "wrapped_key"])
                self.assertTrue(all(material.lstrip("\\") == "x" for subject, material in archived
                                    if subject == victim))
            self.assertNotIn(later["backup_id"], {item["copy"] for item in self.status(identity)["backups"]})
        self.finish_purge(identity, states=("managed_complete",))
        self.assertEqual(self.sql(select_key, (victim,)), [("destroyed", b"")])
        self.attest_outside(identity)
        self.finish_purge(identity, states=("complete",))
        current, = self.inst.archives.run()
        self.assertEqual(current["state"], "current")
        self.assertEqual(self.state_of(identity), "complete")
        # Rotation of a wrapper with cleared unit keys must never try to unwrap an empty value.
        keys.rotate_scope_key(self.inst.committer, scope)

    def test_B10_scope_key_rotation_uses_365_days(self):
        scope = self.ids["scope"]
        (version, created), = self.sql("SELECT version, committed_at FROM canonical.scope_key_version"
                                       " WHERE scope_id = %s AND state = 'live'", (scope,))
        deadline = created + timedelta(days=365)
        with mock.patch.object(backup, "_now", return_value=deadline - timedelta(microseconds=1)):
            self.assertIsNone(self.inst.archives.rotate(scope, due_only=True))
        with mock.patch.object(backup, "_now", return_value=deadline):
            self.assertEqual(self.inst.archives.rotate(scope, due_only=True)["version"], version + 1)


@skipUnless(PG_BIN, "requires PostgreSQL")
class RestoreRules(test_restore.RestoreCase):
    def test_X17_conflicting_cut_outcome_contains_its_scope(self):
        scope = self.ids["scope"]
        (revision,), = self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                               (scope,))
        receipt = self.ops.run(principal=self.owner, request_id=new_id(), operation="permission_revision",
                               args=test_restore.perm_args(scope, revision, "rwcm"))
        self.assertEqual(receipt.outcome, "committed")
        position = self.log.head - 1
        update = "UPDATE canonical.idempotency SET outcome = %s WHERE log_position = %s"
        self.sql(update, ("void", position))
        try:
            path = self.archive_cls()
        finally:
            self.sql(update, ("committed", position))
        loaded = self.restore(path, surviving=self.log.local.raw(), in_place=True)
        self.assertIn(position, loaded["unresolved_entries"])
        _, _, log, opened = self.opened(loaded)
        self.assertEqual(opened.contained[scope], position)
        self.assertEqual(log.resolved()[position].body["kind"], "commit")

    def test_BK10_reissue_scope_config_creates_new_request(self):
        path = self.archive_cls()
        scope = self.ids["scope"]
        ops = LoggedOperations(self.committer, self.log, restore.handlers(
            self.tenant, committer=self.committer, store=self.store))
        request = new_id()
        (version, grant), = self.sql("SELECT revision_no, default_session_grant FROM canonical.scope_config"
                                    " WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (scope,))
        args = {"scope_id": scope, "expected_revision": version, "eligible_processors": [],
                "quota_bytes": 1 << 20, "default_session_grant": grant}
        with mock.patch.object(self.committer, "commit_bound", side_effect=Crash("before_canonical")):
            with self.assertRaises(Crash):
                ops.run(principal=self.owner, request_id=request, operation="scope_config", args=args)
        position = self.log.head
        restored = self.restore(path, surviving=self.log.local.raw(), in_place=True)
        committer, _, log, replayed = self.opened(restored)
        receipt = restore.resolve(replayed, position=position, choice="reissue", **self.entry(restored))
        self.assertEqual(receipt["reissue"].outcome, "committed")
        self.assertEqual(log.resolved()[position].body["kind"], "disposition")
        self.assertEqual(committer._connection().execute(
            "SELECT revision_no, quota_bytes FROM canonical.scope_config"
            " WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (scope,)).fetchone(),
            (version + 1, 1 << 20))
        self.assertEqual(replayed.run(principal=self.owner, request_id=request,
                                      operation="scope_config", args=args).outcome, "dispositioned")
        ops.resolve_unresolved()

    def test_T04_X12_A3_missing_replacement_keeps_redaction_barrier(self):
        scope = self.ids["scope"]
        original = capture.capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                          scope=scope, text=b"synthetic remove and retain").result["revision_id"]
        path = self.archive_cls()
        ops = LoggedOperations(self.committer, self.log, restore.handlers(
            self.tenant, committer=self.committer, store=self.store))
        outcome = ops.run(principal=self.owner, request_id=new_id(), operation="redaction",
                          args={"event_revision": original,
                                "remove_spans": [{"byte_start": 0, "byte_end": 9}]})
        self.assertEqual(outcome.outcome, "committed")
        replacement = outcome.result["revision_id"]
        ops.handlers["redaction"].finish(outcome)
        restored = self.restore(path, surviving=self.log.local.raw(), in_place=True)
        self.assertEqual(restored["missing_references"], [])
        (gaps,), = self.q(restored["core"], "SELECT replacements_not_recovered FROM canonical.restore_record")
        (gap,) = gaps
        self.assertEqual((gap["ref"], gap["control"]), (replacement, outcome.result["control_id"]))
        self.assertEqual(self.q(restored["core"], "SELECT count(*) FROM canonical.tombstone"
                                                 " WHERE logical_or_revision_id = %s", (original,)), [(1,)])
        from upms.objectstore import ObjectStore

        with closing(ObjectStore(restore.Places(restored["data"]).objects)) as store:
            self.assertFalse(store.exists(original))
            self.assertFalse(store.exists(replacement))

    def test_B11_restores_hold_only_preexisting_units(self):
        scope = self.ids["scope"]
        before, = self.sql("SELECT min(revision_id) FROM canonical.event")[0]
        restored = self.restore(self.archive_cls(), in_place=True)
        committer, _, _, _ = self.opened(restored)
        from upms.objectstore import ObjectStore

        with closing(ObjectStore(restore.Places(restored["data"]).objects)) as store:
            after = capture.capture_direct(committer, store, principal=self.owner, request_id=new_id(),
                                           scope=scope, text=b"synthetic post-restore payload").result["revision_id"]
        with committer._connection().transaction():
            for revision, expected in ((before, True), (after, False)):
                created, = committer._connection().execute(
                    "SELECT commit_position FROM canonical.record WHERE revision_id = %s", (revision,)).fetchone()
                self.assertEqual(reconcile.holds_keys(committer._connection(), self.tenant, created), expected)
                refs = reconcile.provider_entries(committer._connection(), self.tenant, created_position=created)
                self.assertEqual(bool(refs), expected)


@skipUnless(UNIX and PG_BIN, "requires local replica sockets")
class PhysicalKeyExit(test_replica.ReplicaDeletionFixture):
    archive_wal = True

    def test_Q4_2_encrypted_bases_before_and_after_key_exit(self):
        import gzip
        import io
        import tarfile

        import psycopg
        import pyrage
        from pyrage import x25519
        from upms import replica_backup

        self.enable()
        victim = self.capture()["result"]["result"]["revision_id"]
        (wrapped,), = self.sql("SELECT wrapped_key FROM canonical.key_inventory WHERE subject_ref = %s", (victim,))
        at = replica_backup.now()
        repository = self.physical_repository(lambda: at)
        (old_wal,), = self.sql("SELECT pg_walfile_name(pg_current_wal_insert_lsn())")
        self.sql("SELECT pg_switch_wal()")
        replica_backup.spool(Path(self.primary.data) / "pg_wal" / old_wal, old_wal, repository.spool)
        self.finish_physical_cut(repository)
        first, = [p for p in repository.root.iterdir() if p.is_dir()]
        repository.clock = lambda: at + timedelta(days=2)
        with psycopg.connect(self.core_dsn) as snapshot:    # older than the purge: it keeps the removed key
            snapshot.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            snapshot.execute("SELECT count(*) FROM canonical.record")
            identity = self.delete(victim)
            self.purge_to(identity, "purged_live")
            self.assertEqual(self.sql("SELECT wrapped_key FROM canonical.key_inventory WHERE subject_ref = %s",
                                      (victim,)), [(b"",)])
            self.finish_physical_cut(repository)
        held, = [p for p in repository.root.iterdir() if p.is_dir() and p != first]
        backup_id, = self.sql("SELECT backup_id FROM canonical.backup_inventory WHERE location = %s",
                              (held.name + "/base.age",))[0]
        self.assertIn(backup_id, {item["copy"] for item in self.status(identity)["backups"] if item["may_exist"]})
        repository.clock = lambda: at + timedelta(days=3)
        self.finish_physical_cut(repository)
        second, = [p for p in repository.root.iterdir() if p.is_dir() and p not in (first, held)]
        recipient = x25519.Identity.from_str(self.inst.kms.get_secret(replica_backup.SECRET).decode("ascii"))

        def contains_key(base):
            raw = pyrage.decrypt((base / "base.age").read_bytes(), [recipient])
            with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as outer:
                for entry in outer:
                    if entry.name.endswith(".tar.gz") and bytes(wrapped) in gzip.decompress(
                            outer.extractfile(entry).read()):
                        return True
            return False

        self.assertTrue(contains_key(first))
        self.assertTrue(contains_key(held))
        self.assertFalse(contains_key(second))
        status = self.status(identity)["backups"]
        (wal_copy,), = self.sql("SELECT backup_id FROM canonical.backup_inventory"
                               " WHERE target = 'secondary' AND location = %s", (old_wal + ".age",))
        self.assertIn(wal_copy, {item["copy"] for item in status})
        for wal in repository.root.glob("*.age"):
            wal_bytes = pyrage.decrypt(wal.read_bytes(), [recipient])
            if bytes(wrapped) in wal_bytes:
                (copy,), = self.sql("SELECT backup_id FROM canonical.backup_inventory"
                                    " WHERE target = 'secondary' AND location = %s", (wal.name,))
                self.assertIn(copy, {item["copy"] for item in status})
        listed = {item["copy"] for item in status if item["kind"] == "base"}
        for base, expected in ((first, True), (second, False)):
            (copy,), = self.sql("SELECT backup_id FROM canonical.backup_inventory WHERE location = %s",
                               (base.name + "/base.age",))
            self.assertEqual(copy in listed, expected)
        repository.clock = lambda: at + timedelta(days=10)
        self.finish_physical_cut(repository)
        self.purge_to(identity, "managed_complete")
        self.assertIsNotNone(self.call("backup_status")["result"]["physical_backup"]["current_cut"])


@skipUnless(PG_BIN, "requires PostgreSQL")
class CopyClosures(test_restore.RestoreCase):
    def _writer_for(self, loaded, **kwargs):
        from upms.objectstore import ObjectStore

        committer, kms, log, ops = self.opened(loaded)
        store = ObjectStore(restore.Places(loaded["data"]).objects)
        self.addCleanup(store.close)
        writer = FixtureWriter(ops=ops, store=store, kms=kms, log_key=log.key,
                               instance=self.instance, data_dir=loaded["data"],
                               staging_root=str(Path(loaded["data"]) / "archive-staging"),
                               pg_bin=PG_BIN, recovery_principal=self.recovery, **kwargs)
        return committer, writer

    def test_BK5_undecided_and_legacy_unknown_survive_replay_and_failed_removal(self):
        path = self.archive_cls()
        scope = self.ids["scope"]
        args = test_restore.perm_args(scope, 2, "r---")
        with mock.patch.object(self.committer, "commit_bound", side_effect=Crash("before_canonical")):
            with self.assertRaises(Crash):
                self.ops.run(principal=self.owner, request_id=new_id(), operation="permission_revision", args=args)
        pending = self.log.head
        self.ops.unresolved.add(pending)
        writer = self.writer(prefix_deadline_s=0)
        first, = writer.run()
        second, = writer.run()
        known = {"closure": "undecided", "positions": [pending]}
        before = self.log.entries()

        def copy_with_optional_legacy():
            last = rl.GENESIS
            result = []
            for entry in before:
                body = dict(entry.body)
                if body["kind"] == "archive_copy" and body["replayable_state"]["backup_id"] == first.backup_id:
                    body["replayable_state"] = {k: v for k, v in body["replayable_state"].items() if k != "closure"}
                rewritten = rl.frame(self.log.key, {**body, "previous_digest": last})
                result.append(rewritten.framed)
                last = rewritten.digest
            return b"".join(result)

        for legacy in (False, True):
            with self.subTest(legacy=legacy):
                source = copy_with_optional_legacy() if legacy else self.log.local.raw()
                loaded = self.restore(path, surviving=source, in_place=True)
                committer, restored = self._writer_for(loaded)
                copies = {item["backup_id"]: item for item in restored.copies()}
                expected = {"closure": "unknown"} if legacy else known
                self.assertEqual(copies[first.backup_id]["closure"], expected)
                self.assertEqual(copies[second.backup_id]["closure"], known)
                state = restored.protection(committer._connection())
                self.assertEqual(state["targets"][0]["current"], [])
                self.assertIsNone(state["targets"][0]["last_verified_success"])
                # The original fixture is restored from before both sealed results.
                # Replay the unreachable inventory transition independently of retention.
                restored._transition(copies[first.backup_id], "unreachable", may_exist=True,
                                     failure="target_unavailable")
                failed, = [item for item in restored.copies() if item["backup_id"] == first.backup_id]
                self.assertEqual((failed["state"], failed["closure"], failed["may_exist"]),
                                 ("unreachable", expected, True))
                again = self.restore(path, surviving=restored.ops.log.local.raw(), in_place=True)
                _, twice = self._writer_for(again)
                copy, = [item for item in twice.copies() if item["backup_id"] == first.backup_id]
                self.assertEqual((copy["state"], copy["closure"], copy["may_exist"]),
                                 ("unreachable", expected, True))


@skipUnless(PG_BIN, "requires PostgreSQL")
class HiddenCopyRestore(test_restore.RestoreCase):
    _writer_for = CopyClosures._writer_for

    def test_BK5_existing_target_hidden_version_requires_reconciliation(self):
        import shutil

        if not shutil.which("rclone"):
            self.skipTest("requires rclone's local test backend")
        target = self.local_target("dated", keep=9)
        location = target["locator"]["path"]
        target.update({"class": "remote", "retention": "unknown",
                       "locator": {"remote": "fixture", "path": location, "backend": "local"}})
        rc = Path(self.dir("private")) / "rclone.conf"
        rc.write_text("[fixture]\ntype = local\n")
        rc.chmod(0o600)
        result = backup.set_config(self.ops, owner=self.owner, replica_enabled=False, targets=[target],
                                   recovery_public_key=self.kit.recovery_recipient,
                                   signing_public_key=self.kit.signing_public_key)
        self.assertEqual(result.outcome, "committed")
        self.addCleanup(backup.set_config, self.ops, owner=self.owner, replica_enabled=False,
                        targets=[self.target], recovery_public_key=self.kit.recovery_recipient,
                        signing_public_key=self.kit.signing_public_key)
        writer = self.writer(rclone_config=str(rc))
        first, = writer.run()
        second, = writer.run()
        self.assertEqual((first.state, second.state), ("current", "current"))
        source = Path(location) / first.name
        hidden = Path(self.dir("provider-hidden")) / second.name
        shutil.copyfile(Path(location) / second.name, hidden)
        loaded = self.restore(str(source), surviving=self.log.local.raw(), in_place=True)
        committer, restored = self._writer_for(loaded, rclone_config=str(rc))
        rid = loaded["restore_id"]
        with self.assertRaises(UpmsError) as refusal:
            reconcile.scan(restored, self.owner, rid, [], none=True)
        self.assertEqual(refusal.exception.code, "revision_conflict")
        self.assertEqual(reconcile.provider_entries(committer._connection(), self.tenant)[0]["state"], "open")
        self.assertEqual(reconcile.scan(restored, self.owner, rid, [target["target_id"]])["state"], "reconciled")
        (row,) = reconcile.provider_entries(committer._connection(), self.tenant)
        self.assertEqual([item["outcome"] for item in row["scans"]], ["listed"])
        self.assertTrue(any(item["state"] == "provider_held" and item["may_exist"]
                            for item in row["residual_entries"]))
        self.assertTrue(hidden.is_file())
