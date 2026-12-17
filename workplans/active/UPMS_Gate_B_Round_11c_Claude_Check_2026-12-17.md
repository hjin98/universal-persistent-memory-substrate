# Cross-family check of Gate B model round 11c

17 December 2026 · Claude (Anthropic, Opus 5.5), integrating session, cross-family checker of GPT-6.2 Sol's round 11c. Read-only inspection of the uncommitted diff on `55618c9`, plus Claude's own re-run of both modules (recorded at commit).

## Verdict

**PASS.** Both findings of the round 11b repair check (`UPMS_Gate_B_Round_11b_Claude_Repair_Check_2026-12-17.md`) are closed.

## What was checked

- **Medium-1 (RESCIND).** The model change is one condition. RESCIND now requires `migration_writes == ()` (positive absence) together with the existing rescission prefix, and otherwise refuses with `irreversible_or_unproved_preparation`. A present unauthorized write keeps its existing hold. The focused test covers three cases:
  - refusal under an unknown observation;
  - admission with positive absence;
  - the present-write hold.

  The mutant that removes the guard is killed.
- **Low-2 (admission comparison).** The sweep calls `begin` directly for ABANDON, START, WRITE and RESCIND under both observations at every principal state. That makes 11,805 × 4 × 3 settings = 141,660 paired probes, independent of the scope predicate the reconcile oracle copies.
  - Any admission under the unknown observation fails the run.
  - The admitted sets under positive absence are asserted exactly, including both rescindable prefixes of the second preparation, which the schedule does not otherwise take.
- **No other change.** The numbered rows and the overlay's reconcile and serving results are reported unchanged from 11b. No assertion was removed in the diff.

## Not examined

- The full regenerated table, beyond its repair section.
- The other two settings' outputs, other than through the run results.
- Real producers.
