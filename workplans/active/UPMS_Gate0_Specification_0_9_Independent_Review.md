# UPMS Gate 0 Specification Package 0.9 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this session.

**Date:** 6 November 2026, America/Chicago.

**Reviewed file identities:** Paths are relative to `workplans/active/` unless otherwise indicated. Reading limits follow the table.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_0_9.md` | `fbb7827dfdd8fa9af11f78e63ab609bbdc9b2b4f3d7e73e04e5c38fd20047e9d` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_9.md` | `3f79e81e043f49eecdd28717b123ca4d34a35a58d62edebdcc17437a6c72c177` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_7.md` | `efae5aa1cd5873e23400ffdd9e023fcdc9badf0cfb0d47411c902c12dd30198b` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` | `465acb17e6c3f80637ec4a40470f9585ae134975cde545c6d1bcaa6df45041bf` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |
| `UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md` | `2f7d25814aaa045e95902a13d6e5feaaf8be418ac27b293e4627e90f43d77e58` |
| `UPMS_Gate0_Specification_0_8_Independent_Review.md` | `ddc860429814e68ecf3139ad2a01ace6dd8ae9a9ee7986e5e946c06c8e74ff9f` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_9_Change_History.md` | `216524b68f9d88164e834a11d335c98cb6720aabb3b1a5703eca125a16e86efb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_8.md` | `f189ef909a2846e2c8132d9e493889186253917778758e61af7e1f81a877f658` |
| `UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md` | `99c54e534a2e610360eacc2ce70ca6b1892d610191c6c2ee1923958611b34b03` |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| `UPMS_D2_1_7_Independent_Review.md` | `9c6e96ad98f0fe13376c7c64552785d8eb24cb9d86f79e3b139655e54395a7c8` |
| Repository-root `AGENTS.md` | `9aa6e0b0d9b0fb92cfc629ed05da6b222d0150830f13e749d2799b4190e0e1e4` |
| Repository-root `workplans/README.md` | `cdc27b6789bef4ffe695da5991835d391d7a551b3047a19b9c904f3314f2c8cc` |
| Repository-root `history/SEMANTIC_EVOLUTION.md` | `fbcf0bc63d83e963e499ef86eebdaf572e6c267441e43c6986f8766bcc8e40e3` |

**Reading coverage and parts not read:** I read the request first, then `AGENTS.md`. Evidence 0.9, its change history, the 0.8 review, D4 specification 0.7, profile 0.7, both ratification records, D-121/D-122 and proposed D-123 were inspected throughout. Evidence 0.8’s complete bytes were used for change reconstruction; it was not independently re-reviewed paragraph by paragraph.

The retrieval-and-scale annex and D2 1.7 were read throughout. D2’s numerical calculations were not reproduced.

Core inspection covered §§1.3–1.4, §4.2 and selected §4.3 material, §5.4, §§6.3–6.9, §§8.1–9.6, §§10.1–10.5.5, §§11.1–11.3, §§12.3–12.5, §13, §14, the §15 invariant inventory and selected applicable scenarios, §15.2, §16, §§17.1–17.2 and §18.1. Other core sections received heading/search inspection only or were not freshly audited.

D1 inspection covered §9, §11 and §§13–16. Other D1 material was not freshly audited. The D2 1.7 review, workplan index and semantic history received targeted tension searches and inspection. The anonymous-review, checking, mathematics and Slice 4 annexes were not substantively reviewed. Original reviews of packages 0.1–0.7 and the original historical review chains were not re-read. Native issues and original owner conversations were outside coverage. Embedded references were not recursively hash-verified.

No implementation, generator, dataset, installed Codex integration, storage service, KMS deployment or backup installation was examined.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`, HEAD `570c53ffe0e12304c9c2686c06193ea11170777c`.

**Integrity:** Before substantive review, `sha256sum` verified the request’s supplied hash and every file bound by its tables: all 14 checks matched. Completion verification repeated all 14 checks successfully. HEAD remained unchanged.

