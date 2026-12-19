# UPMS Gate B B-0d implementation report, revision 2

19 December 2026 · SSDP 7.2.1 · Codex

Branch `upms-increment-16c-merged` · Base `8a67149bb7687ea0ffeb85138095f896760036fc` · Fixture implementation and proposed D4 text

The fixture repair is ready for Claude's cross-family delta check and owner ratification. The final run passed 108 distinct selectors. All 12 surviving mutations from the Claude review were killed on fresh scratch copies. The committed sentinel reported zero real-host probes. The enrolled gate stays closed. [Design r2](UPMS_Gate_B_B0d_Mechanism_Design_r2_2026-12-19.md) [D4 exact bindings](UPMS_Gate_B_B0d_D4_Amendment_Draft_r2_2026-12-19.md) [Successor candidate 2](UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md)

## Material findings

- **F-1.** One root completed two exact requests in order. S could enter after each fence retired. The executor published and read back completion, released its acquisition, then used a fresh O acquisition for retirement. Wrong request, generation, mapping, boot or observation session held. A real process kill before completion held. A kill after completion allowed only exact fence retirement and re-report. A kill after unlink could admit S because the exact completion already existed. The installed close store and physical paths still need their own tests.
- **F-2 and F-6.** Failed post-launch checks and cleanup exceptions latched the hold. While held, later launches and protected S effects refused. Positive drain released lifecycle. The launch fixture verified role-keyed relative arguments and delayed reads from both paths. The installed launcher must measure the sibling's first access.
- **F-3.** A separate process had a distinct endpoint and instance and reached only live. It could launch outside the protected effect on verify scratch. It refused while the effect, sync and readback held the host-wide barrier. Removing the barrier caused the expected test failure. Removing the final cutoff or accepting missing population also caused failures.
- **F-4 and F-5.** Native exec refused a relative executable and a failed directory change. A fixture executable observed default SIGPIPE and an empty SIGUSR1 mask at exec. The clone shim checked the caller mask during the clone call and its restoration afterward. The native fixture used a verified absolute path. It did not perform real cgroup placement.
- **F-7 to F-9.** The D4 draft identifies Sol's 10-second interval as proposed. It bounds admission before the prefix and unmount. The rationale is a short allowance for checks and syncs. Ten seconds has no measured derivation. Host-wide role locks deliberately allow unrelated instances to contend. The D4 reopen clause and B-3 re-staging now name attempt-cgroup creation and the real creation backend.
- **G-1.** Candidate 2 adds a glue amendment, independent review, owner ratification and re-staging before B-3, before B-4's F-selected close and before L-act. The L-act set is re-staged before M2/E2. The plan budgets for each round. G-2's ABANDON coverage limit carries forward.

No serious challenge surfaced within this run. The repair uses existing round 11i close edges and the exact completion read. No sub-agents ran.

## Evidence and null envelope

| Run | Result |
|---|---|
| Final source and tests on the scratch baseline | 43 B-0d selectors and 8 lock selectors passed via `nice -n 19 python -m tests tests.test_gateb_b0d tests.test_gateb_lock`. |
| Frozen model and owner regression on the final tree | 54 round 11i selectors passed, excluding `test_z_exploration`. The three owner-fixture selectors named in r1 passed. The suite ran all 57 through the fixture runner. |
| Mutation controls on the final repair | All 12 reconstructed single-guard deletions from Claude's table were killed. Each copy ran the entire 51-selector focused suite. |
| Draft checks | Verified 33 D4 hashes, 11 candidate 2 hashes and all 220 r7 successor witness keys. Verified the three glue gates, links and change maps, the changed-path allowlist and absence of enrolled imports. |

Yes. This run produced and reviewed realized fixture results. It exercised local locks in separate processes, native exec behavior, test-only placements and physical observations, model publications, close retirement cuts, and the model and owner regressions. Test relevance depends on whether a failed guard could admit an effect outside its exclusion or scope, mint or misuse completion, or let a successor stage use unreviewed glue.

Actual delegated cgroup placement, real process/reference enumeration, physical unmount and mapper close, installed artifact and permit qualification, true reboot and power-loss durability, live keys, capacity and Gate C remain unexamined here. The exhaustive model sweep was outside the run. No scientific output was produced. The fixture suite supports the tested code paths and supplied observations.

