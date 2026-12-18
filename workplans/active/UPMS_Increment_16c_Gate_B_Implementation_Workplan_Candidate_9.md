# UPMS increment 16c, Gate B: implementation workplan, candidate 9

18 December 2026 (UTC) · Claude (Anthropic, AI, Opus 5.5) · D3→D4 workplan proposal · SSDP 7.2.1 · **Candidate for cross-family review (GPT-6.2 Sol).** Claude cannot accept this workplan. It binds once Sol's review is dispositioned. It is a workplan, not D4 authority, so it needs no owner ratification unless it changes an owner-held item, and it changes none.

## Why this candidate

Sol's closure review of candidate 8 gave NO-PASS, and it did not challenge the ratified rules or the model.

**Closed:**
- SC-1, SC-3, W04, W15, W21, W45 and W46.
- R14, judged a sound replacement for hand allocation, provided it also requires **lawful reachability**.

**What remained:**
- **Fixture enablement for B-5b (SC-2).** B-5b had to run before the stage that first lifts the gate.
- **The L5 entry.** It came after the ABANDON decision that W17 must witness.
- **Reboot proof reproduction.** It was sent to L4 as a class, but L4 cannot reach every proof.
- **Two refinements:** R14's refusal clause and binding force, and the L-act cutover.

Candidate 9 repairs exactly these and changes nothing else. The disposition is `UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_8_Disposition_2026-12-18.md`.

## Change map from candidate 8

| Sol finding on candidate 8 | Repair in candidate 9 |
|---|---|
| SC-2: B-5b's enrolled E24 capture needs the gate lifted before E2 | R13 step 3: after staging, the ratified mechanism is permitted on **named enrolled fixture paths** for B-3, B-4 (retirement) and B-5b. Live enablement happens only at L-act. M, E and those staged exits are prerequisites of M2, then E2. B-0d's pre-ratification tests (isolated, unenrolled) are distinguished from post-ratification enrolled fixture runs. §5 is reworded. |
| W17: L5 enters after the ABANDON decision | L5 is split. **L5a** is a Gate A-backed pre-ABANDON leg: a prepared attempt after OD-7 continuation, the two omission controls, then a lawful positive ABANDON. **L5b** is the selected retirement leg. |
| Reboot proof reproduction as a class at L4 | R14 proof clause: each proof and each restart or reacquisition case goes to a lawful trajectory that already holds its durable record and reaches its real later consumer. L4 is limited to the prepared-path proofs. The ABANDON selection proof goes to L5a, the selected scratch-removal proof to L5b and REREGISTER to L6b, each with its restart case. M's W07 cases are classifier controls only. |
| R14: refusal clause; binding force; W12 and W47 | R14: lawful reachability for fixture exits too, with each sub-row's record (producer, consumer, lawful start state, predecessor exits or authority, held remainder, resolver). Supplied inputs earn classifier credit only. A real withdrawal after planning needs a valid plan on the real path. An earlier gate refusal cannot qualify a later guard. B-0c's reviewed allocation binds stage exits and live completion. W12's live parts are named, and W47's wrong-generation and inventory-overlap controls are placed at B-4 (retirement) and L5b. |
| L-act cutover | L-act: a reviewed owner cutover holds live admission (switch closed) through installation and verification. The closed-switch check and the open-switch inner-gate check run in separate, explicit configurations. Stale actors are exercised during the cutover. The mechanism stays B-0d's. |
| Clarifications | The E row repeats E.a's first-enrollment negative. B-0c's W04 split includes readiness withdrawal and successor publications. W15's refusal states (custody-only, stage-only and combined replacement under retained intent) are named. |

## 1. Authority, scope and non-goals

**Package.** Stage reviewers use exactly these files.

