# UPMS Gate 0 Specification Package 1.34 Astra Review

**Model family:** OpenAI  
**Model:** Astra, `gpt-6-astra`, through Codex CLI  
**Date:** 7 November 2026  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`  
**Branch:** `upms-candidate-6-d1-formulation`  
**HEAD, verified at entry and completion:** `b10c0d77e6b8d0693d576796ac25677cfb3d5068`

## File identities and review boundaries

The request’s own hash and all fourteen hashes in its §1 table matched `sha256sum` before substantive review. They matched again at completion. The branch and HEAD match the requested identity.

Repository files reviewed, including partially read documents:

```text
d8d35fb9e40a2dc635284b15a9b90a79864f2f07629196cb8351881a789da0ad  workplans/active/UPMS_Review_Request_Gate0_Specification_1_34.md
a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb  AGENTS.md
86346b8c44a04f063a56643cb947278142356fcfa9493b26280170183760b929  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_30.md
f712f5e24b4e7826bd90b3ff25dad740ff74a9acbbf443c09cfc46aeb63dedbb  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_30_Change_History.md
e2dc23f9d8bc053dfbd1c07bec80eeeb3d3a3d5e7b5e0509f3d9b3d8f9995682  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_32.md
7bc0eef14b3e1bc353ffc098b9e175aa4d6bd6ccbf1f0849e0af26f2643e729a  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_32_Change_History.md
b8039ba2305b063f455d2ba38091fc7854d8a6c5daed66334c5b462b74f636de  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_36.md
b748a45a5646247e899877c1b95f5010d5bff95bc0d6bbf11c51df6d33a4a8fa  tools/hostcheck/upms_hostcheck.py
e79c6d32f991c193b2aca847bc45a2c37a0f615e49eb776b8e1aa3097490c061  tools/hostcheck/test_upms_hostcheck.py
5a18b9998d953a98b3e9857e41d29d056036ca3643f9e04cfb0c2e7face0b22a  tools/hostcheck/TEST_MATRIX.md
905e2ca459156b9e7ae2bfeb12b3c16905b11082ad550a4467e8c69fe40e5480  tools/hostcheck/mutants.py
ff6c2acbe9311479a721166875a8cbb6184dd8893ca79cf56e4aaaa3b9fcf19b  tools/hostcheck/README.md
5bec00e7856d4b2aa025dffda0df53e4730a987e7c863955374c52d9f621c162  probes/gate0/results/hostcheck_mutants_2026-11-06.md
527a4e9d5153ca26d15298db559f69009343790a2ef5d2343a8525bbe87180b9  probes/gate0/results/hostcheck_2026-11-06.json
6700241fc1b335169fd965adbf408f306af3005ed1841f06995e63d22fa9808e  workplans/active/UPMS_Gate0_Specification_1_33_Astra_Review.md
e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e  workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md
```

Methodology and memory files consulted, without UPMS acceptance authority:

```text
2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620  /home/samjin/.codex/skills/software-implementation/SKILL.md
37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba  /home/samjin/.codex/skills/software-implementation/references/specification-and-implementation.md
ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0  /home/samjin/.codex/skills/software-implementation/references/testing-and-validation.md
6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b  /home/samjin/.codex/memories/MEMORY.md
```

**Read:** the complete checker, unit tests, mutant runner, matrix and README; D4 §16.1 and surrounding context; evidence §1, §4.11 HC-1, §7, Appendix B’s status definition and C-16.1 rows; change-history dispositions and relevant replacement passages; profile status, host binding and outstanding obligations; the package 1.33 review; D-147; the diagnostic JSON; mutation-record provenance, classifier dispositions, counts and selected full-run/rerun records.

**Parts not read or not requalified:** unrelated D4 and evidence contracts; the change histories’ complete repeated inventories and byte-for-byte reconstruction claims; every detailed mutation outcome; accepted D1, D2, D3 and ratification records; underlying feasibility-probe artifacts; actual host settings, NSS configuration or storage backing. Profile material outside the host-check decision was contextual, not independently requalified. Memory supplied review discipline only, not current technical evidence.

Supplementary source excerpts were inspected from CPython 3.10.12 and the glibc 2.35 manual. These browser-fetched excerpts are not hash-verified repository inputs. Relevant sources are linked below.

No checker, test, mutant or counterexample was executed. No file was created, edited, renamed or deleted. No writing Git command was run. Counterexample outcomes below are **static predictions**, not observed executions.

I am not blind to the preceding review. I am outside the Claude author family but share the OpenAI family with GPT-6.1 Sol, which implemented the checker and tests. `AGENTS.md` states: “Same-model-family review is not independent review.” This record therefore does **not** satisfy the required independent review of those OpenAI-authored components.

## Serious Challenges

### SC34-EV-01 — Matching rerun failures does not establish that the mutation was the only causal difference

**Severity:** material evidence-attribution defect.  
**Earliest owner:** evidence 1.32 §4.11, HC-1(a).  
**Realization:** `tools/hostcheck/mutants.py`, lines 131–138, 247–260 and 331–347.

HC-1(a) concludes:

> “so that the mutation, the only difference between those two runs, is what causes it”

The runner repeats that causal claim in `classify`. It establishes matching failure fingerprints and a subsequent successful baseline body. It does not establish equal fixture state between those runs.

**Concrete counterexample construction.**

Use the existing classifier-injection pattern, targeting `test_zram_identified_by_number_not_name`. Insert the following at the beginning of that test body, before any checker call:

```python
marker = os.path.join(os.environ["CODEX_HOME"], "classifier-transient")
if os.environ.get("UPMS_FAULT_ONCE"):
    with open(marker, "w") as stream:
        stream.write("armed")
    fault = True
