# UPMS Slice 1a-core Increment 15b Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude (Anthropic family), model Opus 5.5 (`claude-opus-5-5`). This is the independent review, from outside the author's family.
- **Harness:** Claude Code, read-only subagent. I wrote nothing and ran no tests, programs, PostgreSQL or mutants. I used only reading, grep, `sha256sum` and `git log/show/diff`.
- **Date:** 24 November 2026.
- **Subject:**
  - commit `75a14a5071ae88d3f0650e3313eed1acb09ca04a`, the repair commit, which follows `613b793` in `.dev/wt15b`;
  - HEAD is at `75a14a5`, with no tracked modifications;
  - I read it against `613b793` and against both first-round reviews.
- **Astra's first-round review:** I read it as this round's request allows. I judged A01 to A04 and their repairs myself.

## 2. Files and hashes checked

The round-two request itself: `7b2016226f780b0fe50c2ff86c954f36c7a25e26bee3ab98325a012292237284`, which matches.

**All 34 rows of the request's table match (`sha256sum -c`); there are no mismatches.**

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15b.md` | `cd822f075fbf414f3036155a7effada454777471d41558d872065c3092054ef6` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Claude_Review.md` | `4d9509e840416807370c0bf26fdcd11bae9cc05fb2241ef921f3d27d8bc9e9ee` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Astra_Review.md` | `e807ac7b4586862f116dbade61e08dadcf7173e50e27df05b9af443d6e5d5e78` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `.dev/runs/s15br1/brief.md` | `3757a1a72bd0cbfee60376467263e157b109a70c457916d117ecdbd5c314e2e5` |
| `.dev/runs/s15br1/report.md` | `acba144bec396c77258e908c65675be03c988b8a5574ebd294ddabd90f4f771d` |
| `.dev/wt15b/src/upms/README.md` | `10a0da5d7164a0aac9f1d63fa72d55052cd9cb3388cbd1265c73d2e0967d3368` |
| `.dev/wt15b/src/upms/daemon.py` | `048c53254e1375b1d239f22899f73042bab4df8c455d38d3117db674ec6cda03` |
| `.dev/wt15b/src/upms/db/migrate.py` | `46f8527eb1c64258b945fc650782161addc8ad17d287e543bb781d6678a4323b` |
| `.dev/wt15b/src/upms/db/migrations/0018_replica_resync.sql` | `1f5bf64c8d5b6a10d22599d7c0ace12c724c794cd946d5acb3b41e65319fda19` |
| `.dev/wt15b/src/upms/deletion.py` | `e61a7751c02a253bed900c4617a1f819702d40fd9e45668259e47ca58e09938f` |
| `.dev/wt15b/src/upms/keys.py` | `246e82f26d828e92ddbad5d7de06ced9e357e479dc1d66b8689a2883e22fb8c8` |
| `.dev/wt15b/src/upms/mirror.py` | `ec74fb3ed5a72921208f4f492d511305a37bf8c5a67257a3b039c9ed821b4188` |
| `.dev/wt15b/src/upms/objectstore.py` | `a31cfc7ae725a82b0b692fa9eaf9d24ad5b7b07badddb415bb67a434c21171a8` |
| `.dev/wt15b/src/upms/purge.py` | `3817b238e416186aa32a8bfc0e8fddc1df5933405e9c52f57550ccd3d90ea493` |
| `.dev/wt15b/src/upms/replica.py` | `12520780e92b9157fb83076e159474f04def8da9042363a480acea6ae53fc41f` |
| `.dev/wt15b/src/upms/replica_backup.py` | `ae1d123a8cf1fbf237b38c65e955ced3275105b4543e3d1bd48cd2a4c2642510` |
| `.dev/wt15b/src/upms/restore.py` | `6890daf52383e7e9d81504343a4a12627343d21c8e726050acfdc34fed7252e9` |
| `.dev/wt15b/tests/README.md` | `c3a3f2ce532c1196bcd6f1fb3956d33b014a0c1ff967d5f1ff32ad618f86dda3` |
| `.dev/wt15b/tests/review_mutants.py` | `8987ba61c9e7d049986e8aa12a8d96423faf3e3f7338313bac2bdc11e26dfa60` |
| `.dev/wt15b/tests/test_lifecycle.py` | `23c5a765c89af62ac2ea37025562b69fadb9388fe16ff3daa9e8251ce2d184b5` |
| `.dev/wt15b/tests/test_migrate.py` | `adc0a7072e30a047de11d62c0d34d79a8bd2ac23141faea509ad80888741afbe` |
| `.dev/wt15b/tests/test_replica.py` | `5eef57826ca1db8e79de0bf84a893d07c19efad359f3c155054888efa077ad35` |
| `.dev/wt15b/src/upms/capture.py` | `800f09316300f909093075ace95baa4621582f456cc435b093521699c5da62b0` |
| `.dev/wt15b/src/upms/lifecycle.py` | `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5` |
| `.dev/wt15b/src/upms/archive.py` | `d367251151a7d503863ce45a2cda70a6a452a9f8f381bb4c22a9b0e6a1ebeb13` |
| `.dev/wt15b/src/upms/backup.py` | `b77fe1dd214a921c8e16c8221a1aeb4e7b037d6435b34e8d7ec120a3b49d9c67` |
| `.dev/wt15b/src/upms/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` |
| `.dev/wt15b/tests/pgcluster.py` | `2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e` |
| `.dev/wt15b/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

