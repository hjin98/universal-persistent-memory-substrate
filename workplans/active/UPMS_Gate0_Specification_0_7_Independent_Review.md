# UPMS Gate 0 Specification Package 0.7 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this session.

**Date:** 6 November 2026, America/Chicago.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`, HEAD `8b0af6925ceda74f7894cd79f571bcc44466a133`.

**Integrity:** Before substantive review, `sha256sum` verified the request’s supplied hash and all 17 files bound by its tables. All 18 checks matched. Completion verification repeated all 18 checks successfully. Branch, HEAD and reported worktree status remained unchanged.

**Reviewed identities:** Paths are relative to `workplans/active/` unless otherwise identified. Reading limits follow the table.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_0_7.md` | `aece5f4c9a77b68ce90ccc3f0de1431b341f2ad77ba656b806f0af5c4ad3f74c` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` | `465acb17e6c3f80637ec4a40470f9585ae134975cde545c6d1bcaa6df45041bf` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_7.md` | `efae5aa1cd5873e23400ffdd9e023fcdc9badf0cfb0d47411c902c12dd30198b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_7.md` | `8ea9a02a038644af6dc402701ddc24b79a8436633f3a3493489f0587d4c48c24` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |
| `UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md` | `2f7d25814aaa045e95902a13d6e5feaaf8be418ac27b293e4627e90f43d77e58` |
| `UPMS_Gate0_Specification_0_6_Independent_Review.md` | `071be3c518ec85781dd39f2383588a44e3813f2f682d16d5e6d8261d4f8dc1dc` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_7_Change_History.md` | `a8e1e27d92fbf69580e819c62c773e418ea138f195f1dcc8d08f77662c569336` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_7_Change_History.md` | `e2f00f95fb64182e87a17a5915904813120539e2c358acf5128a56a3caafd6ff` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_7_Change_History.md` | `216461f8bd6c0358bc0782bb40a3f8c21763a7e49960e657fc5cae4882b7b272` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_6.md` | `0b9831b8e9423f218253dc34a4d16e2e35555133257b9d90ba685753280984cb` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_6.md` | `4fc47969de9d161ddaebae2fc27b8b2d335fa787d40dc9789b8e3fdb5745f8f9` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_6.md` | `10d21e9ac3ba25f5ef1533a33ccb300c0539f1ad601d5e0e433a5fd8fca0760a` |
| `UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md` | `99c54e534a2e610360eacc2ce70ca6b1892d610191c6c2ee1923958611b34b03` |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| `UPMS_D2_1_7_Independent_Review.md` | `9c6e96ad98f0fe13376c7c64552785d8eb24cb9d86f79e3b139655e54395a7c8` |
| `UPMS_Owner_Decisions_Retrieval_Critique_2026-11-05.md` | `2a971426b0f3c631be7b9760540471046d65f7f930088a0d2b7123ef0002c951` |
| Repository-root `AGENTS.md` | `9aa6e0b0d9b0fb92cfc629ed05da6b222d0150830f13e749d2799b4190e0e1e4` |
| Repository-root `workplans/README.md` | `cdc27b6789bef4ffe695da5991835d391d7a551b3047a19b9c904f3314f2c8cc` |
| Repository-root `history/SEMANTIC_EVOLUTION.md` | `fbcf0bc63d83e963e499ef86eebdaf572e6c267441e43c6986f8766bcc8e40e3` |

**Reading coverage and parts not read:** I read the request first, then `AGENTS.md`, the three 0.7 candidates, their change histories, the 0.6 review, the ratifications, D-121/D-122 and proposed D-123. Complete predecessor bytes were used for in-memory change reconstruction; the three predecessors were not separately re-reviewed paragraph by paragraph.

The retrieval-and-scale annex and D2 1.7 were read throughout. D2’s numerical calculations were not reproduced. Core inspection covered the operative authority, interfaces, record and ancestry contracts, coordination, permissions, source classes, processors, release, commit, retrieval, overview, deletion, recovery and deployment provisions; the §15 invariant inventory and applicable Slice 1a-core scenarios; §15.2; §16; §17; and §18.1. This was concern-directed inspection, not a fresh audit of every core paragraph.

