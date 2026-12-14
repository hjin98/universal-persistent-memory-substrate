"""The S-9 write tap's parser (tests/write_tap.py) on strace 5.16 lines, F-S16CM2-01 and -02.

Each case is a line sequence in the format the tap's flags produce (``-f -q -v -Y -xx -yy``), including
the forms a kill leaves: ``= ?`` for a decoded write whose return was not observed, ``(DELAYED)`` on an
injected exit delay, a bare ``????(`` entry stop, and lifecycle lines for task boundaries. ``scan``
gives a line without a ``-Y`` command name the command ``python3``; the tap itself rejects such a line.

The ``pwritev`` and ``pwritev2`` lines follow strace 5.16's src/io.c ``do_pwritev`` (iovcnt with
PRINT_VAL_U, the offset with ``print_lld_from_low_high_val``, pwritev2's flags with ``printflags`` over
``rwf_flags``) and src/util.c ``print_array_ex`` (``NULL`` for a null array, ``[]`` for an empty one),
read from the v5.16 tag's sources; they are constructed from that source, not captured from a live run.
"""
import re
import unittest
from unittest import mock

from tests import write_tap

MARK = b"SyntheticTapUnitMarker"
IDENT = b"r7wq2generatedrevisionid"
# A public revision handle's shape (upms.ids: 26 lower-case base32 characters).
REVISION = b"r7wq2generatedrevisionidzz"
TYPED = (("revision",),)      # the vector fixture's declared registrations
TRUSTED = "10"                # the traced command's PID in these lines (``registration`` writes as it)


def hx(data):
    return "".join(f"\\x{b:02x}" for b in data)


def fd(path="/tmp/upmspg1/base/1"):
    return f"3<{hx(path.encode())}>"


def null_fd():
    return f"{fd('/dev/null')[:-1]}<char 1:3>>"


def py(pid):
    return f"{pid}<{hx(b'python3')}>"


def registration(pid=10, ident=IDENT, path=None, comm=b"python3", ret=None):
    data = write_tap.REGISTER + ident
    where = null_fd() if path is None else path
    return f'{pid}<{hx(comm)}> write({where}, "{hx(data)}", {len(data)}) = {len(data) if ret is None else ret}'


def write(pid, data, ret=None, path="/tmp/upmspg1/base/1", size=None):
    head = f'{pid} write({fd(path)}, "{hx(data)}", {len(data) if size is None else size}'
    return head + (" <unfinished ...>" if ret is None else f") = {ret}")


def pg(pid=9):
    return f"{pid}<{hx(b'postgres')}>"


def lock(datadir="/tmp/upmspg1/d", pid=9):
    """A postgres process writing its data directory's lock file, which marks that directory as cluster storage."""
    return f'{pg(pid)} write({fd(datadir + "/postmaster.pid")}, "{hx(b"4242")}", 4) = 4'


def scan(*lines, registrations=None, trusted=TRUSTED):
    s = write_tap.Scan((MARK,), registrations, trusted)
    for line in lines:
        s.feed(re.sub(r"^(\d+) ", lambda m: py(m[1]) + " ", line))
    return s.finish(), s.failed()


