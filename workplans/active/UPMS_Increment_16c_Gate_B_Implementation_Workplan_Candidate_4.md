---
kind: implementation-workplan
workplan_id: upms-16c-gate-b-4
protocol_version: 7.2.1
status: proposed
---

# UPMS increment 16c, Gate B: contracts stage (B-0) workplan, candidate 4

17 December 2026 · Claude (Anthropic, AI, Opus 5.5) · **Proposed, pending cross-family review.**

This workplan assigns one stage of work, B-0: contracts, written as text. It accepts no implementation, qualifies no profile, admits no deployment, and changes no D1, D2, D3 or D4 meaning.

It replaces candidate 3 (`UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_3.md`, SHA-256 `3aa4b4d6c8516ad7d1898155b6a2d00f3d46c8f8d5f44aa10dfcceeaf1a87c45`). Sol reviewed candidate 3 (`UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_3_Sol_Review.md`) and returned NO-PASS. That review accepted the narrowing to B-0 and the deferral of implementation stages. It found three defects in what candidate 3 froze, all repaired here.

## Why the scope narrows

Two review rounds have shown that most of the remaining findings are facts B-0 must establish, not choices this workplan can freeze in advance. Examples are the installed owner-tool call chain, the lifetime of each proof, which live states are reachable, and which entry branch runs before which check.

Candidate 3 therefore assigned B-0 alone, and candidate 4 keeps that scope. Its exit criteria include every finding of the three Sol reviews. The implementation stages (B-0b owner tool revision 8, then B-1 to B-5 and L) will be planned in a later candidate. That candidate will be written from the reviewed B-0 documents and reviewed cross-family before any code.

Candidate 2's O0–O11 stay as the **coverage input**: B-0 must trace each of them. They are not yet frozen obligations.

## Change map from candidate 3

| Candidate 3 Sol finding | Candidate 4 answer |
|---|---|
| SC-1: R2 froze one order (`begin`/`reconcile` → `apply` → effect) for every mutation. That order is impossible for owner effects such as `OPEN_MAPPING`, where `apply` needs the actually opened directory, and for physical-first operations such as `REMOVE_PATHS`, whose fact records completed removal and syncs. | R2 now freezes only the principle: fresh, actor-specific authority before an effect, and independent observation after it, with `Step.after` never used as state. D1 establishes the order for each operation in one of three classes: plan then effect; owner effect then validation on the completed observation; physical action then a later recording fact. A required transition change goes to D4 and a model round. |
| SC-2: D6 prescribed inheriting the reader's data descriptor and the runtime lease, against ratified §B3.2 (pipes only). The runtime lease does not exclude the owner's close after supervisor death. | D6 must establish a §B3.2-compatible mechanism that keeps the pinned source and owner exclusion through the last actual use, including supervisor death with a live child. If that needs a descriptor exception, the exception goes to D4, and any changed custody or exclusion guarantee goes to D3. The affected path holds meanwhile. Candidate 3's prescription is withdrawn. |
| SC-3: the exit accepted a routed gap in place of a needed contract | The exit now separates completion of the B-0 text from clearance of implementation scope (§3 exit). An unresolved producer, effect order or exclusion mechanism blocks the implementation scope it affects. An operational authorization may remain pending only when its lawful procedure, evidence boundary and held state are specified. Every contract and witness row shows the counterexample it closes, or the scope it blocks. |
| High: R3 orders | R3 now states the model's separate orders for the supervisor-first witness, the owner-first witness and the disposition projection, with their required cases. |
| High: R6 and §4 | Scratch-cleanup contract restored. Positive image disposition needs its own authority, even when the bytes are observed absent. §4 separates a scoped checkpoint from Gate B closure: carrying a ratified witness forward needs an explicit owner change to the gate scope. |
| R1, R4, R5, R7 and the trace table | D1 and D3 distinguish explicit supervisor actions, automatic reconciliation and owner operations. B-0 names the tail and serial producers, their loss domains and the observation at each interrupted publication. The profile, both OD-7 routes, the OD-6 and OD-7 residuals and the scratch exclusion are bound in the exit. D4 has the discriminating subrows the review listed. |

## 1. Authority, scope and non-goals

**Authority.**
- 0.28, ratified 17 December 2026 (OD-3), with the round 9 model `73ba11a5…`.
- D3 0.3 with N3-01/N3-02.
- D4 0.77.
- D4 0.15 M2–M4/M7 and its Gate B row.
- Owner decisions OD-4, OD-6 and OD-7 (both routes).

**Outcome claim.** The outcome claimed for Gate B is §B0.2's, qualified by §B0.1's exclusions, the OD-6 residual and the OD-7 residual.

