# UPMS Gate B B-3 glue implementation report r8

20 December 2026 · SSDP 7.2.1 · Codex · D4 fixture candidate

The subject is `upms-increment-16c-merged` at `6865e90b46319a6e1a317d18dc5a6e57f6725c1e` plus the
r8 worktree changes. Claude's review applies to `718fc47` and gives B-3 r7
PASS with repairs and R13 r4 PASS. Its SHA-256 is `4c8faa1726143b004d29808e070cddd3c5529d538db0c47ead8db3e082af3e59`.
B-3 r8 and the binding-only R13 r5 await independent review and owner ratification.
The 15 listed B-0d r4 ratification inputs and 11 predecessor fixture inputs match.

## Serious Challenges and open owner decisions

- **SC-R4-1, carried.** Product owner, 0.42 §B3 and E24. Choose whether the
  comparison database and selected archive may share verification scratch
  under option (a) or need an alternate design under option (b). The
  installed option (a) inventory rows remain held.
- **SC-R5-INIT, carried.** Product owner, 0.42 §B3.2 and E24 D4. Choose the
  host-runtime fingerprints (i), package-runtime route (i′), or independently
  attested templates (ii). For the initializer routes, decide what birth
  evidence bootstrap descendants owe. Installed anchor and verifier
  initialization stay held pending that decision and installed qualification.
- **Capacity and verification.** Capacity r6 remains a proposal for the
  owner. The D4 restore owner still owes per-operation boundaries through
  COMMIT and its sync, the residual-WAL ledger, and the exact fresh-template
  and configuration checks. The helper and caller keep verifier restore held.

## Change map and material findings

| Finding | Change and evidence |
|---|---|
| F-R8-01 | Added independent stage timeout, late-CREATE and oversize-template witnesses. Added wrong-interpreter, ctime and replaced-identity checks, changed-byte refusals at the two consuming call sites, position-sampling and worker-error holds, the stray regular WAL file case, the pre-wait data deadline, and a pause after output EOF. The six predicted PostgreSQL-only witnesses failed as detailed below. N24 survives because the edit is equivalent. |
| F-R8-02 | Map the runtime trust walk's `ValueError` (including `LockUnavailable`) and cyclic runtime locator to the named component refusal. Map filesystem and trust failures of the empty search path to its named refusal. The wire witness receives the named refusal and drains the helper. An attempt whose final observation refused retains the existing launch latch. |
| F-R8-03 | Provisional 864 seconds per tenant or canonical stream. Allow 120 seconds of fixed work, 24 seconds for the entire proposed 192 MiB ordinary two-dump ceiling at 8 MiB/s, and 720 seconds for 24 nominal 8 MiB slice pauses at 30 seconds each. Allocate the entire ceiling separately because the split is unspecified. The baseline before streaming and boundary after child exit each use their own checkpoint deadline. The code still owes intake enforcement of the dump ceiling. |
| F-R8-04 | Record “no objects added” only within the queried database and shared catalogs, with the listed inventory pins. Exact ACLs, comments, initial privileges, both template contents and `postgresql.auto.conf` remain qualification work before lifting the restore hold. |
| F-R8-05 | Set SIGINT to default in the stand-in before waiting. All five stop fixtures pass under a shell that ignores SIGINT. Removing only the reset causes all five to fail under that same shell. |
| F-R8-06 | Run every exact review edit independently on one final source-and-test snapshot and identify its suite in the table. Keep the earlier bring-up separate. |

**N24 disposition.** In `child_output`, the only `paused = True` transition
comes from writing to the registered `supply` descriptor. It unregisters
that descriptor. The only transition to `supply = None` processes an input
event on that descriptor. While paused, input stays unregistered, and the
loop re-registers it only while clearing `paused`. A poll call returns one
event tuple per descriptor. Thus `paused` implies `supply is not None`
at the loop condition. Removing only `or paused` cannot change a reachable
outcome. The new behavioral test drains output to EOF, keeps the next input
slice behind the unfinished checkpoint, and resumes it on completion.
The D4 review owner can confirm the equivalent-edit disposition.

