# Cross-family check of Gate B model round 11e

17 December 2026 · Claude (Anthropic, Opus 5.5), a subagent of the integrating session, cross-family checker of GPT-6.2 Sol's round 11e. It inspected the uncommitted diff on `be88788` read-only, with bounded in-memory model probes. Claude's own re-run of both modules is recorded at commit.

## Verdict

**PASS with repairs.** Round 11e closes SC-3 of Sol's 0.32 review for FORWARD and CORRECTED. R1 goes to a small round 11f. R2 and R3 go into the 0.33 text.

## Falsification results

1. **Proof binding holds.** One check is applied at the append, at the raw projection and in `apply`. Sol's tests cover:
   - matching, different and omitted digests;
   - a wrong attempt, WRITE record or allocation;
   - FORWARD and CORRECTED, under both observations, at both cuts;
   - each of the four CORRECTED proofs.

   Claude's probes added every other real allocation, unscoped-only evidence and a wrong-digest attestation ahead of the matching one. All 136 cases held at reconcile, and every saved step applied was refused.
2. **`apply` re-checks the planned proof, and no stuck state was found.**
   - Host restart and process crash at both cuts, for both routes and both observations, reach the projected selected authority. From there they proceed, or hold for owner disposition as expected.
   - A re-issued guard refuses only the old plan; a new plan continues.
   - Two conflicting attestations in one scope hold. This is deliberately fail-closed.
3. **The principal rows are byte-identical to 11d.** The only changes are:
   - the continuation-omission count, 5,120 → 5,376, from the new forensic-guard omission;
   - the digests.

   The host file adds one model-only block of new assertions and weakens no host assertion.
4. **The 12 new mutants are meaningful,** and each is caught at all 68 applicable placements. No assertion was removed. One mutation anchor was moved, keeping its family equivalent.
5. **Sol's reading holds if digests are canonical:** a different digest holds, because no witness of equivalence between digests exists. It is consistent with B-0 D1 ("substituted proof … invalidates dependent work") and with 0.28 §B6.3.

## Findings and repairs

- **R1 (material; pre-existing, same class as SC-3).** Under positive absence, the raw ABANDON projection accepts a different ABANDON digest, and `apply` passes after the ABANDON proof is omitted or changed. The pending ABANDON append is exact-bound. Under unknown it holds, as round 11d intends. **Repair:** round 11f binds the row's digest at the ABANDON projection and re-checks it in `apply`.
- **R2 (contract text).** `apply` now repeats attestation checks for the written-selection operations, which is more than 0.28 §B6.3 and B-0 D1 state. **Repair:** 0.33 states the extension, the selection attestation scope and the forensic-guard check.
- **R3 (producer obligation).** The result, exchange and retained-original digests must be canonical content identities, stable across reboot, process restart and session reacquisition. Otherwise every re-measurement after a crash holds permanently: a mismatch holds as `selection_revalidation_required`, with no Gate B clearance. **Repair:** state the obligation in 0.33 and B-0c, and record the hold as fail-closed.
- **R4 (minor test gap).** Fixtures give scoped and unscoped attestations identical digests, so a mutant that records the unscoped proof would survive. The append binding still catches substitution. Note it for round 11f.

## Not examined

- The full suites.
- Per-reason rollback counts, which are not in the logs.
- Overlays under policy incidents at these cuts.
- Exit-witness internals.
- Host shims beyond the added block.
- Anything live.
