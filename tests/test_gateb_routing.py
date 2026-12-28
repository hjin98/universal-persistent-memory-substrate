"""Isolated host-reader and B-1 admission composition for Gate B routing."""

from contextlib import ExitStack, nullcontext, redirect_stderr
from dataclasses import replace
from datetime import datetime, timezone
import fcntl
from io import StringIO
import os
from pathlib import Path
import stat
import struct
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from tests import test_gateb_host as host_fixture, test_gateb_owner as owner_fixture
from tests.test_gateb_host import put
from upms import gateb_adapter as adapter, gateb_host as host, gateb_lock as locks, gateb_protocol as model
from upms.errors import UpmsError
from upms.gateb_ledger import Chains, Document, LedgerStore, Projections
from upms.gateb_owner_records import ScratchObservation
from upms.gateb_project_quota import FSGETXATTR, PROJINHERIT


class OrdinaryHostBoundary(unittest.TestCase):
    def setUp(self):
        tree = self.tree = host_fixture.HostTree()
        self.addCleanup(tree.doCleanups)
        tree.setUp()
        tree.set_revision8()
        root = tree.paths.run.parent
        owner = put(tree.manifest_path.with_name("instance.tsv"), "instance-a\t/external/ledger.json\n")
        ledger = root / "external/ledger.json"
        ledger.parent.mkdir(mode=0o700)
        ledger.write_bytes(Chains(model.Ledger(), model.Ledger()).encode())

        def fixture_stat(fd):
            info = tree.owner_stat(fd)
            if os.path.samefile(f"/proc/self/fd/{fd}", owner):
                info = SimpleNamespace(**{name: getattr(info, name) for name in (
                    "st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns", "st_gid")},
                    st_uid=0)
            return info

        self.enterContext(patch.object(host.os, "fstat", side_effect=fixture_stat))
        # There is one backing filesystem under this temporary root. Supply
        # separate device numbers only at the ledger filesystem boundary.
        self.enterContext(patch.object(adapter, "_different_filesystems", return_value=True))
        records = {row.name: row for row in host.parse_manifest(tree.manifest_path.read_bytes()).current}
        self.pins = {}
        persistent, scratch = [], []
        for role in model.ROLES:
            is_scratch = role in model.PROFILE_SCRATCH
            name = role.removeprefix("scratch:") if is_scratch else "instance"
            record = records[name]
            path = tree.paths.mounts / name
            if not is_scratch:
                path /= role
                path.mkdir(exist_ok=True)
            fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            self.addCleanup(os.close, fd)
            self.pins[role] = path, fd
            ino = os.fstat(fd).st_ino
            protection = record.protection
            protection_identity = protection.luks_uuid or record.filesystem_uuid
            object_id = locks.directory_object_id(record.filesystem_uuid, protection.kind, protection_identity,
                                                  ino, -1, "")
            directory = model.Directory(role, object_id, ino, record.filesystem_uuid, protection.kind,
                                        protection_identity=protection_identity)
            if is_scratch:
                scratch.append(ScratchObservation(role, protection.generation, directory))
            else:
                persistent.append(directory)
        self.directories = tuple(persistent)
        self.scratches = tuple(scratch)
        self.target = adapter.Target("instance-a", persistent[0])
        self.acquisition = self.enterContext(locks.acquire(
            root, actor="S", verifier=lambda lock, marker: host._verify_readiness(tree.paths, lock, marker)))
        self.session = self.enterContext(locks.descriptor_session(self.acquisition, self.pins, lambda *_: True))

        def document(role, name):
            return Document(self.pins[role][1], name, (os.getuid(),), name,
                            lambda: self.session.revalidate(self.acquisition))

        self.supervisor = adapter.SupervisorAdapter(Projections(document("custody", "authority"),
            document("custody", "journal"), document("stage", "marker")), None)

    def observed(self, target, acquisition):
        def attest(state, lock):
            return model.Evidence(state, (), lifecycle_lock=model.LockMode.SHARED, lifecycle_session=lock.identity)

        return adapter.HostObservation(self.session, self.directories, self.scratches, (), None,
                                       attest, (host.Status.OK,) * 7)

    def ordinary(self, target=None):
        return self.supervisor.ordinary(target or self.target, self.acquisition, self.observed)

    def refusals(self, host_reason):
        reading = host.observe_readiness(self.acquisition)
        self.assertEqual(reading.status, "unproved")
        self.assertIn(host_reason, reading.reason)
        admission = self.ordinary()
        self.assertFalse(admission.admitted)
        self.assertEqual(admission.reason, "readiness_unproved")

    def test_W11_missed_delayed_partial_and_wrong_mount(self):
        tree = self.tree
        self.assertEqual(host.observe_readiness(self.acquisition).status, "current")
        self.assertEqual(self.ordinary().reason, "no_owner_authorization")
        tree.marker_path.unlink()
        self.assertEqual(host.observe_readiness(self.acquisition).status, "absent")
        absent = self.ordinary()
        self.assertFalse(absent.admitted)
        self.assertIsNone(absent.observation.readiness)
        tree.republish_revision8()
        for rows, diagnostic in (
            ("", "descriptor mount missing"),
            ("".join(tree.mount_rows[:-1]), "descriptor mount missing"),
            ("".join(tree.mount_rows[:-1]) + tree.mount_row("diag", 3, filesystem="xfs"),
             "wrong device, root, target or filesystem"),
        ):
            with self.subTest(diagnostic=diagnostic, rows=rows):
                put(tree.mountinfo, rows)
                self.refusals(diagnostic)
        put(tree.mountinfo, "".join(tree.mount_rows))
        marker = tree.marker_path.read_text()
        put(tree.marker_path, marker.replace("verify 2 ", "verify 1 "))
        self.refusals("generation set differs from manifest")
        put(tree.marker_path, marker)
        self.assertEqual(self.ordinary().reason, "no_owner_authorization")

    def test_W20_topology_at_host_and_adapter_boundary(self):
        tree = self.tree
        mapper = tree.mappers["instance"]
        loop = tree.loops["instance"]
        for path, wrong, reason in (
            (mapper / "dev", "253:9\n", "wrong mapper device number"),
            (mapper / "dm/name", "upms-other\n", "wrong mapper name"),
            (mapper / "dm/uuid", "CRYPT-PLAIN-upms-instance\n", "wrong mapper UUID"),
            (loop / "dev", "7:1\n", "inconsistent slave"),
            (loop / "loop/backing_file", "/wrong/instance.img\n", "wrong loop backing file"),
        ):
            with self.subTest(link=path.name):
                old = path.read_text()
                put(path, wrong)
                self.refusals(reason)
                put(path, old)
        slave = mapper / "slaves/loop1"
        slave.symlink_to(tree.loops["verify"])
        self.refusals("expected exactly one slave")
        slave.unlink()
        for change in (dict(device=(253, 3)), dict(root="/old"),
                       dict(target=tree.live), dict(filesystem="xfs")):
            with self.subTest(mount=change):
                tree.replace_instance_row(**change)
                self.refusals("wrong device, root, target or filesystem")
        for target in (tree.live, tree.paths.mounts.parent / "other"):
            with self.subTest(target=target):
                put(tree.mountinfo, "".join(tree.mount_rows)
                    + tree.mount_row("instance", 0, target=target, id_offset=400))
                self.refusals("stacked mount or submount or second mount")
        put(tree.mountinfo, "".join(tree.mount_rows))
        source = (tree.paths.dev / "dm-0").resolve()
        tree.devices[source] = SimpleNamespace(st_mode=stat.S_IFREG, st_rdev=os.makedev(253, 0))
        self.refusals("wrong source device")
        tree.devices[source] = SimpleNamespace(st_mode=stat.S_IFBLK, st_rdev=os.makedev(253, 1))
        self.refusals("wrong source device")
        tree.devices[source] = SimpleNamespace(st_mode=stat.S_IFBLK, st_rdev=os.makedev(253, 0))
        number = tree.visible_ids["instance"]
        tree.visible_ids["instance"] = 900
        self.refusals("descriptor mount missing")
        tree.visible_ids["instance"] = number

        def visibility_changes(path):
            if path != tree.paths.mounts / "instance":
                return tree.open_directory(path)
            previous = tree.visible_ids["instance"]
            try:
                if opened.call_count % 2 == 0:
                    tree.visible_ids["instance"] = 900
                return tree.open_directory(path)
            finally:
                tree.visible_ids["instance"] = previous

        with patch.object(host, "_open_directory", side_effect=visibility_changes) as opened:
            self.refusals("allocation mount is not visible")
        filesystem = tree.uuids["instance"]
        tree.uuids["instance"] = tree.uuids["verify"]
        self.refusals("filesystem UUID differs")
        tree.uuids["instance"] = filesystem
        manifest = tree.manifest_path.read_text()
        put(tree.manifest_path, manifest.replace("\tyes\tno\tyes\n", "\tyes\tno\tno\n", 1))
        self.refusals("unverified metadata_csum")
        put(tree.manifest_path, manifest)
        self.assertEqual(self.ordinary().reason, "no_owner_authorization")

    def test_retirement_classifier_precedes_readiness_and_observation(self):
        target = replace(self.target, transaction=adapter.Transaction.RETIRE)
        with patch.object(self, "observed", side_effect=AssertionError("retirement reached observation")):
            admission = self.ordinary(target)
            self.assertEqual(admission.reason, "protected_transaction_held_by_b0d")
            with self.assertRaisesRegex(model.Refused, "protected_transaction_held_by_b0d"):
                self.supervisor.plan(model.Action.REQUEST, target, self.acquisition, self.observed)
        self.assertEqual(host.observe_readiness(self.acquisition).status, "current")


class OwnerBoundary(unittest.TestCase):
    def setUp(self):
        self.owner = owner_fixture.Owner()
        self.addCleanup(self.owner.doCleanups)
        self.owner.setUp()

    def test_incomplete_cluster_prevents_first_owner_authorization(self):
        owner = self.owner
        live = owner.stopped_live_fixture()
        ledger = owner.root / "external/ledger.json"
        initial_ready = owner.ready.read_bytes()
        removed = live / "pg/global"
        held = owner.root / "held-global"
        removed.rename(held)
        self.addCleanup(lambda: held.rename(removed))
        before = ledger.read_bytes(), owner.manifest.read_bytes()
        owner.invoke("authorize", "enrollment-a", status=1, reason="unreadable stopped-source global directory")
        self.assertEqual((ledger.read_bytes(), owner.manifest.read_bytes()), before)
        self.assertEqual(owner.ready.read_bytes(), initial_ready)
        self.assertIsNone(owner.read().enrollment)

    def test_verified_absence_restart_record_survives_owner_retry(self):
        owner = self.owner
        owner.invoke("setup")
        prior = next(row for row in owner.read().current if row.name == "verify")
        owner.reboot()
        owner.invoke("open", installed=True, status=owner_fixture.KILLED,
                     cut="record_restart_retirement-verify-manifest-after-parent-sync")
        self.assertFalse(owner.ready.exists())
        owner.invoke("open", installed=True)
        retired = next(row for row in owner.read().retired if row.name == "verify")
        self.assertEqual((retired.generation, retired.filesystem_uuid, retired.reason),
                         (prior.protection.generation, prior.filesystem_uuid, "restart"))
        new = next(row for row in owner.read().current if row.name == "verify")
        self.assertEqual(new.protection.generation, prior.protection.generation + 1)
        after = owner.manifest.read_bytes(), owner.serials.read_bytes(), owner.ready.read_bytes()
        owner.invoke("open", installed=True)
        self.assertEqual((owner.manifest.read_bytes(), owner.serials.read_bytes(), owner.ready.read_bytes()), after)
        owner.assert_no_close()


