# UPMS Review Request (Gate 0 Package 1.30: D-147 Applied, D4 0.26, Evidence 1.28, Profile 0.32)

7 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decisions D-144 to D-147 · run with the Codex CLI on the Astra model (`gpt-6-astra`, high reasoning effort; OpenAI family)

**Please review D4 0.26 §16.1, evidence 1.28 (HC-1 and the C-16.1 rows), profile 0.32, and the revised checker, tests, matrix and mutant runner, and decide as stated in §3.** You reviewed package 1.29 (SC29-D4-01, R29-01 to R29-04). The checker, its tests and the mutant list were implemented this round by Codex on GPT-6.1 Sol to the author's brief and verified by the author; that is another OpenAI model, so say how that bears on your independence.

**Context.** After your review the owner decided D-147: the check states its limits instead of emulating the host's software. A dm-crypt mapping's cipher cannot be read without administrator rights, so a deliberately configured null cipher is a stated residual on every dm-crypt-reliant finding; systemd-coredump is read only under its standard path and only in plain form (no line continued by a backslash), anything else being `UNKNOWN`; any other handler, including a lookalike, keeps dumps. Judge the repair against D-147, not against a goal of full emulation; but report any place where the stated limit itself gives false reassurance beyond what D-147 accepts.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_26.md` | `a600891be3115a3df5216544cb142545ccab7d96a58fc5450da16af80cb67028` | Under review: D4 0.26 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_26_Change_History.md` | `c914d42f12827c3aa1c1e3e207a7fec4179b089f9f18bf7c72f674abd444d449` | Every D4 edit from 0.25 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_28.md` | `59f15bbbf6ec1e44631c10a627c81f71251d35b5fc2c0b34526821e311545f3c` | Under review: evidence 1.28 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_28_Change_History.md` | `439570657b7d17f53ebbd4d21ce4446da32951e18119726152c55b2a0e11779a` | Every evidence edit from 1.27 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_32.md` | `19f3bf3e46753e4deff9c2952ef68651de09684632e9e6e8cb81a45de5f9736f` | Under review: profile 0.32 |
| `tools/hostcheck/upms_hostcheck.py` | `d3d9d699366dd561db5fff6ac02967f4b7d454fcf34d88bf726826333f322a52` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `11ce0d7de4dc0e5179f99f0e1bb4789c1219d6ad42ffd7026cf270b8bdc7794c` | Under review: its unit tests (140) |
| `tools/hostcheck/TEST_MATRIX.md` | `ccfde443a3cf7356ca3b1c91bc7dd4ec9f5456c2732b9b2845455436abb9b816` | Under review: the test matrix |
| `tools/hostcheck/mutants.py` | `3262e86de6726253e1a12af6a3fc23697a6a4abdc0f983ab1f35e5fe7190129a` | Under review: the mutant runner (71 mutants, 17 classifier checks) |
| `tools/hostcheck/README.md` | `dbc375ce00d04699cb0546e62f018f3f8a98f9dd32a747ed8116f9889b96c5a4` | Usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `d39df8c26ebfe9c1a89154e254a2117065a42e58bf807c31e46266745044f8d0` | The mutant run against these bytes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `cd1a58d7cf297d465567b6463a57a205b69f73982e0400f1a839c8fbc747e4d2` | The run of record on the pilot host, from these checker bytes |
| `workplans/active/UPMS_Gate0_Specification_1_29_Astra_Review.md` | `ed3b0a477d4229a725921d6a372e93385b1a894c583c8d16c83643809de40bb1` | Your review of package 1.29 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` | D-147 |
| `workplans/active/UPMS_Owner_Decisions_Coredump_Processing_2026-11-06.md` | `1dcf14a53106a9fd1e1988ffab0e6bc729ca3f24823366d1d953ab7be284f39f` | D-146 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Warnings_2026-11-06.md` | `15bc6ce3be9516db38ea37bda5f23cdff17cc5bb34dd2daf0afde3cb43ca5ed4` | D-145 |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. Read the code; **do not run it**, and write nothing.

## 2. What to falsify first

1. Whether each of SC29-D4-01 and R29-01 to R29-04 is closed under D-147 without a new defect.
2. Any false reassurance in §16.1's realization not covered by a residual D-147 states.
3. Whether HC-1, the C-16.1 rows, the matrix and the 71 mutants discriminate the new duties, including the subtest recording the runner gained this round.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for D4 0.26**, **for evidence 1.28** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.32's status; list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_30_Astra_Review.md`.
