# UPMS host confidentiality check

`upms_hostcheck.py` reports host settings that UPMS has no authority over but that can expose what it protects (owner decision D-144). It only reads: it opens files for reading, writes only its report and no bytecode cache, starts no process other than its own check process, and changes no setting; no finding blocks anything. Standard library only; the checks are for Linux, and on any other system every check is reported `UNKNOWN`.

```
python3 -B upms_hostcheck.py --data-dir <UPMS data directory>
python3 -B upms_hostcheck.py --data-dir <dir> --json                     # machine-readable, with the checker's digest, Python version and time
python3 -B upms_hostcheck.py --data-dir <dir> --client-records <path>    # another runtime's session records (repeatable)
python3 -B upms_hostcheck.py --data-dir <dir> --strict                   # exit 1 if a warning or unknown is found
```

| Check | Reports |
| --- | --- |
| `swap` | A swap file is judged by the file system holding it, a partition by its device number (never its name). `OK` only if every storage path under it passes through dm-crypt; `WARN` if one does not. zram, identified by device number, is `OK` without a backing device and is otherwise judged by that device |
| `hibernation` | Judged by where the hibernation image goes: `WARN` for an unencrypted destination, `INFO` for an encrypted one. When the kernel offers hibernation but configures no destination, user-space tools such as systemd choose one, normally an active swap area: `WARN` if an unencrypted swap area is active (D-145), `UNKNOWN` if that cannot be established, otherwise `INFO`; `UNKNOWN` too when a destination cannot be resolved |
| `crash-dumps` | `WARN` when a kernel crash-dump kernel (kdump) is loaded, and when user crash dumps are kept (D-145): UPMS's own processes are not dumped, but the agent runtime holding what UPMS released is. `INFO` only for a discarding handler named by its exact path (`/bin/false`, `/usr/bin/false`, `/bin/true`, `/usr/bin/true`). systemd-coredump (by its standard path) keeps nothing only with both `Storage=none` and `ProcessSizeMax=0` in its effective configuration (D-146), which this check does not reconstruct (D-147): it is `UNKNOWN` when its configuration files (`coredump.conf` and every `coredump.conf.d` entry in `/etc`, `/run`, `/usr/local/lib` and `/usr/lib`) cannot be read, or when a line mentions `storage` and `none` and a line mentions `processsizemax` and `0` (case ignored, continued lines joined, nothing else interpreted), and otherwise warns, noting that a disabling configuration in a form it does not recognize can make the warning a false alarm; both point to `systemd-analyze cat-config systemd/coredump.conf` to confirm. It is never `INFO`. apport, and any other handler, including one whose name resembles a known one, warns |
| `memory-inspection` | `WARN` when `kernel.yama.ptrace_scope` is 0, which exposes the user's other dumpable processes, such as the agent runtime; UPMS's own processes are non-dumpable, and administrators can inspect any process |
| `data-directory` | Judged by the mount visible at the fully resolved path (stacked mounts resolved): `WARN` on a network or any user-space (`fuse*`) file system, or a local one over a network block device (NBD, RBD, DRBD, iSCSI, NVMe over fabrics, Fibre Channel, a loop device on network storage); `INFO`, never `OK`, on a local file system whose device is presented through a recognized local interface, stating that where its blocks are physically stored is not examined (in a virtual machine a disk presented as local can be backed by network storage, D-147); `UNKNOWN` otherwise or when the path or mount cannot be established; a cloud-synchronized folder is recognized by name or marker file (`.megaignore`, `.stfolder`, …), a limited heuristic, `UNKNOWN` when a place it looks cannot be examined |
| `disk-encryption` | `INFO` whether encrypted or not, since UPMS encrypts what it stores itself (D-143); `UNKNOWN` when it cannot be established. Only recognized dm-crypt types count as encryption; integrity and verity layers do not. The cipher cannot be read without administrator rights, so a mapping deliberately set to the null cipher is not detected; every finding that relies on dm-crypt says so (D-147) |
| `external-clients` | `WARN` for each agent runtime's session records found (Codex, OMP, Claude Code, Antigravity, the roots `CODEX_HOME` and `CLAUDE_CONFIG_DIR` relocate, and `--client-records` paths), which hold whatever passed through it, unencrypted and beyond UPMS's correction or deletion; `UNKNOWN` for a place that cannot be examined; otherwise `INFO` listing the places searched |
| `external-backups`, `administrators` | `INFO`, limited heuristics: configured backup tools (Timeshift, Déjà Dup, restic), and accounts in the sudo, wheel or admin group in the local `/etc/passwd` and `/etc/group` (no name-service lookup; network directories and sudoers rules are not examined) |

Each finding is `WARN`, `INFO`, `OK` or `UNKNOWN`, with what it means; every warning and unknown says what the owner can do. A setting that cannot be read, or whose value is not in its expected form, is `UNKNOWN`, never `OK`. The checks run in a separate check process, supervised from outside it under one deadline counted from before they start (`--timeout`, 5 s): each well-formed result (at most 64 KiB and 64 findings) whose acceptance completes before the deadline is kept as it arrives; at the deadline the check process is asked to end, and a check that failed or had not finished, for example on a stalled file system, is `UNKNOWN` while the others are reported as usual. The deadline bounds the report, not the check process's exit: one stuck in an uninterruptible kernel wait is collected whenever it exits, and the report carries a `host-check` note saying so. The checker makes no account or name-service lookup: the home directory comes from `HOME` alone, and without it the client-record and backup searches that need it are `UNKNOWN`. Outside the deadline, touching only the interpreter's and the checker's own files and the output, are the interpreter's start, module loading and argument parsing, and, after the checks, reading the checker's own source for its digest and writing the report.

