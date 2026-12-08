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
- a task's lifecycle line ends its state, so a later task that reuses the numeric PID starts clean;
- a vector write is complete only when its whole array is decoded: every member quoted, each member's
  decoded size equal to its ``iov_len`` (a member strace prints as an address counts only when its
  length is zero), no elided array, and the member count equal to ``iovcnt`` (F-S16CM3-03);
- every descriptor decoration is classified once: an absolute path is a file, a known pipe, socket or
  anonymous-inode prefix is not, and anything else fails the run;
- a death by a core-generating signal fails the run: the tap site leaves traced processes dumpable, and
  a dump would run the host's core handler outside the trace (F-S16CM3-04);
- writes to standard output and error by UPMS's own processes are diagnostics: held in memory until
  the trace ends, never stored, and scanned then for every marker and for every identifier a fixture
  generated at run time and registered through ``register`` (F-S16CM3-05).

Samples of rejected lines record their reason, command, call name and length, never their buffers.

The marker inventory is bound to the traced fixtures: each fixture's declared markers must occur in
its own source, and every marker-shaped token in that source's string literals, and every
backquoted code identifier there, must be declared (``check_inventory``).
``--qualify`` runs live controls under the same strace flags. Each control is bound to its exit
status, its counters and its effect on the file: a plain write, a transient file, a clean write,
kills during a delayed write's entry and exit, a vector write whose second member the tracer cannot
read (the tap must reject it), a vector with an empty member, an embedded identifier, a generated
identifier registered after it reached standard error, and a process that makes itself
non-dumpable (the tap must reject it rather than pass it).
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
        ("SyntheticZirconHubProjection", "SyntheticCeruleanSearchMarker", "ZirconKernel"),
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
QUALIFY_IDENT = "TapQualifyKernel"
# A traced write of exactly this prefix and NUL-separated identifiers registers them (``register``).
REGISTER = b"UPMS-WRITE-TAP-REGISTER\0"
# Signals whose default action dumps core (signal(7)).
CORE_SIGNALS = ("SIGABRT", "SIGBUS", "SIGFPE", "SIGILL", "SIGIOT", "SIGQUIT", "SIGSEGV", "SIGSYS", "SIGTRAP",
                "SIGXCPU", "SIGXFSZ")
# Every command a traced fixture is expected to run (strace -Y); any other fails the run.
# ``locale``: initdb runs ``locale -a`` to list the host's locales (one pipe write per cluster; tap8
# failed closed on it before it was declared).
ROLES = re.compile(r"^(?:python3?(?:\.\d+)?|postgres|pg_ctl|initdb|pg_dump|pg_restore|pg_basebackup|"
                   r"pg_controldata|pg_resetwal|pg_isready|locale|nice|sh|dash|bash|strace|upms|upmsd)$")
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
_CALL = re.compile(r"^(write|writev|pwrite64|pwritev|pwritev2)\((\d+)<([^<>]*)(?:<(?:char|block) \d+:\d+>)?>, (.*)$")
_RETURN = re.compile(r"^(.*)\)\s+= (.*)$")
_RESUMED = re.compile(r"^<\.\.\. (\S+) resumed>(.*)$")
_LIFECYCLE = re.compile(r"^\+\+\+ (exited with \d+|killed by SIG[A-Z0-9]+(?: \(core dumped\))?|"
                        r"superseded by execve in pid \d+) \+\+\+$")
_FLAT = re.compile(r'^"((?:\\x[0-9a-f]{2})*)"(\.\.\.)?, (\d+)(?:,|$)')
_IOV = re.compile(r'\{iov_base=(?:"((?:\\x[0-9a-f]{2})*)"(\.\.\.)?|(0x[0-9a-f]+|NULL)), iov_len=(\d+)\}')
_IOVCNT = re.compile(r", (\d+)(?:, |$)")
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
    return _vector(args)


def _vector(args):
    """A writev-family array, parsed whole: ``[{iov_base=..., iov_len=N}, ...], iovcnt[, ...]``.

    Anything outside that grammar (an array printed as an address, an elided or partly read array
    with its address comment) is incomplete, as is a member printed as an address with a nonzero
    length or a member count other than ``iovcnt``."""
    data, complete, count, pos = b"", True, 0, 1
    if not args.startswith("["):
        return data, False
    if args.startswith("[]"):
        pos = 2
    else:
        while True:
            m = _IOV.match(args, pos)
            if m is None:
                return data, False
            count += 1
            length = int(m[4])
            if m[1] is not None:
                chunk = _hex(m[1])
                complete &= m[2] is None and len(chunk) == length
                data += chunk
            else:
                complete &= length == 0      # an unread member submits nothing only when empty
            pos = m.end()
            if args.startswith(", {", pos):
                pos += 2
                continue
            if args.startswith("]", pos):
                pos += 1
                break
            return data, False
    tail = _IOVCNT.match(args, pos)
    return data, complete and tail is not None and int(tail[1]) == count


