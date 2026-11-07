# UPMS Review Request (Gate 0 Package 1.32: the Package 1.31 Repairs, D4 0.29, Evidence 1.30, Profile 0.34)

7 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decisions D-144 to D-147 · run with the Codex CLI on the Astra model (`gpt-6-astra`, high reasoning effort; OpenAI family)

**Please review D4 0.29 §16.1, evidence 1.31 (HC-1 and the C-16.1 rows), profile 0.35, and the revised checker, tests, matrix and mutant runner, and decide as stated in §3.** You reviewed package 1.32 (SC32-D4-01, SC32-EV-01, R32-01, R32-02). The checker and tests were again implemented by Codex on GPT-6.1 Sol to the author's brief and verified by the author; the author wrote the runner changes.

**What changed, and why.** Four rounds (packages 1.29 to 1.32) each found another way the checker's reconstruction of systemd-coredump's effective configuration differed from systemd's own. Under D-147 (state limits rather than emulate host software) the author decided to stop reconstructing it: **systemd-coredump is never `INFO`.** The checker reads `coredump.conf` and every `coredump.conf.d` entry (any name) in the four directories; any source that exists but cannot be read is `UNKNOWN`; after joining backslash-continued lines, if any line mentions `storage` and `none` and any line mentions `processsizemax` and `0` (case ignored, nothing else interpreted) it is `UNKNOWN` with an action to confirm through `systemd-analyze cat-config systemd/coredump.conf`; otherwise it warns, noting that an unrecognized disabling form can make the warning a false alarm. The main-file readings, plain-form grammar, alphabet and section handling are deleted, with their mutants; every earlier counterexample has a test showing it is never `INFO`. SC32-EV-01: a failure's identity adds the line of the test module that raised it and its subtest description; a failure with no such line never counts as recurring; two classifier checks cover the same-exception fixture collision and the swapped-subtest collision. R32-02: the runner's docstring counts corrected. An error in this design is now a false warning or `UNKNOWN`, not false reassurance; say whether you find any remaining path to false reassurance.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_29.md` | `d88c8ae7b68d839e554709d65238df895843081811e733978e0efd03fe309ebb` | Under review: D4 0.29 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_29_Change_History.md` | `9e9bf3b2d1c7cf5c7cabf4ef36fecc774b0b822020165c2a4825f74314c4e3d5` | Every D4 edit from 0.28 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_31.md` | `2996e01014a535ff5dcf2d3349ebedeccc6cca128b03aa5f4b99ab668451a954` | Under review: evidence 1.31 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_31_Change_History.md` | `f8ecbea1f362addad589f262efabe535f4c05f4d31cb3f2cf230005de7e4e73f` | Every evidence edit from 1.30 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_35.md` | `012b3fa91de5c93a07f46fd01e812f9e6e5c3463d88d333d491810e3077abe61` | Under review: profile 0.35 |
| `tools/hostcheck/upms_hostcheck.py` | `f030292f4a58b1191a2137b748d163108d91e9d622e5a3ab63a276b07a64a286` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `036b89c0e1bb0b123414ff6813309c9075aaf82d857c69086075d59d30b0a9fa` | Under review: its unit tests (169) |
| `tools/hostcheck/TEST_MATRIX.md` | `5a18b9998d953a98b3e9857e41d29d056036ca3643f9e04cfb0c2e7face0b22a` | Under review: the test matrix |
| `tools/hostcheck/mutants.py` | `6a3e53bed41e3966efe40fa904a0352293123399108529a4a309ae203de8954f` | Under review: the mutant runner (79 mutants, 25 classifier checks) |
| `tools/hostcheck/README.md` | `b3b03af1996702dc238a4acf2b31942812b123aac8f99447335cdd68f3b3bf8a` | Usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `3d17b719ba39b3ab8b07f2cc9937d3a27dc57b7e88111063a18c4d8a7629489c` | The mutant run against these bytes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `3ad13425ad3d0349a5696eb4e64c670de0609d1ed26641f6c74089417aaf570c` | The run of record on the pilot host, from these checker bytes |
| `workplans/active/UPMS_Gate0_Specification_1_32_Astra_Review.md` | `dd985f1b4e8eb1f19ed4916b616359c76e78bfd6f762ba864eff9c8b8f7a175e` | Your review of package 1.32 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` | D-147 |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. Read the code; **do not run it**, and write nothing.

## 2. What to falsify first

1. Whether each of SC32-D4-01, SC32-EV-01, R32-01 and R32-02 is closed without a new defect, and whether the new crash-dump rule can still report false reassurance.
2. Any false reassurance in §16.1's realization not covered by a residual D-147 states. Per D-147, prefer a finding that the claim should be scoped (`UNKNOWN` or a stated residual) over one that asks the checker to emulate more host software.
3. Whether the runner can still score a non-body failure, or a failure not caused by the mutation, as a catch.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for D4 0.29**, **for evidence 1.31** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.35's status; list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_33_Astra_Review.md`.
