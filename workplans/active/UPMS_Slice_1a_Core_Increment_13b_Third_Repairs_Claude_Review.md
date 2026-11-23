# UPMS Slice 1a-core Increment 13b Third Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude (Anthropic family), Opus 5.5. This is the independent "(Claude)" review requested by `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13b_Third_Repairs.md`, whose SHA-256 `17c7c46cdc9b34be78d3103edd556ea2326a7d715205c376fd1114f980aebc3d` I verified.
- **Harness:** Claude Code, as a read-only subagent.
  - I wrote, created, renamed and deleted no file. I ran no test and no program that writes.
  - I used only `sha256sum`, `grep`, `sed` and read-only `git -C .dev/wt13b log/status/diff`.
  - I read Astra's third review where it bears on F-I13B-R2-A01 and R2-A02.
- **Date:** 23 November 2026.
- **Subject:** `.dev/wt13b` at commit `07be746`, which follows `8829449`. The worktree is clean. The delta is 10 files, +127/−23.

## 2. Files and hashes checked

Every hash matches the request's table. `capture.py` appears twice in that table; both rows carry the same, changed hash.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13b_Second_Repairs.md` | `29111c698756c89ac6728ac3cd3520a08aeca3b175d709c0f7888330a5c2d160` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13b_Second_Repairs_Claude_Review.md` | `9cdb3a94de4a2dc57f2fa1d04e915388954a525839389d2df3583c98d838beea` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13b_Second_Repairs_Astra_Review.md` | `2cf1861159fc55cb0e4ad8573caf9598b8e380b729c56024b23b5c36f843e174` |
| `.dev/runs/s13br3/brief.md` | `1b44200e3e418a60560c61267ffb8c7112c41b2e01fd4095538a3b6c954dab6c` |
| `.dev/runs/s13br3/report.md` | `5c8bd1e6caecb822308fab5bbfc39017131d07376dd6ac303b050984270cee1e` |
| `.dev/wt13b/src/upms/README.md` | `103d9a2583cf2e310e8da6d1c1e13bd479076f6a39da2a2129a719e11bbc03c4` |
| `.dev/wt13b/src/upms/capture.py` | `41fd691e2050f0b5c206b3ba407b4f707808913cdb07eaca43f180021fd3357c` |
| `.dev/wt13b/src/upms/db/migrate.py` | `f8739b19c81ca861d98cc2ddcd1c6cf17ffce72449e630dadf3f1e370ae7d45b` |
| `.dev/wt13b/src/upms/db/migrations/0015_lifecycle_quota.sql` | `8e9aa709b910076d468232c16dcde446771339819733d04203f209328b852b37` |
| `.dev/wt13b/src/upms/history.py` | `4b6acaa22ac334a9b705adaca4786e35dd2bc592a1fafa03da9622272d47e46d` |
| `.dev/wt13b/src/upms/lifecycle.py` | `469247acaff08a34402b4446fb278e6809126ac405d1ceb8c0c9ed781486c16d` |
| `.dev/wt13b/src/upms/logged.py` | `33ed2697504fa17796aa226f7c067045ce4411532efa15776ceedc88b789dc95` |
| `.dev/wt13b/tests/README.md` | `caec223330917934fd9f4e0f5e64ca419741a7bff021a0b38bb7dda8ce70dc84` |
| `.dev/wt13b/tests/review_mutants.py` | `f6d8d6fdebd60d017a7c9504dd0e923bb801f6c9b1a3e93932c0c1456c69b413` |
| `.dev/wt13b/tests/test_lifecycle.py` | `142fda34ed5467877e1b6dc6ad4b6b15d58b63aafe68c42fda98aff38b5cb951` |
| `.dev/wt13b/src/upms/committer.py` | `a26ddfd51d1ab4fe4e1398f99fb0d80b9816388ce637cd6c199cd7aa63d0e1bc` |
| `.dev/wt13b/src/upms/release.py` | `8d62da4228d2d8620555a74c53659ef7020c20bfe832e2e0e88bce50ef45c719` |

## 3. SERIOUS CHALLENGE

