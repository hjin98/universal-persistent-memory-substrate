# UPMS Gate 0 Specification Package 1.6 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this session.

**Date:** 6 November 2026, America/Chicago.

**Reviewed file identities:** Paths below are relative to `workplans/active/`, except where marked repository-root. Hashes identify inspected bytes, not acceptance.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_1_6.md` | `816ddbaff6568ef7ca76d435d96d0ae4a162f91177406d0a3db71a13ae9c11b8` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_6.md` | `827271d79b9c637fb41e89756a2f446a2862bec10871a934c7fb01cf1023e0a5` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` | `790ffd765376dacb0b90b0c658d4b8fa180963220b0fc7611fc4cd1bd72aaf21` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` | `465acb17e6c3f80637ec4a40470f9585ae134975cde545c6d1bcaa6df45041bf` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |
| `UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md` | `2f7d25814aaa045e95902a13d6e5feaaf8be418ac27b293e4627e90f43d77e58` |
| `UPMS_Gate0_Specification_1_5_Independent_Review.md` | `ce2c6de722d2c2fe1439f0f813b5b442d56ee7a3b6487bd94ea5e0caaea2f960` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_6_Change_History.md` | `6e155fec3bab3706bd78bc25c963b78d7a738d54a9b21c600eb65812b50f2854` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_5.md` | `371d0b1cc0f939f0b9bc94a9c05fdbdbdc6fce438ccdc23b1ae6ce0c76aa4abc` |
| `UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md` | `99c54e534a2e610360eacc2ce70ca6b1892d610191c6c2ee1923958611b34b03` |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| `UPMS_Gate0_Specification_1_4_Independent_Review.md` | `d46b57786f09319cf997365a97736ceccacdce9d4c3ecdcdf2ca89a3ca8939be` |
| Repository-root `AGENTS.md` | `9aa6e0b0d9b0fb92cfc629ed05da6b222d0150830f13e749d2799b4190e0e1e4` |
| Repository-root `workplans/README.md` | `ec86d84c55a5e43983eee0d32e8722164e9c15e2c2c1380b1bdfc1162208cbfe` |
| Repository-root `history/SEMANTIC_EVOLUTION.md` | `2d8f998f080102e59a79bc1d2256d05fed6f960811b794f963b48a40ca0cfdae` |

**Procedural and historical sources:** Paths below are relative to `/home/samjin/.codex/`. Memory supplied historical review-process guidance only; substantive conclusions were checked against current repository text.

| File | SHA-256 |
| --- | --- |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Parts read and not read:** I read the request first, then verified its hash and all 13 directly bound hashes with `sha256sum` before substantive review. All matched. I read `AGENTS.md`, evidence 1.6’s main text and Appendix A, every V- and W-extension, D4 0.9 throughout, profile 0.7, the complete 1.6 change history, the 1.5 review, both ratification records, D-121/D-122 and proposed D-123.

Appendix B received targeted semantic inspection and a complete mechanical ID/status recount. I did not independently re-derive all 608 mappings. Complete predecessor bytes were used for reconstruction; evidence 1.5 was not independently re-reviewed throughout. The 1.4 review received targeted inspection to identify previous sampling.

The retrieval-and-scale annex was read throughout. Core inspection was targeted, including §§4.3, 6.3, 7.3.3–7.3.4, 12.3–12.4 and 15–18.1. D1 inspection concentrated on §§11–15; D2 inspection covered selected authority, pruning, budget, evaluation and reopening provisions. Other parent sections were not freshly audited in full. Numerical proofs, statistical calculations and qualification sample sizes were not independently reproduced.

