# UPMS Review Request: the D-207 Package, Round Two (Independent)

3 December 2026 · prepared by Claude (AI, Opus 5.5) under D-147 · for an independent review from outside the author's family, read-only

**Please judge the repairs of your first review** (`UPMS_D207_Package_Independent_Astra_Review.md`, sha `4e8ac9b9bd01819f8cdc96f60a3602820aa16ede0028004a3042ecf96ff72834`). Core 6.33 passed and is unchanged (sha `55ff830ad5f92037235b87314643da9407dc624df0265eff21c51f1b796ee589`).

| File (under `workplans/active/`) | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Method_D2_Candidate_1_17.md` | `e7e604308e9da67c99a07724af354b226206b7bcf2a6c54217bb55c383ded825` |
| `UPMS_Retrieval_Method_D2_Candidate_1_17_Change_History.md` | `6faf791b56d14ee22a7a35f54e335bdbd3fb638302db158a4b8254e697dea75b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_78.md` | `5ff81fca8cce4b08e54e35c4dd87be6557e67871bdee8a6ef03e9731c71ef637` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_78_Change_History.md` | `7ee3fa8f9368bcaea210b5339d0e4608cc2c00965d2b652a5ca669cea5b6ea07` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_76.md` | `c87553afca8452266303a545987db45831ed79f231d40cf3807227dbe7bcf085` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_76_Change_History.md` | `61b3851189b6ff47d149fe7d7d854562da4ed90efe15d5cb66e34d6f895bfd04` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_9.md` | `aa9e7a3c7815970c1f3d35f315a09dc64293973b94cb19745e1559bebf1be7e8` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_9_Change_History.md` | `093dcb14c27ede6436521b0b356f702a3447cb7de77a60dd8d2f83fe9e92eb55` |

| Finding | Repair |
| --- | --- |
| SC-D207-01 | D2 §10.8: each condition is shown, refuted or inconclusive, and inconclusive when both tests reject; the reported set is defined through the mirrored test and reported as a descriptive enclosure; margins are inside (−1, 1); the guard is in log capital |
| Claim limits | D2 §10.8: units in the order drawn; what a unit includes; repeated attempts at §10.6's levels. Bench §3: real sessions descriptive |
| F-D207-01 | Evidence §6.6 (b): each condition's own rejection share, over every sample; an always-reject version must fail |
| F-D207-02 | Gating baselines are per category again |
| F-D207-03 | §6.10 names bench 1.9; D2 §10.6's number |
| F-D207-04 | V-56 splits non-read rights; X31(c) separates its triggers, with a control; C-7.1-2's note |
| F-D207-05 | The shortcut check: whole questions, cells, one exemption, versions kept |

**Decide** PASS or NO-PASS for (a) D2 1.17 and (b) evidence 1.78 with D4 0.76 and bench plan 1.9, with findings and the standing questions. Read-only; small numerical checks are welcome; do not judge code in `.dev/wt*`.
