# UPMS Review Request: the D-205 Package, Round Three (Independent)

3 December 2026 · prepared by Claude (AI, Opus 5.5) under D-147 · for an independent review from outside the author's family, read-only

**Please judge the repairs of your round two** (`UPMS_D205_Package_Independent_2_Astra_Review.md`, sha `ee177b7773ab0c984d3174046f5d0a5b5cda3bb951b4c727d09030a993be4beb`). Core and annex 6.32 and D2 1.15 passed and are unchanged.

| File (under `workplans/active/`) | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_72.md` | `5eb28e9ba9bba8c75ba04405015742bf21a195af928fa81956a9a65234141d47` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_72_Change_History.md` | `5426003b252a526a95f0bba771cfbe7801aca06d11736702e23461e215a395aa` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_74.md` | `3d4eef43cbcf31c99978620e9c93a00a0bc6301a4666e33ea172ce4f81809a6b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_74_Change_History.md` | `d2bd0a2c3499366e1998f571d52a5a0de2bbc793bff55ead7f7f0493d1c8044e` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_5.md` | `c9fe6f0475d544051fabf3e70442784edaf531acad011442e33408ebd9579f86` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_5_Change_History.md` | `de55de3f66bf5f1128af850f8740afd1ca6e877e52260571bad4605b6d64ed48` |

| Finding | Repair |
| --- | --- |
| SC-D205-R2-01 | Evidence §6.6: a constant sample gets a worst-case bound from the exact binomial limit on an unseen share and the scores' range; the whole rule's false-pass rate is measured on simulated populations, rare regressions included, before the freeze; baseline coverage is frozen first |
| F-D205-R2-01 | D4 §9.7: boundaries are characters, and token positions are taken again from each. The author ran the rule's text as a short program over six strings: `㌕` gives the stated ranges, and every window stayed within 256 tokens |
| F-D205-R2-02 | D4 §8.3, §12.3: every tag change starts a generation; stale entries never cover their span. Q4-5 pauses builds, a merge, a rebuild and the fallback build |
| F-D205-R2-03 | Q4-1 (m), and a reachable failed precondition in (c) |
| F-D205-R2-04 | C-9.2-13, C-16-23, Q4-6's mutant |

**Please attack:** the worst-case bound's derivation and level; whether the false-pass simulation can be satisfied vacuously; the window rule's progress for any text; generations with pruning (D2 §3) and with containment.

**Decide** PASS or NO-PASS for D4 0.72 with evidence 1.74 and bench plan 1.5, with findings and the standing questions. Read-only; run no database suite; do not judge code in `.dev/wt*`.
