# UPMS increment 16c, Gate B: implementation workplan, candidate 12 (stages up to B-0d)

18 December 2026 (UTC) · Claude (Anthropic, AI, Opus 5.5) · D3→D4 workplan proposal · SSDP 7.2.1 · **Candidate for cross-family review (GPT-6.2 Sol).** Claude cannot accept this workplan. It binds once Sol's review is dispositioned. It is a workplan, not D4 authority, so it needs no owner ratification unless it changes an owner-held item, and it changes none.

## Why this candidate

Sol's closure review of candidate 11 gave NO-PASS.

**Closed:**
- W10, `AUTHORIZE_REREGISTER` and W19d scope;
- the §7 carry-forward;
- R14's wording.

**Partly closed:** B-2 and B-4, E.b, and L2.

**What remains** is three precise points about the model's order of steps, and two majors:
- E23 stopped at activation, where round 11i's `may_serve` can admit ordinary entry.
- M claimed a real START positive, but START needs a verified IMAGE, which only the post-launch capture produces.
- The no-VM fallback still required the §B7.2 positive, whose genuine producer is the reboot route.
- E.b named no resumed-open negative.
- "Every setup" in L0 was ambiguous for real-key fixtures.

Each point was checked against round 11i (`may_serve`, the PREPARE, INVENTORY, READER, IMAGE and START planning code, and the prepared projection). Candidate 12 repairs exactly these. The disposition is `UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_11_Disposition_2026-12-18.md`.

## Change map from candidate 11

| Sol finding on candidate 11 | Repair in candidate 12 |
|---|---|
| Blocker 1: E23 stops where ordinary admission can be granted | Activation and its `FIRST` recheck are credited to W10. **E23 at M:** the actual upgrade CLI makes a lawful durable `PREPARE` append. The automatic prepared projections run through `settle_prepared`. Ordinary admission (`may_serve`) is verified held after the append and after settlement. **W12's settled-prepared positive at M, after B-5a:** with the first-write producer reporting positive absence, reconcile proceeds, ordinary admission stays held, and the supervised `INVENTORY` append is admitted. **Endpoint:** after `INVENTORY`, before `READER` authorization and any reader launch. |
| Blocker 2: real START positive depends on successor capture | M's real positives end at `INVENTORY`, the last reachable pre-launch effect. `READER`, `IMAGE` and `START` cases with supplied proofs earn classifier credit only. The genuine START witness goes to the successor, after qualified capture (§7 item 8). |
| Blocker 3: the no-VM branch still required the §B7.2 positive | A named reboot trajectory, **E.r**, carries both reboot-dependent positives: restart accounting on verified absence, and the §B7.2 projection of an exact owner disposition. The owner records the disposition before the readiness-absent projection check. Without the VM, both go to L4, and E.b's supplied-record control is limited to projection behavior given that record. |
| Major: no resumed-open negative | E.b start 2 adds an injected interrupted enrolled open with an identified incomplete mapping. The installed boot entry must hold (`unpublished_mapping_unverified`) before any close or retry effect. Credit is refusal given that observation. The genuine case goes to E.r if the VM can produce it, else to the successor. |
| Major: real-key fixtures and L0 | M and E fixture roots create no real scratch keys (fixture key material only, R10). The disposable reboot VM, and any fixture W40 setup that creates a real key, need owner authorization and an L0-equivalent policy qualification on that machine first. L0 stays before all live key creation. |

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
- Every stage after B-0d's ratification. Those stages are planned in a successor workplan, written with the B-0d amendment. §7 lists the obligations this workplan hands to it.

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
    - **E.b** runs on a fixture host enrolled through the real owner tool and enrollment path, with the switch opened in that host's installed configuration and B-0d closed. It uses the actual installed entry paths and adds no test-only bypass to any shipped entry. It has three separate starts:
      1. **Fresh entries.** On the genuinely enrolled instance, the inner gate alone refuses every gated transaction before its first effect.
      2. **Injected resumed prefixes.** A published retirement request, a durable close intent or a resumed teardown record is placed deliberately into the fixture's stores, because the closed gate prevents creating one genuinely. Then automatic reconciliation and the installed boot unit run. Each resumed transaction must refuse before the R12 prefixes. The same start includes an injected interrupted enrolled **open** with an identified incomplete mapping. The installed boot entry must hold (`unpublished_mapping_unverified`) before any close or retry effect. Under R14 these are credited only as refusal of a resumed transaction given such a record or observation. Genuine resumed-history witnesses go to the successor (§7), held until their producer exists.
      3. **Allowed positives without a reboot.**
         - The §B3.3 policy-safety paths.
         - Same-boot `abandoned-open` accounting.
         - The three §B3.2 exceptions under their exact preconditions, except restart accounting, which is on E.r. W40 runs on a separate never-enrolled setup.
         - A §B7.2 control limited to projection behavior given a supplied disposition record.
    - **E.r (reboot trajectory)** runs on a disposable fixture VM. It needs owner authorization and, before any real key is created on the VM, an L0-equivalent policy qualification. The steps:
      1. Enroll, prepare and fence an attempt (fenced pre-launch, through `INVENTORY`).
      2. The owner reboots the VM.
      3. Verify absence of the earlier-boot mappings; record `restart` accounting.
      4. The owner records the exact disposition of the unavailable, retired bound generation.
      5. Then the §B7.2 readiness-absent projection of that disposition runs.
      6. Where the VM can produce one, a genuine interrupted open with an incomplete mapping, held at boot.

      Without the VM, every E.r positive goes to the successor's L4.
  - **No live enrollment before E.b.** A live host's switch is opened only after E.b passes (row L1).
  - **No revision 7 prefixes.** Revision 8 carries none of them into a gated transaction. That rules out:
    - withdrawing readiness at boot before classification;
    - the teardown fallback's withdrawal and challenge publication before refusal.
  - **Still allowed,** under their exact preconditions:
    - the three §B3.2 exceptions;
    - the §B3.3 policy-safety record and incident paths;
    - §B7.2's projection of an exact durable owner disposition;
    - same-boot `abandoned-open` accounting on verified absence, which initiates no close.

