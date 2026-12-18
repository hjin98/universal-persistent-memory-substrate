"""Gate B-5a isolated producer, adapter and pre-import refusals."""

from contextlib import ExitStack
from dataclasses import replace
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import signal
import struct
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from upms import archive, daemon, gateb_adapter as adapter, gateb_first_write as producer
from upms import gateb_lock as locks, gateb_protocol as model, physical_restore, restore_command
from upms import upgrade, upgrade_capture, upgrade_image
from upms.errors import UpmsError
from upms.gateb_ledger import Chains
from upms.ids import new_id

from . import test_gateb_adapter as fixture, test_gateb_protocol as cases
from . import test_gateb_routing as routing


SYSTEM_IDENTIFIER = 7287552215017105467


def control_record(*, identifier=SYSTEM_IDENTIFIER, version=1300, catalog=202307071, state=1):
    raw = bytearray(8192)
    struct.pack_into("<QIII", raw, 0, identifier, version, catalog, state)
    struct.pack_into("<I", raw, 288, producer._crc32c(raw[:288]))
    return bytes(raw)


def write_control(path):
    (path / "global").mkdir()
    (path / "PG_VERSION").write_bytes(b"16\n")
    control = path / "global/pg_control"
    control.write_bytes(control_record())
    return control


def no_launch(test):
    gate = SimpleNamespace(active=True)

    def prohibit_exec(event, _):
        if gate.active and event in ("subprocess.Popen", "os.posix_spawn", "os.exec", "os.system"):
            raise AssertionError(f"launch reached: {event}")

    sys.addaudithook(prohibit_exec)
    test.addCleanup(setattr, gate, "active", False)
    for owner, names in (
        (upgrade.Server, ("launch", "admit", "_control_field")),
        (daemon, ("pg_start", "pg_status")),
        (upgrade_capture, ("_restore_database",)),
    ):
        for name in names:
            test.enterContext(patch.object(owner, name, side_effect=AssertionError(f"launch path reached: {name}")))


def kill_at(test, run, point):
    def crash(reached):
        if reached == point:
            os.kill(os.getpid(), signal.SIGKILL)

    pid = os.fork()
    if pid == 0:
        try:
            run(crash)
        except BaseException as error:
            print(f"fixture child failed before {point}: {error}", flush=True)
            os._exit(96)
        os._exit(97)
    _, status = os.waitpid(pid, 0)
    test.assertEqual(os.waitstatus_to_exitcode(status), -signal.SIGKILL, point)


