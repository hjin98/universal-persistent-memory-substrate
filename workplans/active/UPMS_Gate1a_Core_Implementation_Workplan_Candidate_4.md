---
kind: implementation-workplan
workplan_id: upms-gate1a-core-4
protocol_version: 7.2.1
status: proposed
---

# UPMS Slice 1a-core to Gate 1a-core: D3 → D4 Implementation Workplan, Candidate 4

22 November 2026 · written by Claude (AI, Opus 5.5) under the owner's delegation (D-147) and the owner's instruction "Plan Gate 1a-core work", after Gate 0 passed (D-182) · **proposed workplan**: cycle-scoped sequencing within delegated D4 space. It changes no accepted text. It is to be reviewed outside the Claude family before increment 8 begins.

**Candidate 4** repairs Astra's NO-PASS of candidate 3 (`UPMS_Gate1a_Core_Implementation_Workplan_Candidate_3_Astra_Review.md`). Candidates 1 to 3 are kept unchanged. The changes:

| Finding | Change |
| --- | --- |
| F-G1P3-01 | **Three closure points, not one.** Assembled deterministic contract and structural checks close at 16. Branches needing adopted values close at 18. Qualification-dependent obligations close at 20: W-27 and its Appendix B row N-27 (I-5 with F-ENV latency for the exact similarity index and the single database), on the frozen candidate. The opening tables, terminology, increment 16's "Done when", §4.1 and increment 20 now say so consistently |
| F-G1P3-02 | §4.1 adds T04's old-backup restore branch to the increment-16 row, and says the table is not exhaustive |
| Astra's §5 notes | The I-2 (b) line in candidate 2's summary now reads "passes as a development check". Increment 20 re-records profile §3.1's host facts at qualification |

Candidate 3's repairs of candidate 2, which Astra found repaired (its §3), are kept:

| Finding | Change |
| --- | --- |
| F-G1P2-01, F-G1P2-02 | **No contract case closes before increment 16.** Increments 8 to 15 *realize* branches, and their reviews pass the branches exercised, never a whole case. Evidence §3 and §4 cases close at increment 16 on the assembled build, except as candidate 4 refines (§4.1); integration and qualification cases close at 20. This removes the class of defect: T60 at 9, CONF-1 at 8, ML-1 at 9, T13 (f) at 15, BK-1 at 14, and the others Astra listed. Increment 15's "Done when" no longer requires branches that need increment 16's restore paths, and its scope names §14.3 in full |
| F-G1P2-03 | Profile 0.60 §3.1's egress-deny qualification case is restored: its machinery comes in increment 16 and its run in 20. Profile-specific qualification obligations join Appendix B in the package's reconciliation |
| F-G1P2-04 | Increment 20 lists §6.2's rate qualification under D2 §10.6 explicitly |

Candidate 2's own repairs of candidate 1, which Astra found repaired (its §3), are kept:

| Finding | Change |
| --- | --- |
| SC-G1P-01 | **Replica.** The replica contract is no longer deferred. Evidence 1.53 §2.1's F-MODE `replica` fixture makes its branches mandatory: C-2's mirror branch, T13 (c), (d), (f), (g), RL-1, PURGE-M, D2-status, T84, X18, V-4, V-16, BK-3 (ii), (iii), BK-5 (r1), (r2) and BK-6's replica part. Deployment stays archive-only (D-163). Increment 15 builds the replica's contract behavior against the fixture. §6 states the alternative, a reviewed D4 and evidence revision, as the owner's.<br>**`provider_held`.** Both exits are built (BK-5 needs both). Only an applicable Google Drive retention bound stays optional |
| F-G1P-01 | Increment 8's `save_note` carries D4 §8.1, §8.4 and §19's full semantics: exposure-derived classes, the authenticated frame, declarations and referent authorization. The read is `expand` (D4 §10.8). Increment 8's integration evidence is I-1 under the conservative grouping and I-2 (a). I-2 (b) passes as a development check at increment 13, the first with a barrier-committing operation (correction), and closes as qualification at 20 |
| F-G1P-02 | §4 distinguishes cases **closed** at an increment from branches only **realized** there. §4.1 lists the cases closed after their first realization. Each increment's review request lists, per case, the branches realized and those left |
| F-G1P-03 | Increments 16 to 20 follow Astra's order: study machinery, development calibration, adoption and owner values, conformance on the adopted candidate, freeze, then qualification. Development integration checks before the freeze are labeled as such. A later changed plan continues D2 §10.6's lineage |
| F-G1P-04 | §5 states applicability by claim, enforcing path, schema, configuration, input transformation and environment, not by file identity. P-7's digest does not carry to embedding version 2 |
| F-G1P-05 | **Owner values.** §6 separates settled bindings (D-128, D-160, D-161 and others) from unset values and from decisions conditional on a proposed change.<br>**Slice boundary.** Retrieval's cases are enumerated within R17's Slice 1a-core set: T141 to T150, T153 to T156, T158 to T160, T163 to T168, and X6. T151, T152, T157, T161 and T162 are other slices' |

