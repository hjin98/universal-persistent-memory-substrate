# UPMS Gate B E follow-up implementation report, revision 2

18 December 2026 · SSDP 7.2.1 · D4 · `.dev/wt16m` on `upms-increment-16c-merged` · Stage E base `212538e2ceb1425b1afbcbebe62cef6b030168f1`

The Stage E exit was met at the scope of the Claude review. The pre-L1 brief supplies the D-147 authorization for the F-1 local rename and tests and the mixed-scratch disposition for F-3. Producer contracts r8 and witness table r7 are D4 candidates. Earlier records retain their original evidence scope.

## Repairs and verifying evidence

| Item | Change | Test or check |
|---|---|---|
| F-1 parser | Separate the request-row enrollment from the manifest enrollment. The local rename includes its two format-4 references within the same branch. | `HostTree.test_revision8_request_rows_preserve_manifest_enrollment` checks `intent` and `done` in owner order and tuple-first order, including the exact record and the five-field tuple. `HostTree.test_unenrolled_manifest_with_done_row` preserves the decoded completion and `enrollment is None` in formats 8 and 4. F1-A through F1-C exercise the regression oracles. |
| F-1 G03b | For usable, unmounted and absent mappings, the installed supervisor decodes the intent and refuses with `readiness_unproved`. The readiness verifier gave `ready: owner lifecycle or policy incident pending` in each case. | `Enablement.test_G03_published_request_teardown_and_close_prefixes` asserts the verifier reason, the daemon refusal, zero append calls and byte-equal stores in each observation. The owner still refuses `interrupted_close`. |
| F-1 G03f | At acknowledged and unacknowledged completion cuts, the installed supervisor decodes the completion and reaches the automatic retirement-request guard, reporting `protected_transaction_held_by_b0d` before postmaster classification. | `Enablement.test_G03e_G03f_ledger_request_and_completed_prefixes_stay_held` checks that guard call, the exact reason, zero append calls and byte-equal stores and request files. The owner still refuses at the completion/successor boundary. |
| F-2 | Add a clean supervisor sample to the automatic owner-first coverage. | `Enablement.test_W24b_automatic_owner_first_with_clean_supervisor_sample` records the owner incident with readiness withdrawn, verifies the supervisor sample is entirely `OK`, and requires one exact owner-first `policy_taint_observed` witness with the migration ledger unchanged. It kills A1 at the daemon reason assertion. |
| F-3 and N-6 | Producer contracts r8 §3 records both the mapped-but-unmounted hold and the mixed-scratch hold until reboot or the applicable B-0d successor path. The change map itemizes the inherited PREPARE capacity paragraph wording. | The existing `Enablement.test_W04k_W34b_supplied_exact_disposition_at_installed_entries` exercises the mapped-but-unmounted hold and the exact-record positive. The mixed case and capacity wording were checked against the all-slots `_scratch_unmapped` predicate, full-observation fallback and the predecessor diff. These are text clarifications. |
| F-4 | Witness table r7 splits W01 before operation at E from W01 before privilege at L-act. The latter names the external L-act staging check for executable hash, interpreter binding and filesystem ownership and modes. | `Enablement.test_W01_installed_owner_bytes_model_and_lock_binding` covers the installed positive, missing/hash/mode changes to the model and lock helper, and the wrong unit owner account. The r6/r7 diff verifies the L-act allocation. The external staging check and its negatives remain L-act evidence. |

**Material finding.** At G03b the decoded intent itself defeats readiness before the adapter's allocation-using transaction guard can run. At G03f the outstanding supervisor request defeats automatic reconciliation before postmaster classification. These observed guards are the scope of the additional supervisor credit. Genuine close, ADOPT, request unlink and close-dependent successor effects retain their successor allocations. There is no additional blocking finding.

## Mutation results

