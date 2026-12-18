<!-- Recorded by Claude from a Claude (Opus 5.5) subagent review report, .dev/wip/i16c/b0c-review-sc.md. -->

# Cross-family review of the B-0c "Possible SERIOUS CHALLENGES" SC-1 to SC-9

Reviewer: Claude (Anthropic, Opus 5.5), cross-family to the author (GPT-6.2 Sol, OpenAI). SSDP 7.2.1. Read-only static review. Working tree at branch `upms-increment-16c-merged`, commit `5fb34af`.

Subject: `workplans/active/UPMS_Gate_B_B0c_Exit_Trace_2026-12-18.md` lines 64–78 (SC table), and the matching text in `UPMS_Gate_B_B0c_Producer_Contracts_2026-12-18.md`, `UPMS_Gate_B_B0c_R13_Interfaces_2026-12-18.md`, `UPMS_Gate_B_B0c_D2_Owner_Producers_2026-12-18.md` and `UPMS_Gate_B_B0c_D4_Witness_Table_2026-12-18.md`.

Bound sources were checked by SHA-256 against the B-0c binding table and match:
- `src/upms/gateb_protocol.py` `7b1cad41…f2ef2f2`
- `tests/test_gateb_protocol.py` `5f05ed5e…a2ac42d`
- `src/upms/gateb_host.py` `7af3b3fa…7e92`
- `ops-draft/upms-luks.sh` `0626b3b0…4d43d`

Path abbreviations used below:
- "model" is `src/upms/gateb_protocol.py`;
- "tests" is `tests/test_gateb_protocol.py`;
- "0.42" is `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md`;
- "C14" is `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md`;
- "C9" is `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_9.md`.

## Summary

| SC | Verdict | Correct route | Blocks a near-term stage (B-0b, B-1, B-2, B-4, B-5a, M, E)? | Minimal repair |
|---|---|---|---|---|
| SC-1 first-write source | **Partly confirmed.** The post-START physical trace is a real open producer obligation, but ratified 0.42 §B6.3 already governs it. The pre-START cuts can be resolved within existing authority. | No D4 amendment. Successor producer contract, with the real writer (B-5b, Gate C) and Gate A for ABANDON. | **As written, yes:** it holds B-5a "absent" and M's W12 INVENTORY positive. **After repair, no.** | B-0c binds a scoped pre-START producer under 0.42:222, "independent durable witness with reviewed ordering". For every other cut, or when in doubt, it returns `None`, and the physical "present" credit stays held. |
| SC-2 residue reason | **Not a serious challenge.** It is an editorial mislabel in 0.42 §B3.5. The normative model governs. | D4 erratum at the next routine amendment. No model round. | **As written, yes** (W44a oracle at B-2 and M). **After repair, no.** | Bind `capture_residue_without_authorization` as the W44a oracle and record the §B3.5 erratum. |
| SC-3 marker digest | **Not a defect in authority.** The whole-manifest digest is a revision 7 operational choice, and R13 is B-0c's to freeze. The case is not a dead end either: the model recovers by reboot. | R13 interface choice (B-0c). | **As written, yes** (B-0b/B-1 integration, M activation, L1). **After repair, no.** | R13 freezes the revision 8 marker digest over the canonical readiness projection of the manifest, not over the whole file. |
| SC-4 earlier-boot presence | **Resolvable within existing authority.** 0.42 §B4.7 and §B7.4 already say the model assumes absence and that presence or ambiguity holds at the producer. | Producer contract (B-0b). No model round. | No. B-0b keeps its 2×4 matrix. | State one adapter rule: an earlier-boot generation reaches the model only with verified absence (`mapping=None`); presence or ambiguity holds before any model step, under a named producer reason. |
| SC-5 re-registration object identity | **Confirmed, narrowly.** | Owner (OD-7 scope) plus a D4/R13 statement of what `object_id` means. A model round only if the owner prefers to drop `object_id` from the scope. | No. Only the genuine L6b positive, which is already OD-5-gated. | The owner extends the OD-7 residual to the AUTHORIZE_REREGISTER → REREGISTER handoff, and R13 defines `Directory.object_id` as the measured object witness, not a per-acquisition token. |
| SC-6 displaced-copy source | **Resolvable within existing authority.** It restates the open §B9 item 1 (persistent roles) and the §B4.4 sources (scratch). It is not a new challenge. | Existing §B9.1 owners. §B4.4 for scratch. | No. | Cite §B9.1 and §B4.4 and keep the conditional hold. Remove it from the new-SC table. |
| SC-7 W47b phase | **The counterexample is correct. Resolvable within C14 R14.** | Workplan, successor placement. Neither D4 nor owner. | No. | Under R14, place W47b at the first lawful settled-SELECTED boundary (L5b, or the §7 item 3 selected fixture). L3 keeps only phase and other refusals, with no W47b credit. |
| SC-8 stage-build writer | **The counterexample is correct. Resolvable within R14** as a recorded hold whose resolver is named. | R14 hold naming Gate C, with the owner's scope decision at completion. No D4 amendment now. | No. | The W28 stage-build sub-rows are recorded as held for the corrected writer (Gate C). B-3 fixture capacity controls stay. The owner's scope question is flagged for completion. |
| SC-9 E.b same-boot abandoned-open | **The counterexample is correct. Resolvable within R14.** | Workplan, successor placement. Not owner. | Only the single E.b sub-item. E otherwise passes. | E.b keeps a supplied-state control. The genuine enrolled positive moves to the successor's first row with a reboot: the post-reboot boot open at L4, or E2 with a fixture reboot. |

