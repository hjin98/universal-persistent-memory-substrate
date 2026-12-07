"""The S-9 write tap's parser (tests/write_tap.py) on strace 5.16 lines, F-S16CM2-01 and -02.

Each case is a line sequence in the format the tap's flags produce (``-f -q -v -xx -yy``), including
the forms a kill leaves: ``= ?`` for a decoded write whose return was not observed, ``(DELAYED)`` on an
injected exit delay, a bare ``????(`` entry stop, and lifecycle lines for task boundaries.
"""
import unittest
from unittest import mock

from tests import write_tap

MARK = b"SyntheticTapUnitMarker"


def hx(data):
    return "".join(f"\\x{b:02x}" for b in data)


def fd(path="/tmp/upmspg1/base/1"):
    return f"3<{hx(path.encode())}>"


def write(pid, data, ret=None, path="/tmp/upmspg1/base/1", size=None):
    head = f'{pid} write({fd(path)}, "{hx(data)}", {len(data) if size is None else size}'
    return head + (" <unfinished ...>" if ret is None else f") = {ret}")


def scan(*lines):
    s = write_tap.Scan((MARK,))
    for line in lines:
        s.feed(line)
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
        self.assertEqual(c["writes_by_command"], {"postgres": 1, "python3": 1})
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

    def test_any_other_line_fails(self):
        c, failed = scan("9 read(3</x>, \"\", 1) = 0")
        self.assertEqual(c["unrecognized_lines"], 1)
        self.assertTrue(failed)

    def test_signal_lines_are_counted_and_ignored(self):
        c, failed = scan("9 --- SIGCHLD {si_signo=SIGCHLD, si_code=CLD_EXITED, si_pid=10} ---")
        self.assertEqual((c["signal_lines"], c["unrecognized_lines"]), (1, 0))
        self.assertFalse(failed)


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

    def test_every_marker_also_scanned_in_lower_case(self):
        markers = write_tap.all_markers()
        for value in ("SyntheticMolybdenumMergeProbe", "S6CPrivateCoordinationLabel", "S6CPrivateBackupControlReason"):
            self.assertIn(value.encode(), markers)
            self.assertIn(value.lower().encode(), markers)


if __name__ == "__main__":
    unittest.main()
