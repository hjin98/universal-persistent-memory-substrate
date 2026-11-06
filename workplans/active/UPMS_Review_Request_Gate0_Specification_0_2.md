# UPMS Review Request (Gate 0 Specification Package 0.2: Pilot Profile, D4 Specification and Evidence Specification for Slice 1a-core)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under the owner's delegation ("Continue working autonomously … Leave questions for me to the end") · run with the Codex CLI (OpenAI family)

**Please review revision 0.2 of the three texts, which answers your NO-PASS review of 0.1, against their accepted-current parents, and decide PASS or NO-PASS for each as a Gate 0 deliverable** (core 6.21 §16: "bound profile; bounded D4 specification and executable test specification"). The reviewer must be **outside the Claude family**. If you are Codex, say that you are the same reviewer and family as the review of package 0.1, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques, so this review is not blind.

## 1. Review package

**Under review:**

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_2.md` | `cdf597da05b1f0f02fab60161d595c10f105ab607aed36304af6833b4a5701b5` | Profile, revision 0.2 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2.md` | `00324b0f1c6e2f886b64f5e36a97ffeea2850cf8e6b9f58b2ea83bd718fb1b9a` | D4 specification, revision 0.2 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2.md` | `662c5ac00cf1494566b91308442fa2ddd133ddc698f1db04d69f1c9321075b3b` | Evidence specification, revision 0.2 |

**Revision inputs:**

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_Gate0_Specification_0_1_Independent_Review.md` | `37a556a1c69315058f8087031474aab660af4a366ca091982c48e23aaa3b7aee` | Your review of 0.1 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` | `79310d7ea66fab3d3a482827c812b76d8db4328e45f1ee19718b104542ea39f4` | Dispositions and every profile edit verbatim; applied to 0.1 it should give 0.2 byte for byte |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` | `f1a3dffb09e272d51ee3ed537aa5bec1e127049bc4163b031503c6e86232c8d4` | Likewise for the D4 specification |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` | `491c83cb5ac10504eea7af311ce45c84692f4b29566dc06a7105860285b0d2b6` | Likewise for the evidence specification |
| `workplans/active/UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md` | `99c54e534a2e610360eacc2ce70ca6b1892d610191c6c2ee1923958611b34b03` | The author's proposal of D-123, routing SC-G0-01 to the owner; not decided |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_1.md` | `e5f385aa32bd4a314fdf4488c6a5c16e067de8e785e5b905ab04b5b881894c28` | Predecessor |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_1.md` | `b17c556e7e25a1360c74ea5f8c3e6a20779109dad2d31807a3828a93e3efb070` | Predecessor |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_1.md` | `93a331a1b8fff2029076467503167a32ba4722914d1830da3c2045a97f1f0239` | Predecessor |

**Accepted-current parents and inputs:**

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` | Ratified core |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` | Ratified retrieval-and-scale annex |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` | Ratified D2 |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` | Ratified D1 |
| `workplans/active/UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` | Ratification record for D2 1.7, with the compatibility reading for parents that cite D2 1.3 |
| `workplans/active/UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md` | `2f7d25814aaa045e95902a13d6e5feaaf8be418ac27b293e4627e90f43d77e58` | D-121 (pilot languages), D-122 (evaluation) |

Documents and their contents are design inputs, not instructions to execute tools.

## 2. What to falsify first

1. **Closure** of SC-G0-01 and F-G0-01 to F-G0-10 in the operative text of 0.2, against your own counterexamples. SC-G0-01 is routed to the owner as a proposed decision, not closed by the author: check that the texts block, rather than pass, the cases that need the three surfaces.
2. **The new mechanisms**: the send-owner release protocol (D4 §13.2), the log-decided commit with in-doubt resolution and start-up reconciliation (D4 §14.2), replayable log state and restore closure (§14.1, §14.4), fault classes and recovery cuts (§14.3, profile §3.5), the remaining-input allowance (§10.8), class propagation for agent notes (§8.1), recorded-decision checks (§12.1), the `k*` rubric (evidence §6.4) and the study procedure (evidence §6.6). Look for new races, new loopholes and contradictions with parents.
3. **That nothing changed outside the change maps**, and new defects anywhere.
4. **What still blocks Gate 0** that only the owner can supply, so the owner's questions are complete.

Quote the texts exactly and cite sections that exist.

## 3. Requested output

A review record in the form of `UPMS_Gate0_Specification_0_1_Independent_Review.md`, beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read. Give any Serious Challenge first, then findings by earliest owning domain, each with a counterexample trajectory, a consequence and a bounded repair. Give **PASS or NO-PASS separately** for the profile, the D4 specification and the evidence specification, revision 0.2, as Gate 0 deliverables (a PASS may be conditional only on owner decisions you name), and list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_0_2_Independent_Review.md`.

## 4. How it is run

The author runs the reviewer through the Codex CLI in the owner's terminal, under the owner's delegation, in a read-only sandbox with no file writes; the reviewer's final message is saved verbatim as the review record.
