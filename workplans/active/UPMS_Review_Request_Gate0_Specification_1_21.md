# UPMS Review Request (Gate 0 Package 1.21: the Fourth Host Check Repair, D4 0.21, Evidence 1.19, Profile 0.23)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decision D-144 · run with the Codex CLI (OpenAI family)

**Please review the repair of your package 1.20 review (`UPMS_Gate0_Specification_1_20_Independent_Review.md`, NO-PASS): D4 0.21 §16.1, evidence 1.19 (HC-1 and the C-16.1 rows), profile 0.23, and the revised checker, tests, test matrix and mutant runner in `tools/hostcheck/`, and decide on each as stated in §3.** The reviewer must be **outside the Claude family**. If you are Codex, say that you are the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.20 and the earlier reviews, so this review is not blind.

**Scope.** Only the edits in the three change maps and the revised tool are new. Review whether SC20-D4-01 and each of R20-01 to R20-04 is closed without a new defect. Do not re-review text unchanged since package 1.20.

**What changed, in brief.** D4 §16.1 no longer promises an exact instant: it states every part of the report's possible lateness (the grace, the processing of one bounded message, building the report, time the supervisor is not scheduled). Acceptance is checked again after validation; messages over 64 KiB or 64 findings are rejected, an over-long line dropped unread to its end. A pending check process is reported in a separate `host-check` note whether or not every check reported; if no thread can be started for the wait, the pid stays in `UNCOLLECTED` and each later run collects it without waiting. Swap rows need exactly five fields with numeric size, used and priority; account rows exactly their width; an empty dm identity is a device-mapper device of unknown kind. `TEST_MATRIX.md` maps every source to its absent, denied and malformed tests, and a test checks that each cited test exists. Tests: 107, all passing on the author's run (Python 3.10.12); `mutants.py`: 35 planted mutants, all killed on the author's run against these checker bytes.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_21.md` | `49104a36c4b82d2481229b9282a7d80e756446b33a8349bd59dd8988e39bb2fe` | Under review: D4 specification 0.21 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_21_Change_History.md` | `2309ef4aa3175106eda85a5f08d89e14546efbe73f912788512755b58509fddf` | Every D4 edit from 0.20 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_19.md` | `471ef7822a519e63aa0438ef9536170a1bc915c1424646fedbfa987948265609` | Under review: evidence specification 1.19 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_19_Change_History.md` | `554f2bd81dfecd4d96930139bf44f935a9a1cacb473f4622308b5e548c3f2cc6` | Every evidence edit from 1.18 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_23.md` | `4a6cdbe9b3ac3202a1ae9cd6dd532fb18e39ebe819249b96991743451f675f93` | Under review: profile 0.23 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_23_Change_History.md` | `04ddcfb05ba0a1b834c07e408f48fe049849010f4a82d0fc226aed93e00f7aaa` | Every profile edit from 0.22 |
| `tools/hostcheck/upms_hostcheck.py` | `2235bf0bf29052a4286939ca84624a13aa9c31935bf74c1a2d68abb28943b8fe` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `4d332d60572471949c83b5c2758bf3c5fa8251834a9443c677bda4431ea2d7ab` | Under review: its unit tests |
| `tools/hostcheck/TEST_MATRIX.md` | `038ccb97af9131de3c9c42337ff7b51e90390b509b07846cf2a48e8e47aab12f` | Under review: the source-and-form test matrix |
| `tools/hostcheck/mutants.py` | `b0b37f6c8a48d532ab162e7fc0e422431e7aff9c7ba7dc0e7432fd9399f1cc45` | Under review: the planted mutants |
| `tools/hostcheck/README.md` | `90d6e77ddb73bdf288d0775278ee71add4b5a430c989a138271b4daded4b9024` | Its usage notes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `635848edba670413937c2c7019cb8f1895b98457afadef98ff1b382e46255565` | The run of record on the pilot host, from these checker bytes (home directory replaced by `~`) |
| `workplans/active/UPMS_Gate0_Specification_1_20_Independent_Review.md` | `ae2876685ed41d154f76994a7295e6b0f88af573ab7a62b887a62af0a80bfc71` | Your package 1.20 review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_20.md` | `6146cbb74d045b016611dd5099ff62e1d6eb38c3bc98b2ff3c7b19b21cfb60ab` | Predecessor D4 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_18.md` | `ce0384816793c2ed30ae927ea62cc29f53e912d0e33a83e5ba7ff66aa24919f8` | Predecessor evidence |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_22.md` | `94566feb63e0b5de4718e0d5d181be81c2f4a1c92a9d90e884baf8027869c965` | Predecessor profile |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. You may read the code; do not run it.

## 2. What to falsify first

1. Whether any finding of the package 1.20 review is still open, in the contract, in the code or in the tests.
2. Whether the restated lateness, the acceptance check, the message limits, the pending note or the retried collection introduced a new false reassurance, a path that blocks or writes, or a contract statement the code does not meet.
3. Whether HC-1, the C-16.1 rows, the test matrix and the mutants discriminate each duty.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for the D4 specification 0.21**, **for the evidence specification 1.19** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.23's status; list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_21_Independent_Review.md`.

## 4. How it is run

The author runs the reviewer through the Codex CLI in the owner's terminal, in a read-only sandbox with no file writes; the reviewer's final message is saved verbatim as the review record.