## Background and terminology

- **Slice 1a-core** is single-user evidence memory for Codex over MCP (core 6.29 §16).
- **Gate 1a-core** accepts its implementation against core §16's closure list and annex R17, through evidence 1.53, whose Appendix B governs clause by clause.
- An **increment** is one build stage with its own outside-family review. Increments 1 to 7 are done (`src/upms/README.md`).
- A case is **realized** at an increment when some of its branches run there. It is **closed** when every branch runs through the real enforcing owners and processes (evidence §1). In this plan, assembled deterministic contract and structural checks close at increment 16, adopted-value-dependent branches at 18, and qualification-dependent obligations (W-27/N-27), integration cases and studies at 20.
- A **development check** is a run before the freeze record. Only runs after the freeze are qualification.

## 1. Outcome and authority

- **Protected outcome:** Gate 1a-core. Slice 1a-core works end to end with Codex. Every evidence 1.53 case that Appendix B maps to a Slice 1a-core clause is closed. The matched recall and continuity evaluation runs under a frozen plan.
- **Accepted D3:** core 6.29 with annex 6.28 (R17's Slice 1a-core parts, R11, R18) and annex 6.7.
- **Applicable D1/D2:** D1 1.22 and D2 1.11 as evidence 1.53 cites them. D2 §9 and §10 govern the studies, §10.6 the lineage of plans, and §10.7 context cost.
- **Stable D4 contracts:** D4 0.51, evidence 1.53 (bench plan 1.2 included) and profile 0.60.
- **Carried from Gate 0 (D-176 to D-182):**
  - I-1 (D-177);
  - I-4 (D-178);
  - real-segment P-9, purge debt and T168's aggregate workload (D-179);
  - I-6 and CM-1 to CM-8 (D-181);
  - the freeze record before any qualifying measurement.
- **Non-goals:**
  - D4 §1.2's later slices and erasure obligations;
  - deploying the online replica or qualifying it on a physical secondary (P-2, P-3, P-10; D-163);
  - a qualifying KMS;
  - a larger profile (D2 §13).

  Replica **contract behavior** under the F-MODE fixture is in scope (SC-G1P-01).
- **Upstream impact:** none intended. A D4 or evidence gap is routed as a finding, not patched in code.

## 1a. Scientific inspectability

- **The realized record** is what accepted authority states:
  - evidence 1.53 §6 (studies), §6.5 (freeze record) and §7 (evidence records);
  - D2 §9 and §10.

  The reader is the owner at Gate 1a-core. The routine questions are core §17.2's "within the requested deliverable", which D4 §21 realizes.
- **Surfaces:** only D4 §21's are built. D1 §11's marked items stay unbuilt unless the owner accepts them.
- **Variants:** the retrieval bench and §6.2's development calibration are where variants are compared. Each attempt, its selection criterion and its data, held-out reuse included, go into the bench's records (bench plan 1.2; D-160, D-161). The adopted configuration is named in the adoption record (increment 18).

## 2. Importance and attention allocation

### Highest-value outcomes

1. **The Codex integration works through real processes**: I-1, I-2, I-6 and CM-1 to CM-8.
2. **Retrieval is correct and its coverage honest** (R1 to R6).
3. **Destructive operations report every surface**, the replica's included (T84, T153, T155, T168, PURGE-M).

### Mandatory floor

Every Appendix B row classed `covered` for Slice 1a-core must be closed. The structural checks (§3), the X, V and W extensions and the clause mutants (§7) are included, and so are the profile's qualification obligations (profile 0.60 §3.1's egress-deny case). The `partial` row (C-15-16) stays partial, with its stated limit, and is not reported as closed. The profile-dependent row C-14.3-10 is not a requirement to deploy a secondary.

