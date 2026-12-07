"""Scan strace write buffers in memory and emit only coverage counters."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys

import numpy as np

root = Path(__file__).resolve().parents[1]
os.chdir(root)
env = {
    **os.environ, "ORT_DISABLE_TELEMETRY": "1",
    "PYTHONPATH": "src:.", "PYTHONDONTWRITEBYTECODE": "1", "UPMS_PG_TCP": "0",
}
markers = tuple(
    marker.encode() for marker in (
        "SelenocyanateTransducer", "selenocyanatetransducer", "新型共振耦合超导谐振器", "scopeLeakDetector_47",
        "scopeleakdetector_47", "quartzlilies", "quartzlili", "reflowFixtureQuery_s6c", "fixture-path-s6c-47",
        "handoffFixtureObjective_s6c", "SyntheticZirconHubProjection",
        "syntheticzirconhubprojection", "SyntheticCeruleanSearchMarker", "syntheticceruleansearchmarker",
        "SyntheticCobaltCommitProbe", "syntheticcobaltcommitprobe",
        "SyntheticCobaltMcpCustody", "SyntheticCobaltCliCustody",
        "Synthetic speaker Zircon Apricot", "Synthetic addressee Copper Plover",
        "A synthetic content marker for the retired frame.",

    )
)
raw = np.random.default_rng(801).normal(size=384).astype("<f4")
markers += ((raw / np.linalg.norm(raw)).tobytes(),)
overlap = max(map(len, markers)) - 1

print(subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip(), flush=True)
print(len(subprocess.check_output(["git", "--no-optional-locks", "status", "--porcelain"]).splitlines()), flush=True)
paths = subprocess.check_output(["git", "ls-files", "-co", "--exclude-standard", "-z", "src/upms"]).split(b"\0")
for path in sorted({Path(os.fsdecode(item)) for item in paths if item}
                   | {Path(__file__), Path("tests/test_increment16c6c_db.py"), Path("tests/test_increment16c8a_db.py")}):
    print(hashlib.sha256(path.read_bytes()).hexdigest(), path)
sys.stdout.flush()

for name in ("UPMS_PG_BIN", "UPMS_E5_DIR", "UPMS_TOKENIZER_DIR"):
    if not (location := env.get(name)) or not Path(location).is_dir():
        sys.exit(f"Set {name} to the pinned test dependency directory.")

read_fd, write_fd = os.pipe()
fixtures = sys.argv[1:] or [
    "tests.test_increment16c8a_db.StorageBoundaries.test_S9_vector_and_hub_material_absent_from_relations_wal_files_and_logs",
    "tests.test_increment16c8a_db.CrashStorage",
    "tests.test_increment16c6c_db.WorkOwners.test_S5_S9_mixed_workload_storage_and_interrupted_rewrite",
    "tests.test_increment16c6c_db.RoundThreeMergeProcess",
]
# -q, not -qq: keep the "+++ killed by SIGKILL +++" lines that close an undecoded entry (below).
cmd = ["strace", "-f", "-q", "-v", "-s", "16777216", "-xx", "-yy",
       "-e", "trace=write,writev,pwrite64,pwritev,pwritev2", "-o", f"/dev/fd/{write_fd}",
       "nice", "-n", "19", sys.executable, "-m", "tests", *fixtures]
tracee = subprocess.Popen(cmd, env=env, pass_fds=(write_fd,), stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL)
os.close(write_fd)
pending, tails, pids = {}, {}, set()
calls = byte_count = truncated = leaks = pg_writes = killed_at_entry = 0
file_write = re.compile(r"^(write|writev|pwrite64|pwritev|pwritev2)\(\d+<([^>]+)>, (.*)\)\s+= (\d+)$")
buffers = re.compile(r'"((?:\\x[0-9a-f]{2})*)"')
with os.fdopen(read_fd, "r", encoding="ascii", errors="replace") as trace:
    for line in trace:
        match = re.match(r"^(\d+)\s+(.*)$", line.strip())
        if match is None:
            continue
        pid, call = match.groups()
        if call.startswith("+++ killed by SIGKILL") and pending.get(pid) == "????(":
            # strace could not read the syscall number at an entry stop because the task was
            # being killed. A task killed at syscall entry never runs the call: Linux's
            # ptrace_report_syscall_entry returns fatal_signal_pending(), and syscall_trace_enter
            # then aborts the call ("That must prevent normal entry so no system call is made",
            # include/linux/ptrace.h). No byte of it reached a file. Any other undecoded or
            # unfinished entry stays unresolved below.
            del pending[pid]
            killed_at_entry += 1
            continue
        if call.endswith("<unfinished ...>"):
            pending[pid] = call.removesuffix("<unfinished ...>").rstrip()
            continue
        if call.startswith("<... ") and " resumed>" in call:
            _, current = call.split(" resumed>", 1)
            call = pending.pop(pid, "") + current
        match = file_write.match(call)
        if match is None:
            continue
        kind, path, args, count = match.groups()
        if path.startswith(r"\x"):
            path = os.fsdecode(bytes.fromhex(path.replace(r"\x", "")))
        if not path.startswith("/"):
            continue
        count = int(count)
        if count == 0:
            continue
        writes = b"".join(bytes.fromhex(data.replace("\\x", "")) for data in buffers.findall(args))
        if len(writes) < count:
            truncated += 1
        fields = (pid, path)
        data = tails.get(fields, b"") + writes[:count]
        calls += 1
        byte_count += count
        pg_writes += path.startswith("/tmp/upmspg")
        pids.add(pid)
        leaks += any(marker in data for marker in markers)
        tails[fields] = data[-overlap:]
status = tracee.wait()
# A kill can leave a syscall entry without an exit. For identifiable file
# descriptors, scan every submitted byte, including any that the OS may
# have written before the kill. Require a complete decoded input buffer.
interrupted = re.compile(r"^(write|writev|pwrite64|pwritev|pwritev2)\(\d+<([^>]+)>, (.*)$")
scanned_interruptions = nonfile_interruptions = unresolved_interruptions = 0
for pid, call in pending.items():
    parsed = interrupted.match(call)
    if parsed is None:
        unresolved_interruptions += 1
        continue
    kind, path, args = parsed.groups()
    if path.startswith(r"\x"):
        path = os.fsdecode(bytes.fromhex(path.replace(r"\x", "")))
    if path.startswith(("pipe:", "socket:", "UNIX:", "TCP:", "UDP:")):
        nonfile_interruptions += 1
        continue
    if not path.startswith("/"):
        unresolved_interruptions += 1
        continue
    if kind in ("write", "pwrite64"):
        size = re.match(r'^"(?:\\x[0-9a-f]{2})*", (\d+)(?:,|$)', args)
        requested = int(size[1]) if size is not None else None
    else:
        requested = sum(map(int, re.findall(r"iov_len=(\d+)", args))) if "]" in args else None
    writes = b"".join(bytes.fromhex(data.replace("\\x", "")) for data in buffers.findall(args))
    if requested is None or len(writes) != requested:
        unresolved_interruptions += 1
        continue
    leaks += any(marker in tails.get((pid, path), b"") + writes for marker in markers)
    scanned_interruptions += 1
print(f"fixture_status={status} writes={calls} bytes={byte_count} writer_processes={len(pids)}"
      f" pg_fixture_writes={pg_writes} incomplete_buffers={truncated} marker_hits={leaks}"
      f" interrupted_file_inputs_scanned={scanned_interruptions} nonfile_interruptions={nonfile_interruptions}"
      f" killed_at_entry={killed_at_entry} unresolved_interruptions={unresolved_interruptions}")
sys.exit(int(status != 0 or leaks != 0 or truncated != 0 or not pg_writes or bool(unresolved_interruptions)))
