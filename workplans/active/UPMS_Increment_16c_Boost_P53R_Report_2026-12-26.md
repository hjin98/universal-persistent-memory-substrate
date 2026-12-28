# P53R · Repairs to archive custody

26 December 2026 · SSDP 7.2.1 · D4 repair of merged P53 and P35S, on the P53R export. Claude's P53 NO-PASS review hashes to `81be1db0eb1da7cee1fa3422ada2e6df2fbf4b4afe8e4246663742f066be3a6e`.

## Findings and changes

| Finding | Resolution |
| --- | --- |
| -01 | Regenerated the recorded schema for 47 with `tools/record_schema.py`, renewed its one-transaction digest, admitted the full 46 registry as a predecessor, and updated schema assertions and the migration list. |
| -02 | A replayed deletion with no key row ends its unit's archive window at the first proved purge. A missing creation still gives an open lower bound. The replay fixture then publishes a later inventory row and checks that the deletion stays complete. |
| -03 | Deletion status uses the union of disjoint unit windows and reads the current history once. Retirement groups archive cuts into current, foreign and unmarked histories, screens by overlap and latest activity, then probes newer writes for an exact recheck. A first query trial still made 3,012,903 comparisons at the largest size because PostgreSQL could run the exact probe first. A conditional enforces the screen before probing. Status shares its archive, staging and restore lookups across all keys. |
| -04 | The archive writer selects the original inventory shape on schemas 40 and 44. A build derives history from its own snapshot and writes staging lineage when that schema has the column. The schema-44 image run exposed a rejected modern publication witness. Legacy archive entries now retain the predecessor wire shape while the transfer still verifies the bytes. The private-stage build fence is renewed to 47. P35S's `proved_secondary` is used by the daemon after migration. The private archives-only replay has no such reader or writer. |
| -05 | A foreign cut cannot hold a unit born after the restore. An unmarked archive may come from the current history, so a covering cut still counts. Unknown cuts still count. |
| -06 | The durable staging, built archive and publication history are asserted separately in a real local archive fixture. Nine fault definitions live at the end of `tests/review_mutants.py`. |
| -07, -08, -09 | Per-copy reasons remain open because the existing fields already carry closure, exit or publication evidence. The stale 8b hunk remains excluded. The older custody summary still supplies bounds for restore sources, secondary and physical custody. The portable comparison takes its bounds from the per-unit evidence. |

The owner can finish a replayed deletion whose unit is missing once the older holds leave. Archives from earlier histories usually stop extending the wait for newly created memories. The outside-copy question still follows possible writes and missing proof.

Lost-target exits, hidden provider copies, unknown work folders, and per-unit cryptographic erasure remain open. The archive write-position index adds migration work proportional to archive inventory.

**Authority.** D4 §§5.2, 5.4 as amended by D-219, 12.6, 14.2, 14.5 and 15 govern the repairs. For core 6.34 §12.7 and B1 I used Claude's hash-bound reading. The exact core and later amendment texts are absent from this export. I searched D1 1.22 F-53 and D-65, local semantic history, and the Amendment 4 and 8 reviews for retrieval coverage and replay tensions. I found the D-209 disposition of F-46.3, F621-01's T148/T167 resource qualification, and references to SC-D205-R3-01 and F-D207-R3-01. None governs this archive comparison. The exact D2 1.18 and D-208 package, off-export records and private discussions were outside reach.

**Realized record.** I produced, ran and inspected synthetic PostgreSQL, filesystem, log, schema, mutation and timing results. The null envelope is the listed disposable workloads, with no real host, provider, owner store, power-loss or production capacity result. No agents were used. Material findings appear in the table and the test outcomes below.

## Cost and verification

Seconds on the shared host, using the review's synthetic late-cut fixture and size parameters. The fixture also keeps its seed archive. Each pair is merged P53 → P53R.

| Destroyed keys, archives, units | Retirement search | Copy listing | Deletion status | Final comparisons |
| --- | ---: | ---: | ---: | ---: |
| 1,000, 100, 1,000 | 5.077 → 0.032 | 3.042 → 0.022 | 9.351 → 0.051 | 2,103 |
| 5,000, 100, 1,000 | 26.598 → 0.119 | 3.032 → 0.022 | 8.938 → 0.055 | 6,103 |
| 10,000, 300, 2,000 | 148.470 → 0.224 | 17.253 → 0.037 | 48.686 → 0.105 | 12,303 |

The `p53r-before-*` and `p53r-after-*` logs record the runs. PostgreSQL counted one history read for a retirement search and one for a status request at every size. The custody test compares one and ten late archives. The number of history and unit-window calls stays fixed, and the nine added archives add at most nine comparisons. The call bound applies to that late-cut fixture. A group with a possible hold still triggers an indexed probe of newer writes.

