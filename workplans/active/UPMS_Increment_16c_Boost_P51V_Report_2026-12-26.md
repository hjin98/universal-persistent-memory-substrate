# UPMS increment 16c boost P51V · dated backup checks

26 December 2026 · SSDP 7.2.1 · builder result for independent review

**Provisional under Draft 13** (`bb83a73d7756469e95fc93143a33586b63cf51f052798f596920acad67b5b763`). The owner vote is open. **SERIOUS CHALLENGE F-RP51-01 remains with D3/D4.** Accepted A19 still asks for fresh presence and identity proof on each statement. Its draft-8 file matches the hash in Draft 13. Retain that authority if the owner declines the proposal. Migration 48 is additive and belongs to this provisional build.

- **Merge.** The incoming tree assigned step 46 twice. Step 48 holds the archive journal and order sequence after secondary proof (46) and archive custody (47). I regenerated the recorded schema from a disposable database, admitted the three complete predecessor registries, and advanced the schema-44 source profile's build fence. Upgrade comparisons discount the two new objects only while virgin. The archive writer retains the required-proof behavior for removal and the nonblocking path for status. P35T's mirror outage and historical cut behavior remains in the daemon's protection reader.
- **First start (F-A23-75 and -79).** P51U recomputed earlier-boot ages from the wall clock at each question. After taking the tenant writer lease and before settling reads, startup durably records one sample of both clocks per boot on the local database. The journal holds an explicit unavailable wall sample as well. During that boot, an earlier look's age grows from the first-start placement. Dates ahead of either the first-start wall or the current wall cannot earn the corresponding credit. A new service object reads the same basis. The same-boot path continues to age a look by elapsed time from entry.
- **Seen results (F-A23-74).** The listing worker continues to retain the actual result and its target slot through a failed database write. Recording the result and its doubt remains atomic. The test witnesses an omission, a refused first write, the old credit while the outcome is pending, and N once the same omission is recorded. Credit returns after two later good entries. An interrupted listing without a recorded result may leave earlier credit in place after restart.

**Size.** The 330-line aim remains open. Attribution is about 443 net product lines using P51U’s reported 419 and this piece’s code delta. The copy has no F100 baseline for an exact net diff. The shared inventory query now selects the live copies and last attempts for L0, listing dispatch skips publication proof scanning, and the two proof paths share cut matching. The journal keeps the receipt and gets the date and expected fingerprint from the authenticated entry. P53R's cut history establishes source lineage. Final-name entry order still needs its own evidence. The largest regions are look dispatch (119 lines, Draft 13 says a slow target or long read must not hold up others), per-archive closure and comparison (90 lines, one atomic result and doubt change for all affected archives), and the archive status path (135 lines including existing fields, the stated estimate uses eligible proved publications and shows the dates of both checks). The second proof check at status still rereads the local log and sealed result. L0 reads the inventory and journal without consulting the target.

## Runs

| Whole module | Result | Text log |
| --- | --- | --- |
| `test_backup_p51t` | 32, OK | `p51v-final-test_backup_p51t.log` |
| `test_backup_p51s` | 9, OK | `p51v-final-test_backup_p51s.log` |
| `test_backup_p51_policy` | 9, OK | `p51v-final-test_backup_p51_policy.log` |
| `test_backup_p51r` | 12, OK | `p51v-final-test_backup_p51r.log` |
| `test_backup` | 142, OK | `p51v-final-test_backup.log` |
| `test_archive_custody` | 13, OK | `p51v-final-test_archive_custody.log` |
| `test_upgrade_one_transaction` | 35, OK | `p51v-final-test_upgrade_one_transaction.log` |
| `test_upgrade_source` | 18, OK | `p51v-final-test_upgrade_source.log` |
| `test_increment16c8b_db` | 90, OK | `p51v-final-test_increment16c8b_db.log` |
| `test_backup_work` | 65, OK | `p51v-test_backup_work.log` |
| `test_archive_ops` | 42, OK | `p51v-test_archive_ops.log` |
| `test_migrate` | 17, OK | `p51v-test_migrate.log` |
| `test_increment16c8e_db` | 21, OK | `p51v-test_increment16c8e_db.log` |
| `test_overview` | 94, OK | `p51v-test_overview.log` |

The four individually requested cases passed as written, covering `test_deletion` mirror observation, `test_replica` BK-6 marker rotation, `test_replica` eligible check at cut, `test_increment16c6c_db` BK-7/BK-9/W-28 process kill. The individual log names carry the full case names.

The legacy BK-6 cases inside 16c8b and 16c8e also passed as written. The first full 16c8b run had a receipt-shape mismatch across source snapshots and a scratch-restore checkpoint timeout. Both cases passed unchanged in isolated reruns on the fixed source. The first backup run expected a byte stream in the accepted-digest phase. The test now expects the Draft 13 digest path and still exercises full reads for the hashless provider. The archive custody fixture now expects both missing steps and the merged inventory exception with the injected cause. It still checks each durability boundary before target writes.

