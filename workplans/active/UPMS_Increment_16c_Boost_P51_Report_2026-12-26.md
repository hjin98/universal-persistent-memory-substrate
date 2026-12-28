# UPMS increment 16c boost P51

26 December 2026 · SSDP 7.2.1 · D4 implementation from F79 with P45R and P47 · Claude review pending

The owner brief binds D-230 to Amendment 19 draft 8, SHA-256 `b546ebc33dce34c1922243204e1e8757cc515c7fe0e92efa0906a47a2f738f6e`. Sol review 7 has SHA-256 `18364b0d813ec2806863947c42d0c7f14dc7ca537f8e124f4a27a24c8ac6b3ae`. The declared D4 0.85, evidence 1.89, Amendment 8 and core 6.34 hashes matched. The consolidated D-230 owner record was unavailable in the supplied tree and the available base reference checkout.

## Findings and changes

- F79 credited inventory rows with missing sealed results, counted an absent file in status, and could delete a predecessor after its successor disappeared. The baseline's separate target-write failure control passed.
- A shared publication check binds the final-name transition, sealed result, request binding and authenticated durable commit. Replica credit also requires second-log evidence. The current transition carries the full-file size and digest. An authenticated receipt in the existing publication directory carries independent acknowledgement across a later replica disable when captured. Legacy evidence can establish a past success while fresh byte identity remains unproved.
- Retention requires the full number of distinct newer published names. It checks all of them before each removal and records each predecessor's exit separately. Maintenance can retry without publishing, and target outcomes distinguish publication from retention. Existing deletion claims and provider-held exits continue to apply.
- Upgrade checks the newest eligible identity before it checks reachability and refuses before migration when that identity fails. A recorded exit can change the choice. Protection checks the target for each statement and displays publication history and attempts separately. The local byte check confirms the final name still refers to the file read. A streamed remote check confirms the final name is still listed at the end. The only overlapping production file edited was `daemon.py`, for the protection callback and trigger status. The product code grew by 244 lines net. The database schema is unchanged.

## Evidence and limits

| Run | Result |
| --- | --- |
| F79 baseline | Three expected failures and one passing two-target control in `p51-baseline.txt`. The U5 sealed-proof case also failed on F79 in `p51-baseline-upgrade.txt`. |
| Presence faults | Two expected failures before the pathname checks in `p51-presence-before.txt`. Both cases passed on the final code. |
| Backup and protection | 62 passed in `p51-backup-release.txt`, including BK-2, C-14.5-23 and C-14.5-26, Single and Dated retries, local disk admission, two remote outcomes and BK-6. The separate successful fifth-publication branch passed in the extra mutant control. |
| Upgrade, replay and deletion | 31 passed before the pathname hardening in `p51-upgrade-replay-final.txt`. The run covered U5, T177/BK-5, unproved replay and wrapped-key retention. 5 final-code spot checks passed in `p51-selection-release.txt`. |
| Mutation and anchors | 13 policy, 9 PostgreSQL or worker, and 2 additional re-anchored mutants were killed by their intended tests. The logs are `p51-mutants-policy-final.txt`, `p51-mutants-db-final.txt` and `p51-mutants-extra.txt`. Anchor check found 0 invalid among 3353 definitions. |

Tests ran at nice 19 with at most two launchers and PostgreSQL over loopback TCP. Fixture files stayed under the workspace. The runner used a short alias to the workspace fixture directory because the full path exceeded the Unix socket path limit. The separate Unix socketpair worker check ran and passed in the mutant control. The final product source digest for the mutant runner is `d1608c40762e864bbe97da9ec6a4c47d4ab91424d996b2a1c0bd33010b624dc2`.

The realized results I produced, ran and reviewed are the named synthetic controls, faults and mutants. The null envelope is disposable PostgreSQL and archive files, local and in-memory provider fixtures, a second fixture log, and injected exceptions or state cuts. It includes no real provider, independent host failure, power-loss durability, production-data review, timed stalled-upload qualification or deployment acceptance. The fixture sentinel saw zero real-host probes in the completed product runs. No agents contributed.

