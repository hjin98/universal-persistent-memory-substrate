# UPMS Gate 0 Specification Package 1.22 Independent Review

**Model family:** OpenAI GPT  
**Model name:** Codex, GPT-6-based; the exact serving-model identifier is not exposed in this session.  
**Date:** 6 November 2026  
**Subject:** branch `upms-candidate-6-d1-formulation`, HEAD `b91507d8a998e81661b67dd4bc6b6261be9015ae`  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`.

I am the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.21 and the earlier reviews. **This review is not blind.** I am outside the author’s Claude family. Repeated participation creates familiarity and common-mode limits. No subagents were used.

I read the request first, then checked its own SHA-256 and every SHA-256 in its §1 package table using `sha256sum`, before substantive review. **All matched.** The checks matched again at the end. Branch and HEAD match the requested binding.

Filenames beginning `UPMS_` below are under `workplans/active/`.

| Reviewed repository file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `1d8597fd749fcf6a766f5b4e24d3a9daf99ef67ea7355bb583fbd84c7c11f595` |
| `UPMS_Review_Request_Gate0_Specification_1_22.md` | `f5b4b449cbdaf4145918b9adf256fc5c1dca94d744ffaf23ebc2eba3f5966ff7` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md` | `afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22_Change_History.md` | `8ee6fa28d511e36c71a4991a7602bbefe8045853e7fad7cc7c4d6791368bef96` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_20.md` | `14d6ef4335000d519882f980699b479f366770ab6c3d27bab2152f8517268fce` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_20_Change_History.md` | `d4878be985deefbbf430525fd163a2fd0fd1a6bb36b1f53f2f766e3fb33ffbf9` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_24.md` | `edc944f04487818d247087822135210841d710f41b4f5968fb003195d75fe160` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_24_Change_History.md` | `c6a9e90fc72bbbfa0d16365f0ff8dac1331e5dbe6bc4ff6b535a46a4dd16e2e4` |
| `tools/hostcheck/upms_hostcheck.py` | `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5` |
| `tools/hostcheck/test_upms_hostcheck.py` | `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4` |
| `tools/hostcheck/TEST_MATRIX.md` | `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f` |
| `tools/hostcheck/mutants.py` | `ced371d25d581a4a0dbb88cea776c81525c4e6915c34242fb10a3190ee6e39b7` |
| `tools/hostcheck/README.md` | `33d6a2066fd8f5e7b40b95f8b7b2209ca7145c5ff4931082cc73087dd0ebae35` |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `e6f987bfc1e5ac60af788f9f6c569ceb38515a8ae8f6975d62bb7a5374b16732` |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `2c96bc16a58d82fd8ed7bd6e2406400549cd0ad9a102631886dfd502e6ac347a` |
| `UPMS_Gate0_Specification_1_21_Independent_Review.md` | `fbc1657b1f76d04ae20a4814abbba453eb43313f5a71f2f0b9cb232bb1010330` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_21.md` | `49104a36c4b82d2481229b9282a7d80e756446b33a8349bd59dd8988e39bb2fe` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_19.md` | `471ef7822a519e63aa0438ef9536170a1bc915c1424646fedbfa987948265609` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_23.md` | `4a6cdbe9b3ac3202a1ae9cd6dd532fb18e39ebe819249b96991743451f675f93` |
| `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md` | `b329b9949a02132220cf81e8bec82bfd49e50b8f14968684ec2b2c2484527e14` |
| `UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` |

Supporting files were consulted as guidance or to verify unittest’s failure representation. Paths beginning `skills/` or `memories/` below are relative to `/home/samjin/.codex/`.

| Supporting file | SHA-256 |
| --- | --- |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |
| `/usr/lib/python3.10/unittest/loader.py` | `4b8d7dbfe68bc38f50e6b3952fda338e1cf9de43f299ab910cfef31c219e0342` |
| `/usr/lib/python3.10/unittest/runner.py` | `7ab57b963cd64f210d5a074b15e8dae9b4d1699da980dd523362d3f88e966847` |
| `/usr/lib/python3.10/unittest/case.py` | `9fa2e873ba608253b6e3d2158e36baf02433a46e68071b76b5e961a7accec2d2` |

**Read boundary:** the request, repository instructions, package 1.21 review, submitted checker and tests, matrix, mutant runner, README and retained outputs; documentary differences and corresponding change-map passages; operative D4 §16.1; evidence §4.11 HC-1, its C-16.1 inventory rows, §1 principle 4 and §7; profile status and relevant host, deployment and probe context; D-143 and D-144. Local Python 3.10 unittest source was inspected only for import-failure construction and formatting.

**Parts not read or re-reviewed:** unchanged inherited requirements outside those operative passages; the unchanged inventory reproduced inside the evidence change map; complete D1, D2, architecture core and annexes; earlier reviews beyond package 1.21’s account; historical probe artifacts; complete development and execution logs beyond the supplied retained records. The predecessor documents were used for differences and relevant context, not fresh whole-document review. Historical memory supplied review conventions only; current findings are grounded in the inspected files.

I did not execute or import candidate code, tests or the mutant runner, inspect live host settings, or create, edit, rename or delete any file. No writing Git command was run.

## Serious Challenge

**No new Serious Challenge.**

The remaining defect is in D4 evidence realization under a coherent requirement. It does not require weakening D4 §16.1 or changing an upstream contract. Package 1.21’s closure of SC20-D4-01 is retained within this review’s scope.

## Findings

### R22-01 — The repaired harness still counts an import failure as a mutant kill when unittest names it

**Severity:** Medium; blocks the claimed closure of the harness requirement.  
**Earliest owner:** D4 evidence realization.  
**Locations:** `tools/hostcheck/mutants.py` lines 79 and 94–103.  
**Prior finding affected:** R21-01.  
**Affected evidence:** evidence §4.11 HC-1(a); evidence change history’s R21-01 disposition; README’s final testing paragraph.

HC-1(a), in evidence §4.11, requires:

> an assembly or import failure is a harness failure, never a catch

The revised runner recognizes harness-error text only when it has extracted **no** failing test names:

```python
elif any(x in out for x in HARNESS) and not failing:
```

But unittest can represent a module import failure as a named synthetic test. The inspected Python 3.10 source establishes that behavior:

- `unittest/loader.py`, `_make_failed_import_test` and `_make_failed_test`, constructs `_FailedTest` using the module name.
- `TestLoader.loadTestsFromName` returns that failed test after a top-level `ImportError`.
- `unittest/case.py`, `TestCase.__str__`, includes its method name.
- `unittest/runner.py`, `TextTestResult.printErrorList`, prefixes that representation with `ERROR:`.

**Counterexample trajectory — static deduction, not an executed experiment:**

1. The unchanged control passes.
2. A mutant package encounters an import failure while importing `test_upms_hostcheck`, for example because the mutated checker imports a nonexistent dependency.
3. Unittest produces an error heading of the form:

   ```text
   ERROR: test_upms_hostcheck (unittest.loader._FailedTest)
   ```

   Its diagnostic contains `ImportError` or `ModuleNotFoundError`.
4. The regex at line 79 extracts `test_upms_hostcheck` into `failing`.
5. The harness branch is bypassed because `not failing` is false.
6. The matrix-only branch is also bypassed: `test_upms_hostcheck` is not `test_matrix_names_real_tests`.
7. The runner prints:

   ```text
   killed: <mutant name>, by test_upms_hostcheck
   ```

   It does not increment `harness`. If the other mutants are caught, the runner can exit successfully.

No actual checker test has run in that failed package. A synthetic loader failure has been mistaken for discrimination of the planted decision. A passing control does not prevent a later, mutant-specific import failure.

**Consequence:** R21-01’s missing-asset defect is repaired, but its broader requirement to distinguish harness failures from catches remains incompletely realized. The README and HC-1 description promise stronger classification than the runner implements.

**Retained-run limit:** the supplied run does **not** show this counterexample occurring. Its named catches cite real test methods, rather than `test_upms_hostcheck`. This finding therefore does not invalidate every recorded catch or establish that any current mutant survives. It falsifies the repaired classifier’s explicit guarantee.

**Bounded repair:** distinguish loader/import and assembly failures before scoring behavioral failures. Do not use the absence of an extracted name as evidence that a failure is infrastructural. Add a focused negative fixture for a module import failure represented by `_FailedTest`, alongside the passing control, genuine behavioral failure and matrix-only failure cases. Preserve classification of expected checker failures; simply treating every test exception as a harness error would also be wrong. Retain a new run against the revised bytes.

## Disposition of R21-01 to R21-04

“Closed” means closed for the identified defect within this static review, without runtime qualification.

| Prior finding | Package 1.22 disposition |
| --- | --- |
| **R21-01** | **Partially repaired; open through R22-01.** Both required test assets are copied, the unchanged control uses the same assembly and invocation, and matrix-only failure is rejected. Named import failures can still be scored as catches. |
| **R21-02** | **Closed.** Checker lines 674–677 catch exceptions at the individual decoding/validation boundary. `test_deeply_nested_message_rejected` supplies a 60,001-byte nested payload between distinct valid results and asserts preservation of both. |
| **R21-03** | **Closed for the identified grammar defects.** Priority uses `re.fullmatch(r"-?[0-9]+", r[4])`; mount rows require exactly three post-separator fields. The fixtures exercise repeated signs, extra mount fields and permitted pre-separator optional fields against reassuring baselines. |
| **R21-04** | **Closed.** The collectable-child fixture invokes a second real `run()` and asserts removal from `UNCOLLECTED`. The still-stopped-child fixture also invokes `run()`, asserts prompt return and preserves the outstanding duty. Direct helper calls occur only during that fixture’s final cleanup. |

These closures follow the operative parent:

D4 §16.1 requires:

> a malformed, over-long or over-full message is ignored and takes no check's place.

The broadened exception boundary preserves that rule for the identified decoder failure. It remains inside the bounded-message path, and the post-validation deadline check remains in place.

D4 §16.1 also requires:

> each row must have exactly its expected fields, with numbers where numbers belong

The revised priority and mount predicates repair the particular violations demonstrated in R21-03 without rejecting the optional fields before the mount separator.

For retained collection responsibility, D4 §16.1 requires retry:

> without waiting, at its next run.

The revised tests now exercise that production entry point. The retained mutant record attributes deletion of `collect_uncollected()` from `run()` to `test_reaper_start_failure_keeps_report`, consistent with the revised fixture’s assertion.

I found no new production-checker defect caused by these repairs within the authorized scope.

## Decisions

| Subject | Decision | Basis |
| --- | --- | --- |
| **D4 specification 0.22** | **PASS within this bounded specification review** | Its documentary edits are bindings only; §16.1 remains coherent. The identified production-checker violations are repaired. R22-01 concerns the evidence instrument, not a defective D4 contract. |
| **Evidence specification 1.20 as delivered with its realization** | **NO-PASS** | HC-1(a)’s explicit harness-failure distinction is not implemented correctly. Its stated requirement should be preserved and the runner repaired. |
| **Checker and its tests as the initial default of D4 §16.1** | **NO-PASS as the submitted acceptance package** | The inspected checker repairs and relevant fixtures close R21-02 to R21-04, but required mutation evidence still uses a classifier that violates HC-1(a). This is an evidence blocker, not a newly demonstrated production-checker failure. |
| **Profile 0.24** | **PROPOSED; Gate 0 NO-PASS retained** | Companion-reference edits confer no acceptance. The secondary-node, OpenBao and outstanding probe obligations remain as recorded. |

The D4 PASS is a specification-review decision within the requested repair scope. It grants no implementation acceptance or runtime qualification. Neither it nor the other decisions ratifies a candidate, changes D-143 or D-144, withdraws the ratification of D4 0.16 with evidence 1.14, or passes Gate 0.

## Retained evidence and coverage limits

The retained mutation record binds the submitted checker, tests, matrix and runner digests. It reports a passing unchanged control, **37 catches attributed to named test methods and one hang** (`reaping holds the report`). HC-1(a) expressly permits a hang to count as caught. Thus the brief’s statement that every mutant was caught by named tests is broader than the retained record, but this difference does not itself violate HC-1.

The retained record provides materially better discrimination evidence than package 1.21’s defective assembly. R22-01 identifies a remaining classifier path; it does not establish that this path contaminated the retained run. The record contains summaries rather than complete per-mutant unittest output, so I cannot independently inspect every underlying failure diagnostic.

Source inspection found **110 test methods**. Their reported passing execution remains the author’s result; I did not rerun it.

The retained host JSON names the current checker digest, Python `3.10.12` and timestamp `2026-11-06T18:51:48-0600`. It contains 14 findings, including five warnings and no unknowns. Its ordinary observations are consistent with profile §3.1. I did not independently establish that these bytes generated that output or verify the host observations. It exercises neither the import-failure counterexample nor the repaired adversarial boundaries.

The examined material boundary was host-observation parsing, bounded-message rejection, retry invocation, mutation-package assembly and failure classification. Materially unexamined areas include real uninterruptible kernel stalls, live storage topology, daemon integration, periodic scheduling, status and notice behavior, log routing and agent-facing exclusion. HC-1’s stronger syscall tracer and integrated daemon duties remain outside the standalone unit-test evidence.

No candidate code or experiment was executed during this review. The inspected lineage comprises the current repair, its documentary predecessors, the package 1.21 review, one retained mutation run and one retained host snapshot. The complete author development, selection and rerun history is unavailable; the 38 mutants are deliberate counterfactual variants, not a complete count of development trials. No scientific-result conclusion or D1/D2 reassessment was made.

This record is supplied for the user’s stated verbatim persistence. The reviewer wrote no artifact.

## Questions for the owner

1. Will the next repair demonstrate that a named unittest loader/import failure is classified as a harness failure, while genuine behavioral failures remain catches?
2. Will the replacement retained run preserve enough diagnostics to distinguish those failure classes against the newly bound bytes?
3. Should a fresh reviewer outside the Claude family inspect that bounded repair to reduce accumulated non-blind common-mode risk?