**Reviewer continuity:** I am the same reviewer and family as the reviews of packages 0.1 to 0.8, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques. **This review is not blind.** I am outside the author’s Claude family. Repeated exposure creates anchoring and common-mode limits. No subagents were used.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. The software-implementation and software-design review skills were applied.

**Evidence status:** Documentary falsification by Codex as an AI reviewer. The counterexamples below describe possible concretizations, not observed implementation failures.

## 1. Serious Challenge

### SC-G0-01 — Product-scope acceptance remains owner-open

D1 1.20 §11 marks the affected inspection surfaces:

> beyond the requested deliverable

Its list includes the restore coverage line, decision-status presentation and:

> the "cites a withdrawn record" label (D-83)

Core §17.2 states:

> Technical review cannot accept any of these on the owner's behalf.

The D1/core ratification, §3, says the marked surfaces:

> are not accepted by this record.

Core §§6.9 and 12.4 nevertheless require the affected behavior.

**Counterexample trajectory:** The owner leaves D-123 undecided or rejects it without accepting a compatible alternative. Implementing the surfaces lacks the required product-scope acceptance; omitting them fails required Slice 1a-core behavior.

**Consequence:** Acceptance of the affected deliverable remains blocked.

**Assessment of 0.9:** The evidence specification retains its **[D-123]** blocking marks. Proposed D-123 remains **“not decided”**. The revision does not claim authority to resolve this dependency.

**Bounded repair:** The owner accepts the exact three-surface scope proposed in D-123, accepts a compatible revision, or routes an alternative through D3, with a bound decision record.

**Status:** Open. No new Serious Challenge to accepted D1 meanings, D2 1.7 or core 6.21 was established.

## 2. Findings by earliest owning domain

All six new findings concern **D4 evidence coverage under existing contracts**. They do not establish a need to change the accepted parents.

### F-G0-35 — D4 evidence: operation-specific write guards remain incompletely exercised

**Affected:** Evidence §4.6 T150, §4.7 GRANT-1/SUPP-1 and §8.1; D4 §§4.4, 8.4 and 19.

D4 §8.4 requires:

> Record-writing operations issued from an agent session (`save_note`, `record_coordination`, `close_coordination`, `save_checkpoint`, `add_rendering`) **require** a `declarations` field; a call without it is refused with `declarations_required`

T150 stimulates that guard only through `record_coordination`. The other write cases exercise valid writes or different faults.

D4 §4.4’s default grant includes:

> correct, suppress, redact and delete records **this session wrote**

GRANT-1 tests correction, redaction and deletion across own-session, direct-entry and other-session records. It omits suppression. SUPP-1 tests suppression’s retrieval effects, without requiring the cross-session authorization distinction.

**Counterexample trajectories:**

1. A concretization enforces declarations on `record_coordination`, but `save_note` accepts a missing field. T150 and the valid note-writing cases can pass.
2. A concretization correctly restricts correction, redaction and deletion, but authorizes `suppress` using scope-level write alone. GRANT-1 can pass while a session suppresses another session’s readable record.

**Consequence:** The map presents the declarations and session-grant contracts as covered while plausible operation-specific bypasses remain undiscriminated.

**Bounded repair:** Extend the existing cases into finite operation matrices. Exercise missing, explicit-empty and unreadable-referent declarations through each of the five named write operations. Add suppression and lifting under the applicable own-session and foreign-record grants, preserving the lifecycle assertions of SUPP-1. Require mutants that bypass one operation’s guard while leaving the others correct.

**Status:** Blocking evidence omission.

### F-G0-36 — D4 evidence: processing crash and retry provenance has no required trajectory

**Affected:** Evidence §4.3 F1-man and §8.1’s §9.2 mapping; D4 §9.2; core §§5.4, 8.4 and 13.

D4 §9.2 states:

> a crash leaves the attempt `uncertain` and a retry is a new attempt.

Core §5.4 requires:

> Attempts and outputs are separate immutable records. A timeout or crash never synthesizes completion. Reprocessing has a new identity.

F1-man runs embedding and language-identification jobs and checks manifest ordering and output lineage. It does not require crashing a submitted processing attempt, restarting it, and inspecting the two attempts’ identities and outcomes. T10’s outbox failure does not require those processing-record assertions.

