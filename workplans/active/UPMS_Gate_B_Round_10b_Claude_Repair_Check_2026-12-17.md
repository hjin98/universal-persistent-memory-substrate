# Cross-family repair check of Gate B model round 10b

17 December 2026 · Claude agent (Anthropic, Opus 5.5), cross-family checker of GPT-6.2 Sol's round 10b, delegated by the integrating Claude session. Read-only. Subject: the uncommitted round 10b diff on `34557d6`: model `0110fce9…`, tests `e69cae1a…`, regenerated table `83e6f26d…`, and the round 10 evidence edited in place (as the brief authorized). It answers `UPMS_Gate_B_Round_10_Claude_Review_2026-12-17.md`. The integrating session recorded the agent's report below.

## Verdict

**PASS with repairs (Low only).** All four review repairs are made and none is vacuous. The model change only splits one hold reason. Principal rows and incident groups are unchanged, and no assertion was weakened. Nothing blocks binding round 10b in proposal 0.30.

## Confirmed

- **Digests and runs.** The digests match the evidence. The full run logged `Ran 34 tests in 1395.685s OK`. The injected-state and rollback lines are identical across the three settings, and the arithmetic holds: 341,020 added cuts, 7,324 policy cuts, 58 of 11,548 eligible states.
- **Medium-1 (traces).** Injection covers every state that has `reader_authorized` and lacks `image_retired`, at all four sites, and every state carrying `migration_write`. The pre-append baseline carries the overlay exactly when it keeps the authorizing row, so crash equivalence is neither trivially true nor trivially false. The oracle is two-sided: an uncut injection keeps its classification, and every cut losing the authorizer holds with the exact trace reason.
- **Medium-1 (policy).** The sampling rule (ordinals 0, 200, … of eligible states: active enrollment plus a mapped scratch) matches the evidence and the log.
- **Medium-2.** The separate-files sentence is gone, the one-document layout is stated, and a joint test exists.
- **Low-1.** `assert_rollback_refuses` runs at every rollback hold in all three sweeps, and it checks `may_serve`. It is not vacuous: the same `begin` admits commands at normal states.
- **Low-2.** The only decision change: when head and settlement are intact but the fences mismatch, the hold reason is now `owner_disposition_fence_missing_or_stale` instead of `owner_disposition_authorization_missing`. Both are holds. The new reason has its causes, and the other cases keep their reasons.
- **Tables and tests.** The table diff only adds lines. The test diff removes two lines, a loop rewritten equivalently.
- **The three admitted dispositions are safe.** After a restart, rollback holds that became `bound_scratch_requires_explicit_disposition` (738 on the probed paths) converged after the owner's disposal to the baseline continuation, not serving. The policy-witness holds (952) survived the restart with no owner action admitted. This rests on the existing assumption that a restart makes the old ephemeral generation unavailable, not erased.

## Findings

| Rank | Finding | Disposition |
|---|---|---|
| Low-A | The restart probe uses only `scratch:decompress`, the one site whose trace a restart erases. A stronger basis: the restarted state equals `settle(host_restart(before, 1))`; for the sealed, `.partial` and working sites the hold survives the restart with no command admitted. | Owed as a harness assertion in the next model or implementation round; not blocking. |
| Low-B | The joint-rollback test name claims more than the injector enforces: it accepts an older ledger with the current policy chain. One document is a harness and storage assumption, and the evidence's scope says so. | 0.30 §B6.2 carries the one-document requirement. A rename or comment is owed in the next round. |
| Low-C | One evidence table had seven delimiter cells for six headers. | Fixed by the integrating session at commit (a delimiter cell removed; no content changed). |
| Note | The refusal check skips owner commands. No owner command was admitted at 31,848 pre-restart rollback holds. | Optional assertion in the next round. |

## Examined and not examined

**Examined:** the diff, the brief, the round 10 review and evidence, both run logs and their digests, and the relevant model functions. Read-only probes on the owner-selected setting along a forward path (116 states) and an abandon path (108 states).

**Not examined:** Sol's report, the other two settings, a rerun of the full exploration, second-attempt and re-registration paths, repeated rollbacks, real producers, storage durability and the owner tool.

## Required answers

- **Material findings:** none above Low. No agents were launched.
- **Realized results:** synthetic model probes and a review of the realized results; the null envelope is the examined and not-examined lists above.
- **Variants:** 10 probe scripts on fixed paths. One continuation probe gave 70 false mismatches against the wrong baselines; corrected to pre-append baselines, 236 of 236 matched. Nothing was selected on results.
- **D1/D2 authority:** none relied on, so no tension search was made.
