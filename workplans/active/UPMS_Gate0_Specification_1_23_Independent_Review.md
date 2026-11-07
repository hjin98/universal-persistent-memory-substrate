# UPMS Gate 0 Specification Package 1.23 Independent Review

**Model family:** OpenAI GPT  
**Model name:** Codex, GPT-6-based; the exact serving-model identifier is not exposed in this session.  
**Date:** 6 November 2026  
**Subject:** branch `upms-candidate-6-d1-formulation`, HEAD `71dbc6436bc0186a744dd21b8ab3653159c4225d`  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`.

I am the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.22 and the earlier reviews. **This review is not blind.** I am outside the author’s Claude family. Repeated participation creates familiarity and common-mode limits. No subagents were used.

I read the request first and verified its own SHA-256 and every file bound by its §1 table using `sha256sum`, before substantive review. **All matched**, including a final recheck. Branch and HEAD match the requested binding.

Filenames beginning `UPMS_` below are under `workplans/active/`.

| Reviewed repository file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `1d8597fd749fcf6a766f5b4e24d3a9daf99ef67ea7355bb583fbd84c7c11f595` |
| `UPMS_Review_Request_Gate0_Specification_1_23.md` | `af14d6aa5299be28d7131a524a4ab19c7bcbad1c6883ef246afb048a8c4d93f2` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_21.md` | `073e1ef87e38fa52b6ed203ab9507b7856014d8ee3e76b1f5485aa2d0a9088e9` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_21_Change_History.md` | `bb412522ae238f581862ea157527737e9b0cc3894e92af085e7029899a84afb4` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_25.md` | `30fd84f3038a5a4eeffc64260b2105550b2cfce4276422d520652ff198a10700` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_25_Change_History.md` | `d525491d05fd97d004b8cd12340aaa61264bd5cdf632f8216e7107cc3b6a7f11` |
| `tools/hostcheck/mutants.py` | `1d2a4f9ef4c077a4da183cfd161963ba3e274b3b4b7f2f79ba26dff81603e457` |
| `tools/hostcheck/README.md` | `1c7c4c2e0858dda2fa3d74861e78173396ff9314ff1e411266918e69eba889d6` |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `0d710897c7583d1c6086093b428e3c6363d041630f9aa174bdd0e7457cc89a64` |
| `tools/hostcheck/upms_hostcheck.py` | `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5` |
| `tools/hostcheck/test_upms_hostcheck.py` | `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4` |
| `tools/hostcheck/TEST_MATRIX.md` | `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md` | `afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f` |
| `UPMS_Gate0_Specification_1_22_Independent_Review.md` | `3cd4ab54587078f040736ce074758819795ee9ae24e7d0423dd402f21553bd88` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_20.md` | `14d6ef4335000d519882f980699b479f366770ab6c3d27bab2152f8517268fce` |

Supporting files were consulted for review guidance and Python’s fixture-error reporting. Paths beginning `skills/` or `memories/` are relative to `/home/samjin/.codex/`.

| Supporting file | SHA-256 |
| --- | --- |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `skills/software-design/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `skills/software-design/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |
| `/usr/lib/python3.10/unittest/case.py` | `9fa2e873ba608253b6e3d2158e36baf02433a46e68071b76b5e961a7accec2d2` |
| `/usr/lib/python3.10/unittest/result.py` | `eb3f6ed6a6d339b8113479f6878f1946bf082b8818a89daf85f0b63a5be1f9c1` |
| `/usr/lib/python3.10/unittest/runner.py` | `7ab57b963cd64f210d5a074b15e8dae9b4d1699da980dd523362d3f88e966847` |

**Read boundary:** the request, repository instructions, package 1.22 review, mutant runner, README, retained mutation record, tests and matrix; evidence’s revised bindings, principles, §4.11 HC-1 and §7; documentary differences from evidence 1.20 and the companion change maps; profile 0.25; D4’s bindings and operative §16.1; checker lines 1–125; and local unittest passages governing fixture execution, counting and error formatting.

**Parts not read or re-reviewed:** the remaining production-checker code; unchanged D4 and evidence requirements outside those passages and documentary differences; complete D1, D2, architecture core, annexes and ratification records; earlier reviews beyond package 1.22’s account; historical probe artifacts; and complete author execution and development logs. Supporting architecture guidance was consulted in part. Historical memory supplied review conventions only; current findings rest on the inspected files.