On my reading, **none of SC-1 to SC-9 needs to block the near-term coding stages B-0b, B-1, B-2, B-4, B-5a, M or E**, provided B-0c's next revision binds the repairs above. As Sol wrote them, SC-1, SC-2 and SC-3 do block near-term exits (B-5a, B-2, B-0b/B-1, M, L1), and SC-9 blocks one E.b positive. Those holds are broader than needed. Only SC-5 needs a decision outside the workplan and B-0c (owner, OD-7 scope), and it affects only L6b.

## SC-1 · First-write observation lacks a conclusive admitted source

**Reconstruction.**

The model takes `Container.migration_writes` as supplied data. The empty tuple `()` is positive absence and `None` is unknown (model:189–192).

Unknown holds the decisions that need absence (model:1785–1792):
- a settled PREPARED head;
- a START intent or an ABANDON intent;
- a STARTED head without a `migration_write` row.

Once a WRITE row exists, unknown no longer holds. A `migration_write` row is a plain ledger append with no authority projection (model:2116–2120; `_projection`, model:1394–1453, has no WRITE case).

Consequences:
- **A lone rollback can hide a write after START.** Suppose the ledger is rolled back from STARTED+WRITE to STARTED-settled. The authority file still shows the STARTED digest, so no surviving peer detects the loss. Only a physical target trace can tell "never written" from "written, then WRITE row lost".
- **This part of SC-1 is real.** It covers the STARTED-without-WRITE cut, after a WRITE row, the "foreign attempt" case and the exact first-mutation boundary. No producer in the package names a source for these cases, and `upgrade.py:517–599` (the legacy entry) defines no target marker.

**This is not a serious challenge against authority.** 0.42 §B6.3 already decides it (0.42:219–223):
- unknown holds the decisions that depend on absence;
- "If a write can leave no conclusive target evidence, the path holds, or uses an independent durable witness with reviewed ordering";
- "The producer is reviewed before any dependent code relies on it."

The foreign-write case is assigned by name to B-0c's producer contract (0.42:220, last sentence). The authority is neither false nor contradictory: it is fail-closed and anticipates exactly this gap. So the route is not "D4" (amendment). It is the producer contract itself, owned by B-0c and its successor, together with the real writer (B-5b/L3 for genuine START; Gate C for actual migrations) and Gate A for ABANDON's no-write proof (0.42:223, kept).

