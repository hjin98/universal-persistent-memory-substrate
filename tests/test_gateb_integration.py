"""Gate B stage M witnesses on the revision-8 owner fixture."""

from contextlib import ExitStack, contextmanager, redirect_stderr, redirect_stdout
from dataclasses import replace
import errno
import fcntl
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
import shutil
import stat
import struct
import sys
import tempfile
from threading import Lock
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from upms import cli, config, daemon, gateb_adapter as adapter, gateb_entry as entry
from upms import gateb_first_write as first_write, gateb_host as host, gateb_lock as locks
from upms import gateb_protocol as model, gateb_recovery as recovery, upgrade, upgrade_capture
from upms import gateb_scratch as scratch
from upms.errors import UpmsError
from upms.gateb_ledger import Chains, LedgerStore
from upms.gateb_nonce import NoncePublisher, RegisteredAllocation, _PHYSICAL
from upms.gateb_project_quota import FSGETXATTR, PROJINHERIT, ProjectQuota
from upms.gateb_recovery import NONCE_NAMES, prospective_copies

from . import gateb_quota_stub, gateb_sparse, test_gateb_owner as owner_fixture
from . import test_gateb_protocol as cases
from .test_gateb_host import put
from .test_gateb_layout import check_managed_socket_parents
from .test_gateb_upgrade import kill_at, no_launch


ENROLLMENT = "enrollment-a"
NAMES = owner_fixture.NAMES


def check_configured_socket_parents(test, fixture, refuse):
    def with_socket(socket):
        with fixture.socket_setting(socket):
            refuse()

    check_managed_socket_parents(test, fixture.root, fixture.stage, with_socket)


class _WithPinnedOwner(unittest.TestCase):
    def run(self, result=None):
        # The fixture owner loads a closed package in its own module namespace.
        with patch.dict(sys.modules):
            return super().run(result)


