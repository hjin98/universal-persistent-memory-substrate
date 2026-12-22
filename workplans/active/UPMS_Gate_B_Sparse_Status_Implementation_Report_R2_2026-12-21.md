# UPMS Gate B · Sparse status segments: repairs after the Gemini review (R2)

21 December 2026 · SSDP 7.2.1 · D4 implementation, unbound fixture candidate

**Claude wrote this code and this report.** The subject of the review was `55163ba`, recorded in `UPMS_Gate_B_Sparse_Status_R1_Gemini_Review_2026-12-21.md`. OpenAI's filter stopped Codex partway through the same review, so it gave no verdict. Gemini Helium's verdict was NO-PASS. These repairs have not been reviewed yet.

## 1. What changed

The R1 report claimed too much, as the review's challenge says. There is no challenge to ratified text.

The check no longer walks first and confirms afterwards. One function, `sparse_segments`, holds `pg_subtrans` and `pg_twophase` open, reads every sparse file in the first against the rule for a segment, and requires the second to be empty if it finds any. FIRST, PREPARE and the source launch call it before and after every other rule for the entries, and the two readings must be equal. The stopped state is read before the first and after the last.

The argument is this. If the readings are equal, no listed segment changed between them, so what the walk and the quota check saw in between was still true at the second reading. `pg_twophase` was empty at that reading too.

## 2. Outcome per finding

| Finding | Outcome |
|---|---|
| R1-S1, a link in place of `pg_subtrans` | Repaired. Each reading opens the directory without following a link and looks up names inside it. |
| R1-S2, trust in the change time | Repaired for every change that breaks a condition of SP-3 and lasts: the second reading applies the whole rule again, whatever the clock says. The rest is a limit (§4). |
| R1-S3, walk not tied to the held cluster | Repaired. The walk refuses a `pg` that is not the held directory. A dense file that turns sparse during the check also holds. |
| R1-S4, witnesses | FIRST now also has the changed control state, and PREPARE the prepared transaction. The launch has only the control state; it shares the code but has no own case for the other two. The source run compares growth with the whole 1,024 MiB, not with the 16 MiB for writes other than the log, and it is no real capture. No mutant covers the owner or file-type condition. |
| R1-S5, duplicate work | Open and harmless: the walk reads each directory twice, and the service does not use the byte counts. |
| R1-S6, owner and error name | The owner is now an argument. If `pg_control` cannot be read at PREPARE's closing reading, the refusal still has the raw system error, as at the opening one. |

Amendment r5 §10 asks for conditions "checked under held descriptors in the same observation". I hold the two directories and look at the files by name inside them; I do not hold each file open. The reviewer suggested holding them. That would not detect more here, because the second reading finds a replaced file by its identity and change time.

## 3. Checks

`test_gateb_recovery` (24), the sparse and layout cases of FIRST, PREPARE and the launch, and, with a real PostgreSQL 16 build outside the sandbox, the eight source-launch cases pass. **The full suite is still owed.**

26 single-edit mutants are caught, and 4 unmutated controls pass. A first run had one survivor, a mutant that dropped the file mode from the comparison. The change time already covers the mode, so I took the mode and three similar fields out and added a case for a file that is changed and then restored.

