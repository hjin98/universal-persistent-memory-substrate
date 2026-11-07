# UPMS Gate 0 Specification Package 1.35 Astra Review

**Model family:** OpenAI  
**Model:** Astra, `gpt-6-astra`, through Codex CLI  
**Date:** 7 November 2026  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`  
**Branch:** `upms-candidate-6-d1-formulation`  
**HEAD:** `a0a04485e261e5b24b6e1a990e31d0c9620b5ac4`

## File identities and review boundaries

The request’s own SHA-256 and all fourteen hashes in its §1 table matched `sha256sum` before substantive review. They matched again at completion. The branch and HEAD match the requested identity; HEAD was rechecked at completion.

Repository files reviewed, including partially read documents:

```text
a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb  AGENTS.md
d65032026645302ae81b1357107bc1b2b0f8635572cb30f666aa73c6b4262088  workplans/active/UPMS_Review_Request_Gate0_Specification_1_35.md
580c605314be33e70a76cc25e9867ba3fd8d8fda94f4385183d5c63652a58ba5  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_31.md
3ffe5004f62f2f0ec7ba030b7b44b3373befb63a7770651bab261839b5a60d64  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_31_Change_History.md
e428d53fee0bdfc84e09d7339dbae6ca2602f5c9af182ef8311581b853a907b8  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_33.md
e00463b4768811f0516ff8ff92b9f9cac9008c1c40b9e09fb0ecc292dd96e519  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_33_Change_History.md
a62fdc7f0be003ddc17ab9df691210faccd4ff2e62550103016ce8a8266e2fb4  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_37.md
145e2726f13751836229e7579635bd2e6777f579325deeaf9c76abbe7cc23289  tools/hostcheck/upms_hostcheck.py
ffdf632c18873c18c3f3823851b3c6342c9e031c7aadf5c0bc27fb3dc4fb9b46  tools/hostcheck/test_upms_hostcheck.py
ea6383996d82f63a8acf415412530c38f07f534bd0b5285d476c25ccc1a20e2b  tools/hostcheck/TEST_MATRIX.md
7f84fee5f2d604b548f881b5253fbb95fe5db0e07c752ec9f5518a069ba0ef4e  tools/hostcheck/mutants.py
2cd29d3d14cfd8594b22be4409c19a11017f5a54a0552f030e973800bd0473f3  tools/hostcheck/README.md
572f9c6e70b4bd6201fe74ce6051928fcb6831f2984bf8958bfc9b1e8fad349b  probes/gate0/results/hostcheck_mutants_2026-11-06.md
40be8870522ab133a8139dd6cdd78620bd4472f92fe3908166e6324d24bfc36f  probes/gate0/results/hostcheck_2026-11-06.json
bd3d5c6bc18174788ab33e7ce3612a25976550cc6fb453a8f4e84da5c91842b2  workplans/active/UPMS_Gate0_Specification_1_34_Astra_Review.md
e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e  workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md
```

Supplementary local files consulted, without UPMS acceptance authority:

```text
2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620  /home/samjin/.codex/skills/software-implementation/SKILL.md
37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba  /home/samjin/.codex/skills/software-implementation/references/specification-and-implementation.md
ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0  /home/samjin/.codex/skills/software-implementation/references/testing-and-validation.md
6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b  /home/samjin/.codex/memories/MEMORY.md
9fa2e873ba608253b6e3d2158e36baf02433a46e68071b76b5e961a7accec2d2  /usr/lib/python3.10/unittest/case.py
5297dd527101c24fb7665a64fc4770a108a3e410ca2a77f82b1285c3aad29c42  /usr/lib/python3.10/traceback.py
```

**Read:** the checker and mutant runner; README and matrix; the test-method inventory and selected test bodies, including fixture infrastructure, malformed-input and encryption tests, the package 1.34 repairs, client and backup checks, supervisor tests, read-only guards and entry-point tests; D4 §16.1 and surrounding resource context; evidence §1, §4.11 HC-1, §7, Appendix B’s status definition and C-16.1 rows; change-history dispositions and relevant replacement passages; profile status, host binding and outstanding Gate 0 obligations; the previous review and D-147; the diagnostic JSON; mutation-record provenance, classifier results, counts and selected detailed outcomes.

**Parts not read or not requalified:** unrelated D4 and evidence contracts; substantial portions of the remaining unit-test bodies, especially older hibernation, coredump and storage-topology fixtures; the change histories’ complete repeated inventories and byte-for-byte reconstruction claims; every detailed mutant outcome; accepted D1–D3 texts and ratification records; underlying feasibility-probe artifacts; live host settings and storage backing. Profile material outside this host-check decision was not independently requalified. Methodology and memory were used for review discipline, not current technical evidence.

Supplementary CPython 3.10.12 source excerpts were inspected through the browser, including `_Outcome.testPartExecutor`. Those upstream excerpts are not byte-bound package inputs: a separate shell download for hashing failed DNS resolution, so no upstream-file digest is asserted. The local Python files above were separately hashed; their complete contents were not read.

No checker, test, mutant or counterexample was executed. No file was created, edited, renamed or deleted. No writing Git command was run. All counterexample outcomes below are **static predictions**, not observed executions.

I am not blind to package 1.34. I am outside the Claude author family but share the OpenAI family with GPT-6.1 Sol, which implemented the checker and tests. `AGENTS.md` states:

> “Same-model-family review is not independent review.”

This record therefore does **not** satisfy the required independent review of those OpenAI-authored components.

## Serious Challenges

### SC35-EV-01 — A skip-handling stall outside the test body can be scored as a body hang

**Severity:** material evidence-classification defect.  
**Earliest owner:** evidence 1.33 §4.11, HC-1(a).  
**Realization:** `mutants.py`, `_body_run` at lines 211–225, timeout recording at lines 299–304, and the timeout branch of `classify` at lines 330–344.

HC-1(a) requires that:

> “the run stopped inside a behavioral test's body”

The runner establishes that the **last recorded phase entry** was `body`. It does not establish that execution remains inside that body. `_body_run` marks entry but records no phase exit when the method returns or raises.

**Concrete counterexample construction.**

Use the existing classifier-injection convention and its existing marked checker:

```python
variant = src + '\nUPMS_VARIANT = 1\n'
```

At the beginning of `test_zram_identified_by_number_not_name`, before any checker call, insert this documentary fixture:

```python
if hasattr(hc, "UPMS_VARIANT"):
    class SlowSkip(unittest.SkipTest):
        def __str__(self):
            time.sleep(600)
            return "fixture unavailable"
    raise SlowSkip()
