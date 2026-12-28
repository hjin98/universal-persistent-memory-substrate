"""Isolated D4 tests for the B-3 draft. No enrolled launch or real cgroup."""

import ast
from concurrent.futures import Future
from contextlib import ExitStack, nullcontext
import ast
import ctypes
from dataclasses import replace
from datetime import datetime, timezone
import errno
import fcntl
from hashlib import sha256
import inspect
from io import BytesIO
import json
import os
import pwd
from pathlib import Path
import re
import resource
import select
import signal
import shutil
import socket
import stat
import struct
import subprocess
import sys
import tarfile
import threading
import time
from textwrap import dedent
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, call, patch

import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo

from upms import gateb_b0d_close as close
from upms import gateb_b0d_lock as locks
from upms import gateb_b0d_launch as launch_module
from upms import gateb_b3_capacity as capacity
from upms import gateb_b3_workload as workload_module
from upms import gateb_b3_glue as glue
from upms import gateb_b3_helper as helper
from upms.gateb_b3_capacity import AnchorPace, stopped_control
from upms.db import migrate
from upms import archive, backup, daemon, gateb_entry, gateb_host, gateb_protocol, gateb_recovery, gateb_scratch, restore, upgrade
from upms import upgrade_capture, upgrade_custody, upgrade_image, upgrade_log, upgrade_roles, upgrade_source
from upms.committer import Committer
from upms.ids import new_id
from upms.gateb_b3_workload import (ANCHOR_SCOPE, SELECTION_SCOPE, VERIFIER_SCOPE, PROGRAMS, SOURCE_SETTINGS, PostgresEndpoint,
                                   Workload, admit_source_catalog, capacity_settings,
                                   check_capacity_settings, check_source_settings)
from upms.gateb_b0d_launch import (Birth, CLONE_INTO_CGROUP, LIVE_PG, SOURCE_SOCKET, SOURCE_SOCKETS,
                                  SOURCE_TMP, LivePgPin, Pin)
from upms.gateb_lock import trusted_directory
from upms.gateb_first_write import _crc32c, stopped_system_identifier, system_identifier
from upms.gateb_project_quota import FSGETXATTR, PROJINHERIT, ProjectQuota

from . import gateb_quota_stub, gateb_sparse
from .test_gateb_b0d import FixtureCase, ROLE, fork


W = Path(__file__).resolve().parents[1]


class FreshFixture:
    """Run helper tests in an interpreter with a fixture-owned exec environment."""

    def run(self, result=None):
        if os.environ.get("UPMS_B3_FIXTURE_EXEC") == "1":
            return super().run(result)
        result = self.defaultTestResult() if result is None else result
        result.startTest(self)
        try:
            env = {
                "LC_ALL": "C", "TZ": "UTC", "PATH": os.defpath,
                "PYTHONPATH": os.pathsep.join(str(Path(entry).resolve()) for entry in sys.path if entry),
                "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": os.environ.get("TMPDIR", str(W)),
                "UPMS_B3_FIXTURE_EXEC": "1",
            }
            for name in ("UPMS_B3_RELOCATABLE_PG", "UPMS_B3_PATCHELF"):
                if name in os.environ:
                    env[name] = os.environ[name]
            if self._testMethodName == "test_start_refuses_unset_original_exec_name":
                env["B3_ORIGINAL_CANARY"] = "fixture-value"
            run = subprocess.run(
                (sys.executable, "-m", "tests", self.id()), env=env, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, text=True, timeout=240,
            )
            if run.returncode:
                self.fail(run.stdout)
            if "skipped=1" in run.stdout:
                result.addSkip(self, run.stdout)
            else:
                for line in run.stdout.splitlines():
                    if line.startswith("E24 ") or line.startswith("B-3 "):
                        print(line, flush=True)
                result.addSuccess(self)
        except self.failureException:
            result.addFailure(self, sys.exc_info())
        except Exception:
            result.addError(self, sys.exc_info())
        finally:
            result.stopTest(self)
        return result


def memory_canaries(pid, canaries):
    """Scan private writable mappings and the exact exec input surfaces."""
    proc = Path("/proc") / str(pid)
    found = set()
    for name in ("environ", "cmdline"):
        content = (proc / name).read_bytes()
        found.update(key for key in canaries if key in content)
    with (proc / "mem").open("rb", buffering=0) as memory:
        width = max(map(len, canaries))
        for line in (proc / "maps").read_text().splitlines():
            extent, mode, *_ = line.split(maxsplit=5)
            if mode != "rw-p":
                continue
            start, end = (int(value, 16) for value in extent.split("-"))
            overlap = b""
            while start < end:
                data = os.pread(memory.fileno(), min(512 * 1024, end - start), start)
                if not data:
                    raise AssertionError("incomplete fixture memory read")
                chunk = overlap + data
                found.update(key for key in canaries if key in chunk)
                overlap = chunk[-width:]
                start += len(data)
    return found


def until(predicate, seconds=12):
    deadline = time.monotonic() + seconds
    while not predicate():
        if time.monotonic() > deadline:
            raise AssertionError("fixture boundary timed out")
        time.sleep(0.01)
NATIVE_HARNESS = r"""
#include "gateb_b3_birth.c"

void fixture_exec(int cwd, const int pipes[3], const char *executable, int receipt,
                  const struct role_access *roles, size_t count)
{
    sigset_t blocked;
    if (sigfillset(&blocked) < 0 || sigprocmask(SIG_BLOCK, &blocked, NULL) < 0)
        _exit(127);
    char *const argv[] = {(char *)executable, NULL};
    char *const envp[] = {NULL};
    child_exec(cwd, pipes, executable, receipt, roles, count, argv, envp, &blocked);
}
"""
FIXTURE_WORKLOAD = r"""
#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdlib.h>
#include <unistd.h>

int main(void)
{
    for (int fd = 3; fd < 1024; ++fd) {
        if (fcntl(fd, F_GETFD) >= 0 || errno != EBADF)
            return 2;
    }
    struct sigaction action;
    if (sigaction(SIGPIPE, NULL, &action) < 0 || action.sa_handler != SIG_DFL)
        return 4;
    sigset_t mask;
    if (sigprocmask(SIG_SETMASK, NULL, &mask) < 0 || sigismember(&mask, SIGUSR1) != 0)
        return 5;
    return write(STDOUT_FILENO, "W", 1) == 1 ? 0 : 3;
}
"""


