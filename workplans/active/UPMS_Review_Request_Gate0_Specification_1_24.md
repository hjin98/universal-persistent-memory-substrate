# UPMS Review Request (Gate 0 Package 1.24: Catches Inside Test Bodies, Evidence 1.22, Profile 0.26)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decision D-144 · run with the Codex CLI (OpenAI family)

**Please review the repair of R23-01 from your package 1.23 review (`UPMS_Gate0_Specification_1_23_Independent_Review.md`): evidence 1.22 (one edit to HC-1(a)), profile 0.26 (one companion name), the revised mutant runner and its retained run, and decide as stated in §3.** The reviewer must be **outside the Claude family**. If you are Codex, say that you are the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.23 and the earlier reviews, so this review is not blind.

**Scope.** Only R23-01. The checker, its tests and the matrix are byte-identical to packages 1.22 and 1.23; D4 0.22 is unchanged and keeps your PASS. Evidence 1.22 would be ratified with D4 0.22 as a pair.

**What changed, in brief.** Each mutant package now runs through a small runner (`RUNNER` in `mutants.py`, written as `_run.py`) that wraps `unittest.TestCase._callTestMethod` to mark when a test's body starts and ends, and a `TextTestResult` subclass that records, for every failure and error, the test, its class, kind, phase (`setup` until the body starts, `body`, `teardown` after it returns), exception type and last traceback lines, into `outcomes.json`. `classify()` scores a catch only when an outcome was recorded, no failure belongs to a loader or `unittest.` class, the test count equals the control's, and at least one failure other than the matrix test happened in `body`. Before mutants, the classifier is checked on seven packages: an import failure, a syntax error, a missing asset, a setup failure and a teardown failure of the first mutant's catching test that keep the control's count (both must be harness), the first mutant, and a checker exception raised inside a test body (both must be caught). The retained run: control 110 tests, seven classifier checks correct, 37 mutants caught with every failure in `body`, one caught by hanging.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_22.md` | `3f57ac7f29d21b6866f363978bbae1a3b130c548b7301b3f563bdf8ef5bea84c` | Under review: evidence specification 1.22 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_22_Change_History.md` | `c67e76c7154f8f253fa9f81d57b51649017fe9540ff78f7b698e68064a7ef824` | Every evidence edit from 1.21 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_26.md` | `ac8fc934fe1faecfbfa3a1548b684d71847039a4318532025b64daa31d1a2e94` | Under review: profile 0.26 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_26_Change_History.md` | `98b0daead75234d0fab3a5c5818cebf9ed7c72ee4d4f8b0cb02205d2d0f71299` | Every profile edit from 0.25 |
| `tools/hostcheck/mutants.py` | `d741ae8b7c9e9cca50c827716f130ef3bbbdbc08a023e6b4e752dca2a72c7338` | Under review: the mutant runner, its in-package test runner and its classifier |
| `tools/hostcheck/README.md` | `e60a696850e93c5aedfec98f970781370af2ddeaa52a4483666c25b6a1578eae` | Its usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `5940e805a3fc91a66049482ee4d2eada0417fbcd4f351c6b88605ef2a12232f0` | The new mutant run against these bytes, verbatim |
| `tools/hostcheck/upms_hostcheck.py` | `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5` | The checker (unchanged since package 1.22) |
| `tools/hostcheck/test_upms_hostcheck.py` | `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4` | Its unit tests (unchanged since package 1.22) |
| `tools/hostcheck/TEST_MATRIX.md` | `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f` | The test matrix (unchanged since package 1.22) |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md` | `afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f` | D4 0.22, technical PASS in your package 1.22 review (unchanged) |
| `workplans/active/UPMS_Gate0_Specification_1_23_Independent_Review.md` | `931a7512b00da535c118e09d8439600ba87d4d96ccc3251c3b5b498864206cc6` | Your package 1.23 review |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_21.md` | `073e1ef87e38fa52b6ed203ab9507b7856014d8ee3e76b1f5485aa2d0a9088e9` | Predecessor evidence |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. You may read the code; do not run it.

## 2. What to falsify first

1. Whether R23-01 is closed: whether an infrastructural failure can still be scored as a catch, or a genuine behavioral failure be refused.
2. Whether the in-package runner itself can misattribute a phase, lose an outcome, or change what the tests do.
3. Whether the retained run supports what evidence 1.22 HC-1(a) claims.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for the evidence specification 1.22** and **for the checker and its tests** as the initial default of D4 §16.1 (with the mutant evidence), restate D4 0.22's status and profile 0.26's, and list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_24_Independent_Review.md`.

## 4. How it is run

The author runs the reviewer through the Codex CLI in the owner's terminal, in a read-only sandbox with no file writes; the reviewer's final message is saved verbatim as the review record.
