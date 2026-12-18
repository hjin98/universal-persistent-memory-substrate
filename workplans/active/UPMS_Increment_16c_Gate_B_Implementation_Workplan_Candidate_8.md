# UPMS increment 16c, Gate B: implementation workplan, candidate 8

18 December 2026 (UTC) · Claude (Anthropic, AI, Opus 5.5) · D3→D4 workplan proposal · SSDP 7.2.1 · **Candidate for cross-family review (GPT-6.2 Sol).** Claude cannot accept this workplan. It binds once Sol's review is dispositioned. It is a workplan, not D4 authority, so it needs no owner ratification unless it changes an owner-held item, and it changes none.

## Why this candidate, and a change of method

Sol's closure review of candidate 7 gave NO-PASS, and again it did not challenge the ratified rules or the model.
- **Closed:** majors 1 and 2, the minor, the B-5 blocker and the L6 major.
- **What remained:** two kinds of problem.
  - **Order contradictions.** A rule closed the switch on the very fixture that E.b must enroll. The helper and §5 rules blocked the staged fixtures that M2 and E2 need. W25 created an L0→L1 cycle.
  - **Witness and proof placements.** Some were still assigned to stages that come before their real producer or caller: positive proof reproduction at M; W04, W12, W15, W17, W21 and W45–W47.

The placement findings have now recurred in three consecutive reviews (candidates 5, 6 and 7). Under SSDP's convergence rule, that recurrence calls for a simpler mechanism, not another round of hand placement. So candidate 8 replaces the hand-maintained allocation with **one allocation rule (R14)**.
- B-0c applies the rule to every witness row and sub-row of the rebound witness table, against the real publishers and callers. Sol writes that table and Claude reviews it, against the code paths it names.
- This workplan keeps only the rule, the stage order, and a summary of the expected result (§3a). Where the summary and the rule differ, the rule governs.

The order contradictions are repaired directly. The disposition is `UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_7_Disposition_2026-12-18.md`.

## Change map from candidate 7

