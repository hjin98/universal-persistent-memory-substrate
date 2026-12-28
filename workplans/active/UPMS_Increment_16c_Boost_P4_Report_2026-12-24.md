# Increment 16c, boost piece P4: the work of a small deletion (F-FS7-01)

Author: Claude (Opus 5.6), as one agent. Date: 24 December 2026. Base: commit `d0a90b4`. No SSDP `protocol_version` is
assigned. This is a review candidate; its author does not accept it. It relies on D4 0.85 with Amendments 1 to 6 and
evidence 1.89. Amendments 7 and 8 were not used.

## Result in short

- The two statements of F-FS7-01 are repaired. They run five times per deletion request.
- At 100,000 rows, one pass for one small record took 0.6 s with the rows of the scaling study, and takes 4 ms now. With
  all dependence tables filled as well, the old pass did not finish in 60 s. The new one takes 25 to 49 ms.
- **It is not fully independent of the store.** Without new indexes, PostgreSQL still scans five small tables. That
  part is linear: about 17 ms of a pass at 100,000 rows (26 ms without statistics). Seven indexes would bring it to about 1 ms. They
  need a migration, so they are named below and not added.
- **A whole deletion request in a large store is still slow, for another reason (F-P4-01).** The barrier commit has a
  statement that grew from 0.06 s to 3.2 to 3.9 s between 10,000 and 100,000 rows. It was only measured here, as asked.

## What was wrong

`deletion.snapshot` runs three times in a preview and twice in a confirmation. Each time:

- `_remaining` read every live record of the scope into Python, also when the deletion named one record.
- `_descendants` took every record of the tenant and asked for each whether it depends on a target. For exposure it
  compared each record with each release of the target.

## What changed (`src/upms/deletion.py`)

- `_selected` reads only the live records that the request names: by revision, logical identity or tag.
- `_population` lists the scope's live records through a server-side cursor, 100 at a time. It is used only for the question
  "is there another readable record?" (the whole-scope rule of D4 §12.6, reading R-12). It stops at the first one.
- `_descendants` starts at the targets. Each kind of dependence names its children by itself: earlier revision, ancestry
  edge, exposure, cited referent, checkpoint reference, rendering link and key. The records are then looked up by identity.
- For exposure, only the first release per session group counts. A record is exposed if its position is at or after any
  release to its group, which is the same as at or after the first.
- `is_bulk`, `units`, the preview, the digests, the barrier and the purge are not changed.

The first version had a fault that its own test found. Without table statistics, PostgreSQL chose to read all records
of the tenant for each child. `OFFSET 0` in the last step prevents this. A mutant removes it, and the test fails.

## What is checked now

New tests in `tests/test_deletion.py`, class `DeletionCase`:

| Test | From | Checks |
| --- | --- | --- |
| `test_T84_every_kind_of_dependent_is_previewed_and_no_other_record` | D4 §§12.6, 13.3 | Each kind of dependent is shown with its effect. Records of another group, or written before the release, are not. The `copy_of` edge is inserted with SQL, because no operation of this slice writes one |
| `test_BULK1_a_deleted_record_is_no_remainder_of_the_scope` | D4 §12.6, R-12 | Deleted and unreadable records do not count as left. One more readable record does |
| `test_T168_a_small_deletion_does_not_read_the_other_records` | D-128 | Beside 3,000 other records, one pass reads fewer than 750 rows of `record`. The old code read 6,051. The test does not count the other tables |

**Old against new.** A scratch script (`scratch/equal.py`, not for the commit) ran both versions on random graphs and
compared the full result of `snapshot`, or the refusal, and the full list of `_descendants`.

| Run | Graphs | Descendant lists compared | Served previews (of these bulk) | Refusals | Result |
| --- | --- | --- | --- | --- | --- |
| seed 3, final code | 400 | 2,000 | 5,812 (2,741) | 28,103 | equal |
| seed 4, final code, also "all that is left" and "all but one" | 300 | 1,500 | 4,583 (2,128) | 24,792 | equal |

- The graphs hold chains, diamonds, renderings, checkpoints, coordination records, several scopes and people, tags,
  sessions that change group, and targets and ancestors that are already deleted. The database's rule of one human per
  tenant was dropped in the scratch database to allow several people.
