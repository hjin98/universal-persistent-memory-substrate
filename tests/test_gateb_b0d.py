"""Unenrolled mechanism witnesses. Kernel and owner fixture seams are explicit."""

import ctypes
import errno
import fcntl
from dataclasses import replace
from functools import lru_cache
from hashlib import sha256
import os
from pathlib import Path
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

from upms import gateb_b0d_close as close
from upms import gateb_b0d_cutover as cutover
from upms import gateb_b0d_launch as launch
from upms import gateb_b0d_lock as locks
from upms import gateb_lock as legacy
from upms import gateb_protocol as model

from . import FIXTURE_ROOT
from .test_gateb_protocol import act, enroll, evidence, initial, select as selected, settle

ROLE = model.PROFILE_SCRATCH[0]
CUTS = (
    "after_execution_fence", "after_intent", "before_unmount", "after_unmount",
    "before_mapper_close", "after_mapper_close", "before_attribution",
    "before_result_file_sync", "before_result_parent_sync", "after_result_sync",
)
RETIREMENT_CUTS = ("after_completion", "before_fence_unlink", "after_fence_unlink",
                   "after_fence_parent_sync", "after_fence_readback")


class Interrupted(Exception):
    pass


@lru_cache
def request_state(role=ROLE, state=None):
    if state is None:
        state = selected(enroll(initial()))
    for action in (model.Action.REMOVE_PATHS, model.Action.REQUEST):
        state = settle(act(state, action, role))
    return state


def fork(work):
    pid = os.fork()
    if pid == 0:
        try:
            work()
        except BaseException:
            sys.excepthook(*sys.exc_info())
            os._exit(2)
        os._exit(0)
    return pid


def read_one(fd):
    if not select.select((fd,), (), (), 5)[0]:
        raise AssertionError("fixture pipe timed out")
    return os.read(fd, 1)


class FixtureCase(unittest.TestCase):
    def setUp(self):
        self.fixture = locks.Fixture()
        self.addCleanup(self.fixture.close)
        self.root = self.fixture.root
        self.artifact = self.root / "artifact"
        self.artifact.write_bytes(b"fixture candidate")
        self.artifact.chmod(0o600)
        self.expected = {"artifact": sha256(self.artifact.read_bytes()).hexdigest()}
        self.group = self.root / "upms-alloc"
        self.group.mkdir(mode=0o700)
        (self.group / "boot:a1").mkdir(mode=0o700)
        self.events = self.group / "cgroup.events"
        self.population(False)
        self.parent = launch.Parent(self.fixture)
        self.addCleanup(self.parent.close)

    def activate(self):
        verifier = cutover.Cutover(self.fixture, self.expected)
        verifier.stage(lambda probe: not probe.switch_open, lambda probe: probe.switch_open)
        return verifier

    def population(self, populated):
        self.events.write_text(f"populated {int(populated)}\nfrozen 0\n")

    def supervisor(self, verifier, endpoint="one", instance="same"):
        return launch.Supervisor(self.fixture, verifier, self.parent, endpoint, instance)

    def role_pin(self, role):
        directory = launch.role_path(self.root, role)
        for parent in reversed(directory.parents):
            if parent != self.root and parent.is_relative_to(self.root):
                parent.mkdir(mode=0o700, exist_ok=True)
        directory.mkdir(mode=0o700, exist_ok=True)
        pin = launch.Pin(self.fixture, directory)
        self.addCleanup(pin.close)
        return pin

    def wait_ok(self, pid):
        self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), 0)

    def close_peer(self):
        return locks.acquire(self.fixture, scope="lifecycle", actor="O", mode="exclusive")