class FirstWrite(unittest.TestCase):
    def setUp(self):
        no_launch(self)
        box = self.box = fixture.AdapterFixture()
        self.addCleanup(box.doCleanups)
        box.setUp()
        box.connect()
        self.live = box.pins["live"][0]
        self.control = write_control(self.live)
        original = box.dirs[0]
        identifier = str(SYSTEM_IDENTIFIER)
        object_id = locks.directory_object_id(original.filesystem, original.protection, original.protection_identity,
                                              original.inode, original.inode_generation, identifier)
        box.dirs[0] = replace(original, system_identifier=identifier, object_id=object_id)
        box.target = replace(box.target, live=box.dirs[0])
        self.prepared = box.prepared_classifier()
        self.endpoint = str(box.root / "upms.sock")
        self.endpoints = daemon.endpoint_acquisitions(SimpleNamespace(socket=self.endpoint),
                                                      self.enterContext(ExitStack()))

    def produce(self, target=None, acquisition=None):
        box = self.box
        lock = acquisition or box.acquisition
        target = target or box.target
        return producer.observe(target, lock, box.observe(target, lock), self.endpoint,
                                self.endpoints, box.projections)

    def snapshot(self, state):
        self.box.write_chains(state)
        self.box.write_peers(adapter._projection(state.container))

    def phase(self, state, *actions):
        for action in actions:
            state = cases.settle(cases.act(state, action))
        return state

    def classify(self):
        box = self.box
        return box.adapter.reconcile_one(box.target, box.acquisition, self.produce)

    def test_FW01_real_absence_and_supplied_presence(self):
        self.assertEqual(producer._crc32c(b"123456789"), 0xe3069283)
        self.assertEqual(self.produce().migration_writes, ())
        box = self.box
        prepared = box.adapter.ordinary(box.target, box.acquisition, self.produce)
        self.assertFalse(prepared.admitted)
        self.assertEqual(prepared.reason, "ordinary_phase_or_enrollment_hold")

        def supplied_present(target, lock):
            observed = self.produce(target, lock)
            pin = observed.descriptor_session.pins["live"][1]
            trace = os.open("fixture-write-trace", os.O_RDONLY | os.O_NOFOLLOW, dir_fd=pin)
            with os.fdopen(trace, "rb") as stream:
                writes = tuple(int(line) for line in stream)
            return replace(observed, migration_writes=writes)

        (self.live / "fixture-write-trace").write_bytes(b"1\n")
        result = box.adapter.reconcile_one(box.target, box.acquisition, supplied_present)
        self.assertEqual(result.reason, "migration_write_without_authorization")

    def test_FW01_postgres_control_checks_hold_unknown(self):
        good = self.control.read_bytes()
        for name, bad in (
            ("zero system identifier", control_record(identifier=0)),
            ("other system identifier", control_record(identifier=SYSTEM_IDENTIFIER + 1)),
            ("control version", control_record(version=1299)),
            ("catalog version", control_record(catalog=202307070)),
            ("running", control_record(state=6)),
            ("recovery", control_record(state=2)),
            ("checksum", good[:288] + bytes([good[288] ^ 1]) + good[289:]),
            ("short", good[:-1]),
            ("long", good + b"\x00"),
        ):
            with self.subTest(name=name):
                self.control.write_bytes(bad)
                if name != "other system identifier":
                    with self.assertRaisesRegex(model.Refused, "^stopped_source_unproved$"):
                        producer.stopped_system_identifier(self.box.pins["live"][1])
                self.assertIsNone(self.produce().migration_writes)
        self.control.write_bytes(good)
        for kind in ("pid", "pg_version", "symlink"):
            with self.subTest(kind=kind):
                if kind == "pid":
                    path = self.live / "postmaster.pid"
                    path.write_bytes(b"stale")
                elif kind == "pg_version":
                    path = self.live / "PG_VERSION"
                    path.write_bytes(b"15\n")
                else:
                    path = self.control
                    path.unlink()
                    sibling = self.live / "other-control"
                    sibling.write_bytes(good)
                    path.symlink_to(sibling)
                self.assertIsNone(self.produce().migration_writes)
                path.unlink()
                (self.live / "PG_VERSION").write_bytes(b"16\n")
                self.control.write_bytes(good)
        self.assertEqual(self.produce().migration_writes, ())

    def test_FW01_exact_independent_peers_or_unknown(self):
        c = self.prepared.container
        for field, bad in (("authority", "a" * 64), ("journal", "a" * 64), ("stage_marker", 2),
                           ("retained_intent", 1)):
            with self.subTest(field=field):
                self.snapshot(replace(self.prepared, container=replace(c, **{field: bad})))
                self.assertIsNone(self.produce().migration_writes)
        self.snapshot(self.prepared)
        self.box.path.write_bytes(b"corrupt")
        self.assertIsNone(self.produce().migration_writes)
        self.snapshot(self.prepared)
        self.box.seed_manifest(replace(fixture.ENROLLMENT, status="pending"))
        self.assertIsNone(self.produce().migration_writes)
        self.box.seed_manifest(replace(fixture.ENROLLMENT, status="active"))
        self.assertIsNone(self.produce(replace(self.box.target, instance="other")).migration_writes)
        self.box.seed_manifest(replace(fixture.ENROLLMENT, status="active", authorization="c" * 64))
        self.assertIsNone(self.produce().migration_writes)
        self.box.seed_manifest(replace(fixture.ENROLLMENT, status="active"))
        serials = self.box.serials.read_text()
        self.box.serials.write_text(serials.replace("restore_serial\t0", "restore_serial\t1"))
        self.assertIsNone(self.produce().migration_writes)
        self.box.serials.write_text(serials)
        with patch.object(adapter, "_different_filesystems", return_value=False):
            self.assertIsNone(self.produce().migration_writes)
        self.assertEqual(self.produce().migration_writes, ())

    def test_FW01_drops_positive_observation_if_target_or_peers_change(self):
        box = self.box
        with patch.object(producer, "stopped_system_identifier",
                          side_effect=(str(SYSTEM_IDENTIFIER), str(SYSTEM_IDENTIFIER + 1))):
            self.assertIsNone(self.produce().migration_writes)
        old = self.produce()
        self.assertEqual(old.migration_writes, ())
        newer = cases.act(self.prepared, model.Action.INVENTORY)
        box.write_chains(newer)
        result = box.adapter.reconcile_one(box.target, box.acquisition, lambda *_: old)
        self.assertEqual(result.reason, "first_write_observation_changed")

    def test_FW01_foreign_or_unauthorized_capture_residue_is_unknown(self):
        box = self.box
        def observed_attempt(attempt):
            measured = replace(box.observe(box.target, box.acquisition), capture_residue=((attempt, "fixture-copy"),))
            return producer.observe(box.target, box.acquisition, measured, self.endpoint,
                                    self.endpoints, box.projections).migration_writes

        self.assertIsNone(observed_attempt(1))
        self.snapshot(self.phase(self.prepared, model.Action.INVENTORY, model.Action.READER))
        self.assertIsNone(observed_attempt(0))
        self.assertIsNone(observed_attempt(2))
        self.assertEqual(observed_attempt(1), ())

    def test_FW01_F97_peers_across_start_and_write_cuts(self):
        image = self.phase(self.prepared, model.Action.INVENTORY, model.Action.READER, model.Action.IMAGE)
        intent = cases.act(image, model.Action.START)
        self.snapshot(intent)
        self.assertEqual(self.produce().migration_writes, ())
        self.assertIs(self.classify().plan.step.operation, model.Operation.APPEND_PHASE_INTENT)
        bad = model._record(model.Phase.STARTED, 1, intent.container.phase_intent.data, "f" * 64)
        self.snapshot(replace(intent, container=replace(intent.container, phase_intent=bad)))
        self.assertIsNone(self.produce().migration_writes)
        self.snapshot(intent)
        with patch.object(self.box.projections, "confirm_intent", side_effect=OSError("directory sync")):
            self.assertIsNone(self.produce().migration_writes)
            self.assertEqual(self.classify().reason, "migration_write_observation_unknown")
        self.assertIs(self.classify().plan.step.operation, model.Operation.APPEND_PHASE_INTENT)

        raw = cases.append_decision(image, model.Action.START)
        started = cases.settle(raw)
        authorized = cases.act(started, model.Action.WRITE)
        for cut in (raw, started, authorized):
            with self.subTest(cut=cut.ledger.records[-1].kind):
                self.snapshot(cut)
                self.assertIsNone(self.produce().migration_writes)
                expected = ("settled_protocol_state" if cut is authorized else "migration_write_observation_unknown")
                self.assertEqual(self.classify().reason, expected)
        self.snapshot(replace(raw, container=replace(raw.container, phase_intent=None)))
        self.assertEqual(self.classify().reason, "phase_intent_missing_after_append")
        self.snapshot(replace(started, ledger=image.ledger))
        self.assertIsNone(self.produce().migration_writes)
        self.assertEqual(self.classify().reason, "migration_write_observation_unknown")
        self.assertEqual(self.box.next().reason, "settled_prepared_projection_missing_or_stale")

    def test_F97_start_intent_and_raw_append_process_kills(self):
        box = self.box
        self.snapshot(self.phase(self.prepared, model.Action.INVENTORY, model.Action.READER, model.Action.IMAGE))

        def publish(hit):
            with box.acquire() as acquisition, box.session_for(acquisition) as session:
                box.acquisition, box.session = acquisition, session
                box.execute(box.plan(model.Action.START), point=hit)

        def append(hit):
            with box.acquire() as acquisition, box.session_for(acquisition) as session:
                box.acquisition, box.session = acquisition, session
                step = self.classify().plan
                box.adapter.execute(step, self.produce, acquisition, point=hit)

        kill_at(self, publish, "authority-after-parent-sync")
        box.connect()
        pending = box.projections.read().phase_intent
        self.assertIsNotNone(pending)
        self.assertIs(self.classify().plan.step.operation, model.Operation.APPEND_PHASE_INTENT)
        kill_at(self, append, "ledger-after-parent-sync")
        box.connect()
        rows = Chains.decode(box.path.read_bytes()).ledger.records
        self.assertEqual(rows[-1], pending)
        self.assertEqual(self.classify().reason, "migration_write_observation_unknown")
        self.assertEqual(Chains.decode(box.path.read_bytes()).ledger.records, rows)
        self.assertEqual(box.projections.read().phase_intent, pending)

    def test_FW02_unknown_holds_actions_with_otherwise_current_proofs(self):
        box = self.box
        inventory = self.phase(self.prepared, model.Action.INVENTORY)
        reader = self.phase(inventory, model.Action.READER)
        image = self.phase(reader, model.Action.IMAGE)
        started = self.phase(image, model.Action.START)
        for action, state in ((model.Action.ABANDON, self.prepared), (model.Action.START, image),
                              (model.Action.WRITE, started), (model.Action.INVENTORY, self.prepared),
                              (model.Action.IMAGE, reader)):
            with self.subTest(action=action):
                self.snapshot(state)
                box.adapter.plan(action, box.target, box.acquisition, box.observe)
                (self.live / "postmaster.pid").touch()
                try:
                    before = box.store_snapshot()
                    with self.assertRaisesRegex(model.Refused, "^protocol_not_settled$"):
                        box.adapter.plan(action, box.target, box.acquisition, self.produce)
                    refusal = box.adapter.ordinary(box.target, box.acquisition, self.produce)
                    self.assertEqual((refusal.admitted, refusal.reason), (False, "migration_write_observation_unknown"))
                    self.assertEqual(box.store_snapshot(), before)
                finally:
                    (self.live / "postmaster.pid").unlink()

        before_prepare = replace(self.prepared, ledger=model.Ledger(
            self.prepared.ledger.records[:1], self.prepared.ledger.records[0].digest),
            container=model.Container(directories=tuple(replace(row, final="") for row in box.dirs)))
        # The RESCIND pre-barrier prefix is independent of the settled ABANDON control.
        before_prepare = replace(before_prepare, scratches=tuple(
            replace(slot, directory=replace(slot.directory, final="")) for slot in before_prepare.scratches))
        raw = cases.act(before_prepare, model.Action.PREPARE)
        self.snapshot(raw)
        box.dirs = list(raw.container.directories)
        box.slots = [replace(item, directory=slot.directory) for item, slot in zip(box.slots, raw.scratches)]
        box.target = replace(box.target, live=box.dirs[0])
        box.adapter.plan(model.Action.RESCIND, box.target, box.acquisition, box.observe)
        with self.assertRaisesRegex(model.Refused, "^irreversible_or_unproved_preparation$"):
            box.adapter.plan(model.Action.RESCIND, box.target, box.acquisition, self.produce)

        for expected in (model.Operation.PROJECT_PREPARED_JOURNAL, model.Operation.PROJECT_PREPARED_AUTHORITY,
                         model.Operation.INSTALL_STAGE_FENCE, model.Operation.SETTLE_PREPARED):
            planned = box.next().plan
            self.assertIs(planned.step.operation, expected)
            box.execute(planned)
        self.assertIs(self.classify().plan.step.operation, model.Operation.BEGIN_NONCE_REGISTRATION)
        (self.live / "postmaster.pid").touch()
        self.assertEqual(self.classify().reason, "migration_write_observation_unknown")

        # READER's independent B-0d gate precedes this model guard in the adapter.
        self.assertIs(cases.plan(inventory, model.Action.READER).operation, model.Operation.AUTHORIZE_CAPTURE_READER)
        unknown = cases.observe_trace(inventory, None, "unknown target write")
        with self.assertRaisesRegex(model.Refused, "^protocol_not_settled$"):
            cases.plan(unknown, model.Action.READER)

    def test_E25_ABANDON_withdrawal_and_start_barrier(self):
        box = self.box
        self.snapshot(self.prepared)
        plan = box.plan(model.Action.ABANDON)
        box.proofs = lambda proof: replace(proof, attestations=tuple(
            item for item in proof.attestations if item.check != model.Check.ABANDON))
        before = box.store_snapshot()
        with self.assertRaisesRegex(model.Refused, "^current_proof_required$"):
            box.plan(model.Action.ABANDON)
        with self.assertRaisesRegex(model.Refused, "^current_proof_required$"):
            box.execute(plan)
        self.assertEqual(box.store_snapshot(), before)
        for cut, reason in (
            (cases.act(self.prepared, model.Action.ABANDON), "phase_intent_revalidation_required"),
            (cases.append_decision(self.prepared, model.Action.ABANDON), "selection_revalidation_required"),
        ):
            with self.subTest(cut=cut.ledger.tail):
                self.snapshot(cut)
                box.proofs = lambda proof: proof
                saved = box.next().plan
                self.assertIsNotNone(saved)
                box.proofs = lambda proof: replace(proof, attestations=tuple(
                    item for item in proof.attestations if item.check != model.Check.ABANDON))
                before = box.store_snapshot()
                self.assertEqual(box.next().reason, reason)
                with self.assertRaisesRegex(model.Refused, "^" + reason + "$"):
                    box.execute(saved)
                self.assertEqual(box.store_snapshot(), before)
        started = self.phase(self.prepared, model.Action.INVENTORY, model.Action.READER,
                             model.Action.IMAGE, model.Action.START)
        self.snapshot(started)
        box.proofs = lambda proof: proof
        with self.assertRaisesRegex(model.Refused, "^no_write_abandonment_unproved$"):
            box.plan(model.Action.ABANDON)

    def test_FW02_F97_owner_boot_and_policy_proofs_are_independent(self):
        unknown = cases.observe_trace(self.prepared, None, "unknown target write")
        booting = model.host_restart(unknown, "second-boot")
        self.assertEqual(model.reconcile(booting, cases.evidence(booting, omit=model.Check.OWNER_CLOSE)).reason,
                         "boot_owner_proof_required")
        booted = cases.settle(booting)
        self.assertEqual(cases.classify(booted).reason, "migration_write_observation_unknown")
        self.assertEqual(booted.ledger, unknown.ledger)
        self.assertIsNotNone(booted.readiness)

        sampled = cases.supervisor_sample(unknown, "fixture-incident")
        witness = cases.classify(sampled).step
        self.assertIs(witness.operation, model.Operation.RECORD_POLICY_WITNESS)
        witnessed = cases.assert_edge(sampled, witness)
        projected = cases.act(witnessed, model.Action.PROJECT_POLICY)
        self.assertIn(witnessed.policy_log.tail, projected.policy_projected)
        self.assertIsNone(projected.readiness)
        self.assertIsNone(projected.container.migration_writes)

    def test_F97_after_exact_disposition_distinguishes_write_authority_from_trace(self):
        image = self.phase(self.prepared, model.Action.INVENTORY, model.Action.READER, model.Action.IMAGE)
        pending = cases.act(image, model.Action.START)
        self.assertIs(cases.classify(pending).step.operation, model.Operation.APPEND_PHASE_INTENT)
        started = cases.settle(pending)
        authorized = cases.act(started, model.Action.WRITE)
        for cut in (started, authorized):
            for writes in ((), None):
                with self.subTest(authorization=cut is authorized, writes=writes):
                    booted = cases.settle(model.host_restart(cut, "another-boot"))
                    for role in model.PROFILE_SCRATCH:
                        booted = cases.settle(cases.act(booted, model.Action.DISPOSE, role))
                    observed = replace(booted, container=replace(booted.container, migration_writes=writes))
                    reason = ("settled_protocol_state" if cut is authorized
                              else "migration_write_observation_unknown" if writes is None
                              else "started_recovery_path_unproved")
                    self.assertEqual(cases.classify(observed).reason, reason)
                    self.assertFalse(cases.serves(observed))


