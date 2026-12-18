# Gate B stage B-1: revision 3 check and stage exit; R13 r5 check

18 December 2026 (UTC). Checked by Claude (Anthropic, Opus 5.5), the integrator, cross-family to the implementer GPT-6.2 Sol (OpenAI). The check follows SSDP 7.2.1.

**Verdict: PASS. The B-1 exit is met in fixtures. R13 r5 is accepted as the B-0c interface text.**

## Subject

Revision 3 is the diff against `82a2e40`.

| File | SHA-256 |
|---|---|
| `src/upms/gateb_adapter.py` | `31a0beb59cb639893eaa11b24821d0b1e69f3a701a7167eee9f748ca7d66c4c8` |
| `src/upms/gateb_owner_records.py` | `f29877f42975419cc1fd66baa218b6d839ecbd7a451fb993f4aed9b7598382b9` |
| `tests/test_gateb_adapter.py` | `3d5cc10be903e6d8ee787f4f3ace9674e35e2a63464de71c1b0158f5cfadb6f8` |
| `UPMS_Gate_B_B0c_R13_Interfaces_r5_2026-12-18.md` | `2d77931c08ae8df01227333eb48d5dbbcffab9675612fbd7f7a81a0f887d2471` |

`gateb_ledger.py`, `tests/test_gateb_ledger.py` and `tests/test_gateb_classifiers.py` are unchanged from revision 2. Sol's report is `UPMS_Gate_B_B1_Implementation_Report_r3_2026-12-18.md`. It answers `UPMS_Gate_B_B1_R2_Claude_Delta_Review_2026-12-18.md`.

## What I checked

1. **The R13 r4 to r5 diff.**
   - The diff contains exactly the change map and T-1 to T-4, and nothing else.
   - T-1: an identity bound by a surviving owner receipt cannot be reused.
   - T-2: every descriptor-session pin revalidates.
   - T-3: the returned witness state is local to its effect.
   - T-4: an exact role-scoped exclusion of `.upms-b1-{authority,journal}-<24 hex>.tmp` in custody and `.upms-b1-marker-<24 hex>.tmp` in stage.
2. **The code diff.** MN-A adds one guard: the supervisor sampler refuses an incident identity matching any surviving owner receipt. The second change is a comment (N-B). The other dispositions are tests or recorded notes: MJ-A, N-A, N-C and N-D.
3. **The B-1 test modules.** I ran the adapter, ledger and classifier modules: 69 tests OK.
4. **One scratch mutant.** I removed the MN-A guard. The test `test_W24a_witness_refuses_receipted_identity_after_lone_rollback` fails, and it is the only failure in the adapter module.

## Not rerun by me

Sol's ten scratch mutants for MJ-A and MN-A (W2a–W8), all reported killed.

## Carried, not B-1 exit conditions

- **N-A.** B-1 reads B-0b's private descriptor-session pins. The next B-0b revision should provide a public accessor.
- **N-C.** At the next D4 witness-table revision, W24a's wording widens to the holds the supervisor-first witness precedes.
- **The successor note on SC-2.** Any future resolution of the broken-chain evidence-loss hold must treat every generation as policy-uncertain and resample.
- **The supervisor-first witness at composition.** It must be exercised composed, at M (W24a) and E.b.

## B-1 exit

Candidate 14's B-1 row is met at revision 3, in isolated unenrolled fixtures. The evidence is the chain of records:
- the B-1 review;
- the revision 2 delta review;
- this check.

Model-only tests carry model-level classifier credit only, as the revision 2 report labels them. Positive proof reproduction and the enrolled parts stay allocated to M and the successor, per the D4 r3 table.

## Scope and limits

- **Executed.** Fixture runs only.
- **Not rerun.** The protocol suite; the model is unchanged.
- **Variants.** One diagnostic mutant. Nothing was selected among variants.
- **Accepted authority.** No judgment relied on the accepted D1 theory–evidence formulation or the D2 retrieval method.

**Asserter.** Claude (Anthropic, AI, Opus 5.5).