**18 of 18 mutants killed on the final source**, `p51v-final-mutants.log`. Source SHA-256 `0aa868ef0a2cfdfdd1ab18469418120618fe4a9a61f11393a0057fdd62f7537f`. The three P51V mutations respectively rebased on restart, accepted the late wall sample, and discarded a seen omission. The 3,723-definition anchor scan found only the ten reserved P53R anchors, `p51v-anchors.log`.
Additional predecessor fixtures passed in `p51v-final-test_restore.SourceVersionStage.log` (10).
Additional predecessor fixtures passed in `p51v-final-test_upgrade_matrix_db.UpgradeFromFortyDb.log` (1).
The extra serving registry case initially stopped during fixture setup, `p51v-final-test_upgrade_serving.U6Starts.test_a_registry_that_does_not_fit_or_cannot_be_read_refuses_each_program.log`. The richer schema-40 restore/purge fixture calls the current key-retirement query, which requires P53R's step-47 function. U6 now uses the existing predecessor box that exercises daemon and worker admission without purge setup. Both U6 cases passed, `p51v-final-test_upgrade_serving.U6Starts.log`. The richer restore/purge fixture remains outside this repair.

The ten requested Clock trajectories run as separate cases. They use a disposable database, controlled wall and boot clocks, a synthetic off-machine binding with real publication log and result records, and the full and brief protection builders. The missing-clock cases refresh only the other fact before sampling. The run compares dates, protection, and warning text through the shared builders. The process integration cases exercise actual commands and rendered L0. This envelope excludes real reboots, provider qualification and a production 200 ms measurement. Prior BK-6 gaps outside these cases remain as recorded in P51U.

## Evidence and authority

I produced, ran and inspected realized software results with synthetic data, disposable PostgreSQL and test-local providers, fake clocks, and injected failures. The fixture sentinel records real-host probes and the log scan checks fixture payloads. No agents or real owner/provider operations ran. Material tool findings are the merge, schema and clock results above, the BK-6 and upgrade outcomes, and the anchor check. I compared text drafts 11 and 13 via the change map and reviews 11 and 12. The product lineage is merged P51U to P51V, with an initial build and the final lease-ordered, local-durability refinement. Eighteen single-fault variants descended from each of the two build snapshots. Both runs discriminated all eighteen.

I searched the hash-matched accepted D1 1.22, its ratification, the Astra review and semantic history for restore-gap disclosure (D-65), the recorded retrieval-translation tension (D-101–116), and identity neutrality (F-39). I found those obligations and the recorded retrieval tension. The dated status changes leave restore-gap disclosure and retrieval as before. The exact accepted D2 1.18/D-208 and core 6.34 base texts, the external issue records, and the review 13 artifact were unavailable in this copy. Draft 13 carries F-A19-63, F-B33-01, F-A23-09, D-172 and F-A23-20 as open.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `f96ddfa37d728ab02e5d60b1d97c8393beee7b0436ec78fd7dcfcf76941dbaef` |
| `src/upms/archive_looks.py` | `a08f1485f126c4895a740797104ab403e2424aeec2ae0f61709e38dd9e37d786` |
| `src/upms/archive_ops.py` | `90d81c74594b55955a75fa9c0d5c630c8ee67a327f44a6855b68595b3bc90524` |
| `src/upms/backup.py` | `81869d7ac1ccec28806061b7d81393e24b8c04e6a471b4d5fa9b6dc941add976` |
| `src/upms/daemon.py` | `c6904081565289e559b709615954597c9f03cfa1246074a952356f8913e19ed7` |
| `src/upms/db/migrate.py` | `deb60c58cdf35ee5aef4cadf92c0dee679696a6d944e285fc208a9922d948912` |
| `src/upms/db/migrations/0048_archive_looks.sql` | `3cea9af1dde157529ff46136e73a1b2ae76fd1f8e1a9188ae41e9750aebf89cb` |
| `src/upms/db/recorded_schema.json` | `ff1d07600c6756a179d5a6b3f532e04593e32146ccf554b6d88ad2823ff9f6ee` |
| `src/upms/restore.py` | `c7f7f06011f7165cdee162eb43af7e139049cffff6abc9bb5a844dfd8907cdff` |
| `tests/review_mutants.py` | `d2e713ef0762d3bf4d62af9e7ded7f66a6a6313c93bc5047368decb2cd3457ad` |
| `tests/test_archive_custody.py` | `68a7d961816e63937297b9e2f620bf0904f7bfc18ff2bf8302ce9d179ebb7020` |
| `tests/test_backup.py` | `9919d1c4133573c2c4378866ddf7b49cc5902201c984d4844ca6e419cd1c5d50` |
| `tests/test_backup_p51t.py` | `12d806050e01c76afbe64a20eea383db858499756c89af3f18239532cf85b45f` |
| `tests/test_restore.py` | `24dbaddb1bc48f240e7ce116b59b1c9abe738433540c0dcbeb76eb6f5468786c` |
| `tests/test_upgrade_matrix_db.py` | `d7f3dd749453eebd78ff7c9125731ef638fb1f57c4ceae8b2e13eeaa8e92a322` |
| `tests/test_upgrade_one_transaction.py` | `4203776fdb2fe859dda552d489b581dd9840edab3116e1bf146d847119b2aafd` |
| `tests/test_upgrade_serving.py` | `6dfca57e67df4b6a6615a9c01ecf00b5f275b3baca9e01fc2e95877ef59dd338` |
| `tests/test_upgrade_source.py` | `e219ab533a5b8254f2ac97383acb29b4d41e058915c21550f3cb0416285aa7b0` |
| `tests/upgrade_child.py` | `2f71f9d8003bb44ba9b51ab5da9cac7834272ca4ebbb370ae90e3181fdb1b621` |