I did not execute or import the checker, tests, mutant runner or counterexample. I created, edited, renamed and deleted no file, and ran no writing Git command.

## Serious Challenge

**No new Serious Challenge.**

The remaining defect concerns D4 evidence realization under a coherent behavioral-discrimination requirement. It does not require changing D4 §16.1 or an upstream contract.

## Findings

### R23-01 — Fixture setup errors can still be scored as behavioral catches

**Severity:** Medium; blocks acceptance of the submitted mutation-evidence package.  
**Earliest owner:** D4 evidence realization.  
**Locations:** `tools/hostcheck/mutants.py` lines 82–103; `test_upms_hostcheck.py`, `FakeHost.setUp`, lines 13–17.  
**Affected requirement:** evidence 1.21 §4.11, HC-1(a).

HC-1(a) requires:

> otherwise a catch needs the whole suite loaded, as many tests run as in the control and a behavioral test failed

The runner checks the count and excludes loader and matrix-only failures. It does not establish that a behavioral test body failed. Its extraction merges `FAIL` and `ERROR` headings, retaining only method and class:

```python
heads = sorted(set(re.findall(
    r'^(?:FAIL|ERROR): (\w+) \(([\w.]+)', out, re.M)))
```

After the exclusions, every remaining named failure is treated as behavioral:

```python
real = [m for m, _ in heads if m != MATRIX_TEST]
...
return 'caught'
```

A unittest fixture error has the same test identity as a test-body failure. Moreover, unittest’s reported count includes tests whose setup failed.

The inspected Python 3.10 source establishes the relevant sequence:

- `TestCase.run` calls `result.startTest(self)` before `_callSetUp()`.
- `TestResult.startTest` increments `testsRun`.
- A failed setup prevents `_callTestMethod(testMethod)` from running.
- The error is attached to that test instance; `TextTestResult.printErrorList` prints its ordinary test identity.

**Counterexample trajectory — static deduction, not an executed experiment:**

1. The unchanged control and four classifier checks complete successfully.
2. During the `zram by basename` mutant run, the first `tempfile.mkdtemp` in `FakeHost.setUp()` fails transiently for `TestSwap.test_zram_identified_by_number_not_name`, before any checker operation in that fixture. For example, the filesystem returns an allocation error.
3. Unittest records:

   ```text
   ERROR: test_zram_identified_by_number_not_name (test_upms_hostcheck.TestSwap)
   ```

   That test’s body never runs. The suite continues normally through the other tests.
4. The suite still reports `Ran 110 tests`: the failed setup was counted.
5. `classify()` receives a nonzero status, the ordinary `TestSwap` identity, and `ran == control_ran == 110`. None of its exclusions applies.
6. It returns `caught`, and the runner prints the same catch summary that a genuine behavioral failure would produce:

   ```text
   caught: zram by basename; 110 tests ran; failed: test_zram_identified_by_number_not_name
   ```

The retained record identifies this method as the first mutant’s sole failing test, so the counterexample targets the submitted discrimination path directly. It does not depend on inventing a different test suite or a synthetic loader class.

**Consequence:** equal test counts and a real test name do not prove behavioral discrimination. A fixture infrastructure failure can substitute for the claimed observation that the planted decision was exercised and rejected. The four classifier checks do not cover this case.

This finding **does not establish that the retained run suffered such a failure**, or that any submitted mutant survives. It establishes that the repaired classifier still accepts an infrastructural failure as a catch.

**Bounded repair:** preserve enough outcome information to distinguish fixture infrastructure failure from failure while exercising the checker. Add a negative classifier case in which setup fails before the checker is called, the normal test identity is reported, and the control’s count is preserved. Keep a genuine behavioral-failure case, including legitimate checker exceptions; rejecting every `ERROR` would also be incorrect. Retain the replacement run with the revised bytes and sufficient failure diagnostics to inspect that distinction.

The current `(status, names, count)` abstraction discards the distinction. Another name or count predicate alone cannot recover it.

## Disposition of R22-01

