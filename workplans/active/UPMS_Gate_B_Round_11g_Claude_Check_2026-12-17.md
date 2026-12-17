# Cross-family check of Gate B model round 11g

17 December 2026 · Claude (Anthropic, Opus 5.5), a subagent of the integrating session, cross-family checker of GPT-6.2 Sol's round 11g. It inspected the uncommitted diff on `04c3af7` read-only, using its own substitution sweep and model probes. Claude's own re-run of both modules is recorded at commit.

## Verdict

**PASS.** Round 11g meets its aim: one shared rule requires the recorded digest wherever a durable row records a proof, and a sweep enforces it. Observations O1 to O3 do not block. Proposal 0.33 states them.

## Falsification results

1. **The independent sweep accepted no substitute where a row records the digest.** The checker's own harness, independent of Sol's oracle, traced which checks each call consults. For each, it compared matching, omitted and substituted evidence, and re-applied each planned step with the substitute. It covered `reconcile`, `may_serve`, every admitted `begin` under both lock modes, and `apply`, over:
   - all 11,805 principal states under both write observations;
   - the ABANDON, FORWARD and CORRECTED paths through release and de-enrollment, including enrollment;
   - 3,910 crash and restart recovery states with owner DISPOSE and RESOLVE_UNBOUND;
   - 5,032 policy-incident and re-registration states.

   Every scope substitution was refused: the ABANDON attempt, the RELEASE allocation, the selection scope, the generation and the policy incident. A second attempt with all-new digests ran the same sequence, so the lookups are local to each attempt.
2. **The mechanism is shared.** `_has` calls only `_checked_proof`, which always consults the recorded-proof table. The only exempt call sites are PREPARE, OWNER_CLOSE and CLOSE_RESULT.
3. **The exemptions are right.** Across 10,548 states, no record ever contains the PREPARE, OWNER_CLOSE, CLOSE_RESULT or FORENSIC_GUARD digest. FORENSIC_GUARD is pinned by the plan through `apply`. That is acceptable if the guard is a current-state predicate whose subject is fixed by the selection scope, which 0.33 states.
4. **No stuck states with matching proofs.** Crash and restart replays from all 242 path states end exactly as in 11f.
   - **Sol's stranding risk is confirmed.** With a re-measured, different digest, every bound cut holds with a named reason and admits no command. The reasons are image, retained-original, release, enrollment, selection and de-enrollment revalidation.
   - **New in 11g.** Ordinary serving of a settled release now depends on reproducing the RELEASE digest recorded at release time.
   - This is fail-closed, not a model defect. It supports the producer obligation at 0.33 §B6.3 and B-0c.
5. **Rows, assertions and mutants.**
   - The numbered rows are byte-identical to 11f.
   - The table, executables and all six run logs match the evidence.
   - No assertion was removed.
   - The six new mutants are meaningful and caught (107 caught in total).

## Observations

- **O1 (minor; present in 11f).** `apply` of a step that records a proof for the first time does not re-check that step's own proof. 16 of 18 command kinds behave this way, including WRITE, RELEASE and DEENROLL; ENROLL and START do not. This is consistent with ratified 0.28 §B6.3, under which `apply` re-checks the actor, lock mode, session, preflight and policy sample, not the plan's own new attestation. Within one acquisition, the plan's after-state pins the first-recorded proof. 0.33 states this reading.
- **O2 (latent).** `_recorded_proof` fails open on a scope mismatch for the RELEASE allocation and the REMOVE generation. Neither is reachable, because the PREPARED row fixes the selected binding. **Repair:** refuse when a row of that kind exists in scope with different scope fields. Recorded for the next model change.
- **O3 (producer obligation at B-0c).** Only ABANDON carries an attempt. Producers must bind IMAGE, READER, WRITE, IMAGE_GONE, ACCOUNT and TERMINAL attestations to the attempt and cut, so that an earlier attempt's attestation cannot be replayed as a first record.

## Not examined

- The full suites. Overlay and rollback counts were checked by their digests only.
- Policy and re-registration coverage is representative, not exhaustive.
- Anything live.
