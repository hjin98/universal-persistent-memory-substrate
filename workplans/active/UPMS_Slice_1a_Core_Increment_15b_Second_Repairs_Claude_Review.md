# UPMS Slice 1a-core Increment 15b Second Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude (Anthropic family), model Opus 5.5 (`claude-opus-5-5`). This is the independent review, from outside the author's family.
- **Harness:** Claude Code, read-only subagent. I wrote nothing and ran no tests, programs, PostgreSQL or mutants. I used only reading, grep, `sha256sum` and `git log/show/diff`.
- **Date:** 24 November 2026.
- **Subject:**
  - commit `314b7588e1967b7706690b405cbd70a2e68226e0`, which follows `75a14a5` in `.dev/wt15b`;
  - HEAD is at `314b758`, with no tracked modifications;
  - I read it against `75a14a5`, Astra's round-two review, my own round-two review and Claude's brief `.dev/runs/s15br2/brief.md`.

## 2. Files and hashes checked

The round-three request itself: `e934625a8aff330ee72c26724c60848f53e9575b1df29aa2cb3553f3760fad77`, which matches.

**All 30 rows of the request's table match (`sha256sum -c`); there are no mismatches.**

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15b.md` | `cd822f075fbf414f3036155a7effada454777471d41558d872065c3092054ef6` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Claude_Review.md` | `4d9509e840416807370c0bf26fdcd11bae9cc05fb2241ef921f3d27d8bc9e9ee` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Astra_Review.md` | `e807ac7b4586862f116dbade61e08dadcf7173e50e27df05b9af443d6e5d5e78` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15b_Repairs.md` | `7b2016226f780b0fe50c2ff86c954f36c7a25e26bee3ab98325a012292237284` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Repairs_Claude_Review.md` | `c57bf177b64ea351ee0e80717356f955f6784e04553c2887d40fb4a4d44434b6` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Repairs_Astra_Review.md` | `1615fb39221e5cc107ff1a12073345639b2290ce876b37fc84580855e0caf656` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `.dev/runs/s15br2/brief.md` | `643203d520021f8b183b88c01bc0e0ebf7b48e4f055ecf708f729427b4df1cdc` |
| `.dev/runs/s15br2/report.md` | `f2903b18689ba1e2b4b4c0d99ede2ff2a872583c89ad8f670a82bbbe7b8db75d` |
| `.dev/wt15b/src/upms/README.md` | `a617679f07432fe741d8132c7f6a0ec37be0465809f5ded4b7b5d444307e5d60` |
| `.dev/wt15b/src/upms/db/migrations/0018_replica_resync.sql` | `164fa64c10e64d97b13dfc78413c4edaf40c544bce4237ade47aea7bd94245d6` |
| `.dev/wt15b/src/upms/deletion.py` | `7e1bfd0c12f3e10b87bfecd82967f58637fac5efeacd89e5e944688d8d2479b6` |
| `.dev/wt15b/src/upms/keys.py` | `c22b18886a03a814da4fb86c92b9bcf656bef33c3fcd4aa373bf2d5fc166eba2` |
| `.dev/wt15b/src/upms/purge.py` | `e58c9f497f3dd2096e2a5121bdb56025c9baedce1bea42f27fdd2bea7a17dbc1` |
| `.dev/wt15b/src/upms/replica.py` | `5ba38b5508dac98d43a66db23df6e520ed7ea3987ec23e911880a20f94b1772e` |
| `.dev/wt15b/src/upms/replica_backup.py` | `663be060058ba73e136764f56aa18fab68d5cf14f895b84731f239927119fae1` |
| `.dev/wt15b/tests/README.md` | `568df10a3fbd34a2b6062a2ce02ee6b375b18506c4f4004217a746168a77b1e8` |
| `.dev/wt15b/tests/review_mutants.py` | `8cff4fc37c41b4d83c35c9bb5a86efb445e4d8e87ff3e2754764ad08a63491f9` |
| `.dev/wt15b/tests/test_replica.py` | `13d26cf0500414095001d896b94eab12d789af2653f0a82dd6ad5e766a9692ad` |
| `.dev/wt15b/src/upms/capture.py` | `800f09316300f909093075ace95baa4621582f456cc435b093521699c5da62b0` |
| `.dev/wt15b/src/upms/lifecycle.py` | `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5` |
| `.dev/wt15b/src/upms/archive.py` | `d367251151a7d503863ce45a2cda70a6a452a9f8f381bb4c22a9b0e6a1ebeb13` |
| `.dev/wt15b/src/upms/backup.py` | `b77fe1dd214a921c8e16c8221a1aeb4e7b037d6435b34e8d7ec120a3b49d9c67` |
| `.dev/wt15b/src/upms/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` |
| `.dev/wt15b/tests/pgcluster.py` | `2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e` |
| `.dev/wt15b/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

## 3. SERIOUS CHALLENGE

**None new.** SC-I15B-01 stays open with the D4 owner, merged with SC-I14AR-C01, in the enlarged scope stated in my round-two record:
- in `replica` mode, no deletion completes while physical bases or WAL continue;
- the containment bound also concerns the live cluster.

**One clarification for the owner.** While the replica is disabled, PostgreSQL's archive command keeps spooling WAL. Each segment is a `primary_spool` row with a lower bound of 0. So the same non-termination also holds in the disabled state whenever archiving stays configured. It is not specific to an enabled replica.

## 4. Disposition of round-two findings

| Finding | Disposition | Basis |
| --- | --- | --- |
| **Astra F-15BR2-A01**, physical publication residue | **Closed** | See the analysis below the table. |
| **Astra F-15BR2-A02**, its in-scope parts | **Closed** | See the analysis below the table. |
| **A02**, the upgrade from `613b793` | **Scope decision sound** | See the analysis below the table. |
| **Claude N-1**, recorded and effective state | **Closed** | `_status` returns `state` (effective), `recorded_state` (stored) and `copies_may_exist`. `state` is `purged_live` exactly when the stored state is `managed_complete` or `complete` and some listed copy may exist. Otherwise `state == recorded_state`. The three fields are consistent in every combination I traced. The outside notice now follows the effective state, and the `c14b_hide_outside_notice` anchor was updated. Stored-state consumers still read stored rows: `copy_state`, `_completion`, `Attestation` and `resynchronized`'s selection. |
| **Claude N-2**, keys retired as a side effect of a purge | **Closed** | `_disabled_standby_hold` is shared by `inventory_copies` and `destroy_retired`, so the two agree. A result key retired while the replica is disabled is held until verified resynchronization, and the host test shows it. The rule over-holds in one case (R3-1 below). |
| **Claude N-3**, mirror copies listed for early-purged units | **Closed** | `secondary_copies` lists `mirror` and `mirror_staging` only if the deletion was unpurged, or purged at or after the first enable, and a unit existed by the disable. Otherwise it lists `standby` alone. `custody_window` now returns `first_enable`; with no history it is `(None, None, None)`, and the pilot is unaffected. The host test covers deletions recorded `complete` and `managed_complete` before the first enable, through disable and resynchronization. |

**A01 in detail:**
- **Named temporaries.** `_publish` creates `.tmp.<artifact>.<random>` beside the target. The random suffix of `NamedTemporaryFile` (characters `a-z0-9_`) matches `_artifact_name`, and `rpartition` keeps dotted names such as `W.age` and `base.age` intact.
- **Recognition in both catalogues.** `_spool_artifacts` and `_secondary_artifacts` map named residue to its artifact. A residue whose artifact has no live row gets a conservative row: WAL `[0, pos+1)`, snapshot or base `(-∞, ∞)`.
- **Verified removal before every exit.** Every exit path calls `_remove_artifact` (artifact, named partials and residue, then a directory sync and an absence check) before recording `verified_removal`. This covers `_remove_spooled` (primary spool and work-directory WAL), `_rotate` (secondary WAL, and bundle members including `cut.age`) and the spool rotation. Bundle directories are removed only when empty.
- **Unrecognized entries hold.** They create an unbounded `physical_residual` row per target, with no rotation date. That row exits only after a readable rescan and a directory sync. A missing repository (`FileNotFoundError`) never clears it.
- **Ordering.** Catalogues run under the commit lock plus the spool `flock`. `_finish` and `_send_wal` hold the commit lock, so a catalogue never observes a publication in progress.
- **Primary-side scratch.** `work/building-*` and `pending/` are covered by their bundle's staged rows (`(-∞, ∞)`). Both are cleaned before those rows can exit in an active tick, so this is not a gap.
- **Astra's legacy anonymous spool temporaries.** They are now held conservatively as unidentified.
- **Tests and mutants.** The process-death test (a real subprocess and filesystem, with a database double) checks the residue after a crash at `os.link`, its catalogue entry, the retry and a rotation that leaves the directory empty. The unidentified-file test checks the hold, the absent-repository case and the cleared exit. Mutants `c15b_r2_physical_residue_survives_rotation` and `c15b_r2_unknown_physical_files_unlisted` target exactly those.

**A02's in-scope parts in detail:**
- **(a) Status.** `deletion_status` no longer reports `managed_complete` or `complete` while any listed copy, unresolved entry or archive staging may exist, whatever its kind; `secondary` is included.
- **(b) Resynchronization.** `purge.resynchronized` now also takes deletions recorded `managed_complete` and `complete`. It recomputes which copies may still exist and exits only the surfaces it verified. It keeps mirror names while the mirror still has a copy, and still exits the standby, whose replay is verified by `verify()` and by the transaction's admission.
- **A latent defect, also fixed.** At `75a14a5`, `copy_state` returned `purged_live` for a `managed_complete` row with a new copy that may exist, and `_completion` would have written it back, regressing the stored lifecycle. It now returns the stored state, so the lifecycle stays forward-only (D4 §12.6). Mutant `c15b_r2_moves_recorded_state_backwards` covers this.

**The upgrade scope decision in detail.**
- No persistent database has ever had `replica_enabled = true`. The replica binding exists only behind `--test-replica`, in ephemeral per-test fixtures, and the pilot binds archive mode.
- So no real database can carry the false completion that Astra traced. That trace also exists for databases written by 15a-era code, where L-6 did not yet exist, under the same condition.
- For any real schema-17 database, which is archive mode with no replica history, migration 18 only:
  - creates `replica_resync`;
  - widens finished secondary base rows, of which there are none;
  - replaces `backup_inventory_kind_check`, which keeps the five kinds of `0002_backup.sql` and adds `physical_residual`. A residual row has a null `archive_id`, so `backup_inventory_archive_fields` holds, and `rotation_due` is nullable since 0002.
- Amending migration 18 in place is sound because it has never been applied to a persistent database.
- **Recommended wording:** I-168 should state the actual criterion, "no persistent database has ever had a replica enabled", rather than naming a commit. That covers any 15a-era development database as well.

## 5. New findings

All are Low and non-blocking.

### R3-1 (Low, liveness): side-effect keys over-held after a verified resynchronization

**Location:** `keys.py`, `_disabled_standby_hold`, the last line: `return verified_at is None or unused is None or unused >= verified_at`.

**Counterexample:**
1. Disable the replica at d. Re-enable it, and resynchronization is verified at v.
2. While the replica stays enabled and synchronous, a result record R created before v cites unit U.
3. Delete U at a position u greater than v. The purge retires R's key.
4. `disabled_standby_may_hold(created_R)` is true and R has no deletion copy, so `unused >= verified_at` holds R's key indefinitely, until another disable and resynchronization cycle.
   - The inventory reports a replica copy, so it agrees with the destruction, but the hold is unnecessary.
   - Every commit after v is confirmed by standby replay, so the later destruction would replay too.

It is safe-side, and effectively subsumed by SC-I15B-01 while physical backups run.

**Repair:** for keys without a deletion copy, `return verified_at is None`. Until v, the wrapped form on a lost disabled standby cannot be cleared. After v, every destruction replays synchronously.

### R3-2 (Low): an unrecognized physical file on a lost secondary can never exit

**Location:** `deletion.py`, `Attestation`, refuses `physical_residual` (`forbidden{managed_copy}`). `replica_backup._catalog_secondary` returns on `FileNotFoundError` without clearing.

**Counterexample.** An unrecognized entry exists in the secondary repository root, for example `lost+found` when the root is a dedicated filesystem, or any foreign file. Then the secondary is lost for good (BK-5 (r2)). The residual row (`(-∞, ∞)`) can now never exit, by rescan or by attestation. That contradicts D4 §12.6's attestation exit for a disabled or unreachable secondary's copies, and it holds every deletion and key.

While the secondary is reachable, `lost+found` alone also keeps the residual permanent. Under continuous archiving the effect is subsumed by SC-I15B-01.

**Repair:**
- Allow the owner's attestation of a `physical_residual` whose target is unreachable or disabled.
- Optionally, ignore an empty `lost+found` directory.

### R3-3 (Low, availability)

**Location:** `replica_backup._catalog_secondary` treats only `FileNotFoundError` as absence.

**Effect.** Any other listing error raises out of `spool_custody`, for example `EIO`, `ESTALE`, `ETIMEDOUT` or `EACCES` on a remote mount. That aborts `_tick`, and also the purge `Controller`'s `_retire`/`_completion`, for every deletion. It is safe-side, since no exit is recorded.

**Repair.** Treat any `OSError` on the secondary listing like absence: keep the holds, record `last_failure`, and let the other custody decisions proceed.

### Tests and mutants

- **Status logic.** The effective-status unit test exercises `copy_state` and `_status` for the `secondary`, `base`, `archive` and `physical_residual` kinds. It uses a mocked connection whose ordered `side_effect` list is brittle against query reordering, but the claim is right.
- **Side effects and early purges.** The host tests for side-effect keys and pre-enable deletions are aimed at N-2, N-3 and A02 (b).
- **The seven new mutants:**
  - each removes exactly the repaired predicate or cleanup its intended test asserts;
  - `c15b_r2_status_hides_secondary_custody` restores the round-two base/WAL-only regression;
  - `c15b_r2_completed_secondary_exits_skipped` restores the `purged_live`-only selection.
- **Coverage gap.** No test covers R3-1's resynchronize-then-retire ordering.

## Decision

**PASS for increment 15b within its stated scope.** It is conditional on:
- the running full TCP suite and the 13-module Unix run at `314b758`, which include `SocketBarrier` and the replica host cases;
- every `c15b_` mutant being killed by its intended test.

**What I checked:**
- every hash;
- the full `75a14a5..314b758` diff;
- each exit path in `replica_backup.py` for residue;
- the catalogue rules for named and unidentified entries, and the lock ordering;
- `copy_state`, `_completion` and `_status` across every combination of stored state and copies;
- `resynchronized` for deletions recorded `managed_complete` and `complete`;
- `_disabled_standby_hold` against `inventory_copies`;
- the new `first_enable` bound;
- migration 18's constraints, and its effect on an archive-mode database;
- the new tests and mutants;
- the pilot path, where `custody_window` returns `(None, None, None)` and the repository is unbound.

**Open items.** R3-1 to R3-3 are Low and can be carried forward. C02 remains a stated limit before P-10 or any deployment. SC-I15B-01 remains with the owner.

## Closing questions

1. **Material findings.** Astra's A01 and A02 (in-scope parts), and my N-1 to N-3, are closed. The upgrade scope decision is sound; I-168 should state its criterion as "no persistent database has ever had a replica enabled". R3-1 to R3-3 are Low. SC-I15B-01 is unchanged, with the clarification that it also holds while the replica is disabled and archiving stays configured. I launched no tools or agents beyond read-only shell commands.

2. **Realized results and null envelope.** I produced, ran and reviewed no realized results this round, prepared no gate evidence, and did not read this round's run logs.
   - **Examined:** the source and tests at `314b758` that this round changed, and the context paths they call (`_completion`, `_tick`'s ordering, `_finish`, `_build`'s scratch, the constraints in `0001`/`0002`); Astra's round-two review; Claude's brief and Sol's report.
   - **Not examined:** executing migration 18, PostgreSQL replay, `flock` behaviour against the real archiver, filesystem behaviour on remote mounts, and mutant outcomes.

3. **Variants.** None. I evaluated no analysis, pipeline, model or parameter variants, and made no changes.

4. **D1/D2 authority.** My judgments rest on D4 0.51 (§§12.6, 14.3, 14.5 and 15) and core 6.29 §12.7, not on D1 1.22 or D2 1.11 directly. My round-one search of `history/SEMANTIC_EVOLUTION.md` and of the D1 and D2 ratification records found no recorded tension bearing on deletion, replica or key destruction. This round raised no new reliance on D1 or D2, and I could not reach anything outside the repository.