## Mutation replay

Reconstructed from the guard edits in [Claude's review](UPMS_Gate_B_B0d_and_Successor_C1_Claude_Review_2026-12-19.md). Each edit starts from the unmutated repair. The runner scores a kill only when the expected test fails after the suite starts. A kill must reach its guard witness. Compiler or setup failure leaves the result unresolved. M13 was already killed in Claude's review and was outside this replay.

| ID | Edit | Witness on final source | Result |
|---|---|---|---|
| M1 | Skip attempt cgroup recheck | `test_attempt_group_replacement_after_pinning_refuses_before_birth` | Killed |
| M2 | Drop the last-use recheck after intent | `test_post_intent_last_use_repeats_with_pins` | Killed |
| M3 | Skip the final cutoff before unmount | `test_default_cutoff_expires_at_ten_before_unmount` | Killed |
| M4 | Skip pin identity in last use | `test_last_use_rechecks_pin_identity_before_intent` | Killed |
| M5 | Drop shared host-wide launch barrier | `test_S_protected_effect_excludes_even_unrelated_launches_through_readback` | Killed |
| M6 | Read missing populated as zero | `test_missing_population_refuses_new_supervisor` | Killed |
| M7 | Permit duplicate pipe FDs | `test_duplicate_pipe_descriptors_refuse_before_birth` | Killed |
| M8 | Skip exact mounted check after pin release | `test_exact_mounted_rechecked_after_pin_release` | Killed |
| M9 | Skip O lock recheck before attribution | `test_owner_rechecks_lock_before_attribution_file` | Killed |
| M10 | Skip S lock rechecks after the effect | `test_S_rechecks_locks_before_readback` | Killed |
| M11 | Allow exclusive S lifecycle | `test_S_exclusive_lifecycle_is_refused` | Killed |
| M12 | Ignore native directory-change failure | `test_native_exec_refuses_relative_executable_and_failed_chdir` | Killed |

The run kept raw output, replay code and mutant digests under a temporary scratch directory (machine path omitted). The final `mutations.json` SHA-256 is `58e5772122e3fd7a64a79aed047d9cda9cda149ad9b90e88cee9f63a161b6e5d`.

## Variant lineage

Three local source or harness snapshots reached the fixture runner. The first exposed a missing POSIX feature declaration in the C test shim. The second fixed that build and killed all 12 mutations. The third kept the launch hold through cleanup and added a cleanup-exception witness. It killed the same 12 edits again. This gives 24 mutant runs over 12 edit kinds and 16 unique changed-file digests across the two replay baselines. The separate unchanged model counterfactual test exercised 112 labels over 110 unique in-memory source digests. Those are inherited checks. The frozen model files were never edited.

The selection criterion was the review's exact failure conditions and the authorized fixture boundary. No held-out data or alternative cutoff was tried. The known parent lineage is the committed r1 package plus Claude's review. The r1 report records nine snapshots and 17 r1 edits. Claude records 13 edits and five probes. They are prior evidence. Those edits and probes were outside this replay except for the listed 12 guard types. Earlier unrecorded exploration is unknown. [Report r1](UPMS_Gate_B_B0d_Implementation_Report_r1_2026-12-19.md) [Claude review](UPMS_Gate_B_B0d_and_Successor_C1_Claude_Review_2026-12-19.md)

## Change map from r1

| Change | Evidence in r2 |
|---|---|
| F-1 | Exact retirement proof under a fresh exclusive O, cuts on either side of unlink and positive continuation on the same root. |
| F-2 | Hold both S operations on child check and cleanup failure. |
| F-3 | Discriminate all twelve surviving guard edits, including cross-process unrelated allocation launch. |
| F-4 through F-6 | Native executable and signal checks. Role-keyed paths and an installed sibling-first-access obligation. |
| F-7 through F-9 | Proposed cutoff rationale, conservative host-wide role locks, and mandatory reopening for creation glue. |
| G-1 | Three glue review and ratification gates with exact re-staging and effort. |

Only B-0d source and its fixture tests changed. The frozen model, owner tool, existing workplans, review records and enrolled entries stayed unchanged. No Git write was made.