## 3. SERIOUS CHALLENGE

**SC-I15B-01 stays open with the D4 owner, merged with SC-I14AR-C01, as both reviews sustained it.** The README now records my round-one addition. Option (a) of question 9 covers physical backups only if pending wrapped forms stay outside the PostgreSQL cluster whose bases and WAL are shipped, and any resolution needs a real byte-containment bound.

**The repairs enlarge its practical scope, and the owner question should say so.**
- With physical bases at `[0, cut+1)` and WAL at `[0, pos+1)`, every base and segment taken in `replica` mode lists every unit that ever existed before it.
- So in `replica` mode with physical backups:
  - no deletion reaches `complete` while backups continue, which extends the earlier problem of keys never being destroyed;
  - `deletion_status` shows every previously completed deletion as `purged_live` after the next base.

That behaviour is the honest consequence of Claude's conservative principle and the physical facts Astra cited. It belongs to the owner's question, not to 15b.

**One further point for the owner.** By the same physical argument, the primary's own live cluster files, and an enabled standby, hold historical tuple bytes after purge until they are vacuumed and overwritten. A real bound therefore concerns the live store as much as its copies. Under D4 §15 that is a stated limit ("erasure not claimed"), not a 15b defect.

I raise no new SERIOUS CHALLENGE.

## 4. Disposition of first-round findings

| Finding | Disposition | Basis |
| --- | --- | --- |
| **C01 / A02**, post-disable custody on a streaming standby | **Closed** | See the analysis below the table. |
| **A01**, publication temporaries | **Closed** | `ObjectStore.remove` deletes `unit` and every `.tmp.<unit>.*` in its shard, then fsyncs and re-checks; it raises `OSError` if anything remains. `remove_staged` re-checks the same way. Temporary names are `.tmp.{unit}.{hex}`, and the trailing dot makes the prefix unit-exact. Both stores use these primitives. `has_copy` (committed, staged or temporary) drives `mirror.current` and `purge.resynchronized`. Purge and publication are both under the commit lock. Tests cover residue on both nodes before expiry, unit scoping, and the resynchronization path. |
| **A03 / C06**, WAL spool custody | **Closed** | `spool` stages `.partial.<name>` and links it under an exclusive `flock`. `_catalog_spool` inventories every spool name, partial names included, as `primary_spool`, `[0, pos+1)`, under the same `flock` plus the commit lock. That runs at every tick, disabled or not, and before `Controller._retire` (key destruction and `_completion`). The decisions that depend on custody therefore always see the spool. Primary and secondary custody exit separately: `_exit_spool` after shipment, `_rotate_spool` at 7 days even while disabled, which also bounds spool growth. The only residue is that `deletion_status` can omit a newly spooled segment for at most one tick. That is a read, not a decision. |
| **A04**, physical base containment | **Closed, as a conservative choice** | `_finish` sets `[0, cut+1)` for bases and keeps `[cut, cut+1)` for the payload and key snapshots. Those are logical: they hold only live references, and inventory rows whose state is not `destroyed`. Migration 18 widens existing finished base rows; staged rows were already unbounded. The test lists a base taken after a unit is purged and its key destroyed. The consequences are recorded in I-164 (the display moves back to `purged_live`). See §3. |
| **C02**, commit lock held across store-proportional work | **Recorded as a limit, honestly** | I-162 and I-164 name `retry_replica`'s mirror scan, WAL shipment, the snapshot's payload copy and bundle publication. The not-yet-implemented list requires the repair before P-10 or any replica deployment. Nothing in 15b's functional scope depends on it. The round adds a little more under the same lock: the spool `flock` is taken with the commit lock, so PostgreSQL's archiver can wait while `_send_wal` encrypts, and `retry_replica` may run `mirror.current` twice. The P-10 repair should cover these as well. |
| **C03**, a pending deletion withdrew the `replica` row | **Closed** | `mirror.tombstones` excludes tombstones whose deletion (`request_id` = `deletion_id`) is still in `LIVE_STATES`. These remain visible as `purge_debt.mirror_objects`. The test checks that a healthy replica keeps its `replica` row while a deletion is pending. A deletion purged while disabled is past the live states, so the resynchronization purge still applies to it. |
| **C04**, a replica binding without a mirror | **Closed** | The CLI requires `--test-replica-mirror`, or an explicit `--test-replica-core-only`; there is a test and a mutant. |
| **C05**, a disable marker at the head | **Closed** | `>=`, with a BK-3 case and a mutant. The existing marker mutant's anchor was updated. |
| **C07**, physical-backup failure was invisible | **Closed** | `status` and `backup_status` now carry `physical_backup.current_cut` (the newest current base before its rotation date) and `last_failure` (in memory, from this daemon). There is a test and a mutant. That a restart forgets `last_failure` is acceptable, since `current_cut: null` still shows that no cut exists. |
| **Test note**, V-16's gap check | **Recorded as a limit** | I-164 states that the 60 s setting is checked by configuration only. |
| **T02 (c)** poll race | **Closed, pending the Unix run** | See the paragraph below the table. |