class UpgradeEntry(unittest.TestCase):
    def setUp(self):
        no_launch(self)
        box = self.box = routing.ProductionRouting()
        self.addCleanup(box.doCleanups)
        box.setUp()
        box._enrolled_ledger()
        self.cfg = box.cfg
        write_control(box.live)
        # Descriptor sessions duplicate pins. Measure the fixture filesystem
        # UUID by the directory behind the descriptor, not its FD number.
        def fixture_uuid(fd):
            path = Path(os.readlink(f"/proc/self/fd/{fd}"))
            return box.tree.uuids[path.relative_to(box.tree.paths.mounts).parts[0]]

        self.enterContext(patch.object(routing.host, "_ext4_uuid", side_effect=fixture_uuid))

    def supply_prepare(self):
        measure = self.box.entry._Entry._measure

        def measured(entry, target, acquisition):
            current = measure(entry, target, acquisition)

            def attest(state, lock):
                return replace(cases.evidence(state), lifecycle_session=lock.identity)

            return replace(current, attest=attest)

        return patch.object(self.box.entry._Entry, "_measure", measured)

    def test_E23_prepare_kill_then_exact_projections_and_early_launch_hold(self):
        cfg = self.cfg
        with self.supply_prepare():
            kill_at(self, lambda hit: upgrade.upgrade(cfg, hook=hit), "ledger-after-rename")
            ledger = Chains.decode(self.box.ledger.read_bytes()).ledger
            self.assertEqual([row.kind for row in ledger.records], ["enrolled", "prepared"])
            self.assertEqual(ledger.records[-1].data[1][0].system_identifier, str(SYSTEM_IDENTIFIER))
            kill_at(self, lambda hit: upgrade.reconcile_gate_b(cfg, hook=hit), "journal-after-rename")
            self.assertEqual(upgrade.reconcile_gate_b(cfg), "projected")
            self.assertEqual(upgrade.reconcile_gate_b(cfg), "projected")
            self.assertEqual(upgrade.reconcile_gate_b(cfg), "projected")
        rows = Chains.decode(self.box.ledger.read_bytes()).ledger.records
        self.assertEqual([row.kind for row in rows], ["enrolled", "prepared", "prepared_settled"])
        self.box._hold("current_proof_required", lambda: upgrade.abandon_prepared(cfg))
        with patch.object(upgrade_capture, "_selected_archive_target", side_effect=AssertionError("capture reached")):
            self.box._hold("protected_transaction_held_by_b0d",
                           lambda: upgrade_capture.capture_prepared(SimpleNamespace(cfg=cfg), {}))

    def test_E24_inventory_from_supplied_registration_stops_before_reader(self):
        box = self.box
        with ExitStack() as held:
            entry = upgrade._gate_b_upgrade(self.cfg, held)
            target, observe = upgrade._upgrade_observer(entry)
            initial = entry.adapter.ordinary(target, entry.lock, observe).observation
            prepared = cases.prepare(replace(initial, container=replace(initial.container, migration_writes=())))
            for role in model.ROLES:
                name = model._directory(prepared, role).final
                _, fd = entry.session.pins[role]
                with os.fdopen(os.open(".upms-nonce", os.O_WRONLY | os.O_CREAT | os.O_EXCL,
                                       0o600, dir_fd=fd), "wb") as nonce:
                    nonce.write(bytes.fromhex(name))
            previous = entry.adapter.projections.read()
            current = adapter._projection(prepared.container)
            for field in ("journal", "authority", "stage_marker"):
                matching = replace(previous, **{field: getattr(current, field)})
                entry.adapter.projections.publish(previous, matching, lambda _: None)
                previous = matching
            box.ledger.write_bytes(Chains(prepared.ledger, prepared.policy_log).encode())

        upgrade.upgrade(self.cfg)
        rows = Chains.decode(box.ledger.read_bytes()).ledger.records
        self.assertEqual(rows[-1].kind, "inventory")
        self.assertEqual(rows[-1].data, (cases.phase(prepared).digest, cases.phase(prepared).data[0]))
        self.box._hold("protected_transaction_held_by_b0d", lambda: upgrade.upgrade(self.cfg))

    def absent_disposition(self, *, generation):
        cfg, box = self.cfg, self.box
        with ExitStack() as held:
            entry, _ = held.enter_context(box.entry.route(cfg))
            entry.endpoint_locks = daemon.endpoint_acquisitions(cfg, held)
            target = entry._target(adapter.Transaction.IN_PROCESS)
            initial = entry.adapter.ordinary(target, entry.lock, entry._observed).observation
        raw = cases.act(initial, model.Action.PREPARE)
        head = cases.phase(raw)
        bound, bindings = head.data
        earlier = routing.host_fixture.fs_uuid(80)
        prepare = model._record(model.Phase.PREPARED, 1,
                                (((model.PROFILE_SCRATCH[0], generation), *bound[1:]),
                                 tuple(replace(row, filesystem=earlier) if row.role == model.PROFILE_SCRATCH[0]
                                       else row for row in bindings)),
                                head.previous)
        settled = model._record("prepared_settled", 1, (prepare.digest,), prepare.digest)
        box.ledger.write_bytes(Chains(model.Ledger((*initial.ledger.records, prepare, settled), settled.digest),
                                       initial.policy_log).encode())
        custody = box.live.with_name("custody")
        (custody / "authority").write_bytes(model._record_bytes(
            {"authority": prepare.digest, "phase_intent": None, "retained_intent": None}))
        (custody / "journal").write_bytes(model._record_bytes(prepare.digest))
        (box.live.with_name("stage") / "marker").write_bytes(model._record_bytes(1))
        box.tree.marker_path.unlink()
        proof = "b" * 64
        owner = box.tree.manifest_path
        owner.write_text(owner.read_text() + "\t".join(
            ("disposition", box.line[1], "1", "verify", "1", earlier, "no", "-", "mapping-unavailable",
             "-", proof)) + "\n")
        return (model.PROFILE_SCRATCH[0], 1, False, "", "mapping-unavailable", "", proof)

    def test_B72_exact_disposition_without_readiness_and_retry(self):
        data = self.absent_disposition(generation=1)
        kill_at(self, lambda hit: upgrade.reconcile_gate_b(self.cfg, hook=hit), "ledger-after-file-sync")
        self.assertEqual(upgrade.reconcile_gate_b(self.cfg), "projected")
        rows = Chains.decode(self.box.ledger.read_bytes()).ledger.records
        self.assertEqual((rows[-1].kind, rows[-1].attempt, rows[-1].data), ("owner_disposition", 1, data))
        self.box._hold("host_generation_not_ready", lambda: upgrade.reconcile_gate_b(self.cfg))
        self.box._hold("readiness_absent", self.box._ordinary)
        self.assertFalse(self.box.tree.marker_path.exists())

    def test_B72_wrong_disposition_scope_holds_before_append(self):
        self.absent_disposition(generation=2)
        self.box._hold("owner_disposition_authorization_missing", lambda: upgrade.reconcile_gate_b(self.cfg))

    def test_B72_missing_current_mount_keeps_allocation_observation_held(self):
        self.absent_disposition(generation=1)
        tree = self.box.tree
        tree.mountinfo.write_text("".join(tree.mount_rows[:-1]))
        self.box._hold("target_allocation_unproved", lambda: upgrade.reconcile_gate_b(self.cfg))


