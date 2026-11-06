# UPMS Gate 0 Specification Package 0.6 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this session.

**Date:** 6 November 2026, America/Chicago.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`, HEAD `b82f54e7207037fec3726367c0318302ff5d236e`.

**Integrity:** Before substantive review, `sha256sum` verified the request’s supplied hash and every file bound in its tables. All 18 checks matched. Completion verification repeated all 18 checks successfully. Branch and HEAD remained unchanged.

**Reviewed identities:** Paths are relative to `workplans/active/` unless stated otherwise. Inclusion identifies an inspected source; the reading limits follow the table.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_0_6.md` | `a4c3e8ef11f2f0e5fe126c2ca891a02835d98184f70a281bea16c68a9eee41d2` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_6.md` | `0b9831b8e9423f218253dc34a4d16e2e35555133257b9d90ba685753280984cb` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_6.md` | `4fc47969de9d161ddaebae2fc27b8b2d335fa787d40dc9789b8e3fdb5745f8f9` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_6.md` | `10d21e9ac3ba25f5ef1533a33ccb300c0539f1ad601d5e0e433a5fd8fca0760a` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |
| `UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md` | `2f7d25814aaa045e95902a13d6e5feaaf8be418ac27b293e4627e90f43d77e58` |
| `UPMS_Gate0_Specification_0_5_Independent_Review.md` | `e91c18037301d961dac79694d91bc50fb5a0683059bbbaaf7892f44b253c4ea6` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_6_Change_History.md` | `0ebafa343543e98cb3725cbaafd7e083d6f974f623f9ff1c06a19a5167c8b31a` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_6_Change_History.md` | `679bda4f2156d08c193273cda26ad5f67c09da7334fc96eaf60394b59d5b455f` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_6_Change_History.md` | `f97b9da0bf28a7fc96786996eefdd1a03c1968651be00869c604ca4ec53c0405` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_5.md` | `1f4ba1b766bb387995b459b13e9c111cd95fcc3d254754c6586533c94b1c3faa` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_5.md` | `bdf610cf6705bd28444297a283f5caa929656aa33bcba6548c1a19133ad63744` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_5.md` | `5fe13abc78f564b951f16d9895310763e2ebf2ac7b76ecbd309c27ff1a3d8909` |
| `UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md` | `99c54e534a2e610360eacc2ce70ca6b1892d610191c6c2ee1923958611b34b03` |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| `UPMS_D2_1_7_Independent_Review.md` | `9c6e96ad98f0fe13376c7c64552785d8eb24cb9d86f79e3b139655e54395a7c8` |
| `UPMS_Owner_Decisions_Retrieval_Critique_2026-11-05.md` | `2a971426b0f3c631be7b9760540471046d65f7f930088a0d2b7123ef0002c951` |
| Repository-root `AGENTS.md` | `9aa6e0b0d9b0fb92cfc629ed05da6b222d0150830f13e749d2799b4190e0e1e4` |
| Repository-root `workplans/README.md` | `cdc27b6789bef4ffe695da5991835d391d7a551b3047a19b9c904f3314f2c8cc` |
| Repository-root `history/SEMANTIC_EVOLUTION.md` | `fbcf0bc63d83e963e499ef86eebdaf572e6c267441e43c6986f8766bcc8e40e3` |

**Reading coverage and parts not read:** The request, `AGENTS.md`, three 0.6 candidates, three change histories, 0.5 review, ratifications, D-121/D-122 and proposed D-123 were inspected directly. The change maps were applied mechanically, in memory, to the complete predecessor bytes. The predecessors were not separately re-reviewed paragraph by paragraph.

The retrieval-and-scale annex and D2 1.7 were read throughout. D2’s numerical calculations were not independently reproduced. Core inspection covered relevant authority, interfaces, common record fields, identity, lifecycle, permission, processor, release, commit, retrieval, overview, retention, deletion, recovery and profile contracts; the invariant inventory and applicable Slice 1a-core scenarios; §15.2; §§16–17 and §18.1. D1 inspection covered relevant definitions and principles, §9, §11 and §§13–16.

Other core and D1 passages were not freshly audited throughout. The anonymous-review, checking, mathematics and Slice 4 annexes were not substantively reviewed. The D2 1.7 review, workplan index, semantic history and D-120 entry received targeted inspection. Earlier original review chains, original owner conversations and native issues were not exhaustively re-read. Implementations, generators, datasets, installed Codex behavior, storage services, KMS deployments and backup installations remain outside coverage. Embedded references were not recursively hash-verified.

**Reviewer continuity:** I am the same reviewer and family as the reviews of packages 0.1 to 0.5, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques. **This review is not blind.** I am outside the author’s Claude family. Prior exposure creates anchoring and common-mode limits. No subagents were used.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. The software-design and software-implementation review skills were applied.

**Evidence status:** Documentary falsification by Codex as an AI reviewer. Counterexamples below are constructed specification trajectories, not observed implementation failures.

## 1. Serious Challenge

### SC-G0-01 — D3 and owner binding: remains open

D1 1.20 §11 marks these surfaces **“beyond the requested deliverable”**, including:

> the restore coverage line (D-65)

and:

> the "cites a withdrawn record" label (D-83)

The same paragraph includes decision-status presentation. Core §17.2 states:

> Technical review cannot accept any of these on the owner's behalf.

The D1/core ratification, §3, explicitly states:

> Product inspectability surfaces that D1 §11 and core §17.2 mark beyond the requested deliverable are not accepted by this record.

Core §§6.9 and 12.4 nevertheless require the affected decision presentation and restore disclosure.

**Counterexample trajectory:** The owner leaves D-123 undecided, or rejects it without accepting a compatible alternative. Omitting these surfaces fails required Slice 1a-core behavior; implementing them lacks the required product-scope acceptance.

**Consequence:** The accepted deliverable boundary remains unresolved.

**Assessment of 0.6:** D4 §21 and the evidence specification preserve blocking treatment. Proposed D-123 remains **“not decided”**. This is correct routing, not closure.

**Bounded repair:** The owner must accept the exact proposed scope, accept a compatible revised scope, or route an alternative through D3. Bind the disposition in a new decision record.

**Status:** Open and blocking affected acceptance. No new Serious Challenge to the ratified D1 meanings or D2 method was established.

## 2. Findings by earliest owning domain

The following are D4 specification and evidence defects under coherent existing parents.

### F-G0-28 — D4: request identity is not reconciled with renewal of the delivery allocation

**Affected:** D4 §§5.2, 6.2, 10.10, 12.6, 14.1, 14.4 and 19; evidence RL-1(l), T17 and I-6.

Core §4.3 requires:

> same-request, same-payload idempotency

D4 §6.2 states:

> Same `request_id` and same argument digest returns the first result; same `request_id` with a different digest returns `idempotency_conflict`

The new §19 rule requires:

> **every tool whose result can carry memory content**, read or mutation, takes its `allocation_ref`.

Section 12.6 now puts `allocation_ref` in `delete_confirm`’s argument list. Section 10.10 makes an allocation **“valid for 10 minutes”** and requires one allocation per model input. It explicitly includes **“a result record returned on retry”** in the outputs charged to that allocation.

The specification does not define whether `allocation_ref` participates in `argument_digest`, or distinguish the immutable command arguments from the current delivery context. That distinction now changes externally observable retry behavior and the recoverable request binding.

**Counterexample trajectory:**

1. Session S submits `delete_confirm` with confirmation token T, request identity R and allocation A.
2. The target set has changed. The operation reaches a durable `void` outcome with a protected `preview_changed` result record.
3. Delivery is interrupted. The caller retries after A expires, or after entering a different model-input assembly.
4. The integration must use allocation B for that delivery.
5. If the digest covers the supplied arguments, changing A to B changes the digest. Section 6.2 returns `idempotency_conflict`, although T and the logical command are unchanged.
6. Keeping A preserves the original arguments but cannot deliver the retained memory content through a valid current allocation.
7. Excluding B from the digest would resolve this branch, but that exception and its binding to the stored request are not specified.

The same problem can affect a pending logged operation retried under a later assembly, or a retained result returned after restore. It does not require a large preview.

**Consequence:** An implementer can follow the stated argument-digest rule and make ordinary allocation renewal incompatible with recovery of the first result. Another implementer can silently exclude selected arguments. The proposed stable API does not decide between these materially different behaviors.

This is an ambiguity in the composed D4 contract, not evidence that hashing an allocation reference is required by the parent.

**Bounded repair:**

- Define the digest domain for a logical mutation, including which fields identify its payload and preconditions.
- Treat the current allocation and delivery pagination as delivery context, separately validated and accounted, without changing the original operation identity or outcome.
- Preserve the original result-record or receipt identity while delivering only currently eligible content within the current allocation.
- State the treatment of delivery-admission failures so they cannot replace an already established terminal operation outcome.
- Use the existing idempotency, result and release owners; no second request-outcome mechanism is needed.

**Required discriminator:** Extend the evidence specification with a retry after allocation expiry and under a new assembly allocation, covering both a pending operation and a decided operation. Repeat after restore, with the result record surviving and missing. Require the original outcome and identities, no duplicate effect, no spurious payload conflict, and accounting against the new allocation. A mutant that includes `allocation_ref` in the logical-command digest must fail.

**Status:** New blocking D4 composition defect introduced by adding allocations to mutation-result delivery. F-G0-26’s receipt reconstruction is repaired, but the complete retry interface remains underspecified.

### F-G0-29 — D4: bulk deletion omits the parent’s cancellable delay

**Affected:** D4 §12.6 and command-line surface §20; evidence §4.5, particularly T84 and T153; profile §2’s claim that family constraints apply unchanged.

Core §14.2 retains this pilot-profile row:

> | Bulk destructive delay | 1 h, cancellable |

D4 §12.6 instead specifies, on successful confirmation:

> Otherwise it commits the deletion request and its barrier.

Its lifecycle then proceeds through `serving_blocked`, purge and completion. There is no bulk-delay state, cancellation operation or rule postponing the destructive transition.

This cannot be supplied by cancellation after the established barrier: core §12.4 explicitly says:

> Cancellation or timeout does not lift an established barrier.

Profile §2 says the parent parameters apply **“unchanged”** and that the profile adds **“no relaxation and no tightening”**. The inspected owner-decision search found no disposition removing the bulk-delay row.

**Counterexample trajectory:**

1. The owner previews a bulk plan selecting 1,000 event revisions.
2. The owner confirms it.
3. Under D4 §12.6, the request and deletion barrier commit; purge can begin.
4. Ten minutes later, the owner attempts to cancel the bulk operation.
5. The proposed interfaces provide no cancellation path. The established barrier cannot simply be lifted, and bytes may already have been purged.

The trajectory loses the one-hour cancellation opportunity required by the operative parent.

**Consequence:** Confirmation permits an irreversible bulk operation before the parent’s delay has elapsed. The evidence specification can accept this implementation: T84 checks confirmation and completion, while T153 checks changed targets; neither checks the delayed, cancellable interval.

**Bounded repair:** Specify the bulk operation’s delayed, cancellable phase before its deletion barrier and purge. Bind the execution time, cancellation outcome and retry/restart behavior through the existing request/control owner. Recheck the confirmed targets, effects and authorization when the destructive commit actually occurs; a changed set still requires a fresh preview.

Make the application rule for “bulk” explicit. If the intended boundary cannot be derived without changing the parent, route that boundary to D3. The unambiguous bulk case above must retain the one-hour delay unless the owning authority changes it.

**Required discriminator:** Add a bulk-deletion case using the controllable clock:

- Before one hour, no destructive transition or purge occurs.
- Cancellation during that interval prevents the deletion.
- An uncancelled request cannot execute early after a retry or restart.
- At execution, a changed target set is refused with a fresh preview.
- A mutant that commits the barrier immediately on confirmation fails.

**Status:** Blocking inherited omission, newly identified in this review. It was already present in the predecessor; it is not an unmapped 0.6 edit. My earlier review did not identify it.

## 3. Closure of the 0.5 findings and retained repairs

“Repaired” here means the named documentary counterexample is addressed. It does not mean an executable case passed.

| Item | Assessment of 0.6 |
| --- | --- |
| **SC-G0-01** | Owner-open as proposed D-123; affected acceptance remains blocked. |
| **F-G0-25** | **Named trajectory repaired.** D4 §5.2 now records `committed` or `void`; §14.4 decides from that recorded outcome, and §14.2 uses the same distinction at startup. RL-1(m) specifies the requested failure-row/no-decision cuts for promotion and corruption restore. |
| **F-G0-26** | **Named trajectory repaired.** Section 6.2 retains the structured result in a protected result record; §14.1 gives a void decision a terminal receipt identifying it; §14.2 binds the successful decision to its result identity; §14.4 returns the surviving record or its missing-since-restore receipt, without recomputation. RL-1(l) now checks structured previews, confirmation identities and missing revisions. F-G0-28 concerns delivery identity, not loss of the receipt distinction. |
| **F-G0-27** | **Named allocation bypass repaired.** Sections 10.10 and 19 include content-bearing mutation results; §§12.1 and 12.6 paginate offers and previews and withhold acceptance or confirmation until all pages have been released. T17 and I-6 add mixed read/mutation assemblies and exhausted balances. F-G0-28 remains at their retry boundary. |

The earlier repairs remain present in the operative text:

| Earlier items | Retained mechanism and limit |
| --- | --- |
| F-G0-01/11 | `begin_send`, fencing of committed-but-unsent releases, blocking `uncertain` rights and conclusive process-exit evidence remain in §13.2. |
| F-G0-02/13/19/20/22 | Authenticated log presence, reconciliation, explicit decisions, idempotency-bound inclusion and ordered non-serving replay remain in §§14.2–14.4. The new outcome distinction repairs F-G0-25. |
| F-G0-03/18 | Replayable permissions, configuration and session-specific grants, with missing-reference disclosure, remain in §§14.1–14.4. |
| F-G0-04/12/14 | Secondary database/payload durability, surviving KMS state, distinct outage procedures and purge evidence for both nodes remain specified. Instance feasibility is still unproved. |
| F-G0-05/24 | One allocation and atomic draw-down remain specified; unknown capacity refuses agent-facing reads. The scope now includes mutation content. |
| F-G0-06 | One source-class propagation rule still covers model-derived session writes. |
| F-G0-07 | `recorded` decisions require preceding resolvable exposure; `reported` remains distinct. Presentation still awaits D-123. |
| F-G0-08/15 | Evidence §6.4 retains shared evidence costs, maximum rather than maximal reachability, failed-witness limits and unknown lower bounds. |
| F-G0-09 | Candidate caps, page limits and incomplete execution remain distinct. |
| F-G0-10/16 | Release failure versus post-commit stalls, startup payload recovery, the concrete study procedure and the strictly positive improvement endpoint remain specified. |
| F-G0-17/21 | Declaration correctness, ambiguity and disagreement, plan fidelity, passage recall, supported-answer error and actual coordination-record capture remain specified measurements. |
| F-G0-23 | Recoverable request binding and first-result identities remain; structured terminal receipts improve the repair. F-G0-28 leaves their delivery contract incomplete. |

These are targeted checks against the current text and the 0.5 ledger, not a fresh exhaustive audit of every original historical finding.

**The author-repairable work is not all closed.** The three named 0.5 trajectories are repaired, but F-G0-28 and F-G0-29 still require author work independently of the owner’s decisions.

## 4. Change fidelity, Slice coverage and feasibility

### 4.1 No unmapped edit was found

Every `Was` passage matched exactly once when its replacement was applied in order, in memory.

| Reconstruction | Replacements | Result |
| --- | ---: | --- |
| Profile 0.5 → 0.6 | 3 | Byte-identical to bound 0.6 |
| D4 specification 0.5 → 0.6 | 14 | Byte-identical to bound 0.6 |
| Evidence specification 0.5 → 0.6 | 6 | Byte-identical to bound 0.6 |

The reconstructed hashes equal the supplied candidate hashes. This establishes edit identity, not correctness of the dispositions.

### 4.2 Slice 1a-core coverage

The evidence specification retains named coverage for the applicable core §16 and annex R17 inventories. The new RL-1 cuts discriminate the named surviving-void and structured-result failures. Mixed-result accounting is now in T17 and I-6.

The remaining material omissions established here are:

1. Recovery of a logical mutation’s outcome under a renewed delivery allocation.
2. The parent’s delayed, cancellable bulk-destructive operation.

T17’s aggregate-size oracle still says **“of all reads under one reference”** despite its expanded mixed-result trajectory. I-6 states the broader combined-results rule. Reconcile T17’s oracle explicitly to include every content-bearing mutation response and retry result, so its wording cannot support a read-only measurement.

The later-slice limits remain: one-scope T56 does not qualify combined catch-up across 50 scopes; rule-extracted identifiers do not qualify semantic-polarity extraction; T150’s coordination adaptation does not qualify later inference operations; current tag cases do not qualify vocabulary or adapters; current recovery cases do not qualify later anonymous, dissent, marker or administrator-access records.

**F621-01:** T148/T167 retains separate same-resource-outcome and resource-boundary cases. This preserves the documentary qualification required by the ratification. No execution closes the historical finding here.

### 4.3 Cross-cutting rules still govern the new result records

I attempted deletion, correction, permission and provenance bypasses through retained result records and mutation responses. Core §§7.4, 8.2, 9.4 and 12.3 remain applicable: a stored response is a UPMS-derived representation, every content release needs the release gate, and copying content into a result record creates a deletion surface.

I do not treat D4 §13.1’s reference to read operations as authority to exempt mutation responses from those broader parent rules. Such an exemption would violate the parents and D4 §25’s release reopen trigger. The same applies to serving an old result without current eligibility checks. These attempted paths did not establish a separate authorized exception in the assembled contract.

### 4.4 Gate 0 feasibility remains absent

Profile §6 states:

> **None has been run.**

Core §16 requires evidence bound to the accepted slice and profile, including storage, KMS, backup and restore with the recovery log and its off-site copy, and MCP principal, session and capture-path feasibility. Core §18.1 puts concrete KMS, backup and restore feasibility before specification freeze.

The secondary services, failure domains, KMS deployment and recovery credentials, capacity, capture path, session binding and other owner rows remain unset or dependent on probes.

P-6 still needs to establish usable accounting for the complete UPMS output of each model input, including the newly covered mutation responses. Correctly refusing reads when capacity cannot be established preserves the proposed restriction; it does not establish the required Codex recall deliverable.

Unexecuted Gate 1 cases are expected in a Gate 0 **test specification**. Required Gate 0 feasibility evidence is a separate obligation; procedures alone do not supply it.

## 5. Recorded tensions and evidence limits

The tension search covered the bound package and 0.5 review; current ratifications and owner decisions; relevant D1 definitions, §9, §11 and §§13–16; D2 1.7 and targeted portions of its review; and workplan-index and semantic-history entries. An additional search of owner-decision records for bulk-destructive delay or cancellation found no override of the operative profile row. Native issues and original owner conversations were outside coverage; no native issue connector was available in the discovered tools.

| Recorded subject | Asserter, binding and inspected status |
| --- | --- |
| SC-G0-01 | Codex AI reviewer against the package acceptance boundary; Claude’s dispositions and proposed D-123 retain it as owner-open. |
| F-G0-01–27 | Codex AI reviewer against predecessor packages; the 0.5 ledger, Claude’s 0.6 dispositions and current operative text were checked as described above. Original historical records were not all freshly reaudited. |
| F621-01 | Codex AI reviewer against annex T148; the ratifications and D2 review retain its open status. Current evidence preserves its qualification. |
| D2 1.4–1.6 challenges | Codex AI reviewer; the D2 1.7 review records closure assessments followed by owner ratification. Their calculations were not reproduced here. |
| D-101 scale-adequacy challenge | D1/history attribute it to Claude on the owner’s expanded requirement; its larger-profile scope remains separate from pilot qualification. |
| Declaration reliability and carried coverage | D1 §15 and annex R18 retain measurement obligations; the current procedures establish no measured reliability. |

These assertions and dispositions are evidence, not acceptance authority. This search is not an omission-free historical audit.

Only integrity, repository-identity, textual search and change-reconstruction checks were executed. No UPMS functional test, benchmark, generator audit, user study or realized scientific outcome was produced, run or reviewed. This review prepares documentary gate evidence. Its null envelope covers textual conformance and constructed counterexamples; implementation behavior, runtime feasibility, empirical reliability and comparative benefit remain unexamined.

One 0.6 package was assessed against its bound predecessor and current parents. No executable product variant was selected. Earlier author search, post-result changes and selection history remain unverified beyond the inspected records.

The materiality basis is preservation of request outcomes, context limits, deletion reversibility, restrictive state, provenance and valid gate decisions. This review changes no retention policy or product inspection surface. Technical review does not accept surfaces marked beyond the requested deliverable.

No file was edited, created, renamed or deleted. No writing Git command was run. The invoking process is responsible for saving this record verbatim at the requested destination.

## 6. Gate 0 decisions and questions for the owner

| Gate 0 deliverable, revision 0.6 | Decision | Principal reasons |
| --- | --- | --- |
| **Pilot profile** | **NO-PASS** | Material instance bindings and required feasibility evidence remain absent. No new profile-specific repair is established beyond reconciling its unchanged-family claim with F-G0-29. |
| **D4 specification** | **NO-PASS** | SC-G0-01 remains owner-open. F-G0-28 leaves mutation identity ambiguous across allocation renewal; F-G0-29 omits the parent’s cancellable bulk-destructive delay. |
| **Evidence specification** | **NO-PASS** | The named 0.5 trajectories now have useful discriminators, but allocation-renewal retries and delayed/cancelled bulk deletion remain uncovered. |

These are not conditional PASSes: author-repairable defects remain independently of owner decisions.

Questions requiring owner decisions:

1. **Inspection scope:** Does the owner accept the exact three-surface scope proposed in D-123? Otherwise, which compatible boundary should D3 adopt?
2. **Recovery instance:** Which secondary services, endpoints, locations and failure domains are bound, including surviving KMS state and credentials sufficient to recover the log key?
3. **Host and workload:** Which disk-encryption state, capacity allocation and capacity interpretation, lifecycle workload and maintenance concurrency are accepted?
4. **Runtime viability:** Can the bound Codex integration reserve and account for all content-bearing UPMS responses in each model input? If P-6 cannot establish this, which D2/D3 compatibility decision should be pursued?
5. **Capture and grants:** After feasibility evidence, which capture path, session interpretation and default session grant should be bound?
6. **Feasibility execution:** Once the instance and corrected procedures are concrete, is installation/download and secondary/KMS probe work authorized?
7. **Qualification scope:** After calibration, which class, language and workload-family claims must qualify, at which owner-set limits and with which generation and adjudication resources?

F-G0-28 can be repaired by defining logical-command identity separately from delivery context within the existing owners. F-G0-29 requires implementing the existing delay; removing it would need the owning decision. Neither finding authorizes a new recovery subsystem or an unreviewed parent change.

**Gate 0 remains unpassed.** This record does not ratify the candidates or authorize implementation, installation, deployment or qualification claims.

## Appendix A. Procedural-source identities

These supplied review guidance, not UPMS authority. Paths are relative to `/home/samjin/.codex/`. Reference files received concern-directed inspection; they were not themselves reviewed for acceptance.

| Source | SHA-256 |
| --- | --- |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `skills/software-design/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-design/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `skills/software-design/references/workflow-and-workplans.md` | `7a6261b72934ec7226dd2bc7f22436b07666466e0955fdd6eda05e8c1cc399a1` |
| `skills/software-design/references/semantic-definition-and-traceability.md` | `584af70c51e2e0a58a2ed432be0c71546c84824e635c47492cdf1ee67d30de3c` |
| `skills/software-design/references/evidence-evolution-and-dependencies.md` | `8fe20778d49d0546a3a9523aaab3ea287dbd50f48ea43af779f30e1b7fc8001d` |
| `skills/software-design/references/convergence-and-cycle-economy.md` | `25015789764f5f631c869715f695588ec095563e6927d3866edd52ae8a11747e` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

Memory supplied review discipline only. Current authority, identities and substantive findings were checked directly against repository text.

