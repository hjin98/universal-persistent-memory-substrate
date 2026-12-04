# UPMS owner questions, set 26: ratify the D-205 package

**3 December 2026.** Written by Claude (Opus 5.5), under D-147. Nothing here is decided.

## The question

**Do you ratify these six texts?** They write in the rulings you adopted today (D-205, set 25). Astra reviewed them in five rounds and recommends PASS for each.

| Text | Replaces | File (in `workplans/active/`) | SHA-256 |
| --- | --- | --- | --- |
| D4 specification 0.74 | 0.69 | `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_74.md` | `0035a9d605f3f48a3c7476403012b7dea4a0ef3eb9b0c9af8e1d86fc55dca8bd` |
| Evidence specification 1.76 | 1.71 | `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_76.md` | `113e83fd1e31259236171c15553bb638018ddb48f68fad028bbab6bebe574e2f` |
| Retrieval bench plan 1.7 | 1.2 | `UPMS_Retrieval_Bench_Plan_Candidate_1_7.md` | `d70976ea2ac14cb24513ed1eae7e66658770d1f5b6a05086d2e04b3cf6a7bc60` |
| Architecture core 6.32 | 6.30 | `UPMS_Architecture_Manual_Review_Candidate_6_32.md` | `85729d1af6f070818da1cd30c2b1948849b94bbe4bd41448867de65a8551b7bb` |
| Retrieval-and-scale annex 6.32 | 6.28 | `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| D2 retrieval method 1.15 | 1.14 | `UPMS_Retrieval_Method_D2_Candidate_1_15.md` | `03e51b808eda3693cb7884dc93ae96c2798d3d1e9a57719cbbcf05bce871599a` |

**Recommendation:** ratify.

## What differs from what you adopted

1. **Keys of deleted items (A2).** You adopted a separate store for them, outside the backups. The text removes the key once the item is fully purged, since nothing needs it and each older backup has its own copy. Deletions then complete, with less machinery. Astra found nothing that would still need the key.
2. **Search text used for embedding (B16).** You adopted "never retained". The text never retains the computed vector. Your search text stays, encrypted, in the recorded search plan, because the architecture requires that record.

**Added beyond the register:** exact rules for cutting text into pieces for embedding (D4 §9.7), and which baselines a study compares against (evidence §6.6).

## What stays open: the study's statistics (SC-D205-R3-01)

The pass/fail rule accepted at Gate 0 cannot reliably show that UPMS is at most 5 points worse than a baseline in each category. With about ten conversations per category, a rare but large loss may not appear in the sample.

**The texts say so, and they bar any use that depends on it:** no study freeze, no benchmark confirmation, no adoption of another search setup. Ratifying keeps that bar in place; it does not accept the rule.

Increments 18 to 20 need a replacement first. I will bring you options with real numbers, since the study's size and margins are yours to choose.

## What ratifying does not do

It accepts no code, merges no branch, and changes nothing that is running. Building the new rules into the product comes next, as part of increment 16c.

## Records

- Astra's reviews: rounds one (`6fa01a2c8542b1da…`, D2 PASS), two (`ee177b7773ab0c98…`, core and annex PASS) and five (`0ac06a542c9ad33f…`, D4, evidence and bench plan PASS), all in `workplans/active/`.
- D4's change map for 0.70 places every register row.