class Parser(unittest.TestCase):
    def test_completed_write_with_marker_is_a_hit(self):
        c, failed = scan(write(9, b"a " + MARK, ret=24))
        self.assertEqual((c["writes"], c["marker_hits"]), (1, 1))
        self.assertTrue(failed)

    def test_clean_completed_write_passes(self):
        c, failed = scan(write(9, b"nothing here", ret=12), "9 +++ exited with 0 +++")
        self.assertEqual((c["writes"], c["marker_hits"], c["unresolved_interruptions"]), (1, 0, 0))
        self.assertFalse(failed)

    def test_unknown_return_is_scanned_not_skipped(self):
        # F-S16CM2-01's false pass: the earlier parser's numeric-only return pattern dropped this line.
        c, failed = scan(write(13, MARK, ret="?"), "13 +++ killed by SIGKILL +++")
        self.assertEqual((c["unknown_returns"], c["marker_hits"]), (1, 1))
        self.assertTrue(failed)

    def test_resumed_unknown_return_after_interleaving_is_scanned(self):
        c, failed = scan(write(13, MARK), write(14, b"other", ret=5), "13 <... write resumed>) = ?",
                         "13 +++ killed by SIGKILL +++")
        self.assertEqual((c["unknown_returns"], c["marker_hits"], c["unmatched_resumes"]), (1, 1, 0))
        self.assertTrue(failed)

    def test_delayed_exit_annotation_is_a_count(self):
        c, failed = scan(write(17, b"plain", ret="5 (DELAYED)"), "17 +++ killed by SIGKILL +++")
        self.assertEqual((c["writes"], c["unrecognized_lines"]), (1, 0))
        self.assertFalse(failed)

    def test_error_return_is_still_scanned(self):
        c, _ = scan(write(9, MARK, ret="-1 ENOSPC (No space left on device)"))
        self.assertEqual((c["error_returns"], c["marker_hits"]), (1, 1))

    def test_unfinished_file_write_at_a_kill_is_scanned(self):
        c, failed = scan(write(9, MARK), "9 +++ killed by SIGKILL +++")
        self.assertEqual((c["interrupted_file_inputs_scanned"], c["marker_hits"]), (1, 1))
        self.assertTrue(failed)

    def test_unfinished_file_write_at_end_of_trace_is_scanned(self):
        c, _ = scan(write(9, b"clean bytes"))
        self.assertEqual((c["interrupted_file_inputs_scanned"], c["unresolved_interruptions"]), (1, 0))

    def test_unfinished_pipe_write_is_counted_as_nonfile(self):
        c, failed = scan(f'9 write(1<pipe:[123]>, "{hx(b"x")}", 1 <unfinished ...>', "9 +++ killed by SIGKILL +++")
        self.assertEqual(c["nonfile_interruptions"], 1)
        self.assertFalse(failed)

    def test_bare_entry_then_sigkill_is_killed_at_entry(self):
        c, failed = scan("9 ????( <unfinished ...>", "9 +++ killed by SIGKILL +++")
        self.assertEqual((c["killed_at_entry"], c["unresolved_interruptions"]), (1, 0))
        self.assertFalse(failed)

    def test_bare_entry_then_normal_exit_is_unresolved(self):
        c, failed = scan("9 ????( <unfinished ...>", "9 +++ exited with 0 +++")
        self.assertEqual((c["killed_at_entry"], c["unresolved_interruptions"]), (0, 1))
        self.assertTrue(failed)

    def test_a_reused_pid_cannot_credit_an_earlier_tasks_entry(self):
        # The first task's bare entry ends at its exit line; a later task with the same PID killed by
        # SIGKILL must not turn it into killed_at_entry.
        c, failed = scan("9 ????( <unfinished ...>", "9 +++ exited with 0 +++",
                         write(9, b"new task", ret=8), "9 +++ killed by SIGKILL +++")
        self.assertEqual((c["killed_at_entry"], c["unresolved_interruptions"]), (0, 1))
        self.assertTrue(failed)

    def test_each_unresolved_interruption_is_sampled_with_a_fixed_reason(self):
        s = write_tap.Scan((MARK,), None)
        for line in ("9 ????( <unfinished ...>", "9 +++ exited with 0 +++",
                     "10 ????( <unfinished ...>", "10 +++ killed by SIGTERM +++", "11 ????( <unfinished ...>"):
            s.feed(re.sub(r"^(\d+) ", lambda m: py(m[1]) + " ", line))
        c = s.finish()
        self.assertEqual(c["unresolved_interruptions"], 3)
        self.assertEqual(sorted(r for r, _l in s.samples),
                         ["interrupted entry, end SIGTERM", "interrupted entry, end exited",
                          "interrupted entry, end trace end"])

    def test_bare_entry_at_end_of_trace_is_unresolved(self):
        c, failed = scan("9 ????( <unfinished ...>")
        self.assertEqual(c["unresolved_interruptions"], 1)
        self.assertTrue(failed)

    def test_bare_entry_resumed_is_unresolved(self):
        c, failed = scan("9 ????( <unfinished ...>", "9 <... ???? resumed>) = ?")
        self.assertTrue(failed)
        self.assertEqual(c["killed_at_entry"], 0)

    def test_unfamiliar_kill_spelling_fails(self):
        c, failed = scan("9 ????( <unfinished ...>", "9 +++ killed with SIGKILL +++")
        self.assertEqual((c["killed_at_entry"], c["unresolved_interruptions"], c["unrecognized_lines"]), (0, 1, 1))
        self.assertTrue(failed)

    def test_unmatched_resume_fails(self):
        c, failed = scan("9 <... write resumed>) = 5")
        self.assertEqual(c["unmatched_resumes"], 1)
        self.assertTrue(failed)

    def test_second_unfinished_call_on_one_task_fails(self):
        c, failed = scan(write(9, b"one"), write(9, b"two"))
        self.assertGreaterEqual(c["unresolved_interruptions"], 1)
        self.assertTrue(failed)

    def test_truncated_string_is_incomplete(self):
        line = f'9 write({fd()}, "{hx(b"abc")}"..., 100) = 100'
        c, failed = scan(line)
        self.assertEqual(c["incomplete_buffers"], 1)
        self.assertTrue(failed)

    def test_writev_marker_across_iovecs_and_abbreviated_array(self):
        half = len(MARK) // 2
        line = (f'9 writev({fd()}, [{{iov_base="{hx(MARK[:half])}", iov_len={half}}}, '
                f'{{iov_base="{hx(MARK[half:])}", iov_len={len(MARK) - half}}}], 2) = {len(MARK)}')
        c, _ = scan(line)
        self.assertEqual((c["marker_hits"], c["incomplete_buffers"]), (1, 0))
        abbreviated = f'9 writev({fd()}, [{{iov_base="{hx(b"a")}", iov_len=1}}, ...], 900) = 1'
        c, failed = scan(abbreviated)
        self.assertEqual(c["incomplete_buffers"], 1)
        self.assertTrue(failed)

    def test_marker_split_across_two_writes_of_one_task(self):
        half = len(MARK) // 2
        c, _ = scan(write(9, MARK[:half], ret=half), write(9, MARK[half:], ret=len(MARK) - half))
        self.assertEqual(c["marker_hits"], 1)

    def test_hex_escaped_path_and_pwrite64(self):
        line = f'9<{hx(b"postgres")}> pwrite64({fd("/tmp/upmspg2/pg_wal/0001")}, "{hx(MARK)}", {len(MARK)}, 8192) = {len(MARK)}'
        c, _ = scan(line)
        self.assertEqual((c["marker_hits"], c["pg_fixture_writes"]), (1, 1))

    def test_device_node_decoration_is_a_file_write(self):
        # tap4 run 1: 2,566 writes to /dev/null as initdb's stdout, decorated with the device numbers.
        line = f'9 write({fd("/dev/null")[:-1]}<char 1:3>>, "{hx(MARK)}", {len(MARK)}) = {len(MARK)}'
        c, failed = scan(line)
        self.assertEqual((c["writes"], c["marker_hits"], c["unrecognized_lines"]), (1, 1, 0))
        self.assertTrue(failed)
        c, failed = scan(f'9 write({fd("/dev/sda")[:-1]}<block 8:0>>, "{hx(b"x")}", 1) = 1')
        self.assertEqual((c["writes"], c["unrecognized_lines"]), (1, 0))
        self.assertFalse(failed)

    def test_command_names_attribute_writes(self):
        # strace -Y: the pid carries the task's command, hex-escaped like every string.
        pg, py = hx(b"postgres"), hx(b"python3")
        c, failed = scan(f'9<{pg}> write({fd()}, "{hx(b"x")}", 1) = 1',
                         f'10<{py}> write({fd("/tmp/other/x")}, "{hx(MARK)}", {len(MARK)}) = {len(MARK)}',
                         f'10<{py}> +++ exited with 0 +++')
        self.assertEqual((c["writes"], c["marker_hits"], c["unrecognized_lines"], c["lifecycle_lines"]), (2, 1, 0, 1))
        self.assertEqual(c["writes_by_command"], {"postgres": 1, "python": 1})
        self.assertEqual(c["writes_by_path_class"], {"postgres cluster": 1, "other temporary": 1})
        self.assertTrue(failed)

    def test_postgres_writes_count_wherever_the_cluster_lives(self):
        # A process fixture's cluster sits in its own temporary directory, not /tmp/upmspg*.
        pg, py = hx(b"postgres"), hx(b"python3")
        c, _failed = scan(f'9<{pg}> write({fd("/tmp/uar-x/pg/base/1/2")}, "{hx(b"x")}", 1) = 1',
                          f'9<{pg}> write({fd("/dev/null")}, "{hx(b"x")}", 1) = 1',
                          f'10<{py}> write({fd("/tmp/upmspg1/x")}, "{hx(b"x")}", 1) = 1')
        self.assertEqual(c["pg_fixture_writes"], 1)

    def test_tap_site_keeps_the_core_limit_and_leaves_the_process_dumpable(self):
        # A non-dumpable process hides its buffers and descriptors from the tracer; under the tap
        # only, disable_dumps keeps RLIMIT_CORE at zero and the process stays dumpable.
        import os
        import subprocess
        import sys
        probe = ("import ctypes, resource, upms.process as p; p.disable_dumps(); "
                 "print(ctypes.CDLL(None).prctl(3, 0, 0, 0, 0), resource.getrlimit(resource.RLIMIT_CORE))")
        root = write_tap.ROOT
        for tap, expected in (("1", "1 (0, 0)"), ("", "0 (0, 0)")):
            env = {**os.environ, "PYTHONPATH": f"{root}/tests/tap_site:{root}/src", "UPMS_WRITE_TAP": tap}
            out = subprocess.run([sys.executable, "-B", "-c", probe], env=env, capture_output=True, text=True,
                                 check=True, cwd=root).stdout.strip()
            self.assertEqual(out, expected)

    def test_vector_with_an_unread_member_is_incomplete(self):
        # F-S16CM3-03: strace prints an unreadable member as its address; the call returned only the
        # first member's count, and the decoded prefix must not pass as the whole submission.
        line = (f'9 writev({fd()}, [{{iov_base="{hx(MARK)}", iov_len={len(MARK)}}}, '
                f'{{iov_base=0x10, iov_len=64}}], 2) = {len(MARK)}')
        c, failed = scan(line)
        self.assertEqual((c["incomplete_buffers"], c["marker_hits"]), (1, 1))
        self.assertTrue(failed)

    def test_vector_member_count_must_equal_iovcnt(self):
        line = f'9 writev({fd()}, [{{iov_base="{hx(b"ab")}", iov_len=2}}], 2) = 2'
        c, failed = scan(line)
        self.assertEqual(c["incomplete_buffers"], 1)
        self.assertTrue(failed)
        c, failed = scan(f'9 pwritev2({fd()}, [{{iov_base="{hx(b"ab")}", iov_len=2}}], 1, 0, 0) = 2')
        self.assertEqual((c["incomplete_buffers"], failed), (0, False))

    def test_empty_vector_members_are_complete(self):
        for empty in ('{iov_base="", iov_len=0}', "{iov_base=0x7ffd1000, iov_len=0}", "{iov_base=NULL, iov_len=0}"):
            with self.subTest(member=empty):
                line = f'9 writev({fd()}, [{{iov_base="{hx(b"ab")}", iov_len=2}}, {empty}], 2) = 2'
                c, failed = scan(line)
                self.assertEqual((c["incomplete_buffers"], c["unrecognized_lines"], failed), (0, 0, False))
        c, failed = scan(f'9 writev({fd()}, [], 0) = 0')
        self.assertEqual((c["incomplete_buffers"], failed), (0, False))

    def test_partly_read_vector_array_is_incomplete(self):
        for array in (f'[{{iov_base="{hx(b"a")}", iov_len=1}}, ... /* 0x7ffd1010 */]', "0x7ffd1000"):
            with self.subTest(array=array):
                c, failed = scan(f'9 writev({fd()}, {array}, 3) = 1')
                self.assertEqual(c["incomplete_buffers"], 1)
                self.assertTrue(failed)

    def test_an_unknown_decoration_fails_completed_and_interrupted_alike(self):
        c, failed = scan(f'9 write(3<weird:[1]>, "{hx(b"x")}", 1) = 1')
        self.assertEqual((c["unrecognized_lines"], c["nonfile_writes"]), (1, 0))
        self.assertTrue(failed)
        c, failed = scan(f'9 write(3<weird:[1]>, "{hx(b"x")}", 1 <unfinished ...>', "9 +++ killed by SIGKILL +++")
        self.assertEqual((c["unresolved_interruptions"], c["nonfile_interruptions"]), (1, 0))
        self.assertTrue(failed)
        c, failed = scan(f'9 write(3<pipe:[7]>, "{hx(b"x")}", 1) = 1')
        self.assertEqual((c["nonfile_writes"], failed), (1, False))

    def test_a_death_by_a_core_generating_signal_fails(self):
        # F-S16CM3-04: the tap site leaves traced processes dumpable, so a dump would run the host's
        # core handler outside the trace; any such death fails the run.
        for life in ("killed by SIGSEGV", "killed by SIGABRT (core dumped)", "killed by SIGQUIT"):
            with self.subTest(life=life):
                c, failed = scan(write(9, b"x", ret=1), f"9 +++ {life} +++")
                self.assertEqual(c["core_signal_deaths"], 1)
                self.assertTrue(failed)
        c, failed = scan(write(9, b"x", ret=1), "9 +++ killed by SIGKILL +++", "10 +++ killed by SIGTERM +++")
        self.assertEqual((c["core_signal_deaths"], failed), (0, False))
        self.assertEqual(c["ends_by_command"], {"python killed SIGKILL": 1, "python killed SIGTERM": 1})

    def test_a_command_outside_the_role_inventory_fails(self):
        c, failed = scan(f'9<{hx(b"curl")}> write({fd()}, "{hx(b"x")}", 1) = 1')
        self.assertEqual((c["unknown_roles"], c["commands"]), (1, ["unlisted"]))
        self.assertTrue(failed)
        c, failed = scan(f'9<{hx(b"python3.12")}> write({fd()}, "{hx(b"x")}", 1) = 1',
                         f'10<{hx(b"pg_ctl")}> write({fd()}, "{hx(b"x")}", 1) = 1')
        self.assertEqual((c["unknown_roles"], failed), (0, False))

    def test_a_registered_identifier_in_diagnostics_fails_even_when_registered_later(self):
        # F-S16CM3-05: a generated identifier reaches a UPMS process's standard error before the
        # fixture registers it; diagnostics are held until the end, so it is still found.
        c, failed = scan(f'{py(9)} write(2<pipe:[5]>, "{hx(b"upmsd: event id=" + IDENT)}", 40) = 40',
                         registration())
        self.assertEqual((c["registrations"], c["registered_identifiers"], c["diagnostic_hits"],
                          c["marker_hits"], c["malformed_registrations"]), (1, 1, 1, 0, 0))
        self.assertTrue(failed)
        c, failed = scan(f'{py(9)} write(2<pipe:[5]>, "{hx(b"upmsd: event")}", 12) = 12',
                         f'9<{hx(b"postgres")}> write(2<pipe:[6]>, "{hx(MARK)}", {len(MARK)}) = {len(MARK)}')
        self.assertEqual((c["diagnostic_writes"], c["diagnostic_hits"], failed), (1, 0, False))

    def test_rejected_line_samples_carry_no_buffer_bytes(self):
        s = write_tap.Scan((MARK,))
        line = f'9<{hx(b"python3")}> write(3<weird:[1]>, "{hx(MARK)}", {len(MARK)}) = {len(MARK)}'
        s.feed(line)
        s.finish()
        self.assertEqual(s.samples, [("decoration", f"command=python kind=write length={len(line)}")])

    def test_register_writes_only_under_the_tap(self):
        with mock.patch.object(write_tap.os, "write") as wrote, mock.patch.dict(write_tap.os.environ,
                                                                                 {"UPMS_WRITE_TAP": ""}):
            write_tap.register("revision01")
        self.assertFalse(wrote.called)
        message = write_tap.REGISTER + b"revision01\0revision-02"
        with mock.patch.object(write_tap.os, "write", return_value=len(message)) as wrote, \
                mock.patch.dict(write_tap.os.environ, {"UPMS_WRITE_TAP": "1"}):
            write_tap.register("revision01", "revision-02")
        self.assertEqual(wrote.call_args.args[1], message)
        # The emitted message is exactly what the scanner accepts as a registration.
        c, failed = scan(f'{py(10)} write({null_fd()}, "{hx(message)}", {len(message)}) = {len(message)}')
        self.assertEqual((c["registrations"], c["registered_identifiers"], failed), (1, 2, False))
        for bad in ("short", "has space in it", "x" * 129, "colon:separated"):
            with self.subTest(identifier=bad), self.assertRaises(ValueError):
                write_tap.register(bad)
        with mock.patch.object(write_tap.os, "write", return_value=3), \
                mock.patch.dict(write_tap.os.environ, {"UPMS_WRITE_TAP": "1"}), self.assertRaises(OSError):
            write_tap.register("revision01")

    def test_any_other_line_fails(self):
        c, failed = scan("9 read(3</x>, \"\", 1) = 0")
        self.assertEqual(c["unrecognized_lines"], 1)
        self.assertTrue(failed)

    def test_signal_lines_are_counted_and_ignored(self):
        c, failed = scan("9 --- SIGCHLD {si_signo=SIGCHLD, si_code=CLD_EXITED, si_pid=10} ---")
        self.assertEqual((c["signal_lines"], c["unrecognized_lines"]), (1, 0))
        self.assertFalse(failed)


