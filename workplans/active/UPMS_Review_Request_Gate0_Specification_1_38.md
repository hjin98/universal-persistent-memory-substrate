# UPMS Review Request (Gate 0 Package 1.38: the Package 1.37 Repairs, D4 0.34, Evidence 1.36, Profile 0.40)

7 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decisions D-144 to D-147 · run with the Codex CLI on the Astra model (`gpt-6-astra`, high reasoning effort; OpenAI family)

**Please review D4 0.34 §16.1, evidence 1.36 (HC-1 and the C-16.1 rows), profile 0.40, and the revised checker, tests, matrix and mutant runner, and decide as stated in §3.** You reviewed package 1.37 (SC37-EV-01, R37-01). The checker and tests were again implemented by Codex on GPT-6.1 Sol to the author's brief and verified by the author; the author wrote the runner, matrix and README changes.

**What changed.** SC37-EV-01, by re-deriving the mechanism rather than patching it again: the runner no longer keeps phase marks at all (no progress file, no wrapped setup, teardown, cleanup, subtest or `testPartExecutor`, no exception tags). Where a failure happened is read from its own traceback: it is in the body only when the traceback runs through the test method and, inward of it, through no frame of `unittest/case.py` other than the assertion helpers (`assert*`, `fail*`, `_baseAssert*`, `_getAssertEqualityFunc`, `_formatMessage`, `_truncateMessage`, and `__exit__`, `handle` and `_raiseFailure` of the assertion contexts; a frame outside `unittest/case.py`, such as `unittest/mock.py` or `contextlib`, is not machinery for this rule). Where a hang happened is read from the stacks `faulthandler.dump_traceback_later` writes three seconds before the timeout: the thread whose stack contains `_callTestMethod` must be, inward of the test method, inside a checker frame with no other `unittest/case.py` frame between; the mutant rerun must hang at the same test-module lines; the unchanged rerun must complete without a failure or error in the body and without any skip. Classifier checks add your broken cleanup skip (harness) and your slow subtest description (now not caught at all: the stall in your construction was the old runner formatting the subtest id while recording a phase, and the new runner formats nothing) and a genuine hang after a completed subtest (caught), beside every earlier one. R37-01: account and group numbers are compared by value, and Sol normalized device numbers to decimal `major:minor` wherever they are compared or used to build a path; tests cover zero padding in each place.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_34.md` | `11e70d25e5967ed76aaad8873f0eb5c87e657d505df5f20d38ed03ac16cc2502` | Under review: D4 0.34 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_34_Change_History.md` | `1b8165fa987250da065e6a1f234482156587486c3ec858efd82428f27038f04f` | Every D4 edit from 0.33 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_36.md` | `440c7971aa99e046ac4eaa5e91ae4aa1c876181ef64d466206d8efaa2a170ab7` | Under review: evidence 1.36 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_36_Change_History.md` | `85c759bbfc00a255a89203374b3e9b2c2535284c28ad9f9e884fbb61c72b4f32` | Every evidence edit from 1.35 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_40.md` | `c93ee190df89399addb6834aff47c44fced24e3e96aca4cbe4864a0698171057` | Under review: profile 0.40 |
| `tools/hostcheck/upms_hostcheck.py` | `d2261be4a2dc98bd6ea2d23c23e246a625f95a37feca5c85d5002bb41efea18c` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `00164444147c3d6ab9eda8cc20720b0686fc4ef97a9c830dba6bbbec1f226b4f` | Under review: its unit tests (194) |
| `tools/hostcheck/TEST_MATRIX.md` | `eedff673a4fca0f801e5f66b85ca48de04566cb96eec2f03a717a50b4d09460b` | Under review: the test matrix |
| `tools/hostcheck/mutants.py` | `faced9de65dcd8cac2b982fb3880049018061f32ff80cccae0bbb76004b8cc7a` | Under review: the mutant runner (94 mutants, 34 classifier checks) |
| `tools/hostcheck/README.md` | `6e4b618191639a63b4c214b86bbf1fe623a7f655b574558a002f547f67ed4714` | Usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `3ef1de22d20e84505aa2db94640ebf9555661675addcabfdf2da97e94d496bdf` | The mutant run against these bytes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `d905451fffdd3b9cbb5afb0afb5b8869a2d012f4dd3edf5d4078d5efc4848e10` | The run of record on the pilot host, from these checker bytes |
| `workplans/active/UPMS_Gate0_Specification_1_37_Astra_Review.md` | `d6d8c2313c9cee9fdd10c1ceabd3adc63462426cbb6b6ee21a10615ee1ef2ba5` | Your review of package 1.37 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` | D-147 |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. Read the code; **do not run it**, and write nothing.

## 2. What to falsify first

1. Whether each of SC37-EV-01 and R37-01 is closed without a new defect, and whether placing failures and hangs from the stack can itself be misled.
2. Any false reassurance in §16.1's realization not covered by a residual D-147 states. Per D-147, prefer a finding that the claim should be scoped (`UNKNOWN` or a stated residual) over one that asks the checker to emulate more host software.
3. Whether the runner can still score a non-body failure, or a failure not caused by the mutation, as a catch.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for D4 0.34**, **for evidence 1.36** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.40's status; list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_38_Astra_Review.md`.
