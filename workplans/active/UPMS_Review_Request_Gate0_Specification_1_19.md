# UPMS Review Request (Gate 0 Package 1.19: the Second Host Check Repair, D4 0.19, Evidence 1.17, Profile 0.21)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decision D-144 · run with the Codex CLI (OpenAI family)

**Please review the repair of your package 1.18 review (`UPMS_Gate0_Specification_1_18_Independent_Review.md`, NO-PASS): D4 0.19 §16.1, evidence 1.17 (HC-1 and the C-16.1 rows), profile 0.21, and the revised checker, tests and mutant runner in `tools/hostcheck/`, and decide on each as stated in §3.** The reviewer must be **outside the Claude family**. If you are Codex, say that you are the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.18 and the earlier reviews, so this review is not blind.

**Scope.** Only the edits in the three change maps and the revised tool are new. Review whether each of R18-01 to R18-07 is closed without a new defect. Usage limits are tight: do not re-review text unchanged since package 1.18.

**What changed in the tool, in brief.** Swap is judged by its kind, partitions and zram by the node's device number (`Host.devnum`, `stat.S_ISBLK`); mounts by walking mount and parent IDs from the root mount along the strictly resolved path; each value is validated before it is interpreted; unexaminable search places are `UNKNOWN`; administrators come from the local `/etc/passwd` and `/etc/group` with no name-service lookup; the checks run in a forked check process that streams each result to a supervisor, which counts one deadline from before the fork, ends the process with `SIGKILL` and keeps only first results; `sys.dont_write_bytecode` is set before any other import; `finding()` refuses a warning or unknown without an action; `--json` carries the checker's digest, Python version and time. Tests: 88, all passing on the author's run (Python 3.10.12); `mutants.py`: 17 planted mutants, all killed on the author's run against these bytes.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_19.md` | `c8b8727d1cf73438dc14dbdf8e5ce250f94349114ab13812c566f6763999aa95` | Under review: D4 specification 0.19 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_19_Change_History.md` | `673bd29f6ace0ea635faaeb329ae6ad37135e69c18bafaaabed1184a11363135` | Every D4 edit from 0.18 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_17.md` | `96b8845318d2e4597c55ba40dd0a8c0e434f23d5cb3030c2633eecbe277878a5` | Under review: evidence specification 1.17 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_17_Change_History.md` | `c088bbf46db970adf0ad24b63e0252fdd7d01edadcf37610405c89d531d463d0` | Every evidence edit from 1.16 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_21.md` | `f83a078a6c039b5c679940a30817a3163e2fb3e107cd9bed62f20fb12aed1cc4` | Under review: profile 0.21 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_21_Change_History.md` | `1145fdda488050bebb12f77d9bce5fd656779d7ff242a9419a614b6399c22d3e` | Every profile edit from 0.20 |
| `tools/hostcheck/upms_hostcheck.py` | `74f2867ed2cbb96d284595cda5bff17345e431fc51c333aadd1c5eb668c3d7a6` | Under review: the revised checker |
| `tools/hostcheck/test_upms_hostcheck.py` | `338961a7b8ddf946f018d77ce5b57e0f9a9814a14a8780e0ca275047c15c107a` | Under review: its unit tests |
| `tools/hostcheck/mutants.py` | `dc0017f5fa954c601efec43d75f3272ec35133d9f7054d0e0304fd89387ec6fd` | Under review: the planted mutants |
| `tools/hostcheck/README.md` | `11b14a2bd075a3de81005023e177b80e3f39b182aadab250310c21f15cd17286` | Its usage notes |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `d3b5f6e372d2aaa8a54a8b3d3fed1c3fefa1b7ee6b97362d09ed72819f5cd3bd` | The run of record on the pilot host, from these checker bytes (home directory replaced by `~`) |
| `workplans/active/UPMS_Gate0_Specification_1_18_Independent_Review.md` | `bb96c57e98d6f094b17a04c8ea630b9b54ef4152b997bf21118679fe30ae1301` | Your package 1.18 review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_18.md` | `f97d65bf8df22d6066103535190a18b9c10db496a5978e91c096349734b001b7` | Predecessor D4 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_16.md` | `269abd001f6c7d729ea92d7519ee7df6079b9e339c6cf14f24d1a8eaa2227001` | Predecessor evidence |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_20.md` | `a3e3745f0cbb4d07356c9e19b004b5fe63dbe1722f10e6997333e441925c3d60` | Predecessor profile |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. You may read the code; do not run it.

## 2. What to falsify first

1. Whether any finding of the package 1.18 review is still open, in the contract, in the code or in the tests.
2. Whether the supervisor, the mount walk or the device identification introduced a new false reassurance, a path that blocks or writes, or a contract statement the code does not meet.
3. Whether HC-1, the C-16.1 rows and the mutants discriminate each duty.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for the D4 specification 0.19**, **for the evidence specification 1.17** and **for the checker and its tests** as the initial default of D4 §16.1; restate profile 0.21's status; list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_19_Independent_Review.md`.

## 4. How it is run

The author runs the reviewer through the Codex CLI in the owner's terminal, in a read-only sandbox with no file writes; the reviewer's final message is saved verbatim as the review record.
