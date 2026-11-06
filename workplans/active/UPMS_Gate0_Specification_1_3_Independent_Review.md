# UPMS Gate 0 Specification Package 1.3 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this session.

**Date:** 6 November 2026, America/Chicago.

**Reviewed file identities:** Paths in the following table are relative to `workplans/active/`, except where explicitly marked repository-root. Hashes identify inspected bytes; they do not establish acceptance.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_1_3.md` | `1c0707ae04a38b28b698fbb9ddfc76a7572046944d2df7feea8fb72bf8ede791` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_3.md` | `a8ad700ee8152e840e7b54087c0a0fb007d3bbadb1c44f921ed2d6907d408a78` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` | `790ffd765376dacb0b90b0c658d4b8fa180963220b0fc7611fc4cd1bd72aaf21` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` | `465acb17e6c3f80637ec4a40470f9585ae134975cde545c6d1bcaa6df45041bf` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |
| `UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md` | `2f7d25814aaa045e95902a13d6e5feaaf8be418ac27b293e4627e90f43d77e58` |
| `UPMS_Gate0_Specification_1_2_Independent_Review.md` | `202a73be78d59c30e5307b1fa06f9cc9a1eee2c3e1f2befca66c3fce71be03b7` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_3_Change_History.md` | `8e35f1c45da9b87ccf2a99e9b2c2929f6b4c098ec705ba44409edc8091ca0600` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_2.md` | `28c7975e3a368b38b427a5157ea859a83b5ef65045270325fe9d07f07a03674d` |
| `UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md` | `99c54e534a2e610360eacc2ce70ca6b1892d610191c6c2ee1923958611b34b03` |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| Repository-root `AGENTS.md` | `9aa6e0b0d9b0fb92cfc629ed05da6b222d0150830f13e749d2799b4190e0e1e4` |
| Repository-root `workplans/README.md` | `cdc27b6789bef4ffe695da5991835d391d7a551b3047a19b9c904f3314f2c8cc` |
| Repository-root `history/SEMANTIC_EVOLUTION.md` | `fbcf0bc63d83e963e499ef86eebdaf572e6c267441e43c6986f8766bcc8e40e3` |

**Procedural and historical sources:** Paths below are relative to `/home/samjin/.codex/`. These supplied review procedure and historical orientation; current UPMS conclusions were checked against the repository texts.

| File | SHA-256 |
| --- | --- |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `skills/software-implementation/references/evidence-evolution-and-dependencies.md` | `8fe20778d49d0546a3a9523aaab3ea287dbd50f48ea43af779f30e1b7fc8001d` |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Parts read and not read:** I read the request first and `AGENTS.md` before substantive review. I inspected the evidence specification’s main text, including every V- and W-extension, its predecessor review, change-history dispositions, profile 0.7, D4 0.9 throughout, both ratifications, D-121/D-122 and proposed D-123. Appendix B received targeted semantic inspection of changed mappings and coverage categories, plus a complete mechanical identity and status recount. I did not independently re-derive all 608 mappings.

Complete predecessor and change-history bytes were used for reconstruction; the predecessor inventory was not independently re-reviewed throughout.

The retrieval-and-scale annex was read throughout. Core inspection concentrated on §§6.9, 7.4 and 16–18, with heading and targeted searches elsewhere. D1 inspection covered its D2 handoff, adequacy, inspectability, dependency/open-challenge provisions and answer semantics. D2 inspection concentrated on pruning, exact routes, ordering, budgets, evaluation, qualification and reopening. Other parent sections were not freshly audited in full; numerical calculations and statistical arguments were not independently reproduced.

The anonymous-review, checking, mathematics and Slice 4 annexes, original owner conversations and complete historical review chains were not substantively re-reviewed. Native issues were not inspected; no GitHub issue-search tool was available. Embedded references were not recursively hash-verified.

