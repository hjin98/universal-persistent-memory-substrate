# Focused cross-family review of UPMS migration contract proposal 0.9: recovery delta (F-CL08-01/02)

14 December 2026 · Claude Opus 5.5 (Anthropic), fresh context, no tools · Author of 0.9: Codex (OpenAI)

**Reviewed artifact:** `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_9.md` · SHA-256 `eb20897c13cccb8fba6b7f078a3ff7761896a6a50576eba8c425e656528530c4`

**Verdict for the bounded delta: NO-PASS.** There are two Serious Challenges. Neither reopens a decision the owner has already made.

## 1. Scope, inputs and limits

**Scope.** F-CL08-01, F-CL08-02 and their direct consequences, which the brief names as four checks:
- separation of the pre-attempt archive from the guard archive;
- rejection of suspect state;
- log proof before corrected staging;
- the credential boundary for both the original and the replacement.

**Inputs read.** Only the excerpts supplied:
- 0.9: lines 1–24, 45–79, 100–130 and 146–187, plus 217–222;
- the 0.8 review: lines 34–116;
- the owner direction on the recovery build and archive scope;
- D4 0.77 §§5.4, 14.4 (steps 1–3 opening) and 14.7;
- `restore.py:368–428`;
- `restore_command.py:437–494, 628–649, 748–769`;
- `daemon.py:272–301`.

**Not supplied.** M1, M2 apart from its table tail, M6, the start of M7, §14.5, and these code paths:
- `authenticator.start`
- `credentials._write_secret`
- `credentials.remove_stale_pending`
- `restore._complete`
- `restore._load`
- `cleanup_retired`
- `_scratch`
- `guard_archive`

Findings that depend on these are marked as inference.

**Hashes.** I could not recompute them. Every hash above is quoted from the brief.

**Tools and agents.** None. I made no tool calls, used no subagents and ran nothing.

**Realized results.** None were supplied. MIG-1 to MIG-7 are text only. This review covers the text design and the supplied code. It makes no claim about any implementation, qualification or executable result.

**Owner status.** The following are recorded as owner direction (direction file, lines 5–6; 0.9, line 12):
- the isolated reader;
- recovery by a corrected build only;
- refusal of plans with states the archive cannot represent.

This review does not adopt them, ratify the contract or accept the increment.

## 2. What the delta establishes as text design

**Route A (in-place forward continuation) is closed.**
- 0.9 line 56 makes an implicated committed state REJECT for serving and for continuation in place.
- Only the same plan may resume, and only with a positively classified benign interruption. An unclassified failure goes to the corrected restore.
- A corrected build may only read suspect state through the custody reader. It may not extend that state.

**The in-place recovery input is bound to the original cut.**
- Line 56 binds the archive's identity, digest and cut in the same synced `migration_started` publication as the plan digests. This also repairs F-CL08-06.
- Line 110 requires the corrected build to load that archive. It refuses any later cut and the guard "even if it passes format and signature checks".

**The surviving log must show no advancement.** Line 110 compares the surviving head with the pre-attempt witness and refuses on any unexpected advancement. The replay order is fixed: replay at the source version, then the corrected migration.

**The credential deferral matches the supplied code.**
- `restore_command.py:460` always passes `stage_only=True`.
- `restore.py:416` then skips `complete_renames`, so the pending secrets stay in the stage's `CredentialPlaces` (`restore_command.py:456`).
- `_provision_pending` (`restore_command.py:477–490`) writes only pending names into the target places. It runs only after `_stage_archive` returns.
- Before that point, any failure leaves the live final credential files untouched. A fresh re-authentication against the original remains possible.

**Startup activates the replacement's credentials, not the staging process.** Both paths in `daemon.py:278` and `daemon.py:298` call `authenticator.start` before canonical work. The ordinary staging process does not activate credentials, contrary to the reading 0.8 relied on. *Inference:* the rename behaviour inside `authenticator.start` was not supplied.

## 3. Serious Challenges

### F-CL09-01 · SERIOUS CHALLENGE · The guard archive is a restorable, signed archive of suspect state, and only the in-place path refuses it