**The pre-START cuts are resolvable now.** These are a settled PREPARED head with no START intent and no STARTED row for the attempt, and the START-intent-only cut. The "independent durable witness with reviewed ordering" clause applies to them:
- **Ordering.** A START intent is published and synced in the authority document before the STARTED append (0.42:214; model:2115, 1231–1234). Later phases project in the order ledger, then authority, then journal, then settled (0.42:231; model:1401–1453).
- **WRITE needs a projected START.** WRITE is planned only when reconcile returns PROCEED (model:2080, 2116–2118). That requires a projected and settled STARTED, with authority equal to the STARTED digest and active fences.
- **So the authority file witnesses absence.** Within the attempt, authority equal to the PREPARED digest (settled, model:1359–1361), or a pending START intent whose predecessor is the ledger tail (model:1218–1220), is durable evidence that no WRITE could have been authorized.
- **The witness is independent.** Authority lives on `instance`. The ledger document lives on a different filesystem (0.42:200).
- **The witness survives the losses it must detect.** A lone ledger rollback from a state with STARTED leaves authority at the STARTED digest, and the model holds (`settled_prepared_projection_missing_or_stale`, model:1362). If the intent alone is lost after the append, `phase_intent_missing_after_append` follows (model:1221–1227). If it is lost before the append, there was no STARTED, so there was no WRITE. A joint ledger-and-authority restore, or a restore of the authority file outside the tool, is excluded (0.42 §B0.1, §B0.5).
- **No other writer exists before START.** No Gate B writer exists before B-5b. Legacy entries are routed through the gate (C14 B-4). Launching the source postmaster is an allocation-using launch and is refused by the B-0d gate (0.42:167).

At M this is attempt 1 on a fresh enrollment, with no earlier attempts. The record-derived `()` is therefore sound under the fault model. It is a real producer output computed from measured stores, not "a supplied tuple". Two cases in Producer Contracts §2 still return `None`: STARTED without WRITE, and any observed authority state outside the cases above.

**Is the route right, and is the hold too broad?** The route is overbroad: no D4 amendment, no D3 involvement. The held scope is too broad for two items:
- B-5a's real "absent" observation at the pre-START cuts;
- M's W12/E23 settled-prepared INVENTORY positive (B-0c D4 row W12/E23: "M settled INVENTORY blocked by SC-1").

The rest of Sol's hold is correct and should stay held for the successor:
- real "present" credit (no writer exists before B-5b; at B-5a it is a fixture or supplied trace, classifier credit only);
- STARTED-cut and WRITE absence;
- foreign-attempt detection;
- the exact physical first-mutation boundary.

**Minimal repair.** Producer Contracts §2 gains a scoped row, "pre-START durable-witness absence", which states:
- the exact authority and intent predicates above;
- the precondition that no other writer exists, citing the B-4 routing and the B-0d launch refusal;
- that `None` is returned in every other case.

This review, as B-0c's exit review, then checks the ordering argument. Owner: Sol (B-0c text). Claude's review of the revision confirms it.

## SC-2 · Unknown-attempt capture residue has two reason labels

**Reconstruction.** The counterexample is correct:
- With residue present, `_loss_or_restore` calls `_attempt_trace_loss` (model:1111–1114).
- An attempt absent from the effective PREPARED set has `prepared is None`, so the call returns `capture_residue_without_authorization` (model:1187–1197).
- The model returns `custody_residue_without_attempt` only when the head is None and an authority, journal, stage marker, retained intent or request survives (model:1809–1813).
- The test catalogue describes it as "A surviving custody projection has no effective attempt" (tests:1053).
- 0.42 §B3.5 (0.42:173) attaches the latter label to capture residue of an unknown attempt.

**Verdict: not a serious challenge.**
- Both reasons are evidence-loss holds of the same class (tests:1040, 1053, 1060, 1068). The outcome is identical: hold, no cleanup, no adoption (0.42:174).
- 0.42 §B6.3 makes the model "the normative transition system" (0.42:214). The implementation "does not re-derive" decisions (0.42:230). OD-8 binds round 11i as normative. The model's reason therefore governs, and the §B3.5 parenthetical is an editorial mislabel.
- No decision branches on this label.

Sol is right on two points: the producer must not relabel, and R14 oracles assert the model's reason.