- Identities are random, so a seed repeats the shape of a graph and not its exact sort order.
- The comparison itself was tested with six of the mutants. It found all six. `p4_deleted_record_remains` was missed at
  first; the "all that is left" cases were added for it, and then it was found.
- "Excluded inputs" (records that the caller cannot read, other scopes, non-authored kinds) are in the graphs.

## Measurements

Times of one `snapshot` pass, medians of 3 (whole scope at 100,000: one run), old and new in turn. "Filled" means that all
dependence tables grow with the store: 9 of 10 records are events, 1 release per 5 records with 10 revisions each,
50 sessions. "Records only" is what the scaling study cloned. All numbers are from a repeat on 25 December on a quiet host, with
one other test process of mine beside it. A first series on a busy host (load 40 to 60) gave the same picture with times up to
twice as long. In brackets: processor time of the database server plus the client, in ms, where it says more than the wall time.

| Filled, fresh statistics | 1,000 old | 1,000 new | 10,000 old | 10,000 new | 100,000 old | 100,000 new |
| --- | --- | --- | --- | --- | --- | --- |
| One record | 31 ms | 4 ms | 2.2 s (2,157 + 11) | 5 ms | over 60 s | 26 ms (30 + 2) |
| One record with 500 descendants | 0.36 s | 0.32 s | 2.5 s (2,340 + 204) | 0.30 s (133 + 203) | over 60 s | 0.36 s (180 + 215) |
| One released record | 33 ms | 6 ms | 2.2 s (2,197 + 13) | 10 ms | over 60 s | 41 ms (37 + 2) |
| One record released early, so that much of the store is exposed | 44 ms | 16 ms | 2.4 s (2,313 + 92) | 0.12 s (50 + 76) | over 60 s | 0.71 s (340 + 432) |
| Whole scope | 0.22 s | 0.25 s | 1.95 s (803 + 1,332) | 1.99 s (843 + 1,374) | 23.4 s (9,710 + 15,565) | 22.8 s (9,430 + 15,226) |

| 100,000 rows, other conditions | Old | New |
| --- | --- | --- |
| One record, filled, stale statistics | over 60 s | 25 ms (27 + 2) |
| One record, filled, statistics never collected | over 60 s | 49 ms (50 + 2) |
| One record, records only, stale | 0.56 s (423 + 175) | 3.6 ms |
| One record, records only, fresh | 0.58 s (410 + 182) | 3.5 ms (the same as at 1,000 rows) |
| Whole scope, records only, fresh | 4.5 s (1,540 + 3,188) | 4.1 s (1,390 + 2,965) |

The new `_descendants` statement for one record touched 52, 353 and 3,359 buffers at 1,000, 10,000 and 100,000 filled rows, all in
memory. This is the linear rest of F-P4-02.

- "Over 60 s" means stopped by a limit of 60 s for one statement. The true time is not known.
- Why the old code was much slower on the filled store than in the study: its cost was records times releases. This may
  also be why the study's real stores were slower than its cloned ones. That was not tested.
- **Query plans.** With stale, fresh and no statistics the new statement looks records up by identity. It scans
  `ancestry_edge` and `coordination` twice, and `release`, `declaration` and `rendering` once. A forced generic plan took
  120 ms instead of 17 ms at 100,000 rows. Its plan was not kept.
- **Many descendants.** The time goes to the rights check of each shown descendant, about 0.8 ms each, up to 1,000,
  in every pass. This piece does not change that.
- **A whole scope** costs what it did. There the deletion is as large as the store.

**Whole requests** through the daemon's handlers, for one small record. Two runs each. The store had also keys, spans,
results, release rights and one E1 segment row per 256 positions.

| Rows | Preview old | Preview new | Confirmation old | Confirmation new | Two purge steps, new |
| --- | --- | --- | --- | --- | --- |
| 1,000 | 0.19 s | 0.09 to 0.10 s | 0.22 to 0.24 s | 0.14 s | 0.24 s |
| 10,000 | 6.9 s | 0.10 to 0.11 s | 4.9 s | 0.17 to 0.22 s | 0.21 to 0.25 s |
| 100,000 | not run | 0.17 to 0.19 s | not run | **3.4 s** | 0.23 to 0.30 s |

