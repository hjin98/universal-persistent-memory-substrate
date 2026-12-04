# UPMS Review Request: the D-205 Package, Round Two (Independent)

3 December 2026 · prepared by Claude (AI, Opus 5.5) under D-147 · for an independent review from outside the author's family, read-only

**Please judge the repairs of your first review** (`UPMS_D205_Package_Independent_Astra_Review.md`, sha `6fa01a2c8542b1da97066f2ae96f072422fbb2e82d29e9659990306db0f03a68`). D2 1.15 passed and is unchanged (sha `03e51b808eda3693cb7884dc93ae96c2798d3d1e9a57719cbbcf05bce871599a`); its front matter names core candidate 6.31, whose §7.4 and annex R6 text 6.32 keeps.

## 1. Subject (under `workplans/active/`)

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_71.md` | `b97ff525aef699d0a947de2197989f41a2f30ffe729b9c190df1eb8b6936d798` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_71_Change_History.md` | `5953a410184a0d76e29d88b45f6aef439c765c27d8d0467f4d3e8bf73a05a7f9` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_73.md` | `451af779bedb7b35c6153ab85e3076de06fdf3b3ce725cb5531360df7f87094f` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_73_Change_History.md` | `426f1cdc47dbf2a39f268cfba200cd03a6de12e477cb76ca5e80dd343ab97a37` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_4.md` | `09c3305d18c85d29cf22619dc4bfb11c1c2bddaec64fc5cbf04c129742b753b5` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_4_Change_History.md` | `aa369f8a1d646424d0d1f72a940cbae81476fca7f3e6ab8ea385bd18aa4523a9` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32.md` | `85729d1af6f070818da1cd30c2b1948849b94bbe4bd41448867de65a8551b7bb` |
| `UPMS_Architecture_Manual_Candidate_6_32_Change_History.md` | `b362cb4b6ec7b1a0f8c332fddf9e2abbb7bc148bb9a478a16c29233456ba95ff` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| `UPMS_Architecture_Manual_Candidate_6_32_Annex_Retrieval_Scale_Change_History.md` | `002944833fce20b8cc5bba9902a02d5d7cf491985680e7330ba6e9de0bfee8f4` |

Review the deltas from the first round's files and what they touch. Each map replays byte for byte.

## 2. Repairs

| Finding | Where |
| --- | --- |
| SC-D205-01 | Core 6.32 §5.4 and D4 §12.1 bound the exception to a slice with one human user, and name AC1 and F3 |
| SC-D205-02 | D4 §9.2 and R-43: the vector and inference copies are not retained; plans, recorded offers and committed labels are. The owner will be told at ratification that this is narrower than B16's "never retained" |
| F-D205-01 | D4 §12.3, §14.1: span, tag and analysis generation are logged; Q4-5 restarts and restores |
| F-D205-02 | Q4-1 separates twelve branches; an undecided restored entry is contained |
| F-D205-03 | Q4-2 looks during unfinished purge, under a pin, and at physical copies; Q4-3 uses fresh state per attempt |
| F-D205-04 | CH-1, CH-3, X27, C-9.7-4 |
| F-D205-05 | D4 §12.3, §16: a correction with a replacement is refused whole at quota |
| F-D205-06 | D4 §2, §5.1, R-42; C-5.1-6 |
| F-D205-07 | D4 §9.7: one window rule for both versions, complete heading lines; bench 1.4 names D4 0.71 |

**Also new:** evidence §6.6 states which baselines the regression condition compares, and how ties and constant samples are treated. These are Claude's choices after its review of the study programs (`UPMS_Slice_1a_Core_Increment_16c1_Claude_Independent_Review.md`, F-16C1-02, -07 to -09). Please check the statistics.

**Where a further defect would most likely be:** the window rule's progress and determinism, and whether it gives the served version's windows where none was shortened; analysis generations against merges, rebuilds and containment (§14.6's deferred detection); Q4-1's branch (c) against §14.2.

## 3. Please decide

PASS or NO-PASS for (a) D4 0.71 with evidence 1.73 and bench plan 1.4, and (b) core and annex 6.32; findings with severity, trajectory and bounded repair; the standing questions. Read-only; run no database suite; do not judge code in `.dev/wt*`.
