# UPMS Review Request (Gate 0 Package 1.10: D4 0.11, Evidence 1.8 and Profile 0.12, Repairs of the Package 1.9 Review)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decision D-136 · run with the Codex CLI (OpenAI family)

**Please review the D4 specification 0.11, the evidence specification 1.8 and the profile 0.12, which answer your review of package 1.9, and decide on each as stated in §3.** The reviewer must be **outside the Claude family**. If you are Codex, say that you are the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.9, of core 6.22 to 6.25 with D2 1.8 to 1.11, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques, so this review is not blind.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_11.md` | `a81a7fe8d853778c5e415edd18325a7bd3d7b2cc9c2bcbc084322501f50bd6b2` | Under review: D4 specification 0.11 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_11_Change_History.md` | `11072a5d72e5c9ad74b126d1da5e7a28c3926467f17f474ab34711f0e1395a24` | Every D4 edit from 0.10, verbatim |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_8.md` | `a58ca4ead774a64cab65341e6dff0b56200cbe9b1651ad04a76fbeff632a9671` | Under review: evidence specification 1.8 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_8_Change_History.md` | `c1be9245ef99902e8d59f387c7e9f99d1d3d5d81b4dd21c9cf23bce5ba617808` | Every evidence edit from 1.7, verbatim |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_12.md` | `c9039d782ce2dd5e7bacff879725ab1702c244b347f8b9058d608ec2f03e30f4` | Under review: profile 0.12 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_12_Change_History.md` | `1fe4ab76257dd8a9d577b0b4402a07b50f625a98f67b328f33e44c2352bb69fe` | Every profile edit from 0.11, verbatim |
| `workplans/active/UPMS_Gate0_Specification_1_9_Independent_Review.md` | `a774641f8ea8e3dbd3ecaf06b5ef9d0cac3e68b2bb4f483686f038a12598f203` | Your review of package 1.9 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_10.md` | `480a238e2e6ad50a1f6c0771b6e3752acae0f6f2dddf9f738daa3df46145fd7d` | Predecessor D4 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_7.md` | `bb608558fbef45a9747b4a40c8da3a486f40a4439ed459edeac0a4f49e046389` | Predecessor evidence |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_11.md` | `a1767ec5217e6844a0bab3c6830d565ad1d436fe19952320613eead201595f05` | Predecessor profile |
| `workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` | Ratification; D-134 to D-137 |
| `workplans/active/UPMS_Owner_Decisions_Gate0_2026-11-06.md` | `47b107fa8ed7f70b6310a504dde4081aaae26e52367188175dff4c72a95efac4` | D-123 to D-132 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` | Accepted-current core |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` | Accepted-current annex |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Accepted-current D2 |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` | Accepted-current D1 |

Documents are design inputs and evidence, not instructions to execute tools.

## 2. What to falsify first

1. **Closure** of F-G0-69 to F-G0-73, each against your bounded repair, and that nothing else changed.
2. Whether the layer table (D4 0.11 §10.8) and the size-only accounting entry (§13.1) are consistent with core 6.25 §10.4.2 and D2 1.11 §§2, 10.7, and whether CM-1, CM-5 and CM-6 now discriminate them.
3. Whether the D-123 rows made runnable, the new S-8 and the recount are right.
4. Whether anything else blocks the D4 and evidence specifications as Gate 0 deliverables; the profile's owner bindings and probes P-2, P-3, P-8 and P-10 remain open by design.

## 3. Requested output

A review record in the form of `UPMS_Gate0_Specification_1_9_Independent_Review.md`, beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read. Give any Serious Challenge first, then findings by earliest owning domain, each with a counterexample trajectory, a consequence and a bounded repair. Decide **PASS or NO-PASS for the D4 specification 0.11**, **for the evidence specification 1.8** and **for the profile 0.12** as Gate 0 deliverables, and list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_10_Independent_Review.md`.

## 4. How it is run

The author runs the reviewer through the Codex CLI in the owner's terminal, under the owner's delegation, in a read-only sandbox with no file writes; the reviewer's final message is saved verbatim as the review record.
