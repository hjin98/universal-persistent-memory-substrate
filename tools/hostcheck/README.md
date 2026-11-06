# UPMS host confidentiality check

`upms_hostcheck.py` reports host settings that UPMS has no authority over but that can expose what it protects (owner decision D-144). It only reads: it changes no setting, and warnings never block anything. Standard library only; the checks are for Linux.

```
python3 upms_hostcheck.py --data-dir <UPMS data directory>
python3 upms_hostcheck.py --data-dir <dir> --json      # machine-readable
python3 upms_hostcheck.py --data-dir <dir> --strict    # exit 1 if a warning is found
```

| Check | Warns when |
| --- | --- |
| `swap` | A swap file or partition is not on a dm-crypt device (zram is fine) |
| `hibernation` | A resume device is configured, so all of memory is written to disk on hibernation (a warning when swap is unencrypted) |
| `crash-dumps` | A kernel crash-dump kernel (kdump) is loaded; the user-process dump handler (apport, systemd-coredump) is reported as information, since UPMS disables its own dumps but other clients' can be stored |
| `memory-inspection` | `kernel.yama.ptrace_scope` is 0, so any process of the user can read UPMS's memory |
| `data-directory` | The data directory is on a network or user-space file system, or inside a cloud-synchronized folder (by folder name or marker files such as `.megaignore` or `.stfolder`) |
| `disk-encryption` | Never: an unencrypted disk is reported as information only, since UPMS encrypts what it stores itself (D-143) |
| `external-clients` | An agent runtime (Codex, OMP, Claude Code) keeps session records in the home directory, which hold whatever passes through it unencrypted and which UPMS cannot correct or delete |
| `external-backups` | Information only: Timeshift, Déjà Dup or restic are configured and may copy the data directory |
| `administrators` | Information only: other accounts that can act as root |

Each finding is `WARN`, `INFO`, `OK` or `UNKNOWN` (could not be read; nothing is assumed), with what it means and what the owner can do. Tests: `python3 -m unittest -v test_upms_hostcheck` (from this directory), against a fake `/proc` and `/sys`.

This is the standalone form of the check D4 §16.1 specifies for `upmsd`, which runs it at start and on demand and shows the result in `upms status`.
