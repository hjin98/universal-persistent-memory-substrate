# Restore of an older archive: every later step now changes its rows (piece P7)

24 December 2026 · Written by Claude (AI, Opus 5.6). Not reviewed, not accepted. No gate evidence. Tree: an export of `d0a90b4`. SSDP: no version assigned, method 7.2.1.

## Result

- **The claim is right, and the fault is worse than "a report could omit a copy".** I made a real archive with the old schema 17 build and restored it with the present code (`d0a90b4`). The deletion report did not list the base backup, although that file holds the deleted unit's wrapped key. Once the restore's own open entry is settled, the report says `complete` and "no copies may exist".
- **The restore missed three changes of rows and one refusal, not two changes.**
- **Repair:** the restore loads an archive into the archive's own schema. Then it runs every later migration on the loaded rows, as an upgrade in place does. The restore no longer has a copy of any step's SQL, so a later step cannot be forgotten.
- No migration was added or changed.

## What was wrong

The old restore built the present schema first and then loaded the rows. A step that changes rows had already run, on empty tables. The restore repeated some of these changes with its own SQL.

D4 §15 says: "a base backup or log segment begun before that rewrite counts as a copy until it rotates." The first builds with a replica gave a base backup only its own cut as its range. Step 18 repairs such rows. The restore did not.

## Every statement that touches existing rows

An archive carries the tables of `canonical` and `upms_meta.tenant`, nothing else (`archive.py`). Rows of `serving` and of other `upms_meta` tables cannot differ after a load. I read all migration files after the first, which creates the empty tables.

| Step | What it does to rows | Old restore |
| --- | --- | --- |
| 3 | `restore_record.proof` gets `proven`, then loses its default | Need not: no restore existed before step 3 |
| 5 | Adds version 1 of each scope key | Repeated (`keys.backfill_versions`) |
| 7, 12, 14, 16, 21, 23, 25, 36, 39 | New columns with a constant default | Need not: the load gives the same default |
| 8, 9, 20 | New checks on segments | Need not: older rows have no scope and pass |
| 10 | Refuses renderings whose source classes are incomplete | **Missed: loaded without a word** |
| 12 | New foreign key from coordination records to key entries | **Not checked:** the load switches these checks off. I know of no build that wrote such a row, and I did not search for one |
| 18 | Lower bound of a base backup becomes 0 | **Missed** |
| 30 | `wrapped_removed_position` of a destroyed key | **Missed** |
| 31 | Units and custody summary of each deletion | Repeated |
| 32, 40 | Clears `key_rewrite_position` | Repeated |
| 36 | Clears `scan` of A segments of version `e5-2` | **Missed** (not in the critical reading) |
| 36 | Marks spans whose language detection was deferred | Repeated |
| 38 | Triggers that fill `configuration_revision` on insert | Need not: they do not run in a load, and step 38 leaves old rows empty |
| 43 | Check of observed time against its precision | Refused, but reported as a damaged archive |
| 32, 40 | Other deletes, and the reset of the projection position | Need not: not in an archive |
| 2, 4, 6, 11, 13, 15, 17, 19, 22, 24, 26, 33, 41, 44, 45 | New tables, empty columns, indexes, grants, looser rules, tables that no archive holds | Need not |