**Earliest owners:**
- D4 contract owner (M7.3, M7.4, distinct-target paragraph);
- restore owner (§14.4 entry points);
- product owner, if suspect state may be served under containment.

**Locators:**
- Line 109: the guard reuses "the ordinary logical archive format, encryption, signing".
- Line 107: every durable state must be representable "as complete declared versions by the current archive format". The guard of state N.2 is therefore loadable by design.
- Line 110: the refusal of the guard as recovery input is stated only on the in-place corrected path.
- Line 116: "the **existing distinct-target restore** remains available", with no restriction on which input it uses.
- Line 56: an implicated state is REJECT "for serving".

**Counterexample (F-CL08-01, route B through a different entry point):**
1. Batch 2 commits a well-formed loss of a restriction (N.2). Batch 3 fails deterministically.
2. M7.3 writes guard G at N.2, signed with the kit key.
3. The pre-attempt archive is lost, or the live-owner proof cannot be completed. Line 116 then offers the distinct-target restore.
4. The operator selects the newest valid archive, which is G.
5. The distinct target has no access to the original journal, so nothing identifies G as post-failure.
6. The corrected build loads N.2. Its reader profiles cover B1's reachable states by design (line 110). It runs the corrected migration, and the instance opens under unproven containment with the restriction still missing.

The containment warning that "restrictions may be lost" describes the cut gap. It does not describe a known-defective migration output. The same path exists for any later archive restore by any build that READs or MIGRATEs N.2.

**Minimum repair (one of the following, recorded as a decision):**
- (a) Make the guard identifiably custody-only. Every restore entry point (logical, physical, in-place, distinct-target) must then refuse it as service input, while test or forensic restores may still read it. The marker could be a signed manifest field naming the attempt and `suspect`. The owner should confirm whether that counts as a new archive format under direction line 6.
- (b) Have every restore entry point refuse B1's intermediate versions as service input once a plan is known to be implicated. This means a REJECT rule in the corrected build's §5.4 table for those versions, which is the F-CL08-01 repair step 2 applied across entry points.
- (c) Record, as an owner decision, that serving suspect state on the distinct-target path is accepted under containment.

**MIG-6 counterfactual:** restore G on a distinct target with the corrected build and require a refusal.

### F-CL09-02 · SERIOUS CHALLENGE · "Use the existing `stage_only` route" defers replay until after the exchange, which contradicts the staged order and leaves the published restore state unbound

**Earliest owners:**
- D4 contract owner (M7.4);
- restore owner (`stage_loaded`, the `_complete` phase, startup).

**Locators:**
- 0.9 line 110: "Use the existing restore replay, credential replacement and publication path", then replay, then the corrected migration in staging.
- Line 112: "Treat all replay, corrected migration and registry validation as part of preparing the staged load. Use the existing `stage_only` route".
- `restore.py:424–425`: with `stage_only`, the function returns `{"state": "replaying"}` without calling `_complete`.
- `daemon.py:282–285`: the replacement's startup runs `recovery._complete` for a `replaying` row.
- `restore_command.py:467–472`: the only supplied staging replay is the test path, with `scratch=True`.

**Counterexample.** Follow the text literally with the existing route:
1. `stage_only` loads the archive and leaves `restore_state` at `replaying`. No replay has happened.
2. The corrected migration runs over the unreplayed source.
3. Registry validation passes, and the exchange happens.
4. The replacement's startup runs `_complete` and replays source-version log entries against the corrected schema.

This is the cross-version order that F-CL08-03 found unqualified. It is also a load-bearing step that runs after the "validated" exchange.

A different implementation calls `_complete` in staging without `scratch`. Whether that moves the row to `open`, touches places outside the stage, or relies on daemon-only fallbacks (`daemon.py:286–295`) is not shown. That would decide whether startup replays a second time, and whether startup still completes the renames through the `pending is None` branch (`daemon.py:298`).

The design intent of 0.9 is clear. The mechanism it names does the opposite, and the state carried across the exchange ("carry the restore proof through the exchange", line 112) is not specified.

**Minimum repair:**
1. Bind a staging replay step that is non-serving and not a scratch run, under the proven-log proof.
2. Name the `restore_state` value the replacement is published with.
3. State that the replacement's startup only completes credential renames and the serving gates, and never replays.
4. Bind what happens if staging replay hits `recovery_log_unavailable`: refuse before the exchange, with the original intact.

