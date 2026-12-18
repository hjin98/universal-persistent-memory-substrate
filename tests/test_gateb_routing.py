"""Isolated host-reader and B-1 admission composition for Gate B routing."""

from dataclasses import replace
import os
import stat
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from tests import test_gateb_host as host_fixture, test_gateb_owner as owner_fixture
from tests.test_gateb_host import put
from upms import gateb_adapter as adapter, gateb_host as host, gateb_lock as locks, gateb_protocol as model
from upms.gateb_ledger import Chains, Document, Projections
from upms.gateb_owner_records import ScratchObservation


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
        records = {row.name: row for row in host.read_manifest(tree.paths).current}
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

    def test_existing_cluster_content_prevents_first_owner_authorization(self):
        owner = self.owner
        ledger = owner.ledger()
        owner.invoke("setup")
        put(owner.public / "gate-b-enable", "enabled\n")
        initial_ready = owner.ready.read_bytes()
        put(owner.root / "mnt/upms/instance/live/PG_VERSION", "16\n")
        before = ledger.read_bytes(), owner.manifest.read_bytes()
        owner.invoke("authorize", "enrollment-a", status=1, reason="unaccounted setup role content or identity: live")
        self.assertEqual((ledger.read_bytes(), owner.manifest.read_bytes()), before)
        self.assertEqual(owner.ready.read_bytes(), initial_ready)
        self.assertIsNone(owner.read().enrollment)

    def test_verified_absence_restart_record_survives_owner_retry(self):
        owner = self.owner
        owner.invoke("setup")
        prior = next(row for row in owner.read().current if row.name == "verify")
        owner.reboot()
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
