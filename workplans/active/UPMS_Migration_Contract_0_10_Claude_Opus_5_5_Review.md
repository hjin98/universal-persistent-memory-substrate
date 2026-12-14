# Focused review of migration contract 0.10, forensic and replay delta

**Reviewer:** Claude Opus 5.5 · 14 December 2026 · fresh, tool-free
**Candidate:** `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_10.md`, SHA-256 `440214d5ebe129a2e8b5f16cfd0f342dcd09532ce68a4a2a857e84b5522c6eb7`. This is the supplied value. I did not recompute it.

## Verdict: NOT READY (NO-PASS for design readiness of this delta)

- **F-CL09-01 has converged as text.** A distinct forensic envelope that every ordinary intake rejects is sound protective scope. What remains is implementation work and one placement gap (F-CL10-04).
- **F-CL09-02 has converged in its stated order but not in its realization.** The text names the "existing" load and production-replay path. The supplied `_load` and `_complete` cannot give a source-version replay that stays private before the corrected migration. This is one new Serious Challenge (F-CL10-01).
- **A second Serious Challenge is conditional on code that was not supplied.** The production-replay mode the text requires in the stage has effects outside the stage, and a failed stage can consume the proven path (F-CL10-02).

This review neither accepts the increment nor ratifies the §§14.4/14.7 amendments.

## Method and limits

- **Tools and agents:** none. No tool calls, no subagents, nothing run.
- **Realized results:** none supplied. MIG-6 and MIG-7 are text only.
- **Inputs reviewed:**
  - 0.10 excerpts (lines 1–27, 49–80, 102–141, 162–193, 225–235);
  - the 0.9 review (lines 40–124);
  - the forensic-guard direction;
  - D4 0.77 §§14.4 and 14.7;
  - code: `restore.py` (`_schema_admissible`, `_load`, `stage_loaded`, `_complete`), `restore_command.py` (`_stage_archive`, `_provision_pending`, `cleanup_retired`, `sweep_staging`, `_publish`), and `credentials.py` (`_write_secret`, `Authenticator.start`).
- **Not supplied, so findings depending on them are marked *inference*:**
  - the bodies of `migrate.migrate`, `_bind_restore_copy`, `restore_remote`, `instance`, `load_completed_restore`, `complete_renames`, `_retired`, and archive magic and signature parsing;
  - `daemon.py`.
- **Variants evaluated:**
  - (a) a 16c plan containing a non-DDL migration;
  - (b) an all-DDL 16c plan;
  - (c) a stage failure after production replay;
  - (d) a proof failure for an independent reason on the in-place path;
  - (e) uncertain exchange durability, both outcomes;
  - (f) a later in-place restore of the replacement;
  - (g) the forensic envelope at each ordinary entry point.

## Requested checks

| Check | Result |
|---|---|
| Forensic envelope unusable as ordinary input, with ordinary semantics unchanged | **Holds as text** (M7.3, line 112; line 119). Separate magic, signed `forensic_only` purpose, rejection before import at every entry point, and no embedded ordinary archive. Owed: the signature must cover magic and purpose (domain separation), older-binary rejection, and the record placement in F-CL10-04. The retained original directory is a second copy of the suspect state; nothing supplied lets a restore select it, but MIG-6 should assert that. |
| Qualified ordinary input plus log reconstructs the pre-migration state, including bookkeeping | **Sound as text** (M3, line 59), but it depends on facts not shown. If an archive's own inventory or copy record is not a logged canonical operation, every candidate shows an unlogged difference. Then `archive_guard_unavailable` is permanent and the path is vacuous. This must be qualified, not assumed. |
| Production replay completes privately before corrected migration, validation and exchange | **Fails against the supplied code.** See F-CL10-01 and F-CL10-02. |
| Pending credentials and active directory are durable; startup does not replay twice | **Mostly holds.** The stage publishes `open`, and the existing startup only runs `_complete` for a `replaying` row (0.9 review, `daemon.py:282–285`). `Authenticator.start` renames for a non-`loading` row (`credentials.py:241–245`). The new restore id differs from any old restore's id, so the pending files cannot be renamed on the old instance. One durability gap remains (F-CL10-05). |
| Old-instance custody survives the exchange | **Holds.** `_publish(archived=False)` writes `retain` (`restore_command.py:633–634`), `cleanup_retired` returns without unlinking (`612–613`), and `sweep_staging` skips the retained path (`623`). This has a liveness consequence (F-CL10-06). |

