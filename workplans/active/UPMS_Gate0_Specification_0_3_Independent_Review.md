# UPMS Gate 0 Specification Package 0.3 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this session.

**Date:** 6 November 2026, America/Chicago.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`, HEAD `16c28b006513a0353b7acee7f545865e7a35462c`.

**Integrity:** I read the request first, then `AGENTS.md`. Before substantive review, `sha256sum` verified the request’s supplied hash and every file in its binding tables. **All 19 checks matched.** Completion verification repeated all 19 checks; all still matched. HEAD remained unchanged.

**Reviewed identities:** Paths are relative to `workplans/active/` unless stated otherwise. Mechanical inspection of predecessor bytes does not imply a fresh substantive review of every predecessor paragraph.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_0_3.md` | `9b533741f391e25e3229462db837751f5f5e4290033a8602b56b01e1e4626c47` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_3.md` | `d192506acd0d2a39c7bfb9993a04e4526381a248ff6bed0c20509a9be90c662a` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_3.md` | `b0bfd4ce1f83b8d157107e97e9c58c4821395ce78398f1c62ade7cdfe5a24a73` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_3.md` | `9f48f96aeeedf1a032555de889dd076e3496b68d68a60a67b816bc97878f6646` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |
| `UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md` | `2f7d25814aaa045e95902a13d6e5feaaf8be418ac27b293e4627e90f43d77e58` |
| `UPMS_Gate0_Specification_0_2_Independent_Review.md` | `eb1b9e669516d74b1bbc1d712021824467aacc3b109cc9232770c26bbb711c7d` |
| `UPMS_Gate0_Specification_0_1_Independent_Review.md` | `37a556a1c69315058f8087031474aab660af4a366ca091982c48e23aaa3b7aee` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_3_Change_History.md` | `88367556a644d460b9b348906c61e5d80c7db0f9e3be95991bf750d87d5b7d8a` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_3_Change_History.md` | `cc95d1870a7c2e9d5fdc7fb1e24453cc49431947e8e85bab180e3373c72a0f2a` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_3_Change_History.md` | `d5c3299d9de6181a7ebb8b0e8e7b40dcc3c827e8beb8dcf0b004a9af35be6ac1` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_2.md` | `cdf597da05b1f0f02fab60161d595c10f105ab607aed36304af6833b4a5701b5` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2.md` | `00324b0f1c6e2f886b64f5e36a97ffeea2850cf8e6b9f58b2ea83bd718fb1b9a` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2.md` | `662c5ac00cf1494566b91308442fa2ddd133ddc698f1db04d69f1c9321075b3b` |
| `UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md` | `99c54e534a2e610360eacc2ce70ca6b1892d610191c6c2ee1923958611b34b03` |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| `UPMS_D2_1_7_Independent_Review.md` | `9c6e96ad98f0fe13376c7c64552785d8eb24cb9d86f79e3b139655e54395a7c8` |
| Repository-root `AGENTS.md` | `9aa6e0b0d9b0fb92cfc629ed05da6b222d0150830f13e749d2799b4190e0e1e4` |
| Repository-root `workplans/README.md` | `cdc27b6789bef4ffe695da5991835d391d7a551b3047a19b9c904f3314f2c8cc` |
| Repository-root `history/SEMANTIC_EVOLUTION.md` | `fbcf0bc63d83e963e499ef86eebdaf572e6c267441e43c6986f8766bcc8e40e3` |

**Reading coverage and parts not read:** The three 0.3 candidates, request, proposed D-123, relevant ratification records and D-121/D-122 were read directly. The change histories and predecessor bytes received complete mechanical reconstruction; dispositions and affected passages received substantive inspection. The earlier package reviews’ findings, decisions and coverage limits were inspected.

Parent reading covered the retrieval annex throughout and D2 1.7 throughout. Core reading concentrated on §§1.2–1.4, 4, applicable §5 records, §§6.3–6.9, 7.1–7.4, 8–9.6, 10.1–10.5, 11.1–11.4, 12.3–14.3, the invariant inventory, applicable §15.1 scenarios, §§15.2–17 and §18.1. D1 reading concentrated on §9, §§10.1–10.2, §11 and §§13–16. Other D1/core passages were not freshly read throughout. The workplan index, semantic history and D2 1.7 review received targeted inspection.

The anonymous-review, checking, mathematics and Slice 4 annexes, original owner conversations and earlier review chains were not substantively reaudited. No implementation, generator, dataset, runtime installation, KMS or backup deployment was inspected. Embedded references were not recursively hash-verified. Procedural-source identities appear in Appendix A.

**Reviewer continuity:** I am the same reviewer and family as the reviews of packages 0.1 and 0.2, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques. **This review is not blind.** I am outside the author’s Claude family. Repeated exposure creates anchoring and common-mode limits. No subagents were used.

**Governing method:** SSDP 7.2.1; no task or named workplan assigns a `protocol_version`. The software-design and software-implementation skills were applied.

**Evidence status:** Documentary falsification by Codex as an AI reviewer. Counterexamples below are constructed specification trajectories, not observed UPMS implementation failures.

## 1. Serious Challenge

### SC-G0-01 — D3 and owner binding: remains open and correctly routed

D1 1.20 §11 marks the relevant inspection surfaces **“beyond the requested deliverable”**, including:

> the restore coverage line (D-65)

and:

> the "cites a withdrawn record" label (D-83)

Core §17.2 states:

> Technical review cannot accept any of these on the owner's behalf.

The D1/core ratification’s §3 states:

> Product inspectability surfaces that D1 §11 and core §17.2 mark beyond the requested deliverable are not accepted by this record.

Core §§6.9 and 12.4 nevertheless require the affected decision and restore presentation.

**Counterexample trajectory:** Leave proposed D-123 undecided, or reject its proposed scope without supplying an alternative compatible boundary. Omitting the surfaces fails required Slice 1a-core behavior; building them lacks the required product-scope acceptance.

**Consequence:** The deliverable boundary remains unresolved by its owner.

**Assessment of 0.3:** D4 §21 and the evidence specification retain explicit blocking treatment. Proposed D-123 remains **“not decided”**. This is an appropriate disposition, not closure.

**Bounded repair:** The owner must accept the exact proposed scope, accept a revised compatible scope, or route an alternative through D3. A rejection alone does not unblock the cases. Bind the resulting decision explicitly while preserving frozen records.

**Status:** Open; blocking affected acceptance. No new Serious Challenge to the ratified D1 meanings or D2 method was established.

## 2. Findings by earliest owning domain

All findings below concern D4 concretization or evidence under the operative parents. They do not authorize changing those parents.

### F-G0-19 — D4: void entries do not have defined restart and restore semantics

**Affected:** D4 §§14.1–14.4 and §24 R-11; evidence RL-1; profile P-3.

Core §12.4 requires:

> Each is written to it in the same commit as to the canonical store

A delegated protocol can realize that logical atomicity without literally using one storage transaction, but its durable outcomes must agree.

D4 §14.2 now specifies:

> If step 3 finds a precondition changed, the canonical transaction does not commit; a **void** entry naming the first entry's position is appended through step 2

It defines an entry as resolved when its canonical transaction committed or its void is durable in both copies.

However, §14.1 supplies no replayable `void` kind or reduction rule. Section 14.4 step 3 instructs:

> Apply every log entry after the cut, in order, before serving, from its replayable state

Its concrete actions apply tombstones, permission/configuration state and barriers. It does not say to exclude a voided operation before applying those actions.

**Counterexample trajectory:**

1. A correction of coordination revision C1 is validated and appended durably to both log copies.
2. Before its canonical transaction, an ordinary coordination close changes the current revision, making the correction’s expected revision stale.
3. Step 3 rejects the correction; step 4 durably appends its void and returns `revision_conflict`.
4. A later corruption restore uses a cut preceding those operations and retains both authentic log entries.
5. The specified replay applies the correction entry. The later void has no defined replay action.

Applying the rejected correction changes history incorrectly. Treating the unrecognized void as unapplyable instead keeps the scope closed. Neither establishes the promised agreement between live and restored outcomes.

An instruction to undo on encountering the void would also be insufficient for an earlier tombstone that has already purged restored bytes.

**Consequence:** The protocol repairs uncertain-append handling but does not yet define one recoverable outcome for rejected operations. RL-1’s requirement that restore applies the same entries is an oracle without the necessary reduction semantics.

**Bounded repair:** Define one durable decision and replay contract covering pending, committed and voided operations. Resolve the applicable authenticated decision set before applying destructive replay actions. Specify the void schema, restart treatment, stored retry result, and handling of every terminal canonical validation failure—not only changed expected revisions. Add discriminating restore cases for a voided correction and a voided deletion, including interruption while the void itself is being replicated.

**Status:** New blocking defect in the replacement protocol; the original F-G0-02/13 outcome-closure obligation is not fully discharged.

### F-G0-20 — D4: recovery cuts do not bind canonical positions to log decisions

**Affected:** D4 §§2, 5.2 and 14.2–14.4; profile P-2; evidence T13 and RL-1.

D4 §2 defines a commit position as:

> assigned by the committer to each committed transaction

Section 14.2 assigns monotone recovery-log positions to a subset of operations, before their canonical commits. Ordinary captures and release records can commit while a logged operation waits.

Section 14.3 defines:

> A **recovery cut** is a position `c` such that the canonical store at `c`, every payload referenced at or before `c` and the key inventory at `c` are all available.

Section 14.4 then says to apply every log entry **“after the cut”**. No rule maps that canonical cut to the log decisions that must be replayed.

**Counterexample trajectory:**

1. Numerous unlogged captures and releases advance canonical position to 500; the latest resolved log position is 6.
2. Log entry 7 becomes durable in both copies.
3. Before its canonical commit, a backup captures canonical cut 500.
4. Entry 7 subsequently commits canonically at 501 and is acknowledged.
5. Corruption recovery restores cut 500.

Comparing log position 7 numerically with canonical cut 500 skips a required restriction. Using the latest log append observed when the backup was taken also skips it: entry 7 was already appended then, although its canonical effect was absent from the cut.

The draft supplies neither a typed mapping nor a rule retaining such outstanding decisions with the cut.

**Consequence:** A consistent database/payload/key snapshot is insufficient to determine the replay set. An acknowledged restriction can be omitted, or older complete-state entries can be reapplied incorrectly, depending on an implementation choice the specification leaves unresolved.

**Bounded repair:** Bind each recovery cut to sufficient canonical and log-decision state to determine exactly which effective operations it includes. Account explicitly for entries appended before the cut whose canonical effects occur afterward, and for pending/voided entries. Derive this together with F-G0-19 rather than assuming that one append watermark solves both problems.

Add a backup/restore case taken between off-site append and canonical commit, with deliberately different canonical and log position counts.

**Status:** New blocking specification gap.

### F-G0-12 — D4/profile, continuing: the shared secondary still prevents the promised outage progress

**Affected:** Profile §§3.3, 3.5 and P-3; D4 §§8.2, 14.2–14.3; evidence RL-1(a).

Core §12.4’s off-site-outage rule states:

> Recall and other commits continue.

The revised log-first protocol removes the earlier prepared-transaction lock. That repairs the specific lock trajectory.

The replacement §14.2 nevertheless promises:

> operations that write no log entry, including captures and every release record, commit and serve as usual

The bound topology puts the synchronous database standby, payload mirror and log copy on the same secondary. D4 §8.2 step 4 requires:

> the staged object is also written to the secondary's payload mirror and its durable acknowledgement awaited

Profile P-3 cuts the network before the append and requires captures and recall to continue during that cut. RL-1(a) similarly cuts the secondary.

**Counterexample trajectory:**

1. Bind the proposed single secondary carrying all three durability services.
2. Cut its network connection.
3. A restrictive operation becomes pending without retaining a canonical lock.
4. An ordinary capture reaches §8.2 step 4.
5. Its required mirror acknowledgement cannot arrive, so the capture cannot complete.

The synchronous database durability dependency also remains relevant to the release-record commit required for delivered recall. Removing the log transaction’s lock does not remove these independent waits.

**Consequence:** The proposed fault procedure and its progress oracle remain incompatible with the proposed instance. A log-only endpoint failure while database and payload replication remain healthy is a narrower case than loss of their shared secondary connection.

**Bounded repair:** Bind a fault/service-dependency matrix and a layout that satisfies the required availability and durability promises together. Distinguish isolated log-service failure from shared-secondary or transport loss. Do not qualify the broader outage using only the narrower fault, or silently acknowledge captures without their required durable copies. Any requested relaxation of the parent’s availability promise belongs to D3 and the owner.

**Status:** The prepared-lock cause is repaired; the outage-progress obligation remains blocking.

### F-G0-05 — D4/profile, continuing: ordinary agent reads bypass the repaired context allocation

**Affected:** D4 §§10.6, 10.8 and 19; profile §3.2/P-6; evidence T17.

D2 §7.3 expressly requires:

> returned context stays inside the context allocation of core §14.2

Core §14.2 limits UPMS extras to:

> min(8,000 tokens, 20% of remaining input)

D4 now correctly returns `capacity_unknown` with no extras when `get_context` lacks remaining input. The byte-count substitute also has an explicit premise and a probe intended to establish it.

But the same §10.8 says:

> the agent may still call `search` and `get_overview`, whose results are bounded by their class limits, not by this allocation

Section 10.6 makes returned context the class limit. The `search` interface does not carry the remaining-capacity reservation used by `get_context`.

**Counterexample trajectory:**

1. The model has 1,000 tokens remaining after mandatory reservations.
2. No deep-retrieval capability applies.
3. `get_context` without remaining input returns no extras.
4. The agent calls ordinary recall search, whose proposed class limit is 4,000 tokens, or requests a populated L0 overview.
5. The result satisfies its class limit but exceeds the 200-token allocation.

This is an explicit alternate path around the constraint that the revision repaired locally.

**Consequence:** T17 can pass while another supported MCP read violates the operative returned-context envelope. Accepting `get_context` as unavailable would not itself authorize this exception.

**Bounded repair:** Apply the effective agent-facing returned-context constraint across the applicable read paths, using a supported runtime reservation or another owner-consistent contract. If the memory-service integration is intended to delegate this allocation entirely to the runtime for ordinary tool results, obtain the necessary D2/D3 compatibility decision rather than introducing that exception in D4.

Extend the small-capacity and unknown-capacity cases through the actual MCP search and overview paths. Measure the complete consumer-visible result.

**Status:** The positive fallback in `get_context` is repaired; context conformance remains blocking across the supported interface.

### F-G0-21 — D4 evidence: required retrieval and coordination-capture measurements remain unspecified

**Affected:** Evidence §§5–6 and coverage map; D2 §§9.3 and 14; core §16.

D2 §9.3 requires held-out questions with exhaustive relevance judgments over a bounded corpus and separately measures:

> **plan fidelity:** the share of relevant passages that the compiled plan's exact routes match

and:

> **passage recall** `R_pass` of exact routes alone and of exact routes with similarity proposals

It also specifies supported-answer error at statement level. D2 §14 requires the measurement hooks of §§9–12.

Core §16 requires matched recall and continuity evaluation:

> with coordination-record capture measured, not assumed

The evidence package specifies answer completion, rate qualification, planted answers and declaration correctness. It does not bind the corresponding passage-relevance measurement procedure or a coordination-record capture measure. I-4 measures captured **turns**, which is a different quantity.

**Counterexample trajectory:**

1. A request has several relevant passages.
2. The compiler’s exact routes miss some of them; similarity proposals rescue enough information for the answer model to complete the task.
3. T145 passes because production and the reference matcher agree on execution of the same incomplete plan.
4. End-to-end completion passes.
5. No specified measurement reports the exact plan’s lost relevant passages separately from similarity-assisted recall.

Likewise, an integration can capture every turn while failing to enter intended commitments as explicit coordination records. Turn-capture coverage and interface tests on deliberately supplied coordination records do not measure that capture behavior.

**Consequence:** Exact execution agreement and final completion do not supply the distinct measurements required by the parents. The inventory can appear complete while those obligations have no executable evidence procedure.

**Bounded repair:** Add:

- bounded held-out passage-relevance references and procedures for plan fidelity, exact-only passage recall and combined passage recall;
- statement-level supported-answer error reporting, preserving the deterministic grounding checks rather than averaging violations away;
- a defined coordination-capture population and comparison between reference coordination acts and the explicit records actually entered under the bound integration.

Bind sampling, counting units, versions and reporting. Keep later semantic-extraction studies separate, and invent no new acceptance threshold.

**Status:** New blocking omission in the executable evidence specification.

## 3. Closure ledger

“Repaired” means documentary repair of the named counterexample. It is not an executed pass.

| Earlier item | Assessment of 0.3 |
| --- | --- |
| **SC-G0-01** | Remains owner-open as proposed D-123; blocking treatment is preserved. |
| **F-G0-01** | The committed-but-unsent trajectory remains repaired by `begin_send` and fencing. |
| **F-G0-02** | Lost acknowledgements and uncertain append presence receive materially better treatment. Full outcome closure remains blocked by F-G0-19/20. |
| **F-G0-03** | Replayable permission/configuration state and missing-reference treatment remain present. Session-grant state is now added. Replay selection remains defective under F-G0-19/20. |
| **F-G0-04** | Secondary database/payload copies and recovery cuts remain present; KMS-state survival is now specified. Actual bindings and feasibility remain absent. |
| **F-G0-05** | `get_context`’s unknown-capacity fallback is repaired; the ordinary-read bypass remains blocking. |
| **F-G0-06** | **Repaired.** One rule covers model-derived session writes, including checkpoints, coordination content, renderings and captured agent turns. T64-sum now covers those paths. |
| **F-G0-07** | **Repaired.** The no-view exception is removed. Missing exposure is refused for `recorded`; `reported` remains distinct. Relevant presentation still awaits D-123. |
| **F-G0-08** | Shared evidence costs remain accounted for; the earlier additive-cost counterexample stays repaired. |
| **F-G0-09** | **Remains repaired.** Candidate cap, work exhaustion and pagination remain distinct; complete pagination retains an exact total. |
| **F-G0-10, items 1–2** | **Remain repaired.** Pre-commit release failure is separate from post-commit stalls; startup payload-rename recovery remains specified. |
| **F-G0-10, item 3** | The generator, scoring, repetition and comparative analysis procedure remain materially bound. The earlier direction defect is repaired; F-G0-21 identifies additional measurement coverage still owed. |
| **F-G0-11** | **Repaired.** Control disconnect produces `uncertain`; process exit supplies the conclusive abort evidence. T02(d) separately exercises a live sender with a failed control connection. |
| **F-G0-12** | The prepared-lock cause is repaired; shared-secondary outage progress remains defective. |
| **F-G0-13** | Authenticated presence, reconciliation before absence decisions, uncertain durability and torn-tail treatment repair the named presence/absence errors. They do not close F-G0-19/20. |
| **F-G0-14** | **Documentary repair of the named gaps.** KMS state and log-key recovery are specified; P-2 destroys primary KMS state and checks decryption. Mirror/staging/standby surfaces and PURGE-M are added. Qualification remains unexecuted. |
| **F-G0-15** | **Repaired.** A failed construction invalidates only that witness. Engine-cap failures no longer prove infeasibility; unresolved maxima remain unknown with a lower bound. |
| **F-G0-16** | **Repaired.** The UPMS-minus-B1 interval must have a strictly positive lower endpoint. Negative and zero-touching intervals are distinguished. |
| **F-G0-17** | **Repaired at the requested measurement-presence level.** §6.7 specifies sampled wrong-referent adjudication, ambiguity and disagreement reporting. Its eventual bound calculation must respect the actual sampling and dependence structure. |
| **F-G0-18** | **Repaired.** Session-specific grant state is a replayable kind, with a separate resumed-session discriminator in T13. |

The revised `k*` rubric does not silently turn a successful smaller witness into a maximum. Its reference-budget searches must continue to respect D2 §9.1’s oracle isolation. This review did not execute or qualify that rubric.

## 4. Change fidelity, readings and coverage

### 4.1 No unmapped edit was found

Every `Was`/`Now` replacement was applied in order, in memory, to the bound predecessor. Each old passage matched exactly once.

| Reconstruction | Replacements | Result |
| --- | ---: | --- |
| Profile 0.2 → 0.3 | 12 | Byte-identical to bound 0.3 |
| D4 specification 0.2 → 0.3 | 20 | Byte-identical to bound 0.3 |
| Evidence specification 0.2 → 0.3 | 19 | Byte-identical to bound 0.3 |

The reconstructed hashes equal the candidate hashes above. This establishes edit identity, not semantic closure.

### 4.2 D4 readings

| Reading | Assessment |
| --- | --- |
| **R-1: allocated capacity** | Remains a plausible instance interpretation with enforced allocation and physical-space monitoring. It is still an explicitly proposed binding; the owner must resolve the named interpretation question. |
| **R-2: checkpoint as event** | Acceptable concretization of existing checkpoint/capture semantics; no new semantic record kind was established as necessary. |
| **R-3/R-4: declarations and T150 adaptation** | Conservative application to agent-session writes is defensible. The coordination-write case exercises the available deliberate-write boundary, while later inference behavior remains owed. |
| **R-5: source classes** | The single propagation rule repairs the earlier path omissions. Source classes remain separate from restriction tags. |
| **R-6/R-7: release and group ancestry** | Conservative exposure accounting remains reasonable with immutable releases and append-only membership history. It proves neither receipt nor availability after compaction. |
| **R-8: decision subset** | The recorded/reported exposure distinction is repaired. No validation or signing qualification is supplied. |
| **R-9: context allocation** | The local refusal is improved, but the ordinary-read exception fails conformance, F-G0-05. |
| **R-10: secondary durability** | A secondary is a reasonable concretization of the no-loss requirement. Its shared dependencies must satisfy the outage contract, F-G0-12. |
| **R-11: log-first protocol** | Not ready: durable outcome reduction and recovery-cut binding are incomplete, F-G0-19/20. |

### 4.3 Slice inventory and evidence limits

Every invariant and scenario explicitly enumerated for Slice 1a-core in core §16 and annex R17 retains a named entry in the evidence inventory. **Named coverage is broader than discriminating evidence coverage**, particularly for recovery decisions, context through alternate read paths and the measurements in F-G0-21.

The earlier adaptations remain bounded:

- T56’s one-scope overflow does not qualify combined catch-up across 50 scopes.
- T142’s identifier extraction does not qualify later semantic polarity preservation.
- T150’s coordination adaptation does not qualify the later inference operation or its dependent obligations.
- T111’s current derived forms do not qualify later vocabulary or adapter behavior.
- T13/T112’s current subset does not qualify later anonymous, dissent, marker or access-record behavior.

**F621-01:** The T148/T167 resource-outcome qualification remains present and appropriate. Same-resource-outcome equality is tested separately from honest status differences at a resource boundary. The historical finding remains open as recorded; no implementation result closes it here.

### 4.4 Profile feasibility remains unestablished

Profile §6 expressly states:

> **None has been run.**

The secondary identity, KMS deployment, capture path, capacity and other owner rows remain unset. Core §16 requires profile-bound feasibility evidence, and §18.1 places concrete KMS/backup/restore feasibility before specification freeze.

Unexecuted Gate 1 contract cases are expected in a Gate 0 **test specification**. Missing required Gate 0 feasibility evidence is a separate outstanding obligation.

## 5. Recorded tensions, independence and claim limits

The tension search covered the bound package, both earlier package reviews, D1 §§13–16, D2 §14, the current D2 review/ratification, the D1/core ratification, and relevant workplan-index and semantic-history entries. Tool discovery found no connected native issue capability. Native issues and original owner conversations remain outside coverage.

| Recorded subject | Asserter, binding and inspected status |
| --- | --- |
| SC-G0-01 | Codex AI reviewer against package 0.1 and the retained acceptance boundary; Claude’s dispositions route it to proposed D-123, still undecided. |
| F-G0-01–18 | Codex AI reviewer against packages 0.1/0.2; Claude’s repair claims checked against bound 0.3 operative text. Current dispositions appear above. |
| F621-01 | Codex AI reviewer against annex T148; ratification and D2 1.7 review retain it open/nonblocking for their respective acceptance. Current evidence retains the documentary qualification. |
| D2 1.4–1.6 qualification findings | Codex AI reviewer; the current D2 1.7 review records closure assessments, followed by owner ratification. Earlier calculations and full review chains were not reproduced here. |
| D-101 scale-adequacy challenge | D1/history attribute its formulation to Claude on the owner’s expanded requirement. Historical scope and later ratification entries were inspected; this review supplies no larger-profile qualification. |
| Declaration reliability and coverage retention | D1 §15 and annex R18 retain measurement obligations. §6.7 now supplies wrong-referent measurement; no realized rate or declaration-quality qualification exists. |

These are recorded assertions and dispositions, not authority to accept this package. The search is not an omission-free historical audit.

Only integrity and reconstruction checks were executed. No UPMS functional test, benchmark, generator audit, real-user study or realized scientific outcome was produced, run or reviewed. One 0.3 package was compared with its predecessors and review records; no executable product variant was selected. Earlier author search and selection history was not reconstructed beyond those records.

The materiality basis is confidentiality, durability, provenance, preservation of restrictive state and validity of gate decisions. This review adds no retention policy or product inspection surface. Technical review does not accept surfaces marked beyond the approved deliverable.

No file was edited, created, renamed or deleted. No writing Git command was run. The invoking process remains the custodian for saving this final review verbatim.

## 6. Gate 0 decisions and questions for the owner

| Gate 0 deliverable, revision 0.3 | Decision | Principal reasons |
| --- | --- | --- |
| **Pilot profile** | **NO-PASS** | Material instance bindings and required feasibility evidence remain absent; the shared-secondary outage oracle and context fallback through other reads remain unresolved. |
| **D4 specification** | **NO-PASS** | SC-G0-01 remains owner-open; void/replay semantics, recovery-cut binding, outage progress and returned-context allocation remain defective. |
| **Evidence specification** | **NO-PASS** | Recovery oracles lack decision-aware replay/cut cases; context tests omit alternate read paths; required retrieval and coordination-capture measurements remain unspecified. |

These are not conditional PASSes: author-repairable defects remain independently of owner decisions.

Questions requiring owner decisions:

1. **Inspection scope:** Does the owner accept the exact three-surface scope proposed in D-123? Otherwise, which compatible boundary should D3 adopt?
2. **Recovery instance:** Which secondary, site and KMS deployment should be bound, including surviving wrapping-key/log-key state and recovery credentials? The revised proposal must show how its shared dependencies preserve both durability and required outage progress.
3. **Host protection and resources:** What disk-encryption state, allocation, capacity interpretation and pilot lifecycle workload/maintenance concurrency are accepted?
4. **Runtime binding:** After feasibility evidence, which capture path, session interpretation and session grant apply? If runtime capacity cannot be supplied, any proposed alternate context contract must address all applicable agent-facing reads and be routed to its owners.
5. **Probe execution:** Once corrected procedures and the selected instance are concrete, is the necessary installation/download and secondary/KMS probe work authorized? This review performs or authorizes none of it.
6. **Evaluation scope and resources:** After calibration, which class, workload-family and separate-language claims must qualify, at which limits, and with what generation and adjudication resources? Include passage references and coordination-capture measurement in that resource plan.

The profile now names the recovery-key dependency and the context question. Owner acceptance cannot substitute for repairing the log protocol, its replay boundary, the ordinary-read allocation exception or missing evidence procedures.

**Gate 0 remains unpassed.** This record neither ratifies the candidates nor authorizes implementation, installation, deployment or qualification claims.

## Appendix A. Procedural-source identities

These supplied review guidance, not UPMS authority. Paths are relative to `/home/samjin/.codex/`.

| Source | SHA-256 |
| --- | --- |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `skills/software-design/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-design/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `skills/software-design/references/semantic-definition-and-traceability.md` | `584af70c51e2e0a58a2ed432be0c71546c84824e635c47492cdf1ee67d30de3c` |
| `skills/software-design/references/workflow-and-workplans.md` | `7a6261b72934ec7226dd2bc7f22436b07666466e0955fdd6eda05e8c1cc399a1` |
| `skills/software-design/references/evidence-evolution-and-dependencies.md` | `8fe20778d49d0546a3a9523aaab3ea287dbd50f48ea43af779f30e1b7fc8001d` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

Memory supplied review discipline only. Current authority, identities and findings were checked directly against repository text.

