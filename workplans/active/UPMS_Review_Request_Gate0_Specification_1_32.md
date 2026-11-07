# UPMS Review Request (Gate 0 Package 1.32: the Package 1.31 Repairs, D4 0.28, Evidence 1.30, Profile 0.34)

7 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decisions D-144 to D-147 · run with the Codex CLI on the Astra model (`gpt-6-astra`, high reasoning effort; OpenAI family)

**Please review D4 0.28 §16.1, evidence 1.30 (HC-1 and the C-16.1 rows), profile 0.34, and the revised checker, tests, matrix and mutant runner, and decide as stated in §3.** You reviewed package 1.31 (SC31-D4-01, R31-01 to R31-03). The checker and tests were again implemented by Codex on GPT-6.1 Sol to the author's brief and verified by the author; the author wrote the runner changes.

**What changed.** SC31-D4-01: the configuration is established under both main-file readings (only `/etc/systemd/coredump.conf`, and the highest-priority of the four directories), with the same drop-ins; where the two verdicts differ the result is `UNKNOWN`, and a source unreadable or not plain in either reading is `UNKNOWN`; the lower-main-file oracle now expects `UNKNOWN`, and cases where both readings agree are added. R31-01: files are read without newline translation, and every character of every applicable file must be a tab, a newline or printable ASCII before the text is split into lines; the review's NUL and vertical-tab byte strings, carriage returns, an undecodable byte and other separators are `UNKNOWN` in the main file, a drop-in and a lower main file; the diagnostic describes unsupported form generally. R31-02: `_callCleanup` marks a `cleanup` phase and restores the enclosing phase afterwards (in the progress file too), so a subtest opened in a cleanup the body runs itself is not a body failure; a classifier check covers it. R31-03: the runner records skips, of tests and of subtests, under the owning test, and a test with any skip is not `completed`, for catches and hang attribution alike; a classifier check covers the skipped comparison. Five mutants cover the new decisions.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_28.md` | `28f0b72a6e4590c6372253b6d40830ad0e83139d026250871a2a27397ace7ad4` | Under review: D4 0.28 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_28_Change_History.md` | `42626da0738c9f50ee99e7f312af2b18ec1ea5e2bbe2a121abc08f86c85d6165` | Every D4 edit from 0.27 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_30.md` | `2930b6a45b96fec482dfa72f9b2d92b81dcd8663395424c318c76d323634f38b` | Under review: evidence 1.30 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_30_Change_History.md` | `6dab63aa61253e3cb4ce766d1e82296280f8f9bda948f555ec3d0261837b0450` | Every evidence edit from 1.29 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_34.md` | `0251fad1ff61235b01d43695b808684f77c60e2d43c51646ed9403b4fb2c945e` | Under review: profile 0.34 |
| `tools/hostcheck/upms_hostcheck.py` | `e0aa4622ed8cb14a8778fdba33a04ffc4d85f961c6eb9e4a86aab8c3226c3d92` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `d662bec20b412f52d7a03760a9b954aa11c900ad0992f85047e2d6e097beae1b` | Under review: its unit tests (149) |
| `tools/hostcheck/TEST_MATRIX.md` | `0aac72e127cdaf04a0cf4708aa5c0b44d33d1d776f73d393eec8122c975d34c6` | Under review: the test matrix |
| `tools/hostcheck/mutants.py` | `fee193e3b0220c67e609871d6024b925642880edc5aba3a809df97cefb4a1bd6` | Under review: the mutant runner (79 mutants, 23 classifier checks) |
| `tools/hostcheck/README.md` | `a4a2e9ef7d38d81b9f0b214a930ed99a53029fac5fe65b71d33f6d1b03373000` | Usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `6450dc83778b9d064c575596c749659d1b81d1eea75839b6341ebc0598336d6d` | The mutant run against these bytes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `141275278a68a3f36fc5b63c35fedcc0b74df8936e34052cfac5ee5739983f8f` | The run of record on the pilot host, from these checker bytes |
| `workplans/active/UPMS_Gate0_Specification_1_31_Astra_Review.md` | `020a505e3677fe32450b8c3d0d63e491118afec514969030eb6337f3c55e59c2` | Your review of package 1.31 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` | D-147 |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. Read the code; **do not run it**, and write nothing.

## 2. What to falsify first

1. Whether each of SC31-D4-01 and R31-01 to R31-03 is closed without a new defect.
2. Any false reassurance in §16.1's realization not covered by a residual D-147 states. Per D-147, prefer a finding that the claim should be scoped (`UNKNOWN` or a stated residual) over one that asks the checker to emulate more host software.
3. Whether the runner can still score a non-body failure, or a failure not caused by the mutation, as a catch.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for D4 0.28**, **for evidence 1.30** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.34's status; list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_32_Astra_Review.md`.