No implementation, running integration, generator, dataset, KMS deployment, storage installation or backup service was examined.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`, HEAD `004e980f522a01abede64bd9bab6088afc217aa0`.

**Integrity:** Before substantive review, `sha256sum` verified the request and all 13 files it binds: **all 14 checks matched**. Completion verification repeated all 14 successfully. HEAD remained unchanged. Two working-tree observations agreed; unrelated untracked paths were left untouched.

**Reviewer continuity:** I am the same reviewer and family as the reviews of packages 0.1 to 1.2, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques. **This review is not blind.** I am outside the author’s Claude family. Repeated exposure creates anchoring and common-mode limits. No subagents were used in this review.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. The software-implementation and software-design skills were applied.

**Evidence status:** Documentary falsification by Codex as an AI reviewer. The trajectories below are constructed counterexamples, not observed UPMS failures.

## 1. Serious Challenge

### SC-G0-01 — Product-scope acceptance remains owner-open

**Earliest owner:** D3/product-scope binding, constrained by D1 §11 and the owner’s ratification boundary.

D1 1.20 §11 marks the relevant product inspection surfaces:

> beyond the requested deliverable

Core 6.21 §17.2 states:

> Technical review cannot accept any of these on the owner's behalf.

The D1/core ratification, §3, says those surfaces:

> are not accepted by this record.

Proposed D-123 remains explicitly **“not decided”**.

**Counterexample trajectory:** The owner neither accepts D-123 nor accepts a compatible alternative. Implementing its three surfaces exceeds accepted product scope; omitting them fails the corresponding required slice behavior.

**Consequence:** Technical review cannot close this authority boundary.

**Bounded repair:** The owner accepts the exact proposed three-surface scope, accepts a compatible revision, or routes an alternative through D3 in a bound decision record.

**Status:** Open and accurately preserved by the package. No new Serious Challenge to accepted D1, D2 or D3 was established within this review’s coverage.

## 2. Findings by earliest owning domain

### F-G0-51 — V-18 uses the conflict-recording operation as a forbidden-operation oracle

**Earliest owner:** D4 evidence specification.

**Affected:** Evidence §4.9 V-18; Appendix B C-6.1-3.

V-18 specifies:

> GRANT-1: a default-grant session sends `close_coordination` with a stale `expected_revision` on a direct-entry record → `forbidden`, not `revision_conflict`.

D4 0.9 §12.1 specifies the exception for this operation:

> any other attempt is **recorded as a conflict**, not refused

Its D3 parent, core §6.9, likewise states:

> Only the author, or a holder of `curate` on the scope, closes or supersedes a record; any other attempt is recorded as a conflict.

Evidence Appendix B C-12.1-22 correctly inventories `close_coordination` by anyone else as “recorded as a conflict, not refused”; X30 supplies that positive conflict-recording case.

**Counterexample trajectory:** Create a coordination record by direct entry. A default-grant session can read it but cannot close it as its author or a curator. Submit V-18’s call. The operation-specific behavior records the attempt as a conflict without closing the target. V-18 instead demands `forbidden`. A stale expected revision does not supply authority to replace the operation’s conflict treatment with a different refusal policy.

**Consequence:** V-18 is not a valid discriminator for authorization-before-revision checking. It introduces an oracle that disagrees with the operative operation contract. Implementing its expected refusal would undermine the retained conflict-recording requirement.

**Bounded repair:** Use an operation for which D4 actually requires `forbidden` in this situation—for example, correction of a readable direct-entry record by a default-grant session. Supply a stale expected revision, valid remaining arguments and a fresh request identity; require `forbidden` before revision disclosure. Keep `close_coordination`’s conflict behavior separately covered.

**Status:** Blocking evidence-specification defect. No parent change is needed.

### F-G0-52 — W-10 assigns the wrong refusal to a decision’s barred basis

**Earliest owner:** D4 evidence specification.

**Affected:** Evidence §4.10 W-10; Appendix B N-10.

W-10 specifies:

> `record_coordination` whose `supersedes` or basis is under a deletion barrier → refused `not_found_or_unauthorized`.

D4 0.9 §12.1, decision integrity check 1, states:

> every basis record exists, is readable by the decider and is cited by exact revision; otherwise the commit is refused with `basis_invalid{reason}`

The specified reason is:

> `absent_or_unreadable`

D4 §7.1 includes barriers in eligibility. A basis made unreadable by deletion therefore fails this basis check. Evidence X19 and Appendix B C-12.1-9a already preserve the corresponding `basis_invalid` refusal.

**Counterexample trajectory:** Obtain a valid key offer. Place basis revision B under an acknowledged deletion barrier. Submit an otherwise valid decision citing B by exact revision, with all unrelated authorization and exposure requirements satisfied. D4’s decision-basis check refuses it with `basis_invalid{reason: absent_or_unreadable}`. W-10 requires `not_found_or_unauthorized` instead.

**Consequence:** A conforming decision validator fails the new oracle. Applying W-10’s generic error to every dependency would change the operation-specific error contract and conflict with existing evidence.

**Bounded repair:** Separate the `supersedes` and decision-basis trajectories. For the latter, retain the exact basis-specific refusal and identical treatment of absent and unreadable bases. Specify each trajectory’s valid prerequisites and discriminator independently.

**Status:** Blocking evidence-specification defect. This is an evidence correction, not a reason to revise D4’s basis error.

### F-G0-53 — V-15 still leaves independently breakable processor gates unstimulated

**Earliest owner:** D4 evidence specification.

**Affected:** Evidence §4.9 V-15, §7 and Appendix B C-3.2-11; residual full-duty coverage under F-G0-49.

D4 0.9 §3.2 requires:

> Only processors bound in the scope's configuration receive content

D4 §9.2 identifies language identification, embedding and rule extraction as UPMS processing. Core §7.4 states:

> No worker or alternate transport may bypass these rules.

V-15 identifies the affected processors as:

> embedder, language identifier, extractor

But its stimulus and oracle are only:

> remove the embedder from `eligible_processors`; capture → no embedding manifest or A vector; coverage names the span unprocessed.

Its named mutant is:

> embedder ignores scope config

Appendix B C-3.2-11 nevertheless remains `covered`, mapped only to T62 and V-15. T62 exercises an unbound translation request.

**Counterexample trajectory:** Preserve the embedder and translation gates, but let the language-identifier dispatch path ignore `eligible_processors`. When that processor is removed, capture still delivers content to it. Alternatively, let the extractor path ignore its binding. Neither defect is stimulated by removing only the embedder: the other processors remain bound in the specified case. Normal processing-manifest cases can also pass while all their processors are bound.

A broad removal of processor gating can be killed through the embedder branch while either narrower defect survives—the same coverage failure pattern F-G0-49 identified.

**Consequence:** The specified cases do not discriminate the entire processor-eligibility duty. Section 7’s improved mutation rule will expose this as a specification gap if the relevant branch-specific mutants are constructed; that future discovery does not make the known mapping complete at Gate 0.

There is also an observation boundary to preserve: absence of a committed manifest or vector alone does not establish that a processor received no input.

**Bounded repair:** Parameterize the negative case over the actual language identifier, embedder and rule extractor. Remove each binding separately, stimulate its real dispatch path and observe that content is not delivered to that processor. Keep the real enforcing owner in the path; trace the dispatch/input boundary rather than inferring nondelivery only from absent outputs. Give each independently breakable branch a corresponding mutant, or mark its coverage gap explicitly until specified.

**Status:** Blocking evidence-assurance defect. The parent rule is coherent; no additional product mechanism or owner policy is required.

## 3. Closure of F-G0-49 and F-G0-50

### 3.1 F-G0-49: substantial repairs, incomplete full-duty closure

The former completeness overclaim is repaired. Section 7 now states:

> **What it does not check:** whether the inventory is complete; an obligation with no row is never mutated.

It also requires:

> where a row lists several duties, each duty is mutated separately.

These are appropriate limits and stronger discrimination requirements.

The specific counterexamples from the 1.2 review have documentary repairs:

| Earlier counterexample | Assessment of 1.3 |
| --- | --- |
| Missing §22 dependency pinning and affected-evidence reruns | **Specified.** N-1/W-1 adds dependency pinning; N-2/W-2 rejects stale evidence after a dependency-hash change; N-3/W-3 addresses initial-default replacement through configuration identity. These mechanisms have not executed. |
| KMS recovery only observed for node loss | **Specified.** V-2 names node loss, corruption with post-cut rotation, site loss and process restart, with restore-before-payload-read ordering and successful decryption. V-4 separately discriminates secondary durability before new-key use. |
| Temporal fields present without distinct-value observations | **Specified.** V-3 gives deliberately different commit, valid, occurrence and observed times, precision observations and field-specific mutants. |

The temporal fixture and per-fault-class KMS observations answer the identified examples at specification level. Their realization must use the allowed clock and real recovery owners; no execution is claimed here.

However, **F-G0-49’s broader full-duty assurance is not closed**: F-G0-53 supplies a surviving branch-specific counterexample. The narrowed §7 claim should be retained.

### 3.2 F-G0-50: closed

The final Appendix B contains **608 unique clause IDs**, comprising the original 572 C-rows and 36 N-rows.

| Status | Stated | Recounted |
| --- | ---: | ---: |
| `covered` | 550 | 550 |
| `structural` | 26 | 26 |
| `not-testable` | 20 | 20 |
| `owner-blocked` | 10 | 10 |
| `later-slice` | 2 | 2 |
| **Total** | **608** | **608** |

The category-count discrepancy is repaired. Correct counts do not establish semantic completeness.

## 4. Change fidelity and adversarial-verification assessment

All seven change-history replacements were applied sequentially to the complete predecessor **in memory**. Each old passage occurred exactly once at its application point. The reconstructed result was byte-identical to the bound evidence specification 1.3.

The 68 V-extension rows reference **74 distinct C-clause IDs**. Appendix B adds **36 N-rows**. These structural claims reconcile.

The author expressly discloses that the inventory verification came from a Claude subagent of the author’s family. That work is useful author-side verification, with genuine improvements, but is not independent corroboration.

Independent sampling produced mixed results:

- V-2, V-3 and V-4 materially strengthen the earlier KMS and temporal examples.
- V-7 adds a useful comparison between delivered material and the release record’s exact contents.
- W-1 to W-3 restore the omitted dependency/evidence obligations.
- V-18 and W-10 introduce the incorrect operation-specific outcomes described above.
- V-15 does not cover all the processor branches it identifies.

Thus the change map is faithful, but the claimed adversarial verification does not warrant full-duty closure. No conclusion of omission-free inventory coverage follows from this review’s sampling either.

The retained §7 rule remains valuable: surviving mutants must stay visible as specification gaps. Known gaps should be repaired in the evidence specification before its Gate 0 acceptance, rather than relying on implementation to discover them again.

## 5. Recorded tensions and evidence limits

The tension search covered the bound request, candidates, predecessor review, revision dispositions and ratifications; D1’s dependency and open-challenge provisions; D2’s qualification and reopening provisions; and targeted searches of the workplan index and semantic history.

| Subject and recorded asserter | Recorded entries and present assessment |
| --- | --- |
| **SC-G0-01**, Codex AI reviewer | Owner-open in the 1.2 review; retained by proposed D-123 and the candidates. Remains open. |
| **F-G0-49**, Codex AI reviewer | Blocking in 1.2; Claude’s 1.3 change history claims repair. Claim narrowing and the named examples are repaired; F-G0-53 prevents broader full-duty closure. |
| **F-G0-50**, Codex AI reviewer | Nonblocking count defect in 1.2; Claude claims recount. Independently recounted and closed here. |
| **F621-01**, Codex AI reviewer | Both ratifications retain it open. Evidence T148/T167 preserves the same-resource-outcome versus resource-outcome-boundary distinction. No execution establishes closure. |
| **D-101 adequacy challenge**, recorded as asserted by Claude on the owner’s expanded requirement | D1 §13 identifies it as applicable to the larger requirement and as a challenge to core 6.17’s adequacy beyond its pilot envelope. This review supplies no larger-profile qualification. |
| **Declaration reliability and carried limitations**, D1 §15 | Remain empirical obligations. Planned procedures do not establish measured reliability. |

The predecessor review reports technical closure of SC-D216-01 followed by D2 1.7 ratification. I inspected the current qualification text and ratification but did not freshly audit that historical review or reproduce its statistical argument.

Native issues, original owner conversations and full historical chains were outside the search’s coverage. Inspected records establish their recorded assertions and dispositions, not an omission-free history.

Executed checks were read-only identity checks, textual inspection/search, inventory analysis and in-memory reconstruction. No UPMS contract test, mutation run, feasibility probe, benchmark, generator audit or user study ran.

The examined envelope was documentary conformance, oracle discrimination and change fidelity. Materiality was judged against authorization, permitted processing, provenance, lifecycle correctness and valid gate decisions. Runtime feasibility, actual mutation detection, empirical reliability and comparative benefit remain unexamined.

One successor evidence package was assessed against its predecessor and parents. No executable product variant was selected. Earlier author/subagent search and selection history remains unverified beyond the inspected disclosures.

No retention policy or product inspection surface was changed. No file was edited, created, renamed or deleted, and no writing Git command was run. The invoking process is responsible for saving this record verbatim.

## 6. Gate 0 decisions

| Deliverable | Decision | Basis |
| --- | --- | --- |
| **Evidence specification 1.3** | **NO-PASS** | F-G0-51 and F-G0-52 introduce incorrect operation-specific oracles; F-G0-53 leaves a concrete processor-eligibility coverage gap. These are author-repairable matters, not owner decisions. |
| **D4 specification 0.9** | **PASS retained, conditional only on the owner accepting the exact three-surface scope proposed in D-123** | Its bound bytes are unchanged. The new evidence defects do not justify changing its coherent operation contracts. This retains the preceding bounded specification decision, not a fresh exhaustive parent audit. |
| **Pilot profile 0.7** | **NO-PASS retained** | Concrete owner bindings and mandatory Gate 0 feasibility evidence remain absent. |

**Gate 0 remains unpassed.**

Core §16 requires a bound profile and feasibility evidence for storage, KMS, backup/restore, the recovery log and its off-site copy, and the bound Codex integration. Core §18.1 places KMS, backup and restore feasibility before specification freeze. Profile §6 states:

> **None has been run.**

Owner-dependent closure still includes:

1. A bound disposition of D-123’s three surfaces.
2. Host encryption and capacity allocation; pilot lifecycle workload and maintenance concurrency.
3. Secondary services, endpoints, locations and shared failure domains; recoverable KMS state, versions and credentials sufficient to recover the log key.
4. Capture-path and session-grant choices, informed by the feasibility probes.
5. Authorization and resources for the installation, downloads and secondary/KMS probe work, followed by actual feasibility results.
6. A compatibility decision if P-6 cannot establish remaining-input reporting and one allocation per model input.

Selecting services does not establish their feasibility. Conversely, unexecuted Gate 1 acceptance cases are expected in a Gate 0 test specification; their future execution does not defer feasibility evidence already required at Gate 0.

D-121 names English and Chinese. D-122 freezes the procedure at Gate 0 and leaves owner-set values until after development calibration and before qualification. This review does not require those later values prematurely.

These technical decisions do not ratify a candidate, accept the profile, authorize implementation or qualify a running system. A different owner disposition of D-123 requires affected review.

## 7. Questions for the owner

1. Do you accept the exact three-surface scope proposed in D-123? If not, which compatible alternative should D3 adopt?
2. Which secondary services, endpoints, locations and shared failure domains should be bound, including KMS recovery state and credentials?
3. Which host encryption state, capacity allocation, lifecycle workload and maintenance concurrency are accepted?
4. After feasibility probes, which capture path, session interpretation and default session grant should govern the pilot?
5. Once the instance is concrete, is the installation/download and secondary/KMS probe work authorized?
6. If P-6 cannot support the required context accounting, which D2/D3 compatibility decision should follow?
7. After calibration, which class, language and workload-family claims must qualify, at which limits and attempt schedule, with which generation and human-adjudication resources?

F-G0-51 to F-G0-53 require no new owner policy. Their bounded repairs belong in a new evidence-specification revision.