- **R13 Interfaces, integration and isolation (SC-2).**
  - **Interfaces frozen by B-0c,** before any dependent coding:
    - the owner record formats (manifest lines, receipts, completion and disposition records, generation and restore serials, readiness marker);
    - the lock-helper interface;
    - the adapter API that B-2, B-4 and B-5 call.
  - **One lock helper.** Every actor (owner tool, host reader, supervisor, adapter, endpoint entries, launcher) takes the lifecycle, use and endpoint locks only through the one lock-helper module.
    - In this workplan the helper implements the existing revision 7 protocol on every host and fixture.
    - B-0d may change the helper's implementation, never its callers' obligations.
    - The lock kind, the creation primitive and the quiescence choice remain B-0d's.
  - **Isolation.** Overlapping stages are tested only in isolated fixtures until milestone M composes them. M includes the launch entry paths that exist before B-0d, which the gate refuses.
  - **B-0d's code stays out.** It runs only in isolated, unenrolled fixtures. It is never wired into an enrolled entry, fixture or live, under this workplan. Its staging, fixture enablement and activation are the successor's (§7).

- **R14 Witness and proof allocation.**
  - **Placement rule.** Each witness row and sub-row is enforced at the earliest exit that satisfies all of these:
    - all of its real publishers, callers, producers and consumers exist and are wired;
    - its lawful start state can be reached there (the gate, authority, prior durable records and fault setup it needs);
    - every predecessor exit it depends on has passed.

    Its live part goes to the earliest live row whose entry state supplies those conditions lawfully. Where that exit or row belongs to the successor workplan, B-0c records the part as **successor** with its conditions.
  - **Allocation record.** For each part, B-0c records:
    - the actual producer and consumer;
    - the lawful start state;
    - the required predecessor exits or authority;
    - its fixture exit and live row;
    - the held remainder.

    If no exit can supply the conditions, the record names the hold and who can resolve it.
  - **Supplied inputs.** An earlier exit may test a classifier or refusal path with supplied observations or digests. It earns classifier credit only. A real witness of withdrawal after planning needs a valid plan on the real path before the withdrawal. A refusal by an earlier gate cannot qualify a later guard.
  - **Split rows.** A row whose sub-cases have different publishers, callers, start states or decision boundaries is split by them. W04 is split by publisher, including readiness withdrawal and successor publications. W12 is split by entry branch, including its live branches. W17 is split by decision.
  - **Proofs, by actual consumer.** For each recorded proof, B-0c reads round 11i to find every later step that consumes it, and classifies each step one of two ways:
    - **It re-invokes the check.** The witness is positive same-digest reproduction at that step, after the restart or reacquisition cases that can precede it.
    - **It consumes the record, authorization or binding without re-invoking the check.** The witness binds that consumer: the exact record, digest or binding fields that consumer actually checks, accepted and refused, not a fresh reproduction. Repeating a check name for a new scope is not a reuse of the earlier proof.

    No witness claims a later use the model does not make. A proposal for a new proof-consuming edge goes to a model round, cross-family review and owner ratification. Placements on this workplan's exits are made here; the others are recorded as successor.
  - **Binding force.** Claude's review of B-0c checks every placement against the named code and states. Once reviewed, the B-0c allocation **binds stage exits and live completion**, including obligations that §3a omits, and including the successor's parts as obligations handed to it. §3a is only the expected result; where they differ, B-0c's reviewed table governs, and the difference is reported in the B-0c review.

