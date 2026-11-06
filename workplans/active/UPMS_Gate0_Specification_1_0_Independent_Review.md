# UPMS Gate 0 Specification Package 1.0 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this session.

**Date:** 6 November 2026, America/Chicago.

**Reviewed file identities:** Paths are relative to `workplans/active/` unless otherwise indicated. Inclusion records the file identity; reading limits follow the table.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_1_0.md` | `f297b4c813e0ddd62f048b2cd1a5a8874b75e09e1ff47ac84760b2aa705fe868` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_8.md` | `9dc56c71da07d982c0cf1a2b83b4cc146ab694c187d9af98af4f8d0df5b87d15` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_0.md` | `8f8d5cc92207f45d9c0c64bc9fcd7ebc0fa75b545a4d8319962bdf0a6992f58d` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` | `465acb17e6c3f80637ec4a40470f9585ae134975cde545c6d1bcaa6df45041bf` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |
| `UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md` | `2f7d25814aaa045e95902a13d6e5feaaf8be418ac27b293e4627e90f43d77e58` |
| `UPMS_Gate0_Specification_0_9_Independent_Review.md` | `bc5cd53b267c94a1111b6989785d23110257731085faf709b91e38fe6f5e6824` |
| `UPMS_Gate0_Specification_0_7_Independent_Review.md` | `0f29d4591fdb7334d0945dd0187afddc74f53bf993987c469cbed923762ccc45` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_8_Change_History.md` | `a343e9460769da3884344488057f443533957701ec9c73b551bf2568b19545d9` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_0_Change_History.md` | `24d98a38c7e09a5edb380fe4243cac07c7bd560ef840ead83e655def7033179c` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_7.md` | `efae5aa1cd5873e23400ffdd9e023fcdc9badf0cfb0d47411c902c12dd30198b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_9.md` | `3f79e81e043f49eecdd28717b123ca4d34a35a58d62edebdcc17437a6c72c177` |
| `UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md` | `99c54e534a2e610360eacc2ce70ca6b1892d610191c6c2ee1923958611b34b03` |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| `UPMS_D2_1_7_Independent_Review.md` | `9c6e96ad98f0fe13376c7c64552785d8eb24cb9d86f79e3b139655e54395a7c8` |
| Repository-root `AGENTS.md` | `9aa6e0b0d9b0fb92cfc629ed05da6b222d0150830f13e749d2799b4190e0e1e4` |
| Repository-root `workplans/README.md` | `cdc27b6789bef4ffe695da5991835d391d7a551b3047a19b9c904f3314f2c8cc` |
| Repository-root `history/SEMANTIC_EVOLUTION.md` | `fbcf0bc63d83e963e499ef86eebdaf572e6c267441e43c6986f8766bcc8e40e3` |

**Reading coverage and parts not read:** I read the request first, then `AGENTS.md`. I inspected D4 0.8 and evidence 1.0 throughout, including Appendix B, and examined their change histories and profile 0.7. Complete predecessor bytes were used for in-memory reconstruction; the predecessors were not independently re-reviewed paragraph by paragraph. The 0.7 and 0.9 reviews were inspected for their findings, conditions, dispositions and coverage limits.

The retrieval-and-scale annex was read throughout. D2 inspection covered its pruning, exact and approximate routes, ordering, estimation, budgets, processing schedule, translation measurements, qualification procedure and hand-off. Its numerical calculations were not reproduced.

Core inspection concentrated on §§1.2–1.4, 6.9, 7.3, 8.2–8.5, 9.1–9.6, 12.3–12.5, 13, 14.2, 15.1–15.2, 16, 17.1–17.2 and 18.1, with heading/search inspection elsewhere. D1 inspection concentrated on §9, §11 and §§13–16, with selected earlier material. Other core and D1 sections were not freshly audited in full.

Both ratifications, D-121/D-122 and proposed D-123 were inspected. The D2 1.7 review, workplan index and semantic history received targeted tension searches. The anonymous-review, checking, mathematics and Slice 4 annexes, original owner conversations and original historical review chains were not substantively re-reviewed. Native issues were not accessible through an available issue tool. Embedded references were not recursively hash-verified.

No implementation, generator, dataset, running Codex integration, storage service, KMS deployment or backup installation was examined.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`, HEAD `fe62795b945d919b0d44abb330a708c5cfd52b04`.

**Integrity:** Before substantive review, `sha256sum` verified the request and all 16 files bound by its tables: **all 17 checks matched**. Completion verification repeated those checks successfully. HEAD remained unchanged.

