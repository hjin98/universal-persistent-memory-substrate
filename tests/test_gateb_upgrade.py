"""Gate B-5a isolated producer, adapter and pre-import refusals."""

from contextlib import ExitStack
from copy import copy
from dataclasses import replace
import fcntl
from hashlib import sha256
from io import BytesIO
from math import ceil
import os
from pathlib import Path
import signal
import struct
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from upms import archive, daemon, gateb_adapter as adapter, gateb_first_write as producer
from upms import gateb_entry, gateb_host as host
from upms import gateb_lock as locks, gateb_protocol as model, physical_restore, restore_command
from upms import upgrade, upgrade_capture, upgrade_image
from upms.errors import UpmsError
from upms.gateb_b0d_launch import LIVE_PG
from upms.gateb_ledger import Chains, LedgerStore, _authority
from upms.gateb_owner_records import ScratchObservation
from upms.gateb_recovery import NONCE_NAMES, observe_disposition_inventory, prospective_copies
from upms.ids import new_id
from upms.instance_layout import _PG_DIRECTORIES

from . import FIXTURE_ROOT
from . import test_gateb_adapter as fixture, test_gateb_protocol as cases
from . import test_gateb_routing as routing


SYSTEM_IDENTIFIER = 7287552215017105467


def control_record(*, identifier=SYSTEM_IDENTIFIER, version=1300, catalog=202307071, state=1):
    raw = bytearray(8192)
    struct.pack_into("<QIII", raw, 0, identifier, version, catalog, state)
    struct.pack_into("<I", raw, 288, producer._crc32c(raw[:288]))
    return bytes(raw)


def write_control(path):
    pg = path / "pg"
    pg.mkdir(mode=0o700, exist_ok=True)
    for name in _PG_DIRECTORIES:
        (pg / name).mkdir(mode=0o700)
    for name in ("keys", "log", "objects", "objects/objects", "objects/staging"):
        (path / name).mkdir(mode=0o700)
    (path / "keys/kms.json").touch(mode=0o600)
    (path / "log/local.log").touch(mode=0o600)
    for name in ("postgresql.conf", "pg_hba.conf"):
        (pg / name).touch(mode=0o600)
    (pg / "PG_VERSION").write_bytes(b"16\n")
    control = pg / "global/pg_control"
    control.write_bytes(control_record())
    return control


def fixture_project_flags(test, parents):
    ioctl = fcntl.ioctl

    def read_flags(fd, request, *args):
        if request != 0x801C581F:
            return ioctl(fd, request, *args)
        path = Path(os.readlink(f"/proc/self/fd/{fd}"))
        if path not in parents and "live" in path.parts:
            return ioctl(fd, request, *args)
        test.assertIn(path, parents)
        struct.pack_into("=I", args[0], 0, 0)
        return 0

    test.enterContext(patch.object(fcntl, "ioctl", read_flags))


def no_launch(test):
    gate = SimpleNamespace(active=True)
    directory = test.enterContext(tempfile.TemporaryDirectory(prefix="upms-no-launch-"))
    attempts = Path(directory) / "attempts"

    def refuse(name):
        with attempts.open("a") as log:
            log.write(f"{name}\n")
        raise AssertionError(f"launch reached: {name}")

    def check_attempts():
        gate.active = False
        if attempts.exists():
            test.fail(f"launch attempts: {attempts.read_text().splitlines()}")

    def prohibit_exec(event, _):
        if gate.active and event in ("subprocess.Popen", "os.posix_spawn", "os.exec", "os.system"):
            refuse(event)

    sys.addaudithook(prohibit_exec)
    test.addCleanup(check_attempts)
    for owner, names in (
        (upgrade.Server, ("launch", "admit", "_control_field")),
        (daemon, ("pg_start", "pg_status")),
        (upgrade_capture, ("_restore_database",)),
    ):
        for name in names:
            test.enterContext(patch.object(owner, name, side_effect=lambda *_, name=name, **__: refuse(name)))


