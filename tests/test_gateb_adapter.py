"""R13 adapter boundary tests. Model fixture histories carry classifier credit."""

from dataclasses import replace
from contextlib import ExitStack
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tests import test_gateb_protocol as cases
from tests.test_gateb_host import AT, BOOT, LUKS, fs_uuid, put
from tests.test_gateb_ledger import EMPTY, locked, principals
from upms import gateb_adapter as s
from upms import gateb_host as host
from upms import gateb_lock as locks
from upms import gateb_protocol as p
from upms.gateb_ledger import Chains, Document, LedgerStore, Projections, _authority
from upms.gateb_owner_records import ScratchObservation


CLEAN = (host.Status.OK,) * 7
FIRST = "d" * 64
LOCATOR = "/outside/ledger.json"
SERIALS = ("format\t8\n" + "".join(f"generation_serial\t{name}\t2\n" for name in locks.ROLES[1:])
           + "restore_serial\t0\n")
ENROLLMENT = p.Enrollment("example", "enrollment-1", LOCATOR, FIRST, "pending")


class AdapterFixture(unittest.TestCase):
    def setUp(self):
        self.addCleanup(os.umask, os.umask(0o022))
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="gateb-adapter-")))
        (self.root / "run").mkdir()
        with locked(self.root, "O"):
            pass
        self.public = self.root / "etc/upms-luks.d"
        put(self.public / "instance.tsv", f"example\t{LOCATOR}\n")
        self.switch = put(self.public / "gate-b-enable", "enabled\n")
        self.serials = put(self.public / "serials.tsv", SERIALS)
        put(self.root / "proc/sys/kernel/random/boot_id", BOOT + "\n")
        self.marker = self.root / "run/upms-luks/ready"
        self.ready = BOOT + "\n" + "".join(f"{name} 1 {fs_uuid(i)}\n" for i, name in enumerate(locks.ROLES))
        put(self.marker, self.ready)
        self.rows = "format\t8\n" + f"boot_state\t{BOOT}\tready\n"
        for i, name in enumerate(locks.ROLES):
            kind, protection = ("luks2", LUKS) if i == 0 else ("plain-ephemeral", "-")
            self.rows += (f"cur\t{name}\t1\t{kind}\t{protection}\t{fs_uuid(i)}\t/var/lib/upms-luks/{name}.img"
                          f"\t8G\t{AT}\tyes\tno\tyes\n")
        self.manifest = self.public / "manifest.tsv"
        self.seed_manifest(ENROLLMENT)
        self.path = self.root / LOCATOR.lstrip("/")
        self.path.parent.mkdir(mode=0o700)
        self.path.write_bytes(EMPTY.encode())
        self.pins = {}
        self.dirs = []
        self.slots = []
        for i, role in enumerate(p.ROLES):
            persistent = role in p.PERSISTENT_ROLES
            directory = self.root / "pinned" / role.replace(":", "-")
            directory.mkdir(parents=True)
            fd = os.open(directory, os.O_DIRECTORY | os.O_CLOEXEC)
            self.addCleanup(os.close, fd)
            self.pins[role] = directory, fd
            measured = replace(cases.directory(role, None if persistent else 1),
                               inode=os.fstat(fd).st_ino, filesystem=fs_uuid(0 if persistent else i - 2))
            if persistent:
                self.dirs.append(measured)
            else:
                self.slots.append(ScratchObservation(role, 1, measured))
        self.projections = Projections(
            self.document("custody", "authority"),
            self.document("custody", "journal"),
            self.document("stage", "marker"),
        )
        self.adapter = s.SupervisorAdapter(self.projections, None)
        self.target = s.Target("example", self.dirs[0])
        self.enterContext(patch.object(s, "_different_filesystems", return_value=True))
        self.policy = CLEAN
        self.incident = ""
        self.proofs = lambda current: current
        self.event_calls = []

    def seed_manifest(self, line=None, *, tail="policy_guard\tno\t-\n"):
        rows = self.rows + tail
        if line is not None:
            rows += ("enrollment\t" + "\t".join((line.instance, line.identity, line.ledger_path,
                                                   line.authorization, line.status)) + "\n")
        self.manifest.write_text(rows)

    def document(self, role, name):
        return Document(self.pins[role][1], name, (os.geteuid(),), name,
                        lambda: self.session.revalidate(self.acquisition))

    def verify_ready(self, acquisition, raw):
        if raw != self.ready.encode():
            raise ValueError("fixture marker changed")
        return BOOT, [(name, 1, fs_uuid(i)) for i, name in enumerate(locks.ROLES)], ()

    def acquire(self):
        return locks.acquire(self.root, actor="S", fixture=True, verifier=self.verify_ready)

    def session_for(self, acquisition):
        return locks.descriptor_session(acquisition, self.pins, lambda lock, role, fd: True)

    def connect(self):
        self.acquisition = self.enterContext(self.acquire())
        self.session = self.enterContext(self.session_for(self.acquisition))

    def attest(self, state, acquisition):
        measured = cases.evidence(state)
        proofs = tuple(replace(item, digest=FIRST) if item.check == p.Check.FIRST else item
                       for item in measured.attestations)
        if self.incident:
            proofs += (p.Attestation(p.Check.POLICY, p.Actor.SUPERVISOR, "a" * 64, incident=self.incident),)
        return self.proofs(replace(measured, attestations=proofs, lifecycle_session=acquisition.identity))

    def observe(self, target, acquisition):
        return s.HostObservation(self.session, tuple(self.dirs), tuple(self.slots), (), (),
                                 self.attest, self.policy, self.incident)

    def actual(self):
        return self.adapter._snapshot(self.target, self.acquisition, self.observe)[0]

    def plan(self, action):
        return self.adapter.plan(action, self.target, self.acquisition, self.observe)

    def next(self):
        return self.adapter.reconcile_one(self.target, self.acquisition, self.observe)

    def execute(self, plan, point=None):
        return self.adapter.execute(plan, self.observe, self.acquisition, point=point or self.event_calls.append)

    def store_snapshot(self):
        docs = (self.projections.authority, self.projections.journal, self.projections.marker)
        lease = self.path.with_name(self.path.name + ".lease")
        info = lease.stat() if lease.exists() else None
        return (self.path.read_bytes(), *(doc.read() for doc in docs),
                (info.st_dev, info.st_ino, info.st_mtime_ns, info.st_ctime_ns, lease.read_bytes()) if info else None)

    def write_chains(self, state):
        self.path.write_bytes(Chains(state.ledger, state.policy_log).encode())

    def write_peers(self, projection):
        for document, raw in ((self.projections.authority, _authority(projection)),
                              (self.projections.journal,
                               None if projection.journal is None else p._record_bytes(projection.journal)),
                              (self.projections.marker,
                               None if projection.stage_marker is None else p._record_bytes(projection.stage_marker))):
            parent = next(path for path, fd in self.pins.values() if fd == document.parent)
            path = parent / document.name
            if raw is None:
                path.unlink(missing_ok=True)
            else:
                path.write_bytes(raw)

    def enrolled(self):
        self.execute(self.plan(p.Action.ENROLL))
        self.seed_manifest(replace(ENROLLMENT, status="active"))

    def prepared_classifier(self):
        self.enrolled()
        prepared = cases.prepare(self.actual())
        self.write_chains(prepared)
        self.write_peers(s._projection(prepared.container))
        self.dirs = list(prepared.container.directories)
        self.slots = [replace(item, directory=slot.directory) for item, slot in zip(self.slots, prepared.scratches)]
        self.target = replace(self.target, live=self.dirs[0])
        return prepared

    def test_W04f_W10a_first_enrollment_and_prepared_projection(self):
        self.connect()
        self.assertFalse(self.adapter.ordinary(self.target, self.acquisition, self.observe).admitted)
        self.assertEqual(self.next().reason, "awaiting_explicit_first_enrollment")
        pending = self.execute(self.plan(p.Action.ENROLL))
        self.assertEqual(pending.ledger.records[0].data, ("example", "enrollment-1", LOCATOR, FIRST))
        continuation = self.next()
        self.assertIsNone(continuation.plan)
        self.assertIs(continuation.owner_step.operation, p.Operation.ACTIVATE_ENROLLMENT)
        self.seed_manifest(replace(ENROLLMENT, status="active"))
        self.assertTrue(self.adapter.ordinary(self.target, self.acquisition, self.observe).admitted)
        self.execute(self.plan(p.Action.PREPARE))
        for operation in (p.Operation.PROJECT_PREPARED_JOURNAL, p.Operation.PROJECT_PREPARED_AUTHORITY,
                          p.Operation.INSTALL_STAGE_FENCE, p.Operation.SETTLE_PREPARED):
            self.assertFalse(self.adapter.ordinary(self.target, self.acquisition, self.observe).admitted)
            plan = self.next().plan
            self.assertIs(plan.step.operation, operation)
            self.execute(plan)
        self.assertFalse(self.adapter.ordinary(self.target, self.acquisition, self.observe).admitted)
        self.assertIs(self.next().plan.step.operation, p.Operation.BEGIN_NONCE_REGISTRATION)

    def test_W02_P03_owner_actor_and_reacquisition_invalidates_plan(self):
        with self.acquire() as initial:
            self.acquisition = initial
            with self.session_for(initial) as pins:
                self.session = pins
                plan = self.plan(p.Action.ENROLL)
                wrong = replace(plan, step=replace(plan.step, actor=p.Actor.OWNER_TOOL))
                with self.assertRaisesRegex(p.Refused, "wrong_actor"):
                    self.execute(wrong)
                with self.acquire() as fresh:
                    self.acquisition = fresh
                    with self.assertRaisesRegex(p.Refused, "supervisor_lifecycle_session_changed"):
                        self.execute(plan)
                    self.assertEqual(self.path.read_bytes(), EMPTY.encode())
                    self.execute(self.plan(p.Action.ENROLL))

    def test_W02_P03_stale_state_descriptor_and_producer(self):
        self.connect()
        plan = self.plan(p.Action.ENROLL)
        with self.session_for(self.acquisition) as session:
            old = self.session
            self.session = session
            with self.assertRaisesRegex(p.Refused, "descriptor_session_changed"):
                self.execute(plan)
            self.session = old
        self.proofs = lambda current: replace(current, lifecycle_session="wrong")
        with self.assertRaisesRegex(p.Refused, "stale_producer_evidence"):
            self.execute(plan)
        self.proofs = lambda current: current
        self.seed_manifest(replace(ENROLLMENT, identity="changed"))
        with self.assertRaisesRegex(p.Refused, "stale_step"):
            self.execute(plan)
        self.assertEqual(self.path.read_bytes(), EMPTY.encode())

    def test_R9_W02_P01_P03_proof_withdraw_conflict_both_orders_wrong_scope(self):
        self.connect()
        plan = self.plan(p.Action.ENROLL)
        for transform, reason in (
            (lambda proof, rest: rest, "recorded_proof_revalidation_required"),
            (lambda proof, rest: (*rest, replace(proof, digest="e" * 64)), "recorded_proof_revalidation_required"),
            (lambda proof, rest: (*rest, replace(proof, role="live")), "recorded_proof_revalidation_required"),
            (lambda proof, rest: (*rest, proof, replace(proof, digest="e" * 64)), "conflicting_attestations"),
            (lambda proof, rest: (*rest, replace(proof, digest="e" * 64), proof), "conflicting_attestations"),
        ):
            def mutate(measured):
                first, = (proof for proof in measured.attestations if proof.check is p.Check.FIRST)
                rest = tuple(proof for proof in measured.attestations if proof is not first)
                return replace(measured, attestations=transform(first, rest))
            self.proofs = mutate
            with self.assertRaisesRegex(p.Refused, reason):
                self.execute(plan)
            with self.assertRaisesRegex(p.Refused, "conflicting_attestations" if reason.startswith("conflicting")
                                       else "current_proof_required"):
                self.plan(p.Action.ENROLL)
            self.assertEqual(self.path.read_bytes(), EMPTY.encode())
        self.proofs = lambda current: current
        self.execute(plan)

    def test_W02_P03_fresh_unrecorded_preflight_and_clean_sample(self):
        self.connect()
        self.enrolled()
        plan = self.plan(p.Action.PREPARE)
        self.policy = (host.Status.VIOLATION, *CLEAN[1:])
        with self.assertRaisesRegex(p.Refused, "current_clean_policy_sample_required"):
            self.execute(plan)
        self.policy = CLEAN
        self.proofs = lambda current: cases.with_proof_digest(current, p.Check.PREPARE, "changed")
        with self.assertRaisesRegex(p.Refused, "registration_preflight_revalidation_required"):
            self.execute(plan)
        self.assertEqual(len(self.actual().ledger.records), 1)

    def test_G02_W12_every_explicit_gate_before_effect_and_closed_switch_rechecked(self):
        self.connect()
        starting = self.path.read_bytes()
        for transaction in (s.Transaction.LAUNCH, s.Transaction.RETIRE, s.Transaction.CLOSE,
                            s.Transaction.CLOSE_SUCCESSOR, s.Transaction.NONCE_CLEANUP, s.Transaction.TEARDOWN):
            with self.subTest(transaction=transaction):
                target = replace(self.target, transaction=transaction)
                with patch.object(self.adapter, "_snapshot", side_effect=AssertionError("gate ran late")):
                    self.assertEqual(self.adapter.ordinary(target, self.acquisition, self.observe).reason,
                                     "protected_transaction_held_by_b0d")
                    self.assertEqual(self.adapter.reconcile_one(target, self.acquisition, self.observe).reason,
                                     "protected_transaction_held_by_b0d")
                    with self.assertRaisesRegex(p.Refused, "protected_transaction_held_by_b0d"):
                        self.adapter.plan(p.Action.ENROLL, target, self.acquisition, self.observe)
        for action in (p.Action.READER, p.Action.REMOVE_PATHS, p.Action.REQUEST, p.Action.CLOSE, p.Action.ADOPT):
            with self.assertRaisesRegex(p.Refused, "protected_transaction_held_by_b0d"):
                self.plan(action)
        valid = self.plan(p.Action.ENROLL)
        self.switch.write_text("disabled\n")
        with self.assertRaisesRegex(p.Refused, "gate_b_enablement_closed"):
            self.plan(p.Action.ENROLL)
        with self.assertRaisesRegex(p.Refused, "gate_b_enablement_closed"):
            self.execute(valid)
        self.assertEqual(self.path.read_bytes(), starting)
        self.assertFalse(self.path.with_name("ledger.json.lease").exists())

    def test_W03b_W08_owner_serial_scope_and_journal_are_independent(self):
        self.connect()
        before = self.path.read_bytes()
        for text, reason in (
            (SERIALS.replace("verify\t2", "verify\t3"), "generation_history_missing"),
            (SERIALS.replace("restore_serial\t0", "restore_serial\t1"), "restore_history_missing"),
            (SERIALS.replace("diag\t2", "diag\t02"), "invalid_owner_serial_document"),
        ):
            self.serials.write_text(text)
            self.assertEqual(self.next().reason, reason)
        self.serials.unlink()
        self.assertEqual(self.next().reason, "owner_serial_document_missing")
        self.serials.write_text(SERIALS)
        put(self.public / "publication.json", "pending\n")
        self.assertIn("owner publication unresolved", self.next().reason)
        (self.public / "publication.json").unlink()
        self.seed_manifest(replace(ENROLLMENT, ledger_path="/wrong"))
        self.assertEqual(self.next().reason, "enrollment_binding_mismatch")
        self.assertEqual(before, self.path.read_bytes())

    def test_W23_W24a_policy_violation_and_unproved_readiness(self):
        self.connect()
        self.marker.unlink()
        for index in range(len(CLEAN)):
            self.policy = (*CLEAN[:index], host.Status.VIOLATION, *CLEAN[index + 1:])
            self.incident = f"sample-{index}"
            plan = self.next().plan
            self.assertEqual(plan.step.operation, p.Operation.RECORD_POLICY_WITNESS)
            self.assertFalse(self.adapter.ordinary(self.target, self.acquisition, self.observe).admitted)
        self.switch.write_text("disabled\n")
        plan = self.next().plan
        self.assertEqual(plan.step.operation, p.Operation.RECORD_POLICY_WITNESS)
        actual = self.execute(plan)
        row, = actual.policy_log.records
        self.assertEqual(row.data, ("sample-6", tuple((role, 1) for role in p.PROFILE_SCRATCH),
                                    "a" * 64, "supervisor"))
        self.incident = ""
        self.switch.write_text("enabled\n")
        self.assertEqual(self.next().reason, "supervisor_policy_incident_awaiting_owner_projection")
        with locked(self.root) as lock:
            self.assertEqual(LedgerStore(self.path, lock).read().policy, actual.policy_log)

    def test_W24a_supervisor_witness_precedes_holds(self):
        self.connect()
        self.enrolled()
        good_dirs, before = self.dirs[:], self.store_snapshot()
        self.assertTrue(self.adapter.ordinary(self.target, self.acquisition, self.observe).admitted)
        for reason in ("readiness_unproved", "persistent_allocation_not_ready", "generation_history_missing",
                       "projected_policy_witness_missing", "invalid_authority_projection"):
            with self.subTest(reason=reason):
                self.path.write_bytes(before[0])
                self.dirs[:] = good_dirs
                self.marker.write_text(self.ready)
                self.serials.write_text(SERIALS)
                self.write_peers(s.Projection(None, None, None, None, None))
                self.seed_manifest(replace(ENROLLMENT, status="active"))
                if reason == "readiness_unproved":
                    self.marker.write_text("unproved\n")
                elif reason == "persistent_allocation_not_ready":
                    self.dirs[1] = replace(self.dirs[1], filesystem=fs_uuid(8))
                elif reason == "generation_history_missing":
                    self.serials.write_text(SERIALS.replace("verify\t2", "verify\t3"))
                elif reason == "projected_policy_witness_missing":
                    self.seed_manifest(replace(ENROLLMENT, status="active"), tail=(
                        f"policy_receipt\t{'b' * 64}\tolder-incident\tsupervisor\npolicy_guard\tno\t-\n"))
                else:
                    (self.pins["custody"][0] / "authority").write_bytes(b"not a projection")
                self.assertEqual(self.next().reason, reason)
                observed_before = self.store_snapshot()
                self.policy = (host.Status.VIOLATION, *CLEAN[1:])
                self.incident = "supervisor-sample"
                result = self.next()
                self.assertIs(result.outcome, p.Outcome.CONTINUE)
                self.assertIs(result.plan.step.operation, p.Operation.RECORD_POLICY_WITNESS)
                if reason == "readiness_unproved":
                    self.assertEqual(locks.observe_readiness(self.acquisition).status, "unproved")
                    self.assertIsNone(result.plan.step.before.readiness)
                    with patch.object(p, "may_serve", side_effect=AssertionError("passed unproved to admission")):
                        self.assertEqual(self.adapter.ordinary(self.target, self.acquisition, self.observe).reason,
                                         "readiness_unproved")
                    with self.assertRaisesRegex(p.Refused, "readiness_unproved"):
                        self.plan(p.Action.PREPARE)
                    self.assertEqual(self.adapter.validate(result.plan, self.observe, self.acquisition),
                                     result.plan.step.after)
                self.execute(result.plan)
                saved = Chains.decode(self.path.read_bytes())
                row, = saved.policy.records
                self.assertEqual(row.data, ("supervisor-sample", tuple((role, 1) for role in p.PROFILE_SCRATCH),
                                            "a" * 64, "supervisor"))
                self.assertEqual(saved.ledger, Chains.decode(before[0]).ledger)
                self.assertEqual(self.store_snapshot()[1:], observed_before[1:])
                self.policy, self.incident = CLEAN, ""
                held = self.next()
                self.assertEqual((held.outcome, held.reason), (p.Outcome.HOLD, reason))
                ordinary = self.adapter.ordinary(self.target, self.acquisition, self.observe)
                self.assertEqual((ordinary.admitted, ordinary.reason), (False, reason))

    def test_W24a_owner_publication_still_prevents_witness(self):
        self.connect()
        self.policy = (host.Status.VIOLATION, *CLEAN[1:])
        self.incident = "supervisor-sample"
        plan = self.next().plan
        put(self.public / "publication.json", "pending\n")
        before = self.store_snapshot()
        result = self.next()
        self.assertIs(result.outcome, p.Outcome.HOLD)
        self.assertIn("owner publication unresolved", result.reason)
        with self.assertRaisesRegex(locks.LockUnavailable, "owner publication unresolved"):
            self.execute(plan)
        self.assertEqual(self.store_snapshot(), before)

    def test_W24b_RB02_receipt_requires_exact_durable_witness(self):
        self.connect()
        self.enrolled()
        self.marker.unlink()
        refs = "\t".join(f"{role}\t1" for role in locks.ROLES[1:])
        owner_prefix = f"incident\towner-sample\t{refs}\npolicy_guard\tyes\towner-sample\n"
        active = replace(ENROLLMENT, status="active")
        self.seed_manifest(active, tail=owner_prefix)
        plan = self.next().plan
        self.assertEqual(plan.step.operation, p.Operation.RECORD_POLICY_WITNESS)
        actual = self.execute(plan)
        row, = actual.policy_log.records
        self.assertEqual(row.data[0], "owner-sample")
        self.assertEqual(len(row.data), 3)
        receipt = f"policy_receipt\t{row.digest}\towner-sample\towner_tool\n"
        self.seed_manifest(active, tail=owner_prefix + receipt)
        self.assertEqual(self.actual().policy_projected, (row.digest,))
        self.seed_manifest(active, tail=owner_prefix + receipt.replace("owner_tool", "supervisor"))
        self.assertEqual(self.next().reason, "policy_receipt_binding_mismatch")
        self.seed_manifest(active, tail=owner_prefix + receipt)
        self.path.write_bytes(Chains(actual.ledger, p.Ledger()).encode())
        self.assertEqual(self.next().reason, "projected_policy_witness_missing")

    def witness_fixture(self):
        self.connect()
        self.policy = (host.Status.VIOLATION, *CLEAN[1:])
        self.incident = "supervisor-sample"

    def assert_witness_refused(self, reason, plan=None):
        before = self.store_snapshot()
        held = self.next()
        self.assertEqual((held.outcome, held.reason, held.plan), (p.Outcome.HOLD, reason, None))
        if plan is not None:
            with self.assertRaisesRegex(ValueError, reason):
                self.execute(plan)
        self.assertEqual(self.store_snapshot(), before)

    def test_W24a_witness_uses_manifest_current_and_only_intended_openings(self):
        self.witness_fixture()
        self.rows = "".join(line for line in self.rows.splitlines(keepends=True)
                            if not line.startswith(("cur\tverify\t", "cur\tdecompress\t")))
        self.rows += (f"opening\tverify\t1\t{fs_uuid(1)}\t{BOOT}\tyes\tno\n"
                      f"opening\tdecompress\t1\t{fs_uuid(2)}\t{BOOT}\tno\tno\n")
        self.seed_manifest()
        self.slots[:] = [replace(slot, mapping=7, directory=None) for slot in self.slots]
        before = self.store_snapshot()
        plan = self.next().plan
        self.assertEqual(plan.step.before.policy_sample[1], (("scratch:verify", 1), ("scratch:diag", 1)))
        self.assertEqual(self.store_snapshot(), before)

    def test_W24a_witness_refuses_open_owner_incident_and_clean_sample(self):
        self.witness_fixture()
        plan = self.next().plan
        refs = "\t".join(f"{role}\t1" for role in locks.ROLES[1:])
        self.seed_manifest(tail=f"incident\towner-sample\t{refs}\npolicy_guard\tyes\towner-sample\n")
        self.assert_witness_refused("supervisor_policy_sample_unverified", plan)
        self.seed_manifest()
        self.policy = CLEAN
        self.assert_witness_refused("supervisor_policy_sample_unverified", plan)

    def test_W24a_witness_refuses_unproved_external_anchor(self):
        self.witness_fixture()
        plan = self.next().plan
        with patch.object(s, "_different_filesystems", return_value=False):
            self.assert_witness_refused("external_ledger_filesystem_unproved", plan)
        original = self.dirs[:]
        for changes in ({"inode": 0}, {"filesystem": fs_uuid(8)}):
            with self.subTest(changes=changes):
                self.dirs[:] = [replace(directory, **changes) for directory in original]
                self.assert_witness_refused("external_ledger_filesystem_unproved", plan)

    def test_W24a_witness_refuses_lost_non_anchor_pin(self):
        self.witness_fixture()
        plan = self.next().plan
        stage = self.pins["stage"][0]
        stage.rename(stage.with_name("displaced"))
        stage.mkdir()
        before = self.store_snapshot_without_documents()
        result = self.next()
        self.assertEqual((result.outcome, result.reason),
                         (p.Outcome.HOLD, "directory path no longer resolves to its pin"))
        with self.assertRaisesRegex(locks.LockUnavailable, "descriptor session ended"):
            self.execute(plan)
        self.assertEqual(self.store_snapshot_without_documents(), before)

    def store_snapshot_without_documents(self):
        """Measure the original projection paths directly after their session fails."""
        lease = self.path.with_name(self.path.name + ".lease")
        info = lease.stat() if lease.exists() else None
        paths = (self.path, self.pins["custody"][0] / "authority", self.pins["custody"][0] / "journal",
                 self.pins["stage"][0].with_name("displaced") / "marker")
        return (*(path.read_bytes() if path.exists() else None for path in paths),
                (info.st_dev, info.st_ino, info.st_mtime_ns, info.st_ctime_ns, lease.read_bytes()) if info else None)

    def test_W24a_witness_refuses_misbound_receipt(self):
        self.witness_fixture()
        recorded = self.execute(self.next().plan)
        row, = recorded.policy_log.records
        self.incident = "next-incident"
        for identity, origin in (("wrong", "supervisor"), (row.data[0], "owner_tool")):
            with self.subTest(identity=identity, origin=origin):
                self.seed_manifest(tail=f"policy_receipt\t{row.digest}\t{identity}\t{origin}\npolicy_guard\tno\t-\n")
                self.assert_witness_refused("policy_receipt_binding_mismatch")

    def test_W24a_witness_refuses_receipted_identity_after_lone_rollback(self):
        self.witness_fixture()
        original = self.next().plan
        recorded = self.execute(original)
        row, = recorded.policy_log.records
        self.seed_manifest(tail=f"policy_receipt\t{row.digest}\t{self.incident}\tsupervisor\npolicy_guard\tno\t-\n")
        self.path.write_bytes(EMPTY.encode())
        incident = self.incident
        self.incident = ""
        self.assert_witness_refused("projected_policy_witness_missing")
        self.incident = incident
        self.assert_witness_refused("supervisor_policy_sample_unverified", original)
        self.incident = ""
        self.assert_witness_refused("projected_policy_witness_missing")

    def test_W24a_witness_plan_tampering_refuses_before_lease(self):
        self.witness_fixture()
        plan = self.next().plan
        before = self.store_snapshot()
        forged = replace(plan, step=replace(plan.step, after=plan.step.before))
        with self.assertRaisesRegex(p.Refused, "planned_effect_changed"):
            self.execute(forged)
        self.assertEqual(self.store_snapshot(), before)

    def test_I01_I02_exact_intent_write_order_and_rollback(self):
        self.connect()
        self.prepared_classifier()
        for choice in (p.Action.START, p.Action.ABANDON):
            with self.subTest(choice=choice):
                current = self.actual()
                if choice is p.Action.START:
                    current = cases.act(current, p.Action.INVENTORY)
                    current = cases.act(current, p.Action.READER)
                    current = cases.act(current, p.Action.IMAGE)
                seed = s._projection(current.container)
                self.write_chains(current)
                self.write_peers(seed)
                intent_plan = self.plan(choice)
                self.event_calls.clear()
                with_intent = self.execute(intent_plan)
                exact = with_intent.container.phase_intent
                append = self.next().plan
                self.assertEqual(append.step.operation, p.Operation.APPEND_PHASE_INTENT)
                appended = self.execute(append)
                self.assertEqual(appended.ledger.records[-1], exact)
                self.assertLess(self.event_calls.index("authority-after-parent-sync"),
                                self.event_calls.index("phase-intent-confirmed-durable"))
                self.assertLess(self.event_calls.index("phase-intent-confirmed-durable"),
                                self.event_calls.index("ledger-before-file-sync"))
                self.write_chains(current)
                replay = self.next().plan
                self.assertEqual(replay.step.after.ledger.records[-1], exact)
                self.execute(replay)
                self.write_peers(seed)
                self.assertEqual(self.next().reason, "phase_intent_missing_after_append")
                self.write_chains(current)

    def test_external_device_scope_is_required_before_enrollment(self):
        self.connect()
        with patch.object(s, "_different_filesystems", return_value=False):
            with self.assertRaisesRegex(p.Refused, "external_ledger_filesystem_unproved"):
                self.plan(p.Action.ENROLL)
        self.assertEqual(self.path.read_bytes(), EMPTY.encode())

    def test_P02_earlier_attempt_digest_cannot_be_relabelled_before_first_recording(self):
        first = cases.select(cases.enroll(cases.owner_selected()))
        for role in p.PROFILE_SCRATCH:
            first = cases.complete_role(first, role)
        released = cases.release(first)
        second = cases.act(released, p.Action.PREPARE)
        second = cases.assert_edge(second, cases.classify(second).step)
        old = cases.fact(first, p.Phase.SELECTED).data[-1]
        evidence = cases.with_proof_digest(cases.evidence(second), p.Check.ABANDON, old)
        with self.assertRaisesRegex(p.Refused, "current_proof_required"):
            p.begin(second, p.Action.RESCIND, s._discard_earlier_attempt_proofs(second, evidence),
                    actor=p.Actor.SUPERVISOR)
        exact = s._discard_earlier_attempt_proofs(second, cases.evidence(second))
        self.assertEqual(p.begin(second, p.Action.RESCIND, exact, actor=p.Actor.SUPERVISOR).operation,
                         p.Operation.RESCIND_PREPARED)

    def test_I01_next_run_resyncs_visible_intent_before_every_append(self):
        self.connect()
        self.prepared_classifier()
        intent = self.execute(self.plan(p.Action.ABANDON))
        append = self.next().plan
        inode = (self.pins["custody"][0] / "authority").stat().st_ino
        parent = os.fstat(self.projections.authority.parent).st_ino
        real_fsync = os.fsync
        for fault in (inode, parent):
            observed = []

            def failed(fd):
                current = os.fstat(fd).st_ino
                if current in (inode, parent):
                    observed.append(current)
                if current == fault:
                    raise OSError("authority file or parent sync failure")
                return real_fsync(fd)

            with patch("upms.gateb_ledger.os.fsync", side_effect=failed):
                with self.assertRaisesRegex(OSError, "authority file or parent sync failure"):
                    self.execute(append)
            self.assertEqual(self.actual().ledger, intent.ledger)
            self.assertEqual(self.next().plan.step.after.ledger.records[-1], intent.container.phase_intent)
            self.assertEqual(observed, [inode] if fault == inode else [inode, parent])
        self.assertEqual(self.execute(append).ledger.records[-1], intent.container.phase_intent)

    def test_W24a_catalogues_policy_witness_before_history_conflict(self):
        self.connect()
        self.marker.unlink()
        before = self.actual()
        corrupt = replace(before, ledger=replace(before.ledger, tail="a" * 64))
        self.policy = (host.Status.VIOLATION, *CLEAN[1:])
        self.incident = "policy-violation"
        evidence = self.attest(corrupt, self.acquisition)
        local = p.sample_supervisor_policy_violation(corrupt, self.incident, evidence)
        legal = p.reconcile(local, replace(evidence, state=local, policy_sample_clean=False))
        self.assertIs(legal.step.operation, p.Operation.RECORD_POLICY_WITNESS)
        self.write_chains(corrupt)
        self.assertEqual(self.next().reason, "ledger_missing_or_chain_broken")
        self.assertEqual(self.path.read_bytes(), Chains(corrupt.ledger, before.policy_log).encode())

    def test_G03e_G03f_supplied_requests_halt_before_publication_or_unlink(self):
        self.connect()
        role = p.PROFILE_SCRATCH[0]
        selected = cases.select(cases.enroll(cases.owner_selected()))
        removed = cases.act(selected, p.Action.REMOVE_PATHS, role)
        requested = cases.act(removed, p.Action.REQUEST, role)
        complete = cases.complete_role(selected, role, adopt=False)
        acknowledged = cases.act(complete, p.Action.ADOPT, role)
        for state, allowed_model_step in ((requested, p.Operation.PUBLISH_RETIREMENT_REQUEST),
                                          (acknowledged, p.Operation.REMOVE_ACKNOWLEDGED_REQUEST)):
            with self.subTest(step=allowed_model_step):
                measured = replace(cases.evidence(state), lifecycle_session=self.acquisition.identity)
                self.assertEqual(p.reconcile(state, measured).step.operation, allowed_model_step)
                with self.assertRaisesRegex(p.Refused, "protected_transaction_held_by_b0d"):
                    self.adapter._reconcile(self.target, state, measured, self.acquisition)
        self.assertEqual(self.path.read_bytes(), EMPTY.encode())
        self.assertFalse(self.path.with_name("ledger.json.lease").exists())

    def test_G03_partial_nonce_cleanup_is_held(self):
        self.connect()
        state = cases.act(cases.enroll(cases.owner_selected()), p.Action.PREPARE)
        step = cases.classify(state).step
        while step.operation is not p.Operation.WRITE_NONCE_TEMPORARY:
            state = cases.assert_edge(state, step)
            step = cases.classify(state).step
        partial = cases.changed_directory(state, step.role, temporary="partial")
        evidence = replace(cases.evidence(partial), lifecycle_session=self.acquisition.identity)
        self.assertIs(p.reconcile(partial, evidence).step.operation, p.Operation.REMOVE_PARTIAL_NONCE_TEMPORARY)
        before = self.store_snapshot()
        with self.assertRaisesRegex(p.Refused, "protected_transaction_held_by_b0d"):
            self.adapter._reconcile(self.target, partial, evidence, self.acquisition)
        self.assertEqual(self.store_snapshot(), before)

    def test_D1_explicit_reconciliation_and_specialized_owner_operation_inventories(self):
        explicit_s = set("""
            admit_ordinary_entry first_enrollment prepared rescind_prepared register_copy_obligation
            verify_image migration_started first_migration_write fence_retained_original
            select_no_write_original select_forward_original select_corrected_stage
            verify_scratch_path_removal request_retirement acknowledge_and_adopt_successor
            verify_image_disposition terminal_seal verify_terminal_accounting positive_release
            de_enrollment plan_re_registration attest_slot_exchange authorize_capture_reader
        """.split())
        explicit_o = set("""
            authorize_first_enrollment begin_owner_close owner_disposes_unavailable_scratch
            project_supervisor_policy_incident owner_resolves_unbound_scratch authorize_re_registration
        """.split())
        supervisor_store = set("""
            project_prepared_journal project_prepared_authority install_stage_fence settle_prepared
            project_migration_started_authority project_migration_started_journal settle_migration_started
            project_selected_authority project_selected_journal settle_selected project_sealed_authority
            project_sealed_journal settle_sealed project_released_authority settle_released
            clear_released_journal clear_released_stage_marker clear_rescinded_journal finish_rescission
            project_retained_original_intent settle_retained_original_intent begin_nonce_registration
            resume_nonce_registration mark_registered record_policy_witness project_owner_disposition
            publish_phase_intent append_phase_intent
        """.split())
        supervisor_producer = set("""
            write_nonce_temporary sync_nonce_temporary remove_partial_nonce_temporary rename_nonce
            sync_visible_nonce sync_nonce_directory publish_retirement_request remove_acknowledged_request
        """.split())
        owner_handoffs = set("""
            activate_enrollment mark_enrollment_terminal record_restart_retirement retire_interrupted_open
            reserve_generation record_open_intent open_mapping publish_generation publish_readiness
            withdraw_retirement_readiness close_requested_mapping record_request_completion
            persist_generation_taint clear_policy_guard finish_policy_invalidation
        """.split())
        specialized_o = {"record_owner_restore", "withdraw_policy_readiness", "record_policy_incident"}
        reconciled = supervisor_store | supervisor_producer | owner_handoffs | specialized_o
        self.assertEqual({action.value for action in p.Action}, explicit_s | explicit_o)
        self.assertEqual(set(p._RECONCILIATION_OPERATIONS), reconciled)
        self.assertEqual({operation.value for operation in p.Operation}, explicit_s | explicit_o | reconciled)
        self.assertEqual({p.Operation(operation).value for operation in p._OWNER_OPERATIONS},
                         explicit_o | owner_handoffs | specialized_o)
        self.assertEqual(set(p._INTENT_ACTIONS), {p.Action.START, p.Action.ABANDON, p.Action.FORWARD,
                                                 p.Action.CORRECTED})

        gated_explicit = {"authorize_capture_reader", "verify_scratch_path_removal", "request_retirement",
                          "begin_owner_close", "acknowledge_and_adopt_successor"}
        gated_automatic = {"remove_partial_nonce_temporary", "publish_retirement_request",
                           "remove_acknowledged_request", "withdraw_retirement_readiness",
                           "close_requested_mapping", "record_request_completion"}
        self.assertEqual({action.value for action in s._GATED_ACTIONS}, gated_explicit)
        self.assertEqual({operation.value for operation in s._GATED_OPERATIONS}, gated_explicit | gated_automatic)
        self.assertEqual({operation.value for operation in s._OWNER_SAFETY},
                         {"record_restart_retirement", "retire_interrupted_open", "record_owner_restore",
                          "withdraw_policy_readiness", "persist_generation_taint", "clear_policy_guard",
                          "finish_policy_invalidation"})

        base = cases.enroll(cases.owner_selected())
        requested = cases.settle(cases.act(cases.act(cases.select(base), p.Action.REMOVE_PATHS, p.PROFILE_SCRATCH[0]),
                                          p.Action.REQUEST, p.PROFILE_SCRATCH[0]))
        self.assertIs(cases.plan(requested, p.Action.CLOSE, p.PROFILE_SCRATCH[0]).operation,
                      p.Operation.WITHDRAW_RETIREMENT_READINESS)
        self.assertIs(p.record_restore(base, "1", actor=p.Actor.OWNER_TOOL).operation,
                      p.Operation.RECORD_OWNER_RESTORE)
        withdrawn = p.withdraw_policy_readiness(base, actor=p.Actor.OWNER_TOOL)
        self.assertIs(withdrawn.operation, p.Operation.WITHDRAW_POLICY_READINESS)
        self.assertIs(p.record_policy_incident(withdrawn.after, "owner-sample", p._policy_affected(base),
                                               actor=p.Actor.OWNER_TOOL).operation, p.Operation.RECORD_POLICY_INCIDENT)
        restarted = p.host_restart(requested, 1)
        for name in ("reserve_generation", "record_open_intent", "open_mapping",
                     "publish_generation", "publish_readiness", "retire_interrupted_open"):
            step = p._step(restarted, name, restarted)
            with self.subTest(close_dependent=name):
                with self.assertRaisesRegex(p.Refused, "protected_transaction_held_by_b0d"):
                    s._operation_gate(restarted, step)

    def test_G02_allowed_owner_exception_controls_are_handoffs(self):
        self.connect()
        self.enrolled()
        self.marker.unlink()
        put(self.root / "proc/sys/kernel/random/boot_id", fs_uuid(9) + "\n")
        self.slots = [replace(slot, mapping=None, directory=None) for slot in self.slots]
        reference = replace(self.target, transaction=s.Transaction.RESTART_ACCOUNTING)
        self.switch.write_text("disabled\n")
        before = self.store_snapshot(), self.manifest.read_bytes()
        result = self.adapter.reconcile_one(reference, self.acquisition, self.observe)
        self.assertIs(result.owner_step.operation, p.Operation.RECORD_RESTART_RETIREMENT)
        self.assertIs(result.owner_step.actor, p.Actor.OWNER_TOOL)
        self.assertIsNone(result.plan)
        self.assertEqual(result.owner_step.after.scratches[0].generations[0].retired_by, "restart")
        # §B0.5 withdrawal and §B7.5 teardown run exclusively at the owner tool.
        for transaction in (s.Transaction.WITHDRAW_READINESS, s.Transaction.NEVER_ENROLLED_TEARDOWN):
            reference = replace(self.target, transaction=transaction)
            self.assertEqual(self.adapter.reconcile_one(reference, self.acquisition, self.observe).reason,
                             "independent_owner_action_required")
        self.assertEqual((self.store_snapshot(), self.manifest.read_bytes()), before)

    def test_W05_W06_W12_prepared_model_entry_prefixes(self):
        clean = cases.enroll(cases.owner_selected())
        prefix = cases.act(clean, p.Action.PREPARE)
        J = cases.assert_edge(prefix, cases.classify(prefix).step)
        A = cases.assert_edge(J, cases.classify(J).step)
        settled = cases.settle(A)
        for state, reason in ((prefix, "project_prepared_journal"), (J, "L+J_before_A_exact_reconciliation"),
                              (A, "install_stage_fence"),
                              (replace(A, container=replace(A.container, journal=None)), "J_missing_after_A"),
                              (replace(settled, container=replace(settled.container, authority=None)),
                               "settled_prepared_projection_missing_or_stale"),
                              (cases.changed_directory(settled, "live", inode=123456),
                               "directory_continuity_unproved")):
            with self.subTest(reason=reason):
                self.assertEqual(cases.classify(state).reason, reason)
                self.assertFalse(p.may_serve(state, cases.evidence(state)))
                for action in (p.Action.INVENTORY, p.Action.READER, p.Action.START, p.Action.WRITE,
                               p.Action.ABANDON, p.Action.SEAL, p.Action.RELEASE):
                    with self.assertRaises(p.Refused):
                        cases.plan(state, action)
        rescinded = cases.act(J, p.Action.RESCIND)
        self.assertEqual(cases.classify(rescinded).step.operation, p.Operation.CLEAR_RESCINDED_JOURNAL)
        cleared = cases.assert_edge(rescinded, cases.classify(rescinded).step)
        self.assertEqual(cases.classify(cleared).step.operation, p.Operation.FINISH_RESCISSION)
        with self.assertRaises(p.Refused):
            cases.plan(settled, p.Action.RESCIND)

    def test_W07_P08_release_proof_at_every_cleanup_and_ordinary_cut(self):
        release_cuts = [state for state in principals()
                        if cases.phase(state) is not None and cases.phase(state).kind == p.Phase.RELEASED]
        operations = set()
        for state in release_cuts:
            current = cases.evidence(state)
            good = p.reconcile(state, current)
            if good.step is not None:
                operations.add(good.step.operation)
            for proof in (cases.evidence(state, omit=p.Check.RELEASE),
                          cases.with_proof_digest(current, p.Check.RELEASE, "other"),
                          replace(current, attestations=tuple(
                              replace(proof, allocation=("foreign",)) if proof.check is p.Check.RELEASE else proof
                              for proof in current.attestations))):
                self.assertEqual(p.reconcile(state, proof).reason, "release_revalidation_required")
                self.assertFalse(p.may_serve(state, proof))
            if good.step is not None and good.step.actor is p.Actor.SUPERVISOR:
                with self.assertRaisesRegex(p.Refused, "release_revalidation_required|recorded_proof_revalidation_required"):
                    p.apply(state, good.step, actor=p.Actor.SUPERVISOR,
                            evidence=cases.evidence(state, omit=p.Check.RELEASE))
            if good.step is not None and good.step.operation is p.Operation.SETTLE_RELEASED:
                for damaged in (replace(state.container, journal=None), replace(state.container, stage_marker=None)):
                    self.assertEqual(cases.classify(replace(state, container=damaged)).reason,
                                     "release_fence_lost_before_settlement")
        self.assertEqual(operations, {p.Operation.PROJECT_RELEASED_AUTHORITY, p.Operation.SETTLE_RELEASED,
                                      p.Operation.CLEAR_RELEASED_JOURNAL, p.Operation.CLEAR_RELEASED_STAGE_MARKER})

    def test_P05_P07_written_intent_current_proofs_and_named_apply_refusals(self):
        checks = {p.Check.IMAGE, p.Check.ABANDON, p.Check.FORWARD, p.Check.CORRECTED}
        phases = set()
        for state in principals():
            intent = state.container.phase_intent
            if intent is None:
                continue
            check = p.Check.IMAGE if intent.kind == p.Phase.STARTED else p.Check(intent.data[0])
            phases.add(check)
            evidence = cases.evidence(state)
            good = p.reconcile(state, evidence)
            self.assertIn(good.step.operation, {p.Operation.APPEND_PHASE_INTENT,
                                               p.Operation.PROJECT_MIGRATION_STARTED_AUTHORITY,
                                               p.Operation.PROJECT_SELECTED_AUTHORITY})
            inputs = (check, p.Check.RETAIN, p.Check.EXCHANGE, p.Check.FORENSIC_GUARD) if (
                check is p.Check.CORRECTED) else (check,)
            for invalid in inputs:
                if invalid is p.Check.FORENSIC_GUARD:
                    changed = cases.evidence(state, omit=invalid)
                else:
                    changed = replace(evidence, attestations=tuple(
                        replace(proof, digest="substituted") if proof.check is invalid else proof
                        for proof in evidence.attestations))
                reason = {
                    p.Operation.APPEND_PHASE_INTENT: "phase_intent_revalidation_required",
                    p.Operation.PROJECT_MIGRATION_STARTED_AUTHORITY: "image_revalidation_required",
                    p.Operation.PROJECT_SELECTED_AUTHORITY: "selection_revalidation_required",
                }[good.step.operation]
                self.assertEqual(p.reconcile(state, changed).reason, reason, (check, invalid, good.step.operation))
                with self.assertRaisesRegex(p.Refused, reason if reason != "image_revalidation_required"
                                            else "recorded_proof_revalidation_required"):
                    p.apply(state, good.step, actor=p.Actor.SUPERVISOR, evidence=changed)
        self.assertEqual(phases, checks)

    def test_W02_R13_lifecycle_scope_target_and_descriptor_pins(self):
        with locks.acquire(self.root, actor="H", fixture=True) as host_lock:
            with patch.object(s, "read_owner_records", side_effect=AssertionError("actor checked late")):
                result = self.adapter.ordinary(self.target, host_lock, self.observe)
            self.assertEqual(result.reason, "supervisor_lifecycle_lock_required")
        self.connect()
        foreign = replace(self.target, instance="foreign")
        self.assertEqual(self.adapter.ordinary(foreign, self.acquisition, self.observe).reason,
                         "enrollment_binding_mismatch")
        changed = replace(self.target, live=replace(self.target.live, inode=500))
        self.assertEqual(self.adapter.ordinary(changed, self.acquisition, self.observe).reason,
                         "target_allocation_unproved")
        pinned, _ = self.pins["custody"]
        pinned.rename(pinned.with_name("moved-custody"))
        pinned.mkdir()
        self.assertEqual(self.next().reason, "directory path no longer resolves to its pin")

    def test_W02_mutated_plan_operation_and_pre_apply_actor_refuse(self):
        self.connect()
        plan = self.plan(p.Action.ENROLL)
        wrong_actor = replace(plan, step=replace(plan.step, actor=p.Actor.OWNER_TOOL))
        wrong_session = replace(plan, step=replace(plan.step, lifecycle_session="stale"))
        with patch.object(p, "apply", side_effect=AssertionError("gate checked after apply")):
            with self.assertRaisesRegex(p.Refused, "wrong_actor"):
                self.execute(wrong_actor)
            with self.assertRaisesRegex(p.Refused, "supervisor_lifecycle_session_changed"):
                self.execute(wrong_session)

    def test_W02_replan_rejects_altered_fields_before_writes(self):
        self.connect()
        plan = self.plan(p.Action.ENROLL)
        self.assertEqual(tuple(proof.check for proof in plan.step.recorded_proofs), (p.Check.FIRST,))
        after = p._append(plan.step.before, "enrolled", 0, "example", "forged-identity", LOCATOR, FIRST)
        for fields, reason in (
            ({"after": after}, "planned_effect_changed"),
            ({"recorded_proofs": ()}, "planned_effect_changed"),
            ({"selection_proofs": ("forged-selection-proof",)}, "planned_effect_changed"),
            ({"role": "stage"}, "wrong_action_scope"),
        ):
            with self.subTest(fields=tuple(fields)):
                before = self.store_snapshot()
                with self.assertRaisesRegex(p.Refused, reason):
                    self.execute(replace(plan, step=replace(plan.step, **fields)))
                self.assertEqual(self.store_snapshot(), before)

        self.enrolled()
        prepare = self.plan(p.Action.PREPARE)
        self.assertTrue(prepare.preflight)
        before = self.store_snapshot()
        with self.assertRaisesRegex(p.Refused, "registration_preflight_revalidation_required"):
            self.execute(replace(prepare, preflight=frozenset()))
        self.assertEqual(self.store_snapshot(), before)
        self.execute(prepare)
        projection = self.next().plan
        before = self.store_snapshot()
        for altered in (replace(projection, generation=99),
                        replace(projection, step=replace(projection.step, role="stage"))):
            with self.assertRaisesRegex(p.Refused, "planned_effect_changed"):
                self.execute(altered)
            self.assertEqual(self.store_snapshot(), before)

    def test_W02_replan_refuses_removed_owner_receipt(self):
        self.connect()
        self.policy = (host.Status.VIOLATION, *CLEAN[1:])
        self.incident = "older-sample"
        row, = self.execute(self.next().plan).policy_log.records
        receipt = f"policy_receipt\t{row.digest}\tolder-sample\tsupervisor\n"
        self.rows = "".join(row.replace("\tyes\tno\tyes\n", "\tyes\tyes\tyes\n")
                            if row.startswith(("cur\tverify\t", "cur\tdecompress\t", "cur\tdiag\t"))
                            else row for row in self.rows.splitlines(keepends=True))
        self.seed_manifest(ENROLLMENT, tail=receipt + "policy_guard\tno\t-\n")
        self.incident = "new-sample"
        plan = self.next().plan
        self.assertEqual(plan.step.before.policy_projected, (row.digest,))
        self.seed_manifest(ENROLLMENT)
        before = self.store_snapshot()
        with self.assertRaisesRegex(p.Refused, "supervisor_policy_sample_unverified"):
            self.execute(plan)
        self.assertEqual(self.store_snapshot(), before)

    def test_G02_relabelled_plan_hits_execute_and_validate_gates(self):
        self.connect()
        plan = self.plan(p.Action.ENROLL)
        before = self.store_snapshot()
        held = replace(plan, target=replace(plan.target, transaction=s.Transaction.RETIRE))
        with self.assertRaisesRegex(p.Refused, "protected_transaction_held_by_b0d"):
            self.execute(held)
        self.assertEqual(self.store_snapshot(), before)
        held = replace(plan, step=replace(plan.step, operation=p.Operation.REMOVE_PARTIAL_NONCE_TEMPORARY))
        with self.assertRaisesRegex(p.Refused, "protected_transaction_held_by_b0d"):
            self.adapter.validate(held, self.observe, self.acquisition)
        self.assertEqual(self.store_snapshot(), before)

    def test_W04_pre_effect_resyncs_visible_ledger_and_projection_peers(self):
        self.connect()
        self.enrolled()
        self.execute(self.plan(p.Action.PREPARE))
        journal = self.next().plan
        self.assertIs(journal.step.operation, p.Operation.PROJECT_PREPARED_JOURNAL)
        prepared = cases.settle(self.actual())
        real_fsync = os.fsync

        def identity(info):
            return info.st_dev, info.st_ino

        def check(plan, paths, *, shared=None):
            expected = tuple(identity(path.stat()) for path in paths)
            before = self.store_snapshot()
            for index, fault in enumerate(expected):
                synced = []
                previous = None

                def fsync(fd):
                    nonlocal previous
                    current = identity(os.fstat(fd))
                    if current in expected and (current != shared or previous == expected[0]):
                        synced.append(current)
                        if current == fault:
                            raise OSError("fixture re-confirmation sync failed")
                    previous = current
                    real_fsync(fd)

                with self.subTest(fault=paths[index].name):
                    with patch("upms.gateb_ledger.os.fsync", side_effect=fsync):
                        with self.assertRaisesRegex(OSError, "fixture re-confirmation sync failed"):
                            self.execute(plan)
                    self.assertEqual(synced, list(expected[:index + 1]))
                    self.assertEqual(self.store_snapshot(), before)
            self.execute(plan)  # The same plan remains valid after successful sync.

        check(journal, (self.path, self.path.parent))
        self.write_chains(prepared)
        self.write_peers(s._projection(prepared.container))
        self.dirs = list(prepared.container.directories)
        self.slots = [replace(item, directory=slot.directory) for item, slot in zip(self.slots, prepared.scratches)]
        self.target = replace(self.target, live=self.dirs[0])
        custody, stage = self.pins["custody"][0], self.pins["stage"][0]
        # Journal and authority share a parent. Observe the journal separately
        # from the marker to avoid attributing the authority's parent sync to it.
        plan = self.plan(p.Action.INVENTORY)
        check(plan, (custody / "journal", custody, stage / "marker", stage), shared=identity(custody.stat()))
        self.assertEqual(self.actual().ledger, plan.step.after.ledger)

    def test_W04_adapter_rejects_inconsistent_post_effect_observation(self):
        self.connect()
        plan = self.plan(p.Action.ENROLL)
        real_snapshot = self.adapter._snapshot

        def snapshot(*args, **kwargs):
            state, evidence, store = real_snapshot(*args, **kwargs)
            if not kwargs.get("sample_policy", True):
                state = replace(state, ledger=p.Ledger())
            return state, evidence, store

        with patch.object(self.adapter, "_snapshot", side_effect=snapshot):
            with self.assertRaisesRegex(p.Refused, "supervisor_effect_readback_differs"):
                self.execute(plan)
        self.assertEqual(self.actual().ledger, plan.step.after.ledger)

    def test_W02_real_projection_parents_match_session_device_and_inode(self):
        self.connect()
        for names in (("authority",), ("journal",), ("authority", "journal"), ("marker",)):
            with self.subTest(names=names), ExitStack() as patches:
                # Keep the session's valid pin and expose a projection fd with
                # the same inode number on an independently identified device.
                substituted = set()
                for name in names:
                    doc = getattr(self.projections, name)
                    fd = os.dup(doc.parent)
                    substituted.add(fd)
                    patches.callback(os.close, fd)
                    patches.enter_context(patch.object(self.projections, name, replace(doc, parent=fd)))
                real_fstat = os.fstat

                def fstat(observed):
                    info = real_fstat(observed)
                    if observed in substituted:
                        fields = list(info)
                        fields[2] += 1
                        return os.stat_result(fields)
                    return info

                with patch.object(s.os, "fstat", side_effect=fstat):
                    self.assertEqual(self.next().reason, "projection_directory_pin_does_not_match")
        self.assertEqual(self.path.read_bytes(), EMPTY.encode())

    def test_W02_scratch_mapping_filesystem_must_match_owner_generation(self):
        self.connect()
        self.slots[0] = replace(self.slots[0], directory=replace(self.slots[0].directory,
                                                               filesystem=fs_uuid(8)))
        self.assertEqual(self.next().reason, "scratch_mapping_identity_unproved")
        self.assertEqual(self.path.read_bytes(), EMPTY.encode())

    def test_P03_after_intent_sync_withdrawn_proof_stops_before_append(self):
        self.connect()
        self.prepared_classifier()
        pending = self.execute(self.plan(p.Action.ABANDON))
        append = self.next().plan

        def point(cut):
            if cut == "phase-intent-confirmed-durable":
                self.proofs = lambda current: replace(current, attestations=tuple(
                    proof for proof in current.attestations if proof.check is not p.Check.ABANDON))

        with self.assertRaisesRegex(p.Refused, "phase_intent_revalidation_required"):
            self.execute(append, point)
        self.assertEqual(self.actual().ledger, pending.ledger)
        self.assertEqual(self.next().reason, "phase_intent_revalidation_required")
        self.proofs = lambda current: current
        self.assertEqual(self.execute(self.next().plan).ledger.records[-1], pending.container.phase_intent)

    def test_W02_admission_observation_expires_with_its_acquisition(self):
        self.connect()
        self.enrolled()
        receipt = self.adapter.ordinary(self.target, self.acquisition, self.observe)
        self.assertEqual(receipt.checked_observation(self.acquisition), self.actual())
        with self.acquire() as other:
            with self.assertRaisesRegex(p.Refused, "supervisor_lifecycle_session_changed"):
                receipt.checked_observation(other)
        self.assertEqual(self.adapter.custody_view(self.target, self.acquisition),
                         s.CustodyView(None, None, True))

    def test_G02_incomplete_policy_observation_and_unknown_transaction_hold(self):
        self.connect()
        self.policy = CLEAN[:-1]
        self.assertEqual(self.next().reason, "host_policy_observation_incomplete")
        foreign = replace(self.target, transaction="unknown")
        self.assertEqual(self.adapter.reconcile_one(foreign, self.acquisition, self.observe).reason,
                         "unknown_adapter_transaction")
        self.assertEqual(self.path.read_bytes(), EMPTY.encode())

    def test_R12_closed_switch_blocks_active_ordinary_planned_and_automatic_effects(self):
        self.connect()
        self.enrolled()
        self.assertTrue(self.adapter.ordinary(self.target, self.acquisition, self.observe).admitted)
        prepare = self.plan(p.Action.PREPARE)
        self.switch.write_text("disabled\n")
        self.assertEqual(self.adapter.ordinary(self.target, self.acquisition, self.observe).reason,
                         "gate_b_enablement_closed")
        with self.assertRaisesRegex(p.Refused, "gate_b_enablement_closed"):
            self.execute(prepare)
        self.assertEqual(self.next().reason, "gate_b_enablement_closed")
        self.switch.write_text("enabled\n")
        appended = self.execute(prepare)
        project = self.next().plan
        self.assertIs(project.step.operation, p.Operation.PROJECT_PREPARED_JOURNAL)
        self.switch.write_text("disabled\n")
        self.assertEqual(self.next().reason, "gate_b_enablement_closed")
        with self.assertRaisesRegex(p.Refused, "gate_b_enablement_closed"):
            self.execute(project)
        self.assertIsNone(self.actual().container.journal)
        self.assertEqual(self.actual().ledger, appended.ledger)
        self.switch.write_text("enabled\n")
        self.assertEqual(self.execute(project).container.journal, appended.ledger.tail)

    def test_W03b_noncanonical_config_cannot_alias_the_external_slot(self):
        self.connect()
        put(self.public / "instance.tsv", "example\t//outside/ledger.json\n")
        self.assertEqual(self.next().reason, "expected a canonical absolute path")
        self.assertEqual(self.path.read_bytes(), EMPTY.encode())