## 3. Stages

Codex (GPT-6.2 Sol) implements every stage. Each stage then gets:
- a cross-family Claude review (a read-only subagent);
- Claude's own re-run of the affected suites;
- repair rounds until PASS.

A stage's exit is that PASS.

**Order.**

```
B-0c → B-0b ∥ B-1 → B-2 → B-4(routing) → B-5a → M → E (E.a, E.b) → L0 → L1, L2
B-0d (isolated, unenrolled, from B-0c on) → its D4 amendment and the successor workplan → cross-family review → owner ratification
W25-track starts at L0 and continues under the successor
```

**Enrolled fixtures in this workplan.**
- The only enrolled fixture is created at **M**, through B-0b's owner tool and B-4's enrollment path once both have passed their isolated exits.
- M and E use that fixture: M for the real enrolled witnesses reserved to it, and E for E.b.
- Exits before M (B-0b, B-1, B-2, B-4, B-5a) use isolated, unenrolled fixtures. Anything that needs enrollment earns classifier credit only there.
- **Keys.** M and E fixture roots create no real scratch keys: they use fixture key material only (R10). The E.r VM, and any fixture W40 setup that creates a real key, are owner-authorized machines that need an L0-equivalent policy qualification before their first real key.

**Stage table.**

| Stage | Builds | Exit evidence |
|---|---|---|
| **B-0c (text)** | (1) Revises B-0 D1–D6 against round 11i and 0.42. Every D1 row is assigned executable, refused-until-B-0d or deferred (with its owner item). Boot-close alternatives are removed. The D3 matrix gains a first-effect column per entry and per resumed transaction. The D4 witness table is rebound to round 11i, extended with the witnesses below, and allocated row by row and sub-row by sub-row under R14 (code path, fixture exit, live row, held remainder). (2) The R13 interface document. (3) Producer contracts: the tri-state first-write observation; recovery-copy presence with ledger-independent discovery; write-ahead intent publication; attestation binding to attempt and cut; canonical content identity and reproduction for every recorded proof a later admission must reproduce, explicitly including RELEASE, across reboot, process restart and session reacquisition; W17's proofs, each at its decision boundary (original admissibility and no-write at ABANDON; displaced-copy proof at custody or disposition; selected proof at RELEASE). | Sol writes; Claude reviews. All dependent coding waits for this exit. |
| **B-0b** | Owner tool revision 8, executable rows only. Model installed hash-pinned and loaded under isolated Python. Plan and validate each operation inside one exclusive acquisition through the lock helper. PROJECT_POLICY, AUTHORIZE_REREGISTER (refusal and classifier tests only; the real positive needs settled release and goes to L6b), witness-digest receipts, completion and disposition back-checks, serials. R11 interrupted-open handling, with no close. R12 inner gate at every tool entry, including the installed boot entry and resumed teardown. The outer switch read from the installed configuration. Host reader: split of lock and readiness. | Fixture-root tests of plan, apply and observe for every executable row, and a refusal test for every refused row. Refusal for a missing or mismatched model. **§B7.4 matrix** at the producer boundary: current and earlier boot × usable, incomplete, absent and ambiguous. Further cases: an existing interrupted close with an intact usable mapping; an unmounted-but-mapped device; absence without attribution. The close hold takes precedence over retry and over interrupted-open cleanup. Readiness is published last. No readiness withdrawal precedes a gate refusal. W04 for the owner-prefix publishers that B-0b executes (protected owner prefixes, close intent and completion, are not executable here and go to the successor workplan). W09a/b and W40 positive and negative. |
| **B-1** | Supervisor adapter (the only supervisor caller of `begin`, `reconcile`, `may_serve` and `apply`); the one-document ledger store with compare-and-append; policy-witness writer; parsers for owner records per the R13 formats; first enrollment, prepared and later projections; R9 proof checks and plan invalidation; the adapter side of R12. | **Isolated store exit:** competing appends against both expected tails; whole-document publication; every modeled peer and trace case of lone rollback; a crash on each side of each durable append; W02, W03, W08 and W13 in fixtures; W04 for the ledger, authority, journal and stage-marker publishers; W12 at model level. Positive proof reproduction is held under R14. **R9 list:** conflicting same-scope digests hold in either order; a single matching digest with the wrong recorded scope refuses; an earlier attempt's digest relabeled with the current scope refuses; proof withdrawal or conflict after planning invalidates at supervisor effects; a substituted digest refuses at every recorded-proof use; a non-reproducible proof after a settled release holds ordinary entry; the tests assert the model's operation-specific reasons. **Write-ahead:** authority-file and parent sync before the START or selection append; exact intent completion after a lone ledger rollback; a surviving append with a lost intent. **Gate exit:** every gated adapter operation refuses before its first effect, with the three exceptions as positive controls. |
| **B-2** | `aid-1` consumers and nonce progression at the real callers; `rename_nonce`; partial-temporary cleanup gated (holds); recovery-copy inventory producer; `.partial` rule; residue observation; W17 decision-boundary checks. | Isolated exit. W14, W16 and W18 at the real nonce callers in unenrolled fixtures, with prepared-route enrolled cases reserved for M (absent, temporary, partial, visible-but-unsynced, forged and post-registration loss cases; recreated-directory controls; scratch descriptor-loss hold). W15 and W17 classifier negatives with supplied proofs, for both OD-7 routes. W04 for the nonce publisher. W19 only for consumers already wired (W19a–c, e as B-0c confirms); supplied observations earn classifier credit; W19d's real verifier goes to the successor. Producer and namespace checks only for W44–W47: positive absence; unreadable or unavailable allocation holds; pre-write copy-obligation registration; copy-owner coverage of verification, stage and diagnostics; the real W45 and W46c paths are held for the successor workplan. The `.partial` namespace rule against an exact held final link, including the uncertain and sole-copy cuts and the OD-5 hold after selection. A sync failure leaves a partial nonce that holds. |
| **B-4 (routing)** | Entry routing of every D3-matrix entry through `may_serve` or `begin`, including the test-restore admission fix, with the gate placed before each entry's first effect (for test-restore: before work-root creation and job sweeps). Enrollment path. Host reader topology and mount checks at ordinary entry. Recording `restart` retirement on verified absence. | Isolated exit. Every entry refuses or admits as classified on unenrolled fixtures, with enrollment-dependent classifications at classifier credit. The enrolled-instance negative for each entry, and E23's durable positive, are reserved for M. W12 early real-entry refusals. W11 (missed, delayed, partial and wrong mounts) and W20 (link-by-link topology refusals) at the host reader and ordinary entry. Retirement start refuses before its first effect. |
| **B-5a** | 0.15's Gate B row through the adapter, up to the launch boundary; the first-write observation producer. | Producer and fixture exit with no allocation-using launch: the first-write producer's present, absent and unknown observations; the unknown observation holds START, ABANDON, WRITE and RESCIND, while separately authorized owner policy and boot effects continue; §B9.7 cuts; ABANDON negatives; W41–W43 refusals that act before any launch (signature domain, purpose, cut, signer, recipient, second image) in fixtures. The positive live no-write ABANDON stays held for Gate A. |
| **M (integration)** | Composes the owner tool, host reader, adapter, entry paths (including the existing launch entries, refused by the gate) and lock helper on one fixture host. | Both actor orders for each shared operation. Lock lifetime through sync and readback. Fresh observations after every handoff. Mixed-protocol refusal. Owner-effect plan invalidation (proof withdrawn, stale or conflicting after planning) with B-0b wired. Positive same-digest reproduction, through process restart and session reacquisition, of each recorded proof whose actual producer and consumer exist at M; the rest held under R14. W17 composed for the decisions available at M, with separate omission controls. **Composed rollback exit** with the real producers from B-2 and B-5a. The §B6.7 cases mapped to named oracles: both F15-01 cuts (W05a/b), record loss, replay, rescission (W06), and release-fence combinations (W07a–h) as **classifier controls only**, with the genuine prefixes held for L6; reboot before adoption; missing enrollment. Receipt durability before or with projection visibility. Authorization back-checks in both directions. Surviving serials with missing event bodies. **Real enrolled witnesses reserved to M:** prepared-route W14, W16 and W18; the enrolled-instance negative for each D3 entry; W10's activation and its `FIRST` recheck. **E23:** the actual upgrade CLI makes a lawful durable `PREPARE` append, the automatic prepared projections run through `settle_prepared`, and ordinary admission is verified held after each. **W12 settled-prepared positive (after B-5a):** with the first-write producer reporting positive absence, reconcile proceeds, ordinary admission stays held, and the supervised `INVENTORY` append is admitted. **Endpoint:** after `INVENTORY`, before `READER` authorization and any reader launch. `READER`, `IMAGE` and `START` with supplied proofs earn classifier credit only. W04 composed, excluding publishers that arrive later (protected owner prefixes, retirement request). W12 composed for its early branches. W10 composed. |
| **E (enablement)** | Two-layer gate check on the enrolled fixture from M, with the installed boot unit and automatic reconciliation (R12); the E.r reboot trajectory on a disposable VM where available. | **E.a:** the closed switch refuses every enrolled request, and first enrollment of an eligible never-enrolled fixture. **E.b:** fresh-entry refusals; injected resumed-prefix controls, including the resumed open (refusal credit only); allowed positives without a reboot, including W40 on a separate never-enrolled setup and the §B7.2 projection given a supplied record. **E.r:** restart accounting and the genuine §B7.2 positive after an owner reboot, or both held for L4. W01 with the installed unit. |
| **B-0d (mechanism, OD-10, isolated)** | §B3.2 requirements 1–6 designed with their code, in isolated, unenrolled fixtures: placement and descriptor ownership at birth; the lock helper's B-0d implementation; the close deadline and §B7.2's successor bound; interrupted-close attribution and helper fencing; any physical close for the §B7.4 and §B4.7 cases, with a model round if a transition is added; release of the actor's own mount pins before a non-lazy unmount; revision 8's close parts; and the cutover code needed to activate the mechanism. | Unenrolled mechanism and fault-injection controls: the 0.37-review witnesses in both owner-close and successor-entry orders as far as they run unenrolled; W32's unenrolled mechanism and fault parts. Ends in its own D4 amendment binding all mechanism-bearing code (launch, close, lock helper, cutover) by hash. It is delivered with the successor workplan (§7), and both go to cross-family review, then the owner. Enrolled witnesses, including W32's same-boot request-specific completion, go to the successor. |