class VectorArguments(unittest.TestCase):
    """F-S16CM4-04: the arguments after a buffer are bound to the call's own name."""

    member = f'[{{iov_base="{hx(b"ab")}", iov_len=2}}]'

    def complete(self, kind, rest, ret=2):
        c, failed = scan(f'9 {kind}({fd()}, {rest}) = {ret}')
        self.assertEqual(c["unrecognized_lines"], 0)
        return c["incomplete_buffers"] == 0 and not failed

    def test_each_call_takes_exactly_its_own_suffix(self):
        accepted = {
            "writev": (f"{self.member}, 1",),
            "pwritev": (f"{self.member}, 1, 4096", f"{self.member}, 1, -1"),
            "pwritev2": (f"{self.member}, 1, 0, 0", f"{self.member}, 1, -1, RWF_HIPRI|RWF_DSYNC",
                         f"{self.member}, 1, 8192, RWF_NOWAIT|0x40", f"{self.member}, 1, 0, 0x40 /* RWF_??? */"),
        }
        rejected = {
            "writev": (self.member, f"{self.member}, 1, 0", f"{self.member}, 1, junk", f"{self.member}, 1,",
                       f"{self.member}, x"),
            "pwritev": (f"{self.member}, 1", f"{self.member}, 1, 0, 0", f"{self.member}, 1, junk"),
            "pwritev2": (f"{self.member}, 1, 0", f"{self.member}, 1, 0, 0, 7", f"{self.member}, 1, 0, junk",
                         f"{self.member}, 1, 0, RWF_HIPRI junk"),
        }
        for kind, forms in accepted.items():
            for rest in forms:
                with self.subTest(kind=kind, rest=rest):
                    self.assertTrue(self.complete(kind, rest))
        for kind, forms in rejected.items():
            for rest in forms:
                with self.subTest(kind=kind, rest=rest):
                    self.assertFalse(self.complete(kind, rest))

    def test_flat_writes_take_exactly_their_own_suffix(self):
        data = f'"{hx(b"ab")}"'
        self.assertTrue(self.complete("write", f"{data}, 2"))
        self.assertTrue(self.complete("pwrite64", f"{data}, 2, 0"))
        self.assertTrue(self.complete("pwrite64", f"{data}, 2, -1"))
        for kind, rest in (("write", f"{data}, 2, 0"), ("write", f"{data}, 2junk"), ("pwrite64", f"{data}, 2"),
                           ("pwrite64", f"{data}, 2, 0, 0"), ("write", f"{data}, 3")):
            with self.subTest(kind=kind, rest=rest):
                self.assertFalse(self.complete(kind, rest))

    def test_null_and_empty_arrays_submit_nothing_only_with_iovcnt_zero(self):
        for kind, suffix in (("writev", ""), ("pwritev", ", 0"), ("pwritev2", ", 0, 0")):
            for array in ("NULL", "[]"):
                with self.subTest(kind=kind, array=array):
                    self.assertTrue(self.complete(kind, f"{array}, 0{suffix}", ret=0))
                    self.assertFalse(self.complete(kind, f"{array}, 2{suffix}", ret="-1 EFAULT (Bad address)"))
        self.assertFalse(self.complete("writev", "NULLX, 0", ret=0))

    def test_an_unfinished_vector_is_bound_the_same_way(self):
        c, failed = scan(f'9 pwritev2({fd()}, {self.member}, 1, 0 <unfinished ...>', "9 +++ killed by SIGKILL +++")
        self.assertEqual((c["unresolved_interruptions"], failed), (1, True))
        c, failed = scan(f'9 pwritev2({fd()}, {self.member}, 1, 0, 0 <unfinished ...>', "9 +++ killed by SIGKILL +++")
        self.assertEqual((c["interrupted_file_inputs_scanned"], failed), (1, False))


