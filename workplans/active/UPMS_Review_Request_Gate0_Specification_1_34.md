# UPMS Review Request (Gate 0 Package 1.32: the Package 1.31 Repairs, D4 0.30, Evidence 1.30, Profile 0.34)

7 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decisions D-144 to D-147 · run with the Codex CLI on the Astra model (`gpt-6-astra`, high reasoning effort; OpenAI family)

**Please review D4 0.30 §16.1, evidence 1.32 (HC-1 and the C-16.1 rows), profile 0.36, and the revised checker, tests, matrix and mutant runner, and decide as stated in §3.** You reviewed package 1.33 (SC33-D4-01, SC33-EV-01, R33-01, R33-02). The checker and tests were again implemented by Codex on GPT-6.1 Sol to the author's brief and verified by the author; the author wrote the runner changes.

**What changed.** SC33-D4-01, under D-147: the check never asserts physical locality. A data directory whose storage ends in a disk presented through a recognized local interface is `INFO`, never `OK`, and the finding states that where its blocks are physically stored is not examined (a virtual machine's disk presented as local can be network-backed); visible network block devices still warn. R33-01: only trailing newlines are removed from `core_pattern`; it is a pipe only when its first stored character is `|`, so a leading space or tab makes a core-file pattern (`WARN`). R33-02: an entry listed in a `coredump.conf.d` directory that cannot then be opened (a dangling link) is an unreadable source (`UNKNOWN`). SC33-EV-01: a failure's fingerprint is its test, kind, exception, whole call path through the test module (the line of every test-module frame) and subtest; the runner, README and HC-1 now say that two failures with one fingerprint, such as successive passes of a loop without subtests, are not told apart, rather than claiming the failure itself is attested; a classifier check covers the shared-helper collision, and the retained record prints each failure's call path and subtest.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_30.md` | `86346b8c44a04f063a56643cb947278142356fcfa9493b26280170183760b929` | Under review: D4 0.30 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_30_Change_History.md` | `f712f5e24b4e7826bd90b3ff25dad740ff74a9acbbf443c09cfc46aeb63dedbb` | Every D4 edit from 0.29 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_32.md` | `e2dc23f9d8bc053dfbd1c07bec80eeeb3d3a3d5e7b5e0509f3d9b3d8f9995682` | Under review: evidence 1.32 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_32_Change_History.md` | `7bc0eef14b3e1bc353ffc098b9e175aa4d6bd6ccbf1f0849e0af26f2643e729a` | Every evidence edit from 1.31 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_36.md` | `b8039ba2305b063f455d2ba38091fc7854d8a6c5daed66334c5b462b74f636de` | Under review: profile 0.36 |
| `tools/hostcheck/upms_hostcheck.py` | `b748a45a5646247e899877c1b95f5010d5bff95bc0d6bbf11c51df6d33a4a8fa` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `e79c6d32f991c193b2aca847bc45a2c37a0f615e49eb776b8e1aa3097490c061` | Under review: its unit tests (172) |
| `tools/hostcheck/TEST_MATRIX.md` | `5a18b9998d953a98b3e9857e41d29d056036ca3643f9e04cfb0c2e7face0b22a` | Under review: the test matrix |
| `tools/hostcheck/mutants.py` | `905e2ca459156b9e7ae2bfeb12b3c16905b11082ad550a4467e8c69fe40e5480` | Under review: the mutant runner (83 mutants, 26 classifier checks) |
| `tools/hostcheck/README.md` | `ff6c2acbe9311479a721166875a8cbb6184dd8893ca79cf56e4aaaa3b9fcf19b` | Usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `5bec00e7856d4b2aa025dffda0df53e4730a987e7c863955374c52d9f621c162` | The mutant run against these bytes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `527a4e9d5153ca26d15298db559f69009343790a2ef5d2343a8525bbe87180b9` | The run of record on the pilot host, from these checker bytes |
| `workplans/active/UPMS_Gate0_Specification_1_33_Astra_Review.md` | `6700241fc1b335169fd965adbf408f306af3005ed1841f06995e63d22fa9808e` | Your review of package 1.33 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` | D-147 |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. Read the code; **do not run it**, and write nothing.

## 2. What to falsify first

1. Whether each of SC33-D4-01, SC33-EV-01, R33-01 and R33-02 is closed without a new defect.
2. Any false reassurance in §16.1's realization not covered by a residual D-147 states. Per D-147, prefer a finding that the claim should be scoped (`UNKNOWN` or a stated residual) over one that asks the checker to emulate more host software.
3. Whether the runner can still score a non-body failure, or a failure not caused by the mutation, as a catch.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for D4 0.30**, **for evidence 1.32** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.36's status; list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_34_Astra_Review.md`.