```

This is a proposed negative control, not a reviewer modification.

**Static trajectory.**

1. Against the marked variant, the runner records the target test’s phase as `body`.
2. The method raises `SlowSkip` before calling the checker. `_body_run` tags and re-raises it, leaving the progress file’s last phase as `body`.
3. The test method has exited. In CPython 3.10.12, unittest’s `_Outcome.testPartExecutor` handles `SkipTest` by converting the exception to text before recording the skip. That conversion invokes `SlowSkip.__str__` and stalls in unittest’s skip handling. [CPython 3.10.12 `unittest.case`](https://raw.githubusercontent.com/python/cpython/v3.10.12/Lib/unittest/case.py).
4. The suite times out. `suite` takes the last progress record as `hung_at`, which still says `body`.
5. The isolated rerun against the marked variant repeats the same skip-handling stall and retains the identical progress record.
6. Against the unchanged checker, the injected condition is false. The original target body executes and completes.
7. The timeout branch of `classify` accepts these conditions and returns:

```text
caught (hung) by test_zram_identified_by_number_not_name
```

The actual stall occurs after the test method has raised a skip, during framework handling. Neither timed-out execution exercises the checker’s behavior.

**Why the latest repairs do not exclude it.**

The construction needs no persistent fixture state, changing host condition or fingerprint collision. Fresh directories do not repair a stale phase marker. The ordinary-failure fingerprint path is bypassed because neither run completes its outcome record.

The existing classifier checks cover stalls in setup and body, ordinary skips, and skipped subtests. They do not cover a stall during framework handling after body exit.

**Consequence and limit.**

The runner can score a non-body hang as a catch. This falsifies HC-1(a)’s phase-discrimination claim independently of the newly stated causal-invariance assumption.

It does **not** show that any retained catch was actually contaminated. In particular, it does not refute the recorded genuine reaping-hang trajectory.

**Bounded repair.**

Record departure from each test phase on every exit, including exceptional exits, before returning control to unittest. Preserve exception-origin tags separately from the current execution phase. Treat hangs during framework handling as harness failures. Add the skipped-body/slow-reason negative control and retain the genuine body-hang positive control.

No new host-emulation rule or D1–D3 change is needed.

## Other findings

### R35-01 — Malformed slave device identifiers can still produce encrypted-swap `OK`

**Severity:** material D4 conformance and coverage defect.  
**Owner:** realization of D4 0.31 §16.1, “Nothing assumed.”  
**Locations:** `upms_hostcheck.py`, `encryption_of`, lines 133–173; `check_swap`, lines 327–335.  
**Evidence gap:** HC-1(a), C-16.1-4a and C-16.1-4e; `test_slave_device_number_malformed_unknown`, lines 234–236.

D4 §16.1 requires:

> “the identifiers a result relies on (account and group numbers, device numbers) must be well formed.”

It also states:

> “`OK` means the safe state was established.”

For slave devices, `encryption_of` checks only that the source contains a colon:

```python
if not dev or ":" not in dev:
    results.append(UNKNOWN)