D1 inspection covered §2 definitions, §3 principles, §9, §11 and §§13–16. The rest of D1 was not freshly audited. The anonymous-review, checking, mathematics and Slice 4 annexes were not substantively reviewed. The D2 1.7 review, D-120 record, workplan index and semantic history received targeted inspection. Original historical reviews, native issues and owner conversations were not exhaustively reread. Embedded references were not recursively hash-verified.

No implementation, generator, dataset, installed Codex behavior, storage service, KMS deployment or backup installation was examined.

**Reviewer continuity:** I am the same reviewer and family as the reviews of packages 0.1 to 0.6, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques. **This review is not blind.** I am outside the author’s Claude family. Prior exposure creates anchoring and common-mode limits. No subagents were used.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. The software-design and software-implementation review skills were applied.

**Evidence status:** Documentary falsification by Codex as an AI reviewer. The trajectories below are constructed specification counterexamples, not observed implementation failures.

## 1. Serious Challenge

### SC-G0-01 — D3 and product-scope binding: remains owner-open

D1 1.20 §11 marks the affected product inspectability surfaces **“beyond the requested deliverable”**, including:

> the restore coverage line (D-65)

and:

> the "cites a withdrawn record" label (D-83)

The same paragraph includes decision-status presentation. Core §17.2 states:

> Technical review cannot accept any of these on the owner's behalf.

The D1/core ratification, §3, explicitly says those surfaces:

> are not accepted by this record.

Core §§6.9 and 12.4 nevertheless require the affected decision presentation and restore disclosure.

**Counterexample trajectory:** The owner leaves D-123 undecided, or rejects it without accepting a compatible alternative. Omitting the surfaces fails required Slice 1a-core behavior; building them lacks the required product-scope acceptance.

**Consequence:** Affected acceptance remains blocked by an unresolved deliverable boundary.

**Assessment of 0.7:** D4 §21 and the evidence specification preserve the blocking status. Proposed D-123 remains **“not decided”**. The author has routed this correctly and cannot close it.

**Bounded repair:** The owner must accept the exact proposed three-surface scope, accept a compatible revision, or route an alternative through D3. Bind that disposition in a decision record.

**Status:** Open. No new Serious Challenge to accepted D1 meanings, the D2 method or the D3 architecture was established.

## 2. Findings by earliest owning domain

Both new findings concern the **D4 evidence specification**. The corresponding D4 behavioral rules are present.

### F-G0-30 — D4 evidence: RETRY-1 does not trigger its delivery-failure mutant

**Affected:** Evidence §4.5 RETRY-1, with §2.3 failpoints and §5 I-2; D4 §§6.2 and 13.1.

Core §4.3 requires:

> same-request, same-payload idempotency

D4 §6.2 now correctly specifies:

> A delivery failure (`allocation_required`, `capacity_unknown`, `release_unavailable`) is returned without changing the operation's recorded outcome or result record, and a later retry can still receive that result.

RETRY-1 names this mutant:

> a delivery failure that changes the recorded outcome

But its trajectory requires retries under renewed allocations, a pending operation, restores and a changed logical argument. It does **not** require a delivery failure while returning an already established mutation result.

Evidence §1, principle 4, requires:

> A case that passes its mutant is defective (§7).

**Counterexample trajectory:**

1. `delete_confirm`, request R, reaches a durable `void` outcome with result record Q containing `preview_changed`, its fresh preview and confirmation-token identity.
2. A retry of R uses a valid new allocation.
3. `release.before_commit` makes the release-record commit for that retained mutation response fail.
4. A mutant returns `release_unavailable` but also replaces R’s stored first result with that delivery error.
5. With the failpoint removed, another retry returns the delivery error instead of Q.
6. The specified RETRY-1(a)–(d) can all pass for this mutant when no delivery failure is injected.