class CutoverAndLocks(FixtureCase):
    def test_held_acquisition_rechecks_the_legacy_seal(self):
        self.activate()
        with locks.acquire(self.fixture, scope="lifecycle", actor="S", mode="shared") as held:
            held.check()
            self.fixture.legacy.chmod(0o600)
            with self.assertRaisesRegex(locks.Held, "b0d_lock_identity_unproved"):
                held.check()

    def test_host_lock_names_are_provisioned_and_use_separate_ownership_rules(self):
        self.activate()
        path = self.fixture.locks / "lifecycle"
        first = path.stat()
        self.fixture.provision()
        self.assertTrue(os.path.samestat(first, path.stat()))
        self.assertEqual((first.st_uid, first.st_gid, first.st_mode & 0o777),
                         (self.fixture.owner_uid, self.fixture.gid, 0o640))
        for actor in ("S", "H"):
            with locks.acquire(self.fixture, scope="lifecycle", actor=actor, mode="shared") as held:
                self.assertTrue(os.path.samestat(first, os.fstat(held._fd)))
                self.assertEqual(fcntl.fcntl(held._fd, fcntl.F_GETFL) & os.O_ACCMODE, os.O_RDONLY)
        with self.close_peer() as held:
            self.assertTrue(os.path.samestat(first, os.fstat(held._fd)))
            self.assertEqual(fcntl.fcntl(held._fd, fcntl.F_GETFL) & os.O_ACCMODE, os.O_RDWR)
        with locks.acquire(self.fixture, scope=".lease", actor="S", mode="exclusive", target="x") as held:
            self.assertEqual(held.target.parent, self.fixture.locks / "service")
            self.assertEqual(held.target.stat().st_mode & 0o777, 0o600)
        path.unlink()
        with self.assertRaisesRegex(locks.Held, "b0d_lock_identity_unproved"):
            with self.close_peer():
                self.fail("O recreated a missing fixed inode during acquisition")
        self.assertFalse(path.exists())

    def test_wrong_seal_gid_is_refused_separately_from_service_gid(self):
        self.activate()
        self.fixture.owner_gid += 1
        with self.assertRaisesRegex(locks.Held, "b0d_mixed_lock_protocol"):
            with self.close_peer():
                self.fail("wrong legacy seal group admitted")

    def test_S_exclusive_lifecycle_is_refused(self):
        self.activate()
        with self.assertRaisesRegex(locks.Held, "b0d_lock_scope_unproved"):
            with locks.acquire(self.fixture, scope="lifecycle", actor="S", mode="exclusive"):
                self.fail("S took exclusive lifecycle")

    def test_use_roles_share_the_host_lock_across_supervisors(self):
        self.activate()
        with locks.acquire(self.fixture, scope="use", actor="S", mode="exclusive",
                           target=locks.allocation("live")) as use:
            def contend():
                for role in ("live", "stage", "custody"):
                    with self.assertRaisesRegex(locks.Held, "b0d_lock_busy"):
                        with locks.acquire(self.fixture, scope="use", actor="S", mode="shared",
                                           target=locks.allocation(role)):
                            self.fail("persistent role bypassed the common host lock")
                with locks.acquire(self.fixture, scope="use", actor="S", mode="shared",
                                   target=locks.allocation(ROLE)):
                    pass

            self.wait_ok(fork(contend))
            use.check()

    def test_C37g_old_actor_first_new_actor_first_and_stale_retry(self):
        verifier = cutover.Cutover(self.fixture, self.expected)
        with legacy.acquire(self.root, actor="H", fixture=True):
            with self.assertRaisesRegex(locks.Held, "b0d_legacy_actor_live"):
                verifier.stage(self.fail, self.fail)
            with self.assertRaisesRegex(locks.Held, "b0d_mixed_lock_protocol"):
                with self.close_peer():
                    self.fail("new protocol ran while old actors were admitted")
        with self.assertRaisesRegex(locks.Held, "b0d_cutover_held"):
            verifier.require_active()

        stale = os.open(self.fixture.legacy, os.O_RDONLY)
        self.addCleanup(os.close, stale)
        order = []

        def probe(probe):
            order.append(probe.root)
            with self.assertRaisesRegex(locks.Held, "b0d_cutover_held"):
                verifier.require_active()
            with self.assertRaises((PermissionError, legacy.LockUnavailable)):
                with legacy.acquire(self.root, fixture=True):
                    self.fail("stale actor reused old helper")
            with self.close_peer():
                return True

        verifier.stage(probe, probe)
        verifier.require_active()
        self.assertNotEqual(*order)
        self.assertEqual(os.fstat(stale).st_mode & 0o777, 0)
        with self.assertRaises((PermissionError, legacy.LockUnavailable)):
            with legacy.acquire(self.root, fixture=True):
                self.fail("stale retry entered")

    def test_ACT_wrong_hash_failed_probe_and_interruption_hold(self):
        verifier = cutover.Cutover(self.fixture, self.expected)
        self.artifact.write_bytes(b"wrong")
        with self.assertRaisesRegex(locks.Held, "b0d_artifact_unverified"):
            verifier.stage(self.fail, self.fail)
        self.artifact.write_bytes(b"fixture candidate")
        with self.assertRaisesRegex(locks.Held, "b0d_cutover_probe_failed"):
            verifier.stage(lambda _: True, lambda _: False)

        def interrupt(point):
            if point == "open_probe_complete":
                raise Interrupted

        with self.assertRaises(Interrupted):
            verifier.stage(lambda _: True, lambda _: True, cut=interrupt)
        with self.assertRaisesRegex(locks.Held, "b0d_cutover_held"):
            verifier.require_active()
        activated = self.activate()
        activated.require_active()
        self.artifact.chmod(0o666)
        with self.assertRaisesRegex(locks.Held, "b0d_artifact_unverified"):
            activated.require_active()

    def test_C37g_already_open_v7_waiter_checks_inode_mode_after_handoff(self):
        notice_r, notice_w = os.pipe()
        start_r, start_w = os.pipe()
        for descriptor in (notice_r, notice_w, start_r, start_w):
            self.addCleanup(os.close, descriptor)

        def old_waiter():
            self.assertEqual(read_one(start_r), b"X")
            flock = fcntl.flock

            def waiting(fd, operation):
                os.write(notice_w, b"P")
                return flock(fd, operation)

            fcntl.flock = waiting
            with self.assertRaisesRegex(legacy.LockUnavailable, "untrusted lifecycle lock"):
                with legacy.acquire(self.root, fixture=True):
                    self.fail("already-open legacy waiter passed the handoff")

        def cut(point):
            if point == "legacy_lock_acquired":
                os.write(start_w, b"X")
                self.assertEqual(read_one(notice_r), b"P")

        verifier = cutover.Cutover(self.fixture, self.expected)
        peer = fork(old_waiter)
        verifier.stage(lambda _: True, lambda _: True, cut=cut)
        self.wait_ok(peer)
        verifier.require_active()

    def test_C37g_borrowed_sibling_and_release_do_not_drop_lock(self):
        self.activate()
        with self.close_peer() as owner:
            owner.check()
            with self.assertRaisesRegex(locks.Held, "b0d_nested_acquisition_requires_borrow"):
                with self.close_peer():
                    self.fail("nested acquisition must borrow")
            with locks.acquire(self.fixture, scope="use", actor="O", mode="exclusive", target=ROLE):
                pass

            def contend():
                with self.assertRaisesRegex(locks.Held, "b0d_acquisition_ended"):
                    owner.check()
                with self.assertRaisesRegex(locks.Held, "b0d_lock_busy"):
                    with locks.acquire(self.fixture, scope="lifecycle", actor="S", mode="shared"):
                        self.fail("POSIX exclusion was dropped")

            self.wait_ok(fork(contend))

        def next_actor():
            with locks.acquire(self.fixture, scope="lifecycle", actor="S", mode="shared") as reader:
                reader.check()
                self.assertNotEqual(reader.identity, owner.identity)

        self.wait_ok(fork(next_actor))

    def test_instance_exclusion_across_sockets_and_distinct_instances(self):
        verifier = self.activate()
        first = self.supervisor(verifier)

        def contend():
            active = self.activate()
            with self.assertRaisesRegex(locks.Held, "b0d_lock_busy"):
                self.supervisor(active, "another-socket")
            independent = self.supervisor(active, "another-socket", "other-instance")
            independent.drain()

        try:
            self.wait_ok(fork(contend))
        finally:
            first.drain()
        self.supervisor(verifier, "another-socket").drain()

    def test_C37g_changed_inode_refuses(self):
        self.activate()
        with self.close_peer() as owner:
            owner.target.rename(owner.target.with_suffix(".old"))
            owner.target.touch(mode=0o600)
            with self.assertRaisesRegex(locks.Held, "b0d_lock_identity_unproved"):
                owner.check()