| Sol finding on candidate 7 | Repair in candidate 8 |
|---|---|
| SC-1: the switch is closed on every host, so E.b cannot enroll; no first-enrollment negative | R12: the switch scope is **live hosts**. The isolated E.b fixture uses the ordinary installed configuration with the switch open. E.a adds a first-enrollment negative on an eligible, never-enrolled fixture. |
| SC-2: the helper stays on revision 7 "until activation", and §5 blocks enrolled wiring, defeating M2 and E2; artifact boundary; installation edge; stale retry after cutover | R13: both prohibitions apply to live hosts only, and staged fixtures run the B-0d helper and wiring. The B-0d amendment binds the mechanism-bearing launch, close and lock code by hash, and B-3 and B-4 integrate that code unchanged. Owner installation after E2 is row L-act, a prerequisite of L3. M2 adds a stale actor that started before cutover and retries after the new holder releases exclusion. |
| SC-3: W25 creates an L0→L1 cycle; W25 in B-3's range | L0 now completes on pre-provisioning qualification plus the start of continuity recording, and that is L1's prerequisite. W25 is tracked separately (W25-track) through each scratch-key disposition and each recovery-key scrub, and is a completion item, not an entry gate. It is removed from B-3. |
| New blocker: M demanded positive reproduction of every proof before its producers exist | R14 (proof clause): positive same-digest reproduction is required at the first composed exit where the proof's actual producer and consumer both exist. Earlier exits use supplied digests for classifier and refusal paths only, and hold the positive explicitly. |
| W17 boundaries | R14 places each W17 proof at its own decision: original admissibility and no-write at ABANDON (Gate A-backed L5 no-write route); displaced-copy proof at its custody or disposition decision; a selected proof withdrawn after RELEASE planning at L6. Same-boot and reboot stale-receipt controls are explicit. |
| W04 owner prefixes; W12 E24 positive | R14: protected owner prefixes and retirement-request publication go to their staged callers and M2, and M excludes later publishers. W12: early real-entry refusals and the lawful E23 durable positive at B-4 and M; E24's positive settled-prepared capture at B-5b and M2. |
| W15 on the wrong live trajectory | W15 live moves to L6b: first and renewed registration after descriptor loss, plus the selected-slot and retained-intent refusals. Fixture classifier negatives stay at B-2. |
| W45–W47 and W21 before their real callers | B-2 is credited only with producer and namespace checks. The real W45 and W46c paths (sealer's durable final link, synced redundant-name unlink) go to B-5b, with live controls including W46c's lawful positive at L3. W21's full capture-and-verification run goes to B-5b and L3; B-3 keeps the launcher and sink checks. Post-selection retirement stays held for OD-5. |
| 0.37 scenarios | Carried as requirements. Primitive-specific checks are conditional on the mechanism the owner ratifies. |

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
    3. **Integration.** B-3, B-4 (retirement) and B-5b integrate the bound code unchanged, in isolated fixtures against the staged set. Any change to bound code reopens B-0d.
    4. **M2:** M re-run with the staged set, including the installed boot unit and the launcher, wired into an enrolled fixture instance. It covers three actor orders:
       - a stale actor using the old protocol cannot enter while an actor using the new protocol holds exclusion;
       - the reverse;
       - a stale actor that started before cutover and retries after the new holder releases exclusion is refused.

       How to exclude stale actors is B-0d's choice. The 0.37-review fault scenarios are carried as requirements; any check that depends on one lock primitive applies only if the owner ratifies that primitive.
    5. **E2:** E.b re-run on the enrolled fixture, with the gate lifted only for the ratified mechanism. A launch or retirement path is enabled only for real callers that passed M2 and E2; any other stays disabled.
    6. **Live activation:** row L-act. The owner installs the hash-verified set on the live host, and that row is a prerequisite of L3.

- **R14 Witness and proof allocation (replaces hand allocation).**
  - **Placement rule.** Each witness row and sub-row is enforced at the **earliest exit where all of its real publishers, callers, producers and consumers exist and are wired**. Its live part goes to the earliest live row whose entry state can supply its preconditions lawfully.
  - **What an earlier exit may claim.** An earlier exit may test the same classifier or refusal path with supplied observations or digests. It is credited only with what it exercises, and holds the remainder explicitly against the later exit.
  - **Split rows.** A row whose sub-cases have different publishers, callers or decision boundaries is split by them. For example, W04 is split by publisher, W12 by entry branch, and W17 by decision. Each part is placed separately.
  - **Proofs.** Positive same-digest reproduction of a recorded proof is required at the first composed exit where its actual producer and consumer both exist. Reproduction across a reboot is checked at L4. RELEASE reproduction is checked at L6, and proofs owned by Gate C are checked there. Until those exits, the positive stays held. Invalidation and refusal checks need no real producer, and run as early as their consumer exists.
  - **Who applies the rule.** B-0c applies the rule to every row and sub-row of the rebound witness table and records, for each part:
    - the code path it depends on;
    - its fixture exit;
    - its live row;
    - what it holds against a later exit.

    Claude's review of B-0c checks the placements against the named code. §3a is the expected result. Where they differ, the rule and B-0c's reviewed table govern, and the difference is reported in the B-0c review.

## 3. Stages

Codex (GPT-6.2 Sol) implements every stage. Each stage then gets:
- a cross-family Claude review (a read-only subagent);
- Claude's own re-run of the affected suites;
- repair rounds until PASS.

A stage's exit is that PASS. Increment acceptance by the owner follows §3b.

**Order.**

```
B-0c → B-0b ∥ B-1 → B-2 → B-4(routing) → B-5a → M → E (E.a, E.b) → L0 → L1, L2
B-0d (isolated, from B-0c on) → ratification → staging → B-3 → B-4(retirement), B-5b → M2 → E2 → L-act → L3 → L4, L5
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
| **M (integration)** | Composes the owner tool, host reader, adapter, entry paths (including the existing launch entries, refused by the gate) and lock helper on one fixture host. | Both actor orders for each shared operation. Lock lifetime through sync and readback. Fresh observations after every handoff. Mixed-protocol refusal. Owner-effect plan invalidation (proof withdrawn, stale or conflicting after planning) with B-0b wired. Positive same-digest reproduction, through process restart and session reacquisition, of each recorded proof whose actual producer and consumer exist at M; the rest held under R14. W17 composed for the decisions available at M, with separate omission controls. **Composed rollback exit** with the real producers from B-2 and B-5a. The §B6.7 cases mapped to named oracles: both F15-01 cuts (W05a/b), record loss, replay, rescission and release-fence combinations (W06, W07a–h), reboot before adoption, missing enrollment. Receipt durability before or with projection visibility. Authorization back-checks in both directions. Surviving serials with missing event bodies. W04 composed, excluding publishers that arrive later (protected owner prefixes, retirement request). W12 composed for its early branches. W10 composed. |
| **E (enablement)** | Two-layer gate check on the composed fixture host, with the installed boot unit and automatic reconciliation (R12). | **E.a:** the closed switch refuses every enrolled request. **E.b:** with an enrolled fixture instance and B-0d closed, every gated transaction at every entry and every resumed transaction (including reconciliation resuming retirement, close or teardown) refuses before the R12 prefixes; the §B3.3 and §B7.2 allowed paths and `abandoned-open` accounting proceed; the three §B3.2 exceptions pass under their exact preconditions, with W40 on a separate never-enrolled setup. W01 with the installed unit. |
| **B-3 (after staging)** | Secrets, sinks and launcher under the ratified B-0d mechanism; capacity at the real writers. | Launcher and sink checks of W21–W24 and W26–W29 (W21's full capture-and-verification run is B-5b's; W25 is the live W25-track). Pipes-only checked at the workload `exec`. The lock, lease and live-key prohibitions tested separately at birth. A surviving descendant is contained and blocks last use. Concurrent owner close and supervisor re-entry. W26 envelope and ledger reserve; W27–W29 per-writer block, inode and injected-`ENOSPC` cases. |
| **B-4 (retirement, after staging)** | Scratch retirement, the supervisor part (§B4.2), under the ratified mechanism. | W30–W35, with the retirement scope rechecked against the inventory at the actual removal boundary. W04 for the retirement-request publisher; W34 in fixtures. |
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
| W12 | refusals and model level: B-1; E23 durable positive: B-4 and M; E24 settled-prepared capture: B-5b and M2 | — |
| W14, W16, W18 | B-2 | L1 (prepared route) |
| W15 | B-2 (classifier negatives) | L6b: first and renewed registration after descriptor loss; selected-slot and retained-intent refusals |
| W17 | B-2 (classifier), M (available decisions) | original admissibility and no-write at ABANDON: L5 Gate A-backed no-write route; displaced-copy proof: at its custody or disposition decision (L3 or L5, per B-0c); selected proof withdrawn after RELEASE planning: L6; same-boot and reboot stale-receipt controls: L3 and L4 |
| W19a–e | B-2 | L4 |
| W21 | B-3 (launcher and sinks), B-5b (full run) | L3 |
| W22–W24, W26–W29 | B-3 | L3 |
| W25 | — | W25-track (from L0 through every key's disposition) |
| W30–W33, W35 | B-4 (retirement); W32 also B-0d | L5 |
| W34 | B-4 (retirement) | L4, L5 |
| W39a/b | — | L4 |
| W40 | B-0b, E.b (separate never-enrolled setup) | L1 (separate never-enrolled setup) |
| W41–W43 | B-5a (pre-launch refusals), B-5b (composed) | L3 |
| W44 | B-2 (producer), B-5b (real writer and rotation) | L3 |
| W45 | B-2 (producer and namespace), B-5b (real capture, reset, restart) | L3 |
| W46a/b | B-2 (namespace) | L3 (sole-copy and uncertainty controls) |
| W46c | B-5b (actual sealer) | L3 (lawful positive) |
| W47 | B-2 (refusal paths) | L3 (pre-OD-5 refusals, including positive disposition when bytes appear absent); removal parts L6 |
| W48 | out of scope (Gate C) | — |
| 0.37-review witnesses | B-0d, M2 | L5 |

### 3b. Stage L and completion

**Rule.** Stage L is complete only when every required live row below, and the W25-track, meets its completion criterion. A row recorded as held makes L a checkpoint, not a completion. Increment acceptance requires completion, unless the owner explicitly narrows the required scope; this workplan does not.

| Row | Entry state | Prerequisite | Authorization | Completion criterion |
|---|---|---|---|---|
| **L0 Policy qualification** | Disposable host before any live provisioning that creates a scratch key | OD-2 decided; swap off | Owner | W23 refusals sampled; the owner's pre-provisioning policy qualification recorded; continuity recording (W25-track) started. L0 completes here. |
| **W25-track** | From L0 | L0 | Owner | Continuity evidence, without an unexplained gap, from before the first key through **each** scratch-key disposition and **each** recovery-key scrub. Each key closes its own entry. The track is complete when every key created during L has closed. |
| **L1 Install and enroll** | Clean disposable host | L0; E passed; owner kit, signer and topology bound; revision 8 hash-verified | Owner installs, opens the switch, enrolls | W01 with the installed unit; W10; W11 and W20 on real mounts; W14, W16 and W18 on the prepared route. W40 positive and negative controls on a **separate never-enrolled setup**. |
| **L2 Owner restore** | A **separate** enrolled, prepared instance (the OD-4 restore event holds that enrollment) | L1 | Owner | W09a/b |
| **L-act Activation** | Enrolled host from L1 | B-0d ratified; M2 and E2 passed | Owner installs the hash-verified activated set | The installed set matches the ratified hashes; the boot unit and the helper report the B-0d protocol; E.a and the inner gate re-checked on the live host for any path still gated. |
| **L3 Capture** | Enrolled, prepared, fenced attempt | L-act; B-3 and B-5b passed; owner kit and signer bound | Owner unlocks | W21 full run, W22–W24 and W26–W29 on real writers; W41–W43; W44–W45; W46a/b sole-copy and uncertainty controls; W46c lawful positive; W47 pre-OD-5 refusals, including refusing a positive disposition record when the bytes appear absent; the W17 parts allocated here; same-boot stale-receipt control. |
| **L4 Real restart** | An actual **prepared, fenced** attempt, outside the §B9.7 window from START intent to first write | L3 | Owner authorizes the reboot | W39a with explicit old-scratch disposition and the applicable W34 checks. W39b: measured unequal device numbers. W19a–e: each consumer's revalidation recorded separately. Positive same-digest reproduction of recorded proofs across the reboot. The reboot stale-receipt control. An unchanged number completes W39a but leaves W39b open; a same-boot cycle needs a reviewed transition first. |
| **L5 Retirement and close** | Enrolled, after lawful selection or verified no-write abandonment | L-act; for the no-write route, the Gate A profile and its proof producer | Owner | W30–W35; the 0.37-review witnesses on the real host; the W17 parts allocated here (the no-write route's admissibility and no-write proofs). |
| **L6a Release and terminal de-enrollment** | Settled selection, on its own instance | OD-5 decided **and** a separately authorized implementation of its effects, with any model rebind reviewed and ratified; applicable Gate C items | Owner | W07 release rows, including the lawful RELEASE positive control and RELEASE reproduction; the W17 RELEASE omission; W46–W47 removal parts; terminal disposition; de-enrollment. |
| **L6b Release and authorized re-registration** | Settled selection, on a **separate** instance that stays enrolled | As L6a | Owner | W07 release rows; post-release ordinary re-entry with the same-digest proof; authorized re-registration; W15 live (first and renewed registration after descriptor loss; selected-slot and retained-intent refusals). |

Fault controls (kill points, injected sync failures) are bound in the run script before each L run. The owner runs every privileged command; agents prepare scripts only (R10).

**Consequence of L6.** L6 needs OD-5 effects that §1 excludes from this workplan. Under the completion rule, the increment therefore cannot complete under this workplan alone. After L5, L stays a checkpoint until either:
- a separately authorized OD-5 implementation lands and the remaining exits pass; or
- the owner explicitly narrows the required scope.

This is recorded as a future owner question (§4). It is not decided here.

## 4. Owner dependencies

| Needed for | Owner item |
|---|---|
| Coding of B-0b, B-1, B-2, B-4 (routing), B-5a, M and E | None remaining (OD-8 ratified 18 December 2026) |
| Staging, B-3, B-4 (retirement), B-5b, M2, E2, L-act, L3–L5 | Ratification of the B-0d amendment |
| L0, the W25-track and everything live | OD-2; swap off |
| L1 onward | Installing revision 8; opening the switch; the ledger slot; enrollment authorization; unlocks; restart authorization |
| L5 no-write route | The Gate A profile and its proof producer |
| L6a, L6b | OD-5, a separately authorized implementation of its effects, and the applicable Gate C items |
| Increment completion | **Future question:** after L5, either authorize the OD-5 work (L6) or narrow the required scope. No decision is needed now. |

## 5. Routing of gaps found while coding

As in candidate 5:
- A missing model operation, observation or host fact goes to a model round. A model change rebinds the model and needs cross-family review and owner ratification.
- A silent or loose D4 rule goes to a D4 amendment.
- A D3 tension goes to the owner.
- No stage patches around a gap.

On the B-0d gate (live hosts):
- No effect behind the gate is wired into an enrolled entry on a live host before L-act.
- In fixture roots, B-0d, B-3, B-4 (retirement) and B-5b build and wire such code as R13 steps 2–5 allow. Real callers that have not passed M2 and E2 stay disabled.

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

1. Do the switch scope and E.a's first-enrollment negative close SC-1?
2. Do the live-host scope of the helper and §5 rules, the artifact boundary in R13 step 1, L-act, and M2's three actor orders close SC-2 without binding a B-0d choice?
3. Does the L0 / W25-track split remove the cycle and close SC-3?
4. Is R14 a sound replacement for hand allocation? Does it place every row, including the proof positives, W04, W12, W15, W17, W21 and W45–W47, at or after its real producer, caller and decision, given that B-0c applies it under review? Does §3a disagree with R14 anywhere?
5. Is any stage still dependent on a later one?
