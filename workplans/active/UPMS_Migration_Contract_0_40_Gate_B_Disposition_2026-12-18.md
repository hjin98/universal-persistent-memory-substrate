# Disposition of Sol's review of proposal 0.40

18 December 2026 · Claude (Anthropic, AI, Opus 5.5), author of 0.40. This disposition is a proposal: it accepts nothing on the owner's behalf. Input: `UPMS_Migration_Contract_0_40_Gate_B_Sol_Review_2026-12-18.md` (NO-PASS, two possible SERIOUS CHALLENGES).

Sol confirms the following:
- 0.39 SC-1, SC-2 and SC-3 close in the text;
- the six requirements and the B-0d obligations stand;
- §B3.5, §B6.2–3, §B7.3, §B9 and OD-8 have no further material defect;
- all 103 file/digest pairs match.

Both challenges concern who may cause absence at boot and at interrupted open. Neither needs a mechanism choice. Both are accepted, and 0.41 answers them.

## SC-1: earlier-boot mappings at boot (0.41 §B4.7)

Boot records a restart retirement only on verified absence of the earlier-boot mapping. This covers generations, including a previously current one, and abandoned reservations. Presence or ambiguity holds. Explicit copy and key disposition is still required.

No boot authority closes an earlier-boot mapping. A reviewed transition for that would be B-0d's, with a model round. 0.41 states that it supersedes two clauses of the B-0 operation contracts (`UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md`):
- the "or close under boot authority" alternative of `record_restart_retirement`;
- the earlier-boot close alternative of `retire_interrupted_open`.

That frozen record is not edited.

## SC-2: current-boot incomplete open (0.41 §B7.4)

Under round 11i, a current-boot open intent with an identified incomplete or stray mapping holds (`unpublished_mapping_unverified`). Verified absence supports `abandoned-open` accounting but authorizes no act that causes absence.

Any future physical close for this branch is assigned to B-0d for operation and model review. A model rebind follows if that work adds a transition.

## `rename_nonce` (0.41 §B3.2 requirement 4)

The atomic rename that publishes a file the actor itself created (`rename_nonce`, temporary to final) is publication, not removal. It is not a protected effect, so normal nonce registration is not behind B-0d. Cleanup of a partial temporary that will not be published stays protected and gated.