T63 and I-2 test release failures, but neither requires this established-mutation-result/retry composition or checks preservation of its stored outcome. They can be satisfied using read responses. RL-1’s log and canonical failure cuts do not require this release failure either.

**Consequence:** The specified evidence can remain green while a delivery failure destroys recoverability of the original mutation outcome. Naming the mutant does not provide the missing stimulus.

**Bounded repair:** Extend RETRY-1 using the existing owners and failpoint:

- Establish the terminal mutation outcome and result-record identity.
- Fail the release-record commit while returning that result under a valid allocation; assert the failpoint fired and no content escaped.
- Verify that the original outcome, result identity and structured fields remain unchanged.
- Retry successfully under a new allocation and require that original result, current eligibility, correct accounting and no duplicate effect.

Exercise a void result with a fresh preview and a committed result. An invalid or absent allocation after an established outcome is also a useful delivery-admission discriminator.

**Status:** New blocking evidence-specification omission. It does not reopen the repaired logical-argument rule in D4 §6.2.

### F-G0-31 — D4 evidence: BULK-1 does not discriminate the bulk-definition branches

**Affected:** Evidence §4.5 BULK-1; D4 §12.6 and §24 reading R-12.

D4 §12.6 defines three independently sufficient conditions:

> A deletion is **bulk** when its targets are selected by a plan rather than by explicit revision identities, when it names more than 100 units (**initial default**), or when it deletes a whole scope (§24 reading R-12).

BULK-1’s positive fixture is:

> confirm a plan-selected deletion of 1,000 event revisions

Its contrasting fixture is:

> confirm an explicit deletion of 3 revisions

The positive fixture satisfies both plan selection and the size threshold. It cannot distinguish those two conditions. No required fixture isolates whole-scope deletion.

**Counterexample trajectory:**

1. An implementation defines bulk solely as `target_count > 100`.
2. Every 1,000-revision deletion in BULK-1 is scheduled, cancellable and revalidated correctly.
3. Its explicit three-revision, partial-scope deletion proceeds immediately.
4. BULK-1 passes.
5. A plan-selected deletion of three revisions from a larger scope then proceeds immediately, contrary to D4 §12.6.
6. The same implementation also fails to recognize a whole-scope deletion below the threshold when it is supplied by explicit identities.

The named immediate-barrier mutant does not distinguish this narrower classifier defect: the implementation delays the large fixture correctly while misclassifying other operations that the specification expressly calls bulk.

**Consequence:** The executable evidence specification does not establish the application boundary of the new cancellable-delay contract. The original 1,000-revision F-G0-29 trajectory is repaired, but the newly specified classification remains underdiscriminated.

**Bounded repair:** Add independent boundary fixtures:

- A small plan-selected deletion from a larger scope: delayed and cancellable.
- Explicit partial-scope targets at 100 and 101 units under the initial default: immediate and delayed respectively.
- Whole-scope deletion below the size threshold: delayed and cancellable.
- A small explicit partial-scope deletion: immediate.

Require rejection of classifiers that omit any disjunct or use the wrong threshold boundary. Keep these as cases under BULK-1; no new product mechanism is needed.

**Status:** New blocking evidence-specification omission. No defect in the operative three-condition definition itself was established.

## 3. Closure of the 0.6 findings and notes

“Repaired” means that the operative text addresses the named documentary trajectory. It does not mean a test was executed.

### 3.1 F-G0-28 — behavioral repair established

D4 §6.2 expressly separates logical arguments from delivery context:

> It never covers **delivery context**: `allocation_ref`, the page or continuation token of a result, and the transport.

It also requires:

> A retry with the same `request_id` and logical arguments but a new allocation or page is the same request

That resolves the allocation-renewal ambiguity. The retained result and restore-receipt rules remain in §§6.2 and 14.1–14.4. A different logical argument still conflicts.

RETRY-1 now specifies pending and decided retries, renewed allocations, surviving and missing result records after restore, and the allocation-in-digest mutant. Those address the original discriminator. F-G0-30 identifies the remaining failure-injection gap in the new evidence.

