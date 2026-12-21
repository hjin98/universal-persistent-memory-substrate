# UPMS Gate B · Sparse status segments: repairs after the Codex review (R1)

21 December 2026 · SSDP 7.2.1 · D4 implementation, unbound fixture candidate

**Claude wrote this code and this report.** The subject of the review was `aef1190`, recorded in `UPMS_Gate_B_Sparse_Status_and_A0_Repairs_Codex_Review_2026-12-21.md`. Codex passed B-2 and B-5 and did not pass the sparse rule. These repairs have not been reviewed yet.

## 1. Outcome per finding

I agree with S-01, S-02 and S-03, and there is no SERIOUS CHALLENGE to ratified text.

| Finding | What changed |
|---|---|
| S-01, conditions seen at different moments | After the walk and the project check, `confirm_sparse` finds `pg_twophase` empty through the held PostgreSQL directory. Then it finds each sparse segment unchanged since the walk: the same file, with the same change time. So all conditions of SP-3 held at the moment `pg_twophase` was read. A new link, size, allocation by a write, owner or project changes that time. An unreadable directory now holds instead of being skipped. |
| S-02, no stop reading after the last walk | FIRST and PREPARE read the stopped state again after each walk, as the source launch does. The earlier report called that reading unnecessary, and that was wrong: it left the last walk open. |
| S-03, witnesses | Table in §2. |
| S-04, wording | Corrected in §3. |
| S-05, duplicate work | The shape cases look only at the file they changed. The walk still reads each directory twice, because FIRST charges directories too. |

## 2. Witnesses of amendment r5 §10

| No. | Added to those of the first report |
|---|---|
| 1 to 3, 6 | No change. |
| 4 | The source run ends with every written range of the segment where it was, and a hole lies behind the page of the transaction counter. The whole live directory grows by less than the 1,024 MiB that capacity r6 allows the source postmaster. The run is one small query, so this is no measurement of a real capture. |
| 5 | FIRST and PREPARE: a PID file appears during each walk in turn, the last included. PREPARE also has the changed control state, and FIRST a prepared transaction. The source launch refuses a late change with a sparse segment in place. |
| 7 | FIRST and the service share the walk, the confirmation and the case list of stable trees. The late cases run on both sides, but not one for one. Their readers of `pg_control` differ in one older point: FIRST refuses a group-writable file and the service does not. |
| S-01 | `SparseMoment` in `tests/test_gateb_recovery.py`: a prepared transaction, a second link, a new size, a replacement, a changed attribute and a removal between the walk and the confirmation, and the reviewer's own case. |

## 3. Corrections to the first report

- FIRST is the only place that charges allocated bytes. Ordinary archive and resource admission also sum the live directory, by apparent size, under their own contract. That is unchanged.
- Two observations now differ for dense trees too. The service also checks the owner of the live root itself, and a change of the stopped state during a walk now holds.
- r7's answers to B-2 and B-5 are in its §8, not §7.

## 4. Checks

In a sandbox without Unix sockets: `test_gateb_recovery` (23) and the sparse, layout-A5 and launch cases pass. Outside it, with a real PostgreSQL 16 build, the eight source-launch cases pass. **The full suite is still owed.** One mutant survived a first run: the directory rule was masked, because the confirmation looked up bare names. It now uses the full path.

25 single-edit mutants are caught, and 4 unmutated controls pass:

| Rule removed or weakened | Caught by |
|---|---|
| the exception itself | `test_sparse_first_admits_a_recovered_cluster`, `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_admits_a_recovered_cluster`, `test_sparse_prepare_agrees_with_first`, `test_sparse_prepare_needs_the_stop_after_the_walk` |
| charge allocated bytes | `test_layout_a5_over_budget_refuses_before_enrollment` |
| the launch's closing stop reading | `test_layout_source_rechecks_inventory_and_stop_after_the_probe` |
| empty `pg_twophase` at the moment of confirmation | `test_sparse_segment_and_no_prepared_transaction_share_a_moment`, `test_sparse_transaction_prepared_during_the_walk_holds` |
| each segment unchanged | `test_sparse_segment_and_no_prepared_transaction_share_a_moment` |
| unchanged since the walk, not only the same file | `test_sparse_segment_and_no_prepared_transaction_share_a_moment` |
| a directory that cannot be read | `test_sparse_walk_refuses_a_directory_it_cannot_read` |
| the name rule | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| upper-case digits only | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| the whole name must match | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| at most 32 pages | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| whole pages | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| B-5 | `test_U0_unreadable_scratch_mapping_is_not_an_absent_one` |
| B-2, `confirm_durable` | `test_U0_external_ledger_classifies_its_parent_before_lease_and_publication` |
| B-2, `serialize` | `test_U0_external_ledger_classifies_its_parent_before_lease_and_publication` |
| B-2, `compare_and_append` before opening | `test_U0_external_ledger_classifies_its_parent_before_lease_and_publication` |
| 8,192-byte pages | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| B-2, just before the write | `test_U0_external_ledger_classifies_its_parent_before_lease_and_publication` |
| the directory `pg_subtrans` | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| FIRST's confirmation | `test_sparse_first_admits_only_a_status_segment` |
| FIRST's closing stop reading | `test_sparse_first_admits_only_a_status_segment` |
| one link | `test_sparse_first_admits_only_a_status_segment`, `test_sparse_prepare_agrees_with_first` |
| the service's use of the walk | `test_sparse_prepare_agrees_with_first` |
| PREPARE's closing stop reading | `test_sparse_prepare_needs_the_stop_after_the_walk` |
| the service's confirmation | `test_sparse_prepare_agrees_with_first` |

## 5. Limits

- A change that leaves a file's identity and change time as they were is not seen. The kernel's clock for that time advances every few milliseconds.
- A server that someone starts by hand after the last reading is not seen. The locks exclude only the service's own.
- The limits of the first report stand.

## 6. Evidence and lineage

Source-level fixture evidence only, and no gate result. This is the second state of one design. It changed after the review, and once more after the surviving mutant.

## 7. File hashes (SHA-256)

"Before" is `aef1190`.

| File | Before | After |
|---|---|---|
| `ops-draft/upms-luks.sh` | `7d5e36b93351b04cf854c19f8e6b49636c4908ed255c8235257cbf5db3a38905` | `cfa25318468a89c13df9f8ddadf01856c633598478227bea7235f2c6402c2b30` |
| `src/upms/gateb_b3_helper.py` | `32a2dd499ecba5eda2e425aafd50ba7041a26d7cf7f077b9ceaf85c8d3f6f3d4` | `8af0cfa5ffae01d78d5d2a6da1187dbad447a90b7e51b315305901ddbac67e53` |
| `src/upms/gateb_entry.py` | `0466380e7138db26c5f5016d7c907696eb2ddba57b0894bfd9cdf0483a64744a` | `e892ac70a0c56de93dc7ad4eba1c999829423cbe0a124b5d53153d4a6788bc82` |
| `src/upms/gateb_recovery.py` | `f86da0e498b4958997acfdb875ff6bdb254ab459a12b96c9068c151fea44145b` | `d63e13adba0838b00df54f4f0ebc8e24de7c7c2c406dc7e429c658cc07c88a8a` |
| `src/upms/instance_layout.py` | `a380fd17ab9495ebf8f61cb26bb86184580bbd8ffabed2b8fb08157e884405c8` | `1feea1164095622d0a41f54dcdb87e339e5d736456b16544be330407bc03aa03` |
| `tests/gateb_sparse.py` | `c9d094e463e6746943fd9dd233eb1678c282d6ca159cc5b7d70c6bccff3131d2` | `4b26c6f6c69f58f8302c203adf5d0cfaac695a46c5e617bf9c9e0fa0146a87ad` |
| `tests/test_gateb_b3_glue.py` | `b601526ad6c3c16b2991b1ff90694464b8c0d7a191de5ad3b41c055b15e10b63` | `8f000037b6498f27ab27b9004a6c1b89ed9f5155b832237366e41ceffeac75a6` |
| `tests/test_gateb_integration.py` | `ab2ea5291d93676ca564a70e638d6ec6d50d136ac7999933596369858a999628` | `d6794ec24c18d5387e2ce12a49256214f64a62106a058d4d3d20ce9a026e31e9` |
| `tests/test_gateb_owner.py` | `a515033153f725b0efa3a489e9b27e3ad01417c9232180adc54c3ad2d93ba3a9` | `4e099792b768dfe1da1465bc1dcb375db3e517b485cdf6502ad7bac2ab67ca99` |
| `tests/test_gateb_recovery.py` | `166ab4d11c11269279560c225b1f9b6231f8df993bf069046a78648795a42d14` | `73f35e352685672fc02865b7516401d5980559c69d561dd3a338d0d4d9b8f26e` |
