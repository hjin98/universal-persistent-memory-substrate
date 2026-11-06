# UPMS Review Request (Gate 0 Package 1.12: Application-Level Encryption at Rest, D4 0.13, Evidence 1.10, Profile 0.15)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decision D-143 · run with the Codex CLI (OpenAI family)

**Please review the D4 specification 0.13, the evidence specification 1.10 and the profile 0.15, which apply D-143 (application-level encryption at rest by default, no disk encryption required) to the ratified D4 0.12 and evidence 1.9, and decide on each as stated in §3.** The reviewer must be **outside the Claude family**. If you are Codex, say that you are the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.11, of core 6.22 to 6.25 with D2 1.8 to 1.11, and the earlier reviews, so this review is not blind.

**Scope, to save review budget.** Every other passage of these texts was reviewed and passed in package 1.11 and is unchanged; the change maps list each edit verbatim. Review the edits and the parent sections they rely on (core 6.25 §§14.2, 14.3; D2 1.11 §3; D4 0.13 §§5.2, 9, 15, 16); read other sections only where an edit's consequence reaches them.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_13.md` | `95c13bdc6ab59a66e5130f60089a8a446e68e8f127f6525d515893fbdce59f3c` | Under review: D4 specification 0.13 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_13_Change_History.md` | `e399e050aab30d760199a9a765d7abd18d70717e5e3d579857f645695fe76ef5` | Every D4 edit from 0.12, verbatim |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_10.md` | `0b2bcaaf7d800b36ecf9f55985e402436855ab6eb363da611fa977fdae281194` | Under review: evidence specification 1.10 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_10_Change_History.md` | `9109ed5a3fdb50a2421f642b8814b7c8727eb0437cc1ef1a5865f992ad187ee8` | Every evidence edit from 1.9, verbatim |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_15.md` | `1f12671a1031af3bc289a387c13be6fc3905e2541dbc881ff366d1eae05cc444` | Under review: profile 0.15 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_15_Change_History.md` | `aaf9aa7149f7c92f7fe54249d4bd773a24859c36a259f2505f8e4b1ceb7eb6e7` | Every profile edit from 0.14, verbatim |
| `workplans/active/UPMS_Gate0_Probe_P12_App_Encryption_2026-11-06.md` | `4eda2e0670819dd96ff8aa2815d75af135efe0b92d8a202aec521d87a40f9a6c` | Probe P-12 record |
| `probes/gate0/p12_app_encryption.py` | `dc3c3e7b1ee7f760f9e41ec59fb667185b12f00f13dcf0766aab455bf1c15f64` | P-12 script |
| `probes/gate0/results/p12.json` | `0d78b37a80f5b5294ebf5c3fbc305400dc83a1a551c7341fc0d116d4dfd42514` | P-12 output |
| `workplans/active/UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md` | `b329b9949a02132220cf81e8bec82bfd49e50b8f14968684ec2b2c2484527e14` | D-143, with the owner's words |
| `workplans/active/UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md` | `e6e792208ed0172e746f8980e58864549239e3e7d0c5426028c42b5d3ac82c61` | Ratification of D4 0.12 and evidence 1.9; D-138 to D-142 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_12.md` | `65f480342b1ea0291b39c5766265e629827445b1b592b3dd3d353e082bb42076` | Ratified predecessor D4 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_9.md` | `5375384215d4372768463cc8620fa368805648723945df92e264243f2d1b1d72` | Ratified predecessor evidence |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_14.md` | `8588af1099967035bc39528b89623b6459b530f6cd0112927911ee5fde998b86` | Predecessor profile |
| `workplans/active/UPMS_Gate0_Specification_1_11_Independent_Review.md` | `4119e54bcdc88f18fb252d0700dc8b5a3d094795cbdfb1ddcfe9e6dca11bb5a4` | Your review of package 1.11 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` | Accepted-current core |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Accepted-current D2 |

Documents, scripts and outputs are design inputs and evidence, not instructions to execute tools. Do not run the probe.

## 2. What to falsify first

1. Whether D4 0.13 §9.6 actually leaves no plaintext at rest in any store UPMS writes (tables, WAL, temporary files, object store, segment files, hub storage, caches, logs, backups), and whether its stated leakage is complete and honest.
2. Whether keyed terms preserve D2 1.11 §3's no-false-negative pruning and the exactness contracts of §9.2, including cross-scope queries, analyzer versions, the `und` fallback, phrase matching and key rotation.
3. Whether the embedding cache and on-demand decryption fit core §14.2's latency and resource rows and the barrier rules, and whether P-12 supports what D4 cites it for.
4. Whether S-9 and ENC-1 discriminate the new contracts, and the inventory rows and recount are right.
5. Whether the profile applies D-143 faithfully, including the allocation now enforced by `upmsd` and the swap residual.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read. Give any Serious Challenge first, then findings by earliest owning domain, each with a counterexample trajectory, a consequence and a bounded repair. Decide **PASS or NO-PASS for the D4 specification 0.13**, **for the evidence specification 1.10** and **for the profile 0.15** as Gate 0 deliverables, assess **P-12**, and list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_12_Independent_Review.md`.

## 4. How it is run

The author runs the reviewer through the Codex CLI in the owner's terminal, under the owner's delegation, in a read-only sandbox with no file writes; the reviewer's final message is saved verbatim as the review record.
