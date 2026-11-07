# UPMS Gate 0 Specification Package 1.25 Independent Review

**Model family:** OpenAI GPT  
**Model name:** Codex, GPT-6-based; the exact serving-model identifier is not exposed in this session.  
**Date:** 6 November 2026  
**Subject:** branch `upms-candidate-6-d1-formulation`, HEAD `ad2bc7730b08cd7fcba59f9ed3babf94b6eed124`  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`.

I am the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.24 and the earlier reviews. **This review is not blind.** I am outside the author’s Claude family. Repeated participation creates familiarity and common-mode limits. No subagents were used.

I read the request first, then verified its own hash and every file bound by its §1 table with `sha256sum` before substantive review. **All matched**, including the final recheck. Branch and HEAD match the requested identity.

Filenames beginning `UPMS_` below are under `workplans/active/`.

| Reviewed repository file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `1d8597fd749fcf6a766f5b4e24d3a9daf99ef67ea7355bb583fbd84c7c11f595` |
| `UPMS_Review_Request_Gate0_Specification_1_25.md` | `2ebd4e1dc251b9b6d0e56fc50ce3718ecbe99b2e5f78e523e7dd3831cb1ce5f9` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_23.md` | `b03f01199eecf64272921289a3a7ea202e5d3d4ed47f0aa162468db4c6b483e1` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_23_Change_History.md` | `8e0d93513852c256674ee5cfbba437c999344c3d5525c2aad5c719ddcabf3ade` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_27.md` | `c33dcb5b90d9665cedd9fe8e95b800d224b72e56027a76a38c3c06c8a6fd3f89` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_27_Change_History.md` | `23e5461c03323d9c2a1adaf7d7bfc5fd888400ad89e6774fb4a148ed1c1074b8` |
| `tools/hostcheck/mutants.py` | `2b3fb8f817f5b364f40cd3765095229f6d64dd160339df6d7c875bb7b8d16892` |
| `tools/hostcheck/README.md` | `e97ff3d5010797a5bab28d650b5d4d836446546c5b7200f57ed730deab6a541f` |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `a466332804dc9b48b326731bc57ddea6fb26af15bc083218cff310f8e84bc307` |
| `tools/hostcheck/upms_hostcheck.py` | `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5` |
| `tools/hostcheck/test_upms_hostcheck.py` | `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4` |
| `tools/hostcheck/TEST_MATRIX.md` | `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md` | `afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f` |
| `UPMS_Gate0_Specification_1_24_Independent_Review.md` | `344d576fe9b44e301813a45c1056bfad24b53170457fe0fb355089200d2a6e29` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_22.md` | `3f57ac7f29d21b6866f363978bbae1a3b130c548b7301b3f563bdf8ef5bea84c` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_26.md` | `ac8fc934fe1faecfbfa3a1548b684d71847039a4318532025b64daa31d1a2e94` |

Supporting guidance and runtime source were also consulted. Skill paths below are relative to `/home/samjin/.codex/`.

| Supporting file | SHA-256 |
| --- | --- |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `skills/software-implementation/references/language-profiles.md` | `d5733d9b057fa6cecebb9fd943b33347c3e4803e7525177542fd6d556dca57ef` |
| `skills/software-implementation/references/python-engineering.md` | `d9ec69ca9d130e653643023167032c261537a71f0e944b95850f7ef6eb2beb2d` |
| `/usr/lib/python3.10/unittest/case.py` | `9fa2e873ba608253b6e3d2158e36baf02433a46e68071b76b5e961a7accec2d2` |

**Read boundary:** the complete request, repository instructions, package 1.24 review, mutant runner, README, retained mutant record and matrix; evidence headers, §1, §4.11 HC-1, §7 and predecessor differences; both change histories, with long duplicated passages inspected selectively; profile headers, status and predecessor differences; D4 §16.1; checker lines 1–125; selected test fixtures and bodies, particularly `FakeHost`, body-level skips, `TestSwap`, read-only tests, matrix and entry-point tests; and Python 3.10’s exception handling and `TestCase.run` sequence.

**Parts not read or re-reviewed:** remaining production-checker code and unselected test bodies; unchanged D4 and evidence requirements outside those portions; complete upstream D1, D2, architecture and ratification documents; historical reviews beyond package 1.24’s account; historical probe artifacts; original temporary rerun outcomes, complete tracebacks and complete author development logs. This is the requested review of R24-01 and R24-02, not a fresh whole-package review.

I did not execute or import the checker, tests, mutant runner or counterexample. I created, edited, renamed and deleted no file and ran no writing Git command.

## Serious Challenge

**No new upstream Serious Challenge.** The remaining defect belongs to the D4 evidence instrument: it mistakes an unavailable comparison for evidence that a failure is absent. It does not require changing D4 §16.1 or D1–D3 authority.

## Finding

### R25-01 — An unchanged-checker rerun whose body never executes can establish a “catch”

**Severity:** Medium; blocks acceptance of the submitted evidence package.  
**Earliest owner:** D4 evidence realization.  
**Locations:** `tools/hostcheck/mutants.py`, `body_failures` and `classify`, lines 147–185; in-package runner, lines 97–110.  
**Requirements:** evidence 1.23 §1 principles 4–5 and §4.11 HC-1(a).

HC-1(a) requires:

> that same failure (test, kind and exception) recurring when the failing tests are rerun alone against the mutant and absent when they are rerun alone against the unchanged checker

It states the intended inference:

> so that the mutation, the only difference between those two runs, is what causes it

Evidence §1, principle 5 also states:

> **Every unexecuted case is a blocking gap,** never a pass.

The classifier checks only that both reruns terminated and produced an outcome:

```python
if rc2 is None or again is None or rc3 is None or base is None:
    return 'harness: a rerun of the failing tests did not complete'
