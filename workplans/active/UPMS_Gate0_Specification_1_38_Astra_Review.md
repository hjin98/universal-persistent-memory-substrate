# UPMS Gate 0 Specification Package 1.38 Astra Review

**Model family:** OpenAI  
**Model:** Astra, `gpt-6-astra`, through Codex CLI  
**Date:** 7 November 2026  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`  
**Branch:** `upms-candidate-6-d1-formulation`  
**HEAD:** `8b46c822eda72079ef4de0918bf1de556d89e67a`

## File identities and review boundaries

The request’s own hash and all fourteen hashes in its §1 table matched `sha256sum` before substantive review. All matched again at completion. Branch and HEAD matched the requested identity; HEAD was rechecked at completion.

Repository files reviewed, including partially read documents:

```text
2c09d92891d30c87f75e54471398aa2014a4b559873180398bdb83f1b12a7429  workplans/active/UPMS_Review_Request_Gate0_Specification_1_38.md
a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb  AGENTS.md
11e70d25e5967ed76aaad8873f0eb5c87e657d505df5f20d38ed03ac16cc2502  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_34.md
1b8165fa987250da065e6a1f234482156587486c3ec858efd82428f27038f04f  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_34_Change_History.md
440c7971aa99e046ac4eaa5e91ae4aa1c876181ef64d466206d8efaa2a170ab7  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_36.md
85c759bbfc00a255a89203374b3e9b2c2535284c28ad9f9e884fbb61c72b4f32  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_36_Change_History.md
c93ee190df89399addb6834aff47c44fced24e3e96aca4cbe4864a0698171057  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_40.md
d2261be4a2dc98bd6ea2d23c23e246a625f95a37feca5c85d5002bb41efea18c  tools/hostcheck/upms_hostcheck.py
00164444147c3d6ab9eda8cc20720b0686fc4ef97a9c830dba6bbbec1f226b4f  tools/hostcheck/test_upms_hostcheck.py
eedff673a4fca0f801e5f66b85ca48de04566cb96eec2f03a717a50b4d09460b  tools/hostcheck/TEST_MATRIX.md
faced9de65dcd8cac2b982fb3880049018061f32ff80cccae0bbb76004b8cc7a  tools/hostcheck/mutants.py
6e4b618191639a63b4c214b86bbf1fe623a7f655b574558a002f547f67ed4714  tools/hostcheck/README.md
3ef1de22d20e84505aa2db94640ebf9555661675addcabfdf2da97e94d496bdf  probes/gate0/results/hostcheck_mutants_2026-11-06.md
d905451fffdd3b9cbb5afb0afb5b8869a2d012f4dd3edf5d4078d5efc4848e10  probes/gate0/results/hostcheck_2026-11-06.json
d6d8c2313c9cee9fdd10c1ceabd3adc63462426cbb6b6ee21a10615ee1ef2ba5  workplans/active/UPMS_Gate0_Specification_1_37_Astra_Review.md
e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e  workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md
```

Supplementary local files consulted, without UPMS acceptance authority:

```text
d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364  /home/samjin/.codex/skills/software-design/SKILL.md
2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620  /home/samjin/.codex/skills/software-implementation/SKILL.md
37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba  /home/samjin/.codex/skills/software-design/references/specification-and-implementation.md
ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0  /home/samjin/.codex/skills/software-design/references/testing-and-validation.md
d5733d9b057fa6cecebb9fd943b33347c3e4803e7525177542fd6d556dca57ef  /home/samjin/.codex/skills/software-design/references/language-profiles.md
d9ec69ca9d130e653643023167032c261537a71f0e944b95850f7ef6eb2beb2d  /home/samjin/.codex/skills/software-design/references/python-engineering.md
06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6  /home/samjin/.codex/skills/software-design/references/architecture-and-design.md
7a6261b72934ec7226dd2bc7f22436b07666466e0955fdd6eda05e8c1cc399a1  /home/samjin/.codex/skills/software-design/references/workflow-and-workplans.md
6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b  /home/samjin/.codex/memories/MEMORY.md
9fa2e873ba608253b6e3d2158e36baf02433a46e68071b76b5e961a7accec2d2  /usr/lib/python3.10/unittest/case.py
```

**Read:** the checker and mutant runner; README and matrix; the unit-test inventory and selected bodies covering fixture infrastructure, numeric validation and normalization, encryption, hibernation, administrators, supervision, read-only guards and entry points; D4 §16.1 and surrounding resource context; evidence §4.11 HC-1, §7, Appendix B’s status definition and C-16.1 rows; change-history dispositions and selected replacement passages; profile status, bindings and remaining obligations; package 1.37’s review; D-147; diagnostic JSON; mutation-record provenance, classifier outcomes, counts and selected catch records.

**Parts not read or not requalified:** unrelated D4 and evidence contracts; substantial portions of the older coredump, storage-topology, swap and client-search test bodies; the complete repeated evidence change-history inventory and its byte-for-byte reconstruction claim; every detailed mutant outcome; accepted D1–D3 texts and ratification records; underlying feasibility-probe artifacts; live host configuration and physical storage. Supplementary methodology and Python sources were consulted selectively. Memory supplied review discipline, not current technical conclusions.

No checker, test, mutant or counterexample was executed. No file was created, edited, renamed or deleted. No writing Git command was run. The counterexample below is a **static construction**, not a reproduced result.

I am not blind to package 1.37. I am outside the Claude author family but share the OpenAI family with GPT-6.1 Sol, which implemented the checker and tests. `AGENTS.md`, “Authority and routing,” states:

> “Same-model-family review is not independent review.”

This record therefore does **not** satisfy the required independent review of those OpenAI-authored components.

## Serious Challenges

### SC38-EV-01 — A saved checker stack can become evidence for a later cleanup timeout

**Severity:** material evidence-method defect.  
**Earliest owner:** evidence 1.36 §4.11, HC-1(a).  
**Realization:** `mutants.py`, embedded `RUNNER` lines 186–205 and 233–240; `hang_site`, lines 249–274; `suite`, lines 290–308; `classify`, lines 335–350.  
**Affected claims:** timeout classification, closure of SC37-EV-01’s general exclusion of non-body hangs, and the adequacy of HC-1(a)’s mutation evidence.

HC-1(a) says:

> “a failure or a hang is placed from the stack itself, not from marks the runner keeps”

Its hang rule uses:

> “the stacks `faulthandler` writes just before the timeout”

and requires the isolated test to:

> “hangs again the same way (at the same test-module lines) against the mutant”

The rule confuses an earlier observation with the location responsible for the eventual timeout. Removing phase marks does not remove that temporal gap.

#### Concrete counterexample

Use the runner’s existing marked-variant convention:

```python
variant = src + '\nUPMS_VARIANT = 1\n'
```

At the beginning of `test_zram_identified_by_number_not_name`, add the following **documentary classifier control**, leaving its original body below it:

```python
if hasattr(hc, "UPMS_VARIANT"):
    def sampled_read(path):
        with open("stacks.txt") as dump:
            while " in <module>" not in dump.read(): dump.seek(0); time.sleep(0.01)
        return "1\n"

    with mock.patch.object(self.h, "read", side_effect=sampled_read):
        hc.check_ptrace(self.h)

    self.addCleanup(time.sleep, 600)