class LaunchWitnesses(FixtureCase):
    @classmethod
    def setUpClass(cls):
        workspace = tempfile.TemporaryDirectory(dir=FIXTURE_ROOT / "run", prefix="b0d-native-")
        cls.addClassCleanup(workspace.cleanup)
        source = Path(launch.__file__).with_name("gateb_b0d_birth.c")
        library = Path(workspace.name) / "birth.so"
        compiler_env = {**os.environ, "TMPDIR": workspace.name}
        subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC",
                        str(source), "-o", str(library)], env=compiler_env, check=True)
        cls.native = ctypes.CDLL(str(library))
        cls.native.upms_b0d_exec.argtypes = (ctypes.c_int, ctypes.POINTER(ctypes.c_int), ctypes.c_char_p,
                                          ctypes.POINTER(ctypes.c_char_p), ctypes.POINTER(ctypes.c_char_p))
        wrapped = Path(workspace.name) / "clone_fixture.c"
        wrapped.write_text("""
#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <linux/sched.h>
#include <signal.h>
#include <stdarg.h>
#include <stddef.h>
#include <sys/syscall.h>

struct clone_args seen;
unsigned int calls;
size_t seen_size;
int signals_blocked;

long __wrap_syscall(long number, ...)
{
    ++calls;
    if (number != SYS_clone3)
        return -1;
    sigset_t mask;
    signals_blocked = sigprocmask(SIG_SETMASK, NULL, &mask) == 0
        && sigismember(&mask, SIGUSR1) == 1 && sigismember(&mask, SIGPIPE) == 1;
    va_list arguments;
    va_start(arguments, number);
    seen = *va_arg(arguments, struct clone_args *);
    seen_size = va_arg(arguments, size_t);
    va_end(arguments);
    errno = EPERM;
    return -1;
}
""")
        library = Path(workspace.name) / "clone-contract.so"
        subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC",
                        str(source), str(wrapped), "-Wl,--wrap=syscall", "-o", str(library)],
                       env=compiler_env, check=True)
        cls.clone = ctypes.CDLL(str(library), use_errno=True)
        cls.clone.upms_b0d_clone_exec.restype = ctypes.c_long
        cls.clone.upms_b0d_clone_exec.argtypes = (ctypes.c_int, *cls.native.upms_b0d_exec.argtypes)
        program = Path(workspace.name) / "signals.c"
        program.write_text("""
#define _POSIX_C_SOURCE 200809L
#include <signal.h>

int main(void)
{
    struct sigaction action;
    sigset_t mask;
    if (sigaction(SIGPIPE, 0, &action) < 0 || action.sa_handler != SIG_DFL)
        return 3;
    if (sigprocmask(SIG_SETMASK, 0, &mask) < 0 || sigismember(&mask, SIGUSR1) != 0)
        return 4;
    return 0;
}
""")
        cls.signal_program = Path(workspace.name) / "signals"
        subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", str(program),
                        "-o", str(cls.signal_program)], env=compiler_env, check=True)

    def setUp(self):
        super().setUp()
        self.verifier = self.activate()
        self.chief = self.supervisor(self.verifier)
        self.addCleanup(self.drain)
        self.reachable = {role: self.role_pin(role) for role in (ROLE, "live")}
        for role, pin in self.reachable.items():
            (pin.path / "payload").write_text(role)
        pipes = tuple(os.pipe() for _ in range(3))
        for pair in pipes:
            for fd in pair:
                self.addCleanup(os.close, fd)
        (self.in_read, self.in_write), (self.out_read, self.out_write), (self.err_read, err_write) = pipes
        self.pipes = self.in_read, self.out_write, err_write

    def drain(self):
        if self.chief.lifecycle._fd is not None:
            self.population(False)
            self.chief.drain()

    def start(self, create, *, key=lambda: True, check=lambda *_: True):
        return self.chief.launch(boot="boot", attempt="a1", reachable=self.reachable,
                                 cwd_role=ROLE, pipes=self.pipes, key_absent=key,
                                 create=create, check_child=check)

    def test_C37e_failed_placement_and_live_key_hold_before_child(self):
        with self.assertRaisesRegex(locks.Held, "b0d_live_recovery_key"):
            self.start(self.fail, key=lambda: False)

        def denied(birth):
            self.assertEqual(birth.flags, launch.CLONE_INTO_CGROUP)
            raise OSError("fixture clone denied")

        with self.assertRaisesRegex(locks.Held, "b0d_placement_unproved"):
            self.start(denied)
        with self.assertRaisesRegex(locks.Held, "b0d_placement_unproved"):
            self.start(lambda _: 0)
        self.chief.drain()

    def test_C37e_C37f_native_clone_contract_has_separate_tables_and_no_fallback(self):
        def create(birth):
            group_fd = birth.cgroup_fd
            clone = self.clone
            pipes = (ctypes.c_int * 3)(*birth.pipes)
            mask = signal.pthread_sigmask(signal.SIG_SETMASK, [])
            try:
                self.assertEqual(clone.upms_b0d_clone_exec(group_fd, birth.cwd_fd, pipes,
                                                         b"relative", None, None), -1)
                self.assertEqual(ctypes.get_errno(), errno.EINVAL)
                self.assertEqual(ctypes.c_uint.in_dll(clone, "calls").value, 0)
                self.assertEqual(clone.upms_b0d_clone_exec(group_fd, birth.cwd_fd, pipes,
                                                         os.fsencode(self.signal_program), None, None), -1)
                self.assertEqual(ctypes.get_errno(), errno.EPERM)
                self.assertEqual(signal.pthread_sigmask(signal.SIG_BLOCK, []), set())
            finally:
                signal.pthread_sigmask(signal.SIG_SETMASK, mask)
            self.assertEqual(ctypes.c_uint.in_dll(clone, "calls").value, 1)
            self.assertEqual(ctypes.c_int.in_dll(clone, "signals_blocked").value, 1)
            seen = (ctypes.c_uint64 * 11).in_dll(clone, "seen")
            self.assertEqual(tuple(seen), (launch.CLONE_INTO_CGROUP, 0, 0, 0, signal.SIGCHLD,
                                          0, 0, 0, 0, 0, group_fd))
            self.assertEqual(ctypes.c_size_t.in_dll(clone, "seen_size").value, ctypes.sizeof(seen))
            return -1

        with self.assertRaisesRegex(locks.Held, "b0d_placement_unproved"):
            self.start(create)

    def test_native_exec_refuses_relative_executable_and_failed_chdir(self):
        cwd = self.reachable[ROLE]
        executable = cwd.path / "signals"
        shutil.copy2(self.signal_program, executable)
        for directory, path, status in (
            (cwd.fd, os.fsencode(executable), 0),
            (cwd.fd, b"signals", 126),
            (-1, os.fsencode(executable), 126),
        ):
            with self.subTest(directory=directory, path=path):
                def child():
                    signal.signal(signal.SIGPIPE, signal.SIG_IGN)
                    signal.pthread_sigmask(signal.SIG_BLOCK, [signal.SIGUSR1])
                    self.native.upms_b0d_exec(
                        directory, (ctypes.c_int * 3)(*self.pipes), path,
                        (ctypes.c_char_p * 2)(path, None), (ctypes.c_char_p * 1)(None))

                self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(fork(child), 0)[1]), status)

    def test_attempt_group_replacement_after_pinning_refuses_before_birth(self):
        pin_attempt = self.parent.attempt

        def replaced(boot, attempt):
            pin = pin_attempt(boot, attempt)
            pin.path.rename(pin.path.with_suffix(".old"))
            pin.path.mkdir(mode=0o700)
            return pin

        self.parent.attempt = replaced
        with self.assertRaisesRegex(locks.Held, "b0d_pin_unproved"):
            self.start(self.fail)

    def test_attempt_group_must_be_provisioned_before_creation(self):
        group = self.group / "boot:a1"
        group.rmdir()
        with self.assertRaisesRegex(locks.Held, "b0d_pin_unproved"):
            self.start(self.fail)
        self.assertFalse(group.exists())

    def test_duplicate_pipe_descriptors_refuse_before_birth(self):
        self.pipes = self.in_read, self.out_write, self.out_write
        with self.assertRaisesRegex(locks.Held, "b0d_pipe_unproved"):
            self.start(self.fail)

    def test_C37e_unverified_pin_refuses_before_birth(self):
        pin = self.reachable[ROLE]
        pin.path.rename(pin.path.with_name("prior"))
        pin.path.mkdir()
        with self.assertRaisesRegex(locks.Held, "b0d_pin_unproved"):
            self.start(self.fail)

    def test_same_inode_with_changed_mount_id_refuses_before_birth(self):
        read = self.fixture.mount_id
        allocation = os.fstat(self.reachable[ROLE].fd)
        try:
            self.fixture.mount_id = lambda fd: 2 if os.path.samestat(os.fstat(fd), allocation) else read(fd)
            with self.assertRaisesRegex(locks.Held, "b0d_pin_unproved"):
                self.start(self.fail)
        finally:
            self.fixture.mount_id = read

    def test_wrong_spelling_or_role_refuses_even_with_a_valid_pin(self):
        self.reachable[ROLE] = self.reachable["live"]
        with self.assertRaisesRegex(locks.Held, "b0d_pin_unproved"):
            self.start(self.fail)

    def test_S_protected_effect_excludes_even_unrelated_launches_through_readback(self):
        pin = self.reachable[ROLE]
        candidate = pin.path / "payload"
        seen = []

        def try_live_launch(*, blocked):
            def contender():
                peer = self.supervisor(self.activate(), endpoint="another", instance="unrelated")
                try:
                    def start():
                        return peer.launch(
                            boot="boot", attempt="a1", reachable={"live": self.reachable["live"]},
                            cwd_role="live", pipes=self.pipes, key_absent=lambda: True,
                            create=lambda _: 42, check_child=lambda *_: True)

                    if blocked:
                        with self.assertRaisesRegex(locks.Held, "b0d_lock_busy"):
                            start()
                    else:
                        self.assertEqual(start(), 42)
                finally:
                    peer.drain()

            self.wait_ok(fork(contender))

        def assert_excluded():
            try_live_launch(blocked=True)
            seen.append("excluded")

        def remove():
            assert_excluded()
            candidate.unlink()

        def readback():
            assert_excluded()
            return not candidate.exists()

        def run(references):
            close.protected_supervisor_effect(
                self.chief, roles=(ROLE,), pins=(pin,), references=references,
                authorize=lambda actual: actual is self.chief.lifecycle,
                effect=remove, sync=assert_excluded, readback=readback)

        with self.assertRaisesRegex(locks.Held, "b0d_last_use_unproved"):
            run(lambda _: (close.Reference(os.getpid(), "cwd"),))
        self.assertTrue(candidate.exists())
        try_live_launch(blocked=False)
        run(lambda fds: tuple(close.Reference(os.getpid(), "fd", fd) for fd in fds))
        try_live_launch(blocked=False)
        self.assertEqual(seen, ["excluded"] * 3)

    def test_S_rechecks_locks_before_readback(self):
        for lock_name in ("lifecycle", "launch-barrier", f"use-{ROLE}"):
            with self.subTest(lock_name=lock_name):
                path = self.fixture.locks / lock_name
                prior = path.with_suffix(".old")

                def sync():
                    path.rename(prior)
                    path.touch(mode=0o600)

                try:
                    with self.assertRaisesRegex(locks.Held, "b0d_lock_identity_unproved"):
                        close.protected_supervisor_effect(
                            self.chief, roles=(ROLE,), pins=(self.reachable[ROLE],),
                            references=lambda _: (), authorize=lambda _: True, effect=lambda: None,
                            sync=sync, readback=lambda: self.fail("accepted readback after losing exclusion"))
                finally:
                    if prior.exists():
                        prior.replace(path)

    def test_C37e_C37f_birth_pause_first_and_second_open_native_exec(self):
        extra = os.dup(self.chief.lifecycle._fd)
        os.set_inheritable(extra, True)
        self.addCleanup(os.close, extra)
        ready_r, ready_w = os.pipe()
        self.addCleanup(os.close, ready_r)
        self.addCleanup(os.close, ready_w)

        def create(birth):
            self.assertEqual(birth.flags, launch.CLONE_INTO_CGROUP)
            self.assertEqual(os.fstat(birth.cgroup_fd).st_ino, (self.group / "boot:a1").stat().st_ino)
            self.assertEqual(birth.paths, {ROLE: ".", "live": "../instance/live"})
            # Fixture placement is supplied. Child cannot pass the start pipe before it.
            self.population(True)

            def child():
                self.assertEqual(read_one(ready_r), b"X")
                program = (
                    "import os, stat, sys\n"
                    "assert all(stat.S_ISFIFO(os.fstat(i).st_mode) for i in range(3))\n"
                    "try: os.fstat(int(sys.argv[1]))\n"
                    "except OSError: pass\n"
                    "else:\n"
                    "    os.write(1, b'L')\n"
                    "    raise ValueError('inherited extra descriptor')\n"
                    "for item in sys.argv[2:]:\n"
                    "    expected, path = item.split('=', 1)\n"
                    "    assert sys.stdin.buffer.read(1) == b'X'\n"
                    "    assert open(path + '/payload').read() == expected\n"
                    "    os.write(1, b'Y')\n"
                )
                executable = os.fsencode(Path(sys.executable).absolute())
                args = [executable, b"-c", program.encode(), str(extra).encode(),
                        *(os.fsencode(f"{role}={path}") for role, path in birth.paths.items())]
                environment = [os.fsencode(f"{key}={os.environ[key]}")
                               for key in ("PATH", "PYTHONPATH", "UPMS_FIXTURE_SITE")]
                self.native.upms_b0d_exec(
                    birth.cwd_fd, (ctypes.c_int * 3)(*birth.pipes), executable,
                    (ctypes.c_char_p * (len(args) + 1))(*args),
                    (ctypes.c_char_p * (len(environment) + 1))(*environment))

            return fork(child)

        def verify(child, cwd, pins):
            return child > 0 and cwd is self.reachable[ROLE] and pins == self.reachable

        child = self.start(create, check=verify)

        def try_owner():
            with self.assertRaisesRegex(locks.Held, "b0d_lock_busy"):
                with self.close_peer():
                    self.fail("owner entered during paused birth or workload")

        try:
            self.wait_ok(fork(try_owner))
            os.write(ready_w, b"X")
            os.write(self.in_write, b"X")
            self.assertEqual(read_one(self.out_read), b"Y")
            self.wait_ok(fork(try_owner))
            os.write(self.in_write, b"X")
            self.assertEqual(read_one(self.out_read), b"Y")
        except BaseException as error:
            ended, status = os.waitpid(child, os.WNOHANG)
            if not ended:
                os.kill(child, signal.SIGKILL)
                _, status = os.waitpid(child, 0)
            if select.select((self.err_read,), (), (), 0)[0]:
                error.add_note(os.read(self.err_read, 4096).decode(errors="replace"))
            error.add_note(f"workload exit {os.waitstatus_to_exitcode(status)}")
            raise
        self.wait_ok(child)
        self.population(False)
        self.chief.drain()
        with self.close_peer():
            pass

    def test_C37e_failed_postlaunch_check_retains_lifecycle_until_drain(self):
        def supply_child(_):
            self.population(True)
            return 42

        with self.assertRaisesRegex(locks.Held, "b0d_postlaunch_identity_unproved"):
            self.start(supply_child, check=lambda *_: False)
        with self.assertRaisesRegex(locks.Held, "b0d_parent_populated"):
            self.chief.drain()
        self.chief.lifecycle.check()
        self.population(False)
        with self.assertRaisesRegex(locks.Held, "b0d_postlaunch_hold"):
            self.start(self.fail)
        with self.assertRaisesRegex(locks.Held, "b0d_postlaunch_hold"):
            close.protected_supervisor_effect(
                self.chief, roles=(ROLE,), pins=(self.reachable[ROLE],), references=self.fail,
                authorize=self.fail, effect=self.fail, sync=self.fail, readback=self.fail)
        self.chief.drain()
        self.chief = self.supervisor(self.verifier)
        self.assertEqual(self.start(lambda _: 42), 42)

    def test_postlaunch_observer_exception_retains_hold(self):
        def fail_check(*_):
            raise OSError("fixture child observation failed")

        with self.assertRaisesRegex(OSError, "fixture child observation failed"):
            self.start(lambda _: 42, check=fail_check)
        with self.assertRaisesRegex(locks.Held, "b0d_postlaunch_hold"):
            self.start(self.fail)

    def test_postlaunch_cleanup_exception_retains_hold(self):
        pin_attempt = self.parent.attempt

        def attempt_with_failed_cleanup(boot, attempt):
            group = pin_attempt(boot, attempt)
            cleanup = group.close

            def fail_cleanup():
                cleanup()
                raise OSError("fixture launch cleanup failed")

            group.close = fail_cleanup
            return group

        self.parent.attempt = attempt_with_failed_cleanup
        with self.assertRaisesRegex(OSError, "fixture launch cleanup failed"):
            self.start(lambda _: 42)
        with self.assertRaisesRegex(locks.Held, "b0d_postlaunch_hold"):
            self.start(self.fail)


