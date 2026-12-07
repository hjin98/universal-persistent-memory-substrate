"""S-9 write tap: trace the S-9 workloads' write-family calls and scan every submitted buffer in memory.

Only counters are printed; no traced byte is stored. The scan fails closed:

- every decoded write to a file path is scanned over its whole submitted buffer, whatever it returned
  (a count, an error, ``?`` for a call whose return was not observed, or a restart), and the decoded
  buffer must be exactly the size the call submitted, or the run fails as ``incomplete_buffers``;
- a call left unfinished is resolved when its task's next lifecycle line arrives (or at the end of the
  trace): a decoded file write is scanned as above; a write to a pipe or socket is counted; a bare
  ``????(`` entry is accepted as ``killed_at_entry`` only when that same task's next line is exactly
  ``+++ killed by SIGKILL +++`` (Linux aborts a call whose task is killed at its entry stop:
  ``ptrace_report_syscall_entry`` returns ``fatal_signal_pending`` and ``syscall_trace_enter``
  returns -1, include/linux/ptrace.h and kernel/entry/common.c); anything else is ``unresolved``;
- a resume line with no matching unfinished call, a second unfinished call on one task, an unknown
  lifecycle line, or any other line the parser does not recognise fails the run;
- a task's lifecycle line ends its state, so a later task that reuses the numeric PID starts clean.

The marker inventory is bound to the traced fixtures: each fixture's declared markers must occur in
its own source, and every marker-shaped literal in that source must be declared (``check_inventory``).
``--qualify`` runs live controls under the same strace flags (a plain write, a transient file, and
kills during a delayed write's entry and exit) and the parser must flag each marker.
"""
from __future__ import annotations

import ast
import hashlib
import os
from pathlib import Path
import platform
import collections
import re
import signal
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]

# Each traced fixture and the marker values its own source scans for.
FIXTURES = {
    "tests.test_increment16c8a_db.StorageBoundaries."
    "test_S9_vector_and_hub_material_absent_from_relations_wal_files_and_logs":
        ("SyntheticZirconHubProjection", "SyntheticCeruleanSearchMarker"),
    "tests.test_increment16c8a_db.CrashStorage":
        ("SyntheticCobaltCommitProbe", "SyntheticCobaltMcpCustody", "SyntheticCobaltCliCustody"),
    "tests.test_increment16c6c_db.WorkOwners.test_S5_S9_mixed_workload_storage_and_interrupted_rewrite":
        ("SelenocyanateTransducer", "新型共振耦合超导谐振器", "scopeLeakDetector_47", "quartzlilies",
         "quartzlili", "reflowFixtureQuery_s6c", "fixture-path-s6c-47", "handoffFixtureObjective_s6c",
         "S6CPrivateCoordinationLabel", "S6CPrivateBackupControlReason"),
    "tests.test_increment16c6c_db.RoundThreeMergeProcess":
        ("SyntheticMolybdenumMergeProbe",),
}
# Kept from the earlier list although no traced fixture scans for them (16c-8a retired-name markers).
EXTRA_MARKERS = ("Synthetic speaker Zircon Apricot", "Synthetic addressee Copper Plover",
                 "A synthetic content marker for the retired frame.")
QUALIFY_MARKER = "SyntheticTapQualificationMarker"
# The repository's marker spellings: a whitespace-free literal of one of these shapes in a traced
# fixture's source must be in that fixture's inventory.
MARKER_SHAPE = re.compile(r"^(?:Synthetic[A-Z][A-Za-z]+|S6C[A-Z]\w+|\w*Fixture\w*_s6c|\w+_47|"
                          r"fixture-path-[\w-]+|quartzlil\w*|[A-Z][a-z]+[A-Z][a-z]+Transducer)$")
STRACE = ["strace", "-f", "-q", "-v", "-Y", "-s", "16777216", "-xx", "-yy",
          "-e", "trace=write,writev,pwrite64,pwritev,pwritev2"]

