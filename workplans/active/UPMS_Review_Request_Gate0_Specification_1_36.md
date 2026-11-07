# UPMS Review Request (Gate 0 Package 1.36: the Package 1.35 Repairs, D4 0.32, Evidence 1.34, Profile 0.38)

7 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decisions D-144 to D-147 · run with the Codex CLI on the Astra model (`gpt-6-astra`, high reasoning effort; OpenAI family)

**Please review D4 0.32 §16.1, evidence 1.34 (HC-1 and the C-16.1 rows), profile 0.38, and the revised checker, tests, matrix and mutant runner, and decide as stated in §3.** You reviewed package 1.35 (SC35-EV-01, R35-01). The checker and tests were again implemented by Codex on GPT-6.1 Sol to the author's brief and verified by the author; the author wrote the runner, matrix and README changes.

**What changed.** SC35-EV-01: every test phase (setup, body, teardown) now records its exit in the progress file, in a `finally`, however it ends, as `framework`; a hang in unittest's own handling after a phase, such as your slow skip reason, is therefore not in the body and is a harness failure; a classifier check covers it, and the genuine body-hang positive control stays. R35-01: `encryption_of` returns `UNKNOWN` at its entry unless the key satisfies `is_devkey`, and a slave's stripped device number is validated the same way before recursion; the test covers `253:0/`, `253:0 x`, ` 253:0:1` and `253:00a`, each of which still names an existing encrypted device, through `check_swap` and directly; Sol audited the other sysfs-derived keys (partition parent, network traversal, zram backing, resume device, mount table, loop backing) and found them already validated. D4 0.32 changes no rule (its §16.1 already requires relied-on device numbers to be well formed); it updates its header and companions.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_32.md` | `0d9c003523a989ddbfe6119cf39be1e8805c1d31d5430caa7c9619c02958794b` | Under review: D4 0.32 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_32_Change_History.md` | `8d900d9705e146b3d3d39dc7dac863e05774dcef36942d5335aa6ec5d50d9ea0` | Every D4 edit from 0.31 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_34.md` | `15c227e630b10581b337fe917cb6f3ac4414b4b26af77237eb6ade474dbdd1ae` | Under review: evidence 1.34 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_34_Change_History.md` | `ecb93f28099ae93a2c3afdca9cdad52431290608968832bc0eb7a2eb513b5f54` | Every evidence edit from 1.33 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_38.md` | `1a831785fdf6bc3efd0409089c217d6ffc3b8e7945c96aa610e72ac27f3ca18e` | Under review: profile 0.38 |
| `tools/hostcheck/upms_hostcheck.py` | `e58c71f64dab2a5a68d9978a9aaf9a9dbee360f0846ce93da504437ed3f374fa` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `121cfeb9e4f92d96ff452ffe0ad832b661b3a2210841f4ecf08fd6225609fac2` | Under review: its unit tests (178) |
| `tools/hostcheck/TEST_MATRIX.md` | `53bf6ab1d545a455f48fc1ebff4e74944f62c1e4057df9ebc1d37c01551b6ebf` | Under review: the test matrix |
| `tools/hostcheck/mutants.py` | `e287e5981c84f27837230381ebbe9932f5434384d65eceb3d731127573515ab4` | Under review: the mutant runner (89 mutants, 28 classifier checks) |
| `tools/hostcheck/README.md` | `bb892d5f3af8c680d7bec82ac0de6dce687745a7faec3af57155c8e85dea6ecd` | Usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `0b34da6e6625e70f807763f1083620fda6a7c59e1f2cf53e9db8183300e6b171` | The mutant run against these bytes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `0e23951d33af8c0fefba08ffbe5981e16370bb5b7a40c3493de85226071570c0` | The run of record on the pilot host, from these checker bytes |
| `workplans/active/UPMS_Gate0_Specification_1_35_Astra_Review.md` | `df97d43bfde0017971c122aa862e6b050b15fe253121c7c4bc9c889bfd1544a3` | Your review of package 1.35 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` | D-147 |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. Read the code; **do not run it**, and write nothing.

## 2. What to falsify first

1. Whether each of SC35-EV-01 and R35-01 is closed without a new defect.
2. Any false reassurance in §16.1's realization not covered by a residual D-147 states. Per D-147, prefer a finding that the claim should be scoped (`UNKNOWN` or a stated residual) over one that asks the checker to emulate more host software.
3. Whether the runner can still score a non-body failure, or a failure not caused by the mutation, as a catch.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for D4 0.32**, **for evidence 1.34** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.38's status; list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_36_Astra_Review.md`.
