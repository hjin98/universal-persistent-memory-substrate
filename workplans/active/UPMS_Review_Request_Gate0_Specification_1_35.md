# UPMS Review Request (Gate 0 Package 1.35: the Package 1.34 Repairs, D4 0.31, Evidence 1.33, Profile 0.37)

7 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decisions D-144 to D-147 · run with the Codex CLI on the Astra model (`gpt-6-astra`, high reasoning effort; OpenAI family)

**Please review D4 0.31 §16.1, evidence 1.33 (HC-1 and the C-16.1 rows), profile 0.37, and the revised checker, tests, matrix and mutant runner, and decide as stated in §3.** You reviewed package 1.34 (SC34-EV-01, R34-01, R34-02 and the stale title). The checker and tests were again implemented by Codex on GPT-6.1 Sol to the author's brief and verified by the author; the author wrote the runner, matrix and README changes.

**What changed.** SC34-EV-01: before every run the runner recreates every directory it gives the tests (the package, `TMPDIR`, `CODEX_HOME`, `CLAUDE_CONFIG_DIR`), so state a test leaves there cannot reach the next run; the runner, README and HC-1 now describe a catch as differential evidence under a stated assumption (the tests keep no state outside those directories and the host does not change between runs), not as proof that the mutation was the only difference; a classifier check covers your stateful-marker construction against a comment-only change. R34-01: `Host` takes the home directory only from an explicit argument or `HOME` (absolute), never through `expanduser` or an account lookup; without it the client-record and backup searches that need it are `UNKNOWN` and the others run; the entry point is tested with `HOME` removed; `platform` is no longer imported and the timestamp is UTC, so no timezone file is read. D4 and the README now state what lies outside the deadline: the interpreter's start, module loading and argument parsing, and, after the checks, reading the checker's own source for its digest and writing the report, all touching only the interpreter's and checker's own files and the output. R34-02: the three repair tests are in their matrix rows. The request title is set explicitly.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_31.md` | `580c605314be33e70a76cc25e9867ba3fd8d8fda94f4385183d5c63652a58ba5` | Under review: D4 0.31 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_31_Change_History.md` | `3ffe5004f62f2f0ec7ba030b7b44b3373befb63a7770651bab261839b5a60d64` | Every D4 edit from 0.30 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_33.md` | `e428d53fee0bdfc84e09d7339dbae6ca2602f5c9af182ef8311581b853a907b8` | Under review: evidence 1.33 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_33_Change_History.md` | `e00463b4768811f0516ff8ff92b9f9cac9008c1c40b9e09fb0ecc292dd96e519` | Every evidence edit from 1.32 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_37.md` | `a62fdc7f0be003ddc17ab9df691210faccd4ff2e62550103016ce8a8266e2fb4` | Under review: profile 0.37 |
| `tools/hostcheck/upms_hostcheck.py` | `145e2726f13751836229e7579635bd2e6777f579325deeaf9c76abbe7cc23289` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `ffdf632c18873c18c3f3823851b3c6342c9e031c7aadf5c0bc27fb3dc4fb9b46` | Under review: its unit tests (177) |
| `tools/hostcheck/TEST_MATRIX.md` | `ea6383996d82f63a8acf415412530c38f07f534bd0b5285d476c25ccc1a20e2b` | Under review: the test matrix |
| `tools/hostcheck/mutants.py` | `7f84fee5f2d604b548f881b5253fbb95fe5db0e07c752ec9f5518a069ba0ef4e` | Under review: the mutant runner (88 mutants, 27 classifier checks) |
| `tools/hostcheck/README.md` | `2cd29d3d14cfd8594b22be4409c19a11017f5a54a0552f030e973800bd0473f3` | Usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `572f9c6e70b4bd6201fe74ce6051928fcb6831f2984bf8958bfc9b1e8fad349b` | The mutant run against these bytes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `40be8870522ab133a8139dd6cdd78620bd4472f92fe3908166e6324d24bfc36f` | The run of record on the pilot host, from these checker bytes |
| `workplans/active/UPMS_Gate0_Specification_1_34_Astra_Review.md` | `bd3d5c6bc18174788ab33e7ce3612a25976550cc6fb453a8f4e84da5c91842b2` | Your review of package 1.34 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` | D-147 |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. Read the code; **do not run it**, and write nothing.

## 2. What to falsify first

1. Whether each of SC34-EV-01, R34-01 and R34-02 is closed without a new defect.
2. Any false reassurance in §16.1's realization not covered by a residual D-147 states. Per D-147, prefer a finding that the claim should be scoped (`UNKNOWN` or a stated residual) over one that asks the checker to emulate more host software.
3. Whether the runner can still score a non-body failure, or a failure not caused by the mutation, as a catch.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for D4 0.31**, **for evidence 1.33** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.37's status; list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_35_Astra_Review.md`.
