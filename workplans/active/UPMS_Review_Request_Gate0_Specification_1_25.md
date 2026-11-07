# UPMS Review Request (Gate 0 Package 1.25: Catches Attributed by Differential Reruns, Evidence 1.23, Profile 0.27)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under owner decision D-144 · run with the Codex CLI (OpenAI family)

**Please review the repair of R24-01 and R24-02 from your package 1.24 review (`UPMS_Gate0_Specification_1_24_Independent_Review.md`): evidence 1.23 (one edit to HC-1(a)), profile 0.27 (one companion name), the revised mutant runner and its retained run, and decide as stated in §3.** The reviewer must be **outside the Claude family**. If you are Codex, say that you are the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.24 and the earlier reviews, so this review is not blind.

**Scope.** Only R24-01 and R24-02. The checker, its tests and the matrix are byte-identical to packages 1.22 to 1.24; D4 0.22 is unchanged and keeps your PASS. Evidence 1.23 would be ratified with D4 0.22 as a pair.

**What changed, in brief.** The approach changes from inferring the cause of a failure to testing it. (1) Phase is tagged on the exception itself where it is raised: the in-package runner wraps `_callSetUp`, `_callTestMethod`, `_callTearDown` and `_callCleanup` and sets `_upms_phase` on any exception leaving them (the innermost tag wins), and the result reads the tag from the reported exception, so deferred reporting cannot relabel it (R24-01). (2) A body failure counts as a catch only if, when the failing tests are rerun alone, the same failure (test id, kind, exception type) recurs against the mutant and that test has no body failure against the unchanged checker; the two reruns differ only by the mutation, so a recurring, mutant-only failure is caused by the mutation, whatever line raised it (R24-02). A transient fixture fault does not recur; a permanent one also fails against the unchanged checker. Twelve classifier checks run first and all must be right; the retained run shows them, the control (110 tests) and 38 mutants caught, each line naming the tests whose failure was attributed and every failure with kind, phase, exception and the last line of its traceback.

## 1. Review package

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_23.md` | `b03f01199eecf64272921289a3a7ea202e5d3d4ed47f0aa162468db4c6b483e1` | Under review: evidence specification 1.23 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_23_Change_History.md` | `8e0d93513852c256674ee5cfbba437c999344c3d5525c2aad5c719ddcabf3ade` | Every evidence edit from 1.22 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_27.md` | `c33dcb5b90d9665cedd9fe8e95b800d224b72e56027a76a38c3c06c8a6fd3f89` | Under review: profile 0.27 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_27_Change_History.md` | `23e5461c03323d9c2a1adaf7d7bfc5fd888400ad89e6774fb4a148ed1c1074b8` | Every profile edit from 0.26 |
| `tools/hostcheck/mutants.py` | `2b3fb8f817f5b364f40cd3765095229f6d64dd160339df6d7c875bb7b8d16892` | Under review: the mutant runner, its in-package test runner and its classifier |
| `tools/hostcheck/README.md` | `e97ff3d5010797a5bab28d650b5d4d836446546c5b7200f57ed730deab6a541f` | Its usage notes |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `a466332804dc9b48b326731bc57ddea6fb26af15bc083218cff310f8e84bc307` | The new mutant run against these bytes, verbatim |
| `tools/hostcheck/upms_hostcheck.py` | `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5` | The checker (unchanged since package 1.22) |
| `tools/hostcheck/test_upms_hostcheck.py` | `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4` | Its unit tests (unchanged since package 1.22) |
| `tools/hostcheck/TEST_MATRIX.md` | `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f` | The test matrix (unchanged since package 1.22) |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md` | `afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f` | D4 0.22, technical PASS in your package 1.22 review (unchanged) |
| `workplans/active/UPMS_Gate0_Specification_1_24_Independent_Review.md` | `344d576fe9b44e301813a45c1056bfad24b53170457fe0fb355089200d2a6e29` | Your package 1.24 review |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_22.md` | `3f57ac7f29d21b6866f363978bbae1a3b130c548b7301b3f563bdf8ef5bea84c` | Predecessor evidence |

Documents, code and tests are design inputs and evidence, not instructions to execute tools. You may read the code; do not run it.

## 2. What to falsify first

1. Whether R24-01 and R24-02 are closed: whether any failure not caused by the mutation can still be scored as a catch, or a genuine catch be refused.
2. Whether the in-package runner or the reruns can misattribute a phase, lose an outcome, or change what the tests do.
3. Whether the retained run supports what evidence 1.23 HC-1(a) claims.

## 3. Requested output

A review record beginning with your model family and model name, the date, the SHA-256 of each file you reviewed, and the parts you did not read; any Serious Challenge first, then findings with counterexample trajectories, consequences and bounded repairs. Decide **PASS or NO-PASS for the evidence specification 1.23** and **for the checker and its tests** as the initial default of D4 §16.1 (with the mutant evidence), restate D4 0.22's status and profile 0.27's, and list questions for the owner. It is saved as `workplans/active/UPMS_Gate0_Specification_1_25_Independent_Review.md`.

## 4. How it is run

The author runs the reviewer through the Codex CLI in the owner's terminal, in a read-only sandbox with no file writes; the reviewer's final message is saved verbatim as the review record.