**Counterexample trajectory:**

1. Healthy jobs commit their manifests first and propagate classes and tags correctly.
2. A worker crashes after receiving input but before recording completion.
3. Restart code marks the old attempt completed or reuses its identity for the retry.
4. Every specified healthy F1-man assertion and outbox-watermark assertion can still pass.

**Consequence:** Processing history can falsely erase uncertainty or merge separate attempts, weakening the retained evidence of what processing occurred.

**Bounded repair:** Extend F1-man with a controlled crash after input receipt and before outcome publication. Assert that the original attempt remains recorded as uncertain, no completion is fabricated, and the retry has a distinct identity with its own manifest and outcome. Require mutants that synthesize completion or reuse the first attempt’s identity. Establish that the crash boundary was reached.

**Status:** Blocking evidence omission.

### F-G0-37 — D4 evidence: detecting wrong pruning does not test the required containment response

**Affected:** Evidence §4.3 T145–T147, §4.7 SUMM-1 and §8.1; D4 §9.3; annex R6 item 8; D2 §3.4.

D4 §9.3 states:

> A false-negative prune, detected by the reference matcher (evidence specification T145) or in operation, stops pruning on that summary type and is recorded as an incident (R6 item 8).

Annex R6 item 8 requires:

> pruning on that summary type stops, and the incident is recorded

T145 checks agreement. SUMM-1 checks handling of missing, integrity-failing and incompatible metadata. Neither requires exercising the response **after a false-negative prune has been detected**.

**Counterexample trajectory:**

1. Ordinary publication, merge, version and damaged-summary cases behave correctly.
2. A detected false-negative prune is reported by the reference comparison.
3. The concretization records only a test failure, or logs the discrepancy, while continuing to prune with the implicated summary type.
4. The required agreement tests can reject the original bad result without discriminating the missing containment behavior.

**Consequence:** The suite tests the pruning defect but leaves the specified response to that defect unqualified. Further false absence remains possible after detection.

**Bounded repair:** Add a fault-input case that produces a known false-negative prune and reaches the real detection/incident path. Assert the incident record and subsequent cessation of pruning on that summary type; subsequent searches must evaluate the affected work or report it unevaluated. Require a mutant that records the discrepancy but continues pruning. This adds evidence for the existing response, not a new monitoring service.

**Status:** Blocking evidence omission.

### F-G0-38 — D4 evidence: traversal truncation is reported without asserting conservative deletion behavior

**Affected:** Evidence §4.3 T17/O4 and §4.5 T03(a); D4 §16; core §§9.4, 12.4 and 13.

D4 §16 requires:

> a truncated traversal treats what it did not reach as affected for deletion and as excluded for lineage, and says so

Core §9.4 states:

> A bounded traversal failure contains the affected scope.

T17 does stimulate ancestry fan-out above the limit, but its corresponding oracle is only:

> bounded traversal reported

O4 checks the coverage dimension. T03(a) checks ordinary deletion propagation with stale indexes and caches. No required composition puts an affected derived representation beyond the exhausted traversal frontier and checks that it cannot subsequently be released.

**Counterexample trajectory:**

1. A source has enough derived representations to exceed the traversal bound.
2. Deletion visits the bounded prefix and reports truncation.
3. Unvisited representations remain eligible because the implementation treats the frontier as unaffected.
4. T17’s reporting assertion passes; ordinary finite deletion-propagation cases also pass.

**Consequence:** A truthful truncation label can coexist with disclosure through an unvisited derived representation.

**Bounded repair:** Extend the existing fan-out fixture with a confirmed deletion or correction and an affected derived representation beyond the frontier. Assert conservative containment and no subsequent affected release, including through stale serving structures. Preserve the distinction between blocking derived forms and deleting authored descendants. Require a mutant that reports truncation but treats the unvisited frontier as safe.

This finding does not import the later slice’s lineage-exclusion feature into Slice 1a-core; deletion containment is already required here.

**Status:** Blocking evidence-oracle omission.

### F-G0-39 — D4 evidence: the processing sweep reservation has no discriminator

