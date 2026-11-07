# UPMS Review Request (Gate 0 Package 1.29: the Package 1.28 Repairs, D4 0.25, Evidence 1.27, Profile 0.31)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decisions D-144 to D-146 · run with the Codex CLI on the Astra model (`gpt-6-astra`, high reasoning effort; OpenAI family) and with the Antigravity CLI and Gemini 3.8 Flash (Google family), each separately

**Please review D4 0.25 §16.1, evidence 1.27 (HC-1 and the C-16.1 rows), profile 0.31, and the revised checker, tests, matrix and mutant runner, and decide as stated in §3.** Both reviewers are outside the Claude family; neither review is blind. Say which model you are. **Astra:** you reviewed package 1.28 (SC28-EV-01, R28-01 to R28-07). **Gemini:** you reviewed package 1.28 and gave PASS; Astra did not; judge Astra's findings on their merits as well as the repair.

**Scope.** D4 §16.1 and the host-check parts of §20 as of 0.25 (the change maps from the ratified 0.22 are included), HC-1 and the C-16.1 rows of evidence 1.27, the tool and the records. Judge whether each package 1.28 finding is closed without a new defect, and falsify the whole of §16.1's realization in the checker.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_25.md` | `1f161cf781c13e1c16c5c28ebda1f09eb412f703d434f724622b5096b2fe6522` | Under review: D4 0.25 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_25_Change_History.md` | `693281c588ecd5f49ffa32692026a0deeb126950efc569812697aa6bd24ccc5f` | Every D4 edit from 0.24 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_24_Change_History.md` | `69948b1458a76abadd89c810bc94cbb81319abb95f9c0e2741994b597f3afaaf` | D4 0.23 to 0.24 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_23_Change_History.md` | `4e6cc4624bf9e70e8ad7609436aa3f65f112ccfda767e27495c53d8380198eb9` | The ratified 0.22 to 0.23 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_27.md` | `32492dab0a958da96e748cd0112c8b5508dc99b5db4eb68abb2a2bb697cd9aa4` | Under review: evidence 1.27 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_27_Change_History.md` | `96c5cbd61d6e9b7002e7a68f53923de2da7299dade47695045b4045c80bc8572` | Every evidence edit from 1.26 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_31.md` | `2e8bfa29c0cd54d97964d501cfad260255220f61e817dfcd050db8e2a125408d` | Under review: profile 0.31 |
| `tools/hostcheck/upms_hostcheck.py` | `411f2f6642721d556bbd27c4aaf8e2004f4aefc4b2d28588617c7a4bd0c1f3fe` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `34a870268a07dd7e27cd63454f42242c3c0c6cf20cf8059dea25e463ced8335f` | Under review: its unit tests (133) |
| `tools/hostcheck/TEST_MATRIX.md` | `c6143f9de2537c3a2c8df37478eff997acd4bee15de457570b02450292bfbc1c` | Under review: the test matrix |
| `tools/hostcheck/mutants.py` | `ed6feae0bce735099faf7d6f80467862422b4c337a385c53a0ac8dccc048e01c` | Under review: the mutant runner (66 mutants, 16 classifier checks) |
| `tools/hostcheck/README.md` | `bb9c5db47e597191e863e6b2748617831109b0ccbfabad6b4620b8ac1f0f87ff` | Usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `d3eb59c60a6b8bf51f27d65d151c69ff359de89804f0e9a710f8a07600073a4a` | The mutant run against these bytes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `de6807511b21ac1ba00b8ae11003e548ea5502bb0568967f76073c2540a42126` | The run of record on the pilot host, from these checker bytes |
| `workplans/active/UPMS_Gate0_Specification_1_28_Astra_Review.md` | `1521773ca35be2ef7b37fd51cce91101b3f792e3513627de23957541640483ec` | The Astra review of package 1.28 |
| `workplans/active/UPMS_Gate0_Specification_1_28_Gemini_Review.md` | `0a35e2767176c134153601e85d95a929bdf289c144fee930f8f9baa526c8c34a` | The Gemini review of package 1.28 |
| `workplans/active/UPMS_Gate0_Specification_1_27_Independent_Review.md` | `a7a435c4f917f0b32e2f7deab2109aaad30c9c2bbd1ef37f32965c41761bf1d8` | The Codex (gpt-6.1-sol) review of package 1.27 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Warnings_2026-11-06.md` | `15bc6ce3be9516db38ea37bda5f23cdff17cc5bb34dd2daf0afde3cb43ca5ed4` | D-145 |
| `workplans/active/UPMS_Owner_Decisions_Coredump_Processing_2026-11-06.md` | `1dcf14a53106a9fd1e1988ffab0e6bc729ca3f24823366d1d953ab7be284f39f` | D-146 |
| `workplans/active/UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` | D-144 |
| `workplans/active/UPMS_Owner_Ratification_D4_0_22_Evidence_1_24_2026-11-06.md` | `fa6d266f2dd18213e7eb1e4131e38f7751a78ca902fd541d6d86b3488dd549e4` | The ratification of D4 0.22 and evidence 1.24 |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. Read the code; **do not run it**, and write nothing.

## 2. What to falsify first

1. Whether a timeout can still be scored as a catch without attribution, or a genuine hang be refused.
2. Whether the systemd reader, the cryptsetup-type rule, the local-interface rule and the apport rule now give no false reassurance, and whether they misjudge ordinary local hosts (a laptop with SATA or NVMe, a virtual machine with virtio, LUKS2 swap).
3. Whether HC-1, the C-16.1 rows, the matrix and the 66 mutants discriminate the new duties, and whether the fixtures are isolated from the reviewer's filesystem and environment.
4. Any false reassurance anywhere in §16.1's realization.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for D4 0.25**, **for evidence 1.27** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.31's status; list questions for the owner. Astra's record is saved as `workplans/active/UPMS_Gate0_Specification_1_29_Astra_Review.md`, Gemini's as `workplans/active/UPMS_Gate0_Specification_1_29_Gemini_Review.md`.

## 4. How it is run

Astra runs through the Codex CLI in the owner's terminal in a read-only sandbox, from the repository. Gemini runs through `agy -p` in plan mode with `--sandbox`, from an isolated copy of the files above; the author compares the repository and the copy before and after. Each reviewer's final message is saved verbatim.