## Findings

### F-CL10-01 · SERIOUS CHALLENGE · The existing load migrates to the build's newest schema before loading data, so a source-version replay before the corrected migration cannot happen on the path the text names

**Earliest owners:**
- D4 contract owner (M7.4, line 113; the line 119 distinct-target claim);
- restore owner (`_load`, `_schema_admissible`, the reading I-41);
- migration owner (a version-targeted `migrate`).

**Locators:**
- `restore.py:150–152`: `_schema_admissible(m)`, then `migrate.migrate(admin_conninfo)` on the fresh stage, then a `--data-only` restore (`158–160`).
- `restore.py:143–144`: refuses with `schema_unsupported` if any migration above the archive's version is not `ddl`.
- 0.10 line 113: "Use the existing restore replay … path", then "source-version reducers", then "Run the qualified corrected migration on this replayed stage".

**Variant (a), the plan has a non-DDL batch.** This is the likely case, since MIG-6 stages a committed, well-shaped corruption of a restriction.
1. The corrected build's `_load` refuses the verified pre-migration archive with `schema_unsupported`.
2. In-place recovery is therefore unavailable.
3. For the same reason, the distinct-target restore of the safe archive that line 119 relies on is also unavailable.

**Variant (b), all batches are DDL.**
1. `_load` puts the archive rows directly into the corrected schema.
2. The "source-version" replay then runs over the corrected schema. This is the cross-version order F-CL08-03 found unqualified.
3. The "corrected migration on this replayed stage" is a no-op that has already run before replay.

*Inference:* `migrate.migrate` targets the build's newest version, as its call with no version argument suggests.

**Minimum repair:**
- Specify a stage load pinned to the archive's version: migrate only to the archive's newest version, load, run the source-version replay and finalization, then apply the corrected plan.
- Specify the source-version `instance`/registry mode that `_complete` needs at that version.
- Record this as a new restore mode limited to this path. It is an amendment to the accepted load interpretation, not "existing".
- State whether the corrected build's distinct-target restore of pre-16c archives is in scope.

**MIG-6 additions:**
- Require the stage registry to be at the source version during replay.
- Add a counterfactual in which load-time migration to the newest schema must be refused.

### F-CL10-02 · SERIOUS CHALLENGE (conditional on code not supplied) · Production finalization in the stage is not stage-limited, and a failed stage can advance the external log head beyond the original's surviving log

**Earliest owners:**
- D4 contract owner (M7.4);
- restore owner (`_complete`, `_bind_restore_copy`, `restore_remote`);
- recovery-log/§14.5 owner.

**Locators:**
- `restore.py:645–646` and `652–654`: a non-scratch run binds the configured remote copy before decisions and again before the restore record (`681–682`).
- §14.4 step 3: void and disposition decisions are appended during replay.
- 0.10 line 113 requires both "all writes limited to the stage" and a mode that performs the "publication duty" that scratch mode cannot.

**Counterexample (variant c):**
1. The staged production replay binds the remote copy and appends decision and `restore` entries for restore id X.
2. The corrected migration fails, so exchange is refused (line 113).
3. The off-site head is now beyond the original's surviving local log.
4. On retry, §14.4 step 2 no longer proves the surviving log, because its head is not at least every other head found.
5. The proven in-place path is permanently lost, and a later restore may replay a `restore` record for a replacement that was never published.

If the binding is instead deferred, nothing performs it after the exchange: startup only completes `replaying` rows.

**Minimum repair:** define a staged finalization in which all log, copy and marker effects stay in the stage. Then define a post-exchange owner that binds them before serving, under the same proof. Alternatively, record an owner decision that a failed stage forfeits the proven path. Apply the same review to the `targets=marker_targets` passed into `restore.begin` (`restore_command.py:450–460`).

