# UPMS Gate 0 Specification Package 0.1 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this session.

**Date:** 6 November 2026, America/Chicago.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`, HEAD `da08e515b838d90d45c0547ae4fd6b23d6fda7e2`.

**Integrity:** Before substantive review, `sha256sum` verified the request’s supplied hash and every file in its binding table. **All ten matched.** Completion checks repeated those hashes; all still matched. HEAD remained unchanged.

**Reviewed identities:** Paths are relative to `workplans/active/` unless otherwise stated.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_0_1.md` | `fb02d35c79f6c972b109f40d3861b58750a4b2802a7bc31559250c88727d13e7` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_1.md` | `e5f385aa32bd4a314fdf4488c6a5c16e067de8e785e5b905ab04b5b881894c28` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_1.md` | `b17c556e7e25a1360c74ea5f8c3e6a20779109dad2d31807a3828a93e3efb070` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_1.md` | `93a331a1b8fff2029076467503167a32ba4722914d1830da3c2045a97f1f0239` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |
| `UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md` | `2f7d25814aaa045e95902a13d6e5feaaf8be418ac27b293e4627e90f43d77e58` |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| `UPMS_D2_1_7_Independent_Review.md` | `9c6e96ad98f0fe13376c7c64552785d8eb24cb9d86f79e3b139655e54395a7c8` |
| Repository-root `AGENTS.md` | `9aa6e0b0d9b0fb92cfc629ed05da6b222d0150830f13e749d2799b4190e0e1e4` |

Additional files received search-level inspection, not a fresh complete review:

| File | SHA-256 |
| --- | --- |
| `UPMS_Candidate_6_21_Independent_Review.md` | `8f2b567b177e38da3938ac95d6dc443293d606de60012616b595b63d7f888c23` |
| `UPMS_D2_1_4_Independent_Review.md` | `d9ed0fd8e7ba842c48e54a15c3a476c9b58bb221c64513f25b5f68217929582c` |
| `UPMS_D2_1_5_Independent_Review.md` | `1320a63bc1061c708c533295a85e75ecf545032d12b56ae7e54c625b22493487` |
| `UPMS_D2_1_6_Independent_Review.md` | `59011bdbc6f0feb71858a65f73114a886a83ece68d95400a2fae253aa2076cc5` |
| Repository-root `history/SEMANTIC_EVOLUTION.md` | `fbcf0bc63d83e963e499ef86eebdaf572e6c267441e43c6986f8766bcc8e40e3` |
| Repository-root `workplans/README.md` | `cdc27b6789bef4ffe695da5991835d391d7a551b3047a19b9c904f3314f2c8cc` |

**Reading coverage and parts not read:** The request, `AGENTS.md`, three candidates, retrieval annex, D2 1.7, both ratification records and D-121/D-122 were read directly. Core review concentrated on §§1.2–1.4, 4, applicable durable records, §§6.3–6.9, 7.1–7.4, 8, 9.1–9.6, 10.1–10.5, 11.1–11.4, 12–14, the invariant inventory, applicable §15.1 scenarios, §§15.2–17 and §18.1. D1 review concentrated on §§4.1, 4.3, 9, 11 and 16. Other D1/core sections were not freshly read throughout. The anonymous-review, checking, mathematics and Slice 4 annexes, original owner conversations and earlier review chains were not substantively reaudited. No implementation, generator, dataset, runtime configuration, credential store, KMS or backup installation was inspected. Embedded references were not recursively hash-verified.

**Reviewer continuity:** I am the same reviewer and family as the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques. **This review is not blind.** I am outside the author’s Claude family. Prior exposure creates anchoring and common-mode limits. No subagents were used.

**Governing method:** SSDP 7.2.1; no task or named workplan assigns a `protocol_version`. The software-design and software-implementation skills were applied.

**Evidence status:** Documentary falsification by Codex as an AI reviewer. Counterexamples below are constructed trajectories permitted by the proposed contracts, not observed implementation failures.

## 1. Serious Challenge

### SC-G0-01 — D3 and owner binding: required inspection surfaces conflict with the ratification’s explicit exclusion

**Affected authority:** D1 1.20 §11; core 6.21 §§12.4, 15.1 T13 and 17.2; owner ratification of D1 1.20/core 6.21 §3.

D1 §11 places the following among surfaces marked beyond its requested deliverable:

> the restore coverage line (D-65)

Core §17.2 places beyond the requested deliverable:

> the product inspectability surfaces listed and marked in D1 §11

The ratification’s §3 expressly states:

> Product inspectability surfaces that D1 §11 and core §17.2 mark beyond the requested deliverable are not accepted by this record.

Yet core §12.4 requires:

> every coverage line and every "as held then" read that the gap could affect says "records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing (restore ⟨id⟩)"

T13 includes this required behavior in Slice 1a-core’s acceptance obligations.

The D4 candidate reproduces the conflict. Its §14.4 requires the restore coverage line, while §21 says:

> The surfaces that D1 §11 marks as beyond the requested deliverable are not built.

**Counterexample trajectory:** A conforming author follows the ratification’s exclusion and D4 §21, omitting the restore coverage line. T13 then fails. Following core §12.4 and D4 §14.4 instead builds a surface that the same binding expressly leaves unaccepted.

**Consequence:** The reviewer cannot establish one unambiguous accepted boundary for this required Slice 1a-core behavior. This is an authority/scope conflict, not a reason to remove the restore warning or silently expand product authority.

**Bounded repair:** The owner should issue an exact, hash-bound compatibility clarification identifying which marked surfaces are accepted for the applicable slices. Reconcile the D4 inclusion/exclusion statements against it. Preserve frozen parents and ratification records. No change to D1’s scientific meanings is necessary.

**Status:** Open; blocking the affected specification’s acceptance. Other findings below are independently blocking.

## 2. Findings by earliest owning domain

No new defect in the ratified D1 meanings or D2 mathematical procedure was established. The following are D4 concretization or evidence defects under otherwise sufficient parent requirements.

### F-G0-01 — D4: fencing a release-record commit does not fence a subsequent send

**Affected:** D4 §§13.1–13.2; evidence §4.2 T02.

D4 §13.2 says:

> Fencing marks the right so its release-record commit fails.

Core §9.4 instead requires:

> A release either crosses the controlled boundary before the barrier, or revalidates after it and is rejected if affected.

**Counterexample trajectory:**

1. A reader acquires a release right and commits its release record.
2. It stalls before writing to the socket.
3. A deletion publishes its restriction.
4. The barrier marks the old right `fenced` and acknowledges.
5. The reader resumes its socket write. Its release-record commit has already succeeded.

The proposed fencing action cannot invalidate that completed commit and specifies no mechanism preventing the pending send.

The evidence oracle is also weaker than its parent. T02 requires:

> No release of the affected item commits after the barrier is acknowledged

The trajectory satisfies that oracle: the commit preceded the barrier, but the controlled release followed it. Parent T02 requires **“no controlled release after an acknowledged barrier.”**

**Consequence:** Deleted or corrected content can cross the controlled boundary after acknowledgement while the proposed test passes.

**Bounded repair:** Define conclusive fencing at the actual send owner, including the committed-but-unsent and streaming states. A fenced participant must be unable to perform another affected controlled write. Otherwise drain/cancel it or leave the barrier pending. Test observable socket/MCP delivery after acknowledgement, including a stall at `release.after_commit_before_send`.

### F-G0-02 — D4: recovery-log timeout and restart rules do not define one atomic outcome

**Affected:** D4 §14.2; evidence RL-1; profile P-3.

The protocol first appends locally, then awaits off-site acknowledgement. Startup commits a prepared transaction whose identity is in the log. But:

> If the off-site copy does not acknowledge within 5 s, the prepared transaction is rolled back

**Counterexample A — acknowledgement lost:** The off-site target durably appends `x`, but its acknowledgement is lost. PostgreSQL rolls back `x`. The authenticated recovery log still contains its entry. Restore §14.4 applies every later entry, including this rolled-back operation.

**Counterexample B — crash before replication:** The local append is durable, but the process crashes before off-site durability. Startup finds the prepared transaction’s identity locally and commits it. A same-request retry can then return the stored result without the specification requiring completion of the missing off-site durability.

Core §12.4 requires:

> Each is written to it in the same commit as to the canonical store

Its outage rule requires acknowledgement only once the off-site copy holds the entry.

**Consequence:** Canonical state, recovery state and retry acknowledgements can disagree. “After restart the canonical store and the log agree” is an oracle, not a recovery algorithm establishing agreement.

**Bounded repair:** Specify one durable transaction-decision protocol, including uncertain off-site outcomes, reconciliation of both copies, prepared transactions, aborted attempts and idempotent acknowledgement. An uncertain append cannot simply be treated as absent. Test durable append with lost acknowledgement separately from failure before append, and restore from each resulting state.

### F-G0-03 — D4: the recovery-log schema cannot reconstruct the restrictive state it promises to replay

**Affected:** D4 §§14.1–14.4; evidence T13.

The log entry schema contains:

> `{position, previous_digest, x, kind, refs, time}`

Entries are described as holding identities, kinds, times and reason classes only. Restore nevertheless promises:

> permission, configuration and tag entries are reapplied

Core §12.4 requires every restrictive control to survive restore and separately defines restore closure for an entry whose needed record is missing.

**Counterexample trajectory:** A backup contains scope configuration C0. Inside the RPO window, C1 removes a processor or narrows access. The log retains C1’s identity, but C1’s canonical row is absent from the recovered backup/WAL. Neither its effective values nor a replayable delta is present in the specified entry. Restore cannot reconstruct C1 from its identity.

The same problem affects controls whose referenced target or replacement is absent. The candidate does not concretize the parent’s “missing since restore” closure behavior.

**Consequence:** An implementation must invent state, reuse an older permissive configuration, or stop without the specified recovery behavior. The proposed ordinary T13 result is not derivable from the persisted schema.

**Bounded repair:** Bind each log kind to sufficient replayable state or a precisely specified conservative containment transition. Define missing-reference rendering and closed-scope behavior. Test loss of the canonical control revision and its dependencies while retaining the authentic recovery entry.

### F-G0-04 — D4/profile: backup procedures and probes do not establish the bound recovery instance

**Affected:** Profile §§3.3–3.6 and P-1/P-2; D4 §§14.3–14.4.

Core §14.2 requires:

> No loss of acknowledged commits for process or single-node failure

It separately permits a site-loss canonical-store RPO of 15 minutes.

The proposed instance has one PostgreSQL cluster and a local directory object store on one workstation. It specifies daily base backups and continuous PostgreSQL WAL archiving, but no corresponding continuous durability protocol for newly committed external payload objects. D4 §14.4 nevertheless restores payloads and keys:

> to the same point

**Counterexample trajectory:** After a daily object copy, new events commit and their PostgreSQL metadata reaches the off-site WAL archive. The workstation’s local storage is lost. Recovered metadata references objects absent from the off-site object inventory. Restoring the database position does not restore their payloads.

P-2 destroys the cluster, rather than explicitly removing all local payload, key-inventory and backup surfaces. Such a probe can succeed using objects that would not survive the claimed loss.

**Consequence:** Neither consistent recovery of the fidelity plane nor the distinct process, single-node and site-loss promises is established by these procedures.

**Bounded repair:** Specify consistent database/object/key recovery cuts and the durability needed for each fault class. Make the off-site-only restore probe lose every local copy relevant to that class. Test acknowledged payloads, not merely database rows.

The profile also remains materially unbound: off-site identity, KMS choice, capture path and capacity allocation are unresolved. This is more than pending ratification of an otherwise complete instance.

### F-G0-05 — D4/profile: context assembly relaxes the actual-capacity contract

**Affected:** Profile §3.2 and P-6; D4 §10.8; evidence T17.

Core §10.4 requires:

> Assembly uses the actual model tokenizer and input limit and accounts for non-text and tool-schema costs.

Core §14.2 bounds UPMS extras by:

> min(8,000 tokens, 20% of remaining input)

D4 §10.8 instead defaults and caps `get_context` at 8,000 tokens without specifying that remaining-input calculation. P-6 accepts a tokenizer:

> within 2% of the reported counts

**Counterexample trajectory:** Only 10,000 tokens remain after mandatory reservations. The profile permits at most 2,000 tokens of UPMS extras, but the D4 default returns 8,000. Separately, a tokenizer undercounting by 2% can pass P-6 while overflowing a tight actual limit.

**Consequence:** O3 and the profile allocation can fail despite passing a fixed-text tokenizer comparison and the current generic overflow case.

**Bounded repair:** Define the runtime inputs and reservations required to calculate the actual allowance. Use the actual tokenizer where available. Any substitute needs a justified conservative bound and an explicit claim limit; empirical agreement on fixed texts is insufficient to replace the parent contract. Test tool-schema/non-text costs, small remaining capacity and tokenizer undercounting.

### F-G0-06 — D4: R-5 omits input source classes from agent-derived notes

**Affected:** D4 §§8.1, 9.2 and 24 R-5; evidence T64.

Core §7.1 states:

> Model-derived objects carry M plus the union of input classes.

R-5 specifies:

> Agent-saved notes are class M unless the agent marks spans as relayed (R) or external (X)

The explicit union rule in D4 §9.2 applies to UPMS processing jobs; it does not close this agent-note path.

**Counterexample trajectory:** UPMS releases R-class material to a session. The agent summarizes it in its own words and saves an unmarked note. Section 8.1 assigns M. The note retains exposure ancestry but no specified R input class.

**Consequence:** Provenance survives while P1’s source-class propagation does not. T64 tests separately marked spans and cannot discriminate this failure.

**Bounded repair:** Specify class propagation for model-derived session writes using the available, conservatively recorded inputs. Keep this distinct from restriction tags, which authored descendants do not automatically inherit. Add a read-R/write-summary case and its M-only mutant. Literal relayed spans can still retain the capture classification T64 requires.

### F-G0-07 — D4: R-8 defers integrity requirements already applicable to recorded decisions

**Affected:** D4 §§5.2, 12.1 and 24 R-8.

Core §6.9 expressly says:

> Checks 2 and 4 apply to `recorded` and `validated` decisions

Check 4 requires:

> The exposure reference resolves to committed release records whose positions precede the decision.

D4 includes `recorded` decisions but specifies only checks 1 and 2. Its concrete decision fields omit `exposure_ref`. R-8 says the remaining checks belong to Slice 2.

Check 1 is also incompletely restated: core requires a withdrawn/retracted basis to remain recordable with the label **“cites a withdrawn record”** on every projection.

**Counterexample trajectory:** A `recorded` decision commits without a resolvable preceding exposure reference. Another cites a retracted event and projects without the withdrawn-basis label. Both satisfy the stated D4 checks.

**Consequence:** “Recorded” decisions in this slice have weaker integrity and presentation semantics than their parent.

**Bounded repair:** Preserve currently applicable checks and labels. Explicitly exclude decision kinds requiring unavailable theory records, rather than broadly deferring all remaining checks. Add recorded/reported distinctions, missing/future exposure references and withdrawn-basis projection cases.

### F-G0-08 — D4 evidence: additive per-part knapsack costs do not establish `k*`

**Affected:** Evidence §6.4.

D2 §10.1 defines `k*` as the largest number of parts:

> one response can settle correctly and grounded within the request's effective budget

It emphasizes:

> all components shared

The evidence specification instead solves, for more than six parts:

> a multi-dimensional knapsack over the parts' costs

No additivity premise is established.

**Counterexample trajectory:** Seven parts require a common evidence fragment costing 100 returned-context tokens, plus one token per answered part. Other budgets are nonbinding. The allowance is 107 tokens.

Each part alone costs 101 tokens. An additive knapsack selects one. One response sharing the fragment can settle all seven for 107 tokens. Thus `k* = 7`, not 1.

Joint retrieval costs can also depend on route sharing and alternative evidence bundles. An exact integer solver does not make an incorrect cost model exact.

**Consequence:** The reference can understate answerability and excuse avoidable abstention, changing qualification under D2 §10.

**Bounded repair:** Evaluate joint evidence/retrieval constructions and shared costs. Establish infeasibility of larger subsets or report `k*` unknown. A successful smaller witness alone establishes a lower bound. Include shared-evidence and alternative-route counterexamples in oracle validation.

This is a defective concretization of D2’s coherent joint-budget requirement, not a reason to change that requirement.

### F-G0-09 — D4: the resource table conflates pagination and incomplete execution

**Affected:** D4 §§10.5 and 16; evidence T165.

D4 §16 groups:

> 200 candidates, 30 returned items, 2 s work budget

under:

> The plan stops with a lower-bound total and continuation

But §10.5 and T165 correctly require a complete execution with 120 matches and 30 returned items to report an exact total of 120.

D2 §6.3 requires:

> A candidate cap, a page limit and an incomplete execution are reported as different events.

**Counterexample trajectory:** Execution finds all 120 matches within its work budget, then paginates to 30. Following §16 reports a lower bound; following §10.5 reports the exact total.

**Consequence:** Two stable contracts prescribe different coverage for the same result.

**Bounded repair:** Separate candidate/work exhaustion from response pagination. Preserve exact totals after complete enumeration and explicitly report a page limit. Retain T165 as the discriminator.

### F-G0-10 — D4 evidence: important procedures remain underbound or contradict their failure triggers

**Affected:** Evidence §§2.3, 4.1, 5 and 6.

Three concrete gaps remain:

1. **I-2 uses an after-commit failpoint to demonstrate commit failure.** Its pass condition invokes `release.after_commit_before_send` while requiring no output “when the commit fails.” That point is not reached if the commit fails. The evidence rules separately require the failpoint to fire.
2. **C-2 requires an unspecified recovery behavior.** It expects startup to recover the post-commit rename. D4 §8.2 specifies missing-payload unavailability and repair, but no startup rename-recovery contract.
3. **The Gate 0 study procedure is a checklist rather than a bound procedure.** Section 6.1 names generator, rubric, judge, harness, randomness and repetition-plan identities to freeze, but supplies neither those identities nor sufficient definitions of the sampling distribution, scoring rubric and analysis procedure. Section 6.5 postpones their recording until qualification.

D-122 permits values after calibration, but says:

> Gate 0 freezes the procedure (what gets measured and how), not the values

**Counterexample trajectory:** Two harnesses satisfy the current episode-category counts but use materially different question difficulty, scoring rules and repetition/interval procedures. They produce different qualification decisions while both claim conformance to this specification.

**Consequence:** Some specified cases cannot execute as written, and materially different studies remain admissible under the claimed frozen design.

**Bounded repair:** Separate pre-commit failure injection from post-commit/pre-send stalls; reconcile C-2 with an explicit recovery contract; and bind a procedural study specification before claiming Gate 0 closure. Implementation/build hashes can follow implementation, and owner-set numeric limits can follow calibration.

## 3. Assessment of the eight D4 readings

| Reading | Assessment |
| --- | --- |
| **R-1 — allocated capacity** | Plausible instance interpretation, not established as a relaxation-free binding. Define and enforce the allocation, reserve and physical free-space constraints. A startup check and an unverified footprint estimate do not establish continuing reserve capacity. No independent proof that the parent must mean the entire host volume was found. |
| **R-2 — checkpoint as event** | Acceptable concretization of existing capture/checkpoint semantics. It does not require a new semantic record kind. Preserve attribution, evidence links, watermark and lifecycle behavior. |
| **R-3 — declarations for agent sessions** | Defensible conservative application to agent-authored writes, distinguished from a human’s direct entry. The parent’s agent-principal wording should be explicitly reconciled at acceptance; do not claim the parent literally names these sessions. |
| **R-4 — T150 through coordination** | Preserves the deliberate-write declaration guard available in this slice. The later inference operation and dependent-review-obligation behavior remain deferred; they are not qualified here. |
| **R-5 — source classes** | **Fails**, F-G0-06. Avoiding A/C forgery does not satisfy the separate input-class union rule. |
| **R-6 — record before socket write** | Conservative exposure accounting is reasonable. A committed release record must not be presented as proof of actual receipt. It does not solve the send/barrier race, F-G0-01. |
| **R-7 — group/position ancestry edge** | Reasonable compact representation if immutable release contents and membership history make its expansion recoverable. No need for per-item edges was established. This does not prove delivery or current consumer availability. |
| **R-8 — decision subset** | **Fails**, F-G0-07. Deferring validated decisions does not defer checks already required for recorded decisions. |

Except for SC-G0-01’s authority conflict, these findings do not require changing the ratified architecture to accommodate the draft.

## 4. Slice coverage, adaptations and discriminating evidence

Every invariant and scenario explicitly enumerated for Slice 1a-core in core §16 and annex R17 has a named entry in the proposed evidence inventory. **Named coverage is complete; semantic and executable coverage is not.**

| Obligation group | Proposed contracts and cases | Review assessment |
| --- | --- | --- |
| Commit ownership, identity, capture | D4 §§3–8; S-1/S-2, T10, T25(a), T64, C-1/C-2 | Useful real-owner boundaries; source propagation and crash-recovery contract gaps remain. |
| Eligibility, release and provenance | D4 §§7, 10, 13; T14, T63, T111, T148/T167, F1-man | Broad path inventory is appropriate. T02’s commit-only oracle misses the protected send outcome. |
| Exact retrieval and coverage | D4 §§9–10; T141–T147, T163–T166, O4 | Independent matcher and representation distinction are sound choices. Contradictory cap semantics remain. |
| Overview and coordination | D4 §§11–12; T36, T46, T55, T56, OV2 | Replay comparison and negative variants are useful. Decision integrity is under-specified. |
| Deletion and redaction | D4 §§12, 15–16; T03(a), T04, T84, T153–T155, T168, D2-status | Correctly separates authored descendants and UPMS-derived representations. Actual purge/restore behavior remains unexecuted; recovery defects are blocking. |
| Retained metadata and history | D4 §§5, 12–14; T97, T112, H1-anc, S-6 | Appropriate retained-record inventory. Schema/content scans will need to cover encrypted canonical columns as well as object-store payloads. |
| Context and limits | D4 §§10.6, 10.8, 16; T17, T158, T166 | Does not yet establish actual tokenizer/capacity conformance. |
| Declarations and deterministic resolution | D4 §§8.4, 10.2; T150, P-RES | Suitable early-slice direction. Resolution basis/position must remain recoverable in the persisted plan representation. |
| Comparative and rate evaluation | Evidence §6 | Retains the parent’s broad structure and joint-attempt lineage. The `k*` oracle and procedural freeze are not ready. |

The requested adaptations have these limits:

- **T13:** Deferring access records, markers, quarantine, sealing and objections to their introducing slices is reasonable. The remaining restrictive-control restore case is still blocked by F-G0-02 through F-G0-04.
- **T60:** Similarity plus shared exact terms is a legitimate early cross-language route without claiming guaranteed semantic recall. Retain the degraded-language assertion and original-language citations.
- **T111:** Embeddings, E2, hub lines and renderings exercise the current derived-tag boundary. Vocabulary and adapter cases remain future obligations.
- **T112:** The current retained-record subset is appropriate. It does not qualify later marker/access-record behavior or later payload-bearing dissent entries in the recovery log.
- **T142:** The identifier-extraction adaptation checks exact lookup versus unsupported semantic inference. It does **not** establish the original semantic extraction’s polarity behavior; that counterexample remains owed when such extraction exists.
- **T150:** Coordination is a reasonable current deliberate-write boundary. Captured-turn and declaration-share claims require the capture path actually bound by the owner.
- **T56:** Commit volume in one scope exercises the current overflow branch. It does not establish a shared scan budget across 50 scopes; retain that integration obligation for the multi-scope product.

**F621-01:** Answered at the documentary specification level. Evidence §4.2 explicitly limits equality to the same-resource-outcome case and separately permits honest status differences at the resource boundary. This preserves D2 §7.2 item 3 and annex T167. No execution or historical record was changed; this assessment is not an implemented-test pass.

## 5. Profile feasibility and Gate 0 sequencing

The profile correctly identifies many owner decisions and honestly states that no probe ran. It cannot yet serve as the requested bound instance.

Before implementation acceptance can be grounded in this package:

1. Resolve SC-G0-01 and revise the defective specifications as new frozen files.
2. Bind the actual capacity, off-site target, KMS, capture path, runtime/session interpretation and session grant.
3. Define consistent recovery of database, payload and key state for each promised fault class.
4. Bind the lifecycle workload and maintenance concurrency used by purge probes and T168. D2 §13’s larger-profile proposals do not automatically bind the pilot.
5. Run the required feasibility probes against those bindings, including off-site-only restore, uncertain append outcomes, key-copy inventory and the actual release/send boundary.
6. Freeze the evaluation procedure at Gate 0; set the expressly deferred numerical values after development-only calibration and before qualification.

P-7’s deterministic-output and throughput observations alone do not establish its stated latency-target objective. P-8’s inventory assertion needs a method that can detect omitted recoverable key copies. P-9’s single-segment rewrite measurement cannot establish aggregate purge capacity; the annex correctly requires T168 separately.

A nonqualifying file-based key store must not acquire qualified-KMS status merely through owner selection. Likewise, a conservative tokenizer substitute cannot acquire the actual-tokenizer guarantee through a small empirical comparison.

These are feasibility and binding obligations. The absence of implemented Gate 1 contract cases is not, by itself, a reason to reject a Gate 0 test **specification**; the defects in the proposed contracts and oracles are.

## 6. Prior tensions, independence and evidence limits

The tension search covered current ratification and decision records, the D2 1.7 review, relevant predecessor-review headings/status entries, the workplan index and semantic-history retrieval/ratification entries. No connected native issue capability was available. Native issues and original owner conversations remain outside coverage.

| Recorded subject | Native asserter and inspected status |
| --- | --- |
| F621-01 | Codex AI reviewer; retained open/nonblocking by the ratification and D2 1.7 review. Its requested documentary qualification is now present, as assessed above. |
| D2 1.4–1.6 population, retry and assurance challenges | Codex AI reviewer; later closure assessments recorded in the D2 1.7 review. Their original calculations were not independently reproduced here. Current joint-lineage and population clauses were inspected directly. |
| D-101 scale-adequacy challenge | History/index attribute the expanded requirement to the owner and the challenge to Claude’s formulation of that requirement. Current parents provide the retrieval architecture; this review supplies no new larger-scale qualification. |
| Inspection-surface acceptance boundary | The owner ratification, recorded by Claude, expressly excludes marked beyond-deliverable surfaces. SC-G0-01 reports the resulting unresolved conflict with operative required behavior. |

These entries are not an omission-free historical audit or a new disposition of prior records.

No UPMS implementation, benchmark, real-user study, generator audit or realized scientific result was produced, run or reviewed. One proposed package was examined; no executable product variant was selected. Constructed failure trajectories and the shared-cost example are review arguments, not measurements. Earlier author search and selection history was not reconstructed.

The material findings concern confidentiality, provenance, durability, recovery and validity of gate evidence. No retention or product-inspection requirement is added by this review. Technical review cannot accept a surface explicitly left beyond the owner-approved deliverable.

No file was edited, created, renamed or deleted, and no writing Git command was run. The invoking process remains the custodian for saving this review verbatim.

## 7. Decisions and owner questions

| Gate 0 deliverable | Decision | Principal reasons |
| --- | --- | --- |
| **Pilot profile 0.1** | **NO-PASS** | Material instance choices remain unresolved; recovery topology/procedures and feasibility probes do not establish the bound promises; tokenizer substitution is insufficient. |
| **D4 specification 0.1** | **NO-PASS** | SC-G0-01; release fencing, recovery-log atomicity and replay closure, context allocation, class propagation, recorded-decision integrity and contradictory cap behavior. |
| **Evidence specification 0.1** | **NO-PASS** | Send-versus-commit oracle gap, incomplete recovery fault discrimination, invalid additive `k*` construction, inconsistent failpoint/recovery expectations and an underbound study procedure. |

Questions requiring owner decisions:

1. Which inspection surfaces are accepted for Slice 1a-core despite the ratification’s explicit beyond-deliverable exclusion—specifically the restore coverage line and applicable decision-status labels?
2. What concrete capacity, off-site target, KMS and fault-recovery instance should the revised profile bind?
3. Which capture path and session grant should the pilot use, after the runtime feasibility results?
4. What pilot lifecycle workload and maintenance concurrency should bound purge feasibility and T168?
5. After calibration, which class, workload-family and separate language claims must qualification establish, and what resources are available for their complete samples and audits?

**Gate 0 remains unpassed.** This review authorizes no implementation, installation, deployment or promotion of the candidates.

## Appendix A. Procedural-source identities

These sources supplied review guidance, not UPMS authority. Paths are relative to `/home/samjin/.codex/`.

| Source | SHA-256 |
| --- | --- |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `skills/software-design/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-design/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `skills/software-design/references/semantic-definition-and-traceability.md` | `584af70c51e2e0a58a2ed432be0c71546c84824e635c47492cdf1ee67d30de3c` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

Memory supplied review discipline only. Current authority, identities and findings were checked against repository text.

