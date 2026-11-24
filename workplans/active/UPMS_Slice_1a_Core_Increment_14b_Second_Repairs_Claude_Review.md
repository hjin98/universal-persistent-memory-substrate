# UPMS Slice 1a-core Increment 14b Second Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude, Opus 5.5 (Anthropic family). This is the independent review: the repair was written by GPT-6.2 Sol (OpenAI).
- **Harness:** Claude Code subagent, run read-only. I did not write, create, rename or delete any file. I ran no tests and no PostgreSQL. I used only file reads, `sha256sum` and `git log/diff`.
- **Date:** 23 November 2026 by the harness clock. The request is dated 24 November.
- **Subject:** `.dev/wt14b` at `fb806a6`, which follows `ac3de17`, with a clean status. I reviewed `git diff ac3de17 fb806a6`: 7 files, +136/−6. The only product change is in `src/upms/deletion.py`; `backup.py` changes a comment only.

## 2. Files and hashes checked

Every hash in the request's table matched (`sha256sum -c`, all OK).
- The request itself: `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_14b_Second_Repairs.md` `20894aab552a106c229320f6bcbe120483bbe3d53bf480cf632fb3b12af11cef` (matches the brief).

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_14b.md` | `64f1ac393ee9a8c643bd82891a4c50929c64069a5eba95442e6a97a9bb33d1c6` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_14b_Claude_Review.md` | `4b30940479be84f7412d372f4d5ebf0d0efe02338c50daaebf8822314b364308` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_14b_Astra_Review.md` | `052bdb2f86489caa4a9ef357bedfc415481b7277c55a10cbae974d2a891cbf00` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_14b_Repairs.md` | `e7b35d87374305705c1176cb56d5715d3f8e1d85e16472352f9e4ea00d4395ca` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_14b_Repairs_Claude_Review.md` | `a1612410c33382857a973af5e5219506c5d15efb4dc36349aec0e000dbd8310e` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_14b_Repairs_Astra_Review.md` | `66ee6e52a9f3c3358b561e4d1f8a0edef41fa445a3154f01825de8b00a5333d5` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `.dev/runs/s14br2/brief.md` | `6981dc0bc089a3ffd004199962a251fdd8ef3af097309ef1efb38161abd11e4b` |
| `.dev/runs/s14br2/report.md` | `741f136b68f720f7d75d8ad40337943844e35e20f8096ae6a215cea45ce5807f` |
| `.dev/wt14b/src/upms/README.md` | `dd2adaacdbf3ab86d3ead7666e631a16bd06c550f565d742d7df3f743640d969` |
| `.dev/wt14b/src/upms/backup.py` | `07214cc7827434b7a51c4ac2b6316f52974e90ee28b05644fd71e1dfdfb02176` |
| `.dev/wt14b/src/upms/deletion.py` | `a73abdd83cc5bda82466ffa29b37ffcd80853136c978f29acae98a28b0e6e31f` |
| `.dev/wt14b/tests/README.md` | `fe1cd067880d849afed12f1e4e411099fcc4cb5a9a3c4a368a0d7c01706be917` |
| `.dev/wt14b/tests/review_mutants.py` | `d4df597dd19aadc0e55cf8408ae3a79c070cd83912e4ec6615bf606f08a97c6d` |
| `.dev/wt14b/tests/test_archive_ops.py` | `96d6c4033a88bd079c3c8008acf5fbcaf35a83d9a0816c708fc11935d9dba7e4` |
| `.dev/wt14b/tests/test_deletion.py` | `4b23513200b6eeb1744b870d0d6e0590a482e4a577aa01eeed2a6823620b1100` |
| `.dev/wt14b/src/upms/keys.py` | `5d9580e0db316f2721ff56051f96c4b5ec8959fa52f68b07fa7f12bfb7dc61ae` |
| `.dev/wt14b/src/upms/daemon.py` | `ff19cfb62e07d029c9163ff4e393faaa32fa5bf8e770865063d679d0c64e8361` |
| `.dev/wt14b/src/upms/reconcile.py` | `36232702167a8a173a4205617a4d5c4bf28adf62663e6be83344e3088ee7a15a` |
| `.dev/wt14b/src/upms/archive_ops.py` | `2271f3cda750864b081ff706e94b4862ad2c7de4e7c862557d190d3837c382b5` |
| `.dev/wt14b/src/upms/cli.py` | `5aa27864c1878707cd4ba47aa79fcf63ffa61bb196b040d92587f537eb4f1bdc` |

Mismatches: none.

## 3. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE.**
- **SC-I14AR-C01 is still open with the owner.** It is unchanged in this round, and I-150 is unchanged.
- **SC-I12C-01, SC-I14A-A01 and SC-I13A-A01:** untouched.

## 4. Disposition of F-I14BR-A01 / N-1

**Closed.**

**Is the exit complete?**
- **Admission.** `deletion.py:850-852` admits `attest_copy` for an archive copy in `failed` with `may_exist`. `staged`, `verified` and `current` still refuse `managed_copy`, and a `failed` copy without `may_exist` still refuses `copy_not_attestable`; it holds nothing, since `_copies` and `_archive_copies_holding` both key on `may_exist`.
- **Inventory update.** `deletion.py:871-875` extends the conditional `UPDATE` to `state = 'failed' AND may_exist`. In the attestation's own transaction, this sets `attested_destroyed`, `exit_basis = 'attested'` and `may_exist = false`. It leaves `failure`, `attempt`, `attempt_at`, `claimed_names` and `closure` untouched, as the tests assert column by column.
- **Holds agree afterwards.** Deletion completion (`copy_state` over `_copies`), `destroy_retired` (`_archive_copies_holding`, which filters on `may_exist`), `inventory_copies` and the protection statement all read the same inventory row. They therefore agree after the exit.
- **Both producing paths are covered:**
  - the interrupted or failed publication, including the shutdown timeout's `failed`/`may_exist` row;
  - `ownership_unproven` (I-22).

  The direct `failed → attested_destroyed` transition is the simpler of the two forms the brief allowed. Routing through `unreachable` would have added a state with no meaning here, and the `backup.py` comment records that the owner applies this transition, not the recovery service.
