# UPMS Slice 1a-core increment 16c-8a round three: Claude independent review

- Reviewer: Claude (Opus 5.5), reviewing Sol's (Codex, GPT-6.2) work; different model family. SSDP 7.2.1.
- Date: 6 December 2026.
- Subject: commit `e97d2a3` ("Increment 16c-8a round three: the confirming review's three Low items (Sol)"), as merged into `upms-increment-16c-merged` (merge `49cef5f`; tip at review `83e8c3d`).
- Governing text: D4 0.77 and evidence 1.79 (D-208); predecessor record `UPMS_Slice_1a_Core_Increment_16c8a_Claude_Independent_Review_2.md` (findings R2-01 to R2-03, Low).
- Why this record exists: the round-three commit says it was checked against the round-two record before commit, but no record was filed. The recomputed closure ledger (`.dev/wip/i16c/closure/LEDGER-after-16c8.md`) listed that as a process gap.

## Inputs

| Input | Identity |
| --- | --- |
| `tests/write_tap.py` | SHA-256 `684072af74e1779425576da2fb85b53ed4f613e305291cd788ffb1c8ed4c8420` (equal to the README's value and to the run log's header) |
| Round-three logs (untracked, builder work tree) | `.dev/wt8a/.dev/wip/s8a/r3-write-tap-repeat.log`, `r3-mutant-final.log`, `r3-migration*.log`, `r3-regression-final.log` |
| Whole suite on the merged tree | `.dev/runs/m20` at `1d04652` (contains `e97d2a3`): `tests.test_migrate` 16 tests OK; `tests.test_increment16c_db.LongCapture` OK |
| Rerun after the merge reconciliation | `.dev/runs/m21` (tree equal to `83e8c3d` in the files run): `LongCapture` OK |

## Findings against round two

| Finding | Repair | Evidence | Status |
| --- | --- | --- | --- |
| R2-01 (`c16c_r2_no_unit_key_renewal` anchor stale after the margin became `LEASE_RENEWAL_MARGIN`) | Anchor updated; the test now patches `worker.os._exit` inside its own `with` block and asserts no watchdog exit was requested, so an expired lease fails the test instead of ending the suite | `r3-mutant-final.log`: killed by `test_R2_02_megabyte_capture_renews_keys_and_continues` at the new assertion (`r2_reason=long_capture_watchdog_requested_exit`, `test_increment16c_db.py:577`) | Closed |
| R2-02 (write tap lived in an untracked folder; README digest wrong) | Tool moved to `tests/write_tap.py`; README gives its correct SHA-256 and how to run it | Digest checked by hand; `r3-write-tap-repeat.log` ran the moved tool: `writes=22008`, `writer_processes=164`, `incomplete_buffers=0`, `marker_hits=0`, `unresolved_interruptions=0` | Closed, with limit L-1 |
| R2-03 (migration 0043 on a violating row should refuse with a typed error and leave the schema unchanged) | `migrate_connection` maps only a `CheckViolation` on `event_observed_time_precision` during version 43 to `schema_unsupported{reason=observed_precision, migration_version, constraint}`; any other violation re-raises | `test_migrate.ObservedTimeUpgrade.test_R2_03_0043_refuses_inconsistent_observation_and_keeps_version_41`: exact error, version stays 41, row unchanged, no migration record, no constraint; passes in m20 | Closed |

## Recorded limits (no new finding)

- **L-1 (Low, inspectability).** The write-tap run logs stay in the builder's untracked work tree (`.dev/wt8a/.dev/wip/s8a/`), and the README no longer names them. The run was at `fd72773` with six uncommitted paths, not at the merged tip. The S-9 evidence is reproducible from `tests/write_tap.py` but its realized record is not retained in the repository.
- **L-2.** The tap remains a separate, recorded tool over four workloads, not a suite test (as round two recorded).

## Verdict

**PASS** for round three's scope: R2-01, R2-02 and R2-03 are closed. Acceptance of 16c-8a and of 16c remains the owner's.
