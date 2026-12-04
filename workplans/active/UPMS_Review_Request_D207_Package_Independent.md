# UPMS Review Request: the D-207 Package (D2 1.16, Evidence 1.77, D4 0.75, Bench Plan 1.8, Core 6.33), Independent

3 December 2026 · prepared by Claude (AI, Opus 5.5) under D-147 · for an independent review from outside the author's family, read-only

**Please falsify the answer to your SC-D205-R3-01.** The owner ratified the D-205 package (D-206, `UPMS_Owner_Ratification_D205_Package_2026-12-03.md`, sha `4ce12e0315bc725c61b04622d5f1ad28af958b633479431665aee8953ba50c30`) and then chose the study's rule and size (D-207, `UPMS_Owner_Decision_Study_Rule_2026-12-03.md`, sha `4243e4b703319d379465dbc8f085eb7b135aa7ec70ef24d643790e2b3666d058`): at most 5 points worse overall and 20 in any category, with 200 held-out conversations. The planning table the owner saw is in `UPMS_Owner_Questions_27_2026-12-03.md`.

| File (under `workplans/active/`) | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Method_D2_Candidate_1_16.md` | `963a4d8843caedd435b357f358e94dcb6a33081beae86661c100c349768ae9ae` |
| `UPMS_Retrieval_Method_D2_Candidate_1_16_Change_History.md` | `e79e44e6ac4216a69d458aa18168a712d55a846d458992aacae37dbf53d4f221` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_77.md` | `9854349536eed8212c1c8b7db0903584b2e707fd0fe2ee4f73f36b2193d18f49` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_77_Change_History.md` | `7772507f0f43186bb8a1c836a15099782376aa682b966fb5e207f5b71109dbd2` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_75.md` | `0e28561ee0d3e13d54262c54507d6cd9f79b375dd3811b3e36f6eccc110c36a4` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_75_Change_History.md` | `b32987c4babff2dd28925a0999bf8570f86c017aaa015f2a66e23f5193a13cb7` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_8.md` | `6f0911faf232f4078423b543e0154ee34775f685a16f2c0eaef9ffede4f09f3f` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_8_Change_History.md` | `4bcd3be1ef17297512ca68e7e78e0dc5eb7cbdd069a69e9c61a0e4f70387d40d` |
| `UPMS_Architecture_Manual_Review_Candidate_6_33.md` | `55ff830ad5f92037235b87314643da9407dc624df0265eff21c51f1b796ee589` |
| `UPMS_Architecture_Manual_Candidate_6_33_Change_History.md` | `53a8515e31728aa4ad9ebf048a8b30a61123b6b6d4fb58f158c396e247834ef9` |

The accepted-current predecessors are the texts D-206 binds. Each map replays byte for byte.

**The method** is D2 §10.8: a betting test for the mean of bounded paired differences (Waudby-Smith and Ramdas, arXiv:2010.09686), one-sided at 0.025 per condition, over episodes in a frozen order. Evidence §6.6 applies it; the bench (§5) uses the same test once the owner sets its margins.

**The author's development checks** (scripts `.dev/wip/stats/power.py`, `joint.py`, `check.py`; please rerun or replace them): on six populations placed exactly at a margin, the false-pass share was at most 1.83% at 200 units; on your round-two and round-three counterexamples at most 0.53% at 300. They are planning calculations, not evidence of a study.

**Please attack hardest:**
1. The test's validity: the stake's predictability, its cap, the supermartingale argument, the running maximum, the interval by inversion, the numerical rule at the threshold.
2. **The population and independence:** one frozen generator, episodes with one to three categories drawn independently, the per-category subsequences, a category below 30 episodes, shared phrase banks and fact names across episodes.
3. The intersection rule's level; the fail, inconclusive and pass outcomes; baselines that gate or do not.
4. The validation of §6.6 (b): can it pass vacuously? Is the 20-point category limit stated truthfully where a true 19-point loss may pass?
5. Core 6.33 §15.2 against D-207 and the rest of the core; D4 and bench consistency; whether any use stays suspended that should, or is released that should not.
6. The text requirements of §6.6 ("Text"): testable, and free of a new way to favor a system?
7. V-1, V-56, C-7.1-1, X31(c), and D4 §10.5's session gaps.

**Please decide** PASS or NO-PASS for (a) D2 1.16, (b) evidence 1.77 with D4 0.75 and bench plan 1.8, (c) core 6.33, with findings and the standing questions. Read-only; run no database suite; you may run small numerical checks. Do not judge code in `.dev/wt*`.