**B-0 is text only.** It produces six documents under `workplans/active/`. It changes no source, test, model or tool. It runs nothing privileged, and runs nothing at all except read-only inspection and existing unprivileged test listings.

**Non-goals.** Gate C, OD-5 effects, §B9 clearances, and any code.

## 2. Frozen rules (bound for B-0 and every later stage)

- **R1 Ownership and routing.**
  - The adapter is the only supervisor caller of the model.
  - The owner tool is the only writer of owner records.
  - Neither writes the other's stores.
  - Each entry is classified as ordinary admission (`may_serve`), supervised transition (`begin` for its explicit action) or inherited refusal.
  - Copy, deletion and key owners keep present or uncertain obligations from the ledger-derived custody view.
- **R2 Fresh authority before effect, independent observation after.**
  - Every effect is authorized by its own actor (supervisor or owner tool), using evidence freshly produced by the named producers.
  - Exclusion is held from that evidence through the effect.
  - Wherever authority depends on a current proof, the step comes from a fresh `begin`, `reconcile` or the owner's own model entry point under that exclusion, because `apply` does not recheck general action proofs.
  - Each operation falls into one of three ordering classes, which D1 assigns per operation:
    - (i) plan, `apply`, then effect;
    - (ii) owner effect under exclusive lifecycle exclusion, then validation that consumes the completed host observation (for example `OPEN_MAPPING` with the actually opened directory);
    - (iii) physical action with its syncs, then a later fact that records it (for example `REMOVE_PATHS`).
  - After every effect the observation is rebuilt from the stores. `Step.after` is never state.
  - Restart state is built from actual stores. `initial_owner_selected_state` serves only the initial, independently provisioned observation.
- **R3 Policy witnesses and the disposition projection, with the model's orders.**
  - (a) **Supervisor-first.** A supervisor-sampled violation is staged through `sample_supervisor_policy_violation` and reconciled before the loss/restore, enrollment and readiness checks. It has no clean-sample, readiness or enrollment precondition. It still requires the shared lifecycle acquisition, valid policy history, exact incident proof and affected scope, and no conflicting pending incident.
  - (b) **Owner-first.** The owner-first witness uses the same `RECORD_POLICY_WITNESS` operation through its own branch, after the loss/restore checks and before the clean-policy check.
  - (c) **Disposition projection.** The exact owner-disposition projection (§B7.2) requires the shared lifecycle lock, a clean policy sample, a verified matching active enrollment line and exact scope. It grants no readiness, and earlier loss/restore and policy holds take precedence.
  - Required cases:
    - a supervisor-first unclean sample with readiness absent and enrollment pending;
    - a crash on each side of the durable append;
    - the disposition projection before and after a reboot, with wrong-scope, inactive-enrollment and unclean-policy negatives.
- **R4 Durability.**
  - M3.1 publication where 0.28 governs.
  - The expected tail and the generation and restore serials come from a source outside the ledger's own surviving rows and outside `instance`.
  - Appends are a serialized compare-and-append.
  - A sync or rename failure keeps the fence.
  - Any record layout preserves the model's atomic chain-and-tail observation, or holds safely at every intermediate prefix.
- **R5 Identity.** `aid-1` and descriptor continuity as in 0.28 §B1. Device numbers are session observations only.
- **R6 Recovery bytes.**
  - The OD-5 guard sits at physical removal of the sealed image, its `.partial` name and its working copy, over a protected inventory that exists before the first copy is created.
  - Removing a `.partial` name after the final link is durably published needs its own exact alias proof and is not a retirement of recovery bytes.
  - Image disposition, terminal seal, release and dependent credential publication do not run while recovery bytes are present or uncertain.
  - Positive image disposition needs its own authority, even when the bytes are observed absent.
  - Scratch cleanup is admitted only for the exact bound scratch generation, after every child is reaped, with parent syncs, and with a proof that it cannot touch the protected inventory.
- **R7 OD-7 boundary.** Registration continuity confers no other proof.

## 3. Deliverables and exit criteria

Codex (GPT-6.2 Sol) writes D1–D6. Claude reviews them cross-family. Each document binds by hash the sources it describes.

**D1. Per-operation contract table.**
- Scope: every `Action`, every reconcile operation, every entry of `_OWNER_OPERATIONS`, and `sample_supervisor_policy_violation`.
- It keeps explicit supervisor actions, automatic reconciliation and owner operations distinct.
- For each operation it records:
  - actor;
  - its R2 ordering class (i), (ii) or (iii);
  - preconditions;
  - **pre-effect authority**, meaning which proofs must be fresh under R2 and from which producer;
  - the effect: none, a supervisor store write, a transient descriptor receipt, an owner effect only observed, or a physical operation recorded by a later fact;
  - the **post-effect observation**;
  - external dependency;
  - refusal.