| Claim | Disposition |
| --- | --- |
| The specific synthetic `_FailedTest` counterexample in package 1.22 | **Closed by static inspection.** The classifier rejects that class before considering count or behavioral names. |
| Missing asset and matrix-only failure | **Handled for the submitted case.** The matrix-only outcome is rejected, and the retained record reports the negative check succeeding. |
| Syntax/import failures, count differences and unnamed failures | **Explicit rejection paths present.** The retained record reports the supplied syntax and import checks succeeding. |
| Broader claim that the repaired classifier distinguishes infrastructural failures from behavioral catches | **Not closed.** R23-01 supplies a remaining false-catch trajectory. |

The targeted import repair is substantive. R23-01 concerns the same authorized classifier-discrimination scope; it does not reopen the unchanged checker’s earlier repairs.

I found no additional false-refusal defect in the inspected paths. That is a bounded null, not proof that all genuine failures are classified correctly.

## Retained evidence

The retained record binds the submitted checker, tests, matrix and runner hashes. It reports:

- a passing unchanged control with 110 tests;
- four successful classifier checks;
- 37 catches with named methods and 110 tests reported;
- one `caught (hung)` outcome for `reaping holds the report`;
- exit status 0.

HC-1(a) explicitly says:

> a hang counts as caught

The hanging outcome therefore satisfies that stated exception. I do not treat its missing completed-suite count as a new defect.

The record supports the author’s reported outcomes for those executions. It does not independently establish that every named catch arose from behavioral execution: the summaries omit failure kind, traceback and execution phase, precisely the distinction exposed by R23-01. The record is compatible with genuine catches, and I found no affirmative evidence that it was contaminated. It cannot close the classifier’s broader guarantee.

D4 §16.1 identifies the production default as:

> **Initial default:** the logic of `tools/hostcheck/upms_hostcheck.py`.

R23-01 concerns evidence for accepting that default, rather than a newly demonstrated defect in its production logic.

## Decisions

| Subject | Decision | Basis |
| --- | --- | --- |
| **Evidence specification 1.21 as delivered with its realization** | **NO-PASS** | HC-1(a)’s behavioral-catch condition remains incompletely realized by the classifier. Preserve the requirement and repair the instrument. |
| **Checker and its tests as the initial default of D4 §16.1, with the submitted mutant evidence** | **NO-PASS as the submitted acceptance package** | Required mutation evidence still permits a fixture error to substitute for behavioral discrimination. No new production-checker defect is established. |
| **D4 specification 0.22** | **Prior bounded PASS retained** | Unchanged and outside fresh whole-document review. R23-01 does not challenge its contract. |
| **Profile 0.25** | **PROPOSED; Gate 0 NO-PASS retained** | Naming evidence 1.21 grants no acceptance and closes no outstanding deployment or probe obligation. No additional finding against that companion edit. |

The request’s scope explicitly identifies evidence 1.21 as the proposed companion for unchanged D4 0.22 despite its older “Bound with” line. I do not report that disclosed pairing as a new defect. Any eventual ratification must bind the exact pair and profile intended by the owner.

These technical decisions do not ratify a candidate, accept an implementation, qualify a runtime, pass Gate 0 or alter accepted-current authority recorded in `AGENTS.md`.

## Coverage and evidence limits

This review examined classifier discrimination, actual fixture setup, unittest counting and formatting, documentary alignment, and the retained mutation summaries. No experiment was run; all counterexample outcomes above are deductions from source.

Materially unexamined areas include complete per-mutant tracebacks, live host behavior, daemon integration, periodic scheduling, syscall tracing, runtime qualification and unchanged upstream requirements. The stronger tracer and integrated duties already distinguished in HC-1 remain outside this standalone mutation evidence.

The supplied lineage includes 38 deliberately planted mutants and four classifier checks, one of which repeats the first mutant, plus the unchanged control. The repair follows an earlier adverse review. Complete development, selection and rerun history is unavailable; these figures are not a count of all author trials. No scientific-result conclusion or D1/D2 reassessment is made.

This record supplies the finding and decision for the user’s stated verbatim persistence. The reviewer wrote no artifact.

## Questions for the owner

1. Will the next classifier revision reject a setup failure before any checker call even when unittest reports the control’s count and an ordinary test name?
2. Will the replacement retained run include failure kind and sufficient diagnostic context to verify behavioral catches?
3. Would a fresh reviewer outside the Claude family assess the bounded repair to reduce accumulated non-blind common-mode risk?