class EnrolledHost(_WithPinnedOwner):
    """Share the starting stores. Reboot cases build a separate host like BootReadinessHost."""

    @classmethod
    def setUpClass(cls):
        fixture = cls()
        cls.addClassCleanup(fixture.doCleanups)
        fixture.build_host()
        cls.fixture = fixture
        cls.initial_owner = fixture.owner.snapshot_files()
        cls.empty_ledger = fixture.ledger.read_bytes()

    def setUp(self):
        fixture = self.fixture
        self.root, self.paths, self.owner = fixture.root, fixture.paths, fixture.owner
        self.cfg, self.config_file = fixture.cfg, fixture.config_file
        self.ledger = fixture.ledger
        self.live, self.stage, self.custody = fixture.live, fixture.stage, fixture.custody
        self.system_identifier = fixture.system_identifier
        self.mount_rows = fixture.mount_rows
        self.restore_stores()
        self.owner.pattern.write_text("core.%p\n")
        self.simulate_kernel()

    def restore_stores(self):
        self.owner.restore_files(self.initial_owner)
        self.ledger.write_bytes(self.empty_ledger)
        for directory in (self.live, self.stage, self.custody, *(self.paths.mounts / name for name in NAMES[1:])):
            for name in NONCE_NAMES:
                (directory / name).unlink(missing_ok=True)
        for path in (self.custody / "authority", self.custody / "journal", self.stage / "marker"):
            path.unlink(missing_ok=True)

    def build_host(self):
        owner = self.owner = owner_fixture.Owner()
        self.addCleanup(owner.doCleanups)
        owner.setUp()
        self.root = root = owner.root
        self.live = owner.stopped_live_fixture()
        self.system_identifier = self.identifier
        self.ledger = root / "external/ledger.json"
        self.ledger.parent.chmod(0o700)
        self.ledger.write_bytes(Chains(model.Ledger(), model.Ledger()).encode())
        self.stage = self.live.with_name("stage")
        self.custody = self.live.with_name("custody")
        self.config_file = root / "upms.toml"
        endpoint = root / "e"
        endpoint.mkdir(mode=0o700)
        pg_bin = (Path(os.environ["UPMS_PG_BIN"]) if "UPMS_PG_BIN" in os.environ else
                  Path(os.fsdecode(os.environ["PATH"].split(os.pathsep)[0])))
        put(self.config_file, f"""schema = 1
tenant = "fixture"
data_dir = "{self.live}"
socket = "{endpoint / 's'}"
pg_socket_dir = "{endpoint / 'pg'}"
database = "upms"
pg_bin = "{pg_bin.resolve()}"
owner_dir = "{root / 'owner'}"
service_dir = "{root / 'service'}"
[sessions]
binding = "conservative"
""")
        self.cfg = self.fixture_config(self.config_file, config.load)
        self.paths = host.HostPaths(**{name: root / name for name in ("proc", "sys", "dev", "run", "etc")},
                                    mounts=root / "mnt/upms")
        self.project_mountinfo()

    def fixture_config(self, path, load):
        if (path is None or Path(path) != self.config_file
                or len(os.fsencode(self.root / "e/pg/.s.PGSQL.5432")) < config.SOCKET_PATH_MAX):
            return load(path)
        # This STUB tests fencing at an unused service endpoint. Its legacy
        # lock locators must stay beneath the canonical fixture root.
        with patch.object(config, "SOCKET_PATH_MAX", config.SOCKET_PATH_MAX + len(os.fsencode(self.root))):
            return load(path)

    def project_mountinfo(self):
        rows = json.loads((self.root / "mounts.json").read_text())
        self.mount_rows = {Path(row["target"]).name: row for row in rows}
        # The owner shims write property values consumed by findmnt/blkid.
        # The host reader consumes sysfs's newline-terminated form.
        for index in range(len(NAMES)):
            for field in (f"dm-{index}/dev", f"dm-{index}/dm/name", f"dm-{index}/dm/uuid", f"loop{index}/dev"):
                path = self.paths.sys / "block" / field
                if path.exists():
                    path.write_text(path.read_text().rstrip("\n") + "\n")
        mountinfo = "".join(
            f"{100 + NAMES.index(name)} 1 {row['maj:min']} {row['fsroot']} {row['target']} "
            f"rw - {row['fstype']} /{Path(row['source']).relative_to(self.root)} rw\n"
            for name, row in self.mount_rows.items())
        put(self.paths.proc / "self/mountinfo", owner_fixture.CONTAINING_MOUNT + mountinfo)

    def hide_scratch_mounts(self):
        path = self.paths.proc / "self/mountinfo"
        original = path.read_bytes()
        targets = {os.fsencode(row["target"]) for name, row in self.mount_rows.items() if name != "instance"}
        path.write_bytes(b"".join(row for row in original.splitlines(keepends=True) if row.split()[4] not in targets))
        return original

    def simulate_kernel(self):
        original_config = config.load
        original_acquire = locks.acquire
        original_observe = host._observe_chain
        original_ioctl = fcntl.ioctl
        original_statvfs = os.fstatvfs
        self.inode_generations = {}
        self.mounted_geometry = dict.fromkeys(NAMES, host.MountedGeometry(100_000, 20_000, 4096))
        self.capacity_counters = {
            path: SimpleNamespace(f_blocks=100_000, f_files=20_000, f_frsize=4096,
                                  f_bavail=50_000, f_bfree=60_000, f_favail=10_000, f_ffree=11_000)
            for path in (*(self.paths.mounts / name for name in NAMES), self.ledger.parent)
        }
        self.capacity_ioctl = {}
        self.capacity_trace = []

        def acquire(root, *args, **kwargs):
            if root == self.root:
                kwargs["fixture"] = True
            return original_acquire(root, *args, **kwargs)

        def role(fd):
            path = Path(os.readlink(f"/proc/self/fd/{fd}"))
            if path.is_relative_to(self.paths.mounts) and path != self.paths.mounts:
                return path.relative_to(self.paths.mounts).parts[0]
            return None

        def device(name):
            return os.makedev(*(int(part) for part in self.mount_rows[name]["maj:min"].split(":")))

        def descriptor_stat(fd):
            measured = os.fstat(fd)
            name = role(fd)
            return (SimpleNamespace(st_dev=device(name), st_ino=measured.st_ino,
                                    st_mode=measured.st_mode, st_nlink=measured.st_nlink)
                    if name in self.mount_rows else measured)

        def source_stat(path):
            self.assertTrue(path.is_relative_to(self.paths.dev))
            pair = path.read_text().split(":")
            return SimpleNamespace(st_mode=stat.S_IFBLK, st_rdev=os.makedev(*map(int, pair)))

        def fs_uuid(fd):
            name = role(fd)
            mount = self.mount_rows[name]
            return (self.paths.sys / "dev/block" / mount["maj:min"] / "fs").read_text().strip()

        def different_filesystems(ledger, allocation):
            return (Path(os.readlink(f"/proc/self/fd/{ledger}")) == self.ledger.parent
                    and role(allocation) == "instance")

        def generation(fd):
            info = os.fstat(fd)
            path = Path(os.readlink(f"/proc/self/fd/{fd}"))
            if path.parent == self.paths.mounts / (role(fd) or "") and any(
                    scope.name == path.name for scope in scratch.SCOPES.get(role(fd), ())):
                return host.DirectoryObjectWitness("ext4-inode-generation",
                                                   int(gateb_quota_stub.read(fd, "user.stub_inode_generation", b"0")))
            return host.DirectoryObjectWitness("ext4-inode-generation",
                                               self.inode_generations.get(info.st_ino, 123))

        def scope_quota(fd):
            kernel = gateb_quota_stub.Kernel(fd)
            return ProjectQuota(fd, ioctl=kernel.ioctl, control=kernel.control)

        def observe(fd, record, paths):
            if paths == self.paths and self.mounted_geometry is not None:
                record = replace(record, mounted_geometry=self.mounted_geometry.get(record.name))
            return original_observe(fd, record, paths)

        def capacity_ioctl(fd, request, *args):
            if request != FSGETXATTR:
                return original_ioctl(fd, request, *args)
            path = Path(os.readlink(f"/proc/self/fd/{fd}"))
            self.assertFalse(fcntl.fcntl(fd, fcntl.F_GETFL) & os.O_PATH)
            if path.is_relative_to(self.live):
                struct.pack_into("=IIIII", args[0], 0, PROJINHERIT, 0, 0, 1, 0)
                return 0
            self.assertIn(path, self.capacity_counters)
            self.capacity_trace.append(("ioctl", path, fd))
            flags = self.capacity_ioctl.get(path, 0)
            if isinstance(flags, OSError):
                raise flags
            struct.pack_into("=I", args[0], 0, flags)
            return 0

        def capacity_statvfs(fd):
            path = Path(os.readlink(f"/proc/self/fd/{fd}"))
            if path not in self.capacity_counters:
                return original_statvfs(fd)
            self.capacity_trace.append(("statvfs", path, fd))
            return self.capacity_counters[path]

        for owner, name, implementation in (
            (config, "load", lambda path=None: self.fixture_config(path, original_config)),
            (locks, "acquire", acquire),
            (entry, "_paths", lambda: self.paths),
            (host, "_descriptor_stat", descriptor_stat),
            (host, "_source_stat", source_stat),
            (host, "_mount_id", lambda fd, _: 100 + NAMES.index(role(fd))),
            (host, "_ext4_uuid", fs_uuid),
            (host, "_observe_chain", observe),
            (host, "_scope_quota", scope_quota),
            (host, "_scope_statvfs", lambda quota, fd: gateb_quota_stub.Kernel(quota.mount_fd).project_view(fd)),
            (host.fcntl, "ioctl", capacity_ioctl),
            (host.os, "fstatvfs", capacity_statvfs),
            (host, "directory_object_witness", generation),
            (host, "_dumpable", lambda: False),
            (host, "_core_limit_is_nonzero", lambda: False),
            (adapter, "_different_filesystems", different_filesystems),
        ):
            self.enterContext(patch.object(owner, name, implementation))
        self.enterContext(patch.object(entry, "pwd",
                                      SimpleNamespace(getpwuid=lambda _: SimpleNamespace(pw_dir=str(self.root)))))

    def command(self, *options, status=0, reason=None):
        if not options:                     # PREPARE has no command: D4 5.4 point 1 refuses the instance
            prepare = lambda: upgrade.prepare_gate_b(config.load(str(self.config_file)))
            return prepare() if reason is None else self.hold(reason, prepare)
        with redirect_stdout(StringIO()) as stdout, redirect_stderr(StringIO()) as stderr:
            result = cli.main(["--config", str(self.config_file), "upgrade", *options])
        self.assertEqual(result, status, (options, stdout.getvalue(), stderr.getvalue()))
        if reason is not None:
            self.assertIn(f'"reason": "{reason}"', stderr.getvalue())
        return json.loads(stdout.getvalue()) if result == 0 else None

    def read(self):
        return Chains.decode(self.ledger.read_bytes())

    def preparation_stores(self):
        files = [self.ledger, self.custody / "authority", self.custody / "journal", self.stage / "marker"]
        for role in (self.live, self.stage, self.custody, *(self.paths.mounts / name for name in NAMES[1:])):
            files.extend(role / name for name in NONCE_NAMES)
        return {path: path.read_bytes() if path.exists() else None for path in files}

    def restore_preparation_stores(self, saved):
        for path, raw in saved.items():
            if raw is None:
                path.unlink(missing_ok=True)
            else:
                path.write_bytes(raw)
                path.chmod(0o600)
        for folder in (self.ledger.parent, self.custody, self.stage):
            for temporary in folder.glob(".upms-b1-*.tmp"):
                temporary.unlink()

    def check_replacement_cuts(self, invoke, publisher, path, *, active_fence=True):
        baseline = self.preparation_stores()
        self.addCleanup(self.restore_preparation_stores, baseline)
        owner = self.owner.snapshot_files()
        fsync = os.fsync
        for cut in owner_fixture.PUBLISH_CUTS:
            for fault in (False, True) if cut in ("before-file-sync", "after-rename") else (False,):
                with self.subTest(publisher=publisher, cut=cut, fault=fault):
                    label = f"{publisher}-{cut}"
                    try:
                        if fault:
                            armed = False

                            def arm(point):
                                nonlocal armed
                                armed = point == label

                            def fail_sync(fd):
                                if armed:
                                    raise OSError(errno.EIO, "fixture publication sync fault")
                                return fsync(fd)

                            with patch.object(os, "fsync", fail_sync):
                                self.hold("target_allocation_unproved", lambda: invoke(arm))
                            self.assertTrue(armed)
                        else:
                            kill_at(self, invoke, label)
                        after = self.preparation_stores()
                        visible = cut in owner_fixture.RENAMED
                        self.assertEqual(after[path] != baseline[path], visible)
                        self.assertEqual({k: v for k, v in after.items() if k != path},
                                         {k: v for k, v in baseline.items() if k != path})
                        self.assertEqual(self.owner.snapshot_files(), owner)
                        if active_fence or visible:
                            self.require_ordinary_hold()
                        else:
                            with self.ordinary() as enrolled:
                                self.assertTrue(enrolled)
                    finally:
                        self.restore_preparation_stores(baseline)

    def test_W04a_d_prelaunch_replacement_kills_and_sync_faults(self):
        self.enroll()
        no_launch(self)
        prepare = lambda hit: upgrade.prepare_gate_b(self.cfg, hook=hit)
        project = lambda hit: upgrade.reconcile_gate_b(self.cfg, hook=hit)
        for invoke, publisher, path in (
            (prepare, "ledger", self.ledger),
            (project, "journal", self.custody / "journal"),
            (project, "authority", self.custody / "authority"),
            (project, "marker", self.stage / "marker"),
            (project, "ledger", self.ledger),
        ):
            self.check_replacement_cuts(invoke, publisher, path, active_fence=invoke is project)
            invoke(lambda _: None)
        self.assertEqual(self.read().ledger.records[-1].kind, "prepared_settled")

    def test_W04e_enrolled_nonce_file_rename_and_parent_cuts(self):
        self.enroll()
        no_launch(self)
        self.command()
        for _ in range(4):
            self.command("--reconcile-gate-b")
        before = self.preparation_stores()
        final, temporary = (self.live / name for name in NONCE_NAMES)
        op = model.Operation
        sync = os.fsync

        def publish(point, fault=None):
            with self.supervised() as (supervisor, target, _):
                nonce = self.nonce_publisher(supervisor)
                for operation in (op.BEGIN_NONCE_REGISTRATION, op.WRITE_NONCE_TEMPORARY,
                                  op.SYNC_NONCE_TEMPORARY, op.RENAME_NONCE,
                                  op.SYNC_VISIBLE_NONCE, op.SYNC_NONCE_DIRECTORY):
                    measured = nonce.observed_inputs(target, supervisor.lock)
                    target = replace(target, live=measured.directories[0])
                    plan = supervisor.adapter.reconcile_one(target, supervisor.lock, nonce.observed_inputs).plan
                    self.assertIs(plan.step.operation, operation)
                    if operation not in _PHYSICAL:
                        supervisor.adapter.execute(plan, nonce.observed_inputs, supervisor.lock)
                        continue
                    if fault is None or fault[0] is not operation:
                        nonce.execute(plan, point=point)
                        continue

                    def fail(fd):
                        if os.path.samestat(os.fstat(fd), fault[1].stat()):
                            raise OSError(errno.EIO, "fixture nonce sync fault")
                        return sync(fd)

                    with patch.object(os, "fsync", fail), self.assertRaisesRegex(OSError, "fixture nonce sync fault"):
                        nonce.execute(plan, point=point)
                    return

        for cut, visible, length in (
            ("nonce-before-write", temporary, 0),
            ("nonce-written", temporary, 32),
            ("nonce-temporary-synced", temporary, 32),
            ("nonce-renamed", final, 32),
            ("nonce-final-synced", final, 32),
            ("nonce-parent-synced", final, 32),
        ):
            with self.subTest(cut=cut):
                try:
                    kill_at(self, publish, cut)
                    self.assertEqual(visible.stat().st_size, length)
                    self.assertEqual(sum(path.exists() for path in (final, temporary)), 1)
                    self.assertEqual(self.read().ledger.records[-1].kind, "nonce_registration_intent")
                    self.require_ordinary_hold()
                finally:
                    self.restore_preparation_stores(before)
        for operation, path in ((op.SYNC_NONCE_TEMPORARY, temporary), (op.SYNC_VISIBLE_NONCE, final),
                                (op.SYNC_NONCE_DIRECTORY, self.live)):
            with self.subTest(sync_fault=operation):
                try:
                    publish(lambda _: None, (operation, path))
                    self.assertEqual(self.read().ledger.records[-1].kind, "nonce_registration_intent")
                    self.require_ordinary_hold()
                finally:
                    self.restore_preparation_stores(before)

    def ordinary(self):
        return entry.admit_direct(self.cfg, adapter.Transaction.IN_PROCESS)

    def hold(self, expected, run):
        with self.assertRaises(UpmsError) as caught:
            run()
        self.assertEqual(caught.exception.fields["reason"], expected)

    def require_ordinary_hold(self):
        with self.assertRaises(UpmsError):
            with self.ordinary():
                self.fail("ordinary admission crossed the enrolled fence")

    def enroll(self, *, negative_activation=False):
        marker = self.owner.ready.read_bytes()
        self.owner.invoke("authorize", ENROLLMENT)
        line = self.owner.read().enrollment
        self.assertEqual(line[-1], "pending")
        self.assertEqual(self.owner.ready.read_bytes(), marker)
        self.owner.invoke("activate", status=1, reason="pending_enrollment_unverified")
        with host.lifecycle_acquisition(self.paths, fixture=True) as acquisition:
            readiness = locks.observe_readiness(acquisition)
            self.assertEqual(readiness.status, "current", readiness.reason)
        with ExitStack() as held:
            supervisor = upgrade._gate_b_upgrade(self.cfg, held)
            target = supervisor._target(adapter.Transaction.IN_PROCESS)
            pending = supervisor.adapter.ordinary(target, supervisor.lock, supervisor._observed)
            self.assertIsNotNone(pending.observation, pending.reason)
        self.assertEqual(self.command("--enroll"), {"state": "enrollment_recorded"})
        enrolled, = self.read().ledger.records
        self.assertEqual(enrolled.data, line[:-1])
        if negative_activation:
            pid = self.live / "pg/postmaster.pid"
            pid.touch()
            try:
                self.owner.invoke("activate", status=1, reason="postmaster.pid present")
                self.assertEqual(self.owner.read().enrollment, line)
            finally:
                pid.unlink()
        self.owner.invoke("activate")
        self.assertEqual(self.owner.read().enrollment, (*line[:-1], "active"))
        self.assertEqual(self.owner.ready.read_bytes(), marker)
        self.assertEqual(self.read().ledger.records, (enrolled,))
        with self.ordinary() as enrolled_host:
            self.assertTrue(enrolled_host)
        return enrolled

    @property
    def identifier(self):
        with ExitStack() as held:
            fd = os.open(self.live / "pg", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            held.callback(os.close, fd)
            return first_write.stopped_system_identifier(fd)

    @contextmanager
    def supervised(self):
        with ExitStack() as held:
            supervisor = upgrade._gate_b_upgrade(self.cfg, held)
            target, observe = upgrade._upgrade_observer(supervisor)
            yield supervisor, target, observe

    def nonce_publisher(self, supervisor):
        def measure(target, acquisition):
            supervisor._require_configured_live()
            measured = supervisor._measure(target, acquisition)
            measured = supervisor._inventory(target, acquisition, measured).project(measured)
            stopped = first_write.observe(target, acquisition, measured, self.cfg.socket,
                                           supervisor.endpoint_locks, supervisor.adapter.projections)
            return supervisor._prepare_attestation(stopped, acquisition)

        return NoncePublisher(supervisor.adapter, supervisor.lock, self.cfg.socket,
                              *supervisor.endpoint_locks, measure)

    def check_recreated_live(self, binding):
        prefix = self.preparation_stores()
        original = self.live.with_name("w18-original-live")
        self.live.rename(original)
        try:
            shutil.copytree(original, self.live)
            inode = self.live.stat().st_ino
            self.assertNotEqual(inode, binding.inode)
            for generation in (binding.inode_generation, binding.inode_generation + 1):
                with self.subTest(recreated_inode=inode, generation=generation):
                    self.inode_generations[inode] = generation
                    with self.supervised() as (supervisor, target, observe):
                        self.assertEqual(target.live.inode, inode)
                        self.assertEqual(target.live.inode_generation, generation)
                        self.assertEqual(target.live.system_identifier, binding.system_identifier)
                        self.assertEqual(target.live.filesystem, binding.filesystem)
                        self.assertEqual(target.live.final, (prefix[self.live / NONCE_NAMES[0]] or b"").hex())
                        result = supervisor.adapter.reconcile_one(target, supervisor.lock, observe)
                        self.assertEqual(result.reason, "directory_continuity_unproved")
                        self.assertIsNone(result.plan)
                        self.assertEqual(self.preparation_stores(), prefix)
            self.inode_generations.pop(inode)
        finally:
            shutil.rmtree(self.live)
            original.rename(self.live)

    def test_W10_P04_W04f_real_FIRST_and_missing_or_changed_enrollment(self):
        self.command("--enroll", status=3, reason="no_owner_authorization")
        self.enroll(negative_activation=True)
        before = self.owner.snapshot_files()
        self.owner.invoke("teardown", status=1, reason="enrolled")
        self.assertEqual(self.owner.snapshot_files(), before)
        for command in (("rekey", "request"), ("retire",), ("close",), ("destroy",)):
            self.owner.invoke(*command, status=1, reason="B-0d")
            self.assertEqual(self.owner.snapshot_files(), before)
        gate = self.owner.manifest
        raw = gate.read_bytes()
        no_launch(self)
        gate.write_bytes(b"".join(row for row in raw.splitlines(keepends=True) if not row.startswith(b"enrollment\t")))
        try:
            self.hold("owner_enrollment_line_missing", lambda: upgrade.prepare_gate_b(self.cfg))
        finally:
            gate.write_bytes(raw)
        with self.ordinary() as enrolled_host:
            self.assertTrue(enrolled_host)

    def test_M01_mixed_protocol_refuses_without_touching_stores(self):
        self.enroll()
        saved = self.ledger.read_bytes(), self.owner.snapshot_files()
        original = locks.acquire

        def mismatch(root, *args, **kwargs):
            if root == self.root:
                kwargs["protocol"] = "upms-incompatible"
            return original(root, *args, **kwargs)

        with patch.object(locks, "acquire", mismatch):
            self.hold("target_allocation_unproved", lambda: upgrade.prepare_gate_b(self.cfg))
        self.assertEqual((self.ledger.read_bytes(), self.owner.snapshot_files()), saved)

    def test_P01_P03_W04f_owner_rechecks_FIRST_after_valid_activation_plan(self):
        owner = self.owner
        owner.invoke("authorize", ENROLLMENT)
        self.command("--enroll")
        base = (owner.state, owner.manifest, owner.serials, owner.ready, self.ledger)
        expected = tuple(path.read_bytes() for path in base)
        for fault, reason in (("withdrawn", "recorded_proof_revalidation_required"),
                              ("stale", "recorded_proof_revalidation_required"),
                              ("conflict", "conflicting_attestations"),
                              ("reversed conflict", "conflicting_attestations")):
            with self.subTest(fault=fault):
                tool, protocol, _ = owner.fixture_tool()
                validate = tool.validate

                def at_apply(step, **kwargs):
                    self.assertIs(step.operation, protocol.Operation.ACTIVATE_ENROLLMENT)
                    original = kwargs.pop("evidence")

                    def invalidate(state):
                        current = original(state)
                        first, = current.attestations
                        stale = replace(first, digest="f" * 64)
                        supplied = {"withdrawn": (), "stale": (stale,), "conflict": (first, stale),
                                    "reversed conflict": (stale, first)}
                        return replace(current, attestations=supplied[fault])

                    return validate(step, evidence=invalidate, **kwargs)

                tool.validate = at_apply
                with self.assertRaisesRegex(ValueError, reason):
                    tool.locked("activate", [])
                self.assertEqual(tuple(path.read_bytes() for path in base), expected)
        owner.invoke("activate")
        self.assertEqual(owner.read().enrollment[-1], "active")

    def test_M01_W04f_shared_enrollment_locks_through_sync_and_readback(self):
        owner = self.owner
        owner.invoke("authorize", ENROLLMENT)
        observed = []
        synced = []
        sync = os.fsync

        def trace_sync(fd):
            identity = os.fstat(fd)
            sync(fd)
            synced.append(identity)

        def supervisor_point(label):
            with self.assertRaises(BlockingIOError):
                with locks.acquire(self.root, actor="O", mode="exclusive", blocking=False):
                    self.fail("owner acquired between supervisor sync and readback")
            observed.append(label)
            if label == "ledger-after-parent-sync":
                self.assertTrue(os.path.samestat(synced[-1], self.ledger.parent.stat()))

        with patch.object(os, "fsync", side_effect=trace_sync):
            upgrade.enroll(self.cfg, hook=supervisor_point)
        self.assertIn("ledger-after-file-sync", observed)
        self.assertIn("ledger-after-parent-sync", observed)
        tool, protocol, _ = owner.fixture_tool()
        point = tool.point
        observed.clear()

        def owner_point(label):
            if "activate_enrollment" in label:
                with self.assertRaises(BlockingIOError):
                    with locks.acquire(self.root, actor="S", mode="shared", blocking=False):
                        self.fail("supervisor acquired between owner sync and readback")
                observed.append(label)
            return point(label)

        tool.point = owner_point
        tool.locked("activate", [])
        self.assertIn("activate_enrollment-manifest-after-parent-sync", observed)
        self.assertIn(f"observe-{protocol.Operation.ACTIVATE_ENROLLMENT.value}", observed)
        with self.ordinary() as enrolled_host:
            self.assertTrue(enrolled_host)

    def test_W04f_interrupted_owner_publication_holds_supervisor_until_owner_recovery(self):
        owner = self.owner
        before = self.ledger.read_bytes()
        marker = owner.ready.read_bytes()
        owner.invoke("authorize", ENROLLMENT, status=owner_fixture.KILLED,
                     cut="authorize_first_enrollment-manifest-after-rename")
        self.assertTrue(owner.journal.exists())
        self.command("--enroll", status=3, reason="target_allocation_unproved")
        self.assertEqual(self.ledger.read_bytes(), before)
        self.assertEqual(owner.invoke("status").stdout.strip(), "current")
        self.assertFalse(owner.journal.exists())
        self.assertEqual(self.command("--enroll"), {"state": "enrollment_recorded"})
        owner.invoke("activate", status=1, reason="fixture sync fault",
                     sync_fault="activate_enrollment-manifest-after-parent-sync")
        self.assertTrue(owner.journal.exists())
        self.hold("target_allocation_unproved", self._enter_ordinary)
        self.assertEqual(owner.invoke("status").stdout.strip(), "current")
        with self.ordinary() as enrolled_host:
            self.assertTrue(enrolled_host)
        self.assertEqual(owner.ready.read_bytes(), marker)

    def test_W04f_pending_and_active_owner_manifest_and_unlink_cuts(self):
        owner = self.owner
        ready = owner.ready.read_bytes()
        for action, args, operation, from_status, to_status in (
            ("authorize", (ENROLLMENT,), "authorize_first_enrollment", None, "pending"),
            ("activate", (), "activate_enrollment", "pending", "active"),
        ):
            original = owner.snapshot_files()
            ledger = self.ledger.read_bytes()
            labels = tuple(f"{operation}-manifest-{cut}" for cut in owner_fixture.PUBLISH_CUTS)
            labels += ("publication-before-unlink", "publication-after-unlink", "publication-after-parent-sync")
            for label in labels:
                faults = (False, True) if label.endswith(("before-file-sync", "after-rename", "after-unlink")) else (False,)
                for fault in faults:
                    with self.subTest(action=action, cut=label, sync_fault=fault):
                        owner.restore_files(original)
                        owner.invoke(action, *args, status=1 if fault else owner_fixture.KILLED,
                                     **({"sync_fault": label, "reason": "fixture sync fault"} if fault else {"cut": label}))
                        self.assertEqual(owner.ready.read_bytes(), ready)
                        self.assertEqual(self.ledger.read_bytes(), ledger)
                        if owner.journal.exists():
                            self.hold("target_allocation_unproved", self._enter_ordinary)
                        owner.invoke("status")
                        line = owner.read().enrollment
                        committed = label.startswith("publication-") or label.endswith(owner_fixture.RENAMED)
                        self.assertEqual(None if line is None else line[-1], to_status if committed else from_status)
                        self.assertFalse(owner.journal.exists())
            owner.restore_files(original)
            owner.invoke(action, *args)
            if action == "authorize":
                self.assertEqual(self.command("--enroll"), {"state": "enrollment_recorded"})
        with self.ordinary() as enrolled:
            self.assertTrue(enrolled)

    def test_W04h_enrolled_policy_withdrawal_and_publication_cuts(self):
        self.enroll()
        owner = self.owner
        owner.pattern.write_text("|fixture-pipe\n")
        prefix = owner.snapshot_files()
        ledger = self.ledger.read_bytes()
        withdraw = ("before-unlink", "after-unlink", "after-parent-sync")
        for label in (*(f"policy-withdraw-{cut}" for cut in withdraw),
                      *(f"policy-incident-manifest-{cut}" for cut in owner_fixture.PUBLISH_CUTS)):
            for fault in (False, True) if label.endswith(("after-unlink", "before-file-sync", "after-rename")) else (False,):
                with self.subTest(order="owner-first", cut=label, sync_fault=fault):
                    owner.restore_files(prefix)
                    owner.invoke("policy-check", status=1 if fault else owner_fixture.KILLED,
                                 **({"sync_fault": label, "reason": "fixture sync fault"} if fault else {"cut": label}))
                    self.assertEqual(owner.ready.exists(), label.endswith("before-unlink"))
                    self.assertEqual(self.ledger.read_bytes(), ledger)
                    self.require_ordinary_hold()
        owner.restore_files(prefix)
        self.check_replacement_cuts(lambda hit: upgrade.reconcile_gate_b(self.cfg, hook=hit),
                                    "ledger", self.ledger)
        self.assertEqual(self.command("--reconcile-gate-b"), {"state": "projected"})
        policy = self.ledger.read_bytes()
        for label in (*(f"policy-project-withdraw-{cut}" for cut in withdraw),
                      *(f"{publisher}-manifest-{cut}" for publisher in
                        ("policy-project", "persist_generation_taint", "clear_policy_guard",
                         "finish_policy_invalidation")
                        for cut in owner_fixture.PUBLISH_CUTS)):
            for fault in (False, True) if label.endswith(("after-unlink", "before-file-sync", "after-rename")) else (False,):
                with self.subTest(order="supervisor-first", cut=label, sync_fault=fault):
                    owner.restore_files(prefix)
                    owner.invoke("project-policy", status=1 if fault else owner_fixture.KILLED,
                                 **({"sync_fault": label, "reason": "fixture sync fault"} if fault else {"cut": label}))
                    self.assertEqual(owner.ready.exists(), label.endswith("before-unlink"))
                    self.assertEqual(self.ledger.read_bytes(), policy)
                    self.require_ordinary_hold()
        owner.restore_files(prefix)
        self.ledger.write_bytes(ledger)
        owner.invoke("policy-check", status=1, reason="core pattern")
        self.assertFalse(owner.ready.exists())
        owner_first = owner.snapshot_files()
        self.assertEqual(self.command("--reconcile-gate-b"), {"state": "projected"})
        policy = self.ledger.read_bytes()
        for publisher in ("persist_generation_taint", "clear_policy_guard", "finish_policy_invalidation"):
            for cut in owner_fixture.PUBLISH_CUTS:
                for fault in (False, True) if cut in ("before-file-sync", "after-rename") else (False,):
                    label = f"{publisher}-manifest-{cut}"
                    with self.subTest(order="owner-first projection", cut=label, sync_fault=fault):
                        owner.restore_files(owner_first)
                        owner.invoke("project-policy", status=1 if fault else owner_fixture.KILLED,
                                     **({"sync_fault": label, "reason": "fixture sync fault"}
                                        if fault else {"cut": label}))
                        self.assertFalse(owner.ready.exists())
                        self.assertEqual(self.ledger.read_bytes(), policy)
                        self.require_ordinary_hold()

    def check_policy_receipt(self, *, supervisor_first):
        owner = self.owner
        self.enroll()
        original = self.read()
        owner.pattern.write_text("|fixture-pipe\n")
        if not supervisor_first:
            owner.invoke("policy-check", status=1, reason="core pattern")
            self.assertFalse(owner.ready.exists())
        if not supervisor_first:
            self.assertTrue(owner.read().policy_guard[0])
            self.assertEqual(owner.read().policy_receipts, ())
        self.assertEqual(self.command("--reconcile-gate-b"), {"state": "projected"})
        witness, = self.read().policy.records
        self.assertEqual(len(witness.data), 4 if supervisor_first else 3)
        self.assertEqual(self.read().ledger, original.ledger)
        sample = host.sample_memory_policy(self.paths)
        expected = dict(domain="upms.gate-b.attestation", version=1, check=model.Check.POLICY.value,
                        origin="supervisor", instance=self.owner.read().enrollment[0], enrollment=ENROLLMENT,
                        incident=witness.data[0], affected=witness.data[1], statuses=tuple(sample.values()))
        self.assertEqual(witness.data[2], sha256(model._record_bytes(expected)).hexdigest())
        self.require_ordinary_hold()
        exact = self.read()
        broken = model._record(witness.kind, 0, (witness.data[0], witness.data[1][:-1], *witness.data[2:]),
                               model.ZERO)
        self.ledger.write_bytes(Chains(exact.ledger, model.Ledger((broken,), broken.digest)).encode())
        manifest = owner.manifest.read_bytes()
        reason = "affected set differs" if supervisor_first else "policy_incident_scope_mismatch"
        owner.invoke("project-policy", status=1, reason=reason)
        self.assertEqual(owner.manifest.read_bytes(), manifest)
        self.ledger.write_bytes(exact.encode())
        receipt = (witness.digest, witness.data[0], "supervisor" if supervisor_first else "owner_tool")
        owner.invoke("project-policy", status=1, reason="fixture sync fault",
                     sync_fault="persist_generation_taint-manifest-after-parent-sync")
        cut = owner.read()
        self.assertTrue(any(row.tainted for row in cut.current))
        self.assertTrue(cut.policy_guard[0])
        # Owner-first publishes its receipt at guard clear. In both orders
        # readiness stays withdrawn and ordinary entry stays fenced here.
        self.assertFalse(owner.ready.exists())
        self.require_ordinary_hold()
        self.assertEqual(cut.policy_receipts, (receipt,) if supervisor_first else ())
        owner.invoke("project-policy")
        self.assertEqual(owner.read().policy_receipts, (receipt,))
        self.assertFalse(owner.ready.exists())
        trace = owner.trace_rows()
        if supervisor_first:
            self.assertLess(trace.index("policy-project-manifest-after-parent-sync"),
                            trace.index("persist_generation_taint-manifest-after-rename"))
        self.assertLess(trace.index("persist_generation_taint-manifest-after-parent-sync"),
                        trace.index("clear_policy_guard-manifest-after-rename"))
        self.ledger.write_bytes(original.encode())
        owner.pattern.write_text("core.%p\n")
        self.require_ordinary_hold()
        self.command("--reconcile-gate-b", status=3, reason="projected_policy_witness_missing")
        owner.invoke("open", installed=True, status=1, reason="projected_policy_witness_missing")

    def test_W04h_RB02_owner_first_policy_witness_and_backchecks(self):
        self.check_policy_receipt(supervisor_first=False)

    def test_W04h_RB02_supervisor_first_policy_witness_and_backchecks(self):
        self.check_policy_receipt(supervisor_first=True)

    def test_W24_policy_clean_and_reused_incident_refuse_new_witness(self):
        self.enroll()
        before = self.read()
        self.assertEqual(self.command("--reconcile-gate-b"), {"state": "settled"})
        self.assertEqual(self.read(), before)
        self.owner.pattern.write_text("|fixture-pipe\n")
        self.command("--reconcile-gate-b")
        witness, = self.read().policy.records
        self.assertRegex(witness.data[0], "^[0-9a-f]{64}$")
        self.owner.invoke("project-policy")
        exact = self.read()
        incident_bytes = bytes.fromhex(witness.data[0])
        with patch.object(entry, "secrets", SimpleNamespace(token_bytes=lambda _: incident_bytes)):
            self.command("--reconcile-gate-b", status=3, reason="supervisor_policy_sample_unverified")
        self.assertEqual(self.read(), exact)
        self.assertEqual(self.command("--reconcile-gate-b"), {"state": "projected"})
        first, second = self.read().policy.records
        self.assertNotEqual(first.data[0], second.data[0])

    def test_W24_supervisor_first_policy_precedes_readiness_and_scratch_mounts(self):
        self.enroll()
        self.owner.ready.write_text("unproved fixture marker\n")
        self.owner.pattern.write_text("|fixture-pipe\n")
        pg = Path(self.cfg.pg_data)
        before = self.read()
        hidden = pg.with_name("saved-pg")
        pg.rename(hidden)
        mountinfo = self.paths.proc / "self/mountinfo"
        original = self.hide_scratch_mounts()
        try:
            self.assertEqual(self.command("--reconcile-gate-b"), {"state": "projected"})
        finally:
            hidden.rename(pg)
            mountinfo.write_bytes(original)
        after = self.read()
        self.assertEqual(after.ledger, before.ledger)
        self.assertEqual(len(after.policy.records), 1)
        self.assertEqual(self.owner.ready.read_text(), "unproved fixture marker\n")

    def test_A6_policy_routes_open_no_scope_and_cannot_switch_mode(self):
        self.enroll()
        owner = self.owner
        initial = owner.snapshot_files()
        ledger = self.ledger.read_bytes()
        mountinfo = self.paths.proc / "self/mountinfo"
        mounts = mountinfo.read_bytes()
        for mode in ("supervisor_policy", "owner_policy", "owner_policy_unmapped"):
            with self.subTest(mode=mode):
                owner.restore_files(initial)
                self.ledger.write_bytes(ledger)
                mountinfo.write_bytes(mounts)
                owner.pattern.write_text("|fixture-pipe\n")
                if mode.startswith("owner"):
                    owner.invoke("policy-check", status=1, reason="core pattern")
                if mode.endswith("unmapped"):
                    self.hide_scratch_mounts()
                with ExitStack() as held:
                    supervisor = upgrade._gate_b_upgrade(self.cfg, held, require_pg=False)
                    with patch.object(host, "storage_scope_fds", side_effect=AssertionError("policy opened scope")):
                        result = supervisor.reconcile_policy()
                    self.assertIsNotNone(result)
                    expected = {"live"} if mode == "supervisor_policy" else set(model.PERSISTENT_ROLES)
                    self.assertEqual(set(supervisor.session.pins), expected)
                    self.assertEqual(self.read().ledger, Chains.decode(ledger).ledger)
                    before = self.preparation_stores(), owner.snapshot_files()
                    self.hold("gate_b_entry_operation_changed",
                              lambda: supervisor.ordinary(adapter.Transaction.IN_PROCESS))
                    effect = Mock()
                    self.hold("gate_b_entry_operation_changed",
                              lambda: supervisor.action(model.Action.PREPARE, point=effect))
                    effect.assert_not_called()
                    supervisor.lock.check()
                    self.assertEqual((self.preparation_stores(), owner.snapshot_files()), before)
        owner.restore_files(initial)
        self.ledger.write_bytes(ledger)
        mountinfo.write_bytes(mounts)
        owner.pattern.write_text("core.%p\n")
        with ExitStack() as held:
            supervisor = upgrade._gate_b_upgrade(self.cfg, held)
            supervisor.ordinary(adapter.Transaction.IN_PROCESS)
            owner.pattern.write_text("|fixture-pipe\n")
            with self.assertRaisesRegex(model.Refused, "^gate_b_entry_operation_changed$"):
                supervisor.reconcile_policy(before_observe=Mock(side_effect=AssertionError("policy effect")))
            supervisor.lock.check()
        self.assertEqual(self.ledger.read_bytes(), ledger)

    def test_A5_markerless_prepare_rejects_a_named_scratch_operand_before_effect(self):
        self.enroll()
        candidate = self.paths.mounts / "verify" / "prospective-endpoint"
        with self.ordinary() as supervisor:
            self.assertTrue(supervisor)
        marker = self.owner.ready.read_bytes()
        self.owner.ready.unlink()
        try:
            self.hold("readiness_absent", self._enter_ordinary)
            before = self.preparation_stores(), self.owner.snapshot_files()
            with self.socket_setting(candidate):
                for options in ((), ("--abandon-prepared",)):
                    self.command(*options, status=3, reason="scratch_target_unadmitted")
                    self.assertFalse(candidate.exists())
                    self.assertFalse(candidate.with_name(candidate.name + ".cutover").exists())
                    self.assertFalse(candidate.with_name(candidate.name + ".lease").exists())
            self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), before)
        finally:
            self.owner.ready.write_bytes(marker)

    def test_the_upgrade_refuses_every_state_of_gate_b(self):
        """D4 0.86 §5.4 point 1 (T16(a) U5): an enrolment, active or not, and an attempt with its custody."""
        self.enterContext(patch.object(upgrade, "Server", side_effect=AssertionError("PostgreSQL started")))
        self.owner.invoke("authorize", ENROLLMENT)
        self.command("--enroll")
        for state, reach in (("pending", lambda: None), ("active", lambda: self.owner.invoke("activate")),
                             ("prepared", self.command)):
            reach()
            with self.subTest(enrolment=state):
                before = self.preparation_stores(), self.owner.snapshot_files()
                with redirect_stdout(StringIO()), redirect_stderr(StringIO()) as stderr:
                    for options in ((), ("--give-up",)):
                        self.assertEqual(cli.main(["--config", str(self.config_file), "upgrade", *options]), 3)
                self.assertEqual(stderr.getvalue().count('"error": "schema_unsupported", "reason": "gate_b"'), 2,
                                 stderr.getvalue())
                self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), before)
        self.assertEqual(self.read().ledger.records[-1].kind, "prepared")

    def test_T14_fault_facts_append_to_the_existing_normal_chain(self):
        from upms.gateb_b3_helper import _record_fault
        from upms.gateb_b3_workload import (ANCHOR_SCOPE, VERIFIER_SCOPE, BOUNDARY_MISMATCH,
                                            PREFLIGHT_UNPROVED, WRITE_FAULT, WRITER_QUOTA)

        self.enroll()
        self.command()
        self.require_ordinary_hold()
        before = self.read()
        owner_before = self.owner.snapshot_files()
        with ExitStack() as held:
            supervisor = upgrade._gate_b_upgrade(self.cfg, held)
            fd = supervisor.session.pins["live"][1]
            owner = supervisor.owner.instance

            def record(reason, scope, line=None):
                _record_fault(supervisor.lock, owner, fd, "1", reason, scope, line)

            cases = ((PREFLIGHT_UNPROVED, ANCHOR_SCOPE, None, "preflight_unproved", ()),
                     (BOUNDARY_MISMATCH, VERIFIER_SCOPE, None, "verified_mismatch", ()),
                     (WRITER_QUOTA, ANCHOR_SCOPE, None, "qualification_failure", (106, 107, 108)),
                     (WRITER_QUOTA, ANCHOR_SCOPE, 107, "qualification_failure", (107,)),
                     (WRITER_QUOTA, VERIFIER_SCOPE, None, "qualification_failure", (109, 110, 111)),
                     (WRITE_FAULT, VERIFIER_SCOPE, None, "write_fault", ()))
            for reason, scope, line, classification, lines in cases:
                with self.subTest(reason=reason, scope=scope, line=line):
                    tip = self.read()
                    record(reason, scope, line)
                    after = self.read()
                    self.assertEqual(after.policy, tip.policy)
                    self.assertEqual(after.ledger.records[:-1], tip.ledger.records)
                    row = after.ledger.records[-1]
                    self.assertEqual((row.kind, row.attempt, row.previous, row.data),
                                     ("scratch_fault", 1, tip.ledger.tail, (classification, *scope, lines)))
                    supervisor.lock.check()
        self.assertEqual(self.read().ledger.records[:len(before.ledger.records)], before.ledger.records)
        self.assertEqual(self.owner.snapshot_files(), owner_before)
        self.require_ordinary_hold()

    @contextmanager
    def backup_endpoint(self):
        backup = Path(self.cfg.owner_dir) / "backup"
        backup.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="backup-", dir=self.root) as directory:
            previous = Path(directory) / "previous"
            if os.path.lexists(backup):
                backup.rename(previous)
            try:
                backup.mkdir()
                yield backup
            finally:
                if backup.is_symlink():
                    backup.unlink()
                elif backup.exists():
                    backup.rmdir()
                if os.path.lexists(previous):
                    previous.rename(backup)

    @contextmanager
    def socket_setting(self, socket):
        original = self.config_file.read_text()
        field = f'socket = "{self.cfg.socket}"'
        self.assertIn(field, original)
        self.config_file.write_text(original.replace(field, f'socket = "{socket}"', 1))
        try:
            yield
        finally:
            self.config_file.write_text(original)

    def test_layout_supervisor_policy_keeps_its_anchor_with_aliased_backup(self):
        self.check_layout_policy_anchor(supervisor_first=True)

    def test_layout_owner_policy_keeps_its_anchor_with_aliased_backup_and_unknown_stage(self):
        self.check_layout_policy_anchor(supervisor_first=False)

    def test_layout_instance_device_alias_refuses_before_either_endpoint_lock(self):
        self.check_socket_parent_device_alias("instance")

    def test_layout_scratch_device_alias_refuses_before_either_endpoint_lock(self):
        self.check_socket_parent_device_alias("verify")

    def test_layout_socket_link_out_of_device_alias_refuses_before_either_endpoint_lock(self):
        self.check_socket_parent_device_alias("instance", outward=True)

    def check_socket_parent_device_alias(self, allocation, *, outward=False):
        self.enroll()
        self.owner.pattern.write_text("|fixture-pipe\n")
        alias = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="alias-", dir=self.root)))
        endpoint = alias / "s"
        if outward:
            endpoint.symlink_to(Path(self.cfg.socket).with_name("elsewhere"))
        original_entries = set(alias.iterdir())
        mountinfo = self.paths.proc / "self/mountinfo"
        raw = mountinfo.read_text()
        slot = str(self.paths.mounts / allocation)
        canonical = next(line for line in raw.splitlines() if line.split()[4] == slot)
        device = os.makedev(*map(int, canonical.split()[2].split(":")))
        existing_stat = host._descriptor_stat
        aliased = False

        def descriptor_stat(fd):
            info = existing_stat(fd)
            if aliased and os.path.samestat(os.fstat(fd), alias.stat()):
                return SimpleNamespace(st_dev=device)
            return info

        def start():
            return daemon.main(["--config", str(self.config_file)])

        prefix = self.preparation_stores()
        with (self.socket_setting(endpoint), patch.object(daemon, "disable_dumps"),
              patch.object(host, "_descriptor_stat", side_effect=descriptor_stat)):
            self.assertEqual(self.command("--reconcile-gate-b"), {"state": "projected"})
            self.restore_preparation_stores(prefix)
            with (patch.object(entry, "refusal", wraps=entry.refusal) as refused,
                  redirect_stderr(StringIO()) as stderr):
                self.assertEqual(start(), 3, stderr.getvalue())
            refused.assert_any_call("host_memory_policy_violated")
            self.restore_preparation_stores(prefix)
            for lock in set(alias.iterdir()) - original_entries:
                lock.unlink()

            mountinfo.write_text(raw + "200 " + canonical.split(" ", 1)[1].replace(slot, str(alias), 1) + "\n")
            aliased = True
            before = self.preparation_stores(), self.owner.snapshot_files()
            reason = "scratch_target_unadmitted" if allocation in scratch.SCOPES else "target_allocation_unproved"
            try:
                with patch.object(daemon, "runtime_acquisition", wraps=daemon.runtime_acquisition) as acquire:
                    self.command("--reconcile-gate-b", status=3, reason=reason)
                    with (patch.object(entry, "refusal", wraps=entry.refusal) as refused,
                          redirect_stderr(StringIO()) as stderr):
                        self.assertEqual(start(), 3, stderr.getvalue())
                    refused.assert_any_call(reason)
                    acquire.assert_not_called()
                self.assertEqual(set(alias.iterdir()), original_entries)
                self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), before)
            finally:
                mountinfo.write_text(raw)

    def check_layout_policy_anchor(self, *, supervisor_first):
        self.enroll()
        self.owner.pattern.write_text("|fixture-pipe\n")
        if not supervisor_first:
            self.owner.invoke("policy-check", status=1, reason="core pattern")
        prefix = self.preparation_stores()
        before = self.read()
        owner = self.owner.snapshot_files()

        def witness():
            self.assertEqual(self.command("--reconcile-gate-b"), {"state": "projected"})
            after = self.read()
            self.assertEqual(after.ledger, before.ledger)
            row, = after.policy.records
            self.assertEqual(len(row.data), 4 if supervisor_first else 3)
            self.assertEqual(self.owner.snapshot_files(), owner)
            return row

        with self.backup_endpoint() as backup:
            control = witness()
            self.restore_preparation_stores(prefix)
            backup.rmdir()
            backup.symlink_to(self.stage, target_is_directory=True)
            self.assertTrue(os.path.samefile(backup, self.stage))
            check_configured_socket_parents(self, self,
                lambda: self.command("--reconcile-gate-b", status=3, reason="target_allocation_unproved"))
            self.assertEqual(self.preparation_stores(), prefix)
            self.assertEqual(self.owner.snapshot_files(), owner)
            aliased = witness()
            self.assertEqual(aliased.data[1], control.data[1])
            if not supervisor_first:
                self.assertEqual(aliased, control)
                self.restore_preparation_stores(prefix)
                backup.unlink()
                backup.mkdir()
                unknown = put(self.stage / "unknown", "independent of the incident\n")
                try:
                    self.assertEqual(witness(), control)
                    self.assertEqual(unknown.read_text(), "independent of the incident\n")
                finally:
                    unknown.unlink()

    def test_layout_direct_admission_checks_backup_before_acquiring_endpoints(self):
        self.enroll()
        with self.backup_endpoint() as backup:
            with self.ordinary() as enrolled:
                self.assertTrue(enrolled)
            backup.rmdir()
            backup.symlink_to(self.stage, target_is_directory=True)
            before = self.preparation_stores(), self.owner.snapshot_files()
            with patch.object(daemon, "endpoint_acquisitions", wraps=daemon.endpoint_acquisitions) as acquire:
                self.hold("target_allocation_unproved", self._enter_ordinary)
                acquire.assert_not_called()
            self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), before)

    def test_layout_path_only_requires_exact_configured_role_path(self):
        self.enroll()
        alias = self.root / "alias-live-path-only"
        alias.symlink_to(self.live, target_is_directory=True)
        self.addCleanup(alias.unlink)
        self.assertTrue(os.path.samefile(alias / "pg", self.cfg.pg_data))
        before = self.preparation_stores(), self.owner.snapshot_files()
        with ExitStack() as held:
            acquisitions = daemon.endpoint_acquisitions(self.cfg, held)
            with entry.endpoint_scope(self.cfg, acquisitions):
                with entry.route(data_dir=self.live) as (routed, enrolled):
                    self.assertTrue(enrolled)
                    self.assertIsNotNone(routed)
                    self.assertIs(routed.endpoint_locks, acquisitions)

                def cross_alias():
                    with entry.route(data_dir=alias):
                        self.fail("path-only alias reached the routed entry")

                self.hold("target_allocation_unproved", cross_alias)
        self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), before)

    def test_RB02_surviving_generation_serial_with_missing_body(self):
        owner = self.owner
        self.enroll()
        body = owner.manifest.read_bytes()
        raw = owner.serials.read_bytes()
        old = next(row for row in raw.splitlines() if row.startswith(b"generation_serial\tverify\t"))
        _, _, number = old.split(b"\t")
        advanced = old[:old.rfind(b"\t") + 1] + str(int(number) + 1).encode()
        owner.serials.write_bytes(raw.replace(old, advanced))
        owner.invoke("status", status=1, reason="generation or restore history missing beneath serial")
        self.assertEqual(owner.manifest.read_bytes(), body)
        self.command(status=3, reason="readiness_unproved")
        self.assertEqual(owner.serials.read_bytes(), raw.replace(old, advanced))

    def test_W11_W20_real_enrolled_reader_holds_missing_and_wrong_mounts(self):
        self.enroll()
        marker = self.owner.ready
        ready = marker.read_bytes()
        mountinfo = self.paths.proc / "self/mountinfo"
        raw = mountinfo.read_text()
        marker.unlink()
        try:
            self.hold("readiness_absent", self._enter_ordinary)
        finally:
            marker.write_bytes(ready)
        rows = raw.splitlines(keepends=True)
        instance = next(row for row in rows if row.split()[4] == str(self.paths.mounts / "instance"))
        wrong_instance = raw.replace(instance, instance.replace(" ext4 ", " xfs ", 1), 1)
        for mutated in ("", "".join(rows[:-1]), wrong_instance):
            mountinfo.write_text(mutated)
            try:
                self.hold("readiness_unproved", self._enter_ordinary)
            finally:
                mountinfo.write_text(raw)
        with self.ordinary() as enrolled_host:
            self.assertTrue(enrolled_host)

    def test_E23_qualified_preflight_missing_and_PGDATA_pin(self):
        self.enroll()
        no_launch(self)
        before = self.read(), self.owner.snapshot_files()
        with patch.object(host, "require_capacity", side_effect=host.HostUnknown("fixture statvfs unavailable")):
            self.command(status=3, reason="prepare_capacity_unproved")
        pg = Path(self.cfg.pg_data)
        hidden = pg.with_name("saved-pg")
        pg.rename(hidden)
        pg.symlink_to(self.stage, target_is_directory=True)
        try:
            self.command(status=3, reason="target_allocation_unproved")
            self.hold("target_allocation_unproved", lambda: self._enter_ordinary())
        finally:
            pg.unlink()
            hidden.rename(pg)
            self.assertEqual((self.read(), self.owner.snapshot_files()), before)
        with self.ordinary() as enrolled_host:
            self.assertTrue(enrolled_host)

    def test_layout_configured_alias_is_protected_and_refuses_before_endpoint_effect(self):
        self.enroll()
        with ExitStack() as held:
            self.assertIsNotNone(upgrade._gate_b_upgrade(self.cfg, held))
        alias = self.root / "alias-live"
        alias.symlink_to(self.live, target_is_directory=True)
        cfg = replace(self.cfg, data_dir=str(alias))
        self.assertTrue(os.path.samefile(cfg.pg_data, self.cfg.pg_data))
        with entry.route(cfg) as (protected, enrolled):
            self.assertTrue(enrolled)
            self.assertIsNotNone(protected)
        before = self.preparation_stores(), self.owner.snapshot_files()
        with patch.object(daemon, "endpoint_acquisitions") as effect:
            with ExitStack() as held:
                self.hold("target_allocation_unproved", lambda: upgrade._gate_b_upgrade(cfg, held))
            effect.assert_not_called()
        self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), before)

    def test_layout_owner_backup_alias_refuses_before_endpoint_effect(self):
        self.enroll()
        cfg = replace(self.cfg, owner_dir=str(self.root / "owner-l1"))
        private = Path(cfg.owner_dir) / "backup"
        private.mkdir(parents=True)
        with ExitStack() as held:
            self.assertIsNotNone(upgrade._gate_b_upgrade(cfg, held))
        self.assertEqual(upgrade.reconcile_gate_b(cfg), "settled")
        private.rmdir()
        private.symlink_to(self.stage, target_is_directory=True)
        self.addCleanup(private.unlink)
        before = self.preparation_stores(), self.owner.snapshot_files()
        with patch.object(daemon, "endpoint_acquisitions") as effect:
            with ExitStack() as held:
                self.hold("target_allocation_unproved", lambda: upgrade._gate_b_upgrade(cfg, held))
            self.hold("target_allocation_unproved", lambda: upgrade.reconcile_gate_b(cfg))
            effect.assert_not_called()
        self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), before)

    def test_layout_running_marker_preserves_plain_identity_and_refuses_stopped_prepare(self):
        self.enroll()
        with self.supervised() as (_, stopped, __):
            self.assertEqual(stopped.live.system_identifier, self.system_identifier)
        pid = self.live / "pg/postmaster.pid"
        pid.touch(mode=0o600)
        try:
            before = self.preparation_stores(), self.owner.snapshot_files()
            with self.supervised() as (_, running, __):
                self.assertEqual(running.live, stopped.live)
            self.command(status=3, reason="stopped_source_unproved")
            self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), before)
            self.assertTrue(pid.exists())
        finally:
            pid.unlink()

    def test_layout_staged_credential_refuses_without_writing_protocol_records(self):
        self.enroll()
        with self.supervised() as (_, target, __):
            self.assertEqual(target.live.system_identifier, self.system_identifier)
        for name in ("cli.credential.pending-fixture", "PG_VERSION"):
            with self.subTest(name=name):
                staged = self.stage / name
                staged.write_text("fixture residue\n")
                before = self.preparation_stores(), self.owner.snapshot_files(), staged.read_bytes()
                try:
                    self.command(status=3, reason="recovery_copy_name_unclassifiable")
                    self.assertEqual((self.preparation_stores(), self.owner.snapshot_files(), staged.read_bytes()),
                                     before)
                finally:
                    staged.unlink()

    def test_layout_pg_child_requires_recorded_mount_and_project(self):
        self.enroll()
        with self.supervised() as (_, target, __):
            self.assertEqual(target.live.system_identifier, self.system_identifier)
        before = self.preparation_stores(), self.owner.snapshot_files()
        mount_id = host._mount_id
        ioctl = fcntl.ioctl
        fstat = os.fstat
        pg = self.live / "pg"

        def on_pg(fd):
            return Path(os.readlink(f"/proc/self/fd/{fd}")) == pg

        def wrong_mount(fd, paths):
            return mount_id(fd, paths) + on_pg(fd)

        def wrong_project(fd, request, *args):
            value = ioctl(fd, request, *args)
            if request == FSGETXATTR and on_pg(fd):
                struct.pack_into("=I", args[0], 12, 2)
            return value

        def wrong_owner(fd):
            info = fstat(fd)
            if not on_pg(fd):
                return info
            fields = {key: getattr(info, key) for key in dir(info) if key.startswith("st_")}
            fields["st_uid"] += 1
            return SimpleNamespace(**fields)

        for namespace, field, changed in ((host, "_mount_id", wrong_mount),
                                          (fcntl, "ioctl", wrong_project), (os, "fstat", wrong_owner)):
            with self.subTest(field=field), patch.object(namespace, field, changed):
                self.command(status=3, reason="target_allocation_unproved")
                self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), before)

    def test_layout_prepare_refuses_bad_inventory_and_foreign_project(self):
        self.enroll()
        (self.live / "archive-staging").mkdir(mode=0o700)
        self.addCleanup((self.live / "archive-staging").rmdir)
        before = self.preparation_stores(), self.owner.snapshot_files()
        for name in ("unknown", "objects/junk", "archive-staging/anything.partial"):
            item = put(self.live / name, "fixture\n")
            try:
                with self.subTest(name=name):
                    self.command(status=3, reason="live_instance_inventory_unproved")
                    self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), before)
                    self.assertEqual(item.read_text(), "fixture\n")
            finally:
                item.unlink()
        foreign = self.live / "log/local.log"
        with self.foreign_live_project(foreign):
            self.command(status=3, reason="live_instance_inventory_unproved")
        self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), before)
        self.assertTrue(foreign.is_file())
        self.command()
        self.assertEqual(self.read().ledger.records[-1].kind, "prepared")

    def test_sparse_prepare_agrees_with_first(self):
        self.enroll()
        before = self.preparation_stores(), self.owner.snapshot_files()
        with gateb_sparse.refused(self.live) as cases:
            for case in cases:
                with self.subTest(refused=case):
                    self.command(status=3, reason="live_instance_inventory_unproved")
                    self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), before)
        with gateb_sparse.admitted(self.live) as cases:
            for case in cases:
                with self.subTest(admitted=case):
                    self.restore_stores()
                    self.enroll()
                    self.command()
                    self.assertEqual(self.read().ledger.records[-1].kind, "prepared")

    def test_sparse_prepare_admits_a_recovered_cluster(self):
        self.enroll()
        with gateb_sparse.recovered(self.live, self.owner.pg_bin):
            self.assertEqual(gateb_sparse.sparse_files(self.live), {gateb_sparse.SEGMENT})
            self.command()
        self.assertEqual(self.read().ledger.records[-1].kind, "prepared")

    def test_sparse_prepare_needs_the_stop_after_the_walk(self):
        self.enroll()
        pid, control = self.live / "pg/postmaster.pid", self.live / "pg/global/pg_control"
        clean = control.read_bytes()
        prepared = self.live / "pg/pg_twophase/00000001"

        with gateb_sparse.residents(self.live, gateb_sparse.SEGMENT):
            gateb_sparse.holed(self.live / gateb_sparse.SEGMENT, 2 * gateb_sparse.PAGE)
            with gateb_sparse.at_walk(entry, "check_live_project", 0, None) as calls:
                self.command()
            self.restore_stores()
            self.enroll()
            before = self.preparation_stores(), self.owner.snapshot_files()
            stopped = entry, "check_live_project", "stopped_source_unproved"
            for name, change, (module, walk, reason) in (
                    ("pid", lambda: put(pid, "1\n"), stopped),
                    ("state", lambda: control.write_bytes(gateb_sparse.running(clean)), stopped),
                    ("prepared", lambda: put(prepared, "1\n"),
                     (recovery, "resident_use", "live_instance_inventory_unproved"))):
                for number in range(len(calls) + 1):
                    with self.subTest(change=name, walk=number):
                        try:
                            if number == 0:
                                change()
                            with gateb_sparse.at_walk(module, walk, number, change):
                                self.command(status=3, reason=reason)
                        finally:
                            pid.unlink(missing_ok=True)
                            prepared.unlink(missing_ok=True)
                            control.write_bytes(clean)
                        self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), before)

    @contextmanager
    def foreign_live_project(self, path):
        ioctl = fcntl.ioctl

        def foreign_project(fd, request, *args):
            result = ioctl(fd, request, *args)
            if request == FSGETXATTR and Path(os.readlink(f"/proc/self/fd/{fd}")) == path:
                struct.pack_into("=I", args[0], 12, 2)
            return result

        with patch.object(fcntl, "ioctl", side_effect=foreign_project):
            yield

    def test_E23_nonces_are_fresh_and_stable_through_apply(self):
        self.enroll()
        enrolled = self.ledger.read_bytes()
        attempts = []
        demands = []
        planned = adapter.SupervisorAdapter.plan
        random_bytes = upgrade.secrets.token_bytes
        require_capacity = host.require_capacity

        def record_capacity(available, demand):
            demands.append(demand)
            return require_capacity(available, demand)

        def capture_plan(*args, **kwargs):
            result = planned(*args, **kwargs)
            if result.action == model.Action.PREPARE:
                preparation = result.step.after.ledger.records[-1]
                before = result.step.before
                directories = (*before.container.directories, *(slot.directory for slot in before.scratches))
                names = ("instance", *model.PROFILE_SCRATCH, "external_ledger")
                capacity = tuple((name, demand.blocks, demand.inodes, demand.block_size)
                                 for name, demand in zip(names, demands[-len(names):], strict=True))
                payload = dict(domain="upms.gate-b.attestation", version=1, check=model.Check.PREPARE.value,
                               origin="supervisor", instance=before.instance, enrollment=ENROLLMENT,
                               attempt=preparation.attempt, cut=before.ledger.tail, stopped=True,
                               system_identifier=self.system_identifier, capacity=capacity,
                               allocations=tuple((item.role, item.filesystem, item.protection,
                                                  item.protection_identity, item.inode, item.inode_generation,
                                                  item.object_id) for item in directories))
                proof, = result.preflight
                self.assertEqual(proof.digest, sha256(model._record_bytes(payload)).hexdigest())
                attempts.append(preparation)
            return result

        with (patch.object(upgrade, "secrets", SimpleNamespace(token_bytes=unittest.mock.Mock(
                  wraps=random_bytes))) as source,
              patch.object(host, "require_capacity", record_capacity),
              patch.object(adapter.SupervisorAdapter, "plan", capture_plan)):
            for _ in range(2):
                demands.clear()
                self.command()
                self.assertEqual(attempts[-1], self.read().ledger.records[-1])
                self.ledger.write_bytes(enrolled)
        self.assertEqual([call.args for call in source.token_bytes.call_args_list], [(32,)] * (2 * len(model.ROLES)))
        left, right = (tuple(bytes.fromhex(binding.nonce) for binding in item.data[1]) for item in attempts)
        self.assertEqual(len(set(left + right)), 2 * len(model.ROLES))
        self.assertTrue(all(len(value) == 32 for value in left + right))

    def test_prepare_physical_capacity_samples_only_held_roots_and_ledger_parent(self):
        self.enroll()
        self.capacity_trace.clear()
        self.command()
        paths = (*(self.paths.mounts / name for name in NAMES), self.ledger.parent)
        self.assertGreaterEqual(len(self.capacity_trace), 2 * len(paths))
        pairs = zip(self.capacity_trace[::2], self.capacity_trace[1::2], strict=True)
        for index, (checked, sampled) in enumerate(pairs):
            with self.subTest(sample=index):
                self.assertEqual(checked[0], "ioctl")
                self.assertEqual(sampled[0], "statvfs")
                self.assertEqual(checked[1:], sampled[1:])
                self.assertEqual(sampled[1], paths[index % len(paths)])

    def test_prepare_consumes_owner_published_geometry(self):
        self.mounted_geometry = None  # Leave the owner record as the reader's only geometry source.
        self.enroll()
        record = json.loads(self.owner.storage_record.read_bytes())
        for row in record["generations"]:
            path = self.paths.mounts / row["name"]
            blocks, inodes, fragment = json.loads(os.getxattr(path, "user.stub_geometry"))
            self.assertEqual(row["geometry"], [blocks, inodes, fragment])
            counters = self.capacity_counters[path]
            counters.f_blocks, counters.f_files, counters.f_frsize = blocks, inodes, fragment

        before = self.preparation_stores()
        verify = self.capacity_counters[self.paths.mounts / "verify"]
        with patch.object(verify, "f_files", verify.f_files + 1):
            self.command(status=3, reason="prepare_capacity_unproved")
        self.assertEqual(self.preparation_stores(), before)
        self.command()
        self.assertEqual(self.read().ledger.records[-1].kind, "prepared")

    def test_prepare_physical_capacity_refuses_before_writes(self):
        self.enroll()
        no_launch(self)
        before = self.preparation_stores(), self.owner.snapshot_files()
        root = self.paths.mounts / "instance"
        for path in (root, self.paths.mounts / "verify", self.ledger.parent):
            for flags in (0x200, OSError(errno.ENOTTY, "no project flags")):
                with self.subTest(path=path.name, flags=flags):
                    self.capacity_trace.clear()
                    with patch.dict(self.capacity_ioctl, {path: flags}):
                        self.command(status=3, reason="prepare_capacity_unproved")
                    self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), before)
                    self.assertNotIn(path, [seen for call, seen, _ in self.capacity_trace if call == "statvfs"])
        counters = self.capacity_counters[root]
        for field in ("f_blocks", "f_files", "f_frsize", "f_bavail", "f_favail"):
            value = 0 if field in ("f_bavail", "f_favail") else getattr(counters, field) + 1
            with self.subTest(field=field), patch.object(counters, field, value):
                self.command(status=3, reason="prepare_capacity_unproved")
                self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), before)
        with patch.dict(self.mounted_geometry, {"instance": None}):
            self.command(status=3, reason="prepare_capacity_unproved")
            self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), before)

    def _enter_ordinary(self):
        with self.ordinary():
            self.fail("ordinary admission unexpectedly proceeded")

    def test_W12_enrolled_entry_refusals_precede_effects(self):
        self.check_enrolled_entry_refusals()

    def test_G01_closed_switch_refuses_enrolled_entry_matrix(self):
        self.check_enrolled_entry_refusals(closed=True)

    def check_enrolled_entry_refusals(self, *, closed=False):
        from upms import archive_ops, backup_worker, deletion, keys, physical_restore
        from upms import purge, replica_backup, restore_command, worker

        self.enroll()
        no_launch(self)
        self.command()
        for _ in range(4):
            self.command("--reconcile-gate-b")
        self.command("--abandon-prepared", status=3, reason="current_proof_required")
        if closed:
            switch = self.owner.public / "gate-b-enable"

            def set_switch(raw):
                with locks.acquire(self.root, actor="O", mode="exclusive", fixture=True):
                    switch.write_bytes(raw)

            self.addCleanup(set_switch, switch.read_bytes())
            set_switch(b"disabled\n")
        outer = "gate_b_enablement_closed"

        def expected(reason):
            return outer if closed else reason

        before = self.read(), self.owner.manifest.read_bytes()
        calls = set()

        def first_effect(*args, **kwargs):
            calls.add("effect")
            self.fail("reached a refused entry's effect")

        cfg = self.cfg
        transfer_cfg = cfg
        private = Path(transfer_cfg.owner_dir) / "backup"
        private.mkdir(parents=True, exist_ok=True)
        self.assertFalse(private.resolve().is_relative_to(self.paths.mounts))
        transfer_operations = archive_ops.ArchiveOperations.__new__(archive_ops.ArchiveOperations)
        transfer_operations.instance = SimpleNamespace(cfg=transfer_cfg)
        committer = SimpleNamespace(data_dir=cfg.data_dir, tenant_id="fixture", kms=object(),
                                    conninfo="fixture", internal=first_effect)
        instance = SimpleNamespace(cfg=cfg, fenced=SimpleNamespace(is_set=lambda: False),
                                   replica=SimpleNamespace(startup_replay=False, gated=False),
                                   logged=SimpleNamespace(committer=committer), kms=committer.kms,
                                   store=object(), _log_key=b"fixture")
        service = SimpleNamespace(instance=instance, _admission=Lock(), _quiescing=False,
                                  _active_requests=0, recheck_configuration=first_effect)
        operations = archive_ops.ArchiveOperations.__new__(archive_ops.ArchiveOperations)
        operations.instance = instance
        operations.closing = SimpleNamespace(is_set=lambda: False)
        operations.busy = SimpleNamespace(acquire=first_effect)
        operations.deadline, operations.kept_results = None, {}
        operations.principal = "fixture"
        operations.hook = first_effect
        writer = operations.writer(controlled=False)
        operations.writer = first_effect
        writer.copies = first_effect
        purge_control = purge.Controller.__new__(purge.Controller)
        purge_control.committer = committer
        restore_args = SimpleNamespace(kit=None, replica_log=None, source=None, kms=None, mirror=None,
                                       credentials_from=None, test=True, action="test", archive=None,
                                       recovery_key=None, reason=None, physical_id=None, fault_class=None)

        def refused(run):
            with self.assertRaises(UpmsError) as error:
                run()
            return error.exception.fields["reason"]

        stage_sweep = restore_command.sweep_staging
        with (patch.object(daemon, "disable_dumps"), patch.object(daemon, "_run_instance", side_effect=first_effect),
              patch.object(worker, "disable_dumps"), patch.object(worker, "Guard", side_effect=first_effect),
              patch.object(restore_command, "sweep_staging", side_effect=first_effect),
              patch.object(backup_worker, "_start", side_effect=first_effect),
              patch.object(daemon.psycopg, "connect", side_effect=first_effect)):
            for running, reason in ((False, "protected_transaction_held_by_b0d"),
                                    (True, "directory_continuity_unproved")):
                with (patch.object(daemon, "_enrolled_postmaster", return_value=running),
                      patch.object(entry, "refusal", wraps=entry.refusal) as refuse,
                      redirect_stderr(StringIO()) as stderr):
                    self.assertEqual(daemon.main(["--config", str(self.config_file)]), 3)
                    self.assertIn("startup_refused", stderr.getvalue())
                    self.assertIn((expected(reason),), [call.args for call in refuse.call_args_list])
            for flags in ([], ["--once"]):
                self.assertEqual(worker.main(["--config", str(self.config_file), *flags]), 3)
            with ExitStack() as held:
                endpoint = daemon.endpoint_acquisitions(cfg, held)
                held.enter_context(entry.endpoint_scope(cfg, endpoint))
                for lane in ("ordinary", "sweep"):
                    self.assertFalse(worker._serve_lane(cfg, lane))
                for id_, run in (
                    ("E03", lambda: stage_sweep(cfg)),
                    ("E04/E12", lambda: restore_command.sweep_test_jobs(cfg)),
                    ("E05", lambda: daemon.Daemon.restore_opened(service, {"state": "open"})),
                    ("E16", lambda: restore_command.cleanup_retired(cfg)),
                    ("E17", operations.run),
                    ("E17 retry", lambda: operations.reconcile("owner", "restore", [], True)),
                    ("E18 tick", operations.tick),
                    ("E18/E31", operations.inventory),
                    ("E20", lambda: daemon.Daemon.start_workers(service)),
                    ("E21a", lambda: deletion.finish(SimpleNamespace(committer=committer), "fixture")),
                    ("E21b", purge_control.tick),
                    ("E22a", lambda: keys.rotate_scope_key(committer, "fixture")),
                    ("E22b", lambda: keys.destroy_scope_key(committer, "fixture")),
                    ("E22c", lambda: keys.reclaim_scope_wrappers(committer)),
                    ("E22d", operations.rotate_due),
                    ("E32", operations.publish_disable_markers),
                    ("E33", lambda: writer.recover({"target_id": "fixture"}, None)),
                ):
                    with self.subTest(entry=id_):
                        refusal = refused(run)
                        self.assertIn(refusal, tuple(map(expected, (
                            "directory_continuity_unproved", "protected_transaction_held_by_b0d"))))
                for op in ("restore_acknowledge", "restore_attest_continuity", "restore_resolve", "restore_review",
                           "restore_repair_payloads", "restore_prepare_live", "backup_status", "backup_inventory",
                           "backup_kit", "backup_config_set", "backup_run", "backup_reconcile", "cancel_deletion",
                           "delete_confirm", "deletion_status", "deletion_attest", "scope_key_rotate"):
                    with self.subTest(rpc=op):
                        result = daemon.Daemon.dispatch(service, SimpleNamespace(handle=first_effect,
                                                                                 _agent_accounts=lambda op: False),
                                                        {"id": 1, "op": op, "args": {}})
                        launch = ("restore_repair_payloads", "restore_prepare_live", "backup_run", "backup_reconcile")
                        reason = ("protected_transaction_held_by_b0d" if op in launch else
                                  "directory_continuity_unproved")
                        self.assertEqual(result.get("reason"), expected(reason))
                        self.assertEqual(service._active_requests, 0)
            for test in (False, True):
                def restore():
                    with restore_command._restore_work(cfg, test):
                        first_effect()
                self.assertEqual(refused(restore), expected("protected_transaction_held_by_b0d"))

            # E15 enters under the ordinary transaction before intake
            # dispatch. Exercise this separately from the launch refusals.
            def ordinary_restore():
                with restore_command._restore_work(cfg, False, transaction=adapter.Transaction.IN_PROCESS):
                    first_effect()

            self.assertEqual(refused(ordinary_restore), expected("directory_continuity_unproved"))

            def overlapping_distinct():
                alternate = replace(cfg, data_dir=str(self.root / "alternate"))
                with restore_command._restore_work(alternate, False, distinct=True, extra=(self.live,)):
                    first_effect()

            self.assertEqual(refused(overlapping_distinct), expected("distinct_target_unproved"))
            calls_with_protected_launch = (
                ("E19", lambda: replica_backup.Repository.tick(SimpleNamespace(_tick=first_effect), instance)),
                ("E19 transfer", lambda: transfer_operations._transfer(-1).__enter__()),
                ("E19 restore reader", lambda: restore_command._transfer(transfer_cfg, self.root, True).__enter__()),
                ("E24", lambda: upgrade_capture.capture_prepared(SimpleNamespace(cfg=cfg), {})),
                ("E24 verify", lambda: upgrade_capture.verify_prepared(
                    cfg, {}, None, kit=None, scratch=None, stage=None, anchor=None, selected=None,
                    archive_name="", stage_keys="", stage_store=None, maximum_bytes=0)),
                ("E34", lambda: cli._restore_job(str(self.config_file), restore_args)),
            )
            for id_, run in calls_with_protected_launch:
                with self.subTest(entry=id_):
                    self.assertEqual(refused(run), expected("protected_transaction_held_by_b0d"))
            self.assertEqual(refused(lambda: physical_restore.run(cfg, None, None, None)),
                             expected("protected_transaction_held_by_b0d"))
            self.assertFalse((private / (".restore-reader-" + cfg.tenant)).exists())
            self.assertFalse((self.root / "transfer.lock").exists())
            with (patch.object(backup_worker, "_run", side_effect=first_effect),
                  redirect_stderr(StringIO()) as stderr):
                self.assertEqual(backup_worker.main(["--socket-fd", "9", "--lock-fd", "10",
                    "--tenant", transfer_cfg.tenant, "--config", str(private / "rclone.conf"),
                    "--data-dir", transfer_cfg.data_dir, "--subject", backup_worker._subject(transfer_cfg.data_dir),
                    "--rclone", "fixture"]), 3)
                self.assertIn(expected("protected_transaction_held_by_b0d"), stderr.getvalue())
            if closed:
                for options in ((), ("--enroll",), ("--reconcile-gate-b",), ("--abandon-prepared",)):
                    self.command(*options, status=3, reason=outer)
        self.assertFalse(calls)
        self.assertEqual((self.read(), self.owner.manifest.read_bytes()), before)

    def test_W12_early_entries_hold_at_each_prepared_projection_cut(self):
        from upms import restore_command

        self.enroll()
        no_launch(self)
        self.command()

        def first_effect(*args, **kwargs):
            self.fail("crossed the prepared admission fence")

        def restore(scratch, transaction):
            with restore_command._restore_work(self.cfg, scratch, transaction=transaction):
                first_effect()

        def refused_calls(label):
            saved = self.preparation_stores(), self.owner.snapshot_files()
            with self.subTest(cut=label):
                self.require_ordinary_hold()
                for name, call in (
                    ("E03", lambda: restore_command.sweep_staging(self.cfg)),
                    ("E04/E12", lambda: restore_command.sweep_test_jobs(self.cfg)),
                    ("E08/E09", lambda: restore(False, adapter.Transaction.LAUNCH)),
                    ("E11", lambda: restore(True, adapter.Transaction.LAUNCH)),
                    ("E15", lambda: restore(False, adapter.Transaction.IN_PROCESS)),
                    ("E16", lambda: restore_command.cleanup_retired(self.cfg)),
                ):
                    with self.subTest(entry=name), self.assertRaises(UpmsError):
                        call()
                self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), saved)

        with (patch.object(restore_command, "_test_work", side_effect=first_effect),
              patch.object(restore_command.tempfile, "TemporaryDirectory", side_effect=first_effect)):
            for label in ("raw PREPARED", "L+J", "L+J+A", "stage fenced"):
                refused_calls(label)
                self.command("--reconcile-gate-b")
            settled = self.preparation_stores()
            journal = self.custody / "journal"
            try:
                journal.unlink()
                refused_calls("missing settled journal")
                journal.write_bytes(model._record_bytes("f" * 64))
                refused_calls("stale settled journal")
            finally:
                self.restore_preparation_stores(settled)
            changed = self.stage.stat().st_ino
            self.inode_generations[changed] = 124
            try:
                refused_calls("changed stage inode generation")
            finally:
                self.inode_generations.pop(changed)

    def test_E23_W04_W12_RB01_prepared_cli_and_projection_observations(self):
        self.enroll()
        identifier = self.identifier
        no_launch(self)
        initial = self.ledger.read_bytes()
        self.command()
        prepared = self.read().ledger.records[-1]
        self.assertEqual(prepared.kind, "prepared")
        self.assertEqual(prepared.data[1][0].system_identifier, identifier)
        self.require_ordinary_hold()
        journal, authority, marker = (self.custody / "journal", self.custody / "authority",
                                      self.stage / "marker")
        kill_at(self, lambda hit: upgrade.reconcile_gate_b(self.cfg, hook=hit), "journal-after-rename")
        self.assertEqual(journal.read_bytes(), model._record_bytes(prepared.digest))
        self.assertFalse(authority.exists())
        self.assertFalse(marker.exists())
        self.require_ordinary_hold()
        for seen in ({journal, authority}, {journal, authority, marker}):
            self.assertEqual(self.command("--reconcile-gate-b"), {"state": "projected"})
            self.assertEqual({file for file in (journal, authority, marker) if file.exists()}, seen)
            self.require_ordinary_hold()
        self.assertEqual(self.command("--reconcile-gate-b"), {"state": "projected"})
        self.require_ordinary_hold()
        current = self.ledger.read_bytes()
        self.assertEqual(self.read().ledger.records[-1].kind, "prepared_settled")
        with self.supervised() as (supervisor, target, observe):
            self.assertEqual(observe(target, supervisor.lock).migration_writes, ())
            self.assertEqual(supervisor.adapter.reconcile_one(target, supervisor.lock, observe).plan.step.operation,
                             model.Operation.BEGIN_NONCE_REGISTRATION)
        self.ledger.write_bytes(initial)
        try:
            self.require_ordinary_hold()
            with self.supervised() as (supervisor, target, observe):
                self.assertIsNone(observe(target, supervisor.lock).migration_writes)
                decision = supervisor.adapter.reconcile_one(target, supervisor.lock, observe)
                self.assertEqual(decision.reason, "custody_residue_without_attempt")
        finally:
            self.ledger.write_bytes(current)
        stem = prospective_copies(ENROLLMENT, 1, generations=dict(prepared.data[0]))
        copy = next(item for item in stem if item.role == "custody")
        path = self.custody / copy.name
        path.write_bytes(b"fixture-only copy marker")
        try:
            with self.supervised() as (supervisor, target, observe):
                measured = observe(target, supervisor.lock)
                self.assertTrue(measured.capture_residue)
                self.assertIsNone(measured.migration_writes)
            self.require_ordinary_hold()
            self.assertEqual(path.read_bytes(), b"fixture-only copy marker")
        finally:
            path.unlink()
        self.hold("protected_transaction_held_by_b0d",
                  lambda: upgrade_capture.capture_prepared(SimpleNamespace(cfg=self.cfg), {}))

    def test_W14_W16_W17_W18_nonce_effects_and_inventory_under_one_reacquired_pin(self):
        self.enroll()
        no_launch(self)
        roots = (self.live, self.stage, self.custody, *(self.paths.mounts / name for name in NAMES[1:]))
        for generation, root in enumerate(roots, 201):
            self.inode_generations[root.stat().st_ino] = generation
        self.command()
        prepared = self.read().ledger.records[-1]
        self.assertEqual([binding.inode_generation for binding in prepared.data[1]], list(range(201, 207)))
        for _ in range(4):
            self.command("--reconcile-gate-b")
        with ExitStack() as acquisitions:
            supervisor, base, _ = acquisitions.enter_context(self.supervised())
            register = self.nonce_publisher(supervisor)
            session = supervisor.session.revalidate(supervisor.lock)
            self.assertNotEqual(session, prepared.data[1][0].descriptor_session)

            def fresh():
                measured = register.observed_inputs(base, supervisor.lock)
                self.assertEqual(measured.migration_writes, ())
                self.assertIs(measured.descriptor_session, supervisor.session)
                return replace(base, live=measured.directories[0])

            target = fresh()

            def decide():
                return supervisor.adapter.reconcile_one(target, supervisor.lock, register.observed_inputs)

            def exclusive_is_blocked():
                with self.assertRaises(BlockingIOError):
                    with locks.acquire(self.root, actor="O", mode="exclusive", blocking=False):
                        self.fail("owner ran while the supervisor held lifecycle exclusion")

            def effect(operation, plan=None):
                nonlocal target
                plan = plan or decide().plan
                self.assertIs(plan.step.operation, operation)
                cuts = []

                def point(name):
                    exclusive_is_blocked()
                    cuts.append(name)

                if operation in _PHYSICAL:
                    sync = os.fsync
                    synced = []

                    def trace_sync(fd):
                        identity = os.fstat(fd)
                        sync(fd)
                        synced.append(identity)

                    with patch.object(os, "fsync", side_effect=trace_sync):
                        readback = register.execute(plan, point=point)
                    target = replace(base, live=readback.directories[0])
                    role_path = self.root / supervisor.session.pins[plan.step.role][0]
                    synced_path = {
                        model.Operation.SYNC_NONCE_TEMPORARY: role_path / NONCE_NAMES[1],
                        model.Operation.SYNC_VISIBLE_NONCE: role_path / NONCE_NAMES[0],
                        model.Operation.SYNC_NONCE_DIRECTORY: role_path,
                    }.get(operation)
                    if synced_path is not None:
                        self.assertTrue(os.path.samestat(synced[-1], synced_path.stat()), cuts)
                else:
                    readback = supervisor.adapter.execute(plan, register.observed_inputs, supervisor.lock, point=point)
                    target = replace(base, live=readback.container.directories[0])
                self.assertTrue(cuts, operation)
                admission = supervisor.adapter.ordinary(target, supervisor.lock, register.observed_inputs)
                self.assertFalse(admission.admitted)
                return cuts

            # The complete live temporary is synced before rename. A
            # visible final nonce cannot stand in for the two final syncs.
            op = model.Operation
            first_intent = decide().plan
            before = self.preparation_stores()
            with patch.object(host, "require_capacity", side_effect=host.HostUnknown("fixture availability lost")):
                self.assertEqual(decide().reason, "prepare_capacity_unproved")
                with self.assertRaisesRegex(model.Refused, "^prepare_capacity_unproved$"):
                    supervisor.adapter.execute(first_intent, register.observed_inputs, supervisor.lock)
            self.assertEqual(self.preparation_stores(), before)
            live_inode = self.live.stat().st_ino
            self.inode_generations[live_inode] += 1
            try:
                target = replace(base, live=register.observed_inputs(base, supervisor.lock).directories[0])
                self.assertEqual(decide().reason, "directory_continuity_unproved")
            finally:
                self.inode_generations[live_inode] -= 1
                target = fresh()
            self.assertEqual(self.preparation_stores(), before)
            effect(op.BEGIN_NONCE_REGISTRATION)
            self.assertEqual(decide().plan.step.operation, op.WRITE_NONCE_TEMPORARY)
            final, temporary = (self.live / name for name in NONCE_NAMES)
            temporary.write_bytes(bytes.fromhex(prepared.data[1][0].nonce)[:9])
            temporary.chmod(0o600)
            target = fresh()
            partial = decide()
            self.assertEqual(partial.reason, "protected_transaction_held_by_b0d")
            self.assertEqual(temporary.stat().st_size, 9)
            temporary.unlink()
            target = fresh()
            for names, reason in (((temporary,), "unexpected_nonce_temporary"),
                                  ((final,), "unexpected_nonce_file"),
                                  ((final, temporary), "unexpected_nonce_file")):
                with self.subTest(unexpected=[path.name for path in names]):
                    for path in names:
                        path.write_bytes(b"X" * 32)
                        path.chmod(0o600)
                    try:
                        target = fresh()
                        refused = decide()
                        self.assertEqual(refused.reason, reason)
                        self.assertIsNone(refused.plan)
                    finally:
                        for path in names:
                            path.unlink()
                        target = fresh()

            operations = (op.WRITE_NONCE_TEMPORARY, op.SYNC_NONCE_TEMPORARY, op.RENAME_NONCE,
                          op.SYNC_VISIBLE_NONCE, op.SYNC_NONCE_DIRECTORY, op.MARK_REGISTERED)
            for operation in operations:
                effect(operation)

            registration = RegisteredAllocation(register, fresh(), prepared.data[1][0])
            live_fd = os.open(self.cfg.data_dir, os.O_DIRECTORY)
            try:
                current = registration.require_current(live_fd, "live", endpoint=self.cfg.socket,
                                                       system_identifier=self.system_identifier)
                self.assertEqual(current.live.inode, os.fstat(live_fd).st_ino)
                with self.assertRaisesRegex(model.Refused, "^directory_continuity_unproved$"):
                    registration.require_current(supervisor.session.pins["stage"][1], "live",
                                                 endpoint=self.cfg.socket,
                                                 system_identifier=self.system_identifier)
            finally:
                os.close(live_fd)
            raw = final.read_bytes()
            wrong_slot = roots[3] / NONCE_NAMES[0]
            wrong_slot.write_bytes(raw)
            wrong_slot.chmod(0o600)
            try:
                measured = register.observed_inputs(base, supervisor.lock)
                self.assertEqual(measured.scratches[0].directory.final, raw.hex())
                self.assertNotEqual(measured.scratches[0].directory.filesystem, prepared.data[1][0].filesystem)
                self.assertIsNone(decide().plan)
                self.assertEqual(wrong_slot.read_bytes(), raw)
            finally:
                wrong_slot.unlink()
            for label, replacement in (("deleted", None), ("changed", b"X" * 32), ("extra", raw)):
                with self.subTest(nonce=label):
                    if label == "extra":
                        temporary.write_bytes(replacement)
                        temporary.chmod(0o600)
                    elif replacement is None:
                        final.unlink()
                    else:
                        final.write_bytes(replacement)
                    try:
                        target = fresh()
                        result = decide()
                        self.assertEqual(result.reason, "registered_nonce_missing_or_unverified")
                        self.assertIsNone(result.plan)
                    finally:
                        temporary.unlink(missing_ok=True)
                        final.write_bytes(raw)
                        final.chmod(0o600)
                        target = fresh()

            for role in model.PERSISTENT_ROLES[1:]:
                next_plan = decide().plan
                self.assertEqual(next_plan.step.role, role)
                effect(op.BEGIN_NONCE_REGISTRATION, next_plan)
                for operation in operations:
                    effect(operation)
            self.assertEqual(decide().plan.step.role, model.PROFILE_SCRATCH[0])
            acquisitions.close()
            supervisor, base, _ = acquisitions.enter_context(self.supervised())
            register = self.nonce_publisher(supervisor)
            target = fresh()
            self.assertEqual(decide().plan.step.role, model.PROFILE_SCRATCH[0])
            for role in model.PROFILE_SCRATCH:
                next_plan = decide().plan
                self.assertEqual(next_plan.step.role, role)
                effect(op.BEGIN_NONCE_REGISTRATION, next_plan)
                if role == model.PROFILE_SCRATCH[0]:
                    scratch_exposed = self.preparation_stores()
                for operation in operations:
                    effect(operation)
                root = self.paths.mounts / role.removeprefix("scratch:")
                self.assertEqual((root / ".upms-nonce").stat().st_size, 32)
                before = self.preparation_stores()

                def refuse_unplaced():
                    with entry.route(self.cfg, extra=(root / "unplaced-writer",)):
                        self.fail("unplaced scratch writer reached its effect")

                self.hold("scratch_target_unadmitted", refuse_unplaced)
                self.assertFalse((root / "unplaced-writer").exists())
                self.assertEqual(self.preparation_stores(), before)
                supervisor.lock.check()
            self.assertEqual(decide().outcome, model.Outcome.PROCEED)
            self.assertEqual(sum(row.kind == "registered" for row in self.read().ledger.records), len(model.ROLES))
        # The public command reacquires its own exclusion and reads the
        # actual registration stores before appending INVENTORY.
        self.command()
        inventory = self.read().ledger.records[-1]
        self.assertEqual((inventory.kind, inventory.data), ("inventory", (prepared.digest, prepared.data[0])))
        self.command(status=3, reason="protected_transaction_held_by_b0d")
        self.require_ordinary_hold()
        self.assertEqual(self.read().ledger.records[-1], inventory)
        baseline = self.preparation_stores(), self.owner.snapshot_files()
        handoff = upgrade_capture.installed_reader

        def with_fixture_selection(supervisor, state):
            with (patch.object(entry, "_successor_selection", return_value={"F-launch", "F-capture"}),
                  patch.object(entry, "_uses_successor_locks", return_value=True)):
                handoff(supervisor, state)

        with patch.object(upgrade_capture, "installed_reader", side_effect=with_fixture_selection):
            self.command(status=3, reason="reader_full_demand_unproved")
            log = self.live / "log/local.log"
            original = log.read_bytes()
            with self.foreign_live_project(log):
                self.command(status=3, reason="live_instance_inventory_unproved")
            self.assertEqual(log.read_bytes(), original)
            self.assertEqual((self.preparation_stores(), self.owner.snapshot_files()), baseline)
        self.check_recreated_live(prepared.data[1][0])
        completed = self.preparation_stores()
        try:
            self.restore_preparation_stores(scratch_exposed)
            with self.supervised() as (supervisor, target, observe):
                interrupted = supervisor.adapter.reconcile_one(target, supervisor.lock, observe)
                self.assertEqual(interrupted.reason, "interrupted_scratch_registration_descriptor_lost")
                self.assertIsNone(interrupted.plan)
            self.assertEqual(self.preparation_stores(), scratch_exposed)
        finally:
            self.restore_preparation_stores(completed)

    def test_W14c_W16_W17e_reacquisition_discards_visible_nonce_receipt(self):
        self.enroll()
        no_launch(self)
        op = model.Operation
        self.command()
        binding = self.read().ledger.records[-1].data[1][0]
        for _ in range(4):
            self.command("--reconcile-gate-b")

        with self.supervised() as (supervisor, target, _):
            first = self.nonce_publisher(supervisor)
            for operation in (op.BEGIN_NONCE_REGISTRATION, op.WRITE_NONCE_TEMPORARY,
                              op.SYNC_NONCE_TEMPORARY, op.RENAME_NONCE,
                              op.SYNC_VISIBLE_NONCE, op.SYNC_NONCE_DIRECTORY, op.MARK_REGISTERED):
                current = first.observed_inputs(target, supervisor.lock)
                live = replace(target, live=current.directories[0])
                plan = supervisor.adapter.reconcile_one(live, supervisor.lock, first.observed_inputs).plan
                self.assertIs(plan.step.operation, operation)
                if operation in _PHYSICAL:
                    first.execute(plan)
                elif operation != op.MARK_REGISTERED:
                    supervisor.adapter.execute(plan, first.observed_inputs, supervisor.lock)
            stale = plan
            moved = self.live.with_name("w18-renamed-live")
            original = self.live.stat()
            self.live.rename(moved)
            try:
                self.assertTrue(os.path.samestat(original, moved.stat()))
                self.live.mkdir(mode=0o700)
                try:
                    with self.assertRaisesRegex(locks.LockUnavailable, "^directory path no longer resolves to its pin$"):
                        supervisor.session.revalidate(supervisor.lock)
                finally:
                    self.live.rmdir()
            finally:
                moved.rename(self.live)
        self.assertEqual(self.read().ledger.records[-1].kind, "nonce_registration_intent")
        self.check_recreated_live(binding)
        with self.supervised() as (supervisor, target, _):
            fresh = self.nonce_publisher(supervisor)
            self.assertNotEqual(supervisor.lock.identity, stale.step.lifecycle_session)
            with self.assertRaisesRegex(model.Refused, "^supervisor_lifecycle_session_changed$"):
                supervisor.adapter.execute(stale, fresh.observed_inputs, supervisor.lock)
            for operation in (op.RESUME_NONCE_REGISTRATION, op.SYNC_VISIBLE_NONCE, op.SYNC_NONCE_DIRECTORY,
                              op.MARK_REGISTERED):
                plan = supervisor.adapter.reconcile_one(target, supervisor.lock, fresh.observed_inputs).plan
                self.assertIs(plan.step.operation, operation)
                if operation is op.RESUME_NONCE_REGISTRATION:
                    before = self.preparation_stores()
                    with patch.object(host, "require_capacity", side_effect=host.HostUnknown("fixture shortage")):
                        with self.assertRaisesRegex(model.Refused, "^prepare_capacity_unproved$"):
                            supervisor.adapter.execute(plan, fresh.observed_inputs, supervisor.lock)
                    self.assertEqual(self.preparation_stores(), before)
                if operation in _PHYSICAL:
                    fresh.execute(plan)
                else:
                    supervisor.adapter.execute(plan, fresh.observed_inputs, supervisor.lock)
        self.assertEqual(self.read().ledger.records[-1].kind, "registered")
        self.require_ordinary_hold()


