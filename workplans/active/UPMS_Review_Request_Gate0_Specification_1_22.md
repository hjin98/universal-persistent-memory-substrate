# UPMS Review Request (Gate 0 Package 1.22: the Fifth Host Check Repair, D4 0.22, Evidence 1.20, Profile 0.24)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decision D-144 · run with the Codex CLI (OpenAI family)

**Please review the repair of your package 1.21 review (`UPMS_Gate0_Specification_1_21_Independent_Review.md`, NO-PASS): D4 0.22 (bindings only), evidence 1.20 (HC-1 and the C-16.1 rows), profile 0.24, and the revised checker, tests, test matrix and mutant runner in `tools/hostcheck/` with the retained mutant run, and decide on each as stated in §3.** The reviewer must be **outside the Claude family**. If you are Codex, say that you are the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.21 and the earlier reviews, so this review is not blind.

**Scope.** Only the edits in the three change maps, the revised tool and the mutant record are new. Review whether each of R21-01 to R21-04 is closed without a new defect. Do not re-review text unchanged since package 1.21.

**What changed, in brief.** The mutant runner (R21-01) copies every test asset, first passes the unchanged checker through the identical assembly and invocation and stops if that control fails, records the failing test names for each mutant, and counts an assembly or import failure (or a failure of only the matrix test) as a harness failure; its run against these bytes is retained verbatim, with 38 mutants each caught by named tests. Any exception while decoding or checking one message now rejects only that message (R21-02), with a 60 KiB nested-array fixture between two valid results. Swap priority must match `-?[0-9]+`; the mount table needs exactly three fields after its separator, optional fields before it still accepted (R21-03). The retry fixtures drive a second real `run()`: one collects a retained process that has become collectable, one returns promptly while it is still stopped (R21-04). D4 §16.1 is unchanged; 0.22 changes only its header. Tests: 110, all passing on the author's run (Python 3.10.12).

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md` | `afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f` | Under review: D4 specification 0.22 (bindings only) |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22_Change_History.md` | `8ee6fa28d511e36c71a4991a7602bbefe8045853e7fad7cc7c4d6791368bef96` | Every D4 edit from 0.21 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_20.md` | `14d6ef4335000d519882f980699b479f366770ab6c3d27bab2152f8517268fce` | Under review: evidence specification 1.20 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_20_Change_History.md` | `d4878be985deefbbf430525fd163a2fd0fd1a6bb36b1f53f2f766e3fb33ffbf9` | Every evidence edit from 1.19 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_24.md` | `edc944f04487818d247087822135210841d710f41b4f5968fb003195d75fe160` | Under review: profile 0.24 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_24_Change_History.md` | `c6a9e90fc72bbbfa0d16365f0ff8dac1331e5dbe6bc4ff6b535a46a4dd16e2e4` | Every profile edit from 0.23 |
| `tools/hostcheck/upms_hostcheck.py` | `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4` | Under review: its unit tests |
| `tools/hostcheck/TEST_MATRIX.md` | `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f` | Under review: the source-and-form test matrix |
| `tools/hostcheck/mutants.py` | `ced371d25d581a4a0dbb88cea776c81525c4e6915c34242fb10a3190ee6e39b7` | Under review: the mutant runner |
| `tools/hostcheck/README.md` | `33d6a2066fd8f5e7b40b95f8b7b2209ca7145c5ff4931082cc73087dd0ebae35` | Its usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `e6f987bfc1e5ac60af788f9f6c569ceb38515a8ae8f6975d62bb7a5374b16732` | The mutant run against these bytes, verbatim |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `2c96bc16a58d82fd8ed7bd6e2406400549cd0ad9a102631886dfd502e6ac347a` | The run of record on the pilot host, from these checker bytes (home directory replaced by `~`) |
| `workplans/active/UPMS_Gate0_Specification_1_21_Independent_Review.md` | `fbc1657b1f76d04ae20a4814abbba453eb43313f5a71f2f0b9cb232bb1010330` | Your package 1.21 review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_21.md` | `49104a36c4b82d2481229b9282a7d80e756446b33a8349bd59dd8988e39bb2fe` | Predecessor D4 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_19.md` | `471ef7822a519e63aa0438ef9536170a1bc915c1424646fedbfa987948265609` | Predecessor evidence |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_23.md` | `4a6cdbe9b3ac3202a1ae9cd6dd532fb18e39ebe819249b96991743451f675f93` | Predecessor profile |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. You may read the code; do not run it.

## 2. What to falsify first

1. Whether any finding of the package 1.21 review is still open, in the contract, in the code, in the tests or in the mutant harness.
2. Whether the broadened exception handling, the stricter row grammar or the harness changes introduced a new false reassurance, a path that blocks or writes, or a contract statement the code does not meet.
3. Whether HC-1, the C-16.1 rows, the test matrix and the mutant run discriminate each duty.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for the D4 specification 0.22**, **for the evidence specification 1.20** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.24's status; list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_22_Independent_Review.md`.

## 4. How it is run

The author runs the reviewer through the Codex CLI in the owner's terminal, in a read-only sandbox with no file writes; the reviewer's final message is saved verbatim as the review record.
