"""Gate B stage M witnesses on the revision-8 owner fixture."""

from contextlib import ExitStack, contextmanager, redirect_stderr, redirect_stdout
from dataclasses import replace
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
import stat
from threading import Lock
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from upms import cli, config, daemon, gateb_adapter as adapter, gateb_entry as entry
from upms import gateb_first_write as first_write, gateb_host as host, gateb_lock as locks
from upms import gateb_protocol as model, upgrade, upgrade_capture
from upms.errors import UpmsError
from upms.gateb_ledger import Chains, LedgerStore
from upms.gateb_nonce import NoncePublisher, RegisteredAllocation, _PHYSICAL
from upms.gateb_recovery import NONCE_NAMES, prospective_copies

from . import test_gateb_owner as owner_fixture
from . import test_gateb_protocol as cases
from .test_gateb_host import put
from .test_gateb_upgrade import kill_at, no_launch


ENROLLMENT = "enrollment-a"
NAMES = owner_fixture.NAMES


class EnrolledHost(unittest.TestCase):
    """Exercise branches on one fixture host with restored starting stores."""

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
        self.owner.restore_files(self.initial_owner)
        self.ledger.write_bytes(self.empty_ledger)
        for directory in (self.live, self.stage, self.custody, *(self.paths.mounts / name for name in NAMES[1:])):
            for name in NONCE_NAMES:
                (directory / name).unlink(missing_ok=True)
        for path in (self.custody / "authority", self.custody / "journal", self.stage / "marker"):
            path.unlink(missing_ok=True)
        self.owner.pattern.write_text("core.%p\n")
        self.simulate_kernel()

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
        endpoint = root / "endpoint"
        endpoint.mkdir(mode=0o700)
        # The public schema derives PGDATA from a canonical data directory.
        # This alias names exactly the owner-pinned live role.
        data = self.live
        (data / "pg").symlink_to(".", target_is_directory=True)
        pg_bin = (Path(os.environ["UPMS_PG_BIN"]) if "UPMS_PG_BIN" in os.environ else
                  Path(os.fsdecode(os.environ["PATH"].split(os.pathsep)[0])))
        put(self.config_file, f"""schema = 1
tenant = "fixture"
data_dir = "{data}"
socket = "{endpoint / 'upms.sock'}"
pg_socket_dir = "{endpoint / 'pg'}"
database = "upms"
pg_bin = "{pg_bin.resolve()}"
owner_dir = "{root / 'owner'}"
service_dir = "{root / 'service'}"
[sessions]
binding = "conservative"
""")
        self.cfg = config.load(self.config_file)
        self.paths = host.HostPaths(**{name: root / name for name in ("proc", "sys", "dev", "run", "etc")},
                                    mounts=root / "mnt/upms")
        self.project_mountinfo()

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
        put(self.paths.proc / "self/mountinfo", mountinfo)

    def simulate_kernel(self):
        original_acquire = locks.acquire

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

        for owner, name, implementation in (
            (locks, "acquire", acquire),
            (entry, "_paths", lambda: self.paths),
            (host, "_descriptor_stat", descriptor_stat),
            (host, "_source_stat", source_stat),
            (host, "_mount_id", lambda fd, _: 100 + NAMES.index(role(fd))),
            (host, "_ext4_uuid", fs_uuid),
            (host, "directory_object_witness", lambda _: host.DirectoryObjectWitness("ext4-inode-generation", 123)),
            (host, "_dumpable", lambda: False),
            (host, "_core_limit_is_nonzero", lambda: False),
            (adapter, "_different_filesystems", different_filesystems),
        ):
            self.enterContext(patch.object(owner, name, implementation))
        self.enterContext(patch.object(entry, "pwd",
                                      SimpleNamespace(getpwuid=lambda _: SimpleNamespace(pw_dir=str(self.root)))))

    def command(self, *options, status=0, reason=None):
        with redirect_stdout(StringIO()) as stdout, redirect_stderr(StringIO()) as stderr:
            result = cli.main(["--config", str(self.config_file), "upgrade", *options])
        self.assertEqual(result, status, (options, stdout.getvalue(), stderr.getvalue()))
        if reason is not None:
            self.assertIn(f'"reason": "{reason}"', stderr.getvalue())
        return json.loads(stdout.getvalue()) if result == 0 else None

    def read(self):
        return Chains.decode(self.ledger.read_bytes())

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
            pid = self.live / "postmaster.pid"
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

    def supplied_capacity(self):
        """The fixture supplies capacity only. A-1 owns the real input."""
        return patch.object(entry._Entry, "_prepare_capacity_supplied", return_value=True)

    @property
    def identifier(self):
        with ExitStack() as held:
            fd = os.open(self.live, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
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
            self.hold("owner_enrollment_line_missing", lambda: upgrade.upgrade(self.cfg))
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
            self.hold("target_allocation_unproved", lambda: upgrade.upgrade(self.cfg))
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
        pg.unlink()
        pg.symlink_to(self.stage, target_is_directory=True)
        try:
            self.command("--reconcile-gate-b", status=3, reason="target_allocation_unproved")
            self.assertEqual(self.read(), before)
        finally:
            pg.unlink()
            pg.symlink_to(self.live, target_is_directory=True)
        mountinfo = self.paths.proc / "self/mountinfo"
        original = mountinfo.read_bytes()
        mountinfo.write_bytes(original.splitlines(keepends=True)[0])
        try:
            self.assertEqual(self.command("--reconcile-gate-b"), {"state": "projected"})
        finally:
            mountinfo.write_bytes(original)
        after = self.read()
        self.assertEqual(after.ledger, before.ledger)
        self.assertEqual(len(after.policy.records), 1)
        self.assertEqual(self.owner.ready.read_text(), "unproved fixture marker\n")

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
        for mutated in ("", "".join(raw.splitlines(keepends=True)[:-1]), raw.replace(" ext4 ", " xfs ", 1)):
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
        self.command(status=3, reason="stopped_source_unproved")
        pg = Path(self.cfg.pg_data)
        pg.unlink()
        pg.symlink_to(self.stage, target_is_directory=True)
        try:
            with self.supplied_capacity():
                self.command(status=3, reason="target_allocation_unproved")
            self.hold("target_allocation_unproved", lambda: self._enter_ordinary())
        finally:
            pg.unlink()
            pg.symlink_to(self.live, target_is_directory=True)
            self.assertEqual((self.read(), self.owner.snapshot_files()), before)
        with self.ordinary() as enrolled_host:
            self.assertTrue(enrolled_host)

    def test_E23_nonces_are_fresh_and_stable_through_apply(self):
        self.enroll()
        enrolled = self.ledger.read_bytes()
        attempts = []
        planned = adapter.SupervisorAdapter.plan
        random_bytes = upgrade.secrets.token_bytes

        def capture_plan(*args, **kwargs):
            result = planned(*args, **kwargs)
            if result.action == model.Action.PREPARE:
                preparation = result.step.after.ledger.records[-1]
                before = result.step.before
                directories = (*before.container.directories, *(slot.directory for slot in before.scratches))
                payload = dict(domain="upms.gate-b.attestation", version=1, check=model.Check.PREPARE.value,
                               origin="supervisor", instance=before.instance, enrollment=ENROLLMENT,
                               attempt=preparation.attempt, cut=before.ledger.tail, stopped=True,
                               system_identifier=self.system_identifier,
                               allocations=tuple((item.role, item.filesystem, item.protection,
                                                  item.protection_identity, item.inode, item.inode_generation,
                                                  item.object_id) for item in directories))
                proof, = result.preflight
                self.assertEqual(proof.digest, sha256(model._record_bytes(payload)).hexdigest())
                attempts.append(preparation)
            return result

        with (self.supplied_capacity(),
              patch.object(upgrade, "secrets", SimpleNamespace(token_bytes=unittest.mock.Mock(
                  wraps=random_bytes))) as source,
              patch.object(adapter.SupervisorAdapter, "plan", capture_plan)):
            for _ in range(2):
                self.command()
                self.assertEqual(attempts[-1], self.read().ledger.records[-1])
                self.ledger.write_bytes(enrolled)
        self.assertEqual([call.args for call in source.token_bytes.call_args_list], [(32,)] * (2 * len(model.ROLES)))
        left, right = (tuple(bytes.fromhex(binding.nonce) for binding in item.data[1]) for item in attempts)
        self.assertEqual(len(set(left + right)), 2 * len(model.ROLES))
        self.assertTrue(all(len(value) == 32 for value in left + right))

    def _enter_ordinary(self):
        with self.ordinary():
            self.fail("ordinary admission unexpectedly proceeded")

    def test_W12_enrolled_entry_refusals_precede_effects(self):
        from upms import archive_ops, backup, backup_worker, deletion, keys, physical_restore
        from upms import purge, replica_backup, restore_command, worker

        self.enroll()
        no_launch(self)
        with self.supplied_capacity():
            self.command()
            for _ in range(4):
                self.command("--reconcile-gate-b")
        self.command("--abandon-prepared", status=3, reason="current_proof_required")
        before = self.read(), self.owner.manifest.read_bytes()
        calls = set()

        def first_effect(*args, **kwargs):
            calls.add("effect")
            self.fail("reached a refused entry's effect")

        cfg = self.cfg
        instance = SimpleNamespace(cfg=cfg, fenced=SimpleNamespace(is_set=lambda: False),
                                   replica=SimpleNamespace(startup_replay=False))
        service = SimpleNamespace(instance=instance, _admission=Lock(), _quiescing=False,
                                  _active_requests=0, recheck_configuration=first_effect)
        committer = SimpleNamespace(data_dir=cfg.data_dir, tenant_id="fixture", kms=object(), conninfo="fixture")
        operations = archive_ops.ArchiveOperations.__new__(archive_ops.ArchiveOperations)
        operations.instance = instance
        operations.closing = SimpleNamespace(is_set=lambda: False)
        operations.busy = SimpleNamespace(acquire=first_effect)
        operations.writer = first_effect
        writer = backup.Writer.__new__(backup.Writer)
        writer.staging_root = cfg.data_dir
        writer.rclone_config = None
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

        with (patch.object(daemon, "disable_dumps"), patch.object(daemon, "_run_instance", side_effect=first_effect),
              patch.object(worker, "disable_dumps"), patch.object(worker, "Guard", side_effect=first_effect),
              patch.object(daemon.psycopg, "connect", side_effect=first_effect)):
            for running, reason in ((False, "protected_transaction_held_by_b0d"),
                                    (True, "directory_continuity_unproved")):
                with (patch.object(daemon, "_enrolled_postmaster", return_value=running),
                      patch.object(entry, "refusal", wraps=entry.refusal) as refuse,
                      redirect_stderr(StringIO()) as stderr):
                    self.assertEqual(daemon.main(["--config", str(self.config_file)]), 3)
                    self.assertIn("startup_refused", stderr.getvalue())
                    self.assertIn((reason,), [call.args for call in refuse.call_args_list])
            for flags in ([], ["--once"]):
                self.assertEqual(worker.main(["--config", str(self.config_file), *flags]), 3)
            with ExitStack() as held:
                endpoint = daemon.endpoint_acquisitions(cfg, held)
                held.enter_context(entry.endpoint_scope(cfg, endpoint))
                for lane in ("ordinary", "sweep"):
                    self.assertFalse(worker._serve_lane(cfg, lane))
                for id_, run in (
                    ("E03", lambda: restore_command.sweep_staging(cfg)),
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
                        self.assertIn(refusal, ("directory_continuity_unproved", "protected_transaction_held_by_b0d"))
                for op in ("restore_acknowledge", "restore_attest_continuity", "restore_resolve", "restore_review",
                           "restore_repair_payloads", "restore_prepare_live", "backup_status", "backup_inventory",
                           "backup_kit", "backup_config_set", "backup_run", "backup_reconcile", "cancel_deletion",
                           "delete_confirm", "deletion_status", "deletion_attest", "scope_key_rotate"):
                    with self.subTest(rpc=op):
                        result = daemon.Daemon.dispatch(service, SimpleNamespace(handle=first_effect),
                                                        {"id": 1, "op": op, "args": {}})
                        launch = ("restore_repair_payloads", "restore_prepare_live", "backup_run", "backup_reconcile")
                        expected = ("protected_transaction_held_by_b0d" if op in launch else
                                    "directory_continuity_unproved")
                        self.assertEqual(result.get("reason"), expected)
                        self.assertEqual(service._active_requests, 0)
            for test in (False, True):
                def restore():
                    with restore_command._restore_work(cfg, test):
                        first_effect()
                self.assertEqual(refused(restore), "protected_transaction_held_by_b0d")

            def overlapping_distinct():
                alternate = replace(cfg, data_dir=str(self.root / "alternate"))
                with restore_command._restore_work(alternate, False, distinct=True, extra=(self.live,)):
                    first_effect()

            self.assertEqual(refused(overlapping_distinct), "distinct_target_unproved")
            calls_with_protected_launch = (
                ("E19", lambda: replica_backup.Repository.tick(SimpleNamespace(_tick=first_effect), instance)),
                ("E19 transfer", lambda: backup_worker.start(str(self.live / "rclone.conf"), "fixture", -1).__enter__()),
                ("E24", lambda: upgrade_capture.capture_prepared(SimpleNamespace(cfg=cfg), {})),
                ("E24 verify", lambda: upgrade_capture.verify_prepared(
                    cfg, {}, None, kit=None, scratch=None, stage=None, anchor=None, selected=None,
                    archive_name="", stage_keys="", stage_store=None, maximum_bytes=0)),
                ("E34", lambda: cli._restore_job(str(self.config_file), restore_args)),
            )
            for id_, run in calls_with_protected_launch:
                with self.subTest(entry=id_):
                    self.assertEqual(refused(run), "protected_transaction_held_by_b0d")
            self.assertEqual(refused(lambda: physical_restore.run(cfg, None, None, None)),
                             "protected_transaction_held_by_b0d")
            with patch.object(backup_worker, "_run", side_effect=first_effect):
                self.assertEqual(backup_worker.main(["--socket-fd", "9", "--lock-fd", "10", "--tenant", "fixture",
                    "--config", str(self.live / "bridge-fixture.conf"), "--rclone", "fixture"]), 3)
        self.assertFalse(calls)
        self.assertEqual((self.read(), self.owner.manifest.read_bytes()), before)

    def test_E23_W04_W12_RB01_prepared_cli_and_projection_observations(self):
        self.enroll()
        identifier = self.identifier
        no_launch(self)
        initial = self.ledger.read_bytes()
        with self.supplied_capacity():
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
        with self.supplied_capacity():
            self.command()
            prepared = self.read().ledger.records[-1]
            for _ in range(4):
                self.command("--reconcile-gate-b")
            with self.supervised() as (supervisor, base, _):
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
                live_fd = os.open(self.cfg.pg_data, os.O_DIRECTORY)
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

                for role in model.ROLES[1:]:
                    next_plan = decide().plan
                    self.assertEqual(next_plan.step.role, role)
                    effect(op.BEGIN_NONCE_REGISTRATION, next_plan)
                    for operation in operations:
                        effect(operation)
                self.assertEqual(decide().outcome, model.Outcome.PROCEED)
                self.assertEqual(sum(row.kind == "registered" for row in self.read().ledger.records), len(model.ROLES))
                plan = supervisor.adapter.plan(model.Action.INVENTORY, target, supervisor.lock, register.observed_inputs)
                effect(op.REGISTER_COPY_OBLIGATION, plan)
            inventory = self.read().ledger.records[-1]
            self.assertEqual((inventory.kind, inventory.data), ("inventory", (prepared.digest, prepared.data[0])))
            self.command(status=3, reason="protected_transaction_held_by_b0d")
            self.require_ordinary_hold()
            self.assertEqual(self.read().ledger.records[-1], inventory)

    def test_W14c_W16_W17e_reacquisition_discards_visible_nonce_receipt(self):
        self.enroll()
        no_launch(self)
        op = model.Operation
        with self.supplied_capacity():
            self.command()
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
            self.assertEqual(self.read().ledger.records[-1].kind, "nonce_registration_intent")
            with self.supervised() as (supervisor, target, _):
                fresh = self.nonce_publisher(supervisor)
                self.assertNotEqual(supervisor.lock.identity, stale.step.lifecycle_session)
                with self.assertRaisesRegex(model.Refused, "^supervisor_lifecycle_session_changed$"):
                    supervisor.adapter.execute(stale, fresh.observed_inputs, supervisor.lock)
                for operation in (op.RESUME_NONCE_REGISTRATION, op.SYNC_VISIBLE_NONCE, op.SYNC_NONCE_DIRECTORY,
                                  op.MARK_REGISTERED):
                    plan = supervisor.adapter.reconcile_one(target, supervisor.lock, fresh.observed_inputs).plan
                    self.assertIs(plan.step.operation, operation)
                    if operation in _PHYSICAL:
                        fresh.execute(plan)
                    else:
                        supervisor.adapter.execute(plan, fresh.observed_inputs, supervisor.lock)
            self.assertEqual(self.read().ledger.records[-1].kind, "registered")
            self.require_ordinary_hold()


class DispositionHost(unittest.TestCase):
    def test_SC1_boot3_projects_exact_disposition_then_owner_publishes_readiness(self):
        fixture = EnrolledHost()
        self.addCleanup(fixture.doCleanups)
        fixture.build_host()
        fixture.simulate_kernel()
        owner = fixture.owner
        fixture.enroll()
        with fixture.supplied_capacity():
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
            observed = supervisor.adapter.ordinary(target, supervisor.lock, observe).observation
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
        owner.invoke("open", installed=True, status=1, reason="owner_disposition_fence_missing_or_stale")
        fixture.project_mountinfo()
        self.assertEqual(set(fixture.mount_rows), {"instance"})
        self.assertFalse(owner.ready.exists())
        before = fixture.read()
        self.assertEqual(fixture.command("--reconcile-gate-b"), {"state": "projected"})
        after = fixture.read()
        self.assertEqual(after.ledger.records[:-1], before.ledger.records)
        row = after.ledger.records[-1]
        self.assertEqual((row.kind, row.attempt, *row.data), ("owner_disposition", *step.after.owner_dispositions[-1]))
        self.assertEqual(after.policy, before.policy)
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
