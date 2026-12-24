# UPMS D4 0.85 Amendment 3 · Sol review 3

23 December 2026 · SSDP 7.2.1 · D4 · Candidate repair and developer evidence

## Draft 3

**NO-PASS on draft 3 for F-A3-09.** The two new rules and the F-A3-07 evidence correction pass. The X32 cells distinguish rollback from a process crash and local live purge from copy completion. Their two older evidence rows describe the narrow discard exception. F-A3-08's rationale, safety and recovery limits now qualify regeneration and describe healthy dependent parts. The remaining issue is in Effect.

- **F-A3-09 · Effect, inherited from draft 2 of this amendment.** Delete “Material realized record: these. Inspectability surfaces: none beyond them.” Use “The catalog and rewrite queues show what was retired and what remains due. Deletion status reports failed surfaces. The daemon logs failed attempts and committed discards.” Deletion status was already an inspectability surface before this amendment. Draft 3 also requires reporting for failed corrections.
- **F-A3-10 · Queue wording, nonblocking.** “One failed rewrite, of a deletion or a correction, does not keep later ones waiting” closes the inherited head-of-queue stall. To make the new rule's dependency and priority boundary explicit, use “The controller gives fresh deletions first turn. It also gives failed deletions and correction rewrites turns while their dependencies are available. It advances past a failed item and retries it on a later pass.” Deletion priority and the worker locks predate this amendment. Taking turns across failures belongs to it.
- The new staged-part sentence passes. It bars reuse of both the correction's staged part and dependent staged coverage. Requested rebuilds previously waited for correction cleanup. This publication risk comes from the new rebuild permission. The longer wait for cleanup behind a rebuild is also a consequence of that permission.

Draft 3 SHA-256 is `21abf21926e9c84d47e8a0a2943c61f509cb8622597ba5001c8c7cf37b91e64f`. Claude's code review is `ffaa90e0e0404e11e4fbfb2520ae85fa8830ad9520f92a87b0c15706e9d574b6` and its disposition is `8116fefc0a31be1dfaa6eee1de0269acb705ef0b2415a14c5b6b02ca1ae07a10`. D-209 through D-211 bind the base material. The export matches Claude's starting hashes for purge, similarity, index jobs and X32. Its README and mutant registry were already newer than the files Claude reviewed.

## Repairs and evidence

- **F-A3C-01.** A tick takes a fresh deletion step first, a separate failed-deletion step and a correction step. The latter two advance after failures and wrap at a fixed commit-position ceiling. An eligible row present throughout a pass is reached within that pass's finite set of positions. Work that enters behind the cursor is eligible in the next pass. Fresh work that makes progress keeps barrier order. A deferred fresh item yields its turn. The committer still tries the scope worker locks without blocking. Corrections yield to purging in their own scope and other scopes can build. X32(f) exercises two corrections in the same scope and in different scopes, a fresh arrival before cursor wrap, a deletion kept in a failed state throughout the witness ahead of a second failed deletion, continued fresh-deletion priority, and real healthy-scope A appends.
- **F-A3C-02.** The requested served A rebuild excludes queued staged parts and their forward dependencies from the coverage it can reuse. The existing bind step retires the obsolete parts and the existing epoch checks fence concurrent corrections. X32(g) reads the published vectors before cleanup, checks that the corrected revision is absent, checks both staged retirements and verifies the survivor's complete vector stream.
- **F-A3C-03.** The daemon reports identities and error classes without payload or exception text. It emits a repeated failure only when its diagnostic changes, or if a failure recurs after progress. It preserves the quarter-second poll plus the one-second failure pause. PostgreSQL errors have their own deletion status reason and keep their database exception class in the log. Tests use a real PostgreSQL statement error, a changed error, and a daemon wait check.
- **F-A3-11 · Code discovered during F-A3C-03.** The amendment candidate could mark the next rewrite failed if a database error arrived after the prior rewrite committed. The candidate's database catch created this exposure. The revised handler checks durable progress before marking a failed surface. A simulated lost database reply after a real rewrite commit verifies that the next entry remains due and keeps its status. Draft 3 already gives the right rule. “After an uncertain commit, resume from the durable catalog and rewrite queue.”
- **F-A3C-04 / X32.** The three tiers now have real survivors on both sides of the target and lease expiry during the damaged read. The A case checks for live segment keys without a building or published segment immediately after discard and after later indexing. The README describes the queue turns, staged coverage, and log behavior.