**MIG-6 addition:** fail the corrected migration after staged replay, then verify that the remote head, the markers and the retry's proof are unchanged.

### F-CL10-03 · CHALLENGE · The "carry closed-unproven" branch has no consistent order on the staged path

**Earliest owners:** D4 contract owner (M7.4, line 115); restore owner; product owner.

**Locators:**
- Line 115: "carry the standard closed-unproven result and existing owner procedure".
- Line 113: publish only a validated `open` stage.
- §14.7 "What it establishes": acknowledgment needs the *new* owner credential.

**The conflict:**
- An unproven stage cannot reach `open` without acknowledgment.
- Acknowledgment needs credentials that are activated only after the exchange.
- Publishing at `closed_unproven` would publish an unmigrated replacement, which line 115 forbids.

F-CL10-02 makes this branch reachable. The outcome is fail-closed: the original stays in custody.

**Minimum repair:** either refuse the in-place path on any proof failure and name the route, or define staged acknowledgment with stage-local credentials.

### F-CL10-04 · CHALLENGE · Where the forensic record lives, and how it is isolated from ordinary bookkeeping, is unspecified

**Earliest owners:** D4 contract owner (M7.3, line 112); §14.5 inventory/retention owner.

**The gap:**
- "Record its identity, authenticated cut and key/copy custody" has no permitted location.
- The original is read-only, and a log append there would break the head binding of line 113.
- The replacement is built from pre-attempt state.

**Also unspecified:** whether the envelope enters the ordinary inventory, discovery, retention counts or unresolved-copy accounting. Ordinary archive semantics stay unchanged only if it does not.

### F-CL10-05 · MINOR · Pending-file durability falls short of line 115

**Owner:** credentials owner.

- `_write_secret` (`credentials.py:86–93`) runs `makedirs(exist_ok=True)` but syncs only the leaf directory. A newly created directory's entry in its parent is not synced.
- `_provision_pending` unlinks the origin without a directory sync (`restore_command.py:490`). This is benign but unordered.

This is a missing implementation, not a design contradiction.

### F-CL10-06 · CHALLENGE (owner consequence) · Retained custody blocks every later in-place restore

**Owners:** D4 contract owner (line 117); product owner.

**The consequence:**
- `_publish` refuses with `retained_replacement` while a retired marker exists (`restore_command.py:631–632`).
- Custody retirement "requires its own authority and evidence" (line 117) and is undefined.
- So the replacement has no in-place restore until a retirement procedure exists.

M3's "creates no upgrade veto" (line 59) is true for upgrades, but not for restores. Either list this in the line 235 owner consequences or define retirement.

## Evidence still owed (none supplied)

- **Load pinned to the source version and source-version replay:** the registry at each step, and the corrected migration applied after replay (F-CL10-01).
- **Containment of the staged finalization:** remote, log and marker heads unchanged after a stage failure, and a defined owner for binding after the exchange (F-CL10-02).
- **Reconstruction of the starting state:** the archive's own inventory and copy records shown to be logged and reconstructible, or the path is vacuous; comparison over permissions, restrictions, tombstones, history, and payload/key/copy custody.
- **Forensic envelope:**
  - rejection before import at logical, physical, in-place, distinct-target, discovery and test entry points, including after key and signature verification;
  - rejection by an older binary;
  - signature domain separation;
  - no effect on retention or inventory;
  - a retained original directory is never selectable.
- **Credentials:**
  - stage failure, then retry with the old credentials;
  - interruption after provisioning and after the exchange, then renames completed once at startup;
  - `load_completed_restore` returns the `open` row;
  - no second `_complete`;
  - parent-directory sync.
- **Exchange:** both outcomes of an uncertain exchange, resolved by active directory and marker before any sweep; the `retain` marker and the original journal and log observed on both sides.
- **Executable results:** every MIG-6 counterfactual in lines 163 and 166, with clause-deletion mutants, on the conforming assembly.
