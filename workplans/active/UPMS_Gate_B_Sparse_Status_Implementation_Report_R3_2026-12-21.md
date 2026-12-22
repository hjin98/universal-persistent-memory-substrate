# UPMS Gate B · Sparse status segments: repairs after the second Gemini review (R3)

21 December 2026 · SSDP 7.2.1 · D4 implementation, unbound fixture candidate

**Claude wrote this code and this report.** The subject of the review was `916b458`, recorded in `UPMS_Gate_B_Sparse_Status_R2_Gemini_Review_2026-12-21.md`. The verdict was PASS with repairs. The repairs below have not been reviewed yet.

## 1. What changed

`sparse_segments` still runs before and after every other rule for the entries, and the two readings must be equal. Each reading now holds more:

- for each sparse segment, by its path: device, inode, mode, size, allocation and change time;
- if there is one, the same for the held PostgreSQL directory, `pg_subtrans` and `pg_twophase`.

Moving or renaming a directory changes its own change time, and adding or removing an entry changes that of its parent. So a cluster swapped out and back, a replaced `pg_subtrans` and a prepared transaction that appears and goes all make the readings differ. The last of these was a stated limit of R2.

## 2. Outcome per finding

| Finding | Outcome |
|---|---|
| R2-S1, too few fields | Repaired as above. I left out the modification time: every write and every call that sets it also moves the change time, so it adds nothing. |
| R2-S2, quota walk not tied to the held cluster | Repaired for a tree with a sparse segment, which is the only case SP-3 governs: the reviewer's swap changes the state of the held directory. The quota walk itself is unchanged, so a dense tree has the same exposure as before this work. |
| R2-S3, exemption by inode | Repaired. The walk exempts the exact path that the first reading listed. |
| R2-S4, wording | The corrected claim is in §4. The three sentences the review quotes from R2 §§1 to 3 do not stand. |
| R2-S5, carried items | Now covered by mutants: the owner condition, and FIRST's comparison. Not covered: the file-type condition and `O_NOFOLLOW`. The inventory check refuses a wrong type or a link before this code runs. The other items of R2 §2 stay open: the launch's own late cases, the 16 MiB line and a real capture, duplicate reads, and the raw error name at PREPARE. |

## 3. Checks

`test_gateb_recovery` (26), the sparse and layout cases of FIRST, PREPARE and the launch, and, with a real PostgreSQL 16 build outside the sandbox, the eight source-launch cases pass. **The full suite on this state is still owed.**

33 single-edit mutants are caught, and 4 unmutated controls pass. A first run had three survivors, each for want of a test case: a prepared transaction present from the start, a swapped cluster with a dense segment, and FIRST's comparison. I added the cases and changed no product code for them. The next run failed on an unmutated control: a PID file that appears during FIRST's walk is now refused by the second reading, with the charge message, before the closing stop reading can name it. I corrected the expected message and ran the whole table again. The changed control state still exercises the closing stop reading.