The anonymous-review, checking, mathematics and Slice 4 annexes, original owner conversations, native issues and complete historical review chains were not inspected substantively. Embedded references were not recursively hash-verified. No implementation, running integration, generator, dataset, KMS deployment, storage installation or backup service was examined.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`; HEAD `cf6c29ce6626c067f9eba349a222339625463259`, matching the requested `cf6c29c`. Completion verification repeated all 14 request/package hash checks successfully; HEAD remained unchanged.

**Reviewer continuity:** I am the same reviewer and family as the reviews of packages 0.1 to 1.5, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques. **This review is not blind.** I am outside the author’s Claude family. Repeated exposure creates anchoring and common-mode limits. No subagents were used.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. The software-implementation skill governed this D4 evidence review.

**Evidence status:** Documentary falsification by Codex as an AI reviewer. Constructed trajectories below are not observed UPMS failures.

## 1. Serious Challenge

### SC-G0-01 — Retained: required Slice 1a-core surfaces still need owner acceptance

**Earliest owner:** Product-scope authority across D1/D3; owner disposition required.

D1 1.20 §11 marks the relevant surfaces:

> beyond the requested deliverable

Core 6.21 §17.2 states:

> Technical review cannot accept any of these on the owner's behalf.

The D1/core ratification §3 says those surfaces:

> are not accepted by this record.

Proposed D-123 remains explicitly:

> not decided

The three surfaces are the restore coverage line, decision status limited to `reported` and `recorded` with its labels, and the “cites a withdrawn record” label.

**Counterexample trajectory:** The owner accepts neither D-123 nor a compatible alternative. Building these surfaces exceeds accepted product scope; omitting them fails required Slice 1a-core behavior in core §§6.9 and 12.4 and the applicable acceptance cases.

**Consequence:** Technical review cannot close Gate 0 or authorize these surfaces.

**Bounded repair:** The owner accepts the exact scope proposed in D-123 in a bound decision record, or chooses a compatible alternative through affected D3 review.

**Status:** Retained, owner-open and accurately disclosed. No new Serious Challenge to accepted D1, D2 or D3 was established within this review’s coverage.

## 2. Findings by earliest owning domain

### D4 — F-G0-55 is closed at specification level

Evidence §4.10 W-8 no longer asserts refusal merely because an event revision was retracted, an item was not suppressed, or a deletion had already been cancelled. It now separates three operations.

**Late fresh cancellation.** W-8 specifies:

> a fresh `cancel_deletion` (new `request_id`) by the requester's session at or after its `execute_at` → `deletion_too_late`

D4 §12.6 states:

> At or after `execute_at` the call is refused with `deletion_too_late` and the deletion proceeds, since an established barrier is never lifted (core §12.4).

For the otherwise unchanged scheduled deletion used by this trajectory, the refusal and subsequent barrier are contractual.

**Exact retry.** W-8 specifies:

> an exact retry of that successful call (same `request_id` and arguments) → the first result, `cancelled`, with no second control and no other effect

D4 §6.2 states:

> Same `request_id` and same argument digest returns the first result

The retry is therefore distinguished from a fresh transition attempt. Treating it as a new cancellation is the named broken variant.

**Revision conflict.** W-8 uses a fresh request from a principal permitted to read and correct the target, with stale `expected_revision`. D4 §6.2 states:

> A stale `expected_revision` returns `revision_conflict` with the current revision, if the caller may read it.

This fixture avoids the authorization-before-revision problem of F-G0-51.

**Post-retraction correction.** W-8 now says the formerly disputed cases:

> are not asserted either way.

That is an appropriate boundary. D4 §12.3 specifies:

> On an event: a replacement creates a new event revision with `prior_revision`; a retraction creates a retraction control.

The revision does not invent terminality after retraction or replace the unsupported refusal with unconditional acceptance.

**Counterexample disposition:** The previous counterexample—an authorized replacement correction of a retained, retracted event revision—is no longer rejected by W-8 solely because of the retraction. The fresh-request/retry conflation is also removed.

**Consequence:** F-G0-55 no longer blocks evidence 1.6. Appendix B N-8’s coverage claim is supportable as a planned specification claim.

**Execution boundary:** None of these cases or mutants has run. Closure is documentary.

### D4 — No additional blocking finding established in the sampled extensions

I sampled operation-specific oracles beyond those emphasized in the 1.4 and 1.5 reviews, including V-1, V-24, V-27, V-34, V-49, V-57, V-60, V-64 and W-1, W-11–W-14, W-18, W-21 and W-24. I also rechecked V-65 and the revised W-8.

| Sample | Operative check and assessment |
| --- | --- |
| V-1 | Direct-entry own-record reads after removing scope `read` agree with D4 §7.1’s own-record entitlement and core §7.3.4. |
| V-24 | Unknown and closed session keys allocate new sessions under D4 §4.3’s open-session matching rule. |
| V-27 | Tampered, foreign and expired watermark tokens agree with D4 §5.1’s authenticated, principal-bound, 24-hour tokens. |
| V-34 | A class cap below 2 seconds remains effective under D4 §10.6’s minimum rule. |
| V-49 | The allocation-expiry boundary agrees with the 10-minute validity of D4 §10.10. Acceptance still requires an otherwise valid allocation. |
| V-57 | Cancellation by the requester session and by direct entry are both expressly allowed before `execute_at` by D4 §12.6. |
| V-60 | The bounded send-owner write is grounded in D4 §13.2. |
| V-64 | Mutation-tool JSON plus text output agrees with D4 §19’s requirement for each tool. |
| W-11 | A missing `request_id` violates D4 §6.2. The case appropriately does not invent an error-code identity. |
| W-12–W-14 | Atomic capture, object/directory durability and run-owned staging agree with D4 §8.2. |
| W-18/W-21/W-24 | Allocation enforcement, excluded slice surfaces and separate deletion-unit payloads agree with D4 §§16, 1.2 and 15. |

V-65 deserves an explicit parent check because its refusal could otherwise look like an unsupported restriction on a read operation. Core §4.3 expressly includes `deletion_status` in the operation family whose required right is:

> Own items: `write`; others' items: `curate`

D4 §19 also places the deletion tools within the session grant. V-65’s default-grant other-session refusal therefore has an operative parent basis; ordinary `read` alone does not establish its acceptance.

These checks did not expose another F-G0-51/F-G0-52/F-G0-55 pattern. They do not prove that every remaining oracle or mapping is correct.

## 3. Change fidelity and retained closure

### 3.1 The declared edits reconstruct 1.6 exactly

I applied E.16.1 through E.16.3 sequentially to the complete bound predecessor **in memory**. Each old passage occurred exactly once. The resulting bytes matched evidence 1.6 exactly:

`827271d79b9c637fb41e89756a2f446a2862bec10871a934c7fb01cf1023e0a5`

The complete evidence-specification delta is:

1. Title.
2. Revision summary in **Kind**.
3. W-8.

No undeclared evidence-specification change was found.

### 3.2 Inventory recount

Appendix B contains **608 unique clause IDs**.

| Status | Stated | Recounted |
| --- | ---: | ---: |
| `covered` | 550 | 550 |
| `structural` | 26 | 26 |
| `not-testable` | 20 | 20 |
| `owner-blocked` | 10 | 10 |
| `later-slice` | 2 | 2 |
| **Total** | **608** | **608** |

The recount recognizes status columns without splitting code expressions containing `|`. These totals establish inventory consistency, not completeness or runtime coverage.

### 3.3 Earlier closure retained

| Finding | Present disposition |
| --- | --- |
| F-G0-54 | W-7 is unchanged. Its foreign, forged, incomplete-offer and exact-retry branches remain separate; no single-use offer rule is introduced. Closure retained at specification level. |
| F-G0-51 | V-18 is unchanged and preserves authorization before revision disclosure. |
| F-G0-52 | W-10 is unchanged and preserves the operation-specific distinction between a barred supersession target and a barred decision basis. |
| F-G0-53 | V-15 is unchanged and separately observes each bound processor’s input boundary. |
| F-G0-50 | Inventory-count closure retained and independently recounted. |

These are bounded closure decisions, not executed acceptance results.

## 4. Recorded tensions and evidence limits

The local tension search covered the bound package, predecessor review, change dispositions, ratifications, D1 §§13–15, D2’s reopening/open-question provisions, and targeted searches of the workplan index and semantic history.

| Subject and recorded asserter | Recorded status and present assessment |
| --- | --- |
| SC-G0-01, Codex AI reviewer | Owner-open in the predecessor review and proposed D-123; remains open. |
| F-G0-55, Codex AI reviewer | Blocking in 1.5; Claude’s 1.6 disposition claims repair. The operative W-8 closes the identified defect at specification level. |
| F-G0-54 and F-G0-51–53, Codex AI reviewer | Prior documentary closure retained for unchanged passages within the stated scope. |
| F621-01, Codex AI reviewer | Both ratifications retain it open. Evidence T148/T167 separates equal-resource outcomes from the resource-outcome boundary; no executed qualification closes it. |
| D-101 adequacy challenge, recorded as asserted by Claude on the owner’s expanded requirement | D1 §13 records applicability to the larger requirement and binds the challenge to core 6.17’s adequacy beyond its pilot envelope. This review establishes no larger-profile qualification. |
| Declaration reliability, carried limitations and qualification affordability | D1 §15 and D2 §14 retain empirical and resource questions. Planned procedures establish neither feasibility nor measured reliability. |

Native issues, original owner conversations and complete predecessor chains were not searched. Recorded asserters and dispositions above are what the inspected documents state, not independently authenticated conversations or an omission-free tension history.

Executed checks were read-only hash checks, textual inspection/search, inventory analysis and in-memory reconstruction. **No UPMS contract test, mutation run, feasibility probe, benchmark, generator audit or user study ran.**

The examined envelope was documentary conformance, oracle discrimination, revision fidelity and authority boundaries. Materiality was assessed against authorization, lifecycle and retry correctness, permitted processing, provenance and valid gate decisions. Runtime feasibility, actual mutant detection, empirical reliability and comparative benefit remain unexamined.

One successor evidence package was assessed against its predecessor and parents. No executable product variant was selected. Earlier author search and selection history remains unverified beyond the inspected disclosures.

No retention policy or product inspection surface changed. No file was edited, created, renamed or deleted, and no writing Git command ran. Saving this review verbatim remains the invoking process’s responsibility.

## 5. Gate 0 decisions

| Deliverable | Decision | Basis |
| --- | --- | --- |
| **Evidence specification 1.6** | **PASS as a Gate 0 specification deliverable, conditional only on the owner accepting the exact three-surface scope proposed in D-123** | F-G0-55 is closed; the declared changes reconstruct exactly; no further blocking defect was established in the sampled extensions. |
| **D4 specification 0.9** | **PASS retained, conditional only on the same D-123 acceptance** | No D4 contract change is needed to repair W-8. This retains the preceding bounded specification decision. |
| **Pilot profile 0.7** | **NO-PASS retained** | Concrete owner bindings and required Gate 0 feasibility evidence remain absent. |

**Gate 0 remains unpassed.** The evidence-specification PASS concerns the fitness of the planned evidence deliverable; it does not assert that its cases have passed.

Core §16 requires profile-bound storage, KMS, backup/restore, recovery-log/off-site-copy and MCP principal/session/capture-path feasibility evidence. Core §18.1 requires KMS, backup and restore feasibility before specification freeze. Profile §6 states:

> **None has been run.**

Remaining owner-dependent closure is:

1. A bound acceptance of D-123, or an alternative routed through affected review.
2. Host encryption state, capacity allocation, pilot lifecycle workload and maintenance concurrency.
3. Secondary services, endpoints, locations and shared failure domains.
4. KMS choice, recoverable state and key versions, and recovery credentials supplied through an appropriate secure channel.
5. Capture-path and session-grant choices informed by feasibility evidence.
6. Authorization and resources for the installation, downloads and secondary/KMS probes, followed by actual results.
7. A D2/D3 compatibility disposition if P-6 cannot establish remaining-input reporting and one allocation per model input.

Owner choices enable feasibility work; they do not establish its success. Future Gate 1 tests do not replace evidence required at Gate 0.

D-121 already names English and Chinese. D-122 freezes the evaluation procedure at Gate 0 and leaves owner-set values until after development calibration and before qualification. Those later values are not additional immediate Gate 0 blockers.

These technical decisions do not ratify candidates, accept product scope, authorize implementation or qualify a running system. A different owner disposition of D-123 requires affected review.

## 6. Questions for the owner

1. Do you accept the exact three-surface scope proposed in D-123? If not, which compatible alternative should D3 adopt?
2. Which secondary services, endpoints, locations and shared failure domains should the profile bind?
3. Which KMS and recovery arrangement, host encryption state, capacity allocation, lifecycle workload and maintenance concurrency are accepted?
4. After feasibility probes, which capture path, session interpretation and default session grant should govern?
5. Once the instance is concrete, is the required installation/download and secondary/KMS probe work authorized?
6. If P-6 cannot support the context-accounting contract, which D2/D3 compatibility decision should follow?
7. After calibration, which class, language and workload-family claims must qualify, at which limits and attempt schedule, with which generation and human-adjudication resources?