class ProductionRouting(unittest.TestCase):
    """Run shipped entries against the real lock/reader/adapter call graph.

    Only mount and device facts and enrollment lines are supplied. Tests with a
    supplied pending or active line earn classifier credit.
    """

    def setUp(self):
        from upms import gateb_entry

        self.entry = gateb_entry
        tree = self.tree = host_fixture.HostTree()
        self.addCleanup(tree.doCleanups)
        tree.setUp()
        tree.set_revision8()
        root = self.root = tree.paths.run.parent
        self.live = tree.live
        (self.live / "nonce").unlink()
        pg = self.live / "pg"
        pg.mkdir(mode=0o700)
        for role in ("stage", "custody"):
            self.live.with_name(role).mkdir()
        endpoint = root / "endpoint"
        endpoint.mkdir(mode=0o700)
        self.cfg = SimpleNamespace(data_dir=str(self.live), pg_data=str(pg),
                                   socket=str(endpoint / "upms.sock"), pg_socket_dir=str(endpoint / "pg"),
                                   owner_dir=str(root / "owner"), service_dir=str(root / "service"),
                                   embedding_model_dir=None, tenant="tenant-a")
        self.owner_cfg = put(tree.manifest_path.with_name("instance.tsv"), "instance-a\t/external/ledger.json\n")
        self.switch = put(tree.manifest_path.with_name("gate-b-enable"), "enabled\n")
        self.ledger = root / "external/ledger.json"
        self.ledger.parent.mkdir(mode=0o700)
        self.ledger.write_bytes(Chains(model.Ledger(), model.Ledger()).encode())
        self.original_manifest = tree.manifest_text
        self.line = ("instance-a", "enrollment-a", "/external/ledger.json", "a" * 64)
        self.enterContext(patch.object(gateb_entry, "_paths", return_value=tree.paths))
        # Fixture trust uses the running uid. Acquisition and every installed
        # reader still validate the actual fixture paths, ownership and modes.
        acquire = locks.acquire
        self.enterContext(patch.object(locks, "acquire", side_effect=lambda where, *args, **kwargs: acquire(
            where, *args, **({"fixture": True} | kwargs if where == root else kwargs))))
        self.enterContext(patch.object(host.os, "fstat", side_effect=host_fixture.REAL_FSTAT))

        def allocation(fd):
            path = host_fixture.Path(os.readlink(f"/proc/self/fd/{fd}"))
            if path != tree.paths.mounts and path.is_relative_to(tree.paths.mounts):
                return path.relative_to(tree.paths.mounts).parts[0]
            return None

        def descriptor_stat(fd):
            info = host_fixture.REAL_FSTAT(fd)
            name = allocation(fd)
            if name not in host.ALLOCATIONS:
                return info
            return SimpleNamespace(st_dev=os.makedev(253, host.ALLOCATIONS.index(name)), st_mode=info.st_mode,
                                   st_ino=info.st_ino, st_nlink=info.st_nlink)

        self.enterContext(patch.object(host, "_descriptor_stat", side_effect=descriptor_stat))
        self.enterContext(patch.object(host, "_mount_id", side_effect=lambda fd, _: tree.visible_ids[allocation(fd)]))
        self.enterContext(patch.object(host, "directory_object_witness",
                                     return_value=host.DirectoryObjectWitness("ext4-inode-generation", 123)))
        self.enterContext(patch.object(host, "sample_memory_policy",
                                     return_value=dict.fromkeys(range(7), host.Status.OK)))
        self.enterContext(patch.object(adapter, "_different_filesystems", return_value=True))
        self.enterContext(patch.object(gateb_entry.pwd, "getpwuid", return_value=SimpleNamespace(pw_dir=str(root))))
        ioctl = fcntl.ioctl

        def project(fd, request, *args):
            if request == FSGETXATTR and Path(os.readlink(f"/proc/self/fd/{fd}")).is_relative_to(self.live):
                struct.pack_into("=IIIII", args[0], 0, PROJINHERIT, 0, 0, 1, 0)
                return 0
            return ioctl(fd, request, *args)

        self.enterContext(patch.object(fcntl, "ioctl", side_effect=project))
        self._line("active")

    def _line(self, status):
        text = self.original_manifest
        if status:
            text += "enrollment\t" + "\t".join((*self.line, status)) + "\n"
        self.tree.manifest_text = text
        self.tree.republish_revision8()

    def _enrolled_ledger(self):
        record = model._record("enrolled", 0, self.line, model.ZERO)
        self.ledger.write_bytes(Chains(model.Ledger((record,), record.digest), model.Ledger()).encode())

    def _hold(self, reason, operation, *, code=None):
        observed = tuple(path.read_bytes() if path.exists() else None for path in
                         (self.tree.marker_path, self.tree.manifest_path, self.ledger))
        with self.assertRaises(UpmsError) as caught:
            operation()
        self.assertEqual(caught.exception.fields["reason"], reason)
        if code is not None:
            self.assertEqual(caught.exception.code, code)
        self.assertEqual(observed, tuple(path.read_bytes() if path.exists() else None for path in
                                         (self.tree.marker_path, self.tree.manifest_path, self.ledger)))

    def _ordinary(self, cfg=None, **scope):
        with self.entry.admit(cfg if cfg is not None else self.cfg, **scope):
            self.fail("ordinary entry crossed the first effect")

    def _ready_held(self, reason):
        self._hold(reason, self._ordinary)

    def test_rp64_the_host_admits_an_archive_restore_before_the_offer_acts(self):
        """F-RP64-01, I-1: neither the kit is read nor a work folder made for a target or an input that is refused."""
        from upms import restore_command

        self._unenrolled()
        fresh = self.root / "ordinary"
        fresh.mkdir()
        cfg = self._with(tenant="fixture", data_dir=str(fresh / "data"), pg_data=str(fresh / "data/pg"),
                         socket=str(fresh / "runtime/upms.sock"))
        archive, kit = put(self.root / "archive", ""), put(self.tree.paths.mounts / "verify/kit", "")
        with patch.object(restore_command, "_read_kit", side_effect=AssertionError("the kit was read")), \
                redirect_stderr(StringIO()):
            self.assertNotEqual(restore_command.main(cfg, ["--archive", str(archive), "--kit", str(kit)]), 0)
        self.assertFalse(os.path.lexists(restore_command._test_root(Path(cfg.data_dir))))

    def test_rp64_an_enrolled_target_is_refused_before_the_offer_acts(self):
        from upms import restore_command

        self._enrolled_ledger()
        cfg = self._with(tenant="fixture")
        archive, kit = put(self.root / "archive", ""), put(self.root / "kit", "")
        with patch.object(restore_command, "_read_kit", side_effect=AssertionError("the kit was read")), \
                redirect_stderr(StringIO()):
            self.assertNotEqual(restore_command.main(cfg, ["--archive", str(archive), "--kit", str(kit)]), 0)
        self.assertFalse(os.path.lexists(restore_command._test_root(Path(cfg.data_dir))))

    def test_path_only_entry_classifies_the_configured_pgdata(self):
        data_dir = self.root / "configured-data"
        data_dir.mkdir()
        pg_data = data_dir / "pg"
        put(self.switch, "disabled\n")

        @self.entry.guarded(data_dir=lambda directory: directory)
        def operation(directory):
            return "effect"

        pg_data.symlink_to(self.live, target_is_directory=True)
        self._hold("gate_b_enablement_closed", lambda: operation(data_dir))
        pg_data.unlink()

        # An existing, distinct PostgreSQL directory keeps the unmanaged route.
        pg_data.mkdir()
        self.assertEqual(operation(data_dir), "effect")
        pg_data.rmdir()

        # P4: PGDATA resolves out of the allocation. With an alias even its
        # configured name is outside the slot, so the data directory is decisive.
        separate_pg = self.root / "unmanaged-pg"
        separate_pg.mkdir()
        protected = self.live / "configured-data"
        protected.mkdir()
        (protected / "pg").symlink_to(separate_pg, target_is_directory=True)
        alias = self.root / "data-alias"
        alias.symlink_to(protected, target_is_directory=True)
        for directory in (protected, alias):
            with self.subTest(data_dir=directory):
                self._hold("gate_b_enablement_closed", lambda: operation(directory))

        for name, target in (("dangling", data_dir / "absent"), ("loop", pg_data)):
            with self.subTest(pg_data=name):
                pg_data.symlink_to(target)
                self._hold("target_allocation_unproved", lambda: operation(data_dir))
                pg_data.unlink()
        for directory in (data_dir, "relative", None):
            with self.subTest(data_dir=directory):
                self._hold("target_allocation_unproved", lambda: operation(directory))
        pg_data.touch()
        self._hold("target_allocation_unproved", lambda: operation(data_dir))
        pg_data.unlink()

        # A nested data directory with a different PGDATA cannot borrow the
        # serving endpoint's acquisitions based on containment alone.
        pg_data.symlink_to(self.live, target_is_directory=True)
        nested = data_dir / "nested"
        nested.mkdir()
        (nested / "pg").symlink_to(self.live.with_name("stage"), target_is_directory=True)
        serving = SimpleNamespace(data_dir=str(data_dir), pg_data=str(pg_data))
        put(self.switch, "enabled\n")
        with self.entry.endpoint_scope(serving, ()):
            self._hold("target_allocation_unproved", lambda: operation(nested))

    def test_path_device_refuses_alias_retargeted_during_open(self):
        first, second = self.root / "first", self.root / "second"
        first.mkdir()
        second.mkdir()
        alias = self.root / "alias"
        alias.symlink_to(first, target_is_directory=True)
        native_open = os.open

        def retarget(path, flags, *args, **kwargs):
            self.assertEqual(path, first)
            self.assertTrue(flags & os.O_PATH)
            alias.unlink()
            alias.symlink_to(second, target_is_directory=True)
            return native_open(path, flags, *args, **kwargs)

        with (ExitStack() as held, patch.object(self.entry.os, "open", side_effect=retarget) as opened):
            with self.assertRaises(UpmsError) as caught:
                self.entry._path_device(alias, held, directory=True)
            self.assertEqual(caught.exception.fields["reason"], "target_allocation_unproved")
            opened.assert_called_once()
            self.assertEqual(alias.resolve(strict=True), second)

    def test_W11_production_ordinary_checks_marker_and_each_mount(self):
        tree = self.tree
        tree.marker_path.unlink()
        self._ready_held("readiness_absent")
        tree.republish_revision8()
        for rows in ("", "".join(tree.mount_rows[:-1]),
                     "".join(tree.mount_rows[:-1]) + tree.mount_row("diag", 3, filesystem="xfs")):
            with self.subTest(rows=rows):
                put(tree.mountinfo, rows)
                self._ready_held("readiness_unproved")
        put(tree.mountinfo, "".join(tree.mount_rows))
        put(tree.marker_path, tree.marker_text.replace("verify 2 ", "verify 1 "))
        self._ready_held("readiness_unproved")
        tree.republish_revision8()
        boot = tree.boot_path.read_text()
        put(tree.boot_path, "c209317a-df5e-4eb4-8363-8f79054cd77d\n")
        self._ready_held("readiness_unproved")
        put(tree.boot_path, boot)
        # The recovered marker reaches the adapter with the same acquisition;
        # the fixture deliberately supplies no endpoint namespace exclusion.
        self._ready_held("recovery_copy_namespace_exclusion_unproved")

    def test_W20_production_ordinary_rejects_each_topology_link(self):
        tree = self.tree
        mapper, loop = tree.mappers["instance"], tree.loops["instance"]
        changes = (
            (mapper / "dev", "253:9\n"),
            (mapper / "dm/name", "wrong\n"),
            (mapper / "dm/uuid", "wrong\n"),
            (loop / "dev", "7:1\n"),
            (loop / "loop/backing_file", "/wrong/path\n"),
        )
        for path, wrong in changes:
            with self.subTest(link=path.name):
                old = path.read_text()
                put(path, wrong)
                try:
                    self._ready_held("readiness_unproved")
                finally:
                    put(path, old)
                saved = path.with_name(path.name + "-fixture")
                path.rename(saved)
                try:
                    self._ready_held("readiness_unproved")
                finally:
                    saved.rename(path)
        slave = mapper / "slaves/loop1"
        slave.symlink_to(tree.loops["verify"])
        self._ready_held("readiness_unproved")
        slave.unlink()
        for fields in (dict(device=(253, 3)), dict(root="/old"), dict(target=tree.live), dict(filesystem="xfs")):
            with self.subTest(mount=fields):
                tree.replace_instance_row(**fields)
                self._ready_held("readiness_unproved")
        for target in (tree.live, self.root / "alias"):
            put(tree.mountinfo, "".join(tree.mount_rows) + tree.mount_row("instance", 0,
                                                                          id_offset=400, target=target))
            self._ready_held("readiness_unproved")
        put(tree.mountinfo, "".join(tree.mount_rows))
        source = (tree.paths.dev / "dm-0").resolve()
        tree.devices[source].st_mode = stat.S_IFREG
        self._ready_held("readiness_unproved")
        tree.devices[source].st_mode = stat.S_IFBLK
        tree.devices[source].st_rdev = os.makedev(253, 9)
        self._ready_held("readiness_unproved")
        tree.devices[source].st_rdev = os.makedev(253, 0)
        tree.visible_ids["instance"] = 900
        self._ready_held("readiness_unproved")
        tree.visible_ids["instance"] = 100
        original_fs = tree.uuids["instance"]
        tree.uuids["instance"] = tree.uuids["verify"]
        self._ready_held("readiness_unproved")
        tree.uuids["instance"] = original_fs
        put(tree.manifest_path, tree.manifest_text.replace("\tyes\tno\tyes\n", "\tyes\tno\tno\n", 1))
        self._ready_held("readiness_unproved")
        tree.republish_revision8()
        with patch.object(host, "directory_object_witness", side_effect=host.HostUnknown("missing generation")):
            self._ready_held("target_allocation_unproved")

    def test_W20_ordinary_revalidates_generation_with_equal_nonce(self):
        from upms import daemon

        self._enrolled_ledger()
        nonce = self.live / ".upms-nonce"
        nonce.write_bytes(b"x" * 32)
        nonce.chmod(0o600)
        with (daemon.runtime_acquisition(self.cfg, suffix=".cutover") as cutover,
              daemon.runtime_acquisition(self.cfg) as lease,
              self.entry.route(self.cfg, endpoint_locks=(cutover, lease)) as (entry, _)):
            target_pin = entry._target(self.entry.Transaction.IN_PROCESS)
            self.assertEqual(target_pin.live.final, nonce.read_bytes().hex())
            observe = entry._observed
            def changed(target, acquisition):
                with patch.object(host, "directory_object_witness",
                                  return_value=host.DirectoryObjectWitness("ext4-inode-generation", 124)):
                    return observe(target, acquisition)
            admission = entry.adapter.ordinary(target_pin, entry.lock, changed)
            self.assertFalse(admission.admitted)
            self.assertEqual(admission.reason, "target_allocation_unproved")

    def test_G02_retirement_start_holds_before_any_effect(self):
        def retire():
            with self.entry.admit(self.cfg, self.entry.Transaction.RETIRE):
                self.fail("retirement reached the first effect")

        self._hold("protected_transaction_held_by_b0d", retire)

    def test_W10_supervisor_enroll_checks_installed_switch_then_exact_pending_line(self):
        from upms import upgrade

        self._line("pending")
        put(self.switch, "disabled\n")
        self._hold("gate_b_enablement_closed", lambda: upgrade.enroll(self.cfg))
        self.tree.marker_path.unlink()
        self._hold("gate_b_enablement_closed", lambda: upgrade.enroll(self.cfg))
        self.tree.republish_revision8()
        put(self.switch, "enabled\n")
        upgrade.enroll(self.cfg)
        self.assertEqual(Chains.decode(self.ledger.read_bytes()).ledger.records[0].data, self.line)
        self.assertTrue(self.tree.manifest_path.read_text().endswith("\tpending\n"))
        self.assertEqual(self.tree.marker_path.read_text(), self.tree.marker_text)
        self._hold("pending_owner_line_and_clean_host_required", lambda: upgrade.enroll(self.cfg))

    def test_W12_upgrade_fresh_refuses_without_stopped_source_proof(self):
        from upms import upgrade

        self._enrolled_ledger()
        with patch.object(upgrade.Server, "admit", side_effect=AssertionError("legacy PostgreSQL helper")):
            self._hold("stopped_source_unproved", lambda: upgrade.prepare_gate_b(self.cfg))
            self._hold("current_proof_required", lambda: upgrade.abandon_prepared(self.cfg))

    def test_W12_E10_busy_distinct_endpoint_refuses_before_sweep_and_stop(self):
        from upms import daemon, restore_command

        disjoint = self.root / "other"
        disjoint.mkdir()
        cfg = SimpleNamespace(**(vars(self.cfg) | {"data_dir": str(disjoint / "fresh"),
                                                   "pg_data": str(disjoint / "fresh/pg")}))
        def restore():
            with restore_command._restore_work(cfg, False, distinct=True):
                self.fail("entered restore work")
        with (daemon.runtime_lock(cfg),
              patch.object(restore_command, "sweep_staging", side_effect=AssertionError("swept")),
              patch.object(restore_command, "_stop_live", side_effect=AssertionError("stopped live"))):
            self._hold("instance_running", restore)
        put(host_fixture.Path(cfg.socket), "")
        self._hold("distinct_target_unproved", restore)
        host_fixture.Path(cfg.socket).unlink()
        with restore_command._restore_work(cfg, False, distinct=True) as work:
            self.assertEqual(host_fixture.Path(work).parent, disjoint)
            self._hold("instance_running", lambda: daemon.runtime_acquisition(cfg).__enter__())
            with restore_command.restore_lease(cfg):
                pass
            for suffix in (".cutover", ".lease"):
                lock = host_fixture.Path(cfg.socket + suffix)
                previous = lock.with_suffix(".previous")
                lock.rename(previous)
                try:
                    self._hold("runtime_directory", lambda: restore_command.restore_lease(cfg).__enter__())
                finally:
                    previous.rename(lock)
        self.assertFalse(host_fixture.Path(work).exists())

    def test_W12_restore_gate_precedes_sweeps_and_work_roots(self):
        from upms import restore_command

        put(self.switch, "disabled\n")
        for scratch in (False, True):
            with self.subTest(scratch=scratch):
                def restore():
                    with restore_command._restore_work(self.cfg, scratch):
                        self.fail("restore work crossed the gate")
                with (patch.object(restore_command, "_test_work", side_effect=AssertionError("opened test work")),
                      patch.object(restore_command, "sweep_staging", side_effect=AssertionError("swept stage")),
                      patch.object(restore_command.tempfile, "TemporaryDirectory",
                                   side_effect=AssertionError("created restore work"))):
                    self._hold("gate_b_enablement_closed", restore)

    def test_layout_unmanaged_routes_check_the_parent_even_when_the_socket_points_out(self):
        from upms import daemon, restore_command, upgrade

        self._enrolled_ledger()
        outside = self.root / "outside"
        outside.mkdir(mode=0o700)
        cfg = SimpleNamespace(**(vars(self.cfg) | {
            "data_dir": str(outside / "data"), "pg_data": str(outside / "data/pg"),
            "socket": str(outside / "s"),
        }))

        class AtLock(Exception):
            pass

        def enter(context):
            with context:
                self.fail("acquired endpoint locks")

        routes = (
            ("start", lambda: daemon.main(["--config", "fixture"])),
            ("upgrade", lambda: upgrade.upgrade(cfg)),
            ("abandon", lambda: upgrade.abandon_prepared(cfg)),
            ("direct", lambda: enter(self.entry.admit_direct(cfg, self.entry.Transaction.LAUNCH, distinct=True))),
            ("restore test", lambda: enter(restore_command._restore_work(cfg, True))),
            ("restore", lambda: enter(restore_command._restore_work(cfg, False))),
            ("restore lease", lambda: enter(restore_command.restore_lease(cfg))),
        )
        with (patch.object(daemon.config, "load", return_value=cfg), patch.object(daemon, "disable_dumps"),
              patch.object(daemon, "runtime_acquisition", side_effect=AtLock)):
            for name, operation in routes:
                with self.subTest(route=name, placement="external"), self.assertRaises(AtLock):
                    operation()

        for target in (self.live, self.live.with_name("stage"), self.live.with_name("custody"),
                       self.tree.paths.mounts / "diag"):
            target.mkdir(exist_ok=True, mode=0o700)
            parent = target / "endpoint"
            parent.mkdir(mode=0o700)
            (parent / "s").symlink_to(outside / "s")
            alias = outside / "in"
            alias.symlink_to(parent, target_is_directory=True)
            cfg.socket = str(alias / "s")
            try:
                if target.name == "diag":
                    reason = "scratch_target_unadmitted"
                    self._hold(reason, lambda: self._path_only(cfg=cfg))
                else:
                    reason = "target_allocation_unproved"
                    with self.entry.route(cfg) as (entry, enrolled_host):
                        self.assertIsNone(entry)
                        self.assertTrue(enrolled_host)
                with (patch.object(daemon.config, "load", return_value=cfg), patch.object(daemon, "disable_dumps"),
                      patch.object(daemon, "runtime_acquisition", wraps=daemon.runtime_acquisition) as acquire):
                    for name, operation in routes:
                        with self.subTest(route=name, allocation=target.name):
                            if name == "start":
                                with (patch.object(self.entry, "refusal", wraps=self.entry.refusal) as refused,
                                      redirect_stderr(StringIO()) as stderr):
                                    self.assertEqual(operation(), 3, stderr.getvalue())
                                refused.assert_any_call(reason)
                            else:
                                self._hold(reason, operation)
                            acquire.assert_not_called()
                            self.assertEqual({path.name for path in parent.iterdir()}, {"s"})
            finally:
                alias.unlink()

            # The spelling is under the allocation and its outward link
            # leads to an external device. The path rule alone must refuse.
            (parent / "out").symlink_to(outside, target_is_directory=True)
            cfg.socket = str(parent / "out/s")
            with (self.subTest(written_under=target.name),
                  patch.object(daemon.config, "load", return_value=cfg), patch.object(daemon, "disable_dumps"),
                  patch.object(daemon, "runtime_acquisition", wraps=daemon.runtime_acquisition) as acquire,
                  patch.object(self.entry, "refusal", wraps=self.entry.refusal) as refused,
                  redirect_stderr(StringIO()) as stderr):
                self.assertEqual(daemon.main(["--config", "fixture"]), 3, stderr.getvalue())
                refused.assert_any_call(reason)
                acquire.assert_not_called()
                self.assertFalse((outside / "s.cutover").exists())

    def test_W12_E01_E04_startup_refusal_precedes_sweeps_and_launch(self):
        from contextlib import redirect_stderr
        from io import StringIO
        from upms import daemon, restore_command

        for already_running in (False, True):
            with (self.subTest(running=already_running), patch.object(daemon.config, "load", return_value=self.cfg),
                  patch.object(daemon, "disable_dumps"),
                  patch.object(daemon, "_enrolled_postmaster", return_value=already_running),
                  patch.object(daemon, "pg_start", side_effect=AssertionError("started PostgreSQL")),
                  patch.object(restore_command, "sweep_staging", side_effect=AssertionError("swept stage")),
                  patch.object(restore_command, "sweep_test_jobs", side_effect=AssertionError("swept jobs")),
                  patch.object(daemon, "_run_instance", side_effect=AssertionError("attached")),
                  redirect_stderr(StringIO())):
                self.assertEqual(daemon.main(["--config", "fixture"]), 3)

    def test_W12_E02_existing_server_takes_ordinary_attach_without_legacy_sweeps(self):
        from upms import daemon, restore_command

        self._enrolled_ledger()
        with (patch.object(daemon.config, "load", return_value=self.cfg),
              patch.object(daemon, "disable_dumps"),
              patch.object(daemon, "_enrolled_postmaster", return_value=True),
              patch.object(daemon, "_run_instance", return_value=0) as attached,
              patch.object(daemon, "pg_status", side_effect=AssertionError("launched a status child")),
              patch.object(restore_command, "sweep_staging", side_effect=AssertionError("swept stage")),
              patch.object(restore_command, "sweep_test_jobs", side_effect=AssertionError("swept jobs"))):
            self.assertEqual(daemon.main(["--config", "fixture"]), 0)
        self.assertTrue(attached.call_args.kwargs["postgres_running"])

    def _owner_exclusion(self):
        return locks.acquire(self.root, actor="O", mode="exclusive", blocking=False, fixture=True)

    def test_W12_E05_E07_E20_enrolled_serving_reuses_startup_acquisitions(self):
        from concurrent.futures import Future
        from contextlib import nullcontext, redirect_stderr
        from io import BytesIO, StringIO
        from unittest.mock import Mock
        from upms import cli, daemon, restore_command, upgrade, worker

        self._enrolled_ledger()
        cfg = self.cfg
        cfg.socket = str(host_fixture.Path(cfg.socket).with_name("upmsd.sock"))
        cfg.objects = str(self.root / "objects")
        cfg.worker_conninfo = lambda: "fixture"
        disk = Mock()
        inst = SimpleNamespace(cfg=cfg, fenced=daemon.threading.Event(), committer=SimpleNamespace(disk=disk),
                               replica=None, purge=None, archives=None, restore_pending=None,
                               configuration_applied=Mock(return_value=True), require_serving=Mock(),
                               while_serving=nullcontext,
                               core_conninfo="fixture", start=Mock(), close=Mock())
        lane_worker = Mock()
        restore_args = restore_command.argparse.Namespace(
            kit=None, replica_log=None, source=None, kms=None, mirror=None, credentials_from=None)

        def attach():
            with self.assertRaises(BlockingIOError), self._owner_exclusion():
                self.fail("owner entered during attach")
            # Instance.start has path-only admissions on its committer.
            with self.entry.admit(extra=(host_fixture.Path(cfg.data_dir) / "archive-staging",)):
                pass

        inst.start.side_effect = attach

        def serve(server):
            with self._owner_exclusion():
                pass
            for suffix in (".cutover", ".lease"):
                self._hold("instance_running", lambda: acquire(cfg, suffix=suffix).__enter__())
            with patch.object(daemon, "runtime_acquisition", acquire):
                self._hold("instance_busy", lambda: upgrade.prepare_gate_b(cfg), code="unsupported_in_slice")
                self._hold("instance_running", lambda: cli._restore_job("fixture", restore_args))
                self._hold("instance_running", lambda: cli.init(
                    data_dir=cfg.data_dir, config_dir=cfg.owner_dir,
                    runtime_dir=str(host_fixture.Path(cfg.socket).parent), pg_bin="fixture"))
                with redirect_stderr(StringIO()) as diagnostics:
                    self.assertEqual(restore_command.main(cfg, ["--test"]), 1)
            self.assertIn("instance_running", diagnostics.getvalue())

            def handle(frame):
                with self.assertRaises(BlockingIOError), self._owner_exclusion():
                    self.fail("owner entered during dispatch")
                return {"result": frame["op"]}

            def call_rpc():
                return server.dispatch(SimpleNamespace(handle=handle), {"id": 1, "op": "status"})

            def in_thread(operation):
                result = Future()

                def run():
                    try:
                        result.set_result(operation())
                    except BaseException as error:
                        result.set_exception(error)

                thread = start_thread(run)
                try:
                    return result.result(timeout=60)
                finally:
                    thread.join(5)

            self.assertEqual(in_thread(call_rpc), {"result": "status"})
            with patch.object(daemon.Connection, "_admitted_hello", return_value={"transmitter": "cli"}):
                self.assertEqual(in_thread(lambda: daemon.Connection(server, None).hello({})),
                                 {"transmitter": "cli"})

            def hello_with_owner_change(_):
                put(self.switch, "disabled\n")
                return {"transmitter": "cli"}

            conn = SimpleNamespace(hello=hello_with_owner_change, transmitter_name="cli", owner=None, process=None)
            server.host_checks.has_notices.return_value = True
            stream = BytesIO()
            with patch.object(daemon.reads, "read_snapshot") as snapshot:
                in_thread(lambda: server.serve(conn, BytesIO(b'{"op":"hello"}\n'), stream))
                snapshot.assert_not_called()
            self.assertEqual(stream.getvalue().strip(), b'{"error":"unauthenticated"}')
            put(self.switch, "enabled\n")
            client = Mock()
            client.call.return_value = {"work": [{"scope": "fixture", "mode": "append"}]}
            with (patch.object(worker, "IndexClient", return_value=nullcontext(client)),
                  patch.object(worker, "Worker", return_value=lane_worker)):
                self.assertTrue(in_thread(lambda: worker._serve_lane(cfg, "ordinary")))
            lane_worker.run_scheduled.assert_called_once_with(scope="fixture", mode="append", lane="ordinary")
            with patch.object(daemon, "_start_thread") as threads:
                server.start_workers()
                threads.assert_any_call(server._expire_staging)
                threads.assert_any_call(server._expire_staging, True)
                server.restore_opened({"state": "open"})
            inst.configuration_applied.assert_called()
            inst.require_serving.reset_mock()               # each answer checked the session too
            with patch.object(server, "_stop", Mock(wait=Mock(side_effect=(False, True)))):
                self.assertIsNone(in_thread(server._watch_serving))
            inst.require_serving.assert_called_once_with(registry=False)

        start_thread = daemon._start_thread
        acquire = daemon.runtime_acquisition
        with (patch.object(daemon.config, "load", return_value=cfg),
              patch.object(daemon, "runtime_acquisition", wraps=acquire) as startup_acquire,
              patch.object(daemon, "disable_dumps"),
              patch.object(daemon, "_enrolled_postmaster", return_value=True),
              patch.object(daemon, "Instance", return_value=inst),
              patch.object(daemon.Daemon, "bind", autospec=True),
              patch.object(daemon.Daemon, "serve_forever", autospec=True, side_effect=serve),
              patch.object(daemon.hostcheck, "HostChecks"), patch("signal.signal"),
              patch.object(restore_command, "sweep_staging", side_effect=AssertionError("legacy sweep")),
              patch.object(self.entry, "observe_inventory", wraps=self.entry.observe_inventory) as inventory):
            self.assertEqual(daemon.main(["--config", "fixture"]), 0)
        self.assertEqual([call.kwargs.get("suffix", ".lease") for call in startup_acquire.call_args_list],
                         [".cutover", ".lease"])
        self.assertGreaterEqual(inventory.call_count, 16)
        cutover, lease = inventory.call_args_list[0].args[3:5]
        for call in inventory.call_args_list:
            self.assertIs(call.args[3], cutover)
            self.assertIs(call.args[4], lease)
        with (self._owner_exclusion(), daemon.runtime_acquisition(cfg, suffix=".cutover"),
              daemon.runtime_acquisition(cfg)):
            pass

    def test_W12_legacy_daemon_lifecycle_is_held_only_during_use(self):
        from unittest.mock import Mock
        from upms import daemon

        self._line(None)
        cfg = self.cfg
        inst = Mock(cfg=cfg, fenced=daemon.threading.Event())

        acquire = daemon.runtime_acquisition

        def acquire_after_route(cfg, **kwargs):
            with self._owner_exclusion():
                return acquire(cfg, **kwargs)

        def serve(server):
            with self._owner_exclusion(), acquire(cfg, suffix=".cutover"):
                pass
            self._hold("instance_running", lambda: acquire(cfg).__enter__())

            def handle(_):
                with self.assertRaises(BlockingIOError), self._owner_exclusion():
                    self.fail("owner entered during dispatch")
                return {"result": "admitted"}

            result = server.dispatch(SimpleNamespace(handle=handle), {"id": 1, "op": "status"})
            self.assertEqual(result, {"result": "admitted"})
            with self._owner_exclusion():
                pass

        with (patch.object(daemon.config, "load", return_value=cfg), patch.object(daemon, "disable_dumps"),
              patch.object(daemon, "runtime_acquisition", side_effect=acquire_after_route) as startup_acquire,
              patch.object(daemon, "_service_cluster_running", return_value=True),
              patch.object(daemon, "Instance", return_value=inst), patch.object(daemon.hostcheck, "HostChecks"),
              patch.object(daemon.Daemon, "bind", autospec=True), patch("signal.signal"),
              patch.object(daemon.Daemon, "serve_forever", autospec=True, side_effect=serve)):
            self.assertEqual(daemon.main(["--config", "fixture"]), 0)
        self.assertEqual([call.kwargs.get("suffix", ".lease") for call in startup_acquire.call_args_list],
                         [".cutover", ".lease"])

    def test_W12_direct_enrolled_processes_take_both_endpoint_locks(self):
        from upms import cli, daemon, restore_command, upgrade

        self._enrolled_ledger()
        cfg = self.cfg
        cfg.socket = str(host_fixture.Path(cfg.socket).with_name("upmsd.sock"))
        args = SimpleNamespace(kit=None, replica_log=None, source=None, kms=None, mirror=None, credentials_from=None)

        def init(runtime):
            return cli.init(data_dir=cfg.data_dir, config_dir=cfg.owner_dir, runtime_dir=str(runtime),
                            pg_bin="fixture")

        def child_restore():
            with restore_command._restore_work(cfg, True):
                self.fail("restore reached its work directory")

        with (patch.object(cli.config, "load", return_value=cfg),
              patch.object(cli, "_spawn_restore_job", side_effect=AssertionError("spawned restore")),
              patch.object(cli, "_initialize", side_effect=AssertionError("initialized instance")),
              daemon.runtime_acquisition(cfg)):
            for reason, code, direct in (
                ("instance_busy", "unsupported_in_slice", lambda: upgrade.prepare_gate_b(cfg)),
                ("instance_running", "restore_incomplete", lambda: cli._restore_job("fixture", args)),
                ("instance_running", "restore_incomplete", child_restore),
                ("instance_running", "restore_incomplete", lambda: init(host_fixture.Path(cfg.socket).parent)),
            ):
                with patch.object(daemon, "runtime_acquisition", wraps=daemon.runtime_acquisition) as acquire:
                    self._hold(reason, direct, code=code)
                self.assertEqual([call.kwargs.get("suffix", ".lease") for call in acquire.call_args_list],
                                 [".cutover", ".lease"])
                # Acquiring cutover succeeded and was unwound when the lease refused.
                with daemon.runtime_acquisition(cfg, suffix=".cutover"):
                    pass
        missing = self.root / "fresh-runtime"
        self._hold("protected_transaction_held_by_b0d", lambda: init(missing))
        self.assertFalse(missing.exists())

    def test_RPC_only_cli_uses_daemon_admission(self):
        from contextlib import nullcontext, redirect_stdout
        from io import StringIO
        from unittest.mock import Mock
        from upms import cli

        client = Mock(hello={})
        client.call.return_value = {"state": "serving"}
        with (patch.object(cli.config, "load", return_value=self.cfg), patch.object(cli, "disable_dumps"),
              patch.object(cli, "_client", return_value=nullcontext(client)), redirect_stdout(StringIO()) as out,
              patch.object(self.entry, "admit", side_effect=AssertionError("CLI attempted local admission"))):
            self.assertEqual(cli.main(["--config", str(self.root / "fixture.toml"), "status"]), 0)
        self.assertIn('"state": "serving"', out.getvalue())
        client.call.assert_called_once_with("status")

    def test_W12_enrolled_ordinary_requires_held_tokens_and_exact_live_directory(self):
        from upms import daemon

        self._enrolled_ledger()
        with (daemon.runtime_acquisition(self.cfg, suffix=".cutover") as cutover,
              daemon.runtime_acquisition(self.cfg) as lease):
            tokens = cutover, lease
            with patch.object(host, "observe_readiness", wraps=host.observe_readiness) as readiness:
                with self.entry.admit(self.cfg, endpoint_locks=tokens):
                    pass
            print(f"F-SR-04 ordinary readiness observations={readiness.call_count}")
            different = self.live.with_name("stage")
            self.assertEqual(different.stat().st_dev, self.live.stat().st_dev)
            cfg = SimpleNamespace(**(vars(self.cfg) | {"pg_data": str(different)}))

            def ordinary():
                with self.entry.admit(cfg, endpoint_locks=tokens):
                    self.fail("ordinary use reached a different directory on the instance filesystem")

            self._hold("target_allocation_unproved", ordinary)
        self._hold("target_allocation_unproved", lambda: self._ordinary(endpoint_locks=tokens))

    def test_W12_retirement_request_holds_before_ordinary_effect(self):
        from upms import daemon

        self._enrolled_ledger()
        requests = self.root / ".local/state/upms/retire-requests"
        requests.mkdir(parents=True, mode=0o700)
        request = put(requests / "candidate.tsv", "fixture\n")
        with (daemon.runtime_acquisition(self.cfg, suffix=".cutover") as cutover,
              daemon.runtime_acquisition(self.cfg) as lease):
            self._hold("protected_transaction_held_by_b0d", lambda: self._ordinary(endpoint_locks=(cutover, lease)))
        self.assertEqual(request.read_text(), "fixture\n")

    def test_W12_E10_archive_busy_fresh_target_holds_before_stop_live(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from upms import daemon, restore_command

        data = self.root / "fresh"
        cfg = SimpleNamespace(**(vars(self.cfg) | {"data_dir": str(data), "pg_data": str(data / "pg")}))
        args = SimpleNamespace(test=False, archive="fixture")
        source = SimpleNamespace(manifest={"tenant_id": cfg.tenant, "archive_id": "fixture", "cut": 0,
                                          "cut_at": "2026-12-18T00:00:00+00:00",
                                          "created_at": "2026-12-18T00:00:00+00:00"})
        self.assertFalse(data.exists())
        with (daemon.runtime_acquisition(cfg),
              patch.object(restore_command, "_read_kit", return_value=object()),
              patch.object(restore_command, "_archive_source", return_value=source),
              patch.object(restore_command, "_approved", return_value=True),
              patch.object(restore_command, "_stop_live", side_effect=AssertionError("stopped live")),
              redirect_stdout(StringIO())):
            self._hold("distinct_target_unproved", lambda: restore_command._run_archive(
                cfg, args, self.root, lambda _: None))
        self.assertFalse(data.exists())

    def test_enrolled_postmaster_requires_pidfile_socket_and_cwd(self):
        import subprocess
        import sys
        from upms import daemon

        pg = self.live / "pg"
        path = pg / "postmaster.pid"
        self.assertFalse(daemon._enrolled_postmaster(self.cfg))
        child = subprocess.Popen([sys.executable, "-c", "import sys; sys.stdin.read()"],
                                 cwd=pg, stdin=subprocess.PIPE)
        try:
            socket_dir = self.cfg.pg_socket_dir

            def contents(pid, socket=socket_dir):
                return f"{pid}\n{pg}\n0\n5432\n{socket}\n"

            for reason, pid, socket in (("stale PID", 2**31 - 1, socket_dir),
                                        ("wrong socket", child.pid, socket_dir + "-other"),
                                        ("wrong cwd", os.getpid(), socket_dir)):
                with self.subTest(reason=reason):
                    put(path, contents(pid, socket))
                    self._hold("target_allocation_unproved", lambda: daemon._enrolled_postmaster(self.cfg))
            put(path, contents(child.pid))
            self.assertTrue(daemon._enrolled_postmaster(self.cfg))
            path.rename(path.with_name("pid-target"))
            path.symlink_to("pid-target")
            self._hold("target_allocation_unproved", lambda: daemon._enrolled_postmaster(self.cfg))
        finally:
            child.communicate(timeout=5)

    def test_W12_refused_final_archive_still_closes_and_aborts(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Event, Lock
        from unittest.mock import Mock
        from upms import archive_ops, daemon

        self._enrolled_ledger()
        archives = archive_ops.ArchiveOperations.__new__(archive_ops.ArchiveOperations)
        archives.instance = SimpleNamespace(cfg=self.cfg)
        archives.closing = Event()
        archives.cancelled = Event()
        archives.transfer = Mock()
        archives.busy = Lock()
        archives.writer = Mock()
        archives.log = Mock()
        archives._record_timeout = Mock(side_effect=AssertionError("recorded timeout without admission"))
        seen = []
        admit = self.entry.admit

        def observe(cfg, transaction, **scope):
            seen.append(self.entry.endpoint_locks_for(cfg))
            return admit(cfg, transaction, **scope)

        with (daemon.runtime_acquisition(self.cfg, suffix=".cutover") as cutover,
              daemon.runtime_acquisition(self.cfg) as lease,
              self.entry.endpoint_scope(self.cfg, (cutover, lease))):
            with patch.object(self.entry, "admit", side_effect=observe):
                archives.orderly_shutdown(timeout=3)
            self.assertEqual(seen, [(cutover, lease)])
            self._hold("protected_transaction_held_by_b0d", lambda: archives.orderly_shutdown(timeout=0))
        with ThreadPoolExecutor(max_workers=1) as worker, self._owner_exclusion():
            worker.submit(archives.orderly_shutdown, timeout=1).result(timeout=3)
            self._hold("target_allocation_unproved",
                       lambda: worker.submit(archives.orderly_shutdown, timeout=0).result(timeout=3))
        self.assertTrue(archives.closing.is_set())
        self.assertTrue(archives.cancelled.is_set())
        self.assertGreaterEqual(archives.transfer.abort.call_count, 4)
        archives.writer.assert_not_called()
        archives._record_timeout.assert_not_called()
        self.assertEqual(archives.log.call_count, 2)
        archives.log.assert_called_with("shutdown_archive", kind="UpmsError")

    def test_W12_disk_monitor_retries_until_admitted(self):
        from unittest.mock import Mock
        from upms import daemon

        self._enrolled_ledger()
        put(self.switch, "disabled\n")
        disk = Mock()
        disk.status.return_value = {"state": "available"}
        stop = Mock()
        stop.is_set.side_effect = (False, False, True)

        def wait(_):
            if stop.wait.call_count == 1:
                disk.refresh.assert_not_called()
                put(self.switch, "enabled\n")

        stop.wait.side_effect = wait
        inst = SimpleNamespace(cfg=self.cfg, committer=SimpleNamespace(disk=disk))
        with (daemon.runtime_acquisition(self.cfg, suffix=".cutover") as cutover,
              daemon.runtime_acquisition(self.cfg) as lease,
              self.entry.endpoint_scope(self.cfg, (cutover, lease)), patch.object(daemon, "_log") as log):
            daemon.Daemon._monitor_disk(SimpleNamespace(instance=inst, _stop=stop))
        disk.refresh.assert_called_once_with()
        log.assert_any_call("disk_refresh_retry", kind="UpmsError")
        self.assertEqual(stop.wait.call_count, 2)

    def test_W12_early_admission_keeps_effects_out_of_real_entries(self):
        from upms import archive, archive_ops, backup, backup_worker, cli, daemon, deletion, keys, physical_restore
        from upms import purge, replica_backup, restore_command, upgrade_capture
        from upms.ids import new_id

        put(self.switch, "disabled\n")
        def first_effect(*args, **kwargs):
            self.fail("entry reached its first effect before admission")

        data_dir = self.tree.paths.mounts.parent
        pg_data = data_dir / "pg"
        pg_data.symlink_to(self.live, target_is_directory=True)
        cfg = SimpleNamespace(**(vars(self.cfg) | {"data_dir": str(data_dir), "pg_data": str(pg_data),
                                                   "pg_bin": "fixture", "allocation_bytes": None}))
        committer = SimpleNamespace(data_dir=cfg.data_dir, tenant_id="fixture", kms=object(),
                                    conninfo="fixture", internal=first_effect)
        ops = SimpleNamespace(committer=committer)
        inst = SimpleNamespace(cfg=cfg, replica=SimpleNamespace(startup_replay=False, gated=False),
                               logged=ops, kms=committer.kms, store=object(), _log_key=b"fixture")
        archives = archive_ops.ArchiveOperations.__new__(archive_ops.ArchiveOperations)
        archives.instance = inst
        archives.closing = SimpleNamespace(is_set=lambda: False)
        archives.busy = SimpleNamespace(acquire=lambda **_: self.fail("archive dispatch crossed the gate"))
        archives.deadline, archives.kept_results = None, {}
        archives.principal = "fixture"
        archives.hook = first_effect
        writer = archives.writer(controlled=False)
        archives.writer = first_effect
        writer.copies = first_effect
        writer.locked = first_effect
        target_path = self.root / "archive-destination"
        target_path.mkdir()
        target = backup.LocalTarget("fixture", str(target_path))
        target.names = first_effect
        txn = SimpleNamespace(_committer=committer, tenant_id=committer.tenant_id, conn=object())
        controller = purge.Controller.__new__(purge.Controller)
        controller.committer = committer
        repository = SimpleNamespace(_tick=first_effect, _record_failure=lambda error: None)
        service = SimpleNamespace(instance=inst, recheck_configuration=first_effect)
        attempt = new_id()
        capture_record = {"attempt": attempt, "image": f"upgrade-{attempt}.upmsimg", "phase": "prepared",
                          "cluster": {}}
        restore_args = SimpleNamespace(kit=None, replica_log=None, source=None, kms=None, mirror=None,
                                       credentials_from=None, test=True, action="test", archive=None,
                                       recovery_key=None, reason=None, physical_id=None, fault_class=None)
        calls = (
            ("E05 reconnect", lambda: daemon.Daemon.restore_opened(SimpleNamespace(instance=inst), {"state": "open"})),
            ("E08–E09 E13–E15 restore", lambda: restore_command._restore_work(cfg, False).__enter__()),
            ("E11 E34 child", lambda: restore_command._restore_work(cfg, True).__enter__()),
            ("E03 stage sweep", lambda: restore_command.sweep_staging(cfg)),
            ("E04 E12 test sweep", lambda: restore_command.sweep_test_jobs(cfg)),
            ("E16 retire sweep", lambda: restore_command.cleanup_retired(cfg)),
            ("E17 archive run", archives.run),
            ("E17 archive reconcile", lambda: archives.reconcile("owner", "restore", [], True)),
            ("E18 archive tick", archives.tick),
            ("E18 E31 inventory", archives.inventory),
            ("E19 replica tick", lambda: replica_backup.Repository.tick(repository, inst)),
            ("E20 worker startup", lambda: daemon.Daemon.start_workers(service)),
            ("E21 deletion finish", lambda: deletion.finish(ops, "fixture")),
            ("E21 purge", controller.tick),
            ("E22 key rotation", lambda: keys.rotate_scope_key(committer, "fixture")),
            ("E22 key destruction", lambda: keys.destroy_scope_key(committer, "fixture")),
            ("E22 wrapper cleanup", lambda: keys.reclaim_scope_wrappers(committer)),
            ("E22 due rotation", archives.rotate_due),
            ("E24 capture", lambda: upgrade_capture.capture_prepared(
                SimpleNamespace(cfg=cfg, capture_cluster_identity=first_effect), capture_record, anchor=None,
                selected=SimpleNamespace(file_binding=None), archive_name="", store=None,
                reader=None, kit=None, attested_source_build="", maximum_bytes=0, hit=None)),
            ("E24 verification", lambda: upgrade_capture.verify_prepared(
                cfg, {}, None, kit=None, scratch=None, stage=None, anchor=None, selected=None,
                archive_name="", stage_keys="", stage_store=None, maximum_bytes=0)),
            ("E30 physical restore", lambda: physical_restore.run(cfg, None, None, None)),
            ("E32 disable markers", archives.publish_disable_markers),
            ("E33 direct archive recovery", lambda: writer.recover({"target_id": "fixture"}, None)),
            ("E34 restore parent", lambda: cli._restore_job("fixture", restore_args)),
        )
        private = Path(cfg.owner_dir) / "backup"
        private.mkdir(parents=True)
        self.assertFalse(private.resolve().is_relative_to(self.tree.paths.mounts))
        transfer_cfg = SimpleNamespace(**(vars(cfg) | {"data_dir": str(self.live), "pg_data": str(self.live / "pg")}))
        transfer_archive = archive_ops.ArchiveOperations.__new__(archive_ops.ArchiveOperations)
        transfer_archive.instance = SimpleNamespace(cfg=transfer_cfg)
        added = (
            ("E19 transfer parent", "protected_transaction_held_by_b0d",
             lambda: transfer_archive._transfer(-1).__enter__()),
            ("E22 complete destructions", "recovery_copy_namespace_exclusion_unproved",
             lambda: keys.complete_destructions(committer)),
            ("E22 destroy retired", "recovery_copy_namespace_exclusion_unproved",
             lambda: keys.destroy_retired(txn)),
            ("E33 remove claimed", "recovery_copy_namespace_exclusion_unproved",
             lambda: writer._remove_claimed({"claimed": []}, target, reason="fixture", attempt=None)),
            ("E17 writer run", "protected_transaction_held_by_b0d", writer.run),
        )
        with (patch.object(cli.config, "load", return_value=cfg),
              patch.object(cli.subprocess, "run", side_effect=AssertionError("restore child spawned")),
              patch.object(backup_worker, "_start", side_effect=first_effect),
              patch.object(archive, "pinned", side_effect=first_effect),
              patch.object(daemon.psycopg, "connect", side_effect=first_effect)):
            for name, operation in calls:
                with self.subTest(entry=name):
                    self._hold("gate_b_enablement_closed", operation)
            for state in ("disabled", "enabled"):
                put(self.switch, state + "\n")
                for name, reason, operation in added:
                    with self.subTest(entry=name, switch=state):
                        self._hold("gate_b_enablement_closed" if state == "disabled" else reason, operation)

    def test_W12_RPC_refusal_precedes_dispatch_credentials_and_handlers(self):
        from upms import daemon
        from threading import Lock

        put(self.switch, "disabled\n")
        holder = SimpleNamespace(instance=SimpleNamespace(cfg=self.cfg, fenced=SimpleNamespace(is_set=lambda: False)),
                                 _admission=Lock(), _quiescing=False, _active_requests=0)
        conn = SimpleNamespace(handle=lambda _: self.fail("dispatched before admission"), _agent_accounts=lambda op: False)
        for op in ("restore_acknowledge", "restore_attest_continuity", "restore_resolve", "restore_review",
                   "restore_repair_payloads", "restore_prepare_live", "backup_status", "backup_inventory",
                   "backup_kit", "backup_config_set", "backup_run", "backup_reconcile", "cancel_deletion",
                   "delete_confirm", "deletion_status", "deletion_attest", "scope_key_rotate"):
            with self.subTest(op=op):
                result = daemon.Daemon.dispatch(holder, conn, {"id": 1, "op": op, "args": {}})
                self.assertEqual(result.get("reason"), "gate_b_enablement_closed")
                self.assertEqual(holder._active_requests, 0)

    def test_W12_E19_direct_transfer_refuses_unclassifiable_private_directory(self):
        from upms import backup_worker

        data_dir = self.root / "unmanaged"
        (data_dir / "pg").mkdir(parents=True)
        with (patch.object(backup_worker, "_run", side_effect=AssertionError("used inherited descriptors before gate")),
              redirect_stderr(StringIO()) as stderr):
            self.assertEqual(backup_worker.main(["--socket-fd", "9", "--lock-fd", "10", "--tenant", "tenant-a",
                "--config", str(self.root / "missing/rclone.conf"), "--rclone", "fixture",
                "--data-dir", str(data_dir), "--subject", backup_worker._subject(data_dir)]), 3)
        self.assertEqual(stderr.getvalue().strip(), "upms-backup: refused target_allocation_unproved")

    def test_E19_direct_and_aliased_subjects_refuse_before_both_effects(self):
        from upms import archive, backup_worker

        private = Path(self.cfg.owner_dir) / "backup"
        private.mkdir(parents=True)
        location = str(private / "rclone.conf")
        put(self.switch, "disabled\n")
        # Model another name for the allocation device. Both configured PGDATA
        # names and the resolved PGDATA are off-allocation in this case.
        data_dir = self.root / "alternate-mount"
        data_dir.mkdir()
        pg_data = self.root / "unmanaged-pg"
        pg_data.mkdir()
        (data_dir / "pg").symlink_to(pg_data, target_is_directory=True)
        alias = self.root / "alias"
        alias.symlink_to(data_dir, target_is_directory=True)
        descriptor_stat = host._descriptor_stat

        def observe(fd):
            if os.path.samefile(f"/proc/self/fd/{fd}", data_dir):
                return SimpleNamespace(st_dev=os.makedev(253, host.ALLOCATIONS.index("instance")))
            return descriptor_stat(fd)

        archive_id = archive.new_archive_id()
        archive_name = archive.archive_name(self.cfg.tenant, datetime.now(timezone.utc), archive_id)
        residue = put(data_dir / "archive-staging" / archive_id / archive_name,
                      "builder work-directory residue")
        prospective = self.live / "not-created"
        unresolved = self.root / "unresolved"
        unresolved.symlink_to(unresolved)
        args = ["--socket-fd", "9", "--lock-fd", "10", "--tenant", self.cfg.tenant,
                "--config", location, "--rclone", "fixture"]
        bound = backup_worker._subject(data_dir)
        prospective_subject = backup_worker._subject(prospective)
        effect = AssertionError("E19 crossed its first effect")
        with (patch.object(host, "_descriptor_stat", side_effect=observe),
              patch.object(backup_worker, "_start", side_effect=effect) as start,
              patch.object(backup_worker, "_run", side_effect=effect) as run):
            for directory, subject, expected in (
                (data_dir, bound, "gate_b_enablement_closed"),
                (alias, bound, "gate_b_enablement_closed"),
                (prospective, prospective_subject, "target_allocation_unproved"),
                (unresolved, "unused", "target_allocation_unproved"),
                ("relative", "unused", "target_allocation_unproved"),
                (None, "unused", "target_allocation_unproved"),
            ):
                with self.subTest(data_dir=directory):
                    self._hold(expected, lambda: backup_worker.start(
                        location, self.cfg.tenant, nullcontext(-1), data_dir=directory).__enter__())
                    if directory is None:
                        with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as missing:
                            backup_worker.main([*args, "--subject", "unused"])
                        self.assertEqual(missing.exception.code, 2)
                        continue
                    with redirect_stderr(StringIO()) as stderr:
                        self.assertEqual(backup_worker.main(
                            [*args, "--data-dir", str(directory), "--subject", subject]), 3)
                    self.assertEqual(stderr.getvalue().strip(), f"upms-backup: refused {expected}")
            start.assert_not_called()
            run.assert_not_called()
        self.assertFalse(prospective.exists())
        self.assertEqual(residue.read_text(), "builder work-directory residue")

    def test_E19_child_rechecks_the_parent_subject_from_its_arguments(self):
        from upms import backup_worker

        private = Path(self.cfg.owner_dir) / "backup"
        private.mkdir(parents=True)
        data_dir = self.root / "parent-data"
        (data_dir / "pg").mkdir(parents=True)
        other = self.root / "other-data"
        (other / "pg").mkdir(parents=True)
        alias = self.root / "same-data"
        alias.symlink_to(data_dir, target_is_directory=True)
        location = str(private / "rclone.conf")
        with patch.object(backup_worker.subprocess, "Popen", side_effect=OSError) as spawn:
            self._hold("target_unavailable", lambda: backup_worker.start(
                location, self.cfg.tenant, nullcontext(-1), data_dir=data_dir).__enter__())
        spawn.assert_called_once()
        args = spawn.call_args.args[0][4:]
        dir_index = args.index("--data-dir") + 1
        self.assertEqual(Path(args[dir_index]), data_dir)
        with patch.object(backup_worker, "_run", return_value=0) as run:
            args[dir_index] = str(alias)
            self.assertEqual(backup_worker.main(args), 0)
            args[dir_index] = str(other)
            with redirect_stderr(StringIO()) as different:
                self.assertEqual(backup_worker.main(args), 3)
            # The data-directory identity still agrees, but PGDATA was replaced.
            args[dir_index] = str(data_dir)
            (data_dir / "pg").rename(data_dir / "old-pg")
            (data_dir / "pg").symlink_to(other / "pg", target_is_directory=True)
            with redirect_stderr(StringIO()) as replaced:
                self.assertEqual(backup_worker.main(args), 3)
            run.assert_called_once()
        for stderr in (different, replaced):
            self.assertEqual(stderr.getvalue().strip(), "upms-backup: refused target_allocation_unproved")

    def test_E24_reconciliation_result_has_no_legacy_restart_prefix(self):
        from upms import upgrade

        self._hold("readiness_unproved", lambda: upgrade._require_no_capture_retry(
            adapter.Reconciliation(model.Outcome.HOLD, "readiness_unproved")))
        self._hold("protected_transaction_held_by_b0d", lambda: upgrade._require_no_capture_retry(
            adapter.Reconciliation(model.Outcome.PROCEED, "settled_protocol_state")))
        upgrade._require_no_capture_retry({"phase": "prepared"})
        source = SimpleNamespace(cfg=self.cfg, require_target=lambda _: None,
                                 _control_field=lambda *_: self.fail("started a status child"))
        self._hold("protected_transaction_held_by_b0d",
                   lambda: upgrade.checked_intent(self.cfg, {}, registration=object(), source=source))

    def test_W12_E06_E07_worker_launch_and_running_lanes_refuse_before_guard_or_dispatch(self):
        from upms import worker

        put(self.switch, "disabled\n")
        self.cfg.objects = str(self.root / "objects")
        self.cfg.worker_conninfo = lambda: "fixture"
        with (patch.object(worker, "disable_dumps"), patch.object(worker.config, "load", return_value=self.cfg),
              patch.object(worker, "Guard", side_effect=AssertionError("opened worker guard")),
              patch.object(worker, "IndexClient", side_effect=AssertionError("opened worker RPC")) as client):
            for flags in ([], ["--once"]):
                self.assertEqual(worker.main(["--config", "fixture", *flags]), 3)
            for lane in ("ordinary", "sweep"):
                self.assertFalse(worker._serve_lane(self.cfg, lane))
            client.assert_not_called()
            self.assertFalse(host_fixture.Path(self.cfg.objects).exists())

    def test_W12_E07_queued_worker_rechecks_before_use(self):
        from contextlib import nullcontext
        from unittest.mock import Mock
        from upms import worker

        self._line(None)
        put(self.switch, "disabled\n")
        self.cfg.objects = str(self.root / "objects")
        self.cfg.worker_conninfo = lambda: "fixture"

        def schedule(*args, **kwargs):
            # Supplied state change between dispatch and use. This is a
            # classification control without an owner publication history.
            self._line("active")
            return {"work": [{"fixture": 1}]}

        actual = Mock()
        with (patch.object(worker, "Worker", return_value=actual),
              patch.object(worker, "IndexClient", return_value=nullcontext(SimpleNamespace(call=schedule)))):
            self.assertFalse(worker._serve_lane(self.cfg, "sweep"))
        actual.run_scheduled.assert_not_called()

    def test_W12_E05_E20_watchdog_and_maintenance_ticks_recheck_before_use(self):
        from contextlib import ExitStack
        from unittest.mock import Mock
        from upms import daemon, deferred_language, referents

        put(self.switch, "disabled\n")
        inst = SimpleNamespace(cfg=self.cfg, fenced=Mock(is_set=Mock(return_value=False)),
                               require_serving=Mock(), retry_replica=Mock(), _record_mirror=Mock(),
                               recheck_repairs=Mock(), replica=SimpleNamespace(
                                   startup_replay=False, gated=False, mirror_failure=None, backups=Mock()), index_jobs=Mock(),
                               committer=SimpleNamespace(
                                   disk=SimpleNamespace(refresh=Mock(), status=Mock(return_value={"state": "available"})),
                                   label_model=object()),
                               failpoints=Mock(), index_outbox=Mock(), projection=Mock(),
                               core_conninfo="fixture", store=Mock(), logged=Mock())
        holder = SimpleNamespace(instance=inst, WATCH_SECONDS=1, shutdown=Mock(), configured=lambda: True,
                                 processing=Mock())
        with ExitStack() as effects:
            probes = tuple(effects.enter_context(patch.object(owner, name)) for owner, name in (
                (deferred_language, "run_once"), (daemon.capture, "expire_uncommitted"),
                (daemon.lifecycle, "expire_stages"), (referents, "backfill"), (daemon.psycopg, "connect"),
                (daemon.label_index, "run_once")))
            for method in (daemon.Daemon._watch_serving, daemon.Daemon._detect_deferred_languages,
                           daemon.Daemon._monitor_disk, daemon.Daemon._purge_deletions,
                           daemon.Daemon._refresh_segments, daemon.Daemon._project_hubs,
                           daemon.Daemon._expire_staging, lambda held: daemon.Daemon._expire_staging(held, True),
                           daemon.Daemon._retry_replica,
                           daemon.Daemon._replica_backups):
                holder._stop = Mock(wait=Mock(side_effect=(False, True)),
                                    is_set=Mock(side_effect=(False, True)))
                method(holder)
            self._hold("gate_b_enablement_closed", lambda: daemon.Daemon._embed_labels_once(holder))
            for probe in (*probes, inst.require_serving, inst.retry_replica, inst.replica.backups.tick,
                          inst.recheck_repairs, inst.index_jobs.refresh_segments, inst.committer.disk.refresh,
                          inst.index_outbox.drain_ready, inst.projection.run):
                probe.assert_not_called()
        holder.shutdown.assert_called_once()

    def test_W12_E12_cleanup_refuses_and_retains_the_job(self):
        from tests.test_daemon import make_config
        from upms import config, restore_command

        put(self.switch, "disabled\n")
        root = restore_command._test_root(self.live)
        job = root / "job-candidate"
        job.mkdir(parents=True)
        retained = put(job / "retained", "fixture")
        # The disabled entry refuses before it can use this service endpoint.
        with patch.object(config, "SOCKET_PATH_MAX", config.SOCKET_PATH_MAX + len(os.fsencode(self.root))):
            cfg = replace(make_config(str(self.root), "fixture"), data_dir=str(self.live))
        with patch.object(restore_command.shutil, "rmtree", side_effect=AssertionError("removed before admission")):
            self._hold("gate_b_enablement_closed", lambda: restore_command._remove_stage(
                cfg, job, cluster_dir=job / "data"))
        self.assertEqual(retained.read_text(), "fixture")

    def test_no_public_switch_override(self):
        from contextlib import redirect_stderr
        from io import StringIO
        from upms import cli, daemon, worker

        with redirect_stderr(StringIO()):
            for main, args in ((cli.main, ["upgrade", "--enroll"]),
                               (daemon.main, ["--config", "fixture"]),
                               (worker.main, ["--config", "fixture"])):
                with self.subTest(main=main.__module__), self.assertRaises(SystemExit) as caught:
                    main([*args, "--gate-b-enable"])
                self.assertEqual(caught.exception.code, 2)

    def test_W12_paths_on_same_filesystem_and_aliases_cannot_take_legacy_route(self):
        cfg = self.cfg
        self._line(None)
        with self.entry.admit(cfg) as enrolled:
            self.assertFalse(enrolled)
        self._line("active")
        put(self.switch, "disabled\n")
        alias = self.root / "lookup"
        alias.symlink_to(self.live, target_is_directory=True)
        outside = self.root / "alternate"
        outside.mkdir()
        template = vars(cfg) | {"pg_data": str(outside / "pg")}

        def admit(target):
            with self.entry.admit(SimpleNamespace(**(template | {"data_dir": str(target)}))):
                self.fail("an allocation alias took the legacy route")

        self._hold("gate_b_enablement_closed", lambda: admit(alias))
        stat_descriptor = host._descriptor_stat.side_effect

        def same_device(fd):
            info = stat_descriptor(fd)
            if os.readlink(f"/proc/self/fd/{fd}") == str(outside):
                return SimpleNamespace(st_dev=os.makedev(253, 0))
            return info

        with patch.object(host, "_descriptor_stat", side_effect=same_device):
            self._hold("gate_b_enablement_closed", lambda: admit(outside))

    def test_missing_owner_line_with_surviving_ledger_is_not_legacy(self):
        self._line(None)
        self._enrolled_ledger()
        self._hold("owner_enrollment_line_missing", self._ordinary)

    def _unenrolled(self, *, lifecycle=True):
        """C1 before enrollment, with every scratch allocation still mounted."""
        self._line(None)
        if not lifecycle:
            for path in (self.tree.lock_path, self.tree.manifest_path):
                path.unlink(missing_ok=True)

    def _with(self, **fields):
        return SimpleNamespace(**(vars(self.cfg) | fields))

    def _on_device(self, directory, name):
        """Give an alternate view of an allocation that allocation's device."""
        native = host._descriptor_stat.side_effect

        def observe(fd):
            if Path(os.readlink(f"/proc/self/fd/{fd}")).is_relative_to(directory):
                return SimpleNamespace(st_dev=os.makedev(253, host.ALLOCATIONS.index(name)))
            return native(fd)

        return patch.object(host, "_descriptor_stat", side_effect=observe)

    def _placements(self):
        """Yield each way for a fresh directory to be on scratch, from a passing control."""
        slot = self.tree.paths.mounts / "verify"
        outside = self.root / "placed"
        outside.mkdir()
        yield "below a slot", slot, nullcontext()
        link = self.root / "to-scratch"
        link.symlink_to(slot, target_is_directory=True)
        yield "link to a slot", link, nullcontext()
        dangling = self.root / "to-prospective"
        dangling.symlink_to(slot / "prospective", target_is_directory=True)
        yield "link to a name to create", dangling, nullcontext()
        (slot / "outward").symlink_to(outside, target_is_directory=True)
        yield "link below a slot", slot / "outward", nullcontext()
        yield "alternate view", outside, self._on_device(outside, "decompress")
        rows = self.tree.mountinfo.read_text()
        slot = self.tree.paths.mounts / "diag"
        slot.rmdir()
        put(self.tree.mountinfo, "")
        try:
            yield "unmounted slot", slot, nullcontext()
            link.unlink()
            link.symlink_to(slot, target_is_directory=True)
            yield "link to an unmounted slot", link, nullcontext()
        finally:
            slot.mkdir()
            put(self.tree.mountinfo, rows)

    def _start_daemon(self, cfg, *args):
        from upms import daemon, restore_command

        with (patch.object(daemon.config, "load", return_value=cfg), patch.object(daemon, "disable_dumps"),
              patch.object(daemon, "_service_cluster_running", return_value=True),
              patch.object(daemon, "_run_instance", return_value=0) as run,
              patch.object(restore_command, "sweep_staging"), patch.object(restore_command, "sweep_test_jobs"),
              patch.object(daemon, "runtime_acquisition", wraps=daemon.runtime_acquisition) as acquire,
              patch.object(self.entry, "refusal", wraps=self.entry.refusal) as refused,
              redirect_stderr(StringIO())):
            status = daemon.main(["--config", "fixture", *args])
        return status, [call.args[0] for call in refused.call_args_list], acquire.call_count, run.call_count

    def test_layout_unenrolled_daemon_keeps_instance_slot_endpoint(self):
        self._unenrolled()
        parent = self.tree.paths.mounts / "instance" / "runtime"
        self.assertEqual(self._start_daemon(self._with(socket=str(parent / "upms.sock"))), (0, [], 2, 1))
        self.assertEqual({path.name for path in parent.iterdir()}, {"upms.sock.cutover", "upms.sock.lease"})

    def test_layout_full_endpoint_check_still_probes_paths_without_devices(self):
        with (patch.object(self.entry, "_mounted_devices", return_value=set()),
              patch.object(self.entry, "_path_device", side_effect=OSError("fixture observation failed")) as probe):
            self.entry.require_external_socket_parent(self.cfg, self.tree.paths)
            probe.assert_not_called()
            routed = self.entry._Entry(self.cfg, self.tree.paths, None, None, None, None)
            with self.assertRaisesRegex(OSError, "fixture observation failed"):
                routed.require_external_endpoints()

    def test_U0_unenrolled_daemon_endpoint_on_scratch_precedes_its_first_creation(self):
        for lifecycle in (True, False):
            self._unenrolled(lifecycle=lifecycle)
            for present in (False, True):
                parent = self.root / f"runtime-{lifecycle}-{present}"
                if present:
                    parent.mkdir(mode=0o700)
                self.assertEqual(self._start_daemon(self._with(socket=str(parent / "upms.sock"))), (0, [], 2, 1))
                self.assertEqual({path.name for path in parent.iterdir()}, {"upms.sock.cutover", "upms.sock.lease"})

                slot = self.tree.paths.mounts / "verify"
                parent = slot / parent.name
                if present:
                    parent.mkdir(mode=0o700)
                    put(parent / "kept", "")
                before = [path.stat().st_mtime_ns for path in (slot, parent) if path.exists()]
                with self.subTest(lifecycle=lifecycle, present=present):
                    self.assertEqual(self._start_daemon(self._with(socket=str(parent / "upms.sock"))),
                                     (3, ["scratch_target_unadmitted"], 0, 0))
                    self.assertEqual([path.stat().st_mtime_ns for path in (slot, parent) if path.exists()], before)
                    if present:
                        self.assertEqual([path.name for path in parent.iterdir()], ["kept"])
                    else:
                        self.assertFalse(parent.exists())

    def test_U0_every_unenrolled_operand_and_placement_refuses(self):
        fields = {"data_dir": "data", "pg_data": "data/pg", "owner_dir": "owner", "service_dir": "service",
                  "socket": "runtime/upms.sock", "pg_socket_dir": "pg", "key_store": "keys/kms.json",
                  "objects": "objects", "local_log": "log/local.log"}
        for lifecycle in (True, False):
            self._unenrolled(lifecycle=lifecycle)
            ordinary = self.root / f"ordinary-{lifecycle}"
            control = self._with(**{field: str(ordinary / name) for field, name in fields.items()})
            for placement, directory, view in self._placements():
                with view:
                    with self.entry.admit(control) as enrolled:
                        self.assertFalse(enrolled)
                    for field, name in fields.items():
                        cfg = SimpleNamespace(**(vars(control) | {field: str(directory / name)}))
                        with self.subTest(lifecycle=lifecycle, placement=placement, operand=field):
                            self._hold("scratch_target_unadmitted", lambda: self._ordinary(cfg),
                                       code="schema_unsupported")
                    for scope in ({"extra": (directory / "input",)}, {"data_dir": str(directory / "data")}):
                        with self.subTest(lifecycle=lifecycle, placement=placement, scope=scope):
                            with self.entry.admit(**{key: (ordinary / "input",) if key == "extra"
                                                     else str(ordinary / "data") for key in scope}):
                                pass
                            self._hold("scratch_target_unadmitted", lambda: self._path_only(**scope),
                                       code="schema_unsupported")
            self.assertFalse(ordinary.exists())
            (self.root / "to-scratch").unlink()
            (self.root / "to-prospective").unlink()
            (self.tree.paths.mounts / "verify/outward").unlink()
            (self.root / "placed").rmdir()

    def _path_only(self, **scope):
        with self.entry.admit(**scope):
            self.fail("path-only entry crossed the first effect")

    def test_A5_enrolled_host_refuses_unplaced_scratch_operands(self):
        cfg = self._with(data_dir=str(self.root / "data"), pg_data=str(self.root / "data/pg"))
        Path(cfg.pg_data).mkdir(parents=True, mode=0o700)
        put(self.switch, "enabled\n")
        with self.entry.route(cfg, extra=(self.root / "normal-kit",)) as (entry, enrolled):
            self.assertIsNone(entry)
            self.assertTrue(enrolled)
        for name in ("verify", "decompress", "diag"):
            target = self.tree.paths.mounts / name / "prospective"
            routed = Path(cfg.pg_data) / "pg_wal"
            routed.symlink_to(target)
            try:
                with self.subTest(role=name, operand="implicit pg_wal"):
                    self._hold("scratch_target_unadmitted", lambda: self._path_only(cfg=cfg))
                    self.assertEqual(routed.readlink(), target)
                    self.assertFalse(target.exists())
            finally:
                routed.unlink()
            for field in ("extra", "key_store", "local_log", "objects", "owner_dir"):
                for spelling in (str(target), "/" + str(target)):
                    with self.subTest(role=name, operand=field, path=spelling):
                        operands = ({"cfg": cfg, "extra": (spelling,)} if field == "extra" else
                                    {"cfg": SimpleNamespace(**(vars(cfg) | {field: spelling}))})
                        self._hold("scratch_target_unadmitted", lambda: self._path_only(**operands))
                        self.assertFalse(target.exists())

    def test_U0_names_held_on_scratch_refuse_when_they_resolve_outside(self):
        # The lock files are siblings of the configured name, not of its target.
        self._unenrolled()
        elsewhere = self.root / "elsewhere"
        elsewhere.mkdir(mode=0o700)
        put(elsewhere / "upms.sock", "")
        for place in (self.root / "runtime", self.tree.paths.mounts / "verify/runtime"):
            place.mkdir(mode=0o700)
            (place / "upms.sock").symlink_to(elsewhere / "upms.sock")
        slot = self.tree.paths.mounts / "verify"
        (slot / "outward").symlink_to(elsewhere, target_is_directory=True)
        alias = self.root / "alias"
        alias.symlink_to(self.root / "runtime", target_is_directory=True)
        cfg = self._with(socket=str(alias / "upms.sock"))
        with self.entry.admit(cfg):
            pass
        alias.unlink()
        alias.symlink_to(self.tree.paths.mounts / "verify/runtime", target_is_directory=True)
        self._hold("scratch_target_unadmitted", lambda: self._ordinary(cfg))
        with self.entry.admit(extra=(self.root / "runtime/../runtime/upms.sock",)):
            pass
        self._hold("scratch_target_unadmitted", lambda: self._path_only(
            extra=(self.root / "runtime/.." / slot.relative_to(self.root) / "outward/name",)))

    def test_U0_path_only_entry_classifies_the_pgdata_of_its_data_directory(self):
        self._unenrolled()
        data = self.root / "data"
        for place in (data, self.root / "elsewhere", self.tree.paths.mounts / "verify/pgdata"):
            place.mkdir()
        (data / "pg").symlink_to(self.root / "elsewhere", target_is_directory=True)
        with self.entry.admit(data_dir=str(data)):
            pass
        (data / "pg").unlink()
        (data / "pg").symlink_to(self.tree.paths.mounts / "verify/pgdata", target_is_directory=True)
        self._hold("scratch_target_unadmitted", lambda: self._path_only(data_dir=str(data)))

    def test_U0_slot_is_reserved_under_both_names_of_a_linked_mount_root(self):
        self._unenrolled(lifecycle=False)
        paths = self.tree.paths
        linked = self.root / "linked-mounts"
        linked.symlink_to(paths.mounts, target_is_directory=True)
        put(self.tree.mountinfo, "")
        with patch.object(self.entry, "_paths", return_value=replace(paths, mounts=linked)):
            with self.entry.admit(self.cfg):
                pass
            for mounts in (paths.mounts, linked):
                with self.subTest(mounts=mounts):
                    self._hold("scratch_target_unadmitted",
                               lambda: self._ordinary(self._with(owner_dir=str(mounts / "verify/owner"))))
            outside = self.root / "outside"
            outside.mkdir()
            (paths.mounts / "verify/outward").symlink_to(outside, target_is_directory=True)
            self._hold("scratch_target_unadmitted",
                       lambda: self._ordinary(self._with(owner_dir=str(linked / "verify/outward/owner"))))

    def test_U0_unresolved_relation_refuses_only_beside_a_mounted_allocation(self):
        loop = self.root / "loop"
        loop.symlink_to(loop)
        regular = put(self.root / "regular", "")
        for lifecycle in (True, False):
            self._unenrolled(lifecycle=lifecycle)
            for name, owner in (("loop", str(loop / "owner")), ("not a directory", str(regular / "owner")),
                                ("relative", "owner")):
                cfg = self._with(owner_dir=owner)
                with self.subTest(lifecycle=lifecycle, relation=name):
                    self._hold("target_allocation_unproved", lambda: self._ordinary(cfg), code="schema_unsupported")
            rows = self.tree.mountinfo.read_text()
            for name, change in (("unreadable table", self.tree.mountinfo.unlink),
                                 ("malformed table", lambda: put(self.tree.mountinfo, rows.replace(" - ", " ")))):
                with self.entry.admit(self.cfg):
                    pass
                change()
                with self.subTest(lifecycle=lifecycle, relation=name):
                    self._hold("target_allocation_unproved", self._ordinary, code="schema_unsupported")
                put(self.tree.mountinfo, rows)
            # A host with no scratch mount keeps its result for the same operands.
            put(self.tree.mountinfo, self.tree.mount_rows[0])
            for owner in (str(loop / "owner"), str(regular / "owner"), "owner"):
                with self.subTest(lifecycle=lifecycle, unmounted=owner), self.entry.admit(self._with(owner_dir=owner)):
                    pass
            put(self.tree.mountinfo, rows)

    def test_U0_host_without_slots_needs_no_mount_table(self):
        self._unenrolled()
        for name in ("verify", "decompress", "diag"):
            (self.tree.paths.mounts / name).rmdir()
            (self.tree.paths.dev / f"mapper/upms-{name}").unlink()
        self.tree.mountinfo.unlink()
        with self.entry.admit(self.cfg):
            pass
        (self.tree.paths.mounts / "verify").mkdir()
        self._hold("target_allocation_unproved", self._ordinary)

    def test_U0_only_the_mount_on_the_slot_names_the_allocation_device(self):
        self._unenrolled()
        device = os.stat(self.root).st_dev
        put(self.tree.mountinfo, "".join(self.tree.mount_rows) + self.tree.mount_row(
            "verify", 8, device=(os.major(device), os.minor(device)),
            target=self.tree.paths.mounts / "verify/submount"))
        with self.entry.admit(self.cfg):
            pass
        put(self.tree.mountinfo, "".join(self.tree.mount_rows) + self.tree.mount_row(
            "verify", 8, device=(os.major(device), os.minor(device))))
        self._hold("scratch_target_unadmitted", self._ordinary)

    def test_U0_scratch_device_mounted_away_from_its_slot_refuses(self):
        self._unenrolled()
        elsewhere = self.root / "elsewhere"
        elsewhere.mkdir()
        cfg = self._with(owner_dir=str(elsewhere / "owner"))
        others = "".join(self.tree.mount_rows[:1])
        view = self.tree.mount_row("verify", 8, device=(253, host.ALLOCATIONS.index("verify")), target=elsewhere)
        with self._on_device(elsewhere, "verify"):
            for slot in ("present", "absent"):
                put(self.tree.mountinfo, others)
                with self.subTest(slot=slot, mounted=False), self.entry.admit(cfg):
                    pass
                put(self.tree.mountinfo, others + view)
                with self.subTest(slot=slot, mounted=True):
                    self._hold("scratch_target_unadmitted", lambda: self._ordinary(cfg))
                if slot == "present":
                    (self.tree.paths.mounts / "verify").rmdir()

    def test_U0_scratch_device_is_known_under_both_names_of_a_linked_mount_root(self):
        self._unenrolled()
        for name in ("verify", "decompress", "diag"):
            (self.tree.paths.dev / f"mapper/upms-{name}").unlink()
        linked = self.root / "linked-mounts"
        linked.symlink_to(self.tree.paths.mounts, target_is_directory=True)
        outside = self.root / "outside"
        outside.mkdir()
        cfg = self._with(owner_dir=str(outside / "owner"))
        with patch.object(self.entry, "_paths", return_value=replace(self.tree.paths, mounts=linked)):
            with self.entry.admit(cfg):
                pass
            with self._on_device(outside, "verify"):
                self._hold("scratch_target_unadmitted", lambda: self._ordinary(cfg))

    def test_U0_rename_during_a_reading_is_read_again(self):
        self._unenrolled()
        store = put(self.root / "keys/kms.json", "")
        cfg = self._with(key_store=str(store))
        fstat, reading = os.fstat, self.entry._scratch_reading

        def renaming(times):
            left = [times]

            def observe(fd):
                info = fstat(fd)
                if left[0] and os.path.samestat(info, store.stat()):
                    left[0] -= 1
                    put(store.with_suffix(".new"), "").replace(store)
                return info
            return patch.object(os, "fstat", side_effect=observe)

        for times, readings in ((0, 1), (1, 2), (2, 3)):
            with (self.subTest(renames=times), renaming(times),
                  patch.object(self.entry, "_scratch_reading", side_effect=reading) as read):
                with self.entry.admit(cfg):
                    pass
                self.assertEqual(read.call_count, readings)
        with renaming(9), patch.object(self.entry, "_scratch_reading", side_effect=reading) as read:
            self._hold("target_allocation_unproved", lambda: self._ordinary(cfg))
            self.assertEqual(read.call_count, 3)
        scratch = self._with(owner_dir=str(self.tree.paths.mounts / "verify/owner"))
        with patch.object(self.entry, "_scratch_reading", side_effect=reading) as read:
            self._hold("scratch_target_unadmitted", lambda: self._ordinary(scratch))
            self.assertEqual(read.call_count, 1)

    def test_U0_links_and_mounts_inside_the_directories_are_operands(self):
        self._unenrolled()
        slot = self.tree.paths.mounts / "verify"
        data, owner, service = (self.root / name for name in ("inside", "inside-owner", "inside-service"))
        for directory in (data / "pg/pg_tblspc", owner, service):
            directory.mkdir(parents=True)
        cfg = self._with(data_dir=str(data), pg_data=str(data / "pg"), owner_dir=str(owner), service_dir=str(service))
        scopes = {"configured": lambda: self.entry.admit(cfg), "path only": lambda: self.entry.admit(data_dir=str(data))}
        ordinary = self.root / "volume"
        ordinary.mkdir()
        for place in ("pg/pg_wal", "pg/pg_tblspc/16400", "pg.log", "replica-backup", "objects"):
            link = data / place
            for name, admitted in scopes.items():
                link.symlink_to(ordinary)
                with self.subTest(place=place, scope=name, control=True), admitted():
                    pass
                link.unlink()
                link.symlink_to(slot / "prospective")
                with self.subTest(place=place, scope=name):
                    self._hold("scratch_target_unadmitted", lambda: admitted().__enter__(), code="schema_unsupported")
                link.unlink()
        for directory in (owner, service):
            link = directory / "copy"
            link.symlink_to(slot / "prospective")
            with self.subTest(directory=directory.name):
                self._hold("scratch_target_unadmitted", lambda: self._ordinary(cfg))
            link.unlink()
        # A mount inside a directory is not a link.
        wal = data / "pg/pg_wal"
        wal.mkdir()
        entries = os.scandir

        class Mounted:
            path = str(wal)

            def is_symlink(self):
                return False

            def stat(self, *, follow_symlinks):
                return SimpleNamespace(st_dev=-1)

        with (patch.object(os, "scandir", side_effect=lambda place: nullcontext(
                [Mounted()]) if str(place) == str(data / "pg") else entries(place)),
              self._on_device(wal, "verify")):
            self._hold("scratch_target_unadmitted", lambda: self._ordinary(cfg))
        # An unreadable directory is unresolved only beside a mounted allocation.
        with patch.object(os, "scandir", side_effect=PermissionError):
            self._hold("target_allocation_unproved", lambda: self._ordinary(cfg))
            put(self.tree.mountinfo, self.tree.mount_rows[0])
            with self.entry.admit(cfg):
                pass

    def test_U0_restore_archive_and_key_on_scratch_refuse_before_they_are_read(self):
        from upms import daemon, restore_command

        self._unenrolled()
        slot = self.tree.paths.mounts / "verify"
        files = {name: (str(put(self.root / name, "")), str(put(slot / name, ""))) for name in ("archive", "key", "kit")}
        ordinary = {name: places[0] for name, places in files.items()}
        cfg = self._with(tenant="fixture")

        def restore(inputs):
            return restore_command.main(cfg, ["--archive", inputs["archive"], "--recovery-key", inputs["key"],
                                              "--kit", inputs["kit"]])

        def repair(inputs):
            restore_command.repair_payloads(SimpleNamespace(cfg=cfg), archive_name=inputs["archive"],
                                            kit_path=inputs["kit"], recovery_key=inputs["key"])

        class Reached(Exception):
            pass

        with (patch.object(restore_command, "_restore_work", side_effect=Reached) as work,
              patch.object(restore_command, "_read_kit", side_effect=Reached) as kit,
              redirect_stderr(StringIO()) as output):
            for archive in (ordinary["archive"], "remote:archive"):
                for operation in (restore, repair):
                    with self.subTest(operation=operation.__name__, archive=archive), self.assertRaises(Reached):
                        operation(ordinary | {"archive": archive})
            # A remote archive name is not a path below the working directory.
            self.addCleanup(os.chdir, os.getcwd())
            os.chdir(slot)
            for operation in (restore, repair):
                with self.subTest(operation=operation.__name__, directory="scratch"), self.assertRaises(Reached):
                    operation(ordinary | {"archive": "remote:archive"})
            os.chdir(self.root)
            work.reset_mock()
            kit.reset_mock()
            for name in files:
                inputs = ordinary | {name: files[name][1]}
                with self.subTest(operation="repair", scratch=name):
                    self._hold("scratch_target_unadmitted", lambda: repair(inputs), code="schema_unsupported")
                if name != "kit":            # already an operand of the restore's admission
                    with self.subTest(operation="restore", scratch=name):
                        self.assertEqual(restore(inputs), 1)
            work.assert_not_called()
            kit.assert_not_called()
        self.assertEqual(output.getvalue().count("schema_unsupported"), 2)

        self._line("active")
        control = self._with(data_dir=str(self.root / "unmanaged"), pg_data=str(self.root / "unmanaged/pg"),
                             tenant="fixture")
        data = Path(control.data_dir)
        data.mkdir(mode=0o700)
        Path(control.pg_data).mkdir(mode=0o700)
        before = (self.ledger.read_bytes(), self.tree.marker_path.read_bytes())
        with (patch.object(restore_command, "_test_work", side_effect=Reached) as work,
              patch.object(daemon, "endpoint_acquisitions", wraps=daemon.endpoint_acquisitions) as acquire,
              patch.object(self.entry, "refusal", wraps=self.entry.refusal) as refusal,
              patch.object(restore_command, "_read_kit", side_effect=AssertionError("opened the kit")),
              redirect_stderr(StringIO()) as output):
            args = ["--test", "--archive", ordinary["archive"], "--recovery-key", ordinary["key"], "--kit"]
            with self.assertRaises(Reached):
                restore_command.main(control, [*args, ordinary["kit"]])
            work.reset_mock()
            acquire.reset_mock()
            self.assertEqual(restore_command.main(control, [*args, files["kit"][1]]), 1)
            refusal.assert_called_once_with("scratch_target_unadmitted")
            self.assertEqual(output.getvalue().strip(), "upms: schema_unsupported")
            acquire.assert_not_called()
            work.assert_not_called()
        self.assertEqual((self.ledger.read_bytes(), self.tree.marker_path.read_bytes()), before)

    def test_U0_given_path_with_two_leading_slashes_is_the_same_path(self):
        self._unenrolled()
        outside = self.root / "outside"
        outside.mkdir()
        (self.tree.paths.mounts / "verify/outward").symlink_to(outside, target_is_directory=True)
        for slashes in ("/", "//", "///"):
            with self.subTest(slashes=slashes):
                with self.entry.admit(self._with(owner_dir=slashes + str(outside / "owner").lstrip("/"))):
                    pass
                cfg = self._with(owner_dir=slashes + str(
                    self.tree.paths.mounts / "verify/outward/owner").lstrip("/"))
                self._hold("scratch_target_unadmitted", lambda: self._ordinary(cfg))

    def test_U0_entry_that_vanishes_during_the_scan_does_not_hide_the_next(self):
        self._unenrolled()
        owner = self.root / "scanned"
        owner.mkdir()
        cfg = self._with(owner_dir=str(owner))
        vanished = SimpleNamespace(is_symlink=lambda: False, stat=lambda **_: os.stat(owner / "vanished"))
        link = SimpleNamespace(is_symlink=lambda: True, path=str(self.tree.paths.mounts / "verify/prospective"))
        entries = os.scandir
        for found in ([vanished], [vanished, link]):
            with (self.subTest(entries=len(found)), patch.object(os, "scandir", side_effect=lambda place: nullcontext(
                    found) if str(place) == str(owner) else entries(place))):
                if link in found:
                    self._hold("scratch_target_unadmitted", lambda: self._ordinary(cfg))
                else:
                    with self.entry.admit(cfg):
                        pass

    def test_U0_unreadable_scratch_mapping_is_not_an_absent_one(self):
        self._unenrolled()
        mapper = self.tree.paths.dev / "mapper/upms-verify"
        mapper.unlink()
        with self.entry.admit(self.cfg):
            pass
        for leads_to in (mapper, mapper.with_name("gone")):
            mapper.symlink_to(leads_to)
            with self.subTest(leads_to=leads_to.name):
                self._hold("target_allocation_unproved", self._ordinary)
            mapper.unlink()

    def test_U0_serving_stop_logs_the_refusal_reason_and_no_path(self):
        from upms import daemon

        self._unenrolled()
        owner = self.root / "owner-with-loop"
        owner.mkdir()
        inst = SimpleNamespace(cfg=self._with(owner_dir=str(owner)), require_serving=lambda **_: None)

        def stopped(fenced):
            polls = iter((False, False, True))
            shutdown = []
            holder = SimpleNamespace(instance=inst, WATCH_SECONDS=0, exit_status=0, shutdown=lambda: shutdown.append(1),
                                     _stop=SimpleNamespace(wait=lambda _: next(polls), is_set=lambda: False))
            inst.fenced = SimpleNamespace(is_set=lambda: fenced)
            with redirect_stderr(StringIO()) as output:
                daemon.Daemon._watch_serving(holder)
            return output.getvalue(), holder.exit_status, len(shutdown)

        self.assertEqual(stopped(False), ("", 0, 0))
        self.assertEqual(stopped(True), ("upmsd: fenced\n", daemon.FENCED_EXIT, 1))
        (owner / "loop").symlink_to(owner / "loop")
        self.assertEqual(stopped(False), ("upmsd: fenced reason=target_allocation_unproved\n", daemon.FENCED_EXIT, 1))

    def test_U0_remote_that_resolves_to_scratch_is_unavailable_to_restore(self):
        from upms import backup, restore_command

        self._unenrolled()
        slot = self.tree.paths.mounts / "verify"
        ordinary = self.root / "ordinary"

        class Reached(Exception):
            pass

        dump = {"disk": {"type": "local"}, "away": {"type": "webdav"}, "wrapped": {"type": "crypt"}}
        transfer = SimpleNamespace(config_dump=lambda: dump, target=lambda _: (_ for _ in ()).throw(Reached()))
        name = "upms-inst-20261221T000000Z-0123abcd.upmsarc"

        def settings(remote, folder):
            return {"target_id": "t", "class": "remote", "policy": "single",
                    "locator": {"remote": remote, "path": str(folder), "backend": "local"}}

        def marker(remote, folder):
            restore_command._MarkerTarget(settings(remote, folder), transfer).names()

        def fetch(remote, folder):
            restore_command._archive_source(self.cfg, f"{remote}:{folder}/{name}", None, str(self.root))

        with patch.object(restore_command, "_transfer", side_effect=lambda *_: nullcontext(transfer)):
            # A remote that is only read is refused where it resolves to scratch. Its place may be
            # unproved: behind a wrapper, by a relative local path, or through a loop.
            loop = self.root / "loop"
            loop.symlink_to(loop)
            unproved = (("wrapped", "copies"), ("disk", "copies"), ("disk", loop / "copies"))
            self.addCleanup(os.chdir, os.getcwd())
            for operation in (marker, fetch):
                for directory in (self.root, slot):
                    os.chdir(directory)
                    for place in (("disk", ordinary), ("away", "copies"), *unproved):
                        with (self.subTest(operation=operation.__name__, place=place, directory=directory),
                              self.assertRaises(Reached)):
                            operation(*place)
                    with self.subTest(operation=operation.__name__), self.assertRaises(UpmsError) as caught:
                        operation("disk", slot / "copies")
                    self.assertEqual((caught.exception.code, caught.exception.fields["detail"]),
                                     ("archive_failed", "scratch_target_unadmitted"))
            os.chdir(self.root)
            # The same places are refused where the remote is written.
            for place in unproved:
                with self.subTest(written=place):
                    self.assertEqual(backup.scratch_refusal(settings(*place), dump), "target_allocation_unproved")
            # A local target keeps both refusals when it is read.
            for path, reason in ((slot / "copies", "scratch_target_unadmitted"), (loop, "target_allocation_unproved")):
                local = {"target_id": "t", "class": "local", "policy": "single", "locator": {"path": str(path)}}
                with self.subTest(local=reason), self.assertRaises(UpmsError) as caught:
                    restore_command._MarkerTarget(local, None).names()
                self.assertEqual(caught.exception.fields["detail"], reason)

    def test_A5_unenrolled_init_refuses_scratch_before_its_first_directory(self):
        from upms import cli

        roles = ("data_dir", "config_dir", "runtime_dir")
        for lifecycle in (True, False):
            self._unenrolled(lifecycle=lifecycle)
            ordinary = self.root / f"new-{lifecycle}"
            targets = {role: str(ordinary / role) for role in roles}

            def created(**kwargs):
                for role in roles:
                    cli._new_dir(kwargs[role])
                return "config"

            with patch.object(cli, "_initialize", side_effect=created) as initialize:
                self.assertEqual(cli.init(**targets, pg_bin="fixture"), "config")
                initialize.reset_mock()
                for placement, directory, view in self._placements():
                    for role in roles:
                        before = sorted(self.tree.paths.mounts.rglob("*"))
                        fresh = {name: str(self.root / "unused" / name) for name in roles}
                        with view, self.subTest(lifecycle=lifecycle, placement=placement, target=role):
                            self._hold("scratch_target_unadmitted", lambda: cli.init(
                                **(fresh | {role: str(directory / "missing" / role)}), pg_bin="fixture"),
                                code="schema_unsupported")
                        self.assertEqual(sorted(self.tree.paths.mounts.rglob("*")), before)
                loop = self.root / "loop"
                loop.symlink_to(loop)
                for role in roles:
                    with self.subTest(lifecycle=lifecycle, unresolved=role):
                        self._hold("target_allocation_unproved", lambda: cli.init(
                            **(fresh | {role: str(loop / role)}), pg_bin="fixture"), code="schema_unsupported")
                loop.unlink()
                initialize.assert_not_called()
            self.assertFalse((self.root / "unused").exists())
            for name in ("to-scratch", "to-prospective"):
                (self.root / name).unlink()
            (self.tree.paths.mounts / "verify/outward").unlink()
            (self.root / "placed").rmdir()

    def test_U0_unenrolled_restore_refuses_before_locks_sweeps_and_work(self):
        from upms import restore_command

        slot = self.tree.paths.mounts / "decompress"
        for lifecycle in (True, False):
            self._unenrolled(lifecycle=lifecycle)
            for scratch in (False, True):
                ordinary = self.root / f"restore-{lifecycle}-{scratch}"
                ordinary.mkdir()
                cfg = self._with(data_dir=str(ordinary / "data"), pg_data=str(ordinary / "data/pg"),
                                 socket=str(ordinary / "runtime/upms.sock"))
                with (patch.object(restore_command, "replace", side_effect=lambda cfg, **change: cfg),
                      restore_command._restore_work(cfg, scratch, extra=(ordinary / "kit",)) as work):
                    self.assertTrue(Path(work).is_relative_to(ordinary))
                for change in ({"data_dir": str(slot / "data"), "pg_data": str(slot / "data/pg")},
                               {"socket": str(slot / "runtime/upms.sock")}):
                    with self.subTest(lifecycle=lifecycle, scratch=scratch, change=tuple(change)):
                        self._hold("scratch_target_unadmitted", lambda: restore_command._restore_work(
                            SimpleNamespace(**(vars(cfg) | change)), scratch).__enter__())
                with self.subTest(lifecycle=lifecycle, scratch=scratch, change="input"):
                    self._hold("scratch_target_unadmitted", lambda: restore_command._restore_work(
                        cfg, scratch, extra=(slot / "mirror",)).__enter__())
                self.assertEqual(list(slot.iterdir()), [])

    def test_U0_startup_test_job_sweep_classifies_its_own_root(self):
        from upms import restore_command

        self._unenrolled()
        data = self.root / "instance/data"
        data.mkdir(parents=True)
        cfg = self._with(data_dir=str(data), pg_data=str(data / "pg"))
        root = restore_command._test_root(data)
        root.mkdir(mode=0o700)
        with self._on_device(root, "verify"):
            self._hold("scratch_target_unadmitted", lambda: restore_command.sweep_test_jobs(cfg),
                       code="schema_unsupported")
        self.assertEqual(list(root.iterdir()), [])
        restore_command.sweep_test_jobs(cfg)
        self.assertEqual([path.name for path in root.iterdir()], ["lock"])

    def test_U0_implicit_temporary_directories_refuse_before_the_probe(self):
        from upms import physical_restore, restore_command

        self._unenrolled()
        cfg = self._with(tenant="tenant-a", key_store=str(self.root / "kms.json"),
                         local_log=str(self.root / "local.log"))
        args = SimpleNamespace(test=False, archive="fixture", kit=None, fault_class="corruption", source="fixture",
                               kms="fixture", physical_id="fixture", mirror=None, replica_log=None,
                               credentials_from=None)
        validated = SimpleNamespace(manifest={"tenant_id": cfg.tenant, "archive_id": "a", "cut": 1,
                                              "cut_at": "2026-12-21T00:00:00+00:00",
                                              "created_at": "2026-12-21T00:00:00+00:00"})
        basis = {"markers": [], "position": 1, "eligible": True}

        class Reached(Exception):
            pass

        create = restore_command.tempfile.TemporaryDirectory

        def created(*args, **kwargs):
            with create(*args, **kwargs) as work:
                raise Reached(Path(work).parent)

        entries = (
            ("archive restore", lambda: restore_command._run_archive(cfg, args, str(self.root), None)),
            ("physical restore", lambda: physical_restore.run(cfg, args, str(self.root), None)),
            ("continuity", lambda: restore_command.refresh_continuity(
                cfg, SimpleNamespace(execute=lambda *_: ()), basis)),
        )
        ordinary = self.root / "temporary"
        ordinary.mkdir()
        slot = self.tree.paths.mounts / "verify/temporary"
        slot.mkdir()
        self.enterContext(patch.object(self.entry.tempfile, "tempdir", None))
        with (patch.object(restore_command, "_read_kit"), patch.object(restore_command, "_approved", return_value=True),
              patch.object(restore_command, "_archive_source", return_value=validated),
              patch.object(restore_command, "_settings", return_value=[]),
              patch.object(restore_command.crypto, "LocalKeyStore",
                           return_value=SimpleNamespace(get_secret=lambda _: None)),
              patch.object(restore_command.tempfile, "TemporaryDirectory", side_effect=created), patch("builtins.print")):
            for name, operation in entries:
                for state in ({"TMPDIR": str(ordinary)}, {"TMPDIR": str(self.root / "absent"), "TEMP": str(ordinary)}):
                    with (self.subTest(entry=name, control=tuple(state)), patch.dict(os.environ, state),
                          self.assertRaises(Reached) as reached):
                        operation()
                    self.assertEqual(reached.exception.args, (ordinary,))
                before = slot.stat().st_mtime_ns
                # The probe may be an unlinked file, which leaves no trace in the directory.
                with (self.subTest(entry=name), patch.dict(os.environ, {"TMPDIR": str(slot)}),
                      patch.object(self.entry.tempfile, "TemporaryFile") as probe):
                    self._hold("scratch_target_unadmitted", operation, code="schema_unsupported")
                    probe.assert_not_called()
                self.assertEqual((slot.stat().st_mtime_ns, list(slot.iterdir())), (before, []))
                # The candidate after an unusable one is classified too.
                state = {"TMPDIR": str(self.root / "absent"), "TEMP": str(slot)}
                with self.subTest(entry=name, second=True), patch.dict(os.environ, state):
                    self._hold("scratch_target_unadmitted", operation)
                relative = os.path.relpath(ordinary)
                with (self.subTest(entry=name, relative=True), patch.object(self.entry.tempfile, "tempdir", relative),
                      self.assertRaises(Reached) as reached):
                    operation()
                self.assertEqual(reached.exception.args, (ordinary,))
                with self.subTest(entry=name, cached=True), patch.object(self.entry.tempfile, "tempdir", str(slot)):
                    self._hold("scratch_target_unadmitted", operation)

    def test_U0_external_ledger_classifies_its_parent_before_lease_and_publication(self):
        self._enrolled_ledger()
        parent = self.ledger.parent
        row = model._record("policy_taint_observed", 0, ("sample", (("scratch:verify", 1),), "a" * 64), model.ZERO)
        with locks.acquire(self.root, actor="S") as lock:
            store = LedgerStore(self.ledger, lock)
            tails = store.read().tails
            before = self.ledger.read_bytes(), parent.stat().st_mtime_ns
            with self._on_device(parent, "diag"), self.assertRaisesRegex(model.Refused, "^scratch_target_unadmitted$"):
                store.serialize().__enter__()
            self.assertEqual((self.ledger.read_bytes(), parent.stat().st_mtime_ns), before)
            self.assertEqual([path.name for path in parent.iterdir()], ["ledger.json"])
            current = store.read()
            with self._on_device(parent, "diag"), patch.object(Document, "read") as read:
                for opens in (lambda: store.confirm_durable(current), lambda: store.serialize().__enter__()):
                    with self.assertRaisesRegex(model.Refused, "^scratch_target_unadmitted$"):
                        opens()
                read.assert_not_called()
            with store.serialize() as lease:
                with (self._on_device(parent, "diag"), patch.object(Document, "read") as read,
                      self.assertRaisesRegex(model.Refused, "^scratch_target_unadmitted$")):
                    store.compare_and_append(tails, row, lease, policy=True)
                read.assert_not_called()
                # The place is read again just before the write.
                with (patch("upms.gateb_entry.scratch_refusal", side_effect=(None, "scratch_target_unadmitted")),
                      self.assertRaisesRegex(model.Refused, "^scratch_target_unadmitted$")):
                    store.compare_and_append(tails, row, lease, policy=True)
                before = self.ledger.read_bytes(), parent.stat().st_mtime_ns
                with (self._on_device(parent, "diag"),
                      self.assertRaisesRegex(model.Refused, "^scratch_target_unadmitted$")):
                    store.compare_and_append(tails, row, lease, policy=True)
                self.assertEqual((self.ledger.read_bytes(), parent.stat().st_mtime_ns), before)
                self.assertEqual(store.compare_and_append(tails, row, lease, policy=True).policy.records, (row,))

    def test_U0_operands_outside_the_configuration_refuse_before_creation(self):
        from upms import backup, replica_backup, replica_log

        self._unenrolled()
        slot = self.tree.paths.mounts / "diag"
        source = put(self.root / "source", "fixture")
        segment = "0" * 23 + "1"
        for place in (self.root / "ordinary", slot / "placed"):
            place.mkdir(mode=0o700)
            put(place / "held", "")
            put(place / "kept", "")
        attempted = []
        expected = {"size": 12, "sha256": "a" * 64, "revision": 1}
        writer = SimpleNamespace(copies=lambda _: [{"state": "unreachable", "current_at": 1, "may_exist": True,
                                                    "name": "copy", "backup_id": "b"}],
                                 _conn=lambda: nullcontext(None), tenant_id="t",
                                 proved=lambda *_: {"b": SimpleNamespace(witness=expected)},
                                 _verify_present=backup.Writer._verify_present)
        target = SimpleNamespace(remote=False, verify=lambda *args: attempted.append(args) or False)

        def put_archive(place):
            backup.LocalTarget("fixture", str(place)).put(str(source), "copy")

        def move_archive(place):
            backup.LocalTarget("fixture", str(place)).move("held", "moved")

        def delete_archive(place):
            backup.LocalTarget("fixture", str(place)).delete("kept")

        def verify_returns(place):
            writer.staging_root = str(place / "archive-staging")
            with patch.object(backup, "current_config", return_value=None):
                backup.Writer.verify_returns(writer, "fixture", target, {"copy"})

        def log_copy(place, log=None):
            log = place if log is None else log
            with (patch("sys.argv", ["log", "--socket", str(place / "log.sock"), "--log", str(log / "log/copy")]),
                  patch.object(replica_log, "disable_dumps"),
                  patch.object(replica_log, "LogServer", side_effect=lambda *_: put(place / "log.sock.lock", "")
                               and nullcontext(SimpleNamespace(serve_forever=lambda: None)))):
                replica_log.main()

        def archive_command(place):
            with patch("sys.argv", ["spool", str(source), segment, str(place)]):
                return replica_backup.main()

        for operation in (put_archive, move_archive, delete_archive, verify_returns, log_copy):
            with self.subTest(operation=operation.__name__):
                before = set((self.root / "ordinary").iterdir())
                operation(self.root / "ordinary")
                if operation is verify_returns:
                    self.assertEqual(attempted, [("copy", expected["size"], expected["sha256"])])
                    self.assertEqual(set((self.root / "ordinary").iterdir()), before)
                    self._hold("scratch_target_unadmitted", lambda: operation(slot / "placed"),
                               code="schema_unsupported")
                    self.assertEqual(len(attempted), 1)
                    continue
                self.assertNotEqual(set((self.root / "ordinary").iterdir()), before)
                if operation is log_copy:
                    self._hold("scratch_target_unadmitted", lambda: operation(slot / "placed"),
                               code="schema_unsupported")
                    continue
                # A loop over backup targets accepts this code, so the target fails alone.
                with self.assertRaises(UpmsError) as caught:
                    operation(slot / "placed")
                self.assertEqual((caught.exception.code, caught.exception.fields),
                                 ("archive_failed", {"reason": "target_unavailable",
                                                     "detail": "scratch_target_unadmitted"}))
        for places in ((slot / "placed", self.root / "ordinary"), (self.root / "ordinary", slot / "placed")):
            with self.subTest(operation="log_copy", places=places):
                self._hold("scratch_target_unadmitted", lambda: log_copy(*places))
        self.assertEqual(archive_command(self.root / "ordinary"), 0)
        self.assertTrue((self.root / "ordinary" / segment).exists())
        self.assertEqual(archive_command(slot / "placed"), 1)
        self.assertEqual({path.name for path in (slot / "placed").iterdir()}, {"held", "kept"})

        fixture = (str(self.root / "pg"), str(self.root / "log"), str(self.root / "kms"))
        options = ["--test-replica", *fixture, "--test-replica-mirror", str(self.root / "mirror"),
                   "--test-replica-backups", str(self.root / "secondary"), str(self.root / "spool")]
        self.assertEqual(self._start_daemon(self.cfg, *options), (0, [], 2, 1))
        for name in ("kms", "mirror", "secondary", "spool"):
            changed = [str(slot / name) if option == str(self.root / name) else option for option in options]
            with self.subTest(replica=name):
                self.assertEqual(self._start_daemon(self.cfg, *changed), (3, ["scratch_target_unadmitted"], 0, 0))

    def test_E19_refuses_a_fresh_off_allocation_data_directory_on_an_enrolled_host(self):
        # F-RB1E-01: the enclosing admission accepts the prospective directory.
        # E19 is path-only, so its PGDATA must exist.
        from upms import backup_worker, restore_command

        private = Path(self.cfg.owner_dir) / "backup"
        private.mkdir(parents=True)
        fresh = self.root / "fresh"
        cfg = self._with(data_dir=str(fresh), pg_data=str(fresh / "pg"))
        work = self.root / "work"
        work.mkdir()

        class Reached(Exception):
            pass

        with patch.object(backup_worker, "_start", side_effect=Reached) as start:
            for state in ("disabled", "enabled"):
                put(self.switch, state + "\n")
                (fresh / "pg").mkdir(parents=True)
                with self.subTest(switch=state, pgdata="existing"), self.assertRaises(Reached):
                    restore_command._transfer(cfg, str(work), True).__enter__()
                lock = private / (".restore-reader-" + cfg.tenant)
                lock.unlink()
                start.reset_mock()
                (fresh / "pg").rmdir()
                fresh.rmdir()
                with self.subTest(switch=state, pgdata="fresh"):
                    with self.entry.admit(cfg) as enrolled:
                        self.assertTrue(enrolled)
                    self._hold("target_allocation_unproved", lambda: restore_command._transfer(
                        cfg, str(work), True).__enter__(), code="schema_unsupported")
                    start.assert_not_called()
                    self.assertFalse(lock.exists() or fresh.exists() or list(work.iterdir()))