**Reviewer continuity:** I am the same reviewer and family as the reviews of packages 0.1 to 0.9, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques. **This review is not blind.** I am outside the author’s Claude family. Repeated exposure creates anchoring and common-mode limits. No subagents were used in this review.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. The software-implementation skill was applied for D4 specification and evidence review.

**Evidence status:** Documentary falsification by Codex as an AI reviewer. Counterexamples below are constructed possible behaviors, not observed implementation failures.

## 1. Serious Challenge

### SC-G0-01 — Product-scope acceptance remains owner-open

**Earliest owner:** D3/product-scope binding, constrained by D1 §11 and the ratification’s express acceptance boundary.

D1 1.20 §11 marks the listed inspection surfaces:

> beyond the requested deliverable

Core §17.2 states:

> Technical review cannot accept any of these on the owner's behalf.

The D1/core ratification, §3, says those surfaces:

> are not accepted by this record.

Core §§6.9 and 12.4 nevertheless require decision presentation, the withdrawn-basis label and restore-gap disclosure.

**Counterexample trajectory:** The owner leaves D-123 undecided or rejects it without accepting a compatible alternative. Implementing the three surfaces lacks product-scope acceptance; omitting them fails required Slice 1a-core behavior.

**Consequence:** The acceptance boundary remains unresolved. A technical review cannot close it.

**Assessment of this package:** D4 §21 retains the dependency, and evidence 1.0 retains its **[D-123]** blocking marks. Proposed D-123 remains undecided. No unauthorized closure is claimed.

**Bounded repair:** The owner accepts the exact scope proposed in D-123, accepts a compatible revision, or routes an alternative through D3, with a bound decision record.

**Status:** Open. No new Serious Challenge to accepted D1 meanings, D2 1.7 or core 6.21 was established within this review’s coverage.

## 2. Findings by earliest owning domain

The following findings belong to **D4 evidence specification**. They require no change to a ratified parent.

### F-G0-41 — Mandatory cases retain incompatible or ambiguous oracles

**Affected:** Evidence §3 S-1, §4.7 TOKEN-1, §4.8 X7 and X23; Appendix B C-3.2-4 and C-10.9-7.

Two conflicts remain in the executable instructions.

**Worker grants.** D4 §3.1 now permits:

> read access only to the canonical columns indexing needs

D4 §3.2 specifies that column-limited read access. Evidence S-1 still describes workers as having:

> no grant on them

where “them” refers to canonical tables. X23 separately requires the column-limited worker read inventory. Appendix B C-3.2-4 expressly records the former S-1 contradiction in its history, but adding X23 did not remove S-1’s wording.

**Continuation eligibility.** TOKEN-1 includes presenting a continuation after its item became unreadable. Its oracle remains:

> All refused, without revealing the token's content; the last revalidates and omits the item

X7 specifies the changed-eligibility outcome more clearly:

> the last is accepted and the unreadable item omitted

D4 §10.9 requires current-eligibility revalidation, rather than treating an otherwise valid continuation as foreign, expired or malformed.

**Counterexample trajectories:**

1. A worker has exactly the permitted column-level `SELECT` privileges and no canonical write privilege. X23 accepts it; a literal S-1 “no grant” check rejects it.
2. A valid continuation loses one eligible item. The implementation accepts the continuation and omits that item, satisfying X7. TOKEN-1’s “All refused” assertion rejects the same behavior.

**Consequence:** A harness author must resolve contradictory wording before obtaining an unambiguous pass. Adding the clearer case does not retire the conflicting mandatory case.

**Bounded repair:** Change S-1 to distinguish forbidden canonical writes from permitted column-limited reads. Split TOKEN-1’s invalid-token cases from its accepted, revalidated changed-eligibility case. Preserve X7’s session-binding discriminator.

**Status:** Blocking evidence-specification inconsistency. The session-binding part of F-G0-40 is repaired; its accompanying oracle clarification remains unfinished here.

### F-G0-42 — Two decision-label obligations lack cases even after D-123 acceptance

**Affected:** D4 §12.1 checks 2 and 3; evidence §4.4 DEC-1, §4.8 X19; Appendix B C-12.1-12 and C-12.1-13.

D4 check 2 states:

> For `reported` the same finding is a label instead.

This concerns an interpretation used as basis. Check 3 requires every projection of an `outcome` decision to say:

> evidential routes: none recorded in Slice 1