- Exit: the table is total, and an automated check against the model's enumerations is specified for B-1.

**D2. Owner-side producer contract and installed call chain.**
- What the root-owned installation actually executes: the boot unit, the interpreter, and how `--expect-sha256` binds it.
- For each owner record:
  - the writer command;
  - its format;
  - the unprivileged reader in `gateb_host`;
  - the lock;
  - the loss detector;
  - the model operation it realizes.
- How owner and supervisor exchange exact current facts without crossing store ownership.
- The two policy handshakes, supervisor-first and owner-first, including the three-field versus four-field witness reconciliation.
- A supported close/reopen or other lifecycle procedure that yields a **measured** different device number for a surviving allocation, with its scratch-key accounting under the model's retirement or restart rules.
- Exit: every model owner operation has a producer, or the implementation scope that depends on it is marked blocked (§3 exit).
- The authoritative producers of the expected tail and the generation and restore serials, their loss domains, and the observation at each interrupted publication.

**D3. Entry-point matrix.**
- Every real entry and branch: daemon startup and sweeps; worker launch and already-running workers; every restore mode, including test restore and its sweep; backup; service-worker and scheduled owners; the upgrade command's supervised transitions; and the copy, deletion and key owners.
- For each entry: its class under R1; the first point that must refuse, before sweeps, DB connections, copy changes or key mutations; the existing helper it currently passes through (for example the upgrade lease, which refuses whenever custody is present); and how a positive supervised effect reaches the real entry with ordinary operations held.
- A valid distinct-target control.

**D4. Clause-to-witness table.** Every 0.28 witness, plus the 0.15 Gate B row and candidate 2's O0–O11 (`UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_2.md`), as rows. Each row gives:
- the oracle: positive or negative;
- the actor and producer exercised;
- real witness or fault simulation;
- for simulations, the real witness that validates the simulator, or the limit stated;
- the stage, or a named blocker.

Rows must include:
- **Image and signing.** One-input-at-a-time image negatives through the real capture and restart paths using durable bindings: domain, purpose, cut, signer, recipient, a second independently valid image, and key/recipient mismatch on restart.
- **Inventory before bytes.** The prospective stage is inventoried before recoverable bytes land, including plaintext inside the LUKS envelope.
- **Recovery key.** Recovery-key absence across all files written in a full capture and verification run.
- **Sinks.** Placement of each sink: `TMPDIR`, working directory, WAL, spill, diagnostic output and failure output.
- **Policy.** Each policy check before unlock, plus a mid-session violation that ends the session.
- **Ledger tail and serials.** Tail and serial survival for the *specific* injected loss, covering a missing newest body as well as a gap.
- **Protection chain.** The complete chain, each unreadable or ambiguous link, a second mount and a submount.
- **Capacity.** An exclusive-allocation witness, zero reserved blocks, and refusal before effects.
- **Retirement prefixes.** Exact-request republication before close intent and refusal after it; interrupted boot and open prefixes with readiness published last; a successor that cannot clear a missing disposition.
- **OD-4.** Actual event recording with readiness withdrawal and no replacement, including a matching-local-record hold.
- **Terminal cases.** Separate authorized fixtures for terminal cases.
- **Slot and re-registration negatives.** Live-slot replacement; re-registration while retained-original custody is active; scratch descriptor loss without OD-7 authority.
- **Proof removal.** Each downstream proof is removed independently at its actual point of use, *after* planning, and the oracle is that no unauthorized effect occurs. Controls: lock reacquisition, policy change, wrong actor, proof substitution, scope change and lost descriptor receipts.
- **Entry branches.** Every applicable D3 branch is exercised with ledger-only custody, stale or missing local projections, and a changed allocation. A positive supervised effect goes through the current entry while the ordinary entries hold.
- **Subrows.** These are needed where outcomes differ:
  - both F15-01 cuts;
  - each release-fence combination;
  - every real `aid-1` consumer after a measured device-number change;
  - forced spill and an actual failed restore;
  - at each named writer: real block exhaustion, real inode exhaustion and an injected writer failure;
  - request cleanup after an exact owner disposition;
  - the full 0.15 controls at the real owner boundary through a durable restart.
- **OD-4 and simulators.** Live OD-4 recording is kept separate from loss injection, and each simulator's validation limit is marked.
- **Live trajectories.** The prepared restart, the separately authorized no-write selection and the post-release blockers are three distinct trajectories.
- **Staging inputs.** Inputs carried to the later plan: the live owner-kit unlock, and cleanup limited to exact run-owned paths.
- **Recovery-byte inventory.** The OD-5 inventory's only-copy and uncertain-copy prefixes, and the `.partial` alias proof.

