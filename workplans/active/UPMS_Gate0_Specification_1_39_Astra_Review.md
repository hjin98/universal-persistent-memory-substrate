# UPMS Gate 0 Specification Package 1.39 Astra Review

**Model family:** OpenAI  
**Model:** Astra, `gpt-6-astra`, through Codex CLI  
**Date:** 7 November 2026  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`  
**Branch:** `upms-candidate-6-d1-formulation`  
**HEAD:** `57954f27871ffd7a497f0d0a03544202eee5cda0`

## File identities and review boundaries

The request’s own hash and all fourteen hashes in its §1 table matched `sha256sum` before substantive review. They matched again at completion. Branch and HEAD matched the requested identity; HEAD was rechecked at completion.

Repository files reviewed, including partially read documents:

```text
e534f40fe1f1c9e40b75ddb07aa69e1655b91cd0f4d01897ff5651b71d88945f  workplans/active/UPMS_Review_Request_Gate0_Specification_1_39.md
a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb  AGENTS.md
7d3d0a20ab86bd8dea955f8181bfe6932dda146377769e646f5dd3ce461a7463  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_35.md
a856f29d1ddda45c3b02e59313b3be0345d5c3839ee990e6685d7d41d79da661  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_35_Change_History.md
2e1d92cec7f1a1a74044a96e88a1ee2fe409c57d5d770f782064ed4c65c300a8  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_37.md
7f89eb8c7c1606d60211b9aea6abf85bc3e154c5c3f2157d83585a57257bdb6d  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_37_Change_History.md
ecb18ead4f2c0453983ac0d027dc63e67617e998515438a75865df012b257807  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_41.md
d2261be4a2dc98bd6ea2d23c23e246a625f95a37feca5c85d5002bb41efea18c  tools/hostcheck/upms_hostcheck.py
dadd2cdd6731f0eb7107374551bc15086050f2147170b91a5bee409ddf0e24b5  tools/hostcheck/test_upms_hostcheck.py
478f65730ea37012e9884f8a8b98f7dfd91b2906cfb5e24060180c4ff20da8ab  tools/hostcheck/TEST_MATRIX.md
3c87ff047f625c52c78fdc1bd1b8f70e1d2f311a1a89a921df06bd5c3081e759  tools/hostcheck/mutants.py
b80264c2caf42adf9e122826b4e721976ab7c311a96ba2c55ce8a0c80c0bff43  tools/hostcheck/README.md
060f8eda84d26606a2d2edc10269a112c1ed5a0a92a374c6b260c5662f269124  probes/gate0/results/hostcheck_mutants_2026-11-06.md
7db30779dc3c4431cc9d827d38abe8f18e4401fecbe4277e4e9e600a867a58ce  probes/gate0/results/hostcheck_2026-11-06.json
e7cb2df3dd90f1f1f1720b8ff00d265e91d8a11bf3d405dd8636640e69793ccf  workplans/active/UPMS_Gate0_Specification_1_38_Astra_Review.md
e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e  workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md
11e70d25e5967ed76aaad8873f0eb5c87e657d505df5f20d38ed03ac16cc2502  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_34.md
```

Supplementary local files consulted, without UPMS acceptance authority:

```text
d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364  /home/samjin/.codex/skills/software-design/SKILL.md
2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620  /home/samjin/.codex/skills/software-implementation/SKILL.md
06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6  /home/samjin/.codex/skills/software-design/references/architecture-and-design.md
7a6261b72934ec7226dd2bc7f22436b07666466e0955fdd6eda05e8c1cc399a1  /home/samjin/.codex/skills/software-design/references/workflow-and-workplans.md
ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0  /home/samjin/.codex/skills/software-design/references/testing-and-validation.md
37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba  /home/samjin/.codex/skills/software-design/references/specification-and-implementation.md
d5733d9b057fa6cecebb9fd943b33347c3e4803e7525177542fd6d556dca57ef  /home/samjin/.codex/skills/software-design/references/language-profiles.md
d9ec69ca9d130e653643023167032c261537a71f0e944b95850f7ef6eb2beb2d  /home/samjin/.codex/skills/software-design/references/python-engineering.md
6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b  /home/samjin/.codex/memories/MEMORY.md
9fa2e873ba608253b6e3d2158e36baf02433a46e68071b76b5e961a7accec2d2  /usr/lib/python3.10/unittest/case.py
5297dd527101c24fb7665a64fc4770a108a3e410ca2a77f82b1285c3aad29c42  /usr/lib/python3.10/traceback.py
```

**Read:** the complete checker and mutant runner; README and matrix; the test inventory and selected bodies, particularly fixtures, numeric validation, administrators, collection, supervision, read-only guards and entry points; D4 §16.1 and its resource context; evidence §4.11 HC-1, §7, Appendix B’s status definition and C-16.1 rows; change-history dispositions and selected passages; profile 0.41; package 1.38’s review; D-147; diagnostic JSON; mutation-record provenance, classifier outcomes, counts and selected catch records. A textual comparison with D4 0.34 confirmed that differences are confined to the title, Kind paragraph and companion bindings.

**Parts not read or not requalified:** unrelated D4 and evidence contracts were not systematically reviewed; substantial portions of the older encryption, swap, hibernation, coredump and storage-topology test bodies were not read; the full evidence change-history reconstruction and every detailed mutant outcome were not audited. Accepted D1–D3 texts, ratification records, underlying feasibility-probe artifacts, live host configuration, physical storage and the proposed Python 3.12 deployment were not requalified. Supplementary methodology and Python sources were consulted selectively. Memory supplied review discipline, not current technical conclusions.

No checker, test, mutant or counterexample was executed. No file was created, edited, renamed or deleted. No writing Git command was run. The counterexample below is a **static construction**, not a reproduced result.

I am outside the Claude author family but share the OpenAI family with GPT-6.1 Sol, which implemented the checker and tests. `AGENTS.md`, “Authority and routing,” states:

> “Same-model-family review is not independent review.”

This record therefore does **not** supply the required independent review of those OpenAI-authored components.

## Serious Challenges

### SC39-EV-01 — A cleanup can re-raise a saved exception and be classified as a test-body failure

**Severity:** material evidence-method defect.  
**Earliest owner:** evidence 1.37 §4.11, HC-1(a).  
**Realization:** `mutants.py`, `from_body` at lines 187–194, `Result._rec` at lines 207–216, completion filtering at lines 232–235, and `classify` at lines 283–327.  
**Affected claim:** exclusion of cleanup failures from scored mutation catches.

HC-1(a) states:

> “a failure is placed from its own traceback, not from marks the runner keeps”

It defines placement as:

> “it is in a test's body only when its traceback runs through the test method and, inward of it, through no unittest machinery other than its assertion helpers”

and concludes:

> “so setup, teardown, cleanups (those the body runs included) and unittest's own handling of a test part's exception, at any nesting, are never the body”

That conclusion does not follow. An exception’s traceback can contain preserved frames from an earlier, already-handled raise. It is not necessarily the live call stack of the later failure.

#### Concrete counterexample

Use the runner’s existing marker-only variant convention:

```python
variant = src + '\nUPMS_VARIANT = 1\n'
```

At the beginning of `TestSwap.test_zram_identified_by_number_not_name`, place this **documentary classifier control**, retaining the original test body after it:

```python
try:
    raise OSError("deferred fixture cleanup fault")