**Is the route right, and is the hold too broad?** A "D4 and model round" is unnecessary. Holding the W44a oracle at B-2 and M is unnecessary.

**Minimal repair.**
- Bind `capture_residue_without_authorization` as the W44a oracle for an unknown attempt's residue.
- Record a §B3.5 erratum for the next D4 amendment, with no semantic change.
- Add one producer rule: an attempt identity the ledger does not know maps to a model attempt value that is not in the effective PREPARED set.

## SC-3 · Readiness marker binding versus enrollment publication

**Reconstruction.**
- Revision 7's `publish_ready` writes the manifest first, then a marker whose second line is the SHA-256 of the whole manifest (`ops-draft/upms-luks.sh:934–958`).
- The host reader rejects a mismatch (`src/upms/gateb_host.py:624–637, 693`).
- The model's readiness is only `(boot, current generation set)` (model:1000–1001, 1012–1017).
- AUTHORIZE (model:1942–1958), ENROLL (model:1964–1975) and activation (model:1337–1341) do not change readiness.
- With a pending line and an empty ledger, `_enrollment` requires `_host_ready` (model:1323–1331). It runs at model:1711, before the owner `publish_readiness` route (model:1771–1781), and AUTHORIZE cannot be repeated (`state.enrollment is None`, model:1943).

So the following sequence is real if revision 8 keeps the whole-manifest digest: kill O after the pending line is published and before the marker refresh. The marker then reads as stale, and S holds at `pending_owner_line_and_clean_host_required`.

**It is not a dead end.** A host restart sets `booting` (model:2261–2266). `_boot` (model:1704–1707, 1020–1034) then retires, reopens and publishes readiness, after which enrollment proceeds. The model already has this property for a policy incident during the pending state (PROJECT_POLICY sets `readiness=None`, model:1926). Activation is not affected: with an active line, reconcile reaches the owner `publish_readiness` route (model:1771–1781).

**Verdict: not a defect in authority.**
- 0.42 §B7.1 requires a marker "listing the boot identifier and every current generation only after the whole set is reconciled with the manifest" (0.42:243). It does not require a digest of the whole file.
- Revision 7 is bound as "operational, not authority" (0.42:61).
- The B-0 D1 row asks only for a "boot/generation/manifest binding" (`UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md:166`).
- R13 freezes the revision 8 formats as B-0c interface choices (B-0c R13:29).

Choosing what the marker digest covers is therefore B-0c's decision. It must be made explicitly, not silently, which is what this review asks for. It does not need a D4 amendment or a model round.

**Is the route right, and is the hold too broad?** The hold is far too broad: it holds B-0b/B-1 integration, M activation, W04f, W10a and L1.

**Minimal repair.** R13's ready-marker row freezes the revision 8 digest over a canonical *readiness projection* of the manifest:
- the `format` line;
- the `cur`, `opening`, `ret`, `intent`, `done`, `restore`, `incident` and `policy_guard` rows;
- that is, every row the reader's readiness check consults (host:680–694).

The projection excludes owner facts the model treats as independent of readiness: `enrollment`, `disposition`, `replacement` and `policy_receipt`. Add one witness: kill O after each such manifest publication, and readiness stays valid for S. The revision 7 grammar stays for the legacy parser. (The other option is to keep the whole-file digest and accept reboot-only recovery of an interrupted AUTHORIZE. That is lawful but worse to operate.)

## SC-4 · Earlier-boot presence is not expressible in the model step

**Reconstruction.** The facts are correct:
- `_open_generation` retires as `restart` on a boot mismatch before it inspects the mapping (model:975–979).
- `_boot` retires a current generation when `mapping != current` (model:1021–1027).
- `Generation` has no boot field (model:207–212).
- `host_restart` clears every mapping (model:2261–2266).

**Verdict: resolvable within existing authority.** 0.42 §B7.4 states the boundary explicitly (0.42:249): "Any identified presence, and any ambiguity, holds: the model's restart rule assumes absence after a real reboot, and no close transition exists for an earlier-boot mapping". §B4.7 (0.42:187) and §B2.2 (an unknown step refuses, 0.42:130) give the same rule. B-0c's own D2 table already states the producer holds for the earlier-boot × {usable, incomplete, ambiguous} cells (B-0c D2:58–63).