## Executed tests and snapshot identity

The final r8 snapshot comprises `src`, `tests` and `tools`. Its per-file
index is `.dev/logs/s16cb3k/final/r8.sha256` with SHA-256
`787ccbbd2f02074e25da5a6c698d7521aaa1acb9870e59e41f8978f0b6d8ddc3`. Each edit was validated against one matching
span and run on a fresh copy of that snapshot. `edits.json`, `campaign.py`,
the result TSVs, and raw logs are bound in the staging manifest. All
completed test invocations reported zero real-host probes.

- **r8 / E** ran the four modules/classes in the review, the two prior
  r7 quick-replay integration cases, and the two new PostgreSQL consuming
  call-site tests. The baseline ran **158 tests, OK, 0 skipped**.
  Each of the 62 review edits ran the entire E suite. Both disposable
  PostgreSQL fixtures were enabled through `UPMS_PG_BIN`,
  `UPMS_B3_RELOCATABLE_PG` and `UPMS_B3_PATCHELF`.
- **r8 / X** ran each of the five repair-specific single edits against its
  named witness. X05 and the matching five-test baseline ran through
  `sh` with `trap '' INT` before exec.
- **r8 / broad** was a supplemental 15-module run. It was stopped
  during the unchanged protocol-model exploration after the owner-selected
  profile. The bound partial log carries no completed 15-module r8 result.
  The affected E baseline, all 62 E replays and all five X controls completed.
- The review's r7 anchor was `718fc47`. Its historical test counts and
  outcomes provide lineage. The table below uses only final r8 runs.

Every test command used `nice -n 19 python -m tests <modules>`. Wire and
real PostgreSQL cases ran on private fixture sockets. A short, descriptor-relative
temp locator kept fixture sockets within the OS pathname limit.

## Single-edit replay

**35/35 review edits killed.** Of 27 fresh edits, 26 were killed and
N24 was equivalent. All five additional repair controls were killed.

