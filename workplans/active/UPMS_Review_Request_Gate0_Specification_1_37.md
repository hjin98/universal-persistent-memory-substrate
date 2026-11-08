# UPMS Review Request (Gate 0 Package 1.37: the Package 1.36 Repairs, D4 0.33, Evidence 1.35, Profile 0.39)

7 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decisions D-144 to D-147 · run with the Codex CLI on the Astra model (`gpt-6-astra`, high reasoning effort; OpenAI family)

**Please review D4 0.33 §16.1, evidence 1.35 (HC-1 and the C-16.1 rows), profile 0.39, and the revised checker, tests, matrix and mutant runner, and decide as stated in §3.** You reviewed package 1.36 (SC36-EV-01, R36-01). The checker and tests were again implemented by Codex on GPT-6.1 Sol to the author's brief and verified by the author; the author wrote the runner, matrix and README changes.

**What changed.** SC36-EV-01, repaired at the shared mechanism rather than per case: the runner wraps unittest's `_Outcome.testPartExecutor`, which handles every exception of a test part (setup, body, teardown, each cleanup, each subtest); from the moment an exception leaves the guarded code until unittest has finished handling it, the test is marked `framework`, and the enclosing phase is restored afterwards. A stall while unittest handles an exception is therefore in no test phase at any nesting. Classifier checks cover your cleanup construction and the same stall inside a subtest (harness), and a genuine mutant hang after a normally completed body-run cleanup (caught). R36-01: one predicate, `is_decimal` (ASCII `0`–`9` only), replaces every `isdigit` (device-key components, swap size and used, mount and parent IDs, account-table numbers); mount-point escapes are decoded only as exactly three octal digits, anything else kept literally (`\089` no longer reaches `int(..., 8)`); `--timeout` accepts ASCII only; D4 §16.1 now says a number is well formed only in ASCII decimal digits. Tests cover superscript and Arabic-Indic digits in each place, beside reassuring inputs, and in resolving slave aliases. Two mutants cover the predicate and the octal rule.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_33.md` | `e78b92574ee557e36b97dac4dde1d12e9fdf0bf3b0a2f327cc596fde50e16576` | Under review: D4 0.33 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_33_Change_History.md` | `881f5bf702f789cc9276756bcb589707028ef2015cdcbe1c0e29bcc41ee3980a` | Every D4 edit from 0.32 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_35.md` | `442e8582953d61c540557c22a9a53fb747afa6c6807d5a7c579f6890cc48b2d7` | Under review: evidence 1.35 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_35_Change_History.md` | `456dde4e635ebe1592f2340e16e9b88701cd0afe7c9959c2480bc87d43bb8c9a` | Every evidence edit from 1.34 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_39.md` | `5e18e87f3fc473df4235fe1de0445948e45e19fc74c12ccb6bcf2eb63eb7e480` | Under review: profile 0.39 |
| `tools/hostcheck/upms_hostcheck.py` | `c5816b0c08f0baa1b3a15814398f5843ee317cf3c99a30ea02148ffa13675aea` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `588bebed60665e679753d28a22802a3a0b766e529b3487a93aa58adaf3a658b2` | Under review: its unit tests (185) |
| `tools/hostcheck/TEST_MATRIX.md` | `64f954eb2b13e226ed7c477d08b7daac5b52b8409deb07ca33e0806f4b9c02c6` | Under review: the test matrix |
| `tools/hostcheck/mutants.py` | `cff13b1a85a3f0c5009ba123daed4ac6bf5bc12bd5bfa7560f236ae253f82599` | Under review: the mutant runner (91 mutants, 31 classifier checks) |
| `tools/hostcheck/README.md` | `d202fa956e73dcbb8aefb8f486c54a70c082ce0997b4d74e9e820ada6de76983` | Usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `4622d76a2c4596e3bf25f2ab3615681e33436e6aa6bcc1a398a864204adca43d` | The mutant run against these bytes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `319595ab2d977c0bad5161b7b9cf2b2393120745343d7bc5c355527591d75ca3` | The run of record on the pilot host, from these checker bytes |
| `workplans/active/UPMS_Gate0_Specification_1_36_Astra_Review.md` | `dab82fff1256a3797c2635a8bdf502397c0c918a0edbec3cd95e7a7a721e2c57` | Your review of package 1.36 |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` | D-147 |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. Read the code; **do not run it**, and write nothing.

## 2. What to falsify first

1. Whether each of SC36-EV-01 and R36-01 is closed without a new defect, and whether any other numeric or phase predicate has the same weakness.
2. Any false reassurance in §16.1's realization not covered by a residual D-147 states. Per D-147, prefer a finding that the claim should be scoped (`UNKNOWN` or a stated residual) over one that asks the checker to emulate more host software.
3. Whether the runner can still score a non-body failure, or a failure not caused by the mutation, as a catch.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for D4 0.33**, **for evidence 1.35** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.39's status; list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_37_Astra_Review.md`.
