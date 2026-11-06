# UPMS Review Request (Gate 0 Package 1.14: D4 0.15, Evidence 1.12 and Profile 0.17, Repairs of the Package 1.13 Review)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decision D-143 · run with the Codex CLI (OpenAI family)

**Please review the D4 specification 0.15, the evidence specification 1.12 and the profile 0.17, which answer your review of package 1.13, and decide on each as stated in §3.** The reviewer must be **outside the Claude family**. If you are Codex, say that you are the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.13, of core 6.22 to 6.25 with D2 1.8 to 1.11, and the earlier reviews, so this review is not blind.

**Scope, to save review budget.** Review the edits of the change maps from 0.14, 1.11 and 0.16, the passages your 1.13 review examined, and the parent sections they rely on (core 6.25 §§14.2, 14.3; D4 0.15 §§5.2, 9.6, 15, 16, 24); read other sections only where an edit's consequence reaches them.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_15.md` | `b2c4d4c8a9e5386a67ff7e392a65e4b64681c04425ae131c7147084148572327` | Under review: D4 specification 0.15 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_15_Change_History.md` | `cbd09121361dae95389952bbd41ccbf6cb0d210e609ba39626a234f24c4db330` | Every D4 edit from 0.14, verbatim |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_12.md` | `ef282f5733566331a9b9cbb6f2d6fed5e06ecd4fe86191ee667eeeb24f60bb90` | Under review: evidence specification 1.12 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_12_Change_History.md` | `3d2eb5ebcaae5f4812641daf9e92a0a07241122f416c7225e83beac55b611d12` | Every evidence edit from 1.11, verbatim |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_17.md` | `e3468b1fdc160cb5bdb8021657c3696ea2a244450fd2432a8e72cb8f79dd9808` | Under review: profile 0.17 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_17_Change_History.md` | `7c803bd9155c176b2f57c1e4c688b992ee8839f63f80732d263e94ab77462f9c` | Every profile edit from 0.16, verbatim |
| `workplans/active/UPMS_Gate0_Specification_1_13_Independent_Review.md` | `ffc9156c81c239b7b17cfed87cc57c1da21a43b73bbaf93ea4c3944db1092187` | Your review of package 1.13 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_14.md` | `7ac66fb82f7ab08542ec20ba6d1086a6d51b4a9d0b1ef6738ec17da619e83483` | Predecessor D4 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_11.md` | `fa898f0acbe7fd50b90368410a4554c7b799a8f6e382decd560a0212ef319383` | Predecessor evidence |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_16.md` | `9d5667bb4cf14f022e0ab657af841446192863ffbed98e8d83147ae52359938a` | Predecessor profile |
| `workplans/active/UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md` | `b329b9949a02132220cf81e8bec82bfd49e50b8f14968684ec2b2c2484527e14` | D-143 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` | Accepted-current core |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Accepted-current D2 |

Documents, scripts and outputs are design inputs and evidence, not instructions to execute tools. Do not run the probe.

## 2. What to falsify first

1. **Closure** of F-G0-82 to F-G0-86, each against your bounded repair, and that nothing else changed.
2. Whether the extended `key_inventory` (D4 0.15 §5.2, §15) is consistent with every other D4 use of the inventory (§§12.6, 14.3, 14.4, deletion status) and with R11.
3. Whether the expiry-from-unwrap rule establishes the stated revocation bound, and ENC-1(e), (i) and (j) discriminate it.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read. Give any Serious Challenge first, then findings by earliest owning domain, each with a counterexample trajectory, a consequence and a bounded repair. Decide **PASS or NO-PASS for the D4 specification 0.15**, **for the evidence specification 1.12** and **for the profile 0.17** as Gate 0 deliverables, and list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_14_Independent_Review.md`.

## 4. How it is run

The author runs the reviewer through the Codex CLI in the owner's terminal, under the owner's delegation, in a read-only sandbox with no file writes; the reviewer's final message is saved verbatim as the review record.