## Final module runs

Python 3.12, PostgreSQL 16.15, Unix sockets and the supplied model and tokenizer. **59 modules, 1,934 test methods reported.** 1,925 completed without skips. Eight whole tests and one subtest were skipped. Zero failures or errors. `test_index_rebuild_db` includes the 23 X32 cases. The logs are `a3-final-<module>.log`. The counts include skips and any tests a module inherits.

| Module | Ran / skipped | Module | Ran / skipped |
| --- | ---: | --- | ---: |
| `test_archive_ops` | 32 / 0 | `test_increment16c6c_db` | 83 / 0 |
| `test_coordination` | 20 / 0 | `test_increment16c7` | 5 / 0 |
| `test_daemon` | 34 / 0 | `test_increment16c7_db` | 13 / 0 |
| `test_deletion` | 38 / 0 | `test_increment16c8a` | 10 / 0 |
| `test_gateb_b3_capacity` | 9 / 0 | `test_increment16c8a_db` | 32 / 0 |
| `test_gateb_b3_glue` | 145 / 7 | `test_increment16c8b` | 5 / 0 |
| `test_gateb_enablement` | 14 / 0 | `test_increment16c8b_db` | 88 / 0 |
| `test_gateb_integration` | 52 / 0 | `test_increment16c8c` | 5 / 0 |
| `test_gateb_layout` | 7 / 0 | `test_increment16c8c_db` | 24 / 0 |
| `test_gateb_lock` | 8 / 0 | `test_increment16c8d` | 7 / 0 |
| `test_gateb_routing` | 69 / 0 | `test_increment16c8d_db` | 10 / 0 |
| `test_gateb_scope_a2` | 36 / 0 | `test_increment16c8e_db` | 13 / 0 |
| `test_gateb_upgrade` | 55 / 0 | `test_increment16c8f_db` | 17 / 1 |
| `test_increment10b_db` | 53 / 0 | `test_increment16c_db` | 24 / 0 |
| `test_increment11a` | 12 / 0 | `test_index` | 42 / 0 |
| `test_increment11a_db` | 90 / 0 | `test_index_e2` | 23 / 0 |
| `test_increment11b_db` | 57 / 0 | `test_index_rebuild_db` | 71 / 0 |
| `test_increment11c_db` | 40 / 0 | `test_lifecycle` | 24 / 0 |
| `test_increment11e_db` | 17 / 0 | `test_migration_contract` | 44 / 0 |
| `test_increment11e_repair2_db` | 11 / 0 | `test_mutant_launcher` | 5 / 0 |
| `test_increment11e_repair3_db` | 4 / 0 | `test_overview` | 48 / 0 |
| `test_increment11e_repair_db` | 19 / 0 | `test_replica` | 62 / 0 |
| `test_increment16b` | 38 / 1 | `test_restore_assembly` | 44 / 0 |
| `test_increment16b_db` | 24 / 0 | `test_search_waiting_db` | 70 / 0 |
| `test_increment16c5_db` | 21 / 0 | `test_serving_exclusion_db` | 16 / 0 |
| `test_increment16c5_round1` | 12 / 0 | `test_session_capture` | 39 / 0 |
| `test_increment16c5_round2` | 8 / 0 | `test_skeleton` | 38 / 0 |
| `test_increment16c6a_db` | 69 / 0 | `test_upgrade_image` | 45 / 0 |
| `test_increment16c6b_db` | 18 / 0 | `test_upgrade_matrix_db` | 5 / 0 |
| `test_increment16c6c` | 10 / 0 |  |  |