**MIG-6 counterfactuals:**
- the replay is deferred to startup;
- a double replay;
- the startup renames still run when the published row is `open`.

## 4. Other findings

| ID · severity | Locator | Gap | Minimum repair · owner |
|---|---|---|---|
| **F-CL09-03 · Medium** (Serious if §14.5 makes copy accounting part of the erasure guarantee) | Line 56: "build and verify it under the stopped-instance read-only custody before permitting writes"; line 109 accounts only for the *guard's* keys and copies | A pre-attempt archive built in the window cannot write inventory or pin rows. The source is read-only while `prepared`, and "write while prepared" is a counterfactual. That archive then holds keys and copies that key disposition and the copy rules may never see. This holds whether the migration succeeds or fails. §14.5 was not supplied, so this is an inference. | Require an archive already in inventory, or define where the newly built archive is recorded. That could be the first migration transaction, or the journal with reconciliation at publication. · D4 contract owner, restore/backup owner |
| **F-CL09-04 · Low** | Line 112; `restore_command.py:487–490` | The new secrets move from the stage into the live owner directory by write and then `unlink` of the origin. Neither the text nor the supplied code shows the destination being synced before the exchange. A crash after a durable exchange could leave the replacement with hashes but no secret, and recovery would need another kit restore. §14.7 says "durably", but `_write_secret` was not supplied. | State in the text that every pending file and its directory are durable before the exchange. Add a crash point at that location to MIG-6. · restore owner |
| **F-CL09-05 · Low** | Line 110, "pre-attempt journal witness"; line 56 lists the fields recorded atomically | The surviving-log head is not named among the `migration_started` fields. The witness can only be derived from the archive's decision-closed prefix. | Name the head position and hash in the atomic record. · D4 contract owner |
| **F-CL09-06 · Low** | Line 112: renames at startup "as required by §14.7"; §14.7 line 903 says renames happen "when the load completes" | In-place restore already defers renames to startup (`restore_command.py:460`). §14.7 allows startup completion only as crash recovery. This is a deviation from §14.7 that the restore owner should accept explicitly rather than have it cited as compliance. | Record the deviation. · restore owner |
| **F-CL09-07 · Low** | Line 56: resume "on the same qualified plan" | The plan identity is the set of migration digests. A different build with the same digests but different engine code could resume if a failure is misclassified as a benign interruption. "Implicated" is not defined. Route A otherwise stays closed. | Bind the build identity into the resume condition, or state that this is accepted. · D4 contract owner |
| **Carried · F-CL08-09** | `restore_command.py:646` | `cleanup_retired` under `archived` is still not supplied. If it deletes the retired original, the original journal and log leave custody right after the exchange, which contradicts line 114. | Supply and bind it. · restore owner |

## 5. Variants tried

These variants found no gap:
- B2 resumes in place over N.2 (refused at line 56);
- B2 restores in place from G (refused at line 110);
- a corrected-stage failure before `_provision_pending` (old credentials still authenticate);
- a failure after `_provision_pending` and before the exchange (the old final files are unchanged, and `remove_stale_pending` clears them on the next restore);
- an interruption after the exchange and before the startup renames (the pending files carry the restore id, and both `daemon.py` branches call `authenticator.start`, subject to inference);
- surviving-log advancement during the window (refused).

These variants found the gaps above:
- distinct-target restore from G (F-CL09-01);
- the literal `stage_only` order (F-CL09-02);
- a crash after the exchange when the pending files are not durable (F-CL09-04).

## 6. Summary

As text design, F-CL08-01 is repaired on the in-place path. F-CL08-02's credential boundary is repaired, and the supplied code agrees with it. It remains a NO-PASS because the suspect guard can still reach service through other restore entry points (F-CL09-01), and because the named mechanism places replay after the exchange (F-CL09-02).

Owed before acceptance:
- implementation and qualification of the isolated reader, the staging replay and the startup completion;
- the MIG-6 evidence for all of the above;
- the owner decisions listed in 0.9, lines 220–222.