Effect of the misses, by reading: every reader that I found falls back from the missing position of step 30 to `destroyed_position`. A restored A segment has no body, so its `scan` should not matter. Step 18 matters for the deletion report and also for `keys.py` (`_retirement_ready` and the list of a key's copies), which use the same bound. I ran only the report.

## The change

| Place | Change |
| --- | --- |
| `restore.py`, `_archive_registry` | Which steps to build before the load: those that the archive records, and steps 1 to 3. Step 3 holds the restore state that keeps the instance closed |
| `restore.py`, `_migrate_loaded` | After the load, runs all other steps. A row that a step refuses gives `schema_unsupported`; the instance stays closed |
| `restore.py`, `_load` | The four repeated changes are gone |
| `keys.py` | `backfill_versions` is gone; nothing used it any more |

This is what a restore from a base backup (`physical_restore.py`) and the test of an archive (`archive.py`) already do. The private stage for schema 44 is unchanged, and so is the part about a surviving log (piece P6).

**A wait is new.** Steps 32 and 40 rewrite PostgreSQL's statistics table and refuse while another session holds a snapshot. After a large load, autovacuum can do that. The restore tries again for up to 600 s. The number is my choice and not measured. Archives of schema 40 or later never meet it.

## The real case

`4cb0fd8` is the last build of schema 17. Its own code captured a unit, deleted and purged it, made a base backup with `pg_basebackup`, and wrote an archive. The migration files of that build equal today's.

| | Old restore | New restore |
| --- | --- | --- |
| Key destroyed at position 23; base backup cut at 26; range after the restore | `[26,27)` | `[0,27)` |
| Times the unit's wrapped key is in the base backup's files | 2 | 2 |
| Base backup in the deletion report | no | yes |
| State, while the restore's own entry is open | `purged_live` | `purged_live` |
| State after that entry is settled | `complete`, no copies may exist | `purged_live`, copies may exist |

Limits of this case: the replica's daemon and standby were replaced by a small stand-in, and the check that the write-ahead log had arrived was switched off. The entry was settled by SQL, not by the owner's command. The range, the row and the files come from the old build's own code. A base backup leaves by rotation after 7 days, so the wrong report concerns an archive that is restored while such a base backup still exists.

Logs: `real17_before.log`, `real17_after.log`. Scripts: `scratch/old_build.py`, `scratch/real_restore.py`. Real archives of other old schemas were not made. Schema 40 (`d623bf4`) was not needed: no step after 40 changes rows.

## What is now checked

| Test | What it shows |
| --- | --- |
| `test_an_older_archive_gets_every_change_of_rows_that_a_later_step_makes` | Archives of schemas 2, 4, 17, 26, 30, 33, 39 and of a registry without step 36, with the rows that such builds could leave. The expected values come from the migration files. Every table equals the same rows migrated in place |
| `test_a_step_added_later_changes_the_archive_rows_without_a_word_in_the_restore` | A step 46 that changes rows works at once |
| `test_a_row_that_a_later_step_refuses_stops_the_restore_closed` | Steps 10 and 43 |
| `test_a_later_step_waits_for_a_snapshot_to_pass_and_not_for_ever` | The wait and its end |
| `test_BK5_an_older_archive_keeps_the_base_backup_that_can_hold_a_deleted_key_listed` | A real deletion and purge, an archive of schema 17, a restore that opens, the report |

The older archives in the tests hold the source's rows written into the older schema. They are not files of the older builds; the real case above is.

**Two existing tests changed.** `test_F01_old_archive_does_not_restore_an_incomplete_exclusion_proof` shortened the schema list of a present archive. No build could write such a file, and the new restore refuses it. It now uses a schema 31 archive; its checks are the same. `test_keys.Backfill` tested the removed function; step 5 is now checked by the first test above. Four older mutants have new anchors and the same intent.

## Runs

Python 3.12, PostgreSQL 16 over TCP, in the sandbox. The first pass ran beside other pieces, at a load of 40 to 99; I repeated what failed only there on a quiet host.

| Run | Result |
| --- | --- |
| The new tests, `test_deletion.ReplayDeletion` and `LegacyPhysicalProof`, quiet host | 9 of 9 pass |
| `test_restore`, `test_deletion`, `test_backup`, `test_keys`, `test_archive_ops`, `test_credentials`, `test_migrate`, `test_restore_assembly`, `test_upgrade_matrix_db`, `test_upgrade_source`, `test_increment16c5_db`, `_round1`, `_round2`, `16c6b_db`, `16c8b_db`, `16c8e_db`, `16c8f_db`, `test_structure`, `test_session_capture`, `test_replica`, `test_serving_exclusion_db`, `test_gateb_routing`, `test_gateb_integration` | Pass; tests that need Unix sockets are skipped |
| `test_contained_restore_db` | One error under load in TE-02 (`get_overview`); 3 of 3 pass on the quiet host. In three pairs of runs under load, the old and the new code each failed once with this test |
| `test_migration_contract` | 38 of 44 cannot run here: they write to `/tmp`. The old code stops the same way |
| `test_upgrade_image` | 25 of 45 stop here because their server does not become ready, probably because the sandbox refuses its Unix socket. The same 25 stop with the old code |

**To run outside the sandbox:** `tests.test_migration_contract`, `tests.test_upgrade_image`, `tests.test_increment16c8f_db` (16 of 17 skipped here), `tests.test_replica`, `tests.test_increment16c5_round1`.

**Mutants.** Seven new ones (`p7_`), each stopped by an assertion of its intended tests. `p7_older_rows_miss_the_later_steps` is the old order of work: all eight schemas, the added step and the deletion report fail. Of the four older mutants with new anchors, three were run and are stopped. `c16c8f_r2_bk1_archive_load_drops_tags` was **not run**: its test needs a Unix socket. All 2290 anchors are valid.

Logs are in the piece's log folder.

## Open points

1. **A restore can now refuse where it loaded before:** renderings with incomplete source classes from schema 9 or older, and a broken link of step 12. An upgrade in place refuses the same rows. No sentence in D4 says whether a restore, which may be the owner's last way back, should refuse or repair. I followed §5.4.
2. **Amendment 8, draft 2** says that a restore "builds the present schema, loads the archive's rows and then repeats, for these rows, every change of rows that a later step makes". That is not how it works now. Proposed: "A restore that migrates loads the archive's rows into the archive's own schema and then runs every later step on them."
3. The comment in migration 5 names `keys.backfill_versions`, which is gone. The file cannot change, because its digest is recorded.
4. A stop during the later steps leaves the instance closed, and the restore starts again in a fresh instance, as after any stopped load. Not tried with a killed process.
5. Not measured: time and disk for a large older archive. The later steps now build indexes and check constraints on full tables.
6. An instance that the old code restored from an archive below schema 18 keeps its wrong range. Nothing repairs it, and I know of no such instance.

## Closing questions

**Material findings.** The wrong deletion report; the missed changes of steps 18, 30 and 36; the missed refusal of step 10. No SERIOUS CHALLENGE. No agents were launched.

**Realized results.** Yes: test and probe runs, no gate evidence. Examined: rows after a load for eight old registries, two refusals, one real archive of schema 17 and its deletion report. Not examined: real archives of other old schemas, the online replica as a running service, large data, a full disk, a killed process, the effect of the bound on key retirement.

**Variants.** Two designs: this one, and a list of repeated changes with a test that finds new ones. I chose by reading, not by results: the list could still be filled in wrongly. My script for the real case failed twice on its own errors and then worked twice, with the same positions. The tests had errors in the test code, corrected after the first run (a wrong column name, a wrong format sign). The case without step 36 was added later. No product change followed from a result.

**Accepted D1/D2 authority.** Not relied on.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/restore.py` | `aa2abe4654d50b0c8ec39410972ce344f247b401a272a2621e7a2927fab9b3dc` |
| `src/upms/keys.py` | `11333bd020c7cf921ae4b414adc96dd42962d30b0ca3ea9cd80948e6e3a975b2` |
| `src/upms/db/migrate.py` | `6abc1c98cd31db296135a79167f7c4b8087595bfe52971da842b19f927310d28` |
| `src/upms/README.md` | `47da99a9d07f32416fea4bbdfa85d21726673346d06ac9788b72fb3154711013` |
| `tests/test_restore.py` | `e0babdf51ab1d3249d93fca0cd201320ec3fa3dfac9f7a7c61f9a7772debff97` |
| `tests/test_deletion.py` | `df9fda8e5dbcd998dae4a69cdbc9ca368be54fea96d9e6b917088587c74bc5a6` |
| `tests/test_keys.py` | `be39702e4705078de25d769813fb86730f8d51d56a2baabcf38a75bab595765f` |
| `tests/test_increment16c5_round1.py` | `ca656861c117dc99b0e5d3af2f79e170a64e0789bea567e114be9e78819c19ae` |
| `tests/review_mutants.py` | `5dd6d59f951863e92c482416d6781033650326cd315cd86d36a5779e87067120` |
| `tests/README.md` | `bc37ad5e8fa9ac2f66bde64315e07f8f36c683c6c9dd4d0f2bc0511a6ec41f31` |
| `scratch/old_build.py` | `5d81f451efdf63c5cd1d2449a32c7f860919fea8541b4b695c613e8f7860620e` |
| `scratch/real_restore.py` | `8f318925c5e5017426d75ab36f7be7b0d9aa29ddf1c4ff9bb3be226c6e9e81e5` |

The files in `scratch` are probes, not part of the change.
