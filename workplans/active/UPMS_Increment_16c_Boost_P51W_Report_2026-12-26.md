# UPMS increment 16c boost P51W · dated backup checks

26 December 2026 · SSDP 7.2.1 · F118 integration and builder evidence

Amendment 23 draft 13 (`bb83a73d7756469e95fc93143a33586b63cf51f052798f596920acad67b5b763`) remains provisional. The P51V Claude review was a PASS in that scope (`62dab8669ce4ef6727324deff97945160bc6edac00a65766ec9103c0b7fa416c`). **SERIOUS CHALLENGE F-RP51-01 remains with D3/D4.** A19 requires fresh presence and identity proof for each statement. The owner vote still governs the change. The journal remains step 48.

## Repairs and limits

- **Merge and -01.** Both proof paths survive the merge. Required removal preserves P54M’s typed log failures and checks the authenticated prefix. Nonblocking status keeps its second proof check. P35U’s startup still records the clock and order after the writer lease, then settles open reads before serving. The process witness kills a full read after it sees corrupted bytes, kills the next start inside settlement, and then verifies that only that copy gains doubt. It checks both other copies, on two targets in total, and the first clock and advancing start order.
- **-02, -03, -05 and -06.** A check binds the recorded place before reading any archive bytes and compares the local directory again afterward. A later turn settles an open entry whose thread is gone. Failed-read delays grow to at most a day, including an older stored delay, and a good read clears the delay. A definitely absent local or declared directory records a bad look. Comparing the directory twice leaves the swap-away-and-back interval noted by the review.
- **-04 and BK-6.** An uncertain append makes an otherwise sound copy C while its receipt can still be associated with that copy. Status may keep authenticated past success, and it withholds current credit until the append is settled. Four short tests cover clock-based turns, C beside a declaration, both archive warnings with a silent configured replica, and scheduled pruning. The archive-only restore test leaves a valid file on the provider but restores from a cut before its publication proof. It expects N with no look time. The remaining unexercised BK-6 trajectories from the review are an older stale copy beside a bad newest copy and a declaration, two conditions on one line, the retention control behind an unchanged listing, a move with a look in flight, a real read longer than a listing turn, and a read hitting the one-hour limit.
- **Size.** The specified folder descriptor, test-only wait, dual absence interpretation, observer-name hash, `full=`, given-up-listing arm and timestamps in the epoch are gone. Draft 13 still requires the final-name boundary, and the second proof check stays. Canonical change times are read when reporting reset doubt. Old step-48 journal records still compare by their epoch identities.

Net product change against the incoming F118 tree after resolving the merge is **+46 lines** (117 added and 71 removed). The journal adds 22, backup adds 21, the transfer worker adds five and archive operations removes two. The binding, typed uncertainty, orphan settlement and legacy journal handling account for the additional code. Using the review's 443-line P51V attribution, the combined estimate is about 489 lines. The copy has no pristine F118 export without the imported P51V code for an exact combined diff.

## Runs

| Whole module | Result | Text log |
| --- | --- | --- |
| `test_backup_p51t` | 41, OK | `p51w-test_backup_p51t.log` |
| `test_backup_p51s` | 9, OK | `p51w-test_backup_p51s.log` |
| `test_backup_p51_policy` | 11, OK | `p51w-test_backup_p51_policy.log` |
| `test_backup_p51r` | 12, OK | `p51w-test_backup_p51r.log` |
| `test_backup` | 144, OK | `p51w-test_backup.log` |
| `test_backup_work` | 69, OK | `p51w-test_backup_work.log` |
| `test_archive_ops` | 42, OK | `p51w-test_archive_ops.log` |
| `test_archive_custody` | 13, OK | `p51w-test_archive_custody.log` |
| `test_migrate` | 17, OK | `p51w-test_migrate.log` |
| `test_upgrade_one_transaction` | 35, OK | `p51w-final-test_upgrade_one_transaction.log` |
| `test_upgrade_source` | 18, OK | `p51w-test_upgrade_source.log` |
| `test_increment16c8b_db` | 90, OK | `p51w-final-test_increment16c8b_db.log` |
| `test_increment16c8e_db` | 21, OK | `p51w-test_increment16c8e_db.log` |
| `test_restore_assembly` | 67, OK | `p51w-test_restore_assembly.log` |

All 14 full modules passed (589 tests).

Individually requested older cases.

- deletion mirror observation (passed as written), `test_p42r_the_status_shows_what_the_mirror_task_saw_last_and_when`.
- BK-6 marker rotation (passed as written), `test_BK6_marker_targets_stay_exclusive_through_archive_rotation`.
- replica observation at cut (passed as written), `test_p42r4_archive_uses_eligible_check_when_another_finishes_after_cut`.
- BK-7/BK-9/W-28 process kill (passed as written), `test_BK7_BK9_W28_process_kill_has_no_archive_and_acknowledged_mode_none_survives`.

