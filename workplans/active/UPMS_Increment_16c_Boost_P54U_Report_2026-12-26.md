# UPMS increment 16c · Boost P54U · Two repairs after review B55

26 December 2026 · SSDP 7.2.1 · Written by Claude for review by another model family. The author accepts nothing here.

Base: snapshot F107. Authority: D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 to 17, 19 and 20. Source of the findings: `UPMS_Increment_16c_Boost_P54T_P54L_Sol_Review_2026-12-26.md`. F-B55-01 and -02 are repaired, and one sibling of -02 with them. F-B55-03 is a limit and is untouched. No contract and no schema changed. Product code: 20 lines added, 15 removed, **5 net**.

## What was wrong and what changed

**F-B55-01 · `purge.py`. Repaired.** Reading a page of finished deletions was one query for their names and then several for each row, whatever the time was. A lost database was asked again for every row, and all of them were queued.
- The clock is now asked before each row. A row that the time does not reach stays in the page. The write judges every row again anyway, so nothing is skipped and nothing is written unseen.
- If the custody walk took all the time, the one late step is now a single query for at most 16 names. The write follows in the next sweep.
- `Controller._ends_sweep` is the one rule for what ends a sweep: a lost database or replica, or a fence. Planning and writing both use it. In planning the error leaves the sweep, and the purge loop logs it as `purge_retry` and tries again. The cursor moves only after a whole page, so the same page is read again.
- Any other fault of a row stays the row's own. Its write meets the fault again and reports it.

**F-B55-02 · `backup_work.py`. Repaired.** `realpath` without `strict` drops a missing name together with the `..` behind it. So a link to `missing/../decoy` led to `decoy`, which the kernel would never reach. The parent of a former place is now resolved strictly. If that fails, `presence` answers for the place as it was named: `unresolved` is a hold, and a place that is truly gone is `absent` as before.
The scratch rule now looks at the name before it is resolved, and at the result after. Otherwise a former place on scratch whose parent is gone would have lost its hold.

**A sibling · `backup.LocalTarget`. Repaired.** It took the path from the same `realpath` and asked only whether the result is a directory. With a target that leads to `missing/../decoy`, the next archive would have gone into `decoy`. It now asks for the directory as it was named, and answers `archive_failed{reason: target_unavailable}`.

## Other places that could reach a different directory

| Place | Finding |
| --- | --- |
| A configured target or proved alias in the custody check | strict already |
| Everything that goes through `backup_work.directory` | refuses `..` and follows no link |
| `gateb_entry._scratch_reading` | not strict, but it only adds places that are refused |
| `backup.place_of`, `storage_dir`, `_inside_allocation` | not strict. They compare places or measure space. I read them and changed nothing |
| **`replica_backup.Repository`, its root and its spool** | **open.** Their parents are resolved with `Path.resolve()`, not strictly, when the service starts. A parent that leads to `missing/../decoy` would put the physical backups into `decoy`. The custody check then walks the same `decoy`. A strict call would stop the start when the volume is away, so this needs a decision on the start |

## Weak points and what stays open

1. One row's look is still a few queries. The clock is asked before the row and not between them.
2. Rows that the time did not reach go to the write unjudged. If none of them changes, that write commits an empty transaction. This needs a sweep that ran out of time.
3. After an outage in planning, the other queue goes first in the next sweep.
4. **Limit, F-B55-03.** A row that was left out because nothing was due waits until the scan comes round again. The custody walk still has no bound. A change of the file system from outside, between the walk and the write, is not seen.

## Tests

Final product code, over TCP, at nice 19. Logs: `.dev/logs/boost/P54U`.

| Module | Result |
| --- | --- |
| `test_backup_work` | 69, OK (skipped=1) |
| `test_deletion` | 71, FAILED (failures=1) |
| `test_backup` | 142, OK |
| `test_archive_ops` | 41, OK |
| `test_increment16c7_db` | 14, OK |
| `test_increment16c5_round1` | 17, OK (skipped=2) |
| `test_gateb_routing` | 69, OK |

The failure in `test_deletion` is `test_p42r_the_status_shows_what_the_mirror_task_saw_last_and_when`, known before this piece. The skipped tests need Unix sockets. No new test does. The rest of the suite did not run.

New tests: `test_p54u_a_page_judges_only_the_rows_that_the_time_allows`, `test_p54u_an_outage_ends_the_sweep_while_it_plans`, `test_p54u_a_former_parent_is_the_one_that_was_named`, `test_p54u_a_target_is_the_directory_that_was_named`.

One existing test changed: `test_p54t_a_finished_deletion_is_judged_again_in_the_sweep_that_writes_it`. Its last sweep now has time. Before, it expected a row to be judged and dropped after the time was over, which is what F-B55-01 forbids.

## Planted faults

`--check-anchors`: 3708 definitions, 0 invalid. All 8 `p54u_` faults were caught by an assertion. Of 11 older ones near this change, 10 were caught by an assertion. `p54s_parent_loop_escapes` ends its test with the `RuntimeError` that it lets through. Three older entries needed new anchors: `p45r3_outage_is_split`, `p54s_parent_loop_escapes` and `p54t_unchanged_rows_are_written`.

## Statements

- **Material findings:** the sibling in `backup.LocalTarget`, repaired, and the open place in `replica_backup.Repository`. Otherwise none beyond the review.
- **Realized results:** I produced, ran and read synthetic engineering results on throwaway PostgreSQL clusters, files and fixtures. Not examined: Unix sockets, a real database outage in a sweep, a volume that is really disconnected, production timing, owner data, the merge with the neighbours, and the rest of the suite. I read the reviewer's probes and did not run them, because they assert the defects. No scientific results and no gate evidence. No agents ran.
- **Variants:** one design was built. On paper I weighed judging the rows only in the write. The page would then be one query always, but the many queries for each row would hold up ordinary saves in every sweep. After the first run I shortened the code to keep the line limit, without a change in what it does, and added the repair of the sibling. Two fixtures changed after results. One planted fault made my fixture loop without end. It ran for some minutes and took much memory until I stopped it, and the fixture now ends.
- **D1 and D2:** no judgment here rests on them, so I did not search their recorded tensions.
- **Neighbours at the merge:** `_changes` is untouched, so P53R's two lines fit as before. P54M also edits `backup.py`; here only the check in `LocalTarget.__init__` changed.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/backup.py` | `b9deb3c9a4ee408ca270066d8f3b8838f9f7826ab36434c1503d3da20bbc5d14` |
| `src/upms/backup_work.py` | `5dc52afb1702cb75151ef3d07f3a30885706967833e9874b624f6e61bedeb462` |
| `src/upms/purge.py` | `4cad633f7b72886dd12f2e91748da7d7aed17fe1089f76eece7120129ec2297f` |
| `tests/review_mutants.py` | `429aa0a16c0df70c2b3c9c89b83046cab96330124e09724af63b7c341a0031cc` |
| `tests/test_backup_work.py` | `599752751b8d4d9f2bf02b0f6e0ddcda1a9f0597773b2cc9bdc8061e56d16b34` |