**D5. Reachability split for live witnesses.** Each D4 row that needs a live run is placed in one of three classes:
- (a) **Reachable before selection.** These include the §B7.3 restart with a prepared attempt and explicit scratch disposition.
- (b) **Reachable through a separately authorized no-write selection** with its complete proof chain. These include measured scratch retirement after selection.
- (c) **Blocked.** Examples are post-release re-registration under OD-7, which needs release, image disposition and terminal seal, and therefore OD-5 and possibly Gate C.

For each row in (c) the document names the owner decision or stage dependency. No row is satisfied by seeding a ledger past the authority it should exercise. §B9.1's independent original-admissibility and displaced-copy proofs are placed inside Gate B. §B9.7's terminal trajectory is kept separate from §B7.3.

**D6. Lock, descriptor and child-lifetime contract.**
- Lock order and lifetime through last actual use.
- A **§B3.2-compatible** mechanism, under which children inherit pipes only. It must keep the pinned source and owner exclusion in force through each child's last actual use of an allocation, including supervisor death while a child is alive.
- The present launcher passes the reader's data descriptor and the runtime lease. The runtime lease does not exclude the owner's close, and a parent-death signal does not show that a child has finished.
- If no compatible mechanism exists, D6 states the descriptor exception needed. The exception is routed to D4, and any changed custody or exclusion guarantee to D3, while the affected path holds.
- `RLIMIT_CORE` inheritance across `exec`.
- The concrete changes needed to the launch path, which today writes `pg.log` and inherits descriptors, and to caller-supplied verification destinations.

**Item-by-item §B9 disposition** (in D5): for each of items 1–7, whether it is a Gate B obligation, a D3 item, a Gate C item or an owner decision, and what the fence does meanwhile.

**Exit criteria for B-0 as a whole.**
- **Completion of the text.** D1–D6 are complete as specified, and every finding of the three Sol reviews is traced to a row or section. Each row states the counterexample it closes, or the implementation scope it blocks.
- **Profile bound.** The exit binds the owner-selected profile (`restore_via_tool` with OD-7 continuation), both persistent-role OD-7 routes, the separate OD-6 and OD-7 residuals, and the exclusion of scratch from OD-7.
- **Clearance of implementation scope, a separate determination.**
  - A scope is cleared only where its producers, effect orders and exclusion mechanisms are resolved.
  - An unresolved one blocks the scope it affects, even if routed.
  - An operational authorization (for example the owner's close and reopen, or the real restart) may remain pending only when its lawful procedure, evidence boundary and held state are specified.
- **Review.** A cross-family Claude review checks completion and the clearance determination against 0.28, the model and the owner decisions.

## 4. Owner dependencies surfaced now

- **OD-5.** D5's class (c) rows cannot close Gate B until the owner decides OD-5, and some also need Gate C. A scoped checkpoint may record progress without them. Closing Gate B with those rows carried forward would be an explicit owner change to the ratified gate scope, not a routine deferral.
- **Later stages, not B-0.** They will need:
  - OD-2 and host-policy changes outside the tool;
  - swap off;
  - installation of owner tool revision 8;
  - provisioning of the external ledger slot;
  - the owner's enrollment authorization and unlocks;
  - approved isolated fault fixtures;
  - any scoped re-registration authorization;
  - a separate authorization for the one real restart.
- **Approval of the evidence.** The owner's approval of the resulting Gate B evidence is a separate decision.

## 5. Routing of gaps found in B-0

| Gap | Route |
|---|---|
| A model operation without a producer, an observation without a source, or a host fact not represented | Model round: rebind, cross-family review, owner ratification |
| A 0.28 clause ambiguous or missing | D4 proposal |
| A §B0 trust assumption failing | D3, as a SERIOUS CHALLENGE |
| A gate boundary or seal meaning in question | D3 or D4 owner, with the owner informed |

No gap is closed by a workaround in B-0 text.

## 6. Evidence

B-0 is text. Its record is the six documents with their bindings and Claude's review. Read-only inspection commands may be listed. No test, model run or tool run is evidence for B-0.

## Questions for the reviewer

1. Does candidate 4 close the three challenges and the repairs of the candidate 3 review? In particular, are R2's ordering classes and R3's orders correct against the model?
2. Do D1–D6 and the exit cover every finding of the three reviews, so that the next implementation candidate can be written from them?
3. Does anything here contradict, narrow or widen 0.28, the model, D3 0.3 or the owner decisions?
