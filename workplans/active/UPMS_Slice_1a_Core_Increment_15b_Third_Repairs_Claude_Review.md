# UPMS Slice 1a-core Increment 15b Third Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude (Anthropic family), model Opus 5.5 (`claude-opus-5-5`). This is the independent review, from outside the author's family.
- **Harness:** Claude Code, read-only subagent. I wrote nothing and ran no tests, programs, PostgreSQL or mutants. I used only reading, grep, `sha256sum` and `git log/show/diff`.
- **Date:** 24 November 2026.
- **Subject:**
  - commit `9866448`, which follows `314b758` in `.dev/wt15b`; HEAD is at `9866448`, with no tracked modifications;
  - I read it against `314b758`, Claude's brief `.dev/runs/s15br3/brief.md` and Sol's report.

## 2. Files and hashes checked

The round-four request itself: `2a2a5b590d529f5a64c59d7012f3dc8061d0da97f422a7038082ba6c8bda8cac`, which matches.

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
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15b_Second_Repairs.md` | `e934625a8aff330ee72c26724c60848f53e9575b1df29aa2cb3553f3760fad77` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Second_Repairs_Claude_Review.md` | `d55d80afbb285d4d2fa13666a6d0cbec991ee4b186ac5f318a6579ccd82e2c6e` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Second_Repairs_Astra_Review.md` | `9b996976ddc43e489c9a242c5f6b3229835e629881c90b46c39c6e3e10203c6e` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `.dev/runs/s15br3/brief.md` | `e9a29a8c33a1c5d26499fa16433fbf20128201e9e00b6d0019987b6c8277d876` |
| `.dev/runs/s15br3/report.md` | `5043fa1624db59e3d19c42b8d462a878ad9fbee286b69b03e4d9e2f6b34ee940` |
| `.dev/wt15b/src/upms/README.md` | `f87cae69661438a325c1050adea7512243cc8adff51c57ce6080ec2ba779af1a` |
| `.dev/wt15b/src/upms/deletion.py` | `2048e7ff6681652c10b79afc78512bfccdb1620c9adaf0b8dc58f2a647b0c285` |
| `.dev/wt15b/src/upms/keys.py` | `e35618977352b8071fe9310672a529eb57fcf993c2eeb93b42c7f1109db97356` |
| `.dev/wt15b/src/upms/replica_backup.py` | `404c478b172e7d847c53abd1389e2d8e1b3adedb54c8734cb46f639026afb4c9` |
| `.dev/wt15b/tests/README.md` | `a3a1b33a25e7cbd0e2ae3b9b4a05f4a6357c4066572ecb9f5679102760ae70fd` |
| `.dev/wt15b/tests/review_mutants.py` | `e2db299eaf389c62a84bbcf38ee40aed395d6420ea6c3e2d3596e645e425dbd8` |
| `.dev/wt15b/tests/test_replica.py` | `7d7534e8a237bf0dff0ce9cad552597740fc47433ecdd43723fc2f0270b8992f` |
| `.dev/wt15b/src/upms/capture.py` | `800f09316300f909093075ace95baa4621582f456cc435b093521699c5da62b0` |
| `.dev/wt15b/src/upms/lifecycle.py` | `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5` |
| `.dev/wt15b/src/upms/archive.py` | `d367251151a7d503863ce45a2cda70a6a452a9f8f381bb4c22a9b0e6a1ebeb13` |
| `.dev/wt15b/src/upms/backup.py` | `b77fe1dd214a921c8e16c8221a1aeb4e7b037d6435b34e8d7ec120a3b49d9c67` |
| `.dev/wt15b/src/upms/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` |
| `.dev/wt15b/tests/pgcluster.py` | `2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e` |
| `.dev/wt15b/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

## 3. SERIOUS CHALLENGE

**None new.** SC-I15B-01 stays open with the D4 owner, merged with SC-I14AR-C01, in the scope recorded in my round-two and round-three records. That scope covers continuous bases and WAL, and WAL spooling that continues during a disable.

## 4. Disposition of round-three findings

