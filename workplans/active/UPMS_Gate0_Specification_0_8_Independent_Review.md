# UPMS Gate 0 Specification Package 0.8 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this session.

**Date:** 6 November 2026, America/Chicago.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`, HEAD `7c2f6376b06b79f6c0111a8c8a6c0ac379a1047a`.

**Integrity:** Before substantive review, `sha256sum` verified the request’s supplied hash and all 13 files bound by its tables. All 14 checks matched. Completion verification repeated all 14 checks successfully. HEAD remained unchanged.

**Reviewed identities:** Paths are relative to `workplans/active/` unless otherwise indicated. Inclusion identifies inspected material; reading limits follow the table.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_0_8.md` | `b91412fcf2cdfa00c7ff6aa3f24a1014d3424467224759360f09b50f5cc81c1e` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_8.md` | `f189ef909a2846e2c8132d9e493889186253917778758e61af7e1f81a877f658` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_7.md` | `efae5aa1cd5873e23400ffdd9e023fcdc9badf0cfb0d47411c902c12dd30198b` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` | `465acb17e6c3f80637ec4a40470f9585ae134975cde545c6d1bcaa6df45041bf` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |
| `UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md` | `2f7d25814aaa045e95902a13d6e5feaaf8be418ac27b293e4627e90f43d77e58` |
| `UPMS_Gate0_Specification_0_7_Independent_Review.md` | `0f29d4591fdb7334d0945dd0187afddc74f53bf993987c469cbed923762ccc45` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_8_Change_History.md` | `7dec7556e2739cdd5d6d61d7f87bc600a691104225239d5f618a0f69e776e775` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_7.md` | `8ea9a02a038644af6dc402701ddc24b79a8436633f3a3493489f0587d4c48c24` |
| `UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md` | `99c54e534a2e610360eacc2ce70ca6b1892d610191c6c2ee1923958611b34b03` |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| `UPMS_D2_1_7_Independent_Review.md` | `9c6e96ad98f0fe13376c7c64552785d8eb24cb9d86f79e3b139655e54395a7c8` |
| Repository-root `AGENTS.md` | `9aa6e0b0d9b0fb92cfc629ed05da6b222d0150830f13e749d2799b4190e0e1e4` |
| Repository-root `workplans/README.md` | `cdc27b6789bef4ffe695da5991835d391d7a551b3047a19b9c904f3314f2c8cc` |
| Repository-root `history/SEMANTIC_EVOLUTION.md` | `fbcf0bc63d83e963e499ef86eebdaf572e6c267441e43c6986f8766bcc8e40e3` |

**Reading coverage and parts not read:** I read the request first, then `AGENTS.md`. I read evidence 0.8, its change history, the 0.7 review, D4 specification 0.7, profile 0.7, both ratification records, D-121/D-122 and proposed D-123 throughout. Evidence 0.7’s complete bytes were used for change reconstruction; it was not separately re-reviewed paragraph by paragraph.

The retrieval-and-scale annex and D2 1.7 were read throughout. D2’s numerical calculations were not independently reproduced.

Core inspection covered §§1.3–1.4, 4.2–4.3, 6.3–6.9, 7.3.6, 8.2, 9.1–9.6, 10.1–10.4, 10.5.1–10.5.3, 12.3–12.4, 14, the §15 invariant inventory and applicable Slice 1a-core scenarios, §15.2, §16, §§17.1–17.2 and §18.1. Other core material received heading/search inspection only or was not read.

D1 inspection covered §9, §11 and §§13–16. Other D1 sections were not freshly audited. The D2 1.7 review, workplan index and semantic history received targeted tension searches and inspection. The anonymous-review, checking, mathematics and Slice 4 annexes were not substantively reviewed. Original historical reviews other than package 0.7, native issues and original owner conversations were not exhaustively inspected. Embedded references were not recursively hash-verified.

No implementation, generator, dataset, installed Codex behavior, storage service, KMS deployment or backup installation was examined.

**Reviewer continuity:** I am the same reviewer and family as the reviews of packages 0.1 to 0.7, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques. **This review is not blind.** I am outside the author’s Claude family. Repeated exposure creates anchoring and common-mode limits. No subagents were used.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. The software-design and software-implementation review skills were applied.

**Evidence status:** Documentary falsification by Codex as an AI reviewer. Counterexample trajectories below describe possible concretizations, not observed implementation failures.

## 1. Serious Challenge

### SC-G0-01 — D3 and product-scope acceptance remains owner-open

D1 1.20 §11 marks the affected surfaces **“beyond the requested deliverable”**, including:

> the restore coverage line (D-65)

and:

> the "cites a withdrawn record" label (D-83)

The same list includes decision-status presentation. Core §17.2 states:

> Technical review cannot accept any of these on the owner's behalf.

The D1/core ratification, §3, says these surfaces:

> are not accepted by this record.

Core §§6.9 and 12.4 nevertheless require the affected decision presentation and restore disclosure.

**Counterexample trajectory:** D-123 remains undecided, or the owner rejects it without accepting a compatible alternative. Building the surfaces lacks the required product-scope acceptance; omitting them fails the required Slice 1a-core behavior.

**Consequence:** Acceptance of the affected deliverable remains blocked.

**Assessment of 0.8:** The evidence specification preserves the **[D-123]** blocking marks. Proposed D-123 remains **“not decided”**. The author has not purported to close this dependency.

**Bounded repair:** The owner must accept the exact three-surface scope proposed in D-123, accept a compatible revision, or route an alternative through D3, with a bound decision record.

**Status:** Open. No new Serious Challenge to accepted D1 meanings, the D2 method or the D3 architecture was established.

## 2. Findings by earliest owning domain

The three new findings concern **D4 evidence completeness**. The corresponding behavioral requirements already exist. They do not require changing a ratified parent.

### F-G0-32 — D4 evidence: suppression’s two-sided behavior is not exercised

**Affected:** Evidence §§4 and 8; D4 §§12.4 and 21; core §§6.6 and 16.

Core §6.6 requires:

> Suppression blocks proactive surfacing only; explicit authorized recall still returns the item with its status.

D4 §12.4 concretizes both sides:

> suppressed items leave `get_context`, `get_overview`, `discover` samples and `current_state` and `task_continuation` searches; explicit recall intents (`historical_recall`, `prior_discussion`, `explanation`) still return them with `status: suppressed`

It also names `lift_suppression`.

Evidence 0.8 contains no required suppression-and-lift trajectory. In particular, evidence §4.4 OV2 requires:

> Correct, delete and redact sources of hub lines; narrow a session grant

That does not exercise suppression. T46’s closure and supersession cases do not exercise it either. The inherited applicable parent scenarios do not supply the missing intent distinction.

**Counterexample trajectory:**

1. A readable event appears in both current-state retrieval and historical recall.
2. A concretization accepts `suppress` and records the control, but applies no suppression filter.
3. Every specified correction, deletion, redaction, conflict and grant-narrowing case can still behave correctly.
4. Suppressed content continues appearing in context and overviews.

A second plausible concretization filters suppressed items from **all** retrieval. It passes the same required trajectories but makes explicit recall lose retained evidence.

**Consequence:** The evidence specification can remain green while a named Slice 1a-core feature either fails to suppress proactive surfacing or improperly removes explicit recall.

**Bounded repair:** Add one deterministic lifecycle family through the real mutation, retrieval and projection owners:

- Establish the unsuppressed baseline.
- Suppress the item; check every proactive route named in D4 §12.4.
- Check the three explicit recall intents still return it with `status: suppressed`, and history preserves the control and payload.
- Lift suppression; check proactive eligibility returns.
- Require failure of both mutants: suppression ignored, and suppression treated as universal exclusion.

This uses the existing lifecycle and eligibility owners.

**Status:** New blocking evidence-specification omission.

### F-G0-33 — D4 evidence: summary failure handling has no required fault stimulus

**Affected:** Evidence §§2.3, 4.3 T144–T147 and 8; D4 §9.3; annex R6 item 5; D2 §3.4 item 5.

D2 §3.4 item 5 states:

> A missing, corrupt, incompatible or insufficiently current summary evaluates every atom **unknown**: the segment is searched or reported unevaluated, never skipped.

Annex R6 item 5 carries that obligation into the architecture. D4 §9.3 states:

> A segment whose summary or statistics are missing, corrupt or of an unknown version is searched exhaustively or reported unevaluated, never skipped

The evidence exercises publication/delta races, deletion/merge/rebuild agreement, analyzer-version mismatch and Boolean pruning logic. It does not require removing or corrupting a published summary or its statistics.

T146’s analyzer-version change is useful but different: an implementation can correctly reject old-version summaries while mishandling a missing or corrupt summary of the current version. T145’s sampled plans operate after its specified deletion/merge/rebuild sequences; those sequences need not produce a failed summary load.

**Counterexample trajectory:**

1. A published segment contains the sole eligible exact match for a rare term. Its canonical text and postings remain intact.
2. The segment’s current-version summary becomes missing or fails integrity verification.
3. A concretization converts the failed summary load into an empty dictionary.
4. It prunes the segment, reports execution complete and states absence.
5. T144–T147 can all pass when their required trajectories use intact current-version summaries except for the separately handled analyzer-version mismatch.

**Consequence:** A storage or metadata fault can turn unevaluated work into false absence without being discriminated by the required evidence. This violates the existing pruning-failure contract; it is not a defect in that contract.

**Bounded repair:** Extend the existing retrieval cases with independently injected missing, corrupt and incompatible summary/statistics fixtures. Keep a known canonical match in the affected segment. Require either exhaustive evaluation consistent with the reference matcher or explicit unevaluated coverage with no absence claim. Include a mutant that treats failed summary loading as an empty summary or silently skips the segment. Assert that the injected failure was encountered.

**Status:** New blocking evidence-specification omission.

### F-G0-34 — D4 evidence: missing and wrong client credentials are not tested

**Affected:** Evidence §§3–5; D4 §§3.2, 4.2 and 19; core §§4.2–4.3.

D4 §4.2 requires:

> An unauthenticated or wrongly authenticated connection gets `unauthenticated` and no other information.

D4 §3.2 separately requires checking the socket peer’s user ID and then authenticating the client credential. Core §4.3 requires transports to inherit authentication and scoping.

The evidence’s S-1 checks database grants and credential placement. T25 tests forged record fields and content-induced permission changes. T14 tests authorization of targets. None explicitly connects with an absent or wrong client credential and checks rejection at the actual authentication boundary.

**Counterexample trajectory:**

1. A concretization retains the socket permissions, database roles and all record-level authorization checks.
2. Its socket authentication path accepts the local peer as the owner without verifying the supplied secret.
3. The harness’s ordinary clients supply valid credentials, so the required cases behave correctly, including forged-field rejection and session-grant enforcement.
4. A client reaching the socket without the secret can nevertheless establish an owner connection.

**Consequence:** The required evidence does not discriminate the specified client-authentication guard. This is a concrete conformance gap; it does not imply that operating-system account isolation has been defeated.

**Bounded repair:** Add an authentication family against the real socket and `upmsd`: valid credential succeeds; absent and wrong credentials return only `unauthenticated`, reveal no memory or target metadata and commit no requested mutation. Separately exercise the wrong-peer-UID refusal of §3.2 where the harness can provide that boundary. Require rejection of a mutant that bypasses credential verification.

**Status:** New blocking evidence-specification omission.

## 3. Closure of F-G0-30 and F-G0-31

“Repaired” here means documentary closure of the named counterexample. No executable test was run.

### 3.1 F-G0-30 — repaired by RETRY-1(e)

Evidence §4.5 RETRY-1 now explicitly requires:

> **(e) delivery failure of an established result**

It exercises both the voided `delete_confirm` result and committed `record_coordination` result. It injects `release.before_commit`, then retries with missing and expired allocation references.

The oracle requires:

> after each of them the stored outcome, the result record's identity and its structured fields … are unchanged

It also requires the failpoint to have fired, no content written by the send owner, a final successful delivery under current eligibility and allocation accounting, and no duplicate effect.

This supplies the missing composition from the 0.7 counterexample:

1. Establish the durable mutation result.
2. Fail its subsequent delivery.
3. Inspect preservation of the durable outcome and structured result.
4. Retry normally and recover that original result.

A mutant that replaces the original outcome with the delivery error now fails an explicit assertion. Both the fresh-preview/token identity and committed-record identities are protected.

**Disposition:** F-G0-30 is repaired at the evidence-specification level. The associated F-G0-28 behavioral repair remains intact.

### 3.2 F-G0-31 — repaired by independent BULK-1 boundary fixtures

Evidence §4.5 BULK-1 now independently exercises the D4 §12.6 classifier:

| Fixture | Required classification | Defect discriminated |
| --- | --- | --- |
| Plan-selected 3 revisions from a larger scope | Delayed | Plan-selection condition omitted |
| Explicit partial-scope 100 units | Immediate | `≥ 100` substituted for `> 100` |
| Explicit partial-scope 101 units | Delayed | Size condition omitted |
| Explicit whole scope containing 5 units | Delayed | Whole-scope condition omitted |
| Explicit partial-scope 5 units | Immediate | Small explicit partial deletion incorrectly delayed |

The delayed fixtures must be scheduled, cancellable and unexecuted before `execute_at`. The original restart/retry, cancellation, changed-target and unchanged-execution trajectories remain.

The conditions are now isolated rather than jointly satisfied by the 1,000-revision positive fixture.

**Disposition:** F-G0-31 is repaired at the evidence-specification level. The associated F-G0-29 behavioral repair remains intact.

## 4. Change fidelity and coverage assessment

### 4.1 The change map reconstructs exactly

I applied all four `Was` → `Now` replacements in order, entirely in memory. Each old passage occurred exactly once. The reconstructed bytes were identical to evidence 0.8 and produced its bound SHA-256.

The only changes are:

1. Title/version.
2. Revision-description paragraph.
3. BULK-1.
4. RETRY-1.

**No unmapped edit was found.** The unchanged D4 and profile identities match the 0.7 review.

This establishes edit identity, not semantic sufficiency.

### 4.2 The specification does not yet discriminate every Slice 1a-core obligation

The retained case inventory provides substantial coverage:

| D4 surface | Specified evidence | Assessment |
| --- | --- | --- |
| Capture, classes, identity and durability | S-1/S-2/S-5, T10, T64, T64-sum, T25(a), C-1/C-2, ML-1 | Named deterministic coverage retained |
| Authentication and sessions | I-1, T63; structural checks | Missing credential-refusal discriminator: F-G0-34 |
| Eligibility, release and ancestry | T14, AC7, T63, T02, T111, T148/T167, F1-man, I-2 | Named coverage retained |
| Indexing, exact routes and coverage | T141–T147, T60/T62, T163–T166, CAP-1, O4, P-RES | Summary-failure path omitted: F-G0-33 |
| Allocation and combined output | T17, I-6, RETRY-1 | Renewed allocations and mutation delivery failure now explicitly covered |
| Coordination and overview | T36, T46, T55, DEC-1, T56, OV2, TE-02 | Named coverage retained; affected presentation awaits D-123 |
| Suppression | No explicit lifecycle/intent family | Missing discriminator: F-G0-32 |
| Correction, redaction, deletion and purge | T02, T03(a), T04, T84, T153–T155, T168, BULK-1, PURGE-M | Named coverage retained; bulk classifier repaired |
| Recovery and compatibility | T13, T156, T16(a), RL-1 | Detailed failure-cut coverage retained; restore presentation awaits D-123 |
| Retention and surviving metadata | S-6, T97, T112, H1-anc, D2-status | Named coverage retained |
| Comparative evaluation and rate qualification | §§6.1–6.9 | Procedures retained; values and qualification claims remain owner-bound |

“Named coverage retained” does not mean those cases were executed or that every contract branch has been proved covered. The three findings establish that the stronger completeness claim is false.

The existing adaptations retain their limits: single-scope T56 does not qualify 50-scope assembly; rule extraction does not qualify semantic-polarity extraction; T150’s coordination operation does not qualify later inference operations; current tag cases do not qualify vocabulary or adapters.

**F621-01:** T148/T167 still separates the same-resource-outcome case from the resource-outcome boundary. The required documentary qualification is retained. It supplies no executed closure.

### 4.3 Repair the coverage basis, not only the latest named rows

The requested RETRY-1 and BULK-1 repairs are adequate. The additional omissions existed in the unchanged evidence text; they are not regressions introduced by 0.8. My earlier review did not identify them.

The common evidence problem is that the §8 invariant-to-case inventory is being used beyond what its concrete stimuli discriminate. A case’s inherited obligation does not itself cause the necessary state or fault to occur.

Before another readiness claim, reconcile the finite Slice 1a-core D4 contracts against actual required stimuli and assertions, including lifecycle distinctions and failure behavior. This can remain a bounded review of the existing specification and cases. No new product component, registry or upstream contract is justified by these findings.

## 5. Recorded tensions and evidence limits

The tension search covered the bound package and 0.7 review; current ratifications and relevant owner decisions; D1 §§13–16; D2’s status, hand-off and open questions; targeted D2 1.7 review entries; and workplan-index and semantic-history entries for the retrieval challenge and ratification.

No native issue tool was available in the discovered tools. Native issues and original owner conversations were outside coverage.

| Recorded subject and asserter | Inspected status and present limit |
| --- | --- |
| SC-G0-01, Codex AI reviewer | Owner-open. Proposed D-123 and the current package preserve that dependency. |
| F-G0-30/F-G0-31, Codex AI reviewer | Claude’s change-history dispositions checked against operative 0.8 text; documentary repairs established in §3 above. |
| Earlier F-G0 findings, Codex AI reviewer | Their standing assessments were read in the 0.7 ledger and checked through current operative text where material here. Original historical chains were not wholly reaudited. |
| F621-01, Codex AI reviewer | Open under the ratification; required T148/T167 qualification retained. No execution supplied. |
| SC-D216-01 and earlier D2 findings, Codex AI reviewer | The 1.7 review records technical closure, followed by owner ratification. This review did not reproduce the historical numerical analyses. |
| D-101 adequacy challenge, attributed to Claude on the owner’s expanded requirement | D1 §13 and repository history retain its larger-profile scope. Pilot review supplies no larger-profile qualification. |
| Declaration reliability and carried coverage | D1 §15 and annex R18 retain empirical obligations; the current procedures supply no measured reliability. |

These are revision-scoped records and assessments, not substitute acceptance authority. The search is not an omission-free historical audit.

Only integrity checks, read-only repository-identity queries, textual inspection/search and in-memory change reconstruction were executed. No UPMS contract test, benchmark, generator audit, user study or realized scientific outcome was produced, run or reviewed.

This review prepares documentary gate evidence. Its null envelope covers textual conformance, specified test discrimination and constructed counterexamples. Implementation behavior, runtime feasibility, empirical reliability, actual mutation detection and comparative benefit remain unexamined.

One evidence revision was assessed against its predecessor and operative parents. No executable product variant was selected. Earlier author search and selection history remain unverified beyond the inspected records.

The materiality basis is preservation of retained evidence, authentication, truthful absence and coverage, mutation outcomes, deletion controls and valid gate decisions. This review changes no retention policy or product inspection surface.

No file was edited, created, renamed or deleted. No writing Git command was run. The invoking process is responsible for saving this record verbatim.

## 6. Gate 0 decisions

| Deliverable | Decision | Basis |
| --- | --- | --- |
| **Evidence specification 0.8** | **NO-PASS** | F-G0-30 and F-G0-31 are repaired, but F-G0-32–34 leave required behavior underdiscriminated. D-123 also remains pending for marked cases. |
| **D4 specification 0.7** | **PASS, conditional only on the owner accepting the exact three-surface scope proposed in D-123** | Standing documentary decision retained. No new blocking behavioral defect was established. The condition remains unsatisfied. |
| **Pilot profile 0.7** | **NO-PASS** | Material owner bindings and mandatory Gate 0 feasibility evidence remain absent. |

The D4 decision concerns the specification text as a Gate 0 deliverable. It does not accept the profile, satisfy specification-freeze feasibility, authorize implementation or pass Gate 0. A different owner disposition of SC-G0-01 requires affected review.

Unexecuted Gate 1 cases are expected in a Gate 0 **test specification**. Missing Gate 0 feasibility is a separate blocker. Profile §6 explicitly states:

> **None has been run.**

Core §16 requires feasibility evidence bound to the accepted slice and profile. Core §18.1 places concrete KMS, backup and restore feasibility before specification freeze. Procedures alone do not satisfy those requirements.

## 7. Questions for the owner

1. **Inspection scope:** Do you accept the exact scope proposed in D-123? Otherwise, which compatible boundary should D3 adopt?
2. **Recovery instance:** Which secondary services, locations, endpoints and failure domains are bound, including surviving KMS state and credentials sufficient to recover the recovery-log key?
3. **Host and workload:** Which disk-encryption state, capacity allocation and interpretation, pilot lifecycle workload and maintenance concurrency are accepted?
4. **Capture and grants:** After feasibility evidence, which capture path, session interpretation and default session grant should be bound?
5. **Runtime viability:** If P-6 cannot establish remaining-input reporting and complete per-input reservation/accounting, which D2/D3 compatibility decision should follow?
6. **Feasibility execution:** Once the instance is concrete, is the installation/download and secondary/KMS probe work authorized?
7. **Qualification scope:** After calibration, which class, language and workload-family claims must qualify, at which owner-set limits and with which generation and adjudication resources?

F-G0-32–34 are author-repairable evidence work under existing contracts. SC-G0-01, instance choices, authorization for feasibility work and the eventual qualification claims remain with the owner.

**Gate 0 remains unpassed.**

