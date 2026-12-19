"""Isolated D4 tests for the B-3 draft. No enrolled launch or real cgroup."""

from contextlib import ExitStack
import ctypes
import errno
from hashlib import sha256
import os
from pathlib import Path
import select
import subprocess
from unittest.mock import patch

from upms import gateb_b0d_close as close
from upms import gateb_b0d_lock as locks
from upms import gateb_b3_glue as glue
from upms.gateb_b0d_launch import Birth, CLONE_INTO_CGROUP

from .test_gateb_b0d import FixtureCase, ROLE


W = Path(__file__).resolve().parents[1]
NATIVE_HARNESS = r"""
#include "gateb_b3_birth.c"

void fixture_exec(int cwd, const int pipes[3], int executable, int receipt,
                  const struct role_access *roles, size_t count)
{
    sigset_t blocked;
    if (sigfillset(&blocked) < 0 || sigprocmask(SIG_BLOCK, &blocked, NULL) < 0)
        _exit(127);
    char *const argv[] = {"fixture-workload", NULL};
    char *const envp[] = {NULL};
    child_exec(cwd, pipes, executable, receipt, roles, count, argv, envp, &blocked);
}
"""
FIXTURE_WORKLOAD = r"""
#include <errno.h>
#include <fcntl.h>
#include <unistd.h>

int main(void)
{
    if (fcntl(3, F_GETFD) >= 0 || errno != EBADF)
        return 2;
    return write(STDOUT_FILENO, "W", 1) == 1 ? 0 : 3;
}
"""


