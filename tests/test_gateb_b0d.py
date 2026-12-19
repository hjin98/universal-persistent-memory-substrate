"""Unenrolled mechanism witnesses. Kernel and owner fixture seams are explicit."""

import ctypes
import fcntl
from dataclasses import replace
from functools import lru_cache
from hashlib import sha256
import os
from pathlib import Path
import select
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


class Interrupted(Exception):
    pass


@lru_cache
def request_state():
    state = selected(enroll(initial()))
    for action in (model.Action.REMOVE_PATHS, model.Action.REQUEST):
        state = settle(act(state, action, ROLE))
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
        directory = self.root / "alloc" / role
        directory.parent.mkdir(mode=0o700, exist_ok=True)
        directory.mkdir(mode=0o700, exist_ok=True)
        pin = launch.Pin(self.fixture, directory)
        self.addCleanup(pin.close)
        return pin

    def wait_ok(self, pid):
        self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), 0)

    def close_peer(self):
        return locks.acquire(self.fixture, scope="lifecycle", actor="O", mode="exclusive")


class CutoverAndLocks(FixtureCase):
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
#include <errno.h>
#include <linux/sched.h>
#include <stdarg.h>
#include <stddef.h>
#include <sys/syscall.h>

struct clone_args seen;
unsigned int calls;
size_t seen_size;

long __wrap_syscall(long number, ...)
{
    ++calls;
    if (number != SYS_clone3)
        return -1;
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

    def setUp(self):
        super().setUp()
        self.verifier = self.activate()
        self.chief = self.supervisor(self.verifier)
        self.addCleanup(self.drain)
        self.reachable = {role: self.role_pin(role) for role in (ROLE, "live")}
        for pin in self.reachable.values():
            (pin.path / "payload").write_text(pin.path.name)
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
            self.assertEqual(clone.upms_b0d_clone_exec(group_fd, birth.cwd_fd, pipes, None, None, None), -1)
            self.assertEqual(ctypes.c_uint.in_dll(clone, "calls").value, 1)
            seen = (ctypes.c_uint64 * 11).in_dll(clone, "seen")
            self.assertEqual(tuple(seen), (launch.CLONE_INTO_CGROUP, 0, 0, 0, signal.SIGCHLD,
                                          0, 0, 0, 0, 0, group_fd))
            self.assertEqual(ctypes.c_size_t.in_dll(clone, "seen_size").value, ctypes.sizeof(seen))
            return -1

        with self.assertRaisesRegex(locks.Held, "b0d_placement_unproved"):
            self.start(create)

    def test_C37e_unverified_pin_refuses_before_birth(self):
        pin = self.reachable[ROLE]
        pin.path.rename(pin.path.with_name("prior"))
        pin.path.mkdir()
        with self.assertRaisesRegex(locks.Held, "b0d_pin_unproved"):
            self.start(self.fail)

    def test_S_protected_effect_excludes_even_unrelated_launches_through_readback(self):
        pin = self.reachable[ROLE]
        candidate = pin.path / "payload"
        seen = []

        def assert_excluded():
            with self.assertRaisesRegex(locks.Held, "b0d_nested_acquisition_requires_borrow"):
                self.start(self.fail)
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
        run(lambda fds: tuple(close.Reference(os.getpid(), "fd", fd) for fd in fds))
        self.assertEqual(seen, ["excluded"] * 3)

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
                    "for path, expected in zip(sys.argv[2:], ('scratch:verify', 'live')):\n"
                    "    assert sys.stdin.buffer.read(1) == b'X'\n"
                    "    assert open(path + '/payload').read() == expected\n"
                    "    os.write(1, b'Y')\n"
                )
                executable = os.fsencode(Path(sys.executable).absolute())
                args = [executable, b"-c", program.encode(), str(extra).encode(),
                        *(os.fsencode(path) for path in birth.paths)]
                environment = [os.fsencode(f"{key}={os.environ[key]}")
                               for key in ("PATH", "PYTHONPATH", "UPMS_FIXTURE_SITE")]
                self.native.upms_b0d_exec(
                    birth.cwd_fd, (ctypes.c_int * 3)(*birth.pipes), executable,
                    (ctypes.c_char_p * (len(args) + 1))(*args),
                    (ctypes.c_char_p * (len(environment) + 1))(*environment))

            return fork(child)

        def verify(child, cwd, pins):
            return child > 0 and cwd is self.reachable[ROLE] and len(pins) == 2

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


class ParentDeath(FixtureCase):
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

    def __init__(self, case):
        self.root = case.root
        self.base = request_state()
        request = model._slot(self.base, ROLE).request
        self.scope = close.Scope(request, self.base.boot, "fixture-mapping")
        self.mount = self.root / "mounted"
        self.mapping = self.root / "mapped"
        self.ready = self.root / "ready"
        for marker in (self.mount, self.mapping, self.ready):
            marker.write_bytes(self.scope.encoded())
        self.intent = self.root / "model-intent"
        self.done = self.root / "model-completed"
        self.references = ()
        self.pins = (case.role_pin(ROLE),)
        self.observed_pins = []
        self.operations = close.CloseOperations(
            self.observe, self.publish, self.exact_mounted, self.no_references, self.unmount,
            self.exact_unmounted, self.close_mapping, self.exact_absent, self.sync,
        )

    def pin_read(self, owner):
        state = self.base
        slot = model._slot(state, ROLE)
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