### 3a. Witness allocation: expected result of R14 for this workplan

This table is a summary. B-0c's reviewed table, built under R14, governs. "Successor" means the part is an obligation handed on (§7).

| Witness rows | Exit in this workplan | Live part here | Successor |
|---|---|---|---|
| W01 | B-0c (contracts), E (installed unit) | L1 | — |
| W02, W03, W08, W13 | B-1 | — | — |
| W04 | owner prefixes executable pre-B-0d: B-0b; ledger, authority, journal, stage marker: B-1; nonce: B-2; composed: M | — | protected owner prefixes, retirement request |
| W05a/b, W06, W07a–h | B-1 (model level), M (classifier controls only) | — | W07 genuine prefixes (L6) |
| W09a/b | B-0b, M | L2 (separate instance) | — |
| W10 | first enrollment: B-0b and B-1 (isolated, classifier credit for enrolled parts), M (real, including activation and its `FIRST` recheck) | L1 (first enrollment) | terminal retention and same-instance re-enrollment refusal: L6a |
| W11, W20 | B-4 (routing) | L1 | W11/W20 at L4 |
| W12 | refusals and model level: B-1; early real-entry refusals: B-4; E23 `PREPARE` with ordinary admission held, and the settled-prepared `INVENTORY` positive: M | — | E24 capture, E25 ABANDON, E26 retirement, live branches, the separately authorized distinct-target control with the source held, the genuine START witness |
| W14, W16, W18 | B-2 (unenrolled), M (prepared route, enrolled) | L1 (prepared route) | — |
| W15, W17 | B-2 (classifier negatives) | — | live parts (L5a, L6, L6b) |
| W19a–e | B-2 (wired consumers only; supplied observations at classifier credit) | — | W19d real verifier (B-5b); live W19 at L4, with W39b measured inequality as prerequisite |
| W21–W24, W26–W29 | — | — | B-3, B-5b, L3 |
| W25 | — | W25-track starts at L0 | track continues to every key's disposition |
| W30–W35 | — | — | B-4 (retirement), L4, L5b; W32's unenrolled parts at B-0d here |
| W39a/b | — | — | L4 |
| W40 | B-0b, E.b (separate never-enrolled setup) | L1 (separate never-enrolled setup) | — |
| W41–W43 | B-5a (pre-launch refusals) | — | B-5b, L3 |
| W44–W47 | B-2 (producer, namespace and refusal paths; classifier credit) | — | B-5b, B-4 (retirement), L3, L5b, L6 |
| W48 | out of scope (Gate C) | — | — |
| 0.37-review witnesses | B-0d (unenrolled) | — | enrolled: M2, L-act, L5b |