**Disposition:** F-G0-28’s D4 contract defect is repaired. Complete evidence closure is limited by F-G0-30.

### 3.2 F-G0-29 — behavioral repair established

Core §14.2 retains:

> | Bulk destructive delay | 1 h, cancellable |

D4 §12.6 now states:

> A confirmed bulk deletion commits as `scheduled` with `execute_at` = confirmation time + 1 h; nothing is blocked or purged yet, and its targets are served as before.

Cancellation precedes the barrier; a cancelled deletion never executes. The controller rechecks the plan, target-set digest, effects and authorization at execution. Schedule and cancellation entries are included in §14.1; §20 provides the owner’s cancellation command.

This preserves core §12.4’s rule:

> Cancellation or timeout does not lift an established barrier.

BULK-1 now covers the original large deletion, cancellation, restart/retry, changed targets at execution and unchanged execution.

Reading R-12 explicitly includes whole-scope deletion and conservatively delays plan-selected operations. I found no established parent violation in that reading. Its threshold is an initial default, not a claim that the parent fixed 100 units.

**Disposition:** F-G0-29’s original omission is repaired. F-G0-31 remains at the evidence boundary for the new definition.

### 3.3 Review §4.2 — combined-output accounting repaired

T17’s oracle now names:

> every content-bearing result under one reference, reads, mutation responses and results returned on retry alike

This resolves the earlier read-only oracle wording. T17 and I-6 retain shared-allocation accounting across mixed read and mutation results, including concurrent calls.

### 3.4 Review §4.3 — mutation release gate made explicit

D4 §13.1 now begins:

> For every response that carries memory content, from a read or from a mutation

It expressly includes previews, key offers, retained results and deletion status. The existing release-right and barrier protocol in §13.2 therefore applies to those responses.

Retained response content remains subject to the parent’s eligibility, restriction-tag, correction and deletion rules: core §§7.4, 8.2, 9.4 and 12.3. Copying content into a result record creates a derived representation and deletion surface; it creates no release exemption.

**Disposition:** The operative clarification is adequate. F-G0-30 requires a discriminator at its mutation-result failure boundary.

### 3.5 Earlier repairs retained

| Earlier findings | Assessment against 0.7 |
| --- | --- |
| F-G0-01/11 | `begin_send`, fencing of committed-but-unsent releases, blocking `uncertain` rights and conclusive process-exit evidence remain in §13.2. |
| F-G0-02/13/19/20/22/25 | Authenticated log presence, reconciliation, explicit decisions, recorded `committed`/`void` outcomes and ordered non-serving replay remain in §§14.2–14.4. |
| F-G0-03/18 | Replayable permission, configuration and session-specific grant state, with missing-reference disclosure, remain specified. |
| F-G0-04/12/14 | Secondary data and payload durability, surviving KMS state, distinct outage procedures and purge evidence for both nodes remain specified. Feasibility remains unproved. |
| F-G0-05/24/27 | One allocation, atomic draw-down, refusal when capacity is unknown, mutation-content accounting and paginated offers/previews remain specified. |
| F-G0-06/07 | The unified model-derived source-class rule and preceding exposure requirement for `recorded` decisions remain. Presentation still awaits D-123. |
| F-G0-08/15 | Shared evidence costs, maximum jointly reachable count, failed-witness limits and unknown lower bounds remain in evidence §6.4. |
| F-G0-09/10/16 | Cap/page/incomplete distinctions, release-failure versus post-commit-stall distinctions, startup payload recovery and the positive comparative endpoint remain. |
| F-G0-17/21 | Declaration correctness, ambiguity, disagreement, plan fidelity, passage recall, supported-answer error and actual coordination-record capture remain specified measurements. |
| F-G0-23/26 | Recoverable request binding, structured first results and missing-since-restore receipts retain their identities without recomputation. |

These are targeted checks against the 0.6 ledger and current operative text, not a fresh exhaustive audit of every original historical finding.

