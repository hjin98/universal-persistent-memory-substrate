# UPMS Gate 0 Specification Package 1.36 Astra Review

**Model family:** OpenAI  
**Model:** Astra, `gpt-6-astra`, through Codex CLI  
**Date:** 7 November 2026  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`  
**Branch:** `upms-candidate-6-d1-formulation`  
**HEAD:** `2a2a4b59298d9d51959a652d1c16385cf2094f00`

## File identities and review boundaries

The request’s own SHA-256 and all fourteen hashes in its §1 table matched `sha256sum` before substantive review. They matched again at completion. Branch and HEAD matched the requested identity; HEAD was rechecked at completion.

Repository files reviewed, including partially read documents:

```text
a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb  AGENTS.md
e52c07de551291ca2231ef18ac497ead7c1efe74f7650133a555e10d9459da51  workplans/active/UPMS_Review_Request_Gate0_Specification_1_36.md
0d9c003523a989ddbfe6119cf39be1e8805c1d31d5430caa7c9619c02958794b  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_32.md
8d900d9705e146b3d3d39dc7dac863e05774dcef36942d5335aa6ec5d50d9ea0  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_32_Change_History.md
15c227e630b10581b337fe917cb6f3ac4414b4b26af77237eb6ade474dbdd1ae  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_34.md
ecb93f28099ae93a2c3afdca9cdad52431290608968832bc0eb7a2eb513b5f54  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_34_Change_History.md
1a831785fdf6bc3efd0409089c217d6ffc3b8e7945c96aa610e72ac27f3ca18e  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_38.md
e58c71f64dab2a5a68d9978a9aaf9a9dbee360f0846ce93da504437ed3f374fa  tools/hostcheck/upms_hostcheck.py
121cfeb9e4f92d96ff452ffe0ad832b661b3a2210841f4ecf08fd6225609fac2  tools/hostcheck/test_upms_hostcheck.py
53bf6ab1d545a455f48fc1ebff4e74944f62c1e4057df9ebc1d37c01551b6ebf  tools/hostcheck/TEST_MATRIX.md
e287e5981c84f27837230381ebbe9932f5434384d65eceb3d731127573515ab4  tools/hostcheck/mutants.py
bb892d5f3af8c680d7bec82ac0de6dce687745a7faec3af57155c8e85dea6ecd  tools/hostcheck/README.md
0b34da6e6625e70f807763f1083620fda6a7c59e1f2cf53e9db8183300e6b171  probes/gate0/results/hostcheck_mutants_2026-11-06.md
0e23951d33af8c0fefba08ffbe5981e16370bb5b7a40c3493de85226071570c0  probes/gate0/results/hostcheck_2026-11-06.json
df97d43bfde0017971c122aa862e6b050b15fe253121c7c4bc9c889bfd1544a3  workplans/active/UPMS_Gate0_Specification_1_35_Astra_Review.md
e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e  workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md
```

Supplementary local files consulted, without UPMS acceptance authority:

```text
d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364  /home/samjin/.codex/skills/software-design/SKILL.md
2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620  /home/samjin/.codex/skills/software-implementation/SKILL.md
37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba  /home/samjin/.codex/skills/software-design/references/specification-and-implementation.md
ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0  /home/samjin/.codex/skills/software-design/references/testing-and-validation.md
7a6261b72934ec7226dd2bc7f22436b07666466e0955fdd6eda05e8c1cc399a1  /home/samjin/.codex/skills/software-design/references/workflow-and-workplans.md
d5733d9b057fa6cecebb9fd943b33347c3e4803e7525177542fd6d556dca57ef  /home/samjin/.codex/skills/software-implementation/references/language-profiles.md
d9ec69ca9d130e653643023167032c261537a71f0e944b95850f7ef6eb2beb2d  /home/samjin/.codex/skills/software-implementation/references/python-engineering.md
6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b  /home/samjin/.codex/memories/MEMORY.md
9fa2e873ba608253b6e3d2158e36baf02433a46e68071b76b5e961a7accec2d2  /usr/lib/python3.10/unittest/case.py
```

**Read:** the checker and mutant runner; README and matrix; test-method inventory and selected bodies covering fixture infrastructure, malformed inputs, encryption, home discovery, clients, backups, administrators, supervision, read-only guards and entry points; D4 §16.1 and surrounding resource context; evidence HC-1, §7, Appendix B’s status definition and C-16.1 rows; change-history dispositions and selected replacement passages; profile status, host binding and outstanding deployment obligations; the previous review and D-147; diagnostic JSON; mutation-record provenance, classifier outcomes, counts and selected catch records.

**Parts not read or not requalified:** unrelated D4 and evidence contracts; substantial portions of the older swap, hibernation, coredump and storage-topology test bodies; complete repeated change-history inventories and byte-for-byte reconstruction claims; every detailed mutant outcome; accepted D1–D3 texts and ratification records; underlying feasibility-probe artifacts; live host configuration and physical storage. Supplementary methodology and Python sources were consulted selectively. Memory supplied review discipline, not current technical conclusions.

The official Python 3.10 documentation for `str.isdigit()` was also consulted. It is an external reference, not a hash-bound package file; no downloaded-file digest is asserted.

No checker, test, mutant or counterexample was executed. No file was created, edited, renamed or deleted. No writing Git command was run. All counterexample outcomes below are **static predictions**.

I am not blind to package 1.35. I am outside the Claude author family but share the OpenAI family with GPT-6.1 Sol, which implemented the checker and tests. `AGENTS.md` states:

> “Same-model-family review is not independent review.”

This record therefore does **not** satisfy the required independent review of those OpenAI-authored components.

## Serious Challenges

### SC36-EV-01 — Cleanup exception handling can still be scored as a body hang

**Severity:** material evidence-classification defect.  
**Earliest owner:** evidence 1.34 §4.11, HC-1(a).  
**Realization:** `mutants.py`, `_cleanup_run`, lines 207–215; timeout recording, lines 313–319; `classify`, timeout branch beginning at line 344.

HC-1(a) states:

> “a stall in unittest's own handling after a phase, such as reporting a skip, is in no test phase”

It also requires:

> “a cleanup is its own phase even when the body runs it”

The repair records top-level body exit correctly. Cleanup exit uses a different rule:

```python
before = CUR.get(id(self), 'unknown'); _mark(self, 'cleanup')
try:
    return _cleanup(self, *a, **k)