- B3 glue skipped `test_T14_anchor_restore_records_after_real_stop_and_post_stop_sample`, `test_layout_source_unproved_stop_preserves_live_residents`, `test_layout_source_uses_the_pg_child_through_clear_stop`, `test_pinned_postgres_uses_installed_loader_libraries_and_share`, `test_source_packets_admission_dump_and_no_spill`, `test_sparse_source_runs_over_a_recovered_cluster`, `test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt`. These require the relocatable E24 PostgreSQL build and patchelf.
- `test_increment16b.test_profile_egress_counts_denied_abi_even_when_parent_consumes_child_status` skipped the `compat` ABI subtest. The compat syscall cannot reach the guard on this host.
- `test_increment16c8f_db.test_X31_d_second_kernel_uid_is_refused_before_authentication` skipped because the second kernel UID cannot run in this host namespace.

No skips were due to blocked Unix sockets.

## Matched mutants

All 24 overlays were caught by their named X32 assertions. The 35 matched control tests passed. The 35 mutant tests failed at the intended assertion, with zero errors or skips in either group. The logs are `a3-<label>-control.log` and `a3-<label>.log`. The full registry check found zero invalid anchors across 2,111 definitions in `a3-final-anchors.log`.

| New mutant label, after `a3r3_` | Control / caught | What failed |
| --- | ---: | --- |
| `rewind_to_end` | 3 / 3 | Earlier survivor missing in E1, E2 and A |
| `expired_postings_discard` | 2 / 2 | Body removed after expiry in E1 and E2 |
| `expired_vectors_discard` | 1 / 1 | A body removed after expiry |
| `leaked_replacement_key` | 1 / 1 | Live A key without a segment at discard |
| `correction_head_again` | 2 / 2 | Second correction remains queued in both scope layouts |
| `no_round_ceiling` | 1 / 1 | A fresh arrival takes the failed item's retry turn |
| `no_wrap` | 1 / 1 | Failed correction is skipped at the end of the pass |
| `failed_deletion_blocks_corrections` | 1 / 1 | Healthy correction never rewrites |
| `failed_deletion_head_again` | 1 / 1 | Second failed deletion cannot finish |
| `fresh_deletion_goes_last` | 1 / 1 | Failed deletion gets the first turn |
| `reuse_corrected_stage` | 1 / 1 | Corrected note's vector is published |
| `reuse_stage_dependent` | 1 / 1 | Dependent staged body survives |
| `repeat_log` | 2 / 2 | Unchanged correction and deletion errors repeat |
| `suppress_changed_failure` | 1 / 1 | Changed deletion error is missing |
| `hide_database_class` | 1 / 1 | Database error appears as a live-surface failure |
| `skip_deletion_report` | 1 / 1 | Failed deletion has no daemon line |
| `fail_next_after_lost_reply` | 1 / 1 | Successor is marked failed after earlier durable progress |
| `skip_discard_log` | 1 / 1 | Committed discard has no daemon line |
| `fast_retry` | 1 / 1 | The one-second pause is missing |

The five existing overlays also failed on their matched tests. Their labels and control counts are `a3_retry_damaged_body` (3), `a3_discard_without_rewind` (3), `a3_keep_dependent_tail` (1), `a3_discard_on_key_refusal` (3), and `a3_skip_correction_rewrite` (1).

## Limits, findings and variants

I produced and examined developer evidence for the D4 decision. The material findings are the text and code findings above, the staged and queue witnesses, and the matched mutant catches. I launched no agents. The evidence covers local PostgreSQL transactions with synthetic notes, disposable daemon and replica fixtures, domain-socket paths, injected key and database errors, archive-pin and rollback fixtures, plus the affected-module regressions. For X32, the damaged A body can fail its digest check before a vector is decrypted. The orphan-key check runs at a rewrite boundary with no concurrent indexing attempt. The evidence envelope excludes a real process crash during damaged-part retirement, damage during real archive or rotation activity, production KMS and copy custody, maximum-size timing, and retrieval quality.

I chose in-memory cursors and log deduplication. After restart, the controller picks up durable rows and can report a still-failing item once again. The retry pause applies to the daemon's next tick. Repair work takes bounded turns under available dependencies. The evidence supplies no wall-clock bound for an outage, pin, or held worker lock.