WRITES = ("write", "writev", "pwrite64", "pwritev", "pwritev2")
# -Y names each task's command after its pid, hex-escaped: 7<\x73\x68> write(...).
_LINE = re.compile(r"^(\d+)(?:<((?:\\x[0-9a-f]{2})*)>)?\s+(.*)$")
# -yy decorates a device node with its numbers: 1</dev/null<char 1:3>> (strace 5.16).
_CALL = re.compile(r"^(write|writev|pwrite64|pwritev|pwritev2)\(\d+<([^<>]*)(?:<(?:char|block) \d+:\d+>)?>, (.*)$")
_RETURN = re.compile(r"^(.*)\)\s+= (.*)$")
_RESUMED = re.compile(r"^<\.\.\. (\S+) resumed>(.*)$")
_LIFECYCLE = re.compile(r"^\+\+\+ (exited with \d+|killed by SIG[A-Z0-9]+(?: \(core dumped\))?|"
                        r"superseded by execve in pid \d+) \+\+\+$")
_FLAT = re.compile(r'^"((?:\\x[0-9a-f]{2})*)"(\.\.\.)?, (\d+)(?:,|$)')
_IOV = re.compile(r'iov_base="((?:\\x[0-9a-f]{2})*)"(\.\.\.)?, iov_len=(\d+)')
_NONFILE = ("pipe:", "socket:", "UNIX:", "TCP:", "UDP:", "TCPv6:", "UDPv6:", "NETLINK:", "anon_inode:")


def _hex(text):
    return bytes.fromhex(text.replace("\\x", ""))


def _path(text):
    return os.fsdecode(_hex(text)) if text.startswith("\\x") else text


def submitted(kind, args):
    """The call's submitted bytes and whether they are complete (decoded size equals requested size)."""
    if kind in ("write", "pwrite64"):
        m = _FLAT.match(args)
        if m is None:
            return b"", False
        data = _hex(m[1])
        return data, m[2] is None and len(data) == int(m[3])
    parts = _IOV.findall(args)
    data = b"".join(_hex(p[0]) for p in parts)
    abbreviated = re.search(r", \.\.\.\]", args) is not None    # strace elides a long iovec array
    return data, (bool(parts) and not abbreviated and all(not dots for _b, dots, _n in parts)
                  and len(data) == sum(int(p[2]) for p in parts))