| Rule removed or weakened | Caught by |
|---|---|
| empty `pg_twophase` | `test_sparse_segment_needs_its_owner_and_no_prepared_transaction` |
| the change time in the comparison | `test_sparse_segment_changed_and_restored_during_the_check_holds` |
| the mode in the comparison | `test_sparse_segment_changed_within_one_step_of_the_clock_holds` |
| the size in the comparison | `test_sparse_segment_changed_within_one_step_of_the_clock_holds` |
| the allocation in the comparison | `test_sparse_segment_changed_within_one_step_of_the_clock_holds` |
| the state of the held PostgreSQL directory | `test_sparse_segment_changed_and_restored_during_the_check_holds` |
| the state of `pg_twophase` | `test_sparse_segment_changed_and_restored_during_the_check_holds` |
| the owner | `test_sparse_segment_needs_its_owner_and_no_prepared_transaction` |
| charge allocated bytes | `test_layout_a5_over_budget_refuses_before_enrollment` |
| a directory that cannot be read | `test_sparse_walk_refuses_a_directory_it_cannot_read` |
| FIRST's comparison of the two | `test_sparse_first_admits_only_a_status_segment` |
| the walk visits the held cluster | `test_sparse_walk_visits_the_held_cluster` |
| the service's second reading | `test_sparse_segment_changed_and_restored_during_the_check_holds`, `test_sparse_segment_changed_during_the_check_holds`, `test_sparse_segment_changed_within_one_step_of_the_clock_holds` |
| the service's comparison of the two | `test_sparse_segment_changed_and_restored_during_the_check_holds`, `test_sparse_segment_changed_during_the_check_holds`, `test_sparse_segment_changed_within_one_step_of_the_clock_holds` |
| FIRST's second reading | `test_sparse_first_admits_only_a_status_segment` |
| FIRST's closing stop reading | `test_sparse_first_admits_only_a_status_segment` |
| the exception itself | `test_sparse_first_admits_a_recovered_cluster`, `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_admits_a_recovered_cluster`, `test_sparse_prepare_agrees_with_first`, `test_sparse_prepare_needs_the_stop_after_the_walk` |
| the launch's closing stop reading | `test_layout_source_rechecks_inventory_and_stop_after_the_probe` |
| B-5 | `test_U0_unreadable_scratch_mapping_is_not_an_absent_one` |
| B-2, `confirm_durable` | `test_U0_external_ledger_classifies_its_parent_before_lease_and_publication` |
| B-2, `serialize` | `test_U0_external_ledger_classifies_its_parent_before_lease_and_publication` |
| B-2, `compare_and_append` before opening | `test_U0_external_ledger_classifies_its_parent_before_lease_and_publication` |
| B-2, just before the write | `test_U0_external_ledger_classifies_its_parent_before_lease_and_publication` |
| the whole name must match | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| the name rule | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| upper-case digits only | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| 8,192-byte pages | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| whole pages | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| only the listed files may be sparse | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| at most 32 pages | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| one link | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| the service's use of the walk | `test_sparse_prepare_agrees_with_first`, `test_sparse_prepare_needs_the_stop_after_the_walk` |
| PREPARE's closing stop reading | `test_sparse_prepare_needs_the_stop_after_the_walk` |

## 4. What two equal readings show, and limits

They show that the listed files and the three directories were in the same state at both readings. With the change time, they also show that nothing changed them in between, with one exception. The kernel's clock for that time advances every few milliseconds. A change is missed if it leaves every compared field as it was and the same file or directory had also changed within one such step before the first reading. A cluster stopped for longer than that has no such file.

- The project of a file is not read in `sparse_segments`. The quota walk reads it, and a later change of project moves the change time.
- A server that someone starts by hand after the last stop reading is not seen. The locks exclude only the service's own.
- The other limits of the earlier reports stand.

## 5. Evidence and lineage

Source-level fixture evidence only, and no gate result. This is the fourth state of one design, after `aef1190`, `55163ba` and `916b458`. Each change followed a review or a surviving mutant. R2 had dropped the mode and similar fields after a mutant survived; this state brings them back with a test that holds the clock still.

## 6. File hashes (SHA-256)

"Before" is `916b458`.

| File | Before | After |
|---|---|---|
| `ops-draft/upms-luks.sh` | `b639837b2e9f5f9fa568fa14f23f1e44db2f7e5f135304504b0ecc8e221c793e` | `199c65c9efb6742e015112e3c7bd676791673131d04a50efa723a3a77bc88166` |
| `src/upms/instance_layout.py` | `208a9584e7896cb5d0609bedefd0f1d38b2afd37ff07df68492303782789e69a` | `b8e4026a78920f37b563ab29a1e2e3a939cd57c0315524d02828fbc9b12b7a8c` |
| `tests/test_gateb_owner.py` | `782197f7f4f9d4c0a7f49b99f11b99b28c2c613852d87f3df6df0257baf3e5d9` | `265cfe06979134ca5375bc32a69149a51d7f02abcd313676831e42aeda70a001` |
| `tests/test_gateb_recovery.py` | `c3cedba8b0bf3e5dc6cba5deb41dc56d3a246d4d35fef646d82ddc463eaeff6b` | `ec28393a70642bd6045c0b21c2016e0f6b7a1a919814db662cc4437f166b9171` |