I evaluated five product snapshots including one discover witness on the exported source and four successive repairs. A first repair advanced newly scheduled work a tick early. The next restored schedule timing but broke productive fresh-deletion order. The third restored that order and clarified the discard cause. The final added the durable-progress check after a lost database reply. The older trials are `a3-trial-deletion.log`, `a3-fresh-priority-trial.log` and `a3-prefund-test_restore_assembly.log`. The archived order and queue tests selected the behavior, and the database-error witness selected the final guard.

Three successive X32 fixtures were executed. The first combined the two E1 hits on a single page and checked the stage continuation on the worker's planning descriptor. The directed revision checked persisted stage data and the final fixture queries each survivor separately. See `a3-trial-index.log` and `a3-r3-directed.log`. The 19 new and five inherited mutant overlays branched separately from the final product source. The same synthetic cases served development and verification.

The first discover module run returned `budget_limited` in one subtest. The matching case passed on the exported source and on the final full-module rerun. Its initial failure was intermittent in these runs. Logs are `a3-r3-discover-initial.log`, `a3-baseline-discover.log` and `a3-final-test_increment11e_repair_db.log`. An earlier baseline launcher ran zero tests because the copy broke a source symlink. The successful baseline copy dereferenced that link.

The first daemon run passed its assertions but could not clean up through a short path tied to the daemon test process. The fixture passed and cleaned up with the alias held by its parent shell. Two Gate B modules require canonical paths for lock and readiness checks. Their initial scratch-alias runs are `a3-gateb-routing-alias-trial.log` and `a3-gateb-upgrade-alias-trial.log`. The mutant launcher also passed with a canonical scratch path after its first path comparison failed. A native tokenizer scan reported a standalone copy once in the `count` subcase and passed on repeat in the unchanged tokenizer. See `a3-mutant-launcher-alias-trial.log` and `a3-native-tokenizer-trial.log`. The first B3 glue run briefly exceeded three test processes because its harness forks a nested unittest. Its final rerun reserved two test slots. The first run is `a3-b3-glue-nested-trial.log`. Three completed module logs (`test_gateb_scope_a2`, `test_increment16c7_db` and `test_increment16c8c_db`) show a scratch-launcher parse error after unittest's OK and the fixture sentinel. The live launcher edit caused those shell errors after the interpreter had finished. Later launcher edits used atomic replacement.

## File hashes

The owner tool's pin declarations and load sites cover none of the changed files. The four older mutant definitions with moved anchors were rebound to the same code checks. The amendment and the existing review records retain their input hashes. The report is new.

| File | Old SHA-256 | New SHA-256 |
| --- | --- | --- |
| `src/upms/purge.py` | `cf20c65e37fb3cb31b4e1a9b7599c31ccf8b1273f243122f57d76abf5cf174f5` | `fc192902893ce93a26725571de2212d47b116be722e53e02643fe4561b1fb653` |
| `src/upms/daemon.py` | `ed5791ee26fc34f2d5335855868789d9acd5aecede3c29644649255264a47935` | `9b9a586db29e156d7bda74bf86501295ec083b11a5318c94e648686ffe925f09` |
| `src/upms/index_jobs.py` | `47ae1f9c14523c87f70c19bdccacca29267d81781f649cacb117fdb83654b107` | `cd38bffa62be86f846174f4a3b8469011954fa9016a2eda9151d74e468661802` |
| `src/upms/README.md` | `3137c81a4f06faf2e415c5c6a6b1ce137cf89daa6738211dfdb78b80f33f20a2` | `a41bbd1dfc7c01c9a7fdfc64088ded97fe96b6240e75b11a84e002b2a120589b` |
| `tests/test_index_rebuild_db.py` | `6764832c26c3fb6ae84f5abe0996a24bd7ed0b4c0b62b5bc1f2cf7e992eb9f21` | `2465e52e67f3a4e3847b541ccb3f49f68b5af087a38e2a7dc3f793be009aa018` |
| `tests/review_mutants.py` | `a9ae40cb2125bd561d4c3f55321eeab7ecb456553bb27cedfd44270cd4975378` | `d7d3efbe028013320989a00e655b70ed56cc2313bdbc571b849de357374285df` |