### Critical uncertainties

- **(U1)** End-to-end preservation of the response contract through Codex's code cell.
- **(U2)** Real-segment purge under the bound workload (D-128).
- **(U3)** The p95 retrieval target at the envelope.
- **(U4)** Declaration and capture rates through the integration.

### Rigor plan

- **DEEP:**
  - release and context bounds;
  - authorization in retrieval;
  - deletion, purge and key destruction;
  - the replica's barrier and mirror paths;
  - integration;
  - the calibration-to-freeze sequence.
- **STANDARD:** the serving plane, retrieval, lifecycle, processes and front ends.
- **LIGHT:** the command line's presentation, and documentation.

### Stop triggers

- **Stop and route to D4:** an increment cannot meet a D4 clause as written.
- **Stop and route to the owner:** a calibrated or measured value contradicts a ratified target.
- **Escalate to DEEP:** the same class of defect appears twice.

## 3. Cycle decisions and delegated D4 space

### Frozen for this cycle

1. **Walking skeleton first (increment 8).** The processes and one complete, conforming path through Codex come before the serving plane: a session write with its full semantics, and a read.
2. **One increment, one outside-family review:**
   - author's tests;
   - hand mutants killed by their intended tests, recorded in new result files per round;
   - Astra's review until it passes.

   Each request lists, per evidence case, the branches realized and those left, with their Appendix B rows.
3. **Evidence 1.53's case identifiers name the tests**, so that coverage can be reconciled mechanically.
4. **Calibration, then adoption, then freeze, then qualification** (increments 17 to 20). No qualifying measurement precedes the freeze record. A change after the freeze is a new plan in the same lineage (D2 §10.6).

### Delegated

D4 §23's space: modules, internal APIs, libraries, SQL layout, batching, scheduling, retries, the segment-size rule within §12.7's bound, rendering layout and test tooling.

### Simplification target

- **Trusted-caller seams.** The library's trusted-caller seams (the `owner` arguments and confirmation callbacks; I-57, I-59) are replaced by calls through `upmsd`'s socket as each front end arrives.
- **Configuration.** The archive writer's configuration and §17's become one.

## 4. Increments

Both case columns list cases **realized** there: branches run through what that increment has built. No contract case closes before increment 16 (§4.1). "Main cases" are the cases the increment chiefly builds toward. "Also touched" are cases with a branch there whose other branches need several later increments. Appendix B is authoritative; each increment's review lists, per case, the branches realized and those left.

