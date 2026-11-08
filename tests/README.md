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

| Test | Evidence 1.40 case or D4 0.38 clause | Part realized |
| --- | --- | --- |
| `test_committer.Commits.test_same_request_returns_first_result`, `test_capture.Capture.test_same_request_is_one_event` | T10 (a) | In-process committer and capture |
| `test_committer.Commits.test_same_request_other_arguments_conflicts` | T10 (b) | In-process |
| `test_capture.Capture.test_ingestion_identity`, `CaptureRepairs.test_f10_duplicate_delivery_at_full_quota` | T10 (c) | Direct capture; session-bound capture not yet built |
| `test_outbox.Outbox.test_duplicate_delivery_has_one_effect` | T10 (d) | A test effect table stands in for the indexer's postings |
| `test_committer.Fencing` | T10 (e) | Two committers in one process, not two `upmsd` processes |
| `test_outbox.Outbox.test_failed_position_blocks_successors` | T10 (f) | As (d) |
| `test_structure.Roles` | S-1 (database roles), S-5 (schema part) | No process configuration yet |
| `test_capture.Capture.test_no_plaintext_in_canonical_tables`, `CaptureRepairs.test_f05_no_plaintext_digest_is_stored` | S-5 | Tables written so far |
| `test_authz` | S-4 and D4 §7.1–§7.2 | No correction state or barriers yet |
| `test_capture.Capture.test_limits_refuse_before_storage` | C-1 | Inline text; no file input |
| `test_logged`, `test_recovery_log` | RL-1 (d)–(j) | File copies stand in for the off-site service; restore not built |
| `test_logged.StartupVoid` | RL-1(n), start-up half (D4 0.38 §14.2(d)) | The restore half needs restore, not yet built |
| `test_logged.ContainedScope` | D4 0.38 §14.4's containment, as restore will record it | Recorded directly; restore not yet built |
| `test_release` | T02 and T63 parts (§13): rights, fencing, the bounded wait, exposure; tenant and session binding | No send owner process, no `C_ref`/`E_ref` accounting yet |
| `test_migrate` | D4 §5.4 | — |
| `test_committer.KeyCacheBounds`, `ReviewRepairs.test_f02_*` | D4 §15 cache bound and barrier drop (S-7 part) | — |

None of these is a full qualification of its case; each realizes the part named.