**The behavioral repairs requested from 0.6 are present. Author-repairable work is not all closed: F-G0-30 and F-G0-31 require bounded evidence-specification revisions.**

## 4. Change fidelity, coverage and feasibility

### 4.1 Every mapped replacement reconstructs exactly

Each `Was` passage matched exactly once when replacements were applied in order, entirely in memory.

| Reconstruction | Replacements | Result |
| --- | ---: | --- |
| Profile 0.6 → 0.7 | 3 | Byte-identical to bound 0.7 |
| D4 specification 0.6 → 0.7 | 11 | Byte-identical to bound 0.7 |
| Evidence specification 0.6 → 0.7 | 5 | Byte-identical to bound 0.7 |

The reconstructed hashes equal the supplied hashes. **No unmapped edit was found.** This establishes edit identity, not correctness.

### 4.2 Slice 1a-core coverage

The evidence specification retains named coverage for core §16 and annex R17’s applicable inventories. Its retained cases cover capture, identity, eligibility, provenance, release fencing, retrieval and coverage, coordination, overview, lifecycle, purge, restore, resource limits and the matched evaluation.

The material new evidence omissions established here are the mutation delivery-failure composition and independent discrimination of the bulk-definition conditions.

The adaptations retain their stated limits:

- One-scope T56 does not qualify combined catch-up across 50 scopes.
- Rule-extracted identifiers do not qualify semantic-polarity extraction.
- T150’s coordination adaptation does not qualify later inference operations.
- Current tag cases do not qualify vocabulary or adapters.
- Current recovery cases do not qualify later anonymous, dissent, marker or administrator-access records.

**F621-01:** T148/T167 retains separate same-resource-outcome and resource-outcome-boundary cases. This preserves the documentary qualification required by the ratification. It supplies no executed closure.

### 4.3 Cross-cutting falsification and complexity

Beyond the change maps, I attempted trajectories involving retained-result disclosure after eligibility changes, deletion or correction of result content, allocation renewal and pagination, uncertain sends, restore of terminal failures, cancellation followed by restart, and target changes between scheduling and execution.

The assembled parent and D4 rules prohibit the attempted behavioral bypasses. No additional surviving behavioral counterexample was established. The two findings above concern what the required evidence can discriminate.

The repairs use the existing idempotency, result, release, control and recovery-log owners. I found no demonstrated need for another request-outcome subsystem or a new D3 mechanism. Further evidence repairs can remain local to the existing cases.

### 4.4 Gate 0 feasibility is still absent

Profile §6 states:

> **None has been run.**

Core §16 requires evidence bound to the accepted slice and profile for storage, KMS, backup and restore with the recovery log and off-site copy, and MCP principal, session and capture-path feasibility. Core §18.1 requires concrete KMS, backup and restore feasibility before specification freeze.

The secondary services and failure domains, KMS deployment and recovery credentials, capacity, lifecycle workload, capture path and session binding remain unset or dependent on probes.

P-6 must establish usable accounting for the complete content-bearing UPMS output of each model input. Refusing agent-facing reads when this cannot be established preserves the restriction; it does not establish the required Codex recall deliverable.

Unexecuted Gate 1 cases are expected in a Gate 0 **test specification**. Missing Gate 0 feasibility evidence is a separate blocker. Procedures do not supply that evidence.

## 5. Recorded tensions and evidence limits

The tension search covered the bound package and 0.6 review; current ratifications and relevant owner decisions; D1’s definitions, hand-off, inspectability and open challenges; D2 1.7 and targeted parts of its review; and workplan-index and semantic-history entries.

No native issue connector was available in the discovered tools. Native issues and original owner conversations were outside coverage.