class BirthGlue(FixtureCase):
    def supervisor(self, verifier, endpoint="one", instance="same"):
        return glue.DraftSupervisor(self.fixture, verifier, self.parent, endpoint, instance)

    def test_supervisor_admission_requires_preintake_latch(self):
        candidate = self.supervisor(self.activate())
        with (patch.object(glue, "key_absent", return_value=False),
              patch.object(glue.Supervisor, "launch", side_effect=lambda **kw: kw["key_absent"]())):
            self.assertFalse(candidate.launch(create=Mock(), key_absent=lambda: True))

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
        with self.assertRaisesRegex(locks.Held, "b3_attempt_name_in_use"):
            glue._attempt_group(supervisor, "boot", "a2")
        with self.assertRaisesRegex(locks.Held, "b0d_invalid_identity"):
            glue._attempt_group(supervisor, "boot", "../other")
        self.group.rename(self.group.with_name("moved"))
        self.group.mkdir()
        try:
            with patch.object(glue.os, "mkdir", wraps=os.mkdir) as create:
                with self.assertRaisesRegex(locks.Held, "b0d_pin_unproved"):
                    glue._attempt_group(supervisor, "boot", "a3")
                create.assert_not_called()
            self.assertFalse((self.group / "boot:a3").exists())
        finally:
            self.group.rmdir()
            self.group.with_name("moved").rename(self.group)

    def test_attempt_creation_after_parent_change_removes_only_new_empty_group(self):
        supervisor = self.supervisor(self.activate())
        self.addCleanup(supervisor.drain)
        old = self.group.with_name("old-parent")
        mkdir = os.mkdir

        def replace(name, *args, **kwargs):
            self.group.rename(old)
            mkdir(self.group, mode=0o700)
            return mkdir(name, *args, **kwargs)

        try:
            with patch.object(glue.os, "mkdir", side_effect=replace):
                with self.assertRaisesRegex(locks.Held, "b0d_pin_unproved"):
                    glue._attempt_group(supervisor, "boot", "a2")
            self.assertFalse((old / "boot:a2").exists())
            self.assertFalse((self.group / "boot:a2").exists())
        finally:
            if old.exists():
                self.group.rmdir()
                old.rename(self.group)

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
        native = helper.native.fixture_exec
        native.argtypes = [ctypes.c_int, ctypes.POINTER(ctypes.c_int), ctypes.c_char_p, ctypes.c_int,
                           ctypes.POINTER(glue._RoleAccess), ctypes.c_size_t]
        native.restype = None
        cwd, sibling = self.role_pin(ROLE), self.role_pin("live")
        paths = (glue._RoleAccess * 2)(glue._RoleAccess(b".", cwd.fd),
                                       glue._RoleAccess(b"../instance/live", sibling.fd))
        digest = sha256(workload.read_bytes()).hexdigest()
        if not replace_sibling:
            print(f"B-3 fixture workload SHA-256 {digest}")
            print(f"B-3 native witness library SHA-256 {sha256(library.read_bytes()).hexdigest()}")

        with (glue._payload(self.fixture, workload, digest),
              ExitStack() as stack):
            stdin, _ = self.pipe(stack)
            output, stdout = self.pipe(stack)
            _, stderr = self.pipe(stack)
            read_receipt, receipt = self.pipe(stack)
            with self.assertRaises(OSError) as wrong_filesystem:
                helper.create(
                    Birth(CLONE_INTO_CGROUP, self.parent.pin.fd, cwd.fd,
                               (stdin, stdout, stderr), {ROLE: ".", "live": "../instance/live"}),
                    workload, {ROLE: cwd, "live": sibling}, (str(workload),), (), receipt)
            self.assertEqual(wrong_filesystem.exception.errno, errno.EINVAL)
            if replace_sibling:
                sibling.path.rename(sibling.path.with_name("old-live"))
                sibling.path.mkdir()
            pid = os.fork()
            if pid == 0:
                os.set_inheritable(output, True)
                signal.signal(signal.SIGPIPE, signal.SIG_IGN)
                signal.pthread_sigmask(signal.SIG_BLOCK, (signal.SIGUSR1,))
                native(cwd.fd, (ctypes.c_int * 3)(stdin, stdout, stderr), os.fsencode(workload), receipt,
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

    def test_native_exec_uses_protected_path_and_resets_child_state(self):
        self.native_exec(replace_sibling=False)

    def test_native_first_access_refuses_replaced_sibling(self):
        self.native_exec(replace_sibling=True)

    def test_start_composes_authority_birth_receipt_and_readback(self):
        workload = self.compile("workload", FIXTURE_WORKLOAD, "-static")
        digest = sha256(workload.read_bytes()).hexdigest()
        cwd, sibling = self.role_pin(ROLE), self.role_pin("live")
        child = 700001
        process = self.root / "proc" / str(child)
        process.mkdir(parents=True)
        (process / "stat").write_text(f"{child} (fixture child) S " + "0 " * 18 + "17\n")
        cgroot = self.root / "cgroup"
        cgroot.mkdir(mode=0o700)
        self.parent.close()
        self.group = self.group.rename(cgroot / "upms-alloc")
        self.events = self.group / "cgroup.events"
        from upms.gateb_b0d_launch import Pin
        self.parent.pin = Pin(self.fixture, self.group)
        view = glue.ProcView(self.fixture, service_uid=self.fixture.uid,
                             devices=(os.fstat(cwd.fd).st_dev,), cgroup_root=cgroot)

        for cut in ("digest", "mode", "elf", "authority", "no_receipt", "cwd", "exe", "cgroup", "ok"):
            with self.subTest(cut=cut), ExitStack() as stack:
                path = workload
                if cut == "elf":
                    path = self.root / "other"
                    path.write_bytes(b"not an elf")
                    path.chmod(0o555)
                wanted = sha256(path.read_bytes()).hexdigest() if cut == "elf" else digest
                path.chmod(0o755 if cut == "mode" else 0o555)
                supervisor = self.supervisor(self.activate())
                stack.callback(supervisor.drain)
                stdin, _ = self.pipe(stack)
                _, stdout = self.pipe(stack)
                _, stderr = self.pipe(stack)
                for name, target in (("cwd", sibling.path if cut == "cwd" else cwd.path),
                                     ("exe", cwd.path if cut == "exe" else path)):
                    link = process / name
                    link.symlink_to(target)
                    stack.callback(link.unlink)
                (process / "cgroup").write_text(
                    f"0::/upms-alloc/boot:{'wrong' if cut == 'cgroup' else cut}\n")
                calls = []

                def authorize(_):
                    calls.append("authority")
                    return cut != "authority" or len(calls) == 1

                def create(birth, executable, pins, argv, env, receipt):
                    self.assertEqual(executable, path)
                    self.assertEqual(birth.paths, {ROLE: ".", "live": "../instance/live"})
                    calls.append("birth")
                    if cut != "no_receipt":
                        os.write(receipt, b"1")
                    return child

                backend = SimpleNamespace(fixture=self.fixture, create=create)
                parameters = dict(boot="boot", attempt=cut, reachable={ROLE: cwd, "live": sibling},
                                  cwd_role=ROLE, pipes=(stdin, stdout, stderr), executable=path,
                                  digest="0" * 64 if cut == "digest" else wanted, argv=(str(path),), env=(),
                                  authorize=authorize, key_absent=lambda: True, backend=backend,
                                  view=view, receipt_seconds=0.03)
                if cut == "ok":
                    self.assertEqual(supervisor.start(**parameters), child)
                    self.assertEqual(calls, ["authority", "authority", "birth"])
                    self.assertTrue((self.group / "boot:ok").is_dir())
                    supervisor.require_launch_healthy()
                else:
                    with self.assertRaises(locks.Held):
                        supervisor.start(**parameters)
                    self.assertFalse((self.group / f"boot:{cut}").exists())
                    pre_create = cut in {"digest", "mode", "elf", "authority"}
                    self.assertEqual("birth" in calls, not pre_create)
                    if cut not in {"digest", "mode", "elf"}:
                        with self.assertRaisesRegex(locks.Held, "b0d_postlaunch_hold"):
                            supervisor.require_launch_healthy()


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

    def make_task(self, tid, *, pid=None):
        task = self.proc / str(self.pid if pid is None else pid) / "task" / str(tid)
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
        self.assertEqual(self.view.references(()), ())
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
        uids = (self.fixture.uid,) * 4
        first = [(self.pid, 1, uids, set(), True)]
        second = [(self.pid, 2, uids, set(), True)]
        with patch.object(self.view, "_scan", side_effect=[first, second]):
            with self.assertRaisesRegex(locks.Held, "b0d_last_use_unproved"):
                self.view.references(())

    def test_fd_relist_and_start_check_refuse_a_change_within_one_sample(self):
        ids = self.view._ids
        starts = self.view._start
        fd_reads = []

        def changing_ids(path, **kwargs):
            if path == self.task / "fd":
                fd_reads.append(path)
                return frozenset() if len(fd_reads) == 1 else frozenset({9})
            return ids(path, **kwargs)

        with patch.object(self.view, "_ids", side_effect=changing_ids):
            with self.assertRaisesRegex(locks.Held, "b0d_last_use_unproved"):
                self.view._task_refs(self.task, self.pid)
        with patch.object(self.view, "_start", side_effect=[starts(self.task, self.pid), 0]):
            with self.assertRaisesRegex(locks.Held, "b0d_last_use_unproved"):
                self.view._task_refs(self.task, self.pid)

    def test_foreign_account_references_are_outside_scope(self):
        tid = self.pid + 1000000
        task = self.make_task(tid, pid=tid)
        uid = self.fixture.uid + 1
        (task / "status").write_text(f"Uid:\t{uid}\t{uid}\t{uid}\t{uid}\n")
        (task / "maps").write_text("123-456 r--p 0000 f0:01 2 /fixture-file\n")
        self.assertEqual(self.view.references(()), ())
        (task / "maps").unlink()
        self.assertEqual(self.view.references(()), ())

    def test_unprivileged_observer_holds_if_a_service_peer_is_present(self):
        tid = self.pid + 1000000
        self.make_task(tid, pid=tid)
        view = glue.ProcView(self.fixture, service_uid=self.fixture.uid, devices=(self.device,), actor="S")
        with self.assertRaisesRegex(locks.Held, "b0d_last_use_unproved"):
            view.references(())

    def test_foreign_churn_and_uid_changes_are_ignored_until_in_scope(self):
        uid = self.fixture.uid + 1
        tid = self.pid + 1000000
        observing = (self.pid, 1, (self.fixture.uid,) * 4, set(), True)
        foreign = (tid, 2, (uid,) * 4, set(), False)
        with patch.object(self.view, "_scan", side_effect=[[observing, foreign], [observing]]):
            self.assertEqual(self.view.references(()), ())
        changed = (tid, 2, (uid + 1,) * 4, set(), False)
        with patch.object(self.view, "_scan", side_effect=[[observing, foreign], [observing, changed]]):
            self.assertEqual(self.view.references(()), ())
        joined = (tid, 2, (self.fixture.uid,) * 4, set(), True)
        with patch.object(self.view, "_scan", side_effect=[[observing, foreign], [observing, joined]]):
            with self.assertRaisesRegex(locks.Held, "b0d_last_use_unproved"):
                self.view.references(())

    def test_uid_recheck_and_unrelated_esrch_within_observation(self):
        changed = (self.fixture.uid + 1,) * 4
        uid = (self.fixture.uid,) * 4
        with patch.object(self.view, "_uids", side_effect=[uid, changed]):
            with self.assertRaisesRegex(locks.Held, "b0d_last_use_unproved"):
                self.view._task_refs(self.task, self.pid)
        pid = self.pid + 1000001
        self.make_task(pid, pid=pid)
        task = self.root / "proc" / str(pid) / "task" / str(pid)
        first = task / "status"
        first.write_text(f"Uid: {changed[0]} {changed[0]} {changed[0]} {changed[0]}\n")
        actual = self.view._start

        def exit_before_second_read(path, tid):
            if tid == pid:
                shutil.rmtree(path.parent.parent)
                raise ProcessLookupError(errno.ESRCH, "fixture process exited")
            return actual(path, tid)

        with patch.object(self.view, "_start", side_effect=exit_before_second_read):
            self.assertEqual(self.view.references(()), ())

    def test_foreign_task_gains_service_uid_or_disappears_during_one_observation(self):
        tid = self.pid + 1000001
        task = self.make_task(tid, pid=tid)
        foreign = (self.fixture.uid + 1,) * 4
        service = (self.fixture.uid,) * 4
        with patch.object(self.view, "_uids", side_effect=[foreign, service]):
            with self.assertRaisesRegex(locks.Held, "b0d_last_use_unproved"):
                self.view._task_refs(task, tid)
        start = self.view._start(task, tid)
        def read_start(*_):
            if reader.call_count == 2:
                shutil.rmtree(task)
                raise ProcessLookupError(errno.ESRCH, "second fixture task read")
            return start

        with (patch.object(self.view, "_uids", return_value=foreign),
              patch.object(self.view, "_start", side_effect=read_start) as reader):
            self.assertEqual(self.view._task_refs(task, tid), (tid, start, foreign, set(), False))

    def test_proc_magic_link_is_observed_as_an_object(self):
        descriptor, writer = os.pipe()
        self.addCleanup(os.close, descriptor)
        self.addCleanup(os.close, writer)
       # A procfs fd link returns pipe:[inode] to readlink and the pipe's
        # actual stat result to a following stat. There is no target pathname.
        link = self.task / "fd/701"
        info = os.fstat(descriptor)
        link.symlink_to(f"pipe:[{info.st_ino}]")
        observed = Path.stat

        def magic_stat(path, *, follow_symlinks=True):
            if path == link and follow_symlinks:
                return info
            return observed(path, follow_symlinks=follow_symlinks)

        with patch.object(Path, "stat", magic_stat):
            self.assertEqual(self.view._identity(link), (info.st_dev, info.st_ino))


class FixtureEndpoint(PostgresEndpoint):
    """Keep long-path fixture files in the run directory."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._fixture_pid = os.getpid()

    def _socket_address(self, verified_path):
        if len(os.fsencode(verified_path / f".s.PGSQL.{self.port}")) <= 107:
            return verified_path
        alias = Path("/proc") / str(self._fixture_pid) / "fd" / str(self.socket_parent.fd) / self.socket_name
        if not os.path.samefile(verified_path.parent, alias.parent):
            raise AssertionError("fixture socket alias moved")
        return alias


class EndpointFixtureSupport(FixtureCase):
    def setUp(self):
        super().setUp()
        original = fcntl.ioctl

        def project(fd, request, *args):
            if request == FSGETXATTR:
                path = Path(os.readlink(f"/proc/self/fd/{fd}"))
                for allocation, scopes in gateb_scratch.SCOPES.items():
                    scratch = self.root / "mnt/upms" / allocation
                    if path.is_relative_to(scratch):
                        names = path.relative_to(scratch).parts
                        project_id = next((scope.project for scope in scopes
                                           if names and scope.name == names[0]), 0)
                        struct.pack_into("=IIIII", args[0], 0, PROJINHERIT if project_id else 0,
                                         0, 0, project_id, 0)
                        return 0
                if path.is_relative_to(self.root / "mnt/upms/instance/live"):
                    struct.pack_into("=IIIII", args[0], 0, PROJINHERIT, 0, 0, 1, 0)
                    return 0
            return original(fd, request, *args)

        self.enterContext(patch.object(fcntl, "ioctl", side_effect=project))

        def fixture_quota(fd):
            return ProjectQuota(fd, ioctl=project, control=gateb_quota_stub.Kernel(fd).control)

        def fixture_view(quota, fd):
            if fd == quota.mount_fd:
                return os.fstatvfs(fd)
            return gateb_quota_stub.Kernel(quota.mount_fd).project_view(fd)

        self.enterContext(patch.object(gateb_host, "_scope_quota", side_effect=fixture_quota))
        self.enterContext(patch.object(gateb_host, "_scope_statvfs", side_effect=fixture_view))

    def endpoint(self, *, socket_directory=True):
        live = self.role_pin("live")
        verify = self.role_pin(ROLE)
        for name in ("keys", "log", "objects", "objects/objects", "objects/staging"):
            (live.path / name).mkdir(mode=0o700)
        (live.path / "keys/kms.json").touch(mode=0o600)
        (live.path / "log/local.log").touch(mode=0o600)
        (live.path / "pg").mkdir(mode=0o700)
        data = LivePgPin(live)
        self.addCleanup(data.close)
        self.addCleanup((data.path / "postgresql.conf").unlink, missing_ok=True)
        endpoint = FixtureEndpoint(role="live", data=data, scratch=verify, port=5417, database="postgres",
                                   scopes=self.fixture_scopes(verify))
        if socket_directory:
            endpoint._create_socket()
            self.addCleanup(endpoint.socket_pin.close)
            (data.path / "postgresql.conf").touch(mode=0o600)
        return endpoint

    def fixture_scopes(self, scratch):
        if not hasattr(self, "scratch_scopes"):
            self.scratch_scopes = {}
            for scope in gateb_scratch.SCOPES["verify"]:
                (scratch.path / scope.name).mkdir(mode=0o700)
                pin = Pin.from_parent(scratch, scope.name)
                os.setxattr(pin.fd, "user.stub_project", struct.pack("=IIIII8x", PROJINHERIT, 0, 0, scope.project, 0))
                os.setxattr(scratch.fd, f"user.stub_quota_{scope.project}", struct.pack("=QQQQQQ",
                            scope.hard_kib, 0, scope.hard_inodes, 0, os.fstat(pin.fd).st_blocks * 512, 1))
                self.scratch_scopes[ROLE, scope.name] = pin
                self.addCleanup(pin.close)
        return self.scratch_scopes

    def verification_endpoint(self, scratch, *, socket_directory=True):
        scopes = self.fixture_scopes(scratch)
        parent = scopes[VERIFIER_SCOPE]
        name = "upms-b8-" + "a" * 64 + "-1.verify"
        (parent.path / name).mkdir(mode=0o700)
        pinned = Pin.from_parent(parent, name)
        self.addCleanup(pinned.close)
        endpoint = FixtureEndpoint(role=ROLE, data=scratch, scratch=scratch,
                                    port=5460, database="postgres", verification_data=pinned, scopes=scopes)
        if socket_directory:
            endpoint._create_socket()
            self.addCleanup(endpoint.socket_pin.close)
        return endpoint

    def boundary_socket_address(self, endpoint):
        fd = os.open(self.root, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, fd)
        parent = Path(f"/proc/{os.getpid()}/fd/{fd}")
        leaf = f".s.PGSQL.{endpoint.port}"
        prefix = endpoint.socket_name
        name = prefix + "a" * (105 - len(str(parent)) - len(leaf) - len(prefix))
        target = endpoint.socket_parent.path / prefix
        (self.root / name).symlink_to(target)
        return parent / name

    @staticmethod
    def endpoint_pins(endpoint):
        _, pins = endpoint.launch_pins("postgres" if endpoint.socket_pin is not None else "pg_controldata")
        return pins

    @staticmethod
    def birth(endpoint, cwd):
        pins = EndpointFixtureSupport.endpoint_pins(endpoint)
        paths = {role: os.path.relpath(pin.path, cwd.path) for role, pin in pins.items()}
        return Birth(CLONE_INTO_CGROUP, -1, cwd.fd, (), paths)


class EndpointFixture(EndpointFixtureSupport):
    def test_launch_rechecks_scope_and_child_under_allocation_locks(self):
        supervisor = self.supervisor(self.activate())
        self.addCleanup(supervisor.drain)
        create = Mock(side_effect=locks.Held("fixture_before_birth"))
        read_tag = fcntl.ioctl
        mount_id = self.fixture.mount_id
        with ExitStack() as held:
            pipes = [os.pipe() for _ in range(3)]
            for pair in pipes:
                for fd in pair:
                    held.callback(os.close, fd)

            def check(role, pins, reason="b0d_pin_unproved"):
                create.reset_mock()
                with self.assertRaisesRegex(locks.Held, f"^{reason}$"):
                    supervisor.launch(boot="boot", attempt="a1", reachable=pins, cwd_role=role,
                                      pipes=tuple(pair[0] for pair in pipes), key_absent=lambda: True,
                                      create=create, check_child=lambda *_: True)
                self.assertEqual(create.call_count, int(reason == "fixture_before_birth"))
                self.assertTrue(self.parent.empty())

            def altered_tag(fd, request, *args):
                result = read_tag(fd, request, *args)
                if request == FSGETXATTR and Path(os.readlink(f"/proc/self/fd/{fd}")) == altered:
                    struct.pack_into("=I", args[0], offset, value)
                return result

            def pin_under(parent, name):
                (parent.path / name).mkdir(mode=0o700)
                pin = Pin.from_parent(parent, name)
                held.callback(pin.close)
                return pin

            stem = "upms-b8-" + "a" * 64 + "-1"
            for allocation, scopes in gateb_scratch.SCOPES.items():
                allocation_role = f"scratch:{allocation}"
                root = self.role_pin(allocation_role)
                for scope in scopes:
                    scope_role = allocation_role, scope.name
                    parent = pin_under(root, scope.name)
                    parents = {allocation_role: root, scope_role: parent}
                    children = (*scope.directories, *scope.option_a_directories)
                    if scope.copy_suffix == ".verify":
                        children += (stem + scope.copy_suffix,)
                    admitted = {scope_role: parent}
                    admitted.update({(*scope_role, name): pin_under(parent, name) for name in children})
                    for role, pin in admitted.items():
                        with self.subTest(role=role):
                            pins = {**parents, role: pin}
                            check(role, pins, "fixture_before_birth")
                            parent_role = allocation_role if role == scope_role else scope_role
                            check(role, {slot: item for slot, item in pins.items() if slot != parent_role})
                            check(role, {**pins, role: root})
                            altered = pin.path
                            for offset, value in ((0, 0), (12, 99)):
                                with self.subTest(tag_field=offset), patch.object(fcntl, "ioctl", altered_tag):
                                    check(role, pins)
                            if role == scope_role:
                                altered = root.path
                                for offset, value in ((0, PROJINHERIT), (12, 99)):
                                    with self.subTest(root_field=offset), patch.object(fcntl, "ioctl", altered_tag):
                                        check(role, pins)

                    # Pin with the modeled mount or mode already present.
                    # This reaches the launch join after the standalone pin check.
                    inode = parent.path.stat().st_ino
                    with patch.object(self.fixture, "mount_id", side_effect=lambda fd:
                                      mount_id(fd) + (os.fstat(fd).st_ino == inode)):
                        with ExitStack() as temporary:
                            moved = Pin.from_parent(root, scope.name)
                            temporary.callback(moved.close)
                            check(scope_role, {**parents, scope_role: moved})
                    parent.path.chmod(0o750)
                    try:
                        mode = Pin.from_parent(root, scope.name)
                        held.callback(mode.close)
                        check(scope_role, {**parents, scope_role: mode})
                    finally:
                        parent.path.chmod(0o700)
                    actual_fstat = os.fstat
                    foreign = self.fixture.uid + 1

                    def owner_drift(fd):
                        info = actual_fstat(fd)
                        if info.st_ino != inode:
                            return info
                        return SimpleNamespace(st_uid=foreign, st_gid=info.st_gid, st_mode=info.st_mode,
                                               st_dev=info.st_dev, st_ino=info.st_ino)

                    with (patch.object(self.fixture, "owner_uid", foreign),
                          patch.object(launch_module.os, "fstat", side_effect=owner_drift)):
                        owned = Pin.from_parent(root, scope.name)
                        held.callback(owned.close)
                        with self.assertRaisesRegex(locks.Held, "^b0d_pin_unproved$"):
                            launch_module.check_scratch_pin(scope_role, owned, root)

                    if scope.copy_suffix:
                        wrong = ("unbound.verify" if scope.copy_suffix == ".verify" else stem + scope.copy_suffix)
                        pin = pin_under(parent, wrong)
                        role = (*scope_role, wrong)
                        check(role, {**parents, role: pin})

    def test_pin_stamp_preserves_owner_group(self):
        endpoint = self.endpoint(socket_directory=False)
        pin = endpoint.scratch
        pin.check()
        original = os.fstat
        inode = original(pin.fd)

        def changed(fd):
            info = original(fd)
            if not os.path.samestat(info, inode):
                return info
            return SimpleNamespace(st_uid=info.st_uid + (field == "uid"), st_gid=info.st_gid + (field == "gid"),
                                   st_mode=info.st_mode,
                                   st_dev=info.st_dev, st_ino=info.st_ino)

        for field in ("uid", "gid"):
            with (self.subTest(field=field), patch.object(self.fixture, "owner_uid", inode.st_uid + 1),
                  patch.object(launch_module.os, "fstat", side_effect=changed)):
                with self.assertRaisesRegex(locks.Held, "^b0d_pin_unproved$"):
                    pin.check()

    def test_layout_source_pg_pin_rechecks_project(self):
        endpoint = self.endpoint()
        endpoint.recheck("pg_controldata")
        ioctl = fcntl.ioctl

        def foreign(fd, request, *args):
            result = ioctl(fd, request, *args)
            if request == FSGETXATTR and os.path.samestat(os.fstat(fd), os.fstat(endpoint.data.fd)):
                struct.pack_into("=I", args[0], 12, 2)
            return result

        with patch.object(fcntl, "ioctl", side_effect=foreign):
            with self.assertRaisesRegex(locks.Held, "^b0d_pin_unproved$"):
                endpoint.recheck("pg_controldata")
        self.assertTrue(os.path.samefile(endpoint.data.path, f"/proc/self/fd/{endpoint.data.fd}"))

    def test_layout_source_launch_requires_the_same_live_parent_pin(self):
        endpoint = self.endpoint()
        duplicate = Pin(self.fixture, endpoint.data.live.path)
        self.addCleanup(duplicate.close)
        self.assertTrue(os.path.samestat(os.fstat(duplicate.fd), os.fstat(endpoint.data.live.fd)))
        supervisor = self.supervisor(self.activate())
        self.addCleanup(supervisor.drain)
        with ExitStack() as held:
            pairs = [os.pipe() for _ in range(3)]
            for pair in pairs:
                for fd in pair:
                    held.callback(os.close, fd)
            first_effect = Mock(side_effect=locks.Held("fixture_before_birth"))
            inputs = dict(boot="boot", attempt="a1", cwd_role=LIVE_PG,
                          pipes=(pairs[0][0], pairs[1][1], pairs[2][1]), key_absent=lambda: True,
                          create=first_effect, check_child=lambda *_: True)
            pins = {LIVE_PG: endpoint.data, "live": endpoint.data.live}
            with self.assertRaisesRegex(locks.Held, "^fixture_before_birth$"):
                supervisor.launch(reachable=pins, **inputs)
            first_effect.assert_called_once()
            first_effect.reset_mock()
            with self.assertRaisesRegex(locks.Held, "^b0d_pin_unproved$"):
                supervisor.launch(reachable={**pins, "live": duplicate}, **inputs)
            first_effect.assert_not_called()
            self.assertTrue(self.parent.empty())

    def test_layout_source_walk_checks_the_config_leaf_before_exec(self):
        endpoint = self.endpoint()
        pins = self.endpoint_pins(endpoint)
        birth = self.birth(endpoint, endpoint.data)
        inputs = ("postgres", "postgres", birth, pins, LIVE_PG)
        configured, _ = endpoint.launch_inputs(*inputs, setting="data_directory")
        self.assertIn("config_file=postgresql.conf", configured)
        config_file = endpoint.data.path / "postgresql.conf"
        config_file.chmod(0o644)
        with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
            endpoint.launch_inputs(*inputs, setting="data_directory")
        self.assertEqual(config_file.stat().st_mode & 0o777, 0o644)

    def test_operand_checks_birth_intermediate_leaf_and_required_pins(self):
        endpoint = self.endpoint()
        pins = self.endpoint_pins(endpoint)
        birth = self.birth(endpoint, endpoint.data)
        mount_id = self.fixture.mount_id
        walk = lambda origin: endpoint._operand(origin, pins, LIVE_PG, SOURCE_TMP)
        walk(birth)
        alternate_cwd = endpoint.data.path.with_name("alternate")
        alternate_cwd.mkdir(mode=0o700)
        fd = os.open(alternate_cwd, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, fd)
        with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
            walk(Birth(birth.flags, birth.cgroup_fd, fd, birth.pipes, birth.paths))
        duplicate = os.dup(birth.cwd_fd)
        self.addCleanup(os.close, duplicate)
        intermediate = os.fstat(endpoint.scratch.fd)
        for fd in (duplicate, None):
            def moved_mount(opened):
                different = (opened == fd if fd is not None else
                             opened != endpoint.scratch.fd and os.path.samestat(os.fstat(opened), intermediate))
                return mount_id(opened) + different

            with self.subTest(birth_descriptor=fd is not None), patch.object(self.fixture, "mount_id", moved_mount):
                changed = Birth(birth.flags, birth.cgroup_fd, duplicate if fd is not None else birth.cwd_fd,
                                birth.pipes, birth.paths)
                with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
                    walk(changed)
        args = ("postgres", "postgres", birth)
        endpoint.launch_inputs(*args, pins, LIVE_PG)
        changed_paths = {**birth.paths, endpoint.socket_role: birth.paths[SOURCE_TMP]}
        wrong_hba = Birth(birth.flags, birth.cgroup_fd, birth.cwd_fd, birth.pipes, changed_paths)
        with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
            endpoint.launch_inputs("postgres", "postgres", wrong_hba, pins, LIVE_PG)
        alternate = Pin.from_parent(endpoint.socket_parent, endpoint.socket_name)
        self.addCleanup(alternate.close)
        with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
            endpoint.launch_inputs(*args, {**pins, endpoint.socket_role: alternate}, LIVE_PG)

        config = endpoint.data.path / "postgresql.conf"
        saved = config.with_suffix(".saved")
        open_file = os.open

        def replaced(name, *flags, **kwargs):
            if name == config.name:
                config.rename(saved)
                config.touch(mode=0o600)
            return open_file(name, *flags, **kwargs)

        with patch.object(workload_module.os, "open", side_effect=replaced):
            try:
                with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
                    endpoint.launch_inputs(*args, pins, LIVE_PG)
            finally:
                if saved.exists():
                    saved.replace(config)
        with patch.object(self.fixture, "mount_id", side_effect=lambda fd:
                          mount_id(fd) + (Path(os.readlink(f"/proc/self/fd/{fd}")) == config)):
            with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
                endpoint.launch_inputs(*args, pins, LIVE_PG)

        hba = endpoint.socket_pin.path / "pg_hba.conf"
        with hba.open("rb") as stream:
            endpoint._check_hba(stream.fileno(), hba.stat().st_dev)
            stream.seek(0)
            hba.with_suffix(".link").hardlink_to(hba)
            with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
                endpoint._check_hba(stream.fileno(), hba.stat().st_dev)

    def test_layout_source_tmp_must_be_empty_before_socket_provision(self):
        endpoint = self.endpoint(socket_directory=False)
        saved = endpoint.source_tmp.path / "resident"
        saved.write_bytes(b"fixture")
        socket_dir = endpoint.socket_parent.path / endpoint.socket_name
        with self.assertRaisesRegex(locks.Held, "^b3_scratch_in_use$"):
            endpoint._create_socket()
        self.assertFalse(socket_dir.exists())
        self.assertEqual(saved.read_bytes(), b"fixture")
        saved.unlink()
        endpoint._create_socket()
        self.addCleanup(endpoint.socket_pin.close)
        self.assertTrue(socket_dir.is_dir())

    def test_T6_socket_writers_require_project_and_physical_headroom(self):
        source = self.endpoint(socket_directory=False)
        verify = self.verification_endpoint(source.scratch, socket_directory=False)
        anchor = FixtureEndpoint(role=ROLE, data=source.scratch, scratch=source.scratch, port=5461,
                                  database="postgres", anchor=True, scopes=source.scopes)
        supervisor = glue.DraftSupervisor(self.fixture, self.activate(), self.parent, "capacity", "capacity")
        self.addCleanup(supervisor.drain)
        authorize = Mock(return_value=True)
        producer = helper._Producer(supervisor, source, verify, anchor, None, "boot", "capacity", authorize, None, None)
        project = source.socket_parent
        view = gateb_host._scope_statvfs
        availability = gateb_host.physical_availability
        resident_bytes = sum(pin.path.stat().st_blocks * 512 for pin in source.scopes.values())
        block_size = os.fstatvfs(source.scratch.fd).f_frsize
        exact_physical = gateb_host.Availability((7552 * capacity.MIB - resident_bytes + block_size - 1) // block_size,
                                                 239680 - len(source.scopes), block_size)
        for endpoint in (source, verify, anchor):
            name = endpoint.purpose
            target = project.path / endpoint.socket_name
            with patch.object(gateb_host, "physical_availability", return_value=exact_physical):
                producer.provision(endpoint, name)
            self.assertEqual((target / "pg_hba.conf").read_bytes(), endpoint._hba_content())
            endpoint.socket_pin.close()
            shutil.rmtree(target)
            wrong = "anchor" if name == "source" else "source"
            for operation in (wrong, "unplaced"):
                with self.subTest(cluster=name, operation=operation):
                    try:
                        with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
                            producer.provision(endpoint, operation)
                        self.assertFalse(target.exists())
                    finally:
                        if target.exists():
                            endpoint.socket_pin.close()
                            shutil.rmtree(target)
            for channel in ("blocks", "inodes", "block_limit", "inode_limit", "physical_blocks", "physical_inodes"):
                def counters(quota, fd):
                    info = view(quota, fd)
                    if fd == project.fd:
                        changed = {"blocks": "f_bavail", "inodes": "f_favail", "block_limit": "f_blocks",
                                   "inode_limit": "f_files"}.get(channel)
                        if changed is not None:
                            return SimpleNamespace(**(vars(info) | {changed: 0}))
                    return info

                def physical(*args, **kwargs):
                    original = availability(*args, **kwargs)
                    if channel.startswith("physical_"):
                        return replace(original, **{channel.removeprefix("physical_"): 0})
                    return original

                with self.subTest(cluster=name, channel=channel):
                    try:
                        with (patch.object(gateb_host, "_scope_statvfs", side_effect=counters),
                              patch.object(gateb_host, "physical_availability", side_effect=physical),
                              self.assertRaisesRegex(locks.Held, "^b3_scratch_capacity_unproved$")):
                            producer.provision(endpoint, name)
                        self.assertFalse(target.exists())
                        self.assertTrue(self.parent.empty())
                        supervisor.lifecycle.check()
                    finally:
                        if target.exists():
                            endpoint.socket_pin.close()
                            shutil.rmtree(target)
            for error, reason in ((errno.EDQUOT, "b3_scratch_writer_quota_exceeded"),
                                  (errno.ENOSPC, "b3_scratch_write_fault")):
                with (self.subTest(cluster=name, writer_error=error),
                      patch.object(endpoint, "_create_socket", side_effect=OSError(error, "fixture write fault")),
                      self.assertRaisesRegex(locks.Held, f"^{reason}$")):
                    producer.provision(endpoint, name)
                self.assertFalse(target.exists())
                self.assertTrue(self.parent.empty())
                supervisor.lifecycle.check()
            with (patch.object(endpoint, "_create_socket", side_effect=OSError(errno.ENOSPC, "fixture")),
                  patch.object(endpoint, "require_scope_fit", side_effect=[
                      None, locks.Held("b3_scratch_capacity_unproved")]),
                  self.assertRaisesRegex(locks.Held, "^b3_scratch_writer_quota_exceeded$")):
                producer.provision(endpoint, name)
            self.assertFalse(target.exists())
            supervisor.lifecycle.check()
            authorize.return_value = False
            with self.assertRaisesRegex(locks.Held, "^b3_helper_operation_held$"):
                producer.provision(endpoint, name)
            self.assertFalse(target.exists())
            authorize.return_value = True

    def test_T6_each_verified_scope_credits_residents_at_exact_physical_fit(self):
        endpoint = self.endpoint(socket_directory=False)
        read = gateb_host._scope_statvfs
        unit = os.fstatvfs(endpoint.scratch.fd).f_frsize
        baseline = {}
        quota = gateb_host._scope_quota(endpoint.scratch.fd)
        for pin in endpoint.scopes.values():
            info = read(quota, pin.fd)
            baseline[pin.fd] = info
        total_blocks = 7552 * capacity.MIB // unit
        used_blocks = sum(info.f_blocks - info.f_bfree for info in baseline.values())
        used_inodes = sum(info.f_files - info.f_ffree for info in baseline.values())
        lookup = os.stat
        legacy_mode = self.fixture.legacy.stat().st_mode

        for role, pin in endpoint.scopes.items():
            with self.subTest(role=role), ExitStack() as cleanup:
                path = pin.path / "fixture-resident"
                with path.open("xb") as item:
                    os.posix_fallocate(item.fileno(), 0, 2 * unit)
                cleanup.callback(path.unlink)
                extra_blocks = path.stat().st_blocks * 512 // unit
                self.assertGreater(extra_blocks, 0)
                extra_inodes = 1

                short = None

                def counters(quota, fd):
                    info = read(quota, fd)
                    if fd == pin.fd:
                        info.f_bfree -= extra_blocks
                        info.f_bavail -= extra_blocks
                        info.f_ffree -= extra_inodes
                        info.f_favail -= extra_inodes
                        if short is not None:
                            setattr(info, short, getattr(info, short) - 1)
                    return info

                physical = gateb_host.Availability(total_blocks - used_blocks - extra_blocks,
                                                   239680 - used_inodes - extra_inodes, unit)
                with (patch.object(gateb_host, "_scope_statvfs", side_effect=counters),
                      patch.object(gateb_host, "physical_availability", return_value=physical) as root):
                    endpoint.require_scope_fit(role)

                    def unreadable(path, *args, **kwargs):
                        if path == role[-1] and kwargs.get("dir_fd") == endpoint.scratch.fd:
                            raise OSError(errno.EIO, "fixture scope identity")
                        return lookup(path, *args, **kwargs)

                    with (patch.object(os, "stat", side_effect=unreadable),
                          self.assertRaisesRegex(locks.Held, "^b3_scratch_capacity_unproved$") as caught):
                        endpoint.require_scope_fit(role)
                    self.assertEqual(caught.exception.scratch_scope, role)
                    self.assertEqual(self.fixture.legacy.stat().st_mode, legacy_mode)
                    self.assertTrue(self.parent.empty())
                    for resource in ("f_bavail", "f_favail"):
                        short = resource
                        with self.assertRaisesRegex(locks.Held, "^b3_scratch_capacity_unproved$"):
                            endpoint.require_scope_fit(role)
                        short = None
                    for resource in ("blocks", "inodes"):
                        with self.subTest(resource=resource):
                            root.return_value = replace(physical, **{resource: getattr(physical, resource) - 1})
                            with self.assertRaisesRegex(locks.Held, "^b3_scratch_capacity_unproved$"):
                                endpoint.require_scope_fit(role)
                            root.return_value = physical

    def test_T6_fits_child_publisher_and_second_sample_before_more_effects(self):
        source = self.endpoint(socket_directory=False)
        anchor = FixtureEndpoint(role=ROLE, data=source.scratch, scratch=source.scratch, port=5461,
                                  database="postgres", anchor=True, scopes=source.scopes)
        supervisor = glue.DraftSupervisor(self.fixture, self.activate(), self.parent, "capacity", "capacity")
        self.addCleanup(supervisor.drain)
        producer = helper._Producer(supervisor, source, None, anchor, None, "boot", "capacity",
                                    Mock(return_value=True), None, None)
        for operation, scope, leaf in (("anchor-init", ANCHOR_SCOPE, "anchor-data"),
                                       ("selection", SELECTION_SCOPE, "archive-selection")):
            with self.subTest(operation=operation):
                child = anchor.scopes[scope].path / leaf
                with patch.object(anchor, "require_scope_fit", wraps=anchor.require_scope_fit) as fit:
                    producer.provision(anchor, operation)
                    pin = anchor.verification_data if operation == "anchor-init" else producer.selection
                    pin.close()
                    child.rmdir()
                    fit.assert_called_once_with(scope, directories=1, inodes=1)
                    fit.side_effect = locks.Held("b3_scratch_capacity_unproved")
                    with self.assertRaisesRegex(locks.Held, "^b3_scratch_capacity_unproved$"):
                        producer.provision(anchor, operation)
                    self.assertFalse(child.exists())
                    fit.side_effect = [None, locks.Held("b3_scratch_capacity_unproved")]
                    with (patch.object(anchor, "create_child", side_effect=OSError(errno.ENOSPC, "fixture")),
                          self.assertRaisesRegex(locks.Held, "^b3_scratch_writer_quota_exceeded$")):
                        producer.provision(anchor, operation)
                    self.assertFalse(child.exists())
                    supervisor.lifecycle.check()

    def test_T5_T6_supervisor_write_phase_uses_read_only_scope_observations(self):
        source = self.endpoint(socket_directory=False)
        self.activate()
        control = gateb_quota_stub.Kernel.control
        commands, scope_reads = [], []
        real_open, real_list = os.open, os.listdir
        real_views = gateb_host._scope_statvfs

        def open_scope(path, flags, *args, **kwargs):
            parent = kwargs.get("dir_fd")
            if parent is not None and Path(os.readlink(f"/proc/self/fd/{parent}")) == source.scratch.path:
                self.assertEqual(flags, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
            return real_open(path, flags, *args, **kwargs)

        def listing(fd):
            if not isinstance(fd, int):
                self.assertFalse(Path(fd).is_relative_to(source.scratch.path))
            return real_list(fd)

        def view(quota, fd):
            scope_reads.append(fd)
            return real_views(quota, fd)

        def trace(kernel, fd, command, project, output):
            self.assertEqual(command, gateb_host.gateb_project_quota.Q_XGETQSTATV)
            commands.append(command)
            return control(kernel, fd, command, project, output)

        with (patch.object(os, "open", side_effect=open_scope),
              patch.object(os, "listdir", side_effect=listing),
              patch.object(gateb_host, "_scope_statvfs", side_effect=view),
              patch.object(gateb_quota_stub.Kernel, "control", trace),
              patch.object(ProjectQuota, "apply", side_effect=AssertionError("attempt quota write")),
              patch("tempfile.TemporaryFile", side_effect=AssertionError("attempt tempfile")),
              patch("tempfile.mkstemp", side_effect=AssertionError("attempt mkstemp"))):
            for role in (ANCHOR_SCOPE, VERIFIER_SCOPE, SELECTION_SCOPE):
                with self.subTest(role=role):
                    wire = helper.LaunchHelper(None, os.getpid(), -1, source, None)
                    wire.require_healthy = Mock()
                    wire.record_fault = Mock()
                    commands.clear()
                    scope_reads.clear()
                    with wire.write_phase(role):
                        self.assertEqual(len(commands), 1)
                        self.assertEqual(set(scope_reads),
                                         {source.scratch.fd, *(pin.fd for pin in source.scopes.values())})
                    for flags in (b"16", b"32"):
                        os.setxattr(source.scratch.fd, "user.stub_quota_flags", flags)
                        try:
                            with self.assertRaisesRegex(locks.Held, "^b3_scratch_capacity_unproved$"):
                                with wire.write_phase(role):
                                    self.fail("write began without active accounting and enforcement")
                            self.assertEqual(self.fixture.legacy.stat().st_mode & 0o777, 0)
                            self.assertTrue(self.parent.empty())
                            self.assertEqual(os.listdir(source.scope_pin(role).fd), [])
                        finally:
                            os.removexattr(source.scratch.fd, "user.stub_quota_flags")

    def test_T6_unscoped_phase_still_checks_each_scope(self):
        source = self.endpoint(socket_directory=False)
        original = gateb_host._scope_statvfs
        source.require_scope_fit()

        def short(quota, fd):
            info = original(quota, fd)
            if fd == source.scopes[SELECTION_SCOPE].fd:
                info.f_favail -= 1
            return info

        with (patch.object(gateb_host, "_scope_statvfs", side_effect=short),
              self.assertRaisesRegex(locks.Held, "^b3_scratch_capacity_unproved$") as caught):
            source.require_scope_fit()
        self.assertEqual(caught.exception.scratch_scope, SELECTION_SCOPE)
        self.assertTrue(self.parent.empty())

    def test_T14_scope_fit_preserves_the_limit_subject_and_requires_space_at_the_write(self):
        source = self.endpoint(socket_directory=False)
        verify = self.verification_endpoint(source.scratch, socket_directory=False)
        error = OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))
        demand = dict(directories=1, inodes=1)
        real_view = gateb_host._scope_statvfs
        self.assertEqual(str(helper._space_refusal(verify, VERIFIER_SCOPE, error, demand)),
                         workload_module.WRITE_FAULT)

        def counters(quota, fd):
            info = real_view(quota, fd)
            if fd == verify.scopes[VERIFIER_SCOPE].fd:
                info.f_blocks += 1
            return info

        with (patch.object(gateb_host, "_scope_statvfs", side_effect=counters),
              self.assertRaises(launch_module.ScratchMismatch) as caught):
            verify.require_scope_fit(VERIFIER_SCOPE)
        self.assertEqual(caught.exception.scratch_scope, VERIFIER_SCOPE)

        def exhausted(quota, fd):
            info = real_view(quota, fd)
            if fd == verify.scopes[VERIFIER_SCOPE].fd:
                info.f_bavail = info.f_bfree = 0
            return info

        with patch.object(gateb_host, "_scope_statvfs", side_effect=exhausted):
            self.assertEqual(str(helper._space_refusal(verify, VERIFIER_SCOPE, error, demand)),
                             workload_module.WRITER_QUOTA)
        later = OSError(errno.ENOSPC, "fixture write")
        later.__context__ = OSError(errno.EDQUOT, "fixture quota")
        self.assertEqual(str(helper._space_refusal(verify, VERIFIER_SCOPE, later, demand)),
                         workload_module.WRITER_QUOTA)

        physical = gateb_host.physical_availability(verify.scratch.fd)
        with patch.object(gateb_host, "physical_availability", return_value=replace(physical, blocks=0)):
            self.assertEqual(str(helper._space_refusal(verify, VERIFIER_SCOPE, error, demand)),
                             workload_module.WRITER_QUOTA)
            with self.assertRaisesRegex(locks.Held, "^b3_scratch_capacity_unproved$") as caught:
                verify.require_scope_fit(VERIFIER_SCOPE)
            self.assertIsNone(caught.exception.scratch_scope)

    def test_T14_selection_uses_the_scope_named_at_the_failing_call(self):
        source = self.endpoint(socket_directory=False)
        self.activate()
        reason = workload_module.WRITE_FAULT
        wire = helper.LaunchHelper(None, os.getpid(), -1, source, None)
        wire._call = Mock(return_value=b"ok")
        with wire.write_phase(SELECTION_SCOPE):
            pass
        wire._call.assert_called_once_with("health")

        error = OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))
        error.scratch_scope = SOURCE_SOCKETS
        with self.assertRaisesRegex(locks.Held, f"^{reason}$"):
            with wire.write_phase(SELECTION_SCOPE):
                raise error
        wire._call.assert_called_with("fault", f"{reason}/scope-sockets")

    def test_T6_final_birth_fit_checks_each_writer(self):
        source = self.endpoint()
        verify = self.verification_endpoint(source.scratch)
        anchor = FixtureEndpoint(role=ROLE, data=source.scratch, scratch=source.scratch, port=5461,
                                  database="postgres", anchor=True, scopes=source.scopes)
        anchor.verification_data = anchor.create_child((*ANCHOR_SCOPE, "anchor-data"))
        self.addCleanup(anchor.verification_data.close)
        anchor._create_socket()
        self.addCleanup(anchor.socket_pin.close)
        supervisor = glue.DraftSupervisor(self.fixture, self.activate(), self.parent, "birth-fit", "birth-fit")
        self.addCleanup(supervisor.drain)
        workload = SimpleNamespace(namespace=self.fixture, verify=lambda name: (self.root / name, "fixture"),
                                   initializer_path=lambda: ".")
        launch = lambda **kwargs: kwargs["launch_inputs"](None)
        for endpoint in (source, anchor, verify):
            for program, restore in (("postgres", None), ("initdb", None), ("pg_restore", "anchor")):
                if endpoint is source and program != "postgres" or restore and endpoint is not anchor:
                    continue
                with self.subTest(purpose=endpoint.purpose, program=program):
                    expected = [SOURCE_SOCKETS] if program == "postgres" else []
                    if endpoint is not source:
                        expected.append(endpoint.data_scope)
                    with (patch.object(supervisor, "start", side_effect=launch),
                          patch.object(endpoint, "launch_inputs", return_value=((), ())),
                          patch.object(endpoint, "recheck"),
                          patch.object(endpoint, "check_peer") as peer,
                          patch.object(endpoint, "require_scope_fit", wraps=endpoint.require_scope_fit) as fit):
                        args = dict(workload=workload, program=program, endpoint=endpoint, restore=restore,
                                    reachable={}, cwd_role=LIVE_PG, peer_pid=42)
                        supervisor.start_postgres(**args)
                        self.assertEqual([call.args[0] for call in fit.call_args_list], expected)
                        for target in expected:
                            peer.reset_mock()
                            def changed_fit(role, **demand):
                                if role == target:
                                    raise locks.Held("b3_scratch_capacity_unproved")
                                return PostgresEndpoint.require_scope_fit(endpoint, role, **demand)

                            fit.side_effect = changed_fit
                            with self.assertRaisesRegex(locks.Held, "^b3_scratch_capacity_unproved$"):
                                supervisor.start_postgres(**args)
                            peer.assert_not_called()
                            supervisor.lifecycle.check()

    def test_layout_helper_remembers_an_unproved_stop(self):
        endpoint = self.endpoint()
        source = upgrade_capture._HelperSource(None, SimpleNamespace(source=endpoint), "1")
        for status in (0, 1):
            with self.subTest(status=status):
                child = Mock()
                child.__enter__ = Mock(return_value=child)
                child.__exit__ = Mock(return_value=None)
                child.poll.return_value = None
                child.wait.return_value = status
                source.child = child
                self.assertEqual(source.stop(), status == 0)
                self.assertEqual(source.stop(), status == 0)
                child.stop.assert_called_once()
                child.wait.assert_called_once()

    def test_stopped_control_refuses_dirty_geometry_and_checksums(self):
        clean = (b"Database cluster state: shut down\nDatabase block size: 8192\n"
                 b"Bytes per WAL segment: 16777216\nData page checksum version: 1\n"
                 b"Database system identifier: 11101\n")
        self.assertEqual(stopped_control(clean, "source"), "11101")
        for bad, reason in ((clean.replace(b"shut down", b"in production"), "stopped_state"),
                            (clean.replace(b"8192", b"16384"), "stopped_state"),
                            (clean.replace(b"version: 1", b"version: 0"), "checksums")):
            with self.assertRaisesRegex(locks.Held, f"b3_postgres_{reason}_unproved"):
                stopped_control(bad, "source")

    def test_checkpoint_delay_and_missing_completion_hold(self):
        conn = Mock()
        pace = AnchorPace(conn, None, seconds=1)
        with (patch.object(pace, "_sample"),
              patch.object(pace, "_positions", side_effect=[(20, 30, 25), (20, 30, 25)])):
            with self.assertRaisesRegex(locks.Held, "b3_anchor_checkpoint_unproved"):
                pace.boundary()
        allowed = threading.Event()
        pace = AnchorPace(conn, None, seconds=0.03)
        with patch.object(pace, "_checkpoint", side_effect=lambda: allowed.wait(2)):
            try:
                with self.assertRaisesRegex(locks.Held, "b3_anchor_checkpoint_timeout"):
                    pace.boundary()
                self.assertEqual(pace.pauses, 0)
            finally:
                allowed.set()
                pace.worker.join(2)

    def test_stopped_control_rejects_unproved_scratch_control(self):
        clean = (b"Database cluster state: shut down\nDatabase block size: 8192\n"
                 b"Bytes per WAL segment: 16777216\nData page checksum version: 0\n"
                 b"Database system identifier: 42\n")
        self.assertEqual(stopped_control(clean, "verify"), "42")
        for bad in (clean + b"Database block size: 8192\n",
                    clean.replace(b"16777216", b"33554432"),
                    clean.replace(b"identifier: 42", b"identifier: 0"),
                    clean.replace(b"identifier: 42", b"identifier: 18446744073709551616"),
                    clean + b"\xff"):
            with self.subTest(control=bad), self.assertRaisesRegex(locks.Held, "stopped_state_unproved"):
                stopped_control(bad, "verify")
        for purpose in ("anchor", "verify"):
            with self.assertRaisesRegex(locks.Held, "checksums_unproved"):
                stopped_control(clean.replace(b"version: 0", b"version: 1"), purpose)

    def test_anchor_wal_inventory_and_allocation_neighbors(self):
        source = self.endpoint(socket_directory=False)
        anchor = source.create_child((*ANCHOR_SCOPE, "anchor-data"))
        self.addCleanup(anchor.close)
        anchor = anchor.path
        wal = anchor / "pg_wal"
        wal.mkdir(mode=0o700)
        pace = AnchorPace(None, source, postmaster_pid=os.getpid())
        segment = "000000010000000000000001"
        with (wal / segment).open("wb") as stream:
            stream.truncate(16 * capacity.MIB)
        original_stat = os.stat
        for name in ("archive_status", "summaries"):
            (wal / name).mkdir(mode=0o700)
            (wal / name / "file").write_bytes(b"file")
        charges = sum(path.stat().st_blocks * 512 for path in (wal, *wal.rglob("*")) if path.name != segment)
        allocated = 288 * capacity.MIB - charges

        def measured(name, *args, **kwargs):
            info = original_stat(name, *args, **kwargs)
            if name == segment:
                return SimpleNamespace(st_mode=info.st_mode, st_size=info.st_size, st_blocks=allocated // 512,
                                       st_dev=info.st_dev, st_ino=info.st_ino)
            return info

        with patch.object(capacity.os, "stat", side_effect=measured):
            pace._sample((segment,))
            self.assertEqual(pace.peak, allocated + charges)
            allocated += 512
            with self.assertRaisesRegex(locks.Held, "wal_peak_exceeded"):
                pace._sample((segment,))
        for directory in (wal / "archive_status", wal / "summaries"):
            bad = directory / "fifo"
            os.mkfifo(bad)
            try:
                with self.assertRaisesRegex(locks.Held, "^b3_anchor_wal_inventory_unproved$"):
                    pace._sample()
            finally:
                bad.unlink()
        inventory = {path.stat().st_ino for path in (wal, *wal.rglob("*"))}
        for n in range(384 - len(inventory)):
            (wal / f"inode-{n}").touch()
        alias = wal / "alias"
        alias.hardlink_to(wal / segment)
        pace.stop_tail = False
        pace._sample()
        (wal / "wrong-device").touch()
        with patch.object(capacity.os, "stat", side_effect=lambda name, *args, **kwargs:
                          SimpleNamespace(st_mode=stat.S_IFREG | 0o600, st_size=0, st_dev=-1,
                                          st_blocks=0, st_ino=999)
                          if name == "wrong-device" else original_stat(name, *args, **kwargs)):
            with self.assertRaisesRegex(locks.Held, "^b3_anchor_wal_inventory_unproved$"):
                pace._sample()
        (wal / "wrong-device").unlink()
        mount_id = self.fixture.mount_id
        for misplaced in (wal, wal / "archive_status", wal / "summaries"):
            with self.subTest(wal_mount=misplaced.name):
                with patch.object(self.fixture, "mount_id", side_effect=lambda fd:
                                  mount_id(fd) + (Path(os.readlink(f"/proc/self/fd/{fd}")) == misplaced)):
                    with self.assertRaisesRegex(locks.Held, "^b3_anchor_wal_inventory_unproved$"):
                        pace._sample()
        read_tag = fcntl.ioctl

        def wrong_anchor_tag(fd, request, *args):
            result = read_tag(fd, request, *args)
            if request == FSGETXATTR and Path(os.readlink(f"/proc/self/fd/{fd}")) == anchor:
                struct.pack_into("=I", args[0], 12, 99)
            return result

        with patch.object(fcntl, "ioctl", wrong_anchor_tag):
            with self.assertRaisesRegex(launch_module.ScratchMismatch, "^b3_anchor_wal_inventory_unproved$"):
                pace._sample()
        (wal / "one-too-many").touch()
        with self.assertRaisesRegex(locks.Held, "^b3_anchor_wal_peak_exceeded$"):
            pace._sample()
        (wal / "one-too-many").unlink()
        os.mkfifo(wal / "unexpected")
        with self.assertRaisesRegex(locks.Held, "wal_inventory_unproved"):
            pace._sample()
        (wal / "unexpected").unlink()
        (wal / "unexpected").mkdir()
        with self.assertRaisesRegex(locks.Held, "wal_inventory_unproved"):
            pace._sample()
        (wal / "unexpected").rmdir()
        (wal / "unexpected").touch()
        pace._sample()
        (wal / "unexpected").unlink()
        pace.peak = 0
        with self.assertRaisesRegex(locks.Held, "wal_inventory_unproved"):
            pace._sample(("000000010000000000000002",))

    def test_anchor_wal_counts_open_deleted_inodes_and_holds_if_unreadable(self):
        source = self.endpoint(socket_directory=False)
        anchor = source.create_child((*ANCHOR_SCOPE, "anchor-data"))
        self.addCleanup(anchor.close)
        wal = anchor.path / "pg_wal"
        wal.mkdir()
        nested = [wal / name for name in ("archive_status", "summaries")]
        for directory in nested:
            directory.mkdir()
        unlinked = [directory / "unlinked" for directory in nested]
        named, duplicate, child_only = (wal / name for name in ("named", "duplicate", "child-only"))
        outside = source.source_tmp.path / "not-wal"
        for path in (named, duplicate, child_only, outside, *unlinked):
            path.write_bytes(b"x" * 4096)
        with duplicate.open("rb") as held, outside.open("rb"):
            with ExitStack() as stack:
                for path in unlinked:
                    stack.enter_context(path.open("rb"))
                ready_in, ready_out = os.pipe()
                done_in, done_out = os.pipe()
                for fd in (ready_in, ready_out, done_in, done_out):
                    stack.callback(os.close, fd)

                def hold_open():
                    with child_only.open("rb"):
                        os.write(ready_out, b"1")
                        os.read(done_in, 1)

                pid = fork(hold_open)
                def finish():
                    os.write(done_out, b"1")
                    self.wait_ok(pid)
                release = ExitStack()
                release.callback(finish)
                stack.enter_context(release)
                self.assertEqual(os.read(ready_in, 1), b"1")
                charged = (wal, named, duplicate, child_only, *nested, *unlinked)
                expected = sum(path.stat().st_blocks * 512 for path in charged)
                child_charge = child_only.stat().st_blocks * 512
                for path in (duplicate, child_only, outside, *unlinked):
                    path.unlink()
                self.assertEqual(os.fstat(held.fileno()).st_nlink, 0)
                with patch.object(AnchorPace, "check_wal_charge") as charge:
                    pace = AnchorPace(None, source, postmaster_pid=os.getpid())
                    pace._sample()
                    charge.assert_called_once_with(expected, len(charged))
                    original_open = os.open
                    original_listdir = os.listdir

                    charge.reset_mock()
                    for failure in (PermissionError(errno.EACCES, "descriptor access denied"),
                                    FileNotFoundError(errno.ENOENT, "live process hidden")):
                        def denied(path, *args, **kwargs):
                            if path == Path(f"/proc/{pid}/fd"):
                                raise failure
                            return original_open(path, *args, **kwargs)

                        with self.subTest(failure=failure), patch.object(capacity.os, "open", side_effect=denied):
                            with self.assertRaisesRegex(locks.Held, "^b3_anchor_wal_inventory_unproved$"):
                                pace._sample()
                    charge.assert_not_called()

                    def child_descriptors(fd):
                        return isinstance(fd, int) and os.readlink(f"/proc/self/fd/{fd}") == f"/proc/{pid}/fd"

                    def deny_descriptor(path, *args, **kwargs):
                        if child_descriptors(kwargs.get("dir_fd")):
                            raise PermissionError(errno.EACCES, "one descriptor unreadable")
                        return original_open(path, *args, **kwargs)

                    def deny_listing(fd):
                        if child_descriptors(fd):
                            raise PermissionError(errno.EACCES, "descriptor listing unreadable")
                        return original_listdir(fd)

                    for operation, denied in (("open", deny_descriptor), ("listdir", deny_listing)):
                        with self.subTest(operation=operation), patch.object(capacity.os, operation, side_effect=denied):
                            with self.assertRaisesRegex(locks.Held, "^b3_anchor_wal_inventory_unproved$"):
                                pace._sample()
                            charge.assert_not_called()

                    def exit_during_read(fd):
                        if child_descriptors(fd):
                            release.close()
                            raise ProcessLookupError(errno.ESRCH, "fixture process exited")
                        return original_listdir(fd)

                    with patch.object(capacity.os, "listdir", side_effect=exit_during_read):
                        pace._sample()
                    charge.assert_called_once_with(expected - child_charge, len(charged) - 1)
                    charge.reset_mock()

                    pid = fork(lambda: None)
                    os.waitid(os.P_PID, pid, os.WEXITED | os.WNOWAIT)
                    self.assertRaises(PermissionError, original_open, Path(f"/proc/{pid}/fd"), capacity._DIR)
                    collected = False

                    def collect_after_refusal(path, *args, **kwargs):
                        nonlocal collected
                        try:
                            return original_open(path, *args, **kwargs)
                        except PermissionError:
                            if path == Path(f"/proc/{pid}/fd"):
                                self.wait_ok(pid)
                                collected = True
                            raise

                    try:
                        with patch.object(capacity.os, "open", side_effect=collect_after_refusal):
                            pace._sample()
                    finally:
                        if not collected:
                            self.wait_ok(pid)
                    self.assertTrue(collected)
                    charge.assert_called_once_with(expected - child_charge, len(charged) - 1)

    def test_anchor_progress_sampling_uses_older_redo_and_requires_order(self):
        conn = Mock()
        conn.execute.return_value.fetchone.return_value = (12, 20, 21)
        pace = AnchorPace(conn, None, trigger=64)
        with self.assertRaisesRegex(locks.Held, "checkpoint_unproved"):
            pace._positions()
        conn.execute.reset_mock()
        pace.redo = 10
        with (patch.object(pace, "_sample") as sample, patch.object(pace, "_pause") as pause):
            conn.execute.return_value.fetchone.return_value = (74, 75, 74)
            self.assertFalse(pace.delivered(capacity.MIB - 1))
            sample.assert_not_called()
            conn.execute.assert_not_called()
            self.assertTrue(pace.delivered(1))
            sample.assert_called_once()
            pause.assert_called_once()

    def test_r13_wal_phase_limits_and_verifier_envelope(self):
        for blocks, inodes in ((288 * capacity.MIB + 512, 384), (288 * capacity.MIB, 385)):
            with self.subTest(blocks=blocks, inodes=inodes):
                pace = AnchorPace(None, None)
                pace.check_wal_charge(288 * capacity.MIB, 384)
                with self.assertRaisesRegex(locks.Held, "^b3_anchor_wal_peak_exceeded$"):
                    pace.check_wal_charge(blocks, inodes)
                pace.check_wal_charge(blocks, inodes)
        for blocks, inodes in ((384 * capacity.MIB + 512, 512), (384 * capacity.MIB, 513)):
            with self.subTest(blocks=blocks, inodes=inodes):
                pace = AnchorPace(None, None)
                pace.begin_stop()
                pace.check_wal_charge(384 * capacity.MIB, 512)
                with self.assertRaisesRegex(locks.Held, "^b3_anchor_wal_stop_exceeded$"):
                    pace.check_wal_charge(blocks, inodes)
        terms = ((128 * capacity.MIB, 100), (256 * capacity.MIB, 600),
                 (64 * capacity.MIB, 100), (64 * capacity.MIB, 1000))
        capacity.check_verifier_wal(terms, 512 * capacity.MIB, 1800)
        smaller = (terms[0], (255 * capacity.MIB, 600), *terms[2:])
        capacity.check_verifier_wal(smaller, 300 * capacity.MIB, 900)
        with self.assertRaisesRegex(locks.Held, "^b3_verifier_wal_term_exceeded$"):
            capacity.check_verifier_wal(((129 * capacity.MIB, 100), *smaller[1:]), 300 * capacity.MIB, 900)
        with self.assertRaisesRegex(locks.Held, "^b3_verifier_wal_envelope_exceeded$"):
            capacity.check_verifier_wal(terms, 511 * capacity.MIB, 1801)

    def test_failed_anchor_restore_takes_stop_sample_before_success_boundary(self):
        migration = migrate.MIGRATIONS[0]
        content = b"fixture"
        parts = dict.fromkeys(("db/tenant.dump", "db/canonical.dump"), sha256(content).hexdigest())
        source = SimpleNamespace(manifest={"schema": [(migration.version, migration.digest())], "parts": parts},
                                 open_part=lambda name: BytesIO(content))
        launcher = helper.LaunchHelper(None, os.getpid(), -1, None, None,
                                     anchor=Mock(conninfo=Mock(return_value="")))
        launcher.connect = lambda endpoint: nullcontext()
        launcher.postmaster_pid = lambda _: 42
        launcher._postmasters[launcher.anchor] = 42
        launcher._stop_failed_postmaster = Mock()
        launcher.write_phase = lambda _: nullcontext()
        launcher.record_cluster_fault = Mock()
        for fault in (None, "migration", "first_sample", "birth", "stream", "boundary", "loaded_cut", "bad_report",
                      "drain", "postmaster_drain", "stop"):
            with self.subTest(fault=fault):
                launcher._stop_failed_postmaster.reset_mock()
                launcher._stop_failed_postmaster.return_value = fault != "postmaster_drain"
                launcher._stop_failed_postmaster.side_effect = OSError("stop") if fault == "stop" else None
                original = locks.Held(f"fixture_{fault}")
                pace = MagicMock()
                pace.__enter__.side_effect = original if fault == "first_sample" else None
                pace.__enter__.return_value = pace
                pace.boundary.side_effect = original if fault == "boundary" else None
                child = Mock(input_closed_early=False, notices=b"")
                child.wait.return_value = 0
                child.poll.return_value = None
                start = Mock(side_effect=original if fault == "birth" else None,
                             return_value=nullcontext(child))
                launcher.start_anchor_restore = start

                def pump(_, src=None, **kwargs):
                    if src is not None and fault in {"stream", "drain", "postmaster_drain", "stop"}:
                        raise original
                    if src is None and fault == "drain":
                        raise OSError("drain")
                    return ()

                with (patch.object(capacity, "AnchorPace", return_value=pace),
                      patch.object(helper, "child_output", side_effect=pump),
                      patch.object(migrate, "migrate_connection",
                                   side_effect=original if fault == "migration" else None),
                      patch.object(archive, "check_test_restore",
                                   side_effect=original if fault == "loaded_cut" else None, return_value={"ok": fault != "bad_report"}) as check):
                    if fault is None:
                        self.assertEqual(archive._test_restore(source, "", "", launcher), {"ok": True})
                        self.assertEqual(start.call_count, 2)
                        launcher._stop_failed_postmaster.assert_not_called()
                        check.assert_called_once()
                        continue
                    error_type = archive.UpmsError if fault == "bad_report" else locks.Held
                    with self.assertRaises(error_type) as held:
                        archive._test_restore(source, "", "", launcher)
                    if fault == "bad_report":
                        self.assertEqual(held.exception.fields["part"], "loaded_cut")
                    else:
                        self.assertIs(held.exception, original)
                    self.assertEqual(start.call_count, 0 if fault in {"migration", "first_sample"} else
                                     2 if fault in {"loaded_cut", "bad_report"} else 1)
                    self.assertEqual(check.call_count, int(fault in {"loaded_cut", "bad_report"}))
                    pace.begin_stop.assert_called_once_with()
                    pace.stop_boundary.assert_called_once_with()
                    launcher._stop_failed_postmaster.assert_called_once_with(launcher.anchor)
                    self.assertEqual(pace.stopped_boundary.call_count, int(fault != "stop"))
                    notes = getattr(original, "__notes__", ())
                    self.assertEqual("b3_anchor_restore_drain_unproved" in notes, fault == "drain")
                    self.assertEqual("b3_postgres_output_drain_unproved" in notes, fault == "postmaster_drain")
                    self.assertEqual("b3_postgres_stopped_state_unproved" in notes, fault == "stop")

        launcher._stop_failed_postmaster = Mock(return_value=True)
        broken = MagicMock(read=Mock(side_effect=OSError(errno.EIO, "read")))
        broken.__exit__.return_value = False
        for cause, opened in (("unreadable", Mock(side_effect=FileNotFoundError)), ("unreadable", lambda _: broken),
                              ("digest_mismatch", lambda _: BytesIO(b"damaged"))):
            with self.subTest(cause):               # D4 §14.4 step 1: also where the child gave up first
                child = Mock(input_closed_early=True, notices=b"")
                child.wait.return_value = child.poll.return_value = 1
                launcher.start_anchor_restore = Mock(return_value=nullcontext(child))
                source.open_part = opened
                with (patch.object(capacity, "AnchorPace", return_value=MagicMock()),
                      patch.object(helper, "child_output", return_value=()),
                      patch.object(migrate, "migrate_connection"), self.assertRaises(archive.UpmsError) as refused):
                    archive._test_restore(source, "", "", launcher)
                self.assertEqual(refused.exception.to_dict(), {"error": "archive_failed", "reason": "verification_failed",
                                                              "part": "db/tenant.dump", "cause": cause})

        wire = helper.LaunchHelper(None, os.getpid(), -1, None, None, anchor=launcher.anchor)
        stopped_child = Mock()
        stopped_child.output_drained.return_value = False
        wire._postmaster_children[wire.anchor] = stopped_child
        wire._call = Mock(side_effect=(b"live", b"live", b"0"))
        wire.read_stopped = Mock()
        self.assertFalse(wire._stop_failed_postmaster(wire.anchor))
        stopped_child.output_drained.assert_called_once_with()
        self.assertEqual(wire._call.call_args_list,
                         [call("stop", "anchor"), call("poll", "anchor"), call("poll", "anchor")])
        wire.read_stopped.assert_called_once_with(wire.anchor, after=True)
        wire._call = Mock(side_effect=(b"live", b"live", AssertionError("extra stop poll")))
        wire.read_stopped.reset_mock()
        with (patch.object(helper.time, "monotonic", side_effect=(0, 420)),
              self.assertRaisesRegex(locks.Held, "^b3_postgres_stopped_state_unproved$")):
            wire._stop_failed_postmaster(wire.anchor)
        wire.read_stopped.assert_not_called()

    def test_T14_stop_waits_for_a_checkpoint_and_skips_an_unstarted_or_proved_stop(self):
        self.assertGreaterEqual(helper._STOP_TIMEOUT, 2816 // 8 + 60)
        endpoint = Mock(data_scope=ANCHOR_SCOPE)
        wire = helper.LaunchHelper(None, os.getpid(), -1, None, None, anchor=endpoint)
        wire._call = Mock()
        error = locks.Held("fixture")
        self.assertEqual(wire.stop_cluster(endpoint, error), (False, None))
        wire._call.assert_not_called()
        wire._postmaster_children[endpoint] = Mock()
        wire._postmaster_children[endpoint].output_drained.return_value = True
        wire.stopped_ids["anchor"] = "77"
        control = Mock()
        control.wait.return_value = control.poll.return_value = 0
        for completion, drained in ((11, True), (420, True), (11, False)):
            with self.subTest(completion=completion, drained=drained):
                wire._stopped_postmasters.clear()
                wire._postmaster_children[endpoint].output_drained.return_value = drained
                wire._call.side_effect = (b"live", b"0", nullcontext(control))
                wire._call.reset_mock()
                with (patch.object(helper.time, "monotonic", side_effect=(0, completion)),
                      patch.object(helper, "child_output", return_value=()),
                      patch.object(helper, "stopped_control", return_value="77")):
                    stopped, fault = wire.stop_cluster(endpoint, locks.Held("fixture"))
                self.assertEqual(stopped, completion < 420)
                if completion == 11 and drained:
                    self.assertIsNone(fault)
                    wire._call.reset_mock()
                    self.assertEqual(wire.stop_cluster(endpoint, error), (True, None))
                    wire._call.assert_not_called()
                else:
                    self.assertEqual(str(fault), helper._FAILED_STOP)

    def test_anchor_over_deadline_refuses_even_completed_checkpoint(self):
        pace = AnchorPace(Mock(), None)
        pace.deadline = time.monotonic() - 1
        pace.pending = Future()
        pace.pending.set_result(30)
        pace.worker = Mock()
        with self.assertRaisesRegex(locks.Held, "^b3_anchor_checkpoint_timeout$"):
            pace.resume()

    def test_anchor_pipe_splits_write_at_slice_boundary(self):
        pace = Mock(remaining=5)
        pace.delivered.return_value = True
        pace.resume.side_effect = locks.Held("fixture_pause")
        with ExitStack() as stack:
            read, write = os.pipe()
            stack.callback(os.close, read)
            stdin = stack.enter_context(os.fdopen(write, "wb", buffering=0))
            out, writer = os.pipe()
            stack.callback(os.close, writer)
            stdout = stack.enter_context(os.fdopen(out, "rb", buffering=0))
            child = SimpleNamespace(stdin=stdin, stdout=stdout, stderr=None)
            with self.assertRaisesRegex(locks.Held, "fixture_pause"):
                list(helper.child_output(child, BytesIO(b"0123456789"), pace=pace))
            self.assertEqual(os.read(read, 10), b"01234")

    def test_anchor_restore_stream_windows_use_only_dump_bytes(self):
        for operation in ("anchor-tenant", "anchor-canonical"):
            with self.subTest(operation=operation):
                self.assertEqual(helper.stream_timeout(operation), 864)

    def test_anchor_delivered_maps_position_error(self):
        conn = Mock()
        conn.execute.side_effect = psycopg.OperationalError("fixture position query")
        pace = AnchorPace(conn, None)
        with patch.object(pace, "_sample"):
            with self.assertRaisesRegex(locks.Held, "^b3_anchor_checkpoint_unproved$"):
                pace.delivered(capacity.MIB)

    def test_anchor_stream_maps_checkpoint_worker_error(self):
        conn = Mock()
        conn.execute.side_effect = psycopg.errors.QueryCanceled("fixture checkpoint")
        pace = AnchorPace(conn, None, slice_bytes=4)
        with ExitStack() as stack:
            read, write = os.pipe()
            stack.callback(os.close, read)
            stdin = stack.enter_context(os.fdopen(write, "wb", buffering=0))
            out, writer = os.pipe()
            os.close(writer)
            stdout = stack.enter_context(os.fdopen(out, "rb", buffering=0))
            child = SimpleNamespace(stdin=stdin, stdout=stdout, stderr=None)
            stack.callback(pace._join_checkpoint)
            with (patch.object(pace, "_sample"),
                  patch.object(pace, "_positions", return_value=(10, 15, 12))):
                with self.assertRaisesRegex(locks.Held, "^b3_anchor_checkpoint_unproved$"):
                    list(helper.child_output(child, BytesIO(b"abcdefgh"), pace=pace))
                conn.execute.assert_called_once_with("CHECKPOINT")
            self.assertEqual(os.read(read, 8), b"abcd")
            self.assertFalse(pace.worker.is_alive())

    def test_anchor_stream_waits_for_checkpoint_after_output_eof(self):
        pace = Mock(remaining=4)
        pace.delivered.side_effect = [True, False]
        with ExitStack() as stack:
            read, write = os.pipe()
            stack.callback(os.close, read)
            stdin = stack.enter_context(os.fdopen(write, "wb", buffering=0))
            out, writer = os.pipe()
            os.close(writer)
            stdout = stack.enter_context(os.fdopen(out, "rb", buffering=0))
            child = SimpleNamespace(stdin=stdin, stdout=stdout, stderr=None)
            pace.resume.side_effect = [False, True]
            self.assertEqual(list(helper.child_output(child, BytesIO(b"abcdefgh"), pace=pace)), [])
            self.assertEqual(pace.resume.call_count, 2)
            self.assertEqual(pace.delivered.call_args_list, [call(4), call(4)])
            self.assertEqual(os.read(read, 8), b"abcdefgh")

    def verifier_stage_probe(self):
        conn = Mock()
        conn.execute.return_value.fetchone.return_value = (True,)
        conn.wait.return_value = [Mock(status=helper.ExecStatus.COMMAND_OK, command_status=b"CREATE DATABASE",
                                      error_field=Mock(return_value=None))]
        endpoint = Mock(account="fixture")
        launch = helper.LaunchHelper(None, os.getpid(), -1, None, endpoint)
        launch.connect = Mock(return_value=conn)
        launch.postmaster_pid = lambda _: 42
        launch.write_phase = Mock(return_value=nullcontext())
        launch._stop_failed_postmaster = Mock()
        launch.record_fault = Mock()
        conn.attach_mock(endpoint.check_peer, "check_peer")
        self.enterContext(patch.object(helper, "verifier_inventory_empty", return_value=True))
        self.enterContext(patch.object(helper, "receive_results"))
        return conn, lambda: helper.LaunchHelper.create_verifier_stage(launch)

    def test_verifier_stage_arms_server_deadline_before_create(self):
        conn, create_stage = self.verifier_stage_probe()

        def send(_):
            conn.execute.assert_called_with("SELECT pg_catalog.set_config('statement_timeout', %s, false)",
                                            ("30000ms",))

        conn.pgconn.send_query.side_effect = send
        conn.wait.return_value[0].error_field.return_value = b"57014"
        with self.assertRaisesRegex(locks.Held, "^b3_verifier_stage_deadline_unproved$"):
            create_stage()
        conn.cancel_safe.assert_not_called()

    def test_verifier_stage_client_deadline_cancels_pending_create(self):
        conn, create_stage = self.verifier_stage_probe()

        def wait(_, *, timeout):
            self.assertEqual(timeout, 29)
            raise psycopg.OperationalError("fixture client timeout, server has returned no result")

        conn.wait.side_effect = wait
        for peer_error in (None, locks.Held("b3_postgres_peer_unproved")):
            with self.subTest(peer_error=peer_error):
                conn.reset_mock()
                conn.check_peer.side_effect = peer_error
                with patch.object(helper, "time", monotonic=Mock(side_effect=[10, 11])):
                    with self.assertRaisesRegex(locks.Held, "^b3_verifier_stage_deadline_unproved$"):
                        create_stage()
                expected = [call.check_peer(42)]
                if peer_error is None:
                    expected.append(call.cancel_safe(timeout=2))
                conn.assert_has_calls(expected)
                conn.check_peer.assert_called_once_with(42)
                self.assertEqual(conn.cancel_safe.call_count, int(peer_error is None))

    def test_verifier_stage_refuses_late_success(self):
        conn, create_stage = self.verifier_stage_probe()
        with patch.object(helper, "time", monotonic=Mock(side_effect=[10, 11, 41])):
            with self.assertRaisesRegex(locks.Held, "^b3_verifier_stage_deadline_unproved$"):
                create_stage()
        conn.pgconn.send_query.assert_called_once()

    def test_verifier_stage_checks_template_ceiling_before_create(self):
        conn, create_stage = self.verifier_stage_probe()
        conn.execute.return_value.fetchone.return_value = (False,)
        with self.assertRaisesRegex(locks.Held, "^b3_verifier_stage_template_unproved$"):
            create_stage()
        conn.execute.assert_called_once_with("SELECT pg_catalog.pg_database_size('template0') <= %s", (32 << 20,))
        conn.pgconn.send_query.assert_not_called()

    def test_T14_diagnostics_prefer_quota_across_a_cause_chain(self):
        wire = helper.LaunchHelper(None, os.getpid(), -1, None, None)
        error = locks.Held("fixture")
        self.assertIsNone(wire._writer_space(None, error))
        first = OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))
        error.__cause__ = first
        self.assertEqual(wire._writer_space(None, error), (errno.ENOSPC, False))
        first.__cause__ = OSError(errno.EDQUOT, os.strerror(errno.EDQUOT))
        self.assertEqual(wire._writer_space(None, error), (errno.EDQUOT, False))
        first = OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))
        error.__cause__ = first
        self.assertEqual(wire._writer_space(None, error, (errno.EDQUOT, False)), (errno.EDQUOT, False))
        first.__context__ = OSError(errno.EDQUOT, os.strerror(errno.EDQUOT))
        self.assertEqual(wire._writer_space(None, error), (errno.EDQUOT, False))

    def test_T14_mismatch_type_survives_wal_sample_connect_and_temp_check(self):
        source = self.endpoint(socket_directory=False)
        anchor = FixtureEndpoint(role=ROLE, data=source.scratch, scratch=source.scratch, port=5461,
                                 database="postgres", anchor=True, scopes=source.scopes)
        anchor_data = anchor.create_child((*ANCHOR_SCOPE, workload_module.ANCHOR_DATA))
        self.addCleanup(anchor_data.close)
        (anchor_data.path / "pg_wal").mkdir(mode=0o700)
        pace = AnchorPace(None, anchor)
        self.activate()
        wire = helper.LaunchHelper(None, os.getpid(), -1, source, None, anchor=anchor)
        wire._postmasters[anchor] = os.getpid()
        conn = Mock()

        with (patch.object(anchor, "check_peer", return_value=Path("fixture")),
              patch.object(anchor, "require_session"), patch.object(psycopg, "connect", return_value=conn),
              patch.object(helper, "check_capacity_settings"), patch.object(wire, "_call") as channel):
            for observe, role in ((pace.stopped_boundary, ANCHOR_SCOPE),
                                  (source._check_tmp, SOURCE_TMP), (lambda: wire.connect(anchor), SOURCE_TMP)):
                with self.subTest(role=role, observe=observe):
                    observe()
                    path = source.scopes[role].path
                    path.chmod(0o750)
                    try:
                        with self.assertRaises(launch_module.ScratchMismatch) as caught:
                            observe()
                        self.assertEqual(caught.exception.scratch_scope, role)
                    finally:
                        path.chmod(0o700)
            channel.assert_has_calls([call("health"), call("health"),
                                      call("fault", f"{workload_module.BOUNDARY_MISMATCH}/scope-tmp")])

    def test_T14_connect_in_a_cluster_phase_leaves_the_first_record_for_its_caller(self):
        source = self.endpoint(socket_directory=False)
        anchor = FixtureEndpoint(role=ROLE, data=source.scratch, scratch=source.scratch, port=5461,
                                 database="postgres", anchor=True, scopes=source.scopes)
        self.activate()
        wire = helper.LaunchHelper(None, os.getpid(), -1, source, None, anchor=anchor)
        wire._postmasters[anchor] = os.getpid()
        path = anchor.scopes[SOURCE_SOCKETS].path
        error = launch_module.ScratchMismatch("b0d_pin_unproved", SOURCE_SOCKETS)

        def connect(_):
            anchor.scope_pin(SOURCE_SOCKETS)
            return Mock()

        with (patch.object(anchor, "connect", side_effect=connect),
              patch.object(helper, "check_capacity_settings"), patch.object(wire, "_call") as channel):
            with wire.write_phase(ANCHOR_SCOPE):
                wire.connect(anchor)
            channel.assert_has_calls([call("health"), call("health")])
            self.assertIsNone(wire._cluster_phase)
            channel.reset_mock()
            with self.assertRaises(launch_module.ScratchMismatch):
                with wire.write_phase(ANCHOR_SCOPE):
                    path.chmod(0o750)
                    try:
                        wire.connect(anchor)
                    finally:
                        path.chmod(0o700)
            self.assertEqual(channel.call_args_list, [call("health"), call("health")])
            self.assertIsNone(wire._cluster_phase)
            wire.record_cluster_fault(anchor, error)
            channel.assert_called_with("fault", f"{workload_module.BOUNDARY_MISMATCH}/scope-sockets")

    def test_T14_postmaster_drains_pinned_server_diagnostics_before_classification(self):
        prefix = b"2026-12-23 17:09:34.488 UTC [126] XX000 "
        status = prefix + b"ERROR:  could not access status of transaction 0\n"
        detail = prefix + b'DETAIL:  Could not write to file "pg_xact/0000" at offset 0: '
        short = prefix + b'ERROR:  could not extend file "base/16384/2619": wrote only 4096 of 8192 bytes at block 18\n'
        stats = prefix + b'LOG:  could not rename temporary statistics file "pg_stat/pgstat.tmp" to "pg_stat/pgstat.stat": '
        lock = prefix + b'FATAL:  could not write lock file "scope-sockets/.s.PGSQL.5461.lock": '
        temp = prefix.replace(b"XX000", b"53400") + b"ERROR:  temporary file size exceeds temp_file_limit (8192kB)\n"
        cases = (
            (status, None),
            (status + detail + b"No space left on device.\n", (errno.ENOSPC, False)),
            (status + detail + b"Disk quota exceeded.\n", (errno.EDQUOT, False)),
            (status + detail.replace(b"[126]", b"[127]") + b"Disk quota exceeded.\n", None),
            (short, (errno.ENOSPC, False)),
            (short + status + detail + b"Disk quota exceeded.\n", (errno.EDQUOT, False)),
            (stats + b"Disk quota exceeded\n", (errno.EDQUOT, False)),
            (stats.replace(b"LOG:", b"WARNING:") + b"Disk quota exceeded\n", (errno.EDQUOT, False)),
            (lock + b"Disk quota exceeded\n", (errno.EDQUOT, True)),
            (prefix + b"DETAIL:  Failing row contains (1, x\n\t" + lock + b"Disk quota exceeded\n", None),
            (prefix + b'ERROR:  blocked file "base/5/42": Disk quota exceeded\n', None),
            (prefix.replace(b"XX000", b"53100") + b'ERROR:  could not resize shared memory segment '
             b'"/PostgreSQL.123" to 1048576 bytes: No space left on device\n', None),
            (temp, ("53400", False)),
            (temp + lock + b"Disk quota exceeded\n", ("53400", False)),
            (prefix.replace(b"XX000", b"P0001") + b"ERROR:  temporary file size exceeds temp_file_limit (8192kB)\n",
             None),
        )
        for output, expected in cases:
            with self.subTest(expected=expected, output=output), ExitStack() as opened:
                endpoint = Mock(data_scope=ANCHOR_SCOPE)
                wire = helper.LaunchHelper(None, os.getpid(), -1, None, None, anchor=endpoint)
                wire._call = Mock(return_value=b"0")
                wire.read_stopped = Mock()
                (in_read, in_write), (out_read, out_write), (err_read, err_write) = (os.pipe() for _ in range(3))
                for fd in (in_read, in_write, out_read, err_read):
                    opened.callback(os.close, fd)
                child = opened.enter_context(helper.Child(wire, "anchor", 12, (in_write, out_read, err_read)))
                wire._postmaster_children[endpoint] = child
                with os.fdopen(out_write, "wb"), os.fdopen(err_write, "wb", buffering=0) as stderr:
                    for fragment in (output[:43], output[43:], b"x" * 17000 + b"\n"):
                        stderr.write(fragment)
                self.assertTrue(wire._stop_failed_postmaster(endpoint))
                self.assertEqual(child.postgres_space, expected)
                error = locks.Held("fixture_stream_closed")
                wire.record_cluster_fault(endpoint, error)
                if expected:
                    scope = SOURCE_SOCKETS if expected[1] else ANCHOR_SCOPE
                    line = "/108" if expected[0] == "53400" else ""
                    wire._call.assert_called_with("fault", f"{workload_module.WRITER_QUOTA}/{scope[-1]}{line}")
                else:
                    self.assertFalse(any(item.args[0] == "fault" for item in wire._call.call_args_list))
                wire.read_stopped.assert_called_with(endpoint, after=True)

    def test_T14_log_discards_the_tail_of_a_truncated_line(self):
        line = b'2026-12-23 17:09:34.488 UTC [126] XX000 ERROR:  could not fsync file "a": Disk quota exceeded\n'
        for lead, expected in ((b"x\n", (errno.EDQUOT, False)), (b"x" * 17000, None)):
            with self.subTest(expected=expected):
                out = Mock()
                err = Mock()
                reader = SimpleNamespace(stdout=out, stderr=err, notices=b"", postgres_space=None,
                                         _close_output=threading.Event())
                with (patch.object(helper, "_ready", side_effect=({err}, {err}, {err}, {out})),
                      patch.object(helper.os, "read", side_effect=(lead, line, b"", b""))):
                    helper.Child._postmaster_output(reader)
                self.assertEqual(reader.postgres_space, expected)
                self.assertTrue(reader._output_eof)

    def test_T14_verifier_uses_the_server_code_and_records_after_stop(self):
        quota = workload_module.WRITER_QUOTA
        cases = (
            (None, None),
            (b"XX000", b'could not extend file "base/16384/2619": Disk quota exceeded'),
            (b"53100", b'could not extend file "base/16384/2619": No space left on device'),
            (b"53100", b'could not extend file "base/16384/2619": wrote only 4096 of 8192 bytes at block 18'),
            (b"53100", b"fixture code without a file message"),
            (b"53400", b"temporary file size exceeds temp_file_limit (8192kB)"),
            (b"53100", b'could not resize shared memory segment "/PostgreSQL.123" to 1048576 bytes: '
             b"No space left on device"),
        )
        for code, message in cases:
            with self.subTest(code=code, message=message):
                conn = Mock()
                conn.execute.return_value.fetchone.return_value = (True,)
                result = Mock(status=helper.ExecStatus.COMMAND_OK if code is None else helper.ExecStatus.FATAL_ERROR,
                              command_status=b"CREATE DATABASE")
                fields = psycopg.pq.DiagnosticField
                result.error_field.side_effect = {fields.SQLSTATE: code, fields.MESSAGE_PRIMARY: message}.get
                conn.wait.return_value = [result]
                endpoint = Mock(data_scope=VERIFIER_SCOPE)
                wire = helper.LaunchHelper(None, os.getpid(), -1, None, endpoint)
                wire.connect = Mock(return_value=conn)
                wire.write_phase = Mock(return_value=nullcontext())
                events = Mock()
                wire._call = events.call
                postmaster = Mock(postgres_space=None)
                postmaster.poll.return_value = None
                wire._postmaster_children[endpoint] = postmaster
                old_view = gateb_host.Availability(0, 5, 4096)
                endpoint.require_scope_fit.return_value = old_view

                def stop(_):
                    events.stop(endpoint)
                    endpoint.require_scope_fit.return_value = replace(old_view, blocks=100)

                wire._stop_failed_postmaster = stop
                with (patch.object(helper, "verifier_inventory_empty", return_value=True),
                      patch.object(helper, "receive_results")):
                    if code is None:
                        wire.create_verifier_stage()
                        self.assertEqual(events.mock_calls, [])
                    else:
                        with self.assertRaisesRegex(locks.Held, "^b3_verifier_stage_completion_unproved$"):
                            wire.create_verifier_stage()
                        if b"shared memory segment" in message:
                            self.assertEqual(events.mock_calls, [])
                        else:
                            line = "/111" if code == b"53400" else ""
                            self.assertEqual(events.mock_calls, [call.stop(endpoint),
                                                                 call.call("fault", f"{quota}/scope-verifier{line}")])
                    endpoint.require_scope_fit.assert_not_called()
                conn.pgconn.send_query.assert_called_once()

    def test_T14_verifier_stops_and_drains_an_unknown_death_before_using_its_output(self):
        wire = helper.LaunchHelper(None, os.getpid(), -1, None, Mock(data_scope=VERIFIER_SCOPE))
        wire.write_phase = Mock(return_value=nullcontext())
        wire._create_verifier_stage = Mock()
        postmaster = Mock(postgres_space=None)
        wire._postmaster_children[wire.verification] = postmaster

        def stop(_):
            postmaster.postgres_space = (errno.EDQUOT, True)

        wire._stop_failed_postmaster = Mock(side_effect=stop)
        wire._call = Mock()
        postmaster.poll.return_value = None
        wire.create_verifier_stage()
        wire._stop_failed_postmaster.assert_not_called()
        wire._create_verifier_stage.side_effect = locks.Held("fixture_unknown_stage")
        with self.assertRaisesRegex(locks.Held, "^fixture_unknown_stage$"):
            wire.create_verifier_stage()
        wire._stop_failed_postmaster.assert_not_called()

        postmaster.poll.return_value = 1
        with self.assertRaisesRegex(locks.Held, "^fixture_unknown_stage$"):
            wire.create_verifier_stage()
        wire._stop_failed_postmaster.assert_called_once_with(wire.verification)
        wire._call.assert_called_once_with("fault", f"{workload_module.WRITER_QUOTA}/scope-sockets")

    def test_capture_refuses_expired_data_dump_before_final_wait(self):
        source = Mock()
        source.transaction.return_value = nullcontext()
        source.execute.return_value.fetchone.side_effect = [(False, "fixture", "160015"), ("source",)]
        anchor = Mock()
        anchor.execute.return_value.fetchone.side_effect = [(20,), ("anchor",)]
        launcher = Mock()
        launcher.write_phase.return_value = nullcontext()
        store = SimpleNamespace(root=self.root)
        cfg = SimpleNamespace(tenant="fixture", objects=self.root, local_log="fixture", pg_bin=None)
        cluster = {"system_identifier": "21"}
        attempt = new_id()
        record = dict(attempt=attempt, image=f"upgrade-{attempt}.upmsimg", phase="prepared", cluster=cluster,
                      tenant=cfg.tenant, enrollment="fixture", profile="fixture", custody_parent="fixture")
        server = Mock(cfg=cfg)
        server.capture_cluster_identity.return_value = cluster
        server.connect.return_value = nullcontext(source)
        selected = SimpleNamespace(_selection_launcher=launcher, file_binding=Mock(digest="fixture"),
                                   kit_signing_public_key="signer")
        kit = SimpleNamespace(instance="fixture", recovery_recipient="recipient", signing_public_key="signer")
        reader = Mock(tenant_id=cfg.tenant)
        dump = Mock(slot="source-data")
        dump.poll.return_value = None
        elapsed = 0

        def seal(_directory, _name, components, *, before_publish, **_):
            nonlocal elapsed
            self.assertEqual([(name, file.read()) for name, file in components],
                             [("keys", b"keys"), ("log", b"log"), ("database", b"dump")])
            elapsed = helper.stream_timeout(dump.slot) + 1
            before_publish()
            self.fail("accepted a data dump after its deadline")

        cut = upgrade_source.StartingCut(1, datetime(2026, 12, 20, tzinfo=timezone.utc),
                                         1, "fixture", "fixture", "fixture", ())
        capture = inspect.unwrap(upgrade_capture.capture_prepared)
        with (patch.multiple(upgrade_capture,
                             _HelperSource=Mock(return_value=server), _selected_archive_target=Mock(),
                             _log=Mock(return_value=(b"log", "fixture")), admit_source_catalog=Mock(),
                             _snapshot_format=Mock(), check_source_settings=Mock(),
                             verify_starting_cut=Mock(return_value=cut), _key_refs=Mock(return_value=((), ())),
                             _keys=Mock(return_value=b"keys"), _catalog_digest=Mock(return_value="fixture"),
                             _role_database=Mock(return_value="fixture"), logical_digest=Mock(),
                             _data_dump=Mock(return_value=nullcontext(dump)),
                             child_output=Mock(return_value=iter([b"dump"])),
                             time=SimpleNamespace(monotonic=lambda: elapsed)),
              patch.object(upgrade, "_require_image_prepared"),
              patch.object(upgrade_capture.backup, "current_config",
                           return_value={"recovery_public_key": "recipient", "signing_public_key": "signer"}),
              patch.object(upgrade_log, "verify_contents"),
              patch.object(upgrade_custody, "_parent", return_value=nullcontext((None, "fixture"))),
              patch.object(upgrade_image, "seal", side_effect=seal)):
            with self.assertRaises(archive.UpmsError) as refused:
                capture(server, record, anchor=anchor, selected=selected, archive_name="fixture",
                        store=store, reader=reader, kit=kit, attested_source_build="2" * 64,
                        maximum_bytes=1024, hit=Mock(), launcher=launcher)
        self.assertEqual(refused.exception.fields["check"], "image_dump")
        dump.wait.assert_not_called()
        dump.kill.assert_called_once()

    def test_anchor_checkpoint_privilege_error_and_join(self):
        conn = Mock()
        conn.execute.return_value.fetchone.return_value = (False,)
        with self.assertRaisesRegex(locks.Held, "checkpoint_privilege_unproved"):
            with AnchorPace(conn, None):
                self.fail("started an unprivileged checkpoint")
        conn.execute.return_value.fetchone.return_value = (True,)
        pace = AnchorPace(conn, None)
        with patch.object(pace, "_checkpoint", side_effect=psycopg.errors.QueryCanceled()):
            with self.assertRaisesRegex(locks.Held, "checkpoint_unproved"):
                with pace:
                    self.fail("entered with a failed checkpoint")
        self.assertFalse(pace.worker.is_alive())
        for peer_error in (None, locks.Held("b3_postgres_peer_unproved")):
            with self.subTest(peer_error=peer_error):
                allowed = threading.Event()
                conn.reset_mock()
                conn.cancel_safe.side_effect = lambda **_: allowed.set()
                conn.check_peer.side_effect = peer_error
                endpoint = SimpleNamespace(check_peer=conn.check_peer)
                pace = AnchorPace(conn, endpoint, seconds=0.03, postmaster_pid=42)
                with patch.object(pace, "_checkpoint", side_effect=lambda: allowed.wait(0.3)):
                    with self.assertRaisesRegex(locks.Held, "checkpoint_timeout"):
                        with pace:
                            self.fail("entered after checkpoint timeout")
                expected = [call.check_peer(42)]
                if peer_error is None:
                    expected.append(call.cancel_safe(timeout=2))
                self.assertEqual(conn.mock_calls[-len(expected):], expected)
                self.assertEqual(conn.cancel_safe.call_count, int(peer_error is None))
                self.assertFalse(pace.worker.is_alive())

    def test_option_a_inventory_requires_owner_binding_and_exact_root(self):
        ratification = W / "workplans/active/UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md"
        digest = sha256(ratification.read_bytes()).hexdigest()
        self.assertEqual(digest, gateb_scratch.OPTION_A_OWNER_DECISION_SHA256)
        for name in ("anchor-data", "anchor-socket", "archive-selection"):
            with self.subTest(name=name):
                self.assertTrue(gateb_recovery._classify(ROLE, name, None).directory)
                for other in (None, "", "a" * 64, digest.upper()):
                    with patch.object(gateb_scratch, "OPTION_A_OWNER_DECISION_SHA256", other):
                        with self.assertRaisesRegex(gateb_protocol.Refused, "^recovery_copy_name_unclassifiable$"):
                            gateb_recovery._classify(ROLE, name, None)
                for root in ("live", "stage", "custody", "scratch:diag", "scratch:decompress"):
                    with self.assertRaisesRegex(gateb_protocol.Refused, "^recovery_copy_at_wrong_root$"):
                        gateb_recovery._classify(root, name, None)
                self.assertTrue(gateb_recovery._reserved_copy_name("live", name))
        parent = self.role_pin(ROLE)
        for name in ("anchor-data", "archive-selection"):
            entry = parent.path / name
            entry.mkdir(mode=0o755)
            entry.chmod(0o755)
            with self.assertRaisesRegex(gateb_protocol.Refused, "recovery_copy_unreadable"):
                gateb_recovery._check_postgres_scratch(parent.fd, entry.stat())
            entry.chmod(0o700)
            gateb_recovery._check_postgres_scratch(parent.fd, entry.stat())

    def test_option_a_preserves_installed_reader_and_initializer_holds(self):
        head = SimpleNamespace(digest="prepared", attempt=1)
        history = SimpleNamespace(head=head, fact=lambda _: SimpleNamespace(data=(head.digest, ())))
        state = SimpleNamespace(ledger=None, enrollment=SimpleNamespace(identity="fixture"), scratches=(),
                                container=SimpleNamespace(directories=(SimpleNamespace(system_identifier="1"),)))
        entry = gateb_entry._Entry(None, None, SimpleNamespace(root=W), None, None, ())
        entry.session = SimpleNamespace(revalidate=Mock(), pins={ROLE: None, VERIFIER_SCOPE: None})
        with (patch.object(gateb_entry, "_successor_selection", return_value={"F-capture", "F-launch"}),
              patch.object(gateb_entry, "_uses_successor_locks", return_value=True),
              patch.object(gateb_protocol, "_history", return_value=history),
              patch.object(gateb_entry, "prospective_copies",
                           return_value=[SimpleNamespace(role=ROLE, scope=VERIFIER_SCOPE[1])]),
              patch.object(entry, "_require_stopped_live") as stopped):
            with self.assertRaisesRegex(gateb_protocol.Refused, "^reader_full_demand_unproved$"):
                upgrade_capture.installed_reader(entry, state)
            stopped.assert_called_once_with("1")
            entry.session.revalidate.assert_called_once_with(entry.lock)
            entry.session.pins.pop(VERIFIER_SCOPE)
            stopped.reset_mock()
            with self.assertRaisesRegex(gateb_protocol.Refused, "^recovery_copy_allocation_unavailable$"):
                upgrade_capture.installed_reader(entry, state)
            stopped.assert_not_called()

        with self.assertRaisesRegex(locks.Held, "^b3_fixture_binding_required$"):
            helper.start_public_helper(
                fixture=SimpleNamespace(root=W, uid=os.geteuid()), expected=None, parent=None,
                endpoint=None, instance=None, source=None, verification=None, workload=None,
                boot=None, attempt=None, authorize=None, backend=None, view=None, stack=None, anchor=None)

    def test_socket_check_rechecks_hba_bytes(self):
        endpoint = self.endpoint(socket_directory=False)
        endpoint._create_socket()
        path = endpoint.socket_parent.path / endpoint.socket_name / "pg_hba.conf"
        path.write_text("local all all reject\n")
        with self.assertRaisesRegex(locks.Held, "b3_postgres_endpoint_unproved"):
            endpoint.conninfo()

    def test_selection_limits_and_anchor_and_capture_bindings(self):
        endpoint = self.endpoint()
        root = endpoint.scratch.path / "archive-selection"
        launcher = SimpleNamespace(source=endpoint, anchor=endpoint, write_phase=Mock(),
                                   require_session=Mock())
        for decoded, members in ((None, 2), (1024, None)):
            with self.assertRaises(archive.UpmsError) as refused:
                archive.validate(None, None, root, pg_bin=None, launcher=launcher,
                                 maximum_decompressed_bytes=decoded, maximum_members=members)
            self.assertEqual(refused.exception.fields["part"], "selection")
        launcher.write_phase.assert_not_called()
        selected = SimpleNamespace(_selection_launcher=launcher)
        with self.assertRaises(archive.UpmsError) as refused:
            archive.test_restore(selected, scratch_conninfo="different", pg_bin=None, launcher=launcher)
        self.assertEqual(refused.exception.fields["part"], "selection")
        launcher.write_phase.assert_not_called()
        with ExitStack() as stack:
            fd = os.open(endpoint.source_tmp.path, os.O_RDONLY | os.O_DIRECTORY)
            stack.callback(os.close, fd)
            other = os.dup(fd)
            stack.callback(os.close, other)
            selected._selection_fd = fd
            launcher.selection_fd = fd
            launcher.write_phase.return_value = nullcontext()
            with patch.object(archive, "_test_restore", return_value={}) as restore:
                dsn = endpoint.conninfo()
                self.assertEqual(archive.test_restore(selected, scratch_conninfo=dsn,
                                                      pg_bin=None, launcher=launcher), {})
                restore.assert_called_once()
                launcher.write_phase.reset_mock()
                restore.reset_mock()
                launcher.selection_fd = other
                with self.assertRaises(archive.UpmsError) as refused:
                    archive.test_restore(selected, scratch_conninfo=dsn, pg_bin=None, launcher=launcher)
                self.assertEqual(refused.exception.fields["part"], "selection")
                launcher.write_phase.assert_not_called()
                restore.assert_not_called()
        with self.assertRaises(archive.UpmsError) as refused:
            inspect.unwrap(upgrade_capture.capture_prepared)(
                SimpleNamespace(cfg=None), {}, anchor=None, selected=SimpleNamespace(), archive_name="",
                store=None, reader=None, kit=None, attested_source_build="", maximum_bytes=1, hit=None,
                launcher=launcher)
        self.assertEqual(refused.exception.fields["check"], "image_selection")

    def test_selection_enforces_combined_ordinary_dump_ceiling(self):
        archive_id = "a" * 32
        parts = {name: b"fixture" for name in archive.REQUIRED_PARTS}
        stamp = "2026-12-20T00:00:00Z"
        manifest = dict(format=archive.FORMAT, archive_id=archive_id, instance="fixture", tenant_id="fixture",
                        cut=0, cut_at=stamp, created_at=stamp, effective_mode="archive",
                        log=dict(first=0, last=0, undecided=[]), closure={"closure": "closed"},
                        schema=[[1, "fixture"]], row_counts={}, payloads=0, payload_bytes=0, payload_units=[],
                        parts={name: sha256(data).hexdigest() for name, data in parts.items()}, targets=[])
        parts["manifest.json"] = json.dumps(manifest).encode()
        sealed = self.root / "fixture.arc"
        sealed.touch()
        kit = SimpleNamespace(instance="fixture", recovery_identity="fixture", signing_public_key="fixture")
        compressed = archive.zstandard.ZstdCompressor().compress(b"")
        ceiling = 192 * 1024**2
        for canonical, tenant, gate_b, accepted in ((ceiling // 2, ceiling // 2, True, True),
                                                     (ceiling // 2, ceiling // 2 + 1, True, False),
                                                     (-1, ceiling + 1, True, False),
                                                     (ceiling // 2, ceiling // 2 + 1, False, True)):
            with self.subTest(canonical=canonical, tenant=tenant, gate_b=gate_b), ExitStack() as held:
                scratch = self.root / f"selection-{tenant}-{gate_b}"
                root = scratch / "scope-selection/archive-selection"
                launcher = None
                if gate_b:
                    root.mkdir(mode=0o700, parents=True)
                    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
                    held.callback(os.close, fd)
                    launcher = SimpleNamespace(source=SimpleNamespace(scratch=SimpleNamespace(path=scratch)),
                                               selection_fd=fd, write_phase=lambda _: nullcontext(),
                                               selection_path=lambda: root, prepare_selection=Mock(return_value=root))
                    for wrong in (scratch / root.name, scratch / "scope-anchor" / root.name):
                        with self.assertRaises(archive.UpmsError) as refused:
                            archive.validate(sealed, kit, wrong, pg_bin="", launcher=launcher,
                                             maximum_decompressed_bytes=1, maximum_members=1)
                        self.assertEqual(refused.exception.fields["part"], "selection")
                        launcher.prepare_selection.assert_not_called()
                else:
                    held.enter_context(patch.object(upgrade, "require_legacy_programs"))
                sizes = {"db/canonical.dump": canonical, "db/tenant.dump": tenant}
                members = [tarfile.TarInfo(name) for name in parts]
                for member in members:
                    member.size = sizes.get(member.name, len(parts[member.name]))
                tar = MagicMock()
                tar.__iter__.return_value = iter(members)
                tar.extractfile.side_effect = lambda member: BytesIO(parts[member.name])
                held.enter_context(patch.object(archive.tarfile, "open", return_value=nullcontext(tar)))
                held.enter_context(patch.object(archive, "verify_signature", return_value=archive_id))
                held.enter_context(patch.object(archive, "read_header", return_value=(None, 0, 0, None)))
                held.enter_context(patch.object(archive, "x25519", SimpleNamespace(
                    Identity=SimpleNamespace(from_str=lambda _: object()))))
                held.enter_context(patch.object(archive.pyrage, "decrypt_io",
                                                side_effect=lambda _, out, __: out.write(compressed)))
                select = held.enter_context(patch.object(archive, "snapshot_payload_units", return_value=[]))
                held.enter_context(patch.object(archive.Validated, "keys"))
                args = dict(pg_bin=None, launcher=launcher, maximum_decompressed_bytes=640 * 1024**2,
                            maximum_members=11_000)
                if accepted:
                    self.assertEqual(archive.validate(sealed, kit, root, **args).archive_id, archive_id)
                    select.assert_called_once()
                    if launcher is not None:
                        for item in root.iterdir():
                            if item.is_dir():
                                shutil.rmtree(item)
                            else:
                                item.unlink()
                        select.reset_mock()
                        tar.__iter__.return_value = iter(members)
                        with (patch.object(archive.shutil, "copyfileobj",
                                           side_effect=OSError(errno.ENOSPC, "fixture extraction")),
                              self.assertRaises(OSError) as full):
                            archive.validate(sealed, kit, root, **args)
                        self.assertEqual(full.exception.errno, errno.ENOSPC)
                        self.assertTrue((root / "archive.tar.zst").is_file())
                        (root / "archive.tar.zst").unlink()
                        shutil.rmtree(root / "parts")
                        other = os.dup(fd)
                        held.callback(os.close, other)

                        def changed(*_):
                            launcher.selection_fd = other
                            return archive_id

                        with (patch.object(archive, "verify_signature", side_effect=changed),
                              patch.object(archive.pyrage, "decrypt_io",
                                           side_effect=AssertionError("changed selection reached its writer"))):
                            with self.assertRaises(archive.UpmsError) as refused:
                                archive.validate(sealed, kit, root, **args)
                            self.assertEqual(refused.exception.fields["part"], "selection")
                            self.assertEqual(list(root.iterdir()), [])
                            select.assert_not_called()
                        launcher.selection_fd = fd
                else:
                    with self.assertRaises(archive.UpmsError) as refused:
                        archive.validate(sealed, kit, root, **args)
                    self.assertEqual(refused.exception.fields["part"], "ordinary_dump_ceiling")
                    self.assertFalse((root / "parts/db/tenant.dump").exists())
                    refused_dump = members[0 if canonical < 0 else 1]
                    self.assertNotIn(call(refused_dump), tar.extractfile.call_args_list)
                    select.assert_not_called()

    def test_descriptor_relative_selection_ignores_replacement_directory(self):
        parent = self.role_pin(ROLE)
        old = parent.path / "archive-selection"
        old.mkdir(mode=0o700)
        fd = os.open(old, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, fd)
        renamed = old.with_name("retained-selection")
        old.rename(renamed)
        old.mkdir(mode=0o700)
        with archive._selection_file(fd, "db/test", "xb") as part:
            part.write(b"fixture")
        self.assertEqual((renamed / "db/test").read_bytes(), b"fixture")
        self.assertFalse((old / "db").exists())
        with archive._selection_file(fd, "db/test", "rb") as part:
            stream = archive._PartStream(part, "0" * 64, "db/test")
            self.assertEqual(stream.read(2), b"fi")
            with self.assertRaises(archive.UpmsError):
                stream.require_digest()

    def test_verifier_refuses_early_close_even_when_final_chunk_was_read(self):
        with ExitStack() as stack:
            def pipe():
                read, write = os.pipe()
                return (stack.enter_context(os.fdopen(read, "rb", buffering=0)),
                        stack.enter_context(os.fdopen(write, "wb", buffering=0)))
            reader, stdin = pipe()
            stdout, writer = pipe()
            reader.close()
            writer.close()
            child = SimpleNamespace(stdin=stdin, stdout=stdout, stderr=None,
                                    wait=lambda **_: 0, poll=lambda: 0)
            image = archive._Range(BytesIO(b"last bytes"), 0, 10)
            with (patch.object(upgrade, "require_legacy_programs"),
                  patch.object(upgrade_capture.subprocess, "Popen", return_value=nullcontext(child)),
                  self.assertRaises(archive.UpmsError) as refused):
                upgrade_capture._restore_database(SimpleNamespace(info=SimpleNamespace(dsn="")), ".", image)
            self.assertEqual(refused.exception.fields["check"], "image_load")
            self.assertEqual(image.left, 0)
            self.assertTrue(child.input_closed_early)

    def test_selection_refuses_wrong_alias_mount_directory_and_file(self):
        endpoint = self.endpoint(socket_directory=False)
        scope = endpoint.scopes[SELECTION_SCOPE]
        selected = scope.path / "archive-selection"
        selected.mkdir(mode=0o700)
        misplaced = [endpoint.scratch.path / selected.name, endpoint.source_tmp.path / selected.name]
        for wrong in misplaced:
            wrong.mkdir(mode=0o700)
        for wrong, defect in ((selected, None), *((path, None) for path in misplaced),
                              (selected, "mount"), (selected, "tag")):
            with self.subTest(scope=wrong.parent.name, defect=defect), ExitStack() as stack:
                fd = os.open(wrong, os.O_RDONLY | os.O_DIRECTORY)
                launch = helper.LaunchHelper(None, os.getpid(), -1, endpoint, None, anchor=endpoint, stack=stack)
                stack.enter_context(patch.object(launch, "_call", return_value=fd))
                if defect == "mount":
                    existing = endpoint.scratch.fixture.mount_id
                    stack.enter_context(patch.object(endpoint.scratch.fixture, "mount_id",
                                                    side_effect=lambda value: -1 if value == fd else existing(value)))
                if defect == "tag":
                    read_tag = fcntl.ioctl

                    def wrong_tag(fd, request, *args):
                        result = read_tag(fd, request, *args)
                        if request == FSGETXATTR and Path(os.readlink(f"/proc/self/fd/{fd}")) == selected:
                            struct.pack_into("=I", args[0], 12, 99)
                        return result

                    stack.enter_context(patch.object(fcntl, "ioctl", wrong_tag))
                if wrong == selected and defect is None:
                    self.assertEqual(launch.prepare_selection(), selected)
                    self.assertEqual(launch.selection_fd, fd)
                    launch._call.reset_mock()
                    launch._call.side_effect = AssertionError("sent a second selection request")
                    with self.assertRaisesRegex(locks.Held, "^b3_helper_request_unproved$"):
                        launch.prepare_selection()
                    launch._call.assert_not_called()
                else:
                    reason = "b0d_pin_unproved" if defect == "tag" else "b3_postgres_endpoint_unproved"
                    with self.assertRaisesRegex(launch_module.ScratchMismatch, f"^{reason}$"):
                        launch.prepare_selection()
                    self.assertIsNone(launch.selection_fd)
                    with self.assertRaises(OSError):
                        os.fstat(fd)
        with ExitStack() as stack:
            fd = os.open(selected, os.O_RDONLY | os.O_DIRECTORY)
            launch = helper.LaunchHelper(None, os.getpid(), -1, endpoint, None, anchor=endpoint, stack=stack)
            with (patch.object(launch, "_call", return_value=fd),
                  patch.object(endpoint, "require_scope_fit",
                               side_effect=locks.Held("b3_scratch_capacity_unproved")),
                  patch.object(launch, "record_fault") as record):
                with self.assertRaisesRegex(locks.Held, "^b3_scratch_capacity_unproved$"):
                    launch.prepare_selection()
                record.assert_called_once()
                self.assertIsNone(launch.selection_fd)
                self.assertTrue(selected.is_dir())
                with self.assertRaises(OSError):
                    os.fstat(fd)
        fd = os.open(selected, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, fd)
        with archive._selection_file(fd, "parts/keys.age", "xb") as part:
            part.write(b"original")
        part = selected / "parts/keys.age"
        os.link(part, part.with_name("alias"))
        with self.assertRaises(archive.UpmsError):
            archive._selection_file(fd, "parts/keys.age", "rb")
        part.with_name("alias").unlink()
        part.parent.chmod(0o755)
        with self.assertRaises(archive.UpmsError):
            archive._selection_file(fd, "parts/keys.age", "rb")
        part.parent.chmod(0o700)
        validated = archive.Validated("archive", {"parts": {"keys.age": sha256(b"original").hexdigest()}},
                                      str(selected), _selection_fd=fd)
        validated._selection_launcher = SimpleNamespace(selection_fd=fd)
        self.assertEqual(validated.read_part("keys.age"), b"original")
        with self.assertRaises(archive.UpmsError) as path_only:
            validated.part("keys.age")
        self.assertEqual(path_only.exception.fields["part"], "selection")
        part.write_bytes(b"changed!")
        with self.assertRaises(archive.UpmsError):
            validated.read_part("keys.age")
        validated._selection_launcher.selection_fd = -1
        with self.assertRaises(archive.UpmsError):
            validated.open_part("keys.age")

    def test_T6_selection_rejects_a_second_resident_before_adopting_descriptor(self):
        source = self.endpoint(socket_directory=False)
        scope = source.scopes[SELECTION_SCOPE]
        selected = scope.path / "archive-selection"
        selected.mkdir(mode=0o700)
        other = scope.path / "old"
        for occupied in (False, True):
            with self.subTest(occupied=occupied), ExitStack() as stack:
                handle = os.open(selected, os.O_RDONLY | os.O_DIRECTORY)
                launch = helper.LaunchHelper(None, os.getpid(), -1, source, None, anchor=source, stack=stack)
                if occupied:
                    other.touch(mode=0o600)
                with patch.object(launch, "_call", return_value=handle):
                    if not occupied:
                        self.assertEqual(launch.prepare_selection(), selected)
                        self.assertEqual(launch.selection_fd, handle)
                    else:
                        with self.assertRaisesRegex(locks.Held, "^b3_scratch_in_use$"):
                            launch.prepare_selection()
                        self.assertIsNone(launch.selection_fd)
                        self.assertTrue(other.is_file())
                        with self.assertRaises(OSError):
                            os.fstat(handle)
                self.assertTrue(selected.is_dir())

    def test_selection_reader_requires_digest_after_consuming_output(self):
        parent = self.role_pin(ROLE)
        fd = os.open(parent.path, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, fd)
        with archive._selection_file(fd, "db/canonical.dump", "xb") as part:
            part.write(b"changed")
        start = Mock(side_effect=lambda table: nullcontext(SimpleNamespace(
            slot=f"selection-{table}", wait=lambda **_: 0, poll=lambda: 0)))
        launch = SimpleNamespace(selection_fd=fd, start_selection_read=start)
        def pump(_, source, **__):
            source.read(4096)
            return iter(())

        def stream(table, contents):
            return archive._copy_column(None, "db/canonical.dump", table, ["payload_ref"], launcher=launch,
                                        selection_fd=fd, digest=sha256(contents).hexdigest())

        other = os.dup(fd)
        self.addCleanup(os.close, other)
        with patch.object(helper, "child_output", side_effect=pump):
            for table in ("event", "tombstone"):
                with self.subTest(table=table):
                    self.assertEqual(stream(table, b"changed"), [])
                    with self.assertRaises(archive.UpmsError):
                        stream(table, b"original")
                    start.reset_mock()
                    with patch.object(launch, "selection_fd", other), self.assertRaises(archive.UpmsError) as refused:
                        stream(table, b"changed")
                    self.assertEqual(refused.exception.fields["part"], "selection")
                    start.assert_not_called()

    def test_anchor_restore_rejects_early_input_close(self):
        part = b"fixture"
        v = SimpleNamespace(manifest={"schema": [[migrate.MIGRATIONS[0].version, migrate.MIGRATIONS[0].digest()]],
                                      "parts": {name: sha256(part).hexdigest()
                                                for name in ("db/tenant.dump", "db/canonical.dump")}},
                            open_part=lambda _: BytesIO(part))
        endpoint = Mock(conninfo=Mock(return_value=None))
        child = SimpleNamespace(input_closed_early=True, wait=lambda **_: 0, poll=lambda: 0)
        launch = SimpleNamespace(anchor=endpoint, connect=lambda _: nullcontext(None),
                                 postmaster_pid=lambda _: 42, stop_cluster=Mock(return_value=(True, None)),
                                 start_anchor_restore=lambda _: nullcontext(child))
        launch.write_phase = lambda _: nullcontext()
        launch.record_cluster_fault = Mock()
        pace = MagicMock()
        with (patch.object(migrate, "migrate_connection"),
              patch.object(capacity, "AnchorPace", return_value=pace),
              patch.object(helper, "child_output", return_value=iter(())),
              patch.object(archive, "check_test_restore") as check):
            with self.assertRaises(archive.UpmsError) as refused:
                archive._test_restore(v, None, None, launch)
            self.assertEqual(refused.exception.fields["part"], "db/tenant.dump")
            pace.boundary.assert_not_called()
            pace.begin_stop.assert_called_once_with()
            pace.stop_boundary.assert_called_once_with()
            launch.stop_cluster.assert_called_once()
            check.assert_not_called()

    def test_helper_stops_clients_before_postmasters(self):
        producer = helper._Producer(None, None, None, None, None, None, None, None, None, None)
        producer.children = {"verify": (1, None), "source-data": (2, None), "anchor": (3, None)}
        with patch.object(helper, "_alive", return_value=True), patch.object(producer, "control") as control:
            producer.stop_on_disconnect(0)
        self.assertEqual([call.args for call in control.call_args_list],
                         [("cancel", "source-data"), ("stop", "verify"), ("stop", "anchor")])

    def test_producer_demands_stopped_read_and_no_live_postmaster(self):
        endpoint = SimpleNamespace(purpose="verify", role=ROLE, data=object(), scratch=object())
        supervisor = Mock()
        supervisor.start_postgres.side_effect = locks.Held("fixture_launch_reached")
        producer = helper._Producer(supervisor, None, endpoint, None, None, None, None, None, None, None)
        producer.children = {"verify-init": (1, 0)}
        with self.assertRaisesRegex(locks.Held, "endpoint_unproved"):
            producer.launch("verify", "", None)
        producer.children["verify"] = (2, None)
        with patch.object(producer, "status", side_effect=lambda slot: None if slot == "verify" else 0):
            with self.assertRaisesRegex(locks.Held, "endpoint_unproved"):
                producer.launch("verify-clean-after", "", None)
        supervisor.start_postgres.assert_not_called()

    def test_stopped_read_rejects_shared_or_changed_identifier(self):
        launch = Mock(spec=helper.LaunchHelper)
        launch._role.return_value = "verify"
        launch.stopped_ids = {"anchor": "43", "verify": "42"}
        launch._call.return_value = nullcontext(SimpleNamespace(wait=lambda *_: 0, poll=lambda: 0))
        with patch.object(helper, "child_output", return_value=iter(())):
            for after, ident in ((False, "43"), (True, "44")):
                with (self.subTest(after=after, ident=ident), patch.object(helper, "stopped_control", return_value=ident),
                      self.assertRaisesRegex(locks.Held, "stopped_state_unproved")):
                    helper.LaunchHelper.read_stopped(launch, None, after=after)

    def test_dump_rechecks_capacity_before_source_child(self):
        launch = Mock(spec=helper.LaunchHelper)
        launch._role.return_value = "source"
        launch._source_session = SimpleNamespace(closed=False)
        with (patch.object(helper, "check_source_settings"),
              patch.object(helper, "check_capacity_settings", side_effect=locks.Held("capacity_fixture"))):
            with self.assertRaisesRegex(locks.Held, "capacity_fixture"):
                helper.LaunchHelper.start_dump(launch, object(), "snapshot")
        launch._call.assert_not_called()

    def initializer_fixture(self):
        prefix = self.root / "initializer"
        prefix.mkdir(mode=0o700)
        empty = prefix / "empty-path"
        empty.mkdir(mode=0o700)
        runtime = self.root / "runtime-files"
        runtime.mkdir(mode=0o700)
        shell, loader, libc = (runtime / name for name in ("shell", "loader", "libc"))
        interpreter = os.fsencode(loader) + b"\0"
        header = bytearray(64)
        header[:7] = b"\x7fELF\x02\x01\x01"
        struct.pack_into("<H", header, 18, 62)
        struct.pack_into("<Q", header, 32, len(header))
        struct.pack_into("<HH", header, 54, 56, 1)
        program = struct.pack("<IIQQQQQQ", 3, 0, 120, 0, 0, len(interpreter), len(interpreter), 1)
        shell.write_bytes(header + program + interpreter)
        loader.write_bytes(b"fixture loader")
        libc.write_bytes(b"fixture libc")
        paths = dict(shell=shell, loader=loader, libc=libc)
        for path in paths.values():
            path.chmod(0o644)
        inventory = {f"bin/{name}": "" for name in PROGRAMS}
        inventory.update({"lib/ld-linux-x86-64.so.2": "", "share/postgresql/postgres.bki": ""})
        pins = {name: sha256(path.read_bytes()).hexdigest() for name, path in paths.items()}
        self.enterContext(patch.multiple(workload_module, _INIT_SHELL=shell, _INIT_LOADER=loader, _INIT_LIBC=libc))

        def walk(root, path, uid):
            if root == Path("/") and uid == 0:
                return trusted_directory(runtime, path, self.fixture.owner_uid)
            return trusted_directory(root, path, uid)

        def observed(fd):
            info = os.fstat(fd)
            return SimpleNamespace(st_uid=0, st_mode=info.st_mode, st_dev=info.st_dev,
                                   st_ino=info.st_ino, st_ctime_ns=info.st_ctime_ns)

        self.enterContext(patch.object(workload_module, "trusted_directory", side_effect=walk))
        self.enterContext(patch.object(workload_module, "os", SimpleNamespace(**{**vars(os), "fstat": observed})))
        return prefix, inventory, pins, paths

    def test_initializer_refuses_unpinned_runtime_and_nonempty_path(self):
        prefix, inventory, pins, paths = self.initializer_fixture()
        fixture_workload = Workload(self.fixture, prefix, inventory, initializer_fingerprints=pins)
        self.assertEqual(fixture_workload.initializer_path(), prefix / "empty-path")
        for component in pins:
            bad = Workload(self.fixture, prefix, inventory,
                            initializer_fingerprints={**pins, component: "0" * 64})
            with self.assertRaisesRegex(locks.Held, f"initializer_{component}_unproved"):
                bad.initializer_path()
        paths["shell"].chmod(0o664)
        with self.assertRaisesRegex(locks.Held, "initializer_shell_unproved"):
            fixture_workload.initializer_path()
        paths["shell"].chmod(0o644)
        (prefix / "empty-path" / "locale").touch()
        with self.assertRaisesRegex(locks.Held, "initializer_path_unproved"):
            fixture_workload.initializer_path()

    def test_initializer_requires_pinned_shell_interpreter(self):
        prefix, inventory, pins, paths = self.initializer_fixture()
        shell = paths["shell"]
        wrong = shell.read_bytes().replace(os.fsencode(paths["loader"]), os.fsencode(paths["libc"]) + b"xx")
        shell.write_bytes(wrong)
        workload = Workload(self.fixture, prefix, inventory,
                            initializer_fingerprints={**pins, "shell": sha256(wrong).hexdigest()})
        with self.assertRaisesRegex(locks.Held, "^b3_initializer_shell_unproved$"):
            workload.initializer_path()

    def test_initializer_rechecks_identity_and_ctime_after_hash(self):
        prefix, inventory, pins, paths = self.initializer_fixture()
        workload = Workload(self.fixture, prefix, inventory, initializer_fingerprints=pins)
        shell = paths["shell"]
        content = shell.read_bytes()
        digest = workload_module.file_digest
        fstat = workload_module.os.fstat

        def older_ctime(fd):
            observation = fstat(fd)
            observation.st_ctime_ns -= 1
            return observation

        with patch.object(workload_module.os, "fstat", side_effect=older_ctime):
            with self.assertRaisesRegex(locks.Held, "^b3_initializer_shell_unproved$"):
                workload.initializer_path()

        def digest_then_replace(*args):
            value = digest(*args)
            new = shell.with_suffix(".new")
            new.write_bytes(content)
            new.replace(shell)
            return value

        with patch.object(workload_module, "file_digest", digest_then_replace):
            with self.assertRaisesRegex(locks.Held, "^b3_initializer_shell_unproved$"):
                workload.initializer_path()

    def test_initializer_maps_failed_component_trust_walk(self):
        prefix, inventory, pins, paths = self.initializer_fixture()
        workload = Workload(self.fixture, prefix, inventory, initializer_fingerprints=pins)
        paths["shell"].parent.chmod(0o770)
        with self.assertRaisesRegex(locks.Held, "^b3_initializer_shell_unproved$"):
            workload.initializer_path()
        paths["shell"].parent.chmod(0o700)
        with patch.object(workload_module, "trusted_directory", side_effect=ValueError("outside trust root")):
            with self.assertRaisesRegex(locks.Held, "^b3_initializer_shell_unproved$"):
                workload.initializer_path()

    def test_initializer_maps_missing_shell(self):
        prefix, inventory, pins, paths = self.initializer_fixture()
        workload = Workload(self.fixture, prefix, inventory, initializer_fingerprints=pins)
        paths["shell"].unlink()
        with self.assertRaisesRegex(locks.Held, "^b3_initializer_shell_unproved$") as refused:
            workload.initializer_path()
        self.assertIsInstance(refused.exception.__cause__, FileNotFoundError)

    def test_initializer_maps_missing_empty_path(self):
        prefix, inventory, pins, _ = self.initializer_fixture()
        workload = Workload(self.fixture, prefix, inventory, initializer_fingerprints=pins)
        (prefix / "empty-path").rmdir()
        with self.assertRaisesRegex(locks.Held, "^b3_initializer_path_unproved$") as refused:
            workload.initializer_path()
        self.assertIsInstance(refused.exception.__cause__, FileNotFoundError)

    def test_initializer_maps_cyclic_runtime_locator(self):
        prefix, inventory, pins, paths = self.initializer_fixture()
        workload = Workload(self.fixture, prefix, inventory, initializer_fingerprints=pins)
        shell = paths["shell"]
        shell.unlink()
        shell.symlink_to(shell.name)
        with self.assertRaisesRegex(locks.Held, "^b3_initializer_shell_unproved$"):
            workload.initializer_path()

    def test_verifier_init_requires_empty_held_directory(self):
        verify = self.verification_endpoint(self.role_pin(ROLE))
        (verify.verification_data.path / "residue").touch()
        with self.assertRaisesRegex(locks.Held, "scratch_in_use"):
            verify._require_empty_verification_data()

    def test_reconcile_reads_readiness_with_successor_acquisition(self):
        self.activate()
        with locks.acquire(self.fixture, scope="lifecycle", actor="S", mode="shared") as held:
            entry = SimpleNamespace(lock=held, reconcile_policy=lambda **_: None,
                                    reconcile=lambda **_: None)
            with patch.object(upgrade, "_gate_b_upgrade", return_value=entry):
                self.assertEqual(upgrade.reconcile_gate_b(None), "projected")

    def test_capture_source_session_and_program_inventory(self):
        roots = [upgrade_capture.capture_prepared, upgrade_capture.verify_prepared,
                 archive.validate, archive.test_restore, upgrade.run_e24_fixture]
        known_types = {"server": upgrade_capture._HelperSource, "launcher": helper.LaunchHelper}
        program_calls = {"subprocess.Popen", "subprocess.run", "os.fork", "os.execve", "os.posix_spawn"}
        core = {upgrade_capture, upgrade_source, upgrade_roles, upgrade_log, upgrade_image, upgrade_custody,
                upgrade, archive, backup, restore, helper, migrate}
        seen, operations, connect_calls, anchor_calls, raw_calls = set(), set(), set(), set(), set()
        while roots:
            function = inspect.unwrap(roots.pop())
            if function in seen:
                continue
            seen.add(function)
            tree = ast.parse(dedent(inspect.getsource(function)))
            module = inspect.getmodule(function)
            parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
            guarded = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
                    if ast.unparse(node.value.func).endswith("require_legacy_programs"):
                        guarded.append(node)
            for call in (node for node in ast.walk(tree) if isinstance(node, ast.Call)):
                name = ast.unparse(call.func)
                if name in program_calls and module is not helper:
                    # The fence must dominate this particular call, including
                    # calls nested in a with, loop, comprehension or try.
                    child = call
                    while child in parents:
                        parent = parents[child]
                        if any(child in block and guard in block[:block.index(child)]
                               for guard in guarded for _, block in ast.iter_fields(parent)
                               if isinstance(block, list)):
                            break
                        child = parent
                    else:
                        self.fail(f"unfenced program in {function.__qualname__}: {name}")
                if name == "psycopg.connect":
                    raw_calls.add(function)
                if name == "server.connect":
                    connect_calls.add(function)
                if name == "launcher.connect":
                    self.assertEqual(ast.unparse(call.args[0]), "launcher.anchor")
                    anchor_calls.add(function)
                if name.startswith("launcher.start_"):
                    operations.add(name)
                if isinstance(call.func, ast.Name):
                    target = getattr(module, name, None)
                elif isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name):
                    prefix = call.func.value.id
                    owner = known_types.get(prefix, getattr(module, prefix, None))
                    target = getattr(owner, call.func.attr, None)
                    if prefix == "self":
                        owner_name = function.__qualname__.partition(".")[0]
                        target = getattr(getattr(module, owner_name, None), call.func.attr, None)
                else:
                    target = None
                if inspect.isfunction(target) and inspect.getmodule(target) in core:
                    roots.append(target)
        self.assertEqual(connect_calls, {inspect.unwrap(upgrade_capture.capture_prepared)})
        self.assertEqual(anchor_calls, {archive._restore_anchor, archive.check_test_restore})
        self.assertEqual(raw_calls, {archive.check_test_restore, migrate.migrate})
        dispatch = ast.parse(dedent(inspect.getsource(archive._test_restore))).body[0].body
        self.assertEqual(ast.unparse(dispatch[0].test), "launcher is not None")
        self.assertIsInstance(dispatch[0].body[0], ast.Return)
        self.assertIn("migrate.migrate(", ast.unparse(dispatch[1]))
        probe = ast.parse(dedent(inspect.getsource(archive.check_test_restore)))
        self.assertTrue(any(isinstance(node, ast.IfExp) and ast.unparse(node.test) == "launcher is None"
                            and ast.unparse(node.body).startswith("psycopg.connect(") for node in ast.walk(probe)))
        self.assertIn(migrate.migrate_connection, seen)
        self.assertTrue({"launcher.start_dump", "launcher.start_selection_read",
                         "launcher.start_anchor_restore", "launcher.start_parser"} <= operations)
        self.assertIn(archive._copy_column, seen)
        self.assertIn(upgrade_roles._file_settings, seen)
        self.assertIn(upgrade_capture._HelperSource.require_clean_image_source, seen)

    def test_e24_selector_consumes_canonical_custodian_bytes(self):
        from .gateb_staging import NAMED, encode

        path = self.root / "etc/upms-gateb-successor.json"
        path.parent.mkdir(mode=0o700)
        self.activate()
        with locks.acquire(self.fixture, scope="lifecycle", actor="S", mode="shared") as held:
            self.assertEqual(gateb_entry._successor_selection(held), frozenset())
            value = {"eligible_after_amendment": NAMED, "enabled": []}
            path.write_bytes(encode(value))
            path.chmod(0o600)
            self.assertEqual(gateb_entry._successor_selection(held), frozenset())
            value["enabled"] = ["F-capture", "F-launch"]
            path.write_bytes(encode(value))
            self.assertEqual(gateb_entry._successor_selection(held), {"F-capture", "F-launch"})
            for raw, mode in ((encode(value), 0o622), (json.dumps(value).encode(), 0o600),
                              (encode({**value, "enabled": ["other"]}), 0o600)):
                with self.subTest(mode=mode, raw=raw):
                    path.write_bytes(raw)
                    path.chmod(mode)
                    with self.assertRaisesRegex(gateb_protocol.Refused, "gate_b_successor_selector_unproved"):
                        gateb_entry._successor_selection(held)

    def test_only_socket_paths_are_absolute(self):
        endpoint = self.endpoint()
        pins = self.endpoint_pins(endpoint)
        birth = self.birth(endpoint, endpoint.data)
        args, env = endpoint.launch_inputs("postgres", self.root / "postgres", birth, pins, LIVE_PG)
        settings = dict(item.split("=", 1) for item in args[4::2])
        self.assertEqual(args[1:3], ("-D", "."))
        absolute = {key for key, value in settings.items() if Path(value).is_absolute()}
        self.assertEqual(absolute, {"unix_socket_directories"})
        self.assertEqual(settings["temp_file_limit"], "0")
        self.assertEqual(settings["temp_tablespaces"], "")
        self.assertEqual(settings["listen_addresses"], "")
        self.assertEqual(settings["unix_socket_permissions"], "0700")
        self.assertEqual((endpoint.data.path / env[2].removeprefix("TMPDIR=")).resolve(),
                         endpoint.source_tmp.path)
        self.assertNotIn("-C", args)
        self.assertEqual({name: settings[name] for name in SOURCE_SETTINGS}, dict(SOURCE_SETTINGS))
        for name in ("restore_command", "archive_cleanup_command", "recovery_end_command",
                     "archive_command", "archive_library", "primary_conninfo", "primary_slot_name"):
            self.assertEqual(settings[name], "")

    def test_scoped_launch_rows_keep_cwd_and_probes_need_no_socket(self):
        for module in (workload_module, glue, helper, capacity):
            tree = ast.parse(Path(module.__file__).read_text())
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    self.assertFalse(any(alias.name == "tempfile" for alias in node.names))
                elif isinstance(node, ast.ImportFrom):
                    self.assertNotEqual(node.module, "tempfile")
        source = self.endpoint(socket_directory=False)
        verify = self.verification_endpoint(source.scratch, socket_directory=False)
        anchor = FixtureEndpoint(role=ROLE, data=source.scratch, scratch=source.scratch, port=5461,
                                  database="postgres", anchor=True, scopes=source.scopes)
        anchor.verification_data = anchor.create_child((*ANCHOR_SCOPE, "anchor-data"))
        self.addCleanup(anchor.verification_data.close)
        actual_open = os.open

        def trace_open(path, flags, *args, **options):
            if flags & os.O_DIRECTORY and options.get("dir_fd") is not None:
                self.assertEqual(flags, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
            return actual_open(path, flags, *args, **options)

        def packet(endpoint, program, *, temp_operand=None, **options):
            cwd, pins = endpoint.launch_pins(program, setting=options.get("setting"), restore=options.get("restore"))
            pin = pins[cwd]
            paths = {role: os.path.relpath(value.path, pin.path) for role, value in pins.items()}
            if temp_operand is not None:
                paths[SOURCE_TMP] = temp_operand
            birth = Birth(CLONE_INTO_CGROUP, -1, pin.fd, (), paths)
            with (patch("tempfile.TemporaryFile", side_effect=AssertionError("attempt tempfile")),
                  patch("tempfile.TemporaryDirectory", side_effect=AssertionError("attempt tempdir")),
                  patch("tempfile.mkstemp", side_effect=AssertionError("attempt mkstemp")),
                  patch.object(os, "open", trace_open)):
                argv, env = endpoint.launch_inputs(program, self.root / program, birth, pins, cwd, **options)
                endpoint.recheck(program, setting=options.get("setting"), restore=options.get("restore"))
            temp = Path(env[2].removeprefix("TMPDIR="))
            self.assertTrue(os.path.samefile(pin.path / temp, endpoint.source_tmp.path))
            self.assertTrue(os.path.samestat(os.fstat(birth.cwd_fd), pin.path.stat()))
            return pin, argv, env

        for endpoint in (source, anchor, verify):
            with self.subTest(cluster=endpoint.purpose):
                data = endpoint.verification_data or endpoint.data
                config = data.path / "postgresql.conf"
                config.touch(mode=0o600)
                with patch.object(endpoint, "_socket", side_effect=AssertionError("probe read a socket")):
                    pin, argv, _ = packet(endpoint, "postgres", setting="data_directory")
                    self.assertIs(pin, data)
                    self.assertEqual(argv[1:], ("-D", ".", "-C", "data_directory", "-c", "config_file=postgresql.conf",
                                                "-c", "data_directory=.", "-c", "shared_preload_libraries="))
                    self.assertFalse((endpoint.socket_parent.path / endpoint.socket_name).exists())
                    self.assertEqual(packet(endpoint, "pg_controldata")[1][1:], (".",))
                alias = data.path / "temp-link"
                alias.symlink_to(os.path.relpath(endpoint.source_tmp.path, data.path))
                try:
                    for operand in (".", alias.name):
                        with self.subTest(operand=operand):
                            with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
                                packet(endpoint, "postgres", setting="data_directory", temp_operand=operand)
                finally:
                    alias.unlink()
                for change in ("mode", "symlink", "directory", "links"):
                    with self.subTest(leaf=change):
                        saved = config.with_suffix(".saved")
                        config.rename(saved)
                        try:
                            if change == "mode":
                                config.touch(mode=0o644)
                            elif change == "symlink":
                                config.symlink_to(saved.name)
                            elif change == "directory":
                                config.mkdir(mode=0o700)
                            else:
                                config.hardlink_to(saved)
                            with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
                                packet(endpoint, "postgres", setting="data_directory")
                            self.assertFalse((endpoint.socket_parent.path / endpoint.socket_name).exists())
                        finally:
                            if change == "directory":
                                config.rmdir()
                            else:
                                config.unlink()
                            saved.rename(config)
                with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
                    endpoint.recheck("postgres")
                endpoint._create_socket()
                self.addCleanup(endpoint.socket_pin.close)
                pin, argv, _ = packet(endpoint, "postgres")
                self.assertIs(pin, data)
                params = dict(value.split("=", 1) for value in argv[4::2])
                self.assertEqual(params["log_line_prefix"], "%m [%p] %e ")
                self.assertEqual(params["log_error_verbosity"], "default")
                self.assertEqual(params["log_timezone"], "UTC")
                self.assertEqual(params.get("lc_messages"), "C")
                hba = endpoint.socket_pin.path / "pg_hba.conf"
                self.assertTrue(os.path.samefile(pin.path / params["hba_file"], hba))
                original = hba.read_bytes()
                for change in ("content", "inode"):
                    with self.subTest(hba=change):
                        saved = hba.with_suffix(".saved")
                        if change == "content":
                            hba.write_bytes(b"x" + original[1:])
                        else:
                            hba.rename(saved)
                            hba.touch(mode=0o600)
                            hba.write_bytes(original)
                        try:
                            with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
                                packet(endpoint, "postgres")
                        finally:
                            if change == "content":
                                hba.write_bytes(original)
                            else:
                                saved.rename(hba)
                        packet(endpoint, "postgres")
                self.assertEqual(packet(endpoint, "pg_dump", snapshot="00000003-000001D4-1")[2][-1], "TMPDIR=.")
                resident = endpoint.source_tmp.path / "unexpected"
                with resident.open("wb") as sink:
                    os.posix_fallocate(sink.fileno(), 0, 4 * capacity.MIB)
                try:
                    with self.assertRaisesRegex(locks.Held, "^b3_scratch_in_use$"):
                        packet(endpoint, "postgres", setting="data_directory")
                    self.assertEqual(os.listdir(endpoint.source_tmp.fd), ["unexpected"])
                finally:
                    resident.unlink()

        for part in ("event", "tombstone"):
            with patch.object(anchor, "_socket", side_effect=AssertionError("stream opened a socket")):
                self.assertEqual(packet(anchor, "pg_restore", restore=part)[1][1:],
                                 ("-f", "-", "--data-only", "-n", "canonical", "-t", part))
        self.assertIn("--dbname", packet(anchor, "pg_restore", restore="anchor")[1])

        parent = verify.scopes[VERIFIER_SCOPE]
        residue = parent.path / "old"
        residue.mkdir()
        with self.assertRaisesRegex(locks.Held, "^b3_scratch_in_use$"):
            verify.recheck("pg_controldata")
        self.assertTrue(residue.is_dir())
        residue.rmdir()
        verify.recheck("pg_controldata")

    def test_socket_and_lock_path_limits_apply_before_creation_and_connect(self):
        source = self.endpoint(socket_directory=False)
        verify = self.verification_endpoint(source.scratch, socket_directory=False)
        anchor = FixtureEndpoint(role=ROLE, data=source.scratch, scratch=source.scratch, port=5461,
                                  database="postgres", anchor=True, scopes=source.scopes)
        anchor.verification_data = anchor.create_child((*ANCHOR_SCOPE, "anchor-data"))
        self.addCleanup(anchor.verification_data.close)
        for endpoint in (source, verify, anchor):
            leaf = f".s.PGSQL.{endpoint.port}"
            control = self.boundary_socket_address(endpoint)
            too_long = control.with_name(control.name + "a")
            with self.subTest(cluster=endpoint.purpose), ExitStack() as stack:
                address = stack.enter_context(patch.object(endpoint, "_socket_address", return_value=control))
                self.assertEqual(len(os.fsencode(control / leaf)), 107)
                self.assertEqual(len(os.fsencode(control / (leaf + ".lock"))), 112)
                self.assertEqual(len(os.fsencode(too_long / leaf)), 108)
                endpoint._create_socket()
                self.addCleanup(endpoint.socket_pin.close)
                self.assertEqual(conninfo_to_dict(endpoint.conninfo())["host"], str(control))
                data = endpoint.verification_data or endpoint.data
                (data.path / "postgresql.conf").touch(mode=0o600)
                server_pins = self.endpoint_pins(endpoint)
                server = ("postgres", "postgres", self.birth(endpoint, data), server_pins, endpoint.data_role)
                argv, _ = endpoint.launch_inputs(*server)
                self.assertIn(f"unix_socket_directories={control}", argv)
                with (self.subTest(operation="create"),
                      patch.object(endpoint, "create_child",
                                   side_effect=AssertionError("108-byte socket reached creation")) as create):
                    address.return_value = too_long
                    with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
                        endpoint._create_socket()
                    create.assert_not_called()
                with self.subTest(operation="server argv"):
                    with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
                        endpoint.launch_inputs(*server)
                address.return_value = control
                listener = stack.enter_context(socket.socket(socket.AF_UNIX))
                listener.bind(str(control / leaf))
                listener.listen(8)
                stream = stack.enter_context(socket.socket(socket.AF_UNIX))
                stream.connect(str(control / leaf))
                conn = SimpleNamespace(pgconn=SimpleNamespace(socket=stream.fileno()), close=Mock())
                connect = stack.enter_context(patch.object(workload_module.psycopg, "connect", return_value=conn))
                self.assertIs(endpoint.connect(os.getpid()), conn)
                self.assertEqual(conninfo_to_dict(connect.call_args.args[0])["host"], str(control))
                connect.reset_mock()
                with (self.subTest(operation="connect"),
                      patch.object(listener.__class__, "connect", side_effect=AssertionError("108 dialled"))):
                    address.return_value = too_long
                    with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
                        endpoint.connect(os.getpid())
                    connect.assert_not_called()
                address.return_value = control
                for program, restore in (("pg_dump", None), ("pg_restore", "anchor")):
                    if program == "pg_restore" and endpoint is source:
                        continue
                    with self.subTest(program=program):
                        cwd, pins = endpoint.launch_pins(program, restore=restore)
                        birth = Birth(CLONE_INTO_CGROUP, -1, pins[cwd].fd, (),
                                      {role: os.path.relpath(pin.path, pins[cwd].path) for role, pin in pins.items()})
                        workload = SimpleNamespace(namespace=self.fixture, verify=lambda _: (self.root / program, ""))
                        supervisor = SimpleNamespace(fixture=self.fixture)
                        born = Mock()

                        def start(*, launch_inputs, **_):
                            born(*launch_inputs(birth))

                        supervisor.start = start
                        launch = lambda pid: glue.DraftSupervisor.start_postgres(
                            supervisor, workload=workload, program=program, endpoint=endpoint,
                            reachable=pins, cwd_role=cwd, peer_pid=pid, restore=restore,
                            snapshot="00000003-000001D4-1" if program == "pg_dump" else None)
                        launch(os.getpid())
                        argv, _ = born.call_args.args
                        self.assertEqual(conninfo_to_dict(argv[argv.index("--dbname") + 1])["host"], str(control))
                        born.reset_mock()
                        with self.assertRaisesRegex(locks.Held, "^b3_postgres_peer_unproved$"):
                            launch(os.getpid() + 1)
                        born.assert_not_called()
                        listener.accept()[0].close()
                        listener.accept()[0].close()
                        address.return_value = too_long
                        with self.subTest(operation="child argv"):
                            with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
                                launch(os.getpid())
                            born.assert_not_called()
                        address.return_value = control

    def test_child_readback_and_hba_bound_precede_first_use(self):
        source = self.endpoint(socket_directory=False)
        verify = self.verification_endpoint(source.scratch, socket_directory=False)
        anchor = FixtureEndpoint(role=ROLE, data=source.scratch, scratch=source.scratch, port=5461,
                                  database="postgres", anchor=True, scopes=source.scopes)
        cases = [(endpoint, endpoint.socket_role, endpoint._create_socket)
                 for endpoint in (source, verify, anchor)]
        for role in ((*ANCHOR_SCOPE, "anchor-data"), (*SELECTION_SCOPE, "archive-selection")):
            cases.append((anchor, role, lambda role=role: anchor.create_child(role)))
        read_tag = fcntl.ioctl
        for endpoint, role, create in cases:
            parent = endpoint.scopes[role[:-1]]
            target = parent.path / role[-1]
            socket_dir = role[:-1] == SOURCE_SOCKETS

            def clean_child(pin=None):
                if socket_dir and endpoint.socket_pin is not None:
                    endpoint.socket_pin.close()
                    endpoint.socket_pin = None
                if pin is not None:
                    pin.close()
                if target.is_dir():
                    shutil.rmtree(target)

            for condition in (None, "wrong ID", "clear flag"):
                with self.subTest(role=role, condition=condition):
                    def observe(fd, request, *args):
                        result = read_tag(fd, request, *args)
                        if (request == FSGETXATTR and condition
                                and Path(os.readlink(f"/proc/self/fd/{fd}")) == target):
                            struct.pack_into("=I", args[0], 12 if condition == "wrong ID" else 0,
                                             99 if condition == "wrong ID" else 0)
                        return result

                    made = None
                    try:
                        with patch.object(fcntl, "ioctl", side_effect=observe):
                            if condition is None:
                                made = create()
                                pin = endpoint.socket_pin if socket_dir else made
                                self.assertTrue(os.path.samestat(os.fstat(pin.fd), target.stat()))
                            else:
                                with self.assertRaisesRegex(locks.Held, "^b0d_pin_unproved$"):
                                    made = create()
                                self.assertEqual(list(target.iterdir()), [])
                    finally:
                        clean_child(made)
            if socket_dir:
                with self.subTest(role=role, oversized_hba=True):
                    try:
                        with patch.object(endpoint, "_hba_content", return_value=b"x" * 4097):
                            with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
                                create()
                            self.assertFalse(target.exists())
                    finally:
                        clean_child()
            if endpoint.purpose == "anchor":
                with self.subTest(role=role, option_a=False):
                    made = None
                    try:
                        with patch.object(gateb_scratch, "OPTION_A_OWNER_DECISION_SHA256", "0" * 64):
                            with self.assertRaisesRegex(locks.Held, "^b3_postgres_endpoint_unproved$"):
                                made = create()
                            self.assertFalse(target.exists())
                    finally:
                        clean_child(made)

    def test_in_process_connect_checks_listener_then_checks_the_returned_peer(self):
        source = self.endpoint()
        verify = self.verification_endpoint(source.scratch)
        anchor = FixtureEndpoint(role=ROLE, data=source.scratch, scratch=source.scratch, port=5461,
                                  database="postgres", anchor=True, scopes=source.scopes)
        anchor._create_socket()
        self.addCleanup(anchor.socket_pin.close)
        for endpoint in (source, verify, anchor):
            with self.subTest(cluster=endpoint.purpose), ExitStack() as stack:
                address = endpoint._socket()
                name = address / f".s.PGSQL.{endpoint.port}"
                listener = stack.enter_context(socket.socket(socket.AF_UNIX))
                listener.bind(str(name))
                listener.listen(8)
                stream = stack.enter_context(socket.socket(socket.AF_UNIX))
                stream.connect(str(name))
                conn = SimpleNamespace(pgconn=SimpleNamespace(socket=stream.fileno()), close=Mock())
                with patch.object(workload_module.psycopg, "connect", return_value=conn) as connect:
                    self.assertIs(endpoint.connect(os.getpid()), conn)
                    connect.assert_called_once()
                    connect.reset_mock()
                    with self.assertRaisesRegex(locks.Held, "^b3_postgres_peer_unproved$"):
                        endpoint.connect(os.getpid() + 1)
                    connect.assert_not_called()
                    residue = endpoint.source_tmp.path / "occupied"
                    residue.touch()
                    try:
                        with patch.object(endpoint, "check_peer", wraps=endpoint.check_peer) as peer:
                            with self.assertRaisesRegex(locks.Held, "^b3_scratch_in_use$"):
                                endpoint.connect(os.getpid())
                            peer.assert_not_called()
                            connect.assert_not_called()
                    finally:
                        residue.unlink()
                    real_socket = socket.socket

                    def observed(*args, **kwargs):
                        if "fileno" not in kwargs:
                            return real_socket(*args, **kwargs)
                        peer = stack.enter_context(real_socket(*args, **kwargs))
                        mock = Mock()
                        credentials = peer.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12)
                        pid, uid, gid = struct.unpack("3i", credentials)
                        mock.getsockopt.return_value = struct.pack("3i", pid + wrong_pid, uid + (not wrong_pid), gid)
                        return nullcontext(mock)

                    socket_api = SimpleNamespace(**{**vars(socket), "socket": observed})
                    for wrong_pid in (False, True):
                        with self.subTest(wrong_pid=wrong_pid), patch.object(workload_module, "socket", socket_api):
                            with self.assertRaisesRegex(locks.Held, "^b3_postgres_peer_unproved$"):
                                endpoint.connect(os.getpid())
                        connect.assert_called_once()
                        conn.close.assert_called_once()
                        connect.reset_mock()
                        conn.close.reset_mock()
                    other = stack.enter_context(socket.socket(socket.AF_INET))
                    conn.pgconn.socket = other.fileno()
                    with self.assertRaisesRegex(locks.Held, "^b3_postgres_peer_unproved$"):
                        endpoint.connect(os.getpid())
                    connect.assert_called_once()
                    conn.close.assert_called_once()

    def test_packet_rejects_unbound_cwd_setting_snapshot_and_live_restore(self):
        endpoint = self.endpoint()
        pins = self.endpoint_pins(endpoint)
        for program, cwd, options, reason in (
                ("postgres", ROLE, {}, "b3_postgres_endpoint_unproved"),
                ("postgres", LIVE_PG, {"setting": "restore_command"}, "b3_postgres_setting_unproved"),
                ("pg_dump", SOURCE_TMP, {"snapshot": "bad snapshot"}, "b3_postgres_snapshot_unproved"),
                ("pg_restore", SOURCE_TMP, {}, "b3_postgres_endpoint_unproved")):
            with self.subTest(program=program, cwd=cwd, options=options):
                with self.assertRaisesRegex(locks.Held, reason):
                    endpoint.launch_inputs(program, self.root / program,
                                           self.birth(endpoint, pins[cwd]), pins, cwd, **options)

    def test_generated_client_paths_and_inventory_scope(self):
        source = self.endpoint()
        verify = self.verification_endpoint(source.scratch)
        for endpoint, program, kwargs in (
                (source, "pg_dump", {"snapshot": "00000003-000001D4-1"}),
                (verify, "pg_restore", {})):
            pins = self.endpoint_pins(endpoint)
            cwd = SOURCE_TMP
            args, env = endpoint.launch_inputs(program, self.root / program,
                                               self.birth(endpoint, pins[cwd]), pins, cwd, **kwargs)
            dsn = conninfo_to_dict(args[args.index("--dbname") + 1])
            self.assertEqual({name: value for name, value in dsn.items() if "/" in value},
                             {"host": str(endpoint._socket())})
            self.assertFalse(any("/" in arg for arg in args[1:] if arg != args[args.index("--dbname") + 1]))
            self.assertEqual(env, ("LC_ALL=C", "TZ=UTC", "TMPDIR=."))
            self.assertEqual(gateb_recovery._classify(ROLE, endpoint.socket_name, "tag").kind,
                             "postgres-socket")
            with self.assertRaisesRegex(gateb_protocol.Refused, "recovery_copy_at_wrong_root"):
                gateb_recovery._classify("stage", endpoint.socket_name, "tag")

    def test_socket_inventory_refuses_unrecognized_children(self):
        source = self.endpoint()
        root = source.socket_parent.path / source.socket_name
        gateb_recovery._socket_sidecars(source.socket_parent.fd, source.socket_name, root.stat())
        (root / "unexpected").touch(mode=0o600)
        with self.assertRaisesRegex(gateb_protocol.Refused, "recovery_copy_name_unclassifiable"):
            gateb_recovery._socket_sidecars(source.socket_parent.fd, source.socket_name, root.stat())

    def test_socket_sidecar_ports_links_types_and_modes(self):
        endpoint = self.endpoint()
        directory = endpoint.socket_parent.path / endpoint.socket_name
        config = directory / "pg_hba.conf"
        config.write_text("fixture\n")
        config.chmod(0o600)

        def observe():
            gateb_recovery._socket_sidecars(endpoint.socket_parent.fd, endpoint.socket_name, directory.stat())

        observe()
        for port in (5417, 5418):
            lock = directory / f".s.PGSQL.{port}.lock"
            lock.touch(mode=0o600)
        with self.assertRaisesRegex(gateb_protocol.Refused, "recovery_copy_name_unclassifiable"):
            observe()
        (directory / ".s.PGSQL.5418.lock").unlink()
        alias = self.root / "sidecar-alias"
        alias.hardlink_to(config)
        with self.assertRaisesRegex(gateb_protocol.Refused, "recovery_copy_unreadable"):
            observe()
        alias.unlink()
        config.chmod(0o644)
        with self.assertRaisesRegex(gateb_protocol.Refused, "recovery_copy_unreadable"):
            observe()
        config.chmod(0o600)
        (directory / ".s.PGSQL.5417").touch(mode=0o700)
        with self.assertRaisesRegex(gateb_protocol.Refused, "recovery_copy_unreadable"):
            observe()

    def test_verification_name_and_socket_identity_are_bound(self):
        source = self.endpoint()
        wrong = source.scratch.path / "other.verify"
        wrong.mkdir(mode=0o700)
        pin = Pin(self.fixture, wrong)
        self.addCleanup(pin.close)
        with self.assertRaisesRegex(locks.Held, "b3_postgres_endpoint_unproved"):
            FixtureEndpoint(role=ROLE, data=source.scratch, scratch=source.scratch, port=5400,
                            database="postgres", verification_data=pin, scopes=source.scopes)
        source._socket()
        path = source.socket_parent.path / source.socket_name
        path.rename(path.with_suffix(".old"))
        path.mkdir(mode=0o700)
        with self.assertRaisesRegex(locks.Held, "^b0d_pin_unproved$"):
            source._socket()

    def test_socket_and_peer_are_derived_without_ambient_host_or_options(self):
        endpoint = self.endpoint()
        with patch.dict(os.environ, {"PGHOST": "@wrong", "PGHOSTADDR": "127.0.0.1",
                                    "PGOPTIONS": "-c temp_file_limit=-1", "PGREQUIREPEER": "other"}):
            pins = self.endpoint_pins(endpoint)
            args, env = endpoint.launch_inputs("pg_dump", self.root / "pg_dump",
                                              self.birth(endpoint, endpoint.source_tmp), pins, SOURCE_TMP,
                                              snapshot="00000003-000001D4-1")
        dsn = conninfo_to_dict(args[args.index("--dbname") + 1])
        self.assertEqual(dsn["host"], str(endpoint._socket()))
        self.assertEqual(dsn["requirepeer"], pwd.getpwuid(self.fixture.uid).pw_name)
        self.assertEqual(dsn["user"], dsn["requirepeer"])
        self.assertEqual(dsn["hostaddr"], "")
        self.assertIn("temp_file_limit=0", dsn["options"])
        self.assertNotIn("service", dsn)
        self.assertFalse(any(item.startswith("PG") for item in env))
        with self.assertRaises(TypeError):
            endpoint.launch_inputs("postgres", self.root / "postgres",
                                   self.birth(endpoint, endpoint.data), pins, LIVE_PG,
                                   temp_file_limit=-1)

    def test_linked_socket_directory_refuses(self):
        endpoint = self.endpoint()
        path = endpoint.socket_parent.path / endpoint.socket_name
        (path / "pg_hba.conf").unlink()
        path.rmdir()
        for target in (endpoint.data.path, Path("@abstract"), Path("localhost")):
            with self.subTest(target=target):
                path.symlink_to(target)
                try:
                    with self.assertRaises((OSError, RuntimeError, ValueError)):
                        endpoint.conninfo()
                finally:
                    path.unlink()

    def test_socket_pin_recheck_after_inputs_refuses_before_create(self):
        endpoint = self.endpoint()
        executable = self.root / "executable"
        executable.write_bytes(b"\x7fELF fixture")
        executable.chmod(0o555)
        digest = sha256(executable.read_bytes()).hexdigest()
        workload = SimpleNamespace(namespace=self.fixture, verify=lambda name: (executable, digest))
        original = endpoint.launch_inputs

        def build_then_move(*args, **kwargs):
            packet = original(*args, **kwargs)
            endpoint.scratch.path.rename(endpoint.scratch.path.with_name("old-verify"))
            return packet

        original_mount_id = self.fixture.mount_id

        for drift in ("mount", "directory"):
            with self.subTest(drift=drift), ExitStack() as io:
                supervisor = glue.DraftSupervisor(self.fixture, self.activate(), self.parent, "b3", "b3")
                io.callback(supervisor.drain)
                pipes = tuple(os.pipe2(os.O_CLOEXEC) for _ in range(3))
                for pair in pipes:
                    for fd in pair:
                        io.callback(os.close, fd)
                backend = SimpleNamespace(fixture=self.fixture,
                                          create=lambda *_: self.fail("child created after pin drift"))
                view = SimpleNamespace(fixture=self.fixture)
                if drift == "mount":
                    def build_then_change_mount(*args, **kwargs):
                        packet = original(*args, **kwargs)
                        inode = os.fstat(endpoint.scratch.fd).st_ino
                        io.enter_context(patch.object(
                            self.fixture, "mount_id",
                            side_effect=lambda fd: original_mount_id(fd) + (os.fstat(fd).st_ino == inode)))
                        return packet
                    build = build_then_change_mount
                else:
                    build = build_then_move
                with patch.object(endpoint, "launch_inputs", side_effect=build):
                    with self.assertRaisesRegex(locks.Held, "b0d_pin_unproved"):
                        supervisor.start_postgres(
                            workload=workload, program="postgres", endpoint=endpoint,
                            boot="boot", attempt=drift, reachable=self.endpoint_pins(endpoint),
                            cwd_role=LIVE_PG, pipes=tuple(pair[0] for pair in pipes),
                            authorize=lambda _: True, key_absent=lambda: True, backend=backend,
                            view=view, receipt_seconds=0.1)


class HelperDeath(FreshFixture, EndpointFixtureSupport):
    def test_layout_source_rechecks_inventory_and_stop_after_the_probe(self):
        inputs = self.launch_inputs()
        source = inputs["source"]
        pg = source.data.path
        control = pg / "global/pg_control"
        original = control.read_bytes()
        dirty = bytearray(original)
        struct.pack_into("<I", dirty, 16, 6)
        struct.pack_into("<I", dirty, 288, _crc32c(dirty[:288]))
        unknown = source.data.live.path / "unknown"
        log = source.data.live.path / "log/local.log"
        ioctl = fcntl.ioctl

        walked = gateb_recovery.check_live_project

        def walk(*observed):
            walked(*observed)
            if "user.fixture_starts_after_walk" in os.listxattr(log):
                control.write_bytes(dirty)

        def read_project(fd, request, *args):
            result = ioctl(fd, request, *args)
            if (request == FSGETXATTR and Path(os.readlink(f"/proc/self/fd/{fd}")) == log
                    and "user.fixture_project_foreign" in os.listxattr(fd)):
                struct.pack_into("=I", args[0], 12, 2)
            return result

        def exercise(launch, _):
            self.assertEqual(launch.read_stopped(source), system_identifier(source.data.fd))
            socket_dir = source.socket_parent.path / source.socket_name

            def refuses_before_socket():
                with self.assertRaisesRegex(locks.Held, "^b3_postgres_stopped_state_unproved$"):
                    with launch.start_postmaster(source) as child:
                        child.stop()
                        child.wait(10)
                        self.population(False)
                self.assertFalse(socket_dir.exists())
                self.assertFalse((pg / "postmaster.pid").exists())
                self.assertTrue(self.parent.empty())

            unknown.write_bytes(b"fixture")
            refuses_before_socket()
            self.assertEqual(unknown.read_bytes(), b"fixture")
            unknown.unlink()
            os.setxattr(log, "user.fixture_project_foreign", b"yes")
            refuses_before_socket()
            self.assertEqual(os.getxattr(log, "user.fixture_project_foreign"), b"yes")
            os.removexattr(log, "user.fixture_project_foreign")
            control.write_bytes(dirty)
            refuses_before_socket()
            self.assertEqual(control.read_bytes(), dirty)
            control.write_bytes(original)
            os.setxattr(log, "user.fixture_starts_after_walk", b"yes")
            with gateb_sparse.residents(source.data.live.path, gateb_sparse.SEGMENT):
                gateb_sparse.holed(source.data.live.path / gateb_sparse.SEGMENT, 2 * gateb_sparse.PAGE)
                refuses_before_socket()
            self.assertEqual(control.read_bytes(), dirty)
            os.removexattr(log, "user.fixture_starts_after_walk")
            control.write_bytes(original)
            with launch.start_postmaster(source) as child:
                self.assertTrue(socket_dir.is_dir())
                child.stop()
                child.wait(10)
            self.population(False)
            launch.drain()

        with (patch.object(fcntl, "ioctl", side_effect=read_project),
              patch.object(gateb_recovery, "check_live_project", walk)):
            self.wait_ok(fork(lambda: upgrade.run_e24_fixture(launch_inputs=inputs, accept_private=lambda: None,
                                                             capture=exercise)))

    def test_layout_prepared_capture_reads_the_same_role_identity(self):
        source = self.launch_inputs()["source"]
        live, pg = source.data.live.path, source.data.path
        cfg = SimpleNamespace(data_dir=str(live), pg_data=str(pg), tenant="fixture",
                              objects=live / "objects", socket=str(self.root / "runtime.sock"))
        with ExitStack() as held:
            lease = upgrade.take_upgrade_lease(cfg, held)
            server = upgrade.Server(cfg, lease)
            held.callback(server.close)
            server._data = os.dup(source.data.fd)
            server.system_identifier = stopped_system_identifier(server._data)
            server.directory = str(self.root / "upgrade-00000001")
            record = upgrade._prepare_image_attempt(cfg, server, profile_digest="1" * 64, hit=lambda _: None)
            self.assertEqual(record["cluster"]["inode"], live.stat().st_ino)
            self.assertNotEqual(record["cluster"]["inode"], pg.stat().st_ino)
            files = live / daemon.LAUNCH_RECORD, Path(upgrade_custody.path(cfg))
            before = tuple(path.read_bytes() for path in files)
            launcher = SimpleNamespace(source=source, anchor=object(), require_session=Mock(),
                                       read_stopped=lambda endpoint, **_: stopped_system_identifier(endpoint.data.fd))
            anchor = Mock()
            anchor.execute.return_value.fetchone.return_value = (int(server.system_identifier),)
            selected = SimpleNamespace(_selection_launcher=launcher, file_binding=object())
            capture = inspect.unwrap(upgrade_capture.capture_prepared)
            inputs = dict(anchor=anchor, selected=selected, archive_name="", store=SimpleNamespace(root=cfg.objects),
                          reader=SimpleNamespace(tenant_id=cfg.tenant, kms=object()), kit=None,
                          attested_source_build="2" * 64, maximum_bytes=1, hit=Mock(), launcher=launcher)
            with self.assertRaises(upgrade.UpmsError) as refused:
                capture(server, record, **inputs)
            self.assertEqual(refused.exception.fields["check"], "image_anchor_cluster")
            anchor.execute.assert_called_once()
            anchor.reset_mock()
            modified = {**record, "cluster": {**record["cluster"], "inode": pg.stat().st_ino}}
            with self.assertRaises(upgrade.UpmsError) as refused:
                capture(server, modified, **inputs)
            self.assertEqual(refused.exception.fields["check"], "image_binding")
            anchor.execute.assert_not_called()
            inputs["hit"].assert_not_called()
            self.assertEqual(tuple(path.read_bytes() for path in files), before)

    def test_start_refuses_unset_original_exec_name(self):
        self.assertEqual(os.environ.pop("B3_ORIGINAL_CANARY"), "fixture-value")
        with ExitStack() as stack:
            with self.assertRaisesRegex(locks.Held, "b3_helper_public_environment_unproved"):
                helper.start_public_helper(**self.launch_inputs(), stack=stack)

    def test_write_phase_checks_live_helper_under_locks(self):
        inputs = self.launch_inputs()
        self.activate()
        launch = helper.LaunchHelper(None, os.getpid(), -1, inputs["source"], inputs["verification"])
        with patch.object(launch, "require_healthy"):
            with launch.write_phase(ROLE):
                self.assertEqual(os.listdir(launch.source.source_tmp.fd), [])
            residue = launch.source.source_tmp.path / "occupied"
            residue.write_bytes(b"fixture")
            with self.assertRaisesRegex(locks.Held, "^b3_scratch_in_use$"):
                with launch.write_phase(ROLE):
                    self.fail("write phase entered with temp residue")
            self.assertEqual(residue.read_bytes(), b"fixture")
            residue.unlink()
        with patch.object(launch, "require_healthy", side_effect=locks.Held("b3_helper_lost")):
            with self.assertRaisesRegex(locks.Held, "b3_helper_lost"):
                with launch.write_phase(ROLE):
                    self.fail("write phase entered after helper loss")

    def test_postmaster_pid_refuses_before_socket_provision(self):
        inputs = self.launch_inputs()
        source = inputs["source"]
        (source.data.path / "postmaster.pid").write_text("fixture\n")

        def exercise(launch, _):
            with ExitStack() as streams:
                child = None
                try:
                    with self.assertRaisesRegex(locks.Held, "b3_postgres_recovery_file_present"):
                        child = streams.enter_context(launch.start_postmaster(source))
                    self.assertFalse((source.socket_parent.path / source.socket_name).exists())
                finally:
                    if child is not None:
                        child.stop()
                        child.wait(10)
                    self.population(False)
                    launch.drain()

        self.wait_ok(fork(lambda: upgrade.run_e24_fixture(launch_inputs=inputs, accept_private=lambda: None,
                                                         capture=exercise)))

    def test_refusal_stops_child_born_before_the_hold(self):
        self.check_stranded_child("refusal")

    def test_late_launch_reply_stops_child_after_holder_timeout(self):
        self.check_stranded_child("timeout")

    def test_non_held_exception_stops_live_child(self):
        self.check_stranded_child("exception")

    def test_channel_loss_stops_live_child_while_holder_lives(self):
        self.check_stranded_child("lost-channel")

    def check_stranded_child(self, route):
        inputs = self.launch_inputs()
        inputs["attempt"] = route
        source = inputs["source"]
        pid_file = self.root / f"born-{route}"
        # Each subtest owns its own socket, pins and group inside this fork.
        backend = inputs["backend"]
        real_create = backend.create
        real_control = helper._Producer.control
        controls = set()

        def create(*args):
            pid = real_create(*args)
            if args[3][1:] == (".",):
                controls.add(pid)
                return pid
            pid_file.write_text(str(pid))
            if route == "timeout":
                time.sleep(0.5)
            return pid

        def child_matches(pid, *_):
            return pid in controls or route != "refusal"

        def control(producer, op, value):
            if route == "exception" and op == "health":
                raise KeyError("fixture boundary")
            return real_control(producer, op, value)

        def exercise(launch, _):
            with ExitStack() as stack:
                try:
                    if route in {"refusal", "timeout"}:
                        reason = "b0d_postlaunch_identity_unproved" if route == "refusal" else "b3_helper_lost"
                        with self.assertRaisesRegex(locks.Held, reason):
                            launch.start_postmaster(source)
                    else:
                        stack.enter_context(launch.start_postmaster(source))
                        if route == "exception":
                            with self.assertRaisesRegex(locks.Held, "b3_helper_lost"):
                                launch.require_healthy()
                        else:
                            launch._channel.close()
                    until(pid_file.exists)
                    fd = helper._open_pidfd(int(pid_file.read_text()))
                    stack.callback(os.close, fd)
                    if not helper._ready((fd,), 3):
                        os.kill(int(pid_file.read_text()), signal.SIGKILL)
                        self.fail("child remained alive")
                except ProcessLookupError:
                    pass  # The helper already reaped this exact fixture child.
                finally:
                    self.population(False)
                    if route == "refusal":
                        launch.drain()
                    else:
                        launch._channel.close()
                        self.assertTrue(helper._ready((launch._pidfd,), 3))
                        os.waitpid(launch.pid, 0)
                    if (source.socket_parent.path / source.socket_name).exists():
                        shutil.rmtree(source.socket_parent.path / source.socket_name)
                    inputs["verification"].verification_data.path.rmdir()

        backend.create = create
        inputs["view"].child_matches = child_matches
        with (patch.object(helper, "_BIRTH_TIMEOUT", 0.15 if route == "timeout" else 5),
              patch.object(helper._Producer, "control", control)):
            self.wait_ok(fork(lambda: upgrade.run_e24_fixture(
                launch_inputs=inputs, accept_private=lambda: None, capture=exercise)))

    def test_channel_refuses_the_wrong_peer(self):
        with ExitStack() as stack:
            sender, receiver = (stack.enter_context(channel)
                                for channel in socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET))
            receiver.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
            helper._send(sender, b"source ")
            with self.assertRaisesRegex(locks.Held, "b3_helper_channel_unproved"):
                helper._receive(receiver, (os.getpid() + 1, os.getuid(), os.getgid()), 0, stack)

    def test_channel_refuses_request_descriptors(self):
        with ExitStack() as stack:
            sender, receiver = (stack.enter_context(channel)
                                for channel in socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET))
            receiver.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
            read, write = os.pipe2(os.O_CLOEXEC)
            stack.callback(os.close, read)
            stack.callback(os.close, write)
            helper._send(sender, b"source ", (read,))
            with self.assertRaisesRegex(locks.Held, "b3_helper_channel_unproved"):
                helper._receive(receiver, (os.getpid(), os.getuid(), os.getgid()), 0, stack)

    def test_installed_reader_and_legacy_programs_hold_before_first_effect(self):
        self.activate()
        with patch.object(gateb_entry, "_paths", return_value=SimpleNamespace(run=self.root / "run")):
            cfg = SimpleNamespace(pg_data=str(self.root), pg_bin=str(self.root))
            server = upgrade.Server(cfg, None)
            server.directory = self.root / "legacy-private"
            conn = SimpleNamespace(info=SimpleNamespace(dsn="dbname=postgres"))
            snapshot = "00000003-000001D4-1"
            programs = (
                (upgrade.config_value, (cfg, ".", "port"), {"data_fd": -1}),
                (server._cluster_status, (), {}),
                (server._control_field, ("Database cluster state",), {}),
                (server.launch, (), {"source_capture": True}),
                (upgrade_capture._data_dump, (cfg.pg_bin, snapshot), {"source_dsn": conn.info.dsn}),
                (upgrade_capture._catalog_digest, (conn, cfg.pg_bin, snapshot), {}),
                (upgrade_capture._restore_database, (conn, cfg.pg_bin, None), {}),
            )
            with (patch.object(subprocess, "Popen", side_effect=AssertionError("legacy program reached")),
                  patch.object(os, "mkdir", side_effect=AssertionError("legacy private directory reached"))):
                for program, args, kwargs in programs:
                    with self.subTest(program=program.__name__):
                        with self.assertRaisesRegex(upgrade.UpmsError, "schema_unsupported") as held:
                            program(*args, **kwargs)
                        self.assertEqual(held.exception.fields["reason"], "protected_transaction_held_by_b0d")
                target = SimpleNamespace(names=Mock(side_effect=AssertionError("listed candidate names")),
                                         fetch=Mock(side_effect=AssertionError("fetched a candidate")))
                with self.assertRaises(upgrade.UpmsError) as held:
                    backup.discover(target, None, self.root, pg_bin=cfg.pg_bin)
                self.assertEqual(held.exception.fields["reason"], "protected_transaction_held_by_b0d")
                entry = SimpleNamespace(reader_handoff=lambda _: None)
                with self.assertRaisesRegex(upgrade.UpmsError, "schema_unsupported") as held:
                    upgrade_capture.installed_reader(entry, object())
                self.assertEqual(held.exception.fields["reason"], "protected_transaction_held_by_b0d")

    def launch_inputs(self):
        source = self.endpoint(socket_directory=False)
        verify = self.verification_endpoint(source.scratch, socket_directory=False)
        pg_bin = Path(sys.executable).parent
        subprocess.run((pg_bin / "initdb", "-D", source.data.path, "--no-sync", "--data-checksums", "--locale=C"),
                       check=True, capture_output=True, timeout=30)
        stopped = subprocess.check_output((pg_bin / "pg_controldata", source.data.path))
        executable = self.root / "workload"
        executable.write_bytes(b"\x7fELF fixture")
        executable.chmod(0o555)
        digest = sha256(executable.read_bytes()).hexdigest()
        children = set()

        def create(birth, _executable, _pins, argv, _env, receipt):
            control = argv[1:] == (".",)
            child = os.fork()
            if child == 0:
                if control:
                    os.write(birth.pipes[1], stopped)
                    os._exit(0)
                signal.signal(signal.SIGINT, signal.SIG_DFL)
                os.closerange(3, resource.getrlimit(resource.RLIMIT_NOFILE)[0])
                while True:
                    signal.pause()
            children.add(child)
            if not control:
                self.population(True)
            os.write(receipt, b"1")
            return child

        return dict(fixture=self.fixture, expected=self.expected, parent=self.parent,
                    endpoint=self.root / "runtime.sock", instance="test-instance",
                    source=source, verification=verify, boot="boot", attempt="death",
                    workload=SimpleNamespace(namespace=self.fixture, verify=lambda _: (executable, digest)),
                    authorize=lambda _: True, backend=SimpleNamespace(fixture=self.fixture, create=create),
                    view=SimpleNamespace(fixture=self.fixture, child_matches=lambda pid, *_: pid in children))

    def process(self, pid):
        fd = helper._open_pidfd(pid)
        self.addCleanup(os.close, fd)

        def terminate():
            if not select.select((fd,), (), (), 0)[0]:
                if hasattr(signal, "pidfd_send_signal"):
                    signal.pidfd_send_signal(fd, signal.SIGKILL)
                else:
                    self.assertEqual(ctypes.CDLL(None).syscall(424, fd, signal.SIGKILL, None, 0), 0)
                self.assertTrue(select.select((fd,), (), (), 8)[0])

        self.addCleanup(terminate)
        return terminate

    def observe_death(self, target):
        inputs = self.launch_inputs()
        ready = self.root / "ready"
        proceed = self.root / "proceed"

        def capture(launch, canary):
            with launch.start_postmaster(launch.source) as child:
                ready.with_suffix(".new").write_text(f"{launch.pid} {child.pid}")
                ready.with_suffix(".new").rename(ready)
                until(proceed.exists)
                with self.assertRaisesRegex(locks.Held, "b3_helper_lost"):
                    launch.start_postmaster(launch.verification)
                from upms.gateb_b3_helper import start_public_helper
                with ExitStack() as stack:
                    with self.assertRaisesRegex(locks.Held, "b3_helper_start_unproved"):
                        start_public_helper(**inputs, stack=stack)
                self.assertEqual(len(canary), 32)

        holder = fork(lambda: upgrade.run_e24_fixture(launch_inputs=inputs, accept_private=lambda: os.urandom(32),
                                                      capture=capture))
        kill_holder = self.process(holder)
        until(ready.exists)
        helper_pid, child = map(int, ready.read_text().split())
        kill_helper, kill_child = self.process(helper_pid), self.process(child)
        self.assertFalse(self.parent.empty())
        scopes = ((".cutover", locks.endpoint_key(inputs["endpoint"])),
                  (".lease", locks.endpoint_key(inputs["endpoint"])), ("instance", inputs["instance"]))
        for scope, subject in scopes:
            with self.assertRaisesRegex(locks.Held, "b0d_lock_busy"):
                with locks.acquire(self.fixture, scope=scope, actor="S", mode="exclusive", target=subject):
                    self.fail("competing process acquired a helper exclusion")
        if target == "helper":
            kill_helper()
            proceed.touch()
            self.wait_ok(holder)
            with glue.owner_exclusion(self.fixture, roles=(ROLE,)) as (owner, uses):
                with self.assertRaisesRegex(locks.Held, "b0d_parent_populated"):
                    close.last_use(self.fixture, owner, uses, self.parent, (),
                                   lambda _: self.fail("last-use census before empty parent"))
        else:
            kill_holder()
            self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(holder, 0)[1]), -signal.SIGKILL)
            time.sleep(0.25)
            self.assertFalse(self.parent.empty())
            with self.assertRaisesRegex(locks.Held, "b0d_lock_busy"):
                with glue.owner_exclusion(self.fixture, roles=(ROLE,)):
                    self.fail("helper gave up exclusion while its child was live")
        self.assertFalse(self.parent.empty())
        held_attempt = self.group / "boot:death"
        self.assertTrue(held_attempt.is_dir())

        def retry():
            with patch.object(os, "fork", side_effect=AssertionError("forked while populated")):
                with self.assertRaisesRegex(locks.Held, "b0d_parent_populated"):
                    upgrade.run_e24_fixture(launch_inputs=inputs,
                                            accept_private=lambda: self.fail("accepted while live"),
                                            capture=lambda *_: self.fail("started while live"))

        self.wait_ok(fork(retry))
        kill_child()
        self.population(False)
        if target == "holder":
            fd = helper._open_pidfd(helper_pid)
            try:
                self.assertTrue(select.select((fd,), (), (), 8)[0])
            finally:
                os.close(fd)
        self.assertTrue(held_attempt.is_dir())

        # Retry from a process which never accepted private intake. The
        # abandoned group cannot authorize a retry of the old attempt.
        def fresh():
            upgrade.run_e24_fixture(launch_inputs={**inputs, "attempt": "fresh"},
                                    accept_private=lambda: None, capture=lambda launch, _: launch.drain())

        self.wait_ok(fork(fresh))

    def test_helper_death_holds_and_key_holder_cannot_restart_it(self):
        self.observe_death("helper")

    def test_key_holder_death_keeps_exclusion_through_population(self):
        self.observe_death("holder")

    def test_late_start_cannot_precede_private_intake(self):
        source = ast.parse(inspect.getsource(upgrade.run_e24_fixture))
        calls = {call.func.id: call.lineno for call in ast.walk(source)
                 if isinstance(call, ast.Call) and isinstance(call.func, ast.Name)}
        self.assertLess(calls["start_public_helper"], calls["begin_private_intake"])
        self.assertLess(calls["begin_private_intake"], calls["accept_private"])
        self.assertLess(calls["accept_private"], calls["capture"])

    def test_liveness_is_rechecked_between_receive_and_dispatch(self):
        producer = SimpleNamespace(children={}, supervisor=SimpleNamespace(parent=self.parent))
        producer.launch = Mock()
        with ExitStack() as stack:
            _, reply = (stack.enter_context(item) for item in socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET))
            with (patch.object(helper, "_alive", side_effect=[True, False]),
                  patch.object(helper, "_ready", return_value={reply}),
                  patch.object(helper, "_receive", return_value=(b"source ", []))):
                helper._serve(reply, (os.getpid(), os.getuid(), os.getgid()), -1, producer)
        producer.launch.assert_not_called()

    def test_holder_refuses_wrong_reply_credentials_or_descriptor_type(self):
        with ExitStack() as stack:
            client, server = (stack.enter_context(item) for item in socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET))
            client.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
            pidfd = helper._open_pidfd(os.getpid())
            stack.callback(os.close, pidfd)
            launch = helper.LaunchHelper(client, os.getpid() + 1, pidfd, None, None)
            helper._send(server, b"ok")
            with self.assertRaisesRegex(locks.Held, "b3_helper_lost"):
                launch.require_healthy()
        with ExitStack() as stack:
            client, server = (stack.enter_context(item) for item in socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET))
            client.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
            pidfd = helper._open_pidfd(os.getpid())
            stack.callback(os.close, pidfd)
            handle = stack.enter_context(self.artifact.open("rb"))
            launch = helper.LaunchHelper(client, os.getpid(), pidfd, None, None)
            helper._send(server, b"42", (handle.fileno(),) * 3)
            with self.assertRaisesRegex(locks.Held, "b3_helper_lost"):
                launch._call("source")

    def test_holder_checks_thread_and_helper_liveness_before_send(self):
        with ExitStack() as stack:
            client, server = (stack.enter_context(item) for item in socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET))
            read, write = os.pipe()
            stack.callback(os.close, read)
            stack.callback(os.close, write)
            launch = helper.LaunchHelper(client, os.getpid(), read, None, None)
            with patch.object(helper, "_send", side_effect=AssertionError("sent without an owner or live peer")):
                with patch.object(threading, "get_ident", return_value=launch._owner[1] + 1):
                    with self.assertRaisesRegex(locks.Held, "b3_helper_lost"):
                        launch.require_healthy()
                os.write(write, b"done")
                with self.assertRaisesRegex(locks.Held, "b3_helper_lost"):
                    launch.require_healthy()

    def test_request_grammar_and_live_slot_drain(self):
        for operation, value in (("source", "extra"), ("source-catalog", "invalid")):
            with self.assertRaisesRegex(locks.Held, "b3_helper_request_unproved"):
                helper._request(operation, value)
        launch = helper._Producer(SimpleNamespace(drain=lambda: self.fail("drained a live slot")),
                                  None, None, None, None, "boot", "attempt", None, None, None)
        launch.children["source"] = (1, None)
        with patch.object(launch, "status", return_value=None):
            self.assertEqual(launch.control("drain", ""), b"populated")
        launch.endpoints["source"] = object()
        with patch.object(launch, "status", return_value=0), \
                self.assertRaisesRegex(locks.Held, "b3_postgres_peer_unproved"):
            launch.launch("source-data", "00000003-000001D4-1", None)

    def test_preintake_helper_does_not_retain_extra_descriptors_or_core_limit(self):
        inputs = self.launch_inputs()
        handle = self.artifact.open("rb")
        self.addCleanup(handle.close)
        high = fcntl.fcntl(handle, fcntl.F_DUPFD_CLOEXEC, 128)
        self.addCleanup(os.close, high)
        soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
        old_core = resource.getrlimit(resource.RLIMIT_CORE)

        def exercise():
            resource.setrlimit(resource.RLIMIT_NOFILE, (64, hard))
            if old_core[1] != 0:
                resource.setrlimit(resource.RLIMIT_CORE, (1, old_core[1]))
            with ExitStack() as stack:
                launch = helper.start_public_helper(**inputs, stack=stack)
                try:
                    descriptors = Path(f"/proc/{launch.pid}/fd")
                    self.assertFalse((descriptors / str(high)).exists())
                    self.assertNotIn(os.fspath(self.artifact), [os.readlink(entry) for entry in descriptors.iterdir()])
                    limits = Path(f"/proc/{launch.pid}/limits").read_text()
                    self.assertRegex(limits, r"Max core file size +0 +0 +bytes")
                finally:
                    launch.drain()
            resource.setrlimit(resource.RLIMIT_NOFILE, (soft, hard))

        self.wait_ok(fork(exercise))

    def test_signal_file_refuses_under_source_pin_before_birth(self):
        inputs = self.launch_inputs()
        root = inputs["source"].data.path
        (root / "standby.signal").symlink_to("absent")

        def exercise(launch, _):
            with self.assertRaisesRegex(locks.Held, "b3_postgres_recovery_file_present"):
                launch.start_postmaster(launch.source)
            self.assertFalse((launch.source.socket_parent.path / launch.source.socket_name).exists())
            launch.drain()

        self.wait_ok(fork(lambda: upgrade.run_e24_fixture(launch_inputs=inputs, accept_private=lambda: None,
                                                         capture=exercise)))

    def test_refused_operation_keeps_stop_and_drain_available(self):
        inputs = self.launch_inputs()
        def exercise(launch, _):
            with launch.start_postmaster(launch.source) as child:
                try:
                    with self.assertRaisesRegex(locks.Held, "b3_postgres_endpoint_unproved"):
                        launch.start_postmaster(launch.verification)
                    with self.assertRaisesRegex(locks.Held, "b3_helper_child_unproved"):
                        child.kill()
                    with self.assertRaisesRegex(locks.Held, "b3_helper_request_unproved"):
                        launch.start_postmaster(launch.source)
                    self.assertIsNone(child.poll())
                finally:
                    child.stop()
                    child.wait(10)
                    self.population(False)
                    launch.drain()
                self.assertTrue(self.parent.empty())

        self.wait_ok(fork(lambda: upgrade.run_e24_fixture(launch_inputs=inputs, accept_private=lambda: None,
                                                         capture=exercise)))

    def test_initializer_trust_walk_refusal_keeps_helper_available(self):
        inputs = self.launch_inputs()
        prefix = self.root / "initializer"
        prefix.mkdir(mode=0o770)
        prefix.chmod(0o770)
        (prefix / "empty-path").mkdir()
        inventory = {f"bin/{name}": "" for name in PROGRAMS}
        inventory.update({"lib/ld-linux-x86-64.so.2": "", "share/postgresql/postgres.bki": ""})
        workload = Workload(self.fixture, prefix, inventory)
        inputs["workload"].initializer_path = workload.initializer_path

        def exercise(launch, _):
            with self.assertRaisesRegex(locks.Held, "^b3_initializer_path_unproved$"):
                launch.start_verifier_init()
            with self.assertRaisesRegex(locks.Held, "^b0d_postlaunch_hold$"):
                launch.require_healthy()
            self.assertTrue(self.parent.empty())
            self.assertEqual(os.listdir(launch.verification.verification_data.fd), [])
            residue = launch.source.source_tmp.path / "occupied"
            residue.write_bytes(b"fixture")
            with self.assertRaisesRegex(locks.Held, "^b3_scratch_in_use$"):
                launch.drain()
            self.assertEqual(residue.read_bytes(), b"fixture")
            residue.unlink()
            launch.drain()

        with patch.object(workload, "_verify_initializer_file"):
            self.wait_ok(fork(lambda: upgrade.run_e24_fixture(launch_inputs=inputs, accept_private=lambda: None,
                                                             capture=exercise)))

    def test_private_intake_latch_remains_set_in_a_fork_after_drain(self):
        inputs = self.launch_inputs()

        def exercise(launch, private):
            launch.drain()

            def descendant():
                self.assertEqual(len(private), 32)
                self.assertFalse(glue.key_absent())
                with ExitStack() as stack, self.assertRaisesRegex(locks.Held, "b3_helper_start_unproved"):
                    helper.start_public_helper(**{**inputs, "attempt": "after-intake"}, stack=stack)

            self.wait_ok(fork(descendant))

        self.wait_ok(fork(lambda: upgrade.run_e24_fixture(launch_inputs=inputs,
                                                         accept_private=lambda: os.urandom(32), capture=exercise)))

    def test_start_checks_environment_and_thread_before_fork(self):
        inputs = self.launch_inputs()
        with ExitStack() as stack:
            with patch.dict(os.environ, {"UPMS_KMS_TOKEN": "fixture-canary"}):
                with self.assertRaisesRegex(locks.Held, "b3_helper_public_environment_unproved"):
                    helper.start_public_helper(**inputs, stack=stack)
            with patch.object(threading, "active_count", return_value=2):
                with self.assertRaisesRegex(locks.Held, "b3_helper_start_unproved"):
                    helper.start_public_helper(**inputs, stack=stack)

    def test_unknown_wire_packet_and_rights_refuse_before_birth(self):
        from upms.gateb_b3_helper import _send
        inputs = self.launch_inputs()

        def exercise(launch, _):
            read, write = os.pipe2(os.O_CLOEXEC)
            try:
                _send(launch._channel, b"source ", (read,))
                with self.assertRaisesRegex(locks.Held, "b3_helper_lost"):
                    launch.start_postmaster(launch.source)
                os.waitpid(launch.pid, 0)
            finally:
                os.close(read)
                os.close(write)

        self.wait_ok(fork(lambda: upgrade.run_e24_fixture(launch_inputs=inputs, accept_private=lambda: None,
                                                         capture=exercise)))
        self.assertTrue(self.parent.empty())
        self.assertFalse((self.group / "boot:death").exists())


@unittest.skipUnless(os.environ.get("UPMS_B3_RELOCATABLE_PG") and os.environ.get("UPMS_B3_PATCHELF"),
                     "relocatable E24 build and patchelf not supplied")
class WorkloadFixture(FreshFixture, EndpointFixtureSupport):
    def setUp(self):
        super().setUp()
        self.prefix = self.root / "postgres"
        self.source = Path(os.environ["UPMS_B3_RELOCATABLE_PG"])
        self.patch_elf = os.environ["UPMS_B3_PATCHELF"]
        self.workload = self.install_postgres()

    def test_layout_source_uses_the_pg_child_through_clear_stop(self):
        self.layout_source_stop(immediate=False)

    def test_layout_source_unproved_stop_preserves_live_residents(self):
        self.layout_source_stop(immediate=True)

    def test_sparse_source_runs_over_a_recovered_cluster(self):
        self.layout_source_stop(immediate=False, recovered=True)

    def layout_source_stop(self, *, immediate, recovered=False):
        source = self.endpoint(socket_directory=False)
        verification = self.verification_endpoint(source.scratch, socket_directory=False)
        pg = source.data.path
        self.assertEqual(pg, source.data.live.path / "pg")
        subprocess.run((self.prefix / "bin/initdb", "-D", ".", "-U", source.account, "--no-locale",
                        "--encoding=UTF8", "--auth=peer", "--data-checksums"), cwd=pg, check=True,
                       env={"LC_ALL": "C", "TZ": "UTC", "PATH": str(self.prefix / "empty-path")},
                       capture_output=True, timeout=30)
        live, segment = source.data.live.path, source.data.live.path / gateb_sparse.SEGMENT
        if recovered:
            gateb_sparse.crash_and_recover(pg, self.prefix / "bin", account=source.account)
            self.assertEqual(gateb_sparse.sparse_files(live), {gateb_sparse.SEGMENT})
            written, before = gateb_sparse.extents(segment), gateb_sparse.allocated(live)
        children = set()

        def create(birth, executable, pins, argv, env, receipt):
            def execute():
                os.fchdir(birth.cwd_fd)
                for fd, pipe in enumerate(birth.pipes):
                    os.dup2(pipe, fd)
                os.write(receipt, b"1")
                os.closerange(3, resource.getrlimit(resource.RLIMIT_NOFILE)[0])
                os.execve(executable, argv, dict(item.split("=", 1) for item in env))

            pid = fork(execute)
            children.add(pid)
            return pid

        inputs = dict(fixture=self.fixture, expected=self.expected, parent=self.parent,
                      endpoint=self.root / "runtime.sock", instance="layout-l1", source=source,
                      verification=verification, workload=self.workload, boot="boot", attempt="layout",
                      authorize=lambda _: True, backend=SimpleNamespace(fixture=self.fixture, create=create),
                      view=SimpleNamespace(fixture=self.fixture, child_matches=lambda pid, *_: pid in children))

        def capture(launch, _):
            identifier = launch.read_stopped(source)
            with self.assertRaisesRegex(locks.Held, "^b3_postgres_stopped_state_unproved$"):
                launch.read_stopped(source, after=True)
            with launch.start_parser(source) as parser:
                self.assertTrue(upgrade_capture._probe_output(parser).strip())
            self.assertFalse((source.socket_parent.path / source.socket_name).exists())
            try:
                with launch.start_postmaster(source) as child:
                    file = pg / "postmaster.pid"

                    def ready():
                        try:
                            return file.read_bytes().splitlines()[-1].strip() == b"ready"
                        except (FileNotFoundError, IndexError):
                            return False

                    until(ready)
                    self.assertFalse((source.data.live.path / "postmaster.pid").exists())
                    self.assertTrue(os.path.samefile(f"/proc/{child.pid}/cwd", pg))
                    self.assertEqual(system_identifier(source.data.fd), identifier)
                    with launch.connect(source) as connection:
                        self.assertEqual(connection.execute("SELECT 1").fetchone(), (1,))
                        if recovered:
                            # Everything below the counter's page is behind it. Some of that is a hole.
                            counter = int(connection.execute(
                                "SELECT pg_snapshot_xmax(pg_current_snapshot())").fetchone()[0])
                            self.assertLess(sum(end - start for start, end in written),
                                            counter // 2048 * gateb_sparse.PAGE)
                            self.assertEqual(written[-1][1], (counter // 2048 + 1) * gateb_sparse.PAGE)
                    if immediate:
                        os.kill(child.pid, signal.SIGQUIT)
                    else:
                        child.stop()
                    child.wait(10)
                if immediate:
                    control = (pg / "global/pg_control").read_bytes()
                    before = {path.relative_to(pg): (path.stat().st_ino, path.stat().st_blocks)
                              for path in pg.rglob("*")}
                    with self.assertRaisesRegex(locks.Held, "^b3_postgres_stopped_state_unproved$"):
                        launch.read_stopped(source, after=True)
                    self.assertEqual((pg / "global/pg_control").read_bytes(), control)
                    self.assertEqual({path.relative_to(pg): (path.stat().st_ino, path.stat().st_blocks)
                                      for path in pg.rglob("*")}, before)
                    self.assertGreater(sum(blocks for _, blocks in before.values()), 0)
                else:
                    self.assertEqual(launch.read_stopped(source, after=True), identifier)
            finally:
                launch.drain()

        self.wait_ok(fork(lambda: upgrade.run_e24_fixture(launch_inputs=inputs, accept_private=lambda: None,
                                                         capture=capture)))
        if recovered:
            self.assertEqual(gateb_sparse.sparse_files(live), {gateb_sparse.SEGMENT})
            self.assertEqual(gateb_sparse.extents(segment), written)
            # Capacity r6 section 4 allows the source postmaster 1,024 MiB of growth on the instance.
            self.assertLessEqual(gateb_sparse.allocated(live) - before, 1024 * capacity.MIB)

    def install_postgres(self):
        prefix = self.prefix
        prefix.mkdir(mode=0o700)
        for name in ("bin", "lib", "share"):
            (prefix / name).mkdir(mode=0o700)
        shutil.copytree(self.source / "share/postgresql", prefix / "share/postgresql", dirs_exist_ok=True)
        for path in (prefix / "share/postgresql").rglob("*"):
            path.chmod(0o755 if path.is_dir() else 0o644)
        (prefix / "share/postgresql").chmod(0o755)

        programs = []
        for name in sorted(PROGRAMS | {"initdb"}):
            program = prefix / "bin" / name
            shutil.copyfile(self.source / "bin" / name, program)
            program.chmod(0o755)
            programs.append(program)
        header = subprocess.check_output(("readelf", "-l", programs[0]), text=True)
        interpreter, = re.findall(r"Requesting program interpreter: ([^\]]+)\]", header)
        loader = prefix / "lib/ld-linux-x86-64.so.2"
        shutil.copyfile(interpreter, loader)
        loader.chmod(0o555)
        known = {loader.name}
        default_dirs = (Path("/lib/x86_64-linux-gnu"), Path("/usr/lib/x86_64-linux-gnu"))
        modules = prefix / "lib/postgresql"
        shutil.copytree(self.source / "lib/postgresql", modules)
        modules.chmod(0o755)
        for path in modules.rglob("*"):
            path.chmod(0o755 if path.is_dir() else 0o444)
        work = [*programs, *modules.glob("*.so")]
        for elf in work:
            needed = subprocess.check_output(("readelf", "-d", elf), text=True)
            for name in re.findall(r"Shared library: \[([^/\]]+)\]", needed):
                if name in known:
                    continue
                directories = (self.source / "lib", *default_dirs)
                actual = next((directory / name for directory in directories if (directory / name).is_file()), None)
                self.assertIsNotNone(actual, name)
                destination = prefix / "lib" / name
                shutil.copyfile(actual, destination)
                destination.chmod(0o444)
                work.append(destination)
                known.add(name)
        for program in programs:
            subprocess.run((self.patch_elf, "--set-interpreter", loader, "--force-rpath",
                            "--set-rpath", "$ORIGIN/../lib", "--no-default-lib", program),
                           check=True, timeout=10)
            program.chmod(0o555)
        for library in work[len(programs):]:
            if library.name == "libc.so.6":
                continue
            library.chmod(0o644)
            rpath = "$ORIGIN/.." if library.parent == modules else "$ORIGIN"
            subprocess.run((self.patch_elf, "--force-rpath", "--set-rpath", rpath,
                            "--no-default-lib", library), check=True, timeout=10)
            library.chmod(0o444)

        # A server query will distinguish this share tree from the build tree.
        stop_words = prefix / "share/postgresql/tsearch_data/english.stop"
        with stop_words.open("a") as stream:
            stream.write("\nverifyinstalledshare\n")
        files = {file.relative_to(prefix).as_posix(): sha256(file.read_bytes()).hexdigest()
                 for file in prefix.rglob("*") if file.is_file()}
        (prefix / "empty-path").mkdir(mode=0o755)
        fingerprints = json.loads(Path(__file__).with_name("gateb_b3_initializer_fingerprints.json").read_text())
        return Workload(self.fixture, prefix, files, initializer_fingerprints=fingerprints)

    def test_pinned_postgres_uses_installed_loader_libraries_and_share(self):
        cwd = self.role_pin(ROLE).path
        loader = self.prefix / "lib/ld-linux-x86-64.so.2"
        env = {"LC_ALL": "C", "TZ": "UTC", "TMPDIR": "."}
        for name in sorted(PROGRAMS):
            executable, _ = self.workload.verify(name)
            header = subprocess.check_output(("readelf", "-l", executable), text=True)
            self.assertIn(f"Requesting program interpreter: {loader}]", header)
            links = subprocess.check_output((loader, "--list", executable), cwd=cwd, env=env, text=True)
            for line in links.splitlines():
                resolved = line.rsplit("=>", 1)[-1].split(" (0x", 1)[0].strip()
                if not resolved.startswith("/"):
                    self.assertEqual(resolved, "linux-vdso.so.1", links)
                    continue
                self.assertEqual(Path(resolved).resolve().parent, self.prefix / "lib", links)
            result = subprocess.check_output((executable, "--version"), cwd=cwd, env=env,
                                             stderr=subprocess.STDOUT, timeout=10)
            self.assertRegex(result, rb"PostgreSQL\)? 16\.15\b")
        executable, _ = self.workload.verify("pg_config")
        share = subprocess.check_output((executable, "--sharedir"), cwd=cwd, env=env, timeout=10)
        self.assertEqual(Path(os.fsdecode(share.rstrip())), self.prefix / "share/postgresql")
        source = self.endpoint(socket_directory=False)
        verify = self.verification_endpoint(source.scratch, socket_directory=False)
        anchor = FixtureEndpoint(role=ROLE, data=source.scratch, scratch=source.scratch, port=5461,
                                  database="postgres", anchor=True, scopes=source.scopes)
        anchor.verification_data = anchor.create_child((*ANCHOR_SCOPE, "anchor-data"))
        self.addCleanup(anchor.verification_data.close)
        executable, _ = self.workload.verify("postgres")
        for endpoint in (source, anchor, verify):
            with self.subTest(parser=endpoint.purpose):
                role, pins = endpoint.launch_pins("postgres", setting="data_directory")
                data = pins[role]
                (data.path / "postgresql.conf").touch(mode=0o600)
                birth = self.birth(endpoint, data)
                argv, assignments = endpoint.launch_inputs("postgres", executable, birth, pins, role,
                                                          setting="data_directory")
                endpoint.recheck("postgres", setting="data_directory")
                result = subprocess.run(argv, cwd=data.path, env=dict(item.split("=", 1) for item in assignments),
                                        capture_output=True, timeout=10)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue(os.path.samefile(os.fsdecode(result.stdout.strip()), data.path))
                self.assertFalse((data.path / "pg_hba.conf").exists())
                self.assertFalse((endpoint.socket_parent.path / endpoint.socket_name).exists())
        print("E24 package inventory", dict(sorted(self.workload.files.items())))
        for name in ("lib/ld-linux-x86-64.so.2", "lib/libpq.so.5", "share/postgresql/postgres.bki"):
            with self.subTest(name=name):
                path = self.prefix / name
                old = path.read_bytes()
                mode = path.stat().st_mode & 0o777
                path.chmod(0o644)
                path.write_bytes(old + b"\0")
                path.chmod(mode)
                try:
                    with self.assertRaisesRegex(locks.Held, "b3_workload_inventory_unproved"):
                        self.workload.verify("postgres")
                finally:
                    path.chmod(0o644)
                    path.write_bytes(old)
                    path.chmod(mode)

    def fixture_initializer_ownership(self):
        # This sandbox can map host root to overflowuid. Translate only the
        # native initializer runtime's ownership observation in that namespace.
        host_root = Path("/").stat().st_uid
        if host_root == int(Path("/proc/sys/kernel/overflowuid").read_text()):
            runtime = {path.resolve() for path in (workload_module._INIT_SHELL,
                                                  workload_module._INIT_LOADER,
                                                  workload_module._INIT_LIBC)}

            def walk(root, path, uid):
                return trusted_directory(root, path, host_root if root == Path("/") and uid == 0 else uid)

            def observed(fd):
                info = os.fstat(fd)
                if info.st_uid != host_root or Path(os.readlink(f"/proc/self/fd/{fd}")) not in runtime:
                    return info
                return SimpleNamespace(st_uid=0, st_mode=info.st_mode, st_dev=info.st_dev,
                                       st_ino=info.st_ino, st_ctime_ns=info.st_ctime_ns)

            self.enterContext(patch.object(workload_module, "trusted_directory", side_effect=walk))
            self.enterContext(patch.object(workload_module, "os", SimpleNamespace(**{**vars(os), "fstat": observed})))
    def test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt(self):
        self.fixture_initializer_ownership()
        source = self.endpoint(socket_directory=False)
        verify = self.verification_endpoint(source.scratch, socket_directory=False)
        anchor = FixtureEndpoint(role=ROLE, data=source.scratch, scratch=source.scratch, port=5461,
                                  database="postgres", anchor=True, scopes=source.scopes)
        for endpoint in (source, anchor, verify):
            address = self.boundary_socket_address(endpoint)
            self.assertEqual(len(os.fsencode(address / f".s.PGSQL.{endpoint.port}")), 107)
            self.enterContext(patch.object(endpoint, "_socket_address", return_value=address))
        result = subprocess.run((self.prefix / "bin/initdb", "-D", ".", "-U", source.account,
                                 "--no-locale", "--encoding=UTF8", "--auth=peer", "--data-checksums"),
                                cwd=source.data.path,
                                env={"LC_ALL": "C", "TZ": "UTC", "TMPDIR": ".",
                                     "PATH": str(self.prefix / "empty-path")},
                                capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)

        children = set()
        cwd_checks = {}
        birth_files = self.root / "birth-witness"
        birth_files.mkdir()

        def create(birth, executable, pins, args, assignments, receipt):
            # Placement and readback are the fixture seam. Pause the
            # forked workload before exec so memory inheritance is visible.
            index = len(children)
            seen = birth_files / f"{index}.seen"
            release = birth_files / f"{index}.release"
            checked = release.with_suffix(".cwd-ok")
            process = os.fork()
            if process == 0:
                try:
                    until(release.exists)
                    os.fchdir(birth.cwd_fd)
                    for fd, pipe in enumerate(birth.pipes):
                        os.dup2(pipe, fd)
                    os.write(receipt, b"1")
                    until(checked.exists)
                    os.closerange(3, resource.getrlimit(resource.RLIMIT_NOFILE)[0])
                    env = dict(item.split("=", 1) for item in assignments)
                    os.execve(executable, args, env)
                finally:
                    os._exit(125)
            cwd_checks[process] = checked
            children.add(process)
            self.population(True)
            seen.with_suffix(".new").write_text(f"{os.getpid()} {process}")
            seen.with_suffix(".new").rename(seen)
            return process

        backend = SimpleNamespace(fixture=self.fixture, create=create)
        def child_matches(pid, cwd, *_):
            if pid not in cwd_checks:
                return False
            if not os.path.samestat(os.stat(f"/proc/{pid}/cwd"), os.fstat(cwd.fd)):
                return False
            cwd_checks.pop(pid).touch(mode=0o600)
            return True

        view = SimpleNamespace(fixture=self.fixture, child_matches=child_matches)

        def running_cwd(process, program, pin):
            executable = self.prefix / "bin" / program

            def exec_observed():
                try:
                    return os.path.samefile(f"/proc/{process.pid}/exe", executable)
                except FileNotFoundError:
                    return False

            until(exec_observed)
            self.assertTrue(os.path.samestat(os.stat(f"/proc/{process.pid}/cwd"), os.fstat(pin.fd)))

        def ready(endpoint, process, data):
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline and process.poll() is None:
                try:
                    lines = (data / "postmaster.pid").read_text().splitlines()
                    if len(lines) > 7 and lines[0] == str(process.pid) and lines[7].strip() == "ready":
                        endpoint.check_peer(process.pid)
                        self.assertTrue(os.path.samestat(os.stat(f"/proc/{process.pid}/cwd"), data.stat()))
                        gateb_recovery._socket_sidecars(endpoint.socket_parent.fd, endpoint.socket_name,
                                                       (endpoint.socket_parent.path / endpoint.socket_name).stat())
                        return
                except FileNotFoundError:
                    pass
                time.sleep(0.025)
            self.fail(f"fixture postmaster {endpoint.role} did not become ready")

        inputs = dict(fixture=self.fixture, expected=self.expected, parent=self.parent,
                      endpoint=self.root / "runtime.sock", instance="e24", source=source, verification=verify,
                      anchor=anchor, workload=self.workload, boot="boot", attempt="image",
                      authorize=lambda _: True, backend=backend, view=view)
        scope = locks.endpoint_key(inputs["endpoint"])
        allowed = {self.group, self.group / "boot:image", source.data.path, source.scratch.path,
                   source.source_tmp.path, source.socket_parent.path,
                   *(endpoint.socket_parent.path / endpoint.socket_name for endpoint in (source, anchor, verify)),
                   verify.verification_data.path, source.scopes[ANCHOR_SCOPE].path / "anchor-data",
                   source.scopes[SELECTION_SCOPE].path / "archive-selection", self.artifact,
                   *(pin.path for pin in source.scopes.values()),
                   self.fixture.legacy, self.fixture.locks / "lifecycle",
                   self.fixture.locks / "launch-barrier", self.fixture.locks / "use-instance",
                   self.fixture.locks / "use-scratch:verify",
                   *(self.fixture.locks / "service" / f"{kind}-{scope}" for kind in ("cutover", "lease")),
                   self.fixture.locks / "service/instance-e24",
                   *(self.prefix / "bin" / name for name in PROGRAMS)}
        allowed.update(parent for path in tuple(allowed) for parent in path.parents)

        def accept_private():
            canaries = tuple(os.urandom(32).hex().encode() for _ in range(8))
            kit = archive.Kit("fixture", canaries[0].decode(), "1" * 64)
            selected = archive.Validated("fixture", {}, "", _identity=canaries[1].decode())
            kms = SimpleNamespace(log=canaries[3], signing=canaries[4], scope=canaries[5])
            reader = Committer("", "fixture", kms, canaries[2])
            keyed_verifier = Committer("", "fixture", kms, canaries[7])
            return canaries, (kit, selected, reader, kms, BytesIO(canaries[6]), keyed_verifier)

        def capture(launch, private):
            canaries, _ = private
            held_bytes = ctypes.pythonapi.PyBytes_AsString
            held_bytes.argtypes = (ctypes.py_object,)
            held_bytes.restype = ctypes.c_void_p
            for canary in canaries:
                self.assertEqual(ctypes.string_at(held_bytes(canary), len(canary)), canary)
            with self.assertRaisesRegex(locks.Held, "b3_helper_request_unproved"):
                launch._call("source", canaries[0])
            scanned = []
            errors = []
            finished = threading.Event()

            def observe_births():
                index = 0
                channel = None
                while not finished.is_set():
                    seen = birth_files / f"{index}.seen"
                    if not seen.exists():
                        time.sleep(0.01)
                        continue
                    try:
                        helper, child = map(int, seen.read_text().split())
                        self.assertEqual(helper, launch.pid)
                        for pid in (helper, child):
                            self.assertEqual(len(memory_canaries(pid, canaries)), 0)
                        descriptors = Path(f"/proc/{helper}/fd")
                        sockets, pidfds, pipes, named = set(), set(), set(), set()
                        for entry in descriptors.iterdir():
                            label = os.readlink(entry)
                            identity = locks.identity(entry.stat())
                            if int(entry.name) < 3:
                                self.assertEqual(identity, locks.identity(Path(os.devnull).stat()))
                            elif label.startswith("socket:"):
                                sockets.add(identity)
                            elif label.startswith("pipe:"):
                                pipes.add(identity)
                            elif label == "anon_inode:[pidfd]":
                                pidfds.add(identity)
                                self.assertRegex((descriptors.parent / "fdinfo" / entry.name).read_text(),
                                                 rf"(?m)^Pid:\s+{os.getpid()}$")
                            else:
                                path = Path(label)
                                self.assertIn(path, allowed)
                                self.assertEqual(identity, locks.identity(path.stat()))
                                named.add(identity)
                        self.assertEqual((len(sockets), len(pidfds), len(pipes)), (1, 1, 4))
                        self.assertTrue({locks.identity(path.stat()) for path in
                                         (self.group, source.data.path, source.data.live.path, source.scratch.path,
                                          verify.verification_data.path, self.fixture.locks / "lifecycle")} <= named)
                        if channel is None:
                            channel = sockets
                        self.assertEqual(sockets, channel)
                        scanned.append(index)
                    except BaseException as error:
                        errors.append(error)
                    finally:
                        (birth_files / f"{index}.release").touch()
                    index += 1

            watcher = threading.Thread(target=observe_births, daemon=True)
            watcher.start()
            with ExitStack() as streams:
                postmasters = []
                birth_started = time.monotonic()
                try:
                    identifier = launch.read_stopped(source)
                    with launch.start_anchor_init() as init:
                        self.assertIn(b"Success", upgrade_capture._probe_output(init))
                        self.assertIn(b"no usable system locales were found", init.notices)
                    with launch.start_verifier_init() as init:
                        self.assertIn(b"Success", upgrade_capture._probe_output(init))
                        self.assertIn(b"no usable system locales were found", init.notices)
                    anchor_pg = streams.enter_context(launch.start_postmaster(anchor))
                    postmasters.append(anchor_pg)
                    ready(anchor, anchor_pg, source.scopes[ANCHOR_SCOPE].path / "anchor-data")
                    source_pg = streams.enter_context(launch.start_postmaster(source))
                    postmasters.append(source_pg)
                    ready(source, source_pg, source.data.path)
                    verify_pg = streams.enter_context(launch.start_postmaster(verify))
                    postmasters.append(verify_pg)
                    ready(verify, verify_pg, verify.verification_data.path)
                    with launch.connect(source) as conn:
                        conn.execute("SET default_transaction_read_only = off")
                        conn.execute("CREATE SCHEMA canonical")
                        conn.execute("CREATE TABLE canonical.large_cut (id integer PRIMARY KEY, value text NOT NULL)")
                        conn.execute("INSERT INTO canonical.large_cut SELECT i, repeat(md5(i::text), 16)"
                                     " FROM generate_series(1, 84000) AS g(i)")
                        conn.execute("CREATE TABLE canonical.event (payload_ref text PRIMARY KEY)")
                        conn.execute("CREATE TABLE canonical.tombstone (logical_or_revision_id text PRIMARY KEY)")
                        conn.execute("INSERT INTO canonical.event VALUES ('fixture-payload')")
                        conn.execute("SET default_transaction_read_only = on")
                    with launch.connect(source) as conn, conn.transaction():
                        self.assertEqual(conn.execute("SHOW temp_file_limit").fetchone(), ("0",))
                        size, = conn.execute("SELECT pg_relation_size('canonical.large_cut')").fetchone()
                        self.assertGreater(size, 4 << 20)
                        self.assertEqual(conn.execute("SELECT system_identifier::text FROM pg_control_system()").fetchone(),
                                         (identifier,))
                        with launch.start_parser(source) as parser:
                            self.assertTrue(upgrade_capture._probe_output(parser).strip())
                        first_digest = upgrade_capture.logical_digest(conn)
                        snapshot, = conn.execute("SELECT pg_export_snapshot()").fetchone()
                        conn.execute("SET LOCAL work_mem = '8MB'")
                        with self.assertRaisesRegex(locks.Held, "b3_source_settings_unproved"):
                            launch.start_dump(source, snapshot, schema_only=True)
                        conn.execute("SET LOCAL work_mem = '4MB'")
                        digest = upgrade_capture._catalog_digest(conn, None, snapshot,
                                                                 launcher=launch, endpoint=source)
                        self.assertRegex(digest, r"^[a-f0-9]{64}$")
                        with upgrade_capture._data_dump(None, snapshot, launcher=launch) as dump:
                            running_cwd(dump, "pg_dump", source.source_tmp)
                            dump.stdin.close()
                            image = dump.stdout.read()
                            self.assertEqual(dump.wait(10), 0, dump.stderr.read())
                            self.assertTrue(image.startswith(b"PGDMP"))
                            self.assertGreaterEqual(len(image), 40 * capacity.MIB)
                            print(f"E24 native dump bytes={len(image)}", flush=True)
                    with launch.write_phase(ROLE):
                        selection = launch.prepare_selection()
                        dump_file = selection / "fixture.dump"
                        dump_file.write_bytes(image)
                        dump_file.chmod(0o600)
                        digest_of_dump = sha256(image).hexdigest()
                        self.assertEqual(archive._copy_column(None, dump_file.name, "event", ["payload_ref"],
                                                              launcher=launch, selection_fd=launch.selection_fd,
                                                              digest=digest_of_dump),
                                         [("fixture-payload",)])
                        self.assertEqual(archive._copy_column(None, dump_file.name, "tombstone",
                                                              ["logical_or_revision_id"],
                                                              launcher=launch, selection_fd=launch.selection_fd,
                                                              digest=digest_of_dump), [])
                        with launch.connect(anchor) as conn:
                            conn.execute("CREATE SCHEMA canonical")
                            conn.execute("CREATE TABLE canonical.large_cut (id integer PRIMARY KEY, value text NOT NULL)")
                            conn.execute("CREATE TABLE canonical.event (payload_ref text PRIMARY KEY)")
                            conn.execute("CREATE TABLE canonical.tombstone (logical_or_revision_id text PRIMARY KEY)")
                            for part in ("tenant", "canonical"):
                                with (launch.connect(anchor) as checkpoint,
                                      AnchorPace(checkpoint, anchor,
                                                 postmaster_pid=launch.postmaster_pid(anchor)) as pace,
                                      launch.start_anchor_restore(part) as restore):
                                    running_cwd(restore, "pg_restore", anchor.source_tmp)
                                    list(helper.child_output(restore, BytesIO(image), pace=pace))
                                    self.assertEqual(restore.wait(10), 0, restore.notices)
                                    self.assertFalse(restore.input_closed_early)
                                    pace.boundary()
                                    self.assertGreater(pace.pauses, 2)
                                    print(f"E24 anchor {part} pauses={pace.pauses} sampled_WAL={pace.peak}", flush=True)
                                self.assertEqual(conn.execute("SELECT count(*) FROM canonical.large_cut").fetchone(), (84000,))
                                if part == "tenant":
                                    conn.execute("TRUNCATE canonical.large_cut, canonical.event, canonical.tombstone")
                            with conn.transaction():
                                self.assertEqual(upgrade_capture.logical_digest(conn), first_digest)
                                snapshot, = conn.execute("SELECT pg_export_snapshot()").fetchone()
                                self.assertEqual(upgrade_capture._catalog_digest(conn, None, snapshot,
                                                                                launcher=launch, endpoint=anchor), digest)
                            with launch.start_parser(anchor) as parser:
                                self.assertTrue(upgrade_capture._probe_output(parser).strip())
                    with self.assertRaisesRegex(locks.Held, helper.VERIFIER_RESTORE_HELD):
                        launch.start_restore()
                    restore_input = archive._Range(BytesIO(image), 0, len(image))
                    with self.assertRaises(archive.UpmsError) as held:
                        upgrade_capture._restore_database(None, None, restore_input, launcher=launch)
                    self.assertEqual(held.exception.fields["check"], helper.VERIFIER_RESTORE_HELD)
                    self.assertEqual(restore_input.left, len(image))

                    with launch.connect(verify) as stage, launch.connect(anchor) as saved:
                        for session in (stage, saved):
                            self.assertEqual(session.execute("SHOW restart_after_crash").fetchone(), ("off",))
                        print("E24 anchor and verifier crash restart off", flush=True)
                        self.assertEqual(stage.execute("SELECT count(*) FROM pg_catalog.pg_collation").fetchone(), (5,))
                        verify_prepared = inspect.unwrap(upgrade_capture.verify_prepared)
                        cluster = {"system_identifier": identifier}
                        record = dict(attempt="fixture", enrollment="fixture", profile="fixture", cluster=cluster)
                        selected_file = SimpleNamespace(digest="fixture", require_current=Mock())
                        selected = SimpleNamespace(_selection_launcher=launch, archive_id="fixture",
                                                   file_binding=selected_file)
                        captured = SimpleNamespace(binding={
                            **record, "oracle": upgrade_capture.ORACLE, "source_cluster": cluster,
                            "tenant": "fixture", "instance": "fixture", "cut": {"archive_id": "fixture"},
                            "ordinary_archive_name": "fixture", "ordinary_archive_digest": "fixture",
                            "ordinary_archive_target": "fixture",
                            "pg_version": stage.execute("SHOW server_version_num").fetchone()[0],
                        })
                        store = Mock()
                        store.recovery_inventory.return_value = []
                        args = dict(kit=SimpleNamespace(instance="fixture"), scratch=None, stage=stage, anchor=saved,
                                    selected=selected, archive_name="fixture", stage_keys=None,
                                    stage_store=store, maximum_bytes=1, launcher=launch)
                        with (patch.object(upgrade, "_require_image_prepared"),
                              patch.object(upgrade_capture, "_selected_archive_target", return_value="fixture")):
                            cfg = SimpleNamespace(tenant="fixture")
                            with self.assertRaises(archive.UpmsError) as held:
                                verify_prepared(cfg, record, captured, **args)
                            self.assertEqual(held.exception.fields["check"], helper.VERIFIER_RESTORE_HELD)
                            for sql in ("CREATE TABLE public.leftover(id int)", "SELECT lo_create(42)",
                                        "CREATE FUNCTION public.leftover() RETURNS int LANGUAGE SQL AS 'SELECT 1'",
                                        "CREATE TYPE public.leftover AS ENUM ('fixture')", "CREATE ROLE leftover",
                                        "CREATE PUBLICATION leftover FOR ALL TABLES"):
                                with stage.transaction(force_rollback=True):
                                    stage.execute(sql)
                                    with self.assertRaises(archive.UpmsError) as refused:
                                        verify_prepared(cfg, record, captured, **args)
                                    self.assertEqual(refused.exception.fields["check"], "image_verification_target")
                            store.publish.assert_not_called()
                        with stage.transaction():
                            snapshot, = stage.execute("SELECT pg_export_snapshot()").fetchone()
                            self.assertNotEqual(upgrade_capture._catalog_digest(stage, None, snapshot,
                                                                               launcher=launch, endpoint=verify),
                                                digest)
                        with stage.transaction(force_rollback=True):
                            stage.execute("LOCK TABLE pg_catalog.pg_database IN SHARE MODE")
                            with patch.object(helper, "_STAGE_SECONDS", 0.05):
                                with self.assertRaisesRegex(locks.Held, "stage_deadline_unproved"):
                                    launch.create_verifier_stage()
                        self.assertTrue(workload_module.verifier_inventory_empty(stage, verify.account))
                        launch.create_verifier_stage()
                        self.assertEqual(stage.execute(
                            "SELECT count(*) FROM pg_catalog.pg_database WHERE datname='upms_verify_stage'"
                        ).fetchone(), (1,))
                        self.assertFalse(workload_module.verifier_inventory_empty(stage, verify.account))
                    with (launch.connect(anchor) as conn, conn.transaction(),
                          launch.connect(source) as origin, origin.transaction()):
                        self.assertEqual(upgrade_capture.logical_digest(conn), first_digest)
                        counts = {"large_cut": 84000, "event": 1, "tombstone": 0}
                        cut = SimpleNamespace(manifest={"row_counts": counts, "log": {"last": 0}})
                        upgrade_source._projection(origin, conn, cut, "fixture", ["a", "b", "c"])
                        print(f"E24 ordered anchor digest and projection passed at {size} bytes", flush=True)
                    for after in (False, True):
                        with launch.start_parser(verify, after=after) as parser:
                            self.assertTrue(upgrade_capture._probe_output(parser).strip())
                    self.assertEqual(launch.checksums, {"source": "on", "anchor": "off", "verify": "off"})
                    print(f"E24 checksum readback {launch.checksums}", flush=True)
                    source_pg.stop()
                    self.assertEqual(source_pg.wait(10), 0)
                    self.assertEqual(launch.read_stopped(source, after=True), identifier)
                    for endpoint, child in ((verify, verify_pg), (anchor, anchor_pg)):
                        child.stop()
                        self.assertEqual(child.wait(10), 0)
                        self.assertEqual(launch.read_stopped(endpoint, after=True), launch.stopped_ids[endpoint.purpose])
                    self.assertEqual(len(set(launch.stopped_ids.values())), 3)
                    self.assertEqual(len(tuple(self.group.glob("boot:image"))), 1)
                    with self.assertRaisesRegex(locks.Held, "b0d_parent_populated"):
                        launch.drain()
                    with self.assertRaisesRegex(locks.Held, "b0d_lock_busy"):
                        with locks.acquire(self.fixture, scope="lifecycle", actor="O", mode="exclusive"):
                            self.fail("owner reached exclusion")
                finally:
                    for child in reversed(postmasters):
                        if child.poll() is None:
                            child.stop()
                            self.assertEqual(child.wait(10), 0)
                    self.population(False)
                    launch.drain()
                    finished.set()
                    watcher.join(3)
            if errors:
                raise errors[0]
            self.assertEqual(scanned, list(range(len(helper._LAUNCHES) - 1)))
            print(f"E24 {len(scanned)} birth slots and fixture work took {time.monotonic() - birth_started:.2f} s",
                  flush=True)

        self.wait_ok(fork(lambda: upgrade.run_e24_fixture(launch_inputs=inputs, accept_private=accept_private,
                                                         capture=capture)))

    def test_source_packets_admission_dump_and_no_spill(self):
        endpoint = self.endpoint()
        live, verify = endpoint.data.path, endpoint.scratch.path
        (live / "postgresql.conf").unlink()
        hba = endpoint.socket_parent.path / endpoint.socket_name / "pg_hba.conf"
        hba.write_text(f'local all "{endpoint.account}" peer\n')
        hba.chmod(0o600)
        env = {"LC_ALL": "C", "TZ": "UTC", "TMPDIR": os.path.relpath(verify, live)}
        init = subprocess.run((self.prefix / "bin/initdb", "-D", ".", "-U", endpoint.account,
                               "--no-locale", "--encoding=UTF8", "--auth=peer", "--data-checksums"), cwd=live, env=env,
                              capture_output=True, timeout=30)
        self.assertEqual(init.returncode, 0, init.stderr)
        with (live / "postgresql.conf").open("a") as conf:
            conf.write("\nwork_mem = '64kB'\nhash_mem_multiplier = 4\nlog_temp_files = 0\n")
            conf.write("listen_addresses = '*'\ntemp_file_limit = -1\n")
        executable, _ = self.workload.verify("postgres")
        pins = self.endpoint_pins(endpoint)
        argv, assignments = endpoint.launch_inputs(
            "postgres", executable, self.birth(endpoint, endpoint.data), pins, LIVE_PG)
        env = dict(item.split("=", 1) for item in assignments)
        log = self.role_pin("scratch:diag").path / "postgres.log"
        with log.open("wb") as stderr, subprocess.Popen(
                argv, cwd=live, env=env, stdin=subprocess.PIPE, stdout=stderr, stderr=stderr) as server:
            try:
                deadline = time.monotonic() + 10
                while "database system is ready to accept connections" not in log.read_text():
                    if time.monotonic() >= deadline or server.poll() is not None:
                        self.fail(log.read_text())
                    time.sleep(0.025)
                endpoint.check_peer(server.pid)
                with self.assertRaisesRegex(locks.Held, "b3_postgres_peer_unproved"):
                    endpoint.check_peer(os.getpid())
                with self.assertRaisesRegex(locks.Held, "b3_postgres_peer_unproved"):
                    endpoint.connect(os.getpid()).close()
                with self.assertRaisesRegex(psycopg.OperationalError, "requirepeer"):
                    psycopg.connect(make_conninfo(endpoint.conninfo(), requirepeer="root"), connect_timeout=3)
                with psycopg.connect(make_conninfo(endpoint.conninfo(), options=""),
                                     autocommit=True, connect_timeout=3) as conn:
                    check_source_settings(conn)
                with psycopg.connect(endpoint.conninfo(), autocommit=True, connect_timeout=3) as conn:
                    expected = {**capacity_settings("source"), "block_size": "8192",
                                "wal_segment_size": "16MB", "listen_addresses": "",
                                "unix_socket_permissions": "0700", "archive_command": "(disabled)"}
                    actual = dict(conn.execute(
                        "SELECT name, current_setting(name) FROM unnest(%s::text[]) AS name", (list(expected),)))
                    self.assertEqual({name: (actual[name], value) for name, value in expected.items()
                                      if actual[name] != value}, {})
                    self.assertEqual(check_capacity_settings(conn, "source"), "on")
                    self.check_oracle_refusals(conn, endpoint, server.pid)
                    with self.assertRaisesRegex(locks.Held, "b3_postgres_checksums_unproved"):
                        check_capacity_settings(conn, "anchor")
                    conn.execute("SET wal_compression = on")
                    with self.assertRaisesRegex(locks.Held, "b3_postgres_settings_unproved"):
                        check_capacity_settings(conn, "source")
                    conn.execute("RESET wal_compression")
                    self.assertEqual(conn.execute("SHOW server_version_num").fetchone(), ("160015",))
                    self.assertEqual(conn.execute("SHOW listen_addresses").fetchone(), ("",))
                    self.assertEqual(conn.execute(
                        "SELECT to_tsvector('english', 'verifyinstalledshare dogs')::text").fetchone(), ("'dog':2",))
                    self.check_source_catalog_refusals(endpoint, conn)
                    with conn.transaction():
                        snapshot, = conn.execute("SELECT pg_export_snapshot()").fetchone()
                        for schema_only in (True, False):
                            endpoint.check_peer(server.pid)
                            args, settings = endpoint.launch_inputs(
                                "pg_dump", self.workload.verify("pg_dump")[0],
                                self.birth(endpoint, endpoint.source_tmp), pins, SOURCE_TMP, snapshot=snapshot,
                                schema_only=schema_only)
                            with patch.dict(os.environ, {"PGHOSTADDR": "127.0.0.1",
                                                        "PGOPTIONS": "-c temp_file_limit=-1"}):
                                dump = subprocess.run(args, cwd=endpoint.source_tmp.path,
                                                      env=dict(item.split("=", 1) for item in settings),
                                                      capture_output=True, timeout=20)
                            self.assertEqual(dump.returncode, 0, dump.stderr)
                            self.assertTrue(dump.stdout.startswith(b"--" if schema_only else b"PGDMP"))
                    self.assertNotIn("temporary file: path", log.read_text())
                    before = self.scratch_snapshot(verify)
                    with self.assertRaisesRegex(psycopg.errors.ConfigurationLimitExceeded,
                                                r"temp_file_limit \(0kB\)"):
                        conn.execute("SELECT md5(i::text) FROM generate_series(1, 600000) AS g(i) ORDER BY 1")
                    self.assertEqual(self.scratch_snapshot(verify), before)
                    sizes = re.findall(r'temporary file: path "[^"]+", size (\d+)', log.read_text())
                    self.assertTrue(sizes)
                    self.assertTrue(all(size == "0" for size in sizes))
                    self.assertFalse(list(live.glob("**/pgsql_tmp/*")))
                    check_source_settings(conn)
                    print("E24 source sort refused with temporary-file sizes", sizes,
                          "and unchanged verification scratch")
            finally:
                if server.poll() is None:
                    server.send_signal(signal.SIGINT)
                    server.wait(timeout=10)

    def check_oracle_refusals(self, conn, endpoint, pid):
        conn.execute("SET default_transaction_read_only = off")
        try:
            conn.execute("CREATE TABLE public.plan_left(id integer PRIMARY KEY)")
            conn.execute("CREATE TABLE public.no_key(id integer)")
            conn.execute("CREATE TABLE public.nullable_key(id integer UNIQUE)")
            conn.execute("CREATE TABLE public.expression_key(id integer NOT NULL)")
            conn.execute("CREATE UNIQUE INDEX expression_key_idx ON public.expression_key ((id + 1))")
            conn.execute("INSERT INTO public.plan_left SELECT generate_series(1, 1000)")
            conn.execute("INSERT INTO public.no_key SELECT generate_series(1, 1000)")
            with conn.transaction():
                for name in ("no_key", "nullable_key", "expression_key"):
                    with self.subTest(table=name), self.assertRaises(archive.UpmsError) as refused:
                        upgrade_source.ordered_rows(conn, "public", name)
                    self.assertEqual(refused.exception.fields["check"], "source_unique_key")
                conn.execute("SET LOCAL enable_mergejoin = off")
                conn.execute("SET LOCAL enable_nestloop = off")
                examples = (
                    ("SELECT id FROM public.no_key ORDER BY id", "Sort"),
                    ("SELECT a.id FROM public.plan_left a JOIN public.no_key b USING (id)", "Hash"),
                    ("SELECT id, id IN (SELECT id FROM public.no_key) FROM public.plan_left", "hashed SubPlan"),
                )
                for query, node in examples:
                    plan, = conn.execute("EXPLAIN (VERBOSE, FORMAT JSON) DECLARE fixture NO SCROLL CURSOR FOR "
                                         + query).fetchone()
                    self.assertIn(node, str(plan))
                    with self.subTest(node=node), self.assertRaises(archive.UpmsError) as refused:
                        upgrade_source.require_streaming(conn, sql.SQL(query))
                    self.assertEqual(refused.exception.fields["check"], "source_streaming_plan")
                with self.assertRaises(archive.UpmsError) as refused:
                    upgrade_source.require_streaming(conn, sql.SQL("SELECT id FROM public.no_key"), ordered=True)
                self.assertEqual(refused.exception.fields["check"], "source_index_order")
            conn.execute("CREATE DATABASE oracle_locale TEMPLATE template0 LOCALE 'C.UTF-8'")
            with psycopg.connect(make_conninfo(endpoint.conninfo(), dbname="oracle_locale")) as other:
                endpoint.require_session(other, pid)
                with self.assertRaises(archive.UpmsError) as refused:
                    upgrade_source.require_c_collation(other)
                self.assertEqual(refused.exception.fields["check"], "source_collation")
        finally:
            conn.execute("DROP DATABASE IF EXISTS oracle_locale")
            conn.execute("DROP TABLE IF EXISTS public.plan_left, public.no_key, public.nullable_key, public.expression_key")
            conn.execute("SET default_transaction_read_only = on")

    @staticmethod
    def scratch_snapshot(verify):
        return {name.relative_to(verify): (name.stat().st_size, name.stat().st_mtime_ns,
                sha256(name.read_bytes()).hexdigest() if name.is_file() else None)
                for name in verify.rglob("*")}

    def check_source_catalog_refusals(self, endpoint, admin):
        # Fixtures inject the operator settings. Admission only reads them.
        admin.execute("SET default_transaction_read_only = off")
        role = '"' + endpoint.account + '"'
        cases = (
            (f"ALTER ROLE {role} SET temp_file_limit = -1", f"ALTER ROLE {role} RESET temp_file_limit"),
            ("ALTER DATABASE postgres SET temp_file_limit = -1", "ALTER DATABASE postgres RESET temp_file_limit"),
            ("CREATE FUNCTION public.fixture_setting() RETURNS int LANGUAGE sql "
             "SET work_mem = '8MB' AS 'SELECT 1'", "DROP FUNCTION public.fixture_setting()"),
        )
        for setup, cleanup in cases:
            with self.subTest(setup=setup):
                admin.execute(setup)
                try:
                    def catalog():
                        return admin.execute(
                            "SELECT setconfig::text FROM pg_db_role_setting UNION ALL "
                            "SELECT proconfig::text FROM pg_proc WHERE proconfig IS NOT NULL "
                            "ORDER BY 1").fetchall()
                    before = catalog()
                    with psycopg.connect(endpoint.conninfo(), autocommit=True, connect_timeout=3) as conn:
                        check_source_settings(conn)
                        with self.assertRaisesRegex(locks.Held, "b3_source_catalog_settings_present"):
                            admit_source_catalog(conn)
                    self.assertEqual(catalog(), before)
                finally:
                    admin.execute(cleanup)
        admin.execute("SET default_transaction_read_only = on")


class ScratchFaultHost(FreshFixture, unittest.TestCase):
    """Run successor fault recording against a genuinely enrolled STUB ledger."""

    def setUp(self):
        from . import test_gateb_integration as integration

        host = self.host = integration.EnrolledHost()
        self.addCleanup(host.doCleanups)
        pg_bin = Path(sys.executable).parent
        fixture_parent = sys._upms_fixture_bound / "run"

        original_command = host.command

        def command(*options, **expectation):
            result = host.root / "fixture-command"

            def invoke():
                result.write_text(json.dumps(original_command(*options, **expectation)))

            self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(fork(invoke), 0)[1]), 0)
            try:
                return json.loads(result.read_text())
            finally:
                result.unlink()

        host.command = command
        with (patch.object(integration.owner_fixture, "FIXTURE_PARENT", fixture_parent),
              patch.dict(os.environ, {"UPMS_PG_BIN": str(pg_bin), "TMPDIR": str(fixture_parent)})):
            host.build_host()
            host.simulate_kernel()
            host.enroll()
            host.command()
        host.require_ordinary_hold()
        self.root = host.root
        self.before = host.read()
        self.owner_before = host.owner.snapshot_files()
        self.fixture = locks.Namespace(self.root, owner_uid=os.getuid(), owner_gid=os.getgid(),
                                       service_uid=os.getuid(), service_gid=os.getgid())
        self.fixture.mount_id = lambda _: 1
        self.fixture.provision()
        group = self.root / "upms-alloc"
        group.mkdir(mode=0o700)
        (group / "cgroup.events").write_text("populated 0\nfrozen 0\n")
        self.parent = launch_module.Parent(self.fixture)
        self.addCleanup(self.parent.close)
        scope_root = host.paths.mounts / "verify"
        host.capacity_counters.pop(scope_root)
        original_ioctl = fcntl.ioctl
        project_view = gateb_host._scope_statvfs
        self.enterContext(patch.object(gateb_host, "_scope_statvfs", side_effect=lambda quota, fd:
            os.fstatvfs(fd) if fd == quota.mount_fd else project_view(quota, fd)))

        def project(fd, request, *args):
            path = Path(os.readlink(f"/proc/self/fd/{fd}"))
            if request == FSGETXATTR and path.is_relative_to(scope_root):
                names = path.relative_to(scope_root).parts
                project_id = next((scope.project for scope in gateb_scratch.SCOPES["verify"]
                                   if names and scope.name == names[0]), 0)
                struct.pack_into("=IIIII", args[0], 0, PROJINHERIT if project_id else 0,
                                 0, 0, project_id, 0)
                return 0
            return original_ioctl(fd, request, *args)

        self.enterContext(patch.object(fcntl, "ioctl", side_effect=project))
        live = Pin(self.fixture, host.live)
        scratch_pin = Pin(self.fixture, scope_root)
        data = LivePgPin(live)
        for pin in (live, scratch_pin, data):
            self.addCleanup(pin.close)
        scopes = {}
        for scope in gateb_scratch.SCOPES["verify"]:
            pin = Pin.from_parent(scratch_pin, scope.name)
            self.addCleanup(pin.close)
            scopes[ROLE, scope.name] = pin
        source = FixtureEndpoint(role="live", data=data, scratch=scratch_pin, port=5417,
                                 database="postgres", scopes=scopes)
        anchor = FixtureEndpoint(role=ROLE, data=scratch_pin, scratch=scratch_pin, port=5461,
                                 database="postgres", anchor=True, scopes=scopes)
        verify = FixtureEndpoint(role=ROLE, data=scratch_pin, scratch=scratch_pin, port=5460,
                                 database="postgres", scopes=scopes)
        artifact = self.root / "artifact"
        artifact.write_bytes(b"\x7fELF fixture")
        artifact.chmod(0o555)
        digest = sha256(artifact.read_bytes()).hexdigest()
        children = set()

        def create(birth, _, pins, argv, env, receipt):
            def execute():
                os.fchdir(birth.cwd_fd)
                os.write(receipt, b"1")
                os.write(birth.pipes[1], b"fixture config\n")

            pid = fork(execute)
            children.add(pid)
            return pid

        self.inputs = dict(fixture=self.fixture, expected={artifact.name: digest}, parent=self.parent,
                           endpoint=self.root / "runtime.sock", instance=host.owner.read().enrollment[0],
                           source=source, verification=verify, anchor=anchor, boot="boot", attempt="1",
                           workload=SimpleNamespace(namespace=self.fixture, verify=lambda _: (artifact, digest)),
                           authorize=lambda _: True, backend=SimpleNamespace(fixture=self.fixture, create=create),
                           view=SimpleNamespace(fixture=self.fixture, child_matches=lambda pid, *_: pid in children))

    def run_helper(self, exercise, **overrides):
        inputs = {**self.inputs, **overrides}
        pid = fork(lambda: upgrade.run_e24_fixture(launch_inputs=inputs, accept_private=lambda: None,
                                                  capture=lambda wire, _: exercise(wire)))
        try:
            self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), 0)
            self.assertTrue(self.parent.empty())
            self.assertEqual(self.host.owner.snapshot_files(), self.owner_before)
            self.assertEqual(stat.S_IMODE(self.fixture.legacy.stat().st_mode), 0)
        finally:
            self.host.ledger.write_bytes(self.before.encode())

    def check_row(self, classification, scope, lines=()):
        rows = self.host.read()
        self.assertEqual(rows.policy, self.before.policy)
        self.assertEqual(rows.ledger.records[:-1], self.before.ledger.records)
        row = rows.ledger.records[-1]
        self.assertEqual((row.kind, row.attempt, row.previous, row.data),
                         ("scratch_fault", 1, self.before.ledger.tail, (classification, *scope, lines)))

    def check_hold(self, wire, reason):
        for operation in (lambda: wire.start_parser(wire.source), wire.require_healthy):
            with self.assertRaisesRegex(locks.Held, "^b3_helper_operation_held$"):
                operation()
        with self.assertRaisesRegex(locks.Held, f"^{reason}$") as repeated:
            with wire.write_phase(SELECTION_SCOPE):
                self.fail("write phase reached")
        self.assertTrue(repeated.exception.scratch_fault_recorded)
        with self.assertRaisesRegex(locks.Held, f"^{reason}$"):
            archive._restore_anchor(None, "", wire)
        with self.assertRaisesRegex(locks.Held, "b0d_lock_busy"):
            with locks.acquire(self.fixture, scope="lifecycle", actor="O", mode="exclusive"):
                self.fail("owner acquired the held lifecycle")

    def test_T14_enrolled_faults_reach_the_ledger_and_keep_the_fence(self):
        from upms.gateb_ledger import LedgerStore

        def observe(wire, defect):
            reason, classification, subject, refusal = defect
            scope = wire.source.scopes[SELECTION_SCOPE]
            create = os.mkdir
            root = gateb_host.physical_availability
            phase = "custody" if classification == "preflight_unproved" else SELECTION_SCOPE
            effect = (self.host.custody if phase == "custody" else scope.path) / "fixture-started"
            with wire.write_phase(phase):
                os.mkdir(effect, mode=0o700)
            effect.rmdir()
            wire.require_healthy()
            with ExitStack() as changed:
                if classification == "preflight_unproved":
                    changed.enter_context(patch.object(gateb_host, "physical_availability",
                        return_value=replace(root(wire.source.scratch.fd), blocks=0)))
                elif classification == "verified_mismatch":
                    tmp = wire.source.scopes[SOURCE_TMP].path
                    tmp.chmod(0o750)
                    changed.callback(tmp.chmod, 0o700)
                else:
                    code = errno.EDQUOT if classification == "qualification_failure" else errno.ENOSPC

                    def fail(path, *args, **kwargs):
                        if path == effect:
                            raise OSError(code, os.strerror(code))
                        return create(path, *args, **kwargs)

                    changed.enter_context(patch.object(os, "mkdir", side_effect=fail))
                with self.assertRaisesRegex(locks.Held, f"^{refusal}$") as caught:
                    with wire.write_phase(phase):
                        os.mkdir(effect, mode=0o700)
                self.assertFalse(effect.exists())
                self.assertTrue(caught.exception.scratch_fault_recorded)
                if classification == "verified_mismatch":
                    self.assertIsInstance(caught.exception, launch_module.ScratchMismatch)
            self.check_row(classification, subject)
            self.check_hold(wire, reason)
            self.check_row(classification, subject)
            wire.drain()

        preflight = workload_module.PREFLIGHT_UNPROVED
        mismatch = workload_module.BOUNDARY_MISMATCH
        quota, write_fault = workload_module.WRITER_QUOTA, workload_module.WRITE_FAULT
        for defect in ((preflight, "preflight_unproved", (), preflight),
                       (mismatch, "verified_mismatch", SOURCE_TMP, "b0d_pin_unproved"),
                       (quota, "qualification_failure", SELECTION_SCOPE, quota),
                       (write_fault, "write_fault", SELECTION_SCOPE, write_fault)):
            with self.subTest(classification=defect[1]):
                self.run_helper(lambda wire: observe(wire, defect))

        original_append = LedgerStore.compare_and_append

        def provision(wire, fail):
            wire.require_healthy()
            path = wire.source.scopes[SELECTION_SCOPE].path
            path.chmod(0o750)
            try:
                with self.assertRaisesRegex(launch_module.ScratchMismatch, f"^{mismatch}$") as caught:
                    wire._call("selection")
            finally:
                path.chmod(0o700)
            self.assertEqual(getattr(caught.exception, "__notes__", []),
                             ["b3_scratch_fault_record_unproved"] if fail else [])
            self.assertEqual(list(path.iterdir()), [])
            self.check_hold(wire, mismatch)
            if fail:
                self.assertEqual(self.host.read(), self.before)
            else:
                self.check_row("verified_mismatch", SELECTION_SCOPE)
            wire.drain()

        def append(store, expected, row, lease, **options):
            if row.kind == "scratch_fault":
                raise OSError(errno.ENOSPC, "fixture ledger append")
            return original_append(store, expected, row, lease, **options)

        self.run_helper(lambda wire: provision(wire, False))
        with patch.object(LedgerStore, "compare_and_append", append):
            self.run_helper(lambda wire: provision(wire, True))

    @unittest.skipUnless(os.environ.get("UPMS_B3_RELOCATABLE_PG") and os.environ.get("UPMS_B3_PATCHELF"),
                         "relocatable E24 build and patchelf not supplied")
    def test_T14_anchor_restore_records_after_real_stop_and_post_stop_sample(self):
        from upms.gateb_ledger import LedgerStore

        source, anchor = self.inputs["source"], self.inputs["anchor"]
        self.prefix = self.root / "postgres"
        self.source = Path(os.environ["UPMS_B3_RELOCATABLE_PG"])
        self.patch_elf = os.environ["UPMS_B3_PATCHELF"]
        WorkloadFixture.fixture_initializer_ownership(self)
        workload = WorkloadFixture.install_postgres(self)
        data = source.scopes[ANCHOR_SCOPE].path / workload_module.ANCHOR_DATA
        wal = data / "pg_wal"
        counter = capacity._unlinked_wal
        post_stop = capacity.AnchorPace.stopped_boundary
        original_append = LedgerStore.compare_and_append
        original_output = helper.child_output
        inject = self.root / "fixture-fault"
        sampled = self.root / "fixture-sampled"
        children = set()

        def create(birth, executable, pins, argv, assignments, receipt):
            def execute():
                os.fchdir(birth.cwd_fd)
                for fd, pipe in enumerate(birth.pipes):
                    os.dup2(pipe, fd)
                os.write(receipt, b"1")
                os.closerange(3, resource.getrlimit(resource.RLIMIT_NOFILE)[0])
                if executable.name == "pg_restore" and inject.exists() and inject.read_text() == "quota":
                    while os.read(0, 65536):
                        pass
                    os.write(2, b'pg_restore: error: COPY failed for table "fixture": ERROR:  '
                                b'could not write block 7 in file "base/5/42": Disk quota exceeded\n')
                    os._exit(1)
                os.execve(executable, argv, dict(item.split("=", 1) for item in assignments))

            pid = fork(execute)
            children.add(pid)
            return pid

        def inspect_sample(pace):
            self.assertFalse((data / "postmaster.pid").exists())
            try:
                post_stop(pace)
            finally:
                sampled.touch()

        def live_only(pid, path):
            self.assertTrue((data / "postmaster.pid").exists(), "stopped sample consulted a live process")
            return counter(pid, path)

        def append(store, expected, row, lease, **options):
            if row.kind == "scratch_fault":
                self.assertFalse((data / "postmaster.pid").exists())
                if row.data[0] == "qualification_failure":
                    self.assertTrue(sampled.exists())
            return original_append(store, expected, row, lease, **options)

        def output(child, source=None, **options):
            yield from original_output(child, source, **options)
            if source is not None and inject.exists() and inject.read_text() == "wal":
                for index in range(capacity.ANCHOR_STOP_WAL[1]):
                    (wal / f"fixture-charge-{index}").touch(mode=0o600)

        def exercise(wire, fault):
            with wire.start_anchor_init() as init:
                self.assertIn(b"Success", upgrade_capture._probe_output(init))
            with wire.start_postmaster(anchor) as server:
                try:
                    pid_file = data / "postmaster.pid"

                    def ready():
                        return pid_file.exists() and pid_file.read_bytes().splitlines()[-1].strip() == b"ready"

                    until(ready)
                    with wire.connect(anchor) as conn:
                        conn.execute("CREATE TABLE public.fixture_t14 (id integer PRIMARY KEY, value text)")
                        conn.execute("INSERT INTO public.fixture_t14 SELECT i, repeat(md5(i::text), 16)"
                                     " FROM generate_series(1, 84000) AS g(i)")
                        args = (self.prefix / "bin/pg_dump", "--data-only", "--schema=public", "-Fc",
                                "--compress=none", "--dbname", conn.info.dsn)
                        image = subprocess.check_output(args, timeout=40)
                        conn.execute("TRUNCATE public.fixture_t14")
                        empty = subprocess.check_output(args, timeout=40)
                    self.assertGreaterEqual(len(image), 40 * capacity.MIB)
                    print(f"E24 T14 native restore dump bytes={len(image)}", flush=True)
                    migration = migrate.MIGRATIONS[0]
                    parts = {"db/tenant.dump": image, "db/canonical.dump": empty}
                    selected = SimpleNamespace(
                        manifest={"schema": [(migration.version, migration.digest())],
                                  "parts": {name: sha256(raw).hexdigest() for name, raw in parts.items()}},
                        open_part=lambda name: BytesIO(parts[name]))
                    with (patch.object(migrate, "migrate_connection"),
                          patch.object(archive, "check_test_restore", return_value={"ok": True}),
                          patch.object(helper, "child_output", output),
                          patch.object(capacity, "_unlinked_wal", live_only),
                          patch.object(capacity.AnchorPace, "stopped_boundary", inspect_sample)):
                        if fault:
                            inject.write_text(fault)
                            error_type = locks.Held if fault == "wal" else archive.UpmsError
                            with self.assertRaises(error_type) as caught:
                                archive._restore_anchor(selected, anchor.conninfo(), wire)
                            if fault == "wal":
                                self.assertEqual(str(caught.exception), "b3_anchor_wal_peak_exceeded")
                                self.assertIn("later scratch fault: b3_anchor_wal_stop_exceeded", caught.exception.__notes__)
                            else:
                                self.assertEqual(caught.exception.fields["part"], "db/tenant.dump")
                                self.assertEqual(caught.exception.__notes__, [workload_module.WRITER_QUOTA])
                        else:
                            self.assertTrue(archive._restore_anchor(selected, anchor.conninfo(), wire)["ok"])
                    if fault:
                        self.assertEqual(server.poll(), 0)
                        self.assertFalse(pid_file.exists())
                        self.assertEqual((wal / "fixture-charge-0").is_file(), fault == "wal")
                        lines = (107,) if fault == "wal" else (106, 107, 108)
                        self.check_row("qualification_failure", ANCHOR_SCOPE, lines)
                        self.check_hold(wire, str(caught.exception) if fault == "wal" else workload_module.WRITER_QUOTA)
                        self.check_row("qualification_failure", ANCHOR_SCOPE, lines)
                    else:
                        with wire.connect(anchor) as conn:
                            self.assertEqual(conn.execute("SELECT count(*) FROM public.fixture_t14").fetchone(), (84000,))
                        self.assertEqual(self.host.read(), self.before)
                finally:
                    if server.poll() is None:
                        server.stop()
                        server.wait(10)
            wire.drain()

        def received_socket(wire):
            with wire.start_anchor_init() as init:
                self.assertIn(b"Success", upgrade_capture._probe_output(init))
            join = wire._joined_child
            path = source.scopes[SOURCE_SOCKETS].path / anchor.socket_name

            def changed(endpoint, role, fd, stack):
                pid_file = data / "postmaster.pid"
                until(lambda: pid_file.exists() and pid_file.read_bytes().splitlines()[-1].strip() == b"ready")
                path.chmod(0o750)
                return join(endpoint, role, fd, stack)

            with patch.object(wire, "_joined_child", side_effect=changed):
                with self.assertRaisesRegex(launch_module.ScratchMismatch, "^b0d_pin_unproved$") as caught:
                    wire.start_postmaster(anchor)
            self.assertEqual(caught.exception.__notes__, [workload_module.BOUNDARY_MISMATCH])
            self.assertIsNone(anchor.socket_pin)
            self.check_row("verified_mismatch", SOURCE_SOCKETS)
            path.chmod(0o700)
            wire.drain()

        launch_inputs = dict(workload=workload, backend=SimpleNamespace(fixture=self.fixture, create=create),
                             view=SimpleNamespace(fixture=self.fixture, child_matches=lambda pid, *_: pid in children))
        with patch.object(LedgerStore, "compare_and_append", append):
            self.run_helper(lambda wire: exercise(wire, False), **launch_inputs)
            shutil.rmtree(data)
            shutil.rmtree(source.scopes[SOURCE_SOCKETS].path / anchor.socket_name)
            self.run_helper(received_socket, **launch_inputs)
            shutil.rmtree(data)
            shutil.rmtree(source.scopes[SOURCE_SOCKETS].path / anchor.socket_name)
            self.run_helper(lambda wire: exercise(wire, "quota"), **launch_inputs)
            self.assertTrue(sampled.is_file())
            sampled.unlink()
            shutil.rmtree(data)
            shutil.rmtree(source.scopes[SOURCE_SOCKETS].path / anchor.socket_name)
            self.run_helper(lambda wire: exercise(wire, "wal"), **launch_inputs)

    def test_T14_selection_boundary_and_received_folder_record_the_mismatch(self):
        path = self.inputs["source"].scopes[SELECTION_SCOPE].path
        selection = path / workload_module.ARCHIVE_SELECTION
        original_join = helper.LaunchHelper._joined_child

        def validate(wire):
            return archive.validate("fixture", None, selection, pg_bin="", maximum_decompressed_bytes=1,
                                    maximum_members=1, launcher=wire)

        def control(wire):
            self.assertEqual(validate(wire), "validated")
            self.assertEqual(self.host.read(), self.before)
            wire.drain()

        def observe(wire, when):
            if when == "validate":
                path.chmod(0o750)
            try:
                with (patch.object(archive, "_validate", side_effect=AssertionError("selection writer admitted")),
                      self.assertRaisesRegex(launch_module.ScratchMismatch, "^b0d_pin_unproved$")):
                    validate(wire)
                self.assertIsNone(wire.selection_fd)
                self.assertEqual(selection.exists(), when == "received")
                self.check_row("verified_mismatch", SELECTION_SCOPE)
            finally:
                path.chmod(0o700)
                if selection.exists():
                    selection.chmod(0o700)
            wire.drain()

        def substitute(endpoint, role, fd, stack):
            # A valid folder was sent. Change one attribute before its adoption.
            selection.chmod(0o750)
            return original_join(endpoint, role, fd, stack)

        with patch.object(archive, "_validate", return_value="validated"):
            self.run_helper(control)
            selection.rmdir()
            self.run_helper(lambda wire: observe(wire, "validate"))
            with patch.object(helper.LaunchHelper, "_joined_child", staticmethod(substitute)):
                self.run_helper(lambda wire: observe(wire, "received"))

    def test_T14_anchor_records_address_connect_and_stop_sample_mismatches(self):
        from upms.gateb_ledger import LedgerStore

        anchor = self.inputs["anchor"]
        socket_scope = anchor.scopes[SOURCE_SOCKETS].path
        socket_path = socket_scope / anchor.socket_name
        anchor_scope = anchor.scopes[ANCHOR_SCOPE].path
        selection = anchor.scopes[SELECTION_SCOPE].path / workload_module.ARCHIVE_SELECTION
        stopped = self.root / "fixture-stopped"
        timeout = locks.Held("fixture_restore_timeout")
        original_append = LedgerStore.compare_and_append

        def append(store, expected, row, lease, **options):
            self.assertTrue(stopped.is_file(), "record preceded the cluster stop")
            return original_append(store, expected, row, lease, **options)

        def exercise(wire, fault):
            anchor._create_socket()
            try:
                dsn = anchor.conninfo()
                wire.prepare_selection()
                selected = SimpleNamespace(_selection_launcher=wire, _selection_fd=wire.selection_fd)
                wire._postmasters[anchor] = os.getpid()
                connection = MagicMock()

                def connect(endpoint):
                    if fault == "connect":
                        socket_path.chmod(0o750)
                        anchor.conninfo()
                    return connection

                def stop(_):
                    stopped.touch()

                def sample(pace):
                    if pace.stop_tail and fault == "sample":
                        anchor_scope.chmod(0o750)
                    anchor.scope_pin(ANCHOR_SCOPE)

                report = Mock(return_value={"ok": True})
                if fault in {"timeout", "sample"}:
                    report.side_effect = timeout
                with (patch.object(anchor, "connect", side_effect=connect),
                      patch.object(helper, "check_capacity_settings"),
                      patch.object(archive, "_restore_migrations", return_value=()),
                      patch.object(migrate, "migrate_connection"),
                      patch.object(wire, "start_anchor_restore", return_value=nullcontext(
                          SimpleNamespace(wait=lambda **_: 0, input_closed_early=False))),
                      patch.object(archive, "_PartStream", return_value=Mock()),
                      patch.object(helper, "child_output", return_value=()),
                      patch.object(archive, "check_test_restore", report),
                      patch.object(capacity.AnchorPace, "__enter__", lambda pace: pace),
                      patch.object(capacity.AnchorPace, "boundary", lambda pace: pace._sample()),
                      patch.object(capacity.AnchorPace, "_sample", sample),
                      patch.object(wire, "_stop_failed_postmaster", side_effect=stop)):
                    selected.manifest = {"parts": dict.fromkeys(("db/tenant.dump", "db/canonical.dump"), "fixture")}
                    selected.open_part = lambda _: BytesIO(b"fixture")
                    if fault is None:
                        self.assertTrue(archive.test_restore(selected, scratch_conninfo=dsn, pg_bin="", launcher=wire)["ok"])
                        self.assertFalse(stopped.exists())
                    else:
                        if fault == "wrong-address":
                            dsn += " port=1"
                        if fault in {"scope-address", "child-address"}:
                            (socket_scope if fault == "scope-address" else socket_path).chmod(0o750)
                        error = (archive.UpmsError if fault == "wrong-address" else
                                 locks.Held if fault in {"timeout", "sample"} else launch_module.ScratchMismatch)
                        with self.assertRaises(error):
                            archive.test_restore(selected, scratch_conninfo=dsn, pg_bin="", launcher=wire)
                        self.assertTrue(stopped.exists())
                self.assertIsNone(wire._cluster_phase)
                if fault in {None, "timeout", "wrong-address"}:
                    self.assertEqual(self.host.read(), self.before)
                else:
                    self.check_row("verified_mismatch", ANCHOR_SCOPE if fault == "sample" else SOURCE_SOCKETS)
                    anchor_scope.chmod(0o700)
                    socket_scope.chmod(0o700)
                    socket_path.chmod(0o700)
                    self.check_hold(wire, workload_module.BOUNDARY_MISMATCH)
            finally:
                anchor.socket_pin.close()
                shutil.rmtree(socket_path)
                selection.rmdir()
                stopped.unlink(missing_ok=True)
            wire.drain()

        with patch.object(LedgerStore, "compare_and_append", append):
            for fault in (None, "wrong-address", "scope-address", "child-address", "connect", "timeout", "sample"):
                with self.subTest(fault=fault):
                    self.run_helper(lambda wire: exercise(wire, fault))

    def test_T14_wal_attribution_uses_the_full_stopped_limit(self):
        anchor = self.inputs["anchor"]
        primary = "fixture_anchor_timeout"

        def exercise(wire, first, later):
            wire._postmasters[anchor] = os.getpid()
            ordered = []
            phase_error = None
            interrupt = KeyboardInterrupt()
            stop_postmaster = wire._stop_failed_postmaster

            def restore(_):
                if first is not None:
                    raise locks.Held(first)
                return nullcontext(Mock())

            def sample(pace, *, stopped=False):
                if pace.stop_tail:
                    ordered.append("sample")
                    blocks, inodes = capacity.ANCHOR_STOP_WAL
                    over = later == "wal-after" if stopped else later in {"wal", "socket-wal"}
                    pace.check_wal_charge(blocks + 4096 * int(over), inodes)

            def stop(_):
                ordered.append("stop")
                if later == "stop":
                    raise locks.Held("fixture_stop_failed")
                if later == "interrupt":
                    with (patch.object(wire, "_call", side_effect=(b"live", b"live")),
                          patch.object(helper.time, "sleep", side_effect=interrupt)):
                        return stop_postmaster(anchor)
                if later in {"quota", "socket-wal"}:
                    wire._postmaster_children[anchor] = SimpleNamespace(
                        postgres_space=(errno.EDQUOT, later == "socket-wal"))

            with (patch.object(anchor, "conninfo", return_value="fixture"),
                  patch.object(wire, "connect", side_effect=restore),
                  patch.object(wire, "_stop_failed_postmaster", side_effect=stop),
                  patch.object(wire, "record_cluster_fault", wraps=wire.record_cluster_fault) as record,
                  patch.object(archive, "_restore_migrations", return_value=()),
                  patch.object(migrate, "migrate_connection"),
                  patch.object(capacity.AnchorPace, "_sample", sample),
                  patch.object(archive, "check_test_restore", return_value={"ok": True})):
                selected = SimpleNamespace()
                if first is None:
                    with wire.write_phase(ANCHOR_SCOPE):
                        with wire.connect(anchor):
                            pass
                    self.assertFalse(ordered)
                else:
                    with self.assertRaisesRegex(locks.Held, f"^{first}$") as caught:
                        archive._restore_anchor(selected, "fixture", wire)
                    phase_error = caught.exception
                    self.assertEqual(ordered[:2], ["sample", "stop"])
            reason = {"wal": "b3_anchor_wal_stop_exceeded", "wal-after": "b3_anchor_wal_stop_exceeded",
                      "stop": helper._FAILED_STOP, "interrupt": helper._FAILED_STOP,
                      "quota": workload_module.WRITER_QUOTA}.get(later)
            if first == workload_module.PREFLIGHT_UNPROVED:
                self.check_row("preflight_unproved", ANCHOR_SCOPE)
                if reason is not None:
                    self.assertIn(f"later scratch fault: {reason}", phase_error.__notes__)
            elif first == workload_module.WRITER_QUOTA:
                lines = (107,) if later in {"wal", "wal-after"} else (106, 107, 108)
                self.check_row("qualification_failure", ANCHOR_SCOPE, lines)
                if later == "interrupt":
                    failed_stop, = record.call_args.kwargs["stop_faults"]
                    self.assertEqual(str(failed_stop), helper._FAILED_STOP)
                    self.assertIs(failed_stop.__cause__, interrupt)
                    self.assertIn("PostgreSQL stop wait interrupted (KeyboardInterrupt)", phase_error.__notes__)
                    self.assertNotIn(anchor, wire._stopped_postmasters)
                self.check_hold(wire, first)
            elif later == "socket-wal":
                self.check_row("qualification_failure", SOURCE_SOCKETS)
            elif reason is None:
                self.assertEqual(self.host.read(), self.before)
            else:
                lines = (107,) if later in {"wal", "wal-after"} else (106, 107, 108)
                self.check_row("qualification_failure", ANCHOR_SCOPE, lines)
                self.assertIn(reason, phase_error.__notes__)
            wire.drain()

        for first, later in ((None, None), (primary, None), (primary, "wal"), (primary, "wal-after"),
                             (primary, "stop"), (primary, "socket-wal"), (workload_module.WRITER_QUOTA, None),
                             (workload_module.WRITER_QUOTA, "wal"), (workload_module.WRITER_QUOTA, "wal-after"),
                             (workload_module.WRITER_QUOTA, "interrupt"),
                             (workload_module.PREFLIGHT_UNPROVED, None),
                             (workload_module.PREFLIGHT_UNPROVED, "wal"),
                             (workload_module.PREFLIGHT_UNPROVED, "stop"),
                             (workload_module.PREFLIGHT_UNPROVED, "quota")):
            with self.subTest(first=first, later=later):
                self.run_helper(lambda wire: exercise(wire, first, later))

    def test_T14_stopped_control_refuses_without_displacing_the_first_ledger_row(self):
        anchor = self.inputs["anchor"]
        tmp = anchor.scopes[SOURCE_TMP].path
        launch = helper._Producer.launch
        record = helper._Producer.record_fault
        mismatch = workload_module.BOUNDARY_MISMATCH
        quota = workload_module.WRITER_QUOTA
        control = (b"Database cluster state: shut down\nDatabase system identifier: 77\n"
                   b"Database block size: 8192\nBytes per WAL segment: 16777216\nData page checksum version: 0\n")

        def checked(producer, operation, value, channel):
            if operation not in {"anchor-clean-after", "verify-clean-after", "source-clean-before"}:
                return launch(producer, operation, value, channel)
            producer.endpoints["source"].scope_pin(SOURCE_TMP)
            with ExitStack() as pipes:
                def pipe():
                    pair = os.pipe()
                    for fd in pair:
                        pipes.callback(os.close, fd)
                    return pair
                stdin, supply = pipe()
                output, stdout = pipe()
                notices, stderr = pipe()
                os.write(stdout, control)
                helper._send(channel, b"1", (supply, output, notices))
            producer.children[operation] = (1, 0)

        def first_only(producer, *args):
            self.assertIsNone(producer.fault, "helper tried to record a later fault")
            return record(producer, *args)

        def exercise(wire, role, changed, first):
            endpoint = anchor if role == "anchor" else wire.verification
            wire.stopped_ids[role] = "77"
            wire._postmasters[endpoint] = os.getpid()
            error = locks.Held(first)

            def stop(_):
                if changed:
                    tmp.chmod(0o750)
                try:
                    self.assertEqual(wire.read_stopped(endpoint, after=True), "77")
                except launch_module.ScratchMismatch as refusal:
                    self.assertEqual(refusal.scratch_scope, SOURCE_TMP)
                    self.assertEqual(self.host.read(), self.before)
                    raise
                return True

            try:
                with (patch.object(anchor, "conninfo", return_value="fixture"),
                      patch.object(archive, "_restore_migrations", return_value=()),
                      patch.object(capacity.AnchorPace, "_sample"),
                      patch.object(wire, "_stop_failed_postmaster", side_effect=stop),
                      patch.object(wire, "connect", side_effect=error),
                      patch.object(wire, "_create_verifier_stage", side_effect=error),
                      self.assertRaisesRegex(locks.Held, f"^{first}$") as caught):
                    if role == "anchor":
                        archive._restore_anchor(None, "fixture", wire)
                    else:
                        wire.create_verifier_stage()
                self.assertIs(caught.exception, error)
                if first == quota:
                    lines = (106, 107, 108) if role == "anchor" else (109, 110, 111)
                    self.check_row("qualification_failure", endpoint.data_scope, lines)
                    if changed:
                        self.assertIn(f"later scratch fault: {mismatch}", error.__notes__)
                        with self.assertRaisesRegex(launch_module.ScratchMismatch, f"^{mismatch}$") as later:
                            wire._call("source-clean-before")
                        self.assertIn(f"later scratch fault: {mismatch}", later.exception.__notes__)
                        self.assertNotIn("b3_scratch_fault_record_unproved", later.exception.__notes__)
                    self.assertEqual(wire._fault, quota)
                else:
                    self.check_row("verified_mismatch", SOURCE_TMP)
            finally:
                tmp.chmod(0o700)
            wire.drain()

        with (patch.object(helper._Producer, "launch", checked),
              patch.object(helper._Producer, "record_fault", first_only)):
            cases = (("anchor", False, quota), ("anchor", True, quota),
                     ("anchor", True, "fixture"), ("verify", True, quota))
            for role, changed, first in cases:
                with self.subTest(role=role, changed=changed, first=first):
                    self.run_helper(lambda wire: exercise(wire, role, changed, first))

    def test_T14_producer_records_the_scope_named_by_its_preflight(self):
        tmp = self.inputs["source"].scopes[SOURCE_TMP].path
        reason = workload_module.BOUNDARY_MISMATCH

        def exercise(wire, changed):
            if changed:
                tmp.chmod(0o750)
                try:
                    with self.assertRaisesRegex(launch_module.ScratchMismatch, f"^{reason}$"):
                        wire._call("selection")
                    self.check_row("verified_mismatch", SOURCE_TMP)
                finally:
                    tmp.chmod(0o700)
            else:
                path = wire.prepare_selection()
                self.assertTrue(path.is_dir())
                self.assertEqual(self.host.read(), self.before)
                path.rmdir()
            wire.drain()

        self.run_helper(lambda wire: exercise(wire, False))
        self.run_helper(lambda wire: exercise(wire, True))

    def test_T14_second_wire_fault_is_refused_and_fault_without_scope_is_limited(self):
        def exercise(wire):
            with wire.write_phase(SELECTION_SCOPE):
                pass
            reason = workload_module.WRITER_QUOTA
            with self.assertRaisesRegex(locks.Held, "^b3_helper_request_unproved$"):
                wire._call("fault", f"{reason}/")
            self.assertEqual(self.host.read(), self.before)
            wire._call("fault", f"{reason}/scope-selection")
            self.check_row("qualification_failure", SELECTION_SCOPE)
            with self.assertRaisesRegex(locks.Held, "^b3_helper_operation_held$"):
                wire._call("fault", f"{reason}/scope-selection")
            self.check_row("qualification_failure", SELECTION_SCOPE)
            wire.drain()

        self.run_helper(exercise)

    def test_T14_temp_limit_is_recorded_only_for_scratch_clusters(self):
        quota = workload_module.WRITER_QUOTA

        def exercise(wire, name, code, *, wal_overrun=False):
            endpoint = getattr(wire, name)
            result = Mock()
            fields = psycopg.pq.DiagnosticField
            result.error_field.side_effect = {
                fields.SQLSTATE: code,
                fields.MESSAGE_PRIMARY: b"temporary file size exceeds temp_file_limit (8192kB)",
            }.get
            error = psycopg.errors.error_from_result(result)
            stop_faults = (locks.Held("b3_anchor_wal_stop_exceeded"),) if wal_overrun else ()
            wire.record_cluster_fault(endpoint, error, stop_faults=stop_faults)
            line = {"anchor": 108, "verification": 111}.get(name)
            if line and code == b"53400":
                self.check_row("qualification_failure", endpoint.data_scope, (line,))
                self.check_hold(wire, quota)
            else:
                self.assertEqual(self.host.read(), self.before)
            wire.drain()

        for name in ("source", "anchor", "verification"):
            for code in (b"P0001", b"53400"):
                with self.subTest(endpoint=name, code=code):
                    self.run_helper(lambda wire: exercise(wire, name, code))
        self.run_helper(lambda wire: exercise(wire, "anchor", b"53400", wal_overrun=True))

    def test_T14_fault_binding_requires_the_head_and_external_filesystem(self):
        from upms import gateb_adapter, gateb_owner_records

        def observe(wire, expected):
            with wire.write_phase(SELECTION_SCOPE):
                pass
            with self.assertRaisesRegex(locks.Held, f"^{workload_module.WRITER_QUOTA}$") as caught:
                with wire.write_phase(SELECTION_SCOPE):
                    raise OSError(errno.EDQUOT, "fixture write")
            self.assertEqual(caught.exception.__notes__,
                             [workload_module.WRITER_QUOTA] +
                             ([] if expected else ["b3_scratch_fault_record_unproved"]))
            if expected:
                self.check_row("qualification_failure", SELECTION_SCOPE)
            else:
                self.assertEqual(self.host.read(), self.before)
            wire.drain()

        self.run_helper(lambda wire: observe(wire, True))
        self.run_helper(lambda wire: observe(wire, False), attempt="2")
        read_owner = gateb_owner_records.read_owner_records

        def different_instance(lifecycle):
            return replace(read_owner(lifecycle), instance=new_id())

        def inactive(lifecycle):
            owner = read_owner(lifecycle)
            return replace(owner, manifest=replace(owner.manifest, enrollment=(*owner.manifest.enrollment[:-1], "terminal")))

        for view in (different_instance, inactive):
            with patch.object(gateb_owner_records, "read_owner_records", side_effect=view):
                self.run_helper(lambda wire: observe(wire, False))
        with patch.object(gateb_adapter, "_different_filesystems", return_value=False):
            self.run_helper(lambda wire: observe(wire, False))
        prepared = self.before
        selected = gateb_protocol._record("selected", 1, (), prepared.ledger.tail)
        self.before = replace(prepared, ledger=gateb_protocol.Ledger(
            (*prepared.ledger.records, selected), selected.digest))
        self.host.ledger.write_bytes(self.before.encode())
        self.run_helper(lambda wire: observe(wire, False))

    def test_T14_verifier_phase_defers_the_record_to_its_stop_handler(self):
        from upms.gateb_ledger import LedgerStore

        stop = self.root / "fixture-stop"
        original_append = LedgerStore.compare_and_append

        def append(store, expected, row, lease, **options):
            self.assertTrue(stop.exists(), "verifier record preceded stop")
            return original_append(store, expected, row, lease, **options)

        def observe(wire):
            wire._postmasters[wire.verification] = os.getpid()
            stopped = Mock(side_effect=lambda _: stop.touch())
            stage = Mock()
            with (patch.object(wire, "_create_verifier_stage", stage),
                  patch.object(wire, "_stop_failed_postmaster", stopped)):
                wire.create_verifier_stage()
                self.assertEqual(self.host.read(), self.before)
                stopped.assert_not_called()
                stage.side_effect = locks.Held(workload_module.PREFLIGHT_UNPROVED)
                with self.assertRaisesRegex(locks.Held, "^b3_scratch_capacity_unproved$"):
                    wire.create_verifier_stage()
                stopped.assert_called_once_with(wire.verification)
            self.check_row("preflight_unproved", VERIFIER_SCOPE)
            wire.drain()

        with patch.object(LedgerStore, "compare_and_append", append):
            self.run_helper(observe)