| Finding | Disposition | Basis |
| --- | --- | --- |
| **R3-1 / Astra F-15BR3-A01**, a result key held after verified resynchronization | **Closed** | `_disabled_standby_hold` now returns `verified_at is None` for a key with no deletion copy, which is the repair I proposed. `inventory_copies` and `destroy_retired` still call the same function, so they agree. The hold is released exactly when it may be, and kept while it must be; see the analysis below the table. Tests: the host test (retirement after verification, then the key is `destroyed` on the primary and on the standby) and the offline test (verified `None` against 30). Mutant `c15b_r3_later_result_retirement_keeps_hold` restores the old predicate. |
| **R3-2**, an unrecognized file on a lost secondary could never exit | **Closed** | See the analysis below the table. |
| **R3-3**, listing errors aborted every custody decision | **Closed** | See the analysis below the table. |
| **I-168 wording** | **Closed** | It now states the criterion "no persistent database has ever had a replica enabled". |
| **The PURGE-M test change** | **A test defect; closed** | See the analysis below the table. |

**R3-1: why the hold is now exact.**
- **Before verification** (`verified_at is None`), a lost disabled standby may hold the wrapped form, and the primary's destruction cannot reach it. The key is held.
- **After verification**, every later commit, including the retirement and the destruction, is confirmed by standby replay at admission.
- **A later disable** starts a new window whose verified position is `None`, so the hold returns.
- **A key destroyed at or before the disable** is not held.

**R3-2: residual attestation and `lost+found`.**
- **When attestation is allowed.** `_physical_residual_attestable` allows owner attestation of a `physical_residual` when either:
  - the target is `secondary` and the replica is disabled; or
  - the target's listing fails (`target_reachable` returns False).
- **When it is refused.** A reachable target on an enabled replica, for either `secondary` or `primary_spool`, still gets `forbidden{managed_copy}`. That answers question 2 of the request: no attestation while the target is reachable and enabled.
- **The attestation is per deletion.** `_copies` and `_attested_unit_copies` scope it to that deletion and its unit keys. The global inventory row stays.
- **It self-corrects.** If the target becomes reachable with the file still present, the catalogue finds no open `unidentified` row and creates a new one, with a new copy identity, which lists the copy again.
- **`lost+found` is safe to ignore** only when it is an empty, non-symlink directory at the repository root. An empty directory holds no bytes. A non-empty one, for example after `fsck` recovers fragments, is still unidentified; the test checks both cases.
- **The host test covers:**
  - refusal while the target is reachable and enabled;
  - attestation and completion while the listing fails;
  - attestation while the replica is disabled.

**R3-3: listing errors.**
- **No exit on error.** `_catalog_secondary` catches any `OSError` from listing or reconciliation, records `last_failure` and returns.
- **Why no exit can follow an error:**
  - the only exit inside `_catalog` (clearing `unidentified`) happens in the final `committer.internal(record)`, after the directory syncs, so an error anywhere before it commits nothing;
  - `_rotate`'s exits still need `_remove_artifact` to succeed and `_sync_dir(self.root)` to succeed before the commit, and a missing root raises there.
- **No copy UPMS wrote is hidden.** Every artifact UPMS writes to the repository has its inventory row before the write: staged WAL rows in `_send_wal`, and staged bundle rows before `_build`. An unreadable listing can therefore hide only a foreign file that UPMS never wrote and cannot observe.
- **The other custody decisions proceed.** `spool_custody` no longer raises, so `_retire` and `_completion` continue, and the test checks that the spool catalogue still runs.

**The PURGE-M test change.**
- One `Controller.tick` can:
  1. finish the second purge pass (standby replay verified, so `purged_live`);
  2. then run `_completion`, which takes an unheld `purged_live` row to `managed_complete`.
- `purge_to(…, "purged_live")` polls the effective state between ticks, so it may never see `purged_live`. That explains the failure ("did not reach purged_live") without any product fault.
- The repaired test is stronger:
  - it waits for `complete`;
  - it asserts the residue is gone;
  - it asserts `has_copy` is False on both stores.
- A product fault in which residue blocks purge would show up as `purge_failed`: `remove` raises when residue remains. The test would then never reach `complete`, and `c15b_r1_purge_leaves_publication_temps` still targets it.

## 5. New findings

### R4-1 (Low; a limit for the production secondary transport, not 15b's fixture)

**Problem:** the physical repository is identified only by its path.

**Location:**
- `replica_backup._remove_artifact` and `_rotate`: absence is verified by `unlink(missing_ok=True)`, a sync and `lexists`;
- `_catalog` (`clear_unknown`): an empty root clears the residual;
- `Repository` holds no bound identity for its root. Compare `ObjectStore.check_available`, which checks `samestat` against held directory descriptors.

**Counterexample.** Bind the secondary repository at a mount point. If the remote filesystem is unmounted, the empty local mount-point directory is still listable. While the replica is active:
- `_rotate` records `verified_removal` for every due physical row;
- `_catalog` exits an open `physical_residual`;
- yet the real repository still holds those files.

