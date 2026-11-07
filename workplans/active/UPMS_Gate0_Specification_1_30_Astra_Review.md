# UPMS Gate 0 Specification Package 1.30 Astra Review

**Model family:** OpenAI  
**Model:** Astra, `gpt-6-astra`, through Codex CLI  
**Date:** 7 November 2026  
**Branch:** `upms-candidate-6-d1-formulation`  
**HEAD:** `4b1897fb00966e889ba93699ac5bdfd3a2f6134d`  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`.

## File identities and review boundaries

The request’s own hash and all 16 hashes in its §1 table passed `sha256sum` verification before substantive review and again at completion. Branch and HEAD matched.

SHA-256 identities of reviewed repository files, including partially reviewed documents:

```text
a1276a3edb5b55b3bb6c21951375d03a6c334dc477c35af3840974e101df0be4  workplans/active/UPMS_Review_Request_Gate0_Specification_1_30.md
a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb  AGENTS.md
a600891be3115a3df5216544cb142545ccab7d96a58fc5450da16af80cb67028  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_26.md
c914d42f12827c3aa1c1e3e207a7fec4179b089f9f18bf7c72f674abd444d449  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_26_Change_History.md
59f15bbbf6ec1e44631c10a627c81f71251d35b5fc2c0b34526821e311545f3c  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_28.md
439570657b7d17f53ebbd4d21ce4446da32951e18119726152c55b2a0e11779a  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_28_Change_History.md
19f3bf3e46753e4deff9c2952ef68651de09684632e9e6e8cb81a45de5f9736f  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_32.md
d3d9d699366dd561db5fff6ac02967f4b7d454fcf34d88bf726826333f322a52  tools/hostcheck/upms_hostcheck.py
11ce0d7de4dc0e5179f99f0e1bb4789c1219d6ad42ffd7026cf270b8bdc7794c  tools/hostcheck/test_upms_hostcheck.py
ccfde443a3cf7356ca3b1c91bc7dd4ec9f5456c2732b9b2845455436abb9b816  tools/hostcheck/TEST_MATRIX.md
3262e86de6726253e1a12af6a3fc23697a6a4abdc0f983ab1f35e5fe7190129a  tools/hostcheck/mutants.py
dbc375ce00d04699cb0546e62f018f3f8a98f9dd32a747ed8116f9889b96c5a4  tools/hostcheck/README.md
d39df8c26ebfe9c1a89154e254a2117065a42e58bf807c31e46266745044f8d0  probes/gate0/results/hostcheck_mutants_2026-11-06.md
cd1a58d7cf297d465567b6463a57a205b69f73982e0400f1a839c8fbc747e4d2  probes/gate0/results/hostcheck_2026-11-06.json
ed3b0a477d4229a725921d6a372e93385b1a894c583c8d16c83643809de40bb1  workplans/active/UPMS_Gate0_Specification_1_29_Astra_Review.md
e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e  workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md
1dcf14a53106a9fd1e1988ffab0e6bc729ca3f24823366d1d953ab7be284f39f  workplans/active/UPMS_Owner_Decisions_Coredump_Processing_2026-11-06.md
15bc6ce3be9516db38ea37bda5f23cdff17cc5bb34dd2daf0afde3cb43ca5ed4  workplans/active/UPMS_Owner_Decisions_Host_Check_Warnings_2026-11-06.md
fa6d266f2dd18213e7eb1e4131e38f7751a78ca902fd541d6d86b3488dd549e4  workplans/active/UPMS_Owner_Ratification_D4_0_22_Evidence_1_24_2026-11-06.md
```

Additional local methodology/context files read, carrying no UPMS acceptance authority:

```text
2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620  /home/samjin/.codex/skills/software-implementation/SKILL.md
d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364  /home/samjin/.codex/skills/software-design/SKILL.md
37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba  /home/samjin/.codex/skills/software-implementation/references/specification-and-implementation.md
06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6  /home/samjin/.codex/skills/software-design/references/architecture-and-design.md
ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0  /home/samjin/.codex/skills/software-design/references/testing-and-validation.md
6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b  /home/samjin/.codex/memories/MEMORY.md
```

**Read:** the complete checker, unit tests, mutant runner, matrix and README; D4 §16.1 and §20, with §9.6 for context; evidence §1, HC-1 in §4.11, §7, Appendix B’s status definition and C-16.1 rows; the change histories’ dispositions and relevant behavioral edits; profile status, host snapshot and outstanding deployment/Gate 0 obligations; the supplied prior review and owner decisions; the D4 0.22/evidence 1.24 ratification record; the diagnostic JSON; mutation control/classifier results and selected detailed catches and differential reruns.

**Parts not read or not re-audited:** unrelated portions of D4 and evidence; the evidence change history’s repeated inventory and unrelated editorial material; predecessor specifications or byte-for-byte reconstruction of the change maps; D1, D2, architecture core and annexes; underlying feasibility-probe artifacts; every mutation traceback and rerun as a separate forensic audit; the actual host’s installed systemd implementation or current configuration.

Supplementary primary-source web excerpts were inspected from systemd v249/v255 `conf-parser.c`, systemd v255 `coredump.c`, and CPython 3.10.12/3.12.0 `unittest/case.py`. These are linked external inputs, not hash-bound package artifacts. A streamed attempt to obtain their hashes failed because the shell could not resolve the source host; no external-source SHA-256 is asserted.

No repository program, checker, test or mutant was executed. No file was created, edited, renamed or deleted; no writing Git command was run. All counterexamples and predicted outcomes below are **static constructions**, not reviewer-executed observations.

I reviewed package 1.29 and am not blind. I am outside the Claude author family, but share the OpenAI family with GPT-6.1 Sol, which implemented the checker, tests and mutant list. Under `AGENTS.md`—“Same-model-family review is not independent review.”—this review **does not supply independent review of those OpenAI-authored components**. The author-added subtest recording is outside my model family, but the assembled package retains common-mode and prior-exposure limitations.

## Serious Challenge disposition

**SC29-D4-01 is disposed at the policy level by D-147, but its required realization is incomplete.**

D-147 expressly accepts the null-cipher limitation and requires that:

> “every finding that relies on dm-crypt says so.”

I do not renew the demand to discover the cipher without privilege. The review question is now whether the accepted limitation actually accompanies every dependent finding and reaches the owner. R30-01 demonstrates that it does not.

No new challenge to D-147, D1, D2 or D3 is necessary for the findings below. D-147 supplies a coherent repair direction: disclose the accepted residual and report `UNKNOWN` when the permitted reading cannot establish the claimed state. The defects are in its D4 realization and supporting evidence.

## Findings

### R30-01 — The null-cipher residual is lost in two reporting paths, and its wording oracle is self-referential

**Severity:** high; incomplete realization of D-147’s condition for accepting the residual.  
**Owner:** D4 §16.1 implementation and evidence HC-1(a)/(e).  
**Locations:** `upms_hostcheck.py` lines 325–327, 358–369 and 921–925; `test_upms_hostcheck.py` lines 313–317, 442–444, 454–458, 967–976 and 1385–1404; `mutants.py` line 96.

D4 §16.1 requires:

> “every finding that relies on dm-crypt (swap `OK`, hibernation onto encrypted storage, an encrypted disk) says so”

**Trajectory A: the ordinary text report hides the swap residual.**

1. An active swap area resolves to a recognized dm-crypt type.
2. `check_swap` produces `OK`, with `NULL_CIPHER_LIMIT` in `detail`.
3. The owner invokes the ordinary text report.
4. `main` prints the summary, but prints details only under:

   ```python
   if f["detail"] and f["level"] != OK:
   ```

5. The owner sees “entirely on encrypted storage” without the limitation that makes that classification admissible under D-147.

JSON preserves this swap detail. The default text output does not. The loss also affects zram with dm-crypt backing.

**Trajectory B: hibernation discards the residual before either renderer receives it.**

1. Hibernation is offered, `/sys/power/resume` is `0:0`, and the command line supplies no resume destination.
2. The active swap is entirely classified through dm-crypt.
3. At line 359, `check_hibernation` reduces `check_swap(h)` to its levels, discarding the details.
4. It returns `INFO` asserting “no unencrypted swap is active,” without `NULL_CIPHER_LIMIT`.
5. This hibernation finding depends on the same cipher-blind inference, but carries no residual even in JSON.

`test_no_destination_with_encrypted_swap_info` asserts only the level. It does not assert this disclosure.

**Evidence counterexample.** The added disclosure assertions use the production constant as their expected value:

```python
self.assertIn(hc.NULL_CIPHER_LIMIT, fs[0]["detail"])
```

Replacing the constant’s value with the empty string makes these assertions vacuous: the empty string is contained in every string. Static inspection predicts that this omission survives the supplied unit suite. The planted mutant removes the argument at one call site while retaining the nonempty constant; it does not discriminate deletion of the disclosure itself.

**Consequence.** D-147 accepts a *stated* limitation. These paths turn it into an unstated limitation, and the current oracle can accept complete deletion of its text.

**Bounded repair.**

- Preserve the residual through the hibernation inference that uses encrypted swap.
- Render material limitations for `OK` findings as well as other levels.
- Assert the required meaning using an expectation independent of the production constant.
- Exercise both text and JSON output, including no-destination hibernation, and separately mutate disclosure construction, propagation and rendering.

Relevant inventory rows are C-16.1-4 and C-16.1-5. Their current cases do not establish this complete obligation.

### R30-02 — A malformed section header without any backslash still produces false non-retention information

**Severity:** high; false `INFO` about retained crash dumps.  
**Owner:** D4 §16.1’s selected checker and HC-1’s configuration oracle.  
**Locations:** `upms_hostcheck.py` lines 459–502, particularly 490–501; crash-configuration tests at lines 501–597.

D-147 allows non-retention information only for configuration:

> “in a plain form the check reads exactly”

It also states:

> “where an unprivileged reading cannot establish a safe state, the result is `UNKNOWN` or a stated residual”

**Counterexample configuration**, with the standard systemd-coredump handler, no applicable drop-ins and no backslashes:

```ini
[Coredump]
Storage=external
ProcessSizeMax=1G
[Broken
Storage=none
ProcessSizeMax=0
```

**Checker trajectory.**

1. The backslash rejection passes.
2. `[Coredump]` establishes the section.
3. `[Broken` satisfies neither the complete-section-header branch nor the assignment branch, so it is silently ignored.
4. The section remains `Coredump`.
5. The two following assignments overwrite the collecting settings.
6. `dumps_kept` returns `"no"` and the report says the handler is configured not to keep dumps.

**Host-parser distinction.** In the inspected systemd v249 and v255 parsers, a section header beginning with `[` but lacking the closing `]` returns a parse error, and configuration parsing stops. The later disabling assignments are not applied. In v255, systemd-coredump ignores the returned configuration error and continues with the settings already obtained—here, external storage and a nonzero processing limit. This is a source-derived trajectory, not a reproduced host crash. [systemd v249 configuration parser](https://raw.githubusercontent.com/systemd/systemd/v249/src/shared/conf-parser.c), [systemd v255 configuration parser](https://raw.githubusercontent.com/systemd/systemd/v255/src/shared/conf-parser.c), [systemd v255 coredump implementation](https://raw.githubusercontent.com/systemd/systemd/v255/src/coredump/coredump.c).

**Consequence.** Absence of a trailing backslash does not establish membership in a form the checker reads exactly. The checker uses assignments that the handler never reaches and suppresses the required warning or uncertainty.

This is outside the accepted null-cipher residual. It does not require renewed full emulation of systemd: D-147 already authorizes rejection of unsupported forms.

**Bounded repair.** Validate the supported plain syntax before treating its assignments as evidence. At minimum, reject this malformed header with `UNKNOWN`; do not continue past it as though it were harmless. Add this main-file and drop-in counterexample, preserve the valid plain positive case, and state the supported subset clearly enough to test its boundary.

The current backslash fixtures repair R29-01’s two cited examples, but neither those fixtures nor the matrix’s configuration row tests this distinct termination behavior. C-16.1-4 and C-16.1-4a therefore remain incompletely discriminated.

### R30-03 — Subtest recording can classify a setup failure as a behavioral catch even when the mutant’s test body never starts

**Severity:** high for evidence attribution.  
**Owner:** mutant-runner realization of HC-1(a).  
**Locations:** `mutants.py` lines 182–195, 238–240 and 278–294.

HC-1(a) requires:

> “the phase being tagged on each exception where it was raised (setup, body or teardown)”

It explicitly excludes:

> “a failure only in setup or teardown”

The new `addSubTest` implementation instead assigns every failed subtest:

```python
err[1]._upms_phase = 'body'
```

**Counterexample package.** Use the runner’s existing SUBDEV mutation—adding `SUBDEV` to `CRYPT_ENCRYPTING`—against this minimal classifier fixture:

```python
import unittest
import upms_hostcheck as hc

class TestPhase(unittest.TestCase):
    def setUp(self):
        with self.subTest(stage="fixture"):
            self.assertNotIn("SUBDEV", hc.CRYPT_ENCRYPTING)

    def test_body(self):
        pass
```

This is a proposed counterexample, not code executed or written during this review.

**Static trajectory.**

1. The unchanged control runs one test and completes its body.
2. Against the mutant, the assertion fails inside a subtest in `setUp`.
3. The subtest machinery captures the assertion; it does not escape through `_callSetUp` for the runner’s outer exception tagger to label.
4. The setup outcome prevents the test body from starting.
5. `addSubTest` nevertheless labels the failure `body`.
6. The full-run count remains one.
7. The isolated mutant rerun repeats the same mislabeled failure; the unchanged rerun completes the body.
8. `classify` accepts the fabricated body-failure tuple. It does not require that the mutant’s corresponding body appears in `started`.

CPython 3.10.12, the retained run’s reported version, establishes the outcome before setup, supports subtests through that outcome, and later delivers their captured exceptions to `addSubTest`. Its control flow skips the body after unsuccessful setup. CPython 3.12 has the same relevant setup/body distinction. [CPython 3.10.12 unittest implementation](https://raw.githubusercontent.com/python/cpython/v3.10.12/Lib/unittest/case.py), [CPython 3.12 unittest implementation](https://raw.githubusercontent.com/python/cpython/v3.12.0/Lib/unittest/case.py).

**Consequence.** Differential recurrence establishes attribution to the mutation, but cannot repair a false phase label. The runner can certify a behavioral catch without executing the mutant’s behavioral test body. The seventeen classifier checks contain a genuine body-subtest positive case, but no corresponding setup/teardown-subtest negative cases.

This finding does **not** establish that one of the retained 71 scored catches actually followed this trajectory. It falsifies the classifier’s stated exclusion rule.

**Bounded repair.** Preserve the phase where a subtest exception arose, including runtimes that defer delivery to the result object. Do not infer that phase from `addSubTest` alone. Add setup, teardown and cleanup subtest negative cases, plus the existing genuine body-subtest positive case. Checking that the mutant body started is useful, but alone would not exclude a teardown subtest.

### R30-04 — Classifier counts remain inconsistent

**Severity:** low; documentary drift.

HC-1(a) still says “thirteen packages whose answer is known.” Its list contains fourteen non-timeout cases plus three timeouts. The README also says thirteen. The runner introduction and retained output correctly identify seventeen.

**Repair:** reconcile the count and description in HC-1 and the README. This is not a reason to discard the seventeen recorded checks; it is an unclosed minor issue already noted in the package 1.29 review.

## Disposition of package 1.29 findings

“Closed” below means the identified defect is repaired in the inspected source and text, within this static-review boundary.

| Finding | Disposition | Basis |
| --- | --- | --- |
| **SC29-D4-01** — cryptsetup type does not establish confidentiality | **Policy disposed by D-147; realization partially closed** | The owner accepts the cipher-blind inference with disclosure. Direct swap, explicit-resume and disk findings gained the detail, but R30-01 identifies omitted propagation and rendering, plus a weak wording oracle. |
| **R29-01** — continuation parsing hides collecting settings | **Closed for both cited backslash trajectories; broader parsing claim remains defective** | The checker now rejects those forms rather than interpreting them. R30-02 supplies a separate false-information path through a configuration containing no backslash. |
| **R29-02** — lookalike handler receives systemd configuration | **Closed** | Exact supported systemd paths replace substring matching. The negative lookalike fixtures discriminate the original defect. Discarding handlers likewise use exact paths. |
| **R29-03** — outer fixture path affects transport classification | **Closed for the cited defect** | Transport matching uses `unroot(h, real)`. The new fixture compares local, unknown and network topologies under clean and marker-containing outer paths. The runner’s environment exercises the repaired boundary. The live `/dev` test is now explicitly labeled a smoke check. |
| **R29-04** — standalone SUBDEV duty lacks discrimination | **Closed** | Separate plain, encrypted and unresolved backing assertions examine the subdevice itself. INTEGRITY, VERITY and SUBDEV now have separate mutants. |
| Unnumbered classifier-count drift | **Open, R30-04** | Thirteen remains in HC-1 and README despite seventeen implemented and recorded checks. |

The claim that **every package 1.29 finding is closed without a new defect is falsified**.

## Evidence assessment

The retained mutation record binds the reviewed checker, tests, matrix and runner hashes. It reports a **140-test control, seventeen successful classifier checks and 71 scored catches**. Those are author-recorded results; I did not rerun them.

The repairs provide useful discrimination:

- Exact-handler and backslash-rejection mutants have named failures and paired reruns.
- The outer-path mutant is caught under the deliberately contaminated temporary-directory prefix.
- The standalone SUBDEV mutant is caught by the new plain and unresolved backing tests.
- The retained reaping hang has an attributed body hang, an isolated recurrence and an unchanged-checker completion.

These strengths do not establish completeness. R30-01 identifies both existing reporting defects and a predicted surviving disclosure mutation. R30-02 identifies an absent configuration oracle. R30-03 identifies a missing negative classifier case.

The source-and-form matrix checks that cited test names exist. It does not establish that their assertions distinguish every claimed obligation. In particular:

| Obligation | Assessment |
| --- | --- |
| D-147 disclosure on every dependent finding and its owner-facing presentation | Incomplete: R30-01; HC-1(a)/(e), C-16.1-4 and C-16.1-5 |
| Exact reading or rejection of applicable coredump configuration | Incomplete: R30-02; HC-1(a), C-16.1-4 and C-16.1-4a |
| Behavioral-body attribution of mutant catches | Defective for non-body subtests: R30-03; HC-1(a) |
| Standalone non-encrypting SUBDEV behavior | The cited gap is repaired |
| Fixture transport interpretation below the host root | The cited gap is repaired |

Appendix B’s statement—

> “**No status records execution**”

—correctly limits `covered` and `structural` to designed evidence. Neither those statuses nor the standalone results establish daemon integration, the syscall tracer, periodic invocation, status notices, log restrictions or exclusion from agent-facing results. Those duties remain unexecuted in the reviewed record.

The diagnostic JSON identifies the reviewed checker and a run at `2026-11-07T05:14:58-0600` using Python 3.10.12. Its eight warnings, zero unknowns, four information findings and three OK findings agree with profile §3.1’s summary. This is a retained snapshot, not current host verification or evidence against the constructed counterexamples.

## Decisions

| Object | Decision | Reason |
| --- | --- | --- |
| **D4 0.26, §16.1 and its selected initial default** | **NO-PASS** | The selected checker loses required residual disclosures and can report false non-retention information. D-147’s policy need not change to repair these defects. |
| **Evidence 1.28, HC-1 and C-16.1 rows** | **NO-PASS** | Disclosure and plain-configuration discrimination are incomplete, and the selected classifier violates the required phase distinction. |
| **Checker and its tests as §16.1’s initial default, including the mutant runner** | **NO-PASS** | R30-01 through R30-03 are concrete static counterexamples to correctness or evidence attribution. |
| **Complete closure of package 1.29** | **NO-PASS** | SC29-D4-01’s accepted disposition is incompletely realized; the broader parser claim remains defective; count drift remains. |

The prohibition on reviewer execution is **not itself** the reason for these NO-PASS decisions.

D4 0.22 and evidence 1.24 remain the recorded ratified pair. Their ratification binds the historical tool hashes listed in that record, not today’s bytes at reused paths. This review neither promotes a successor nor rescinds owner authority.

## Profile 0.32 and Gate 0

Profile 0.32 remains **PROPOSED, unaccepted and unratified**. Its diagnostic summary is consistent with the supplied snapshot and distinguishes the owner’s intention to disable swap from an accomplished change.

Gate 0 remains **not passed**. The secondary-machine binding, service endpoints and failure domains, OpenBao deployment, dependent probes P-2/P-3/P-8/P-10 and required findings ledger remain outstanding in the reviewed records. Their underlying evidence was not requalified here.

Host warnings remain advisory. This review does not authorize host remediation, implementation, deployment, qualification or acceptance.

## Questions for the owner

1. Who will supply independent review of the repaired checker, tests and mutant list from outside their OpenAI implementer family? This review cannot satisfy that independence requirement.
2. Which secondary machine, site, endpoints and failure-domain arrangement will bind the remaining deployment obligations, and when will OpenBao and its dependent evidence be supplied?

No further owner policy decision is needed to repair R30-01 through R30-04 under D-147. The existing decision already requires the missing disclosures and conservative treatment of unsupported configuration.

This review produced no executable variants and ran no experiments. It examined one supplied package and its retained results, constructed counterexamples and predicted their consequences from source. Earlier author search and selection history was not reconstructed. Materiality was assessed against confidentiality reporting and the validity of evidence offered for acceptance. No new scientific or numerical result is asserted. Memory informed review discipline only; historical technical conclusions were not adopted as current evidence.

