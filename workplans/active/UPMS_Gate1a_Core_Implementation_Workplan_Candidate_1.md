---
kind: implementation-workplan
workplan_id: upms-gate1a-core-1
protocol_version: 7.2.1
status: proposed
---

# UPMS Slice 1a-core to Gate 1a-core: D3 → D4 Implementation Workplan, Candidate 1

22 November 2026 · written by Claude (AI, Opus 5.5) under the owner's delegation (D-147) and the owner's instruction "Plan Gate 1a-core work", after Gate 0 passed (D-182) · **proposed workplan**: cycle-scoped sequencing within delegated D4 space. It changes no accepted text. It is to be reviewed outside the Claude family before the first increment it plans begins.

## Background and terminology

- **Slice 1a-core** is single-user evidence memory for Codex over MCP (core 6.29 §16).
- **Gate 1a-core** accepts its implementation against the closure list of core §16 and annex R17. The executable acceptance evidence is the evidence specification 1.53 (Appendix B, clause by clause), at library level and through the bound Codex build.
- An **increment** is one coherent build stage with its own outside-family review. Increments 1 to 7 are done and passed (`src/upms/README.md`).
- **Library level** means behavior shown through the Python library without the daemon, socket or front ends. Gate 1a-core's integration cases (evidence §5) need the real processes.

## 1. Outcome and authority