## Findings

- **F-P4-01 (product, scaling, open; for piece P6). The barrier commit grows faster than the store.** The statement for the
  affected segments in `deletion._block` took 54 to 63 ms, 0.32 s and 3.2 to 3.9 s at 10,000, 30,000 and 100,000 rows, and touched 95,826, 335,555 and 1,860,894
  buffers.
  It is most of a confirmation at 100,000 rows. The plan reads the tenant's index entries once for each segment (390
  segments), so its cost is segments times records. It runs inside the commit, so other commits wait. The segment rows were
  synthetic. In a trial, the main condition alone (segments that hold a target), started from the target, took 0.5 ms at
  all three sizes. The conditions for tiers A and E2 were not tried that way.
  A preview with its confirmation takes 3.6 s there on a quiet host. So 1,000 deletions one after another fill the hour of
  D-128 with nothing to spare; on the busy host it was about 80 minutes. D-128 names no store size; 100,000 rows is the reading of
  the scaling study.
- **F-P4-02 (product, scaling, open; needs a migration).** The rest that grows with the store in `_descendants`. Indexes
  added one after another in scratch, 100,000 filled rows, one record:

  | Index | Size | Statement after it |
  | --- | --- | --- |
  | none | | 17 ms |
  | `ancestry_edge (tenant_id, parent_ref)` | 3.8 MB | 12 ms |
  | `ancestry_edge (tenant_id, split_part(parent_ref, '@', 1)) WHERE edge_kind = 'exposed_to_session_releases'` | 0.4 MB | 13 ms |
  | `release USING gin (released_revisions)` | 11 MB | 5.8 ms |
  | `declaration (tenant_id, referent_ref) WHERE referent_ref IS NOT NULL` | 2.2 MB | 2.7 ms |
  | `rendering USING gin (edit_link_refs)` | 0.5 MB | 2.1 ms |
  | `coordination (tenant_id, key_ref)` | 0.3 MB | 1.9 ms |
  | `coordination USING gin (basis_records)` | 0.5 MB | 1.1 ms |

  What the indexes cost each write was not measured. At 17 ms the need is not urgent.
- **F-P4-03 (reading, open; for the owner of D4 §12.6).** A scope holds one event and one applied rendering of it. A deletion
  that names the event also deletes the rendering, and nothing is left. It is still not treated as a whole-scope
  deletion: no hour of delay, `serving_blocked` at once. The rendering counts as "another readable record", because it is a
  derived unit and not a target. Old and new code do the same. D4 §12.6 says "when it deletes a whole scope"; it does not
  say whether derived units count. Kept as it was, because the task asks for equal results.
- **Smaller steps that grow with the store.** `units` reads all renderings of the tenant: about 6 ms per pass at 100,000 rows
  (7 ms without statistics). A plan by tag still tests each record of the scope; every tag is refused today. If nothing else in
  the scope is readable, the search for another record reads the whole scope once, as before.
- **Purge steps.** The two steps showed no statement above 6 ms and no clear growth. This is weak evidence: the target was in
  no segment, there were no segment files, and only one deletion was open.

## What stays open and weak points

- D-128's 1,000 deletions in an hour were not run. F-P4-01 decides it.
- The work test uses one selection of one record and only the table `record`. A slow plan on another table would pass.
- PostgreSQL may still choose other plans on data of another shape. Three states of statistics were tried on one shape.
- The new cursor is one more round trip per pass for explicit deletions of at most 100 units.
- None of the new tests needs Unix sockets or is expected to fail.

## Runs

Final code, on the quiet host unless noted. At most two test processes at once.