| # | Increment | D4 scope | Main cases (realized) | Also touched (realized) | Done when |
| --- | --- | --- | --- | --- | --- |
| **8** | **Walking skeleton** | §3.1 processes (`upmsd`, `upms-mcp`, `upms`) and structural rules; §3.2; §4.1 to §4.3 through the socket (`Authenticator`; I-57, I-59); `upms init` deployment (I-54); §8.1 `save_note` with §8.4's frame, declarations and referent authorization and its exposure-derived classes; §10.8 `expand` at `excerpt` and `full`; §13.1 and §13.2 (`C_ref`, `E_ref`, size-only entries, the send owner); §10.10 for these operations; §19 for these tools and `upms_procedure`; §5.1 tokens under `credentials.server_key`; §17 | TOKEN-1, CM-7, CONF-1 | S-1, S-2, AUTH-1, S-4, S-7, T63, FRAME-1, T64, RETRY-1, CM-1 to CM-6 and CM-8; development checks of **I-1** (conservative grouping) and **I-2 (a)** | Codex saves a note and expands it through `upms-mcp`; the release is recorded before send; I-1 and I-2 (a) pass as development checks |
| **9** | **Serving plane I: analyzer and lexical tiers** | §9.1; §9.2 E0 and E1; §9.3; §9.5; §9.6 and index keys; `upms-worker` and its role | ML-1, T60, T144 to T147, SUMM-1 | T156 (rebuild), S-1 (worker role) | Segments publish atomically and encrypted, and agree with the brute-force reference under concurrent insert, merge and rebuild |
| **10** | **Serving plane II: embeddings, chunks, renderings, E2** | §9.7; §9.2 tier A and rule-based E2; §9.4 | CH-1, CH-2, X27, T163, F1-man | CH-3, T142, Q2-2 | The served configuration is versioned. CH-2 recomputes each version's vectors independently |
| **11** | **Retrieval** | §10.1 to §10.9; §16's query path | P-RES, T14, DENY-1, T141, T143, T148/T167, T149, T158, T159, T160, T164, T165, T166, Q2-1, Q2-2, PG-1, ORD-1, TOPK-1, SRCH-1, EXP-1, CAP-1, O4, X6 | CM-1 to CM-8 over retrieval, HIST-1 | Every response carries complete coverage, recall is scoped and authorized, and p95 is measured (U3; development check) |
| **12** | **Session capture and declarations** | §8.1 `capture_turn`, `save_checkpoint`; §8.2 start-up recovery of interrupted publishes; §4.4 per-session grant revisions | T64-sum, C-1, T150 (capture part) | T55, GRANT-1, C-2 (mirror branch: increment 15) | Captured turns carry frames and declarations, and interrupted publishes recover at start |
| **13** | **Coordination, checkpoints, overview, correction, suppression, redaction** | §12.1 to §12.5; §7.1 correction state and barriers; §11; §21 | DEC-1, COORD-1, T02, T36, T46, T56, OV2, OVL-1, SUPP-1, T04, HIST-1, T63, **I-2 (b)** (development) | T55, GRANT-1, T150 (their deletion branches) | Correction commits a barrier; I-2 (b) passes; projections catch up at read time |
| **14** | **Deletion, purge, key destruction, archive operations** | §12.6 with preview, states, `upms backup reconcile` and scans; §12.7 with purge debt in `upms status`; §15 destruction of data, index, segment and hub key versions; a scope-key rotation command and schedule; `complete_destructions` at start; **both `provider_held` exits** (retention expiry under a stated retention, and attestation when it is unknown; F-I7-02); the archive triggers and the `upms-backup` process | T84 (archive branch), T153, T154, T155, T168, BULK-1, T03(a), KMS-1, BK-1, BK-2, BK-4, BK-7, BK-8, BK-5 (archive branches), T55, GRANT-1, T150, CH-3; **P-9 on real segments** with purge debt (D-179) | PURGE-M, D2-status, BK-3, BK-6 (their replica branches: increment 15) | Every deletion surface is reported with its state; P-9 and T168 are recorded against the 24 h target under D-128's workload (U2) |
| **15** | **The replica contract under F-MODE `replica`** | The online replica's contract: synchronous standby, payload mirror, log-copy service with its deadline, disable markers and resynchronization (§14.2; §14.3 in full, with KMS-state durability, matching backup snapshots and rotation; §12.6; §12.7's mirror branch; §8.2's mirror branch), tested on the test host's second cluster | C-2, T13 (c), (d), (f), (g), RL-1, PURGE-M, D2-status, T84, X18, V-4, V-16, BK-3 (ii), (iii), BK-5 (r1), (r2), BK-6 | — | The replica's mechanisms work on the fixture, and every replica branch that needs no increment-16 restore path passes. T13 (d), (f) and (g), RL-1, X18 and BK-3 close at 16. Not deployed; P-2, P-3 and P-10 stay unrun |
| **16** | **Command line, resources, remaining restore, study machinery** | §20; §16; §16.1 wired to `upmsd` (`tools/hostcheck`); §14.4 step 5's tiers and step 4's coverage lines (D-123); the corruption branch, and restore over a live instance with its archive first; BK-9 to BK-11's remainder; the F-PLANT generator, oracle isolation (§6.3), `k*` adjudication (§6.4) and the analysis programs; the machinery for profile §3.1's egress-deny case | **Assembled closure:** every evidence §3 and §4 case, including every branch realized at 8 to 15 and T13, BK-1 to BK-11, RL-1, X18 | Development checks of I-1 to I-6 and of the egress-deny case on the assembled build | Every assembled deterministic §3 and §4 check is closed. Branches that need adopted values close at 18, and qualification-dependent obligations (W-27/N-27) at 20. Appendix B is reconciled, with its partial, owner-blocked and qualification-dependent rows named |
| **17** | **Development calibration** | — | — | Retrieval bench (§6.10) under D-160 and D-161; §6.2's development calibration (cost-model fitting, class-rate measurement) | The bench's records name every attempt and the candidate configuration |
| **18** | **Adoption and conformance on the adopted candidate** | Any D4 initial default the bench changes is adopted by the owner's decision (§6) | Affected §4 cases and integration rerun on the adopted configuration (W-2, W-3); the P-1 migration probe on the final schema | — | The adopted candidate passes every affected case, and the owner's remaining values are set |
| **19** | **Freeze** | — | Evidence §6.5's freeze record | — | One record names the revisions, build hashes, configuration, generators, seeds, rubric, judge, owner values, attempt schedule, class sets, claims and populations |
| **20** | **Qualification** | — | I-1 to I-6 as qualification (I-3 and I-4 over qualification sessions); **W-27/N-27**: I-5 with F-ENV latency for the exact similarity index and the single database, rechecking D4 §23's simplifications against core §14.2's latency; profile 0.60 §3.1's egress-deny qualification case, and its host facts re-recorded; §6.1; **§6.2 rate qualification under D2 §10.6**; §6.3, §6.4, §6.7, §6.8, §6.9; the evidence records of §7 | — | Every study's record is complete under the frozen plan |

