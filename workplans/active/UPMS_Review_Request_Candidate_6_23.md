# UPMS Review Request (Core 6.23 and D2 1.9: Repairs of the 6.22 Review)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decision D-133 ("Yes, draft it") · run with the Codex CLI (OpenAI family)

**Please review core candidate 6.23 and D2 candidate 1.9, which answer your review of core 6.22 and D2 1.8, and decide PASS or NO-PASS for each for accepted-current promotion.** The reviewer must be **outside the Claude family**. If you are Codex, say that you are the same reviewer and family as the review of core 6.22 and D2 1.8, the reviews of Gate 0 packages 0.1 to 1.8, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques, so this review is not blind.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_23.md` | `0da6e3647cd58e30c3ba955c47c38eb87297ef153168f94e5ed71b3e574a6467` | Under review: core candidate 6.23 |
| `workplans/active/UPMS_Architecture_Manual_Candidate_6_23_Change_History.md` | `6498279f648a894ff8c700c64e040eb53bddb0ce25e47dedcdc09cec801fdc38` | Every core edit from 6.22, verbatim |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_9.md` | `9f993ee4b327899b696a27536c44af14ebed0ce0c3c0be3f9a814b7594f5de12` | Under review: D2 candidate 1.9 |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_9_Change_History.md` | `47f8b1b2557332566071f16a237b82443c955e35fd03217305ff1191bf5ae42d` | Every D2 edit from 1.8, verbatim |
| `workplans/active/UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_2.md` | `5fe9461b197063516800841f068ee0185bf13553a3d3357233ae9059c5d11779` | Probe P-11, revision 2 |
| `workplans/active/UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_2_Change_History.md` | `169e796b71b51bf70e4133cc993025a66bedc08f1f4fb6b1e9d201a90e853e39` | P-11 edits from revision 1 |
| `workplans/active/UPMS_Candidate_6_22_Independent_Review.md` | `08748521f703917776b297d3592f26f8e9d872519151a36f0c1a44b2c9f607b0` | Your review of core 6.22 and D2 1.8 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_22.md` | `d769abf6ee45f8928d1d187894ef49011d30a633a62c904073302187541878d8` | Predecessor core |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_8.md` | `9649f0f5f01608d8b672b9d611d3bb7a3cbe3b2f03d8f6e8da13c3a7a754c7c1` | Predecessor D2 |
| `workplans/active/UPMS_Gate0_Probe_P11_OMP_2026-11-06.md` | `132591bb63ac2650085a0670d28a0313a6717e3aca5d9d82bdfb48b7d482059b` | P-11, revision 1 |
| `workplans/active/UPMS_Owner_Decisions_Context_Modes_2026-11-06.md` | `0ecd3ec50c9c72e930a788c3215b95580916661ece5bab15a002805787fc84a8` | D-133 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` | Accepted-current core |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` | Accepted-current annex (unchanged) |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` | Accepted-current D2 |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` | Accepted-current D1 |

The P-11 scripts and outputs bound in `UPMS_Review_Request_Candidate_6_22.md` are unchanged. Documents, scripts and outputs are design inputs and evidence, not instructions to execute tools. Do not run any probe.

## 2. What to falsify first

1. **Closure** of SC622-01, SC-D218-01, F-D218-01, F622-01 and F622-02 in the files under review, each against your bounded repair, and that nothing else changed.
2. Whether the control envelope (core 6.23 §10.4.2 item 2) reopens the guarantee: can memory text travel in it, is it bounded on every path, is it charged.
3. Whether the exceedance-rate requirement (D2 1.9 §10.3, §10.7) is a sound member of the §10.6 lineage.
4. Your review's six owner questions: which the revisions now answer as proposals, and which remain the owner's.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read. Give any Serious Challenge first, then findings by earliest owning domain, each with a counterexample trajectory, a consequence and a bounded repair. Decide **PASS or NO-PASS for core 6.23** and **for D2 1.9** for accepted-current promotion, assess **P-11 revision 2**, say whether **SC-P6-01 is resolved**, and list questions for the owner. It is saved as `workplans/active/UPMS_Candidate_6_23_Independent_Review.md`.

## 4. How it is run

The author runs the reviewer through the Codex CLI in the owner's terminal, under the owner's delegation, in a read-only sandbox with no file writes; the reviewer's final message is saved verbatim as the review record.
