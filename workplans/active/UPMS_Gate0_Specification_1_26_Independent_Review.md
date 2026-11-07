# UPMS Gate 0 Specification Package 1.26 Independent Review

**Model family:** OpenAI GPT  
**Model name:** Codex, based on GPT-6; the exact serving-model identifier is not exposed in this session.  
**Date:** 6 November 2026  
**Subject:** branch `upms-candidate-6-d1-formulation`, HEAD `be9a38306f8bdf0ba2631db787b4cd3754fcdc14`  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`.

I am the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.25 and the earlier reviews. **This review is not blind.** I am outside the author’s Claude family. Repeated participation creates familiarity and common-mode limits. No subagents were used.

I read the request first, then checked its own SHA-256 and every hash in its §1 table using `sha256sum` before substantive review. **All matched**, including the final recheck. Branch and HEAD match the requested identity.

Filenames beginning `UPMS_` in the following table are under `workplans/active/`.

| Reviewed repository file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `1d8597fd749fcf6a766f5b4e24d3a9daf99ef67ea7355bb583fbd84c7c11f595` |
| `UPMS_Review_Request_Gate0_Specification_1_26.md` | `a2cfa261699291ef10f31d62abbe82630394d39cff50f0733c8f13664b220eed` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_24.md` | `e57355bef5cf87c5def6210b4a265f0aa0999e0179884f9f7a8f2b1b7594a2a3` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_24_Change_History.md` | `d3cf56fc3d74e3d554c2751c783e49031f8ca1ab9e9d9da13577bc9778128936` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_28.md` | `f0dc4c0e8dac949dec5742bb4a233934d4cd0d94cefb97908c71f85a7c2bbc0e` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_28_Change_History.md` | `f7b03a82cfe2320a2fd21132952463961f1be73a8fc8c237bd7d6d9056dec472` |
| `tools/hostcheck/mutants.py` | `cdcc1dafdafdaee5b91f5e708d39d1a186b0f04e878a30b382e5b13e49a28abe` |
| `tools/hostcheck/README.md` | `0a1b72680b73f33f39d36fe53772d47634160b2afa9d0785f8e855d347c33ca1` |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `0160cce311bd9f83b1807d0b139ff27460aa585bb2ab37228f87396a7b91836b` |
| `tools/hostcheck/upms_hostcheck.py` | `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5` |
| `tools/hostcheck/test_upms_hostcheck.py` | `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4` |
| `tools/hostcheck/TEST_MATRIX.md` | `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md` | `afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f` |
| `UPMS_Gate0_Specification_1_25_Independent_Review.md` | `b9d6a228c5dac7c3292d569eca1b8d5dcff3de357c6e9f2cf60b197ecaa0f8f4` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_23.md` | `b03f01199eecf64272921289a3a7ea202e5d3d4ed47f0aa162468db4c6b483e1` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_27.md` | `c33dcb5b90d9665cedd9fe8e95b800d224b72e56027a76a38c3c06c8a6fd3f89` |

Supporting files were also consulted. Paths beginning `skills/` and `memories/` below are relative to `/home/samjin/.codex/`.

| Supporting file | SHA-256 |
| --- | --- |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `skills/software-implementation/references/language-profiles.md` | `d5733d9b057fa6cecebb9fd943b33347c3e4803e7525177542fd6d556dca57ef` |
| `skills/software-implementation/references/python-engineering.md` | `d9ec69ca9d130e653643023167032c261537a71f0e944b95850f7ef6eb2beb2d` |
| `/usr/lib/python3.10/unittest/case.py` | `9fa2e873ba608253b6e3d2158e36baf02433a46e68071b76b5e961a7accec2d2` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Read boundary:** the complete request, repository instructions, package 1.25 review, mutant runner, README, retained mutant record and matrix; evidence headers, §1, §4.11 HC-1, §7 and predecessor differences; both change histories, with duplicated passages inspected selectively; profile headers, status, companion binding and selected substantive passages; D4 §16.1 and surrounding context; checker lines 1–130; selected test fixtures and bodies, including `FakeHost`, malformed-input cases, `TestSwap`, `TestRun`, client-record tests, read-only guards, matrix and entry-point tests; and Python 3.10’s exception handling and `TestCase.run` sequence.

**Parts not read or re-reviewed:** the remaining production-checker code and unselected test bodies; unchanged D4 and evidence requirements outside those portions; complete upstream D1, D2, architecture and ratification documents; historical reviews beyond package 1.25’s account; historical probe artifacts; original temporary outcome files, complete execution tracebacks and complete author development logs. This is the request’s bounded review of R25-01 and the R24-02 closure it blocked.

I did not execute or import the checker, tests, mutant runner or counterexample. I created, edited, renamed and deleted no file and ran no writing Git command. Memory supplied review conventions only; technical conclusions below use the current inspected package.

## Serious Challenge

**None identified within scope.** The repair concerns the D4 evidence instrument. It introduces no observed contradiction requiring a change to D4 §16.1 or upstream authority.

## Findings and closure analysis

**No new blocking finding. R25-01 is closed within the inspected execution model, and the R24-02 closure it blocked is now supported.**

### The negative comparison requires an executed, completed body

Evidence 1.24 §4.11, HC-1(a), now requires:

> while the same test's body runs to its end, without failure, error or skip

It also requires:

> each rerun running exactly the failing tests

These requirements implement evidence §1, principle 5:

> **Every unexecuted case is a blocking gap,** never a pass.

In `mutants.py`, `_body_run` records `started` before calling the original `_callTestMethod`, and records `completed` only after that call returns normally (lines 98–113). An escaping assertion, ordinary exception or `SkipTest` prevents completion.

The inspected Python 3.10 `TestCase.run` invokes the body only after successful setup. A setup failure therefore cannot acquire a completion marker merely because unittest counted the test.

`classify` additionally rejects a missing or timed-out rerun, validates the selected full test identities, and rejects loader failures (lines 198–204). Attribution then requires both the recurring mutant body-failure tuple and that test’s identity in the baseline’s completed list:

```python
caused = [b for b in body
          if b in body_failures(again) and b[0] in base['completed']]