def destination(path):
    """``file``, ``nonfile`` or ``unknown`` for a descriptor's strace decoration."""
    if path.startswith("/"):
        return "file"
    if path.startswith(_NONFILE):
        return "nonfile"
    return "unknown"


def register(*identifiers):
    """Under the tap, name identifiers a fixture generated at run time; outside it, nothing.

    The registration is itself a traced write (to the null device), so it reaches the tap in the
    trace; diagnostics written before it are still scanned, since they are held until the end."""
    if os.environ.get("UPMS_WRITE_TAP") != "1" or not identifiers:
        return
    fd = os.open(os.devnull, os.O_WRONLY)
    try:
        os.write(fd, REGISTER + b"\0".join(str(i).encode() for i in identifiers))
    finally:
        os.close(fd)


class Scan:
    """Feed strace lines; read ``counters`` after ``finish``."""

    def __init__(self, markers):
        self.markers = tuple(markers)
        self.overlap = max(map(len, self.markers)) - 1
        self.pending, self.tails, self.pids = {}, {}, set()
        self.samples = []      # (reason, summary) for the first failures of each kind, for the run log
        self.comm = None
        self.by_command, self.by_path = collections.Counter(), collections.Counter()
        self.ends_by_command, self.commands = collections.Counter(), set()
        self.registered, self.diagnostics = set(), collections.defaultdict(bytearray)
        self.c = dict.fromkeys((
            "lines", "writes", "bytes", "pg_fixture_writes", "nonfile_writes", "incomplete_buffers",
            "marker_hits", "unknown_returns", "error_returns", "interrupted_file_inputs_scanned",
            "nonfile_interruptions", "killed_at_entry", "unresolved_interruptions", "unmatched_resumes",
            "unrecognized_lines", "lifecycle_lines", "signal_lines", "core_signal_deaths", "unknown_roles",
            "diagnostic_writes", "diagnostic_bytes", "diagnostic_hits", "registrations",
            "registered_identifiers"), 0)

    def _odd(self, counter, reason, line):
        self.c[counter] += 1
        if sum(r == reason for r, _l in self.samples) < 5:
            self.samples.append((reason, summary(line)))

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
        if comm and self.comm not in self.commands:
            self.commands.add(self.comm)
            if not ROLES.match(self.comm):
                self._odd("unknown_roles", "role", line)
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
                end = life[1].split(" ")
                self.ends_by_command[f"{self.comm} {end[0]}{' ' + end[2] if end[0] == 'killed' else ''}"] += 1
                if end[0] == "killed" and (end[2] in CORE_SIGNALS or "core dumped" in life[1]):
                    self._odd("core_signal_deaths", "core signal", line)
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
        done = _RETURN.match(call[4])
        if done is None:
            self._odd("unrecognized_lines", "return", line)
            return
        self._write(pid, call[1], int(call[2]), _path(call[3]), done[1], done[2].strip())

    def _diagnostic(self, pid, fd, kind, args):
        """Standard output and error of UPMS's own processes, held until the trace ends."""
        if fd not in (1, 2) or not self.comm.startswith("python"):
            return
        data, _complete = submitted(kind, args)
        self.c["diagnostic_writes"] += 1
        self.c["diagnostic_bytes"] += len(data)
        self.diagnostics[(pid, fd)] += data

    def _write(self, pid, kind, fd, path, args, result):
        where = destination(path)
        if where == "unknown":
            self._odd("unrecognized_lines", "decoration", self.line)
            return
        self._diagnostic(pid, fd, kind, args)
        if where == "nonfile":
            self.c["nonfile_writes"] += 1
            return
        data, complete = submitted(kind, args)
        if data.startswith(REGISTER) and complete:
            self.c["registrations"] += 1
            self.registered.update(i for i in data[len(REGISTER):].split(b"\0") if i)
            return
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
        path = _path(parsed[3])
        where = destination(path)
        if where == "unknown":
            self.c["unresolved_interruptions"] += 1
            return
        self._diagnostic(pid, int(parsed[2]), parsed[1], parsed[4])
        if where == "nonfile":
            self.c["nonfile_interruptions"] += 1
            return
        data, complete = submitted(parsed[1], parsed[4])
        if not complete:
            self.c["unresolved_interruptions"] += 1
            return
        self.c["interrupted_file_inputs_scanned"] += 1
        self._account(pid, path, data)

    def finish(self):
        for pid in list(self.pending):
            self._resolve(pid, None)
        needles = (*self.markers, *self.registered)
        self.c["registered_identifiers"] = len(self.registered)
        self.c["diagnostic_hits"] = sum(any(n in bytes(stream) for n in needles)
                                        for stream in self.diagnostics.values())
        self.diagnostics.clear()
        self.c["writer_processes"] = len(self.pids)
        self.c["writes_by_command"] = dict(sorted(self.by_command.items()))
        self.c["writes_by_path_class"] = dict(sorted(self.by_path.items()))
        self.c["ends_by_command"] = dict(sorted(self.ends_by_command.items()))
        self.c["commands"] = sorted(self.commands)
        return self.c

    def failed(self):
        c = self.c
        return bool(c["marker_hits"] or c["incomplete_buffers"] or c["unresolved_interruptions"]
                    or c["unmatched_resumes"] or c["unrecognized_lines"] or c["core_signal_deaths"]
                    or c["unknown_roles"] or c["diagnostic_hits"] or c.get("tracer_failures"))


