# UPMS increment 16c · Boost P54V · Named places after review B57

26 December 2026 · SSDP 7.2.1 · Written by Claude for review by another model family. The author accepts nothing here.

Base: snapshot F115. Authority: D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 to 17, 19 and 20. Source of the findings: `UPMS_Increment_16c_Boost_P54U_P33R4_Sol_Review_2026-12-26.md`. F-B57-02 is repaired. F-B57-01 and -03 are limits by the lead's decision. No contract and no schema changed. Product code: 23 lines added, 15 removed, **8 net**.

## What was wrong and what changed

**F-B57-02, archive targets · `backup.py`. Repaired.**
- *The entrance.* A local target with a `..` part is refused with `plan_invalid{reason: locator}`, as a remote one was. Before, the text was folded, so `link/../decoy` became `decoy` wherever `link` led.
- *Identity.* `physical_place` asks the file system for the directory by its name. Before, it asked for the result of `realpath`, which passes over a missing part. A name that leads nowhere no longer has the device and inode of another directory. It keeps its text as a place, as a missing directory did before.
- *Opening.* `LocalTarget` resolves the name once, strictly, and uses that result.
- *Both together.* The preflight compares the directory that was opened with the place that it had compared with the other targets. If they differ, the answer is `target_unavailable`, and nothing is written there.

**F-B57-02, the signal to a postmaster · `restore_command.py`. Repaired.** Two paths decide whether a process belongs to a work directory: the one on its command line and the one in its PID file. Each was compared as resolved text. Each must now reach the same directory as the one that is held open.
- If the command line names another directory, the process is left alone, as before.
- If either path cannot be resolved, there is no signal and the work directory stays: `Unproved("postmaster")`. Before, an unresolved command line counted as a foreign process, and the directory was removed.

**F-B57-01 · limit.** One step is one page read or one page written. Its few queries may end after the time. The comment of `_retire` promised more and now says this. The test that stands one timed call for the queries of a row now says so.

**F-B57-03 · limit.** Unchanged: the root and the spool of the second backup location, the wait until the scan comes round again, and the custody walk without a bound.

## Weak points and what stays open

1. `place_of` still uses `realpath` as text. It only finds two targets of one configuration that name the same place. With a link to `missing/../decoy` beside a target `decoy`, it refuses the configuration as a duplicate. That is too strict in a rare case and writes nothing wrong. Taking the name as text would miss two names of one drive that is not connected.
2. `storage_dir` also uses `realpath`. It serves the space check only.
3. For a remote that leads to a local directory, rclone opens the path itself. The comparison after opening covers only `LocalTarget`. A link that is changed between the two is not seen there.
4. The comparison ends with the preflight. The writes after it open the resolved path and follow no link, but a directory that is replaced or mounted over there in the meantime is not compared again. The disable marker and the reads of archives open a target strictly, without this comparison.
5. If a process number is reused by another PostgreSQL whose directory cannot be reached from here, the work directory is held until that process ends. Before, it was removed.
6. A local target that was written with `..` and is stored already was folded when it was stored. It stays as it is.

## Tests

Final product code, over TCP, at nice 19. Logs: `.dev/logs/boost/P54V`.

| Module | Result |
| --- | --- |
| `test_backup_work` | 72, OK (skipped=1) |
| `test_backup` | 142, OK |
| `test_backup_p51` | 11, FAILED (failures=1) |
| `test_backup_p51r` | 12, OK |
| `test_backup_p51s` | 12, OK |
| `test_backup_p51_policy` | 10, OK |
| `test_archive_ops` | 41, OK |
| `test_archive_custody` | 13, OK |
| `test_replica` | 85, OK (skipped=46) |
| `test_restore` | 58, OK |
| `test_restore_assembly` | 64, OK (skipped=33) |
| `test_gateb_routing` | 69, OK |

The failure in `test_backup_p51` is `RemoteAmendment19.test_two_remote_targets_keep_separate_outcomes_after_restart`: the first remote target ends as `failed` instead of `current`. It fails with the same difference on F115, so it is not from this piece. I did not look for its cause. The rest of the suite did not run.

New tests: `test_p54v_a_target_has_the_identity_of_the_directory_that_its_name_reaches`, `test_p54v_the_target_that_opens_is_the_one_that_was_compared`, `test_p54v_only_the_postmaster_of_the_reached_directory_is_stopped`. The last one signals a small shell process that carries the name of a postmaster. It does not run PostgreSQL. In `test_p54u_a_target_is_the_directory_that_was_named` the second check moved into the subtest, as the review asked.

**Needs Unix sockets:** no new test. `test_real_killed_and_promoted_clusters_are_reclaimed` in `test_backup_work` stops a real postmaster through the changed code. It is skipped here and should be run outside. The 46 skipped tests of `test_replica` and the 33 of `test_restore_assembly` should run there too, because some of them open local targets.

## Planted faults

`--check-anchors`: 3770 definitions, 0 invalid. All 6 `p54v_` faults were caught by an assertion. Of 4 older ones near this change, `p54u_target_is_guessed` was caught by an assertion. `p45r_target_locator_refuses_links`, `p45r_unrelated_pid_refuses` and `p45r_dead_pid_refuses` end their tests with the product's own refusal. The second test of `p45r_dead_pid_refuses` needs Unix sockets and was skipped. Two older entries needed new anchors: `p54u_target_is_guessed` and `p45r_target_locator_refuses_links`.

## Statements

- **Material findings:** the failing test in `test_backup_p51` that F115 already has. Points 3 and 4 above are not in the review. The unresolved command line that led to a removal is part of F-B57-02, and I add that it was a removal and not only a missing signal. Otherwise none.
- **Realized results:** I produced, ran and read synthetic engineering results on throwaway PostgreSQL clusters, files, links and a shell process. Not examined: a real postmaster in this path, Unix sockets, a disconnected drive, a real rclone provider, owner data, the merge with the neighbours, and the rest of the suite. I read the reviewer's probe and did not run it, because it asserts the defects. No scientific results and no gate evidence. No agents ran.
- **Variants:** one design was built. On paper I weighed a separate `unresolved` place for a name that leads nowhere. By the rule for aliases, one such target would stop the archives to every other target, also when a link only leads to a drive that is not connected. So such a name keeps its text and is refused when it is opened. After results I changed the wording of comments and the place of two checks in tests.
- **D1 and D2:** no judgment here rests on them, so I did not search their recorded tensions.
- **Neighbours at the merge:** `backup.py` changed in `_check_target`, `physical_place`, `LocalTarget.__init__` and `_preflight`.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/backup.py` | `c15a93ff0ec039a9f8fea9b942ca367c69b29750a0d93e3fec25695d67e5671b` |
| `src/upms/purge.py` | `d52d97be0df9f355b59b68c3579b4b9c707f00d8f5137a40471614b5860a58da` |
| `src/upms/restore_command.py` | `9a375e87539dc0df82462caf1dcb81ed3f69714944d4eebac268a2d1cd3f9769` |
| `tests/review_mutants.py` | `c48ded1c65f9b5e2e39d362c92108ff7b2c924efb2476d07c7e75f30f9048689` |
| `tests/test_backup_work.py` | `b245dcac3dc7b096bb3b3fe33e2a9c64591a78a5feff0c596010952907ef6b71` |