except OSError as exc:
    def deferred_cleanup(saved=exc):
        if hasattr(hc, "UPMS_VARIANT"):
            raise saved
    self.addCleanup(deferred_cleanup)
```

The default argument retains the exception after Python clears the exception-handler variable. There is no explicit traceback manipulation, result-file fabrication, external state or timing dependency.

The checker’s behavior is unchanged by the marker. The original zram assertions pass under both checker versions. The injected exception is caught inside the body in both versions; only the later cleanup fails under the marked variant.

**Static trajectory:**

1. `_body_run` records the test as started.
2. The injected `OSError` is raised and caught. Its traceback retains the test-method frame at the initial `raise`.
3. The original checker assertions finish successfully. The method returns normally, and `_body_run` appends its ID to `completed`.
4. Unittest runs teardown and then `doCleanups`.
5. Under the marked variant, `deferred_cleanup` executes `raise saved`. Re-raising that exception retains its earlier traceback and adds the cleanup’s propagation frames.
6. Unittest records this as an error of the same test. The inspected Python 3.10 `TestCase.run`, `doCleanups`, `_callCleanup` and `_feedErrorsToResult` establish that dispatch.
7. `Result._rec` calls `traceback.extract_tb`. The relevant traceback order is:

```text
unittest testPartExecutor
→ unittest doCleanups
→ unittest _callCleanup
→ deferred_cleanup: raise saved
→ test_zram_identified_by_number_not_name: earlier raise OSError(...)
```

8. `from_body` finds the final, preserved test-method frame. It examines only `frames[k:]`. All cleanup machinery lies **before** that frame, so none is examined by its rejection predicate.
9. `_rec` consequently records `body=True`, `kind=ERROR`, `exception=OSError`. Its test-module path contains the cleanup’s re-raise line followed by the earlier body raise line.
10. The complete suite still runs 196 tests. There is no loader failure or timeout.
11. The isolated mutant rerun recreates the same exception and cleanup. The test ID, error kind, exception name, test-module path and empty subtest label match exactly.
12. Against the unchanged checker, the same body completes and the cleanup returns without raising. The ID remains in `base['completed']`.
13. `classify` therefore predicts:

```text
caught by test_zram_identified_by_number_not_name
```

The unhandled error occurred in cleanup **after the test body returned successfully**. Nevertheless, it is scored as a body catch.

The completion filtering does not prevent this: in the mutant runs it removes the previously completed ID using the already-incorrect `body=True` classification. The unchanged-checker comparison remains clean and satisfies the catch predicate.

#### Why the existing controls do not close it

The cleanup-subtest and cleanup-skip controls exercise tracebacks with disallowed unittest machinery inward of a currently executing test-method frame, or with no matching method frame. They do not exercise a cleanup that re-raises an exception carrying an **older** method frame.

The counterexample obeys the reset-directory assumptions and requires no changing host state. Its marker convention is already used by the runner’s classifier controls. It challenges **phase discrimination**, independently of HC-1’s explicit limitation that differential evidence is not proof of causation.

This is a newly identified defect in the retained traceback rule, not evidence that package 1.39 introduced that rule. The implementation follows the specified suffix test; the specified test is inadequate for its claimed exclusion.

#### Consequence and bounded repair

HC-1(a)’s categorical exclusion of cleanup failures is false. The supplied classifier checks are insufficient to establish that exclusion. This does **not** establish that any of the retained 95 mutant catches was actually contaminated.

A bounded repair should:

- Reject cleanup or teardown dispatch even when it lies outward of a preserved test-method frame. Merely finding a method frame and inspecting its inward suffix is insufficient.
- Treat ambiguous traceback provenance conservatively as a harness failure, rather than a catch.
- Add the deferred-exception cleanup construction as a negative classifier control; cover the corresponding teardown case.
- Preserve positive controls for genuine body assertions, checker exceptions, subtests and the two nonblocking-wait seam tests.
- Reconcile HC-1, README, classifier expectations and retained evidence against the revised bytes.

No new host emulation, D1/D2/D3 change or owner policy decision is needed.

## Disposition of package 1.38

| Finding or obligation | Disposition | Basis |
| --- | --- | --- |
| **SC38-EV-01: earlier checker stack used to score a later cleanup timeout** | **Closed by static inspection** | `classify` rejects `rc is None` before inspecting outcomes. Stack sampling and hang placement are removed. |
| **General exclusion of timeout catches** | **Closed in the inspected classifier** | Every timed-out full run is a harness failure; a timed-out rerun cannot support a catch. |
| **Detect blocking `waitpid` without scoring a hang** | **Addressed** | Two tests reject blocking options at the real `reap` and `collect_uncollected` seams. The retained record reports their recurring failures against the corresponding mutants and clean unchanged-checker comparisons. |
| **Evidence mechanism soundness after repair** | **Not established** | SC39-EV-01 defeats the remaining exclusion of non-body failures. |
| **Review outside the checker/test implementer family** | **Still outstanding in this package** | This OpenAI-family review cannot supply it. |
| **Profile and Gate 0 prerequisites** | **Remain open** | Profile 0.41 retains the outstanding bindings and evidence obligations. |

The specific SC38-EV-01 repair is sound. It should not be reopened merely because a different failure-placement defect remains.

### Alarm-guard assessment

`SupervisorTimeGuard` starts its timer before the superclass’s setup and restores it through cleanup. It therefore guards more than the checker call. Its message—

> “blocked: the report path waited past 10 s”

—alone does not establish that the report path consumed the time.

For the two blocking mutations, however, the new seam tests provide direct discrimination independently of that message:

- `test_reap_waits_nonblocking_on_report_thread` rejects a blocking option on the report thread while allowing blocking collection on the collector thread.
- `test_collect_uncollected_waits_nonblocking_on_report_thread` rejects a blocking retry.

The retained record reports these exact seam failures alongside alarm failures. I found no separate, demonstrated false catch caused specifically by the alarm guard in the inspected tests. The guard is a bounded test safeguard, not a general proof of causal attribution.

SC39-EV-01 requires neither the alarm nor a timeout.

## D4 §16.1 and D-147 assessment

No additional production-host false reassurance was established in the inspected checker paths. The checker’s hash is unchanged from package 1.38. D4 0.35’s substantive §16.1 text is unchanged from 0.34.

The inspected realization retains:

- The null-cipher residual on dm-crypt-dependent findings.
- Conservative systemd-coredump reporting without reconstructing its effective configuration.
- The distinction between a disk presented through a local interface and its unexamined physical backing.
- Explicit limitations on synchronization, backup, administrator and client-record searches.
- Separate-process supervision, bounded message validation and rejection of results whose acceptance finishes after the deadline.
- Numeric comparison of account, group and device identities.

D-147(c) states:

> “where an unprivileged reading cannot establish a safe state, the result is `UNKNOWN` or a stated residual, not a closer emulation of the host's software.”

The new challenge concerns the acceptance-evidence instrument, not an established production-host exposure or a reason to broaden host emulation.

## Evidence assessment and limits

Static counts agree with the supplied record:

| Item | Count |
| --- | ---: |
| Unit-test methods | 196 |
| Reported unchanged-control tests | 196 |
| Reported successful classifier checks | 31 |
| Reported mutant catches | 95 |

The retained record binds the reviewed checker, tests, matrix and runner. No `SURVIVED`, `HARNESS` or `classifier WRONG` outcome was found in it. These are author-retained results, not reviewer-executed results.

The diagnostic JSON records Python 3.10.12 at `2026-11-08T02:19:11+0000`, which is 7 November in America/Chicago. Its eight warnings and zero unknowns agree with profile §3.1. It is a home-redacted diagnostic snapshot, not current host verification or qualification of the proposed Python 3.12 deployment.

Evidence Appendix B explicitly states:

> “**No status records execution**”

The C-16.1 `covered` labels describe designed evidence. Standalone tests and the mutation record do not establish daemon startup and periodic scheduling, HC-1(c)’s syscall tracer, one-time notices, restricted logging or exclusion of findings from agent-facing results. HC-1 correctly distinguishes the future tracer from the weaker standalone guards.

Materiality was assessed against truthful confidentiality reporting and defensible acceptance evidence. One supplied package was reviewed, and one new documentary classifier counterexample is reported. No executable variants or experiments were run, and no subagents were used. The retained record contains 95 mutants and 31 classifier controls; earlier development and discarded-variant history were not reconstructed, so those counts are not the complete development search.

No D1 or D2 acceptance conclusion is drawn. No retention or projection behavior was changed.

## Decisions

| Object | Decision | Basis |
| --- | --- | --- |
| **D4 0.35, within the requested §16.1 scope** | **PASS** | Editorial revision of the previously passed contract; no new contradiction or production conformance defect established in this bounded review under D-147. |
| **Evidence 1.37, HC-1 and its dependent acceptance claims** | **NO-PASS** | SC39-EV-01 permits a completed body’s deferred cleanup error to be scored as a body catch. |
| **Checker and its tests as §16.1’s initial default, including required mutation evidence** | **NO-PASS for acceptance** | No new checker-code defect established, but the required acceptance-evidence mechanism remains unsound for non-body failures. Independent review outside the OpenAI implementer family also remains outstanding. |

The execution prohibition is not the technical reason for rejection. The specific static counterexample is.

`AGENTS.md` identifies D4 0.22 and evidence 1.24 as the ratified pair. Their ratification records were not re-audited here. This bounded D4 PASS does not promote any candidate, qualify integration, authorize implementation or pass Gate 0.

## Profile 0.41 and owner questions

Profile 0.41 remains **PROPOSED, unaccepted and unratified**. Its status states:

> “It binds nothing until the product owner accepts it after independent review.”

Gate 0 remains **not passed**. Profile §§3.5–3.6 and §6 retain the secondary-machine, site, endpoint and failure-domain bindings, OpenBao deployment, and dependent probes P-2, P-3, P-8 and P-10. P-4’s session-identity residuals and other operational-evidence obligations remain. The owner’s intention to disable `/swapfile` is still an intention, not evidence of a completed change.

Questions for the owner:

1. Who will provide review of the checker and tests from outside their OpenAI implementer family?
2. Which secondary machine, site, endpoints and failure domains will bind the outstanding profile obligations, and when will the OpenBao deployment and dependent evidence be supplied?

SC39-EV-01 has a recommended repair within the existing evidence-repair scope and needs no new host policy decision. Ratification and Gate 0 passage remain the owner’s decisions.