**I raise none.** SC-I13B-A01 (V-12's restart oracle) and the D4 §16 reading remain with the owner. My dispositions of both are unchanged.

## 4. Disposition of my third-review findings

### L-1 (unmarked bodies): repaired

- **Full layer:** every kind other than `event` and `coordination` now carries `body: not_served_in_slice` (`history.py`, `_revisions`). The kinds this covers are `rendering`, `control`, `key_registry_entry`, `processing` and `release`, which is the whole enumeration in `0001_canonical.sql:215-217`.
- **Checkpoints:** `refs: not_served_in_slice` at `full`, and `old_refs`/`new_refs` on each affected excerpt side (`_comparison`).
- **The test:** `test_N3_…` covers all five kinds and both checkpoint layers. Without the repair it would fail, and the three marker mutants would be killed.

### L-2 (rendering correction at quota): repaired

`QuotaBarrier` now refuses a rendering correction at full quota, with four stored, unlogged `void` results.

### L-3 (the step-1 to step-3 overshoot): now holds, including during a log outage

- **The mechanism:**
  - Each replacement correction reserves its bytes in its stage: `reserved_scope`, `reserved_bytes`, written by `Barrier.stage`.
  - The shared `capture._quota` adds live reservations.
  - Later corrections and captures therefore see pending replacements.
- **The remaining window** lies between the read-only step-1 check and the stage commit. Logged operations hold the operations lock across prepare, stage and append, so only a non-logged capture can enter that window, and the overshoot is at most one replacement. I-128 states this bound correctly.

## 5. New findings

**None are blocking.** Two limits are left.

### L-4 (Low, limit): an abandoned reservation is held until the next housekeeping pass

- **Location:**
  - `src/upms/lifecycle.py`, `expire_stages`;
  - `src/upms/daemon.py`, the housekeeping loop, which runs every `STAGING_EXPIRY_SECONDS // 12` = 300 s (`objectstore.py:40`).
- **Counterexample:**
  1. A replacement correction is admitted and staged.
  2. At step 3 it is voided, for example by `revision_conflict` after a concurrent change. The canonical transaction rolls back and leaves the stage, and the `void` decision ends the entry's pending state.
  3. For up to about 5 minutes, or until a restart, the reservation still counts in `_quota`.
  4. A capture that would fit is refused `quota_exceeded` in that interval.
  - The same holds for a stage whose log append fails after staging.
- **Effect:** fail-closed and transient. Nothing leaks permanently:
  - stages referenced by restore-unresolved entries are kept deliberately;
  - every other stage expires at start-up or on the next pass.
- **Repair:**
  - delete the stage in the transaction that writes the `void` idempotency row, and on the pre-append refusal paths;
  - or call `expire_stages` after a void decision;
  - and state the 300 s bound in I-128.

### L-5 (Low, limit): release by expiry or void is untested

- **Location:** `tests/test_lifecycle.py`, `PendingQuota`.
- **What is covered:** consumption by replay. The reservation is gone, and usage equals the admitted bytes plus the intervening capture, so there is no double count. `c13b_quota_ignores_pending_stages` would be killed.
- **What is not covered:** release of a reservation when a stage expires, or when its entry is voided.
- **Repair:** add one case that voids or expires a reserved stage and asserts the reservation's release.

## 6. Disposition of the revised readings

| Reading | Disposition |
| --- | --- |
| I-124 | **Accepted.** The markers cover every withheld body and list truthfully. The checkpoint value is no longer the misleading "see get_evidence". |
| I-128 | **Accepted.** It covers the reservation, its consumption at publication and its expiry. Redactions carry no reservation, and legacy stages are resolved or expired at start-up. The one-replacement window is stated. It should add L-4's 300 s hold. |
| All others | **Unchanged since round three, and accepted as dispositioned there.** |

## Decision: **PASS** for increment 13b within its stated scope

The PASS is conditional on the full suite, the Unix run and every `c13b_` mutant being killed by its intended test.

**What I checked:**

1. **The reservation.**
   - Every replacement kind reserves exactly its step-3 bytes, or an upper bound for checkpoints. Redaction and retraction reserve nothing.
   - `_publish` deletes the stage in the same canonical transaction that inserts the counted event or coordination row, so a published replacement is never counted twice.
   - Stages referenced by pending log entries survive an outage, and the next correction's step-1 check sees them. This answers F-I13B-R2-A01's counterexample.
   - Expiry is serialized with admission by the operations lock.
   - No permanent leak exists; L-4 is the transient one.
2. **Migration 0015.**
   - It is bracketed by `SET LOCAL ROLE upms_owner` and `RESET ROLE`, and registered as version 15.
   - Its two columns are nullable together, with the check `reserved_bytes > 0`.
   - It adds a foreign key to `canonical.scope (scope_id, tenant_id)` and a partial index.
   - It touches no canonical table, so `test_migrate.py`'s inventory needs no change.
   - `upms_core` keeps SELECT, INSERT and DELETE on the stage table through migration 0014's table grant.
3. **The markers:** they are complete over the record-kind enumeration, at both layers, and distinct from `availability` and from redaction status.
4. **Regression.**
   - `capture._quota` adds one subquery that its existing callers can read. The run included `tests.test_capture`.
   - `Prepared` gains an optional field.
   - The other history paths are unchanged.

**For the owner: no implementation blocker remains apart from SC-I13B-A01 and the D4 §16 reading.** Your two rulings alone decide what is left:
- **V-12:** an evidence-wording ruling. It needs no code change.
- **D4 §16:** if you rule that correction replacements are exempt from the quota, two things are needed:
  - removing the step-1 check and the reservation, a small change with its tests and mutants;
  - a D4 bound on barrier content.

  If you rule as Claude did, nothing further is needed.

## Closing answers

1. **Material findings:** none blocking. L-1 and L-2 are repaired, and L-3 now holds under outage. L-4 (transient reservation hold) and L-5 (untested release paths) are limits.
2. **Realized results:** I produced, ran or reproduced none.
   - **What I reviewed, as documents only:**
     - the PostgreSQL run: 219 tests, OK, 5 skipped, over the seven modules plus `tests.test_capture`;
     - 112 offline tests;
     - the anchor preflight, "550 mutant definitions, 0 invalid anchors".
   - **Null envelope:** a static review of the `8829449..07be746` delta and its context against core 6.29 §8.6 and D4 §§6.2, 10.8 and 16.
   - **Not examined:**
     - live PostgreSQL behavior;
     - the concurrent pre-stage capture window;
     - the housekeeping timing;
     - the Unix branches;
     - the full suite;
     - mutant execution;
     - the disk reserve, which is not built.
3. **Variants:** I evaluated none, and selected nothing on results.
4. **Recorded tensions against D1 and D2:** this round relies on no new D1 or D2 authority. The searches from my earlier rounds stand:
   - D1 1.22: F-3b, F-31 and lifecycle terms;
   - D2 1.11: lifecycle terms;
   - Astra's D1 1.22 tension table;
   - `history/SEMANTIC_EVOLUTION.md`, D-83.

   I found no recorded tension that defeats these uses. GitHub issues and owner conversations were not reached.
