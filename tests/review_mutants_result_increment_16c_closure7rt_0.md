# Write tap probe-child mutant, driver v6

- Aggregate status: **PASS** (at least one mutant, every selected label accounted, every mutant killed at its binding, the live inputs and the snapshot unchanged: True); inputs pinned at start {"bindings": "0509c79fd94041b626a00fe8436e87abbc360d47af14ce28c3e2ea78f90ac4cc", "head": "2e250734db58f4c4881ac2927ec2038ec9f86125", "runner": "c2afc25886fe5c7cd96394781af5f1c0fa715f1280f20494de8439471c94b18f", "selection": "c81648caade8c83cbb499329f0829e6ee82f69cebcedc9ebbcb2b0db1d6162b5", "src": "97b4fe2651e37c0d3336da6ac7a6cf7fd119df82d5708ec46229179228e2280e", "tests": "635ab1bde473b37ccdc7407c809970c7cf19c45dcc0add1c3a1b9e49168c684c", "tree": "01a711134c1401d62cb6ceb21eddcd50b69afcc15a1506622fe22bf22c307c99"}; unchanged at end
- Pinned snapshot: `R/.dev/logs/closure7r/closure7rt/snapshot`, 255 files (top-level files, `src/`, `tests/`, `tools/`), SHA-256 `01a711134c1401d62cb6ceb21eddcd50b69afcc15a1506622fe22bf22c307c99` (path, executable bit, length, bytes); registry `tests/review_mutants.py` compiled from its snapshot bytes, SHA-256 `13286b648e50d126509c2a9b0a4f60df35f166053389a05d5756e2b4191ddaa5`; snapshot unchanged at end; every control and mutant ran from an overlay of it
- Matched controls (unmutated, this campaign, each from a snapshot overlay): control 0 passed (1 tests; overlay `6adb38a44928c340`, log `235c344a487d3594`)
- Time: 2026-12-13T01:59:54+00:00
- Runner: `.dev/wip/i16c/r9/mutdriver_merged6.py` (SHA-256 `c2afc25886fe5c7cd96394781af5f1c0fa715f1280f20494de8439471c94b18f`) over `tests/review_mutants.py`'s definitions and overlay rules
- Checkout: `R/.dev/wt16m` HEAD `2e250734db58f4c4881ac2927ec2038ec9f86125`; working-tree status digest `86d17a3fe3bc3480` (2 changed paths) at start
- Selection: `R/.dev/wt16m/tests/mutant_campaign/closure7r_tap.txt` (SHA-256 `c81648caade8c83cbb499329f0829e6ee82f69cebcedc9ebbcb2b0db1d6162b5`, hashed before parsing); one tap mutant bound a priori to class, assertion site and exception; campaign 1 mutants, validated whole before any run; shard 1 of 1: 1 mutants
- Bindings: `R/.dev/wt16m/tests/mutant_campaign/tap_expect7r.json` (SHA-256 `0509c79fd94041b626a00fe8436e87abbc360d47af14ce28c3e2ea78f90ac4cc`, hashed before parsing); required: True; required keys: class, kind, exc, where; class fully qualified; exc anchored with a literal prefix
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `97b4fe2651e37c0d3336da6ac7a6cf7fd119df82d5708ec46229179228e2280e`; tests (`tests/*.py`) SHA-256: `635ab1bde473b37ccdc7407c809970c7cf19c45dcc0add1c3a1b9e49168c684c` (the snapshot that ran)
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control: matched controls run by the driver per module set from the pinned snapshot (control_N.log)
- Tests run per mutant: exactly the qualified test identities of its intended tests; whole output per mutant in `R/.dev/logs/closure7r/closure7rt/<label>.log`
- Outcomes: {'killed': 1}

| Mutant | Finding | File | Edits digest | Intended test | Tests run | Intended failures: kind, raising line, exception | Other failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `c16cm6_tap_probe_child_trusted` | S-9 a fork of the tracer that runs nothing is not the traced command | `../tests/write_tap.py` | `d2dffed26a74; file 653ac2e4a00c13f2 to 4e88bc8a9c8b4627; overlay f09f1acab0dbd977` | `test_a_fork_of_the_tracer_that_runs_nothing_is_not_the_traced_command` | `tests.test_write_tap.TrustedRegistration.test_a_fork_of_the_tracer_that_runs_nothing_is_not_the_traced_command` | FAIL `tests.test_write_tap.TrustedRegistration.test_a_fork_of_the_tracer_that_runs_nothing_is_not_the_traced_command` at test_write_tap.py:615: AssertionError: '1459897' != '1459909' [bound: {"class": "tests.test_write_tap.TrustedRegistration", "exc": "^AssertionError: '\\d+' != '\\d+'", "kind": "FAIL", "where": "test_write_tap.py:615"}] | 0 | **killed** |

