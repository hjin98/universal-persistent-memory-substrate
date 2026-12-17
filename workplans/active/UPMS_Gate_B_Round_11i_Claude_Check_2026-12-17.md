# Cross-family check of Gate B model round 11i

17 December 2026 · Claude (Anthropic, Opus 5.5), a subagent of the integrating session, acting as cross-family checker of GPT-6.2 Sol's round 11i. It inspected the uncommitted diff on `d8d68b2` read-only and ran in-memory model probes. Claude's own re-run of both modules is recorded at commit.

## Verdict

**PASS.** Nothing material needs repair.

## Results

1. **No cut lets one attempt accept another attempt's digest, or refuse its own.** The probes, with distinct digests per attempt, covered 912 states from attempt 2 onward:
   - rescission and cleanup;
   - a third attempt after rescission;
   - ABANDON, FORWARD and CORRECTED;
   - release, and the next PREPARE.

   A further 184 states covered re-registration across attempts. Attempt 1's digest was refused in 10,151 checked calls. On round 11h, the same probe flags the 20 ABANDON failures that round 11i repairs.
2. **The effective-attempt reading holds.**
   - Attempt numbers count every PREPARED row, so no number is reused.
   - Between RELEASE and the next PREPARE, and after rescission cleanup, the effective attempt is the released attempt.
   - While a rescission is pending, only ABANDON is checked, under the rescinded attempt.
   - DISPOSE looks an unbound generation up under attempt zero and a bound one under the head attempt. No lawful path records an entry under the other key.
3. **The substitution and conflict probes give the same results as on round 11h.**
4. **The table changes only in:**
   - the conflict count (+8 ABANDON refusals);
   - the repairs section;
   - the hashes.

   No assertion was removed. Both new mutants are meaningful. Of four extra mutants, three were caught. The fourth removes a guard that cannot be reached through `_checked_proof` (below).

## Observations

- **Defensive guard.** The `canceled.attempt == attempt` guard in `_recorded_proof` cannot be false through `_checked_proof`. It is defensive. A direct-call assertion would make it testable.
- **Host replay.** The host replay's written-selection block now runs at attempt 2. Attempt-1 coverage of that block now rests on other tests.

## Not examined

- A multi-attempt DISPOSE route end to end.
- The full exploration and Sol's 112 mutants.
- The host suite.
- Live producers.
