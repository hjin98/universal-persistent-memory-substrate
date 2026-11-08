# UPMS tests

Unit and contract tests for `src/upms`. They run against a real PostgreSQL 16 server: each run initializes a throwaway cluster with the profile's settings (data checksums, synchronous commit, `wal_level=replica`), and each test class gets a fresh migrated database. All data is synthetic.

## Environment

The pinned environment is the conda-forge lock in `probes/gate0/conda-explicit.txt` plus `probes/gate0/pip-freeze.txt`. The author keeps it in the git-ignored `.dev/env`:

```bash
CONDA_NO_PLUGINS=true conda create -p ENV --override-channels -c conda-forge --file probes/gate0/conda-explicit.txt
```

```bash
ENV/bin/python -m pip install --no-deps -r <(grep -v '^packaging @' probes/gate0/pip-freeze.txt)
```

## Running

From the repository root:

```bash
UPMS_PG_BIN=ENV/bin PYTHONPATH=src:. ENV/bin/python -m tests
```

The cluster listens on a Unix-domain socket. In a sandbox that forbids creating Unix sockets, add `UPMS_PG_TCP=1` to listen on 127.0.0.1 at a free port instead. The claims these tests make do not depend on the transport; the profile's socket-only setting is exercised by `probes/gate0/p1_migrations.py`.

## What maps to the evidence specification

| Test | Evidence 1.38 case or D4 clause |
| --- | --- |
| `test_committer.Commits.test_same_request_returns_first_result` | T10 (a) |
| `test_committer.Commits.test_same_request_other_arguments_conflicts` | T10 (b) |
| `test_committer.Fencing` | T10 (e) |
| `test_structure.Roles` | S-1, for the database roles; S-5, schema part |
| `test_committer.Commits.test_protected_values_sealed` | S-5, for the tables written so far |
| `test_migrate` | D4 §5.4 |
| `test_committer.KeyCacheBounds` | D4 §15 cache bound and barrier drop (S-7 part) |

These are partial realizations: T10 (c), (d) and (f), S-1's process-configuration part, and S-7's other parts need later increments (`src/upms/README.md`).