class BootReadinessHost(_WithPinnedOwner):
    def test_W04j_enrolled_boot_readiness_marker_cuts(self):
        fixture = EnrolledHost()
        self.addCleanup(fixture.doCleanups)
        fixture.build_host()
        fixture.simulate_kernel()
        fixture.enroll()
        owner = fixture.owner
        ledger = fixture.ledger.read_bytes()
        owner.reboot()
        owner.invoke("open", installed=True, status=owner_fixture.KILLED, cut="plan-publish_readiness")
        fixture.project_mountinfo()
        self.assertEqual(owner.read().boot_state[-1], "booting")
        self.assertFalse(owner.ready.exists())
        prefix = owner.snapshot_files()
        for cut, fault, visible in (
            *((f"ready-{cut}", None, cut in owner_fixture.RENAMED) for cut in owner_fixture.PUBLISH_CUTS),
            (None, "ready-before-file-sync", False),
            (None, "ready-after-rename", False),
            ("ready-publication-failed-before-unlink", "ready-after-rename", True),
            ("ready-publication-failed-after-unlink", "ready-after-rename", False),
            ("ready-publication-failed-after-parent-sync", "ready-after-rename", False),
        ):
            with self.subTest(cut=cut, sync_fault=fault):
                owner.ready.unlink(missing_ok=True)
                owner.restore_files(prefix)
                owner.invoke("open", installed=True, status=owner_fixture.KILLED if cut else 1,
                             reason="fixture sync fault" if not cut else "", cut=cut, sync_fault=fault)
                self.assertEqual(owner.ready.exists(), visible)
                self.assertEqual(owner.read().boot_state[-1], "ready")
                self.assertEqual(fixture.ledger.read_bytes(), ledger)
                if visible:
                    self.assertIn("boot-settled-manifest-after-parent-sync", owner.trace_rows())
                    with fixture.ordinary() as enrolled:
                        self.assertTrue(enrolled)
                else:
                    fixture.require_ordinary_hold()
        owner.ready.unlink(missing_ok=True)
        owner.restore_files(prefix)
        tool, _, _ = owner.fixture_tool()
        point = tool.point
        faults = ("ready-after-rename", "ready-publication-failed-after-unlink")
        hits = []

        def fault(label):
            if label in faults:
                hits.append(label)
                put(fixture.root / "sync-fault", label + "\n")
            point(label)

        tool.point = fault
        with (patch.dict(sys.modules),
              self.assertRaisesRegex(OSError, "fixture sync fault at ready-publication-failed-after-unlink")):
            tool.locked("open", [])
        self.assertEqual(tuple(hits), faults)
        self.assertFalse(owner.ready.exists())
        self.assertEqual(fixture.ledger.read_bytes(), ledger)
        fixture.require_ordinary_hold()
        owner.restore_files(prefix)
        owner.invoke("open", installed=True)
        with fixture.ordinary() as enrolled:
            self.assertTrue(enrolled)


