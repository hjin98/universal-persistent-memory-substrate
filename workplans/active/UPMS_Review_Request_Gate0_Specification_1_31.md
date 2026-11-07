# UPMS Review Request (Gate 0 Package 1.31: the Package 1.30 Repairs, D4 0.27, Evidence 1.29, Profile 0.33)

7 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decisions D-144 to D-147 · run with the Codex CLI on the Astra model (`gpt-6-astra`, high reasoning effort; OpenAI family)

**Please review D4 0.27 §16.1, evidence 1.29 (HC-1 and the C-16.1 rows), profile 0.33, and the revised checker, tests, matrix and mutant runner, and decide as stated in §3.** You reviewed package 1.30 (R30-01 to R30-04). The checker and tests were again implemented by Codex on GPT-6.1 Sol to the author's brief and verified by the author; the author wrote the runner changes.

**What changed.** R30-01: the hibernation finding with no kernel destination carries the null-cipher statement whenever an active swap finding does; the text report prints every non-empty detail, `OK` included; tests assert the words `cipher_null` and `administrator` written in the test; mutants empty the constant, drop it on the hibernation path and hide it in the text report. R30-02: a configuration line that is not blank, a comment, a complete section header or a `Key=value` assignment makes it not plain (`UNKNOWN`); tests cover the malformed header in the main file and a drop-in. R30-03: a subtest's phase is the phase its test was in when the subtest was created (`_SubTest.__init__` is wrapped; Python 3.10 delivers subtest results only after teardown), and a catch also needs the mutant rerun to have started the body; four classifier checks use a marker-only variant that only the injected subtest can detect (setup, teardown, cleanup: harness; body: caught). R30-04: counts reconciled (21 classifier checks, 74 mutants).

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_27.md` | `ddc22ca47533e77082f4d8eaef0e34e6e7353ea0df4691503f0edc9c0f9ba71b` | Under review: D4 0.27 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_27_Change_History.md` | `963ffb848df44d66011c7bbb71e94ccad98d3dfe8b3f6f5bcf9de9f00a3a35fe` | Every D4 edit from 0.26 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_29.md` | `96e8037c07dea52308c57f4f0d1fcb2aa9897d13e31b61ae8e4a8b9790346119` | Under review: evidence 1.29 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_29_Change_History.md` | `a6cc9b661864882e6fcffcc980d96a0b850bf1fceb93a64ac709305aeacf7a43` | Every evidence edit from 1.28 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_33.md` | `4bc5d6907f35d3b7c9e7b7615975bf7c6477d0b746fd7db30dfea85cabdbb32d` | Under review: profile 0.33 |
| `tools/hostcheck/upms_hostcheck.py` | `dbe0924a7b90912a8281224200390a5eb6025cafaa825b6ec2c777471cb375eb` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `2c5ebc6c25eba3b3fb1a4049657e972266ec64bc5f50f46e33749bf492a1d8b7` | Under review: its unit tests (147) |
| `tools/hostcheck/TEST_MATRIX.md` | `78d8d6c235e028f922ccc66fb77aa4956bec07dea41f03ddf5a3cac38c75f506` | Under review: the test matrix |
| `tools/hostcheck/mutants.py` | `c4f8fe21e8000a21824af1e6d5fd7b87d0fb42a415882bf1ef497a7f9e9bde9e` | Under review: the mutant runner (74 mutants, 21 classifier checks) |
| `tools/hostcheck/README.md` | `fb954516bb54e531e41cec7cf47ca97c520dc28fad0c73352b275def48e63464` | Usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `a802fc0a2dcd41bc48cf282fe90ec380e29c68b3ef0999f2198591e95b2bdcc3` | The mutant run against these bytes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `486bbe11ca9fb8318b64f07f03355fcd87420007d47ce8048ca8a3af1da0bfff` | The run of record on the pilot host, from these checker bytes |
| `workplans/active/UPMS_Gate0_Specification_1_30_Astra_Review.md` | `aa26ce88def6ec8bfabd74a2977a9b62db72a7d16feca8bdfb641bd849adbac4` | Your review of package 1.30 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` | D-147 |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. Read the code; **do not run it**, and write nothing.

## 2. What to falsify first

1. Whether each of R30-01 to R30-04 is closed without a new defect.
2. Any false reassurance in §16.1's realization not covered by a residual D-147 states.
3. Whether the runner can still score a non-body failure, or a failure not caused by the mutation, as a catch.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for D4 0.27**, **for evidence 1.29** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.33's status; list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_31_Astra_Review.md`.
