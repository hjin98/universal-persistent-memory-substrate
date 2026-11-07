# UPMS Gate 0 Specification Package 1.24 Independent Review

**Model family:** OpenAI GPT  
**Model name:** Codex, GPT-6-based; the exact serving-model identifier is not exposed in this session.  
**Date:** 6 November 2026  
**Subject:** branch `upms-candidate-6-d1-formulation`, HEAD `e42ea760d5b318eb73010fb7f4d2cb3838878777`  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`.

I am the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.23 and the earlier reviews. **This review is not blind.** I am outside the author’s Claude family. Repeated participation creates familiarity and common-mode limits. No subagents were used.

I read the request first, then checked its own hash and every file bound by its §1 table using `sha256sum` before substantive review. **All matched**, including a final recheck. Branch and HEAD match the requested identity.

Filenames beginning `UPMS_` below are under `workplans/active/`.

| Reviewed repository file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `1d8597fd749fcf6a766f5b4e24d3a9daf99ef67ea7355bb583fbd84c7c11f595` |
| `UPMS_Review_Request_Gate0_Specification_1_24.md` | `4ef6aa510bdf3dcc39db52709417077269673f78ceca615baf7d9e2f72f20d6a` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_22.md` | `3f57ac7f29d21b6866f363978bbae1a3b130c548b7301b3f563bdf8ef5bea84c` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_22_Change_History.md` | `c67e76c7154f8f253fa9f81d57b51649017fe9540ff78f7b698e68064a7ef824` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_26.md` | `ac8fc934fe1faecfbfa3a1548b684d71847039a4318532025b64daa31d1a2e94` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_26_Change_History.md` | `98b0daead75234d0fab3a5c5818cebf9ed7c72ee4d4f8b0cb02205d2d0f71299` |
| `tools/hostcheck/mutants.py` | `d741ae8b7c9e9cca50c827716f130ef3bbbdbc08a023e6b4e752dca2a72c7338` |
| `tools/hostcheck/README.md` | `e60a696850e93c5aedfec98f970781370af2ddeaa52a4483666c25b6a1578eae` |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `5940e805a3fc91a66049482ee4d2eada0417fbcd4f351c6b88605ef2a12232f0` |
| `tools/hostcheck/upms_hostcheck.py` | `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5` |
| `tools/hostcheck/test_upms_hostcheck.py` | `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4` |
| `tools/hostcheck/TEST_MATRIX.md` | `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md` | `afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f` |
| `UPMS_Gate0_Specification_1_23_Independent_Review.md` | `931a7512b00da535c118e09d8439600ba87d4d96ccc3251c3b5b498864206cc6` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_21.md` | `073e1ef87e38fa52b6ed203ab9507b7856014d8ee3e76b1f5485aa2d0a9088e9` |

Supporting files were consulted for review guidance and Python’s exception-handling sequence. `skills/` and `memories/` paths below are relative to `/home/samjin/.codex/`.

| Supporting file | SHA-256 |
| --- | --- |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |
| `/usr/lib/python3.10/unittest/case.py` | `9fa2e873ba608253b6e3d2158e36baf02433a46e68071b76b5e961a7accec2d2` |

**Read boundary:** the request, repository instructions, package 1.23 review, complete mutant runner, README, retained mutation record and matrix; evidence bindings, principles, HC-1 in §4.11, §7 and changes from 1.21; companion change-map passages; profile status, bindings and remaining Gate 0 obligations; D4’s operative §16.1 and surrounding resource text; checker lines 1–125; selected test fixtures and bodies, particularly `FakeHost`, skip paths, the first mutant’s catching test, data-directory tests and supervisor tests; and Python 3.10’s `_Outcome` and `TestCase.run` execution sequence.

**Parts not read or re-reviewed:** remaining production-checker code; test bodies outside the selected passages; unchanged D4 and evidence requirements outside the inspected portions; complete D1, D2, architecture core, annexes and ratification records; earlier reviews beyond package 1.23’s account; original per-run temporary outcome files, complete tracebacks, historical probe artifacts and complete author development logs. Long duplicated passages in documentary differences/change maps were inspected selectively. Memory supplied review conventions only; findings below rest on current inspected sources.

I did not execute or import the checker, tests, mutant runner or counterexamples. I created, edited, renamed and deleted no file, and ran no writing Git command.

## Serious Challenge

**No new upstream Serious Challenge.** The findings concern the D4 evidence instrument and the interpretation of its outcomes. They do not require changing D4 §16.1 or D1–D3 authority.

## Findings

### R24-01 — A body that raises leaves teardown errors labelled `body`

**Severity:** Medium; blocks acceptance of the submitted evidence package.  
**Earliest owner:** D4 evidence realization.  
**Locations:** `tools/hostcheck/mutants.py`, `RUNNER._traced` and `Result._rec`, lines 72–87; `classify`, lines 126–146; classifier checks, lines 169–178.  
**Requirement:** evidence 1.22 §4.11, HC-1(a).

