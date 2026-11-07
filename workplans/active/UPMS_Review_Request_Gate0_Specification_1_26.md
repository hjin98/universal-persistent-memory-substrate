# UPMS Review Request (Gate 0 Package 1.26: a Completed Baseline Body, Evidence 1.24, Profile 0.28)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decision D-144 · run with the Codex CLI (OpenAI family)

**Please review the repair of R25-01 from your package 1.25 review (`UPMS_Gate0_Specification_1_25_Independent_Review.md`): evidence 1.24 (one edit to HC-1(a)), profile 0.28 (one companion name), the revised mutant runner and its retained run, and decide as stated in §3.** The reviewer must be **outside the Claude family**. If you are Codex, say that you are the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.25 and the earlier reviews, so this review is not blind.

**Scope.** Only R25-01 and the closure of R24-02 it blocked. The checker, its tests and the matrix are byte-identical to packages 1.22 to 1.25; D4 0.22 is unchanged and keeps your PASS. Evidence 1.24 would be ratified with D4 0.22 as a pair.

**What changed, in brief.** The in-package runner now records the ids it ran, the test bodies that started, and those that **completed** (the wrapped `_callTestMethod` returned normally: no failure, error or skip). A catch now needs the recurring body failure against the mutant **and** the same test id in the unchanged-checker rerun's completed list; absence of a recorded failure no longer suffices. Each rerun must have run exactly the failing test ids with no loader failure. A thirteenth classifier check plants a body fixture fault that recurs under a marked variant while the unchanged checker's rerun fails in setup; it must be, and is, a harness failure. A valid body comparison followed by a teardown failure remains a catch. The retained record shows, under every catch, both reruns: tests run, bodies started and completed, and failures.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_24.md` | `e57355bef5cf87c5def6210b4a265f0aa0999e0179884f9f7a8f2b1b7594a2a3` | Under review: evidence specification 1.24 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_24_Change_History.md` | `d3cf56fc3d74e3d554c2751c783e49031f8ca1ab9e9d9da13577bc9778128936` | Every evidence edit from 1.23 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_28.md` | `f0dc4c0e8dac949dec5742bb4a233934d4cd0d94cefb97908c71f85a7c2bbc0e` | Under review: profile 0.28 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_28_Change_History.md` | `f7b03a82cfe2320a2fd21132952463961f1be73a8fc8c237bd7d6d9056dec472` | Every profile edit from 0.27 |
| `tools/hostcheck/mutants.py` | `cdcc1dafdafdaee5b91f5e708d39d1a186b0f04e878a30b382e5b13e49a28abe` | Under review: the mutant runner, its in-package test runner and its classifier |
| `tools/hostcheck/README.md` | `0a1b72680b73f33f39d36fe53772d47634160b2afa9d0785f8e855d347c33ca1` | Its usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `0160cce311bd9f83b1807d0b139ff27460aa585bb2ab37228f87396a7b91836b` | The new mutant run against these bytes, verbatim, with both reruns of every catch |
| `tools/hostcheck/upms_hostcheck.py` | `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5` | The checker (unchanged since package 1.22) |
| `tools/hostcheck/test_upms_hostcheck.py` | `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4` | Its unit tests (unchanged since package 1.22) |
| `tools/hostcheck/TEST_MATRIX.md` | `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f` | The test matrix (unchanged since package 1.22) |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md` | `afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f` | D4 0.22, technical PASS in your package 1.22 review (unchanged) |
| `workplans/active/UPMS_Gate0_Specification_1_25_Independent_Review.md` | `b9d6a228c5dac7c3292d569eca1b8d5dcff3de357c6e9f2cf60b197ecaa0f8f4` | Your package 1.25 review |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_23.md` | `b03f01199eecf64272921289a3a7ea202e5d3d4ed47f0aa162468db4c6b483e1` | Predecessor evidence |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. You may read the code; do not run it.

## 2. What to falsify first

1. Whether R25-01 is closed, and with it R24-02: whether any failure not caused by the mutation can still be scored as a catch, or a genuine catch be refused.
2. Whether the retained run, with its rerun lines, supports what evidence 1.24 HC-1(a) claims.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for the evidence specification 1.24** and **for the checker and its tests** as the initial default of D4 §16.1 (with the mutant evidence), restate D4 0.22's status and profile 0.28's, and list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_26_Independent_Review.md`.

## 4. How it is run

The author runs the reviewer through the Codex CLI in the owner's terminal, in a read-only sandbox with no file writes; the reviewer's final message is saved verbatim as the review record.