Two primary variants were evaluated, F79 and its P51 implementation descendant. Intermediate P51 runs diagnosed fixture and compatibility failures. The 24 selected mutants are single-fault derivatives of the final P51 source. The intervention tests establish those particular oracles. The full catalogue was checked for anchors.

D1 1.22 was checked for recorded-act and archival standing rules (P2, P11, F-34), incomplete history after restore (D-65), and the F-46.3 waiting-span reading. D2 1.18, bound by D-208, was checked for the footprint, latency and degraded recovery clauses in §§11–13. No D1 or D2 semantic contradiction was found in those passages. Fresh remote verification on the L0 protection path can add provider reads. No pilot latency evidence was available to resolve that timing tension against D2 §12. The draft's earlier staging and finished-deletion challenge and SC-P36R-01 remain outside P51. P47 supplies sealed results for new publications. Earlier rows can still lack proof.

F-P51-01, D4 and recovery evidence. A surviving local decision and seal cannot establish a historical replica acknowledgement if the second log and its acknowledgement receipt are both missing. This can also occur across an interruption between the acknowledgement and receipt write. P51 leaves the publication unproved in that case. Real-provider retention, restart with unavailable replica evidence, and the pre-existing composition limits in review 7 remain open.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `af9c0569e961f5de74629dcd2354a62818e1bac0047477cb295f3b7e4dc544ef` |
| `src/upms/archive_ops.py` | `947eaa7762d14e544b7318374c63b0ef5b0c49c17dcc6f5bb8b9147fb5ed6b5d` |
| `src/upms/backup.py` | `9735a1998dfeb6d52d2dab53e007beaa98a08f4022b28ec315406231eb05ecb3` |
| `src/upms/backup_worker.py` | `5ebe21305c3fa04dbedfc57f544225a4fcb9ba03ae85bd816eeb9b8220fcbfc3` |
| `src/upms/daemon.py` | `92925d1e95da4711325703ce5df6ecdd7a738f9697fd63c259e4fdba8ade49d6` |
| `src/upms/recovery_log.py` | `180177cd166fed873d1a664e76920d1386c59752123177eb12d9dbb1151d76c2` |
| `src/upms/upgrade.py` | `d2b4ebd63eadf815d93958410ed95301482f2163f0d0416bdf0c5e0cf8ca9782` |
| `src/upms/upgrade_fallback.py` | `22773f7a4f487d77e23d00f2ceaf14c074d6c9b5af25ce269fa42f200ad5f169` |
| `src/upms/upgrade_in_place.py` | `8fefb7a5d98ebe6513be6aa8e34fb940d49dfcc82b96998e197c4e317714275c` |
| `tests/review_mutants.py` | `e8f1e9d557b0b1f086be4ee1717d9617470d2fc801a84f2b8b414447d91f623c` |
| `tests/test_archive_ops.py` | `c67d5aa4199fd6af83c850c9b82ecd7e98af94e02cfd37a305bcf72aebb960f4` |
| `tests/test_backup.py` | `8ab15e086a2dff0fa9c3ae7bfdcf38df2e01d9cd534e9010a2f18b965b74e4c6` |
| `tests/test_backup_p51.py` | `d4f176708dc9040b99c76efe5296dc843c28cf5ae6affb98e3acca0e309a476b` |
| `tests/test_backup_p51_policy.py` | `8141b80e6fb715f4b96b6ed47801828cc9f84333452c46c04b711409d9e8b9d2` |
| `tests/test_deletion.py` | `3784b0c3e421c2fb4f047af3a24b0ff53f54164c23a62859db6f096671956065` |
| `tests/test_increment16c5_db.py` | `1a27d977b5d3b89b2e3622d43fa9c14e2ef209ec5449ad0fcacbebd931273cab` |
| `tests/test_increment16c8e_db.py` | `2a55f3c56fd64043b625b3e6ed254a94cf7bab3c7a7a7c2a70f28c1a5a23e75a` |
| `tests/test_upgrade_one_transaction.py` | `b6e606a157b275bd76f2ec7e565d4852fe1f59fb5cc3741276cbc5ea8e82348a` |