Overlay and log SHA-256 (overlay: every file of the runnable overlay; tests root: the overlay's own `tests/` or the snapshot's):

| Run | Overlay SHA-256 | Tests root | Log SHA-256 |
| --- | --- | --- | --- |
| control 0 | `6adb38a44928c340481d886a52425f0511526396881562be09d0d53521acf6c2` | snapshot | `235c344a487d35940b31cafae0a4b339ec871a08f4523ea880d104f7b82b0e0c` |
| `c16cm6_tap_probe_child_trusted` | `f09f1acab0dbd977e6b1a5772437e9e274165641005d48f5d0209666c9601b64` | overlay | `63891b592049771414f7f6c746fb294f5496cf8fa18bc2b074f6539e814fd277` |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
- `c11a_r7_hidden_count` (R6-1, R7-1): Checking the coordination scan's deadline at every row, hidden ones too, instead of once before the rows and at readable rows: since F-I11AR2-01 the scan checks once more at its end, and the deadline is a monotonic clock, so a stop at a hidden row answers as the original's stop at the next readable row or at the end (no readable row passes in between, and hidden rows add nothing). Only the number of clock reads differs. The answer's independence from hidden rows is still tested by `RepairsSix.test_R6_1_R7_1_...` and `AstraTwo`.
- `c16c5_physical_rewrite_omitted` (Q4-2): Dead at the merged tip: migration 0040 (16c-7) replaces upms_meta.rewrite_key_inventory after 0032 runs, and nothing calls it in between, so 0032's copy never executes. Killed on the 16c-5 tree; the live definition is mutated by `c16cm_0040_physical_rewrite_omitted`.
- `c16c5_r1_keep_staged_bytes` (F-01): Dead at the merged tip: migration 0040 (16c-7) replaces upms_meta.rewrite_key_inventory after 0032 runs, and nothing calls it in between, so 0032's copy never executes. Killed on the 16c-5 tree; the live definition is mutated by `c16cm_0040_keep_staged_bytes`.
- `c16c5_r1_ignore_idle_xid` (F-01): Dead at the merged tip: migration 0040 (16c-7) replaces upms_meta.rewrite_key_inventory after 0032 runs, and nothing calls it in between, so 0032's copy never executes. Killed on the 16c-5 tree; the live definition is mutated by `c16cm_0040_ignore_idle_xid`.
- `c16c5_r2_horizon_of_one_database` (F-16C5R1-02): Dead at the merged tip: migration 0040 (16c-7) replaces upms_meta.rewrite_key_inventory after 0032 runs, and nothing calls it in between, so 0032's copy never executes. Killed on the 16c-5 tree; the live definition is mutated by `c16cm_0040_horizon_of_one_database`.
- `c16c5_r2_standby_feedback_ignored` (F-16C5R2-01): Dead at the merged tip: migration 0040 (16c-7) replaces upms_meta.rewrite_key_inventory after 0032 runs, and nothing calls it in between, so 0032's copy never executes. Killed on the 16c-5 tree; the live definition is mutated by `c16cm_0040_standby_feedback_ignored`.
- `c16c5_r2_later_removal_ignored` (F-16C5R2-01): Dead at the merged tip: migration 0040 (16c-7) replaces upms_meta.rewrite_key_inventory after 0032 runs, and nothing calls it in between, so 0032's copy never executes. Killed on the 16c-5 tree; the live definition is mutated by `c16cm_0040_later_removal_ignored`.
- `c16c6a_mutable_release` (X23): Redundant at the merged tip: migration 0038 (16c-6c) revokes UPDATE, DELETE and TRUNCATE on canonical.release from upms_core again, so dropping 0033's revoke changes nothing. The live guard is mutated by `c16c6c_release_mutable` (killed).
