# UPMS Review Request (Gate 0 Package 1.20: the Third Host Check Repair, D4 0.20, Evidence 1.18, Profile 0.22)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decision D-144 · run with the Codex CLI (OpenAI family)

**Please review the repair of your package 1.19 review (`UPMS_Gate0_Specification_1_19_Independent_Review.md`, NO-PASS): D4 0.20 §16.1, evidence 1.18 (HC-1 and the C-16.1 rows), profile 0.22, and the revised checker, tests and mutant runner in `tools/hostcheck/`, and decide on each as stated in §3.** The reviewer must be **outside the Claude family**. If you are Codex, say that you are the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.19 and the earlier reviews, so this review is not blind.

**Scope.** Only the edits in the three change maps and the revised tool are new. Review whether SC19-D4-01 and each of R19-01 to R19-05 is closed without a new defect. Usage limits are tight: do not re-review text unchanged since package 1.19.

**What changed, in brief.** D4 §16.1 now bounds the report, not the check process's exit (your Serious Challenge): the supervisor accepts only well-formed results received before the deadline (checked at each acceptance, inside a batch), keeps the first, ignores malformed messages without giving them a check's place, and at the deadline sends `SIGKILL`, waits a 0.2 s grace with `WNOHANG`, and otherwise hands the blocking wait to a daemon thread and notes the pending process in the report. A failed fork closes both pipe ends. The swap table needs its full header; any unparsable mount row, and any ill-formed account or group number, makes the result `UNKNOWN`; a partition whose kernel name cannot be read is `UNKNOWN`. Tests: 99, all passing on the author's run (Python 3.10.12), including a denied and a malformed form of every source; `mutants.py`: 27 planted mutants, all killed on the author's run against these checker bytes. The tool's read-only tests remain a weaker guard than HC-1(c)'s tracer, as evidence 1.18 now states.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_20.md` | `6146cbb74d045b016611dd5099ff62e1d6eb38c3bc98b2ff3c7b19b21cfb60ab` | Under review: D4 specification 0.20 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_20_Change_History.md` | `7c939cb3ca5f616c75efedaa9e9cb5ef3f12d5995052647734da49bede8369ef` | Every D4 edit from 0.19 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_18.md` | `ce0384816793c2ed30ae927ea62cc29f53e912d0e33a83e5ba7ff66aa24919f8` | Under review: evidence specification 1.18 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_18_Change_History.md` | `305a79d47eb1746e981d1f40fafd08a67dd40348196c28a44f85195ae37acb5b` | Every evidence edit from 1.17 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_22.md` | `94566feb63e0b5de4718e0d5d181be81c2f4a1c92a9d90e884baf8027869c965` | Under review: profile 0.22 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_22_Change_History.md` | `440837264212b9160600e4f21cf9b6798c6db4e01b282c106760e55f40295c8b` | Every profile edit from 0.21 |
| `tools/hostcheck/upms_hostcheck.py` | `a84daf23e1d3d2449f95936b090bae6804beefdf46b401cb49fbb9ae363d1cd2` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `fdf4c60536361f3fc67ff911033a443f326bf5f200d433471a83f6a71949bcaa` | Under review: its unit tests |
| `tools/hostcheck/mutants.py` | `8c53699ca4bbf8ceee40092afa0e5b3709f41f04f0a85c13a1d567b4108d23bb` | Under review: the planted mutants |
| `tools/hostcheck/README.md` | `8e6c42c2d15a744a2f7c5e9c796790d062e7885a17c4b1c7312bdd392cd8b827` | Its usage notes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `df4b17e32d48a8d490d2db276118f829940c9564140d3e69774ba8abc6f66fb9` | The run of record on the pilot host, from these checker bytes (home directory replaced by `~`) |
| `workplans/active/UPMS_Gate0_Specification_1_19_Independent_Review.md` | `55514a7f205ec049a7cd3dd4417ddef55135d647f7abff3ddf974abb734ae7f5` | Your package 1.19 review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_19.md` | `c8b8727d1cf73438dc14dbdf8e5ce250f94349114ab13812c566f6763999aa95` | Predecessor D4 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_17.md` | `96b8845318d2e4597c55ba40dd0a8c0e434f23d5cb3030c2633eecbe277878a5` | Predecessor evidence |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_21.md` | `f83a078a6c039b5c679940a30817a3163e2fb3e107cd9bed62f20fb12aed1cc4` | Predecessor profile |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. You may read the code; do not run it.

## 2. What to falsify first

1. Whether any finding of the package 1.19 review is still open, in the contract, in the code or in the tests.
2. Whether the report-deadline contract, the acceptance boundary, message validation or the stricter table parsing introduced a new false reassurance, a path that blocks or writes, or a contract statement the code does not meet.
3. Whether HC-1, the C-16.1 rows and the mutants discriminate each duty.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for the D4 specification 0.20**, **for the evidence specification 1.18** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.22's status; list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_20_Independent_Review.md`.

## 4. How it is run

The author runs the reviewer through the Codex CLI in the owner's terminal, in a read-only sandbox with no file writes; the reviewer's final message is saved verbatim as the review record.
