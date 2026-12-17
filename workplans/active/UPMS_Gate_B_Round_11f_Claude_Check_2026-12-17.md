# Cross-family check of Gate B model round 11f

17 December 2026 · Claude (Anthropic, Opus 5.5), a subagent of the integrating session, cross-family checker of GPT-6.2 Sol's round 11f. It inspected the uncommitted diff on `39966c3` read-only, with in-memory model probes. Claude's own re-run of both modules is recorded at commit.

## Verdict

**PASS with repairs.** Round 11f's own changes are correct: R1 and R4 are closed and nothing regressed. The projection audit was incomplete, though, and its STARTED reading is false in the model. A round 11g repairs F1 to F5 before proposal 0.33 binds the model.

## Falsification results

1. **R1 closed.** ABANDON was tried at the pending and raw cuts with:
   - matching, different, earlier-attempt, omitted and empty digests;
   - a wrong attestation ahead of the right one;
   - a wrongly scoped proof and a wrong origin.

   Matching proofs advance. Every other case holds at reconcile and is refused in `apply`. Under unknown, all hold.
2. **RELEASED and DEENROLLED at the raw cut are bound.**
3. **R4 closed,** including a CORRECTED-only variant of the mutant.
4. **No stuck states.** A crash and a host restart with matching proofs, at every ABANDON, RELEASED and DEENROLLED cut, still progress.
5. **Rows unchanged.** The 11,805 numbered rows are identical to 11e. No assertion was removed, and every new mutant is caught.

## Findings

A substitution sweep replaced the digest of each Check type with a different one, at 240 states on the ABANDON, FORWARD and CORRECTED paths through release and de-enrollment, under both lock modes. Four substitutions are still accepted where a durable row records the digest.

- **F1 (material; falsifies the STARTED reading).** STARTED checks IMAGE by presence only, at the pending and raw cuts, although the `image` row records the IMAGE digest. With a substitute IMAGE digest, all of these pass:
  - START's `begin`, the append and the authority projection;
  - `apply`;
  - `begin(WRITE)`, the first irreversible write.

  **Repair:** bind the recorded image digest in all four places.
- **F2 (Sol's open question; a real gap).** The retained-original intent's projection and settlement accept a substitute RETAIN digest. That writes `original_retention_settled`, which enables EXCHANGE, a physical slot move. **Repair:** bind the recorded RETAIN digest at both steps and in `apply`.
- **F3.** After the authority projection, RELEASED still checks by presence only. With a substitute digest, these are accepted:
  - settlement and both release clean-up steps;
  - ordinary serving;
  - ADMIT, PREPARE and DEENROLL admission.

  **Repair:** bind the release proof there too.
- **F4 (owner effect; pre-existing).** Enrollment activation checks FIRST by presence only, although the `enrolled` row records the authorization digest. **Repair:** bind it.
- **F5 (minor).** The ABANDON attestation is not scoped to an attempt. The earlier-attempt case fails only because the fixture digests differ. **Repair:** scope it to the attempt in the model, and state the producer obligation in B-0c.

PREPARE, OWNER_CLOSE and CLOSE_RESULT accept substitutes, but no row records their digests. Sol's readings for PREPARED, SEALED, WRITE and RESCIND hold.

## Not examined

- The full suites.
- Overlays and rollback counts beyond the log digests.
- Policy-incident cuts.
- Host replay beyond the added block.
- FORWARD and CORRECTED under crash at 11f.
- Anything live.