class ImageRefusals(unittest.TestCase):
    def setUp(self):
        no_launch(self)
        temp = self.enterContext(tempfile.TemporaryDirectory(prefix="upms-b5-image-"))
        self.path = Path(temp)
        self.fd = os.open(self.path, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, self.fd)
        self.kit, self.signer = archive.generate_kit("test-instance")
        self.image = "attempt.upmsimg"
        self.binding = {"instance": "test-instance", "attempt": 1, "cut": {"head": "a" * 64, "position": 23}}

    def seal(self, kit=None, signer=None):
        return upgrade_image.seal(self.fd, self.image, [("example", BytesIO(b"synthetic"))],
                                  binding=self.binding, kit=kit or self.kit, signing_private=signer or self.signer,
                                  maximum_bytes=20000, before_publish=lambda: None, hit=lambda _: None)

    def verify(self, seal, *, kit=None, binding=None, scratch=None):
        return upgrade_image.open_verified(
            self.fd, self.image, BytesIO() if scratch is None else scratch, binding=binding or self.binding,
            kit=kit or self.kit, seal=seal, maximum_bytes=20000, expected_names={"example"})

    def refuses(self, check, seal, **kwargs):
        before = (self.path / self.image).read_bytes()
        with self.assertRaises(UpmsError) as caught:
            self.verify(seal, **kwargs)
        self.assertEqual(caught.exception.fields.get("check"), check)
        self.assertEqual((self.path / self.image).read_bytes(), before)

    def test_W41b_ordinary_test_and_physical_intakes_refuse_attempt_bytes(self):
        self.seal()
        filename = self.path / self.image
        for test in (False, True):
            with self.subTest(test=test), patch.object(restore_command, "_read_kit", return_value=self.kit):
                with self.assertRaises(UpmsError) as caught:
                    restore_command._run_archive(SimpleNamespace(pg_bin="unused"),
                                                 SimpleNamespace(archive=str(filename), test=test),
                                                 str(self.path), lambda _: None)
                self.assertEqual(caught.exception.fields["reason"], "framing")
        physical_id = new_id()
        (self.path / physical_id).mkdir()
        dest = self.path / physical_id / physical_restore.replica_backup.NAMES[0]
        dest.hardlink_to(filename)
        keys = SimpleNamespace(get_secret=lambda _: self.kit.recovery_identity.encode("ascii"))
        with self.assertRaises(UpmsError) as caught:
            physical_restore._physical_cut(None, self.path, physical_id, keys, self.path)
        self.assertEqual(caught.exception.fields["part"], "physical_copy")

    def test_W42a_b_domain_and_purpose(self):
        for field, value, check in (
            ("_DOMAIN", b"upms/archive/v1|", "image_verification"),
            ("PURPOSE", "ordinary_archive", "image_manifest"),
        ):
            with self.subTest(field=field):
                try:
                    with patch.object(upgrade_image, field, value):
                        seal = self.seal()
                    self.refuses(check, seal)
                finally:
                    (self.path / self.image).unlink(missing_ok=True)
        self.assertEqual(set(self.verify(self.seal())), {"example"})

    def test_W42c_e_cut_recipient_and_signer(self):
        seal = self.seal()
        with patch.object(upgrade_image.pyrage, "decrypt_io", side_effect=AssertionError("decrypted wrong cut")):
            self.refuses("image_verification", seal,
                         binding=self.binding | {"cut": self.binding["cut"] | {"position": 24}})
        self.assertEqual(set(self.verify(seal)), {"example"})
        another, alternate_signer = archive.generate_kit(self.kit.instance)
        for kit, signer in ((replace(self.kit, recovery_identity=another.recovery_identity), self.signer),
                            (replace(self.kit, signing_public_key=another.signing_public_key), alternate_signer)):
            (self.path / self.image).unlink()
            substituted = self.seal(kit, signer)
            self.assertEqual(set(self.verify(substituted, kit=kit)), {"example"})
            with patch.object(upgrade_image.pyrage, "decrypt_io", side_effect=AssertionError("decrypted wrong kit")):
                self.refuses("image_verification", substituted)

    def test_W42f_W43a_second_image_and_ciphertext_refuse_before_decrypt(self):
        accepted = self.seal()
        path = self.path / self.image
        path.unlink()
        replacement = self.seal()
        self.assertEqual(set(self.verify(replacement)), {"example"})
        self.assertNotEqual(accepted.ciphertext_digest, replacement.ciphertext_digest)
        scratch = BytesIO()
        self.refuses("image_binding", accepted, scratch=scratch)
        self.assertEqual(scratch.getvalue(), b"")
        changed = bytearray(path.read_bytes())
        changed[len(upgrade_image.MAGIC) + 30] ^= 1
        path.write_bytes(changed)
        self.refuses("image_binding", replacement, scratch=scratch)
        self.assertEqual(scratch.getvalue(), b"")

    def test_W43b_checked_manifest_digest_is_independent_of_ciphertext_digest(self):
        message = upgrade_image._message

        def sign_with_original_manifest(binding, recipient, manifest, ciphertext):
            return message(binding, recipient, sha256(b"separately bound manifest bytes").digest(), ciphertext)

        # Make a valid signature over the substituted manifest digest and
        # unchanged ciphertext. The inner-byte check must still refuse.
        with patch.object(upgrade_image, "_message", sign_with_original_manifest):
            seal = self.seal()
        digest = sha256(b"separately bound manifest bytes").digest()
        path = self.path / self.image
        raw = path.read_bytes()
        path.write_bytes(raw[:-96] + digest + raw[-64:])
        self.refuses("image_manifest", replace(seal, manifest_digest=digest.hex()))