Then comes the **Gate 1a-core package**: the evidence records, the reconciliation of Appendix B and the profile's qualification obligations, outside-family review of the assembled candidate, and the owner's acceptance.

### 4.1 Closure rule

- **Contract cases** (evidence §3 and §4) close at **increment 16**, on the assembled build, with two exceptions:
  - a branch that needs an owner-adopted value closes at **18**;
  - an obligation that needs qualification closes at **20** on the frozen candidate: W-27 and its row N-27.
- **Integration cases** (evidence §5) run as development checks from 8 on, and close as qualification at **20**. The profile's egress-deny case closes at 20 too.
- **Study records** (evidence §6) close at **20**, under the frozen plan.
- **What an earlier review passes.** An increment's review (8 to 15) passes the implementation it reviews and the branches it exercises, never a whole case.

Known late dependencies are listed so that no early review over-reads its branches. The table is not exhaustive: each increment's branch inventory is responsible for its complete set of affected cases.

| Case or branch | Needs | Built at |
| --- | --- | --- |
| I-2 (b) | A barrier-committing operation | 13 |
| T60's cross-language branch, T141, T163's citation | Tier A and retrieval | 10, 11 |
| CONF-1's V-15 extension | Embedder and rule extractor | 10 |
| ML-1's tag correction, HIST-1, T02, T04's redaction and purge, T63, OV2 | Correction, redaction, deletion and purge | 13, 14 |
| T144, T145, X27, CH-3 | Renderings, retrieval, deletion and purge | 10, 11, 14 |
| T14 and T160's overview branches; X6's barrier and purge priority | Overview, barriers and purge | 13, 14 |
| T64-sum's coordination value; T55, GRANT-1, T150 | Coordination and lifecycle | 13, 14 |
| T13 (d), (f), (g), RL-1, X18, BK-1, BK-3, T04's old-backup restore | The corruption branch, restore over a live instance, restore over the serving plane, step 4's coverage lines | 16 |
| W-27/N-27 | Qualification: I-5 and F-ENV latency on the frozen candidate | 20 |
| PURGE-M, D2-status, T84, BK-5, BK-6 replica branches | The replica contract | 15 |

## 5. Evidence and dependencies

**Execution dependencies:**
- 9 to 11 need 8's processes only for their integration parts.
- 13 needs 12's session writes.
- 14 needs 9 to 13.
- 15 needs 14's deletion and purge.
- 16 needs 8 to 15.
- 17 needs 16's machinery.
- 18 needs 17.
- 19 needs 18.
- 20 needs 19.

**Applicability of prior evidence.** Each result keeps its original claim and limits. A result is **review-required** when its claim, enforcing path, schema, configuration, input transformation or environment changes, not only when its files do. In particular:

| Evidence | Becomes review-required when | Handled at |
| --- | --- | --- |
| Increments 1 to 7's tests and mutants | A trusted-caller seam is replaced (8), the configuration path changes (8), or a migration is added (9 to 15). `tests/README.md`'s realizations are not full qualification of their cases | The increment that changes the path, and 18 |
| P-7's processor digests | The embedding transformation changes: version 2's prefixes, header, chunking and rendering vectors (D4 §9.7) | 10 (CH-2) |
| P-1 (D-176) | A migration is added | 18 |
| P-13 (D-174, D-180) | The archive's key part or schema changes. D-180 keeps the historical result, not its timings | 14, 18 |
| P-8 (D-175) | Key destruction or the inventory changes | 14 |
| Development integration checks | Always: they are not qualification | 20 |

