# UPMS Slice 1a-core Increment 15b Fourth Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude (Anthropic family), model Opus 5.5 (`claude-opus-5-5`). This is the independent review, from outside the author's family.
- **Harness:** Claude Code, read-only subagent. I wrote nothing and ran no tests, programs, PostgreSQL or mutants. I used only reading, grep, `sha256sum` and `git log/show/diff`.
- **Date:** 24 November 2026.
- **Subject:**
  - commit `2802065`, which follows `9866448` in `.dev/wt15b`; HEAD is at `2802065`, with no tracked modifications;
  - I read it against `9866448`, Astra's round-four review, Claude's brief `.dev/runs/s15br4/brief.md` and Sol's report.

## 2. Files and hashes checked

The round-five request itself: `ff2b377d1cebded63ae56f55bc1a8023b339b7831f8aaabb5714b5f1120332ff`, which matches.

**All 32 rows of the request's table match (`sha256sum -c`); there are no mismatches.**

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15b.md` | `cd822f075fbf414f3036155a7effada454777471d41558d872065c3092054ef6` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Claude_Review.md` | `4d9509e840416807370c0bf26fdcd11bae9cc05fb2241ef921f3d27d8bc9e9ee` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Astra_Review.md` | `e807ac7b4586862f116dbade61e08dadcf7173e50e27df05b9af443d6e5d5e78` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15b_Repairs.md` | `7b2016226f780b0fe50c2ff86c954f36c7a25e26bee3ab98325a012292237284` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Repairs_Claude_Review.md` | `c57bf177b64ea351ee0e80717356f955f6784e04553c2887d40fb4a4d44434b6` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Repairs_Astra_Review.md` | `1615fb39221e5cc107ff1a12073345639b2290ce876b37fc84580855e0caf656` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15b_Second_Repairs.md` | `e934625a8aff330ee72c26724c60848f53e9575b1df29aa2cb3553f3760fad77` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Second_Repairs_Claude_Review.md` | `d55d80afbb285d4d2fa13666a6d0cbec991ee4b186ac5f318a6579ccd82e2c6e` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Second_Repairs_Astra_Review.md` | `9b996976ddc43e489c9a242c5f6b3229835e629881c90b46c39c6e3e10203c6e` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15b_Third_Repairs.md` | `2a2a5b590d529f5a64c59d7012f3dc8061d0da97f422a7038082ba6c8bda8cac` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Third_Repairs_Claude_Review.md` | `7a76d2ca22e06dd7a224fd54466ae0dbc3681274ccc6615013f23ed27cbc6c84` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Third_Repairs_Astra_Review.md` | `c5f9e368f16ea7d31d6a784ebf075a741d03495ffe9c39ec8d97a124ecb509c2` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `.dev/runs/s15br4/brief.md` | `c6f3a74caef7acb3f1859286e24272da9b0bc162e4ec6df0e7d9dbf3c7b10fba` |
| `.dev/runs/s15br4/report.md` | `fb47a375338d16948741fe512fcf580cd1105cb529cb014fe13fedca6b0994cb` |
| `.dev/wt15b/src/upms/README.md` | `90b9c8baa715d390bfafd75e2780cf3f9b4d088c93f7b5af2164e83973c07235` |
| `.dev/wt15b/src/upms/keys.py` | `689602f8c5c62063d9522dba06515680244435648396c13eb5b0d39458ae00b8` |
| `.dev/wt15b/src/upms/replica_backup.py` | `38738151d30ac5f0955ee9567d7aa492f5649ceadc87ad9817d2f837113d394b` |
| `.dev/wt15b/tests/README.md` | `c281566e7685880c2bf975916efe632d2da7185fea6577aef0a88bf552fc1b0c` |
| `.dev/wt15b/tests/review_mutants.py` | `d125b61f1d2bfc74191e9a1814dfe6c7b1c1d281100c29a1f2ca44bf576c05d8` |
| `.dev/wt15b/tests/test_replica.py` | `108780a1510f1a8af73f70bdf2977a3320eccb3bd739321141533b13f8797104` |
| `.dev/wt15b/src/upms/capture.py` | `800f09316300f909093075ace95baa4621582f456cc435b093521699c5da62b0` |
| `.dev/wt15b/src/upms/lifecycle.py` | `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5` |
| `.dev/wt15b/src/upms/archive.py` | `d367251151a7d503863ce45a2cda70a6a452a9f8f381bb4c22a9b0e6a1ebeb13` |
| `.dev/wt15b/src/upms/backup.py` | `b77fe1dd214a921c8e16c8221a1aeb4e7b037d6435b34e8d7ec120a3b49d9c67` |
| `.dev/wt15b/src/upms/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` |
| `.dev/wt15b/tests/pgcluster.py` | `2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e` |
| `.dev/wt15b/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

## 3. SERIOUS CHALLENGE

**None new.** SC-I15B-01 stays open with the D4 owner, merged with SC-I14AR-C01, in the scope recorded in my earlier rounds.

## 4. Disposition of round-four findings

| Finding | Disposition | Basis |
| --- | --- | --- |
| **Astra F-15BR4-A01**, an incomplete secondary scan | **Closed** | See the analysis below the table. |
| **Astra F-15BR4-A02**, per-key inventory of an attested residual | **Closed** | `inventory_copies` now applies `_attested_unit_copies(conn, tenant, subject)` (for `unit_data` keys) to its physical-copy projection, marking those copies `attested_destroyed` / `attested` / `may_exist: false`. This is the same function `destroy_retired` uses to exclude `backup_id` values from its hold, and the same attestation set by which `deletion._copies` exits non-archive copies. The three views now agree. The global row stays may-exist, and other units remain held. The host test checks the deleted unit's key copy, the unaffected unit's `staged` hold and the global row `(True, None)`. |
| **Claude R4-1**, the repository is identified by path only | **Recorded as a limit** | I-166 states it, names the owed binding (a held descriptor with `samestat`, or a signed identity file) and assigns it to the off-site transport. |
| **Claude, the missing single-claim mutants** | **Closed** | See the analysis below the table. |

**A01 in detail.**
- **How the scan now fails conservatively:**
  - `_catalog_secondary` passes a mutable `artifacts` dict into `_secondary_artifacts`, so discoveries made before a failure survive.
  - On any `OSError`, whether from the root listing, a nested bundle listing, or the reconciliation's own directory syncs, it calls `_catalog(…, artifacts, True, [])`.
  - That records the discovered artifacts, plus an unbounded `physical_residual` if none is open.
  - It cannot exit a residual, since `unidentified = True` forbids `clear_unknown`.
  - If the hold write fails, the database error propagates out of `spool_custody`, so `_retire`/`_completion` do not run in that tick.
- **Primary-spool rotation stays independent.** It is in `_primary_spool_custody`, and `_tick` runs the secondary catalogue after rotation, including on the disabled path.
- **The exits remain correct:**
  - a complete readable rescan with no unidentified entry, after directory syncs;
  - per-deletion owner attestation while the target is unreachable or disabled.

  An incomplete scan can create a hold but never remove one.
- **Astra's counterexample is closed.** I traced its exact shape: a non-empty `lost+found`, then an unreadable bundle, in either order. The residual is recorded before the yield, `destroy_retired`'s physical-hold query (`upper_inf`, `lower_inf`) holds the key, and `copy_state` cannot complete.
- **The host test** runs through the real catalogue and purge controller. It checks the hold, the pending key and that the deletion is not completed. Then it checks the hold persisting under a readable scan while the fragment remains, and the verified exit after removal.

**The missing mutants in detail:**
- `c15b_r4_reachable_residual_attestation_allowed` makes `target_reachable` always `True`; it is killed by the offline matrix and the host refusal.
- `c15b_r4_secondary_scan_error_aborts_custody` re-raises after the hold; it is killed by the offline test, which expects the yield.
- `c15b_r4_empty_lost_found_holds_custody` deletes the exception, so `lost+found` becomes unidentified; it is killed by the unit test.
- `c15b_r4_secondary_scan_error_omits_hold` returns without the hold; it is killed by the host and offline tests.
- `c15b_r3_later_result_retirement_keeps_hold` was re-anchored to the new `key_kind` column.

Each mutant removes exactly the claim its intended test asserts.

## 5. New findings

### R5-1 (Low, liveness): side-effect keys stay held after a residual attestation

**Location:** `keys._attested_unit_copies`, as used by `destroy_retired` and now `inventory_copies`. It finds attestations only through deletions whose `units` contain the key's subject.

**Counterexample:**
1. A deletion D of unit U purges, which retires the keys of result records R that cite U. R has no deletion of its own.
2. A `physical_residual`, or a secondary base or WAL row, is attested for D because the secondary is lost.
3. U's key is released, but R's keys stay held by that row, indefinitely. Two exits that would release R's keys are both closed:
   - a rescan, since the lost target cannot be read;
   - an attestation for R, since no deletion names R.
4. The inventory and the destruction agree, because both over-hold. Nothing unsafe follows.

This is the attestation analogue of the round-two N-2. While WAL spooling continues, SC-I15B-01 subsumes it in practice.

**Repair.** Extend `_attested_unit_copies` to attestations of the deletion whose purge retired the key. For example, match R through `result_record.related_revisions`, or `unused_position = deletion.purged_position`. Alternatively, offer a target-level attestation for a lost secondary.

### An observation, not a finding

A secondary root that has never been created (`FileNotFoundError`) now also records the residual. A repository bound while the replica stays disabled therefore holds every unit until the root exists and scans clean, or until attestation, which is allowed while disabled.

That is consistent with R4-1: an absent path can be an unmounted mount point. The `ReplicaSpoolCustody` test now creates the root, so that it isolates the spool hold. Accepted as conservative.

## Decision

**PASS for increment 15b within its stated scope.** It is conditional on:
- the running Unix run at `2802065`, including the new host cases `test_T84_incomplete_secondary_scan_holds_uncatalogued_custody` and the extended residual-attestation test;
- every `c15b_` mutant being killed by its intended test.

**What I checked:**
- every hash;
- the full `9866448..2802065` diff;
- every `OSError` and database-error path through `_catalog_secondary`, `_catalog`, `spool_custody`, `_primary_spool_custody` and `_tick`, in both the active and disabled branches, against the yield to `_retire`/`_completion`;
- the residual's exit conditions;
- the agreement of `inventory_copies`, `destroy_retired` and `deletion._copies` on attestation;
- the four new mutants and the re-anchored one;
- the new and changed tests;
- I-166's limit text.

**Open items:**
- **R5-1** is Low and liveness-only.
- **R4-1** is a transport limit.
- **C02** remains the stated limit before P-10 or any deployment.
- **SC-I15B-01** remains with the owner.

## Closing questions

1. **Material findings.** Astra's F-15BR4-A01 and A02 and my missing-mutant note are closed. R4-1 is honestly recorded as a limit. R5-1 is new and Low: keys retired as a side effect are not released by a per-deletion attestation. There is no new SERIOUS CHALLENGE. I launched no tools or agents beyond read-only shell commands.

2. **Realized results and null envelope.** I produced, ran and reviewed no realized results this round, prepared no gate evidence, and did not read this round's run logs.
   - **Examined:** the source and tests changed at `2802065`, and the context paths they call (`_catalog`, `_remove_artifact`, `_rotate`, `destroy_retired`'s hold query, `deletion._copies` attestation scoping); Astra's round-four review; the brief and the report.
   - **Not examined:** PostgreSQL behaviour, real filesystem error semantics on remote mounts, and mutant outcomes.

3. **Variants.** None. I evaluated no analysis, pipeline, model or parameter variants, and made no changes.

4. **D1/D2 authority.** My judgments rest on D4 0.51 (§§12.6, 14.3, 14.5 and 15) and core 6.29 §12.7, not on D1 1.22 or D2 1.11 directly. My round-one search of `history/SEMANTIC_EVOLUTION.md` and of the D1 and D2 ratification records found no recorded tension bearing on deletion, replica or key destruction. This round raised no new reliance on D1 or D2, and I could not reach anything outside the repository.