class LaunchGuard(unittest.TestCase):
    def test_swallowed_launch_attempt_fails_in_cleanup(self):
        def attempt():
            no_launch(probe)
            try:
                subprocess.run([sys.executable, "-c", "raise SystemExit(98)"], check=True)
            except Exception:
                pass

        probe = unittest.FunctionTestCase(attempt)
        result = probe.run()
        self.assertEqual(result.testsRun, 1)
        self.assertEqual(len(result.failures), 1)
        self.assertIn("launch attempts: ['subprocess.Popen']", result.failures[0][1])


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
        self.live = box.pins["live"][0]
        self.control = write_control(self.live)
        self.pg = self.live / "pg"
        fd = os.open(self.pg, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        self.addCleanup(os.close, fd)
        box.pins[LIVE_PG] = self.pg, fd
        box.connect()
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

    def test_layout_first_write_distinguishes_invalid_live_inventory(self):
        self.assertEqual(self.produce().migration_writes, ())
        stores = self.box.store_snapshot()
        for name in ("unknown", "pg/unexpected", "keys/extra", "log/extra"):
            with self.subTest(name=name):
                item = self.live / name
                item.touch(mode=0o600)
                try:
                    measured = self.produce()
                    self.assertIsNone(measured.migration_writes)
                    self.assertEqual(measured.directories[0], self.box.target.live)
                    self.assertTrue(item.exists())
                    self.assertEqual(self.box.store_snapshot(), stores)
                finally:
                    item.unlink()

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
                        producer.stopped_system_identifier(self.box.pins[LIVE_PG][1])
                self.assertIsNone(self.produce().migration_writes)
        self.control.write_bytes(good)
        for kind in ("pid", "pg_version", "symlink"):
            with self.subTest(kind=kind):
                if kind == "pid":
                    path = self.pg / "postmaster.pid"
                    path.write_bytes(b"stale")
                elif kind == "pg_version":
                    path = self.pg / "PG_VERSION"
                    path.write_bytes(b"15\n")
                else:
                    path = self.control
                    path.unlink()
                    sibling = self.box.root / "other-control"
                    sibling.write_bytes(good)
                    path.symlink_to(sibling)
                self.assertIsNone(self.produce().migration_writes)
                path.unlink()
                (self.pg / "PG_VERSION").write_bytes(b"16\n")
                self.control.write_bytes(good)
        self.assertEqual(self.produce().migration_writes, ())

    def test_layout_stop_rechecks_pid_after_control_read(self):
        fd = self.box.session.pins[LIVE_PG][1]
        self.assertEqual(producer.stopped_system_identifier(fd), str(SYSTEM_IDENTIFIER))
        read = producer._read
        pid = self.pg / "postmaster.pid"

        def late_pid(*args):
            data = read(*args)
            if args[1] == "pg_control":
                pid.touch(mode=0o600)
            return data

        with patch.object(producer, "_read", side_effect=late_pid):
            with self.assertRaisesRegex(model.Refused, "^stopped_source_unproved$"):
                producer.stopped_system_identifier(fd)
        self.assertTrue(pid.exists())

        def disappearing_pid(*args):
            data = read(*args)
            if args[1] == "pg_control":
                pid.unlink()
            return data

        with patch.object(producer, "_read", side_effect=disappearing_pid):
            with self.assertRaisesRegex(model.Refused, "^stopped_source_unproved$"):
                producer.stopped_system_identifier(fd)
        self.assertTrue(pid.exists())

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

    def test_FW01_stage_fence_projection_without_settled_row_is_unknown(self):
        rows = self.prepared.ledger.records
        end = next(index for index, row in enumerate(rows) if row.kind == "prepared_settled")
        raw = replace(self.prepared, ledger=model.Ledger(rows[:end], rows[end - 1].digest))
        self.snapshot(raw)
        observed = self.produce()
        self.assertIsNone(observed.migration_writes)

    def test_FW01_second_attempt_after_never_started_release_is_unknown(self):
        first = self.phase(self.prepared, model.Action.ABANDON)
        for role in model.PROFILE_SCRATCH:
            first = cases.complete_role(first, role)
        released = cases.release(first)
        second = cases.prepare(released)
        self.assertEqual(cases.phase(second).attempt, 2)
        self.assertFalse(any(row.kind in (model.Phase.STARTED, "migration_write")
                             for row in second.ledger.records))
        self.snapshot(second)
        self.assertIsNone(self.produce().migration_writes)

    def test_FW01_namespace_loss_after_target_recheck_is_unknown(self):
        namespace = producer._checked_namespace
        pins = namespace(self.box.acquisition, self.box.session, self.endpoint, *self.endpoints)
        with patch.object(producer, "_checked_namespace",
                          side_effect=(pins, model.Refused("recovery_copy_namespace_exclusion_unproved"))):
            self.assertIsNone(self.produce().migration_writes)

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
                (self.pg / "postmaster.pid").touch()
                try:
                    before = box.store_snapshot()
                    with self.assertRaisesRegex(model.Refused, "^protocol_not_settled$"):
                        box.adapter.plan(action, box.target, box.acquisition, self.produce)
                    refusal = box.adapter.ordinary(box.target, box.acquisition, self.produce)
                    self.assertEqual((refusal.admitted, refusal.reason), (False, "migration_write_observation_unknown"))
                    self.assertEqual(box.store_snapshot(), before)
                finally:
                    (self.pg / "postmaster.pid").unlink()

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
        (self.pg / "postmaster.pid").touch()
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
        mounts = box.tree.paths.mounts
        capacity_parents = {*(mounts / name for name in host.ALLOCATIONS), box.ledger.parent}
        observe_chain = host._observe_chain
        statvfs = os.fstatvfs

        def observe_geometry(fd, record, paths):
            geometry = host.MountedGeometry(100_000, 20_000, 4096)
            return observe_chain(fd, replace(record, mounted_geometry=geometry), paths)

        def physical_counters(fd):
            if Path(os.readlink(f"/proc/self/fd/{fd}")) in capacity_parents:
                return SimpleNamespace(f_blocks=100_000, f_files=20_000, f_frsize=4096,
                                       f_bavail=50_000, f_bfree=60_000, f_favail=10_000, f_ffree=11_000)
            return statvfs(fd)

        self.enterContext(patch.object(host, "_observe_chain", observe_geometry))
        self.enterContext(patch.object(os, "fstatvfs", physical_counters))
        fixture_project_flags(self, capacity_parents)
        # Descriptor sessions duplicate pins. Measure the fixture filesystem
        # UUID by the directory behind the descriptor, not its FD number.
        def fixture_uuid(fd):
            path = Path(os.readlink(f"/proc/self/fd/{fd}"))
            return box.tree.uuids[path.relative_to(box.tree.paths.mounts).parts[0]]

        self.enterContext(patch.object(routing.host, "_ext4_uuid", side_effect=fixture_uuid))

    def test_E23_capacity_held_before_any_effect_at_plan_and_apply(self):
        saved = self.stores()
        statvfs = os.fstatvfs
        plan = adapter.SupervisorAdapter.plan
        physical = host.physical_availability
        require = host.require_capacity
        demands = {}
        sampled_path = None

        def sample(fd, **kwargs):
            nonlocal sampled_path
            sampled_path = Path(os.readlink(f"/proc/self/fd/{fd}"))
            return physical(fd, **kwargs)

        def capture(available, demand):
            demands[sampled_path] = demand
            return require(available, demand)

        class PlannedOnly(Exception):
            pass

        def stop_after_plan(*args, **kwargs):
            plan(*args, **kwargs)
            raise PlannedOnly

        with (patch.object(host, "physical_availability", sample),
              patch.object(host, "require_capacity", capture),
              patch.object(adapter.SupervisorAdapter, "plan", stop_after_plan),
              self.assertRaises(PlannedOnly)):
            upgrade.prepare_gate_b(self.cfg)
        instance = self.box.live.parent
        scratch = tuple(self.box.tree.paths.mounts / role.removeprefix("scratch:")
                        for role in model.PROFILE_SCRATCH)
        ledger = self.box.ledger.parent
        self.assertEqual(set(demands), {instance, *scratch, ledger})
        self.assertEqual([demands[path].inodes for path in (instance, *scratch, ledger)], [6, 1, 1, 1, 1])
        self.assertGreater(demands[ledger].blocks * demands[ledger].block_size, self.box.ledger.stat().st_size)
        self.assertEqual(self.stores(), saved)

        for path, counter, timing in (
            *((path, counter, "plan") for path in (instance, *scratch, ledger)
              for counter in ("f_bavail", "f_favail")),
            (ledger, "f_bavail", "apply"),
            (instance, "f_favail", "apply"),
            (scratch[0], "unreadable", "plan"),
            (ledger, "bad_unit", "plan"),
        ):
            with self.subTest(path=path.name, counter=counter, timing=timing):
                planned = []

                def ordinary_plan(*args, **kwargs):
                    result = plan(*args, **kwargs)
                    planned.append(result)
                    return result

                def capacity(fd):
                    measured = statvfs(fd)
                    if (Path(os.readlink(f"/proc/self/fd/{fd}")) != path
                            or timing == "apply" and not planned):
                        return measured
                    if counter == "unreadable":
                        raise OSError("fixture statvfs failure")
                    counters = {name: getattr(measured, name) for name in
                                ("f_frsize", "f_bavail", "f_bfree", "f_blocks", "f_favail", "f_ffree", "f_files")}
                    if counter == "bad_unit":
                        counters["f_frsize"] = 0
                    elif counter == "f_bavail":
                        counters[counter] = demands[path].blocks - 1
                    else:
                        counters[counter] = demands[path].inodes - 1
                    return SimpleNamespace(**counters)

                points = []
                with (patch.object(os, "fstatvfs", capacity),
                      patch.object(adapter.SupervisorAdapter, "plan", ordinary_plan)):
                    self.box._hold("prepare_capacity_unproved", lambda: upgrade.prepare_gate_b(self.cfg, hook=points.append))
                self.assertEqual(bool(planned), timing == "apply")
                self.assertEqual(points, [])
                self.assertEqual(self.stores(), saved)

    def test_E23_prepare_attestation_requires_actual_acquisition_and_descriptor_session(self):
        with ExitStack() as held:
            entry = upgrade._gate_b_upgrade(self.cfg, held)
            target, observe = upgrade._upgrade_observer(entry)
            state = entry.adapter.ordinary(target, entry.lock, observe).observation
            wrapped = observe(target, entry.lock, preparing=True).attest
            self.assertTrue(any(proof.check is model.Check.PREPARE
                                for proof in wrapped(state, entry.lock).attestations))
            for current, acquisition in (
                (state, copy(entry.lock)),
                (replace(state, descriptor_session=state.descriptor_session + 1), entry.lock),
            ):
                with self.subTest(lock_changed=acquisition is not entry.lock):
                    with self.assertRaisesRegex(model.Refused, "^stale_producer_evidence$"):
                        wrapped(current, acquisition)

    def test_E23_late_capacity_loss_after_ledger_confirmation_precedes_publish(self):
        # The installed ENROLL append opens this lease before active PREPARE.
        # Reproduce that exclusion state for this isolated active-line fixture.
        with ExitStack() as held:
            entry = upgrade._gate_b_upgrade(self.cfg, held)
            held.enter_context(LedgerStore(self.box.ledger, entry.lock).serialize())
        before = self.stores()
        confirm = LedgerStore.confirm_durable
        statvfs = os.fstatvfs
        confirmed = False

        def confirm_then_lose_space(store, chains):
            nonlocal confirmed
            confirm(store, chains)
            confirmed = True

        def capacity(fd):
            counters = statvfs(fd)
            if confirmed and Path(os.readlink(f"/proc/self/fd/{fd}")) == self.box.ledger.parent:
                return SimpleNamespace(**(vars(counters) | {"f_bavail": 0}))
            return counters

        cuts = []
        with (patch.object(LedgerStore, "confirm_durable", confirm_then_lose_space),
              patch.object(os, "fstatvfs", capacity)):
            self.box._hold("prepare_capacity_unproved", lambda: upgrade.prepare_gate_b(self.cfg, hook=cuts.append))
        self.assertTrue(confirmed)
        self.assertEqual(cuts, [])
        self.assertEqual(self.stores(), before)

    def test_E23_capacity_path_loss_refuses_as_target_allocation_unproved(self):
        physical = host.physical_availability
        ledger_parent = self.box.ledger.parent
        for path in (self.box.live, ledger_parent):
            with self.subTest(path=path.name):
                before = self.stores()
                displaced = path.with_name(path.name + "-displaced")
                cuts = []
                lost = []

                def sample_then_displace(fd, **kwargs):
                    availability = physical(fd, **kwargs)
                    if Path(os.readlink(f"/proc/self/fd/{fd}")) == ledger_parent:
                        path.rename(displaced)
                        lost.append(path)
                    return availability

                def prepare():
                    try:
                        upgrade.prepare_gate_b(self.cfg, hook=cuts.append)
                    finally:
                        if displaced.exists():
                            displaced.rename(path)

                with patch.object(host, "physical_availability", sample_then_displace):
                    self.box._hold("target_allocation_unproved", prepare)
                self.assertEqual(lost, [path])
                self.assertEqual(cuts, [])
                self.assertEqual(self.stores(), before)

    def stores(self):
        box = self.box
        instance = box.live.parent
        parents = (box.ledger.parent, box.tree.manifest_path.parent, box.tree.marker_path.parent,
                   instance / "custody", instance / "stage")
        stores = {path: path.read_bytes() for parent in parents for path in parent.iterdir() if path.is_file()}
        for parent in (box.live, *(box.tree.paths.mounts / role.removeprefix("scratch:")
                                   for role in model.PROFILE_SCRATCH)):
            for name in NONCE_NAMES:
                path = parent / name
                stores[path] = path.read_bytes() if path.exists() else None
        return stores

    def assert_stopped_source_hold(self):
        saved = self.stores()
        self.box._hold("stopped_source_unproved", lambda: upgrade.prepare_gate_b(self.cfg))
        self.assertEqual(self.stores(), saved)

    def test_E23_prepare_requires_control_file(self):
        (self.box.live / "pg/global/pg_control").unlink()
        self.assert_stopped_source_hold()

    def test_E23_prepare_requires_pid_file_absence(self):
        (self.box.live / "pg/postmaster.pid").touch()
        self.assert_stopped_source_hold()

    def test_E23_prepare_requires_stopped_control_state(self):
        (self.box.live / "pg/global/pg_control").write_bytes(control_record(state=6))
        self.assert_stopped_source_hold()

    def test_E23_prepare_pid_appears_during_measurement(self):
        read = producer._read

        def read_with_late_pid(*args):
            raw = read(*args)
            if args[1] == "pg_control":
                (self.box.live / "pg/postmaster.pid").touch()
            return raw

        # Check the first measurement itself. A later PID check on a different
        # observation also sees the file and would mask loss of the second check.
        with self.enterContext(ExitStack()) as held:
            entry = upgrade._gate_b_upgrade(self.cfg, held)
            with patch.object(producer, "_read", side_effect=read_with_late_pid):
                target, _ = upgrade._upgrade_observer(entry)
            self.assertEqual(target.live.system_identifier, str(SYSTEM_IDENTIFIER))
        pid = self.box.live / "pg/postmaster.pid"
        self.assertTrue(pid.exists())
        pid.unlink()
        with patch.object(producer, "_read", side_effect=read_with_late_pid):
            self.assert_stopped_source_hold()

    def test_E23_prepare_rechecks_identifier_after_planning(self):
        plan = adapter.SupervisorAdapter.plan

        def change_after_plan(*args, **kwargs):
            planned = plan(*args, **kwargs)
            self.assertEqual(planned.target.live.system_identifier, str(SYSTEM_IDENTIFIER))
            (self.box.live / "pg/global/pg_control").write_bytes(control_record(identifier=SYSTEM_IDENTIFIER + 1))
            return planned

        with patch.object(adapter.SupervisorAdapter, "plan", change_after_plan):
            self.assert_stopped_source_hold()

    def test_E23_prepare_kill_then_exact_projections_and_early_launch_hold(self):
        cfg = self.cfg
        kill_at(self, lambda hit: upgrade.prepare_gate_b(cfg, hook=hit), "ledger-after-rename")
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

        upgrade.prepare_gate_b(self.cfg)
        rows = Chains.decode(box.ledger.read_bytes()).ledger.records
        self.assertEqual(rows[-1].kind, "inventory")
        self.assertEqual(rows[-1].data, (cases.phase(prepared).digest, cases.phase(prepared).data[0]))
        self.box._hold("protected_transaction_held_by_b0d", lambda: upgrade.prepare_gate_b(self.cfg))

    def test_E25_abandon_at_raw_prepared_selects_rescind(self):
        upgrade.prepare_gate_b(self.cfg)
        before = self.stores()
        original_plan = adapter.SupervisorAdapter.plan
        with patch.object(adapter.SupervisorAdapter, "plan", autospec=True, side_effect=original_plan) as plan:
            self.box._hold("current_proof_required", lambda: upgrade.abandon_prepared(self.cfg))
            self.assertIs(plan.call_args.args[1], model.Action.RESCIND)
        self.assertEqual(self.stores(), before)

    def test_E23_capture_retry_surfaces_existing_hold(self):
        upgrade.prepare_gate_b(self.cfg)
        before = self.stores()
        current = adapter.Reconciliation(model.Outcome.HOLD, "first_write_observation_changed")
        with patch.object(adapter.SupervisorAdapter, "reconcile_one", return_value=current):
            self.box._hold(current.reason, lambda: upgrade.prepare_gate_b(self.cfg))
        self.assertEqual(self.stores(), before)

    def test_reconcile_with_readiness_only_executes_projection_operations(self):
        before = self.stores()
        # A planned supervisor policy witness is distinct from the operations
        # this entry may execute. Isolate the dispatch from its policy producer.
        policy = SimpleNamespace(step=SimpleNamespace(operation=model.Operation.RECORD_POLICY_WITNESS))
        current = adapter.Reconciliation(model.Outcome.CONTINUE, "record_policy_witness", plan=policy)
        with (patch.object(adapter.SupervisorAdapter, "reconcile_one", return_value=current),
              patch.object(adapter.SupervisorAdapter, "execute") as execute):
            self.box._hold(current.reason, lambda: upgrade.reconcile_gate_b(self.cfg))
            execute.assert_not_called()
        self.assertEqual(self.stores(), before)

    def test_policy_dispatch_refuses_non_witness_plan(self):
        before = self.stores()
        wrong = SimpleNamespace(step=SimpleNamespace(operation=model.Operation.PROJECT_OWNER_DISPOSITION))
        current = adapter.Reconciliation(model.Outcome.CONTINUE, "project_owner_disposition", plan=wrong)
        sample = dict.fromkeys(gateb_entry._POLICY_PROBES, host.Status.OK)
        sample["core_pattern"] = host.Status.VIOLATION
        with (patch.object(host, "sample_memory_policy", return_value=sample),
              patch.object(adapter.SupervisorAdapter, "reconcile_one", return_value=current) as reconcile,
              patch.object(adapter.SupervisorAdapter, "execute") as execute):
            self.box._hold(current.reason, lambda: upgrade.reconcile_gate_b(self.cfg))
            self.assertEqual(reconcile.call_args.args[2].__name__, "observe")
            execute.assert_not_called()
        self.assertEqual(self.stores(), before)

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

    def test_layout_mapped_fallback_checks_backup_before_endpoint_locks(self):
        self.absent_disposition(generation=1)
        self.assertFalse(self.box.entry._scratch_unmapped(self.box.tree.paths))
        ledger = self.box.ledger.read_bytes()
        stage = self.box.live.with_name("stage")
        owner_dir = self.box.tree.paths.run.parent / "private-owner"
        backup = owner_dir / "backup"
        backup.mkdir(parents=True)
        cfg = SimpleNamespace(**(vars(self.cfg) | {"owner_dir": str(owner_dir)}))
        self.assertEqual(upgrade.reconcile_gate_b(cfg), "projected")
        self.box.ledger.write_bytes(ledger)
        before = self.stores()
        scope = self.box.tree.paths.mounts / "verify/scope-verifier"
        scope.mkdir()
        with patch.object(routing.host, "storage_scope_fds", side_effect=AssertionError("restricted scope pin")):
            self.box._hold("recovery_copy_scope_unbound", lambda: upgrade.reconcile_gate_b(cfg))
        self.assertEqual(self.stores(), before)
        self.assertTrue(scope.is_dir())
        scope.rmdir()
        backup.rmdir()
        backup.symlink_to(stage, target_is_directory=True)
        with patch.object(daemon, "endpoint_acquisitions", wraps=daemon.endpoint_acquisitions) as acquire:
            self.box._hold("target_allocation_unproved", lambda: upgrade.reconcile_gate_b(cfg))
            acquire.assert_not_called()
        self.assertEqual(self.stores(), before)

    def test_B72_wrong_disposition_scope_holds_before_append(self):
        self.absent_disposition(generation=2)
        self.box._hold("owner_disposition_authorization_missing", lambda: upgrade.reconcile_gate_b(self.cfg))

    def test_B72_readiness_absent_dispatch_refuses_non_disposition_plan(self):
        self.absent_disposition(generation=1)
        before = self.stores()
        step = SimpleNamespace(operation=model.Operation.PROJECT_PREPARED_JOURNAL)
        plan = SimpleNamespace(step=step)
        decision = adapter.Reconciliation(model.Outcome.CONTINUE, "project_prepared_journal", plan=plan)
        with (patch.object(adapter.SupervisorAdapter, "reconcile_one", return_value=decision),
              patch.object(adapter.SupervisorAdapter, "execute") as execute):
            self.box._hold(decision.reason, lambda: upgrade.reconcile_gate_b(self.cfg))
            execute.assert_not_called()
        self.assertEqual(self.stores(), before)

    def unmap_fixture_scratch(self):
        tree = self.box.tree
        block = tree.paths.sys / "block"
        block.mkdir()
        (block / "dm-0").symlink_to(tree.mappers["instance"])
        for name in routing.host.ALLOCATIONS[1:]:
            (tree.paths.dev / "mapper" / ("upms-" + name)).unlink()
        tree.mountinfo.write_text(tree.mount_rows[0])
        return tree, block

    def test_SC1_each_mapping_reader_source_can_independently_prevent_projection(self):
        self.absent_disposition(generation=1)
        tree, block = self.unmap_fixture_scratch()
        mapper = tree.paths.dev / "mapper" / "upms-verify"
        sysfs = block / "dm-1"
        observed = self.box.entry._scratch_unmapped
        before = self.stores()
        self.assertTrue(observed(tree.paths))
        for source in ("mapper", "sysfs", "mount", "submount", "unmeasurable", "malformed name", "sysfs loop"):
            with self.subTest(source=source):
                dm_name = tree.mappers["verify"] / "dm/name"
                original = dm_name.read_bytes()
                if source == "mapper":
                    mapper.symlink_to(tree.paths.dev / "missing-device")
                elif source == "mount":
                    tree.mountinfo.write_text(tree.mount_rows[0] + tree.mount_rows[1])
                elif source == "submount":
                    subtree = tree.mount_rows[1].replace("/verify ", "/verify/nested ")
                    self.assertNotEqual(subtree, tree.mount_rows[1])
                    tree.mountinfo.write_text(tree.mount_rows[0] + subtree)
                elif source == "sysfs loop":
                    sysfs.symlink_to(sysfs)
                else:
                    sysfs.symlink_to(tree.mappers["verify"])
                    if source == "unmeasurable":
                        dm_name.unlink()
                    elif source == "malformed name":
                        dm_name.write_text("broken mapper name\n")
                try:
                    self.assertFalse(observed(tree.paths))
                    with patch.object(adapter.SupervisorAdapter, "execute") as execute:
                        self.box._hold("target_allocation_unproved", lambda: upgrade.reconcile_gate_b(self.cfg))
                        execute.assert_not_called()
                    self.assertEqual(self.stores(), before)
                finally:
                    tree.mountinfo.write_text(tree.mount_rows[0])
                    mapper.unlink(missing_ok=True)
                    sysfs.unlink(missing_ok=True)
                    dm_name.write_bytes(original)

    def test_SC1_rechecks_unmapping_during_observation_and_before_append(self):
        self.absent_disposition(generation=1)
        self.unmap_fixture_scratch()
        before = self.stores()
        module = self.box.entry
        scan = module.observe_disposition_inventory
        with (patch.object(module, "_scratch_unmapped", side_effect=(True, False)),
              patch.object(module, "observe_disposition_inventory", wraps=scan) as inventory):
            self.box._hold("scratch_mapping_absence_unproved", lambda: upgrade.reconcile_gate_b(self.cfg))
            inventory.assert_not_called()
        with (patch.object(module, "_scratch_unmapped", side_effect=(True, True, False)),
              patch.object(adapter.SupervisorAdapter, "execute") as execute):
            self.box._hold("scratch_mapping_absence_unproved", lambda: upgrade.reconcile_gate_b(self.cfg))
            execute.assert_not_called()
        with patch.object(module, "_scratch_unmapped", side_effect=(True, True, True, False)):
            self.box._hold("scratch_mapping_absence_unproved", lambda: upgrade.reconcile_gate_b(self.cfg))
        self.assertEqual(self.stores(), before)

    def test_SC1_instance_scan_keeps_copy_and_blocks_other_effects(self):
        self.absent_disposition(generation=1)
        self.unmap_fixture_scratch()
        before = self.stores()
        path = self.box.live / ("upms-b8-" + "f" * 64 + "-1.upmsimg")
        path.write_bytes(b"copy in the wrong instance root")
        try:
            self.box._hold("recovery_copy_at_wrong_root", lambda: upgrade.reconcile_gate_b(self.cfg))
            self.assertEqual(path.read_bytes(), b"copy in the wrong instance root")
            self.assertEqual(self.stores(), before)
        finally:
            path.unlink()
        prepared = next(row for row in Chains.decode(self.box.ledger.read_bytes()).ledger.records
                        if row.kind == model.Phase.PREPARED)
        copy = next(item for item in prospective_copies(self.box.line[1], 1, generations=dict(prepared.data[0]))
                    if item.kind == "sealed")
        path = self.box.live.with_name("custody") / copy.name
        path.write_bytes(b"copy with no reader authorization")
        try:
            with_copy = self.stores()
            self.box._hold("capture_residue_without_authorization", lambda: upgrade.reconcile_gate_b(self.cfg))
            self.assertEqual(path.read_bytes(), b"copy with no reader authorization")
            self.assertEqual(self.stores(), with_copy)
        finally:
            path.unlink()
        self.box._hold("readiness_absent", lambda: upgrade.prepare_gate_b(self.cfg))
        self.box._hold("readiness_absent", lambda: upgrade.abandon_prepared(self.cfg))
        self.assertEqual(self.stores(), before)
        self.assertEqual(upgrade.reconcile_gate_b(self.cfg), "projected")

    def test_SC1_restricted_observation_requires_configured_live(self):
        self.absent_disposition(generation=1)
        self.unmap_fixture_scratch()
        cfg = SimpleNamespace(**(vars(self.cfg) | {"data_dir": str(self.box.live.with_name("stage"))}))
        before = self.stores()
        self.box._hold("target_allocation_unproved", lambda: upgrade.reconcile_gate_b(cfg))
        self.assertEqual(self.stores(), before)

    def test_SC1_unmounted_disposition_wrong_scope_is_held(self):
        self.absent_disposition(generation=2)
        self.unmap_fixture_scratch()
        before = self.stores()
        self.box._hold("owner_disposition_authorization_missing", lambda: upgrade.reconcile_gate_b(self.cfg))
        self.assertEqual(self.stores(), before)

    def test_SC1_restricted_observation_requires_exact_pins_and_unmapped_slots(self):
        self.absent_disposition(generation=1)
        scratches = tuple(ScratchObservation(role, None, None) for role in model.PROFILE_SCRATCH)

        def scan(supervisor, observed):
            return observe_disposition_inventory(supervisor.lock, observed, self.cfg.socket,
                                                 *supervisor.endpoint_locks, self.box.line[1])

        with ExitStack() as held:
            supervisor = upgrade._gate_b_upgrade(self.cfg, held, require_pg=False)
            supervisor._bind(disposition_only=True)
            self.assertEqual(set(supervisor.session.pins), set(model.ROLES))
            for operation in (lambda: supervisor.ordinary(adapter.Transaction.IN_PROCESS),
                              lambda: supervisor.action(model.Action.PREPARE)):
                self.box._hold("gate_b_entry_operation_changed", operation)
            with self.assertRaisesRegex(model.Refused, "^recovery_copy_allocation_unavailable$"):
                scan(supervisor, supervisor._measure_directories(supervisor.lock, scratches))

        self.unmap_fixture_scratch()
        with ExitStack() as held:
            supervisor = upgrade._gate_b_upgrade(self.cfg, held, require_pg=False)
            supervisor._bind(disposition_only=True)
            for operation in (lambda: supervisor.ordinary(adapter.Transaction.IN_PROCESS),
                              lambda: supervisor.action(model.Action.PREPARE)):
                self.box._hold("gate_b_entry_operation_changed", operation)
            measured = supervisor._measure_directories(supervisor.lock, scratches)
            self.assertEqual(scan(supervisor, measured).capture_residue, ())
            for slot in (replace(scratches[0], mapping=1), replace(scratches[0], directory=measured.directories[0]),
                         replace(scratches[0], capture_staging=(1,))):
                with self.subTest(slot=slot), self.assertRaisesRegex(model.Refused,
                                                                     "^recovery_copy_allocation_unavailable$"):
                    scan(supervisor, replace(measured, scratches=(slot, *scratches[1:])))
            with self.assertRaisesRegex(model.Refused, "^recovery_copy_allocation_unavailable$"):
                scan(supervisor, replace(measured, directories=measured.directories[1:]))

    def test_B72_missing_current_mount_keeps_allocation_observation_held(self):
        self.absent_disposition(generation=1)
        tree = self.box.tree
        tree.mountinfo.write_text("".join(tree.mount_rows[:-1]))
        self.box._hold("target_allocation_unproved", lambda: upgrade.reconcile_gate_b(self.cfg))

    def test_B72_owner_manifest_scope_and_features(self):
        self.absent_disposition(generation=1)
        manifest = self.box.tree.manifest_path
        original = manifest.read_text().splitlines(keepends=True)
        for cut, reason in (
            ("pending", "active_enrollment_required"),
            ("missing allocation", "recovery_copy_allocation_unavailable"),
            ("preallocation", "target_allocation_unproved"),
            ("metadata checksum", "target_allocation_unproved"),
        ):
            with self.subTest(cut=cut):
                rows = original.copy()
                if cut == "pending":
                    line = next(index for index, row in enumerate(rows) if row.startswith("enrollment\t"))
                    rows[line] = rows[line].replace("\tactive\n", "\tpending\n")
                else:
                    line = next(index for index, row in enumerate(rows) if row.startswith("cur\tdiag\t"))
                    if cut == "missing allocation":
                        del rows[line]
                    else:
                        fields = rows[line].rstrip("\n").split("\t")
                        fields[9 if cut == "preallocation" else 11] = "no"
                        rows[line] = "\t".join(fields) + "\n"
                manifest.write_text("".join(rows))
                before = self.stores()
                self.box._hold(reason, lambda: upgrade.reconcile_gate_b(self.cfg))
                self.assertEqual(self.stores(), before)

    def test_B72_owner_or_readiness_changes_during_pin_measurement(self):
        self.absent_disposition(generation=1)
        manifest = self.box.tree.manifest_path
        readiness = self.box.tree.marker_path
        before = self.stores()
        for cut in ("readiness", "owner"):
            with self.subTest(cut=cut), ExitStack() as held:
                entry, _ = held.enter_context(self.box.entry.route(self.cfg))
                path = readiness if cut == "readiness" else manifest
                original = path.read_bytes() if path.exists() else None
                path.write_bytes(b"readiness appeared\n" if cut == "readiness" else
                                 original.replace(b"\tactive\n", b"\tpending\n"))
                try:
                    with self.assertRaisesRegex(model.Refused, "^readiness_unproved$"):
                        entry._bind(disposition_only=True)
                finally:
                    if original is None:
                        path.unlink()
                    else:
                        path.write_bytes(original)
        self.assertEqual(self.stores(), before)

    def test_B72_persistent_roles_must_observe_one_chain(self):
        self.absent_disposition(generation=1)
        observe = routing.host._observe_chain

        def different_stage(fd, record, paths):
            chain, *rest = observe(fd, record, paths)
            if Path(os.readlink(f"/proc/self/fd/{fd}")).name == "stage":
                chain = replace(chain, filesystem_uuid=routing.host_fixture.fs_uuid(91))
            return chain, *rest

        before = self.stores()
        with (patch.object(routing.host, "_observe_chain", side_effect=different_stage),
              patch.object(locks, "descriptor_session", wraps=locks.descriptor_session) as bind_session):
            self.box._hold("target_allocation_unproved", lambda: upgrade.reconcile_gate_b(self.cfg))
            bind_session.assert_not_called()
        self.assertEqual(self.stores(), before)

    def test_B72_rechecks_chain_identity_between_bind_and_append(self):
        self.absent_disposition(generation=1)
        observe = routing.host._observe_chain
        execute = adapter.SupervisorAdapter.execute
        remounted = False

        def observe_remount(*args):
            chain, *rest = observe(*args)
            if remounted:
                chain = replace(chain, filesystem_uuid=routing.host_fixture.fs_uuid(91))
            return chain, *rest

        def execute_after_remount(*args, **kwargs):
            nonlocal remounted
            remounted = True
            return execute(*args, **kwargs)

        before = self.stores()
        with (patch.object(routing.host, "_observe_chain", side_effect=observe_remount),
              patch.object(adapter.SupervisorAdapter, "execute", execute_after_remount)):
            self.box._hold("target_allocation_unproved", lambda: upgrade.reconcile_gate_b(self.cfg))
        self.assertTrue(remounted)
        self.assertEqual(self.stores(), before)


class PrepareCapacity(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory(dir=FIXTURE_ROOT, prefix="prepare-capacity-")))
        self.fd = os.open(self.root, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, self.fd)

    def wide_enrolled_prefix(self, *, renew=False):
        # Match the max-width codec reserve, including on the new session of
        # the renewal case. The modeled old and new session IDs are distinct.
        state = cases.enroll(cases.owner_selected() if renew else cases.initial())
        state = replace(state, descriptor_session=2**256 - int(renew))
        for role in model.ROLES:
            state = cases.changed_directory(state, role, object_id=sha256(role.encode()).hexdigest())
        return state

    def sizes(self, state):
        history = model._history(state.ledger)
        directories = tuple(model._directory(state, role) for role in model.ROLES)
        return gateb_entry._prepare_file_sizes(state, history, history.head, 1, directories)

    def encoded_prefixes(self, state, complete):
        rows = complete.ledger.records
        self.assertEqual(rows[:len(state.ledger.records)], state.ledger.records)
        self.assertEqual(rows[-1].kind, "inventory")
        self.assertEqual(complete.policy_log, state.policy_log)
        return [len(Chains(model.Ledger(rows[:count], rows[count - 1].digest), complete.policy_log).encode())
                for count in range(len(state.ledger.records), len(rows) + 1)]

    def counters(self, unit, *, available=100, inodes=100):
        return SimpleNamespace(
            f_frsize=unit, f_bavail=available, f_bfree=100, f_blocks=100,
            f_favail=inodes, f_ffree=100, f_files=100)

    def test_E23_ledger_reserve_covers_every_encoded_append_peak(self):
        state = self.wide_enrolled_prefix()
        complete = cases.act(cases.prepare(state), model.Action.INVENTORY)
        lengths = self.encoded_prefixes(state, complete)
        sizes, predecessor = self.sizes(state)
        self.assertEqual(sizes["external_ledger"], (lengths[-1],))
        self.assertEqual(predecessor, (lengths[0], lengths[-2]))

        projection = adapter._projection(complete.container)
        expected_files = {
            "instance": (32, 32, 32, len(_authority(projection)), len(model._record_bytes(projection.journal)),
                         len(model._record_bytes(projection.stage_marker))),
            **dict.fromkeys(model.PROFILE_SCRATCH, (32,)),
        }
        self.assertEqual(set(sizes), {*expected_files, "external_ledger"})
        for allocation, payloads in expected_files.items():
            self.assertCountEqual(sizes[allocation], payloads)
        first = len(state.ledger.records)
        for unit in (4096, 512):
            available = host.Availability(100, 100, unit)
            for allocation, payloads in expected_files.items():
                with self.subTest(unit=unit, allocation=allocation):
                    expected = sum(ceil(size / unit) for size in payloads) + len(payloads)
                    self.assertEqual(gateb_entry._require_prepare_capacity(available, sizes[allocation]),
                                     (expected, len(payloads), unit))
            demand = gateb_entry._require_prepare_capacity(available, sizes["external_ledger"],
                                                            growing_predecessor=predecessor)
            peaks = []
            for row, before, after in zip(complete.ledger.records[first:], lengths, lengths[1:]):
                with self.subTest(unit=unit, row=row.kind, tail=row.digest):
                    peak = ceil(before / unit) + ceil(after / unit) - ceil(lengths[0] / unit)
                    peaks.append(peak)
                    self.assertGreaterEqual(demand[0], peak + 1)
            self.assertEqual(demand, (max(peaks) + 1, 1, unit))

    def test_E23_ledger_capacity_refuses_one_fragment_below_encoded_peak(self):
        state = self.wide_enrolled_prefix()
        complete = cases.act(cases.prepare(state), model.Action.INVENTORY)
        initial, *_, before_inventory, final = self.encoded_prefixes(state, complete)
        unit = 4096
        payload_peak = ceil(before_inventory / unit) + ceil(final / unit) - ceil(initial / unit)
        peak_with_namespace = payload_peak + 1

        self.addCleanup(os.umask, os.umask(0o022))
        (self.root / "run").mkdir()
        with locks.acquire(self.root, actor="O", mode="exclusive", fixture=True):
            pass
        acquisition = self.enterContext(locks.acquire(self.root, actor="S", fixture=True))
        ledger_path = self.root / state.ledger_path
        ledger_path.write_bytes(Chains(state.ledger, state.policy_log).encode())
        paths = host.HostPaths(mounts=self.root / "mounts")
        paths.mounts.mkdir()
        roots = {name: paths.mounts / name for name in host.ALLOCATIONS}
        for root in roots.values():
            root.mkdir()
        pins = {}
        for role in model.PROFILE_SCRATCH:
            root = roots[role.removeprefix("scratch:")]
            fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
            self.addCleanup(os.close, fd)
            pins[role] = root, fd
        session = self.enterContext(locks.descriptor_session(acquisition, pins, lambda *_: True))
        entry = gateb_entry._Entry(None, paths, acquisition, None, None, None)
        device = os.fstat(self.fd).st_dev
        entry.chains = {
            name: host.ChainObservation("fixture-fs", host.ProtectionIdentity(name, 1, "luks", None, ""),
                                        (os.major(device), os.minor(device)), 7,
                                        host.MountedGeometry(100, 100, unit))
            for name in roots
        }
        self.enterContext(patch.object(host, "_mount_id", return_value=7))
        fixture_project_flags(self, {*roots.values(), ledger_path.parent})
        directories = tuple(model._directory(state, role) for role in model.ROLES)
        ledger_parent = os.fstat(self.fd)

        def capacity_at(available):
            def statvfs(fd):
                if os.path.samestat(ledger_parent, os.fstat(fd)):
                    return self.counters(unit, available=available, inodes=1)
                return self.counters(unit)

            with patch.object(os, "fstatvfs", statvfs):
                return entry._prepare_capacity(state, model._history(state.ledger), None, 1,
                                               directories, session, acquisition)

        for available in (payload_peak - 1, peak_with_namespace - 1):
            with (self.subTest(available=available),
                  self.assertRaisesRegex(model.Refused, "^prepare_capacity_unproved$")):
                capacity_at(available)
        self.assertEqual(capacity_at(peak_with_namespace)[-1], ("external_ledger", peak_with_namespace, 1, unit))
        self.assertEqual(ledger_path.read_bytes(), Chains(state.ledger, state.policy_log).encode())

    def test_W14c_ledger_reserve_includes_encoded_persistent_intent_renewal(self):
        prepared = cases.act(self.wide_enrolled_prefix(renew=True), model.Action.PREPARE)
        while cases.classify(prepared).step.operation != model.Operation.BEGIN_NONCE_REGISTRATION:
            prepared = cases.assert_edge(prepared, cases.classify(prepared).step)
        exposed = cases.assert_edge(prepared, cases.classify(prepared).step)
        old_intent = exposed.ledger.records[-1]
        restarted = model.process_crash(exposed)
        step = cases.classify(restarted).step
        self.assertEqual((step.operation, step.role), (model.Operation.RESUME_NONCE_REGISTRATION, "live"))
        resumed = cases.assert_edge(restarted, step)
        renewed_intent = resumed.ledger.records[-1]
        self.assertEqual((old_intent.kind, renewed_intent.kind), ("nonce_registration_intent",) * 2)
        self.assertNotEqual(old_intent.data[-1], renewed_intent.data[-1])
        complete = cases.act(cases.settle(resumed), model.Action.INVENTORY)
        lengths = self.encoded_prefixes(restarted, complete)
        sizes, predecessor = self.sizes(restarted)
        self.assertEqual(sizes["external_ledger"], (lengths[-1],))
        self.assertEqual(predecessor, (lengths[0], lengths[-2]))

        for unit in (512, 4096):
            demand = gateb_entry._require_prepare_capacity(
                host.Availability(100, 100, unit), sizes["external_ledger"], growing_predecessor=predecessor)
            peaks = [ceil(before / unit) + ceil(after / unit) - ceil(lengths[0] / unit)
                     for before, after in zip(lengths, lengths[1:])]
            for offset, peak in enumerate(peaks):
                with self.subTest(unit=unit, append=offset):
                    self.assertGreaterEqual(demand[0], peak + 1)
            self.assertEqual(demand, (max(peaks) + 1, 1, unit))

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
                command = (SimpleNamespace(pg_bin="unused"), SimpleNamespace(archive=str(filename), test=test),
                           str(self.path))
                with self.assertRaises(UpmsError) as caught:
                    if test:
                        restore_command._run_archive(*command, lambda _: None)
                    else:       # a live restore checks the file before its offer (Amendment 11)
                        restore_command._validated_selection(*command)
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