| Recorded subject and asserter | Inspected status and claim limit |
| --- | --- |
| SC-G0-01, Codex AI reviewer, against the package’s acceptance boundary | Owner-open; Claude’s dispositions and proposed D-123 preserve that status. |
| F-G0-01–29, Codex AI reviewer, against predecessor packages | The 0.6 ledger, 0.7 dispositions and current operative text were checked as described above. Original chains were not wholly reaudited. |
| F621-01, Codex AI reviewer, against annex T148 | Open under the ratification; current evidence retains its required qualification. |
| D2 1.4–1.6 challenges, Codex AI reviewer | The 1.7 review records closure assessments followed by owner ratification. This review did not reproduce their calculations or independently re-close those historical findings. |
| D-101 adequacy challenge, attributed to Claude on the owner’s expanded requirement | D1/history retain its larger-profile scope. Pilot qualification does not establish the larger-profile claim. |
| Declaration reliability and carried coverage | D1 §15 and annex R18 retain empirical obligations. Current procedures provide no measured reliability. |

These records are evidence and dispositions, not substitute acceptance authority. The search is not an omission-free historical audit.

Only integrity, repository-identity, textual inspection/search and change-reconstruction checks were executed. No UPMS functional test, benchmark, generator audit, user study or realized scientific outcome was produced, run or reviewed.

This review prepares documentary gate evidence. Its null envelope covers textual conformance and constructed counterexamples. Implementation behavior, runtime feasibility, empirical reliability and comparative benefit remain unexamined.

One 0.7 package was assessed against its bound predecessor and operative parents. No executable product variant was selected. Earlier author search and selection history remain unverified beyond the inspected records.

The materiality basis is preservation of request outcomes, authorization, context limits, deletion reversibility, restrictive state, provenance and valid gate decisions. This review changes no retention policy or product inspection surface.

No file was edited, created, renamed or deleted. No writing Git command was run. The invoking process is responsible for saving this record verbatim.

## 6. Gate 0 decisions and questions for the owner

| Gate 0 deliverable, revision 0.7 | Decision | Basis |
| --- | --- | --- |
| **Pilot profile** | **NO-PASS** | Material instance bindings and mandatory Gate 0 feasibility evidence remain absent. |
| **D4 specification** | **PASS, conditional only on the owner accepting the exact three-surface scope proposed in D-123** | The named 0.6 behavioral defects are repaired; no new blocking behavioral defect was established. The condition remains unsatisfied. |
| **Evidence specification** | **NO-PASS** | F-G0-30 leaves the delivery-failure mutant untriggered; F-G0-31 leaves the bulk-definition conditions underdiscriminated. |

The D4 decision is a conditional technical assessment of the specification text as a Gate 0 deliverable. It does not pass Gate 0, accept the profile, satisfy the feasibility prerequisite to specification freeze, or authorize implementation. A different owner disposition of SC-G0-01 requires an affected review.

Questions requiring owner decisions:

1. **Inspection scope:** Does the owner accept the exact scope proposed in D-123? Otherwise, which compatible boundary should D3 adopt?
2. **Recovery instance:** Which secondary services, locations, endpoints and failure domains are bound, including surviving KMS state and credentials sufficient to recover the log key?
3. **Host and workload:** Which disk-encryption state, capacity allocation and interpretation, lifecycle workload and maintenance concurrency are accepted?
4. **Runtime viability:** If P-6 cannot establish complete per-input reservation and accounting, which D2/D3 compatibility decision should follow?
5. **Capture and grants:** After feasibility evidence, which capture path, session interpretation and default session grant should be bound?
6. **Feasibility execution:** Once the instance is concrete, is installation/download and secondary/KMS probe work authorized?
7. **Qualification scope:** After calibration, which class, language and workload-family claims must qualify, at which owner-set limits and with which generation and adjudication resources?

F-G0-30 and F-G0-31 are author-repairable evidence work; they do not require changing a ratified parent. SC-G0-01, the instance choices and authorization for feasibility work remain with the owner.

**Gate 0 remains unpassed.**

## Appendix A. Procedural-source identities

These supplied review guidance, not UPMS authority. Paths are relative to `/home/samjin/.codex/`. Reference files received concern-directed inspection and were not themselves reviewed for acceptance.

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