class BirthGlue(FixtureCase):
    def supervisor(self, verifier, endpoint="one", instance="same"):
        return glue.DraftSupervisor(self.fixture, verifier, self.parent, endpoint, instance)

    def pipe(self, stack):
        pair = os.pipe2(os.O_CLOEXEC)
        for fd in pair:
            stack.callback(os.close, fd)
        return pair

    def test_start_exception_latches_before_frozen_create_returns(self):
        live = self.role_pin("live")
        for failure in (OSError("after birth"), RuntimeError("after birth")):
            with self.subTest(failure=type(failure).__name__), ExitStack() as stack:
                verifier = self.activate()
                supervisor = self.supervisor(verifier)
                stdin, _ = self.pipe(stack)
                _, stdout = self.pipe(stack)
                _, stderr = self.pipe(stack)
                inputs = dict(boot="boot", attempt="a1", reachable={"live": live}, cwd_role="live",
                              pipes=(stdin, stdout, stderr), key_absent=lambda: True,
                              check_child=lambda *_: True)

                def create(_):
                    self.population(True)
                    raise failure

                try:
                    with self.assertRaises(type(failure) if isinstance(failure, RuntimeError) else locks.Held):
                        supervisor.launch(**inputs, create=create)
                    # An empty observation alone must not clear the launch hold.
                    self.population(False)
                    with self.assertRaisesRegex(locks.Held, "b0d_postlaunch_hold"):
                        supervisor.launch(**inputs, create=lambda _: self.fail("created again"))
                    with self.assertRaisesRegex(locks.Held, "b0d_postlaunch_hold"):
                        close.protected_supervisor_effect(
                            supervisor, roles=("live",), pins=(live,), references=lambda _: (),
                            authorize=lambda _: True, effect=lambda: self.fail("protected effect"),
                            sync=lambda: None, readback=lambda: True)
                    with self.assertRaisesRegex(locks.Held, "b0d_nested_acquisition_requires_borrow"):
                        with glue.owner_exclusion(self.fixture, roles=("live",)):
                            self.fail("owner received exclusive lifecycle")
                finally:
                    self.population(False)
                    supervisor.drain()

    def test_attempt_is_one_new_directory_under_pinned_parent(self):
        supervisor = self.supervisor(self.activate())
        self.addCleanup(supervisor.drain)
        group = glue._attempt_group(supervisor, "boot", "a2")
        self.addCleanup(group.close)
        group.check()
        self.assertEqual(group.path, self.group / "boot:a2")
        with self.assertRaises(FileExistsError):
            glue._attempt_group(supervisor, "boot", "a2")
        with self.assertRaisesRegex(locks.Held, "b0d_invalid_identity"):
            glue._attempt_group(supervisor, "boot", "../other")
        self.group.rename(self.group.with_name("moved"))
        self.group.mkdir()
        try:
            with self.assertRaisesRegex(locks.Held, "b0d_pin_unproved"):
                glue._attempt_group(supervisor, "boot", "a3")
            self.assertFalse((self.group / "boot:a3").exists())
        finally:
            self.group.rmdir()
            self.group.with_name("moved").rename(self.group)

    def test_owner_and_reader_use_the_same_lifecycle_inode(self):
        self.activate()
        with glue.host_reader(self.fixture) as reader:
            inode = (self.fixture.locks / "lifecycle").stat().st_ino
            self.assertEqual(reader.scope, "lifecycle")
            with self.assertRaisesRegex(locks.Held, "b0d_nested_acquisition_requires_borrow"):
                with glue.owner_exclusion(self.fixture, roles=(ROLE,)):
                    self.fail("owner received exclusive lifecycle")
        with glue.owner_exclusion(self.fixture, roles=("live", "stage", ROLE)) as (owner, use):
            owner.check()
            self.assertEqual((self.fixture.locks / "lifecycle").stat().st_ino, inode)
            self.assertEqual([token.target.name for token in use], ["use-instance", f"use-{ROLE}"])

    def compile(self, name, source, *args):
        c_file = self.root / (name + ".c")
        c_file.write_text(source)
        out = self.root / name
        subprocess.run(("cc", "-std=c11", "-Wall", "-Wextra", "-Werror", *args,
                        c_file, "-o", out), cwd=self.root, check=True, timeout=20)
        out.chmod(0o555)
        return out

    def native_exec(self, *, replace_sibling):
        workload = self.compile("workload", FIXTURE_WORKLOAD, "-static")
        library = self.compile("harness.so", NATIVE_HARNESS, "-fPIC", "-shared", "-I", W / "src/upms")
        helper = glue.NativeBirth(self.fixture, library, sha256(library.read_bytes()).hexdigest())
        native = ctypes.CDLL(str(library)).fixture_exec
        native.argtypes = [ctypes.c_int, ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_int,
                           ctypes.POINTER(glue._RoleAccess), ctypes.c_size_t]
        native.restype = None
        cwd, sibling = self.role_pin(ROLE), self.role_pin("live")
        paths = (glue._RoleAccess * 2)(glue._RoleAccess(b".", cwd.fd),
                                       glue._RoleAccess(b"../live", sibling.fd))
        digest = sha256(workload.read_bytes()).hexdigest()
        if not replace_sibling:
            print(f"B-3 fixture workload SHA-256 {digest}")
            print(f"B-3 native witness library SHA-256 {sha256(library.read_bytes()).hexdigest()}")

        with (glue.workload_descriptor(self.fixture, workload, digest, helper) as executable,
              ExitStack() as stack):
            stdin, _ = self.pipe(stack)
            output, stdout = self.pipe(stack)
            _, stderr = self.pipe(stack)
            read_receipt, receipt = self.pipe(stack)
            with self.assertRaises(OSError) as wrong_filesystem:
                helper.create(
                    Birth(CLONE_INTO_CGROUP, self.parent.pin.fd, cwd.fd,
                               (stdin, stdout, stderr), {ROLE: ".", "live": "../live"}),
                    executable, {ROLE: cwd, "live": sibling}, ("fixture-workload",), (), receipt)
            self.assertEqual(wrong_filesystem.exception.errno, errno.EINVAL)
            workload.unlink()
            workload.write_bytes(b"replacement")
            if replace_sibling:
                sibling.path.rename(sibling.path.with_name("old-live"))
                sibling.path.mkdir()
            pid = os.fork()
            if pid == 0:
                native(cwd.fd, (ctypes.c_int * 3)(stdin, stdout, stderr), executable, receipt,
                       paths, len(paths))
                os._exit(127)
            try:
                signal_fds, _, _ = select.select((read_receipt,), (), (), 3)
                if not replace_sibling:
                    self.assertEqual(signal_fds, [read_receipt])
                    self.assertEqual(os.read(read_receipt, 1), b"1")
                    self.assertEqual(select.select((output,), (), (), 3)[0], [output])
                    self.assertEqual(os.read(output, 1), b"W")
            finally:
                _, status = os.waitpid(pid, 0)
            self.assertEqual(os.waitstatus_to_exitcode(status), 126 if replace_sibling else 0)
            if replace_sibling:
                self.assertEqual(signal_fds, [])
            with self.assertRaises(OSError):
                os.pwrite(executable, b"X", 0)

    def test_native_exec_uses_sealed_bytes_after_path_replacement(self):
        self.native_exec(replace_sibling=False)

    def test_native_first_access_refuses_replaced_sibling(self):
        self.native_exec(replace_sibling=True)


