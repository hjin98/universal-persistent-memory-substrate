# UPMS Review Request (Gate 0 Package 1.39: the Package 1.38 Repair, D4 0.35, Evidence 1.37, Profile 0.41)

7 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decisions D-144 to D-147 · run with the Codex CLI on the Astra model (`gpt-6-astra`, high reasoning effort; OpenAI family)

**Please review evidence 1.37 (HC-1 and the C-16.1 rows), D4 0.35, profile 0.41, and the revised tests, matrix and mutant runner, and decide as stated in §3.** You reviewed package 1.38: PASS for D4 0.34, NO-PASS for evidence 1.36 (SC38-EV-01). D4 0.35 changes no rule; it updates its kind line and companions only (see its change history). The checker is unchanged since package 1.38; Codex on GPT-6.1 Sol added tests to the author's brief; the author wrote the runner, matrix and README changes.

**What changed.** SC38-EV-01, by the repair you recommended: a run that times out is never a catch. `faulthandler`, the stack sampling and hang placement are removed from the runner; every timeout is a harness failure. The one mutant that was caught only by hanging (blocking `waitpid` in `reap`), and a new mutant for the same blocking call in `collect_uncollected`, are now caught at the wait itself: two tests drive `reap` and `collect_uncollected` with a fake `waitpid` that fails on any blocking call from the report path; and the supervisor tests carry a 10-second `SIGALRM` guard that turns a blocking wait into a failure raised inside the call, so such a mutant makes the suite fail instead of hang. Timeout classifier controls are reduced to four representative ones (setup stall, body stall that also stalls unchanged, a stall in unittest's handling of a skip, and your construction reduced to a checker call that returns followed by a stalling cleanup), all harness failures; the others tested phase placement, which no longer exists. Completion against the unchanged checker now needs no failure or error in the body and no skip (a later teardown or cleanup failure does not undo it). The guard is `SupervisorTimeGuard` in the test module, covering the supervisor test classes (`TestCollection`, `TestRun`, `TestReadOnly`, `TestEntryPoint`, `TestCommandLine`); the whole suite takes about 7 s, and the runner's per-run limit is 90 s, so a blocking mutant's guarded failures finish well within it. Sol confirmed with temporary mutated copies that each blocking mutation makes the suite finish with failures (its seam test and the guarded pending-process tests) rather than hang.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_35.md` | `7d3d0a20ab86bd8dea955f8181bfe6932dda146377769e646f5dd3ce461a7463` | Under review: D4 0.35 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_35_Change_History.md` | `a856f29d1ddda45c3b02e59313b3be0345d5c3839ee990e6685d7d41d79da661` | Every D4 edit from 0.34 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_37.md` | `2e1d92cec7f1a1a74044a96e88a1ee2fe409c57d5d770f782064ed4c65c300a8` | Under review: evidence 1.37 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_37_Change_History.md` | `7f89eb8c7c1606d60211b9aea6abf85bc3e154c5c3f2157d83585a57257bdb6d` | Every evidence edit from 1.36 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_41.md` | `ecb18ead4f2c0453983ac0d027dc63e67617e998515438a75865df012b257807` | Under review: profile 0.41 |
| `tools/hostcheck/upms_hostcheck.py` | `d2261be4a2dc98bd6ea2d23c23e246a625f95a37feca5c85d5002bb41efea18c` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `dadd2cdd6731f0eb7107374551bc15086050f2147170b91a5bee409ddf0e24b5` | Under review: its unit tests (196) |
| `tools/hostcheck/TEST_MATRIX.md` | `478f65730ea37012e9884f8a8b98f7dfd91b2906cfb5e24060180c4ff20da8ab` | Under review: the test matrix |
| `tools/hostcheck/mutants.py` | `3c87ff047f625c52c78fdc1bd1b8f70e1d2f311a1a89a921df06bd5c3081e759` | Under review: the mutant runner (95 mutants, 31 classifier checks) |
| `tools/hostcheck/README.md` | `b80264c2caf42adf9e122826b4e721976ab7c311a96ba2c55ce8a0c80c0bff43` | Usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `060f8eda84d26606a2d2edc10269a112c1ed5a0a92a374c6b260c5662f269124` | The mutant run against these bytes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `7db30779dc3c4431cc9d827d38abe8f18e4401fecbe4277e4e9e600a867a58ce` | The run of record on the pilot host, from these checker bytes |
| `workplans/active/UPMS_Gate0_Specification_1_38_Astra_Review.md` | `e7cb2df3dd90f1f1f1720b8ff00d265e91d8a11bf3d405dd8636640e69793ccf` | Your review of package 1.38 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` | D-147 |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. Read the code; **do not run it**, and write nothing.

## 2. What to falsify first

1. Whether SC38-EV-01 is closed without a new defect, and whether the failure placement or the alarm guard can score a failure the mutation did not cause.
2. Any false reassurance in §16.1's realization not covered by a residual D-147 states. Per D-147, prefer a finding that the claim should be scoped (`UNKNOWN` or a stated residual) over one that asks the checker to emulate more host software.
3. Whether the runner can still score a non-body failure, or a failure not caused by the mutation, as a catch.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for D4 0.35** (an editorial revision of the D4 0.34 you passed), **for evidence 1.37** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.41's status; list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_39_Astra_Review.md`.