The model needs no new transition: the only model outcome, a restart retirement, is invoked only on verified absence. The boot provenance of current generations is observable. O's `boot_state` / private boot can be compared with the kernel `boot_id` (R13:41; owner tool `self.state["boot"]`).

**One rule must be made explicit.** The adapter must never present an earlier-boot generation to the model with `mapping == current` and a usable directory. If it did, `_boot` would skip the retirement, and `_role_ready` and `publish_readiness` would treat a stale or stray mapping as ready (model:1021–1034, 993–997).

**Is the route right, and is the hold too broad?** A model round is unnecessary. Sol's held scope is right: no model-only witness credit for the presence or ambiguity hold; B-0b owes the producer refusals (C14 B-0b row, the §B7.4 matrix); the genuine part is at L4. No near-term stage is blocked.

**Minimal repair.** State the adapter rule above in B-0c D1/D2, with a named producer hold reason such as `earlier_boot_mapping_present_or_ambiguous`. Record that it is a producer-boundary hold, not a model reason.

## SC-5 · Re-registration authorization binds the whole `Directory`, including `object_id`

**Reconstruction.** The facts are correct:
- AUTHORIZE_REREGISTER records `scope = (head.digest, tuple(_directory(state, role) for role in changed))`, using whole `Directory` values (model:2043, 2047–2050).
- REREGISTER requires `authorization[0] == scope` on S's own observation (model:2051–2052).
- In the model, `object_id` is ground-truth object identity. Tests represent an undetectable alias by changing `object_id` alone while every measured field is equal (tests:1368–1372, 2920–2923).
- No real producer can observe that ground truth across actors or acquisitions.
- B-0c D1:52 ("Fresh session token for every acquisition") would make O's and S's `object_id` differ by construction, so the authorization could never match.
- OD-7's re-registration record covers only "between the `re_registration` binding and `registered`" (`UPMS_Owner_Decision_Gate_B_OD7_Reregistration_2026-12-17.md`). The authorization→capture handoff precedes that binding.

**Verdict: confirmed, narrowly.** There are two lawful mappings, and neither is fully authorized today:
- **A conservative per-acquisition token.** REREGISTER then never matches, so the genuine L6b positive is unreachable.
- **A measured-witness `object_id`:** filesystem UUID, protection identity, inode, inode generation and system identifier, checked on the held descriptor. This works within a session, because a held descriptor pins the inode. Across O→S it admits an equal-location, equal-generation alias between O's authorization and S's capture. That is an OD-6/OD-7-class residual, but no owner decision covers this step.

**Is the route right, and is the hold too broad?** The route should be the owner (extend the OD-7 residual to this handoff) plus a D4/R13 statement of what `object_id` means. A model round is needed only if the owner prefers to remove `object_id` from the scope tuple. The held scope is right and narrow: the genuine L6b positive and dependent nonce claims, which are also behind OD-5 and Gate C. B-0b's AUTHORIZE_REREGISTER refusal and classifier tests are unaffected, so no near-term stage is blocked.

**Minimal repair.** One owner question: "Does OD-7's accepted residual also cover the AUTHORIZE_REREGISTER → REREGISTER handoff?" Then R13 defines `Directory.object_id` as the measured object witness and keeps session continuity only in `descriptor_session`.

## SC-6 · Positive displaced-copy facts beyond measured ownership

**Reconstruction.** The facts are correct, but authority already covers them:
- **Persistent roles.** OD-7 "supplies registration continuity only: original admissibility, displaced-copy custody and release keep their own proofs" (0.42:122, 274). §B9 item 1 keeps this open, with the fence in place, "until resolved" (0.42:259–260).
- **Scratch.** §B4.4 (0.42:184) names the sources:
  - key disposition comes from the manifest's never-persisted key, conditional on §B3.3 continuity;
  - other destinations are covered by the §B3.5 copy owners (0.42:175);
  - what the supervisor cannot measure is the owner's explicit `mapping-unavailable` disposition (model:2019–2022);
  - otherwise the attempt holds ("no automatic resolution").

