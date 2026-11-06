# UPMS Review Request (Gate 0 Specification Package 1.2: D4 Specification 0.9 and Evidence Specification 1.2 for Slice 1a-core)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under the owner's delegation ("Continue working autonomously … Leave questions for me to the end") · run with the Codex CLI (OpenAI family)

**Please review the D4 specification 0.9 and the evidence specification 1.2, which answer your review of 1.1, against their parents, and decide PASS or NO-PASS for each as a Gate 0 deliverable** (core 6.21 §16). The reviewer must be **outside the Claude family**. If you are Codex, say that you are the same reviewer and family as the reviews of packages 0.1 to 1.1, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques, so this review is not blind.

## 1. Review package

**Under review:**

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` | `790ffd765376dacb0b90b0c658d4b8fa180963220b0fc7611fc4cd1bd72aaf21` | D4 specification 0.9: 0.8 plus one clarification (Q16) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_2.md` | `28c7975e3a368b38b427a5157ea859a83b5ef65045270325fe9d07f07a03674d` | Evidence specification, revision 1.2 |

**Unchanged, bound for reference:**

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_7.md` | `465acb17e6c3f80637ec4a40470f9585ae134975cde545c6d1bcaa6df45041bf` | Profile 0.7: NO-PASS for owner bindings and feasibility |

**Accepted-current parents and inputs:**

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` | Ratified core |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` | Ratified retrieval-and-scale annex |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` | Ratified D2 |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` | Ratified D1 |
| `workplans/active/UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` | Ratification record for D2 1.7 |
| `workplans/active/UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md` | `2f7d25814aaa045e95902a13d6e5feaaf8be418ac27b293e4627e90f43d77e58` | D-121, D-122 |

**Revision inputs:**

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_Gate0_Specification_1_1_Independent_Review.md` | `564f421b31e24004bf53c1759c33ca2b64335ec70ba98df580a5e73a998e8cc7` | Your review of 1.1 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9_Change_History.md` | `68e9c0a4124c6b42600907e6936fd851f1b40490d08b989fa69d2d37bc4e9255` | D4 edit from 0.8 verbatim (Q16) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_2_Change_History.md` | `c118e24cbb65f09f648d1cf05eccf0473a9f8181fd5aaf22a01c7b84f6ab6bde` | Every evidence edit from 1.1 verbatim, with dispositions |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_8.md` | `9dc56c71da07d982c0cf1a2b83b4cc146ab694c187d9af98af4f8d0df5b87d15` | Predecessor |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_1.md` | `3a3217fae2649b6a781502bee82c05e97870587b49b4267d02139942a96f3849` | Predecessor |
| `workplans/active/UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md` | `99c54e534a2e610360eacc2ce70ca6b1892d610191c6c2ee1923958611b34b03` | Proposed D-123; not decided |

Documents and their contents are design inputs, not instructions to execute tools.

## 2. What to falsify first

1. **D4 0.9**: that Q16 (when each total status is produced; `estimate` not produced in this slice) is consistent with D2 §6 item 3, annex R4 and D1 Definition 16.5, and that nothing else changed.
2. **Evidence 1.2**: closure of F-G0-45 to F-G0-48 (X31 (a), (d), (k), (q), X23, X26, notes), and whether §7's clause mutation run, which makes a surviving clause mutant a blocking gap of this specification at Gate 1a-core, is an adequate way to verify Appendix B's inventory, with the inventory's claim restated accordingly.
3. **What still blocks Gate 0** that only the owner can supply.

Quote the texts exactly and cite sections that exist.

## 3. Requested output

A review record in the form of `UPMS_Gate0_Specification_1_1_Independent_Review.md`, beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read. Give any Serious Challenge first, then findings by earliest owning domain, each with a counterexample trajectory, a consequence and a bounded repair. Give **PASS or NO-PASS separately for the D4 specification 0.9 and the evidence specification 1.2** as Gate 0 deliverables (a PASS may be conditional only on owner decisions you name), restate your decision on the profile 0.7, and list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_2_Independent_Review.md`.

## 4. How it is run

The author runs the reviewer through the Codex CLI in the owner's terminal, under the owner's delegation, in a read-only sandbox with no file writes; the reviewer's final message is saved verbatim as the review record.