Each mutant ran in a fresh scratch copy through the fixture launcher. A1 was reconstructed from the review description. The three parser mutants target the declaration and ordering error, overwrite of an existing tuple, and accidental enrollment inference.

| Mutant | Scratch change | Killing selector | Result |
|---|---|---|---|
| A1 | Skip policy reconciliation when the supervisor sample has no violation, including with an existing owner incident. | Clean-sample W24b | Killed. `readiness_absent` appeared in place of `host_memory_policy_violated`. |
| F1-A | Revert the request-row local rename. | `test_revision8_request_rows_preserve_manifest_enrollment` | Killed. Both owner-order subtests raised `manifest: duplicate or invalid enrollment`. Both tuple-first subtests found a string in place of the tuple. |
| F1-B | Overwrite an already-read manifest tuple with the request enrollment. | `test_revision8_request_rows_preserve_manifest_enrollment` | Killed. Both tuple-first subtests failed tuple equality. |
| F1-C | Infer a missing format-8 enrollment from the first completion. | `test_unenrolled_manifest_with_done_row` | Killed. The format-8 parser reported `previous-enrollment` in place of `None`. |

## Scoped tests and sentinel

The commands used the existing `.dev/env/bin` first on `PATH`, the worktree source on `PYTHONPATH` and the committed fixture-host binding.

```sh
nice -n 19 python -m tests -v tests.test_gateb_host tests.test_gateb_enablement
```

The final run passed **66 tests** in 170.713 s (54 host and 12 enablement, exit 0). A preliminary host-only run also passed all 54 tests. A preliminary enablement run passed 11 of 12 tests and exposed an incorrect record-kind literal in the new test. The oracle now expects `policy_taint_observed`, and the final combined run passed it.

All mutation selectors used the same launcher and each exited 1 at its oracle. The four scratch copies were removed. The committed launcher reported zero real-host probes. Owner invocations used fixture roots with `--stub`, and the installed entry used the fixture unit. No repository history or index writes were made.

## Artifact hashes

Paths are relative to R.

| Changed or new artifact | SHA-256 |
|---|---|
| `.dev/wt16m/src/upms/gateb_host.py` | `d16b221c3873f06f579f9f32cee4f90eae3b906d933dd9af60b11929d64c015f` |
| `.dev/wt16m/tests/test_gateb_host.py` | `d8d482078100565a99751e5a1c01dcf4462569004622ea33679608c0f8ed448c` |
| `.dev/wt16m/tests/test_gateb_enablement.py` | `b948b72a0a0a99d244e7cb7ce64ca045886de59aa27987b062ebeb1af5b19a48` |
| `.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md` | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| `.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md` | `f525ff2c8a2a1cac4641d010c6523c9239e4a7f8858f17c99e14926959a6b5ae` |

| Governing evidence input | SHA-256 |
|---|---|
| `.dev/wt16m/workplans/active/UPMS_Gate_B_E_Claude_Review_and_Exit_2026-12-18.md` | `cfb34d4d600da59e432945a4386171d8feb6a91ebbd0d0bff2b04b4b3894eff6` |
| `.dev/wt16m/workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `.dev/wt16m/workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |

## Null envelope and variants

The work produced and verified fixture gate evidence for the manifest parser, supplied G03b/f refusals and the automatic owner-first POLICY append. It reviewed the two D4 deltas against the assigned behavior and Stage E scope. The materiality basis was Candidate 14 R12/R14, the reviewed D4 witness allocations, and the brief's F-1 through F-4 and N-6 dispositions.

Outside this evidence are real kernel and device behavior, reboot and power-loss durability, a distinct composed mixed-slot execution, genuine protected histories, L1 execution, and L-act staging and pre-privilege enforcement. The protocol suite and repository-wide suite were outside the test selection. There is no D1 or D2 result. The evaluated variants were four scratch source mutants compared with the repaired baseline: one policy-dispatch mutant and three parser mutants. No alternatives for deployment or for the underlying contracts were evaluated.