else:
    results.append(encryption_of(h, dev.strip(), seen))
```

Unlike `network_block`, it does not validate the slave identifier with `is_devkey`. The recursive entry also lacks that validation.

**Concrete counterexample construction.**

Using the supplied `FakeHost` conventions:

```python
self.blockdev("253:0", "dm-0", crypt=True)
self.blockdev("253:1", "dm-1", dm=True, slaves=["dm-0"])
self.put("/sys/class/block/dm-0/dev", "253:0/\n")
self.put(
    "/proc/swaps",
    self.SWAPS + "/dev/dm-1 partition 1024 0 -2\n",
)
```

The distinguishing malformed value is `253:0/`: it contains a colon but is not a device number.

**Static trajectory.**

1. `check_swap` resolves `/dev/dm-1` to the valid device number `253:1`.
2. `encryption_of` follows its `dm-0` slave.
3. The malformed slave value passes the colon-only condition.
4. Recursion constructs `/sys/dev/block/253:0/`. The trailing slash still resolves to the existing device directory.
5. Reading its `dm/uuid` finds the recognized crypt type and returns `ENCRYPTED`.
6. The parent is therefore classified `ENCRYPTED`, and `check_swap` returns `OK` with the summary that the swap is entirely on encrypted storage.

The required result is `UNKNOWN` because a relied-on identifier was malformed. The null-cipher residual does not disclose or authorize accepting malformed identifiers.

**Why the supplied test misses it.**

`test_slave_device_number_malformed_unknown` supplies only `"garbage\n"`, which contains no colon. It exercises rejection by the weak condition but cannot distinguish that condition from actual device-number validation. The matrix’s malformed-slave cell names this test and can remain green.

**Consequence and limit.**

This is a concrete violation of the package’s expressly tested malformed-input contract. It is not an observation that the pilot kernel emits malformed sysfs values, nor proof of actual plaintext exposure on the pilot. The defect is accepting an unestablished identifier as sufficient evidence for a safe result.

**Bounded repair.**

Validate each stripped slave device number before using it as a path, preferably at the recursive encryption owner’s entry so every caller receives the same rule. Reuse the existing device-number predicate. Add a malformed identifier that still resolves to an existing encrypted device—such as `253:0/`—and assert `UNKNOWN` through `check_swap`, alongside the valid encrypted positive case. Reconcile the matrix and mutation evidence.

This is a local D4 repair under D-147’s existing direction to report uncertainty. It requires neither a policy exception nor more host-software emulation.

## Disposition of package 1.34 findings

“Closed” here means the reported trajectory and its requested documentary or designed-evidence repair are addressed in the inspected package. It does not mean reviewer-executed qualification.

| Package 1.34 item | Disposition | Basis |
| --- | --- | --- |
| **SC34-EV-01 — state carried between reruns** | **Closed for the reported construction and causal overclaim** | `suite` calls `reset_outer` before every invocation and recreates the package. The marker in `CODEX_HOME` cannot survive that reset. The new classifier check targets the comment-only construction. HC-1 and README now describe differential evidence under explicit assumptions, not proof of causation. |
| **R34-01 — account lookup before supervision** | **Closed for the reported path** | `Host` uses the explicit argument or its environment’s absolute `HOME`, without `expanduser` or account lookup. Missing home produces dependent-search `UNKNOWN` findings while independent searches continue. The tests cover construction without account lookup and an entry point with `HOME` absent. |
| **R34-02 — missing matrix mappings** | **Closed** | The matrix now names `test_core_pattern_pipe_requires_first_character`, `test_coredump_dangling_dropin_unknown` and `test_virtual_disks_report_interface_only` in their existing rows. |
| **Stale request title** | **Closed** | The request title names package 1.35, D4 0.31, evidence 1.33 and profile 0.37. |

The package 1.34 findings are closed within those limits. That closure does not establish the broader correctness claim: SC35-EV-01 and R35-01 are distinct remaining defects.

The revised deadline boundary is explicit about interpreter startup, imports, argument parsing, source-digest reading and report output. I found no remaining account-discovery path in the inspected checker.

D-147’s null-cipher residual, systemd-coredump simplification and physical-backing limitation are not reopened. The inspected `dumps_kept` implementation still cannot return `"no"` for either recognized systemd-coredump path.

## Evidence assessment

The retained mutation record binds the current checker, tests, matrix and runner hashes. Static accounting gives:

| Item | Count |
| --- | ---: |
| Unit-test methods | 177 |
| Reported control test count | 177 |
| Classifier-success lines | 27 |
| Scored catch lines | 88 |

No result line beginning `SURVIVED`, `HARNESS` or `classifier WRONG` was found. These are author-retained outcomes, not reviewer-reproduced results. SC35-EV-01 limits the classifier’s general assurance; R35-01 demonstrates a malformed-input distinction its current fixture does not exercise.

The diagnostic JSON binds the reviewed checker and records Python 3.10.12 at `2026-11-07T22:53:48+0000`. Its eight warnings and zero unknowns agree with profile §3.1. It includes the physical-backing limitation. Its user crash handler is apport, so this snapshot does not exercise the systemd configuration branches. The snapshot is home-redacted and historical, not live host verification.

Evidence Appendix B correctly says:

> “**No status records execution**”

Its `covered` labels describe designed evidence. The standalone records do not establish daemon scheduling, nonblocking service startup, HC-1(c)’s syscall tracer, notices, restricted logging or exclusion of findings from agent-facing results. HC-1 explicitly distinguishes its future tracer from the weaker standalone guards.

Materiality was assessed against truthful confidentiality reporting and defensible evidence classification. One supplied package was reviewed. No executable variants or experiments were run; the two counterexamples are documentary constructions. Earlier development and variant-selection history was not reconstructed. The 88 mutants are the retained inventory, not a claim about the entire development search. No D1 or D2 acceptance conclusion is drawn.

## Decisions

| Object | Decision | Basis |
| --- | --- | --- |
| **D4 0.31 §16.1 with its selected initial default** | **NO-PASS** | R35-01 violates the coherent requirement to reject malformed relied-on device identifiers. The prose rule itself need not be weakened. |
| **Evidence 1.33 HC-1 and C-16.1 rows** | **NO-PASS** | SC35-EV-01 defeats the claimed body-hang discrimination; R35-01 exposes an insufficient malformed-slave fixture. |
| **Checker and its tests as §16.1’s initial default, including mutation evidence** | **NO-PASS** | The encryption traversal accepts a malformed identifier as safe evidence, and the runner can misclassify a framework stall as a body hang. |

The prohibition on execution is not the reason for these decisions. The reasons are the specific static trajectories above. Corrected candidates require new identities and affected evidence; this record does not authorize editing frozen artifacts.

`AGENTS.md` identifies D4 0.22/evidence 1.24 as the ratified pair. Their ratification records were not re-audited here. Current bytes at reused tool paths do not become ratified through repository presence or this review.

## Profile 0.37 and Gate 0

Profile 0.37 remains **PROPOSED, unaccepted and unratified**. Its opening status states:

> “It binds nothing until the product owner accepts it after independent review.”

Its host-check summary agrees with the supplied diagnostic snapshot. The owner’s intention to disable `/swapfile` remains an intention, not evidence of a completed change.

Gate 0 remains **not passed**. Profile §§3.5–3.6 and §6 retain the secondary-machine, site, endpoint and failure-domain bindings, OpenBao deployment, and dependent probes P-2, P-3, P-8 and P-10. The P-4 residuals and other operational-evidence obligations also remain. Their underlying evidence was not requalified here.

## Questions for the owner

1. Who will provide review of the repaired checker and tests from outside their OpenAI implementer family, as required by `AGENTS.md`?
2. Which secondary machine, site, endpoints and failure-domain arrangement will bind the outstanding profile obligations, and when will the OpenBao deployment and dependent evidence be supplied?

Neither new finding requires a policy exception. Their recommended repairs fit the existing D4 and evidence scope. Ratification and Gate 0 passage remain the owner’s decisions.

This is the complete review record intended for `workplans/active/UPMS_Gate0_Specification_1_35_Astra_Review.md`. The reviewer did not write that file.

