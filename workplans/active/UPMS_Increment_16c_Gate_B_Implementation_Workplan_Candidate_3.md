---
kind: implementation-workplan
workplan_id: upms-16c-gate-b-3
protocol_version: 7.2.1
status: proposed
---

# UPMS increment 16c, Gate B: contracts stage (B-0) workplan, candidate 3

17 December 2026 · Claude (Anthropic, AI, Opus 5.5) · **Proposed, pending cross-family review.**

This workplan assigns one stage of work, B-0: contracts, written as text. It accepts no implementation, qualifies no profile, admits no deployment, and changes no D1, D2, D3 or D4 meaning.

It replaces candidate 2 (`UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_2.md`, SHA-256 `532d735d1992c7fd0764bde2f6b3481c4425b7b7521f417b6bbe09c4470bf726`). Sol reviewed candidate 2 (`UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_2_Sol_Review.md`) and returned NO-PASS.

## Why the scope narrows

Two review rounds have shown that most of the remaining findings are facts B-0 must establish, not choices this workplan can freeze in advance. Examples are the installed owner-tool call chain, the lifetime of each proof, which live states are reachable, and which entry branch runs before which check.

Candidate 3 therefore assigns B-0 alone. Its exit criteria include every finding of both reviews. The implementation stages (B-0b owner tool revision 8, then B-1 to B-5 and L) will be planned in a later candidate. That candidate will be written from the reviewed B-0 documents and reviewed cross-family before any code.

Candidate 2's O0–O11 stay as the **coverage input**: B-0 must trace each of them. They are not yet frozen obligations.

## Change map from candidate 2

| Candidate 2 Sol finding | Candidate 3 answer |
|---|---|
| SC-1: stage L promises live rows past selection, release and OD-5 | B-0 deliverable D5, a reachability split. Each witness is placed as reachable before selection, reachable through a separately authorized no-write selection with its complete proof chain, or blocked on OD-5 or Gate C, with the decision or dependency named. No ledger is seeded past the authority it should exercise. §B9.1 stays inside Gate B. §B9.7 is kept separate from §B7.3. |
| SC-2: fresh `apply` does not re-establish proof provenance | Frozen rule R2. Wherever authority depends on a current proof, the adapter re-plans with fresh `begin` or `reconcile` from freshly produced evidence. It does this under exclusion held uninterrupted through the effect, then calls `apply` and observes. D1 records, for each operation, its pre-effect authority and its post-effect observation. Physical operations (for example measured removal) are kept distinct from the later facts recording them. |
| SC-3: the safety record was gated behind clean policy and enrollment | Frozen rule R3 states two separate rules. The supervisor-sampled policy witness is written whenever a violation is sampled, with no clean-sample, readiness or enrollment precondition. The exact owner-disposition projection requires clean policy, a matching active enrollment and exact scope, and grants no readiness. |
| SC-4: owner-tool call chain, close/reopen and descriptor lifetimes unresolved | D2 traces the installed owner-tool execution and the fact exchange between owner and supervisor, and finds a supported procedure that yields a measured device-number change. D6 freezes lock order and lifetime through last actual use, including supervisor death with a live child, and descriptor inheritance for the pinned reader and the runtime lease. |
| High findings (entry branches; one-at-a-time image negatives; simulation vs real witnesses; tail surviving the specific loss; chain, mount, capacity and retirement prefixes; OD-4 recording) and the Medium findings (§B0-qualified outcome, slot and re-registration negatives, OD-5 inventory timing and `.partial` alias, item-by-item §B9) | Exit criteria of D3 and D4 below, named one by one. |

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
- **R2 Fresh authority before effect.**
  - Before each mutation the adapter produces fresh evidence from the named producers, re-plans with `begin` or `reconcile`, and then calls `apply` on the step it will execute.
  - Exclusion is held from that evidence through the effect.
  - After the effect it rebuilds the observation from the stores.
  - `Step.after` is never state.
  - Restart state is built from actual stores. `initial_owner_selected_state` serves only the initial, independently provisioned observation.
