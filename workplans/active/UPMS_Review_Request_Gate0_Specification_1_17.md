# UPMS Review Request (Gate 0 Package 1.17: the Host Confidentiality Check, D4 0.17, Evidence 1.15, Profile 0.19)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decision D-144 · run with the Codex CLI (OpenAI family)

**Please review the host confidentiality check that D-144 asks for: its contract in D4 0.17 §16.1 and §20, its evidence (HC-1 and Appendix B rows in evidence 1.15), the profile's record of it (0.19), and its standalone implementation and tests in `tools/hostcheck/`, and decide on each as stated in §3.** The reviewer must be **outside the Claude family**. If you are Codex, say that you are the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.16 and the earlier reviews, so this review is not blind.

**Scope.** D4 0.16 and evidence 1.14 were ratified after your package 1.16 review; only the edits in these change maps are new. Review them, the tool's code and tests, and the parent text they rely on (D-143's scope principle, D-144, core 6.25 §14.1 on external surfaces, D4 0.17 §9.6).

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_17.md` | `2cd1a08e16156f1b0443ea71c1f181f8220c090edf6fdf6e4a58dc3994bfd5ad` | Under review: D4 specification 0.17 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_17_Change_History.md` | `d2fc063b8791a2ab650cbb0f0a8cd8e136408e21e3853538ff5510aa8f48905d` | Every D4 edit from the ratified 0.16 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_15.md` | `c9c1a8ba61495818bdee9c5be81757c72a87af9b60b9e43f4e0fb6755ac5baaf` | Under review: evidence specification 1.15 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_15_Change_History.md` | `ea8e1f2fe34adc64e031281f3f412f9d80f5c89d251e6352c5a68aff0f0e4517` | Every evidence edit from the ratified 1.14 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_19.md` | `7169845d01a2b5dc24299b46987820fd818b4dc2722de13359548cb9a76f603b` | Under review: profile 0.19 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_19_Change_History.md` | `f63fa344c4a9fa3b5aeca43c5f16faa3bf3b98889216fe61f726ba7429c2e4a7` | Every profile edit from 0.18 |
| `tools/hostcheck/upms_hostcheck.py` | `702c56063c1172723ee590cc52316ad6827504b9b7693d554f9feb941c23459a` | Under review: the checker (initial default of D4 §16.1) |
| `tools/hostcheck/test_upms_hostcheck.py` | `da27caae1d8e694b286c785a1d6029f02f9fc7641ca4d3809c19206ac33f31ac` | Under review: its unit tests (21, all passing on the author's run) |
| `tools/hostcheck/README.md` | `017934926badb4f642a0bb927f50de4b06783a59e727b0fcbcee48142277caed` | Its usage notes |
| `workplans/active/UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` | Ratification of D4 0.16 and evidence 1.14; D-144 |
| `workplans/active/UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md` | `b329b9949a02132220cf81e8bec82bfd49e50b8f14968684ec2b2c2484527e14` | D-143 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_16.md` | `6ebdd77da40fe86798b102114fa9b7851bc762c46cc5becffb329d75a02fb9f1` | Ratified D4 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_14.md` | `39286bae2d6258ce589f24a48a86164c45823d075a5aafdac909dd12a4459974` | Ratified evidence |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_18.md` | `1f550d61d059a4c73f1c080abdd11f7765f5ddace9f1481b7a135cf82081e1e3` | Predecessor profile |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` | Accepted-current core |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. You may read the code; do not run it.

## 2. What to falsify first

1. Whether the check is truly read-only and never blocking, in the contract and in the code, and whether any finding can carry memory content or reach an agent.
2. Whether each check's level is correct for the risk it names (false reassurance, for example reporting `OK` where encryption could not be established, matters more than over-warning), including the swap encryption test through dm-crypt slaves, zram, hibernation, the cloud-sync heuristics and the network-file-system list.
3. Whether the code matches the contract table, and whether the unit tests and HC-1 discriminate each duty.
4. What important host setting outside UPMS's authority the check misses.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for the D4 specification 0.17**, **for the evidence specification 1.15** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.19's status; list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_17_Independent_Review.md`.

## 4. How it is run

The author runs the reviewer through the Codex CLI in the owner's terminal, in a read-only sandbox with no file writes; the reviewer's final message is saved verbatim as the review record.
