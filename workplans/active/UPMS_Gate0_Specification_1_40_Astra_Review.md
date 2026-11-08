# UPMS Gate 0 Specification Package 1.40 Astra Review

**Model family:** OpenAI  
**Model:** Astra, `gpt-6-astra`, through Codex CLI  
**Date:** 7 November 2026  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`  
**Branch:** `upms-candidate-6-d1-formulation`  
**HEAD:** `1031b311a9d30f8a15c1165dd037546d4002d56a`

## File identities and review boundaries

The request’s own SHA-256 and all fourteen hashes in its §1 table matched `sha256sum` before substantive review. All matched again at completion. Branch and HEAD matched the requested identity.

Repository files reviewed, including partially read documents:

```text
29e17457ab3d13acd0de5b37f8c22095ea861e1c274c8c431f7f9eb4baaa050c  workplans/active/UPMS_Review_Request_Gate0_Specification_1_40.md
a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb  AGENTS.md
7e94a8d64a688761c4d7c8aeaa94ad4c6b76d0a3d05a5bdeb7554e67f233e7c1  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md
d61bb4986ab16e94bb9e0dc68b39110863d1dbbd8c9214e586385ce0639721d3  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36_Change_History.md
74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md
7e128600c57dae5aa3eb265702c4f5825070c3dc28b13a619cc182d32c3bd42a  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38_Change_History.md
4e2446991fd61fccf136dd8ac589be7a859f172b23c6b444fb8c510f5418405a  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_42.md
d2261be4a2dc98bd6ea2d23c23e246a625f95a37feca5c85d5002bb41efea18c  tools/hostcheck/upms_hostcheck.py
dadd2cdd6731f0eb7107374551bc15086050f2147170b91a5bee409ddf0e24b5  tools/hostcheck/test_upms_hostcheck.py
478f65730ea37012e9884f8a8b98f7dfd91b2906cfb5e24060180c4ff20da8ab  tools/hostcheck/TEST_MATRIX.md
7b4fb9b6df64384fa0286c139a99bc50f50aa253f04228f5cd43aa9b677e67e5  tools/hostcheck/mutants.py
828d49d0cf3a3f704bd23d8e90a0749a0dd13b308e5ff40eea1b4e0dd918263e  tools/hostcheck/README.md
526e4dbd6fd056562185779245f787946e9671316858a4ed01df0a0be4ecd708  probes/gate0/results/hostcheck_mutants_2026-11-06.md
1e2a3deb652066dade8d8456357a391ca6959d68362efa2759b54259855bb4c3  probes/gate0/results/hostcheck_2026-11-06.json
924f767c70865060c1d856d6eb23a114bb52f2cfaa1ea4806b8745564780953f  workplans/active/UPMS_Gate0_Specification_1_39_Astra_Review.md
e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e  workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md
7d3d0a20ab86bd8dea955f8181bfe6932dda146377769e646f5dd3ce461a7463  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_35.md
```

Supplementary files consulted, without UPMS acceptance authority:

```text
2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620  /home/samjin/.codex/skills/software-implementation/SKILL.md
37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba  /home/samjin/.codex/skills/software-implementation/references/specification-and-implementation.md
ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0  /home/samjin/.codex/skills/software-implementation/references/testing-and-validation.md
d5733d9b057fa6cecebb9fd943b33347c3e4803e7525177542fd6d556dca57ef  /home/samjin/.codex/skills/software-implementation/references/language-profiles.md
d9ec69ca9d130e653643023167032c261537a71f0e944b95850f7ef6eb2beb2d  /home/samjin/.codex/skills/software-implementation/references/python-engineering.md
6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b  /home/samjin/.codex/memories/MEMORY.md
9fa2e873ba608253b6e3d2158e36baf02433a46e68071b76b5e961a7accec2d2  /usr/lib/python3.10/unittest/case.py
```

**Read:** the complete checker; the mutant runner’s classification, assembly, reset, recording and control logic, with its mutation definitions inspected; README and matrix; selected test bodies covering fixtures, malformed inputs, identity comparisons, client searches, collection, supervision and entry points; D4 §16.1; evidence §4.11 HC-1, §7, Appendix B’s status definition and C-16.1 rows; change-history dispositions and selected passages; profile 0.42; package 1.39’s review; D-147; the diagnostic JSON; and the mutation record’s provenance, classifier outcomes and selected catch/rerun records. A textual comparison with D4 0.35 found changes only to the title, Kind paragraph and companion bindings.

**Parts not read or requalified:** unrelated D4 and evidence contracts were not systematically reviewed. Substantial portions of the older encryption, hibernation, coredump and storage-topology test bodies were not reread. The full change-history reconstruction and every detailed mutant outcome were not audited. Accepted D1–D3 texts, ratification records, underlying feasibility-probe artifacts, live host configuration, physical storage and the proposed Python 3.12 deployment were not requalified. Supplementary methodology and Python sources were consulted selectively. Historical memory supplied review discipline, not current technical conclusions.

No checker, test, mutant or counterexample was executed. No file was created, edited, renamed or deleted. No writing Git command was run. Existing untracked workspace entries were left untouched.

**Independence:** I am outside the Claude family that authored the specification, evidence and mutant runner. I share the OpenAI family with GPT-6.1 Sol, which implemented the checker and tests. `AGENTS.md`, “Authority and routing,” states:

> “Same-model-family review is not independent review.”

This record therefore cannot supply the required independent review of those OpenAI-authored components.

## Serious Challenges

**No new Serious Challenge established in the inspected scope.**

SC39-EV-01 is closed by static inspection of the revised rule and implementation, supported by the author-retained classifier results. That is a bounded closure of the identified defect, not a proof that every possible Python traceback or future test arrangement is classified correctly.

The broader claim that **every package 1.39 obligation is closed is not established**. Independent review of the checker and tests from outside the OpenAI family, profile bindings and integration evidence remain outstanding in this package.

## SC39-EV-01: closure assessment

**Owner:** evidence 1.38 §4.11, HC-1(a).  
**Realization:** `tools/hostcheck/mutants.py`, `OUTWARD` and `from_body` at lines 193–208; deferred-exception controls at lines 412–415; `classify` beginning at line 295.

HC-1(a) now requires:

> “the first test-module frame is the test method itself”

and:

> “outward of it lie only unittest's route into a test body or a subtest”

The implementation checks both conditions before accepting a failure as occurring in the body. It also retains the inward rejection of unittest machinery other than assertion helpers.

### Previously failing cleanup trajectory

Package 1.39’s construction saved an exception raised and caught in the test method, then re-raised it from a registered cleanup. Its relevant traceback was:

```text
unittest testPartExecutor
→ unittest doCleanups
→ unittest _callCleanup
→ test-module deferred_cleanup
→ preserved test-method frame
```

The revised classifier rejects this traceback for two independently visible reasons:

1. The first test-module frame is `deferred_cleanup`, not the test method.
2. `doCleanups` and `_callCleanup` are not permitted outward frames.

The older body frame can no longer rescue the cleanup error. `body_failures` consequently excludes it, and `classify` cannot score it as a catch.

The teardown counterpart likewise contains `_callTearDown` and a test-module `tearDown` frame before the preserved method frame. It is rejected.

The added controls retain a saved exception, use the runner’s marker-only variant, and raise it only during cleanup or teardown under that variant. They exercise the previous defect without changing checker behavior. The retained run reports both as:

> “harness: no failure inside a behavioral test body”

These are reported author executions; I did not reproduce them.

### Regression boundaries inspected

| Path | Assessment |
| --- | --- |
| Ordinary body assertion | The ordinary unittest entry frames are allowed; assertion-helper frames remain allowed inward of the method. |
| Checker exception propagated through the body | Non-unittest checker frames do not themselves cause rejection. |
| Failing subtest directly in the body | The ordinary subtest route remains allowed; the retained positive controls report catches. |
| Setup or teardown failure | Their dispatch frames or first test-module frame prevent body classification. |
| Registered cleanup invoked by the body | `doCleanups`/`_callCleanup` inward of the method remain disallowed. |
| Saved exception re-raised after the body | The new outward and first-frame checks reject the package 1.39 constructions. |
| Timeout after an earlier checker call | `classify` rejects a timed-out run before inspecting recorded failures. |
| Blocking-wait mutations | The retained record identifies the direct `waitpid` seam assertions for both `reap` and `collect_uncollected`. |

The examined Python 3.10 unittest source supports these ordinary dispatch paths. This does not establish compatibility with an unexamined unittest implementation or modified runner.

## Differential attribution and evidence limits

I found no new concrete trajectory, within the inspected fixture and runtime assumptions, that makes the revised runner score a non-body failure as a catch.

The classifier still requires:

- A complete full-suite run with the control’s test count.
- A qualifying behavioral body failure.
- Recurrence with the same test, kind, exception, test-module line path and subtest fingerprint.
- Reruns containing exactly the selected failing test IDs.
- Completion of the corresponding unchanged-checker body without a recorded body failure or skip.

The directory reset prevents state retained in the runner-provided package, `TMPDIR`, `CODEX_HOME` and `CLAUDE_CONFIG_DIR` directories from carrying between runs.

These conditions do not prove causation. HC-1(a) explicitly says:

> “a catch is differential evidence under that stated assumption, not proof of causation”

It also explicitly limits fingerprint discrimination: different failures sharing the same fingerprint are not distinguished. State outside the reset directories and changes in the host remain excluded assumptions. Those limits must accompany reliance on the catch record.

`SupervisorTimeGuard` still starts its alarm before the inherited setup and restores it through cleanup. Its alarm message alone cannot identify what consumed the elapsed time. This is not a newly established false catch: the two blocking-wait mutations also have direct seam assertions, and their retained reruns report those assertions recurring against the mutants and completing against the unchanged checker.

## D4 §16.1 under D-147

**No additional production-host false reassurance was established in the inspected paths.**

The checker and tests have the same hashes as those bound by package 1.39’s review. D4 0.36 changes no substantive §16.1 rule.

The inspected realization preserves the material D-147 boundaries:

- Findings relying on dm-crypt carry the null-cipher residual, including the relevant hibernation path and text rendering of swap `OK`.
- systemd-coredump is never reported as keeping nothing. Apparent disabling settings or unreadable sources produce `UNKNOWN`; other warnings retain the possible-false-alarm explanation.
- A device presented through a local interface is reported as `INFO`, with physical backing explicitly unexamined.
- Synchronization, backup, administrator and client-record searches retain their stated search limits.
- Failed or unfinished checks become `UNKNOWN`; independently accepted results remain reportable.
- Message validation, size bounds and the acceptance deadline remain enforced by the supervisor.
- Account, group and device identities are compared numerically where required.

D-147(c) states:

> “where an unprivileged reading cannot establish a safe state, the result is `UNKNOWN` or a stated residual, not a closer emulation of the host's software.”

Nothing established in this review requires additional host-software emulation.

## Retained results and coverage

Static text inspection found:

| Item | Count or status |
| --- | --- |
| Unit-test methods | 196 |
| Reported unchanged control | 196 tests, passing |
| Reported classifier checks | 33 `classifier ok` lines |
| Reported mutant catches | 95 `caught by` lines |
| Reported `SURVIVED`, `HARNESS` or `classifier WRONG` outcomes | None found |

The mutation record binds the reviewed checker, tests, matrix and runner. Its reported results are consistent with the inspected repair. Hash agreement establishes artifact identity, not independent execution verification.

The diagnostic JSON identifies the reviewed checker, Python 3.10.12 and `2026-11-08T03:03:11+0000`—7 November in America/Chicago. Its eight warnings and zero unknowns agree with profile §3.1. It is a home-redacted diagnostic snapshot, not verification of the present host or qualification of the proposed Python 3.12 deployment.

Evidence Appendix B states:

> “**No status records execution**”

Accordingly, C-16.1’s `covered` labels describe designed evidence. The standalone tests and mutation record do not establish:

- Daemon startup, periodic and on-demand scheduling.
- HC-1(c)’s complete syscall tracer.
- One-time direct-entry notices.
- Restricted daemon logging.
- Exclusion of findings from every agent-facing result.

HC-1 expressly distinguishes the future tracer from the weaker standalone guards. These integration obligations remain applicable at their designated gate; their absence is not a new defect in this revision’s evidence design.

Materiality was assessed against truthful host-confidentiality reporting and defensible acceptance evidence. One supplied package was reviewed. No executable variants, experiments or subagents were used. The retained record contains 95 mutants and 33 classifier controls; earlier development, discarded variants and the complete selection history were not reconstructed. These counts must not be presented as the entire development search.

No D1 or D2 acceptance conclusion is drawn. No retention or projection behavior was changed.

## Disposition of package 1.39 findings and obligations

| Finding or obligation | Disposition |
| --- | --- |
| **SC39-EV-01: saved body exception re-raised by cleanup** | **Closed in the reviewed repair.** The whole-traceback and first-frame checks reject the construction; a negative classifier control and retained result cover it. |
| Corresponding deferred teardown failure | **Addressed.** Rejected by the same rule and covered by a separate control. |
| Preserve genuine body catches | **Supported within the inspected scope.** Positive controls remain catches in the retained record. |
| Preserve exclusion of timeout catches | **Closed in the inspected classifier.** A timeout cannot reach the catch predicate. |
| Detect both blocking-wait mutations without relying on a timeout | **Addressed.** Both retained catches include the direct nonblocking-wait seam tests. |
| Review of checker/tests outside their OpenAI implementer family | **Not closed by this package or this review.** |
| Profile bindings and Gate 0 prerequisites | **Remain open.** Profile 0.42 retains them. |
| Integrated HC-1 execution and proposed-runtime qualification | **Not established here.** Standalone Python 3.10 results do not supply them. |

Thus, **the package 1.39 technical defect is closed; complete acceptance closure is not established.**

## Decisions

| Object | Decision | Basis |
| --- | --- | --- |
| **D4 0.36, within the requested §16.1 scope** | **PASS** | Editorial successor to D4 0.35; no new material contradiction or production-conformance defect established under D-147. |
| **Evidence 1.38, HC-1 and the C-16.1 rows** | **PASS for the requested evidence-design review** | SC39-EV-01 is repaired, the required negative and positive controls are retained, and no new material evidence-method defect was established in the inspected scope. This does not mark designed integration cases executed. |
| **Checker and its tests as §16.1’s initial default** | **NO-PASS for independent acceptance on the supplied package** | No new technical blocker was established, and the prior mutation-classifier blocker is closed. However, the required review outside the OpenAI implementer family is not supplied by this record or established by the bound package. |

The checker decision is an **independent-acceptance gap**, not a claim that the reviewed checker is newly shown incorrect. The prohibition on execution is not itself the reason for that decision.

These decisions do not ratify candidates, qualify deployment or pass Gate 0. `AGENTS.md` identifies D4 0.22 and evidence 1.24 as the ratified pair; their ratification records were not re-audited here.

## Profile 0.42 and questions for the owner

Profile 0.42 remains **PROPOSED, unaccepted and unratified**. Its status states:

> “It binds nothing until the product owner accepts it after independent review.”

Gate 0 remains **not passed**. Profile §§3.5–3.6 and §6 retain the secondary-machine, site, endpoint and failure-domain bindings, OpenBao deployment, and dependent probes P-2, P-3, P-8 and P-10. The P-4 session-identity residuals and operational evidence remain open. The intention to disable `/swapfile` remains an intention rather than evidence of a completed change.

Questions for the owner:

1. Who will supply—or identify an existing applicable, hash-bound—review of the checker and tests from outside the OpenAI implementer family?
2. Which secondary machine, site, service endpoints and failure domains will bind the outstanding profile obligations, and when will the OpenBao deployment and dependent evidence be supplied?

No new host-policy decision is required by this review. Ratification and Gate 0 passage remain the owner’s decisions.