class Registration(unittest.TestCase):
    """F-S16CM4-05: only the emitter's exact null-device write registers, every file write is scanned,
    and registered identifiers are sought in file writes made before and after registration."""

    def test_a_registration_prefix_in_a_regular_file_is_scanned_and_fails(self):
        data = write_tap.REGISTER + MARK
        c, failed = scan(write(9, data, ret=len(data), path="/tmp/fixture/notes.txt"))
        self.assertEqual((c["registrations"], c["malformed_registrations"], c["marker_hits"], c["writes"]),
                         (0, 1, 1, 1))
        self.assertTrue(failed)

    def test_a_registration_must_be_exact(self):
        message = write_tap.REGISTER + IDENT
        cases = {
            "regular file": registration(path=fd("/tmp/fixture/register")),
            "other device": registration(path=f"{fd('/dev/zero')[:-1]}<char 1:5>>"),
            "undecorated null path": registration(path=fd("/dev/null")),
            "database writer": registration(comm=b"postgres"),
            "unlisted writer": registration(comm=b"curl"),
            "short result": registration(ret=len(message) - 1),
            "error result": registration(ret="-1 EBADF (Bad file descriptor)"),
            "unknown result": registration(ret="?"),
            "identifier too short": registration(ident=b"abc"),
            "trailing separator": registration(ident=IDENT + b"\0"),
            "foreign byte": registration(ident=IDENT + b"\n"),
            "vector": (f'{py(10)} writev({null_fd()}, [{{iov_base="{hx(message)}", iov_len={len(message)}}}], 1)'
                       f' = {len(message)}'),
            "interrupted": (f'{py(10)} write({null_fd()}, "{hx(message)}", {len(message)} <unfinished ...>'),
        }
        for name, line in cases.items():
            with self.subTest(case=name):
                c, failed = scan(line)
                self.assertEqual((c["registrations"], c["registered_identifiers"], c["malformed_registrations"]),
                                 (0, 0, 1))
                self.assertTrue(failed)

    def test_an_identifier_in_a_file_before_registration_is_caught(self):
        for expected in (None, TYPED):
            with self.subTest(registrations=expected):
                c, failed = scan(write(9, b"id " + REVISION, ret=len(REVISION) + 3, path="/tmp/fixture/tmpfile"),
                                 registration(ident=REVISION), registrations=expected)
                self.assertEqual((c["identifier_hits"], c["marker_hits"], c["registrations"]), (1, 0, 1))
                self.assertTrue(failed)

    def test_an_identifier_in_a_file_after_registration_is_caught(self):
        for expected in (None, TYPED):
            with self.subTest(registrations=expected):
                c, failed = scan(registration(ident=REVISION),
                                 write(9, REVISION, ret=len(REVISION), path="/tmp/fixture/tmpfile"),
                                 registrations=expected)
                self.assertEqual((c["identifier_hits"], c["registrations"]), (1, 1))
                self.assertTrue(failed)

    def test_an_identifier_split_across_held_writes_is_caught(self):
        half = len(IDENT) // 2
        c, failed = scan(write(9, IDENT[:half], ret=half, path="/tmp/f"),
                         write(9, IDENT[half:], ret=len(IDENT) - half, path="/tmp/f"), registration())
        self.assertEqual(c["identifier_hits"], 1)
        self.assertTrue(failed)

    def test_identifiers_and_markers_are_sought_in_lower_case(self):
        upper = IDENT.upper()
        c, failed = scan(registration(ident=upper), write(9, IDENT, ret=len(IDENT), path="/tmp/f"))
        self.assertEqual(c["identifier_hits"], 1)
        self.assertTrue(failed)
        c, failed = scan(write(9, MARK.lower(), ret=len(MARK), path="/tmp/f"))
        self.assertEqual(c["marker_hits"], 1)
        self.assertTrue(failed)
        c, failed = scan(registration(ident=upper), f'{py(9)} write(2<pipe:[5]>, "{hx(IDENT)}", {len(IDENT)}) = '
                                                    f'{len(IDENT)}')
        self.assertEqual(c["diagnostic_hits"], 1)

    def test_the_database_keeps_identifiers_but_not_markers(self):
        # A revision handle is stored as a text key, so the database's own relation files may hold it;
        # a declared marker is a hit there all the same.
        relation = "/tmp/upmspg1/d/base/5/16384"
        c, failed = scan(lock(), registration(ident=REVISION),
                         f'{pg()} write({fd(relation)}, "{hx(REVISION)}", {len(REVISION)}) = {len(REVISION)}',
                         registrations=TYPED)
        self.assertEqual((c["identifier_hits"], c["storage_writes"], failed), (0, 1, False))
        c, failed = scan(lock(), registration(ident=REVISION),
                         f'{pg()} write({fd(relation)}, "{hx(MARK)}", {len(MARK)}) = {len(MARK)}', registrations=TYPED)
        self.assertEqual((c["marker_hits"], failed), (1, True))

    def test_each_fixture_makes_exactly_its_declared_registrations(self):
        c, failed = scan(write(9, b"clean", ret=5), registrations=TYPED)
        self.assertEqual((c["registration_mismatch"], failed), (1, True))
        c, failed = scan(registration(ident=REVISION), registrations=())
        self.assertEqual((c["registration_mismatch"], failed), (1, True))
        c, failed = scan(registration(ident=REVISION), registration(ident=b"secondrevisionidentifier22"),
                         registrations=TYPED)
        self.assertEqual((c["registration_mismatch"], failed), (1, True))
        c, failed = scan(write(9, b"clean", ret=5), registration(ident=REVISION), registrations=TYPED)
        self.assertEqual((c["registration_mismatch"], failed), (0, False))
        vector = next(k for k in write_tap.FIXTURES if k.endswith("files_and_logs"))
        self.assertEqual(write_tap.REGISTRATIONS, {vector: TYPED})

    def test_file_writes_are_held_only_until_the_registrations_are_complete(self):
        s = write_tap.Scan((MARK,), TYPED, TRUSTED)
        s.feed(write(9, b"before", ret=6, path="/tmp/f").replace("9 ", py(9) + " ", 1))
        held = s.retained[("9", "/tmp/f", False)]
        self.assertEqual(bytes(held), b"before")
        s.feed(registration(ident=REVISION))
        self.assertEqual((len(held), s.held - len(s.tails[("9", "/tmp/f")]), dict(s.retained)), (0, 0, {}))
        s.feed(write(9, b"after", ret=5, path="/tmp/f").replace("9 ", py(9) + " ", 1))
        self.assertEqual(dict(s.retained), {})
        s.finish()
        self.assertFalse(s.failed())
        s = write_tap.Scan((MARK,), (), TRUSTED)
        s.feed(write(9, b"never held", ret=10, path="/tmp/f").replace("9 ", py(9) + " ", 1))
        self.assertEqual((dict(s.retained), s.held), ({}, len(b"never held")))      # only its tail