**Affected:** Evidence §8.1’s §16 mapping; D4 §16; annex R15; D2 §8.

D4 §16 states:

> At least 20% of processing capacity sweeps unprocessed spans by age (R15).

D2 §8 item 2 requires a reserved background share:

> so that unpopular spans are not starved.

The §8.1 map assigns §16 to T17, CAP-1 and T166. Those cases check overflow, backpressure, traversal reporting, candidate/time caps and escalation. They do not require an aged unprocessed population competing with a continuing supply of higher-priority ordinary work, or measure the reserved sweep share.

**Counterexample trajectory:**

1. Explicitly requested processing and all finite fixture jobs complete correctly.
2. Under sustained ordinary demand, the scheduler gives the age sweep no capacity.
3. Unpopular spans remain unprocessed indefinitely.
4. T17 can still report backpressure and preserve barrier/purge capacity; the other mapped cases are unaffected.

**Consequence:** The specified scheduler can violate its anti-starvation contract while the mapped cases remain green.

**Bounded repair:** Add a bounded scheduler case with aged unprocessed spans and sustained competing ordinary work, under the bound workload. Measure the sweep allocation using a declared capacity accounting unit and assert the specified reservation, while preserving barrier and purge priority. Require a mutant with the sweep disabled or starved.

This does not require moving Slice 2’s T161 processing-window scenario into this slice. It tests the reservation already specified for Slice 1a-core.

**Status:** Blocking evidence omission.

### F-G0-40 — D4 evidence: continuation-token session binding is not tested

**Affected:** Evidence §4.7 TOKEN-1 and §8.1; D4 §10.9.

D4 §10.9 states:

> Continuation tokens are authenticated encryptions bound to principal, session, plan, snapshot and page position

TOKEN-1 tests another principal, expiry and changed eligibility. It does not present a still-valid token from another session of the **same principal**.

**Counterexample trajectory:**

1. A concretization authenticates tokens, checks principal and expiry, and revalidates current eligibility.
2. It omits session binding.
3. Session B presents session A’s unexpired continuation token under the same human principal.
4. Every required TOKEN-1 negative case can pass, while the cross-session continuation is accepted.

**Consequence:** A separately specified token boundary remains unqualified. Principal binding cannot substitute for session binding, including when sessions belong to one conservative context-sharing group.

**Bounded repair:** Extend TOKEN-1 with two sessions of the same principal and a valid continuation issued to only one. Assert refusal when the other presents it, and successful ordinary continuation by its issuing session. Require a mutant that omits session binding while preserving principal, expiry and eligibility checks. Include the other declared token-binding dimensions in the reconciliation rather than assuming they follow from encryption.

TOKEN-1 should also distinguish its invalid-token cases from its final changed-eligibility case: **“All refused”** followed by **“the last revalidates and omits the item”** leaves that subcase’s expected response unclear.

**Status:** Blocking evidence omission; accompanying oracle wording needs clarification.

## 3. Closure of F-G0-32 to F-G0-34

“Repaired” below means that the operative specification closes the named documentary counterexample. No case was executed.

| Finding | Operative repair | Disposition |
| --- | --- | --- |
| **F-G0-32: suppression’s two-sided behavior** | SUPP-1 establishes visibility, suppresses, checks all named proactive routes, checks the three explicit recall intents with `status: suppressed`, inspects history and unchanged payload, then lifts suppression. It names both ignored-suppression and universal-exclusion mutants. | **Repaired.** F-G0-35 concerns the separate authorization guard. |
| **F-G0-33: summary-load failure** | SUMM-1 independently injects missing, integrity-failing and unknown-version summaries, plus damaged statistics, with a sole known match. It requires the fault to be encountered and either exhaustive agreement or unevaluated coverage without absence. | **Repaired.** F-G0-37 concerns the separate response after a false-negative prune is detected. |
| **F-G0-34: absent/wrong client credentials** | AUTH-1 exercises valid, absent and wrong credentials at the real socket and `upmsd`, plus a wrong credential through MCP. It requires no information or mutation on failure and names the credential-bypass mutant. | **Repaired.** The other-UID subcase remains an execution obligation; inability to provide that boundary must be recorded as a gap under §§1 and 7. |

