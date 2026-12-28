# P58 · Lookups that read a whole table

26 December 2026 · SSDP 7.2.1 · base F126 · D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 to 17, 19 and 20.

Some statements of a save, a read and an answer read a whole table to find a few rows. Their time grew with the store. Four indexes and five rewritten statements stop this for the places below. The quota sum is left as it was. No contract text changes.

## How it was measured

A probe made six real actions (event, note, rendering, coordination record, checkpoint, answered read). It copied their rows by SQL until the store held about 2,000 or 20,000 events. At the larger size there are 79,000 records, 38,000 processing rows, 19,000 input manifests, 20,000 releases, 2,000 renderings and 1,002 closed coordination records. The old and the new tree ran side by side in the same minutes, on a shared host with a load of about 17. Statement times are single runs with `auto_explain`. They are times inside the database.

## The spots

Times are in ms, for one statement.

| Spot | 2,000 before | 2,000 after | 20,000 before | 20,000 after | What was done |
| --- | ---: | ---: | ---: | ---: | --- |
| `reads.target`, work done on a revision | 3.0 | 0.05 to 0.1 | 26 to 35 | 0.04 to 0.1 | Indexes `input_manifest_revisions` and `processing_manifest` |
| `release.allowance_remaining`, spent allowance | 0.5 | 0.04 | 4 to 5 | 0.03 to 0.08 | Index `release_session` |
| `release.releases_covered`, sessions of 40 releases | 0.5 | 0.04 | 4.7 | 0.14 | The same index |
| `_affected_segments` of a correction | 0.19 | 0.04 | 1.4 | 0.03 | Index `rendering_links`, asked with the operator that it answers |
| `_open_rows`, open coordination records | 3.7 | 2.0 | 25 to 32 | 10 to 16 | Record looked up by identity |
| Coordination records of a search | 3.8 | 2.0 | 26 | 10 | The same |
| Coordination records of a count | 1.9 | 0.5 | 19 | 2.4 to 3.2 | The same |
| Overview, progress of the projection | 1.1 | 0.06 | 10.3 to 10.8 | 0.08 | Asked for each projection version, so existing indexes answer |

`target` ran twice in one `expand` and up to eleven times in one overview page. Renderings by their source already had an index (`rendering_source`), and by their own identity the primary key. Only the edit links had none.

Database time of whole operations, in ms:

| Operation | 2,000 before | 2,000 after | 20,000 before | 20,000 after |
| --- | ---: | ---: | ---: | ---: |
| Direct save | 4.1 | 4.3 | 10.1 | 13.2 |
| Save of a note | 7.7 | 6.4 | 21.0 | 12.3 |
| Save of a rendering | 13.4 | 9.8 | 53.7 | 14.7 |
| Checkpoint | 7.7 | 7.6 | 20.4 | 17.7 |
| Correction | 9.1 | 7.6 | 50.8 | 19.3 |
| Key offer | 27.3 | 19.5 | 142.8 | 75.1 |
| Expand | 11.3 | 5.0 | 77.5 | 5.1 |
| Evidence / history | 3.2 / 3.1 | 2.4 / 2.2 | 11.4 / 10.4 | 3.8 / 2.3 |
| Overview L0 / L1 | see below | | | |
| Count (`discover`) | 55.3 | 53.2 | 552.8 | 551.2 |
| Search | 92.8 | 86.1 | 806.2 | 769.0 |
| Deletion preview | 11.3 | 11.6 | 66.6 | 69.6 |

The wall time of a save hardly moves: about 450 to 600 ms, before and after, nearly all of it waiting for the shared disk. At 20,000 a direct save gains nothing. Its difference of 3 ms is one insert of 2 ms and noise. The wall time of `expand` fell from 194 to 123 ms.

**The overview** has 0.2 s for its builds (D4 §11.3) and used them up in every run, at both sizes and in both trees. So its time says little, and the number of statements shows how far it came. The final pair at 20,000 sent 276 statements for L0 and 271 for L1 on F126, and 643 and 606 on P58. At 2,000 it was 815 and 827 against 993 and 942. A page of a large store now holds more before its limit. How far it comes depends on the load, as before.

## What the indexes cost

One transaction inserted 1,000 copied rows with and without each index and was rolled back (median of six).

| Index | ms for a row without, with | Size at 20,000 | Rows of one save |
| --- | --- | ---: | --- |
| `input_manifest_revisions` | 0.0066, 0.0140 | 1.0 MB | 1 |
| `processing_manifest` | 0.0037, 0.0056 | 1.8 MB | 2 |
| `release_session` | 0.0058, 0.0100 | 2.1 MB | 1 for each answered read |
| `rendering_links` | 0.0041, 0.0063 | 0.04 MB | 1 for a rendering |