class TrustedRegistration(unittest.TestCase):
    """F-S16CM5-06: a registration binds the trusted fixture process and the declared identifier types and
    count; any other registrant, count or type fails closed."""

    def test_only_the_traced_command_may_register(self):
        c, failed = scan(registration(pid=10), trusted="10")
        self.assertEqual((c["registrations"], c["malformed_registrations"], failed), (1, 0, False))
        # An otherwise identical registration by another Python process (a descendant) fails, as does
        # any registration when the trusted process is unknown.
        for trusted in ("11", None):
            with self.subTest(trusted=trusted):
                c, failed = scan(registration(pid=10), trusted=trusted)
                self.assertEqual((c["registrations"], c["registered_identifiers"], c["malformed_registrations"]),
                                 (0, 0, 1))
                self.assertTrue(failed)

    def test_a_foreign_registrant_cannot_satisfy_the_count_with_a_decoy(self):
        # The vector fixture's real handle is never registered; a descendant registers a well-shaped decoy.
        decoy = b"decoyrevisionhandle2345672"
        c, failed = scan(registration(pid=11, ident=decoy), write(9, REVISION, ret=len(REVISION), path="/tmp/f"),
                         registrations=TYPED, trusted="10")
        self.assertEqual((c["registrations"], c["malformed_registrations"], c["registration_mismatch"]), (0, 1, 1))
        self.assertTrue(failed)

    def test_a_registration_must_carry_its_declared_types_and_count(self):
        c, failed = scan(registration(ident=REVISION), registrations=TYPED)
        self.assertEqual((c["registrations"], c["registration_mismatch"], failed), (1, 0, False))
        cases = {
            "two identifiers": REVISION + b"\0" + b"secondrevisionidentifier22",
            "not a revision handle": IDENT,
            "upper-case handle": REVISION.upper(),
            "27 characters": REVISION + b"a",
        }
        for name, idents in cases.items():
            with self.subTest(case=name):
                c, failed = scan(registration(ident=idents), registrations=TYPED)
                self.assertEqual((c["registrations"], c["registration_mismatch"]), (1, 1))
                self.assertTrue(failed)

    def test_a_mistyped_identifier_has_no_storage_allowance(self):
        relation = "/tmp/upmspg1/d/base/5/16384"
        c, failed = scan(lock(), registration(ident=IDENT),
                         f'{pg()} write({fd(relation)}, "{hx(IDENT)}", {len(IDENT)}) = {len(IDENT)}', registrations=TYPED)
        self.assertEqual((c["registration_mismatch"], c["identifier_hits"]), (1, 1))
        self.assertTrue(failed)

    def test_the_revision_type_is_the_products_identifier_shape(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("upms_ids_probe", write_tap.ROOT / "src" / "upms" / "ids.py")
        ids = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ids)
        for _ in range(20):
            value = ids.new_id()
            self.assertTrue(ids.is_id(value))
            self.assertTrue(write_tap.IDENT_TYPES["revision"].fullmatch(value.encode()))
        for value in ("a" * 25, "a" * 27, "A" * 26, "0" * 26, "8" * 26):
            self.assertEqual(bool(write_tap.IDENT_TYPES["revision"].fullmatch(value.encode())), ids.is_id(value))

    def test_root_tracee_is_the_single_direct_child(self):
        import subprocess
        import sys
        parent = subprocess.Popen(
            [sys.executable, "-I", "-c", "import subprocess, sys; child = subprocess.Popen([sys.executable, '-I', "
             "'-c', 'import time; time.sleep(30)']); print(child.pid, flush=True); child.wait()"],
            stdout=subprocess.PIPE, text=True)
        try:
            child = parent.stdout.readline().strip()
            self.assertEqual(write_tap.root_tracee(parent.pid, timeout=5), child)
            self.assertIsNone(write_tap.root_tracee(int(child), timeout=0.05))      # no child
        finally:
            for pid in write_tap._children(parent.pid):
                write_tap.os.kill(pid, write_tap.signal.SIGKILL)
            parent.wait()
            parent.stdout.close()
        self.assertIsNone(write_tap.root_tracee(parent.pid, timeout=0.05))          # gone

    def test_a_fork_of_the_tracer_that_runs_nothing_is_not_the_traced_command(self):
        """tap13: strace's startup probe children are forks that never execute a command; the first
        child seen alone must not be taken for the traced command."""
        import subprocess
        import sys
        parent = subprocess.Popen(
            [sys.executable, "-I", "-c", "import os, subprocess, sys, time\n"
             "if os.fork() == 0:\n    time.sleep(3); os._exit(0)\n"
             "time.sleep(1)\n"
             "child = subprocess.Popen([sys.executable, '-I', '-c', 'import time; time.sleep(30)'])\n"
             "print(child.pid, flush=True); child.wait()"],
            stdout=subprocess.PIPE, text=True)
        try:
            deadline = write_tap.time.monotonic() + 10
            while not write_tap._children(parent.pid) and write_tap.time.monotonic() < deadline:
                write_tap.time.sleep(0.01)
            real, unset = write_tap._cmdline, [b""]                  # as just after the tracer's exec
            with mock.patch.object(write_tap, "_cmdline", lambda pid: (
                    unset.pop() if unset and str(pid) == str(parent.pid) else real(pid))):
                trusted = write_tap.root_tracee(parent.pid, timeout=10)  # only the probe-like fork for 1 s
            self.assertEqual(trusted, parent.stdout.readline().strip())
        finally:
            for pid in write_tap._children(parent.pid):
                write_tap.os.kill(pid, write_tap.signal.SIGKILL)
            parent.wait()
            parent.stdout.close()