The closures are substantive. The new findings do not reopen the same counterexamples under different names.

## 4. Change fidelity and reconciliation assessment

### 4.1 The change history reconstructs exactly

I applied E.9.1 through E.9.12, in order, entirely in memory. Each `Was` passage occurred exactly once at its replacement step. The reconstructed bytes matched evidence 0.9 exactly and produced:

`3f79e81e043f49eecdd28717b123ca4d34a35a58d62edebdcc17437a6c72c177`

**No unmapped edit was found.** The D4 specification and profile retain their bound 0.7 identities.

### 4.2 Earlier repairs remain present

The changes preserve the prior detailed cases for release/send races, recovery-log decisions, restore/retry identity, combined allocation accounting and bulk-deletion classification.

In particular:

- **F-G0-30:** RETRY-1(e) still forces delivery failure after establishing the durable mutation result, checks preservation of the structured result and identities, then retries successfully.
- **F-G0-31:** BULK-1 still isolates plan selection, the 100/101-unit boundary and whole-scope deletion, alongside restart, cancellation and execution-time revalidation.
- **F621-01:** T148/T167 still separates equal-resource outcomes from the resource-outcome boundary and preserves honest status reporting.

No regression in those inspected repairs was established. Their presence is not executed qualification, and the original historical chains were not wholly reaudited.

### 4.3 Section coverage does not establish contract coverage

Evidence §8.1 introduces its table as:

> Every contract section of the D4 specification 0.7 and the cases that stimulate it.

The table improves navigation and exposes more obligations than the former invariant-only map. It still maps **sections containing several contracts** to cases covering only some of their behavior.

The following contracts remain without the required stimulus, assertion and discriminatory mutant combination:

| D4 contract | Current mapping | Missing discriminator |
| --- | --- | --- |
| §§4.4/19: suppression within session grant | GRANT-1, SUPP-1 | Suppression across record-writing sessions: F-G0-35 |
| §8.4: declarations on all five named agent write operations | FRAME-1, T150 | Negative guard cases through the other operations: F-G0-35 |
| §9.2: uncertain crashed attempt and separately identified retry | F1-man and retrieval cases | Submitted-job crash/restart with persisted attempt inspection: F-G0-36 |
| §9.3: incident recording and stopping implicated pruning | T144–T147, SUMM-1 | Post-detection containment response: F-G0-37 |
| §16: conservative treatment of unvisited deletion ancestry | T17, CAP-1, T166 | Affected representation beyond the frontier cannot be released: F-G0-38 |
| §16: reserved age sweep | T17, CAP-1, T166 | Competing work with measured sweep allocation: F-G0-39 |
| §10.9: continuation bound to session | TOKEN-1, T14, T149 | Same-principal, different-session token presentation: F-G0-40 |

These counterexamples falsify the stronger claim in the opening paragraph that 0.9:

> reconciles every D4 contract with a case that actually stimulates it

This is a bounded set of demonstrated omissions, not proof that every other contract branch is covered.

The repair should remain within the existing evidence specification and enforcing owners. Extend case families and map the individual guard or transition each extension exercises. No new product registry, wrapper or upstream state machinery is justified.

## 5. Recorded tensions and evidence limits

The tension search covered the bound package and 0.8 review; both current ratification records and relevant owner decisions; D1 §§13–16; D2’s conditions, qualification procedure, hand-off and open questions; targeted D2 1.7 review entries; and retrieval/ratification entries in the workplan index and semantic history.

No native issue search/list tool was available among the discovered tools. Native issues and original owner conversations were not inspected.