The final applicability check under evidence W-2 and W-3 runs at 18 and again for the package.

**Independent routes:** outside-family review per increment, and the reference matcher and brute-force agreement oracles (evidence §2.2).

## 6. Owner decisions

**Settled; bind as recorded, not reopened:**

| Binding | Where it applies |
| --- | --- |
| D-128: the pilot lifecycle workload, deletion bursts and maintenance concurrency (profile §3.7) | T168, P-9 and X6 (increments 11, 14) |
| D-160: the bench's values: 2 percentage points, a 3-point per-language loss limit, at least 60 held-out units | 17 |
| D-161: the bench's data, Chinese on planted-fact data only | 17 |
| D-123: the inspection surfaces | 13 to 16 |
| D-141: MCP-only capture | 12, 20 |
| D-163: archive mode for deployment | Throughout |
| D-176 to D-182: Gate 0's carried obligations | As listed in §1 |

**Unset; to be set where shown:**

| When | Decision |
| --- | --- |
| Before 8 | **This workplan**, after outside-family review |
| Before 8 | **The replica contract's scope.** (A), as accepted evidence requires: build the replica's contract behavior against F-MODE `replica` (increment 15), deployed nowhere. (B): a reviewed D4 and evidence revision that moves the replica branches to "when the replica is enabled", which the owner would then ratify. (A) changes no accepted text; (B) saves increment 15 and leaves the product without a tested replica path |
| Before 14 (optional) | Whether to establish an applicable Google Drive retention bound (profile §3.5). Both exits are built either way |
| At 18 | **Configuration adoption:** each D4 initial default that the bench proposes to change |
| At 18 | **The remaining values:** D2 §10.3's (`ε_or`, `o_min`, `b_max`, `x_max`, `q_x` and the other class requirements); I-3's declarations bound (R15's 1%, proposed until set); the per-language claims and class sets (evidence §9 item 3) |

**Conditional on a proposed change:**
- **F-P13S1-RUN-01.** Only if the author proposes a D4 §14 transfer change for the timeout margin: that is a D4 revision, reviewed, then ratified.
- **Profile reconciliation.** The next profile revision records D-176 to D-182 against §6, together with F-D451-01, and pins the Codex build at the freeze (profile §3.2).

## 7. Authority, documentation and history impact

- **D4 and evidence:** no change planned, unless the owner chooses (B) for the replica.
- **D3:** none planned. A D3 gap is raised as a SERIOUS CHALLENGE.
- **Profile:** the reconciliation in §6.
- **Documentation:** each increment updates `src/upms/README.md`, `tests/README.md` and the case table.
- **History:** `history/SEMANTIC_EVOLUTION.md` only for a material semantic change.

## 8. Stages and reuse

The increments of §4 are the stages. A review is reused only under §5's applicability rule. Each request binds its files by hash.

## 9. Reopen and Challenge triggers

- **D4 §25's triggers.**
- **Values against targets:** a measured or calibrated value contradicts a ratified target (p95 retrieval, the 24 h live surface, restore time).
- **The Codex build:** it changes in a way that invalidates I-1's findings.
- **Purge:** real-segment P-9 contradicts D-179's reading. D-179 is then revisited.

## 10. Scientific checks

- **Findings:** none new. Astra's findings on candidates 1 and 2 are repaired here, and the open findings of D-182 §3 are carried.
- **Realized results:** none produced.
- **Variants:** four candidates of this plan. The walking skeleton is kept throughout. Candidate 2 brought the replica contract into scope. Candidate 3 moves contract closure to the assembled build. Candidate 4 reserves qualification-dependent obligations for qualification. The alternative of deferring the replica by revision is put to the owner, not chosen.
- **Tensions:** no D1 or D2 judgment is relied on beyond citing evidence 1.53's parents. Astra's fresh search in its review of candidate 1 (its §6) is the most recent.

Asserted by Claude (Opus 5.5), AI, Anthropic family. The author cannot accept this plan.