class DispositionHost(unittest.TestCase):
    def test_SC1_boot3_projects_exact_disposition_then_owner_publishes_readiness(self):
        fixture = EnrolledHost()
        self.addCleanup(fixture.doCleanups)
        fixture.build_host()
        fixture.simulate_kernel()
        owner = fixture.owner
        fixture.enroll()
        fixture.command()
        for _ in range(4):
            fixture.command("--reconcile-gate-b")
        owner.reboot()
        owner.invoke("open", installed=True)
        fixture.project_mountinfo()

        # Frozen B-0b has no genuine every-copy/key proof producer. Verify
        # its refusal and supply only the exact model-authorized owner cut.
        before = owner.snapshot_files()
        owner.invoke("disposition", "verify", "1", status=1, reason="positive key and every-copy observation unavailable")
        self.assertEqual({path: path.read_bytes() for path in before if path != owner.trace},
                         {path: data for path, data in before.items() if path != owner.trace})
        role = model.PROFILE_SCRATCH[0]
        with fixture.supervised() as (supervisor, target, observe):
            admission = supervisor.adapter.ordinary(target, supervisor.lock, observe)
            self.assertEqual(admission.reason, "bound_scratch_requires_explicit_disposition")
            observed = admission.observation
            generation = model._slot(observed, role)
            prepared = model._history(observed.ledger).head
            self.assertGreater(generation.current, dict(prepared.data[0])[role])
            self.assertNotEqual(generation.directory.filesystem, prepared.data[1][3].filesystem)
        proof = model.Attestation(model.Check.DISPOSE, model.Actor.OWNER_TOOL, "b" * 64, role, 1)
        evidence = model.Evidence(observed, (proof,), owner_line=observed.enrollment,
                                  lifecycle_lock=model.LockMode.EXCLUSIVE, lifecycle_session="fixture-owner-cut")
        owner_view = replace(observed, container=model.Container(directories=observed.container.directories))
        with self.assertRaisesRegex(model.Refused, "^exact_disposition_scope_required$"):
            model.begin(owner_view, model.Action.DISPOSE, replace(evidence, state=owner_view),
                        actor=model.Actor.OWNER_TOOL, role=role)
        step = model.begin(observed, model.Action.DISPOSE, evidence, actor=model.Actor.OWNER_TOOL, role=role)
        attempt, _, number, tainted, request, removal, incident, digest = step.after.owner_dispositions[-1]
        generation = model._generation(model._slot(observed, role), number)
        fields = [ENROLLMENT, attempt, "verify", number, generation.filesystem, "yes" if tainted else "no",
                  request or "-", removal, incident or "-", digest]
        private = json.loads(owner.state.read_bytes())
        private.setdefault("dispositions", []).append(fields)
        owner.state.write_bytes(model._record_bytes(private) + b"\n")
        with owner.manifest.open("a") as document:
            document.write("\t".join(("disposition", *map(str, fields))) + "\n")

        owner.reboot()
        owner.boot.write_text(owner_fixture.fs_uuid(81) + "\n")
        fixture.project_mountinfo()
        self.assertFalse(fixture.mount_rows)
        self.assertFalse(owner.ready.exists())
        before_open = owner.snapshot_files()
        owner.invoke("open", installed=True, status=1, reason="owner_disposition_fence_missing_or_stale")
        after_open = owner.snapshot_files()
        self.assertEqual(after_open.keys(), before_open.keys())
        self.assertEqual(after_open[owner.serials], before_open[owner.serials])
        self.assertNotIn(owner.ready, after_open)
        self.assertNotIn(owner.journal, after_open)
        boot = owner.boot.read_text().strip()
        previous_state = json.loads(before_open[owner.state])
        previous_state.update(boot=boot, phase="booting")
        for current in previous_state["volumes"]["instance"]:
            if current["step"] == "current":
                current["boot"] = boot
        opened_state = json.loads(after_open[owner.state])
        publication = opened_state.pop("publication_id")
        self.assertRegex(publication, r"^[0-9a-f]{32}$")
        self.assertNotEqual(publication, previous_state.pop("publication_id"))
        self.assertEqual(opened_state.pop("publication_operation"), ["instance-current", "forward"])
        del previous_state["publication_operation"]
        self.assertEqual(opened_state, previous_state)
        # W04i publishes boot intent and the exact reopened instance row.
        # Everything else, including disposition and all scratch rows, is byte-equal.
        self.assertEqual(
            [row for row in before_open[owner.manifest].splitlines() if not row.startswith(b"boot_state\t")],
            [row for row in after_open[owner.manifest].splitlines() if not row.startswith(b"boot_state\t")],
        )
        self.assertEqual(owner.read().boot_state, (boot, "booting"))
        self.assertIn("instance-current-manifest-after-parent-sync", owner.trace_rows())
        fixture.project_mountinfo()
        self.assertEqual(set(fixture.mount_rows), {"instance"})
        self.assertFalse(owner.ready.exists())
        before = fixture.read()
        owner_prefix = owner.snapshot_files()

        def automatic(reason):
            with (patch.object(daemon, "disable_dumps"),
                  patch.object(daemon, "_enrolled_postmaster") as probe,
                  patch.object(daemon, "_run_instance") as run,
                  patch.object(entry, "refusal", wraps=entry.refusal) as refused,
                  redirect_stderr(StringIO()) as stderr):
                self.assertEqual(daemon.main(["--config", str(fixture.config_file)]), 3, stderr.getvalue())
                self.assertIn((reason,), [call.args for call in refused.call_args_list], stderr.getvalue())
                probe.assert_not_called()
                run.assert_not_called()

        self.assertEqual(fixture.command("--reconcile-gate-b"), {"state": "projected"})
        after = fixture.read()
        self.assertEqual(after.ledger.records[:-1], before.ledger.records)
        row = after.ledger.records[-1]
        self.assertEqual((row.kind, row.attempt, *row.data), ("owner_disposition", *step.after.owner_dispositions[-1]))
        self.assertEqual(after.policy, before.policy)
        fixture.ledger.write_bytes(before.encode())
        with fixture.backup_endpoint() as backup:
            backup.rmdir()
            backup.symlink_to(fixture.stage, target_is_directory=True)
            check_configured_socket_parents(self, fixture,
                lambda: fixture.command("--reconcile-gate-b", status=3, reason="target_allocation_unproved"))
            check_configured_socket_parents(self, fixture, lambda: automatic("target_allocation_unproved"))
            self.assertEqual(fixture.read(), before)
            self.assertEqual(owner.snapshot_files(), owner_prefix)
            automatic("gate_b_reconciliation_advanced")
            self.assertEqual(fixture.read(), after)
            fixture.ledger.write_bytes(before.encode())
            self.assertEqual(fixture.command("--reconcile-gate-b"), {"state": "projected"})
        self.assertEqual(fixture.read(), after)
        self.assertEqual(owner.snapshot_files(), owner_prefix)
        self.assertFalse(owner.ready.exists())
        fixture.command("--reconcile-gate-b", status=3, reason="boot_owner_proof_required")
        self.assertEqual(fixture.read(), after)
        owner.invoke("open", installed=True)
        fixture.project_mountinfo()
        self.assertEqual(set(fixture.mount_rows), set(NAMES))
        self.assertEqual(owner.ready.read_text().splitlines()[0], owner.boot.read_text().strip())
        self.assertEqual(fixture.read(), after)
        with host.lifecycle_acquisition(fixture.paths, fixture=True) as acquisition:
            self.assertEqual(locks.observe_readiness(acquisition).status, "current")