class ParentDeath(FixtureCase):
    def test_missing_population_refuses_new_supervisor(self):
        verifier = self.activate()
        self.events.write_bytes(b"frozen 0\n")
        with self.assertRaisesRegex(locks.Held, "b0d_population_unproved"):
            self.supervisor(verifier)

    def test_C37e_C37f_supervisor_death_descendant_and_both_new_actors(self):
        self.activate()
        read_fd, write_fd = os.pipe()
        self.addCleanup(os.close, read_fd)
        self.addCleanup(os.close, write_fd)
        release_read, release_write = os.pipe()
        self.addCleanup(os.close, release_read)
        self.addCleanup(os.close, release_write)

        def old_supervisor():
            self.supervisor(self.activate())
            self.population(True)

            def descendant():
                os.write(write_fd, b"D")
                # The child cannot get the POSIX locks through an inherited fd.
                self.assertEqual(read_one(release_read), b"X")
                self.population(False)
                os.write(write_fd, b"E")

            fork(descendant)

        old = fork(old_supervisor)
        self.assertEqual(read_one(read_fd), b"D")
        self.wait_ok(old)
        try:
            with self.close_peer() as owner:
                owner.check()
                with self.assertRaisesRegex(locks.Held, "b0d_parent_populated"):
                    launch.empty_parent(self.parent)
            with self.assertRaisesRegex(locks.Held, "b0d_parent_populated"):
                self.supervisor(self.activate())
        finally:
            os.write(release_write, b"X")
        self.assertEqual(read_one(read_fd), b"E")
        self.supervisor(self.activate()).drain()

    def test_C37e_parent_observation_replacement_and_ambiguity(self):
        self.events.write_bytes(b"populated 0\npopulated 0\n")
        with self.assertRaisesRegex(locks.Held, "b0d_population_unproved"):
            self.parent.empty()
        self.group.rename(self.group.with_suffix(".old"))
        self.group.mkdir(mode=0o700)
        self.population(False)
        with self.assertRaisesRegex(locks.Held, "b0d_population_unproved"):
            self.parent.empty()