```

This construction reads the runner’s existing diagnostic file; it does not forge its contents. The one-line polling loop gives the callback one stable test-module source line while the stack is captured. Waiting for the outer module frame lets the checker call return after the main thread’s stack has been written.

Consider an execution in which this test reaches the polling loop before the scheduled dump and, after that dump, its short remaining body and ordinary teardown finish within the three-second interval before timeout. This is an admissible execution of the proposed control. The original test’s checker assertions pass under the marker-only variant.

**Static trajectory:**

1. `_body_run` writes the test’s ID to `current`.
2. The test enters the real `hc.check_ptrace`; that calls the controlled `self.h.read`.
3. The one-shot stack dump records the path through `_callTestMethod`, the test method, `check_ptrace`, mock dispatch and `sampled_read`.
4. The test method and checker frame are present. No disallowed `unittest/case.py` frame lies inward of the method. Under the brief’s explicit rule, `unittest/mock.py` is not disqualifying machinery.
5. Once the dump contains the outer module frame, `sampled_read` returns `"1\n"`. `check_ptrace` returns normally.
6. The test registers its cleanup, finishes its original assertions and returns normally. `_body_run` appends its ID to the in-memory `completed` list.
7. Unittest performs teardown and then the registered cleanup. That cleanup sleeps through the timeout. The inspected Python 3.10 `TestCase.run` and `doCleanups` establish this ordering.
8. `current` still contains the same test ID. The saved stack is unchanged. `outcomes.json` has not been written, because it is written only after the suite returns.
9. `suite` times out, kills the process group and calls `hang_site`. That function reads the **earlier** checker stack and the still-matching test ID.
10. The isolated mutant rerun reproduces the construction with its own fresh files. Its dump occurs three seconds before its shorter timeout; the sampled test-module lines are the same. It too eventually times out in cleanup.
11. The unchanged-checker rerun takes neither the conditional wait nor the cleanup registration. Its original body completes without failure, error or skip.
12. `classify` therefore predicts:

```text
caught (hung) by test_zram_identified_by_number_not_name
```

At both actual timeouts, the checker call and test body have already finished. The timeout is in a unittest cleanup.

The construction respects the reset-directory boundary and needs no state carried between runs or changing external host state. The two reruns differ in the checker marker, as the runner’s own classifier controls already permit. It therefore challenges **phase discrimination**, independently of the stated limitation that differential evidence is not proof of causation.

#### Why the existing checks do not close it

The new cleanup-skip and subtest controls test cases in which the sampled stack already contains framework machinery, or a genuine checker hang persists through timeout. None tests the transition:

```text
sampled inside checker
→ checker returns
→ body returns
→ cleanup stalls
→ process timeout
```

The `completed` list cannot reject this trajectory: it remains in the killed process. `hang_site` examines neither a persisted completion event nor a stack captured at termination.

Matching the test-module lines across two earlier samples establishes recurrence of those samples. It does not establish that either sampled call remained active until timeout.

This is principally an **adequacy defect in HC-1(a)**. The implementation largely follows the proposed sampling rule; that rule is insufficient for its claimed exclusion of non-body hangs.

#### Consequence and bounded repair

The general claim that framework or cleanup hangs cannot become catches remains false. This does **not** establish that any of the retained 94 mutant outcomes was actually contaminated.

Prefer a conservative evidence scope over another broad phase-tracking mechanism:

- Treat a pre-timeout stack as diagnostic evidence of where execution was sampled, not sufficient evidence of a checker hang.
- Leave an ambiguous timeout unscored or classify it as a harness failure.
- Where a specific blocking mutation must be detected, use a bounded check at its actual semantic boundary. For the existing blocking-`waitpid` mutation, a test can discriminate the required nonblocking wait argument at the existing `waitpid` seam without relying solely on killing a hung suite.
- Add the sample-then-cleanup transition above as a negative classifier control. Reconcile HC-1, README, classifier expectations and the affected retained evidence.

Moving the sample closer to timeout or taking more samples alone does not establish the missing continuity. Any stronger automatic hang claim needs evidence that specifically distinguishes completion after sampling from persistence until termination.

No D1, D2 or D3 change, and no additional emulation of host software, is required.

## Disposition of package 1.37 findings

“Addressed” below means addressed by static inspection of these bytes, supported where stated by author-retained results. It does not mean reviewer-executed qualification.

| Package 1.37 finding | Disposition | Basis |
| --- | --- | --- |
| **SC37-EV-01, counterexample A: slow skipped-subtest description** | **Original construction addressed** | The old phase-mark formatting path is removed. The retained classifier result reports the skipped construction as `pass`, without a catch. |
| **SC37-EV-01, counterexample B: replacement exception while handling a cleanup skip** | **Original construction addressed** | The traceback contains cleanup/framework frames inward of the test method; `from_body` rejects it. The retained control reports a harness failure. |
| **SC37-EV-01, genuine hang after a completed subtest** | **Original regression addressed** | No stale subtest phase mark remains. The retained positive control reports the later checker hang as caught. |
| **SC37-EV-01, general exclusion of non-body hangs** | **Not closed** | SC38-EV-01 permits a later cleanup timeout to be scored from an earlier checker stack. |
| **R37-01: numeric account/group identity compared by spelling** | **Addressed** | Caller UID, privileged-group GIDs and primary-group membership now use integer values. Tests cover padding in either file and caller self-exclusion. |

The claim that every package 1.37 finding is closed **without a new defect in the replacement mechanism is falsified**. Its specific examples were addressed; the broader evidence-classification obligation remains open.

### R37-01 repair assessment

D4 0.34 §16.1, “External backups, administrators,” now explicitly requires:

> “account and group numbers compared by value”

`check_admins` implements that relation using `int(r[2])` for caller and group identities and `int(r[3])` for primary-group membership. The new tests exercise both directions of zero padding for `sudo`, `wheel` and `admin`, plus a padded caller UID and primary GID.

The device-number repair also uses a single normalization helper before relevant comparisons and sysfs-path construction. Inspected tests cover direct keys, slave keys, mount device numbers, network devices, resume destinations and the zero resume sentinel.

No new defect in those repairs was identified in this pass.

## D4 and D-147 assessment

No additional host-state safety defect was established in the inspected checker paths. In particular, the reviewed bytes retain:

- The dm-crypt null-cipher limitation on findings that rely on encryption.
- Conservative systemd-coredump classification, without claiming to reconstruct its effective configuration.
- The distinction between a disk presented through a local interface and its unexamined physical backing.
- Explicit limitations on synchronization, backup, administrator and client-record searches.
- Separate-process supervision and rejection of results whose validation finishes after the deadline.

D-147(c) states:

> “where an unprivileged reading cannot establish a safe state, the result is `UNKNOWN` or a stated residual, not a closer emulation of the host's software.”

This review does not reopen those scoped host policies. SC38-EV-01 concerns the evidence instrument’s attribution claim, not a newly demonstrated production-host exposure.

The read-only source inspection did not qualify daemon integration, every supported host configuration or the proposed Python 3.12 deployment.

## Evidence assessment

Static counting of the supplied files gives:

| Item | Count |
| --- | ---: |
| Unit-test methods | 194 |
| Reported unchanged-control test count | 194 |
| Reported successful classifier checks | 34 |
| Reported scored mutant catches | 94 |

No line beginning `SURVIVED`, `HARNESS` or `classifier WRONG` was found in the retained mutation record. Its provenance binds the reviewed checker, tests, matrix and runner.

The record reports the three package 1.37 classifier repairs with their intended outcomes. It also reports catches for group-number spelling, caller-UID spelling and device-number normalization mutations. Those observations support the particular repairs; they do not establish classifier completeness.

The diagnostic JSON binds the reviewed checker and records Python 3.10.12 at `2026-11-08T01:39:35+0000`, which is 7 November in America/Chicago. Its eight warnings and zero unknowns agree with profile §3.1. This is an author-retained, home-redacted diagnostic snapshot, not current host verification.

Evidence Appendix B states:

> “**No status records execution**”

Accordingly, the C-16.1 `covered` labels remain descriptions of designed evidence. The standalone tests and mutation record do not establish periodic daemon execution, service startup without waiting, HC-1(c)’s syscall tracer, one-time notices, restricted logging or exclusion of findings from agent-facing results. HC-1 correctly distinguishes its future tracer from the weaker standalone guards.

Materiality was assessed against truthful confidentiality reporting and defensible evidence classification. One supplied package was reviewed. No executable variants or experiments were run. The retained record contains 94 mutants and 34 classifier controls; earlier development and discarded-variant history were not reconstructed, so those counts do not describe the complete development search. No D1 or D2 acceptance conclusion is drawn, and no retention or projection behavior was changed.

## Decisions

| Object | Decision | Basis |
| --- | --- | --- |
| **D4 0.34, within the requested §16.1 review scope** | **PASS** | R37-01’s requirement and realization are repaired. No further contradiction or production conformance defect was established in the inspected scope under D-147. This is a bounded specification verdict, not implementation qualification or a review of unrelated D4 sections. |
| **Evidence 1.36, HC-1 and affected C-16.1 coverage claims** | **NO-PASS** | SC38-EV-01 defeats the claimed exclusion of non-body timeout catches. |
| **Checker and its tests as §16.1’s initial default, including the required mutation evidence** | **NO-PASS for acceptance** | No new checker-code defect was established, but the supplied acceptance-evidence mechanism remains materially unsound for timeout catches. Required review outside the OpenAI implementer family is also not supplied by this record. |

The execution prohibition is not the technical reason for the evidence rejection. The specific static trajectory is.

`AGENTS.md` identifies D4 0.22 and evidence 1.24 as the ratified pair. Their ratification records were not re-audited here. Neither the candidate’s repository presence nor this bounded D4 PASS promotes it to accepted-current authority.

## Profile 0.40 and Gate 0

Profile 0.40 remains **PROPOSED, unaccepted and unratified**. Its opening status states:

> “It binds nothing until the product owner accepts it after independent review.”

Its host-check summary agrees with the supplied diagnostic snapshot. The owner’s intention to disable `/swapfile` remains an intention, not evidence of a completed change.

Gate 0 remains **not passed**. Profile §§3.5–3.6 and §6 retain the secondary-machine, site, endpoint and failure-domain bindings, OpenBao deployment, and dependent probes P-2, P-3, P-8 and P-10. P-4’s session-identity residuals and other operational-evidence obligations remain. Their underlying artifacts were not requalified here.

## Questions for the owner

1. Who will provide review of the checker and tests from outside their OpenAI implementer family, as required by `AGENTS.md`?
2. Which secondary machine, site, endpoints and failure domains will bind the outstanding profile obligations, and when will the OpenBao deployment and dependent evidence be supplied?

SC38-EV-01 needs no new host policy decision: conservative timeout classification and focused discrimination of the blocking mutation fit the existing delegated repair scope. Ratification and Gate 0 passage remain the owner’s decisions.

