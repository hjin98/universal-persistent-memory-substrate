"""Isolated publication, comparison and the round 11i rollback classifier."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from functools import lru_cache
import multiprocessing
import os
from pathlib import Path
import signal
import tempfile
from threading import Barrier
import unittest
from unittest.mock import patch

from tests import test_gateb_protocol as cases
from upms import gateb_lock as locks
from upms import gateb_protocol as p
from upms.gateb_ledger import (Chains, Document, LedgerStore, Projection, Projections,
                               _authority, is_projection_temporary)


CUTS = ("before-file-sync", "after-file-sync", "after-rename", "after-parent-sync")
EMPTY = Chains(p.Ledger(), p.Ledger())


@lru_cache
def principals():
    return tuple(dict.fromkeys(cases.proof_sweep_paths()))


def extra_append_edges():
    base = cases.enroll(cases.owner_selected())
    raw = cases.act(base, p.Action.PREPARE)
    journal = cases.assert_edge(raw, cases.classify(raw).step)
    rescinded = cases.act(journal, p.Action.RESCIND)
    yield journal, rescinded
    cleared = cases.assert_edge(rescinded, cases.classify(rescinded).step)
    yield cleared, cases.assert_edge(cleared, cases.classify(cleared).step)

    prepared = cases.settle(raw)
    restarted = cases.settle(p.host_restart(prepared, 1))
    disposed = cases.act(restarted, p.Action.DISPOSE, p.PROFILE_SCRATCH[0])
    yield disposed, cases.assert_edge(disposed, cases.classify(disposed).step)

    nonce = raw
    while cases.classify(nonce).step.operation is not p.Operation.MARK_REGISTERED:
        nonce = cases.assert_edge(nonce, cases.classify(nonce).step)
    resumed = p.process_crash(nonce)
    yield resumed, cases.assert_edge(resumed, cases.classify(resumed).step)

    writable = cases.forward_ready(base)
    yield writable, cases.act(writable, p.Action.RETAIN_ORIGINAL)

    released = next(state for state in principals() if _is_serving_release(state))
    stage = p._directory(released, "stage")
    moved = cases.changed_directory(released, "stage", inode=stage.inode + 1000, final="", temporary="",
                                    object_id="replacement")
    authorized = cases.act(moved, p.Action.AUTHORIZE_REREGISTER)
    yield authorized, cases.act(authorized, p.Action.REREGISTER)


def _is_serving_release(state):
    phase = cases.phase(state)
    return phase is not None and phase.kind == p.Phase.RELEASED and cases.serves(state)


def locked(root, actor="S"):
    return locks.acquire(root, fixture=True, actor=actor, mode="exclusive" if actor == "O" else "shared")


def policy_row(previous=p.ZERO, incident="sample-1"):
    return p._record("policy_taint_observed", 0, (incident, (("scratch:verify", 1),), "a" * 64), previous)


def ledger_row(previous=p.ZERO):
    return p._record("enrolled", 0, ("example", "e1", "/external/ledger.json", "d" * 64), previous)


def die_at(target):
    def point(label):
        if target == label:
            os.kill(os.getpid(), signal.SIGKILL)
    return point


class StoreFixture(unittest.TestCase):
    def setUp(self):
        self.addCleanup(os.umask, os.umask(0o022))
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="gateb-store-")))
        (self.root / "run").mkdir()
        with locked(self.root, "O"):
            pass
        self.external = self.root / "external"
        self.external.mkdir(mode=0o700)
        self.path = self.external / "ledger.json"
        self.seed(EMPTY)
        self.parent = os.open(self.external, os.O_DIRECTORY | os.O_CLOEXEC)
        self.addCleanup(os.close, self.parent)
        self.projections = Projections(*(Document(self.parent, name, (os.geteuid(),), name, lambda: None)
                                         for name in ("authority", "journal", "marker")))

    def seed(self, chains):
        self.path.write_bytes(chains.encode())

    def seed_peers(self, value):
        for name, raw in (("authority", _authority(value)),
                          ("journal", None if value.journal is None else p._record_bytes(value.journal)),
                          ("marker", None if value.stage_marker is None else p._record_bytes(value.stage_marker))):
            target = self.external / name
            if raw is None:
                target.unlink(missing_ok=True)
            else:
                target.write_bytes(raw)

    def read(self):
        with locked(self.root) as acquisition:
            return LedgerStore(self.path, acquisition).read()

    def append(self, expected, row, *, policy=False, point=lambda _: None):
        with locked(self.root) as acquisition:
            store = LedgerStore(self.path, acquisition)
            with store.serialize() as lease:
                return store.compare_and_append(expected, row, lease, policy=policy, point=point)

    def kill(self, operation):
        child = multiprocessing.get_context("fork").Process(target=operation)
        child.start()
        try:
            child.join(10)
            self.assertEqual(child.exitcode, -signal.SIGKILL)
        finally:
            if child.is_alive():
                child.kill()
            child.join()
            child.close()

    def test_W03a_W03c_competing_writers_compare_both_expected_tails(self):
        for winner_policy in (True, False):
            with self.subTest(winner_policy=winner_policy):
                self.seed(EMPTY)
                start = Barrier(2)

                def writer(policy):
                    before = self.read()
                    start.wait(timeout=10)
                    row = policy_row() if policy else ledger_row()
                    if policy == winner_policy:
                        return self.append(before.tails, row, policy=policy)
                    return row, before.tails

                with ThreadPoolExecutor(2) as workers:
                    winner = workers.submit(writer, winner_policy)
                    loser = workers.submit(writer, not winner_policy)
                    row, old = loser.result()
                    accepted = winner.result()
                with self.assertRaisesRegex(p.Refused, "ledger_expected_tails_changed"):
                    self.append(old, row, policy=not winner_policy)
                self.assertEqual(self.read(), accepted)
                combined = self.append(accepted.tails, row, policy=not winner_policy)
                self.assertEqual(combined.ledger.records, (ledger_row(),))
                self.assertEqual(combined.policy.records, (policy_row(),))

    def test_W03a_competing_same_tail_exactly_one_winner(self):
        start = Barrier(2)

        def append(identity):
            row = p._record("enrolled", 0, ("example", identity, "/external/ledger.json", "d" * 64), p.ZERO)
            start.wait(timeout=10)
            try:
                return self.append(EMPTY.tails, row)
            except p.Refused as error:
                return str(error)

        with ThreadPoolExecutor(2) as workers:
            published, refused = sorted(workers.map(append, ("e1", "e2")), key=lambda result: isinstance(result, str))
        self.assertEqual(refused, "ledger_expected_tails_changed")
        self.assertEqual(self.read(), published)
        self.assertEqual(len(published.ledger.records), 1)

    def test_W03a_W03c_RB01_corrupt_or_missing_chain_and_slot_hold(self):
        full = self.append(EMPTY.tails, ledger_row())
        full = self.append(full.tails, policy_row(), policy=True)
        for name in ("ledger", "policy"):
            for damage in ("tail", "body"):
                with self.subTest(chain=name, damage=damage):
                    corrupt = replace(full, **{name: replace(getattr(full, name), **(
                        {"tail": p.ZERO} if damage == "tail" else {"records": ()}))})
                    self.seed(corrupt)
                    before = self.path.read_bytes()
                    reason = "policy_history_missing" if name == "policy" else "ledger_missing_or_chain_broken"
                    with self.assertRaisesRegex(p.Refused, reason):
                        self.append(full.tails, ledger_row(full.ledger.tail))
                    self.assertEqual(self.path.read_bytes(), before)
        self.path.unlink()
        with self.assertRaisesRegex(p.Refused, "ledger_missing_or_chain_broken"):
            self.append(EMPTY.tails, ledger_row())
        self.assertFalse(self.path.exists())

    def test_W03a_wrong_lease_predecessor_and_chain_refuse(self):
        with locked(self.root) as acquisition:
            store = LedgerStore(self.path, acquisition)
            with locks.acquire(self.root, self.external / "different", actor="S",
                               mode="exclusive", scope=".lease") as wrong:
                with self.assertRaisesRegex(p.Refused, "ledger_writer_lease_required"):
                    store.compare_and_append(EMPTY.tails, ledger_row(), wrong)
        with self.assertRaisesRegex(p.Refused, "ledger_append_predecessor_or_record_invalid"):
            self.append(EMPTY.tails, ledger_row("1" * 64))
        with self.assertRaisesRegex(p.Refused, "ledger_append_wrong_chain"):
            self.append(EMPTY.tails, policy_row())
        self.assertEqual(self.read(), EMPTY)

    def test_W04a_RB01_each_modeled_append_kind_before_and_after_rename(self):
        representatives = {}
        for before, after in (*zip(principals(), principals()[1:]), *extra_append_edges()):
            if len(after.ledger.records) != len(before.ledger.records) + 1:
                continue
            row = after.ledger.records[-1]
            detail = row.data[0] if row.kind == p.Phase.SELECTED else None
            if row.kind == "nonce_registration_intent":
                detail = cases.classify(before).step.operation
            key = row.kind, detail
            if row.previous == before.ledger.tail and key not in representatives:
                representatives[key] = before, after
        self.assertEqual(len(representatives), 33)
        for kind, (before, after) in representatives.items():
            initial = Chains(before.ledger, before.policy_log)
            next_ = Chains(after.ledger, after.policy_log)
            for cut in CUTS:
                with self.subTest(kind=kind, cut=cut):
                    self.seed(initial)
                    self.kill(lambda: self.append(initial.tails, after.ledger.records[-1],
                                                  point=die_at("ledger-" + cut)))
                    disk = self.read()
                    visible = initial if cut in CUTS[:2] else next_
                    self.assertEqual(disk, visible)
                    actual = replace(after if visible is next_ else before, ledger=disk.ledger, policy_log=disk.policy)
                    expected = cases.classify(after if visible is next_ else before)
                    self.assertEqual(cases.classify(actual), expected)
                    if visible is initial:
                        self.assertEqual(self.append(disk.tails, after.ledger.records[-1]), next_)
                    else:
                        with self.assertRaisesRegex(p.Refused, "ledger_expected_tails_changed"):
                            self.append(initial.tails, after.ledger.records[-1])
                    self.assertEqual(self.read(), next_)

    def test_W04a_W24_policy_rename_keeps_ledger_and_both_tails(self):
        initial = self.append(EMPTY.tails, ledger_row())
        owner = policy_row()
        supervisor = p._record(owner.kind, owner.attempt, (*owner.data, "supervisor"), owner.previous)
        for row in (owner, supervisor):
            for cut in CUTS:
                with self.subTest(fields=len(row.data), cut=cut):
                    self.seed(initial)
                    self.kill(lambda: self.append(initial.tails, row, policy=True,
                                                  point=die_at("ledger-" + cut)))
                    disk = self.read()
                    self.assertEqual(disk.ledger, initial.ledger)
                    if cut in CUTS[:2]:
                        self.assertEqual(disk, initial)
                        disk = self.append(disk.tails, row, policy=True)
                    else:
                        with self.assertRaisesRegex(p.Refused, "ledger_expected_tails_changed"):
                            self.append(initial.tails, row, policy=True)
                    self.assertEqual(disk.policy, p.Ledger((row,), row.digest))

    def test_W04bcd_projection_kills_and_returned_sync_failures(self):
        digest = "a" * 64
        previous = Projection(None, None, None, None, None)
        intent = p._record(p.Phase.STARTED, 1, (digest,), digest)
        with_intent = replace(previous, phase_intent=intent)
        selections = [p._record(p.Phase.SELECTED, 1, (check.value, role, digest, "fixture-proof"), digest)
                      for check, role in ((p.Check.ABANDON, "live"), (p.Check.FORWARD, "live"),
                                          (p.Check.CORRECTED, "stage"))]
        variants = [
            ("authority", previous, with_intent),
            ("authority", with_intent, replace(previous, authority=intent.digest)),
            ("journal", previous, replace(previous, journal=digest)),
            ("marker", previous, replace(previous, stage_marker=1)),
            ("journal", replace(previous, journal=digest), previous),
            ("marker", replace(previous, stage_marker=1), previous),
        ]
        for selection in selections:
            saved = replace(previous, phase_intent=selection)
            variants.extend((("authority", previous, saved),
                             ("authority", saved, replace(previous, authority=selection.digest))))
        for name, before, after in variants:
            unlink = getattr(after, "stage_marker" if name == "marker" else name) is None and name != "authority"
            cuts = ("before-unlink", "after-unlink", "after-parent-sync") if unlink else CUTS
            for cut in cuts:
                for fault in (False, True):
                    with self.subTest(document=name, cut=cut, fault=fault):
                        self.seed_peers(before)
                        label = f"{name}-{cut}"
                        if fault:
                            def point(current):
                                if current == label:
                                    raise OSError("fixture sync failure")
                            with self.assertRaisesRegex(OSError, "fixture sync failure"):
                                self.projections.publish(before, after, point)
                        else:
                            self.kill(lambda: self.projections.publish(before, after, die_at(label)))
                        disk = self.projections.read()
                        old = cut in ("before-unlink", "before-file-sync", "after-file-sync")
                        self.assertEqual(disk, before if old else after)
                        if old:
                            self.projections.publish(disk, after, lambda _: None)
                        else:
                            with self.assertRaisesRegex(p.Refused, "stale_projection"):
                                self.projections.publish(before, after, lambda _: None)
                        self.assertEqual(self.projections.read(), after)

    def test_RB01_reloading_earlier_whole_versions_preserves_peer_state(self):
        detected = set()
        for state in principals():
            rows = state.ledger.records
            for size in range(len(rows)):
                prefix = rows[:size]
                old = p.Ledger(prefix, prefix[-1].digest if prefix else p.ZERO)
                self.seed(Chains(old, state.policy_log))
                disk = self.read()
                rolled = replace(state, ledger=disk.ledger, policy_log=disk.policy)
                expected = p.rollback_ledger_document(state, ledger=old, policy_log=state.policy_log)
                self.assertEqual(rolled, expected)
                detected.add(cases.classify(rolled).reason)
        self.assertIn("expected_enrollment_missing", detected)
        self.assertIn("phase_intent_prefix_unproved", detected)
        self.assertIn("retirement_request_binding_mismatch", detected)
        self.assertIn("settled_protocol_state", detected)

    def test_RB01_unprojected_policy_rollback_matches_crash_before_witness(self):
        prior = cases.enroll(cases.owner_selected())
        sampled = cases.supervisor_sample(prior, "failed-sample")
        witnessed = cases.assert_edge(sampled, cases.classify(sampled).step)
        self.assertEqual(cases.classify(witnessed).reason,
                         "supervisor_policy_incident_awaiting_owner_projection")
        self.assertFalse(cases.serves(witnessed))
        rolled = self.verify_rollback(witnessed, prior)
        crash_before = p.process_crash(sampled)
        self.assertEqual(p.process_crash(rolled), crash_before)
        decision = cases.classify(rolled)
        self.assertEqual((decision.outcome, decision.reason), (p.Outcome.PROCEED, "settled_protocol_state"))
        self.assertTrue(cases.serves(rolled))

    def test_whole_document_codec_rejects_noncanonical_and_malformed_policy_rows(self):
        self.path.write_bytes(EMPTY.encode() + b"\n")
        with self.assertRaisesRegex(p.Refused, "invalid_ledger_document"):
            self.read()
        self.seed(EMPTY)
        repeated = p._record("policy_taint_observed", 0,
                             ("incident", (("scratch:verify", 1), ("scratch:verify", 1)), "a" * 64), p.ZERO)
        with self.assertRaisesRegex(p.Refused, "policy_history_missing"):
            self.append(EMPTY.tails, repeated, policy=True)
        self.path.write_bytes(EMPTY.encode())
        self.assertEqual(self.read(), EMPTY)

    def test_phase_intent_parser_rejects_a_relabelled_target(self):
        exact = p._record(p.Phase.SELECTED, 1, (p.Check.CORRECTED.value, "stage", "a" * 64, "fixture"),
                          "b" * 64)
        altered = p._record(p.Phase.SELECTED, 1, (p.Check.CORRECTED.value, "live", "a" * 64, "fixture"),
                            "b" * 64)
        base = Projection("a" * 64, exact, None, "a" * 64, 1)
        self.seed_peers(replace(base, phase_intent=altered))
        with self.assertRaisesRegex(p.Refused, "invalid_phase_intent"):
            self.projections.read()
        self.seed_peers(base)
        self.assertEqual(self.projections.read(), base)

    def test_atomic_publisher_refuses_stale_bytes_before_creating_temporary(self):
        doc = self.projections.journal
        current = p._record_bytes("a" * 64)
        proposed = p._record_bytes("b" * 64)
        (self.external / doc.name).write_bytes(current)
        touched = []
        with self.assertRaisesRegex(p.Refused, "stale_journal"):
            doc.publish(None, proposed, touched.append)
        self.assertEqual(touched, [])
        self.assertEqual(doc.read(), current)

    def test_W04_document_refuses_inconsistent_post_rename_readback(self):
        document = self.projections.journal
        proposed = p._record_bytes("a" * 64)
        published = False
        real_read = Document.read

        def point(label):
            nonlocal published
            if label == "journal-after-parent-sync":
                published = True

        def read(current):
            if published:
                return p._record_bytes("b" * 64)
            return real_read(current)

        with patch.object(Document, "read", read):
            with self.assertRaisesRegex(p.Refused, "readback_journal_differs"):
                document.publish(None, proposed, point)
        self.assertEqual(document.read(), proposed)

    def test_pre_rename_kill_leaves_only_role_scoped_publisher_temporary(self):
        empty = Projection(None, None, None, None, None)
        for role, name, value in (
            ("custody", "authority", replace(empty, authority="a" * 64)),
            ("custody", "journal", replace(empty, journal="a" * 64)),
            ("stage", "marker", replace(empty, stage_marker=1)),
        ):
            with self.subTest(role=role, publisher=name):
                before = set(self.external.iterdir())
                self.kill(lambda: self.projections.publish(empty, value, die_at(f"{name}-after-file-sync")))
                temp, = set(self.external.iterdir()) - before
                self.assertTrue(is_projection_temporary(role, temp.name))
                self.assertFalse(is_projection_temporary("stage" if role == "custody" else "custody", temp.name))
                self.assertFalse(is_projection_temporary(role, temp.name + ".extra"))
                self.assertFalse(is_projection_temporary(role, f"upms-b8-{'a' * 64}-1.upmsimg.partial"))
                self.assertEqual(self.projections.read(), empty)
                self.projections.publish(empty, value, lambda _: None)
                self.assertEqual(self.projections.read(), value)
                self.seed_peers(empty)

    def verify_rollback(self, state, earlier, reason=None):
        self.seed(Chains(earlier.ledger, earlier.policy_log))
        disk = self.read()
        rolled = replace(state, ledger=disk.ledger, policy_log=disk.policy)
        self.assertEqual(rolled, p.rollback_ledger_document(state, ledger=earlier.ledger,
                                                           policy_log=earlier.policy_log))
        if reason is not None:
            decision = cases.classify(rolled)
            self.assertEqual((decision.outcome, decision.reason), (p.Outcome.HOLD, reason))
            self.assertFalse(cases.serves(rolled))
        return rolled

    def test_RB01_physical_capture_footprints_write_trace_and_unknown(self):
        prepared = cases.prepare(cases.enroll(cases.owner_selected()))
        inventory = cases.act(prepared, p.Action.INVENTORY)
        reader = cases.act(inventory, p.Action.READER)
        for site in cases.CAPTURE_SITES:
            traced = cases.observe_trace(reader, 1, site)
            for older in (prepared, inventory):
                self.verify_rollback(traced, older, "capture_residue_without_authorization")
            verified = cases.act(traced, p.Action.IMAGE)
            rolled = self.verify_rollback(verified, traced)
            self.assertEqual(cases.settle(p.process_crash(rolled)), cases.settle(p.process_crash(traced)))
        started = cases.settle(cases.act(cases.act(reader, p.Action.IMAGE), p.Action.START))
        authorized = cases.act(started, p.Action.WRITE)
        self.verify_rollback(cases.observe_trace(authorized, 1, "target write"), started,
                             "migration_write_without_authorization")
        self.verify_rollback(cases.observe_trace(authorized, None, "unknown target write"), started,
                             "migration_write_observation_unknown")
        no_write = self.verify_rollback(authorized, started)
        self.assertEqual(cases.settle(p.process_crash(no_write)), cases.settle(p.process_crash(started)))

    def test_RB02_policy_receipts_completion_and_disposition_peers(self):
        base = cases.prepare(cases.enroll(cases.owner_selected()))
        for first in ("owner", "supervisor"):
            if first == "owner":
                sample = p.sampled_policy_violation(base)
            else:
                local = cases.supervisor_sample(base, "s-first")
                witnessed = cases.assert_edge(local, cases.classify(local).step)
                sample = cases.act(witnessed, p.Action.PROJECT_POLICY)
            projected = cases.settle(sample)
            self.verify_rollback(projected, base, "projected_policy_witness_missing")
        selected = cases.settle(cases.act(base, p.Action.ABANDON))
        role = p.PROFILE_SCRATCH[0]
        removed = cases.act(selected, p.Action.REMOVE_PATHS, role)
        completed = cases.complete_role(selected, role)
        self.verify_rollback(completed, removed, "completed_request_authorization_missing")
        requested = cases.settle(cases.act(removed, p.Action.REQUEST, role))
        restarted = cases.settle(p.host_restart(requested, 1))
        disposed = cases.act(restarted, p.Action.DISPOSE, role)
        self.verify_rollback(disposed, removed, "owner_disposition_authorization_missing")
        projected = cases.settle(disposed)
        self.assertEqual(cases.settle(self.verify_rollback(projected, disposed)), projected)

    def test_RB01_rescission_nonce_and_replacement_peers(self):
        base = cases.enroll(cases.owner_selected())
        raw = cases.act(base, p.Action.PREPARE)
        J = cases.assert_edge(raw, cases.classify(raw).step)
        rescission = cases.act(J, p.Action.RESCIND)
        for current in (rescission, cases.assert_edge(rescission, cases.classify(rescission).step)):
            observed = self.verify_rollback(current, J)
            self.assertEqual(cases.settle(p.process_crash(observed)), cases.settle(p.process_crash(J)))
        again = cases.act(cases.settle(rescission), p.Action.PREPARE)
        later_J = cases.assert_edge(again, cases.classify(again).step)
        later_A = cases.assert_edge(later_J, cases.classify(later_J).step)
        self.verify_rollback(later_J, raw, "prepared_journal_missing_or_stale")
        self.verify_rollback(later_A, raw, "prepared_authority_mismatch")
        self.verify_rollback(later_J, rescission, "rescission_cleanup_unverified")
        selected = cases.select(base)
        for role in p.PROFILE_SCRATCH:
            selected = cases.complete_role(selected, role)
        released = cases.release(selected)
        stage = p._directory(released, "stage")
        changed = cases.changed_directory(released, "stage", inode=stage.inode + 12345,
                                          object_id="replacement-stage", final="", temporary="")
        authorized = cases.act(changed, p.Action.AUTHORIZE_REREGISTER)
        captured = cases.act(authorized, p.Action.REREGISTER)
        self.verify_rollback(captured, authorized, "directory_continuity_unproved")
        intent = cases.assert_edge(captured, cases.classify(captured).step)
        visible = cases.assert_edge(intent, cases.classify(intent).step)
        rolled = self.verify_rollback(visible, captured)
        self.assertEqual(cases.classify(rolled).reason, "nonce_present_without_registration_intent")

    def test_W04a_returned_file_and_parent_sync_errors(self):
        import stat
        from unittest.mock import patch

        sync = os.fsync
        for parent_fault in (False, True):
            self.seed(EMPTY)

            def fail(fd):
                if stat.S_ISDIR(os.fstat(fd).st_mode) == parent_fault:
                    raise OSError("fixture ledger sync fault")
                sync(fd)

            with patch("upms.gateb_ledger.os.fsync", side_effect=fail):
                with self.assertRaisesRegex(OSError, "fixture ledger sync fault"):
                    self.append(EMPTY.tails, ledger_row())
            if parent_fault:
                with self.assertRaisesRegex(p.Refused, "ledger_expected_tails_changed"):
                    self.append(EMPTY.tails, ledger_row())
                self.assertEqual(self.read().ledger.records, (ledger_row(),))
            else:
                self.assertEqual(self.read(), EMPTY)
                self.assertEqual(self.append(EMPTY.tails, ledger_row()).ledger.records, (ledger_row(),))

    def test_I02_each_exact_intent_replayed_from_whole_ledger_rollback(self):
        observed = set()
        for state in principals():
            saved = state.container.phase_intent
            if saved is None or saved.previous != state.ledger.tail:
                continue
            choice = saved.data[0] if saved.kind == p.Phase.SELECTED else "start"
            if choice in observed:
                continue
            observed.add(choice)
            projected = Projection(state.container.authority, saved, state.container.retained_intent,
                                   state.container.journal, state.container.stage_marker)
            self.seed_peers(projected)
            current = Chains(state.ledger, state.policy_log)
            self.seed(current)
            step = cases.classify(state).step
            self.assertIs(step.operation, p.Operation.APPEND_PHASE_INTENT)
            self.append(current.tails, saved)
            self.seed(current)
            disk = self.read()
            peer = self.projections.read()
            replay = replace(state, ledger=disk.ledger, policy_log=disk.policy,
                             container=replace(state.container, phase_intent=peer.phase_intent))
            next_step = cases.classify(replay).step
            self.assertIs(next_step.operation, p.Operation.APPEND_PHASE_INTENT)
            self.assertEqual(next_step.after.ledger.records[-1], saved)
            self.assertEqual(self.append(disk.tails, saved).ledger.records[-1], saved)
            lost = replace(next_step.after, container=replace(next_step.after.container, phase_intent=None))
            self.assertEqual(cases.classify(lost).reason, "phase_intent_missing_after_append")
        self.assertEqual(observed, {"start", p.Check.ABANDON, p.Check.FORWARD, p.Check.CORRECTED})
