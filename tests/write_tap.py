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
- the arguments after a buffer are bound to the call (``write``: count; ``pwrite64``: count, offset;
  ``writev``: iovcnt; ``pwritev``: iovcnt, offset; ``pwritev2``: iovcnt, offset, flags), and a vector
  printed as ``NULL`` or ``[]`` is complete only with ``iovcnt`` 0 (F-S16CM4-04);
- writes to standard output and error by UPMS's own processes are diagnostics: held in memory until
  the trace ends, never stored, and scanned then for every marker and for every identifier a fixture
  generated at run time and registered through ``register`` (F-S16CM3-05); a diagnostic whose buffer
  is not wholly decoded fails the run (F-S16CM4-06);
- a registration is only the exact message ``register`` writes, by the traced command's own Python
  process (the tracer's direct child, ``root_tracee``), to the null device, with its full length
  returned; any other write starting with its prefix, a descendant's included, fails the run and is
  scanned like every write. Each fixture must make exactly its declared registrations, each with its
  declared identifier types and count (``REGISTRATIONS``, F-S16CM5-06). The registrant is retired
  when the trace reports its process exited or killed, so a later task reusing its PID cannot
  register (F-S16CM6-07). Registered identifiers are sought in every file write: writes made before
  the fixture's registrations are complete are held and scanned when they are (F-S16CM4-05). The one
  exception is typed and placed at file-class granularity: a registered public revision handle may
  occur in a ``postgres`` write to a relation's main fork or a WAL file of a data directory whose
  lock file that role wrote in the trace (``STORAGE_KEY_TYPES``); the same bytes in any other file,
  or written by any other command, are a hit. Which relation, row or column holds the handle is not
  visible in the trace; each allowed occurrence is counted by file class (``allowed_key_occurrences``);
- every marker and identifier is also sought in its lower-case forms;
- what the observer holds between lines (diagnostics, file writes awaiting registration, per-stream
  tails and unfinished calls' text) is capped together at ``RETAIN_CAP``, and one line's text at
  ``LINE_CAP``, beyond which the run fails; held bytes are kept in byte arrays zeroed on release; the
  raw line and the decoded command name are dropped when their line is recorded (F-S16CM6-08);
- the tracer's standard error must drain completely after the traced command ends, or the run fails;
- a line without a ``-Y`` command name fails the run.

Samples of rejected lines, the per-command counters and the tracer's own messages are reported in fixed
categories only (a role from ``ROLE_NAMES``, ``python``, ``unlisted`` or ``missing``; a call or line kind;
a length), never buffers, decoded command names or tracer text.

The marker inventory is bound to the traced fixtures: each fixture's declared markers must occur in
its own source, and every marker-shaped token in that source's string literals, and every
backquoted code identifier there, must be declared (``check_inventory``).
``--qualify`` runs live controls under the same strace flags. Each control is bound to its exit
status, its counters and its effect on the file: a plain write, a transient file, a clean write,
kills during a delayed write's entry and exit, a vector write whose second member the tracer cannot
read (the tap must reject it), a vector with an empty member, an embedded identifier, a generated
identifier registered after it reached standard error, a registration written by a descendant
rather than the traced command (the tap must reject it), and a process that makes itself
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
# Identifier types a fixture may register, each with its exact shape. ``revision``: a public revision
# handle (upms.ids: 128 random bits as 26 lower-case base32 characters).
IDENT_TYPES = {"revision": re.compile(rb"[a-z2-7]{26}")}
# The registrations each fixture must make, in order and exactly: one entry per registration, naming
# the type of each identifier it carries. A traced fixture not named here must make none
# (F-S16CM4-05); a different count of registrations or of identifiers, or an identifier not of its
# declared type, fails the run (F-S16CM5-06).
REGISTRATIONS = {
    "tests.test_increment16c8a_db.StorageBoundaries."
    "test_S9_vector_and_hub_material_absent_from_relations_wal_files_and_logs": (("revision",),),
}
# A registration is exactly one ``write`` by the trusted fixture process (the traced command itself,
# the tracer's one direct child: ``root_tracee``) running Python, to the null device (``/dev/null``,
# char 1:3), whose whole buffer is this prefix followed by NUL-separated identifiers of this grammar,
# and whose result is the buffer's full length. Any other write that starts with the prefix, a
# descendant's included, is malformed and fails the run; it is also scanned like every other write.
REGISTER = b"UPMS-WRITE-TAP-REGISTER\0"
IDENT_MAX = 128
_IDENT = rb"[0-9A-Za-z_-]{8,%d}" % IDENT_MAX
_REGISTRATION = re.compile(re.escape(REGISTER) + _IDENT + rb"(?:\0" + _IDENT + rb")*")
NULL_DEVICE = ("/dev/null", "char 1:3")
# The observer's bounds (F-S16CM4-06, F-S16CM5-07). RETAIN_CAP bounds what it holds from one line to
# the next, summed: diagnostic bytes (until the end), held file-write bytes (until the fixture's
# registrations are complete), per-stream tail bytes (at most ``overlap`` each) and the characters of
# unfinished calls' text awaiting their resumption. More fails the run as ``retention_overflow`` and
# the excess is not kept. LINE_CAP bounds one line's text in characters, both the raw line and a
# resumed call's joined text; a longer line fails the run as ``line_overflow``, is never read whole
# and is not parsed. Every decode and join buffer is built from one such text: a decoded buffer is at
# most LINE_CAP // 4 bytes (each byte is printed as four characters, ``\xNN``) and a scan window at
# most that plus one tail. The tracer's standard error is read in lines of at most TRACER_LINE_CAP
# bytes; a longer one is discarded past its prefix. Those per-line working allocations (the raw line,
# a resumed call's joined text, decoded buffers and scan windows) are bounded by LINE_CAP but not
# counted in RETAIN_CAP: each lives only while its line is recorded, and the observer drops its
# reference to the raw line, the decoded command name and the role when the record ends
# (F-S16CM6-08). Text strings are immutable, so dropping one releases it to the allocator, which
# does not erase it.
RETAIN_CAP = 64 << 20
LINE_CAP = (64 << 20) + (1 << 20)
TRACER_LINE_CAP = 64 << 10
# Seconds to wait for the tracer's standard error to drain after the traced command ends; a drain
# that has not finished by then fails the run as ``drain_incomplete``.
DRAIN_TIMEOUT = 30
# Signals whose default action dumps core (signal(7)).
CORE_SIGNALS = ("SIGABRT", "SIGBUS", "SIGFPE", "SIGILL", "SIGIOT", "SIGQUIT", "SIGSEGV", "SIGSYS", "SIGTRAP",
                "SIGXCPU", "SIGXFSZ")
# Every command a traced fixture is expected to run (strace -Y); any other fails the run, as does a
# line without a command. Reports name only these fixed roles (``python`` for any Python
# interpreter, ``unlisted`` and ``missing`` otherwise), never a decoded command name.
# ``locale``: initdb runs ``locale -a`` to list the host's locales (one pipe write per cluster; tap8
# failed closed on it before it was declared).
ROLE_NAMES = frozenset(("postgres", "pg_ctl", "initdb", "pg_dump", "pg_restore", "pg_basebackup", "pg_controldata",
                        "pg_resetwal", "pg_isready", "locale", "nice", "sh", "dash", "bash", "strace", "upms",
                        "upmsd"))
_PYTHON = re.compile(r"python3?(?:\.\d+)?")
# The one typed allowance for registered identifiers (F-S16CM5-06): a public revision handle is stored
# as a text key, so it may occur in the database's own storage, and only there. It is exempt only in
# a write by a ``postgres`` process to a relation's main fork (any segment, under base/<database>/)
# or a WAL segment (or the temporary file PostgreSQL fills and renames into one) of a data directory
# where a ``postgres`` process wrote its lock file (``postmaster.pid``) in this trace. The same bytes
# anywhere else are a hit: a free-space, visibility or init fork and a shared catalog under global/
# (none holds a table's row data), a temporary relation, a spill file under base/pgsql_tmp, the
# server log, statistics, a dump or backup, or any write by another command. An identifier of any
# other type has no allowance. Declared markers are sought in every write.
# The binding is a file class, not a key occurrence (F-S16CM6-07): a relation file is named by its
# relfilenode, so the trace cannot tell the relation, row or column that holds the handle; a handle
# persisted in an unrelated table of the same database is exempt here and needs the fixture's own
# relation and field check. Each write in which an allowed handle occurs is counted by its file class
# (``allowed_key_occurrences``: ``relation`` or ``wal``), so a run shows whether the allowance was used.
STORAGE_KEY_TYPES = frozenset(("revision",))
STORAGE_ROLE = "postgres"
LOCK_FILE = "postmaster.pid"
_STORAGE = re.compile(r"(?P<data>/.+)/(?:base/\d+/\d+(?:\.\d+)?"
                      r"|(?P<wal>pg_wal/(?:[0-9A-F]{24}|xlogtemp\.\d+)))")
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
_CALL = re.compile(r"^(?P<kind>write|writev|pwrite64|pwritev|pwritev2)\((?P<fd>\d+)<(?P<path>[^<>]*)"
                   r"(?:<(?P<device>(?:char|block) \d+:\d+)>)?>, (?P<args>.*)$")
_RETURN = re.compile(r"^(.*)\)\s+= (.*)$")
_RESUMED = re.compile(r"^<\.\.\. (\S+) resumed>(.*)$")
_LIFECYCLE = re.compile(r"^\+\+\+ (exited with \d+|killed by SIG[A-Z0-9]+(?: \(core dumped\))?|"
                        r"superseded by execve in pid \d+) \+\+\+$")
# The arguments after the buffer, bound to the call (strace 5.16 src/io.c: SYS_FUNC(write), pwrite,
# writev and do_pwritev; counts are PRINT_VAL_U "%llu", offsets "%lld", pwritev2's flags printflags
# over rwf_flags with "RWF_???" for unknown bits). Anything else, a missing argument or a suffix,
# leaves the buffer incomplete (F-S16CM4-04).
_FLAG = r"(?:0|RWF_[A-Z]+(?:\|RWF_[A-Z]+)*(?:\|0x[0-9a-f]+)?|0x[0-9a-f]+ /\* RWF_\?\?\? \*/)"
_SUFFIX = {"write": re.compile(r", (\d+)$"), "pwrite64": re.compile(r", (\d+), -?\d+$"),
           "writev": re.compile(r", (\d+)$"), "pwritev": re.compile(r", (\d+), -?\d+$"),
           "pwritev2": re.compile(r", (\d+), -?\d+, " + _FLAG + "$")}
_FLAT = re.compile(r'^"((?:\\x[0-9a-f]{2})*)"(\.\.\.)?')
_IOV = re.compile(r'\{iov_base=(?:"((?:\\x[0-9a-f]{2})*)"(\.\.\.)?|(0x[0-9a-f]+|NULL)), iov_len=(\d+)\}')
_NONFILE = ("pipe:", "socket:", "UNIX:", "TCP:", "UDP:", "TCPv6:", "UDPv6:", "NETLINK:", "anon_inode:")


def _hex(text):
    return bytearray.fromhex(text.replace("\\x", ""))


def role(comm):
    """The fixed role reported for a ``-Y`` command name (``None`` when the line carries none)."""
    if comm is None:
        return "missing"
    if _PYTHON.fullmatch(comm):
        return "python"
    return comm if comm in ROLE_NAMES else "unlisted"


def forms(values):
    """Each needle with its lower-case forms: ASCII-lowered bytes and, for UTF-8 text, the text lowered."""
    out = set()
    for value in values:
        value = bytes(value)
        out |= {value, value.lower()}
        try:
            out.add(value.decode().lower().encode())
        except UnicodeDecodeError:
            pass
    return tuple(sorted(out))


def _zero(buffers):
    for buffer in buffers:
        buffer[:] = bytes(len(buffer))
        del buffer[:]


def _path(text):
    return os.fsdecode(bytes(_hex(text))) if text.startswith("\\x") else text


def submitted(kind, args):
    """The call's submitted bytes and whether they are complete (decoded size equals requested size)."""
    if kind in ("write", "pwrite64"):
        m = _FLAT.match(args)
        if m is None:
            return bytearray(), False
        data = _hex(m[1])
        tail = _SUFFIX[kind].fullmatch(args, m.end())
        return data, m[2] is None and tail is not None and len(data) == int(tail[1])
    return _vector(kind, args)


def _why_incomplete(kind, args):
    """A fixed category for an incomplete buffer: elided, a bad suffix, or a short vector."""
    if kind in ("write", "pwrite64"):
        m = _FLAT.match(args)
        if m is None:
            return "unquoted"
        if m[2] is not None:
            return "elided"
        return "suffix" if _SUFFIX[kind].fullmatch(args, m.end()) is None else "length"
    return "vector"


def _vector(kind, args):
    """A writev-family array, parsed whole: ``[{iov_base=..., iov_len=N}, ...]`` and the call's own
    suffix (``iovcnt`` for writev, ``iovcnt, offset`` for pwritev, ``iovcnt, offset, flags`` for
    pwritev2).

    Anything outside that grammar (an array printed as an address, an elided or partly read array
    with its address comment) is incomplete, as is a member printed as an address with a nonzero
    length or a member count other than ``iovcnt``. strace prints a null array pointer as ``NULL``
    and a zero-length array at a valid address as ``[]`` (src/util.c ``print_array_ex``); both submit
    nothing when ``iovcnt`` is 0 and are then complete."""
    data, complete, count, pos = bytearray(), True, 0, 1
    if args.startswith("NULL"):
        pos = 4
    elif not args.startswith("["):
        return data, False
    elif args.startswith("[]"):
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
    tail = _SUFFIX[kind].fullmatch(args, pos)
    return data, complete and tail is not None and int(tail[1]) == count


def bounded_lines(stream, cap):
    """Each line of ``stream`` (text or bytes) as ``(line, whole)``, never reading more than ``cap + 1``
    units of one line at a time. A line longer than ``cap`` yields only its first 64 units with
    ``whole`` false, and the rest of it is read and discarded (F-S16CM5-07)."""
    newline = "\n" if isinstance(stream.read(0), str) else b"\n"
    while True:
        line = stream.readline(cap + 1)
        if not line:
            return
        if len(line) <= cap or line.endswith(newline):
            yield line, True
            continue
        yield line[:64], False
        while line and not line.endswith(newline):
            line = stream.readline(cap + 1)


def _cmdline(pid):
    """A process's ``/proc`` command line, or None when it cannot be read (gone, or not ours)."""
    try:
        return Path(f"/proc/{pid}/cmdline").read_bytes()
    except OSError:
        return None


def root_tracee(tracer_pid, timeout=10.0):
    """The PID, as strace prints it, of the tracer's one direct child: the traced command, which keeps
    its PID across exec (``nice`` execs the interpreter). ``None`` when no single child appears within
    ``timeout`` seconds; no registration is then accepted (F-S16CM5-06). A child still sharing the
    tracer's command line (one of strace's own forks) is not the traced command."""
    deadline = time.monotonic() + timeout
    while True:
        kids = set()
        try:
            for tid in os.listdir(f"/proc/{tracer_pid}/task"):
                kids.update(Path(f"/proc/{tracer_pid}/task/{tid}/children").read_text().split())
        except FileNotFoundError:
            return None
        # strace forks short-lived probe children at startup (ptrace feature tests); a fork that has
        # not executed anything shares the tracer's command line, and an exited one has none. Only a
        # child running its own command is the traced command (tap13: a probe was once taken).
        # The tracer's own command line is empty for a moment after its exec, so it is read on each
        # pass and nothing is judged against an empty one (closure8's failed control).
        own = _cmdline(tracer_pid)
        if own is None:
            return None
        kids = {kid for kid in kids if _cmdline(kid) not in (None, b"", own)} if own else set()
        if len(kids) == 1:
            return kids.pop()
        if len(kids) > 1 or time.monotonic() >= deadline:
            return None
        time.sleep(0.01)


def destination(path):
    """``file``, ``nonfile`` or ``unknown`` for a descriptor's strace decoration."""
    if path.startswith("/"):
        return "file"
    if path.startswith(_NONFILE):
        return "nonfile"
    return "unknown"


def storage_class(path):
    """The file class of a storage path for ``allowed_key_occurrences``: ``wal`` or ``relation``."""
    m = _STORAGE.fullmatch(path)
    return "wal" if m is not None and m["wal"] else "relation"


def register(*identifiers):
    """Under the tap, name identifiers a fixture generated at run time; outside it, nothing.

    Each identifier must match the registration grammar (8 to 128 ASCII letters, digits, ``_`` or
    ``-``), under the tap or not, so a fixture cannot register a value the tap would not recognise.
    The registration is one traced ``write`` of the exact message to the null device, checked for its
    full length; the tap accepts it only in that form, only from the traced command's own process
    (call this from the fixture's main thread) and only with the identifier types and count the
    fixture declares (``REGISTRATIONS``). File writes made before it are held (bounded by
    ``RETAIN_CAP``) and scanned for the identifiers once the fixture's registrations are complete;
    diagnostics are held until the trace ends."""
    values = [str(i).encode() for i in identifiers]
    if not all(re.fullmatch(_IDENT, value) for value in values):
        raise ValueError("a write-tap identifier must match the registration grammar")
    if os.environ.get("UPMS_WRITE_TAP") != "1" or not values:
        return
    message = REGISTER + b"\0".join(values)
    fd = os.open(os.devnull, os.O_WRONLY)
    try:
        if os.write(fd, message) != len(message):
            raise OSError("short write-tap registration")
    finally:
        os.close(fd)


def occurrences(stream, needle, start):
    """How many times ``needle`` occurs in ``stream`` with its end after ``start``."""
    count, at = 0, stream.find(needle, max(0, start - len(needle) + 1))
    while at >= 0:
        count, at = count + 1, stream.find(needle, at + 1)
    return count


class Scan:
    """Feed strace lines; read ``counters`` after ``finish``.

    ``registrations`` is the registrations the traced fixture must make (a ``REGISTRATIONS`` value);
    ``None`` (unit and qualification controls) accepts any number of untyped registrations, which
    have no storage allowance, and holds every file write until ``finish``. ``trusted`` is the PID
    (as strace prints it) of the only process whose registration is accepted (``root_tracee``);
    ``None`` accepts none. It is retired when the trace reports that process exited or killed."""

    def __init__(self, markers, registrations=None, trusted=None):
        self.markers = forms(markers)
        self.expected = registrations
        self.trusted = trusted
        self.identifiers = self.unexempt = self.allowed = ()
        self.allowed_keys = collections.Counter()      # occurrences of an allowed handle in storage
        self.overlap = max(max(map(len, self.markers)), IDENT_MAX) - 1
        self.pending, self.pending_roles, self.tails, self.pids, self.data_dirs = {}, {}, {}, set(), set()
        self.samples = []      # (reason, summary) for the first failures of each kind, for the run log
        self.comm = self.role = None
        self.line = ""
        self.by_command, self.by_path = collections.Counter(), collections.Counter()
        self.ends_by_command, self.commands = collections.Counter(), set()
        self.registered, self.exempt = set(), set()
        # Writes to cluster storage need holding before registration only when some expected
        # identifier has no storage allowance (always, for untyped registrations).
        self.hold_storage = registrations is None or any(
            kind not in STORAGE_KEY_TYPES for entry in registrations for kind in entry)
        # What the observer holds between lines, zeroed when released and counted in ``held``
        # against RETAIN_CAP: Python diagnostics until the end, file writes until the registrations
        # are complete, per-stream tails, and unfinished calls' text.
        self.diagnostics, self.retained, self.held = collections.defaultdict(bytearray), \
            collections.defaultdict(bytearray), 0
        self.c = dict.fromkeys((
            "lines", "writes", "bytes", "pg_fixture_writes", "nonfile_writes", "incomplete_buffers",
            "marker_hits", "identifier_hits", "unknown_returns", "error_returns",
            "interrupted_file_inputs_scanned", "nonfile_interruptions", "killed_at_entry",
            "unresolved_interruptions", "unmatched_resumes", "unrecognized_lines", "lifecycle_lines",
            "signal_lines", "core_signal_deaths", "unknown_roles", "missing_commands", "diagnostic_writes",
            "diagnostic_bytes", "incomplete_diagnostics", "diagnostic_hits", "registrations",
            "malformed_registrations", "registration_mismatch", "registered_identifiers", "storage_writes",
            "storage_writes_unscanned", "retained_bytes_peak", "retention_overflow", "line_chars_peak",
            "line_overflow", "drain_incomplete"), 0)

    @property
    def retaining(self):
        return self.expected is None or self.c["registrations"] < len(self.expected)

    def _odd(self, counter, reason, line):
        self.c[counter] += 1
        if sum(r == reason for r, _l in self.samples) < 5:
            self.samples.append((reason, summary(line)))

    def _admit(self, size):
        """Count ``size`` more held units against RETAIN_CAP; false (the run fails) when over it."""
        if self.held + size > RETAIN_CAP:
            if not self.c["retention_overflow"]:
                self._odd("retention_overflow", "retention cap", self.line)
            return False
        self.held += size
        self.c["retained_bytes_peak"] = max(self.c["retained_bytes_peak"], self.held)
        return True

    def _hold(self, buffer, data):
        if self._admit(len(data)):
            buffer += data

    def _pop_pending(self, pid):
        call = self.pending.pop(pid, None)
        self.pending_roles.pop(pid, None)
        if call is not None:
            self.held -= len(call)
        return call

    def _drop_tail(self, key):
        tail = self.tails.pop(key, None)
        if tail is None:
            return bytearray()
        self.held -= len(tail)
        return tail

    def overlong(self):
        """A line longer than LINE_CAP: it fails the run and is not parsed (``bounded_lines``)."""
        self.c["lines"] += 1
        self._odd("line_overflow", "line cap", "")

    def feed(self, line):
        """Record one trace line. Its raw text, decoded command name and role are dropped when the
        record ends, whatever it found, so no line outlives its record (F-S16CM6-08)."""
        try:
            self._record(line)
        finally:
            self._forget()

    def _forget(self):
        self.line, self.comm, self.role = "", None, None

    def _record(self, line):
        line = line.rstrip("\n")
        if len(line) > LINE_CAP:
            self.overlong()
            return
        self.line = line
        if not line.strip():
            return
        self.c["lines"] += 1
        m = _LINE.match(line.strip())
        if m is None:
            self._odd("unrecognized_lines", "no pid", line)
            return
        pid, comm, text = m.groups()
        self.comm = os.fsdecode(bytes(_hex(comm))) if comm else None
        self.role = role(self.comm)
        if self.role == "missing":
            self._odd("missing_commands", "no command", line)
        else:
            self.commands.add(self.role)        # a fixed category, never the decoded name
            if self.role == "unlisted":
                self._odd("unknown_roles", "role", line)      # counts lines (F-S16CM7-08)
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
                self.ends_by_command[f"{self.role} {end[0]}{' ' + end[2] if end[0] == 'killed' else ''}"] += 1
                if end[0] == "killed" and (end[2] in CORE_SIGNALS or "core dumped" in life[1]):
                    self._odd("core_signal_deaths", "core signal", line)
            # The registrant's process has ended (or its end is unrecognised): a later task that
            # reuses its PID cannot register (F-S16CM6-07). An execve by another of its threads does
            # not end it.
            if pid == self.trusted and (life is None or not life[1].startswith("superseded")):
                self.trusted = None
            for key in [k for k in self.tails if k[0] == pid]:
                _zero((self._drop_tail(key),))
            return
        if text.endswith("<unfinished ...>"):
            if self._pop_pending(pid) is not None:
                self._odd("unresolved_interruptions", "second unfinished", line)
            call = text.removesuffix("<unfinished ...>").rstrip()
            if self._admit(len(call)):
                self.pending[pid], self.pending_roles[pid] = call, self.role
            return
        resumed = _RESUMED.match(text)
        if resumed is not None:
            prior = self._pop_pending(pid)
            if prior is None or not prior.startswith(resumed[1] + "("):
                self._odd("unmatched_resumes", "unmatched resume", line)
                return
            if len(prior) + len(resumed[2]) > LINE_CAP:
                self._odd("line_overflow", "line cap", "")
                return
            text = prior + resumed[2]
        self.c["line_chars_peak"] = max(self.c["line_chars_peak"], len(text))
        call = _CALL.match(text)
        if call is None:
            self._odd("unrecognized_lines", "call", line)
            return
        done = _RETURN.match(call["args"])
        if done is None:
            self._odd("unrecognized_lines", "return", line)
            return
        self._write(pid, call["kind"], int(call["fd"]), _path(call["path"]), call["device"], done[1],
                    done[2].strip())

    def _diagnostic(self, pid, fd, kind, args):
        """Standard output and error of UPMS's own processes, held until the trace ends; one whose
        buffer is not wholly decoded fails the run (F-S16CM4-06)."""
        if fd not in (1, 2) or self.role != "python":
            return
        data, complete = submitted(kind, args)
        self.c["diagnostic_writes"] += 1
        self.c["diagnostic_bytes"] += len(data)
        if not complete:
            self._odd("incomplete_diagnostics", "incomplete diagnostic", self.line)
        self._hold(self.diagnostics[(pid, fd)], data)
        _zero((data,))

    def _register(self, pid, kind, path, device, data, complete, result):
        """True when the write is exactly the trusted fixture process's registration (``register``).
        Its identifiers are then sought; each is exempt in cluster storage only when the registration
        has the declared count and the identifier its declared storage-key type (F-S16CM5-06)."""
        if not (pid == self.trusted and kind == "write" and (path, device) == NULL_DEVICE
                and self.role == "python" and complete
                and result == str(len(data)) and _REGISTRATION.fullmatch(data)):
            return False
        values = [bytes(i) for i in data[len(REGISTER):].split(b"\0")]
        types = (None,) * len(values)
        if self.expected is not None:
            index = self.c["registrations"]
            declared = self.expected[index] if index < len(self.expected) else ()
            if len(values) == len(declared) and all(IDENT_TYPES[kind].fullmatch(value)
                                                    for kind, value in zip(declared, values)):
                types = declared
            else:
                self._odd("registration_mismatch", "registration shape", self.line)
        self.c["registrations"] += 1
        self.registered.update(values)
        self.exempt.update(v for v, kind in zip(values, types) if kind in STORAGE_KEY_TYPES)
        self.identifiers = forms(self.registered)
        self.unexempt = forms(self.registered - self.exempt)
        self.allowed = forms(self.exempt)
        if not self.retaining:
            self._release()
        return True

    def _storage(self, path):
        """True for a write by a ``postgres`` process to a relation or WAL file of a data directory
        whose lock file a ``postgres`` process wrote in this trace (``STORAGE_KEY_TYPES``)."""
        if self.role != STORAGE_ROLE:
            return False
        m = _STORAGE.fullmatch(path)
        return m is not None and m["data"] in self.data_dirs

    def _write(self, pid, kind, fd, path, device, args, result):
        where = destination(path)
        if where == "unknown":
            self._odd("unrecognized_lines", "decoration", self.line)
            return
        self._diagnostic(pid, fd, kind, args)
        if where == "nonfile":
            self.c["nonfile_writes"] += 1
            return
        data, complete = submitted(kind, args)
        try:
            if data.startswith(REGISTER):
                if self._register(pid, kind, path, device, data, complete, result):
                    return
                self._odd("malformed_registrations", "registration", self.line)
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
        finally:
            _zero((data,))

    def _account(self, pid, path, data):
        key = (pid, path)
        prior = self._drop_tail(key)
        joined = prior + data
        self.c["writes"] += 1
        self.c["bytes"] += len(data)
        # PostgreSQL writes of the fixture, wherever its cluster lives (/tmp/upmspg*, or a process
        # fixture's own temporary directory).
        self.c["pg_fixture_writes"] += self.role == "postgres" and not path.startswith("/dev/")
        self.by_command[self.role] += 1
        self.by_path["postgres cluster" if path.startswith("/tmp/upmspg") else "device" if path.startswith("/dev/")
                     else "other temporary" if path.startswith(("/tmp/", tempfile.gettempdir() + "/"))
                     else "repository" if path.startswith(str(ROOT) + "/") else "elsewhere"] += 1
        self.pids.add(pid)
        self.c["marker_hits"] += any(marker in joined for marker in self.markers)
        if self.role == STORAGE_ROLE and os.path.basename(path) == LOCK_FILE:
            self.data_dirs.add(os.path.dirname(path))
        # Registered identifiers: a write made before the fixture's registrations are complete is held
        # and scanned when they are (``_release``); a later one is scanned now (F-S16CM4-05). In
        # cluster storage only identifiers without the storage allowance are sought (F-S16CM5-06).
        storage = self._storage(path)
        self.c["storage_writes"] += storage
        if self.retaining:
            if self.hold_storage or not storage:
                self._hold(self.retained[(*key, storage)], data)
            else:       # neither held nor scanned for identifiers: no allowed occurrence is counted
                self.c["storage_writes_unscanned"] += 1
        else:
            needles = self.unexempt if storage else self.identifiers
            self.c["identifier_hits"] += any(ident in joined for ident in needles)
            if storage:
                self._allow(path, joined, len(prior))
        tail = joined[-self.overlap:]
        if self._admit(len(tail)):
            self.tails[key] = tail
        else:
            _zero((tail,))
        _zero((prior, joined))

    def _allow(self, path, stream, start):
        """Count each occurrence of an allowed handle that ends after ``start`` once, so one in the tail
        carried from an earlier write is not counted again and held writes count as scanned ones do
        (F-S16CM7-08). A page written twice counts twice: these are written bytes, not stored values."""
        if count := sum(occurrences(stream, ident, start) for ident in self.allowed):
            self.allowed_keys[storage_class(path)] += count

    def _release(self):
        """Scan the held file writes for every registered identifier (those in cluster storage for
        identifiers without the storage allowance), then zero and drop them."""
        for (_pid, path, storage), stream in self.retained.items():
            needles = self.unexempt if storage else self.identifiers
            self.c["identifier_hits"] += any(ident in stream for ident in needles)
            if storage:
                self._allow(path, stream, 0)
            self.held -= len(stream)
        _zero(self.retained.values())
        self.retained.clear()

    def _resolve(self, pid, life):
        """Settle a task's unfinished call under the role of the task that made it."""
        role = self.pending_roles.get(pid)
        call = self._pop_pending(pid)
        if call is None:
            return
        current, self.role = self.role, role
        try:
            self._settle(pid, life, call)
        finally:
            self.role = current

    def _settle(self, pid, life, call):
        # Each unresolved interruption is sampled with a fixed reason: the pending call's kind and
        # how its task ended (a signal name, "exited", "execve" or "trace end"), never its buffer.
        end = ("trace end" if life is None else life.split(" (")[0].replace("killed by ", "")
               if life.startswith("killed by ") else "exited" if life.startswith("exited") else "execve")
        if call == "????(":
            if life == "killed by SIGKILL":
                self.c["killed_at_entry"] += 1
            else:
                self._odd("unresolved_interruptions", f"interrupted entry, end {end}", self.line)
            return
        parsed = _CALL.match(call)
        if parsed is None:
            self._odd("unresolved_interruptions", f"interrupted unparsed call, end {end}", self.line)
            return
        path = _path(parsed["path"])
        where = destination(path)
        if where == "unknown":
            self._odd("unresolved_interruptions", f"interrupted {parsed['kind']} decoration, end {end}", self.line)
            return
        self._diagnostic(pid, int(parsed["fd"]), parsed["kind"], parsed["args"])
        if where == "nonfile":
            self.c["nonfile_interruptions"] += 1
            return
        data, complete = submitted(parsed["kind"], parsed["args"])
        try:
            if data.startswith(REGISTER):      # an interrupted registration is never one
                self._odd("malformed_registrations", "registration", self.line)
            if not complete:
                self._odd("unresolved_interruptions",
                          f"interrupted {parsed['kind']} incomplete {_why_incomplete(parsed['kind'], parsed['args'])}, "
                          f"end {end}", self.line)
                return
            self.c["interrupted_file_inputs_scanned"] += 1
            self._account(pid, path, data)
        finally:
            _zero((data,))

    def finish(self):
        for pid in list(self.pending):
            self._resolve(pid, None)
        self._release()
        if self.expected is not None and self.c["registrations"] != len(self.expected):
            self.c["registration_mismatch"] = 1
        needles = (*self.markers, *self.identifiers)
        self.c["registered_identifiers"] = len(self.registered)
        self.c["diagnostic_hits"] = sum(any(n in stream for n in needles) for stream in self.diagnostics.values())
        _zero(self.diagnostics.values())
        _zero(self.tails.values())
        self.diagnostics.clear()
        self.tails.clear()
        self.held = 0
        # No raw line, decoded command name or role survives finish (F-S16CM6-08); ``commands`` keeps
        # only their fixed roles.
        self._forget()
        self.c["allowed_key_occurrences"] = dict(sorted(self.allowed_keys.items()))
        self.c["writer_processes"] = len(self.pids)
        self.c["writes_by_command"] = dict(sorted(self.by_command.items()))
        self.c["writes_by_path_class"] = dict(sorted(self.by_path.items()))
        self.c["ends_by_command"] = dict(sorted(self.ends_by_command.items()))
        self.c["commands"] = sorted(self.commands)
        return self.c

    def failed(self):
        c = self.c
        return bool(c["marker_hits"] or c["identifier_hits"] or c["incomplete_buffers"]
                    or c["unresolved_interruptions"] or c["unmatched_resumes"] or c["unrecognized_lines"]
                    or c["core_signal_deaths"] or c["unknown_roles"] or c["missing_commands"]
                    or c["diagnostic_hits"] or c["incomplete_diagnostics"] or c["malformed_registrations"]
                    or c["registration_mismatch"] or c["retention_overflow"] or c["line_overflow"]
                    or c["drain_incomplete"] or c.get("tracer_failures"))


def summary(line):
    """A rejected line reduced to fixed categories: its command's role, its call or line kind (one
    of the traced calls, ``resumed``, ``lifecycle``, ``signal``, ``entry`` or ``other``) and its length;
    never a buffer or a decoded command name (F-S16CM4-06)."""
    m = _LINE.match(line.strip())
    if m is None:
        return f"unparsed length={len(line)}"
    text = m[3]
    if text.startswith("<... "):
        kind = "resumed"
    elif text.startswith("+++ "):
        kind = "lifecycle"
    elif text.startswith("--- "):
        kind = "signal"
    elif text.startswith("????("):
        kind = "entry"
    else:
        head = re.match(r"(\w+)\(", text)
        kind = head[1] if head and head[1] in WRITES else "other"
    return f"command={role(os.fsdecode(bytes(_hex(m[2]))) if m[2] else None)} kind={kind} length={len(line)}"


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


def trace(argv, env, markers, on_start=None, registrations=None):
    read_fd, write_fd = os.pipe()
    # The tracer's own messages (and the traced program's standard error, which it shares) are read
    # from a pipe and kept only as fixed categories; no line or fragment of one is stored.
    import threading
    tracee = subprocess.Popen([*STRACE, "-o", f"/dev/fd/{write_fd}", *argv], env=env, pass_fds=(write_fd,),
                              stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    os.close(write_fd)
    # The traced command is the tracer's direct child; only it may register (F-S16CM5-06).
    trusted = root_tracee(tracee.pid)
    kinds = collections.Counter()
    drained = threading.Event()

    def drain():
        for raw, whole in bounded_lines(tracee.stderr, TRACER_LINE_CAP):
            message = raw.decode("ascii", "replace").rstrip("\n")
            # An overlong line keeps only its prefix; an overlong strace message is not one the tap knows.
            kinds["strace unrecognized" if not whole and message.startswith("strace: ")
                  else _tracer_kind(message)] += 1
        drained.set()
    reader = threading.Thread(target=drain, daemon=True)
    reader.start()
    if on_start is not None:
        on_start(tracee)
    scan = Scan(markers, registrations, trusted)
    with os.fdopen(read_fd, "r", encoding="ascii", errors="replace") as lines:
        for line, whole in bounded_lines(lines, LINE_CAP):
            if whole:
                scan.feed(line)
            else:
                scan.overlong()
    status = tracee.wait()
    # The diagnostic drain must finish: ``drained`` is set only when the reader reaches the end of
    # the stream, so a reader still running after DRAIN_TIMEOUT, or one that ended in an error,
    # fails the run (F-S16CM5-07).
    reader.join(DRAIN_TIMEOUT)
    scan.c["drain_incomplete"] = int(not drained.is_set())
    counts = scan.finish()
    counts["tracer_messages"] = dict(sorted(kinds.items()))
    # A traced program's own standard error also lands here when strace runs it; strace's attach and
    # permission failures and any strace message the tap does not know fail the run.
    scan.c["tracer_failures"] = sum(v for k, v in kinds.items() if k in TRACER_FAILURES)
    return status, counts, scan


# strace 5.16 src/strace.c, dispatch_event: seen when a kill races an injected delay (qualification).
_DELAYED_WAIT = re.compile(r"strace: dispatch_event: pid \d+ has delayed wait data set already")
TRACER_FAILURES = ("strace failure", "strace unrecognized")


def _tracer_kind(message):
    """A fixed category for a line of the tracer's standard error, never any of its text (F-S16CM4-06):
    a line that does not start ``strace: `` is the traced program's own; a known notice is counted;
    an attach or permission failure, or any other strace message, fails the run."""
    if not message.startswith("strace: "):
        return "program stderr line"
    if _DELAYED_WAIT.fullmatch(message):
        return "strace notice: delayed wait data"
    if re.match(r"strace: .*(?:Operation not permitted|ptrace|attach|Cannot|Could not)", message):
        return "strace failure"
    return "strace unrecognized"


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
elif mode == "foreign":               # a descendant, not the traced command, writes a registration
    import subprocess
    subprocess.run([sys.executable, "-I", "-c", "import os; os.write(os.open(os.devnull, os.O_WRONLY), "
                    "b'UPMS-WRITE-TAP-REGISTER\\\\0foreignregistrant01')"], check=True)
    os.write(fd, b"control nothing end")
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
    "foreign": (None, False, 0, {"marker_hits": 0, "registrations": 0, "malformed_registrations": 1}, "clean",
                False),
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
        status, c, scan = trace(["nice", "-n", "19", sys.executable, "-m", "tests", fixture], env, all_markers(),
                                registrations=REGISTRATIONS.get(fixture, ()))
        print(f"fixture={fixture} fixture_status={status} " + " ".join(f"{k}={v}" for k, v in c.items()),
              flush=True)
        for reason, line in scan.samples:
            print(f"sample {reason}: {line}", flush=True)
        failed |= status != 0 or scan.failed() or not c["pg_fixture_writes"]
    return int(failed)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