class SuppliedCuts(unittest.TestCase):
    def test_E23_second_attempt_refuses_a_registered_nonce_after_release(self):
        # RELEASE has no installed producer at M. Use the model's lawful released prefix.
        state = cases.select(cases.enroll(cases.owner_selected()))
        for role in model.PROFILE_SCRATCH:
            state = cases.complete_role(state, role)
        released = cases.release(state)
        current = cases.evidence(released)
        role = model.PROFILE_SCRATCH[0]
        previous = next(binding for binding in model._history(released.ledger).registrations
                        if binding.role == role)
        replay = replace(current, nonces=tuple((name, previous.nonce if name == role else nonce)
                                              for name, nonce in current.nonces))
        with self.assertRaisesRegex(model.Refused, "^fresh_registration_nonce_required$"):
            model.begin(released, model.Action.PREPARE, replay, actor=model.Actor.SUPERVISOR)
        self.assertEqual(model.begin(released, model.Action.PREPARE, current,
                                     actor=model.Actor.SUPERVISOR).after.ledger.records[-1].attempt, 2)
    """Model oracles for M controls whose genuine prefixes belong to later stages."""

    def test_B67_W05_W06_partial_survival_rescission_loss_and_replay(self):
        initial = cases.enroll(cases.owner_selected())
        raw = cases.act(initial, model.Action.PREPARE)
        journal = cases.assert_edge(raw, cases.classify(raw).step)
        authority = cases.assert_edge(journal, cases.classify(journal).step)
        settled = cases.settle(authority)
        for state, reason in (
            (raw, "project_prepared_journal"),
            (journal, "L+J_before_A_exact_reconciliation"),
            (replace(authority, container=replace(authority.container, journal=None)), "J_missing_after_A"),
            (replace(settled, container=replace(settled.container, authority=None)),
             "settled_prepared_projection_missing_or_stale"),
            (replace(settled, ledger=initial.ledger), "custody_residue_without_attempt"),
            (replace(settled, enrollment=None), "owner_enrollment_line_missing"),
        ):
            with self.subTest(reason=reason):
                self.assertEqual(cases.classify(state).reason, reason)
                self.assertFalse(cases.serves(state))
                with self.assertRaises(model.Refused):
                    cases.plan(state, model.Action.READER)
        for prefix in (raw, journal):
            rescinded = cases.act(prefix, model.Action.RESCIND)
            crashed = model.process_crash(rescinded)
            self.assertFalse(cases.serves(crashed))
            self.assertIsNone(cases.phase(cases.settle(crashed)))
        with self.assertRaises(model.Refused):
            cases.plan(settled, model.Action.RESCIND)
        selected = cases.settle(cases.act(settled, model.Action.ABANDON))
        self.assertEqual(cases.phase(selected).attempt, cases.phase(settled).attempt)
        self.assertFalse(cases.serves(replace(selected, container=settled.container)))

    def test_B67_W07_each_release_fence_combination(self):
        selected = cases.select(cases.enroll(cases.owner_selected()))
        for role in model.PROFILE_SCRATCH:
            selected = cases.complete_role(selected, role)
        for action in (model.Action.RETIRE_IMAGE, model.Action.SEAL, model.Action.ACCOUNT):
            selected = cases.settle(cases.act(selected, action))
        raw = cases.act(selected, model.Action.RELEASE)
        projected = cases.assert_edge(raw, cases.classify(raw).step)
        settled = cases.assert_edge(projected, cases.classify(projected).step)
        for prefix, expected in (
            (projected, ("settle_released", *("release_fence_lost_before_settlement",) * 3)),
            (settled, ("clear_released_journal", "clear_released_stage_marker", "clear_released_journal", "settled")),
        ):
            for (j, marker), reason in zip(((True, True), (False, True), (True, False), (False, False)),
                                           expected, strict=True):
                with self.subTest(settled=prefix is settled, journal=j, marker=marker):
                    state = replace(prefix, container=replace(prefix.container,
                                    journal=prefix.container.journal if j else None,
                                    stage_marker=prefix.container.stage_marker if marker else None))
                    result = cases.classify(state)
                    if reason == "settled":
                        self.assertEqual(result.outcome, model.Outcome.PROCEED)
                    else:
                        self.assertEqual(result.reason, reason)
                    self.assertEqual(cases.serves(state), reason == "settled")
                    self.assertFalse(model.may_serve(state, cases.evidence(state, omit=model.Check.RELEASE)))
        released = cases.settle(settled)
        for action in (model.Action.PREPARE, model.Action.DEENROLL):
            with self.subTest(next_action=action):
                self.assertEqual(cases.plan(released, action).operation, model.Operation(action.value))
                current = cases.evidence(released)
                for supplied in (cases.evidence(released, omit=model.Check.RELEASE),
                                 cases.with_proof_digest(current, model.Check.RELEASE, "different-release")):
                    self.assertEqual(model.reconcile(released, supplied).reason, "release_revalidation_required")
                    with self.assertRaises(model.Refused):
                        model.begin(released, action, supplied, actor=model.Actor.SUPERVISOR)

    def test_B67_W33_supplied_reboot_before_adoption(self):
        selected = cases.select(cases.enroll(cases.owner_selected()))
        role = model.PROFILE_SCRATCH[0]
        successor = cases.complete_role(selected, role, adopt=False)
        self.assertEqual(cases.classify(successor).reason, "awaiting_explicit_successor_adoption")
        stale = cases.plan(successor, model.Action.ADOPT, role)
        restarted = model.host_restart(successor, "restart-before-adoption")
        self.assertFalse(cases.serves(restarted))
        with self.assertRaisesRegex(model.Refused, "stale_step"):
            model.apply(restarted, stale, actor=model.Actor.SUPERVISOR, evidence=cases.evidence(restarted))
        booted = cases.settle(restarted)
        self.assertFalse(cases.serves(booted))
        self.assertIsNone(cases.fact(booted, "scratch_adopted", role))

    def test_E24_P05_I01_I02_reader_image_start_and_saved_intent_classifiers(self):
        settled = cases.prepare(cases.enroll(cases.owner_selected()))
        inventory = cases.act(settled, model.Action.INVENTORY)
        reader = cases.act(inventory, model.Action.READER)
        image = cases.act(reader, model.Action.IMAGE)
        intent = cases.act(image, model.Action.START)
        self.assertIsNotNone(intent.container.phase_intent)
        self.assertEqual(cases.phase(intent).kind, model.Phase.PREPARED)
        self.assertFalse(cases.serves(intent))
        recovered = model.process_crash(intent)
        step = cases.classify(recovered).step
        self.assertIs(step.operation, model.Operation.APPEND_PHASE_INTENT)
        self.assertEqual(model.reconcile(recovered, cases.evidence(recovered, omit=model.Check.IMAGE)).reason,
                         "phase_intent_revalidation_required")
        started = cases.assert_edge(recovered, step)
        self.assertEqual(cases.phase(started), intent.container.phase_intent)
        lost_intent = replace(started, container=replace(started.container, phase_intent=None))
        self.assertEqual(cases.classify(lost_intent).reason, "phase_intent_missing_after_append")
        self.assertFalse(cases.serves(lost_intent))