I evaluated twelve archive-comparison variants. The merged P53 baseline precedes the first query trial and repaired P53R, and each of the nine single-fault variants descends from P53R. The first image run separately tested the pre-fix schema-44 log shape. All nine faults failed on their intended assertions. They exercise a separate key predicate, a whole-deletion hull, send position, cleanup as absence, display-only rechecks, unconditional asking, and loss of history in the build, publication or staging. Each has its own `p53r_*.log`.

| Whole module | Result |
| --- | --- |
| `test_archive_custody` | 13 passed, including the archive work-count bound |
| `test_archive_ops` | 41 passed |
| `test_deletion` | 71 run. The listed P51T mirror-status case failed |
| `test_keys` | 26 passed |
| `test_migrate` | 17 passed |
| `test_restore` | 55 passed, including private source-stage replay |
| `test_upgrade_source` | 18 passed on the final rerun |
| `test_upgrade_image` | 46 passed, including the schema-44 log round trip |
| `test_upgrade_one_transaction` | 35 passed from the schema-40 fixture |
| `test_increment16c8b_db` | 90 run. The listed P51T archive-status case failed. BK11g missed its scratch-restore checkpoint and its cleanup assertion then also failed |

Whole-module logs are named `p53r-test_*.log`. The two targeted replica custody checks passed in `p53r-replica-compat.log`. The first image run is retained as `p53r-image-before-legacy-wire.log`. Its refusals were at `log_content`.

The full P51T failures are `test_p42r_the_status_shows_what_the_mirror_task_saw_last_and_when` and `test_BK6_archive_status_and_hub_agree_for_old_verified_and_failed_latest`. The targeted BK11g retry and its merged-baseline control both missed `restore.mid_load` and left a scratch job behind. The baseline control is in `p53r-bk11g-baseline.log`. The runs used Unix sockets. No sandbox socket refusal was observed.

## Changed files

The repair adds 67 net product lines, excluding the generated schema record. This exceeds the 40-line aim. The aggregate screening and the exact per-key recheck have separate checks, and the old schema writes retain their original column shape.

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `93b5297b8ac18d0cd04e02cf7acfd744807b934c8765df11e074c5152ad001ba` |
| `src/upms/archive.py` | `d258b60385a5366f1c594c5e17f5355106dabd985f015344152b941fcea601c5` |
| `src/upms/backup.py` | `8a31a99375e68e75a087a0e2a0d6dba07e695f6f7ead3d9190ec6ff623249464` |
| `src/upms/deletion.py` | `cb57ffcbc658673c81108fbf6a96c21dd44a0c62e7ba3bcd0284db15226f67f3` |
| `src/upms/keys.py` | `b0e3f046677f3ee791c4e7fb37188a9c22cb58be6ebe6decda1c3779b5dc6ecc` |
| `src/upms/restore.py` | `044b669907b3d014f4e57d4eedb3c65d344d4e78ba8bc624da721c1d16c5c7c7` |
| `src/upms/db/migrate.py` | `516a4b14d72c77c4bf2c16b13bdde51cb2867dc3fbce67c551922e2d9053bcb8` |
| `src/upms/db/recorded_schema.json` | `f9d2237c36063021c5bd8a91eb9b2583a7b089ecb83adee97b999ac9f33ef56c` |
| `src/upms/db/migrations/0047_archive_custody.sql` | `ccf180d17be7f6a45fa017d49c2e3428c0932c30c55b2da099826f46e3b011a5` |
| `tests/review_mutants.py` | `f383edda1877207179d62e5564c20b4f32ee9cfeca1f507ec45bd2cd972aaec5` |
| `tests/test_archive_custody.py` | `47847ddb0e5c4cf6bc363da83183e8229dab49a3868d73b40e8981dcb02a8810` |
| `tests/test_replica.py` | `ba09ebd9aab6d39556bd5c4efa22c65190532e72d0ee66c73d6fc4c76850fdb0` |
| `tests/test_restore.py` | `1e00fb73394025ee2f16a61f080f5e46063fcdfd1bc941587c15fc5dd8330380` |
| `tests/test_upgrade_matrix_db.py` | `fb71cca21e913f0140172a8ea86c3683b83fdf41a64ac83393bb30b424a618de` |
| `tests/test_upgrade_one_transaction.py` | `80e503dcae82f40d1e9dcf0e9292a394d28698771c24846e3398d910d500e3da` |
| `tests/test_upgrade_serving.py` | `638227d2909fefe061e6471d4219e72283133644e1f1a1828951251379638929` |
| `tests/upgrade_child.py` | `6843b063537f373f5e4c6ed7d4dec1df9bf1bc457bc2c53992733d865d555f06` |