**Verdict: resolvable within existing authority.** This is a restatement of open item §B9.1 and of §B4.4, not a new serious challenge. The conditional hold (positive W17c and dependent disposition or release only where an actual source exists) is correct. No near-term stage is affected.

**Minimal repair.** Re-cite SC-6 as §B9.1/§B4.4 in Producer Contracts §6 and the D4 W17c row, and drop it from the new-SC table.

## SC-7 · W47b at L3 cannot reach the disposition guard

**Reconstruction.** The counterexample is correct:
- C14 §7 item 8 carries C9's L3 criterion "refusing a positive disposition record when the bytes appear absent" (C14:306; C9:259).
- L3's entry state is a prepared, fenced attempt (C9:259).
- The only model record of an image disposition is `image_retired`, and RETIRE_IMAGE requires `head.kind == SELECTED` (model:2150–2153).
- At L3, a refusal therefore comes from the phase guard and cannot qualify the OD-5 guard. R14: "A refusal by an earlier gate cannot qualify a later guard" (C14:149).
- The OD-5 refusal is implementation-level, because the model has no OD-5 check (0.42:233, 272).

**Verdict: resolvable within existing authority.** C14 R14's placement rule requires a lawful start state (C14:135–140). The binding-force clause (C14:156) and §7 item 7 (C14:295) let B-0c's reviewed table place W47b at the first lawful settled-SELECTED boundary, record it as successor, and report the difference from C9's carried text here. The repair is at workplan level. It needs neither the owner nor a D4 amendment, because the workplan "changes no owner-held item" (C14:3). L3 keeps its other custody refusals. No near-term stage is affected.

**Minimal repair.** The D4 W47b row already does this (it places W47b at L5b or another lawful selected fixture). Relabel it as an R14 placement rather than an SC.

## SC-8 · No real stage-build writer at L3

**Reconstruction.** The counterexample is correct:
- 0.42 §B5.5 names "stage build" among the real writers for the capacity witnesses (0.42:195).
- 0.15's actual stage build is the corrected-recovery load (`UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md:71`), which belongs to Gate C.
- 0.15's Gate B row only "track[s] partial and plaintext-eligible prospective stage copies" and enforces capacity (0.15:80).
- `verify_prepared` loads into the verification target, which is a different writer (`src/upms/upgrade_capture.py:369–445`).
- No lawful pre-START stage-build writer exists in Gate B's scope.

**Verdict: resolvable within existing authority.** R14 says: "If no exit can supply the conditions, the record names the hold and who can resolve it" (C14:148). The W28 stage-build sub-rows are therefore recorded as held, resolvable by the Gate C corrected writer. B-3 fixture capacity controls and the verification and seal writers stay. Because C14 completion includes "every live obligation in B-0c's reviewed allocation" (C14:233), flag the owner's narrowing clause (C14:230) for this sub-row at completion. That is the existing completion procedure, not a new decision now. No near-term stage is affected.

**Minimal repair.** The D4 W28a–c rows already say "corrected writer Gate C". Make the resolver and the completion flag explicit, and relabel the item as an R14 hold.

## SC-9 · Genuine enrolled same-boot `abandoned-open` at E.b

**Reconstruction.** The counterexample is correct:
- `abandoned-open` requires an opening of the current boot with `interrupted_open` (model:975–979).
- `process_crash` sets `interrupted_open` only when there is an opening and an open intent and no mapping (model:2252–2258).
- On an enrolled host, an opening arises only from boot after a host restart (model:1028–1030, reached through `booting`) or as a successor after a completed close (model:1600–1606), and close is gated by B-0d (0.42:167).
- E.b runs "without a reboot" (C14:107–111), and reboot-dependent witnesses go to the successor (C14:192).
- A same-boot `abandoned-open` on a never-enrolled setup does not exercise the enrolled inner gate.