class PhysicalClose:
    """Regular files stand in for mount and mapping facts. No enrolled host exists."""

    def __init__(self, case, role=ROLE, state=None):
        self.root = case.root
        self.role = role
        self.base = request_state(role, state)
        request = model._slot(self.base, role).request
        self.scope = close.Scope(request, self.base.boot, f"fixture-mapping-{role}")
        self.mount = self.root / f"mounted-{role}"
        self.mapping = self.root / f"mapped-{role}"
        self.ready = self.root / f"ready-{role}"
        for marker in (self.mount, self.mapping, self.ready):
            marker.write_bytes(self.scope.encoded())
        self.intent = self.root / f"model-intent-{role}"
        self.done = self.root / f"model-completed-{role}"
        self.references = ()
        self.pins = (case.role_pin(role),)
        self.observed_pins = []
        self.operations = close.CloseOperations(
            self.observe, self.publish, self.exact_mounted, self.no_references, self.unmount,
            self.exact_unmounted, self.close_mapping, self.exact_absent, self.sync,
        )

    def pin_read(self, owner):
        state = self.base
        slot = model._slot(state, self.role)
        generation, = slot.generations
        if not self.ready.exists():
            state = replace(state, readiness=None)
        if self.intent.exists():
            generation = replace(generation, close_request=self.scope.request.identity)
            slot = replace(slot, close_intents=((slot.current, generation.close_request),))
        if not self.mount.exists():
            slot = replace(slot, directory=None)
        if not self.mapping.exists():
            slot = replace(slot, mapping=None)
        if self.done.exists():
            generation = replace(generation, retired_by="rekey")
            slot = replace(slot, current=None, completions=(model.Completion(self.scope.request, state.boot),))
        return model._put_slot(state, replace(slot, generations=(generation,)))

    def observe(self, owner):
        state = self.pin_read(owner)
        result = evidence(state, model.Check.CLOSE_RESULT, lock=model.LockMode.EXCLUSIVE)
        return replace(result, lifecycle_session=owner.identity)

    def publish(self, step, expected):
        if step.operation == model.Operation.WITHDRAW_RETIREMENT_READINESS:
            self.ready.unlink()
        elif step.operation == model.Operation.BEGIN_OWNER_CLOSE:
            self.intent.write_bytes(self.scope.encoded())
        elif step.operation == model.Operation.RECORD_REQUEST_COMPLETION:
            self.done.write_bytes(self.scope.encoded())
        else:
            raise AssertionError(step.operation)
        self.sync()
        return self.pin_read(None)

    def exact_mounted(self, scope, pins):
        return (scope == self.scope and self.mount.read_bytes() == self.scope.encoded()
                and self.mapping.read_bytes() == self.scope.encoded()
                and all(pin.fd is not None for pin in pins))

    def no_references(self, pins):
        self.observed_pins.append(pins)
        if not pins:
            return self.references
        if self.references is not None:
            return (*self.references, *(close.Reference(os.getpid(), "fd", fd) for fd in pins))

    def unmount(self, scope, *, flags):
        if flags != 0:
            raise AssertionError("unmount must use flags zero")
        if any(pin.fd is not None for pin in self.pins):
            raise AssertionError("actor pins remain held")
        self.mount.unlink()

    def exact_unmounted(self, scope):
        return not self.mount.exists() and self.mapping.read_bytes() == scope.encoded()

    def close_mapping(self, scope, *, deferred):
        if deferred:
            raise AssertionError("close must finish before releasing exclusion")
        self.mapping.unlink()

    def exact_absent(self, _):
        return not self.mount.exists() and not self.mapping.exists()

    def sync(self):
        for file in (self.ready, self.intent, self.done):
            if file.exists():
                with file.open("rb") as stream:
                    os.fsync(stream.fileno())
        directory = os.open(self.root, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)