class StorageAllowance(unittest.TestCase):
    """F-S16CM5-06: the database exemption is typed and placed. A registered revision handle may occur
    only in a postgres write to a relation or WAL file of a data directory whose lock file postgres
    wrote; the same bytes by the same command anywhere else, or by any other command, are a hit."""

    data = "/tmp/upmspg1/d"

    def run_write(self, path, comm=b"postgres", registrations=TYPED, locked=True, ident=REVISION):
        line = f'9<{hx(comm)}> write({fd(path)}, "{hx(b"key " + ident)}", {len(ident) + 4}) = {len(ident) + 4}'
        lines = ((lock(self.data),) if locked else ()) + (registration(ident=ident), line)
        return scan(*lines, registrations=registrations)

    def test_the_allowed_key_occurrence_passes(self):
        for rest, kind in (("base/5/16384", "relation"), ("base/5/16384.1", "relation"),
                           ("pg_wal/000000010000000000000001", "wal"), ("pg_wal/xlogtemp.4242", "wal")):
            with self.subTest(path=rest):
                c, failed = self.run_write(f"{self.data}/{rest}")
                self.assertEqual((c["identifier_hits"], c["storage_writes"], failed), (0, 1, False))
                self.assertEqual(c["allowed_key_occurrences"], {kind: 1})

    def test_the_same_bytes_at_any_other_destination_fail(self):
        # F-S16CM6-07: a relation's free-space, visibility and init forks and the shared catalogs hold
        # no table rows, so the allowance is a relation's main fork and WAL only.
        for path in (f"{self.data}/base/5/16384_fsm", f"{self.data}/base/5/16384_vm",
                     f"{self.data}/base/5/16384_init", f"{self.data}/base/5/16384_fsm.1", f"{self.data}/global/1262",
                     f"{self.data}/base/pgsql_tmp/pgsql_tmp4242.0", f"{self.data}/base/5/t3_16384",
                     f"{self.data}/log/postgresql.log", "/tmp/upmspg1/log", f"{self.data}/pg_stat_tmp/global.stat",
                     f"{self.data}/pg_logical/snapshots/0-1.snap", f"{self.data}/base/5/16384.tmp",
                     "/tmp/upms-diagnostic/report.txt", "/tmp/other/base/5/16384"):
            with self.subTest(path=path):
                c, failed = self.run_write(path)
                self.assertEqual((c["identifier_hits"], c["storage_writes"], c["allowed_key_occurrences"]), (1, 0, {}))
                self.assertTrue(failed)

    def test_the_same_destination_by_another_command_fails(self):
        for comm in (b"pg_dump", b"pg_basebackup", b"pg_restore", b"initdb", b"python3"):
            with self.subTest(command=comm):
                c, failed = self.run_write(f"{self.data}/base/5/16384", comm=comm)
                self.assertEqual(c["identifier_hits"], 1)
                self.assertTrue(failed)

    def test_storage_needs_an_observed_data_directory(self):
        c, failed = self.run_write(f"{self.data}/base/5/16384", locked=False)
        self.assertEqual((c["identifier_hits"], c["storage_writes"], failed), (1, 0, True))

    def test_untyped_and_other_typed_identifiers_have_no_allowance(self):
        c, failed = self.run_write(f"{self.data}/base/5/16384", registrations=None)
        self.assertEqual((c["identifier_hits"], failed), (1, True))
        token = b"opaquetoken0123456789"
        with mock.patch.dict(write_tap.IDENT_TYPES, {"token": re.compile(rb"[0-9a-z]{21}")}):
            c, failed = self.run_write(f"{self.data}/base/5/16384", registrations=(("token",),), ident=token)
            self.assertEqual((c["registration_mismatch"], c["identifier_hits"], failed), (0, 1, True))
            # Written before its registration, it is held even in storage and caught when registered.
            line = f'{pg()} write({fd(self.data + "/base/5/16384")}, "{hx(token)}", {len(token)}) = {len(token)}'
            c, failed = scan(lock(self.data), line, registration(ident=token), registrations=(("token",),))
            self.assertEqual((c["identifier_hits"], failed), (1, True))

    def test_before_registration_storage_is_not_held_and_other_postgres_files_are(self):
        s = write_tap.Scan((MARK,), TYPED, TRUSTED)
        for line in (lock(self.data),
                     f'{pg()} write({fd(self.data + "/base/5/16384")}, "{hx(REVISION)}", {len(REVISION)}) = 26',
                     f'{pg()} write({fd("/tmp/upmspg1/log")}, "{hx(REVISION)}", {len(REVISION)}) = 26'):
            s.feed(line)
        self.assertEqual(sorted(k[1:] for k in s.retained), [(self.data + "/postmaster.pid", False),
                                                            ("/tmp/upmspg1/log", False)])
        s.feed(registration(ident=REVISION))
        c = s.finish()
        self.assertEqual((c["identifier_hits"], c["storage_writes"]), (1, 1))
        self.assertTrue(s.failed())

    def test_an_unfinished_call_is_settled_under_its_own_tasks_role(self):
        relation = fd(self.data + "/base/5/16384")
        python_call = f'{py(12)} write({relation}, "{hx(REVISION)}", {len(REVISION)} <unfinished ...>'
        postgres_call = f'{pg(13)} write({relation}, "{hx(REVISION)}", {len(REVISION)} <unfinished ...>'
        after = f'{pg()} write({fd(self.data + "/base/5/1")}, "{hx(b"x")}", 1) = 1'
        # A Python task's interrupted write to a relation file is a hit, even when the trace ends on a
        # postgres line; a postgres task's is allowed, even when it ends on a Python line.
        c, failed = scan(lock(self.data), registration(ident=REVISION), python_call, after, registrations=TYPED)
        self.assertEqual((c["interrupted_file_inputs_scanned"], c["identifier_hits"], failed), (1, 1, True))
        c, failed = scan(lock(self.data), registration(ident=REVISION), postgres_call,
                         f'{py(14)} write({fd("/tmp/f")}, "{hx(b"x")}", 1) = 1', registrations=TYPED)
        self.assertEqual((c["interrupted_file_inputs_scanned"], c["identifier_hits"], failed), (1, 0, False))

    def test_markers_and_diagnostics_keep_the_broad_oracle(self):
        # S-9 unchanged: a declared marker is a hit in storage, and a registered handle in a Python
        # diagnostic is a hit.
        relation = f"{self.data}/base/5/16384"
        c, failed = scan(lock(self.data), registration(ident=REVISION),
                         f'{pg()} write({fd(relation)}, "{hx(MARK)}", {len(MARK)}) = {len(MARK)}',
                         f'{py(9)} write(2<pipe:[5]>, "{hx(REVISION)}", 26) = 26', registrations=TYPED)
        self.assertEqual((c["marker_hits"], c["diagnostic_hits"], failed), (1, 1, True))


class AllowanceQualification(unittest.TestCase):
    """F-S16CM6-07: the allowance binds a file class, not a key occurrence. In one trace the same
    registered value is exempt at an allowed destination and a hit at a forbidden one; each allowed
    occurrence is counted by its file class; and the registrant is retired when its process ends."""

    data = "/tmp/upmspg1/d"

    def key(self, path, ident=REVISION):
        return f'{pg()} write({fd(path)}, "{hx(b"key " + ident)}", {len(ident) + 4}) = {len(ident) + 4}'

    def test_one_value_is_exempt_only_at_its_allowed_destinations(self):
        allowed = (f"{self.data}/base/5/16384", f"{self.data}/base/5/16385.2",
                   f"{self.data}/pg_wal/000000010000000000000001")
        forbidden = (f"{self.data}/base/5/16384_fsm", f"{self.data}/global/1262", f"{self.data}/log/postgresql.log",
                     "/tmp/upms-other/base/5/16384")
        for order in (allowed + forbidden, forbidden + allowed):
            with self.subTest(first=order[0]):
                c, failed = scan(lock(self.data), registration(ident=REVISION), *map(self.key, order),
                                 registrations=TYPED)
                self.assertEqual((c["identifier_hits"], c["storage_writes"], c["allowed_key_occurrences"]),
                                 (len(forbidden), len(allowed), {"relation": 2, "wal": 1}))
                self.assertTrue(failed)
        # The allowed destinations alone pass; a storage write without the handle is not counted.
        c, failed = scan(lock(self.data), registration(ident=REVISION), *map(self.key, allowed),
                         f'{pg()} write({fd(self.data + "/base/5/1")}, "{hx(b"x")}", 1) = 1', registrations=TYPED)
        self.assertEqual((c["identifier_hits"], c["storage_writes"], c["allowed_key_occurrences"], failed),
                         (0, 4, {"relation": 2, "wal": 1}, False))

    def test_a_held_storage_write_is_counted_when_released(self):
        # With an identifier type that has no allowance, storage writes are held until registration;
        # the allowed handle in them is counted when they are scanned.
        token = b"opaquetoken0123456789"
        with mock.patch.dict(write_tap.IDENT_TYPES, {"token": re.compile(rb"[0-9a-z]{21}")}):
            c, failed = scan(lock(self.data), self.key(f"{self.data}/base/5/16384"),
                             self.key(f"{self.data}/pg_wal/000000010000000000000001"),
                             registration(ident=REVISION + b"\0" + token), registrations=(("revision", "token"),))
        self.assertEqual((c["registration_mismatch"], c["identifier_hits"], c["storage_writes_unscanned"],
                          c["allowed_key_occurrences"], failed), (0, 0, 0, {"relation": 1, "wal": 1}, False))

    def test_each_allowed_occurrence_is_counted_once_held_or_not(self):
        """F-S16CM7-08: an occurrence carried in a stream's tail is not counted again, two in one write
        are two, one split across writes is one, and holding the writes changes no count."""
        path = f"{self.data}/base/5/16384"

        def put(data):
            return f'{pg()} write({fd(path)}, "{hx(data)}", {len(data)}) = {len(data)}'
        writes = (put(b"a " + REVISION), put(b"b"), put(REVISION + b" " + REVISION), put(REVISION[:9]), put(REVISION[9:]))
        c, failed = scan(lock(self.data), registration(ident=REVISION), *writes, registrations=TYPED)
        self.assertEqual((c["allowed_key_occurrences"], c["identifier_hits"], failed), ({"relation": 4}, 0, False))
        token = b"opaquetoken0123456789"
        with mock.patch.dict(write_tap.IDENT_TYPES, {"token": re.compile(rb"[0-9a-z]{21}")}):
            for held in range(len(writes) + 1):
                with self.subTest(held=held):
                    c, failed = scan(lock(self.data), *writes[:held], registration(ident=REVISION + b"\0" + token),
                                     *writes[held:], registrations=(("revision", "token"),))
                    self.assertEqual((c["allowed_key_occurrences"], c["identifier_hits"], failed),
                                     ({"relation": 4}, 0, False))

    def test_many_command_names_are_counted_and_none_is_held(self):
        """F-S16CM7-08: no set of decoded names grows outside the cap; each line is counted."""
        s = write_tap.Scan((MARK,))
        for i in range(50):
            s.feed(f'9<{hx(b"job%d" % i)}> write({fd("/tmp/f")}, "{hx(b"x")}", 1) = 1')
        self.assertEqual(s.c["unknown_roles"], 50)
        self.assertNotIn("job", repr(vars(s)))
        self.assertEqual(s.commands, {"unlisted"})

    def test_storage_writes_before_a_typed_registration_are_counted_unscanned(self):
        c, failed = scan(lock(self.data), self.key(f"{self.data}/base/5/16384"), registration(ident=REVISION),
                         self.key(f"{self.data}/base/5/16384"), registrations=TYPED)
        self.assertEqual((c["storage_writes"], c["storage_writes_unscanned"], c["allowed_key_occurrences"], failed),
                         (2, 1, {"relation": 1}, False))

    def test_the_registrant_is_retired_when_its_process_ends(self):
        c, failed = scan(registration(pid=10), f"{py(10)} +++ exited with 0 +++", trusted="10")
        self.assertEqual((c["registrations"], failed), (1, False))
        for end in ("exited with 0", "killed by SIGKILL", "killed by SIGTERM"):
            with self.subTest(end=end):
                c, failed = scan(f"{py(10)} +++ {end} +++", registration(pid=10), trusted="10")
                self.assertEqual((c["registrations"], c["malformed_registrations"]), (0, 1))
                self.assertTrue(failed)
        # Another task's end does not retire it, nor does an execve by one of its threads, which strace
        # reports under the leader's PID while the process continues (strace 5.16 maybe_switch_tcbs).
        for line in (f"{py(11)} +++ exited with 0 +++", f"{py(10)} +++ superseded by execve in pid 12 +++"):
            with self.subTest(line=line):
                c, failed = scan(line, registration(pid=10), trusted="10")
                self.assertEqual((c["registrations"], c["malformed_registrations"], failed), (1, 0, False))