DEC-1 tests a rendering basis on a **recorded** decision, where refusal is required. It does not require a **reported** decision with that basis and the corresponding label. Neither DEC-1 nor X19 asserts check 3’s no-recorded-routes label.

Appendix B itself records C-12.1-12 as:

> D-123 surface; also not stimulated

and C-12.1-13 as:

> D-123 surface; also not asserted by DEC-1

**Counterexample trajectory:**

1. The owner accepts D-123 exactly as proposed.
2. The implementation correctly refuses an interpretation basis for `recorded`, accepts `reported`, and renders decision status.
3. It omits the interpretation-basis label from reported decisions and omits the no-recorded-evidential-routes label from outcome decisions.
4. DEC-1 and X19’s stated assertions can still pass.

**Consequence:** These are not solely owner-blocked cases. Owner acceptance would authorize the surfaces but would not supply their missing evidence.

**Bounded repair:** Extend DEC-1 under its existing D-123 condition with a reported decision citing a rendering, and an outcome decision with no recorded evidential routes. Assert the required labels on each applicable projection, with mutants omitting each label. Keep the independent refusal cases runnable without D-123.

**Status:** Blocking author-repairable evidence omission, conditional execution dependency retained.

### F-G0-43 — “Covered” rows still lack the stimulus or assertion needed to discriminate their clauses

**Affected:** Appendix B and its mapped cases, particularly C-5.2-23, C-10.3-10 and C-10.5-8.

The inventory claims:

> Every normative clause of the D4 specification, one testable obligation per row, with the cases that stimulate it **and** assert its outcome.

The following purposive samples do not satisfy that claim.

| Clause and operative contract | Actual mapped evidence | Counterexample and consequence | Bounded repair |
| --- | --- | --- | --- |
| **C-5.2-23; D4 §§5.2 and 6.1:** advance the affected scope epochs in the committing transaction, including source additions and relevant lifecycle changes | T02 checks barriers and release races. The inventory acknowledges: “Barrier epoch only; evidence epoch unobserved; m” | Keep `barrier_epoch` correct while failing to advance `evidence_epoch` on an ordinary source addition. The mapped release-race assertions can remain green while durable state violates the specified transition | Inspect the evidence epoch before and after source additions, revisions and relevant lifecycle changes; establish transactional rollback behavior and a mutant omitting the evidence-epoch advance |
| **C-10.3-10; D4 §10.3 step 7:** hard caps on engine time **and internal tokens** | CAP-1 stimulates candidate and elapsed-time caps. The inventory acknowledges: “Internal-token cap not stimulated” | With a reachable internal-token cap under a declared test binding, omit its enforcement while preserving candidate and time caps. CAP-1’s stated trajectories do not discriminate it | Add a token-cap trajectory that reaches that cap before the engine cap, establishes the trigger and asserts stopping, retained checked work and honest unevaluated coverage |
| **C-10.5-8; D4 §10.5:** capture coverage includes profile gaps **and session-level gaps** | T164 binds MCP-only capture and checks its general uncaptured-turns statement. The inventory acknowledges: “Session-level gaps not stimulated” | Report the configured MCP-only gap correctly but omit an additional known loss specific to a session. T164 can pass while a complete retained-population search hides the session loss | Introduce a known session-specific capture gap and assert its presence in structured coverage and the applicable text rendering, including after complete execution |

These are distinct obligations already present in the D4 text. They do not require introducing later-slice assessment or lineage features.

The generic clause-deletion rule in §1 does not fill the gaps. If the case lacks the necessary input or observation, removing the clause can leave its assertions unchanged. The required mutation run would then expose an evidence gap under §7; it would not supply the missing case.

**Consequence:** The inventory is useful discovery material, but its `covered` status overstates these rows. Its counts cannot establish contract coverage.

**Bounded repair:** Repair the specific trajectories and assertions, then reconcile every remaining qualification in the inventory notes against the actual cases. Where an obligation is unavailable or deliberately deferred, give it the honest status and authority basis.

**Status:** Blocking coverage-claim defect. These samples are sufficient to falsify completeness; they are not an exhaustive list of remaining gaps.

### F-G0-44 — Appendix B retains predecessor clauses and omits explicit successor obligations

**Affected:** Evidence Appendix B’s claimed binding to D4 0.8.

The appendix says that where 0.8 resolved an ambiguity:

> the clause is read as 0.8 states it

Nevertheless, several clause cells still prescribe the superseded behavior:

| Inventory row | Retained clause text | Operative D4 0.8 |
| --- | --- | --- |
| C-7.3-1 | “by direct entry or a `manage` session” | §7.3: direct entry only; no session can hold `manage` in this slice |
| C-8.4-7 | “Explicit `[]` with `none: true`” | §8.4: a declarations list containing exactly one entry of kind `none` |
| C-10.3-3 | “returns `budget_limited{estimate}` without executing” | §10.3: run under hard caps and return the budget-limited answer, subject to the stated decision-basis escalation exception |
| C-18-21 | `deletion_cancelled` | §18 replaces it with `deletion_too_late` |

The successor’s `basis_invalid{reason}` error is also absent from the appendix’s error-code inventory. The late-cancellation refusal is not separately inventoried as the new §12.6 branch. Cases X19 and X30 contain relevant checks, so these observations do **not** establish that those behaviors have no case anywhere.

**Counterexample trajectory:** An implementer uses the claimed clause inventory to construct guards and mutants. The C-10.3-3 reading rejects execution before searching, while X20 requires capped execution. The C-8.4-7 reading accepts the obsolete declaration form while X1 supplies the new form. The implementer must reconstruct the reconciliation from the D4 text and change history before the purported inventory can be used reliably.

**Consequence:** Appendix B is not a faithful clause inventory of the bound successor. Its blanket reinterpretation sentence does not provide the promised explicit clause-level reconciliation.

**Bounded repair:** Update the operative clause cells to 0.8, inventory the added guards, errors and tool mappings, and retain predecessor wording only as clearly historical notes. Preserve existing case coverage where it is adequate.

The drafting provenance also needs correction: the evidence header says “No subagents were used,” while Appendix B attributes the inventory draft to a Claude subagent. That inconsistency does not change this reviewer’s family independence, but the record should state the actual delegation.

**Status:** Blocking reconciliation defect.

## 3. Closure of F-G0-35 to F-G0-40

Closure below concerns the **specified documentary discriminator**, not executed qualification.

| Earlier finding | Assessment in evidence 1.0 |
| --- | --- |
| **F-G0-35 — operation-specific declarations and suppression grants** | **Repaired in the specification.** X1 exercises omission, explicit `none`, unreadable and absent referents through all five named operations, with per-operation guard mutants. X2 adds suppression and lifting across own-session, direct-entry and other-session records, preserving route effects. |
| **F-G0-36 — processing crash and retry provenance** | **Repaired in the specification.** X3 reaches the after-input/before-outcome failpoint, restarts, and requires an uncertain first attempt and a separately identified retry with its own manifest and outcome. |
| **F-G0-37 — containment after detected false-negative pruning** | **Repaired in the specification.** X4 requires the incident, cessation of pruning on the implicated summary type and safe subsequent execution or unevaluated coverage. The real detection/incident boundary must remain in the eventual implementation evidence. |
| **F-G0-38 — conservative deletion behavior beyond the traversal frontier** | **Repaired in the specification.** X5 composes truncation with deletion and correction, stale serving structures and a derived representation beyond the frontier, while preserving authored descendants. |
| **F-G0-39 — reserved processing sweep** | **Repaired in the specification.** X6 introduces aged work, competing ordinary demand and worker-seconds accounting, requiring at least 20% over its declared ten-minute windows while preserving barrier/purge priority. This supplies the previously missing reservation discriminator. |
| **F-G0-40 — continuation session binding and oracle wording** | **Partially repaired.** X7 adds same-principal/different-session rejection, issuing-session success and other binding dimensions. TOKEN-1’s contradictory changed-eligibility wording remains: F-G0-41. |

The earlier delivery-result and bulk-classification repairs remain present in RETRY-1(e) and BULK-1. The T148/T167 split still distinguishes equal-resource outcomes from the resource-outcome boundary. No regression in those inspected repairs was established.

## 4. D4 ambiguity repairs and change fidelity

### 4.1 Both change histories reconstruct exactly

Each `Was`/`Now` replacement was applied sequentially to complete predecessor bytes in memory.

| Reconstruction | Replacements | Result |
| --- | ---: | --- |
| D4 0.7 → 0.8 | 21 | Byte-identical to the bound 0.8 file |
| Evidence 0.9 → 1.0 | 12 | Byte-identical to the bound 1.0 file |

Every replaced passage occurred once at its application point. **No unmapped edit was found.**

### 4.2 Assessment of Q1 to Q15