### 3b. Live rows in this workplan, and completion

| Row | Entry state | Prerequisite | Authorization | Completion criterion |
|---|---|---|---|---|
| **L0 Policy qualification** | Disposable host before any live provisioning that creates a scratch key | OD-2 decided; swap off | Owner | W23 pre-provisioning refusals sampled (full child and mid-session W23 is the successor's, at its real callers); the owner's pre-provisioning policy qualification recorded; continuity recording (W25-track) started. **L0's policy and continuity prerequisites apply to every setup that creates a scratch key**, including the separate W40 setup and L2's instance. |
| **L1 Install and enroll** | Clean disposable host | L0; E passed; owner kit, signer and topology bound; revision 8 (pre-B-0d build) hash-verified | Owner installs, opens the switch, enrolls | W01 with the installed unit; W10 first enrollment; W11 and W20 on real mounts; preparation through a transaction that stops before any launch, with W14, W16 and W18 on that prepared route. W40 positive and negative controls on a **separate never-enrolled setup**. Inner gate: fresh-entry refusals only (no injected or genuine resumed history on a live host). |
| **L2 Owner restore** | A **separate** owner-authorized instance, provisioned, first-enrolled and prepared through the same pre-launch route as L1 (the OD-4 restore event holds that enrollment) | L0 for its keys; L1 | Owner | W09a/b: the OD-4 event and its faults, without replacing backing or clearing the hold. |

**Completion.** Passing L0–L2 completes this workplan's live part. That is a **checkpoint**. Increment acceptance requires everything below to meet its completion criterion, unless the owner explicitly narrows the required scope:
- the successor's live rows;
- the W25-track through every key's disposition;
- every live obligation in B-0c's reviewed allocation.

The L6 consequence (OD-5 effects outside this increment's implementation) carries over unchanged as a future owner question.

## 4. Owner dependencies

| Needed for | Owner item |
|---|---|
| Coding of B-0b, B-1, B-2, B-4 (routing), B-5a, M and E; B-0d's isolated work | None remaining (OD-8 ratified 18 December 2026) |
| L0 and the W25-track | OD-2; swap off |
| E.r and any real-key fixture W40 setup | Owner authorization of the disposable VM; an L0-equivalent policy qualification on it; the owner's reboot and disposition |
| L1, L2 | Installing revision 8 (pre-B-0d build); opening the switch; the ledger slot; enrollment authorization for each instance; authorization of live fault boundaries |
| Anything after B-0d | Ratification of the B-0d amendment; Sol's pass of the successor workplan |
| Increment completion | Future question, unchanged: after the successor's L5b, either authorize the OD-5 work (L6) or narrow the required scope |

## 5. Routing of gaps found while coding

As in candidate 5:
- A missing model operation, observation or host fact goes to a model round. A model change rebinds the model and needs cross-family review and owner ratification.
- A silent or loose D4 rule goes to a D4 amendment.
- A D3 tension goes to the owner.
- No stage patches around a gap.

Also:
- No effect behind the B-0d gate is wired into any enrolled entry, fixture or live, under this workplan.
- No live host's switch is opened before E.b passes.

## 6. Estimated effort (planning aid, not a commitment)

| Stage | Rough effort |
|---|---|
| B-0c | 1–2 days |
| B-0b, B-1 | 2–3 days each |
| B-2, B-4 (routing), B-5a | 1–2 days each |
| M, E | 2 days together |
| B-0d with its amendment and the successor workplan | 4–6 days, in parallel with the above |
| L0–L2 | owner-paced: one or two sessions |

## 7. Obligations handed to the successor workplan

The successor workplan is written with the B-0d amendment. It goes to cross-family review before any post-B-0d coding, and binds once dispositioned. It inherits R1–R14 as stated here and must satisfy every item below. Each item quotes the finding it comes from.

1. **Stages to plan:**
   - staging of the ratified artifact set;
   - fixture enablement on named enrolled fixture paths;
   - B-3, B-4 (retirement), B-5b, M2 and E2;
   - L-act, L3, L4, L5a, L5b, L6a and L6b;
   - the W25-track's continuation to every key's disposition.
2. **Fixture predecessors (Sol, candidate 9, SC-2).** For each enrolled fixture: state which earlier exits supply it (enrollment from B-4 routing, the capture prefix from B-5a, and so on), and name the owner and resumed entries each staged exit needs. That includes the installed owner close, completion and successor paths that resume a published request. Scope the M2/E2 qualification restriction to live admission.
3. **Lawful selected fixture trajectory (Sol, candidate 9, blocker 2).** Staged retirement (W30–W33, W47) needs a selected prefix. Provide a separately authorized fixture trajectory with genuine selection proofs before M2, or hold those witnesses explicitly and adjust the dependent exits. A seeded selection earns classifier credit only. W32's enrolled same-boot request-specific completion goes on that trajectory.
4. **Proof consumers (Sol, candidate 9, blocker 3), under R14's corrected proof clause:**
   - ABANDON: name the actual interruption cuts (after the durable selection intent, before its append or authority projection).
   - L5b: bind the `REQUEST` edge that consumes the bound removal record and its digest. Do not let a reboot before request publication stand for same-boot measured retirement.
   - L6b: bind the supervisor append that consumes the exact owner authorization, and the nonce path that consumes the captured binding.
   - Require same-digest reproduction only where a later admission actually invokes the check.
5. **L-act failure path (Sol, candidate 9, major).** The reviewed cutover holds ordinary live admission through verification, including the interruption and failed-probe cases, while allowing controlled probes through the real open-switch entries. Any mechanism-bearing cutover code is bound with B-0d. The closed-switch and open-switch checks use separate configurations. Stale actors are refused during and after the cutover, and in M2's three orders, including a stale retry after cutover.
6. **Carried from earlier candidates:**
   - L4 on an actual prepared, fenced attempt outside the §B9.7 window, with W34, W39b inequality and per-consumer W19 revalidation;
   - L5a as a Gate A-backed pre-ABANDON leg with W17's two omissions and a lawful positive;
   - L6a and L6b on separate instances, with W15's start states;
   - W46c through the actual sealer;
   - W47's wrong-generation and inventory-overlap controls at the real removal boundary;
   - the 0.37-review witnesses enrolled.
7. **The B-0c allocation.** Every part that B-0c's reviewed table marks successor.

8. **Carry-forward map from candidate 9.** This map is bound to candidate 9 (`UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_9.md` · `5f0660cc2206c1869ec5949e5b6c92d719775fa0df319a9118f42b07488e3b47`), §§2–4. Every criterion candidate 9 stated there for a post-B-0d stage or row is **carried to the successor unchanged unless marked here**. Entries marked "corrected" follow candidate 10 and 11's R14 proof clause and §7 items 3–4. The ones Sol named are listed explicitly:

| Candidate 9 criterion | Status | Successor destination |
|---|---|---|
| R13 steps 2–6: stage the exact ratified artifact set in fixture roots only; changes to bound code reopen B-0d; fixture enablement on named enrolled paths; M, E and the staged exits before M2; E2 after M2 with only ratified paths enabled; L-act prerequisite of L3 | Carried | Successor R13 and stage order |
| L-act: installed set matches the ratified hashes; boot unit and helper report the B-0d protocol; closed-switch and open-switch checks in separate configurations; positive admission of qualified paths; stale actors refused during and after cutover | Carried, plus §7 item 5 | L-act |
| W12: the separately authorized distinct-target control with the source held | Carried | B-0c allocation, successor live row |
| W17: same-boot and reboot stale-receipt cuts | Carried | L3 and L4 |
| W46a/b sole-copy and uncertainty controls; W46c lawful positive through the actual sealer | Carried | B-5b, L3 |
| W47: refuse a positive disposition record even when the bytes appear absent; wrong-generation and inventory-overlap controls at the real removal boundary | Carried | L3; B-4 (retirement), L5b |
| L4: an unchanged device number completes W39a but leaves W39b and its dependent W19 witnesses open; a same-boot alternative needs a reviewed transition first | Carried | L4 |
| L5b and L6b proof criteria naming fresh REMOVE and REREGISTER reproduction | **Corrected** (R14 by actual consumer; §7 item 4) | L5b, L6b |
| L6a and L6b prerequisites: OD-5 decided, a separately authorized OD-5 implementation, any required model rebind reviewed and ratified, applicable Gate C items | Carried | L6a, L6b |
| W25: gap-free per-key accounting through **each** scratch-key disposition and **each** recovery-key scrub | Carried | W25-track |
| Owner authorization for unlocks, reboot and live fault boundaries | Carried | every successor live row |
| W10 terminal retention and same-instance re-enrollment refusal; `AUTHORIZE_REREGISTER` positive | Moved from this workplan (candidate 10 finding) | L6a; L6b |
| Genuine resumed-history witnesses (retirement request, close intent, resumed teardown) at installed entries | Moved from E.b (candidate 10 finding) | successor E2 or a named row, held until their producer exists |
| Genuine START witness after a verified IMAGE; READER and IMAGE positives | Moved from M (candidate 11 finding) | B-5b, L3 |
| Restart accounting and the genuine §B7.2 positive, if E.r has no VM | Conditional (candidate 11 finding) | L4 |

## Questions for the reviewer

1. Is E23 (a lawful `PREPARE` append, the projections through `settle_prepared`, and ordinary admission held) with the `INVENTORY` endpoint correct against round 11i's `may_serve`, prepared projection and planning code?
2. Do M's real positives now end at the last reachable pre-launch effect?
3. Does E.r give the restart and §B7.2 positives a lawful producer, with a correct fallback to L4?
4. Is the injected resumed-open control correctly placed and credited?
5. Is the key and authorization scope of M, E, E.r and the fixture W40 setup now unambiguous?