This exists since round one and is not introduced here. The test-host fixture uses a plain local directory, and the off-site transport binding is still owed (README "Not yet implemented").

**Repair, when the transport is bound:**
- bind the repository root by a held directory descriptor and a `samestat` check, or by a signed identity file at the root;
- refuse catalogue clears and rotation exits when it does not match, treating that like R3-3's unavailability.

Until then, record it as a limit in I-164 or I-166.

### A note, not a finding

When no repository is bound, `_physical_residual_attestable` allows attestation of a `primary_spool` residual left by an earlier run. UPMS then has no spool path to check, so it is an "unreachable to UPMS" case, consistent with D4 §12.6's attestation exit.

### Tests and mutants

- **What the new tests check:**
  - the R3-1 host and offline tests check both orderings;
  - the R3-2 host test checks refusal, attestation while unreachable, and attestation while disabled;
  - the R3-3 offline test checks `EIO` at the root and inside a bundle;
  - the `lost+found` unit test checks both its empty and non-empty cases.
- **Brittleness.** The offline `destroy_retired` test mocks the connection with an ordered `side_effect` list. That is brittle against query reordering, but it is aimed correctly.
- **Mutants.**
  - `c15b_r3_later_result_retirement_keeps_hold` is a coordinated multi-anchor replacement that restores exactly the old predicate and signature.
  - `c15b_r2_side_effect_key_loses_standby_hold` was re-anchored, and its intended tests now include the new offline test.
  - **Gap:** no new mutant targets R3-2 (the reachability check), R3-3 (swallowing listing errors) or the `lost+found` exception. Their tests exist, but a single-claim mutant for each, for example `return True` in `_physical_residual_attestable`, would complete the set. This is Low.

## Decision

**PASS for increment 15b within its stated scope.** It is conditional on:
- the running 13-module Unix run at `9866448`, and the replica host cases, which need Unix sockets;
- every `c15b_` mutant being killed by its intended test.

**What I checked:**
- every hash;
- the full `314b758..9866448` diff;
- `_disabled_standby_hold` in every window state (no disable, open window, verified window, destruction before the disable), and its two callers;
- `_physical_residual_attestable` across reachable or unreachable, enabled or disabled, and bound or unbound repositories;
- the exception scope of `_catalog_secondary` against every exit path (`_catalog` clearing, `_rotate`, `_remove_artifact`, `_remove_spooled`), and the inventory-before-write ordering;
- the `lost+found` rule;
- `Controller.tick`'s sequence (live step, retire, completion) behind the PURGE-M change;
- the new tests and mutants;
- I-166 to I-168.

**Open items:**
- **R4-1** is a Low limit for the transport binding.
- **C02** remains the stated limit before P-10 or any deployment.
- **SC-I15B-01** remains with the owner.

## Closing questions

1. **Material findings.** R3-1 (Astra's F-15BR3-A01), R3-2, R3-3 and the I-168 wording are closed. The PURGE-M change repairs a test defect and hides no product fault. R4-1 is new, Low and a transport limit, inherited rather than introduced here. A single-claim mutant is missing for R3-2, R3-3 and the `lost+found` rule (Low). There is no new SERIOUS CHALLENGE. I launched no tools or agents beyond read-only shell commands.

2. **Realized results and null envelope.** I produced, ran and reviewed no realized results this round, prepared no gate evidence, and did not read this round's run logs.
   - **Examined:** the source and tests changed at `9866448`, and the context paths they call (`_remove_artifact`, `_rotate`, `_catalog`, `_send_wal`/`_build`'s inventory ordering, `Controller.tick`/`_live`/`_completion`, `_copies` and attestation scoping); the brief and the report.
   - **Not examined:** PostgreSQL replay, real archive-command behaviour, mount and filesystem semantics on a remote repository, and mutant outcomes.

3. **Variants.** None. I evaluated no analysis, pipeline, model or parameter variants, and made no changes.

4. **D1/D2 authority.** My judgments rest on D4 0.51 (§§12.6, 14.3, 14.5 and 15) and core 6.29 §12.7, not on D1 1.22 or D2 1.11 directly. My round-one search of `history/SEMANTIC_EVOLUTION.md` and of the D1 and D2 ratification records found no recorded tension bearing on deletion, replica or key destruction. This round raised no new reliance on D1 or D2, and I could not reach anything outside the repository.