| Rule removed or weakened | Caught by |
|---|---|
| empty `pg_twophase` | `test_sparse_segment_changed_during_the_check_holds` |
| a directory that cannot be read | `test_sparse_walk_refuses_a_directory_it_cannot_read` |
| the change time in the comparison | `test_sparse_segment_changed_and_restored_during_the_check_holds`, `test_sparse_segment_changed_during_the_check_holds` |
| the walk visits the held cluster | `test_sparse_walk_visits_the_held_cluster` |
| the service's second reading | `test_sparse_segment_changed_and_restored_during_the_check_holds`, `test_sparse_segment_changed_during_the_check_holds` |
| the service's comparison of the two | `test_sparse_segment_changed_and_restored_during_the_check_holds`, `test_sparse_segment_changed_during_the_check_holds` |
| charge allocated bytes | `test_layout_a5_over_budget_refuses_before_enrollment` |
| FIRST's second reading | `test_sparse_first_admits_only_a_status_segment` |
| FIRST's closing stop reading | `test_sparse_first_admits_only_a_status_segment` |
| the launch's closing stop reading | `test_layout_source_rechecks_inventory_and_stop_after_the_probe` |
| B-5 | `test_U0_unreadable_scratch_mapping_is_not_an_absent_one` |
| B-2, `confirm_durable` | `test_U0_external_ledger_classifies_its_parent_before_lease_and_publication` |
| B-2, `serialize` | `test_U0_external_ledger_classifies_its_parent_before_lease_and_publication` |
| B-2, `compare_and_append` before opening | `test_U0_external_ledger_classifies_its_parent_before_lease_and_publication` |
| B-2, just before the write | `test_U0_external_ledger_classifies_its_parent_before_lease_and_publication` |
| the exception itself | `test_sparse_first_admits_a_recovered_cluster`, `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_admits_a_recovered_cluster`, `test_sparse_prepare_agrees_with_first`, `test_sparse_prepare_needs_the_stop_after_the_walk` |
| the name rule | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| the whole name must match | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| upper-case digits only | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| whole pages | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| the service's use of the walk | `test_sparse_prepare_agrees_with_first`, `test_sparse_prepare_needs_the_stop_after_the_walk` |
| 8,192-byte pages | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| at most 32 pages | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| only the listed files may be sparse | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| PREPARE's closing stop reading | `test_sparse_prepare_needs_the_stop_after_the_walk` |
| one link | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |

## 4. Limits

- The kernel's clock for the change time advances every few milliseconds. A change during the check is missed only if the same file had also changed within one such step before the first reading, and its new state still meets the rule. A cluster that has been stopped for longer than that has no such file.
- A prepared-transaction file that appears and is removed between the two readings is not seen. The conditions still hold at the second reading.
- A server that someone starts by hand after the last stop reading is not seen. The locks exclude only the service's own.
- The limits of the first two reports stand, except where §2 changes them.

## 5. Evidence and lineage

Source-level fixture evidence only, and no gate result. This is the third state of one design, after `aef1190` and `55163ba`. Each change followed a review or a surviving mutant.

## 6. File hashes (SHA-256)

"Before" is `55163ba`.

| File | Before | After |
|---|---|---|
| `ops-draft/upms-luks.sh` | `cfa25318468a89c13df9f8ddadf01856c633598478227bea7235f2c6402c2b30` | `b639837b2e9f5f9fa568fa14f23f1e44db2f7e5f135304504b0ecc8e221c793e` |
| `src/upms/gateb_recovery.py` | `d63e13adba0838b00df54f4f0ebc8e24de7c7c2c406dc7e429c658cc07c88a8a` | `837f190215a24758fdd920a90cd780c9f3c803f957631aed88efcc9f90e9456b` |
| `src/upms/instance_layout.py` | `1feea1164095622d0a41f54dcdb87e339e5d736456b16544be330407bc03aa03` | `208a9584e7896cb5d0609bedefd0f1d38b2afd37ff07df68492303782789e69a` |
| `tests/gateb_sparse.py` | `4b26c6f6c69f58f8302c203adf5d0cfaac695a46c5e617bf9c9e0fa0146a87ad` | `d158a614c874a418310777b991921fdf18f8f38cee7a27586a87e5d74bafdb56` |
| `tests/test_gateb_integration.py` | `d6794ec24c18d5387e2ce12a49256214f64a62106a058d4d3d20ce9a026e31e9` | `14d0ccf8fa5c6f902639d237216bb04b1fb67bdea78bbfc1f99802d295374e28` |
| `tests/test_gateb_owner.py` | `4e099792b768dfe1da1465bc1dcb375db3e517b485cdf6502ad7bac2ab67ca99` | `782197f7f4f9d4c0a7f49b99f11b99b28c2c613852d87f3df6df0257baf3e5d9` |
| `tests/test_gateb_recovery.py` | `73f35e352685672fc02865b7516401d5980559c69d561dd3a338d0d4d9b8f26e` | `c3cedba8b0bf3e5dc6cba5deb41dc56d3a246d4d35fef646d82ddc463eaeff6b` |
