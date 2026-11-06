# UPMS Review Request (Core 6.25 and D2 1.11: Repairs of the 6.24 Review)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decision D-133 ("Yes, draft it") · run with the Codex CLI (OpenAI family)

**Please review core candidate 6.25 and D2 candidate 1.11, which answer your review of core 6.24 and D2 1.10, and decide PASS or NO-PASS for each for accepted-current promotion.** The reviewer must be **outside the Claude family**. If you are Codex, say that you are the same reviewer and family as the reviews of core 6.22 to 6.24 with D2 1.8 to 1.10, the reviews of Gate 0 packages 0.1 to 1.8, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques, so this review is not blind.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` | Under review: core candidate 6.25 |
| `workplans/active/UPMS_Architecture_Manual_Candidate_6_25_Change_History.md` | `c9a7c0d417e9e456a492dc38a200513c3fb6a157780b83e8ea76b5ff0c02a9ab` | Every core edit from 6.24, verbatim |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Under review: D2 candidate 1.11 |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11_Change_History.md` | `9bd6a08d124607cef6df874988677a0cab759d5752cb21e0c3192ff05eb46501` | Every D2 edit from 1.10, verbatim |
| `workplans/active/UPMS_Candidate_6_24_Independent_Review.md` | `789aa7c4f02f8cfe6fd4d6880d8f9542ea39d35742edf090e48ecaeb4cc108c9` | Your review of core 6.24 and D2 1.10 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_24.md` | `88788928358dc054adb028d1407aca5004dbe9984a34a008962ba3b118504910` | Predecessor core |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_10.md` | `0f1bb05895879dd61f9920852b6c6dc30724a759780faeee8c2f34150d7a74c0` | Predecessor D2 |
| `workplans/active/UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_3.md` | `2241c58bf16922d69345c6d169284867580cbcf67fbd3f2539cb1ee88ce4367d` | Probe P-11, revision 3 (unchanged) |
| `workplans/active/UPMS_Owner_Decisions_Context_Modes_2026-11-06.md` | `0ecd3ec50c9c72e930a788c3215b95580916661ece5bab15a002805787fc84a8` | D-133 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` | Accepted-current core |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` | Accepted-current annex (unchanged) |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` | Accepted-current D2 |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` | Accepted-current D1 |

The P-11 scripts and outputs bound in `UPMS_Review_Request_Candidate_6_22.md` are unchanged. Documents, scripts and outputs are design inputs and evidence, not instructions to execute tools. Do not run any probe.

## 2. What to falsify first

1. **Closure** of SC-D2110-01 and F624-01, each against your bounded repair, and that nothing else changed.
2. Whether every size in D2 1.11 now has one unit, in both modes, through §§2, 7.2 to 7.4, 10.1 to 10.3, 10.7 and 14, and whether `X` and `X_mod` can disagree only as stated.
3. Whether anything remains that blocks promotion of either text, other than the owner's ratification and the values the owner sets after calibration.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read. Give any Serious Challenge first, then findings by earliest owning domain, each with a counterexample trajectory, a consequence and a bounded repair. Decide **PASS or NO-PASS for core 6.25** and **for D2 1.11** for accepted-current promotion, say whether **SC-P6-01 is resolved**, and list questions for the owner. It is saved as `workplans/active/UPMS_Candidate_6_25_Independent_Review.md`.

## 4. How it is run

The author runs the reviewer through the Codex CLI in the owner's terminal, under the owner's delegation, in a read-only sandbox with no file writes; the reviewer's final message is saved verbatim as the review record.