class Scan:
    """Feed strace lines; read ``counters`` after ``finish``."""

    def __init__(self, markers):
        self.markers = tuple(markers)
        self.overlap = max(map(len, self.markers)) - 1
        self.pending, self.tails, self.pids = {}, {}, set()
        self.samples = []      # (reason, line) for the first failures of each kind, for the run log
        self.comm = None
        self.by_command, self.by_path = collections.Counter(), collections.Counter()
        self.c = dict.fromkeys((
            "lines", "writes", "bytes", "pg_fixture_writes", "nonfile_writes", "incomplete_buffers",
            "marker_hits", "unknown_returns", "error_returns", "interrupted_file_inputs_scanned",
            "nonfile_interruptions", "killed_at_entry", "unresolved_interruptions", "unmatched_resumes",
            "unrecognized_lines", "lifecycle_lines", "signal_lines"), 0)

    def _odd(self, counter, reason, line):
        self.c[counter] += 1
        if sum(r == reason for r, _l in self.samples) < 5:
            self.samples.append((reason, line[:400]))

    def feed(self, line):
        line = line.rstrip("\n")
        self.line = line
        if not line.strip():
            return
        self.c["lines"] += 1
        m = _LINE.match(line.strip())
        if m is None:
            self._odd("unrecognized_lines", "no pid", line)
            return
        pid, comm, text = m.groups()
        self.comm = os.fsdecode(_hex(comm)) if comm else "?"
        if text.startswith("--- ") and text.endswith(" ---"):
            self.c["signal_lines"] += 1
            return
        if text.startswith("+++ "):
            life = _LIFECYCLE.match(text)
            self.c["lifecycle_lines"] += 1
            if life is None:
                self._odd("unrecognized_lines", "lifecycle", line)
                self._resolve(pid, None)
            else:
                self._resolve(pid, life[1])
            for key in [k for k in self.tails if k[0] == pid]:
                del self.tails[key]
            return
        if text.endswith("<unfinished ...>"):
            if pid in self.pending:
                self._odd("unresolved_interruptions", "second unfinished", line)
            self.pending[pid] = text.removesuffix("<unfinished ...>").rstrip()
            return
        resumed = _RESUMED.match(text)
        if resumed is not None:
            prior = self.pending.pop(pid, None)
            if prior is None or not prior.startswith(resumed[1] + "("):
                self._odd("unmatched_resumes", "unmatched resume", line)
                return
            text = prior + resumed[2]
        call = _CALL.match(text)
        if call is None:
            self._odd("unrecognized_lines", "call", line)
            return
        done = _RETURN.match(call[3])
        if done is None:
            self._odd("unrecognized_lines", "return", line)
            return
        self._write(pid, call[1], _path(call[2]), done[1], done[2].strip())

    def _write(self, pid, kind, path, args, result):
        if not path.startswith("/"):
            self.c["nonfile_writes"] += 1
            return
        data, complete = submitted(kind, args)
        if not complete:
            self._odd("incomplete_buffers", "incomplete", self.line)
        value = result.split(" ", 1)[0]     # "12", "12 (DELAYED)", "-1 EPIPE (...)", "?", "? ERESTARTSYS ..."
        if value == "?":
            self.c["unknown_returns"] += 1
        elif value.startswith("-") and value[1:].isdigit():
            self.c["error_returns"] += 1
        elif not value.isdigit() or int(value) > len(data):
            self._odd("unrecognized_lines", "return value", self.line)
        self._account(pid, path, data)

    def _account(self, pid, path, data):
        key = (pid, path)
        joined = self.tails.get(key, b"") + data
        self.c["writes"] += 1
        self.c["bytes"] += len(data)
        # PostgreSQL writes of the fixture, wherever its cluster lives (/tmp/upmspg*, or a process
        # fixture's own temporary directory).
        self.c["pg_fixture_writes"] += self.comm == "postgres" and not path.startswith("/dev/")
        self.by_command[self.comm] += 1
        self.by_path["postgres cluster" if path.startswith("/tmp/upmspg") else "device" if path.startswith("/dev/")
                     else "other temporary" if path.startswith(("/tmp/", tempfile.gettempdir() + "/"))
                     else "repository" if path.startswith(str(ROOT) + "/") else "elsewhere"] += 1
        self.pids.add(pid)
        self.c["marker_hits"] += any(marker in joined for marker in self.markers)
        self.tails[key] = joined[-self.overlap:] if self.overlap else b""

    def _resolve(self, pid, life):
        call = self.pending.pop(pid, None)
        if call is None:
            return
        if call == "????(":
            self.c["killed_at_entry" if life == "killed by SIGKILL" else "unresolved_interruptions"] += 1
            return
        parsed = _CALL.match(call)
        if parsed is None:
            self.c["unresolved_interruptions"] += 1
            return
        path = _path(parsed[2])
        if path.startswith(_NONFILE):
            self.c["nonfile_interruptions"] += 1
            return
        if not path.startswith("/"):
            self.c["unresolved_interruptions"] += 1
            return
        data, complete = submitted(parsed[1], parsed[3])
        if not complete:
            self.c["unresolved_interruptions"] += 1
            return
        self.c["interrupted_file_inputs_scanned"] += 1
        self._account(pid, path, data)

    def finish(self):
        for pid in list(self.pending):
            self._resolve(pid, None)
        self.c["writer_processes"] = len(self.pids)
        self.c["writes_by_command"] = dict(sorted(self.by_command.items()))
        self.c["writes_by_path_class"] = dict(sorted(self.by_path.items()))
        return self.c

    def failed(self):
        c = self.c
        return bool(c["marker_hits"] or c["incomplete_buffers"] or c["unresolved_interruptions"]
                    or c["unmatched_resumes"] or c["unrecognized_lines"])