```

It then treats absence from the unchanged checker’s **body-failure set** as the negative comparison:

```python
clean = {t for t, _, _ in body_failures(base)}
caused = [b for b in body if b in body_failures(again) and b[0] not in clean]
```

A setup failure produces an outcome and a non-`None` exit status, but no body failure. The target therefore satisfies `b[0] not in clean` even though its body never ran. The rerun’s loader failures, test count and successful execution of the requested body are not validated here.

**Counterexample trajectory — static deduction, not executed:**

Use the runner’s existing negative-fixture pattern: the target is `test_upms_hostcheck.TestSwap.test_zram_identified_by_number_not_name`, with a fixture `OSError` at the start of its body before any checker call. The submitted `fixture_always` classifier package already supplies that body fault.

| Invocation | Outcome |
| --- | --- |
| Initial full package | All 110 tests run; the target reports `ERROR`, `body`, `OSError` from fixture preparation. |
| Target rerun against the submitted checker variant | The same target again reports `ERROR`, `body`, `OSError` before checker invocation. |
| Target rerun against the unchanged checker | `FakeHost.setUp` encounters a temporary-directory creation error. Unittest records `ERROR`, `setup`, `OSError`; the target body never executes. |

Python 3.10’s inspected `TestCase.run` invokes the body only if setup succeeded. Its `testsRun` accounting still includes a test whose setup fails.

The initial package passes the classifier’s loader and count checks. Both reruns produce JSON outcomes and terminate. The recurring body-failure tuple exists in `again`; `body_failures(base)` is empty. Consequently, `classify()` returns:

```text
caught by test_zram_identified_by_number_not_name
```

No checker behavior was exercised in any of these three target invocations. This negative package can even use `src` for both checker versions: the returned attribution needs no mutation.

This trajectory describes an additional fault-injection case, not an observation that the retained run experienced these faults. It exposes a missing validity check at the exact boundary introduced to repair R24-02.

**Consequence:** a persistent fixture failure can still be scored as mutation-caused when the negative comparison is unavailable. The twelve classifier checks cover a setup failure in the **initial** package and a permanent body fixture failure with an executable baseline body; they do not cover setup failure in the differential baseline rerun.

**Bounded repair:** establish that each test used for attribution actually reached and completed its unchanged-checker body. Record that separately from later teardown outcomes. Reject attribution when that body was prevented by setup or loader failure, skipped, omitted or otherwise unexecuted. Validate the selected identities and rerun coverage.

Do not merely demand `rc3 == 0`: the existing positive case “a genuine behavioral failure followed by a teardown failure” deliberately permits teardown failure alongside a valid body comparison. Preserve that distinction and legitimate checker exceptions.

Add a negative classifier case combining a recurring pre-checker body fixture fault with an unchanged-checker rerun whose setup fails. Retain enough rerun information to distinguish this case from a completed baseline body.

## Disposition of R24-01 and R24-02

| Previous finding or trajectory | Disposition |
| --- | --- |
| **R24-01: skipped body followed by teardown failure** | **Closed by static inspection.** The skip exception receives `body`; the separate teardown exception receives `teardown`. Deferred reporting reads each exception’s own tag. |
| **R24-01: body failure followed by teardown failure** | **Closed for the ordinary exception paths inspected.** The exceptions retain distinct phases. The new positive classifier case covers this combination. |
| **R24-02: one-time body fixture `OSError` that disappears on rerun** | **Closed for the submitted case.** Its tuple does not recur against the mutant. |
| **R24-02: permanent body fixture failure also observed against the unchanged checker** | **Closed when both comparison bodies execute.** The baseline body failure excludes attribution. |
| **R24-02: general exclusion of infrastructure-derived catches** | **Not closed.** R25-01 permits attribution when the baseline body never executes. |

The repair is substantive. Exception-local phase tagging addresses the reported phase defect, and differential reruns reject the two submitted fixture-failure cases. Their comparison-validity gap prevents closure of R24-02.

I found no additional false-refusal defect for ordinary body assertions or checker exceptions in the inspected paths. This is a bounded null, not qualification of every unittest feature.

## Retained evidence

The retained record binds the current checker, tests, matrix and mutant-runner hashes. It reports:

- an unchanged control passing 110 tests;
- twelve successful classifier checks;
- 37 non-hanging mutant catches, naming attributed tests and initial failure diagnostics;
- one `caught (hung)` outcome;
- exit status 0.

These are the author’s retained execution results, not executions independently reproduced by this reviewer.

The new skip-plus-teardown and body-failure-plus-teardown checks support closure of the specific R24-01 trajectories. The fixture checks support the bounded R24-02 dispositions above.

The record prints the **initial full-run** failures. It does not retain the differential reruns’ exit statuses, test counts, phase outcomes or successful body completions. In `classify`, rerun console outputs are discarded; subsequent package assembly removes their outcome files. The named “caught by” tests therefore expose the classifier’s conclusion without the comparison observations needed to assess R25-01 retrospectively.

This does not establish that any reported mutant survived or that the retained run was contaminated. It does mean the retained summaries cannot close the newly identified comparison-validity gap.

HC-1(a) expressly says:

> a hang counts as caught

That disclosed exception remains outside this finding.

D4 §16.1 states:

> **Initial default:** the logic of `tools/hostcheck/upms_hostcheck.py`.

R25-01 concerns the evidence supporting that default. It establishes no new defect in the unchanged production checker.

## Decisions

| Subject | Decision | Basis |
| --- | --- | --- |
| **Evidence specification 1.23 as delivered with its realization** | **NO-PASS** | R24-01 is repaired, but R24-02 remains open through R25-01. An unexecuted baseline body can supply the negative comparison. |
| **Checker and its tests as the initial default of D4 §16.1, with the submitted mutant evidence** | **NO-PASS as the submitted acceptance package** | The required evidence instrument still admits a false catch. No new production-checker defect is established. |
| **D4 specification 0.22** | **Prior bounded PASS retained** | Unchanged; no fresh whole-document review and no challenge to its contract from this finding. |
| **Profile 0.27** | **PROPOSED; Gate 0 NO-PASS retained** | No separate defect found in the companion-name update. It establishes no acceptance or qualification. |

The request explicitly proposes pairing evidence 1.23 with unchanged D4 0.22. I do not reopen the disclosed older companion line as a separate finding. Any eventual ratification must bind the exact pair.

These decisions do not ratify candidates, qualify a runtime, pass Gate 0 or change accepted-current authority.

## Coverage and evidence limits

The review examined the repair’s phase attribution, differential classification, classifier fixtures and retained mutation evidence. The materiality criterion was whether infrastructure failure or missing execution could replace the behavioral observation claimed to establish a catch.

The realized-result inquiry covered the retained control, twelve classifier checks and 38 mutation summaries. Original rerun outcomes, live host behavior, daemon integration, syscall tracing and runtime qualification were materially unexamined. No scientific-result conclusion or D1/D2 reassessment is made.

The submitted lineage contains 38 planted mutants, twelve classifier packages and one unchanged control; some classifier packages reuse the first mutant. The repair follows adverse review. Complete author trial, selection and rerun history is unavailable, so these are package counts, not a count of all development trials. This reviewer ran no executable variant.

This record supplies the finding for the user’s stated verbatim persistence. The reviewer wrote no artifact.

## Questions for the owner

1. Will the revised comparison require evidence that each attributed test completed its unchanged-checker body, while preserving valid body comparisons followed by teardown failure?
2. Will the replacement classifier check include the recurring fixture failure plus baseline-setup-failure trajectory?
3. Will the replacement retained record expose both reruns’ execution and phase outcomes against the exact revised bytes?