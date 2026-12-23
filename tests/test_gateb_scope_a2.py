"""R13 r12 scope witnesses, using the owner STUB and fixture quota kernel."""

from contextlib import ExitStack, contextmanager, redirect_stdout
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
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from upms import gateb_host, gateb_project_quota, gateb_protocol, gateb_scratch, gateb_storage
from upms import upgrade

from . import test_gateb_owner as fixture


SCOPE_PAIRS = tuple((name, scope) for name, scopes in gateb_scratch.SCOPES.items() for scope in scopes)
FIRST_ROLE, FIRST_SCOPE = SCOPE_PAIRS[0]


def bind_fixture_socket(sock, path):
    # Keep the socket in the owner STUB tree even in a deep checkout.
    fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        sock.bind(f"/proc/self/fd/{fd}/{path.name}")
    finally:
        os.close(fd)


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

    def change_scope(self, owner, condition, name=FIRST_ROLE, scope=FIRST_SCOPE):
        root = owner.root / "mnt/upms" / name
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

    def test_each_scope_is_checked_at_both_replay_edges(self):
        for edge in ("S6", "S7"):
            boundary = "before-scratch-replay-" + edge
            with self.owner("C1") as owner:
                self.run_at(owner, "setup", boundary, lambda _: None)
                self.assert_status(owner, "current")
            cases = [(name, scope, "entry") for name, scope in SCOPE_PAIRS]
            if edge == "S6":
                cases.extend((name, scopes[0], "lost-found") for name, scopes in gateb_scratch.SCOPES.items())
            for name, scope, condition in cases:
                with self.subTest(edge=edge, role=name, scope=scope.name, condition=condition), self.owner("C1") as owner:
                    self.run_at(owner, "setup", boundary,
                                lambda _: self.change_scope(owner, condition, name, scope),
                                "scratch_scope_unproved")
                    self.assert_status(owner, "absent")
                    self.assertEqual(owner.storage_record.exists(), edge == "S7")
                    self.assertFalse(owner.journal.exists())
                    owner.assert_no_close()

    def test_each_scope_is_checked_during_adoption_teardown_and_status(self):
        with self.owner("C4") as owner:
            owner.invoke("open")
            self.assert_status(owner, "current")
            for name, scope in SCOPE_PAIRS:
                with self.subTest(role=name, scope=scope.name):
                    root = owner.root / "mnt/upms" / name
                    key = f"user.stub_quota_{scope.project}"
                    original = os.getxattr(root, key)
                    self.change_scope(owner, "used-inode", name, scope)
                    owner.assert_scratch_hold(("open",), "scratch_adoption_unattributed")
                    owner.assert_teardown_held("scratch_scope_unproved")
                    os.setxattr(root, key, original)
                    self.change_scope(owner, "view", name, scope)
                    self.assert_status(owner, "unproved")
                    os.setxattr(root, key, original)
                    self.assert_status(owner, "current")
            owner.invoke("teardown")
            self.assertFalse(owner.state.exists())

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
            for kind in ("socket", "fifo", "symlink", "links", "used-inode", "used-block", "mount", "flag", "id"):
                with self.subTest(kind=kind):
                    name = child / "unattributed"
                    with socket.socket(socket.AF_UNIX) as sock:
                        if kind == "socket":
                            bind_fixture_socket(sock, name)
                        elif kind == "fifo":
                            os.mkfifo(name)
                        elif kind == "symlink":
                            name.symlink_to(leaf)
                        elif kind == "links":
                            name.hardlink_to(leaf)
                        elif kind in ("used-inode", "used-block"):
                            self.change_scope(owner, kind)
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
                    if kind in ("used-inode", "used-block"):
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

    def test_adoption_checks_mount_root_nonce_and_lost_found(self):
        for name, scopes in gateb_scratch.SCOPES.items():
            with self.subTest(role=name), self.owner("C4") as owner:
                root = owner.root / "mnt/upms" / name
                lost = root / "lost+found"
                nonce = root / ".upms-nonce"
                temporary = root / ".upms-nonce.tmp"
                owner.invoke("open")
                (lost / "residue").touch()
                owner.assert_scratch_hold(("open",), "scratch_adoption_unattributed")
                (lost / "residue").unlink()
                moved = owner.root / "moved-lost"
                lost.rename(moved)
                owner.assert_scratch_hold(("open",), "scratch_adoption_unattributed")
                lost.symlink_to(root / scopes[0].name, target_is_directory=True)
                owner.assert_scratch_hold(("open",), "scratch_adoption_unattributed")
                lost.unlink()
                moved.rename(lost)
                owner.mount_ids({str(lost.relative_to(owner.root)): 93})
                owner.assert_scratch_hold(("open",), "scratch_adoption_unattributed")
                owner.mount_ids({})
                unknown = root / "unexpected"
                unknown.touch()
                owner.assert_scratch_hold(("open",), "scratch_adoption_unattributed")
                unknown.unlink()
                for path in (nonce, temporary):
                    with self.subTest(filename=path.name):
                        path.write_bytes(bytes(32))
                        owner.invoke("open")
                        alias = owner.root / "outside-link"
                        alias.hardlink_to(path)
                        owner.assert_scratch_hold(("open",), "scratch_adoption_unattributed")
                        alias.unlink()
                        path.unlink()
                        path.symlink_to("x" * 32)
                        owner.assert_scratch_hold(("open",), "scratch_adoption_unattributed")
                        path.unlink()
                        path.mkdir()
                        owner.assert_scratch_hold(("open",), "scratch_adoption_unattributed")
                        path.rmdir()
                        path.write_bytes(bytes(33))
                        owner.assert_scratch_hold(("open",), "scratch_adoption_unattributed")
                        path.write_bytes(bytes(31))
                        if path == nonce:
                            owner.assert_scratch_hold(("open",), "scratch_adoption_unattributed")
                        else:
                            owner.invoke("open")  # A cut may leave a partial temporary.
                        path.unlink()
                owner.invoke("open")

    def test_adoption_sync_name_rule_and_directory_links(self):
        with self.owner("C4") as owner, patch.dict(sys.modules):
            tool, _, _ = owner.fixture_tool()
            mounts = owner.root / "mnt/upms"
            cases = [(name, scope, "wrong-root-name", False, False) for name, scope in SCOPE_PAIRS]
            for name, scope in SCOPE_PAIRS:
                if scope.copy_suffix:
                    copy = "upms-b8-" + "a" * 64 + "-1" + scope.copy_suffix
                    cases.extend(((name, scope, copy, not scope.copy_is_file, True),
                                  (name, scope, copy, scope.copy_is_file, False)))
            for name, scope, leaf, directory, allowed in cases:
                with self.subTest(role=name, scope=scope.name, leaf=leaf, directory=directory):
                    root = mounts / name
                    path = root / scope.name
                    child = path / leaf
                    if directory:
                        child.mkdir(mode=0o700)
                    else:
                        child.touch(mode=0o600)
                    key = f"user.stub_quota_{scope.project}"
                    limits = list(struct.unpack("=QQQQQQ", os.getxattr(root, key)))
                    limits[4:] = ((path.stat().st_blocks + child.stat().st_blocks) * 512, 2)
                    os.setxattr(root, key, struct.pack("=QQQQQQ", *limits))
                    if allowed:
                        owner.invoke("open")
                    else:
                        owner.assert_scratch_hold(("open",), "scratch_adoption_unattributed")
                    if directory:
                        child.rmdir()
                    else:
                        child.unlink()
                    limits[4:] = (path.stat().st_blocks * 512, 1)
                    os.setxattr(root, key, struct.pack("=QQQQQQ", *limits))

            root = owner.root / "mnt/upms" / FIRST_ROLE
            scope = root / FIRST_SCOPE.name
            child = scope / FIRST_SCOPE.option_a_directories[0]
            child.mkdir(mode=0o700)
            info = child.stat()
            key = f"user.stub_quota_{FIRST_SCOPE.project}"
            limits = list(struct.unpack("=QQQQQQ", os.getxattr(root, key)))
            limits[4] = (scope.stat().st_blocks + info.st_blocks) * 512
            limits[5] = 2
            os.setxattr(root, key, struct.pack("=QQQQQQ", *limits))

            synced = set()
            sync_scratch = tool.sync_scratch
            open_scopes = tool.open_scratch_scopes

            def sync(fd):
                self.assert_fence(owner)
                sync_scratch(fd)
                synced.add(os.fstat(fd).st_ino)

            def walk(quota, *args):
                self.assertIn(os.fstat(quota.mount_fd).st_ino, synced)
                yield from open_scopes(quota, *args)

            # Only trace the walk after verify_storage_record has put its pins away.
            adopt = tool.adopt_scratch

            def trace_adopt():
                with patch.object(tool, "open_scratch_scopes", walk):
                    adopt()

            with patch.object(tool, "sync_scratch", sync), patch.object(tool, "adopt_scratch", trace_adopt):
                tool.locked("open", [])
            self.assertEqual(synced, {(root.parent / name).stat().st_ino for name in gateb_scratch.SCOPES})
            previous = owner.snapshot_files()
            actual = os.fstat

            def links(fd):
                measured = actual(fd)
                if os.path.samestat(measured, info):
                    return SimpleNamespace(st_blocks=measured.st_blocks, st_nlink=measured.st_nlink + 1,
                                           st_mode=measured.st_mode, st_ino=measured.st_ino, st_dev=measured.st_dev)
                return measured

            with patch.object(os, "fstat", links):
                with self.assertRaisesRegex(ValueError, "^scratch_adoption_unattributed$"):
                    tool.locked("open", [])
            self.assertEqual(owner.snapshot_files(), previous)
            owner.invoke("open")

    def test_provisioning_rechecks_growth_and_scope_charge_after_sync(self):
        boundary = f"scratch-{FIRST_ROLE}-after-syncfs"
        for target in ("control", FIRST_ROLE, FIRST_SCOPE.name, gateb_scratch.SCOPES[FIRST_ROLE][1].name):
            with self.subTest(target=target), self.owner("C1") as owner:
                def change(tool):
                    if target == "control":
                        return
                    actual = os.fstat
                    root = owner.root / "mnt/upms" / FIRST_ROLE
                    path = root if target == FIRST_ROLE else root / target
                    tampered = path.stat()

                    def observed(fd):
                        info = actual(fd)
                        if not os.path.samestat(info, tampered):
                            return info
                        value = info.st_blocks + 8 if path != root else info.st_blocks + 2**40
                        return SimpleNamespace(**{
                            name: value if name == "st_blocks" else getattr(info, name)
                            for name in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid", "st_blocks")
                        })

                    owner.enterContext(patch.object(os, "fstat", observed))

                self.run_at(owner, "setup", boundary, change,
                            None if target == "control" else "scratch_scope_unproved")
                if target == "control":
                    self.assert_status(owner, "current")
                else:
                    self.assertFalse(owner.ready.exists())
                    self.assertFalse(owner.storage_record.exists())
                    self.assertNotIn("scope_binding", json.loads(owner.state.read_text())["volumes"][FIRST_ROLE][-1])
                    owner.assert_no_close()

    def test_enrollment_checker_requires_same_held_scope_object(self):
        with self.owner("C1") as owner, patch.dict(sys.modules):
            owner.stopped_live_fixture()
            tool, _, _ = owner.fixture_tool()
            verify = tool.verify_storage_record
            before = owner.snapshot_files()

            def replace_pin(entries, *, pinned=None):
                verify(entries, pinned=pinned)
                if pinned is None:
                    return
                self.assert_fence(owner)
                held, pins = pinned
                wrong = os.open(owner.root / "mnt/upms" / FIRST_ROLE, os.O_RDONLY | os.O_DIRECTORY)
                held.callback(os.close, wrong)
                pins[FIRST_ROLE, FIRST_SCOPE.name] = wrong

            with patch.object(tool, "verify_storage_record", replace_pin):
                with self.assertRaisesRegex(ValueError, "^scratch_scope_unproved$"):
                    tool.locked("authorize", ["enrollment-a"])
            self.assertEqual(owner.snapshot_files(), before)
            owner.invoke("authorize", "enrollment-a")

    def test_T8_first_enrollment_checks_each_setup_root_condition(self):
        reason = "held: unaccounted setup root content: verify"
        for condition, expected in (("name", reason),
                                    ("missing", "held: readiness unproved: [Errno 2] No such file or directory: 'scope-anchor'"),
                                    ("extra", reason),
                                    ("entry", "scratch_scope_unproved"),
                                    ("used-block", "scratch_scope_unproved"),
                                    ("used-inode", "scratch_scope_unproved"),
                                    ("view", "held: readiness unproved: held: scratch project view unproved"),
                                    ("absent-record", "held: readiness unproved: held: generation storage record absent"),
                                    ("absent-private-rows", "held: readiness unproved: scratch_scope_unproved")):
            with self.subTest(condition=condition), self.owner("C1") as owner:
                owner.stopped_live_fixture()
                saved = owner.snapshot_files()
                owner.invoke("authorize", "enrollment-a")
                owner.restore_files(saved)
                root = owner.root / "mnt/upms/verify"
                if condition == "missing":
                    (root / FIRST_SCOPE.name).rename(owner.root / "saved-scope")
                elif condition == "extra":
                    (root / "unexpected").touch(mode=0o600)
                elif condition == "absent-record":
                    owner.storage_record.unlink()
                elif condition == "absent-private-rows":
                    state = json.loads(owner.state.read_bytes())
                    state["volumes"]["verify"][-1].pop("scope_binding")
                    owner.state.write_bytes(gateb_storage.encode(state))
                else:
                    self.change_scope(owner, condition)
                before = owner.snapshot_files()
                owner.assert_scratch_hold(("authorize", "enrollment-a"), expected)
                events = owner.trace_rows()
                self.assertFalse(any(row.startswith("validate-authorize") for row in events))
                self.assertEqual(owner.snapshot_files(), before)

    def test_A9_owner_effects_keep_their_gates_in_each_control(self):
        for control in ("C1", "C2", "C3"):
            with self.subTest(control=control), self.owner(control) as owner:
                if control != "C3":
                    owner.ledger()
                if control == "C1":
                    owner.invoke("setup")
                elif control == "C2":
                    owner.invoke("open")
                else:
                    owner.ready.unlink()
                owner.invoke("policy-check")
                prefix = owner.snapshot_files()
                owner.assert_scratch_hold(("disposition", "verify", "1"),
                                          "current_proof_required: positive key and every-copy observation unavailable")
                owner.assert_no_close()
                owner.invoke("restore", "instance")
                self.assertFalse(owner.ready.exists())
                owner.assert_owner_steps("record_owner_restore")
                owner.assert_scratch_hold(("restore", "instance"), "held: owner_restore_pending_provenance")
                owner.restore_files(prefix)
                owner.pattern.write_text("|fixture-policy\n")
                owner.invoke("policy-check", status=1, reason="core pattern")
                owner.assert_owner_steps("record_policy_incident")
                self.assertFalse(owner.ready.exists())
                incident = owner.read().incident
                refs = tuple(("scratch:" + name, number) for name, number in incident.affected)
                facts = owner.snapshot_files()
                ledger = gateb_protocol._record(
                    "policy_taint_observed", 0, (incident.identity, refs[:-1], "d" * 64), gateb_protocol.ZERO)
                ledger_path = owner.root / "external/ledger.json"
                records = tuple(gateb_protocol.decode_record(gateb_protocol._record_bytes(row))
                                for row in json.loads(ledger_path.read_bytes())["ledger"])
                owner.ledger(records, policy=(ledger,))
                owner.assert_scratch_hold(("project-policy",), "policy_incident_scope_mismatch")
                owner.restore_files(facts)
                ledger = gateb_protocol._record(
                    "policy_taint_observed", 0, (incident.identity, refs, "d" * 64), gateb_protocol.ZERO)
                owner.ledger(records, policy=(ledger,))
                owner.invoke("project-policy")
                self.assertTrue(all(item.tainted for item in owner.read().current if item.name != "instance"))
                self.assertFalse(owner.ready.exists())
                owner.assert_no_close()

    def test_malformed_installed_uuid_reply_holds_replay(self):
        for length in (16, 15):
            with self.subTest(length=length), self.owner("C1") as owner:
                def inject(tool):
                    namespace = type(tool).locked.__globals__
                    scratch_root = tool.scratch_root

                    def uuid_check(name, generation):
                        quota, rows, physical = scratch_root(name, generation)

                        def reply(fd, request, buffer):
                            self.assertEqual((fd, request), (quota.mount_fd, gateb_host._EXT4_IOC_GETFSUUID))
                            buffer[:4] = struct.pack("=I", length)

                        with (patch.dict(namespace, {"load_b0d_lock": lambda root: None,
                                                     "owner_extension": lambda *args: gateb_host}),
                              patch.object(gateb_host.fcntl, "ioctl", reply)):
                            tool.scratch_uuid(quota.mount_fd)
                        return quota, rows, physical

                    tool.scratch_root = uuid_check

                self.run_at(owner, "setup", "before-scratch-replay-S6", inject,
                            None if length == 16 else "scratch_scope_unproved")
                self.assert_status(owner, "current" if length == 16 else "absent")
                self.assertEqual(owner.storage_record.exists(), length == 16)
                owner.assert_no_close()

    def test_malformed_installed_mount_id_reply_refuses(self):
        with self.owner("C1") as owner, patch.dict(sys.modules):
            tool, _, _ = owner.fixture_tool()
            namespace = type(tool).mount_id.__globals__
            tool.host = gateb_host
            fd = 19
            reply = fixture.put(owner.root / "proc/self/fdinfo" / str(fd), "mnt_id:\t7\n")
            # Only the reader takes the installed branch, against fixture fdinfo.
            with patch.dict(namespace, STUB=False):
                self.assertEqual(tool.mount_id(fd), 7)
                reply.write_text("mnt_id:\tnot-a-number\n")
                with self.assertRaisesRegex(ValueError, "^scratch_scope_unproved$"):
                    tool.mount_id(fd)

    def test_teardown_holds_unrecorded_backing_before_any_effect(self):
        def effects(owner):
            rows = owner.commands.read_text().splitlines() if owner.commands.exists() else ()
            return [row for row in rows if not row.startswith("findmnt ")]

        for name in fixture.NAMES:
            for retry_setup in (False, True):
                with self.subTest(role=name, retry_setup=retry_setup), self.owner("C1") as owner:
                    owner.invoke("setup", cut=f"backing-created-{name}", status=fixture.KILLED)
                    before = json.loads(owner.state.read_bytes())
                    self.assertEqual(before["allocating"], name)
                    self.assertNotIn(name, before["backings"])
                    filename = name + ".img"
                    backing = owner.store / filename
                    self.assertTrue(backing.is_file())
                    backings = {path: path.stat().st_ino for path in owner.store.glob("*.img")}
                    commands = effects(owner)
                    owner.assert_scratch_hold(("teardown",), f"held: backing identity unrecorded: {filename}")
                    self.assertEqual({path: path.stat().st_ino for path in owner.store.glob("*.img")}, backings)
                    self.assertEqual(effects(owner), commands)
                    self.assertFalse(json.loads(owner.state.read_bytes()).get("teardown"))
                    backing.unlink()  # Stand-in for the owner's separate removal decision.
                    if name == "instance" and not retry_setup:
                        backing.symlink_to("missing-backing")
                        owner.assert_scratch_hold(("teardown",), f"held: backing identity unrecorded: {filename}")
                        self.assertTrue(backing.is_symlink())
                        self.assertEqual(effects(owner), commands)
                        backing.unlink()
                    if retry_setup:
                        owner.invoke("setup")
                        self.assert_status(owner, "current")
                    owner.invoke("teardown")
                    self.assertFalse(owner.state.exists())
                    self.assertEqual(list(owner.store.glob("*.img")), [])

        with self.subTest(latched_retry=True), self.owner("C1") as owner:
            name = fixture.NAMES[-1]
            filename = name + ".img"
            backing = owner.store / filename
            owner.invoke("setup", cut=f"backing-created-{name}", status=fixture.KILLED)
            backing.unlink()
            owner.invoke("teardown", cut="teardown-intent", status=fixture.KILLED)
            state = json.loads(owner.state.read_bytes())
            self.assertTrue(state["teardown"])
            self.assertNotIn(name, state["backings"])
            backing.write_bytes(b"unrecorded fixture backing")

            def snapshot_backings():
                snapshots = {}
                for path in owner.store.glob("*.img"):
                    info = path.stat()
                    snapshots[path] = (info.st_ino, info.st_ctime_ns, path.read_bytes(),
                                       {key: os.getxattr(path, key) for key in os.listxattr(path)})
                return snapshots

            backings = snapshot_backings()
            commands = effects(owner)
            owner.assert_scratch_hold(("teardown",), f"held: backing identity unrecorded: {filename}")
            self.assertEqual(snapshot_backings(), backings)
            self.assertEqual(effects(owner), commands)
            backing.unlink()
            owner.invoke("teardown")
            self.assertFalse(owner.state.exists())
            self.assertEqual(list(owner.store.glob("*.img")), [])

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
            bind_fixture_socket(sock, endpoint)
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

    def test_A10_other_adoption_residue_keeps_ordinary_and_sidecar_results(self):
        from upms import gateb_recovery
        from .test_gateb_integration import EnrolledHost

        host = EnrolledHost()
        self.addCleanup(host.doCleanups)
        host.build_host()
        host.simulate_kernel()
        host.enroll()
        owner = host.owner
        root = host.paths.mounts / "verify"
        anchor, _, _, sockets, _ = gateb_scratch.SCOPES["verify"]
        data = root / anchor.name / "anchor-data"
        source = root / sockets.name / "source-socket"
        for directory, scope in ((data, anchor), (source, sockets)):
            directory.mkdir(mode=0o700)
            key = f"user.stub_quota_{scope.project}"
            values = list(struct.unpack("=QQQQQQ", os.getxattr(root, key)))
            values[4] = (directory.stat().st_blocks + directory.parent.stat().st_blocks) * 512
            values[5] = 2
            os.setxattr(root, key, struct.pack("=QQQQQQ", *values))
        special = data / "ordinary-relation"
        real_stat = os.stat

        def device(name, *args, **kwargs):
            observed = real_stat(name, *args, **kwargs)
            if name != special.name or kwargs.get("dir_fd") is None:
                return observed
            return SimpleNamespace(st_mode=stat.S_IFCHR | 0o600)

        def check_observers():
            with host.ordinary() as entry:
                self.assertTrue(entry)
            with ExitStack() as scope:
                fd = os.open(source.parent, os.O_RDONLY | os.O_DIRECTORY)
                scope.callback(os.close, fd)
                gateb_recovery._socket_sidecars(fd, source.name, source.stat())
            self.assert_status(owner, "current")

        for kind in ("fifo", "link", "device", "usage"):
            with self.subTest(kind=kind):
                owner.invoke("open")
                check_observers()
                key = f"user.stub_quota_{anchor.project}"
                usage = os.getxattr(root, key)
                with ExitStack() as held:
                    if kind == "fifo":
                        os.mkfifo(special)
                    elif kind == "link":
                        special.symlink_to("absent")
                    elif kind == "device":
                        special.touch()
                        held.enter_context(patch.object(os, "stat", device))
                    else:
                        values = list(struct.unpack("=QQQQQQ", usage))
                        values[5] += 1
                        os.setxattr(root, key, struct.pack("=QQQQQQ", *values))
                    before = owner.snapshot_files()
                    if kind == "device":
                        with patch.dict(sys.modules):
                            tool, _, _ = owner.fixture_tool()
                            for _ in range(2):
                                with self.assertRaisesRegex(ValueError, "^scratch_adoption_unattributed$"):
                                    tool.locked("open", [])
                    else:
                        for _ in range(2):
                            owner.assert_scratch_hold(("open",), "scratch_adoption_unattributed")
                    check_observers()
                    self.assertEqual(owner.snapshot_files(), before)
                    self.assertEqual(os.path.lexists(special), kind != "usage")
                special.unlink(missing_ok=True)
                os.setxattr(root, key, usage)
        owner.invoke("open")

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
                    ("root charge", lambda row: row.update(root_bytes=row["root_bytes"] + 1)),
                    ("zero charge", lambda row: row.update(root_bytes=0)),
                    ("zero inode", lambda row: row.update(inode=0)),
                    ("negative generation", lambda row: row.update(inode_generation=-1)),
                    ("large generation", lambda row: row.update(inode_generation=2**32)),
                    ("mode", lambda row: row.update(mode=0o755)),
                    ("UID range", lambda row: row.update(uid=-1)),
                    ("GID range", lambda row: row.update(gid=-1))):
                with self.subTest(field=field):
                    bad = json.loads(raw)
                    rows = bad["generations"][1]["projects"]
                    mutate(next(iter(rows.values())))
                    with self.assertRaisesRegex(gateb_host.HostUnknown, "invalid scratch scope charge or identity"):
                        gateb_host.bind_storage(wire, gateb_storage.encode(bad), fixture=True)
            for field in ("uid", "gid"):
                with self.subTest(field=field):
                    bad = json.loads(raw)
                    projects = bad["generations"][1]["projects"]
                    row = projects[FIRST_SCOPE.name]
                    row[field] += 1
                    with self.assertRaisesRegex(ValueError, "invalid scratch scope charge or identity"):
                        gateb_storage.validate_projects(FIRST_ROLE, projects, account=(os.getuid(), os.getgid()))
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
        from .gateb_quota_stub import Kernel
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
        self.assertEqual(len(gateb_host.check_readiness(host.paths)), 4)
        expected = {("scratch:" + role, scope.name) for role, scope in SCOPE_PAIRS}
        scope_names = {name for _, name in expected}
        opened, observed = set(), set()
        actual_open, actual_control = os.open, Kernel.control

        def trace_open(path, flags, *args, **kwargs):
            if path in scope_names:
                self.assertIsInstance(kwargs.get("dir_fd"), int)
                self.assertEqual(flags, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
                opened.add(path)
            return actual_open(path, flags, *args, **kwargs)

        def trace_control(kernel, fd, command, project, data):
            self.assertEqual(command, gateb_project_quota.Q_XGETQSTATV)
            observed.add(Path(os.readlink(f"/proc/self/fd/{fd}")).name)
            return actual_control(kernel, fd, command, project, data)

        with (patch.object(os, "open", trace_open), patch.object(Kernel, "control", trace_control),
              patch.object(tempfile, "TemporaryFile", side_effect=AssertionError("scope tempfile")),
              ExitStack() as held):
            entry = upgrade._gate_b_upgrade(host.cfg, held)
            self.assertEqual({role for role in entry.session.pins if role in expected}, expected)
            for role, name in expected:
                path, fd = entry.session.pins[role, name]
                self.assertEqual(path, Path("mnt/upms") / role.removeprefix("scratch:") / name)
                self.assertTrue(os.path.samestat(os.fstat(fd), (host.root / path).stat()))
            verify = gateb_host._verify_readiness
            with patch.object(gateb_host, "_verify_readiness", wraps=verify) as sampled:
                entry.session.revalidate(entry.lock)
                sampled.assert_called_once()
            with self.assertRaisesRegex(gateb_protocol.Refused, "^gate_b_entry_operation_changed$"):
                entry._bind(disposition_only=True)
            with self.assertRaisesRegex(gateb_protocol.Refused, "^gate_b_entry_operation_changed$"):
                entry._owner_policy_observer()
        self.assertEqual(opened, scope_names)
        self.assertEqual(observed, set(gateb_scratch.SCOPES))
        self.assertEqual(host.preparation_stores(), before)
        for name in ("diag", "verify"):
            with self.subTest(role=name):
                scope = host.paths.mounts / name / gateb_scratch.SCOPES[name][0].name
                os.setxattr(scope, "user.stub_inode_generation", b"1")
                try:
                    with self.assertRaisesRegex(gateb_host.HostUnknown, "scratch scope identity differs"):
                        gateb_host.check_readiness(host.paths)
                    self.assertEqual(host.preparation_stores(), before)
                finally:
                    os.removexattr(scope, "user.stub_inode_generation")
        record.unlink()
        host.command(status=3, reason="recovery_copy_scope_unbound")
        self.assertEqual(host.preparation_stores(), before)
        stale = dict(document, boot=fixture.fs_uuid(82))
        for bad in (raw + b" ", gateb_storage.encode(stale)):
            record.write_bytes(bad)
            host.command(status=3, reason="readiness_unproved")
            self.assertEqual(host.preparation_stores(), before)
        record.write_bytes(raw)
        for role in gateb_scratch.SCOPES:
            counters = host.capacity_counters[host.paths.mounts / role]
            for charge, free in (("open-deleted", "f_favail"), ("delayed-allocation", "f_bavail")):
                with self.subTest(role=role, charge=charge), patch.object(counters, free, 0):
                    host.command(status=3, reason="prepare_capacity_unproved")
                    self.assertEqual(host.preparation_stores(), before)
                    self.assertEqual(record.read_bytes(), raw)
        host.command()
        self.assertEqual(host.read().ledger.records[-1].kind, "prepared")

    def test_T5_entry_compares_each_nonlive_allocation_pin(self):
        from upms import gateb_entry, gateb_lock
        from .test_gateb_integration import EnrolledHost

        host = EnrolledHost()
        self.addCleanup(host.doCleanups)
        host.build_host()
        host.simulate_kernel()
        host.enroll()
        stores = host.preparation_stores()
        roles = ("stage", "custody", *gateb_protocol.PROFILE_SCRATCH)
        for role in roles:
            for change in ("device", "mount"):
                with self.subTest(role=role, change=change), ExitStack() as held:
                    entry = upgrade._gate_b_upgrade(host.cfg, held)
                    entry.session.revalidate(entry.lock)
                    ready = gateb_entry._readiness(entry.lock)
                    pin = entry.session.pins[role][1]
                    stat_fd, mount_id = gateb_host._descriptor_stat, gateb_host._mount_id

                    def changed_stat(fd):
                        info = stat_fd(fd)
                        if change == "device" and fd == pin:
                            return SimpleNamespace(st_dev=0)
                        return info

                    def changed_mount(fd, paths):
                        return mount_id(fd, paths) + (1 if change == "mount" and fd == pin else 0)

                    with (patch.object(gateb_entry, "_readiness", return_value=ready),
                          patch.object(gateb_host, "_descriptor_stat", changed_stat),
                          patch.object(gateb_host, "_mount_id", changed_mount),
                          self.assertRaisesRegex(gateb_lock.LockUnavailable,
                                                 "^directory path no longer resolves to its pin$")):
                        entry.session.revalidate(entry.lock)
                    self.assertEqual(host.preparation_stores(), stores)
                    entry.lock.check()

    def test_T5_entry_refuses_changed_bound_scopes(self):
        from .test_gateb_integration import EnrolledHost

        host = EnrolledHost()
        self.addCleanup(host.doCleanups)
        host.build_host()
        host.simulate_kernel()
        host.enroll()
        stores = host.preparation_stores(), host.owner.snapshot_files()
        fstat = os.fstat

        for name, scope in SCOPE_PAIRS:
            root = host.paths.mounts / name
            path = root / scope.name
            saved = root / (scope.name + "-saved")
            original = path.stat()
            operations = ("mode", "uid", "gid", "inode", "generation", "name", "link", "id", "flag")
            for change in operations:
                with self.subTest(allocation=name, scope=scope.name, change=change), ExitStack() as held:
                    with host.ordinary() as admitted:
                        self.assertTrue(admitted)
                    if change in {"mode", "uid", "gid", "inode"}:
                        index, value = {
                            "mode": (0, stat.S_IFDIR | 0o755), "uid": (4, original.st_uid + 1),
                            "gid": (5, original.st_gid + 1), "inode": (1, original.st_ino + 1),
                        }[change]

                        def changed_stat(fd):
                            info = fstat(fd)
                            if not os.path.samestat(info, original):
                                return info
                            fields = list(info)
                            fields[index] = value
                            return os.stat_result(fields)

                        held.enter_context(patch.object(os, "fstat", changed_stat))
                    elif change in {"name", "link"}:
                        path.rename(saved)
                        held.callback(saved.rename, path)
                        if change == "link":
                            path.symlink_to(saved.name, target_is_directory=True)
                            held.callback(path.unlink)
                    elif change == "generation":
                        self.change_scope(host.owner, "identity", name, scope)
                        held.callback(os.removexattr, path, "user.stub_inode_generation")
                    else:
                        before = os.getxattr(path, "user.stub_project")
                        held.callback(os.setxattr, path, "user.stub_project", before)
                        flags = gateb_project_quota.PROJINHERIT if change == "id" else 0
                        project = scope.project + int(change == "id")
                        os.setxattr(path, "user.stub_project", struct.pack("=IIIII8x", flags, 0, 0, project, 0))
                    host.hold("readiness_unproved", host._enter_ordinary)
                    self.assertEqual((host.preparation_stores(), host.owner.snapshot_files()), stores)

        from . import gateb_quota_stub

        mountinfo = host.paths.proc / "self/mountinfo"
        original_mounts = mountinfo.read_text()
        for name in gateb_scratch.SCOPES:
            root = host.paths.mounts / name
            for change in ("second-mount", "submount", "root-id", "root-flag"):
                with self.subTest(allocation=name, change=change), ExitStack() as held:
                    with host.ordinary() as admitted:
                        self.assertTrue(admitted)
                    if change in {"second-mount", "submount"}:
                        row = next(parts for line in original_mounts.splitlines()
                                   if (parts := line.split())[4] == str(root))
                        row[0] = "999"
                        row[4] = str(host.root / "another-scratch-view" if change == "second-mount"
                                     else root / "submount")
                        if change == "submount":
                            row[2] = "99:1"
                        held.callback(mountinfo.write_text, original_mounts)
                        mountinfo.write_text(original_mounts + " ".join(row) + chr(10))
                    else:
                        key = "user.stub_project"
                        saved = gateb_quota_stub.read(root, key, b"")
                        if saved:
                            held.callback(os.setxattr, root, key, saved)
                        else:
                            held.callback(os.removexattr, root, key)
                        flags = gateb_project_quota.PROJINHERIT if change == "root-flag" else 0
                        os.setxattr(root, key, struct.pack("=IIIII8x", flags, 0, 0, int(change == "root-id"), 0))
                    host.hold("readiness_unproved", host._enter_ordinary)
                    self.assertEqual((host.preparation_stores(), host.owner.snapshot_files()), stores)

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

    def test_project_view_checks_physical_inode_total_and_counter_order(self):
        row = {"hard_kib": 40, "hard_inodes": 10}
        counts = dict(f_frsize=4096, f_blocks=10, f_bfree=7, f_bavail=6,
                      f_files=10, f_ffree=7, f_favail=6)
        physical = (100, 100, 4096)
        self.assertEqual(gateb_project_quota.scope_view(SimpleNamespace(**counts), physical, row), (12288, 3))
        for field, value in (("f_bavail", -1), ("f_bavail", 8), ("f_bfree", 11),
                             ("f_favail", -1), ("f_favail", 8), ("f_ffree", 11), ("physical inodes", 10)):
            with self.subTest(field=field, value=value):
                changed, geometry = counts.copy(), physical
                if field == "physical inodes":
                    geometry = (physical[0], value, physical[2])
                else:
                    changed[field] = value
                with self.assertRaisesRegex(ValueError, "^held: scratch project view unproved$"):
                    gateb_project_quota.scope_view(SimpleNamespace(**changed), geometry, row)
        for role, scope in SCOPE_PAIRS:
            project = {"hard_kib": scope.hard_kib, "hard_inodes": scope.hard_inodes}
            blocks = scope.hard_kib // 4
            geometry = (blocks + 1, scope.hard_inodes + 1, 4096)
            demand = gateb_host.CapacityDemand(1, 1, 4096)
            for charged in (None, "open-deleted", "delayed-allocation"):
                with self.subTest(role=role, scope=scope.name, charge=charged):
                    free_blocks = int(charged != "delayed-allocation")
                    free_inodes = int(charged != "open-deleted")
                    view = SimpleNamespace(f_blocks=blocks, f_files=scope.hard_inodes, f_frsize=4096,
                                           f_bfree=free_blocks, f_bavail=free_blocks,
                                           f_ffree=free_inodes, f_favail=free_inodes)
                    used_bytes, used_inodes = gateb_project_quota.scope_view(view, geometry, project)
                    availability = gateb_host.Availability(blocks - used_bytes // 4096,
                                                           scope.hard_inodes - used_inodes, 4096)
                    if charged is None:
                        self.assertEqual(gateb_host.require_capacity(availability, demand), availability)
                    else:
                        with self.assertRaises(gateb_host.CapacityBoundExceeded):
                            gateb_host.require_capacity(availability, demand)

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
