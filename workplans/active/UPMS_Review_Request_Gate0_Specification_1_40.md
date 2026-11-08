# UPMS Review Request (Gate 0 Package 1.40: the Package 1.39 Repair, D4 0.36, Evidence 1.38, Profile 0.42)

7 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decisions D-144 to D-147 · run with the Codex CLI on the Astra model (`gpt-6-astra`, high reasoning effort; OpenAI family)

**Please review evidence 1.38 (HC-1 and the C-16.1 rows), D4 0.36, profile 0.42, and the revised mutant runner, matrix and README, and decide as stated in §3.** You reviewed package 1.39: PASS for D4 0.35, NO-PASS for evidence 1.37 (SC39-EV-01). D4 0.36 changes no rule; it updates its kind line and companions only. The checker and its tests are unchanged since package 1.39; the author wrote the runner change.

**What changed.** SC39-EV-01: a failure is placed from its whole traceback, not only from the part inward of the test method. It is in the body only when the first test-module frame on the traceback is the test method itself, every frame outward of it is one of unittest's ordinary route into a test body or subtest (`testPartExecutor`, `run`, `subTest`, `_callTestMethod` in `unittest/case.py`, and the runner's own `_body_run`), and inward of it lies no `unittest/case.py` frame other than the assertion helpers. A cleanup or `tearDown` re-raising an exception saved from the body therefore has `doCleanups`/`_callCleanup` or `_callTearDown` and a test-module cleanup or tearDown frame outward of the old body frame, and is rejected. Two classifier checks cover your construction and its `tearDown` counterpart (harness); the positive controls (body assertion, subtest, checker exception, both blocking-wait seams) remain catches.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md` | `7e94a8d64a688761c4d7c8aeaa94ad4c6b76d0a3d05a5bdeb7554e67f233e7c1` | Under review: D4 0.36 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36_Change_History.md` | `d61bb4986ab16e94bb9e0dc68b39110863d1dbbd8c9214e586385ce0639721d3` | Every D4 edit from 0.35 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md` | `74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543` | Under review: evidence 1.38 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38_Change_History.md` | `7e128600c57dae5aa3eb265702c4f5825070c3dc28b13a619cc182d32c3bd42a` | Every evidence edit from 1.37 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_42.md` | `4e2446991fd61fccf136dd8ac589be7a859f172b23c6b444fb8c510f5418405a` | Under review: profile 0.42 |
| `tools/hostcheck/upms_hostcheck.py` | `d2261be4a2dc98bd6ea2d23c23e246a625f95a37feca5c85d5002bb41efea18c` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `dadd2cdd6731f0eb7107374551bc15086050f2147170b91a5bee409ddf0e24b5` | Under review: its unit tests (196) |
| `tools/hostcheck/TEST_MATRIX.md` | `478f65730ea37012e9884f8a8b98f7dfd91b2906cfb5e24060180c4ff20da8ab` | Under review: the test matrix |
| `tools/hostcheck/mutants.py` | `7b4fb9b6df64384fa0286c139a99bc50f50aa253f04228f5cd43aa9b677e67e5` | Under review: the mutant runner (95 mutants, 33 classifier checks) |
| `tools/hostcheck/README.md` | `828d49d0cf3a3f704bd23d8e90a0749a0dd13b308e5ff40eea1b4e0dd918263e` | Usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `526e4dbd6fd056562185779245f787946e9671316858a4ed01df0a0be4ecd708` | The mutant run against these bytes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `1e2a3deb652066dade8d8456357a391ca6959d68362efa2759b54259855bb4c3` | The run of record on the pilot host, from these checker bytes |
| `workplans/active/UPMS_Gate0_Specification_1_39_Astra_Review.md` | `924f767c70865060c1d856d6eb23a114bb52f2cfaa1ea4806b8745564780953f` | Your review of package 1.39 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` | D-147 |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. Read the code; **do not run it**, and write nothing.

## 2. What to falsify first

1. Whether SC39-EV-01 is closed without a new defect, and whether any traceback the runner accepts as a body failure can arise from anything other than the body running.
2. Any false reassurance in §16.1's realization not covered by a residual D-147 states. Per D-147, prefer a finding that the claim should be scoped (`UNKNOWN` or a stated residual) over one that asks the checker to emulate more host software.
3. Whether the runner can still score a non-body failure, or a failure not caused by the mutation, as a catch.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for D4 0.36** (an editorial revision of the D4 0.35 you passed), **for evidence 1.38** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.42's status; list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_40_Astra_Review.md`.