else:
    fault = os.path.exists(marker)
    if fault:
        os.unlink(marker)
if fault:
    raise OSError("simulated fixture unavailable")
```

This is a documentary fixture, not a file change made by this reviewer.

Take the candidate checker as the unchanged source with one harmless trailing comment appended. The comment introduces no behavioral defect. Run the initial injected suite with `UPMS_FAULT_ONCE=1`, using the existing classifier arrangement. The prior control can pass with the marker absent and the arming variable unset.

**Static trajectory.**

1. The initial suite creates the marker and raises the fixture exception. The target test never reaches the checker.
2. The complete suite retains its test count. The exception is recorded in the body, with a nonempty test-module call path.
3. `classify` reruns the failing test against the candidate first.
4. `suite` recreates `M/w`, but does not recreate the `OUTER["CODEX_HOME"]` directory. The marker survives there.
5. The candidate rerun finds and removes the marker, then raises at exactly the same source line. Test ID, kind, exception, complete test-module call path and subtest all match.
6. The unchanged-checker rerun runs second. The marker is now absent, so the original behavioral test executes and completes successfully.
7. Every condition in `caused` at line 344 is satisfied. The runner reports `caught by test_zram_identified_by_number_not_name`.

The failure was caused by fixture state changing across sequential invocations. Neither failing execution called the checker. The candidate’s only change was a comment.

This construction uses the runner’s existing persistent outer directories and fault-injection convention. It does not depend on fingerprint collisions, line-number ambiguity, nondeterministic scheduling or a forged outcome record. Using exactly `src` instead of the commented source would also satisfy the classifier; merely rejecting identical source bytes would not repair the commented-source case.

**Consequence.**

The classifier can score a failure not caused by the mutation as a catch. The new fingerprint repairs the specific shared-helper collision, but fingerprint equality is not fixture-state equivalence or causal isolation.

This does **not** demonstrate contamination of any of the retained 83 catches. It falsifies the general attribution guarantee those catches are said to satisfy.

**Bounded repair.**

Separate the observed differential result from its causal assumptions:

- Require a declared, reproducible fixture state for each comparison and reset all test-owned shared state before both reruns.
- Add this stateful, behavior-preserving negative control to the classifier checks.
- Treat comparisons with uncontrolled fixture or environmental differences as inconclusive.
- Reword HC-1, the runner and README so matching reruns are described as differential evidence under stated invariance assumptions, rather than proof that the mutation was the only difference.

More fingerprint fields or a fixed number of additional sequential reruns cannot establish environmental invariance. The repair belongs to the evidence method and its realization, not D1–D3.

## Other findings

### R34-01 — Home-directory discovery can block before the supervised deadline exists

**Severity:** high for the advertised nonblocking report behavior.  
**Owner:** D4 realization of §16.1, “Never blocking.”  
**Locations:** `upms_hostcheck.py`, lines 48–53, 816–827 and 895–907.  
**Evidence gap:** HC-1(d); C-16.1-3b; entry-point fixtures.

D4 §16.1 states:

> “The deadline bounds the **report**, not the check process's exit.”

The standalone entry point constructs `Host(...)` before calling `run`. `Host.__init__` evaluates:

```python
self.home = home if home is not None else os.path.expanduser("~")
```

The deadline and child process are created later, inside `run`.

**Counterexample trajectory.**

1. Invoke the standalone checker with `HOME` unset and no explicit `home` argument, as its entry point does.
2. In CPython 3.10.12, `expanduser("~")` then calls `pwd.getpwuid(os.getuid())`. The `pwd` implementation calls the platform account-lookup function. [CPython `expanduser`](https://raw.githubusercontent.com/python/cpython/v3.10.12/Lib/posixpath.py), [CPython `pwd.getpwuid`](https://raw.githubusercontent.com/python/cpython/v3.10.12/Modules/pwdmodule.c).
3. Configure the account lookup to consult an unavailable or stalled NSS service. The glibc NSS mechanism permits configurable services for the `passwd` database, including network services. The stalled-service condition here is a counterexample assumption, not an observation about the pilot. [glibc NSS configuration](https://raw.githubusercontent.com/bminor/glibc/release/2.35/master/manual/nss.texi).
4. The supervisor remains inside `Host.__init__`. It has established neither the deadline nor the check process.
5. No timeout-driven `UNKNOWN` report is produced while the lookup remains blocked.

This is host discovery needed by the client-record and backup checks. Moving it before `run` does not make it independent of the check.

**Why the supplied tests miss it.**

`FakeHost.setUp` supplies `home=self.home`. `TestEntryPoint.test_entry_point_writes_nothing` explicitly supplies `HOME` in its subprocess environment. `TestCommandLine.run_main` also supplies `HOME`. The stalled-file and stopped-child tests begin after a `Host` already exists.

**Consequence and limit.**

The standalone default can lose the report before its supervision mechanism starts. This does not demonstrate that an implemented `upmsd` blocks service: daemon integration was not supplied or exercised here. It does show that the selected standalone realization does not provide the claimed report behavior across its supported invocation path.

**Bounded repair.**

Avoid account-service discovery in the supervisor. Use an already supplied home path, or make an unavailable home an explicit `UNKNOWN` for the dependent searches; alternatively, perform necessary discovery inside the supervised child. Add an entry-point fixture with `HOME` absent and account lookup stalled.

The nonblocking contract is coherent. This is an implementation and coverage defect; it does not require expanding host emulation or weakening D-147.

### R34-02 — The source-and-form matrix omits the new repair fixtures

**Severity:** low; traceability defect, not an additional runtime counterexample.  
**Locations:** `TEST_MATRIX.md`, core-pattern, coredump-source and data-device rows; `test_upms_hostcheck.py`, lines 719–726, 764–776 and 956–969.

The matrix does not name:

- `test_core_pattern_pipe_requires_first_character`
- `test_coredump_dangling_dropin_unknown`
- `test_virtual_disks_report_interface_only`

These tests exist and exercise the new repairs. HC-1(a) describes fixtures as mapped “source by source and form by form,” and R33-01 explicitly requested a matrix update.

`TestMatrix` checks only that cited names exist. It cannot detect an omitted test or newly required form, so it can remain green with this omission.

**Bounded repair:** add these fixtures to their existing matrix rows. No new test framework is needed. This does not reopen the repaired runtime trajectories.

### Editorial note — The request’s title is stale

The hash-verified request still begins with a title naming package 1.32, evidence 1.30 and profile 0.34. Its operative brief and §1 table identify the intended package correctly. This did not prevent review. Correct the title in a future request revision rather than editing this frozen request.

## Disposition of package 1.33 findings

“Closed” below means the reported counterexample is repaired in the inspected contract, implementation and designed evidence. It does not mean independently executed qualification.

| Finding | Disposition | Basis |
| --- | --- | --- |
| **SC33-D4-01 — virtual interface mistaken for physical locality** | **Closed for the reported claim** | D4 §16.1 now requires `INFO`, never `OK`, with physical backing unexamined. `check_data_dir`, lines 591–593, emits that limitation. Revised local-device tests and the new virtual-device test assert it. |
| **SC33-EV-01 — shared assertion helper conflates failures** | **Closed for the reported collision and overclaim about fingerprint identity** | `_rec` retains every test-module frame; the new classifier fixture distinguishes the two caller paths. HC-1, README and runner explicitly state that failures sharing one fingerprint are not distinguished. Retained outcomes now show paths and subtests. SC34-EV-01 is a separate causal-isolation defect. |
| **R33-01 — stripping a file pattern creates a discarding pipe** | **Behavioral defect closed; matrix follow-up outstanding** | `rstrip("\n")` preserves the leading space or tab before the pipe decision. The new test requires `WARN` for both and preserves genuine pipe positives. See R34-02 for the omitted mapping. |
| **R33-02 — enumerated dangling drop-in treated as absent** | **Behavioral defect closed** | `coredump_texts` retains whether a path was enumerated and treats an enumerated `ABSENT` as unreadable. The dangling-link fixture requires `UNKNOWN`. Its matrix mapping is also omitted. |

The four reported falsifying trajectories are repaired. An unqualified assertion that every follow-up obligation is complete overlooks the matrix omission. Neither interpretation of that closure claim removes the new blockers.

The systemd simplification remains sound within its stated purpose: for either recognized systemd-coredump path, `dumps_kept` returns `"yes"`, `UNKNOWN` or `UNREADABLE`, never `"no"`. The reviewed changes preserve that structural property.

D-147’s null-cipher residual is not reopened. The physical-backing limitation is now explicit. This review found no additional host-classification false-reassurance trajectory that needs a new policy exception; R34-01 concerns report availability.

## Evidence assessment

The retained mutation record binds the reviewed checker, tests, matrix and runner hashes. Static counts reconcile:

| Retained item | Count |
| --- | ---: |
| Unit-test methods; control’s reported test count | 172 |
| Classifier-success lines | 26 |
| Scored mutant-catch lines | 83 |

No `SURVIVED`, `HARNESS` or `classifier WRONG` result line was found in that retained output. These are author-recorded outcomes, not reviewer-reproduced results. SC34-EV-01 limits what the classifier’s attribution establishes.

The diagnostic JSON binds the reviewed checker and records Python 3.10.12 at `2026-11-07T15:56:49-0600`. Its eight warnings and zero unknowns agree with profile §3.1. It includes the revised `INFO` locality wording and residual. Its crash handler is apport, so this host snapshot does not exercise the revised systemd configuration scan. It is a home-redacted historical snapshot, not current host verification.

Appendix B correctly states:

> “**No status records execution**”

Its `covered` labels describe designed evidence. The standalone records do not establish daemon scheduling, nonblocking service startup, HC-1(c)’s syscall tracer, status notices, restricted logging or exclusion of findings from agent-facing results. HC-1’s explicit distinction between the weaker standalone read-only guard and the future tracer must remain.

Materiality was assessed against truthful confidentiality reporting, report availability and defensible evidence attribution. One supplied package was reviewed. No executable variants or experiments were run; the counterexamples are documentary constructions. Earlier development and selection history was not reconstructed. The 83 mutants are the retained inventory, not an assertion about the entire development search. No scientific or numerical result is asserted, and no D1 or D2 acceptance conclusion is drawn.

## Decisions

| Object | Decision | Basis |
| --- | --- | --- |
| **D4 0.30, §16.1 with its selected initial default** | **NO-PASS** | The revised reporting semantics repair SC33-D4-01, but the selected realization still permits host discovery to block outside supervision: R34-01. |
| **Evidence 1.32, HC-1 and C-16.1 rows** | **NO-PASS** | SC34-EV-01 defeats the claimed causal attribution. The entry-point supervision gap is not discriminated by the supplied fixtures; R34-02 leaves repair traceability incomplete. |
| **Checker and its tests as §16.1’s initial default, including the mutant runner** | **NO-PASS** | R34-01 leaves a blocking discovery path; SC34-EV-01 permits a fixture-only failure to be scored as a catch. |

These decisions do not reject the repaired locality, core-pattern or dangling-drop-in rules. The D4 reporting contract is coherent on those points. The prohibition on reviewer execution is **not** the reason for NO-PASS; the reasons are the concrete static trajectories above.

`AGENTS.md` identifies D4 0.22/evidence 1.24 as the ratified pair. Their ratification records were not re-audited here. Current bytes at reused tool paths do not become ratified through repository presence, and this review grants no acceptance or implementation authority.

## Profile 0.36 and Gate 0

Profile 0.36 remains **PROPOSED, unaccepted and unratified**. Its opening status says:

> “It binds nothing until the product owner accepts it after independent review.”

Its host-check summary is consistent with the supplied snapshot. The owner’s intention to disable `/swapfile` remains an intention, not evidence of a completed change.

Gate 0 remains **not passed**. Profile §§3.5–3.6 and §6 retain the secondary-node identities, endpoints and failure-domain decisions, OpenBao deployment, and dependent probes P-2, P-3, P-8 and P-10. The P-4 residuals and operational evidence obligations also remain as stated in the profile. Their underlying evidence was not requalified here.

## Questions for the owner

1. Who will provide review of the repaired checker and tests from outside their OpenAI implementer family, as required by `AGENTS.md`?
2. Which secondary machine, site, endpoints and failure-domain arrangement will bind the outstanding profile obligations, and when will OpenBao and the dependent probe evidence be supplied?

No new policy exception is needed for the recommended repairs. Their implementation and evidence reconciliation can remain within the existing D4 scope; ratification and Gate 0 passage remain the owner’s decisions.

This is the complete review record intended for `workplans/active/UPMS_Gate0_Specification_1_34_Astra_Review.md`. The reviewer did not write that file.