```

This replaces the defective inference from an empty baseline body-failure set.

### Counterexample trajectories checked

The following are static deductions from the inspected code; I did not execute them.

| Trajectory | Result under the repaired classifier |
| --- | --- |
| R25-01: fixture `OSError` recurs in the mutant body; unchanged-checker setup fails | Baseline test is counted but has no completed body. Attribution fails; harness failure. |
| Baseline body starts, then skips | `SkipTest` prevents the completion append. Harness failure for that proposed attribution. |
| Baseline body fails or raises | No completion marker. Harness failure for that proposed attribution. |
| Rerun omits, substitutes or duplicates a requested test identity | The sorted identity list differs from the requested unique identities. Harness failure. |
| Rerun produces a synthetic loader failure | Explicit loader-failure check rejects it. |
| One-time fixture failure disappears on the mutant rerun | Initial failure tuple does not recur. Harness failure. |
| Permanent fixture failure also occurs in the baseline body | Baseline body does not complete. Harness failure. |
| Genuine mutant assertion; baseline body completes; teardown subsequently fails | Completion remains recorded separately from teardown. The valid catch is preserved. |
| Genuine checker exception inside the test body; baseline body completes | Recurring `ERROR` tuple remains eligible. Checker exceptions are not wrongly excluded. |

The thirteenth classifier package directly targets R25-01: `baseline_setup_fails` combines a permanent body fixture fault with setup failure only for the unchanged checker (`mutants.py`, lines 253–268). Its expected result is a harness failure.

The repair also preserves R24-01’s exception-local phase attribution. It does not replace successful body execution with a requirement that the entire baseline test exit cleanly; doing so would incorrectly reject the deliberately supported teardown-failure case.

I found no additional false-catch or false-refusal defect in these paths. This conclusion concerns the submitted suite and its ordinary unittest exception paths, not every possible unittest extension or arbitrary environmental fault.

### Prior-finding disposition

| Finding | Disposition |
| --- | --- |
| **R24-01** | Prior closure retained. Distinct body and teardown exceptions retain their own phase tags. |
| **R25-01** | **Closed.** An unavailable baseline body cannot supply the negative comparison. |
| **R24-02** | **Closed within this review’s scope.** The previously identified one-time, permanent and unavailable-baseline fixture trajectories are rejected while genuine catches remain admissible. |

No additional repair is required for these findings.

## Retained evidence

Evidence 1.24 §4.11, HC-1(a), requires:

> for each catch both reruns' tests run, bodies started and completed, and failures

The retained record binds the submitted checker, tests, matrix and mutant-runner hashes. It reports:

- an unchanged control passing 110 tests;
- thirteen successful classifier checks, including the R25-01 negative case;
- 37 non-hanging mutant catches, each followed by mutant and unchanged-checker rerun summaries;
- one `caught (hung)` outcome;
- exit status 0.

For each non-hanging mutant catch, the displayed comparison includes the recurring mutant body failure and completion of the corresponding baseline body. The rerun summaries show no baseline failures. This supplies the comparison observations absent from package 1.25’s retained record.

The positive classifier checks also report that a genuine behavioral failure followed by teardown failure, and a checker exception inside a body, remain catches. Their underlying paths agree with static inspection.

HC-1(a) expressly states:

> a hang counts as caught

The single hanging mutant uses that disclosed exception and supplies no differential body comparison. I have not treated it as such a comparison.

These are **author-retained execution results**, not independently reproduced executions. The record supports the repaired HC-1(a) mutation-classification claim. It does not establish execution of daemon integration, the syscall tracer or the remaining HC-1 obligations.

## Change and parent consistency

The evidence differences are confined to the title, Kind/history header, profile binding and HC-1 row. The profile differences are confined to its title, Kind/history header and companion line. No separate defect was found in those bindings.

D4 0.22 §16.1 states:

> **Initial default:** the logic of `tools/hostcheck/upms_hostcheck.py`.

The checker, its tests and matrix have the same hashes recorded in the package 1.25 review. This review closes the evidence-instrument blocker supporting that default; it does not repeat the earlier whole-checker review.

The request explicitly proposes pairing evidence 1.24 with unchanged D4 0.22. The evidence header discloses that D4’s older “Bound with” line names evidence 1.20. Within this scope, that disclosed pairing is not a new finding. Any owner ratification must bind the exact intended pair.

## Decisions

| Subject | Decision | Basis |
| --- | --- | --- |
| **Evidence specification 1.24, with its submitted realization** | **PASS within the requested scope** | R25-01 and the R24-02 closure it blocked are closed; no new blocker found in the inspected repair. |
| **Checker and its tests as D4 §16.1’s initial default, with the submitted mutant evidence** | **PASS within the requested scope** | The submitted evidence instrument now supports the required comparison. The unchanged checker and tests retain their prior technical basis. |
| **D4 specification 0.22** | **Prior bounded PASS retained** | Unchanged; no fresh whole-document review or new challenge to its contract. |
| **Profile 0.28** | **PROPOSED; Gate 0 NO-PASS retained** | No separate defect found in the companion update. Outstanding profile and qualification obligations remain outside this review. |

These are technical review decisions. They do not ratify candidates, change accepted-current authority, qualify a runtime or pass Gate 0.

## Coverage and evidence limits

The materiality criterion was whether infrastructure failure or missing execution could replace the behavioral comparison claimed to establish a catch, or whether the repair would reject a valid comparison.

The realized-result inquiry covered the retained control, thirteen classifier checks and 38 mutation outcomes. No additional material finding arose within that envelope. Original temporary outcomes, complete tracebacks, live host behavior, daemon integration and runtime qualification were materially unexamined. No D1/D2 adequacy judgment or scientific-result conclusion is made.

The submitted package contains 38 planted mutants, thirteen classifier packages and one unchanged control; classifier packages sometimes reuse a mutant. The repair follows adverse review. Complete author trial, selection and rerun history is unavailable, so these counts describe the submitted package, not the entire development search. This reviewer ran no executable variant.

This record is supplied for the user’s stated verbatim persistence. The reviewer wrote no artifact.

## Questions for the owner

1. Will any ratification bind D4 0.22, evidence 1.24 and the reviewed checker-package hashes explicitly?
2. Will the remaining daemon integration, syscall-tracer and profile obligations remain recorded as unexecuted until their evidence exists?

Neither question blocks the bounded technical PASS above.

