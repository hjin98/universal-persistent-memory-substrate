# Cross-family check of Gate B model round 11h

17 December 2026 · Claude (Anthropic, Opus 5.5), a subagent of the integrating session, acting as cross-family checker of GPT-6.2 Sol's round 11h. It inspected the uncommitted diff on `31fbf40` read-only, with its own model probes. Claude's own re-run of both modules is recorded at commit.

## Verdict

**PASS with repairs.** Both repairs are wording in proposal 0.34; no model code needs to change. No fail-open, order-dependent or new stuck state was found.

## Findings

- **F1: SC-2 is closed.** `_proof` is the only reader of attestations. It now collects every distinct digest for the scope and refuses when there is more than one.
  - `reconcile` holds with `conflicting_attestations`, so `may_serve` is false. `begin` and `apply` refuse.
  - No handler swallows the refusal.
  - The independent probe covered:
    - 242 constructed states and 1,104 variants (the unknown-write overlay, owner-first policy incidents and host restart);
    - all 21 check types, including the exempt checks and the FIRST and POLICY branches;
    - a contradictory digest added before and after the bundle.

    No conflict was admitted, no outcome depended on order, and equal-digest duplicates changed nothing.
  - Three other lookups take the first match: nonces, request identifiers and filesystem identifiers. These supply fresh identifiers, not proofs, so they are outside SC-2. 0.34 states that each must have one value per scope.
- **F2: No stuck state.** A conflict hold writes nothing. At the 291 cuts where a plan held on a conflict, the original single digest restored the original plan every time.
- **F3: Repair, wording.** A conflict that appears between planning and `apply` is admitted when `apply` does not re-check that proof. That is the case for first-recorded and exempt checks: 27 check and operation pairs. In every case, omitting the proof is admitted in the same way, which matches the stated reading that the plan pins a first-recorded proof. **Repair:** the adapter's duty to invalidate a plan before the effect also covers evidence that becomes ambiguous, meaning a second digest appears in the same scope. 0.34 §B6.3 states this.
- **F4: O2 is closed.** A mismatch in the RELEASE allocation or the REMOVE generation now refuses. The other scope fields are legitimately different scopes or deliberate fresh authorizations, and none fails open.
  - One low observation, from round 11f: between a second-attempt RESCIND and its cleanup, the ABANDON record lookup reads the prior attempt's row. Nothing advances in that window.
  - Fixtures use one digest per check across attempts, so the sweeps cannot tell attempts apart by digest.
- **F5: Compatibility.** The numbered rows are identical to 11g. All bound hashes match, and no assertion or mutant was removed. The three new mutants are meaningful.
- **F6: Repair, authority.** OD-3 binds the round 9 executable as normative for §B6.3, and its `_proof` also takes the first match. The ratified §B6.3 model therefore has the same order dependence. **Repair:** 0.34 records this as a possible SERIOUS CHALLENGE against ratified 0.28 §B6.3 and asks the owner to supersede it by rebinding the round 11h executable (OD-8).

## Not examined

- The full 11,805-state schedule; the probes used about 1,350 states.
- The test suites, which another run was using.
- Live producers.
