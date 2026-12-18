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

    def test_incomplete_cluster_prevents_first_owner_authorization(self):
        owner = self.owner
        ledger = owner.ledger()
        owner.invoke("setup")
        put(owner.public / "gate-b-enable", "enabled\n")
        initial_ready = owner.ready.read_bytes()
        put(owner.root / "mnt/upms/instance/live/PG_VERSION", "16\n")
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
        for role in ("stage", "custody"):
            self.live.with_name(role).mkdir()
        endpoint = root / "endpoint"
        endpoint.mkdir(mode=0o700)
        self.cfg = SimpleNamespace(data_dir=str(self.live), pg_data=str(self.live),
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
            if path.is_relative_to(tree.paths.mounts):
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

    def _hold(self, reason, operation):
        from upms.errors import UpmsError

        observed = tuple(path.read_bytes() if path.exists() else None for path in
                         (self.tree.marker_path, self.tree.manifest_path, self.ledger))
        with self.assertRaises(UpmsError) as caught:
            operation()
        self.assertEqual(caught.exception.fields["reason"], reason)
        self.assertEqual(observed, tuple(path.read_bytes() if path.exists() else None for path in
                                         (self.tree.marker_path, self.tree.manifest_path, self.ledger)))

    def _ordinary(self):
        with self.entry.admit(self.cfg):
            self.fail("ordinary entry crossed the first effect")

    def _ready_held(self, reason):
        self._hold(reason, self._ordinary)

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
            self._hold("stopped_source_unproved", lambda: upgrade.upgrade(self.cfg))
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

    def test_W12_early_admission_keeps_effects_out_of_real_entries(self):
        from upms import archive_ops, backup, backup_worker, cli, daemon, deletion, keys, physical_restore
        from upms import purge, replica_backup, restore_command, upgrade_capture
        from upms.ids import new_id

        put(self.switch, "disabled\n")
        cfg = self.cfg
        inst = SimpleNamespace(cfg=cfg, replica=SimpleNamespace(startup_replay=False))
        committer = SimpleNamespace(data_dir=cfg.data_dir, tenant_id="fixture", kms=object(), conninfo="fixture")
        ops = SimpleNamespace(committer=committer)
        def first_effect(*args, **kwargs):
            self.fail("entry reached its first effect before admission")

        archives = archive_ops.ArchiveOperations.__new__(archive_ops.ArchiveOperations)
        archives.instance = inst
        archives.closing = SimpleNamespace(is_set=lambda: False)
        archives.busy = SimpleNamespace(acquire=lambda **_: self.fail("archive dispatch crossed the gate"))
        archives.writer = first_effect
        writer = backup.Writer.__new__(backup.Writer)
        writer.staging_root = cfg.data_dir
        writer.rclone_config = None
        writer.copies = first_effect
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
                SimpleNamespace(cfg=cfg, cluster_identity=first_effect), capture_record, anchor=None,
                selected=SimpleNamespace(file_binding=None), archive_name="", store=None,
                reader=None, kit=None, attested_source_build="", maximum_bytes=0, hit=None)),
            ("E24 verification", lambda: upgrade_capture.verify_prepared(
                cfg, {}, None, kit=None, scratch=None, stage=None, anchor=None, selected=None,
                archive_name="", stage_keys="", stage_store=None, maximum_bytes=0)),
            ("E30 physical restore", lambda: physical_restore.run(cfg, None, None, None)),
            ("E32 disable markers", archives.publish_disable_markers),
            ("E33 direct archive recovery", lambda: writer.recover({"target_id": "fixture"}, None)),
            ("E34 restore parent", lambda: cli._restore_job("fixture", restore_args)),
            ("E19 transfer parent", lambda: backup_worker.start(cfg.data_dir + "/rclone.conf", "t", -1).__enter__()),
        )
        with (patch.object(cli.config, "load", return_value=cfg),
              patch.object(cli.subprocess, "run", side_effect=AssertionError("restore child spawned")),
              patch.object(daemon.psycopg, "connect", side_effect=first_effect)):
            for name, operation in calls:
                with self.subTest(entry=name):
                    self._hold("gate_b_enablement_closed", operation)

    def test_W12_RPC_refusal_precedes_dispatch_credentials_and_handlers(self):
        from upms import daemon
        from threading import Lock

        put(self.switch, "disabled\n")
        holder = SimpleNamespace(instance=SimpleNamespace(cfg=self.cfg, fenced=SimpleNamespace(is_set=lambda: False)),
                                 _admission=Lock(), _quiescing=False, _active_requests=0)
        conn = SimpleNamespace(handle=lambda _: self.fail("dispatched before admission"))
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

        with patch.object(backup_worker, "_run", side_effect=AssertionError("used inherited descriptors before gate")):
            self.assertEqual(backup_worker.main(["--socket-fd", "9", "--lock-fd", "10",
                "--tenant", "tenant-a", "--config", str(self.root / "missing/rclone.conf"), "--rclone", "fixture"]), 3)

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
                               require_serving=Mock(), retry_replica=Mock(), replica=SimpleNamespace(
                                   startup_replay=False, backups=Mock()), index_jobs=Mock(),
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
                           daemon.Daemon._expire_staging, daemon.Daemon._retry_replica,
                           daemon.Daemon._replica_backups):
                holder._stop = Mock(wait=Mock(side_effect=(False, True)),
                                    is_set=Mock(side_effect=(False, True)))
                method(holder)
            self._hold("gate_b_enablement_closed", lambda: daemon.Daemon._embed_labels_once(holder))
            for probe in (*probes, inst.require_serving, inst.retry_replica, inst.replica.backups.tick,
                          inst.index_jobs.refresh_segments, inst.committer.disk.refresh,
                          inst.index_outbox.drain_ready, inst.projection.run):
                probe.assert_not_called()
        holder.shutdown.assert_called_once()

    def test_W12_E12_cleanup_refuses_and_retains_the_job(self):
        from tests.test_daemon import make_config
        from upms import restore_command

        put(self.switch, "disabled\n")
        root = restore_command._test_root(self.live)
        job = root / "job-candidate"
        job.mkdir(parents=True)
        retained = put(job / "retained", "fixture")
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