- **R3 Two readiness-absent writes, two rules.**
  - (a) A supervisor-sampled policy violation is recorded through `sample_supervisor_policy_violation` and `reconcile`, before any other action. It has no clean-sample, readiness or enrollment precondition.
  - (b) The exact owner-disposition projection (§B7.2) requires the shared lifecycle lock, a clean policy sample, a verified matching active enrollment line and exact scope, and grants no readiness.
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
- **R7 OD-7 boundary.** Registration continuity confers no other proof.

## 3. Deliverables and exit criteria

Codex (GPT-6.2 Sol) writes D1–D6. Claude reviews them cross-family. Each document binds by hash the sources it describes.

**D1. Per-operation contract table.**
- Scope: every `Action`, every reconcile operation, every entry of `_OWNER_OPERATIONS`, and `sample_supervisor_policy_violation`.
- For each operation it records:
  - actor;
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
- Exit: every model owner operation has a producer, or a named gap routed per §5.

**D3. Entry-point matrix.**
- Every real entry and branch: daemon startup and sweeps; worker launch and already-running workers; every restore mode, including test restore and its sweep; backup; service-worker and scheduled owners; the upgrade command's supervised transitions; and the copy, deletion and key owners.
- For each entry: its class under R1; the first point that must refuse, before sweeps, DB connections, copy changes or key mutations; the existing helper it currently passes through (for example the upgrade lease, which refuses whenever custody is present); and how a positive supervised effect reaches the real entry with ordinary operations held.
- A valid distinct-target control.

**D4. Clause-to-witness table.** Every 0.28 witness, plus the 0.15 Gate B row and candidate 2's O0–O11, as rows. Each row gives:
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
- **Proof removal.** Proof-removal tests at the phase where each proof is used, with removal *after* planning, and confirmation that no write was made.
- **Recovery-byte inventory.** The OD-5 inventory's only-copy and uncertain-copy prefixes, and the `.partial` alias proof.

**D5. Reachability split for live witnesses.** Each D4 row that needs a live run is placed in one of three classes:
- (a) **Reachable before selection.** These include the §B7.3 restart with a prepared attempt and explicit scratch disposition.
- (b) **Reachable through a separately authorized no-write selection** with its complete proof chain. These include measured scratch retirement after selection.
- (c) **Blocked.** Examples are post-release re-registration under OD-7, which needs release, image disposition and terminal seal, and therefore OD-5 and possibly Gate C.

For each row in (c) the document names the owner decision or stage dependency. No row is satisfied by seeding a ledger past the authority it should exercise. §B9.1's independent original-admissibility and displaced-copy proofs are placed inside Gate B. §B9.7's terminal trajectory is kept separate from §B7.3.

**D6. Lock, descriptor and child-lifetime contract.**
- Lock order and lifetime through last actual use, including supervisor death while a child is alive.
- The owner action stays excluded for that whole interval.
- Descriptor inheritance:
  - the pinned source reader's data descriptor;
  - the runtime lease carried by children;
  - pipes;
  - every other inherited descriptor, which is closed.
- `RLIMIT_CORE` inheritance across `exec`.
- The concrete changes needed to the existing launch path, which today writes `pg.log` and inherits descriptors, and to caller-supplied verification destinations.

**Item-by-item §B9 disposition** (in D5): for each of items 1–7, whether it is a Gate B obligation, a D3 item, a Gate C item or an owner decision, and what the fence does meanwhile.

**Exit criteria for B-0 as a whole.**
- D1–D6 are complete as specified, with every finding of both Sol reviews traced to a row or section.
- Every gap is routed per §5.
- A cross-family Claude review finds no unrouted contradiction with 0.28, the model or the owner decisions.

## 4. Owner dependencies surfaced now

- **OD-5.** D5's class (c) rows cannot close Gate B until the owner decides OD-5, and some also need Gate C. Gate B closure will require either that decision or a scoped owner decision to close Gate B with those rows carried forward.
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

1. Does narrowing to B-0 with these exit criteria close the candidate 2 findings? In particular, are R2 and R3 now correct against the model's `apply` and reconciliation order?
2. Do D1–D6 cover every finding of both reviews, so that the next implementation candidate can be written from them?
3. Does anything here contradict, narrow or widen 0.28, the model, D3 0.3 or the owner decisions?
