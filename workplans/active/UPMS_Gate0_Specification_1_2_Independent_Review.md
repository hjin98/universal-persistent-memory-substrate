# UPMS Gate 0 Specification Package 1.2 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this session.

**Date:** 6 November 2026, America/Chicago.

**Reviewed file identities:** Paths below are relative to `workplans/active/` unless stated otherwise. A hash identifies the bytes inspected; it does not establish acceptance.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_1_2.md` | `42dc25bbc342918e153263929caad4a4094a4231941fa19c0b25d568a4396cd8` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` | `790ffd765376dacb0b90b0c658d4b8fa180963220b0fc7611fc4cd1bd72aaf21` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_2.md` | `28c7975e3a368b38b427a5157ea859a83b5ef65045270325fe9d07f07a03674d` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` | `465acb17e6c3f80637ec4a40470f9585ae134975cde545c6d1bcaa6df45041bf` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |
| `UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md` | `2f7d25814aaa045e95902a13d6e5feaaf8be418ac27b293e4627e90f43d77e58` |
| `UPMS_Gate0_Specification_1_1_Independent_Review.md` | `564f421b31e24004bf53c1759c33ca2b64335ec70ba98df580a5e73a998e8cc7` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9_Change_History.md` | `68e9c0a4124c6b42600907e6936fd851f1b40490d08b989fa69d2d37bc4e9255` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_2_Change_History.md` | `c118e24cbb65f09f648d1cf05eccf0473a9f8181fd5aaf22a01c7b84f6ab6bde` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_8.md` | `9dc56c71da07d982c0cf1a2b83b4cc146ab694c187d9af98af4f8d0df5b87d15` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_1.md` | `3a3217fae2649b6a781502bee82c05e97870587b49b4267d02139942a96f3849` |
| `UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md` | `99c54e534a2e610360eacc2ce70ca6b1892d610191c6c2ee1923958611b34b03` |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| `UPMS_D2_1_7_Independent_Review.md` | `9c6e96ad98f0fe13376c7c64552785d8eb24cb9d86f79e3b139655e54395a7c8` |
| Repository-root `AGENTS.md` | `9aa6e0b0d9b0fb92cfc629ed05da6b222d0150830f13e749d2799b4190e0e1e4` |
| Repository-root `workplans/README.md` | `cdc27b6789bef4ffe695da5991835d391d7a551b3047a19b9c904f3314f2c8cc` |
| Repository-root `history/SEMANTIC_EVOLUTION.md` | `fbcf0bc63d83e963e499ef86eebdaf572e6c267441e43c6986f8766bcc8e40e3` |

**Parts read and not read:** I read the request first and `AGENTS.md` before substantive review. I inspected D4 0.9 and evidence 1.2 throughout, including Appendix B, both change histories, profile 0.7, the preceding review, both ratifications, D-121/D-122 and proposed D-123. Complete predecessor bytes were used for reconstruction; the predecessors were not separately re-reviewed clause by clause.

The retrieval-and-scale annex was read throughout. D2 inspection included §6, the pruning and execution contracts, and the evaluation, qualification and reopening provisions. Its numerical calculations and statistical arguments were not independently reproduced.

D1 inspection covered §9, §§10.1–10.2, §11, §§13–15 and §16.2, with heading/search inspection elsewhere. Core inspection concentrated on §§5.6, 6.9, 9.3–9.4, 12.4, 14, 15.2, 16–17 and 18.1, with heading/search inspection elsewhere. Other D1/core sections were not freshly audited in full. The D2 1.7 review, workplan index and semantic history received targeted tension searches.

The anonymous-review, checking, mathematics and Slice 4 annexes, original owner conversations and original historical review chains were not substantively re-reviewed. Native issues were not inspected. Embedded references were not recursively hash-verified.

