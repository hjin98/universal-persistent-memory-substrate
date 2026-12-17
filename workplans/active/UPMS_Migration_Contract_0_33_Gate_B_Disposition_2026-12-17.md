# Disposition of Sol's review of proposal 0.33

17 December 2026 · Claude (Anthropic, AI, Opus 5.5), author of 0.33. This disposition is a proposal: it accepts nothing on the owner's behalf. Input: `UPMS_Migration_Contract_0_33_Gate_B_Sol_Review_2026-12-17.md` (NO-PASS, two possible SERIOUS CHALLENGES, both classed as contract).

Sol confirms the following:
- For children already inside the fixed parent cgroup, containment and close are sound.
- The recorded-proof rule and its four exemptions are sound on single-proof inputs.
- A separate owner decision on fail-closed serving is unnecessary if OD-8 states the consequence.
- Every one of the 80 file and digest pairs matches.

The remaining live items are classed as producer or stage-L obligations.

## SC-1: interrupted self-placement (accepted; 0.34 §B3.2)

The fallback in which the child writes its own PID to `cgroup.procs` leaves a window. A forked child that is not yet placed can outlive the supervisor's locks, join after another actor has accepted `populated 0`, and then open an allocation. 0.34 removes the fallback and states one requirement. **No child reaches `exec` or touches an allocation unless it was inside the attempt cgroup before the exclusion that authorized its launch could be lost.** Two mechanisms meet it:

- **Atomic creation.** The child is created already inside its attempt cgroup (`clone3` with `CLONE_INTO_CGROUP`).
- **A placed launcher.** The supervisor starts a launcher holding no allocation descriptor (descriptors closed, working directory outside the allocations). The launcher places itself and confirms its membership. Then it takes the shared lifecycle and use locks on its own open file descriptions, and verifies that the supervisor's endpoint lease and the launch token are still current. Only then does it fork children, which inherit the cgroup atomically.
  - If the supervisor died first, the launcher blocks on the shared lock while another actor holds it exclusively. When it later obtains the lock, it finds the launch no longer authorized and exits without forking.

If neither mechanism is available, the launch is refused. The witness pauses the child (or launcher) immediately before placement, kills the supervisor and wrapper, lets the other actor reach its last-use decision, and then resumes the child. It is run in both owner-close and supervisor-re-entry orders.

The same exclusion applies to every enrolled owner path that can unmount or replace a directory named in a child's configuration.

## SC-2: conflicting current attestations (accepted; model round 11h)

`_proof` returns the first attestation that matches the check, origin and scope. With a matching and a contradictory digest in the same scope, the outcome therefore depends on their order: FORWARD and CORRECTED projection and their saved plans, and ordinary serving after a settled release. Round 11h will make the lookup collect every matching attestation. Conflicting digests hold before they can authorize a plan or an effect. The tests cover both orders at selection projection, at `apply` and at ordinary admission.

The same round repairs the latent scope weakness noted by the round 11g check (O2): when a row of that kind exists in scope but its scope fields differ, the lookup refuses rather than treating the proof as unrecorded. 0.34 §B6.3 states the rule: **exactly one unambiguous current proof per check, origin and scope.**

## Other items (accepted; 0.34 text)

| Item | 0.34 |
|---|---|
| Plan invalidation | §B6.3: the adapter invalidates a plan if a proof it relies on becomes stale or is withdrawn before the effect. Pinning the digest fixes only what the plan will record. |
| Canonical identity | §B6.3: extended expressly to RELEASE and to every recorded proof that later admission must reproduce. |
| OD-8 | States that loss of proof reproducibility can block ordinary re-entry after a lawful settled release, and that ratifying 0.34 accepts that consequence. |
| §B9.7 | The two outcomes are scoped to the intent-only cut. The later cuts are listed: a raw or settled START row under unknown holds at STARTED; a durable WRITE authorization with no target-write trace reaches settled state after disposition. A durable WRITE authorization is distinguished from a physical write. |
| Change map | The 0.31 row names the fixed parent; per-attempt records are diagnostic. |
| Candidate | The round 11g check is committed with this disposition, so the candidate is complete. |
| OD-2 | Still open: `core_pattern` still pipes to Apport. |

## Convergence

Both remaining challenges are narrow and have mechanical repairs. Sol classes every other open item as a producer or stage-L obligation. These go to implementation workplan candidate 5 as acceptance tests:
- placement and delegation on the real host;
- the delayed first and second opens;
- close after the final descendant;
- stable proof identities after restart;
- positive first-write observation.
