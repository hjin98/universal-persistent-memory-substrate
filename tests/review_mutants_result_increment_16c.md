# Increment 16c-2 product remainder

- Time: 2026-12-04T00:40:01+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 16 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `178fcb47a7fc460a12214938b9cda0643b6dfee2934e8bc941682bead75d3428`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard; Unchanged control: .dev/wip/s16c2/final-16c2.log. Intended test-body attribution: .dev/wip/s16c2/mutants-bodies.json.
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c16c_span_batch_unbounded` | X27: limit the next cohort range | `upms/index_jobs.py` | `1a2030a2a347` | `test_X27_bounded_replacement_resumes_both_exact_tiers_after_abort_and_restart` | `tests.test_increment16c_db.Batches` | test_X27_bounded_replacement_resumes_both_exact_tiers_after_abort_and_restart (tests.test_increment16c_db.Batches) | **killed** |
| `c16c_resume_restarts_prefix` | X27: resume from the committed cursor | `upms/index_jobs.py` | `a99ce0c433e4` | `test_X27_bounded_replacement_resumes_both_exact_tiers_after_abort_and_restart` | `tests.test_increment16c_db.Batches` | test_X27_bounded_replacement_resumes_both_exact_tiers_after_abort_and_restart (tests.test_increment16c_db.Batches) | **killed** |
| `c16c_partial_swap` | X27: install only a complete replacement | `upms/index_jobs.py` | `265f41145811` | `test_X27_bounded_replacement_resumes_both_exact_tiers_after_abort_and_restart`, `test_X27_A_mixed_set_brute_force_atomic_rebuild_and_purge` | `tests.test_increment16c_db.Batches`, `tests.test_increment16c_db.MultiSegment` | test_X27_A_mixed_set_brute_force_atomic_rebuild_and_purge (tests.test_increment16c_db.MultiSegment); test_X27_bounded_replacement_resumes_both_exact_tiers_after_abort_and_restart (tests.test_increment16c_db.Batches) | **killed** |
| `c16c_acknowledges_incomplete` | X27: distinguish a staged batch from publication | `upms/daemon.py` | `8ebbe025c1d7` | `test_X27_bounded_replacement_resumes_both_exact_tiers_after_abort_and_restart` | `tests.test_increment16c_db.Batches` | test_X27_bounded_replacement_resumes_both_exact_tiers_after_abort_and_restart (tests.test_increment16c_db.Batches) | **killed** |
| `c16c_window_drops_open_intervals` | X6: count open jobs at the window edges | `upms/resources.py` | `77f061338bb5` | `test_X6_bound_window_lock_wait_and_purge_priority` | `tests.test_increment16c_db.Batches` | test_X6_bound_window_lock_wait_and_purge_priority (tests.test_increment16c_db.Batches) | **killed** |
| `c16c_lock_wait_as_idle` | X6: keep advisory-lock refusal separate | `upms/daemon.py` | `60c7c1ca2ca3` | `test_X6_bound_window_lock_wait_and_purge_priority` | `tests.test_increment16c_db.Batches` | test_X6_bound_window_lock_wait_and_purge_priority (tests.test_increment16c_db.Batches) | **killed** |
| `c16c_purge_refusal_as_idle` | X6: keep purge-held capacity separate | `upms/daemon.py` | `6fdf2886ebc0` | `test_X27_A_mixed_set_brute_force_atomic_rebuild_and_purge` | `tests.test_increment16c_db.MultiSegment` | test_X27_A_mixed_set_brute_force_atomic_rebuild_and_purge (tests.test_increment16c_db.MultiSegment) | **killed** |
| `c16c_no_rollover` | X27: divide A ciphertext into bounded bodies | `upms/worker.py` | `9924b09f0acc` | `test_X27_A_mixed_set_brute_force_atomic_rebuild_and_purge` | `tests.test_increment16c_db.MultiSegment` | test_X27_A_mixed_set_brute_force_atomic_rebuild_and_purge (tests.test_increment16c_db.MultiSegment) | **killed** |
| `c16c_unchecked_body_cap` | X27: enforce cap on daemon publication | `upms/index_jobs.py` | `331bd13e2189` | `test_X27_A_mixed_set_brute_force_atomic_rebuild_and_purge` | `tests.test_increment16c_db.MultiSegment` | test_X27_A_mixed_set_brute_force_atomic_rebuild_and_purge (tests.test_increment16c_db.MultiSegment) | **killed** |
| `c16c_purge_keeps_batch_receipt` | X5/X27: purge discards temporary batches | `upms/purge.py` | `f7dd12d13c05` | `test_X27_A_mixed_set_brute_force_atomic_rebuild_and_purge` | `tests.test_increment16c_db.MultiSegment` | test_X27_A_mixed_set_brute_force_atomic_rebuild_and_purge (tests.test_increment16c_db.MultiSegment) | **killed** |
| `c16c_a_ignores_containment` | X27: contained scopes cannot build A | `upms/index_jobs.py` | `cfece132ca75` | `test_X27_A_mixed_set_brute_force_atomic_rebuild_and_purge` | `tests.test_increment16c_db.MultiSegment` | test_X27_A_mixed_set_brute_force_atomic_rebuild_and_purge (tests.test_increment16c_db.MultiSegment) | **killed** |
| `c16c_hc_open_write` | HC-1(c): deny write-mode opens | `upms/_hostcheck_tool.py` | `04dc129567b9` | `test_HC1c_upmsd_startup_and_on_demand_are_confined_from_exec` | `tests.test_increment16c_db.HostEntryPoint` | test_HC1c_upmsd_startup_and_on_demand_are_confined_from_exec (tests.test_increment16c_db.HostEntryPoint) | **killed** |
| `c16c_hc_other_output` | HC-1(c): confine report writes | `upms/_hostcheck_tool.py` | `cdc4a095462a` | `test_HC1c_upmsd_startup_and_on_demand_are_confined_from_exec` | `tests.test_increment16c_db.HostEntryPoint` | test_HC1c_upmsd_startup_and_on_demand_are_confined_from_exec (tests.test_increment16c_db.HostEntryPoint) | **killed** |
| `c16c_hc_descendant_process` | HC-1(c): deny an additional process | `upms/_hostcheck_tool.py` | `8fd1cd9bc40a` | `test_HC1c_upmsd_startup_and_on_demand_are_confined_from_exec` | `tests.test_increment16c_db.HostEntryPoint` | test_HC1c_upmsd_startup_and_on_demand_are_confined_from_exec (tests.test_increment16c_db.HostEntryPoint) | **killed** |
| `c16c_hc_mode_change` | HC-1(c): deny host mode changes | `upms/_hostcheck_tool.py` | `3f46849744d1` | `test_HC1c_upmsd_startup_and_on_demand_are_confined_from_exec` | `tests.test_increment16c_db.HostEntryPoint` | test_HC1c_upmsd_startup_and_on_demand_are_confined_from_exec (tests.test_increment16c_db.HostEntryPoint) | **killed** |
| `c16c_hc_cache_at_import` | HC-1(c): deny startup bytecode writes | `upms/hostcheck.py` | `9582cb4ad10e` | `test_HC1c_upmsd_startup_and_on_demand_are_confined_from_exec` | `tests.test_increment16c_db.HostEntryPoint` | test_HC1c_upmsd_startup_and_on_demand_are_confined_from_exec (tests.test_increment16c_db.HostEntryPoint) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
- `c11a_r7_hidden_count` (R6-1, R7-1): Checking the coordination scan's deadline at every row, hidden ones too, instead of once before the rows and at readable rows: since F-I11AR2-01 the scan checks once more at its end, and the deadline is a monotonic clock, so a stop at a hidden row answers as the original's stop at the next readable row or at the end (no readable row passes in between, and hidden rows add nothing). Only the number of clock reads differs. The answer's independence from hidden rows is still tested by `RepairsSix.test_R6_1_R7_1_...` and `AstraTwo`.

## Behavioral attribution

The mutation run started from HEAD `6a333a8` with 17 dirty paths. The execution
log includes file digests for the source, tests, and C tracer. The separate
unchanged control ran 18 tests and passed. Its HC-1(c) trace saw one
supervisor, two checker processes, and zero denied calls.

Every selected mutant produced at least one assertion failure inside its
intended test body. The unbounded-range mutant also produced an incidental
error in the same class's X6 case after the range assertion failed. The
range assertions provide the behavioral kill for that mutant.

The five host-check variants failed the guard exit-status assertion. The
supervisor's denied calls were `openat` (257), `write` (1), `chmod`
(90), and startup `mkdir` (83). The checker was denied its extra
`clone` (56). The trace records numeric calls and roles, with no report
payloads.

Execution log `.dev/wip/s16c2/mutants.log`. Test-body sites and syscall
denial numbers `.dev/wip/s16c2/mutants-bodies.json`. Unchanged control
`.dev/wip/s16c2/final-16c2.log`.
