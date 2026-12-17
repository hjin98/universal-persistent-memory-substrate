# Cross-family check of Gate B model round 11d

17 December 2026 · Claude (Anthropic, Opus 5.5), a subagent of the integrating session, cross-family checker of GPT-6.2 Sol's round 11d. It inspected the uncommitted diff on `bba5e67` read-only, with bounded in-memory model probes. Claude's own re-run of both modules is recorded at commit.

## Verdict

**PASS.** Round 11d answers SC-3 of Sol's 0.31 review. No repair is required.

## Findings

1. **No decision that depends on absence proceeds under unknown.**
   - The model reads the write observation in four places. In two of them, unknown and `()` behave identically. The other two are the new hold and RESCIND, which requires `()`. Commands admitted under unknown are therefore a subset of those admitted under `()`.
   - Every reconcile branch before the new hold returns one of: a hold; a policy, owner-disposition, boot, enrollment or readiness step; or the enrollment-wait PROCEED, which has no ledger rows.
   - A bounded exploration covered 1,485 unknown states (996 inside the hold's scope; 14 seeds plus restarts under both observations; depth 4–5) and found 0 violations:
     - no supervisor command was admitted inside the scope;
     - the only owner commands admitted were PROJECT_POLICY and DISPOSE;
     - no state served.
2. **Completing a FORWARD or CORRECTED intent under unknown is safe.** Round 11c already admitted the FORWARD command, and every step after the settled selection, under unknown. Round 11d only removes the inconsistent hold in the intent window between them. The append still needs current result proof, and `may_serve` refuses at SELECTED.
   - **Residual (pre-existing; carried under B-0c).** After a WRITE record exists, an unknown observation cannot reveal a write by a foreign or unauthorized attempt. A present observation does reveal it (`migration_write_without_authorization`). Proposal 0.32 should state that FORWARD and CORRECTED completion relies on the result attestation binding the exact current target content.
3. **Each admitted owner operation stands on its own proof.**
   - DISPOSE needs a retired, non-current generation, so it retires nothing the started-recovery path could still use.
   - Readiness only feeds the host-ready check.
   - All 24 owner operations are listed in the evidence.
4. **Rollback classification.** 69,172 rollbacks that 11c reported as the blanket unknown hold now carry specific holds. Four are crash-equivalent and 252 remain the unknown hold. The total of 132,728 is unchanged. Every rollback is still a hold or crash-equivalent, and the new branch also requires the same hold under `()`. Nothing new is admitted.
5. **Tests.**
   - All seven new mutants are killed by their intended tests.
   - No assertion is weakened beyond the code change.
   - The 11,805 numbered rows are byte-identical to `51a1f64`.
   - Every digest in the evidence matches.

## Optional notes

- **(a)** The `intent.kind == STARTED` clause of the new hold duplicates the head clauses outside loss holds. Removing it is an equivalent mutant: harmless defence in depth.
- **(b)** The oracle `first_write_observation_required` copies the code's predicate. Widening the independent command sweep to every supervisor command inside the hold's scope would strengthen it.

## Not examined

- The host module, beyond digest equality.
- The test runs themselves.
- The three-profile reproduction, beyond its log lines.
- Live producers, real mappings and Gate C.