finally:
    _mark(self, before)
```

When the body calls `doCleanups()`, `before` is `body`. The runner restores that marker **before unittest finishes handling an exception raised by the cleanup**.

**Concrete counterexample construction.**

Use the runner’s existing marked-variant convention:

```python
variant = src + '\nUPMS_VARIANT = 1\n'
```

At the start of `test_zram_identified_by_number_not_name`, before its checker calls, insert this documentary negative control:

```python
if hasattr(hc, "UPMS_VARIANT"):
    class SlowSkip(unittest.SkipTest):
        def __str__(self):
            time.sleep(600)
            return "cleanup unavailable"

    def cleanup():
        raise SlowSkip()

    self.addCleanup(cleanup)
    self.doCleanups()
```

This is a proposed fixture, not a reviewer modification.

**Static trajectory.**

1. The runner enters the test method and records `body`.
2. `doCleanups()` invokes the registered callback through `_callCleanup`; the runner records `cleanup`.
3. The callback raises `SlowSkip`. The exception is tagged `cleanup`.
4. `_cleanup_run` restores the previous progress marker, `body`, while unwinding.
5. Unittest’s `doCleanups()` handles the exception through `_Outcome.testPartExecutor`. The inspected local source surrounds `_callCleanup` with that context manager at lines 627–631; its `SkipTest` handler calls `str(e)` at lines 62–64.
6. `SlowSkip.__str__` stalls in that exception handling. The cleanup callback has exited, and the test method has not resumed after `doCleanups()`. Nevertheless, the last progress record says `body`.
7. The full run times out. The isolated mutant rerun repeats the same timeout with the same test ID and `body` marker.
8. Against the unchanged checker, the conditional is false and the original test body completes.
9. The timeout classifier therefore returns:

```text
caught (hung) by test_zram_identified_by_number_not_name
```

The timeout path does not consult the exception’s `cleanup` tag.

**Why the supplied controls miss it.**

The new `slow_skip` control at line 448 raises directly from the test body, whose wrapper now records `framework` on exit. The existing `early_cleanup_subtest` control at line 435 exercises an ordinary subtest failure during a body-invoked cleanup. Neither combines a body-invoked cleanup with a stall in unittest’s subsequent exception handling.

Fresh directories, unchanged host conditions and failure fingerprints do not repair the phase error. This finding does not challenge the documented limits on causal attribution; it violates the separate phase-discrimination promise.

**Consequence and limit.**

The reported package 1.35 trajectory is repaired, but its claimed general closure is incomplete. A framework stall after cleanup exit can still count as a behavioral catch. This does **not** establish contamination of any retained mutant result.

**Bounded repair.**

Keep cleanup execution and its framework exception handling outside `body` until the complete `doCleanups()` operation returns to its caller. Restore the enclosing phase at that boundary, rather than at callback exit. Reconcile phase ownership across nested lifecycle operations instead of adding another exception-specific workaround.

Add the construction above as a harness-failure control. Retain both the genuine body-hang control and a positive control showing that a genuine body hang **after a normally completed cleanup** is still recognized. Reconcile HC-1, README and retained mutation evidence.

No D1–D3 change or host-software emulation is needed.

## Other findings

### R36-01 — Unicode digit predicates accept malformed numeric fields and device identifiers

**Severity:** material D4 conformance and coverage defect.  
**Owner:** realization of D4 0.32 §16.1, “Nothing assumed.”  
**Locations:** `upms_hostcheck.py`, `is_devkey`, lines 117–119; swap-row validation, line 303; account-table validation, lines 698–705.  
**Evidence affected:** HC-1(a), C-16.1-4a and C-16.1-4e.

D4 §16.1 requires:

> “a value not in its expected form (an empty or malformed file), or a result that cannot be established, is `UNKNOWN`, never `OK`.”

It also requires:

> “the identifiers a result relies on (account and group numbers, device numbers) must be well formed.”

The relevant predicates use `str.isdigit()`. That method accepts compatibility superscript digits, including characters that cannot form ordinary base-10 integer strings. It is broader than the decimal field syntax being checked. [Python 3.10 documentation, `str.isdigit()`](https://docs.python.org/3.10/library/stdtypes.html#str.isdigit).

**Counterexample A: malformed swap size receives `OK`.**

Using the supplied fixture conventions:

```python
self.blockdev("253:0", "dm-0", crypt=True)
self.put(
    "/proc/swaps",
    self.SWAPS + "/dev/dm-0 partition \u00b2 0 -2\n",
)
```

The size field is U+00B2, SUPERSCRIPT TWO, rather than a decimal integer field.

Static trajectory:

1. The header and five-field row shape pass.
2. `r[2].isdigit()` accepts the superscript character; the used and priority fields also pass.
3. No conversion or narrower numeric validation follows.
4. The valid device resolves to the recognized encrypted mapping.
5. `check_swap` returns `OK`, although the table contains a malformed numeric field and should have been rejected whole.

This construction requires no malformed device path.

**Counterexample B: the new encryption guard accepts a malformed device key.**

The new entry guard is only as strong as `is_devkey`. The string `"253:\u00b2"` passes its two-component `isdigit()` test.

Extend the existing malformed-slave test using its own convention: make a fake sysfs link named `253:²` point to the valid encrypted `253:0` device, and put `"253:\u00b2\n"` in the slave’s `dev` file. Both the slave guard and recursive entry guard accept it; traversal reaches the crypt UUID and can return `ENCRYPTED`, leading to swap `OK`.

The existing test already creates resolving aliases for malformed keys. This adds the missing distinction between Unicode digit characters and the expected device-number syntax.

**Coverage gap.**

`test_slave_device_number_malformed_unknown` covers punctuation, extra components and letters, but not this predicate boundary. `test_malformed_rows_beside_reassuring_inputs` covers words, extra fields and bad signs, but not superscript numeric fields. The new mutant removes the entry guard; it does not distinguish a correct guard from the present overly permissive one.

The same predicate is used for local account identifiers. This is a shared validation issue, not a request for additional host emulation.

**Consequence and limit.**

These are false-safe and malformed-input conformance counterexamples within the expressly required fixture envelope. They are not evidence that the pilot kernel emits superscript numeric fields or that plaintext exposure occurred.

D-147’s null-cipher and physical-backing residuals do not cover accepting malformed numeric syntax.

**Bounded repair.**

Validate these system numeric fields with their expected ASCII decimal syntax, preserving the separately permitted sign for swap priority. Apply that rule consistently to device-key components, swap numeric fields and account identifiers, and inspect the remaining numeric predicates for the same mismatch.

Add discriminating malformed-field cases beside otherwise reassuring inputs, preserving valid positive cases and whole-table rejection. Update the matrix and mutation evidence. The D4 requirement itself need not be weakened.

## Disposition of package 1.35 findings

“Addressed” below means statically addressed in the inspected bytes, not reviewer-executed qualification.

| Package 1.35 finding | Disposition | Basis |
| --- | --- | --- |
| **SC35-EV-01** | **Original construction addressed; general closure incomplete** | `_body_run` now records `framework` in `finally`, and the retained classifier output reports the direct slow-skip case as a harness failure. SC36-EV-01 shows that cleanup restoration leaves the same class of misclassification reachable through `doCleanups()`. |
| **R35-01** | **Reported malformed strings addressed; validation completeness incomplete** | Entry and slave guards reject the reported slash, whitespace, extra-colon and letter cases. Tests exercise resolving malformed aliases and retain a valid encrypted positive case. R36-01 shows that the shared predicate still accepts malformed numeric identifiers, and that related table validation can return `OK`. |

The package therefore does not establish that both findings are closed in their full claimed scope.

No regression was identified in the inspected D-147 null-cipher disclosure, conservative systemd-coredump reporting, or physical-backing limitation. In particular, `dumps_kept` cannot return `"no"` for either recognized systemd-coredump path. These scoped policies are not reopened by this review.

## Evidence assessment

The retained mutation record binds the reviewed checker, tests, matrix and runner hashes. Static accounting gives:

| Item | Count |
| --- | ---: |
| Unit-test methods | 178 |
| Reported control test count | 178 |
| Classifier-success lines | 28 |
| Scored catch lines | 89 |

No result line beginning `SURVIVED`, `HARNESS` or `classifier WRONG` was found. These are author-retained outcomes, not reviewer-reproduced results.

The new malformed-key mutant is reported caught by `test_malformed_key_unknown`. That supports rejection of its particular slash construction; it does not establish the numeric predicate’s completeness. The retained direct slow-skip result likewise supports the repaired top-level exit path, not every nested phase transition.

The diagnostic JSON binds the reviewed checker and records Python 3.10.12 at `2026-11-07T23:45:55+0000`. Its eight warnings and zero unknowns agree with profile §3.1. It reports the physical-backing limitation. Its active user crash handler is apport, so this snapshot does not exercise systemd-coredump configuration handling. It is a historical, home-redacted snapshot, not live host verification.

Evidence Appendix B states:

> “**No status records execution**”

Its `covered` labels describe designed evidence. The standalone records do not establish daemon scheduling, nonblocking service startup, HC-1(c)’s syscall tracer, notices, restricted logging or exclusion of findings from agent-facing results. HC-1 distinguishes the future tracer from the weaker standalone guards.

Materiality was assessed against truthful confidentiality reporting and defensible evidence classification. One supplied package was reviewed. No executable variants or experiments were run; the constructions above are documentary. The retained inventory comprises 89 mutants and 28 classifier checks. Earlier development, discarded variants and selection history were not reconstructed, so those counts are not the total development search. No D1 or D2 acceptance conclusion is drawn.

## Decisions

| Object | Decision | Basis |
| --- | --- | --- |
| **D4 0.32 §16.1 with its selected initial default** | **NO-PASS** | R36-01 violates the coherent malformed-input and identifier-validation requirements. No weakening of those prose requirements is recommended. |
| **Evidence 1.34 HC-1 and C-16.1 rows** | **NO-PASS** | SC36-EV-01 defeats the claimed phase discrimination; R36-01 exposes a missing discriminating numeric-validation case. |
| **Checker and its tests as §16.1’s initial default, including mutation evidence** | **NO-PASS** | Malformed numeric input can receive `OK`, and the runner can score cleanup exception handling as a body hang. |

The prohibition on execution is not the reason for these decisions. The specific static trajectories are.

`AGENTS.md` identifies D4 0.22/evidence 1.24 as the ratified pair. Their ratification records were not re-audited here. Current tool bytes do not become ratified through repository presence or this review. Corrected candidates require new identities and affected evidence; this record authorizes no edits to frozen artifacts.

## Profile 0.38 and Gate 0

Profile 0.38 remains **PROPOSED, unaccepted and unratified**. Its opening status states:

> “It binds nothing until the product owner accepts it after independent review.”

Its host-check summary agrees with the supplied diagnostic snapshot. The owner’s intention to disable `/swapfile` remains an intention, not evidence of a completed change.

Gate 0 remains **not passed**. Profile §§3.5–3.6 and §6 retain the secondary-machine, site, endpoint and failure-domain bindings, OpenBao deployment, and dependent probes P-2, P-3, P-8 and P-10. The P-4 residuals and other operational-evidence obligations remain. Their underlying artifacts were not requalified here.

## Questions for the owner

1. Who will provide review of the repaired checker and tests from outside their OpenAI implementer family, as required by `AGENTS.md`?
2. Which secondary machine, site, endpoints and failure domains will bind the outstanding profile obligations, and when will the OpenBao deployment and dependent evidence be supplied?

Neither technical finding requires a new policy decision: the recommended repairs fit the existing D4 and evidence scope. Ratification and Gate 0 passage remain the owner’s decisions.

This is the complete review record intended for `workplans/active/UPMS_Gate0_Specification_1_36_Astra_Review.md`. The reviewer did not write that file.