So a save pays about 0.01 ms and an answered read about 0.004 ms. A manifest of an index job names many revisions. Its row costs about 1 µs more for each: 1.3 ms instead of 0.26 for 1,000, and 14.7 instead of 1.4 for 10,000. It then writes three times the log (1.2 MB instead of 0.4 for 10,000).

## The quota sum

Once is not enough. The first check refuses before anything is stored or staged (evidence C-1). The second runs inside the commit, where only one save of the tenant runs at a time. It alone stops two saves at the same moment from passing the same free space together. Dropping the first would change what a refused save leaves behind. Dropping the second would lose the guarantee.

Each sum takes 3 to 4 ms at 20,000 and grows with the rows. That is 7 ms of a save, now the largest part of its database time. When the whole store holds more than the scope's quota, the exact sum runs too and takes 41 to 54 ms, also twice.

To avoid it, each scope would need a stored total that changes in the same transaction as every save, correction, purge, staged change and restore, and a check that finds a wrong total. That touches many writers and a new table. It is neither small nor sure, so it is not built.

## Found and not repaired

- **Search and count, for each coordination record.** A search sent 41,759 statements at 20,000 and 4,795 at 2,000. About 40 statements for each of the 1,002 coordination records make up nearly all of the difference. It took 12 s of wall time and 7 s of processor time. The test fixture allows 60 s where a recall has 1 s, so a real one would stop early and say so. This is the largest cost that I found. No index settles it. The access checks would have to run for many records at once.
- **An agent's save after many releases in one session group.** With all 20,000 releases in one group, listing them took 17 ms and the classes of what they released 37 ms. The exposure edge covers them all, so an index does not help.
- **Correction.** Three reads of all rows of `release_right`, 7 ms at 11,000 rows. An index on `state` would make each of the state changes of every release dearer.
- **Search and count.** One statement reads every span of the scope (about 210 ms). Eighteen lookups of rendering chains read `rendering` whole (150 to 180 ms together). The index inputs of a search read `record` whole once (22 ms).
- **Key offer.** Six statements still visit every coordination record of the kind (8 to 16 ms each). They nest a read of the small table `control`.
- **Deletion preview.** Reads `release` and `ancestry_edge` whole, three times (16 ms each).
- **Overview.** The scan of recent events read `record`, `event` and `hub_line` whole in some runs (55 to 68 ms of the 200) and used an index in others. The planner chooses by its statistics.
- **Evidence.** Children of a revision are sought through all of `ancestry_edge` (1.3 ms at 11,000). An index would cost every agent save.

## Answers, order and refusals

Three of the changed statements order by commit and identity, or return one row. In `reads.target` the order by commit left open which of two pieces of work from the same commit comes first. The old plan happened to give the order of writing. The new plan would not have. The statement now also orders by the row's place in the table (`ctid`), and a test holds it. The product inserts processing rows and never updates them.

The new form for the projection's progress asks for the versions 1 to the current one. An existing test covers an older version. Rows of a later version, left by a newer program, would no longer count. No such program exists.

## Tests and planted faults

`tests/test_lookup_plans_db.py` is new, with six tests. They run the product's own calls. Four explain the statements with sequential scans made costly and require the index. One holds the order of work. One counts the rows of `record` read beside 3,000 others, with loops made costly.

Eight faults, prefix `p58_`. Each failed at an assertion about the index, the count of rows or the order: `manifests_read_whole`, `processing_read_whole`, `releases_read_whole`, `links_without_index`, `links_asked_of_each_list`, `projection_read_whole`, `record_joined` and `work_of_one_commit_in_any_order`. Without either index of `reads.target` the planner uses neither, so the first two fail at the same assertion. Four older faults had their anchors renewed and still fail as intended: `p14_no_link`, `c10b_r1_correction_ignores_rendering_source`, `p32r2_no_hub_after_a_version_change` and `p44_version_requires_a_new_delivery`. The anchor check finds no invalid anchor in 3,839 definitions.

**Whole modules, passed:** `test_lookup_plans_db` 6, `test_migrate` 17, `test_upgrade_one_transaction` 35 (with the recorded schema), `test_upgrade_source` 18, `test_upgrade_matrix_db` 8, `test_structure` 9, `test_archive_custody` 14, `test_coordination` 23, `test_overview` 94, `test_overview_replay_db` 2, `test_capture` 28, `test_save_work_db` 19 (9 skipped, the full form), `test_lifecycle` 24, `test_release` 22, `test_sessions` 4, `test_session_capture` 55, `test_skeleton` 38, `test_serving_exclusion_db` 29, `test_search_waiting_db` 70, `test_hidden_changes` 35, `test_increment10b_db` 59, `test_increment11a_db` 90, `11b_db` 62, `11c_db` 40, `11e_db` 17, `11e_repair_db` 19, `11e_repair2_db` 11, `16c6a_db` 84, `16c8b_db` 90 (16 skipped) and `16c8d_db` 30. `test_migrate` ran before the change to the overview, which does not touch it.