- **Replay.** `Attestation.apply_decided` runs the same conditional `UPDATE`. Replay applies entries in log order, so the reconstructed row is `failed`/`may_exist` when the attestation replays. `ReplayDeletion.test_BK5_failed_copy_attestation_replays_after_restore` checks the inventory columns and the deletion's attestation, with the owner as principal, after an archive restore with a surviving log.

**Does it open anything?**
- **A managed copy through `failed`:** no. `staged`, `verified` and `current` refuse before the `UPDATE`, and nothing moves a managed copy into `failed` except the recovery service's own failure paths.
- **Without re-authentication:** no. The only route is `op_deletion_attest` with `kind = attest_copy`, which calls `_backup_reauthenticate` (cli peer, no session, owner credential and reason; `daemon.py`, unchanged in this round). An MCP peer is refused before the operation.

**Tests and mutant:**
- **End to end.** `test_BK5_failed_publication_attestation_releases_deletion_and_key_holds` and `test_BK5_ownership_unproven_copy_exits_after_owner_removal`, through the shared helper `assert_failed_copy_attestation`:
  1. They show the copy holding the deletion at `purged_live` and the data key at `destroy_pending` before attestation.
  2. They show the inventory exit, then the key `destroyed` after the next `destroy_retired`, then `managed_complete` with the standing outside-copy line.
- **Managed states.** The three managed-state refusal assertions are kept.
- **Mutant.** `c14b_failed_copy_attestation_leaves_inventory_held` removes exactly the new `UPDATE` clause. All three tests assert the inventory row `attested_destroyed`, so each would kill it. These tests are aimed at the claim.
- **Admission check.** There is no separate mutant for the admission line at `deletion.py:852`. If it were removed, the receipt assertions in the same tests would fail, so it is covered.

## 5. New findings

### N-3: Low, nonblocking (state as a limit)

An attested `failed` copy leaves automatic cleanup and, on a remote target, bypasses a stated retention.

**Location:** `deletion.py:850-852, 871-875`, together with `backup.Writer.recover`, which acts only on `STAGING_STATES` and on `failed` copies with `may_exist`.

**Counterexample:**
1. A remote target T has a stated retention of 1 day.
2. A cleanup of copy C cannot verify its deletion, so C is recorded `failed` with `may_exist` and failure `interrupted`.
3. T is reachable again.
4. Before the next run, the owner attests C.
5. C becomes `attested_destroyed`. No `provider_held` row with `rotation_due` is ever recorded, and `recover` never retries deleting C's claimed names.

Had the owner waited, C would have left through verified removal and then provider-policy expiry. The `provider_held` path, by contrast, forbids attestation when a retention is stated. Two related effects:
- A recovery run already in flight that tries to move C after the attestation meets `revision_conflict`. That aborts that one run once; the next run skips C.

**Effect:** this rests on the owner's attestation, which core §12.7 makes the exit for copies UPMS cannot verify. No erasure is claimed, and nothing is shown as gone without an owner act. So it is a limit, not a defect.

**Bounded repair (optional):** either
- refuse `attest_copy` for a `failed`/`may_exist` copy on a currently configured, reachable remote target with a stated retention, letting `recover` run first; or
- state the limit beside I-155.

## Decision

**PASS for increment 14b within its stated scope.** It is conditional on what the request lists as still owed: the Unix run at `fb806a6`, and every one of the 41 `c14b_` mutants being killed by its intended test. The module run (257 tests) is reported but I did not run it.

**What I checked:** every hash; the full diff `ac3de17..fb806a6`; the admission and the inventory exit against core 6.29 §12.7 and D4 §§12.6 and 14.5; agreement of the deletion, key and protection holds through the shared `may_exist`; replay through `apply_decided`; the re-authentication route; the three new tests, the kept refusals and the new mutant; and readings I-146 and I-155, which now state the exits by inventory state honestly.

N-3 is a limit under D-147.

## Closing answers

- **Material findings:** N-1/F-I14BR-A01 is closed. N-3 (Low) is a limit. I launched no tools beyond read-only inspection, and no agents.
- **Realized results:** I produced and ran none. I reviewed reported results only: the 257-test module run at `fb806a6`, Sol's offline checks, and his anchor preflight ("627 mutant definitions, 0 invalid anchors"). I prepared no gate evidence.
  - **Null envelope, examined:** the repair diff, the attestation and inventory code paths, the hold readers in `deletion.py` and `keys.py`, the tests, the mutant, and the README readings.
  - **Null envelope, not examined:** any execution or mutant outcome; the still-running Unix run; live remote-provider behavior; restore paths other than the archive-plus-surviving-log replay the new test uses.
- **Variants:** I evaluated none. The one new mutant was read, not run.
- **D1/D2 tensions:** no consequential judgment relied on D1 1.22 or D2 1.11. My judgments rest on D4 0.51, core 6.29 and evidence 1.53, so I did not search for D1 or D2 tensions. None found within the documents I reached.