| Questions | Assessment against the operative parents |
| --- | --- |
| **Q1 — worker grants** | D4 §§3.1–3.2 now agree on column-limited canonical read and no canonical write. The remaining contradictory wording is in evidence S-1, addressed by F-G0-41. |
| **Q2 — foreign-record suppression** | Explicitly listing suppression with the other session-limited operations is consistent with the grant intersection of core §7.3.1. X2 supplies the missing operation-specific test. |
| **Q3 — permission/grant/configuration changes** | Direct-entry-only changes are a clear restriction of this slice’s exposed interface. They do not widen parent rights or let content confer authority. Core §14.2 allows tightening defaults, and §17.1 delegates transport and interface implementation within the invariants. |
| **Q4 and Q11 — declaration shape and close signature** | One `none` entry concretizes R7.2’s explicit empty declaration. Adding `declarations` to `close_coordination` makes its signature consistent with D4 §8.4. |
| **Q5 — decision refusal codes** | `basis_invalid` preserves core §6.9 checks 1 and 2. Combining absent/unreadable reasons preserves D4 §7.2’s disclosure boundary. Refusing `recorded external` preserves the parent’s rule that an external decision is reported. |
| **Q6 — unauthorized supersession** | Recording the attempt as a conflict directly follows core §6.9: “any other attempt is recorded as a conflict.” |
| **Q7 and Q15 — cancellation** | The deadline and `deletion_too_late` outcome make cancellation explicit without lifting an established barrier, consistent with core §12.4. |
| **Q8 and Q9 — named interfaces and request identities** | The read-name correction, defined capture explanation, MCP lift/cancel mappings and suppression request IDs reconcile existing operations and idempotency obligations. |
| **Q10 and Q13 — evidence-only repairs** | T163’s new fixture preserves original bytes through insertions. T63 distinguishes per-session identity from conservative group binding. These are evidence changes, not additional D4 mechanisms. |
| **Q12 — over-budget plans** | The operative capped-execution reading is compatible with D2 §7.2 item 4 and annex T166. It does not admit an unlimited search or let class selection widen the pilot cap. The beyond-task-budget decision-basis path still requires approval before execution. |
| **Q14 — suppression projection** | Synchronous suppression/lifting projection makes the already promised visibility effect explicit. No parent contract change was established. |

Q12 changes the observable choice expressed by the predecessor’s ambiguous admission wording. It should therefore be assessed through its parent compatibility, rather than treated as editorial wording alone. That compatibility is established at the documentary level here.

D2 §7.2 item 4 permits a budget-limited answer when point predictions exceed the budget. Annex T166 specifically requires the unprivileged 4-second decision-basis plan to stop at the pilot work budget. D4 §10.3 now gives those statements a compatible bounded execution.

**No new blocking behavioral defect in D4 0.8 was established within this review’s coverage.** Its conditional specification PASS remains separate from evidence adequacy and profile feasibility.

### 4.3 Inventory sampling and limits

Appendix B contains exactly the claimed **560 rows**: 520 `covered`, 18 `structural`, 11 `owner-blocked`, 10 `not-testable` and one `later-slice`.

Those counts are structurally correct. The semantic status of individual rows is not established by counting them.

Sampling was purposive: changed clauses, earlier findings, security and provenance guards, budget behavior, owner-conditioned presentation and rows whose notes admit incomplete assertions. F-G0-41–44 demonstrate remaining defects. I do not claim exhaustive validation of all 560 mappings or of every clause’s inclusion.

In particular, X5’s deletion/correction containment case does not independently establish the later lineage-exclusion feature merely because C-16-17 cites it. That boundary should receive an honest slice/status explanation rather than an inferred pass.

## 5. Recorded tensions and evidence limits

The tension search covered the bound package and its predecessor reviews; current ratifications; D1 §§13–16; D2’s conditions, qualification and reopening text; targeted D2 1.7 review entries; and relevant workplan-index and semantic-history entries.