The new process cases were 2, OK, `p51w-final-test_backup_p51w.ServiceChecks.log`. The legacy BK-6 cases in 16c8b and 16c8e are in the full-suite logs.

The selected-archive/live-log test failed in the incoming merge and in the journal-disabled counterfactual at the same predecessor setup call to `upms_meta.archive_history`. The schema-40 fixture was running the current schema-47 custody sweep. The fixture now skips the sweep while preserving the payload purge, log and both restore assertions. The final selected-archive case was 1, OK. The before logs are `p51w-serving-before.log` and `p51w-serving-no-journal.log`.

The first full 16c8b run's scratch-restore rerun timed out at `restore.mid_load` and left a scratch job in the fixture's final assertion. The isolated case was 1, OK, and the final whole-module run passed. The full restore assembly used an explicit short temporary root through `TMPDIR`, which its scratch fixture requires. Native Unix sockets worked for the requested runs.

**32 of 32 mutants killed by intended assertions**. All 14 new `p51w_` faults were killed. They cover both startup calls, local and remote place checks, orphan settlement, uncertain append, three retry faults, folder absence, clock basis, declared C, replica silence and pruning. `p51w-mutants.log` gives each failing witness (source SHA-256 `877e9fc7d7799799c9ede593cbead87c4b722b315c12a1e6b53dcc47fceffb6b`). The full anchor scan found 3,810 definitions and zero invalid anchors, `p51w-anchors.log`.

## Evidence and authority

I produced, ran and inspected realized software results. The null envelope was disposable PostgreSQL, synthetic data and provider bindings, controlled clocks, typed injected faults and real process kills of fixture daemons. The fixture sentinel and log scans checked host access and payload leakage. This envelope excludes real providers, computer reboots, power loss and a production 200 ms latency measurement. An upgraded existing remote copy with usable proof and no prior dated read needs one full read before it can protect. A missing expected fingerprint or unresolved place can withhold credit without a full read.

The material tool findings are the merge conflict, the independently reproduced schema-40 fixture failure, and the tests and mutant outcomes above. No agents ran. I evaluated three product snapshots on one lineage: the merge-only intake, its no-step-48/no-start-journal counterfactual for predecessor setup, and P51W. I ran 32 isolated single-fault derivatives of P51W (14 new, 18 inherited). The predecessor fixture already suppresses the journal while it writes schema 40. The counterfactual isolates the failing call without a separate pristine F118 tree.

I searched the hash-bound accepted D1 1.22, its ratification, the Astra review and semantic history for D-65 restore-gap disclosure, F-39 identity neutrality and D-101–116 retrieval-translation tensions. I found those obligations and the recorded retrieval tension, with no dated-backup conflict in the reached records. The exact accepted D2 1.18/D-208 and core 6.34 base were unavailable in this copy. The Draft 13 limits F-A19-63, F-B33-01, F-A23-09, D-172 and F-A23-20 remain open. The one-day bound requested by the review and brief makes the draft’s repeated-delay growth saturate.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/archive_looks.py` | `e53cdebb6be784d840b9acf2ff721df1f9b4e9195451d60b58206bb16a746e96` |
| `src/upms/archive_ops.py` | `ce50a0208bd32c3a595cd5e77fcfa5539d2d06f64c2fa40cf3be3e48dea084b0` |
| `src/upms/backup.py` | `c6e3cd3238208bb0d222d61faad7cc28644724adfef4ae4ab47eee6a55813074` |
| `src/upms/backup_worker.py` | `97abc89e0a165f38d7e929b6f97a8e3cfc41b3d97aed94842d4e5ae3db5f434c` |
| `tests/review_mutants.py` | `04890954441f231e2fee81bd12931246dab57640c2fb203c381282ff1930bd11` |
| `tests/test_archive_custody.py` | `fe522ed86a9caf0f434544594eee9f25694cfb4fb1bed352fa49fe8e88e746d2` |
| `tests/test_archive_ops.py` | `d4b7102cac5d6e6f7d0c71703af966c99dae4cbc01dc58b9f156742dd0147651` |
| `tests/test_backup.py` | `5daa815a9064eaf68533199571481d2ddcb7baaf0b6864bce18596c1ff3ae7fb` |
| `tests/test_backup_p51_policy.py` | `ab984b96c3abf9e429063f9d7f8ca01ee6351ee45975d8cad883c294c8d5dbb7` |
| `tests/test_backup_p51t.py` | `51e2b57890dac90a4dde6efb6e3cb859751400002b35792abe81d9450e3f13fb` |
| `tests/test_backup_p51w.py` | `5affaaa5ca5a9f4a3a8ab9738fe6d7afdc6572e18d340efb8c158af594fdff47` |
| `tests/test_upgrade_serving.py` | `6dca0f94bf8fa97013c63c0bd10e7c177726c207c2eca36ff38ca97beaadc1ce` |