**C01 / A02 in detail:**
- `replica.custody_window` returns the latest disable position and the verified position for that exact disable, read from `upms_meta.replica_resync`.
- `disabled_standby_may_hold` lists a unit when either:
  - it was created at or before the disable; or
  - no verified resynchronization has followed that disable, or the unit was created before it.
- Units created after the disable list `standby` only. This is right, since `pending_copy` is `None` while disabled.
- The predicate is shared by `deletion.secondary_copies`, `keys.inventory_copies` and `destroy_retired` (through `unit_secondary_copies`).
- **The exit is verified:**
  - `purge.resynchronized` runs only when `mirror.current` holds and `replica.status == "core_synchronized"`;
  - its record transaction's admission confirms standby replay;
  - it records `(disable, verified_position)` only for a later disable.
- I traced multiple disables, a resynchronization interrupted at a skipped deletion, a deletion purged after re-enable, and a key destroyed before the disable; each is correct.
- The BK-5 (r2) variant forces asynchronous replay of a capture made after the disable, halts the standby, and checks that the listed standby and the pending key remain until attestation. The offline boundary test and its mutant kill the predicate `created <= prior`.

**T02 (c) in detail:**
- The wait now observes the committed replacement (`canonical.record.prior_revision = target`) instead of polling `get_history` through a release that the barrier can rightly fence.
- That is the same event as "the history shows more than one revision".
- The claim is unchanged and still asserted: the mutation is still pending during the partial send, the owner's exit aborts the right, the exposure row names the target, and the child has no further output.
- `SocketBarrier` needs Unix sockets, so this is unverified until the pending Unix run.

**Migration 18 is sound:**
- **The new table.** It creates `upms_meta.replica_resync` with:
  - a tenant primary key that references `upms_meta.tenant`;
  - `CHECK (verified_position > disable_position)`;
  - the grants that `upms_core` needs for `INSERT … ON CONFLICT DO UPDATE`.
- **The data update.** It widens only finished secondary base rows (`NOT upper_inf`).
- **On an existing pilot database** there are no physical rows, so the migration only creates the table, and `test_migrate` asserts the table exists.
- I did not execute it.

**Over-conservatism with no replica bound (the pilot):**
- `custody_window` returns `(None, None)`, and `unit_secondary_copies` returns `[]`.
- The `Controller` uses `nullcontext` when no repository is bound.
- The physical kinds that `_status`'s display regression checks do not exist without a replica.
- `ObjectStore.remove` and `remove_staged` now also clean temporaries and re-check, which is an improvement for the primary store too.
- I found nothing in the pilot that is newly blocked.

## 5. New findings

None of these blocks the decision.

### N-1 (Low): `deletion_status` reports a state different from the stored lifecycle

- **Location:** `deletion.py`, `_status`, about lines 761-764. A stored `managed_complete` or `complete` is reported as `purged_live` whenever a `base` or `wal_segment` copy may exist.
- **Counterexample:** in `replica` mode, a deletion completes, and the next daily base lists it. The status then returns `state: purged_live`, while `canonical.deletion.state` and every consumer of the stored state (for example `deletion.py:897`) see `complete`. D4 §12.6's lifecycle only moves forward.
- **Repair:** keep the recorded state, and add an explicit field or line, for example `physical_copies_may_hold: true`, with the copies listed. Alternatively, record the reading as the D4 interpretation pending SC-I15B-01.

### N-2 (Low, carried over from round one, which I missed)

**Problem:** keys retired as a side effect of a purge are not held by the custody of a disabled secondary.