| Edit | Snapshot and suite | Result | Observed witness |
|---|---|---|---|
| C01 | r8 / E | Killed | `test_stopped_control_rejects_unproved_scratch_control` |
| C02 | r8 / E | Killed | `test_stopped_control_rejects_unproved_scratch_control` |
| C03 | r8 / E | Killed | `test_stopped_control_rejects_unproved_scratch_control` |
| C04 | r8 / E | Killed | `test_stopped_control_rejects_unproved_scratch_control` |
| C05 | r8 / E | Killed | `test_anchor_wal_inventory_and_allocation_neighbors` |
| C06 | r8 / E | Killed | `test_anchor_wal_inventory_and_allocation_neighbors` |
| C07 | r8 / E | Killed | `test_anchor_wal_inventory_and_allocation_neighbors` |
| C08 | r8 / E | Killed | `test_anchor_progress_sampling_uses_older_redo_and_requires_order` |
| C09 | r8 / E | Killed | `test_checkpoint_delay_and_missing_completion_hold` |
| C10 | r8 / E | Killed | `test_anchor_progress_sampling_uses_older_redo_and_requires_order` |
| C11 | r8 / E | Killed | `test_anchor_over_deadline_refuses_even_completed_checkpoint` |
| C12 | r8 / E | Killed | `test_anchor_pipe_splits_write_at_slice_boundary` |
| H01 | r8 / E | Killed | `test_helper_stops_clients_before_postmasters` |
| H02 | r8 / E | Killed | `test_producer_demands_stopped_read_and_no_live_postmaster` |
| H03 | r8 / E | Killed | `test_producer_demands_stopped_read_and_no_live_postmaster` |
| H04 | r8 / E | Killed | `test_stopped_read_rejects_shared_or_changed_identifier` |
| H05 | r8 / E | Killed | `test_stopped_read_rejects_shared_or_changed_identifier` |
| H06 | r8 / E | Killed | `test_selection_refuses_wrong_alias_mount_directory_and_file` |
| H07 | r8 / E | Killed | `test_selection_refuses_wrong_alias_mount_directory_and_file` |
| H08 | r8 / E | Killed | `test_dump_rechecks_capacity_before_source_child` |
| W01 | r8 / E | Killed (PostgreSQL) | `test_capacity_refuses_checksums_prepared_transactions_and_role_overrides` |
| W02 | r8 / E | Killed (PostgreSQL) | `test_capacity_refuses_checksums_prepared_transactions_and_role_overrides` |
| W03 | r8 / E | Killed (PostgreSQL) | `test_capacity_refuses_checksums_prepared_transactions_and_role_overrides` |
| W04 | r8 / E | Killed (PostgreSQL) | `test_capacity_refuses_checksums_prepared_transactions_and_role_overrides` |
| W05 | r8 / E | Killed | `test_initializer_refuses_unpinned_runtime_and_nonempty_path` |
| W06 | r8 / E | Killed | `test_initializer_refuses_unpinned_runtime_and_nonempty_path` |
| W07 | r8 / E | Killed | `test_verifier_init_requires_empty_held_directory` |
| G01 | r8 / E | Killed (PostgreSQL) | `test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt` |
| A01 | r8 / E | Killed | `test_selection_refuses_wrong_alias_mount_directory_and_file` |
| A02 | r8 / E | Killed | `test_selection_refuses_wrong_alias_mount_directory_and_file` |
| A03 | r8 / E | Killed | `test_selection_reader_requires_digest_after_consuming_output` |
| A04 | r8 / E | Killed | `test_anchor_restore_rejects_early_input_close` |
| A05 | r8 / E | Killed | `test_selection_refuses_wrong_alias_mount_directory_and_file` |
| P01 | r8 / E | Killed (PostgreSQL) | `test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt` |
| S01 | r8 / E | Killed (PostgreSQL) | `test_source_packets_admission_dump_and_no_spill` |
| N01 | r8 / E | Killed (PostgreSQL) | `test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt` All-tables publication reached the verifier restore hold. |
| N02 | r8 / E | Killed (PostgreSQL) | `test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt` Low-OID large object reached the verifier restore hold. |
| N03 | r8 / E | Killed | `test_verifier_stage_arms_server_deadline_before_create` |
| N04 | r8 / E | Killed | `test_verifier_stage_client_deadline_cancels_pending_create` |
| N05 | r8 / E | Killed | `test_verifier_stage_refuses_late_success` |
| N06 | r8 / E | Killed | `test_verifier_stage_checks_template_ceiling_before_create` |
| N07 | r8 / E | Killed | `test_anchor_checkpoint_privilege_error_and_join` |
| N08 | r8 / E | Killed (PostgreSQL) | `test_capacity_refuses_checksums_prepared_transactions_and_role_overrides` Unprivileged role reached checkpoint work. |
| N09 | r8 / E | Killed | `test_initializer_requires_pinned_shell_interpreter` |
| N10 | r8 / E | Killed | `test_initializer_rechecks_identity_and_ctime_after_hash` |
| N11 | r8 / E | Killed | `test_initializer_refuses_unpinned_runtime_and_nonempty_path` |
| N12 | r8 / E | Killed | `test_selection_refuses_wrong_alias_mount_directory_and_file` |
| N13 | r8 / E | Killed (PostgreSQL) | `test_selected_payload_reread_refuses_before_opening_changed_bytes` |
| N14 | r8 / E | Killed (PostgreSQL) | `test_selected_log_reread_refuses_before_parsing_changed_bytes` |
| N15 | r8 / E | Killed | `test_anchor_delivered_maps_position_error` |
| N16 | r8 / E | Killed | `test_anchor_stream_maps_checkpoint_worker_error` |
| N17 | r8 / E | Killed | `test_anchor_checkpoint_privilege_error_and_join` |
| N18 | r8 / E | Killed | `test_anchor_checkpoint_privilege_error_and_join` |
| N19 | r8 / E | Killed | `test_anchor_checkpoint_privilege_error_and_join` |
| N20 | r8 / E | Killed (PostgreSQL) | `test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt` The wire call missed the named restore refusal. |
| N21 | r8 / E | Killed (PostgreSQL) | `test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt` The prepared verifier missed the early restore refusal. |
| N22 | r8 / E | Killed (PostgreSQL) | `test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt` The restore routine missed its direct refusal. |
| N23 | r8 / E | Killed | `test_stopped_control_rejects_unproved_scratch_control` |
| N24 | r8 / E | Survived (equivalent) | Paused stream completed through output EOF. Equivalent loop condition. |
| N25 | r8 / E | Killed | `test_anchor_wal_inventory_and_allocation_neighbors` |
| N26 | r8 / E | Killed | `test_capture_refuses_expired_data_dump_before_final_wait` |
| N27 | r8 / E | Killed | `test_anchor_progress_sampling_uses_older_redo_and_requires_order` |
| X01 | r8 / X | Killed | `test_initializer_maps_failed_component_trust_walk` |
| X02 | r8 / X | Killed | `test_initializer_maps_cyclic_runtime_locator` |
| X03 | r8 / X | Killed | `test_initializer_trust_walk_refusal_keeps_helper_available` |
| X04 | r8 / X | Killed | `test_anchor_restore_stream_windows_use_only_dump_bytes` |
| X05 | r8 / X | Killed | All five ignored-SIGINT stop fixtures |

