# UPMS host confidentiality check

`upms_hostcheck.py` reports host settings that UPMS has no authority over but that can expose what it protects (owner decision D-144). It only reads: it opens files for reading, starts no other process and changes no setting, and no finding blocks anything. Standard library only; the checks are for Linux, and on any other system every check is reported `UNKNOWN`.

```
python3 upms_hostcheck.py --data-dir <UPMS data directory>
python3 upms_hostcheck.py --data-dir <dir> --json                     # machine-readable
python3 upms_hostcheck.py --data-dir <dir> --client-records <path>    # another runtime's session records (repeatable)
python3 upms_hostcheck.py --data-dir <dir> --strict                   # exit 1 if a warning or unknown is found
```

| Check | Reports |
| --- | --- |
| `swap` | `OK` only if every storage path under a swap area passes through dm-crypt; `WARN` if one does not. zram is `OK` without a backing device and is otherwise judged by that device |
| `hibernation` | Judged by where the hibernation image goes: `WARN` for an unencrypted destination, `INFO` for an encrypted one, `INFO` when the kernel offers hibernation but configures no destination (user-space tools may still choose one) |
| `crash-dumps` | `WARN` when a kernel crash-dump kernel (kdump) is loaded; the user-process dump handler (apport, systemd-coredump) is `INFO`, since UPMS's own processes are not dumped but other clients' can be |
| `memory-inspection` | `WARN` when `kernel.yama.ptrace_scope` is 0, which exposes the user's other dumpable processes, such as the agent runtime; UPMS's own processes are non-dumpable, and administrators can inspect any process |
| `data-directory` | `WARN` on a network or any user-space (`fuse*`) file system, `OK` on a recognized local one, `UNKNOWN` otherwise; a cloud-synchronized folder is recognized by name or marker file (`.megaignore`, `.stfolder`, …), a limited heuristic |
| `disk-encryption` | `INFO` only: UPMS encrypts what it stores itself (D-143) |
| `external-clients` | `WARN` for each agent runtime's session records found (Codex, OMP, Claude Code, and `--client-records` paths), which hold whatever passed through it, unencrypted and beyond UPMS's correction or deletion |
| `external-backups`, `administrators` | `INFO`, limited heuristics: configured backup tools (Timeshift, Déjà Dup, restic), and accounts in the sudo, wheel or admin group (sudoers rules are not examined) |

Each finding is `WARN`, `INFO`, `OK` or `UNKNOWN`, with what it means and what the owner can do. A setting that cannot be read is `UNKNOWN`, never `OK`. The checks run together under one time limit (`--timeout`, 5 s); a check that fails or does not finish in time, for example on a stalled file system, is `UNKNOWN` and the others are reported as usual.

Tests: `python3 -m unittest -v test_upms_hostcheck` (from this directory), against a fake `/proc`, `/sys` and home.

This is the standalone form of the check D4 §16.1 specifies for `upmsd`, which runs it in a separate process at every start, every 24 h and on `upms hostcheck`, and shows warnings and unknowns in `upms status`.