HC-1(a) requires:

> the phase of every failure (setup, body or teardown) being recorded by the runner

It also excludes:

> a failure only in setup or teardown

The runner advances to `teardown` only after the original test-method call returns normally:

```python
phase[id(self)] = 'body'
r = _call(self, method)
phase[id(self)] = 'teardown'
```

An assertion, checker exception or `SkipTest` bypasses that assignment. The marker remains `body` while unittest subsequently executes teardown.

The inspected Python 3.10 source establishes the relevant behavior:

- `_Outcome.testPartExecutor` catches `SkipTest` and records a skip.
- Once setup succeeded, `TestCase.run` calls `_callTearDown()` after the body’s outcome context, including when the body raised.
- It feeds stored errors to the result after teardown and cleanups.
- `Result._rec` reads the test’s current marker rather than a phase attached to the particular exception.

**Counterexample trajectory — static deduction, not executed:**

1. Start with the existing negative classifier package `teardown_fails`: unchanged checker, the normal suite and a teardown `OSError` for `test_zram_identified_by_number_not_name`.
2. In this classifier fixture, have that target body call `self.skipTest(...)` before exercising the checker. Its method name remains present, so the matrix and test count remain unchanged. This is a proposed counterexample package, not a repository edit.
3. `_traced` marks `body`; `SkipTest` unwinds `_call`, bypassing the `teardown` assignment.
4. Unittest records the skip and then executes teardown. The planted teardown error occurs.
5. The runner records that sole failure as `ERROR in body (OSError)`. It records no failing body outcome: the body was skipped.
6. With the normal test count and an ordinary non-matrix test identity, `classify()` returns `caught`.

The suite already contains body-level skips, including `test_each_source_denied` when run as root. The counterexample therefore exercises a supported unittest path rather than an invented runner interface.

A related misreport occurs when a genuine body assertion and teardown both fail: both exceptions receive `body`, although only one belongs there.

**Consequence:** a teardown-only failure can still substitute for behavioral discrimination. The submitted teardown check covers only “after the test passed,” so it misses exceptional body exits.

**Bounded repair:** associate phase with each exception at its actual execution boundary, preserving distinctions through unittest’s deferred result reporting. Check both a skipped body followed by teardown failure and a failing body followed by teardown failure. Preserve genuine checker exceptions as catches.

Simply moving the marker assignment into `finally` is insufficient on Python 3.10: result callbacks occur later, so that can relabel genuine body failures as teardown failures. The information must belong to the outcome, not merely the test’s latest state.

### R24-02 — Fixture failures inside a body still qualify without exercising the checker

**Severity:** Medium; the broader infrastructural-versus-behavioral distinction remains incomplete.  
**Earliest owner:** D4 evidence methodology and realization.  
**Locations:** `mutants.py`, `classify`, lines 137–146; `test_upms_hostcheck.py`, `FakeHost.put` and `blockdev`, lines 26–44, and `test_zram_identified_by_number_not_name`, lines 292–299.

The request’s §2 explicitly asks whether:

> an infrastructural failure can still be scored as a catch

Evidence §1, principle 4 requires discriminating counterfactuals:

> Each case names at least one known-broken variant (a **mutant**) that it must fail

HC-1(a) implements this through a behavioral test “failing or raising inside its own body.” That phase condition does not establish that the failure arose from exercising the checker.

The first mutant’s catching body begins with fixture construction:

```python
self.blockdev("8:2", "sda2")
```

`blockdev` calls `put`, which creates directories and writes fake system files. These operations occur before the body’s first `hc.check_swap(...)` call.

**Counterexample trajectory — static deduction, not executed:**

1. The unchanged control and seven classifier checks pass.
2. During the first mutant’s catching test, setup succeeds.
3. The initial `blockdev` fixture operation encounters a one-shot filesystem error in `put`, before any `check_swap` call.
4. Unittest records an ordinary test-body `OSError`; teardown and the remaining tests complete.
5. The runner correctly labels this exception `body`, records the control’s test count and encounters no loader or matrix-only exclusion.
6. `classify()` returns `caught`. The record contains no observation that this test exercised or rejected the planted decision.

The same failure injected into a classifier package containing the unchanged checker also returns `caught`. Thus the problem remains even with perfectly accurate phase attribution.

**Consequence:** the new phase condition closes the particular `setUp` trajectory but does not distinguish all infrastructure work from checker behavior. A behavioral test’s name and execution phase cannot alone establish the claimed discrimination.

This finding does **not** establish that any submitted mutant survives or that this happened in the retained run.

**Bounded repair:** include a negative classifier case for fixture failure inside the body before checker invocation. Establish failure origin sufficiently to distinguish fixture preparation from checker execution and its assertions, using the actual test structure and retained diagnostics where needed. Keep legitimate exceptions originating in the checker admissible; rejecting every `ERROR` would lose genuine catches.

