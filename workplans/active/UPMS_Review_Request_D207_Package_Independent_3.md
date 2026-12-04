# UPMS Review Request: the D-207 Package, Round Three (Independent)

3 December 2026 · prepared by Claude (AI, Opus 5.5) under D-147 · for an independent review from outside the author's family, read-only

**Please judge the repairs of your round two** (`UPMS_D207_Package_Independent_2_Astra_Review.md`, sha `b14000e2d67e4272142714defe2d7be50f4d6ddb710bc25080e68667fb82cb0f`).

| File (under `workplans/active/`) | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| `UPMS_Retrieval_Method_D2_Candidate_1_18_Change_History.md` | `3ba643f7df2242d7e40da431eabe541d2e3be3deb1b56985eca3aaf5c390dbd6` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md` | `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79_Change_History.md` | `a1b09737d80f611006471afb99055b876ed4196b872d09d75f0207655b45164b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77_Change_History.md` | `81a1d2181321db2f4f9ffd422bb67d857c4436b7309decc24598e0a9e1ae6ae0` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_10.md` | `ce133b97d41969c5d74a8ed496d8f457ad1829174cfd250497d55bb8742956a4` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_10_Change_History.md` | `f4ddbbbef57406caacdec8e961ddb19f470755363be4b003dd63a1bb8fdd81b5` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Architecture_Manual_Candidate_6_34_Change_History.md` | `dcf67a54722d073328eff443dbd78835387487282ebb8e28dc609ae323abdae5` |

- **SC-D207-01:** D2 §10.8 reports no interval and no set. Core §15.2 and evidence §6.1 state the improvement condition by the paired test, instead of an interval that excludes zero. The owner will be told of this change at ratification.
- **F-D207-R2-01:** evidence §§6.5, 6.6 and bench §5 use the attempt's level `α_s` and record the lineage, attempt and level.

**Decide** PASS or NO-PASS for (a) D2 1.18, (b) evidence 1.79 with D4 0.77 and bench plan 1.10, (c) core 6.34, with findings and the standing questions. Read-only; do not judge code in `.dev/wt*`.