def summary(line):
    """A rejected line without its buffers: command, call or line kind, and length."""
    m = _LINE.match(line.strip())
    if m is None:
        return f"unparsed length={len(line)}"
    comm = os.fsdecode(_hex(m[2])) if m[2] else "?"
    head = re.match(r"(<\.\.\. \w+ resumed>|\+\+\+ \w+|--- \w+|\w+)", m[3])
    return f"command={comm} kind={head[1] if head else '?'} length={len(line)}"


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
        # Whole literals, the tokens inside them (an f-string fragment or a sentence) and backquoted
        # code identifiers (F-S16CM3-05).
        tokens = set(literals) | {t for v in literals for t in re.findall(r"[\w-]+", v)}
        quoted = {t for v in literals for t in re.findall(r"`([^`\s]+)`", v)}
        problems += [f"{test_id}: marker-shaped literal {value!r} not declared"
                     for value in sorted(tokens) if MARKER_SHAPE.match(value) and value not in declared]
        problems += [f"{test_id}: backquoted identifier {value!r} not declared"
                     for value in sorted(quoted) if value not in declared]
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
    core = Path("/proc/sys/kernel/core_pattern").read_text().split(" ", 1)[0].strip()
    scope = Path("/proc/sys/kernel/yama/ptrace_scope").read_text().strip() if Path(
        "/proc/sys/kernel/yama/ptrace_scope").exists() else "absent"
    return (f"kernel={platform.release()} strace={strace!r} python={platform.python_version()}"
            f" core_pattern_handler={core!r} yama_ptrace_scope={scope}")