class Bounds(unittest.TestCase):
    """F-S16CM5-07: every content buffer is bounded, and the diagnostic drain must finish."""

    def test_a_line_over_the_line_cap_fails_unparsed(self):
        long = write(9, MARK + b"x" * 60, ret=82)
        with mock.patch.object(write_tap, "LINE_CAP", len(py(9)) + len(long) - 3):
            c, failed = scan(long)
        self.assertEqual((c["line_overflow"], c["writes"], c["marker_hits"]), (1, 0, 0))
        self.assertTrue(failed)
        with mock.patch.object(write_tap, "LINE_CAP", 4 * len(long)):
            c, failed = scan(long)
        self.assertEqual((c["line_overflow"], c["writes"], c["marker_hits"]), (0, 1, 1))

    def test_a_resumed_call_over_the_line_cap_fails(self):
        # Each line fits the cap; the call text they join does not.
        start = f'9 write({fd()}, "{hx(b"x" * 10)}", 10 <unfinished ...>'
        resume = "9 <... write resumed>) = -1 EIO (" + "e" * 80 + ")"
        with mock.patch.object(write_tap, "LINE_CAP", len(py(9)) + len(start) - 1):
            c, failed = scan(start, resume)
        self.assertEqual((c["line_overflow"], c["writes"]), (1, 0))
        self.assertTrue(failed)
        c, failed = scan(start, resume)
        self.assertEqual((c["line_overflow"], c["writes"], c["error_returns"], failed), (0, 1, 1, False))

    def test_the_measured_line_peak_is_the_parsed_call_text(self):
        line = write(9, b"abc", ret=3)
        c, _ = scan(line)
        text = line.split(" ", 1)[1]
        self.assertEqual(c["line_chars_peak"], len(text))

    def test_bounded_lines_never_hold_an_overlong_line(self):
        import io

        class Recorder(io.StringIO):
            def readline(self, size=-1):
                line = super().readline(size)
                reads.append((size, len(line)))
                return line
        reads = []
        stream = Recorder("short\n" + "y" * 1000 + "\nlast line\n" + "z" * 150)
        out = list(write_tap.bounded_lines(stream, 100))
        self.assertEqual(out, [("short\n", True), ("y" * 64, False), ("last line\n", True), ("z" * 64, False)])
        self.assertTrue(all(size == 101 and got <= 101 for size, got in reads), reads)
        exact = list(write_tap.bounded_lines(io.StringIO("a" * 100 + "\n" + "b" * 100), 100))
        self.assertEqual(exact, [("a" * 100 + "\n", True), ("b" * 100, True)])
        binary = list(write_tap.bounded_lines(io.BytesIO(b"strace: " + b"q" * 500 + b"\nok\n"), 100))
        self.assertEqual(binary, [(b"strace: " + b"q" * 56, False), (b"ok\n", True)])

    def test_unfinished_call_text_counts_against_the_cap(self):
        start = f'9 write({fd()}, "{hx(b"x" * 10)}", 10 <unfinished ...>'
        s = write_tap.Scan((MARK,))
        s.feed(start.replace("9 ", py(9) + " ", 1))
        text = s.pending["9"]
        self.assertEqual(s.held, len(text))
        s.feed(f"{py(9)} <... write resumed>) = 10")
        self.assertEqual((s.pending, s.held), ({}, 10 + 10))        # held write + its tail
        with mock.patch.object(write_tap, "RETAIN_CAP", len(text) - 1):
            c, failed = scan(start, "9 +++ killed by SIGKILL +++")
        self.assertEqual(c["retention_overflow"], 1)
        self.assertTrue(failed)

    def test_no_raw_line_or_command_name_survives_its_record(self):
        # F-S16CM6-08: the last line carries content and an unlisted command named after part of it;
        # neither the line nor the decoded name is kept after its record or after finish.
        comm = MARK[:15]
        s = write_tap.Scan((MARK,))
        s.feed(f'{py(9)} write({fd("/tmp/f")}, "{hx(b"clean")}", 5) = 5')
        self.assertEqual((s.line, s.comm, s.role), ("", None, None))
        s.feed(f'9<{hx(comm)}> write({fd("/tmp/f")}, "{hx(b"a " + MARK)}", {len(MARK) + 2}) = {len(MARK) + 2}')
        self.assertEqual((s.line, s.comm, s.role), ("", None, None))
        c = s.finish()
        self.assertEqual((s.line, s.comm, s.role, s.held), ("", None, None, 0))
        self.assertEqual((c["marker_hits"], c["unknown_roles"], c["commands"]), (1, 1, ["python", "unlisted"]))
        kept = repr({name: value for name, value in vars(s).items() if name != "markers"})
        for text in (hx(MARK), hx(comm), comm.decode()):
            self.assertNotIn(text, kept)

    def test_tails_count_against_the_cap(self):
        lines = [write(9, b"t" * 10, ret=10, path=f"/tmp/f{i}") for i in range(4)]
        s = write_tap.Scan((MARK,), (), TRUSTED)          # nothing held for registration: only tails
        for line in lines:
            s.feed(line.replace("9 ", py(9) + " ", 1))
        self.assertEqual((s.held, sum(map(len, s.tails.values()))), (40, 40))
        s.feed(f"{py(9)} +++ exited with 0 +++")
        self.assertEqual((s.held, s.tails), (0, {}))
        with mock.patch.object(write_tap, "RETAIN_CAP", 35):
            c, failed = scan(*lines, registrations=())
        self.assertEqual((c["retention_overflow"], c["retained_bytes_peak"]), (1, 30))
        self.assertTrue(failed)

    def fake_trace(self, stderr, timeout=0.2):
        class Tracee:
            pid = 1

            def __init__(self, *args, **kwargs):
                self.stderr = stderr

            def wait(self):
                return 0
        with mock.patch.object(write_tap.subprocess, "Popen", Tracee), \
                mock.patch.object(write_tap, "root_tracee", return_value="10"), \
                mock.patch.object(write_tap, "DRAIN_TIMEOUT", timeout):
            return write_tap.trace(["true"], {}, (MARK,))

    def test_trace_fails_when_the_diagnostic_drain_does_not_finish(self):
        import os
        read, keep = os.pipe()
        stderr = os.fdopen(read, "rb")
        try:
            status, c, scan_ = self.fake_trace(stderr)
            self.assertEqual((status, c["drain_incomplete"], scan_.trusted), (0, 1, "10"))
            self.assertTrue(scan_.failed())
        finally:
            os.close(keep)

    def test_trace_fails_when_the_drain_ends_without_reaching_the_end(self):
        import threading

        class Broken:
            def read(self, size):
                return b""

            def readline(self, size):
                raise OSError("read failed")
        with mock.patch.object(threading, "excepthook"):
            _status, c, scan_ = self.fake_trace(Broken(), timeout=5)
        self.assertEqual(c["drain_incomplete"], 1)
        self.assertTrue(scan_.failed())

    def test_a_completed_drain_passes_and_an_overlong_strace_line_is_unrecognized(self):
        import io
        notice = b"strace: dispatch_event: pid 41 has delayed wait data set already\n"
        _status, c, scan_ = self.fake_trace(io.BytesIO(notice + b"program line\n"), timeout=5)
        self.assertEqual((c["drain_incomplete"], c["tracer_failures"], scan_.failed()), (0, 0, False))
        self.assertEqual(c["tracer_messages"], {"program stderr line": 1, "strace notice: delayed wait data": 1})
        with mock.patch.object(write_tap, "TRACER_LINE_CAP", 40):
            _status, c, scan_ = self.fake_trace(io.BytesIO(notice), timeout=5)
        self.assertEqual((c["tracer_messages"], c["tracer_failures"]), ({"strace unrecognized": 1}, 1))
        self.assertTrue(scan_.failed())

