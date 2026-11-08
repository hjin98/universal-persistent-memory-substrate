# UPMS Owner Questions, Set 6: Ratify D4 0.38 with Evidence 1.40, 8 November 2026

8 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority you delegated on 7 November (D-147) · owner questions, not decisions

## 1. Ratify D4 0.38 with evidence 1.40?

**What you are deciding.** Whether these texts replace D4 0.36 with evidence 1.38 as accepted-current, realizing your decision D-150.

**What changes.** They change exactly one rule. Take an operation entry in the recovery log that has no decision and no canonical result row, and whose preconditions fail:
- at **ordinary start-up** it is decided `void`;
- in **restore** it is contained (`restore_unresolved`).

D4 0.36 was contradictory here (SERIOUS CHALLENGE SC-I2-01). Evidence 1.40 adds case RL-1(n), which checks both outcomes on independent copies of one starting state.

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38.md` | `d6e0a9a6e71957140f03df43a02b2e78fc46ca78bc9abbf00a1bbf8e1b88bc7f` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40.md` | `09d5aab85c2af3112f2990b90e2693274385cd4c16c735d601c62308a040701b` |

**Review.** Astra (OpenAI family, outside the Claude author family) reviewed the change in two rounds:
- In `UPMS_Slice_1a_Core_Increment_3_D4_0_37_Astra_Review.md` (`366f3c45…`) it judged the rule change sound on its own and found SC-I3-01 in the evidence text.
- In `UPMS_Slice_1a_Core_Increment_4_D4_0_38_Astra_Review.md` (`5cffb6bb…`) it gave **PASS for D4 0.38 with evidence 1.40 as the successor pair of 0.36 and 1.38**. It closed SC-I3-01 and confirmed that the change histories replay exactly.

**Companion.** Profile 0.44 (`02176730…`) changes nothing but its companion references and stays a proposal.

**Consequence.** After ratification the implementation moves from the interim start-up containment to the `void` decision. That makes RL-1(n)'s start-up half realizable; the change is a few lines in `src/upms/logged.py` and its test.

**Recommendation:** ratify D4 0.38 with evidence 1.40 at these hashes, replacing D4 0.36 with evidence 1.38.

## 2. Gate 0: the second machine (unchanged, D-152)

Gate 0's remaining probes (P-2, P-3, P-8, P-10) wait for the second machine:
- its identity;
- its SSH endpoint;
- whether it also holds the recovery-log copy.

**Recommendation:** name it when convenient.