## Disposition of R23-01 and the repair

| Claim | Disposition |
| --- | --- |
| The previous `FakeHost.setUp` failure with the normal test count | **Closed by static inspection.** `_callTestMethod` never starts, so the outcome remains `setup` and is rejected. |
| Teardown failure after a normally returning body | **Handled for the submitted case.** The marker advances and the negative classifier check covers it. |
| Teardown failure after an exceptional body exit | **Not closed.** R24-01 demonstrates false phase attribution and a false catch. |
| Genuine ordinary body assertion or checker exception | **Admitted by the inspected paths.** The positive classifier checks exercise both categories. |
| Broader claim that infrastructure cannot substitute for behavioral discrimination | **Not closed.** R24-02 supplies a failure before checker invocation despite a correct `body` label. |

The repair is substantive. It does not close the complete discrimination claim posed by request §2. I found no additional false-refusal defect for ordinary body assertions or checker exceptions in the inspected paths; that is a bounded null.

## Retained evidence

The retained record binds the submitted checker, tests, matrix and mutant-runner hashes and reports:

- an unchanged control passing 110 tests;
- seven successful classifier checks;
- 37 non-hanging catches, with every listed failure labelled `body`;
- one `caught (hung)` outcome for `reaping holds the report`;
- exit status 0.

These summaries support the author’s reported executions. The failure kinds, phases and exception names improve inspectability over package 1.23.

They do not independently validate the phase classifier. R24-01 shows that an emitted `body` label can be wrong; R24-02 shows that a correct label need not identify a checker-derived failure. The supplied checks omit both counterexamples.

The runner collects a short traceback in `outcomes.json`, but `described()` omits it from the retained output, and temporary packages are subsequently removed. The submitted record therefore does not permit retrospective inspection of those failure origins. This is a coverage limit; it is not affirmative evidence that the retained run was contaminated.

HC-1(a) expressly says:

> a hang counts as caught

I retain that stated exception and do not reopen the hanging outcome.

D4 §16.1 identifies the production default as:

> **Initial default:** the logic of `tools/hostcheck/upms_hostcheck.py`.

Neither finding demonstrates a new defect in that production logic. Both concern the mutation evidence submitted to support its acceptance.

## Decisions

| Subject | Decision | Basis |
| --- | --- | --- |
| **Evidence specification 1.22 as delivered with its realization** | **NO-PASS** | The phase-recording requirement is incorrectly realized, and infrastructure can still substitute for behavioral discrimination. |
| **Checker and its tests as the initial default of D4 §16.1, with the submitted mutant evidence** | **NO-PASS as the submitted acceptance package** | The required evidence instrument still permits false catches. No new production-checker defect is established. |
| **D4 specification 0.22** | **Prior bounded PASS retained** | Unchanged; no fresh whole-document review. These findings do not challenge its contract. |
| **Profile 0.26** | **PROPOSED; Gate 0 NO-PASS retained** | The companion-name update establishes no acceptance or qualification. No separate defect is raised against that edit. |

The request explicitly proposes ratifying evidence 1.22 with unchanged D4 0.22 despite D4’s older companion line. I do not report that disclosed pairing as a new finding. Any eventual ratification must bind the exact reviewed pair.

These decisions do not ratify candidates, qualify a runtime, pass Gate 0 or alter accepted-current authority.

## Coverage and evidence limits

This review is restricted to R23-01 and consequences of its repair: classifier discrimination, phase attribution, fixture execution and the retained mutation record. All counterexamples are source-derived deductions. No code or experiment was run.

The realized-result inquiry covered the retained control, classifier checks and mutation summaries. The materiality criterion was whether an infrastructure failure could replace the observation needed to accept a planted-mutant catch. Materially unexamined areas include original failure tracebacks, live host behavior, daemon integration, scheduling, syscall tracing and runtime qualification. No scientific-result conclusion or D1/D2 reassessment is made.

The submitted lineage includes 38 planted mutants, seven classifier checks and one unchanged control; the genuine-mutant classifier check repeats the first mutant. The repair follows adverse review. Complete author development, selection and rerun history is unavailable, so these counts are not a count of all author trials. This reviewer selected no executable variant and ran none.

This record supplies the findings for the user’s stated verbatim persistence. The reviewer wrote no artifact.

## Questions for the owner

1. Will the replacement runner preserve each exception’s phase through exceptional body exits and deferred unittest reporting, with both skip-plus-teardown and body-failure-plus-teardown checks?
2. What failure-origin evidence will distinguish fixture preparation inside a body from checker behavior, while retaining genuine checker exceptions as catches?
3. Will the replacement retained run expose enough diagnostic context to assess those distinctions against the exact revised bytes?