def fixture_node(test_id):
    _package, module, *names = test_id.split(".")
    tree = ast.parse((ROOT / "tests" / f"{module}.py").read_text())
    node = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == names[0])
    if len(names) > 1:
        node = next(n for n in node.body if isinstance(n, ast.FunctionDef) and n.name == names[1])
    return node


def check_inventory():
    """Problems binding each fixture's declared markers to its source (empty when bound)."""
    problems = []
    for test_id, declared in FIXTURES.items():
        node = fixture_node(test_id)
        literals = {n.value for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
        text = "\n".join(literals)
        problems += [f"{test_id}: declared {value!r} absent from source" for value in declared if value not in text]
        problems += [f"{test_id}: marker-shaped literal {value!r} not declared"
                     for value in sorted(literals) if MARKER_SHAPE.match(value) and value not in declared]
    return problems


def all_markers():
    import numpy as np
    values = [v for declared in FIXTURES.values() for v in declared] + list(EXTRA_MARKERS)
    out = {v.encode() for v in values} | {v.lower().encode() for v in values}
    raw = np.random.default_rng(801).normal(size=384).astype("<f4")
    out.add((raw / np.linalg.norm(raw)).tobytes())
    return tuple(sorted(out))


def identities():
    strace = subprocess.run(["strace", "-V"], capture_output=True, text=True).stdout.splitlines()[0]
    return f"kernel={platform.release()} strace={strace!r} python={platform.python_version()}"


def trace(argv, env, markers, on_start=None):
    read_fd, write_fd = os.pipe()
    tracee = subprocess.Popen([*STRACE, "-o", f"/dev/fd/{write_fd}", *argv], env=env, pass_fds=(write_fd,),
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.close(write_fd)
    if on_start is not None:
        on_start(tracee)
    scan = Scan(markers)
    with os.fdopen(read_fd, "r", encoding="ascii", errors="replace") as lines:
        for line in lines:
            scan.feed(line)
    return tracee.wait(), scan.finish(), scan


_CHILD = """
import os, sys, time
path, ready, mode = sys.argv[1:4]
marker = os.environ["TAP_MARKER"].encode()
fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
open(ready, "w").close()
time.sleep(0.5)
os.write(fd, b"control " + (marker if mode != "clean" else b"nothing") + b" end")
os.close(fd)
if mode == "transient":
    os.unlink(path)
"""


def qualify():
    """Live controls; each must give the expected counters under the run's own strace flags."""
    results, ok = [], True
    with tempfile.TemporaryDirectory(prefix="upmstapq") as tmp:
        env = {**os.environ, "TAP_MARKER": QUALIFY_MARKER}
        # entry_kill: killed while held at the write's entry stop (printed "= ?"); exit_kill: killed while
        # held after the write ran (printed with its count and "(DELAYED)").
        cases = (("plain", None, False), ("transient", None, False), ("clean", None, False),
                 ("entry_kill", "delay_enter=3000000", True), ("exit_kill", "delay_exit=3000000", True))
        for name, inject, kill in cases:
            path, ready = os.path.join(tmp, f"{name}.out"), os.path.join(tmp, f"{name}.ready")
            argv = [sys.executable, "-I", "-c", _CHILD, path, ready, "clean" if name == "clean" else name]
            if inject:
                argv = ["-e", f"inject=write:{inject}", *argv]

            def killer(tracee, ready=ready, kill=kill):
                if not kill:
                    return
                deadline = time.monotonic() + 20
                while not os.path.exists(ready) and time.monotonic() < deadline:
                    time.sleep(0.05)
                time.sleep(1.5)   # inside the 3 s injected delay of the marker write
                for child in _children(tracee.pid):
                    os.kill(child, signal.SIGKILL)
            status, c, _scan = trace(argv, env, (QUALIFY_MARKER.encode(),), killer)
            expect_hit = name != "clean"
            passed = (bool(c["marker_hits"]) == expect_hit and not c["unmatched_resumes"]
                      and not c["unrecognized_lines"] and not c["incomplete_buffers"])
            if name == "entry_kill":   # the write never runs; strace prints it with an unknown return
                passed &= c["unknown_returns"] + c["interrupted_file_inputs_scanned"] >= 1
            ok &= passed
            results.append(f"control={name} passed={passed} status={status} " + " ".join(
                f"{k}={v}" for k, v in c.items() if v or k == "marker_hits"))
    return ok, results


def _children(pid):
    """Every descendant PID of ``pid`` (the strace process): the traced child and its threads' owners."""
    found, frontier = [], [pid]
    while frontier:
        parent = frontier.pop()
        try:
            tids = os.listdir(f"/proc/{parent}/task")
        except FileNotFoundError:
            continue
        for tid in tids:
            try:
                kids = Path(f"/proc/{parent}/task/{tid}/children").read_text().split()
            except FileNotFoundError:
                kids = []
            for kid in map(int, kids):
                found.append(kid)
                frontier.append(kid)
    return found


def main(argv):
    os.chdir(ROOT)
    print(identities(), flush=True)
    problems = check_inventory()
    for problem in problems:
        print("inventory:", problem, flush=True)
    if argv[:1] == ["--qualify"]:
        ok, results = qualify()
        print("\n".join(results), flush=True)
        print(f"qualification={'passed' if ok and not problems else 'failed'}", flush=True)
        return int(not ok or bool(problems))
    print(subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip(), flush=True)
    print(len(subprocess.check_output(["git", "--no-optional-locks", "status", "--porcelain"]).splitlines()),
          flush=True)
    paths = subprocess.check_output(["git", "ls-files", "-co", "--exclude-standard", "-z", "src/upms"]).split(b"\0")
    for path in sorted({Path(os.fsdecode(item)) for item in paths if item}
                       | {Path("tests/write_tap.py"), Path("tests/tap_site/sitecustomize.py"),
                          Path("tests/test_increment16c6c_db.py"),
                          Path("tests/test_increment16c8a_db.py")}):
        print(hashlib.sha256(path.read_bytes()).hexdigest(), path)
    sys.stdout.flush()
    # tests/tap_site keeps traced processes dumpable (see its docstring), so no write is hidden from the tracer;
    # its path is absolute because some children (the bootstrap daemon) run in another directory.
    env = {**os.environ, "ORT_DISABLE_TELEMETRY": "1", "PYTHONPATH": f"{ROOT / 'tests' / 'tap_site'}:src:.",
           "PYTHONDONTWRITEBYTECODE": "1", "UPMS_PG_TCP": "0", "UPMS_WRITE_TAP": "1",
           "UPMS_WRITE_TAP_SITE": str(ROOT / "tests" / "tap_site")}
    for name in ("UPMS_PG_BIN", "UPMS_E5_DIR", "UPMS_TOKENIZER_DIR"):
        if not (location := env.get(name)) or not Path(location).is_dir():
            sys.exit(f"Set {name} to the pinned test dependency directory.")
    # One trace per fixture, so each observation is attributed to the fixture that made it; every
    # trace scans for every fixture's markers.
    failed = bool(problems)
    for fixture in argv or list(FIXTURES):
        status, c, scan = trace(["nice", "-n", "19", sys.executable, "-m", "tests", fixture], env, all_markers())
        print(f"fixture={fixture} fixture_status={status} " + " ".join(f"{k}={v}" for k, v in c.items()),
              flush=True)
        for reason, line in scan.samples:
            print(f"sample {reason}: {line}", flush=True)
        failed |= status != 0 or scan.failed() or not c["pg_fixture_writes"]
    return int(failed)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