class CloseWitnesses(FixtureCase):
    def setUp(self):
        super().setUp()
        self.verifier = self.activate()
        self.physical = PhysicalClose(self)

    def run_close(self, **options):
        options.setdefault("deadline", time.monotonic() + 10)
        return close.close_requested(self.fixture, self.verifier, self.parent, self.physical.scope,
                                     self.physical.pins, self.physical.operations, **options)

    def assert_no_prefix(self):
        self.assertTrue(self.physical.ready.exists())
        self.assertTrue(self.physical.mount.exists())
        self.assertTrue(self.physical.mapping.exists())
        self.assertFalse(self.physical.intent.exists())
        self.assertFalse(self.physical.done.exists())
        self.assertFalse((self.root / "close-execution").exists())

    def test_W32a_C37h_exact_model_plan_and_result_with_pin_release(self):
        scope = self.physical.scope
        self.assertEqual(self.run_close(), scope.encoded())
        self.assertFalse(self.physical.mapping.exists())
        self.assertFalse(self.physical.ready.exists())
        self.assertFalse(self.physical.mount.exists())
        self.assertTrue(self.physical.done.exists())
        self.assertTrue(self.physical.observed_pins[0])
        self.assertEqual(self.physical.observed_pins[-2:], [(), ()])
        result = close.re_report(self.fixture, self.verifier, scope.request, self.physical.observe)
        self.assertEqual(result, model.Completion(scope.request, scope.boot))
        with self.assertRaisesRegex(model.Refused, "unknown_or_incomplete_retirement_request"):
            close.re_report(self.fixture, self.verifier, replace(scope.request, identity="foreign"),
                            self.physical.observe)

    def test_completion_retires_fence_for_supervisor_and_later_close(self):
        first = self.physical
        held = []

        def observe(owner):
            held.append(owner)
            return first.observe(owner)

        first.operations = replace(first.operations, observe=observe)
        self.assertEqual(self.run_close(), first.scope.encoded())
        executor, retiree = held[-2:]
        self.assertTrue(all(owner is executor for owner in held[:-1]))
        self.assertNotEqual(executor.identity, retiree.identity)
        self.assertFalse((self.root / "close-execution").exists())
        self.supervisor(self.verifier).drain()
        state = settle(first.pin_read(None))
        state = settle(act(state, model.Action.ADOPT, ROLE))
        self.physical = PhysicalClose(self, model.PROFILE_SCRATCH[1], state)
        self.assertEqual(self.run_close(), self.physical.scope.encoded())
        self.supervisor(self.verifier).drain()
        self.assertEqual(len(tuple(self.root.glob("observed-close-*"))), 2)

    def test_completion_recovery_refuses_scope_session_and_boot_mismatch(self):
        def stop(point):
            if point == "after_completion":
                raise Interrupted

        with self.assertRaises(Interrupted):
            self.run_close(cut=stop)
        scope = self.physical.scope
        fence = self.root / "close-execution"
        observe = self.physical.observe
        for wrong in (replace(scope, request=replace(scope.request, identity="different")),
                      replace(scope, request=replace(scope.request, generation=2)),
                      replace(scope, boot="different-boot"), replace(scope, mapping="different-mapper")):
            with self.subTest(wrong=wrong):
                with self.assertRaisesRegex(locks.Held, "close_intent_binding_mismatch"):
                    close.retire_close_fence(self.fixture, self.verifier, wrong, observe)
                self.assertEqual(fence.read_bytes(), scope.encoded())

        def bad_completion_boot(owner):
            proof = observe(owner)
            slot = model._slot(proof.state, ROLE)
            slot = replace(slot, completions=(model.Completion(scope.request, "foreign-boot"),))
            return replace(proof, state=model._put_slot(proof.state, slot))

        for source, reason in (
            (bad_completion_boot, "close_intent_binding_mismatch"),
            (lambda owner: replace(observe(owner), lifecycle_session="stale"), "request_recheck_required"),
        ):
            with self.assertRaisesRegex(locks.Held, reason):
                close.retire_close_fence(self.fixture, self.verifier, scope, source)
            self.assertEqual(fence.read_bytes(), scope.encoded())
        with self.assertRaisesRegex(locks.Held, "interrupted_close"):
            self.supervisor(self.verifier)
        close.retire_close_fence(self.fixture, self.verifier, scope, observe)
        self.supervisor(self.verifier).drain()

    def test_fence_retirement_death_at_each_cut(self):
        for point in RETIREMENT_CUTS:
            with self.subTest(point=point):
                case = FixtureCase()
                case.setUp()
                try:
                    physical = PhysicalClose(case)
                    scope = physical.scope
                    verifier = case.activate()

                    def run():
                        def interrupt(cut):
                            if cut == point:
                                os.kill(os.getpid(), signal.SIGKILL)

                        close.close_requested(case.fixture, case.activate(), case.parent, scope,
                                              physical.pins, physical.operations, cut=interrupt)

                    child = fork(run)
                    self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(child, 0)[1]), -signal.SIGKILL)
                    self.assertFalse(physical.mapping.exists())
                    completion = close.re_report(case.fixture, verifier, scope.request, physical.observe)
                    self.assertEqual(completion, model.Completion(scope.request, scope.boot))
                    fenced = point in ("after_completion", "before_fence_unlink")
                    self.assertEqual((case.root / "close-execution").exists(), fenced)
                    if fenced:
                        with self.assertRaisesRegex(locks.Held, "interrupted_close"):
                            case.supervisor(verifier)
                    else:
                        case.supervisor(verifier).drain()

                    self.assertEqual(close.retire_close_fence(case.fixture, verifier, scope,
                                                             physical.observe), completion)
                    case.supervisor(verifier).drain()
                finally:
                    case.doCleanups()

    def test_fence_retirement_sync_error_and_absence_readback(self):
        fence = self.root / "close-execution"
        scope = self.physical.scope
        sync = os.fsync

        def stop(point):
            if point == "after_completion":
                raise Interrupted

        with self.assertRaises(Interrupted):
            self.run_close(cut=stop)

        def bad_sync(fd):
            if locks.identity(os.fstat(fd)) == locks.identity(self.root.stat()):
                raise OSError("fixture retirement sync failed")
            sync(fd)

        # The earlier close has already durably published completion.
        os.fsync = bad_sync
        try:
            with self.assertRaisesRegex(OSError, "fixture retirement sync failed"):
                close.retire_close_fence(self.fixture, self.verifier, scope, self.physical.observe)
        finally:
            os.fsync = sync
        self.assertFalse(fence.exists())

        def replace_fence(point):
            if point == "after_fence_parent_sync":
                fence.write_bytes(scope.encoded())
                fence.chmod(0o600)

        with self.assertRaisesRegex(locks.Held, "interrupted_close"):
            close.retire_close_fence(self.fixture, self.verifier, scope, self.physical.observe,
                                     cut=replace_fence)
        self.assertTrue(fence.exists())
        close.retire_close_fence(self.fixture, self.verifier, scope, self.physical.observe)
        self.supervisor(self.verifier).drain()

    def test_default_cutoff_expires_at_ten_before_unmount(self):
        now = 100

        def cut(point):
            nonlocal now
            if point == "before_unmount":
                now = 110

        with self.assertRaisesRegex(locks.Held, "b0d_close_deadline"):
            self.run_close(deadline=None, clock=lambda: now, cut=cut)
        self.assertTrue(self.physical.intent.exists())
        self.assertTrue(self.physical.mount.exists())
        self.assertTrue(self.physical.mapping.exists())
        self.assertFalse(self.physical.done.exists())

    def test_post_intent_last_use_repeats_with_pins(self):
        original = self.physical.operations

        def references(pins):
            if self.physical.intent.exists() and pins:
                return (close.Reference(os.getpid(), "cwd"),)
            return original.references(pins)

        self.physical.operations = replace(original, references=references)
        with self.assertRaisesRegex(locks.Held, "b0d_last_use_unproved"):
            self.run_close()
        self.assertTrue(self.physical.pins[0].fd is not None)
        self.assertTrue(self.physical.mount.exists())

    def test_last_use_rechecks_pin_identity_before_intent(self):
        pin, = self.physical.pins
        pin.path.rename(pin.path.with_suffix(".old"))
        pin.path.mkdir(mode=0o700)
        with self.assertRaisesRegex(locks.Held, "b0d_pin_unproved"):
            self.run_close()
        self.assert_no_prefix()

    def test_exact_mounted_rechecked_after_pin_release(self):
        original = self.physical.operations
        self.physical.operations = replace(original, exact_mounted=lambda scope, pins: (
            bool(pins) and original.exact_mounted(scope, pins)))
        with self.assertRaisesRegex(locks.Held, "close_readiness_unverified"):
            self.run_close()
        self.assertIsNone(self.physical.pins[0].fd)
        self.assertTrue(self.physical.mount.exists())

    def test_owner_rechecks_lock_before_attribution_file(self):
        original = self.physical.operations

        def exact_absent(scope):
            path = self.fixture.locks / "lifecycle"
            path.rename(path.with_suffix(".old"))
            path.touch(mode=0o600)
            return original.exact_absent(scope)

        self.physical.operations = replace(original, exact_absent=exact_absent)
        with self.assertRaisesRegex(locks.Held, "b0d_lock_identity_unproved"):
            self.run_close()
        self.assertFalse(self.physical.done.exists())
        self.assertEqual(tuple(self.root.glob("observed-close-*")), ())

    def test_C37a_late_populated_sample_and_unknown_last_use_change_nothing(self):
        parent_empty = self.parent.empty
        time_now = 0

        def stalled_read():
            nonlocal time_now
            time_now = 3
            return parent_empty()

        self.parent.empty = stalled_read
        with self.assertRaisesRegex(locks.Held, "b0d_close_deadline"):
            self.run_close(deadline=2, clock=lambda: time_now)
        self.parent.empty = parent_empty
        self.assert_no_prefix()
        self.physical.references = None
        with self.assertRaisesRegex(locks.Held, "b0d_last_use_unproved"):
            self.run_close()
        self.assert_no_prefix()

    def test_C37a_C37b_stalled_empty_read_holds_exclusion_and_late_zero_cannot_authorize(self):
        notice_r, notice_w = os.pipe()
        continue_r, continue_w = os.pipe()
        for fd in (notice_r, notice_w, continue_r, continue_w):
            self.addCleanup(os.close, fd)

        def owner():
            self.verifier = self.activate()
            sample = self.parent.empty
            now = 0

            def wait():
                nonlocal now
                os.write(notice_w, b"S")
                self.assertEqual(read_one(continue_r), b"X")
                now = 2
                return sample()

            self.parent.empty = wait
            with self.assertRaisesRegex(locks.Held, "b0d_close_deadline"):
                self.run_close(deadline=1, clock=lambda: now)

        process = fork(owner)
        try:
            self.assertEqual(read_one(notice_r), b"S")
            with self.assertRaisesRegex(locks.Held, "b0d_lock_busy"):
                self.supervisor(self.verifier)
            self.assert_no_prefix()
        finally:
            os.write(continue_w, b"X")
            self.wait_ok(process)
        self.assert_no_prefix()
        self.supervisor(self.verifier).drain()

    def test_C37a_C37b_successor_first_contends_then_owner_can_replan(self):
        self.supervisor(self.verifier).drain()
        successor = self.supervisor(self.verifier)

        def close_peer():
            self.verifier = self.activate()
            with self.assertRaisesRegex(locks.Held, "b0d_lock_busy"):
                self.run_close()
            self.assert_no_prefix()

        try:
            self.wait_ok(fork(close_peer))
        finally:
            successor.drain()
        self.run_close()

    def test_C37b_C37d_owner_first_stall_remains_fenced_then_death_holds(self):
        reached_r, reached_w = os.pipe()
        self.addCleanup(os.close, reached_r)
        self.addCleanup(os.close, reached_w)

        def owner():
            self.verifier = self.activate()

            def stall(point):
                if point == "after_unmount":
                    os.write(reached_w, b"S")
                    signal.pause()

            self.run_close(cut=stall)

        executor = fork(owner)
        try:
            self.assertEqual(read_one(reached_r), b"S")
            before = time.monotonic()
            with self.assertRaisesRegex(locks.Held, "b0d_lock_busy"):
                self.supervisor(self.verifier)
            self.assertLess(time.monotonic() - before, 1)
            self.assertTrue(self.physical.mapping.exists())
        finally:
            os.kill(executor, signal.SIGKILL)
            os.waitpid(executor, 0)
        with self.assertRaisesRegex(locks.Held, "interrupted_close"):
            self.supervisor(self.verifier)
        with self.assertRaisesRegex(locks.Held, "interrupted_close"):
            self.run_close()
        with self.assertRaisesRegex(locks.Held, "interrupted_close"):
            close.retire_close_fence(self.fixture, self.verifier, self.physical.scope, self.physical.observe)
        self.assertTrue(self.physical.mapping.exists())
        self.assertFalse(self.physical.done.exists())

    def test_W32a_C37c_process_death_and_recovery_at_each_cut(self):
        for point in CUTS:
            with self.subTest(point=point):
                case = FixtureCase()
                case.setUp()
                try:
                    physical = PhysicalClose(case)
                    verifier = case.activate()

                    def run():
                        active = case.activate()

                        def interrupt(cut):
                            if cut == point:
                                os.kill(os.getpid(), signal.SIGKILL)

                        close.close_requested(case.fixture, active, case.parent, physical.scope,
                                              physical.pins, physical.operations,
                                              deadline=time.monotonic() + 10, cut=interrupt)

                    child = fork(run)
                    self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(child, 0)[1]), -signal.SIGKILL)
                    self.assertEqual(physical.mount.exists(), CUTS.index(point) < 3)
                    self.assertEqual(physical.mapping.exists(), CUTS.index(point) < 5)
                    self.assertFalse(physical.done.exists())
                    with self.assertRaisesRegex(locks.Held, "interrupted_close"):
                        close.close_requested(case.fixture, verifier, case.parent, physical.scope,
                                              physical.pins, physical.operations, deadline=time.monotonic() + 10)
                    with self.assertRaisesRegex(locks.Held, "interrupted_close"):
                        case.supervisor(verifier)
                    with self.assertRaisesRegex(model.Refused, "unknown_or_incomplete_retirement_request"):
                        close.re_report(case.fixture, verifier, physical.scope.request, physical.observe)
                finally:
                    case.doCleanups()

    def test_W32a_failed_close_and_foreign_close_result_do_not_complete(self):
        observed = self.physical.observe

        def foreign(owner):
            current = observed(owner)
            proof = model.Attestation(model.Check.CLOSE_RESULT, model.Actor.OWNER_TOOL, "claimed", ROLE, 1)
            return replace(current, attestations=(*current.attestations, proof))

        def fail_mapper(_, *, deferred):
            raise OSError("fixture mapper effect failed")

        original = self.physical.operations
        self.physical.operations = replace(original, observe=foreign)
        with self.assertRaisesRegex(locks.Held, "b0d_foreign_close_result"):
            self.run_close()
        self.assert_no_prefix()
        self.physical.operations = replace(original, close_mapping=fail_mapper)
        with self.assertRaisesRegex(OSError, "fixture mapper effect failed"):
            self.run_close()
        self.assertTrue(self.physical.mapping.exists())
        self.assertFalse(self.physical.done.exists())

    def test_W32a_model_intent_without_execution_file_takes_precedence(self):
        self.physical.intent.write_bytes(self.physical.scope.encoded())
        for location in ("mounted", "unmounted", "absent"):
            with self.subTest(location=location):
                if location == "unmounted":
                    self.physical.mount.unlink()
                elif location == "absent":
                    self.physical.mapping.unlink()
                with self.assertRaisesRegex(locks.Held, "interrupted_close"):
                    self.run_close()
                self.assertFalse((self.root / "close-execution").exists())
                self.assertFalse(self.physical.done.exists())

    def test_W32a_result_sync_error_leaves_no_completion_even_on_retry(self):
        def fail_sync(point):
            if point == "before_result_parent_sync":
                raise OSError("fixture directory sync failure")

        with self.assertRaisesRegex(OSError, "fixture directory sync failure"):
            self.run_close(cut=fail_sync)
        self.assertFalse(self.physical.mapping.exists())
        self.assertFalse(self.physical.done.exists())
        with self.assertRaisesRegex(locks.Held, "interrupted_close"):
            self.run_close()

    def test_W32b_boot_split_holds_without_physical_effect(self):
        for earlier in (False, True):
            for mapping in ("usable", "incomplete", "absent", "ambiguous"):
                with self.subTest(earlier=earlier, mapping=mapping):
                    if not earlier:
                        with self.assertRaisesRegex(locks.Held, "interrupted_close"):
                            close.authorize_boot_observation(interrupted_close=True, earlier_boot=False,
                                                             mapping=mapping)
                    if earlier and mapping == "absent":
                        close.authorize_boot_observation(interrupted_close=True, earlier_boot=True,
                                                         mapping=mapping)
                    if (earlier and mapping == "absent") or (not earlier and mapping in ("usable", "absent")):
                        close.authorize_boot_observation(interrupted_close=False, earlier_boot=earlier,
                                                         mapping=mapping)
                    else:
                        reason = ("earlier_boot_mapping_present_or_ambiguous" if earlier else
                                  "unpublished_mapping_unverified")
                        with self.assertRaisesRegex(locks.Held, reason):
                            close.authorize_boot_observation(interrupted_close=False, earlier_boot=earlier,
                                                             mapping=mapping)
        self.assert_no_prefix()