class LastUseGlue(FixtureCase):
    def setUp(self):
        super().setUp()
        self.proc = self.root / "proc"
        self.pid = os.getpid()
        self.proc.mkdir()
        self.ns = self.root / "mount-namespace"
        self.ns.touch()
        self.task = self.make_task(self.pid)
        (self.proc / "self").symlink_to(str(self.pid))
        self.link_namespace(self.proc / str(self.pid), self.ns)
        self.device = os.makedev(240, 1)
        self.view = glue.ProcView(self.fixture, service_uid=os.geteuid(), devices=(self.device,))

    def link_namespace(self, task, ns):
        (task / "ns").mkdir()
        (task / "ns/mnt").symlink_to(ns)

    def make_task(self, tid):
        task = self.proc / str(self.pid) / "task" / str(tid)
        (task / "fd").mkdir(parents=True)
        (task / "stat").write_text(f"{tid} (fixture task) S " + "0 " * 18 + "123\n")
        uid = os.geteuid()
        (task / "status").write_text(f"Uid:\t{uid}\t{uid}\t{uid}\t{uid}\n")
        (task / "maps").write_text("")
        for kind in ("cwd", "root", "exe"):
            (task / kind).symlink_to(self.root)
        self.link_namespace(task, self.ns)
        return task

    def test_complete_fixture_sample_and_thread_mappings(self):
        self.assertEqual(self.view.references(()), ())
        child_tid = self.pid + 1000000
        thread = self.make_task(child_tid)
        (thread / "maps").write_text("123-456 r--p 0000 f0:01 2 /fixture-file\n")
        self.assertEqual(self.view.references(()), (close.Reference(child_tid, "map"),))

    def test_foreign_namespace_vanished_fd_and_incomplete_task_hold(self):
        target = self.task / "ns/mnt"
        target.unlink()
        target.symlink_to(self.task / "maps")
        with self.assertRaisesRegex(locks.Held, "b0d_last_use_unproved"):
            self.view.references(())
        target.unlink()
        target.symlink_to(self.ns)
        fd = self.task / "fd/9"
        fd.symlink_to(self.root / "missing")
        with self.assertRaisesRegex(locks.Held, "b0d_last_use_unproved"):
            self.view.references(())
        fd.unlink()
        fd.symlink_to(self.root.parent)
        with self.assertRaisesRegex(locks.Held, "b0d_last_use_unproved"):
            self.view.references(())
        fd.unlink()
        (self.task / "status").unlink()
        with self.assertRaisesRegex(locks.Held, "b0d_last_use_unproved"):
            self.view.references(())

    def test_last_use_consumes_producer_under_owner_locks(self):
        self.activate()
        pin = self.role_pin(ROLE)
        with glue.owner_exclusion(self.fixture, roles=(ROLE,)) as (owner, use):
            close.last_use(self.fixture, owner, use, self.parent, (pin,), self.view.references)
            (self.task / "maps").write_text("123-456 r--p 0000 f0:01 2 /fixture-file\n")
            with self.assertRaisesRegex(locks.Held, "b0d_last_use_unproved"):
                close.last_use(self.fixture, owner, use, self.parent, (pin,), self.view.references)

    def test_snapshot_disagreement_holds(self):
        with patch.object(self.view, "_scan", side_effect=[[(self.pid, 1)], [(self.pid, 2)]]):
            with self.assertRaisesRegex(locks.Held, "b0d_last_use_unproved"):
                self.view.references(())
