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
| `hibernation` | Judged by where the hibernation image goes: `WARN` for an unencrypted destination, `INFO` for an encrypted one, `INFO` when the kernel offers hibernation but configures no destination (user-space tools may still choose one) |
| `crash-dumps` | `WARN` when a kernel crash-dump kernel (kdump) is loaded; the user-process dump handler (apport, systemd-coredump) is `INFO`, since UPMS's own processes are not dumped but other clients' can be |
| `memory-inspection` | `WARN` when `kernel.yama.ptrace_scope` is 0, which exposes the user's other dumpable processes, such as the agent runtime; UPMS's own processes are non-dumpable, and administrators can inspect any process |
| `data-directory` | Judged by the mount visible at the fully resolved path (stacked mounts resolved): `WARN` on a network or any user-space (`fuse*`) file system, `OK` on a recognized local one, `UNKNOWN` otherwise or when the path or mount cannot be established; a cloud-synchronized folder is recognized by name or marker file (`.megaignore`, `.stfolder`, …), a limited heuristic, `UNKNOWN` when a place it looks cannot be examined |
| `disk-encryption` | `INFO` only: UPMS encrypts what it stores itself (D-143) |
| `external-clients` | `WARN` for each agent runtime's session records found (Codex, OMP, Claude Code, and `--client-records` paths), which hold whatever passed through it, unencrypted and beyond UPMS's correction or deletion; otherwise `INFO` listing the places searched |
| `external-backups`, `administrators` | `INFO`, limited heuristics: configured backup tools (Timeshift, Déjà Dup, restic), and accounts in the sudo, wheel or admin group in the local `/etc/passwd` and `/etc/group` (no name-service lookup; network directories and sudoers rules are not examined) |

Each finding is `WARN`, `INFO`, `OK` or `UNKNOWN`, with what it means; every warning and unknown says what the owner can do. A setting that cannot be read, or whose value is not in its expected form, is `UNKNOWN`, never `OK`. The checks run in a separate check process, supervised from outside it under one deadline counted from before they start (`--timeout`, 5 s): each well-formed result (at most 64 KiB and 64 findings) whose acceptance completes before the deadline is kept as it arrives; at the deadline the check process is asked to end, and a check that failed or had not finished, for example on a stalled file system, is `UNKNOWN` while the others are reported as usual. The deadline bounds the report, not the check process's exit: one stuck in an uninterruptible kernel wait is collected whenever it exits, and the report carries a `host-check` note saying so.

Tests: `python3 -B -m unittest -v test_upms_hostcheck` (from this directory), against a fake `/proc`, `/sys`, `/etc` and home, with fake device numbers. `TEST_MATRIX.md` maps every source to the tests that supply it absent, denied and malformed. `python3 -B mutants.py` first passes the unchanged checker through the same temporary package (the control) and checks its own classifier on thirteen packages whose answer is known, then plants 50 single-decision bugs and reports, for each, every failure with its kind, phase and exception, and both reruns. A catch needs the whole suite to load and run as many tests as the control, a behavioral test to fail inside its own body, and that same failure to recur when the failing tests are rerun against the mutant while the same test's body runs to its end when they are rerun against the unchanged checker; anything else is a harness failure, never a catch.

This is the standalone form of the check D4 §16.1 specifies for `upmsd`, which runs it in a separate process at every start, every 24 h and on `upms hostcheck`, and shows warnings and unknowns in `upms status`.