| Item | File · SHA-256 |
|---|---|
| D4 basis, ratified 17 Dec 2026 (OD-3) | `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md` · `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| OD-3 record | `UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md` · `c16eb4dcb3068302ddf0d37e93b38f7758ab67dc157dc316da60cd7af7a24dfd` |
| Amendment 0.42, ratified 18 Dec 2026 (OD-8) | `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` · `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| OD-8 record | `UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` · `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| Protocol model, round 11i (normative for §B6.3) | `src/upms/gateb_protocol.py` · `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| Model tests | `tests/test_gateb_protocol.py` · `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| B-0 D1 operation contracts | `UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md` · `77eff691391507b2bd5209ce9127b8832cd7f0c29d2b5d890c7ce35b6f0e0119` |
| B-0 D2 owner producers | `UPMS_Gate_B_B0_D2_Owner_Producers_2026-12-17.md` · `783b79c5d6a4eafa441c36e9dc0e70e71e2a76bb8f06f97afd6d851de0146bd9` |
| B-0 D3 entry matrix | `UPMS_Gate_B_B0_D3_Entry_Matrix_2026-12-17.md` · `f0470af1d72469ffbbe1ce1ff2ba9a2a699f66cb9a11449cf1aa0c61fe6566cb` |
| B-0 D4 witness table | `UPMS_Gate_B_B0_D4_Witness_Table_2026-12-17.md` · `25237b748d8c9d5ff06df7853d85643dbd73afc2f1fd73941de41877fd929a68` |
| B-0 D5 reachability | `UPMS_Gate_B_B0_D5_Reachability_2026-12-17.md` · `c4678805da54308f6a559d1d312a7dd9ed9651f4b040e2f4ee40aa6a8e02fa4d` |
| B-0 D6 lock and descriptor lifetimes | `UPMS_Gate_B_B0_D6_Lock_Descriptor_Lifetimes_2026-12-17.md` · `37539d6dd371c6cfa0455f995a869dd0c7854a30df6616fbd19e695b70a1a593` |
| B-0 exit trace, review and disposition | `UPMS_Gate_B_B0_Exit_Trace_2026-12-17.md` · `a196d46719746aa3c4fd63fad45dd763991b364c1eb0f54437a12223b5d989bd`; `UPMS_Gate_B_B0_Claude_Review_2026-12-17.md` · `55194890ff1eeaffdae41005293d27e577e41d168a37fd45d2a275f4590d0c6f`; `UPMS_Gate_B_B0_Disposition_2026-12-17.md` · `779e02603c43842dc1ce040027c43b9ca1385241e3156392147229e61d9b5c34` |

**Supersessions inside the package.**
- The B-0 documents bind the round 9 model, which OD-8 superseded for §B6.3. They are inputs to B-0c, which rebinds them to round 11i.
- 0.42 §B4.7 supersedes the B-0 D1 boot-close clauses and alternatives. The B-0d gate supersedes `close_requested_mapping` and the B-0 disposition's clearance of retirement and close work, until B-0d is ratified.
- Revision 7's boot close, and the host test that expects it, are legacy.

**Profile.** The owner-selected profile: `restore_via_tool` with OD-7 continuation, constructed through `initial_owner_selected_state`.

**Other authority.**
- D3 0.3 with N3-01/N3-02.
- D4 0.77.
- D4 0.15 M2–M4 and M7, and its Gate B row.
- Owner decisions OD-4, OD-6, OD-7 (both routes, and re-registration) and OD-10.

**Outcome claim.** Gate B's outcome is the one 0.28 §B0.2 states, qualified by §B0.1's exclusions and the OD-6 and OD-7 residuals.

**Non-goals.**
- Gate C (W48 and the exchange, publication and credentials).
- OD-5 effects.
- §B9 clearances.
- Enrolled teardown.
- Deployment.
- Before B-0d is ratified: every effect behind the B-0d gate.

## 2. Frozen rules

R1–R11 are as in candidate 5:
- R1–R3, R5 and R7 carry over from candidate 4.
- R4 durability (§B6.2).
- R6 recovery bytes (§B3.5).
- R8 children, containment and the B-0d gate (§B3.2, OD-10).
- R9 decisions and proofs (§B6.3).
- R10 safety of the real system.
- R11 boot and interrupted opens (§B4.4, §B4.7, §B7.4).

Their text is candidate 5 §2 (`UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_5.md` · `efb892bb085f1d207df29b5729db445b0e5ab2d75d38f9116f4999dc7482e49c`), incorporated here unchanged.

New rules:

- **R12 Enablement (SC-1).**
  - **The outer switch.** "Enabled" means two things together:
    - the owner tool accepts enrollment;
    - the adapter admits an enrolled instance at any entry.

    The switch is part of the installed, root-owned configuration of a host. It is not a runtime flag or a public option.
  - **Scope of the switch rule.** On **live hosts** the switch stays closed until E.b passes. On the isolated E.b fixture host, the ordinary installed configuration opens it. That is the same configuration a live host would use, not a test path.
  - **The inner gate.** Independently of the switch, a gated transaction is refused before its first effect at every entry. The entries covered:
    - every supervisor and CLI entry in the D3 matrix;
    - the installed boot unit;
    - automatic reconciliation;
    - every resumed transaction (teardown, close, retirement, open).

    The prefixes that must not run before the refusal:
    - readiness withdrawal serving a close or retirement;
    - retirement request publication;
    - nonce-temporary unlink;
    - close intent or completion;
    - a close-dependent successor effect;
    - enrolled teardown effects;
    - work-root creation or job sweeps on a path that leads to an allocation-using launch;
    - any physical effect that precedes the model fact.
  - **Stage E tests the two layers separately.**
    - **E.a:** with the switch closed, every enrolled request is refused. So is **first enrollment** of an otherwise eligible, never-enrolled fixture instance.
    - **E.b:** on a fixture host enrolled through the real owner tool and enrollment path, with the switch opened in that host's installed configuration and B-0d closed, the inner gate alone refuses every gated transaction before its first effect, and the allowed actions proceed. E.b uses the actual installed entry paths. No shipped entry gains a test-only bypass.
  - **No live enrollment before E.b.** A live host's switch is opened only after E.b passes (row L1).
  - **No revision 7 prefixes.** Revision 8 carries none of them into a gated transaction. That rules out:
    - withdrawing readiness at boot before classification;
    - the teardown fallback's withdrawal and challenge publication before refusal.
  - **Still allowed,** under their exact preconditions:
    - the three §B3.2 exceptions;
    - the §B3.3 policy-safety record and incident paths;
    - §B7.2's projection of an exact durable owner disposition;
    - same-boot `abandoned-open` accounting on verified absence, which initiates no close.

- **R13 Interfaces, integration and activation (SC-2).**
  - **Interfaces frozen by B-0c,** before any dependent coding:
    - the owner record formats (manifest lines, receipts, completion and disposition records, generation and restore serials, readiness marker);
    - the lock-helper interface;
    - the adapter API that B-2, B-4 and B-5 call.
  - **One lock helper.** Every actor (owner tool, host reader, supervisor, adapter, endpoint entries, launcher) takes the lifecycle, use and endpoint locks only through the one lock-helper module.
    - On live hosts, the helper implements the existing revision 7 protocol until the owner installs the activated set (row L-act).
    - Staged fixture roots run the B-0d implementation from step 2 of the activation sequence onward.
    - B-0d may change the helper's implementation, never its callers' obligations.
    - The lock kind, the creation primitive and the quiescence choice remain B-0d's.
  - **Isolation.** Overlapping stages are tested only in isolated fixtures until milestone M composes them. M includes the launch entry paths that exist before B-0d, which the gate refuses.
  - **Activation sequence for the B-0d mechanism**, in this order:
    1. **Ratification.** The owner ratifies the B-0d amendment. Before that, B-0d's review covers all of the mechanism-bearing code: the launch (placement and birth), the close and the lock-helper implementation. The amendment binds that code by hash.
    2. **Staging.** That exact artifact set is staged into fixture roots and nowhere else.
    3. **Fixture enablement and integration.** After staging, the ratified mechanism is permitted on **named enrolled fixture paths**. These are the B-3 launcher and sinks, the B-4 retirement path and the B-5b capture path, in fixture roots only. On them, B-3, B-4 (retirement) and B-5b integrate the bound code unchanged and pass their exits. Any change to bound code reopens B-0d.
       - B-0d's own tests before ratification are isolated and unenrolled. The enrolled fixture runs come only after ratification and staging.
       - Live enablement happens only at L-act.
    4. **M2** (prerequisites: M, E, and the step 3 exits): M re-run with the staged set, including the installed boot unit and the launcher, wired into an enrolled fixture instance. It covers three actor orders:
       - a stale actor using the old protocol cannot enter while an actor using the new protocol holds exclusion;
       - the reverse;
       - a stale actor that started before cutover and retries after the new holder releases exclusion is refused.

       How to exclude stale actors is B-0d's choice. The 0.37-review fault scenarios are carried as requirements; any check that depends on one lock primitive applies only if the owner ratifies that primitive.
    5. **E2** (prerequisite: M2): E.b re-run on the enrolled fixture, with the gate lifted only for the ratified mechanism. A launch or retirement path is enabled only for real callers that passed M2 and E2; any other stays disabled.
    6. **Live activation:** row L-act, a reviewed owner cutover (§3b). It is a prerequisite of L3.

- **R14 Witness and proof allocation (replaces hand allocation).**
  - **Placement rule.** Each witness row and sub-row is enforced at the earliest exit that satisfies all of these:
    - all of its real publishers, callers, producers and consumers exist and are wired;
    - its lawful start state can be reached there (the gate, authority, prior durable records and fault setup it needs);
    - every predecessor exit it depends on has passed.

    Its live part goes to the earliest live row whose entry state supplies those conditions lawfully.
  - **Allocation record.** For each part, B-0c records:
    - the actual producer and consumer;
    - the lawful start state;
    - the required predecessor exits or authority;
    - its fixture exit and live row;
    - the held remainder.

    If no exit can supply the conditions, the record names the hold and who can resolve it.
  - **Supplied inputs.** An earlier exit may test a classifier or refusal path with supplied observations or digests. It earns classifier credit only. A real witness of withdrawal after planning needs a valid plan on the real path before the withdrawal. A refusal by an earlier gate cannot qualify a later guard.
  - **Split rows.** A row whose sub-cases have different publishers, callers, start states or decision boundaries is split by them. W04 is split by publisher, including readiness withdrawal and successor publications. W12 is split by entry branch, including its live branches. W17 is split by decision.
  - **Proofs.** Each recorded proof, and each restart or reacquisition case for it, is placed on a lawful trajectory that already contains its durable record and reaches its real later consumer. Earlier exits hold the positive explicitly. Expected placements:
    - capture proofs at B-5b and L3;
    - prepared-path proofs across a real reboot at L4;
    - the ABANDON selection proof at L5a;
    - the selected scratch-removal proof at L5b;
    - RELEASE at L6a and L6b;
    - REREGISTER at L6b;
    - Gate C proofs at Gate C.
  - **Binding force.** Claude's review of B-0c checks every placement against the named code and states. Once reviewed, the B-0c allocation **binds stage exits and live completion**, including obligations that §3a omits. §3a is only the expected result; where they differ, B-0c's reviewed table governs, and the difference is reported in the B-0c review.

## 3. Stages

Codex (GPT-6.2 Sol) implements every stage. Each stage then gets:
- a cross-family Claude review (a read-only subagent);
- Claude's own re-run of the affected suites;
- repair rounds until PASS.

A stage's exit is that PASS. Increment acceptance by the owner follows §3b.

**Order.**

```
B-0c → B-0b ∥ B-1 → B-2 → B-4(routing) → B-5a → M → E (E.a, E.b) → L0 → L1, L2
B-0d (isolated, from B-0c on) → ratification → staging → fixture enablement → B-3 → B-4(retirement), B-5b → M2 → E2 → L-act → L3 → L4; L-act → L5a → L5b
separately authorized OD-5 implementation (outside this workplan) → L6a, L6b
W25-track runs from L0 through every scratch-key disposition and recovery-key scrub
```

**Stage table.**

| Stage | Builds | Exit evidence |
|---|---|---|
| **B-0c (text)** | (1) Revises B-0 D1–D6 against round 11i and 0.42. Every D1 row is assigned executable, refused-until-B-0d or deferred (with its owner item). Boot-close alternatives are removed. The D3 matrix gains a first-effect column per entry and per resumed transaction. The D4 witness table is rebound to round 11i, extended with the witnesses below, and allocated row by row and sub-row by sub-row under R14 (code path, fixture exit, live row, held remainder). (2) The R13 interface document. (3) Producer contracts: the tri-state first-write observation; recovery-copy presence with ledger-independent discovery; write-ahead intent publication; attestation binding to attempt and cut; canonical content identity and reproduction for every recorded proof a later admission must reproduce, explicitly including RELEASE, across reboot, process restart and session reacquisition; W17's proofs, each at its decision boundary (original admissibility and no-write at ABANDON; displaced-copy proof at custody or disposition; selected proof at RELEASE). | Sol writes; Claude reviews. All dependent coding waits for this exit. |
| **B-0b** | Owner tool revision 8, executable rows only. Model installed hash-pinned and loaded under isolated Python. Plan and validate each operation inside one exclusive acquisition through the lock helper. PROJECT_POLICY, AUTHORIZE_REREGISTER, witness-digest receipts, completion and disposition back-checks, serials. R11 interrupted-open handling, with no close. R12 inner gate at every tool entry, including the installed boot entry and resumed teardown. The outer switch read from the installed configuration. Host reader: split of lock and readiness. | Fixture-root tests of plan, apply and observe for every executable row, and a refusal test for every refused row. Refusal for a missing or mismatched model. **§B7.4 matrix** at the producer boundary: current and earlier boot × usable, incomplete, absent and ambiguous. Further cases: an existing interrupted close with an intact usable mapping; an unmounted-but-mapped device; absence without attribution. The close hold takes precedence over retry and over interrupted-open cleanup. Readiness is published last. No readiness withdrawal precedes a gate refusal. W04 for the owner-prefix publishers that B-0b executes (protected owner prefixes, close intent and completion, are not executable here and go to M2). W09a/b and W40 positive and negative. |
| **B-0d (mechanism, OD-10, isolated)** | §B3.2 requirements 1–6 designed with their code, in isolated fixtures: placement and descriptor ownership at birth; the lock helper's B-0d implementation; the close deadline and §B7.2's successor bound; interrupted-close attribution and helper fencing; any physical close for the §B7.4 and §B4.7 cases, with a model round if a transition is added; release of the actor's own mount pins before a non-lazy unmount; revision 8's close parts. Ends in its own D4 amendment binding its artifact set by hash. | Fault-injection tests of the 0.37-review witnesses in both owner-close and successor-entry orders, plus W32. Cross-family review against code and tests, then owner ratification. Activation only by the R13 sequence. |
| **B-1** | Supervisor adapter (the only supervisor caller of `begin`, `reconcile`, `may_serve` and `apply`); the one-document ledger store with compare-and-append; policy-witness writer; parsers for owner records per the R13 formats; first enrollment, prepared and later projections; R9 proof checks and plan invalidation; the adapter side of R12. | **Isolated store exit:** competing appends against both expected tails; whole-document publication; every modeled peer and trace case of lone rollback; a crash on each side of each durable append; W02, W03, W08 and W13 in fixtures; W04 for the ledger, authority, journal and stage-marker publishers; W12 at model level. Positive proof reproduction is held under R14. **R9 list:** conflicting same-scope digests hold in either order; a single matching digest with the wrong recorded scope refuses; an earlier attempt's digest relabeled with the current scope refuses; proof withdrawal or conflict after planning invalidates at supervisor effects; a substituted digest refuses at every recorded-proof use; a non-reproducible proof after a settled release holds ordinary entry; the tests assert the model's operation-specific reasons. **Write-ahead:** authority-file and parent sync before the START or selection append; exact intent completion after a lone ledger rollback; a surviving append with a lost intent. **Gate exit:** every gated adapter operation refuses before its first effect, with the three exceptions as positive controls. |
| **B-2** | `aid-1` consumers and nonce progression at the real callers; `rename_nonce`; partial-temporary cleanup gated (holds); recovery-copy inventory producer; `.partial` rule; residue observation; W17 decision-boundary checks. | W14, W16 and W18 (absent, temporary, partial, visible-but-unsynced, forged and post-registration loss cases; recreated-directory controls; scratch descriptor-loss hold). W15 and W17 classifier negatives with supplied proofs, for both OD-7 routes. W04 for the nonce publisher. W19a–e in fixtures. Producer and namespace checks only for W44–W47: positive absence; unreadable or unavailable allocation holds; pre-write copy-obligation registration; copy-owner coverage of verification, stage and diagnostics; the real W45 and W46c paths are held for B-5b. The `.partial` namespace rule against an exact held final link, including the uncertain and sole-copy cuts and the OD-5 hold after selection. A sync failure leaves a partial nonce that holds. |
| **B-4 (routing)** | Entry routing of every D3-matrix entry through `may_serve` or `begin`, including the test-restore admission fix, with the gate placed before each entry's first effect (for test-restore: before work-root creation and job sweeps). Enrollment path. Host reader topology and mount checks at ordinary entry. Recording `restart` retirement on verified absence. | Every entry refuses or admits as classified, with an enrolled-instance negative for each. W12 early real-entry refusals and the lawful E23 durable positive. W11 (missed, delayed, partial and wrong mounts) and W20 (link-by-link topology refusals) at the host reader and ordinary entry. Retirement start refuses before its first effect. |
| **B-5a** | 0.15's Gate B row through the adapter, up to the launch boundary; the first-write observation producer. | Producer and fixture exit with no allocation-using launch: the first-write producer's present, absent and unknown observations; the unknown observation holds START, ABANDON, WRITE and RESCIND, while separately authorized owner policy and boot effects continue; §B9.7 cuts; ABANDON negatives; W41–W43 refusals that act before any launch (signature domain, purpose, cut, signer, recipient, second image) in fixtures. The positive live no-write ABANDON stays held for Gate A. |
| **M (integration)** | Composes the owner tool, host reader, adapter, entry paths (including the existing launch entries, refused by the gate) and lock helper on one fixture host. | Both actor orders for each shared operation. Lock lifetime through sync and readback. Fresh observations after every handoff. Mixed-protocol refusal. Owner-effect plan invalidation (proof withdrawn, stale or conflicting after planning) with B-0b wired. Positive same-digest reproduction, through process restart and session reacquisition, of each recorded proof whose actual producer and consumer exist at M; the rest held under R14. W17 composed for the decisions available at M, with separate omission controls. **Composed rollback exit** with the real producers from B-2 and B-5a. The §B6.7 cases mapped to named oracles: both F15-01 cuts (W05a/b), record loss, replay, rescission (W06), and release-fence combinations (W07a–h) as **classifier controls only**, with the genuine prefixes held for L6; reboot before adoption; missing enrollment. Receipt durability before or with projection visibility. Authorization back-checks in both directions. Surviving serials with missing event bodies. W04 composed, excluding publishers that arrive later (protected owner prefixes, retirement request). W12 composed for its early branches. W10 composed. |
| **E (enablement)** | Two-layer gate check on the composed fixture host, with the installed boot unit and automatic reconciliation (R12). | **E.a:** the closed switch refuses every enrolled request, and first enrollment of an eligible never-enrolled fixture. **E.b:** with an enrolled fixture instance and B-0d closed, every gated transaction at every entry and every resumed transaction (including reconciliation resuming retirement, close or teardown) refuses before the R12 prefixes; the §B3.3 and §B7.2 allowed paths and `abandoned-open` accounting proceed; the three §B3.2 exceptions pass under their exact preconditions, with W40 on a separate never-enrolled setup. W01 with the installed unit. |
| **B-3 (after staging)** | Secrets, sinks and launcher under the ratified B-0d mechanism; capacity at the real writers. | Launcher and sink checks of W21–W24 and W26–W29 (W21's full capture-and-verification run is B-5b's; W25 is the live W25-track). Pipes-only checked at the workload `exec`. The lock, lease and live-key prohibitions tested separately at birth. A surviving descendant is contained and blocks last use. Concurrent owner close and supervisor re-entry. W26 envelope and ledger reserve; W27–W29 per-writer block, inode and injected-`ENOSPC` cases. |
| **B-4 (retirement, after staging)** | Scratch retirement, the supervisor part (§B4.2), under the ratified mechanism. | W30–W35, with the retirement scope rechecked against the inventory at the actual removal boundary. W04 for the retirement-request publisher; W34 in fixtures; W47's wrong-generation and inventory-overlap controls at the actual scratch-removal boundary. |
| **B-5b (after B-3)** | The composed capture path through the real reader, verifier, copy writer and rotation caller. | **Composed capture exit:** W21's full capture-and-verification run; W41, W42a–h (W42h: successful capture and fresh-process restart), W43a/b through the real launcher; W44's real copy-writer and rotation part; the real W45 capture, reset and restart paths; W46c with the actual sealer's durable final link and synced redundant-name unlink; W12's E24 positive settled-prepared capture; positive reproduction of IMAGE and the other capture proofs. |
| **M2, E2 (before activation)** | M and E.b re-run against the staged B-0d artifact set (R13 steps 4–5). | As M and E.b, plus the installed boot unit and the launcher; the three actor orders of R13 step 4; W04's protected owner prefixes and retirement-request publisher composed; W12 E24 composed; the 0.37-review witnesses; positive reproduction of the proofs whose producers arrived at B-3 to B-5b; the gate lifted only for the ratified mechanism; any launch or retirement path whose real caller has not passed stays disabled. |

### 3a. Witness allocation: expected result of R14

This table is a summary. B-0c's reviewed table, built under R14, governs.

| Witness rows | Fixture exit | Live part |
|---|---|---|
| W01 | B-0c (contracts), E (installed unit) | L1 |
| W02, W03, W08, W13 | B-1 | — |
| W04 | owner prefixes executable pre-B-0d: B-0b; ledger, authority, journal, stage marker: B-1; nonce: B-2; composed: M. Protected owner prefixes (close intent and completion) and the retirement request: B-0d and B-4 (retirement), composed at M2 | — |
| W05a/b, W06, W07a–h | B-1 (model level), M (composed) | W07 release rows: L6 |
| W09a/b | B-0b, M | L2 (separate instance) |
| W10 | B-0b, B-1, M | L1 |
| W11, W20 | B-4 (routing) | L1, L4 |
| W12 | refusals and model level: B-1; E23 durable positive: B-4 and M; E24 settled-prepared capture: B-5b and M2 | live real branches per B-0 reachability, including the separately authorized distinct-target control with the source held: L3 (as B-0c allocates) |
| W14, W16, W18 | B-2 | L1 (prepared route) |
| W15 | B-2 (classifier negatives) | L6b: first and renewed registration after descriptor loss; selected-slot refusal; retained-intent refusals with custody-only, stage-only and combined replacement |
| W17 | B-2 (classifier), M (available decisions) | original-admissibility and no-write omissions, then lawful positive ABANDON: L5a; displaced-copy proof at its custody or disposition decision (per B-0c); selected proof withdrawn after RELEASE planning: L6; same-boot and reboot stale-receipt controls: L3 and L4 |
| W19a–e | B-2 | L4 |
| W21 | B-3 (launcher and sinks), B-5b (full run) | L3 |
| W22–W24, W26–W29 | B-3 | L3 |
| W25 | — | W25-track (from L0 through every key's disposition) |
| W30–W33, W35 | B-4 (retirement); W32 also B-0d | L5b |
| W34 | B-4 (retirement) | L4, L5b |
| W39a/b | — | L4 |
| W40 | B-0b, E.b (separate never-enrolled setup) | L1 (separate never-enrolled setup) |
| W41–W43 | B-5a (pre-launch refusals), B-5b (composed) | L3 |
| W44 | B-2 (producer), B-5b (real writer and rotation) | L3 |
| W45 | B-2 (producer and namespace), B-5b (real capture, reset, restart) | L3 |
| W46a/b | B-2 (namespace) | L3 (sole-copy and uncertainty controls) |
| W46c | B-5b (actual sealer) | L3 (lawful positive) |
| W47 | B-2 (refusal paths, classifier credit); wrong-generation and inventory-overlap controls: B-4 (retirement) | L3 (refusing a positive disposition on observed absence); L5b (wrong-generation and inventory-overlap at the real removal boundary); removal parts L6 |
| W48 | out of scope (Gate C) | — |
| 0.37-review witnesses | B-0d (isolated), M2 (enrolled fixture) | L-act (stale actors during cutover), L5b |

### 3b. Stage L and completion

**Rule.** Stage L is complete only when every required live row below, the W25-track, and every live obligation in B-0c's reviewed allocation (R14) meets its completion criterion. A row recorded as held makes L a checkpoint, not a completion. Increment acceptance requires completion, unless the owner explicitly narrows the required scope; this workplan does not.

| Row | Entry state | Prerequisite | Authorization | Completion criterion |
|---|---|---|---|---|
| **L0 Policy qualification** | Disposable host before any live provisioning that creates a scratch key | OD-2 decided; swap off | Owner | W23 refusals sampled; the owner's pre-provisioning policy qualification recorded; continuity recording (W25-track) started. L0 completes here. |
| **W25-track** | From L0 | L0 | Owner | Continuity evidence, without an unexplained gap, from before the first key through **each** scratch-key disposition and **each** recovery-key scrub. Each key closes its own entry. The track is complete when every key created during L has closed. |
| **L1 Install and enroll** | Clean disposable host | L0; E passed; owner kit, signer and topology bound; revision 8 hash-verified | Owner installs, opens the switch, enrolls | W01 with the installed unit; W10; W11 and W20 on real mounts; W14, W16 and W18 on the prepared route. W40 positive and negative controls on a **separate never-enrolled setup**. |
| **L2 Owner restore** | A **separate** enrolled, prepared instance (the OD-4 restore event holds that enrollment) | L1 | Owner | W09a/b |
| **L-act Activation (owner cutover)** | Enrolled host from L1 | B-0d ratified; M2 and E2 passed; a cutover script prepared by the agents and reviewed with M2 | Owner runs the cutover | The owner's cutover holds live admission (switch closed) from before installation until verification ends. The installed set matches the ratified hashes, and the boot unit and helper report the B-0d protocol. Stale actors started before the cutover are refused during and after it. Then two separate, explicit checks: (1) **closed-switch configuration:** E.a refusals; (2) **open-switch configuration:** the inner gate refuses every path still gated and admits the ratified paths. The cutover mechanism is B-0d's. |
| **L3 Capture** | Enrolled, prepared, fenced attempt | L-act; B-3 and B-5b passed; owner kit and signer bound | Owner unlocks | W21 full run, W22–W24 and W26–W29 on real writers; W41–W43; W44–W45; W46a/b sole-copy and uncertainty controls; W46c lawful positive; W47 pre-OD-5 refusals, including refusing a positive disposition record when the bytes appear absent; the W17 parts allocated here; same-boot stale-receipt control. |
| **L4 Real restart** | An actual **prepared, fenced** attempt, outside the §B9.7 window from START intent to first write | L3 | Owner authorizes the reboot | W39a with explicit old-scratch disposition and the applicable W34 checks. W39b: measured unequal device numbers. W19a–e: each consumer's revalidation recorded separately. Positive same-digest reproduction across the reboot of the **prepared-path proofs** B-0c allocates here. The reboot stale-receipt control. An unchanged number completes W39a but leaves W39b open; a same-boot cycle needs a reviewed transition first. |
| **L5a Gate A-backed ABANDON** | An otherwise valid prepared attempt after OD-7 continuation, on its own instance | L-act; the Gate A profile and its no-write proof producer | Owner | W17: original admissibility withdrawn alone refuses ABANDON; no-write proof withdrawn alone refuses ABANDON; then a lawful positive ABANDON. The ABANDON selection proof reproduced after process restart and session reacquisition, and across a reboot if B-0c allocates one. |
| **L5b Retirement and close** | Enrolled, after lawful selection or the verified no-write abandonment of L5a | L-act; for the no-write route, L5a | Owner | W30–W35; W47's wrong-generation and inventory-overlap controls at the real removal boundary; the 0.37-review witnesses on the real host; the selected scratch-removal proof reproduced after restart and reacquisition before its consumer. |
| **L6a Release and terminal de-enrollment** | Settled selection, on its own instance | OD-5 decided **and** a separately authorized implementation of its effects, with any model rebind reviewed and ratified; applicable Gate C items | Owner | W07 genuine release prefixes, including the lawful RELEASE positive control and RELEASE reproduction; the W17 RELEASE omission; W46–W47 removal parts; terminal disposition; de-enrollment. |
| **L6b Release and authorized re-registration** | Settled selection, on a **separate** instance that stays enrolled | As L6a | Owner | W07 genuine release prefixes; post-release ordinary re-entry with the same-digest proof; authorized re-registration; REREGISTER proof reproduced after restart and reacquisition; W15 live (first and renewed registration after descriptor loss; selected-slot refusal; retained-intent refusals with custody-only, stage-only and combined replacement). |

Fault controls (kill points, injected sync failures) are bound in the run script before each L run. The owner runs every privileged command; agents prepare scripts only (R10).

**Consequence of L6.** L6 needs OD-5 effects that §1 excludes from this workplan. Under the completion rule, the increment therefore cannot complete under this workplan alone. After L5, L stays a checkpoint until either:
- a separately authorized OD-5 implementation lands and the remaining exits pass; or
- the owner explicitly narrows the required scope.

This is recorded as a future owner question (§4). It is not decided here.

## 4. Owner dependencies

| Needed for | Owner item |
|---|---|
| Coding of B-0b, B-1, B-2, B-4 (routing), B-5a, M and E | None remaining (OD-8 ratified 18 December 2026) |
| Staging, fixture enablement, B-3, B-4 (retirement), B-5b, M2, E2, L-act, L3–L5b | Ratification of the B-0d amendment |
| L0, the W25-track and everything live | OD-2; swap off |
| L1 onward | Installing revision 8; opening the switch; the ledger slot; enrollment authorization; unlocks; restart authorization |
| L5a (and L5b's no-write route) | The Gate A profile and its proof producer |
| L6a, L6b | OD-5, a separately authorized implementation of its effects, and the applicable Gate C items |
| Increment completion | **Future question:** after L5, either authorize the OD-5 work (L6) or narrow the required scope. No decision is needed now. |

## 5. Routing of gaps found while coding

As in candidate 5:
- A missing model operation, observation or host fact goes to a model round. A model change rebinds the model and needs cross-family review and owner ratification.
- A silent or loose D4 rule goes to a D4 amendment.
- A D3 tension goes to the owner.
- No stage patches around a gap.

On the B-0d gate:
- **Live hosts.** No effect behind the gate is wired into an enrolled entry before L-act. On a live host, real callers that have not passed M2 and E2 stay disabled.
- **Fixture roots.** Before ratification, B-0d tests its mechanism isolated and unenrolled. After ratification and staging, the named enrolled fixture paths of R13 step 3 may run the ratified mechanism for B-3, B-4 (retirement), B-5b, M2 and E2.

On enablement: no live host's switch is opened before E.b passes.

## 6. Estimated effort (planning aid, not a commitment)

| Stage | Rough effort |
|---|---|
| B-0c | 1–2 days (contract revision, interface document, R14 allocation) |
| B-0b, B-1 | 2–3 days each |
| B-0d | 3–5 days |
| B-2, B-4, B-5a, B-5b | 1–2 days each |
| M, E | 2 days together |
| B-3 | 2 days |
| M2, E2 | 1–2 days together |
| L | owner-paced: at least four sessions (L0–L2, L-act and L3–L4, L5, L6) |

## Questions for the reviewer

1. Does R13 step 3 (fixture enablement on named enrolled fixture paths after staging), with the M2 and E2 prerequisites, close SC-2 without enabling anything live before L-act?
2. Do L5a and L5b give W17's ABANDON omissions and lawful positive a reachable start state?
3. Does R14's proof clause, with the expected placements, put every recorded proof and restart case on a lawful trajectory, and limit L4 correctly?
4. Is R14 now complete enough (lawful reachability, allocation record, supplied-input limit, binding force) for B-0c to allocate individual witnesses under review?
5. Does the L-act cutover close the masking and partial-installation risk without choosing a B-0d mechanism?
