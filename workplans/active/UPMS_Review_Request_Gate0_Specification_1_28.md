# UPMS Review Request (Gate 0 Package 1.28: D-146 and the Package 1.27 Repairs, D4 0.24, Evidence 1.26, Profile 0.30)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decisions D-144 to D-146 · run with the Codex CLI on the Astra model (`gpt-6-astra`, high reasoning effort; OpenAI family) at the owner's request ("For further review, try the Astra model through codex on high effort."), and with the Antigravity CLI and Gemini 3.8 Flash (Google family), each separately

**Please review D4 0.24 §16.1, evidence 1.26 (HC-1 and the C-16.1 rows), profile 0.30, and the revised checker, tests, matrix and mutant runner, and decide as stated in §3.** Both reviewers are outside the Claude family. Say which model you are. **Astra:** you are a different model from the Codex model (`gpt-6.1-sol`) that reviewed every earlier round, in the same family; read its package 1.27 record as an input, not as a conclusion. **Gemini:** you reviewed package 1.27 (F-06, F-07).

**Context.** D4 0.22 and evidence 1.24 are ratified. D4 0.23 and evidence 1.25 realized D-145 and the fresh review's repairs and received NO-PASS from Codex and a split decision from Gemini in package 1.27. The owner decided D-146: systemd-coredump keeps nothing only with both `Storage=none` and `ProcessSizeMax=0`. This package realizes D-146 and repairs SC27-D4-01, R27-01 to R27-04, F-06 and F-07.

**Scope.** D4 §16.1 and the host-check parts of §20 as of 0.24 (both change maps from the ratified 0.22 are included), HC-1 and the C-16.1 rows of evidence 1.26, the tool and the records. Judge whether each package 1.27 finding is closed without a new defect, and falsify the whole of §16.1's realization in the checker; you need not re-review the rest of D4 or the evidence.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_24.md` | `0f120b85200502faecc1efea0ecaf4ec9ee409fe4c8491bd62b5c9fe15acb7b8` | Under review: D4 0.24 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_24_Change_History.md` | `69948b1458a76abadd89c810bc94cbb81319abb95f9c0e2741994b597f3afaaf` | Every D4 edit from 0.23 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_23_Change_History.md` | `4e6cc4624bf9e70e8ad7609436aa3f65f112ccfda767e27495c53d8380198eb9` | Every D4 edit from the ratified 0.22 to 0.23 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_26.md` | `d934e97d80640f0d5801cb20eb38b8b77d4ad292ddc6b461461a35ba64f6386d` | Under review: evidence 1.26 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_26_Change_History.md` | `f53bde34e06a22c2b4de7f108de795424c0e51d33c23c9e823a23e8bb413b430` | Every evidence edit from 1.25 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_25_Change_History.md` | `ec1834f9c741baa52e80fc47783778aa48572638d5f233c54bab3bcc34399811` | Every evidence edit from the ratified 1.24 to 1.25 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_30.md` | `9e68687588777630d4c33419b2745d86b89b663b1dd686d75ed0190dbfa8dc59` | Under review: profile 0.30 |
| `tools/hostcheck/upms_hostcheck.py` | `7a4a0d1e64b719158b226fd3ef2467776823e1cc61f3ed75069d7f25eff70b47` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `e42dceb2eb3c61b62e2167449fd06d6c04433935eea86aa0b3b85669852c5ed3` | Under review: its unit tests (128) |
| `tools/hostcheck/TEST_MATRIX.md` | `43e719f018432bd85b844be74a5a34289468f0639d1abd5900977a4a1c40ec49` | Under review: the test matrix |
| `tools/hostcheck/mutants.py` | `7c3fb48297730db37f6bfe81792f999de0fbedbd74ce6efd67e301bcac7a7beb` | Under review: the mutant runner (58 mutants) |
| `tools/hostcheck/README.md` | `d22819a47f384d0e95aab0ab03062d94758a355badec320605f0a4d18c799d76` | Usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `24801f6d564ec0ab06db636f07b18dd0fa57c7822fdf7c8a6360dda7c15fe389` | The mutant run against these bytes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `3e13e9dff7a8f49a224c0ebc30d060ab76bb88f5df2e37df6e4785bf4c6ec7f3` | The run of record on the pilot host, from these checker bytes |
| `workplans/active/UPMS_Gate0_Specification_1_27_Independent_Review.md` | `a7a435c4f917f0b32e2f7deab2109aaad30c9c2bbd1ef37f32965c41761bf1d8` | The Codex (gpt-6.1-sol) review of package 1.27 |
| `workplans/active/UPMS_Gate0_Specification_1_27_Gemini_Review.md` | `b19d88f2e60e0095db9445f04c69a20bd45c5891aeda739d86f4ebfb2b5f3fb2` | The Gemini review of package 1.27 |
| `workplans/active/UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md` | `41fea05543e140d010d09acffaafe41c78c8cf65ee0edd11c3ba6a7a8ca54682` | The fresh review behind D-145 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Warnings_2026-11-06.md` | `15bc6ce3be9516db38ea37bda5f23cdff17cc5bb34dd2daf0afde3cb43ca5ed4` | D-145 |
| `workplans/active/UPMS_Owner_Decisions_Coredump_Processing_2026-11-06.md` | `1dcf14a53106a9fd1e1988ffab0e6bc729ca3f24823366d1d953ab7be284f39f` | D-146 |
| `workplans/active/UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` | D-144 |
| `workplans/active/UPMS_Owner_Ratification_D4_0_22_Evidence_1_24_2026-11-06.md` | `fa6d266f2dd18213e7eb1e4131e38f7751a78ca902fd541d6d86b3488dd549e4` | The ratification of D4 0.22 and evidence 1.24 |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. Read the code; do not run it, and write nothing.

## 2. What to falsify first

1. Whether the systemd-coredump configuration reader matches systemd's precedence, masking and section rules, and whether D-146 is realized exactly.
2. Whether `network_block` gives `local` only for an established local disk, and whether it misclassifies ordinary local disks (for example SATA through a USB bridge, device mapper over a local disk, an MD array, NVMe over PCIe) or network ones (any you can name).
3. Whether HC-1, the C-16.1 rows, the matrix and the 58 mutants discriminate the new duties, and whether the fixtures are now isolated from the reviewer's environment.
4. Any false reassurance anywhere in §16.1's realization.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for D4 0.24**, **for evidence 1.26** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.30's status; list questions for the owner. Astra's record is saved as `workplans/active/UPMS_Gate0_Specification_1_28_Astra_Review.md`, Gemini's as `workplans/active/UPMS_Gate0_Specification_1_28_Gemini_Review.md`.

## 4. How it is run

Astra runs through the Codex CLI in the owner's terminal in a read-only sandbox, from the repository. Gemini runs through `agy -p` in plan mode with `--sandbox`, from an isolated copy of the files above; the author compares the repository and the copy before and after. Each reviewer's final message is saved verbatim.