class DiagnosticsAndReports(unittest.TestCase):
    """F-S16CM4-06, the bounded parts: incomplete diagnostics, missing command names, fixed report
    categories, and the observer's held plaintext."""

    def test_an_incomplete_python_diagnostic_fails(self):
        unread = (f'[{{iov_base="{hx(b"upmsd: ")}", iov_len=7}}, {{iov_base=0x10, iov_len=64}}], 2')
        for line in (f"{py(9)} writev(2<pipe:[5]>, {unread}) = 7",
                     f'{py(9)} write(1<pipe:[5]>, "{hx(b"abc")}"..., 100) = 100',
                     f"{py(9)} writev(2<pipe:[5]>, {unread} <unfinished ...>"):
            with self.subTest(line=line):
                c, failed = scan(line, "9 +++ killed by SIGKILL +++")
                self.assertEqual(c["incomplete_diagnostics"], 1)
                self.assertTrue(failed)
        c, failed = scan(f'{py(9)} write(2<pipe:[5]>, "{hx(b"fine")}", 4) = 4')
        self.assertEqual((c["incomplete_diagnostics"], failed), (0, False))

    def test_a_line_without_a_command_name_fails(self):
        s = write_tap.Scan((MARK,))
        for line in (write(9, b"clean", ret=5), "9 +++ exited with 0 +++"):
            s.feed(line)
        c = s.finish()
        self.assertEqual((c["missing_commands"], c["ends_by_command"]), (2, {"missing exited": 1}))
        self.assertTrue(s.failed())
        self.assertEqual(s.samples[0], ("no command", f"command=missing kind=write length={len(write(9, b'clean', ret=5))}"))

    def test_reports_name_fixed_categories_only(self):
        secret = hx(b"SyntheticTapUnitMarker")
        s = write_tap.Scan((MARK,))
        s.feed(f'9<{secret}> write({fd()}, "{hx(b"x")}", 1) = 1')
        s.feed(f'10<{hx(b"python3")}> SyntheticTapUnitMarker(3, "x") = 1')
        s.feed(f'10<{hx(b"python3")}> +++ exited with 0 +++')
        c = s.finish()
        report = repr((s.samples, c))
        self.assertNotIn("SyntheticTapUnitMarker", report)
        self.assertNotIn(secret, report)
        self.assertEqual(c["commands"], ["python", "unlisted"])
        self.assertEqual(c["writes_by_command"], {"unlisted": 1})
        self.assertEqual([summary for _reason, summary in s.samples],
                         [f'command=unlisted kind=write length={len(f"9<{secret}> write({fd()}, \"{hx(b"x")}\", 1) = 1")}',
                          f'command=python kind=other length={len(f"10<{hx(b"python3")}> SyntheticTapUnitMarker(3, \"x\") = 1")}'])

    def test_tracer_messages_are_fixed_categories_and_unknown_ones_fail(self):
        kinds = {
            "strace: attach: ptrace(PTRACE_SEIZE, 9): Operation not permitted": "strace failure",
            "strace: Cannot find executable 'SyntheticTapUnitMarker'": "strace failure",
            "strace: dispatch_event: pid 41 has delayed wait data set already": "strace notice: delayed wait data",
            "strace: something new about SyntheticTapUnitMarker": "strace unrecognized",
            "SyntheticTapUnitMarker printed by the program": "program stderr line",
        }
        for message, kind in kinds.items():
            with self.subTest(message=message):
                self.assertEqual(write_tap._tracer_kind(message), kind)
        self.assertEqual(write_tap.TRACER_FAILURES, ("strace failure", "strace unrecognized"))

    def test_held_plaintext_is_capped_and_zeroed(self):
        s = write_tap.Scan((MARK,))
        s.feed(f'{py(9)} write(2<pipe:[5]>, "{hx(b"diagnostic")}", 10) = 10')
        s.feed(write(9, b"file bytes", ret=10, path="/tmp/f").replace("9 ", py(9) + " ", 1))
        diagnostic, held = s.diagnostics[("9", 2)], s.retained[("9", "/tmp/f", False)]
        tail = s.tails[("9", "/tmp/f")]
        # Measured: the diagnostic, the held write and that stream's tail.
        self.assertEqual((bytes(diagnostic), bytes(held), bytes(tail), s.held),
                         (b"diagnostic", b"file bytes", b"file bytes", 30))
        c = s.finish()
        self.assertEqual((len(diagnostic), len(held), len(tail), s.held, c["retained_bytes_peak"]), (0, 0, 0, 0, 30))
        self.assertFalse(s.failed())
        with mock.patch.object(write_tap, "RETAIN_CAP", 15):
            c, failed = scan(f'{py(9)} write(2<pipe:[5]>, "{hx(b"diagnostic")}", 10) = 10',
                             write(9, b"file bytes", ret=10, path="/tmp/f"))
        self.assertEqual((c["retention_overflow"], c["retained_bytes_peak"]), (1, 10))
        self.assertTrue(failed)


class Inventory(unittest.TestCase):
    def test_inventory_is_bound_to_the_fixture_sources(self):
        self.assertEqual(write_tap.check_inventory(), [])

    def test_an_undeclared_marker_literal_is_reported(self):
        merge = "tests.test_increment16c6c_db.RoundThreeMergeProcess"
        with mock.patch.dict(write_tap.FIXTURES, {merge: ()}):
            problems = write_tap.check_inventory()
        self.assertTrue(any("SyntheticMolybdenumMergeProbe" in p and "not declared" in p for p in problems))

    def test_a_declared_marker_absent_from_its_fixture_is_reported(self):
        merge = "tests.test_increment16c6c_db.RoundThreeMergeProcess"
        with mock.patch.dict(write_tap.FIXTURES, {merge: ("SyntheticMolybdenumMergeProbe", "SyntheticGoneMarker")}):
            problems = write_tap.check_inventory()
        self.assertTrue(any("SyntheticGoneMarker" in p and "absent" in p for p in problems))

    def test_a_backquoted_identifier_must_be_declared(self):
        vector = ("tests.test_increment16c8a_db.StorageBoundaries."
                  "test_S9_vector_and_hub_material_absent_from_relations_wal_files_and_logs")
        declared = tuple(v for v in write_tap.FIXTURES[vector] if v != "ZirconKernel")
        with mock.patch.dict(write_tap.FIXTURES, {vector: declared}):
            problems = write_tap.check_inventory()
        self.assertTrue(any("'ZirconKernel'" in p and "backquoted" in p for p in problems), problems)

    def test_an_embedded_marker_shaped_token_must_be_declared(self):
        import ast
        node = ast.parse('def f():\n    x = f"text {y} SyntheticEmbeddedProbe text"\n').body[0]
        with (mock.patch.dict(write_tap.FIXTURES, {"tests.x.F": ()}, clear=True),
              mock.patch.object(write_tap, "fixture_node", return_value=node)):
            problems = write_tap.check_inventory()
        self.assertEqual(problems, ["tests.x.F: marker-shaped literal 'SyntheticEmbeddedProbe' not declared"])

    def test_every_marker_also_scanned_in_lower_case(self):
        markers = write_tap.all_markers()
        for value in ("SyntheticMolybdenumMergeProbe", "S6CPrivateCoordinationLabel", "S6CPrivateBackupControlReason"):
            self.assertIn(value.encode(), markers)
            self.assertIn(value.lower().encode(), markers)


if __name__ == "__main__":
    unittest.main()