| Recorded subject and asserter | Inspected status and present assessment |
| --- | --- |
| **SC-G0-01**, Codex AI reviewer | Owner-open; both candidate texts preserve the dependency. |
| **F-G0-35–40**, Codex AI reviewer | Claude’s dispositions checked against operative 1.0 cases; closure and the remaining TOKEN-1 issue are recorded in §3. |
| **F-G0-30/31 and earlier package repairs**, Codex AI reviewer | Current RETRY-1, BULK-1 and relevant prior dispositions inspected. Original historical chains were not wholly reaudited; no executed closure supplied. |
| **F621-01**, Codex AI reviewer | Remains open under the ratifications. The required documentary T148/T167 qualification is retained; this is not runtime qualification. |
| **SC-D216-01**, Codex AI reviewer | The D2 1.7 review records technical closure, followed by owner ratification. Its numerical argument was not independently reproduced here. |
| **D-101 adequacy challenge**, attributed to Claude on the owner’s expanded requirement | D1 §13 and repository history preserve the larger-profile scope. This pilot package establishes no larger-profile qualification. |
| **Declaration reliability and carried coverage**, D1 §15 and annex R18 | Empirical obligations remain. Specified procedures are not measured reliability. |

Native issues and original owner conversations were not inspected. The local records establish their recorded asserters and dispositions; they do not substitute for unexamined evidence.

Only read-only identity/integrity checks, textual inspection/search, inventory counting and in-memory change reconstruction were executed. No UPMS contract test, benchmark, generator audit, user study or realized scientific outcome was produced, run or reviewed.

This review prepares documentary gate evidence. Its examined envelope is textual conformance, test discrimination, change fidelity and constructed counterexamples. Runtime feasibility, actual mutation detection, empirical reliability and comparative benefit remain unexamined. Materiality was assessed against authorization, retained provenance, deletion containment, truthful coverage and valid gate decisions.

One successor package was assessed against its predecessors and operative parents. No executable product variant was selected. Earlier author search and selection history remain unverified beyond the inspected records.

No retention policy or product inspection surface was changed. No file was edited, created, renamed or deleted. No writing Git command was run. The invoking process is responsible for saving this record verbatim.

## 6. Gate 0 decisions

| Deliverable | Decision | Basis |
| --- | --- | --- |
| **D4 specification 0.8** | **PASS, conditional only on the owner accepting the exact three-surface scope proposed in D-123** | The mapped ambiguity repairs are compatible with the inspected operative parents. No new blocking behavioral defect was established. The condition remains unsatisfied. |
| **Evidence specification 1.0** | **NO-PASS** | Substantial earlier omissions are repaired, but F-G0-41–44 leave conflicting oracles, missing decision-label cases and an inaccurate/incomplete coverage reconciliation. D-123 acceptance alone cannot repair these. |
| **Pilot profile 0.7** | **NO-PASS** | Material owner bindings and mandatory Gate 0 feasibility evidence remain absent. |

The D4 decision concerns the specification text as a Gate 0 deliverable. It does not accept the profile, satisfy specification-freeze feasibility, authorize implementation or pass Gate 0. A different owner disposition of SC-G0-01 requires affected review.

Unexecuted Gate 1 cases are expected in a Gate 0 **test specification**. Their future execution is distinct from the feasibility evidence required at Gate 0.

Profile §6 states:

> None has been run.

Core §16 requires evidence bound to the accepted slice and profile, and §18.1 places concrete KMS, backup and restore feasibility before specification freeze. Procedures alone do not satisfy those requirements.

**Gate 0 remains unpassed.**

## 7. Questions for the owner

1. **Inspection scope:** Do you accept the exact three-surface scope proposed in D-123? If not, which compatible boundary should D3 adopt?
2. **Recovery instance:** Which secondary services, endpoints, locations and shared failure domains are bound, including surviving KMS state and credentials sufficient to recover the recovery-log key?
3. **Host and workload:** Which disk-encryption state, capacity allocation and interpretation, pilot lifecycle workload and maintenance concurrency are accepted?
4. **Capture and grants:** After feasibility probes, which capture path, session interpretation and default session grant should be bound?
5. **Runtime viability:** If P-6 cannot establish remaining-input reporting and complete per-model-input allocation/accounting, which D2/D3 compatibility decision should follow?
6. **Feasibility execution:** Once the instance is concrete, is the installation/download and secondary/KMS probe work authorized?
7. **Qualification scope:** After calibration, which class, language and workload-family claims must qualify, at which owner-set limits and with which generation and adjudication resources?

F-G0-41–44 are author-repairable specification/evidence work. Owner decisions cannot substitute for those repairs. Product-scope acceptance, instance bindings, feasibility authorization and eventual qualification claims remain with the owner.

## Appendix A. Procedural-source identities

These sources supplied review procedure and historical orientation, not current UPMS semantic authority.

| Source | SHA-256 |
| --- | --- |
| `/home/samjin/.codex/skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `/home/samjin/.codex/skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `/home/samjin/.codex/skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `/home/samjin/.codex/memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