**Failed:**

- `test_deletion`: 1 of 71, the known `test_p42r_the_status_shows_what_the_mirror_task_saw_last_and_when`.
- `test_increment16c6c_db`: 2 errors of 85. The sandbox refuses the Unix socket (`Operation not permitted`): `RoundTwoMirror.test_S6_T112_authenticated_secondary_log_has_no_removed_text_or_plain_hash` and `test_V29_capture_waits_for_the_real_mirror_stage`. **To run outside.**
- `test_migration_contract`: 39 errors of 45, the same on F126. It makes folders directly under `/tmp`, which the sandbox refuses. **To run outside.**
- `test_increment11e_repair3_db`: 1 of 6, in one run ("a long hit must coexist with the checkpoint"). This module is unsteady without P58. Five more runs of each tree gave failures in two of five on F126 and in two of five on P58, with the kind "first page must include a hit" on both. The exact assertion of the first run did not come back, on either tree, in 33 runs of that test alone.
- `test_increment16c8c_db`: 1 of 78, `ContextShares.test_X21_native_overflow_drops_reused_hub_lines_and_the_continuation_resumes_them`. It looks for a page that overflows by chance, and random names decide whether one comes. This needed a closer look, because P58 seemed worse at first: in 20 runs of each tree, 25 bounds were not enough 4 times on F126 and 10 times on P58. Before that, two of five single runs on P58 went on for long and were stopped, and none of five on F126. I then compared the pages part by part in 14 new runs of each tree. They have the same number of characters, the same lengths of all random names and the same tokens for the rest. In these runs it was 5 times on F126 and 6 on P58. I conclude that chance decided, and that the test should not depend on it.

The new tests need no Unix socket.

## Evidence and variants

**Findings.** Those above, and the two unsteady tests. None is a possible defect of a ratified text.

**Realized results.** I made and read timings, plans, row counts and test and mutant results on throwaway databases with made-up data. I did not examine real stores, more than 20,000 events, many tenants or scopes, several saves at once, or a quiet disk. The copied rows lack some neighbours: hub lines and task allowances were not copied. Each statement time is one run.

**Variants.** One design for each spot was kept. Before the comparison I tried the record lookup only in its present form. For the coordination test I tried two forms: the first passed with the fault planted, so I made loops costly. The order of work was added after I saw that the plan decided it. The projection's progress was added after the first comparison at 20,000 showed its cost, and has its own pair of runs. An overview run of P58 alone, in between, is not used here: it had no partner and a higher load. No timing result was dropped to choose a variant. Several early runs of the probe failed or were stopped, for faults of the probe itself.

**D1 and D2.** No judgment here relied on them. I did not search for recorded tensions.

## Changed files

Product: 20 lines more than F126 (12 of Python, 8 of SQL).

| File | SHA-256 |
| --- | --- |
| `src/upms/coordination.py` | `f28efb0d0ed444038d6fca126746055f4868986b48f627171212f53c240c079c` |
| `src/upms/db/migrate.py` | `89d9f0c57103066f9d47a19adf589114b9fe4437010e34a512da7bf142ac5782` |
| `src/upms/db/migrations/0047_archive_custody.sql` | `5dbae1fd730cc2c084e8775d6f7285ee3aa592fefdeee1e4d5d672e48aad6876` |
| `src/upms/db/recorded_schema.json` | `08caed0e27de1f565617e1c6e0b763ede8b7d0f6c13af870ea684744b5fe1fbc` |
| `src/upms/deletion.py` | `fecacd2039fff7d78e67a79fd0d0f8a926cf0195fbd353ef6ded53b2e928ff58` |
| `src/upms/discover.py` | `0146e12b8b9c1842d7907ed651e0823e6e67602d0927baa09fe30d89ee3fc35e` |
| `src/upms/overview.py` | `fb4220aaf05f4a914a4b8f26e48e6042ac113c3749bbe945cbe2c96a692381b5` |
| `src/upms/README.md` | `d604b86e19592967242c159be23827c321a5b8c45b5eab7cfe39a7d842905857` |
| `src/upms/reads.py` | `766593e861937cf82e72cf6c4dcc7774eed14eb64e783c63e18d1fb0830b3966` |
| `src/upms/search.py` | `588d0e17600dd384dc824e3c9c36a15f2d4c29b5a271b43c82f56a87176fe0e5` |
| `tests/README.md` | `76f1c05b2751db73ea96ee0af313587893ddccafc58dafeac6c56b0aeb4a38c0` |
| `tests/review_mutants.py` | `9bb101a2bf7ea09faa0ebf89ee9c76801795f89a2a533a573233ab292e44865a` |
| `tests/test_lookup_plans_db.py` | `f0eef9161dedbda3f0c9b66027c6c3934eb9e980ed746b1f6a9f822ded406f1b` |
