"""R13 r12 scope witnesses, using the owner STUB and fixture quota kernel."""

from contextlib import contextmanager, redirect_stdout
import fcntl
import hashlib
from io import StringIO
import json
import os
from pathlib import Path
import socket
import stat
import struct
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from upms import gateb_host, gateb_project_quota, gateb_protocol, gateb_scratch, gateb_storage

from . import test_gateb_owner as fixture


class ScopeA2(unittest.TestCase):
    @contextmanager
    def owner(self, control):
        owner = fixture.Owner()
        owner.setUp()
        try:
            if control in ("C2", "C4"):
                owner.invoke("setup")
            if control == "C2":
                owner.reboot()
            if control in ("C3", "C6"):
                owner.stopped_live_fixture()
                owner.invoke("authorize", "enrollment-a")
                line = owner.read().enrollment
                owner.ledger((gateb_protocol._record("enrolled", 0, line[:4], gateb_protocol.ZERO),))
                owner.invoke("activate")
            yield owner
        finally:
            owner.doCleanups()

    def assert_fence(self, owner):
        with (owner.ready.parent / "lifecycle.lock").open("rb") as lock:
            with self.assertRaises(BlockingIOError):
                fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)

    def assert_status(self, owner, status):
        before = owner.snapshot_files()
        result = owner.invoke("status", status=int(status == "unproved"))
        self.assertEqual(result.stdout.strip(), status)
        self.assertEqual(owner.snapshot_files(), before)

    def run_at(self, owner, action, boundary, change, reason=None, *, args=()):
        with patch.dict(sys.modules):
            tool, _, _ = owner.fixture_tool()
            tool.account = ["fixture-owner", os.getuid(), os.getgid(), str(owner.root)]
            tool.owner, tool.group = os.getuid(), os.getgid()
            tool.requests = owner.root / "requests"
            if action == "setup":
                (owner.root / "run").mkdir(exist_ok=True)
                tool.install_bytes = owner.source.read_bytes()
                args = ("--expect-sha256", hashlib.sha256(tool.install_bytes).hexdigest())
            point = tool.point
            reached = []

            def inject(label):
                point(label)
                if label == boundary:
                    self.assert_fence(owner)
                    reached.append(label)
                    change(tool)

            tool.point = inject
            if reason is None:
                tool.locked(action, list(args))
            else:
                with self.assertRaisesRegex(ValueError, "^" + reason + "$"):
                    tool.locked(action, list(args))
            self.assertEqual(reached, [boundary])

    def test_O11_single_table_and_pinned_loader(self):
        root = Path(__file__).resolve().parents[1]
        sources = (*(root / "src/upms").rglob("*.py"), root / "ops-draft/upms-luks.sh")
        declarations = [path.relative_to(root).as_posix() for path in sources
                        if all(scope.name in path.read_text()
                               for scopes in gateb_scratch.SCOPES.values() for scope in scopes)]
        self.assertEqual(declarations, ["src/upms/gateb_scratch.py"])
        with self.owner("C1") as owner:
            owner.invoke("setup")
            self.assert_status(owner, "current")
            rows = json.loads(owner.storage_record.read_bytes())["generations"][1:]
            self.assertEqual({row["name"]: set(row["projects"]) for row in rows},
                             {role: {scope.name for scope in scopes}
                              for role, scopes in gateb_scratch.SCOPES.items()})
            previous = owner.snapshot_files()
            module = owner.code / "gateb_scratch.py"
            module.write_bytes(module.read_bytes() + b"\n")
            owner.invoke("status", status=1, reason="gateb_scratch SHA-256 mismatch")
            self.assertEqual(owner.snapshot_files(), previous)

    def test_O10_namespace_and_quota_sync_precede_private_rows(self):
        with self.owner("C1") as owner:
            role = owner.root / "mnt/upms/verify"
            events = []

            def trace(tool):
                namespace = type(tool).locked.__globals__
                kernel = namespace["quota_stub"].Kernel
                control = kernel.control
                sync = os.fsync
                syncfs = tool.sync_scratch

                def fd_path(fd):
                    return Path(os.readlink(f"/proc/self/fd/{fd}"))

                def sync_file(fd):
                    if fd_path(fd).parent == role or fd_path(fd) == role:
                        events.append(("fsync", fd_path(fd).name))
                    sync(fd)

                def read_quota(quota, fd, command, project, data):
                    if fd_path(fd) == role:
                        events.append((command, project))
                    return control(quota, fd, command, project, data)

                def sync_mount(fd):
                    if fd_path(fd) == role:
                        events.append(("syncfs", "verify"))
                    syncfs(fd)

                owner.enterContext(patch.object(os, "fsync", sync_file))
                owner.enterContext(patch.object(kernel, "control", read_quota))
                tool.sync_scratch = sync_mount

            self.run_at(owner, "setup", "mounted-verify", trace)
            sync = events.index((gateb_project_quota.Q_SYNC, 0))
            mount_sync = events.index(("syncfs", "verify"))
            self.assertLess(sync, mount_sync)
            self.assertEqual(events[sync - 1], ("fsync", "verify"))
            for scope in gateb_scratch.SCOPES["verify"]:
                self.assertLess(events.index(("fsync", scope.name)), sync)
                project = scope.project
                set_limit = events.index((gateb_project_quota.Q_SETQUOTA, project))
                self.assertLess(events.index((gateb_project_quota.Q_GETQUOTA, project)), set_limit)
                self.assertIn((gateb_project_quota.Q_GETQUOTA, project), events[mount_sync + 1:])
            order = owner.trace_rows()
            self.assertLess(order.index("scratch-verify-after-syncfs"),
                            order.index("scratch-rows-verify-state-before-file-sync"))
            self.assertLess(order.index("scratch-rows-verify-state-after-parent-sync"),
                            order.index("publish_generation-verify-journal-before-file-sync"))

    def test_A1_scope_and_publication_cuts(self):
        for control in ("C1", "C2"):
            command = "setup" if control == "C1" else "open"
            installed = command == "open"
            with self.owner(control) as owner:
                owner.invoke(command, installed=installed)
                self.assert_status(owner, "current")
            for name, scopes in gateb_scratch.SCOPES.items():
                scope = scopes[0].name
                scope_cuts = tuple(f"scratch-{name}-{scope}-{label}" for label in (
                    "before-mkdir", "after-mkdir", "before-chown", "after-chown", "zero-readback",
                    "before-tag", "after-tag", "tag-readback", "before-limit", "after-limit", "limit-readback",
                    "before-fsync", "after-fsync", "durable-readback",
                ))
                role_cuts = tuple(f"scratch-{name}-{label}" for label in (
                    "before-root-fsync", "after-root-fsync", "before-quota-sync", "after-quota-sync",
                    "before-syncfs", "after-syncfs",
                ))
                private_cuts = tuple(f"scratch-rows-{name}-state-{label}" for label in fixture.PUBLISH_CUTS)
                for cut in (*scope_cuts, *role_cuts, *private_cuts):
                    with self.subTest(control=control, allocation=name, cut=cut), self.owner(control) as owner:
                        previous_record = owner.storage_record.read_bytes() if owner.storage_record.exists() else None
                        owner.invoke(command, status=fixture.KILLED, cut=cut, installed=installed)
                        self.assert_status(owner, "absent")
                        saved = json.loads(owner.state.read_bytes())["volumes"][name][-1]
                        durable = cut in private_cuts[2:]
                        self.assertEqual("scope_binding" in saved, durable)
                        self.assertEqual(saved["step"], "opening")
                        self.assertEqual(owner.storage_record.read_bytes() if owner.storage_record.exists() else None,
                                         previous_record)
                        if durable:
                            owner.invoke(command, installed=installed)
                            self.assert_status(owner, "current")
                        else:
                            owner.assert_scratch_hold((command,), "scratch_scope_unproved")
                        owner.assert_no_close()

            cuts = (
                ("generation-storage-before-file-sync", "booting", "absent"),
                ("generation-storage-after-file-sync", "booting", "absent"),
                ("generation-storage-after-rename", "booting", "absent"),
                ("generation-storage-after-parent-sync", "booting", "absent"),
                ("boot-settled-manifest-after-file-sync", "booting", "absent"),
                ("boot-settled-manifest-after-rename", "ready", "absent"),
                ("ready-before-file-sync", "ready", "absent"),
                ("ready-after-file-sync", "ready", "absent"),
                ("ready-after-rename", "ready", "current"),
                ("ready-after-parent-sync", "ready", "current"),
            )
            for cut, state, status in cuts:
                with self.subTest(control=control, cut=cut), self.owner(control) as owner:
                    owner.invoke(command, status=fixture.KILLED, cut=cut, installed=installed)
                    record = owner.storage_record.read_bytes() if owner.storage_record.exists() else None
                    self.assertEqual(owner.invoke("status").stdout.strip(), status)
                    self.assertEqual(json.loads(owner.state.read_bytes())["phase"], state)
                    self.assertFalse(owner.journal.exists())
                    self.assertEqual(owner.storage_record.read_bytes() if owner.storage_record.exists() else None, record)
                    if status == "current":
                        marker = owner.ready.read_bytes()
                        owner.ready.write_bytes(marker + b"malformed\n")
                        self.assert_status(owner, "unproved")
                        owner.ready.write_bytes(marker)
                    if state == "ready" and status == "absent":
                        owner.assert_scratch_hold((command,), "held: readiness is unavailable")
                    else:
                        owner.invoke(command, installed=installed)
                        self.assert_status(owner, "current")
                    owner.assert_no_close()

    def test_A2_forward_S5_and_exact_marker_absence(self):
        for control in ("C1", "C2"):
            command = "setup" if control == "C1" else "open"
            installed = command == "open"
            for name in gateb_scratch.SCOPES:
                for cut in ("state-after-rename", "state-after-parent-sync", "manifest-before-file-sync",
                            "manifest-after-file-sync"):
                    with self.subTest(control=control, allocation=name, cut=cut), self.owner(control) as owner:
                        owner.invoke(command, status=fixture.KILLED, cut=f"publish_generation-{name}-{cut}",
                                     installed=installed)
                        state = owner.state.read_bytes()
                        serials = owner.serials.read_bytes()
                        record = owner.storage_record.read_bytes() if owner.storage_record.exists() else None
                        self.check_S5_negatives(owner)
                        self.assertEqual(owner.invoke("status").stdout.strip(), "absent")
                        self.assertEqual(owner.state.read_bytes(), state)
                        self.assertEqual(owner.serials.read_bytes(), serials)
                        self.assertFalse(owner.journal.exists())
                        self.assertFalse(owner.ready.exists())
                        self.assertEqual(owner.storage_record.read_bytes() if owner.storage_record.exists() else None, record)
                        owner.invoke(command, installed=installed)
                        self.assert_status(owner, "current")

    def test_A1_other_roles_continue_before_storage_is_read(self):
        for control, command in (("C1", "setup"), ("C2", "open")):
            with self.subTest(control=control), self.owner(control) as owner:
                reads = []

                def trace(tool):
                    read = tool.read_storage_record

                    def observe():
                        self.assertTrue(all(tool.active(name)["step"] == "current" for name in fixture.NAMES))
                        self.assert_fence(owner)
                        reads.append(tool.state["phase"])
                        return read()

                    tool.read_storage_record = observe

                self.run_at(owner, command, "publish_generation-verify-state-after-rename", trace)
                self.assertEqual(reads[0], "booting")
                self.assertEqual(reads.count("booting"), 1)
                self.assertIn("ready", reads)
                self.assert_status(owner, "current")

    def check_S5_negatives(self, owner):
        clean = owner.snapshot_files()
        journal = json.loads(clean[owner.journal])
        name = journal["operation"].removeprefix("publish_generation-")
        alternative = next(role for role in gateb_scratch.SCOPES if role != name)
        alien = clean[owner.manifest].replace(b"policy_guard\tno", b"policy_guard\tyes")
        wrong_serial = clean[owner.serials].replace(
            f"generation_serial\t{name}\t".encode(), b"generation_serial\tunknown\t")
        for path, data, reason in (
            (owner.serials, None, "held: owner serial document missing"),
            (owner.serials, wrong_serial, "held: generation or restore history missing beneath serial"),
            (owner.journal, gateb_storage.encode(dict(journal, operation=f"publish_generation-{alternative}")),
             "held: owner publication journal differs from the durable owner prefix"),
            (owner.journal, gateb_storage.encode(dict(journal, after_manifest="a" * 64)),
             "held: owner publication journal differs from the durable owner prefix"),
            (owner.manifest, alien, "held: owner publication journal differs from the durable owner prefix"),
        ):
            if data is None:
                path.unlink()
            else:
                path.write_bytes(data)
            owner.assert_scratch_hold(("status",), reason)
            owner.restore_files(clean)

        # Keep the journal digest and the independent serial document aligned
        # while leaving one generation number unaccounted for beneath the serial.
        missing = json.loads(clean[owner.state])
        number = missing["generation_serials"][name]
        missing["generation_serials"][name] = number + 1
        successor = gateb_storage.encode(missing)
        owner.state.write_bytes(successor)
        owner.journal.write_bytes(gateb_storage.encode(dict(journal, after_state=hashlib.sha256(successor).hexdigest())))
        owner.serials.write_bytes(clean[owner.serials].replace(
            f"generation_serial\t{name}\t{number}\n".encode(),
            f"generation_serial\t{name}\t{number + 1}\n".encode(),
        ))
        owner.assert_scratch_hold(("status",), "held: generation history missing beneath serial")
        owner.restore_files(clean)

    def change_scope(self, owner, condition):
        name, scopes = next(iter(gateb_scratch.SCOPES.items()))
        root = owner.root / "mnt/upms" / name
        scope = scopes[0]
        path = root / scope.name
        if condition == "name":
            (root / ".upms-nonce.tmp").touch()
        elif condition == "lost-found":
            (root / "lost+found" / "residue").touch()
        elif condition == "identity":
            os.setxattr(path, "user.stub_inode_generation", b"1")
        elif condition == "entry":
            (path / "unknown").touch()
        elif condition in ("accounting", "enforcement"):
            os.setxattr(root, "user.stub_quota_flags", b"32" if condition == "accounting" else b"16")
        elif condition == "record":
            owner.storage_record.write_bytes(owner.storage_record.read_bytes() + b" ")
        else:
            key = f"user.stub_quota_{scope.project}"
            values = list(struct.unpack("=QQQQQQ", os.getxattr(root, key)))
            index, delta = {
                "hard-block": (0, -4), "soft-block": (1, 4), "hard-inode": (2, -1),
                "soft-inode": (3, 1), "used-block": (4, 4096), "used-inode": (5, 1),
                "view": (0, 0),
            }[condition]
            values[index] += delta
            if condition == "view":
                blocks = json.loads(os.getxattr(root, "user.stub_geometry"))[0]
                values[index] = blocks * 4
            os.setxattr(root, key, struct.pack("=QQQQQQ", *values))

    def test_A3_each_replay_edge_refuses_before_its_effect(self):
        conditions = ("name", "lost-found", "identity", "entry", "accounting", "enforcement", "hard-block", "soft-block",
                      "hard-inode", "soft-inode", "used-block", "used-inode")
        for control in ("C1", "C2"):
            command = "setup" if control == "C1" else "open"
            for edge in ("S6", "S7"):
                boundary = "before-scratch-replay-" + edge
                with self.subTest(control=control, edge=edge, condition="valid"), self.owner(control) as owner:
                    self.run_at(owner, command, boundary, lambda _: None)
                    self.assert_status(owner, "current")
                cases = conditions + (("record",) if edge == "S7" else ())
                for condition in cases:
                    with self.subTest(control=control, edge=edge, condition=condition), self.owner(control) as owner:
                        old = owner.storage_record.read_bytes() if owner.storage_record.exists() else None
                        self.run_at(owner, command, boundary, lambda _: self.change_scope(owner, condition),
                                    "held: generation storage readback differs" if condition == "record"
                                    else "scratch_scope_unproved")
                        self.assert_status(owner, "absent")
                        self.assertFalse(owner.journal.exists())
                        if edge == "S6":
                            self.assertEqual(json.loads(owner.state.read_bytes())["phase"], "booting")
                            self.assertEqual(owner.storage_record.read_bytes() if owner.storage_record.exists() else None,
                                             old)
                        else:
                            self.assertEqual(json.loads(owner.state.read_bytes())["phase"], "ready")
                            owner.assert_scratch_hold((command,), "held: readiness is unavailable")
                        owner.assert_no_close()

    def test_A4_three_boots_and_predecessor_refusals(self):
        with self.owner("C2") as owner:
            record = owner.storage_record.read_bytes()
            oldest = json.loads(record)["boot"]
            intervening = owner.boot.read_text().strip()
            owner.invoke("open", status=fixture.KILLED, cut="before-scratch-replay-S6", installed=True)
            self.assert_status(owner, "absent")
            self.assertEqual(owner.storage_record.read_bytes(), record)
            owner.reboot()
            newest = fixture.fs_uuid(81)
            owner.boot.write_text(newest + "\n")
            self.assertEqual(len({oldest, intervening, newest}), 3)
            owner.invoke("open", status=fixture.KILLED, cut="before-scratch-replay-S6", installed=True)
            self.assertEqual(owner.storage_record.read_bytes(), record)
            for condition in ("provenance", "content", "canonical", "mode"):
                with self.subTest(condition=condition):
                    if condition == "mode":
                        owner.storage_record.chmod(0o600)
                    elif condition == "canonical":
                        owner.storage_record.write_bytes(b" " + record)
                    elif condition == "content":
                        bad = json.loads(record)
                        bad["generations"][1]["geometry"][0] -= 1
                        owner.storage_record.write_bytes(gateb_storage.encode(bad))
                    else:
                        owner.storage_record.write_bytes(gateb_storage.encode(
                            dict(json.loads(record), boot=fixture.fs_uuid(82))))
                    before = owner.storage_record.read_bytes()
                    owner.invoke("open", status=1, reason="held: generation storage predecessor unproved")
                    self.assertFalse(owner.ready.exists())
                    self.assertEqual(owner.storage_record.read_bytes(), before)
                    owner.storage_record.write_bytes(record)
                    owner.storage_record.chmod(0o644)
            owner.invoke("open", status=fixture.KILLED, cut="generation-storage-after-rename")
            current = owner.storage_record.read_bytes()
            self.assertEqual(json.loads(current)["boot"], newest)
            changed = json.loads(current)
            changed["generations"][0]["geometry"][0] -= 1
            owner.storage_record.write_bytes(gateb_storage.encode(changed))
            owner.invoke("open", status=1, reason="held: generation storage predecessor unproved")
            self.assert_status(owner, "absent")
            owner.storage_record.write_bytes(current)
            owner.invoke("open")
            self.assert_status(owner, "current")

    def test_A7_C3_exit_and_close_priority(self):
        with self.owner("C3") as owner:
            owner.reboot()
            owner.invoke("open", status=fixture.KILLED, cut="ready-before-file-sync")
            self.assert_status(owner, "absent")
            owner.assert_scratch_hold(("open",), "held: readiness is unavailable")
            # A same-boot disappearance after S5 is never an abandoned open.
            current_boot = owner.boot.read_bytes()
            owner.reboot(keep=("instance", "decompress", "diag"))
            owner.boot.write_bytes(current_boot)
            owner.assert_scratch_hold(("open",), "held: current scratch mapper absent in this boot")
            owner.reboot()
            owner.boot.write_text(fixture.fs_uuid(81) + "\n")
            owner.invoke("open")
            owner.reboot(keep=("verify",))
            owner.boot.write_text(fixture.fs_uuid(82) + "\n")
            owner.assert_scratch_hold(("open",), "earlier_boot_mapping_present_or_ambiguous")
            mapper = owner.root / "dev/mapper/upms-verify"
            present = mapper.read_bytes()
            mapper.write_text("ambiguous\n")
            try:
                owner.assert_scratch_hold(("open",), "earlier_boot_mapping_present_or_ambiguous")
            finally:
                mapper.write_bytes(present)
            owner.reboot(keep=("instance",))
            owner.boot.write_text(fixture.fs_uuid(82) + "\n")
            owner.invoke("open", status=fixture.KILLED, cut="observe-record_restart_retirement")
            self.assertEqual(owner.read().retired[-1].reason, "restart")
            self.assert_status(owner, "absent")
            owner.invoke("open")
            self.assert_status(owner, "current")

    def test_A8_T8_checker_holds_before_teardown(self):
        with self.owner("C4") as owner:
            owner.invoke("teardown")
            self.assertFalse(owner.storage_record.exists())
        for condition in ("name", "identity", "entry", "used-block", "used-inode", "view", "missing", "extra"):
            with self.subTest(condition=condition), self.owner("C4") as owner:
                name, scopes = next(iter(gateb_scratch.SCOPES.items()))
                root = owner.root / "mnt/upms" / name
                if condition == "missing":
                    (root / scopes[0].name).rename(owner.root / "replaced")
                elif condition == "extra":
                    (root / "unexpected").touch()
                else:
                    self.change_scope(owner, condition)
                if condition in ("name", "missing", "extra"):
                    reason = "held: unaccounted setup root content: " + name
                elif condition == "identity":
                    reason = "held: scratch scope identity differs"
                elif condition == "view":
                    reason = "held: scratch project view unproved"
                else:
                    reason = "scratch_scope_unproved"
                owner.assert_teardown_held(reason)
        with self.owner("C1") as owner:
            owner.invoke("setup", status=fixture.KILLED, cut="scratch-rows-verify-state-before-file-sync")
            owner.assert_teardown_held("scratch_scope_unproved")
        with self.owner("C1") as owner:
            owner.invoke("setup", status=fixture.KILLED, cut="ready-before-file-sync")
            self.assert_status(owner, "absent")
            owner.invoke("teardown")
            self.assertFalse(owner.state.exists())

    def test_A8_teardown_retry_checks_surviving_scopes(self):
        with self.owner("C4") as owner:
            owner.invoke("teardown", status=fixture.KILLED, cut="teardown-intent")
            self.change_scope(owner, "entry")
            owner.assert_teardown_held("scratch_scope_unproved")

    def test_U6_U7_last_use_precedes_checker(self):
        for action, control, args in (("authorize", "C1", ["enrollment-a"]), ("teardown", "C4", [])):
            with self.subTest(action=action), self.owner(control) as owner, patch.dict(sys.modules):
                if action == "authorize":
                    owner.stopped_live_fixture()
                owner.proc_sample(ref="fd")
                before = owner.snapshot_files()
                tool, _, _ = owner.fixture_tool()
                with patch.object(tool, "check_setup_layout", wraps=tool.check_setup_layout) as checker:
                    with self.assertRaisesRegex(ValueError, "^scratch_last_use_unproved$"):
                        tool.locked(action, args)
                    checker.assert_not_called()
                self.assertEqual(owner.snapshot_files(), before)

    def test_A10_T7_adoption_and_readiness_are_separate(self):
        with self.owner("C6") as owner:
            owner.reboot()
            owner.invoke("open", status=fixture.KILLED, cut="ready-after-rename")
            self.assert_status(owner, "current")
            owner.invoke("open")
            before = owner.snapshot_files()
            with (owner.ready.parent / "lifecycle.lock").open("rb") as shared, patch.dict(sys.modules):
                fcntl.flock(shared, fcntl.LOCK_SH)
                tool, _, locks = owner.fixture_tool()
                acquire = locks.acquire
                with patch.object(locks, "acquire", lambda *a, **kw: acquire(*a, **kw, blocking=False)):
                    with self.assertRaises(BlockingIOError):
                        tool.locked("open", [])
                self.assertEqual(owner.snapshot_files(), before)
            owner.invoke("open")
            owner.proc_sample(ref="fd")
            owner.assert_scratch_hold(("open",), "scratch_last_use_unproved")
            owner.proc_sample()
            owner.invoke("open")
            path = owner.root / "mnt/upms/verify" / gateb_scratch.SCOPES["verify"][0].name
            child = path / gateb_scratch.SCOPES["verify"][0].option_a_directories[0]
            child.mkdir(mode=0o700)
            leaf = child / "normal"
            leaf.write_bytes(b"fixture")
            root = path.parent
            key = f"user.stub_quota_{gateb_scratch.SCOPES['verify'][0].project}"
            limits = list(struct.unpack("=QQQQQQ", os.getxattr(root, key)))
            limits[4] = sum(item.stat().st_blocks * 512 for item in (path, child, leaf))
            limits[5] = 3
            os.setxattr(root, key, struct.pack("=QQQQQQ", *limits))
            owner.invoke("open")
            for kind in ("socket", "fifo", "symlink", "links", "usage", "mount", "flag", "id"):
                with self.subTest(kind=kind):
                    name = child / "unattributed"
                    with socket.socket(socket.AF_UNIX) as sock:
                        if kind == "socket":
                            sock.bind(str(name))
                        elif kind == "fifo":
                            os.mkfifo(name)
                        elif kind == "symlink":
                            name.symlink_to(leaf)
                        elif kind == "links":
                            name.hardlink_to(leaf)
                        elif kind == "usage":
                            self.change_scope(owner, "used-inode")
                        elif kind == "mount":
                            owner.mount_ids({str(child.relative_to(owner.root)): 93})
                        elif kind in ("flag", "id"):
                            fd_path = child if kind == "flag" else leaf
                            os.setxattr(fd_path, "user.stub_project",
                                        struct.pack("=IIIII8s", 0, 0, 0,
                                                    gateb_scratch.SCOPES["verify"][0].project if kind == "flag" else 91,
                                                    0, bytes(8)))
                        owner.assert_scratch_hold(("open",), "scratch_adoption_unattributed")
                        self.assert_status(owner, "current")
                        self.assertEqual(name.exists(), kind in ("socket", "fifo", "symlink", "links"))
                    name.unlink(missing_ok=True)
                    if kind == "usage":
                        os.setxattr(root, key, struct.pack("=QQQQQQ", *limits))
                    if kind == "mount":
                        owner.mount_ids({})
                    if kind in ("flag", "id"):
                        os.removexattr(fd_path, "user.stub_project")
                    owner.invoke("open")
            actual_fstat = os.fstat
            leaf_info = leaf.stat()

            def hidden_alias(fd):
                info = actual_fstat(fd)
                if os.path.samestat(info, leaf_info):
                    return SimpleNamespace(st_dev=info.st_dev, st_ino=info.st_ino, st_mode=info.st_mode,
                                           st_blocks=info.st_blocks, st_nlink=2)
                return info

            with patch.dict(sys.modules):
                tool, _, _ = owner.fixture_tool()
                with patch.object(os, "fstat", hidden_alias):
                    with self.assertRaisesRegex(ValueError, "^scratch_adoption_unattributed$"):
                        tool.locked("open", [])
            special = child / "device-fixture"
            special.touch()
            actual_stat, actual_open = os.stat, os.open

            def project_type(name, *args, **kwargs):
                if name == special.name and kwargs.get("dir_fd") is not None:
                    return SimpleNamespace(st_mode=stat.S_IFCHR | 0o600)
                return actual_stat(name, *args, **kwargs)

            def forbid_special_open(name, *args, **kwargs):
                self.assertNotEqual(name, special.name)
                return actual_open(name, *args, **kwargs)

            with patch.dict(sys.modules):
                tool, _, _ = owner.fixture_tool()
                with patch.object(os, "stat", project_type), patch.object(os, "open", forbid_special_open):
                    with self.assertRaisesRegex(ValueError, "^scratch_adoption_unattributed$"):
                        tool.locked("open", [])
            self.assertTrue(special.is_file())
            special.unlink()
            marker = owner.ready.read_bytes()
            owner.ready.write_bytes(b"malformed\n")
            self.assert_status(owner, "unproved")
            owner.ready.write_bytes(marker)
            owner.seal_owner_fixture()
            owner.assert_scratch_hold(("open",), "held: B-0d owner operation deferred")

    def test_A10_surviving_postmaster_sidecar_keeps_ordinary_result(self):
        from .test_gateb_integration import EnrolledHost

        host = EnrolledHost()
        self.addCleanup(host.doCleanups)
        host.build_host()
        host.simulate_kernel()
        host.enroll()
        owner = host.owner
        scope = next(item for item in gateb_scratch.SCOPES["verify"] if "source-socket" in item.directories)
        parent = host.paths.mounts / "verify" / scope.name / scope.directories[0]
        parent.mkdir(mode=0o700)
        endpoint = parent / ".s.PGSQL.5432"
        with socket.socket(socket.AF_UNIX) as sock:
            sock.bind(str(endpoint))
        endpoint.chmod(0o700)
        owner.assert_scratch_hold(("open",), "scratch_adoption_unattributed")
        with host.ordinary() as entry:
            self.assertTrue(entry)
        self.assert_status(owner, "current")
        self.assertTrue(endpoint.is_socket())
        owner.assert_scratch_hold(("open",), "scratch_adoption_unattributed")
        owner.reboot()
        owner.invoke("open")
        self.assert_status(owner, "current")

    def test_T3b_policy_is_sampled_at_every_tag_and_limit(self):
        for name, scopes in gateb_scratch.SCOPES.items():
            for scope in scopes:
                for effect in ("tag", "limit"):
                    with self.subTest(role=name, scope=scope.name, effect=effect), self.owner("C1") as owner:
                        boundary = f"scratch-{name}-{scope.name}-before-{effect}"
                        self.run_at(owner, "setup", boundary, lambda _: owner.pattern.write_text("|handler\n"),
                                    r"held: host memory policy violated or unknown \(core pattern\)")
                        self.assertNotIn(f"scratch-{name}-{scope.name}-after-{effect}", owner.trace_rows())
                        state = json.loads(owner.state.read_bytes())
                        self.assertTrue(state["policy_guard"])
                        self.assertIsNone(state["volumes"][name][-1].get("scope_binding"))
                        self.assert_status(owner, "absent")
                        owner.assert_no_close()

    def test_T4_v2_grammar_and_owner_readers(self):
        with self.owner("C1") as owner:
            owner.stopped_live_fixture()
            raw = owner.storage_record.read_bytes()
            wire = owner.read()
            self.assertEqual(len(gateb_host.bind_storage(wire, raw, fixture=True).current), 4)
            for field, invalid in (("version", 1), ("version", 3), ("version", True), ("extra", 0)):
                with self.subTest(field=field, value=invalid):
                    candidate = gateb_storage.encode(dict(json.loads(raw), **{field: invalid}))
                    with self.assertRaisesRegex(gateb_host.HostUnknown, "invalid or stale generation storage record"):
                        gateb_host.bind_storage(wire, candidate, fixture=True)
            bad = json.loads(raw)
            bad["generations"].pop()
            with self.assertRaisesRegex(gateb_host.HostUnknown, "invalid or stale generation storage record"):
                gateb_host.bind_storage(wire, gateb_storage.encode(bad), fixture=True)
            for field, mutate in (
                    ("missing", lambda row: row.pop("root_inodes")),
                    ("extra", lambda row: row.update(extra=0)),
                    ("unit", lambda row: row.update(hard_kib=row["hard_kib"] * 1024)),
                    ("root charge", lambda row: row.update(root_bytes=row["root_bytes"] + 1))):
                with self.subTest(field=field):
                    bad = json.loads(raw)
                    rows = bad["generations"][1]["projects"]
                    mutate(next(iter(rows.values())))
                    with self.assertRaisesRegex(gateb_host.HostUnknown, "invalid scratch scope charge or identity"):
                        gateb_host.bind_storage(wire, gateb_storage.encode(bad), fixture=True)
            for args in (("authorize", "enrollment-a"), ("activate",)):
                for change, reason in (
                    ("absent", "held: generation storage record absent"),
                    ("canonical", "held: invalid or stale generation storage record"),
                    ("join", "held: generation storage readback differs"),
                ):
                    with self.subTest(args=args, change=change):
                        if change == "absent":
                            owner.storage_record.unlink()
                        elif change == "canonical":
                            owner.storage_record.write_bytes(raw + b" ")
                        else:
                            bad = json.loads(raw)
                            bad["generations"][1]["geometry"][0] -= 1
                            owner.storage_record.write_bytes(gateb_storage.encode(bad))
                        self.assert_status(owner, "unproved")
                        before = owner.snapshot_files()
                        try:
                            owner.invoke(*args, status=1, reason=reason)
                            self.assertEqual(owner.snapshot_files(), before)
                        finally:
                            owner.storage_record.write_bytes(raw)
                scope = owner.root / "mnt/upms/verify" / gateb_scratch.SCOPES["verify"][0].name
                residue = scope / "fixture-entry"
                residue.touch()
                try:
                    owner.assert_scratch_hold(args, "scratch_scope_unproved")
                finally:
                    residue.unlink()
                owner.invoke(*args)
                if args[0] == "authorize":
                    line = owner.read().enrollment
                    owner.ledger((gateb_protocol._record("enrolled", 0, line[:4], gateb_protocol.ZERO),))

    def test_T4_teardown_uses_its_private_scope_rows(self):
        with self.owner("C4") as owner:
            owner.storage_record.unlink()
            self.assert_status(owner, "unproved")
            owner.invoke("teardown")
            self.assertFalse(owner.state.exists())
            self.assertFalse(owner.storage_record.exists())

    def test_T5_owner_scope_observations_do_not_read_privileged_quota(self):
        for action in ("status", "authorize", "activate", "teardown"):
            with self.subTest(action=action), self.owner("C1") as owner, patch.dict(sys.modules):
                if action in ("authorize", "activate"):
                    owner.stopped_live_fixture()
                else:
                    owner.invoke("setup")
                if action == "activate":
                    owner.invoke("authorize", "enrollment-a")
                    line = owner.read().enrollment
                    owner.ledger((gateb_protocol._record("enrolled", 0, line[:4], gateb_protocol.ZERO),))
                tool, _, _ = owner.fixture_tool()
                namespace = type(tool).locked.__globals__
                kernel = namespace["quota_stub"].Kernel
                control = kernel.control
                ioctl = kernel.ioctl
                observations = []
                expected = {scope.name for scopes in gateb_scratch.SCOPES.values() for scope in scopes}
                read_owner = namespace["locks"].read_owner_file
                actual_open, actual_listdir = os.open, os.listdir
                opened, enumerated, bounded = set(), set(), {}

                def observe(quota, fd, command, project, data):
                    path = Path(os.readlink(f"/proc/self/fd/{fd}"))
                    if path.name in gateb_scratch.SCOPES and path.parent == owner.root / "mnt/upms":
                        self.assert_fence(owner)
                        self.assertEqual(command, gateb_project_quota.Q_XGETQSTATV)
                        observations.append(path.name)
                    return control(quota, fd, command, project, data)

                def attributes(quota, fd, command, data):
                    mount = Path(os.readlink(f"/proc/self/fd/{quota.mount_fd}"))
                    if mount.name in gateb_scratch.SCOPES and mount.parent == owner.root / "mnt/upms":
                        self.assertEqual(command, gateb_project_quota.FSGETXATTR)
                        self.assertFalse(fcntl.fcntl(fd, fcntl.F_GETFL) & os.O_PATH)
                    return ioctl(quota, fd, command, data)

                def trace_open(path, flags, *args, **kwargs):
                    if isinstance(path, str) and path in expected:
                        self.assertIsNotNone(kwargs.get("dir_fd"))
                        self.assertEqual(flags, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
                        opened.add(path)
                    return actual_open(path, flags, *args, **kwargs)

                def trace_listdir(path):
                    if isinstance(path, int):
                        name = Path(os.readlink(f"/proc/self/fd/{path}")).name
                        if name in expected:
                            enumerated.add(name)
                    else:
                        self.assertNotIn(Path(path).name, expected)
                    return actual_listdir(path)

                def trace_read(acquisition, path, **kwargs):
                    if path in (owner.ready, owner.storage_record):
                        limit = 1024 if path == owner.ready else gateb_storage.RECORD_MAX_BYTES
                        self.assertEqual(kwargs.get("limit"), limit)
                        bounded[path] = limit
                    return read_owner(acquisition, path, **kwargs)

                args = ["enrollment-a"] if action == "authorize" else []
                with (patch.object(kernel, "control", observe), patch.object(kernel, "ioctl", attributes),
                      patch.object(os, "open", trace_open), patch.object(os, "listdir", trace_listdir),
                      patch.object(namespace["locks"], "read_owner_file", trace_read)):
                    tool.locked(action, args)
                self.assertEqual(set(observations), set(gateb_scratch.SCOPES))
                self.assertEqual(opened, expected)
                self.assertEqual(enumerated, set() if action == "status" else expected)
                if action != "teardown":
                    self.assertIn(owner.storage_record, bounded)

    def test_T5_status_refuses_each_scope_identity_change(self):
        with self.owner("C4") as owner:
            scope = gateb_scratch.SCOPES["verify"][0]
            path = owner.root / "mnt/upms/verify" / scope.name
            info = path.stat()
            previous = owner.snapshot_files()
            self.assert_status(owner, "current")
            actual_fstat = os.fstat
            for field, index, value in (("mode", 0, stat.S_IFDIR | 0o755), ("inode", 1, info.st_ino + 1),
                                        ("uid", 4, info.st_uid + 1), ("gid", 5, info.st_gid + 1)):
                with self.subTest(field=field), patch.dict(sys.modules):
                    tool, _, _ = owner.fixture_tool()

                    def altered(fd):
                        current = actual_fstat(fd)
                        if not os.path.samestat(current, info):
                            return current
                        fields = list(current)
                        fields[index] = value
                        return os.stat_result(fields)

                    with (patch.object(os, "fstat", altered), redirect_stdout(StringIO()) as status,
                          self.assertRaisesRegex(ValueError, "^held: scratch scope identity differs$")):
                        tool.locked("status", [])
                    self.assertEqual(status.getvalue(), "unproved\n")
                    self.assertEqual(owner.snapshot_files(), previous)
            for label, flag, project in (("project", gateb_project_quota.PROJINHERIT, scope.project + 1),
                                         ("inheritance", 0, scope.project)):
                with self.subTest(label=label):
                    os.setxattr(path, "user.stub_project", struct.pack("=IIIII8s", flag, 0, 0, project, 0, bytes(8)))
                    self.assert_status(owner, "unproved")
            os.setxattr(path, "user.stub_project", struct.pack(
                "=IIIII8s", gateb_project_quota.PROJINHERIT, 0, 0, scope.project, 0, bytes(8)))
            self.change_scope(owner, "identity")
            self.assert_status(owner, "unproved")
            os.removexattr(path, "user.stub_inode_generation")
            owner.mount_ids({str(path.relative_to(owner.root)): 93})
            self.assert_status(owner, "unproved")
            owner.mount_ids({})
            alias = path.with_name("relocated")
            path.rename(alias)
            self.assert_status(owner, "unproved")
            path.symlink_to(alias, target_is_directory=True)
            self.assert_status(owner, "unproved")
            path.unlink()
            alias.rename(path)
            self.assert_status(owner, "current")

    def test_T4_prepare_requires_current_v2_on_the_actual_entry(self):
        from .test_gateb_integration import EnrolledHost

        host = EnrolledHost()
        self.addCleanup(host.doCleanups)
        host.build_host()
        host.simulate_kernel()
        host.enroll()
        host.mounted_geometry = None
        record = host.owner.storage_record
        raw = record.read_bytes()
        document = json.loads(raw)
        for row in document["generations"]:
            blocks, inodes, fragment = row["geometry"]
            host.capacity_counters[host.paths.mounts / row["name"]] = SimpleNamespace(
                f_blocks=blocks, f_files=inodes, f_frsize=fragment,
                f_bavail=blocks - 256, f_bfree=blocks - 256, f_favail=inodes - 128, f_ffree=inodes - 128,
            )
        before = host.preparation_stores()
        record.unlink()
        host.command(status=3, reason="recovery_copy_scope_unbound")
        self.assertEqual(host.preparation_stores(), before)
        stale = dict(document, boot=fixture.fs_uuid(82))
        for bad in (raw + b" ", gateb_storage.encode(stale)):
            record.write_bytes(bad)
            host.command(status=3, reason="readiness_unproved")
            self.assertEqual(host.preparation_stores(), before)
        record.write_bytes(raw)
        host.command()
        self.assertEqual(host.read().ledger.records[-1].kind, "prepared")

    def test_T4_private_grammar_is_checked_before_S6(self):
        with self.owner("C1") as owner:
            owner.invoke("setup", status=fixture.KILLED, cut="before-scratch-replay-S6")
            state = json.loads(owner.state.read_bytes())
            projects = state["volumes"]["instance"][0]["storage"]["projects"]
            projects["unexpected"] = projects["live"]
            owner.state.write_bytes(gateb_storage.encode(state))
            owner.invoke("open", status=1, reason="held: malformed project evidence")
            self.assertFalse(owner.storage_record.exists())
            self.assert_status(owner, "absent")
            clean = json.loads(owner.state.read_bytes())
            del clean["volumes"]["instance"][0]["storage"]["projects"]["unexpected"]
            owner.state.write_bytes(gateb_storage.encode(clean))
            owner.invoke("open")
            self.assert_status(owner, "current")

    def test_T6_scope_root_charge_is_a_deduction(self):
        with self.owner("C1") as owner:
            owner.invoke("setup")
            document = json.loads(owner.storage_record.read_bytes())
            for entry in document["generations"][1:]:
                name = entry["name"]
                root = owner.root / "mnt/upms" / name
                info = root.stat()
                self.assertGreater(info.st_blocks, 0)
                for scope in gateb_scratch.SCOPES[name]:
                    row = entry["projects"][scope.name]
                    directory = root / scope.name
                    self.assertEqual(row["root_bytes"], directory.stat().st_blocks * 512)
                    quota = struct.unpack("=QQQQQQ", os.getxattr(root, f"user.stub_quota_{scope.project}"))
                    self.assertEqual(quota, (scope.hard_kib, 0, scope.hard_inodes, 0, row["root_bytes"], 1))