**Location:** `keys.destroy_retired` checks `unit_secondary_copies(conn, tenant, subject)`, which finds deletions by `units @> [{"ref": subject}]`. But `purge._clean_fields` moves `refs + results` to `destroy_pending`: the keys of the result records whose `related_revisions` name the deleted units.

**Counterexample:**
1. The replica is disabled while the standby keeps streaming. Unit U, and a result record R that cites U, exist on the standby.
2. The standby is lost, and U is deleted and purged.
3. R's key has no deletion row naming R as a unit, so `destroy_retired` destroys it.
4. Meanwhile `inventory_copies` for R's key still reports the standby as a replica copy. Its `not copies` branch is true, so the inventory and the destruction disagree.

The deletion itself stays `purged_live`, since U's standby copy is listed, and erasure is not claimed. So the effect is limited to the inaccuracy of the key's `destroyed` state.

**Repair:** in `destroy_retired`, use the same hold as `inventory_copies`. Hold when `disabled_standby_may_hold(created, d, v)`, and either no deletion-scoped copy exists or one still `may_exist`.

### N-3 (Low, carried over): copies listed for deletions the secondary never held

**Location:** the `created <= prior` branch of `secondary_copies`.

**Counterexample:**
1. In archive mode, a unit is deleted and the deletion completes.
2. Later the owner enables, then disables, the replica.
3. Its deletion now lists `mirror`, `mirror_staging` and `standby` as `unreachable`, `may_exist`.
4. `purge.resynchronized` only revisits `purged_live`, so these copies leave only by attestation.

The mirror cannot hold that unit: resynchronization copies only live references. The standby arguably could, through A04's logic about historical tuples in its seed base.

**Repair:** list nothing for deletions purged before the first enable that preceded the disable, or at least omit `mirror` and `mirror_staging` for them. Also let `resynchronized` exit copies for deletions in `managed_complete` and `complete`.

## Decision

**PASS for increment 15b within its stated scope.** It is conditional on:
- the pending full TCP and Unix runs at `75a14a5`, including `SocketBarrier.test_T02c_X15_owner_exit_aborts_after_partial_write` and the replica host cases, which need Unix sockets;
- every `c15b_` mutant, 32 of them, being killed by its intended test.

**What I checked:**
- every hash in the request;
- the whole `613b793..75a14a5` diff, product and tests;
- the repaired paths against D4 §§8.2, 12.6, 12.7, 14.3, 14.5 and 15, and core §12.7;
- each first-round counterexample, Claude's and Astra's, retraced against the new code;
- the new tests and the eight new mutants, plus the two updated anchors: each removes or inverts the claim its intended test asserts;
- migration 18, and the behaviour with no replica bound.

**Open items:**
- **C02** remains a stated limit that must be repaired before P-10 or any replica deployment.
- **SC-I15B-01** remains with the owner, with the enlarged scope in §3.
- **N-1 to N-3** are Low. They can be carried forward or repaired at Claude's discretion.

## Closing questions

1. **Material findings.** SC-I15B-01 is unchanged but larger in practice: no deletion completes in `replica` mode while physical backups continue, and the bound also concerns the live cluster. The first-round findings are closed, except C02 and V-16's gap check, which are honest limits. N-1 to N-3 are new and Low. I launched no tools or agents beyond read-only shell commands.

2. **Realized results and null envelope.** I produced, ran and reviewed no realized results this round, and prepared no gate evidence. I relied on none of the reported runs; they are conditions.
   - **Examined:** the source and tests at `75a14a5` that the repair touched, and the context paths they call (`objectstore.publish` and `expire_staged`, `purge.Controller`, and `deletion._copies` and `_status`); both first-round reviews; the repair brief and report.
   - **Not examined:**
     - the execution of migration 18, PostgreSQL streaming, `flock` behaviour with PostgreSQL's archiver, and timing;
     - whether the T02 (c) wait terminates for redaction (`prior_revision` set by redaction replacements), which the Unix run will show;
     - mutant outcomes;
     - modules the repair did not touch, beyond what the changed paths call.

3. **Variants.** None. I evaluated no analysis, pipeline, model or parameter variants, and made no changes.

4. **D1/D2 authority.** My judgments rest on D3 core 6.29 and D4 0.51, with evidence 1.53 and profile 0.60, not on D1 1.22 or D2 1.11 directly. In round one I searched `history/SEMANTIC_EVOLUTION.md` and the D1 and D2 ratification records for recorded tensions on erasure, replica, deletion and key destruction, and found none bearing on this increment. The recorded debts F-D122-01 and F625-01 are referenced elsewhere and are editorial, as reported, though I did not open them in full. This round raised no new reliance on D1 or D2. I could not reach anything outside the repository.