| Recorded subject and asserter | Inspected status and present limit |
| --- | --- |
| SC-G0-01, Codex AI reviewer | Owner-open; the current package and proposed D-123 preserve the dependency. |
| F-G0-32–34, Codex AI reviewer | Claude’s dispositions checked against operative 0.9 text; documentary repairs established in §3. |
| F-G0-30/31 and earlier repairs, Codex AI reviewer | The 0.8 review’s assessments and current operative cases were inspected; no executed closure supplied. |
| F621-01, Codex AI reviewer | Open under the ratifications; required documentary qualification retained in T148/T167. |
| SC-D216-01 and earlier D2 findings, Codex AI reviewer | The D2 1.7 review records technical closure, followed by owner ratification. Original numerical and historical analyses were not reproduced. |
| D-101 adequacy challenge, attributed to Claude on the owner’s expanded requirement | D1 §13 and repository history retain its larger-profile scope. This pilot review supplies no larger-profile qualification. |
| Declaration reliability and carried coverage | D1 §15 and annex R18 retain empirical obligations; the specification supplies procedures, not measured reliability. |

These records retain their revision scope and asserter identities. Their presence, or an author’s disposition, does not independently settle their applicability.

Only read-only identity/integrity checks, textual inspection/search and in-memory change reconstruction were executed. No UPMS contract test, benchmark, generator audit, user study or realized scientific outcome was produced, run or reviewed.

This review prepares documentary gate evidence. Its examined envelope is textual conformance, specified test discrimination, change fidelity and constructed counterexamples. Implementation behavior, runtime feasibility, actual mutation detection, empirical reliability and comparative benefit remain unexamined. Materiality was assessed against authentication, retained provenance, deletion containment, truthful retrieval and valid gate decisions.

One candidate evidence revision was assessed against its predecessor and operative parents. No executable product variant was selected. Earlier author search and selection history remain unverified beyond the inspected records.

No retention policy or product inspection surface was changed. No file was edited, created, renamed or deleted. No writing Git command was run. The invoking process is responsible for saving this record verbatim.

## 6. Gate 0 decisions

| Deliverable | Decision | Basis |
| --- | --- | --- |
| **Evidence specification 0.9** | **NO-PASS** | F-G0-32–34 are repaired, but F-G0-35–40 leave existing contracts underdiscriminated. The reconciliation claim is not established. D-123 also remains pending for marked cases. |
| **D4 specification 0.7** | **PASS, conditional only on the owner accepting the exact three-surface scope proposed in D-123** | Standing documentary decision retained. No new blocking behavioral defect was established in the specification itself. The condition remains unsatisfied. |
| **Pilot profile 0.7** | **NO-PASS** | Material owner bindings and mandatory Gate 0 feasibility evidence remain absent. |

The D4 decision concerns the specification text as a Gate 0 deliverable. It does not accept the profile, satisfy specification-freeze feasibility, authorize implementation or pass Gate 0. A different owner disposition of SC-G0-01 requires affected review.

Unexecuted Gate 1 cases are expected in a Gate 0 **test specification**. Their future execution is distinct from the feasibility evidence required at Gate 0. Profile §6 states:

> **None has been run.**

Core §16 requires evidence bound to the accepted slice and profile. Core §18.1 requires concrete KMS, backup and restore feasibility before specification freeze. Procedures alone do not satisfy those requirements.

## 7. Questions for the owner

1. **Inspection scope:** Do you accept the exact three-surface scope proposed in D-123? If not, which compatible boundary should D3 adopt?
2. **Recovery instance:** Which secondary services, endpoints, locations and shared failure domains are bound, including surviving KMS state and credentials sufficient to recover the recovery-log key?
3. **Host and workload:** Which disk-encryption state, capacity allocation and interpretation, lifecycle workload and maintenance concurrency are accepted?
4. **Capture and grants:** After the feasibility probes, which capture path, session interpretation and default session grant should be bound?
5. **Runtime viability:** If P-6 cannot establish remaining-input reporting and one complete allocation/accounting boundary per model input, which D2/D3 compatibility decision should follow?
6. **Feasibility work:** Once the instance is concrete, is the installation/download and secondary/KMS probe work authorized?
7. **Qualification scope:** After calibration, which class, language and workload-family claims must qualify, at which owner-set limits and with which generation and adjudication resources?

F-G0-35–40 are author-repairable evidence work under existing contracts. Owner decisions cannot substitute for those discriminators. Product-scope acceptance, instance bindings, feasibility authorization and eventual qualification claims remain with the owner.

**Gate 0 remains unpassed.**