**Verdict: resolvable within existing authority.** R14's placement and binding-force clauses (C14:135–156) put the genuine part at the earliest lawful exit and record it as successor. The successor's first row with a reboot provides a lawful predecessor: interrupt the boot open after the owner-authorized reboot at L4, after the open intent and before the mapping, then re-enter the installed boot entry in the same boot. E2 can do the same if fixture reboots are admitted. This matches C14 §7 item 8's "genuine resumed open" handling (C14:317).

E.b keeps a supplied-state control: an injected durable open intent plus verified absence, at classifier credit. If one reads R12's list (C14:110) as fixing E.b's content, a one-line workplan disposition suffices. The workplan changes no owner-held item, so no owner route is needed.

**Is the route right, and is the hold too broad?** The route should be the workplan, not "D4 workplan/owner". The held scope (the genuine E.b positive) is right. It is the only E sub-item affected, and the rest of E proceeds.

**Minimal repair.** D4 G04 relabels the item as an R14 successor placement and names L4's second boot (or E2) as the genuine exit.

## Notes for the B-0c revision

- The exit trace says every SC's "dependent scope remains blocked" pending disposition. With the dispositions above, only SC-5 still needs an outside decision (owner), and only for L6b.
- B-0c D1:52 ("Fresh session token for every acquisition and every descriptor loss") conflicts with the model's single `State.descriptor_session` if it is applied to `object_id` (SC-5). It also forces OD-7 resume paths after every O↔S handoff. Recommend: session tokens change on descriptor loss or process restart, as `process_crash` (model:2252–2258) does, not on every lock acquisition. `object_id` is the measured witness. Please check this against the model before freezing R13.
- SC-3's repair also covers every other owner publication that leaves the model's readiness unchanged: DISPOSE/RESOLVE_UNBOUND dispositions, the replacement row and policy receipts. Name them in the R13 row.

## Required closing answers

**Material findings, including from any tools or agents I launched.**

I launched no agents. I ran only read-only shell commands (sha256sum, grep, awk) and file reads. The material findings:
1. SC-1, SC-2, SC-3 and SC-9 as written would block near-term exits (B-5a, B-2, B-0b/B-1, M, L1, one E.b positive). Each can be resolved within ratified 0.42, the normative model or C14 R13/R14, so B-0c can bind it without a new decision.
2. The SC-1 physical post-START trace is genuinely unsourced, but 0.42 §B6.3 already makes it a fail-closed held producer obligation for the successor.
3. SC-5 is the only item that needs an outside decision: whether OD-7's residual covers the AUTHORIZE_REREGISTER → REREGISTER handoff, or a model change. It affects only L6b.
4. SC-4, SC-6, SC-7 and SC-8 are correctly held, but they are restatements of existing authority or R14 placements, not new serious challenges.
5. B-0c D1:52's per-acquisition session-token wording should be reconciled with the model before R13 freezes.

**Did my work produce, run or review realized results, or prepare gate evidence?**

No. I produced no realized results and prepared no gate evidence. I ran no model, tests, owner tool or host tool, and I re-executed no reachability or exit claims; the model behaviour I cite comes from static reading of the code. My null envelope:
- **Examined:** the SC table and the related B-0c rows; 0.42 in full; C14 in full; C9 lines 200–270; 0.15 lines 30–85; the OD-8 and OD-7 records; model lines 140–480, 800–1360, 1356–2300; the test catalogue lines 1030–1075 and the cited test regions; host lines 600–720; owner tool lines 860–1000; `upgrade.py:420–600`; `upgrade_capture.py:360–450`.
- **Not examined:** B-0c D3, D5 and D6 beyond grep hits; the rest of the D4 rows; `tests/test_gateb_host.py`; `restore_command.py` and `daemon.py`; the round 11 evidence beyond grep hits; whether the B-0c deliverables are otherwise correct outside SC-1 to SC-9.

**Did my work evaluate more than one variant?**

Yes. For SC-3 I compared two marker-binding options (a readiness-projection digest versus a whole-file digest with reboot-only recovery). For SC-5 I compared two `object_id` mappings (a per-acquisition token versus a measured witness) and noted a third route, removing `object_id` from the scope through a model round. For SC-1 I compared physical-trace and durable-witness producers for the pre-START cuts. That is three design comparisons, seven variants in all, evaluated analytically only.