- **Protected outcome:** Gate 1a-core. The product's processes work end to end with Codex. Capture, protected storage, scoped lexical and hybrid recall, coordination records and checkpoints, release records, correction, suppression, redaction and deletion with preview work. The matched recall and continuity evaluation runs under a frozen plan.
- **Accepted D3:** core 6.29 with the retrieval-and-scale annex 6.28 (R17's Slice 1a-core parts) and the anonymous-review annex 6.7 (`UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md`).
- **Applicable D1/D2:** D1 1.22 and D2 1.11, as evidence 1.53 cites them. D2 §9 and §10 govern the studies, and D2 §10.7 governs context cost.
- **Stable D4 contracts:** D4 0.51, evidence 1.53 (bench plan 1.2 included) and profile 0.60 (`UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md`).
- **Gate 0's carried obligations:** D-176 to D-182 (`UPMS_Owner_Decisions_Gate0_Readiness_2026-11-22.md`, `UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md`):
  - I-1 for sessions (D-177);
  - I-4 for capture coverage (D-178);
  - real-segment P-9, purge debt and the aggregate lifecycle workload (D-179);
  - I-6 and CM-1 to CM-8 for SC-P6-01 (D-181);
  - the freeze record before any qualifying measurement.
- **Non-goals:** D4 §1.2 (Slice 1a-team, Slices 2 to 4, erasure obligations); the optional online replica (D-163) and every case that needs the secondary node (P-2, P-3, P-10); a qualifying KMS.
- **Upstream impact:** none intended. A gap found in D4 0.51 or evidence 1.53 is routed as a finding to its owner (§7), not patched in code.

## 1a. Scientific inspectability

- **The realized record** is what accepted authority already states: evidence 1.53 §6 (studies), §6.5 (freeze record) and §7 (evidence records), and D2 §9 and §10. The planned records are the per-case results, the study measurements with their populations and exclusions, and the freeze record. The reader is the owner, at Gate 1a-core. The routine questions are those of core §17.2, "within the requested deliverable", which D4 §21 realizes.
- **Inspectability surfaces:** D4 §21's are within the deliverable. Nothing beyond it is planned; D1 §11's marked items stay unbuilt unless the owner accepts them.
- **Variants:** the retrieval bench (evidence §6.10) calibrates values that D4 marks "initial default". Each calibration attempt, its selection criterion and its data are disclosed in the bench's records, and qualification measurement starts only after the freeze record.

## 2. Importance and attention allocation

### Highest-value outcomes

1. **The Codex integration works through real processes.** This is where Gate 0 left the most uncertainty:
   - the code-mode tool cell;
   - session identity;
   - the release-before-send path;
   - context bounds (I-1, I-2, I-6, CM-1 to CM-8).
2. **Retrieval is correct and its coverage is honest** (R1 to R6, T141 to T166).
3. **Destructive operations do what they say:** deletion with preview, purge and redaction, with every surface reported (T84, T153, T155, T168).

### Mandatory acceptance floors

Every evidence 1.53 case that Appendix B maps to a Slice 1a-core clause, and every Gate 1a-core item of core §16 and R17. Priority orders the work; it waives nothing.

### Critical uncertainties

- **(U1)** Whether Codex's code cell preserves UPMS's response contract end to end. A result reaches the model through the agent's code (P-6).
- **(U2)** Whether real segments' rewrite time and purge debt fit the 24 h live-surface target under the lifecycle workload. D-179 accepted only a proxy.
- **(U3)** The p95 retrieval target (core §14.2) with every processor on the query path at the pilot envelope.
- **(U4)** Declaration and capture rates through the real integration (I-3, I-4, evidence §6.7, §6.9).

### Rigor plan

- **DEEP:**
  - the release path and context bounds (§13, §10.10);
  - authorization in retrieval (T14, DENY-1);
  - deletion, purge and key destruction (§12.6, §12.7, §15);
  - the integration cases (evidence §5).
- **STANDARD:**
  - the serving plane and retrieval;
  - lifecycle operations;
  - the processes and front ends.
- **LIGHT:** the command line's presentation, and documentation.
- **DEFER:**
  - the replica;
  - restore branches that need the secondary node;
  - per-unit erasure claims (not made in this slice).

### Escalation and stop triggers

- **Stop and route to D4:** an increment cannot meet a D4 clause as written.
- **Stop and route to the owner:** a study's measured value contradicts a ratified target.
- **Escalate to DEEP:** a review finds the same class of defect twice.

## 3. Cycle decisions and delegated D4 space

### Frozen for this cycle

1. **Walking skeleton first (increment 8).** Build the processes and the thinnest end-to-end path through Codex before the serving plane:
   - `upmsd` on its socket;
   - `upms-mcp` as a stdio server with credential authentication;
   - session binding, `save_note` and an exact read by identifier;
   - release records and §10.10's envelope.

   The rationale is that (U1) is the highest uncertainty, and every later increment's integration evidence needs these processes. The alternative, the serving plane first, leaves the integration risk to the end.
2. **One increment, one outside-family review,** as for increments 1 to 7:
   - author's tests;
   - hand mutants killed by their intended tests;
   - Astra's review until it passes;
   - only then the next increment.

   Mutant results go into new files per round.
3. **Evidence 1.53's case identifiers name the tests** (`tests/README.md` maps them), so Appendix B's coverage can be checked mechanically at the end.
4. **The evaluation's identities and values are frozen once,** in the freeze record (evidence §6.5), after the bench's calibration and before any qualification attempt.

### Delegated

Module structure, internal APIs, libraries, SQL layout, batching, scheduling, retries, the segment-size rule within §12.7's bound, rendering layout and test tooling (D4 §23).

### Simplification target

- **Library-level stand-ins.** The `owner` arguments and confirmation callbacks that front ends will replace are removed once the front ends exist. I-57 and I-59's trusted-caller seams become calls through `upmsd`'s socket.
- **One configuration path.** The archive writer's library configuration and the daemon's configuration (§17) become one.

## 4. Increments

The increments run in order. Each has a D4 scope, an evidence scope (case families from evidence §8.1; Appendix B is authoritative) and a done condition. "Owed" items come from `src/upms/README.md`, "Not yet implemented".

| # | Increment | D4 scope | Evidence scope | Done when |
| --- | --- | --- | --- | --- |
| **8** | **Walking skeleton: processes and the first end-to-end path** | §3.1 processes (`upmsd`, `upms-mcp`, `upms`) and structural rules; §3.2; §4.1 to §4.3 through the socket (the daemon's `Authenticator`, I-57, I-59); `upms init` deployment (role credentials, `pg_hba`, socket; I-54); §8.1 `save_note`; §10.8's read by identifier; §13.1 and §13.2 with `C_ref`, `E_ref`, size-only accounting entries and the send owner; §10.10 for these operations; §19 for these tools and `upms_procedure`; §5.1's opaque tokens under `credentials.server_key`; §17 | S-1, S-2, AUTH-1, S-4, S-7, T63, TOKEN-1, CM-7, the parts of CM-1 to CM-8 these operations reach, RETRY-1, CONF-1; **integration I-1** (sessions, the conservative grouping) and **I-2** (release before send) through the real Codex build | Codex saves and reads a note through `upms-mcp`; I-1 and I-2 pass; the trusted-caller seams of I-57 and I-59 are closed for these paths |
| **9** | **Serving plane I: analyzer and lexical tiers** | §9.1 analyzer v1; §9.2 E0 and E1; §9.3 segment publication and summaries; §9.5 rebuild; §9.6 serving-plane encryption and index keys; `upms-worker` and its role's grants | ML-1, T60, T141, T144 to T147 (reference matcher), SUMM-1, T156 (rebuild part), S-1 (worker role) | Segments publish atomically, encrypted, and brute-force agreement holds under concurrent insert, merge and rebuild |
| **10** | **Serving plane II: embeddings, chunks, renderings and E2** | §9.7 embedding versions and retrieval chunks; §9.2 tier A and rule-based E2; §9.4 renderings | CH-1 to CH-3, X27, T142, T163, Q2-2, F1-man | The served configuration is pinned and versioned; embeddings are deterministic (P-7's digest) |
| **11** | **Retrieval** | §10.1 to §10.9: request, the early plan compiler, execution, absence, response and rendering, budgets and escalation, discovery, other reads, continuations and caches with no reuse; §16's query-path resources | P-RES, T14, DENY-1, T143, T149, T158 to T166, Q2-1, PG-1, ORD-1, TOPK-1, SRCH-1, HIST-1, EXP-1, CAP-1, O4; CM-1 to CM-8 over retrieval | Every response carries complete coverage; recall is scoped and authorized; the p95 target is measured, not assumed (U3) |
| **12** | **Session-bound capture and declarations** | §8.1 `capture_turn`, `save_checkpoint`; §8.2's start-up recovery of interrupted publishes; §8.4 context frames and declarations; §4.4 per-session grant revisions | FRAME-1, T150, T64, T64-sum, GRANT-1, T55, C-1, C-2 | Captured turns carry frames and declarations; interrupted publishes recover at start |
| **13** | **Coordination, checkpoints, overview and correction** | §12.1 to §12.5; §7.1's correction state and barriers; §11 hubs, lines, synchronization, read-time catch-up and pageable overlays; §21's inspection surfaces | T55, DEC-1, COORD-1, T02, T36, T46, T56, OV2, OVL-1, SUPP-1, T04, HIST-1, T160 | Projections catch up at read time; correction, suppression and redaction take effect and are inspectable |
| **14** | **Deletion, purge and key destruction** | §12.6 deletion with preview, its states, `upms backup reconcile` and its scans; §12.7 the purge scheduler with reserved I/O and purge debt in `upms status`; §15 destruction of data, index, segment and hub key versions; a scope-key rotation command and schedule; `complete_destructions` at `upmsd` start; the archive triggers and the `upms-backup` process (§14.5) | T84, T153, BULK-1, T03(a), D2-status, BK-5, T155, T168, PURGE-M, KMS-1, BK-1 to BK-8 through the command line; **P-9 on real segments with purge debt** (D-179) | Every deletion surface is reported with its state; P-9's real-segment rewrite time and purge debt are recorded against the 24 h target; T168's aggregate lifecycle workload runs (U2) |
| **15** | **Command line, resources and restore over the serving plane** | §20 command line; §16 resources and backpressure; §16.1 host check wired to `upmsd` (tool exists: `tools/hostcheck`); §14.4 step 5's tiers and the coverage lines of step 4 (D-123); the remaining restore branches that need no secondary node (the corruption branch, and restore over a live instance with its archive first) | T158, T166, BULK-1, BK-9 to BK-11 remainder, T13, T156, RL-1 remainder | Every evidence §4 case runs green, Appendix B is mechanically complete, and every gap is listed with its owner |
| **16** | **Integration with the bound Codex build** | — (no new D4 scope) | Evidence §5: I-1 to I-6 in full, including **I-3** (declarations share), **I-4** (capture coverage, D-178), **I-6** (tool-mediated operation, D-181), and the egress-deny qualification case (profile §3.1) | Every integration case passes on the pinned Codex build, and every failure has a disposition |
| **17** | **Calibration, freeze and studies** | — | Evidence §6.10 retrieval bench (calibration of D4's initial defaults); §6.5 **freeze record**; then §6.1 comparative evaluation, §6.2 rate qualification, §6.3 planted facts, §6.4 `k*`, §6.7 declarations, §6.8 retrieval measurements, §6.9 coordination-record capture | The freeze record precedes every qualifying measurement; the studies' records (evidence §7) are complete |

Then the **Gate 1a-core package**:
- the evidence records;
- Appendix B's coverage;
- outside-family review of the assembled candidate;
- the owner's acceptance.

## 5. Evidence and dependencies

**Execution dependencies:**
- Increments 9 to 11 depend on 8's processes for their integration parts only; their library parts can be tested without them.
- Increment 14 depends on 9 to 11, because purge rewrites segments.
- Increment 16 depends on 8 to 15.
- Increment 17 depends on 16 and on the owner's values (§6).

**Prior evidence.**
- *Expected to stay admissible:*
  - Gate 0's probes, as D-176 to D-182 bound them;
  - increments 1 to 7's tests and mutant results;
  - P-7's processor digests while the model and runtime are unchanged.
- *Review-required:*
  - P-13, if the archive's key part or the schema changes (D-180's limits);
  - P-1, if a migration is added. Increments 9 to 14 will add migrations, so the P-1 migration probe reruns once on the final schema before the package.

**Independent routes:** outside-family review per increment. The reference matcher (T145) and the brute-force agreement cases are independent oracles for retrieval (evidence §2.2).

## 6. Owner decisions this plan needs, and when

| When | Decision |
| --- | --- |
| Before increment 8 | **This workplan**, after outside-family review: the sequence, and the walking-skeleton choice |
| Before increment 14 | **F-I7-02:** which exit from `provider_held` to build (retention-policy expiry under an applicable retention, or owner attestation), and whether to establish a Google Drive retention bound (profile §3.5) |
| Before increment 14 | **F-P13S1-RUN-01:** whether D4 §14's transfer design changes for the download timeout margin. That is a D4 revision, routed to D4 and reviewed |
| Before increment 17 | **The owner's values:** D2 §10.3 and §13, the bound pilot lifecycle workload (D-120; annex R18 "Workload and limits"), the per-language claims and class sets (evidence §9 item 3), and the bench's margins (D-122) |
| At the next profile revision (any time) | Reconcile §6 with D-176 to D-182 (P-9, SC-P6-01) and F-D451-01; pin the Codex build at qualification (profile §3.2) |

## 7. Authority, documentation and history impact

- **D4 and evidence:** no change planned. Gaps found go to D4 §24-style readings in `src/upms/README.md` and, where they change a contract, to a D4 revision through its review.
- **D3:** none planned. A D3 gap is raised as a SERIOUS CHALLENGE to its owner.
- **Profile:** the reconciliation of §6 above.
- **Documentation:** each increment updates `src/upms/README.md`, `tests/README.md` and the case mapping.
- **History:** `history/SEMANTIC_EVOLUTION.md` only for a material semantic change.

## 8. Stages and reuse

The increments of §4 are the stages. An increment's review may be reused for the next only for files it leaves unchanged. Each increment's request binds its files by hash, as before.

## 9. Reopen and Challenge triggers

- **D4 §25's reopen triggers.**
- **Studies against targets:** a measured value from the studies contradicts a ratified target (p95 retrieval, the 24 h live surface, restore time).
- **The Codex build:** it changes in a way that invalidates P-4's or I-1's findings.
- **Purge:** real-segment P-9 contradicts D-179's feasibility reading. D-179 is then revisited.

## 10. Scientific checks

- **Findings:** none new. This plan carries the open findings as listed in D-182 §3.
- **Realized results:** none produced. The plan names the records the studies will produce (§1a).
- **Variants:** one plan. The walking-skeleton alternative, the serving plane first, is stated in §3 and not chosen.
- **Tensions:** the plan relies on no D1 or D2 judgment beyond citing evidence 1.53's parents. Astra's searches in the Gate 0 reviews are the most recent.

Asserted by Claude (Opus 5.5), AI, Anthropic family. The author cannot accept this plan.