## Required disclosures

- **Material findings.** The review's test gaps, named-refusal failure,
  stream-window derivation, inventory scope and signal-fixture dependency
  are described above. The campaign found one equivalent review edit,
  N24. Bring-up also found test-fixture issues with default file mode,
  the existing post-launch latch, and filesystem ctime resolution. The
  final witnesses set fixture file modes, expect the existing latch and
  supply a deterministic ctime delta. No new Serious Challenge or
  scientific finding arose. No agents were launched.
- **Realized results and null envelope.** This work ran and reviewed
  disposable engineering results and produced verification evidence for
  independent candidate review. It considered refusal labels, socket and
  helper liveness, the two deadline layers, WAL pacing and file inventory,
  fixture restore holds, the selected-byte checks and the r8 dependency
  hashes. It used synthetic datasets and the checked test build. Installed
  E24 enrollment, live-host custody and cross-UID behavior, real cgroup
  placement, the owner tool, L0, power-loss behavior, hard-quota operation
  and completion at admitted size remain outside the evidence. The v5
  logical-cut oracle's scientific meaning was outside this test-debt repair.
  Decision materiality was launch, custody, exclusion, and capacity under
  0.42 §B3, E24 and the linked capacity proposal. The work records no
  owner ratification or acceptance.
- **Variants and selection.** Three unmutated test states were exercised
  in this round, with the same D4 product repair. The initial 52-test
  bring-up prompted the fixture mode and wire-latch corrections. A
  preliminary frozen replay exposed the ctime assumption and was
  superseded. The final indexed state then ran the regression and 67
  independent single edits (35 inherited review, 27 fresh review,
  four product repair controls and one test-fixture control). The
  preliminary runs also exercised C01–C07 and the five repair controls
  on the earlier test state. Their 12 edit runs are lineage, with the
  same 12 edit definitions rerun on the final snapshot. Selection followed
  the named fixture outcomes, matching
  the reviewed edit spans and refusing to treat a baseline defect as a
  mutant kill. This was deterministic engineering fixture work with no
  held-out set and no scientific parameter or model search. The existing
  protocol model controls within the broad suite are fixture subcases.
  Its partial result was kept outside the passing affected-suite totals.