def trace(argv, env, markers, on_start=None):
    read_fd, write_fd = os.pipe()
    # The tracer's own messages (and the traced program's standard error, which it shares) are read
    # from a pipe and kept only as sanitized classes; no line is stored.
    import threading
    tracee = subprocess.Popen([*STRACE, "-o", f"/dev/fd/{write_fd}", *argv], env=env, pass_fds=(write_fd,),
                              stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    os.close(write_fd)
    kinds = collections.Counter()

    def drain():
        for raw in tracee.stderr:
            kinds[_tracer_kind(raw.decode("ascii", "replace").rstrip("\n"))] += 1
    reader = threading.Thread(target=drain, daemon=True)
    reader.start()
    if on_start is not None:
        on_start(tracee)
    scan = Scan(markers)
    with os.fdopen(read_fd, "r", encoding="ascii", errors="replace") as lines:
        for line in lines:
            scan.feed(line)
    status = tracee.wait()
    reader.join(30)
    counts = scan.finish()
    counts["tracer_messages"] = dict(sorted(kinds.items()))
    # A traced program's own standard error also lands here when strace runs it; only strace's own
    # attach and permission failures fail the run.
    scan.c["tracer_failures"] = sum(v for k, v in kinds.items() if k.startswith("strace failure"))
    return status, counts, scan


def _tracer_kind(message):
    if re.match(r"strace: .*(?:Operation not permitted|ptrace|attach|Cannot|Could not)", message):
        return "strace failure: " + re.sub(r"\d+|'[^']*'|\"[^\"]*\"", "#", message)[:120]
    if message.startswith("strace: "):
        return "strace notice: " + re.sub(r"\d+|'[^']*'|\"[^\"]*\"", "#", message)[:120]
    return "program stderr line"


_CHILD = """
import ctypes, os, secrets, sys, time
path, ready, mode = sys.argv[1:4]
marker = os.environ["TAP_MARKER"].encode()
ident = os.environ["TAP_IDENT"].encode()
fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
open(ready, "w").close()
time.sleep(0.5)


class Iovec(ctypes.Structure):
    _fields_ = [("base", ctypes.c_void_p), ("len", ctypes.c_size_t)]


def writev(*members):
    array = (Iovec * len(members))(*members)
    return ctypes.CDLL(None, use_errno=True).writev(fd, array, len(members))


body = b"control " + marker + b" end"
if mode == "partial_vector":          # the second member points at an unmapped page
    first = ctypes.create_string_buffer(body, len(body))
    writev(Iovec(ctypes.cast(first, ctypes.c_void_p), len(body)), Iovec(16, 64))
elif mode == "zero_member":
    first = ctypes.create_string_buffer(body, len(body))
    empty = ctypes.create_string_buffer(b"", 1)
    writev(Iovec(ctypes.cast(first, ctypes.c_void_p), len(body)), Iovec(ctypes.cast(empty, ctypes.c_void_p), 0))
elif mode == "embedded":
    os.write(fd, b"text with `" + ident + b"` inside")
elif mode == "generated":             # a generated identifier reaches stderr, then is registered
    value = secrets.token_hex(12).encode()
    os.write(2, b"diagnostic " + value + b"\\n")
    os.write(fd, b"control nothing end")
    null = os.open(os.devnull, os.O_WRONLY)
    os.write(null, b"UPMS-WRITE-TAP-REGISTER\\0" + value)
elif mode == "nondumpable":           # what a hardened process does when it skips the tap site
    ctypes.CDLL(None).prctl(4, 0, 0, 0, 0)
    os.write(fd, body)
else:
    os.write(fd, b"control " + (marker if mode != "clean" else b"nothing") + b" end")
os.close(fd)
if mode in ("transient", "embedded"):
    os.unlink(path)
"""

# name: (strace injection, kill, expected status, expected counters, expected file content or None
# for absent, whether the tap must reject the run).
CONTROLS = {
    "plain": (None, False, 0, {"marker_hits": 1, "incomplete_buffers": 0}, "marker", False),
    "transient": (None, False, 0, {"marker_hits": 1, "incomplete_buffers": 0}, None, False),
    "clean": (None, False, 0, {"marker_hits": 0, "incomplete_buffers": 0}, "clean", True),
    "entry_kill": ("delay_enter=3000000", True, -9, {"marker_hits": 1, "unknown_returns": 1}, "", False),
    "exit_kill": ("delay_exit=3000000", True, -9, {"marker_hits": 1, "unknown_returns": 0}, "marker", False),
    "partial_vector": (None, False, 0, {"incomplete_buffers": 1, "marker_hits": 1}, "marker", False),
    "zero_member": (None, False, 0, {"incomplete_buffers": 0, "marker_hits": 1}, "marker", False),
    "embedded": (None, False, 0, {"marker_hits": 1}, None, False),
    "generated": (None, False, 0, {"marker_hits": 0, "registrations": 1, "diagnostic_hits": 1}, "clean", False),
    "nondumpable": (None, False, 0, {}, "marker", False),
}


def qualify():
    """Live controls; each must give its expected status, counters and file effect, and every
    control except ``clean`` must make the tap reject its run."""
    results, ok = [], True
    with tempfile.TemporaryDirectory(prefix="upmstapq") as tmp:
        env = {**os.environ, "TAP_MARKER": QUALIFY_MARKER, "TAP_IDENT": QUALIFY_IDENT}
        texts = {"marker": f"control {QUALIFY_MARKER} end".encode(), "clean": b"control nothing end", "": b""}
        for name, (inject, kill, status_expected, expected, effect, clean) in CONTROLS.items():
            path, ready = os.path.join(tmp, f"{name}.out"), os.path.join(tmp, f"{name}.ready")
            argv = [sys.executable, "-I", "-c", _CHILD, path, ready, name]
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
            status, c, scan = trace(argv, env, (QUALIFY_MARKER.encode(), QUALIFY_IDENT.encode()), killer)
            on_file = Path(path).read_bytes() if os.path.exists(path) else None
            passed = (status == status_expected
                      and all(c[k] == v for k, v in expected.items())
                      and c["unresolved_interruptions"] == 0 and c["unmatched_resumes"] == 0
                      and on_file == (None if effect is None else texts[effect])
                      and scan.failed() == (not clean))
            if name == "nondumpable":   # opaque to the tracer: rejected as unparsed or incomplete lines
                passed &= c["marker_hits"] == 0 and c["unrecognized_lines"] + c["incomplete_buffers"] >= 1
            else:
                passed &= c["unrecognized_lines"] == 0
            ok &= passed
            results.append(f"control={name} passed={passed} status={status} file="
                           f"{'absent' if on_file is None else len(on_file)} rejected={scan.failed()} " + " ".join(
                f"{k}={v}" for k, v in c.items() if v or k == "marker_hits"))
            for reason, line in scan.samples:
                results.append(f"sample {name} {reason}: {line}")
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