No implementation, running integration, generator, dataset, KMS deployment, storage installation or backup service was examined.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`, HEAD `2bf0c0c9dddd6e213c2cb90e4cbfdaa05dbe1fca`.

**Integrity:** Before substantive review, `sha256sum` verified the request and all 15 files its tables bind: **all 16 checks matched**. Completion verification repeated all 16 successfully. HEAD and the observed working-tree status remained unchanged.

**Reviewer continuity:** I am the same reviewer and family as the reviews of packages 0.1 to 1.1, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques. **This review is not blind.** I am outside the author’s Claude family. Repeated exposure creates anchoring and common-mode limits. No subagents were used.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. The software-implementation skill was applied for D4 specification and evidence review.

**Evidence status:** Documentary falsification by Codex as an AI reviewer. Counterexample trajectories below describe possible implementations and executions, not observed product failures.

## 1. Serious Challenge

### SC-G0-01 — Product-scope acceptance remains owner-open

**Earliest owner:** D3/product-scope binding, constrained by D1 §11 and the owner’s ratification boundary.

D1 1.20 §11 marks the relevant surfaces:

> beyond the requested deliverable

Core §17.2 states:

> Technical review cannot accept any of these on the owner's behalf.

The D1/core ratification, §3, says these surfaces:

> are not accepted by this record.

Core §§6.9 and 12.4 nevertheless require the decision presentation, withdrawn-basis label and restore-gap disclosure that this slice uses.

**Counterexample trajectory:** The owner leaves D-123 undecided or rejects its scope without accepting a compatible alternative. Building the three surfaces lacks product-scope acceptance; omitting them fails required slice behavior.

**Consequence:** Technical review cannot resolve this acceptance boundary.

**Bounded repair:** The owner accepts the exact three-surface scope proposed in D-123, accepts a compatible revision, or routes an alternative through D3 in a bound decision record.

**Status:** Open. Both candidates preserve the dependency rather than claiming it closed. Proposed D-123 remains **“not decided”**.

No new Serious Challenge to accepted D1 meanings, D2 1.7 or core 6.21 was established within this review’s coverage.

## 2. Findings by earliest owning domain

### F-G0-49 — The clause mutation run cannot verify inventory completeness or every obligation bundled into a row

**Earliest owner:** D4 evidence specification.

**Affected:** Evidence §7, §8.1 and Appendix B; residual closure of F-G0-48.

Evidence §7 requires mutation:

> for every Appendix B row marked `covered` or `structural`

It then states:

> Appendix B is the author's complete inventory as far as the author could establish it; this run is what verifies it.

The opening Kind statement says revision 1.2:

> makes Appendix B's completeness checkable by execution (§7).

The new run is useful for checking selected clause-to-case discriminators. Its iteration domain is the inventory itself. It cannot discover an obligation absent from that inventory, and killing one deletion mutant does not establish coverage of every fault class or independently breakable duty represented by a row.

#### Counterexample A: an omitted obligation is never visited

D4 §22 states:

> Every dependency is pinned by version and hash at implementation; a change reruns the evidence that depends on it.

Appendix B contains no row for this requirement. Its references to a pinned Chinese dictionary and embedding model do not inventory the requirement for **every dependency**, or the affected-evidence rerun duty.

**Trajectory:** A build uses an unpinned runtime dependency, or changes a dependency without rerunning affected evidence. Its currently inventoried behaviors and mutants pass. Section 7 never constructs a mutant for the omitted §22 obligation because no corresponding row exists.

**Consequence:** A successful clause mutation run can coexist with an incomplete inventory. Weakening the description to “as far as the author could establish it” acknowledges uncertainty but does not make execution a completeness check.

#### Counterexample B: removing a whole clause need not test each fault-specific enforcement

Appendix B C-15-5 says:

> Every fault class restores KMS state before payloads are read

It maps only T13(c), and its note explicitly says:

> Only node loss

D4 §15 requires:

> every fault class of §14.3 restores them before payloads are read

**Trajectory:** The node-loss path correctly restores KMS state, while another applicable restore path lacks the corresponding recovery or ordering enforcement. T13(c) passes. A mutant removing KMS recovery globally breaks node loss and is killed by T13(c), satisfying a whole-clause deletion run. That result still says nothing discriminating about the missing enforcement in the other path.

X18 adds a site-loss restore, and T13 includes corruption recovery. Those are useful cases, but the row’s mapping and §7’s generic mutation rule do not establish fault-specific KMS recovery and ordering for each applicable path. The inventory itself records the narrower coverage.

**Consequence:** Killing a broad mutant can establish that some enforcement matters while leaving a materially broken branch untested.

#### Counterexample C: a compound temporal obligation retains an unobserved component

Appendix B C-5.1-5 inventories separate valid, stated-occurrence and observed times with precision, but maps only X16.

D4 §5.1 requires:

> Valid time, stated occurrence time and observed time are stored separately from commit time

and:

> each with a precision field (`exact`, `day`, `interval`, `unknown`).

X16’s temporal stimulus is:

> each filter (commit time, valid time, kind, channel, class, language)

**Trajectory:** Preserve the fields and correct valid-time/commit-time filtering, but populate stated-occurrence time from commit time rather than the submitted occurrence time. X16’s specified filtering observations remain correct. X23’s inspection of required fields can also pass because the fields exist. A broad mutant collapsing all temporal distinctions can fail X16 while this narrower defect survives.

**Consequence:** The row’s mapped case does not supply the distinct input values and read-back assertions needed for its full temporal claim.

**Bounded repair:**

1. Retain the mandatory clause mutation run and its gate-blocking treatment of surviving mutants.
2. State its claim narrowly: it checks the specified mutants against the inventoried obligations; it does not establish inventory completeness.
3. Reconcile the inventory against the complete normative D4 text, including applicable obligations outside §§3–21. Add the dependency-pinning and affected-evidence obligations.
4. Split independently breakable duties or specify separate discriminators for them. For the examples above, add fault-specific KMS recovery/order observations and a temporal fixture with deliberately different commit, valid, occurrence and observed times and their precisions.
5. Give each remaining incomplete mapping an honest gap status until its stimulus, assertion and counterfactual are specified.

This requires no new product mechanism and no parent revision.

**Status:** Blocking evidence-assurance defect. The two mappings explicitly identified by F-G0-48 are repaired, but its broader inventory-assurance issue is not closed.

### F-G0-50 — Appendix B’s status counts were not updated

**Earliest owner:** D4 evidence specification.

Appendix B states:

> Counts: covered 530, later-slice 2, not-testable 10, owner-blocked 11, structural 19, total 572.

The actual 572 uniquely identified rows contain:

| Status | Stated | Actual |
| --- | ---: | ---: |
| `covered` | 530 | 531 |
| `structural` | 19 | 18 |
| `owner-blocked` | 11 | 11 |
| `not-testable` | 10 | 10 |
| `later-slice` | 2 | 2 |
| **Total** | **572** | **572** |

C-3.1-4 changed from `structural` to `covered` when X23 was added; the aggregate counts retained their predecessor values.

**Counterexample trajectory:** A reader uses the summary to reconcile the revision’s coverage categories and receives the wrong distribution despite correctly counted individual rows.

**Consequence:** The summary is inaccurate. This count defect does not independently establish missing behavioral coverage.

**Bounded repair:** Correct the two category counts from the final rows.

**Status:** Nonblocking editorial/structural defect; repair with F-G0-49.

## 3. D4 0.9 and closure of the preceding findings

### 3.1 Q16: total-status production

D4 §10.5 now specifies:

> `exact` when every segment and the delta were evaluated, whatever the page limit

and:

> `lower_bound` when a cap stopped counting

It also states:

> `estimate` is not produced in this slice, since no total is computed from statistics alone

D2 §6 item 3 requires totals independently of ordering and pagination, including:

> a **lower bound** (counting stopped at a cap)

Annex R4 supplies the four-value response vocabulary and requires counts to carry their units and status. D1 Definition 16.5 likewise requires total matches to be stated as exact, a lower bound, an estimate or unknown. Neither requires every implementation slice to produce every enum value.

**Assessment:** Q16 is consistent with these parents. Retaining `estimate` in the vocabulary while producing none in this slice is admissible. Exact totals after complete execution and lower bounds after capped counting preserve the parent distinction.

X31(k)’s unknown-total fixture must realize the specified unknown condition: an unevaluated part whose count cannot be bounded from eligible statistics. A runtime cap stopping counting remains the lower-bound case under D2 §6 and D4 §§10.5 and 16. Missing statistics alone does not justify skipping an exhaustive count that actually completed.

No new blocking D4 behavioral defect was established.

### 3.2 F-G0-45 to F-G0-48

These are documentary closure assessments, not executed qualification.

| Previous finding | Assessment in package 1.2 |
| --- | --- |
| **F-G0-45 — key-offer no-position oracle** | **Repaired.** X31(q) now forbids coordination records, supersessions and key-registry entries while requiring the offer’s release record. This preserves D4 §12.1’s operation-specific non-mutation promise together with §13.1’s explicit key-offer release requirement. |
| **F-G0-46 — conflated epochs and missing lifecycle observations** | **Repaired for the identified trajectories.** X31(a) separates evidence-epoch advances from barrier-epoch advances, adds deletion, redaction and suppression, and specifies rollback at `commit.mid_canonical_transaction`. This follows core §§9.3–9.4 and D4 §§6.1 and 13.2. |
| **F-G0-47 — masked peer-UID guard** | **Repaired as a specified discriminator.** X31(d) requires a valid credential, a test configuration permitting the second user’s connection to reach the receiver, the UID trace point to fire, and the peer-UID-removal mutant. Filesystem refusal or credential refusal cannot satisfy that oracle. The fixture must actually make the socket connectable; making only its directory traversable would not establish the required trace. |
| **F-G0-48 — worker-submission and temporal-exposure mappings; inventory assurance** | **Specific repairs present; broader issue remains.** X23 adds the real worker/socket/durable-attempt trajectory. X26 adds a release after the write and rereads the earlier write’s classes. C-10.9-7 and C-11.2-4 now explain their repairs. Section 7 adds useful mutation checks, but its completeness claim and remaining mappings have F-G0-49’s defects. |

The X26 addition directly discriminates recomputation from a session’s latest exposure: an X-class release after the write must not add X to the earlier write. It preserves the separate release-record immutability check.

The X23 addition directly discriminates applying a worker’s canonical change without its durable submitted-attempt record. It supplements role-grant inspection with the actual submission path.

### 3.3 Retained earlier repairs

The revised package retains the preceding review’s repaired S-1/TOKEN-1 oracles, decision-label cases conditional on D-123, internal-token-cap and session-capture-gap observations, and successor-text reconciliation. No regression in those repairs was established within this review’s coverage.

## 4. Change fidelity and structural checks

Both change histories were applied sequentially to their complete predecessor text **in memory**. Each old passage occurred exactly once at its application point.

| Reconstruction | Replacements | Result |
| --- | ---: | --- |
| D4 0.8 → 0.9 | 4 | Byte-identical to bound D4 0.9 |
| Evidence 1.1 → 1.2 | 16 | Byte-identical to bound evidence 1.2 |

No unmapped edit was found.

For D4, the changes are the title, revision narrative, evidence companion reference and Q16 passage. **Q16 is the only operative behavioral-text change.**

Appendix B has 572 unique clause IDs. Its category-count discrepancy is F-G0-50. Neither unique IDs nor aggregate counts establish semantic completeness or correct case mappings.

## 5. Recorded tensions and evidence limits

The tension search covered the bound request, candidates, preceding review and revision dispositions; current ratifications; D1’s dependency/open-challenge and answer-coverage provisions; D2’s qualification/reopening provisions; targeted entries in the D2 1.7 review; and the workplan index and semantic history.

| Recorded subject and native asserter | Entries considered and present assessment |
| --- | --- |
| **SC-G0-01**, Codex AI reviewer | Owner-open in the preceding review; retained explicitly in both candidates and proposed D-123. Remains open. |
| **F-G0-45–48**, Codex AI reviewer | Claude’s 1.2 change history claims repair. Operative-text assessment appears in §3; inventory assurance remains unresolved under F-G0-49. |
| **F621-01**, Codex AI reviewer | Both ratifications retain it open. Evidence T148/T167 preserves the distinction between equal-resource outcomes and resource-outcome differences. No execution establishes closure. |
| **SC-D216-01**, Codex AI reviewer | The D2 1.7 review records technical closure, followed by owner ratification. The statistical argument was not independently reproduced here. |
| **D-101 adequacy challenge**, attributed to Claude on the owner’s expanded requirement | D1 §13 and repository history preserve its larger-requirement scope. This pilot package supplies no larger-profile qualification. |
| **Declaration reliability and carried coverage**, D1 §15 and annex R18 | Remain empirical obligations. Specified procedures do not establish measured reliability. |

Native issues, original owner conversations and the complete historical review chains were outside this search’s coverage. Inspected records establish their recorded assertions and dispositions, not an omission-free history.

Only read-only identity checks, textual inspection/search, inventory analysis and in-memory reconstruction were executed. No UPMS contract test, mutation run, feasibility probe, generator audit, benchmark or user study was run.

The examined envelope was textual conformance, oracle discrimination, change fidelity and constructed counterexamples. Materiality was assessed against authorization, provenance, temporal/lifecycle correctness, truthful coverage and valid gate decisions. Runtime feasibility, actual mutation detection, empirical reliability and comparative benefit remain unexamined.

One successor package was assessed against its predecessors and operative parents. No executable product variant was selected. Earlier author search and selection history remains unverified beyond the inspected records.

No retention policy or product inspection surface was changed. No file was edited, created, renamed or deleted, and no writing Git command was run. The invoking process is responsible for saving this record verbatim.

## 6. Gate 0 decisions

| Deliverable | Decision | Basis |
| --- | --- | --- |
| **D4 specification 0.9** | **PASS, conditional only on the owner accepting the exact three-surface scope proposed in D-123** | Q16 preserves the operative parent distinctions. Reconstruction establishes that no other behavioral text changed. This retains the preceding bounded specification decision; it is not a fresh exhaustive parent audit. |
| **Evidence specification 1.2** | **NO-PASS** | The named key-offer, epoch, UID, worker-submission and later-exposure repairs are present. F-G0-49 still defeats the claim that §7 verifies Appendix B’s completeness and leaves concrete coverage gaps. These are author-repairable matters, not owner decisions. |
| **Pilot profile 0.7** | **NO-PASS retained** | Concrete owner bindings and mandatory Gate 0 feasibility evidence remain absent. |

**Gate 0 remains unpassed.**

Core §16 requires a bound profile and feasibility evidence for storage, KMS, backup/restore, the recovery log and its off-site copy, and the bound Codex integration. Core §18.1 places KMS, backup and restore feasibility before specification freeze. Profile §6 states:

> **None has been run.**

Only the owner can supply or authorize the remaining instance choices and probe work: disk-encryption state, capacity, capture path, grants, secondary services and failure domains, recoverable KMS state, lifecycle workload and maintenance concurrency. Probe results must then establish feasibility; selecting a service does not establish that it meets its contract.

D-121 has named English and Chinese. D-122 separates the procedure frozen at Gate 0 from values set after development calibration and before qualification. This review does not require those later values prematurely.

Unexecuted Gate 1 cases are expected in a Gate 0 test specification. That distinction does not make a known specification gap closed, and it does not defer feasibility evidence already required at Gate 0.

The D4 PASS does not ratify either candidate, accept the profile, authorize implementation or qualify a running system. An owner disposition of SC-G0-01 different from the exact proposed D-123 scope requires affected review.

## 7. Questions for the owner

1. **Inspection scope:** Do you accept the exact three-surface scope proposed in D-123? If not, which compatible alternative should D3 adopt?
2. **Recovery instance:** Which secondary services, endpoints, locations and shared failure domains are bound, including KMS state and credentials sufficient to recover the recovery-log key?
3. **Host and workload:** Which disk-encryption state, capacity allocation, pilot lifecycle workload and maintenance concurrency are accepted?
4. **Capture and grants:** After feasibility probes, which capture path, session interpretation and default session grant should be bound?
5. **Runtime viability:** If P-6 cannot establish remaining-input reporting and complete allocation accounting per model input, which D2/D3 compatibility decision should follow?
6. **Feasibility execution:** Once the instance is concrete, is the installation/download and secondary/KMS probe work authorized?
7. **Qualification scope:** After calibration, which class, language and workload-family claims must qualify, at which owner-set limits and schedule, with which generation and human-adjudication resources?

F-G0-49 and F-G0-50 can be repaired under the existing revision scope. They require no new owner policy.

## Appendix A. Procedural-source identities

These sources supplied review procedure and historical orientation. Current UPMS conclusions were checked against the live texts above.

| Source | SHA-256 |
| --- | --- |
| `/home/samjin/.codex/skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `/home/samjin/.codex/skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `/home/samjin/.codex/skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `/home/samjin/.codex/memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