| Module | Result |
| --- | --- |
| `test_deletion` | 40 tests, OK |
| `test_bulk_delay_db` | 5 tests, OK, 17 minutes |
| `test_lifecycle` | 24 tests, OK (2 skipped) |
| `test_increment16c5_db`, `_round1`, `_round2` | 22, 12, 8 tests, OK (3, 2, 0 skipped) |
| `test_increment16c7_db`, `test_increment16c8d_db`, `test_archive_ops` | 13, 15, 32 tests, OK |
| `test_increment16c8a_db` | 32 tests, 5 skipped, **1 error** (Unix socket) |
| `test_increment16c6c_db` | 85 tests, 23 skipped, **2 errors** (Unix socket) |
| `test_increment11c_db`, `10b_db`, `16c6b_db`, `test_skeleton`, `test_allocation_growth_db`, `test_overview_replay_db` | 40, 53, 19, 38, 3, 2 tests, OK (busy host) |
| Deletion and purge tests of `test_increment16c8b_db`, `16c8c_db`, `16c6a_db` | 10, 6, 2 tests, OK (3, 0, 0 skipped; the first two on the busy host) |
| `test_bulk_delay_db.ThousandEvents` with both versions side by side | OK twice; 33 snapshots each time, all equal |

- **To be run outside the sandbox.** Three tests stop when they open a Unix socket, which the sandbox refuses:
  `test_increment16c8a_db.RetiredNamesMirror.test_S6_offsite_authenticated_log_excludes_names_from_purged_frame`,
  `test_increment16c6c_db.RoundTwoMirror.test_S6_T112_authenticated_secondary_log_has_no_removed_text_or_plain_hash` and
  `RoundTwoMirror.test_V29_capture_waits_for_the_real_mirror_stage`.
- **Disturbed by load, then passed.** `test_lifecycle.HistoryAndVisibility.test_OV2_grant_narrowing_fences_held_overview` failed once at load
  60. It does not delete. It passed three times alone and in the quiet run. A run of that module over the old deletion code at
  high load also had three failures; it was stopped early, so their names were not printed.
- `test_bulk_delay_db` ran into my limit of 30 minutes on the busy host. Its time goes to capture: each snapshot in it took 0.01 to 0.05 s with
  either version. An earlier log shows 7 minutes for its long test. Why it is slower now was not examined.
- Not run: the deletion tests of `test_index_rebuild_db`, `test_increment11e_repair_db`, `test_contained_restore_db` and
  `test_increment16c8f_db`, and the full suite.

**Mutants.** 19 new, `p4_`, in one block at the end of `tests/review_mutants.py`. All 19 fail at the intended assertion. The existing
`c16c8b_whole_readable_scope_immediate` had to be anchored to the changed line and still fails its test.
`p4_unreadable_record_remains` first survived the test it named; the test for the remainder of a scope was extended, and it now fails
there. Anchor check: 2,302 definitions, 0 invalid.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/deletion.py` | `0528e7435b2646762d536206688ff10828f52d93c9b6bdedde9d8266ddcab031` |
| `tests/test_deletion.py` | `56eae8644b0af3ea1ed78ee63c1b9e3865f5cb0451857e1de3956c63cd7898a2` |
| `tests/review_mutants.py` | `ac91bac9947f80259d591b83bb84c6b6b8385fa6a40eb6d7fc0d1c73f0aa311a` |
| `tests/README.md` | `a2ca17902be1cfddb309e737bd1831432d554f879f21a99da0f746939065b2a6` |

## Answers to the common questions

- **Material findings.** F-P4-01, F-P4-02 and F-P4-03 above. No agents were launched.
- **Realized results.** Yes: tests, comparisons and timings, all on synthetic data. No gate evidence was prepared. Examined: the preview, the
  confirmation, the barrier commit and two purge steps of one small deletion, and the snapshot in five cases. Not examined:
  real stores, real segment files, many open deletions, concurrent writers, replicas and restores, memory use, the write cost of indexes,
  and stores above 100,000 rows. Material here means: it changes a result, or takes a visible part of the 3.6 s per request.
- **Variants.** Two versions of the `_descendants` statement: the first, and the same with `OFFSET 0`, added after the work test failed.
  Seven indexes were added one after another, for information only. One other form of the segment statement was timed, not
  delivered. The random comparison was extended once, and one test and one mutant were corrected after a mutant survived. The choice was by
  equal results first and rows read second. The same generated data served for building and checking; none was held back. The first version
  passed a comparison of 60 graphs (seed 1); a run of 250 graphs on it (seed 2) was stopped unfinished and counts for nothing.
- **D1/D2 authority.** None was relied on. The judgments rest on D4 §§12.6 and 13.3, reading R-12 and D-128.