Tests: `python3 -B -m unittest -v test_upms_hostcheck` (from this directory), against a fake `/proc`, `/sys`, `/etc` and home, with fake device numbers. `TEST_MATRIX.md` maps every source to the tests that supply it absent, denied and malformed. `python3 -B mutants.py` first passes the unchanged checker through the same temporary package (the control) and checks its own classifier on thirty-three packages whose answer is known, then plants 95 single-decision bugs and reports, for each, every failure with its kind, whether it was in the body, its exception and fingerprint, and both reruns. A catch needs the whole suite to load and run as many tests as the control, a behavioral test to fail inside its own body, read from the failure's whole traceback: its first test-module frame is the test method itself, outward of it lies only unittest's route into a test body or subtest, and inward of it no unittest machinery but the assertion helpers, so setup, teardown, cleanups (even those the body runs), unittest's own handling of an exception, and an exception saved in the body and re-raised later by a cleanup or `tearDown` are never the body, and that same failure (the same fingerprint: test, kind, exception, call path through the test module and subtest; failures sharing one fingerprint are not told apart) to recur when the failing tests are rerun against the mutant while the same test's body runs to its end, with no failure, error or skip (a skipped subtest included), when they are rerun against the unchanged checker. Every run starts from freshly recreated package, `TMPDIR`, `CODEX_HOME` and `CLAUDE_CONFIG_DIR` directories, so the two reruns differ only in the checker's bytes as long as the tests keep no state elsewhere and the host does not change between runs: a catch is differential evidence under that assumption, not proof of causation. A run that times out is never a catch: nothing seen before a timeout shows where the run was when it was stopped, so a mutant that would block the report is caught by tests at the wait itself (a fake `waitpid` that fails on a blocking call), and the supervisor tests carry a 10-second alarm that turns a blocking wait into a failure instead of a hang. Anything else is a harness failure, never a catch. Every run has relocated client roots and a `TMPDIR` inside a folder named `Dropbox` in its environment, so a fixture that leaks out of its sandbox fails the control.

This is the standalone form of the check D4 §16.1 specifies for `upmsd`, which runs it in a separate process at every start, every 24 h and on `upms hostcheck`, and shows warnings and unknowns in `upms status`.

The daemon starts this same file without bytecode writes in its private
supervisor mode. Each request on the private pipe runs the existing checker
and returns one JSON report. The supervisor keeps pending child collection
across runs and after the report. The CLI and the standalone entry point use
the same finding formatter.

The supervisor signals readiness before the daemon starts the exchange clock.
The exchange allows the 5 s check deadline plus collection grace and transport
margin. An on-demand request can wait two report intervals if a run is already
under way. On exchange failure the daemon reports every check as `UNKNOWN`,
preserves any pending-child disclosure it received, and starts a fresh
supervisor at the next check. The retired supervisor keeps collecting its own
children after EOF or a broken pipe. The daemon persists only private notice digests
in its data directory. HC-1(c), the whole-entry-point tracer with `upmsd`,
is owed to 16c.

## Daemon entry-point trace (HC-1(c))

`tests.test_increment16c_db.HostEntryPoint` builds `trace_upmsd.c` with the
local C compiler. It starts a private PostgreSQL cluster over a Unix socket,
executes the real `upmsd`, waits for its startup report, and requests a second
report through the owner socket. The trace starts before the daemon's exec.
The tracer identifies the actual supervisor at the kernel exec stop and
applies its syscall allowlist before the supervisor interpreter runs.
The surrounding daemon can keep serving, including the writes needed to
publish its received report and persist notice digests.

The tracer follows forks and threads with ptrace. A daemon process child can perform only launch setup before its declared exec. A child that exits without exec fails the trace. The supervisor can send
output only to its original report pipe. Each checker can send output only
to the pipe created for it, identified by descriptor and kernel pipe identity.
The checker cannot create another process. Linux clone flags distinguish
threads from processes. The read-only allowlist denies write access and
creation flags on opens, file and host mutations, and new executables. An
attempt counts even when the syscall would have failed independently or the
process handles the denial. The tracer keeps per-role syscall totals and
denial numbers. The test checks the number of actual checker processes,
completed check records and the checker digest.

The trace needs Linux x86-64 with `PTRACE_GET_SYSCALL_INFO` and same-user
child tracing. An outer policy can deny ptrace or mask system calls before the
kernel executes them. The tracer does not see vDSO calls, userspace reads or
writes, kernel-only activity, side channels or operations of processes outside
the tree. Its denial policy applies to the report subtree. The tracer counts
the ambient daemon's syscalls to establish ancestry and follows its children,
including bootstrap helpers. It does not classify unrelated daemon syscalls as
host checks. This fixture checks one startup and one request on this host.
