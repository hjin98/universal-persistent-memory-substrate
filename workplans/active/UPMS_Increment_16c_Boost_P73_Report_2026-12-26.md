# UPMS increment 16c · P73 author report · 26 December 2026

SSDP 7.2.1. Parent F154. D4 0.85 and evidence 1.89 apply with Amendments 1–23 and 25–27. I checked the owner-bound hashes for D1 1.22, D4 0.85, evidence 1.89 and Amendments 14, 19, 23 and 26. The P66R and P70R Claude review SHA-256 values are respectively `9a997aa1201d225f4db8f861a87c0b744eff449c2966aced0d180acaca022db9` and `65964dbfce4673a74f8931269d46421966cbc4956fd3175d517bec80a57c1745`.

| Finding | F154 observation | P73 change and check |
| --- | --- | --- |
| F-RP66R-01 and -03 | One accounting session ended after a note committed. The first reply claimed a database refusal and the same request replayed the commit. The correction control gave `release_unavailable`. | Capture and coordination acknowledgements use `_acknowledge` under §13.1 (A14). The DB-session cut checks the protocol identifier and bare error, unchanged accounting count, and replay of the same revision. The remaining direct caller is `explain_access`, whose read has an `EnvelopeTooLarge` fallback. |
| F-RP66R-02 and -03 | After write rights were withdrawn, a redaction disclosed the IDs and waiting phase while its completed-replacement control refused. | The opening receipt runs `validate` in the same release transaction under §14.2 (A14 and A26). The case retains read rights, checks for a refusal and absence of a result release row, then restores write rights and replays the same revision. |
| F-RP70R-01 and -04 | A corrupt local tail left the thread stopped. The damaged returning second copy also stopped it with position 3 still pending. | The running resolver retries log damage under §14.2 (A14) and stops on `PositionConflict`. The daemon loop repairs a real fixture log on its second round and accepts a subsequent write. The older test now checks both retry and stop. |
| F-RP70R-02 and -04 | In the eight-second provider hold, capture took 0.8 s and a correction took 7.7 s. | The settings lock spans the final stamps and physical unlink. A permission revision commits while unlink waits, and a concurrent settings change waits for unlink. A settings entry already in the log keeps the older copy until the entry is settled. Final publication and stamp checks under §14.5 (A19 and A23) still protect F-B66-03. |

**Lock order.** `LoggedOperations._run` takes the settings lock before the operation lock for `backup_config`, including `set_config`, daemon requests and newly submitted restore reissues. `Writer._apply_policy` uses the same order and drops the operation lock before provider I/O. The daemon's separate kit/configuration mutex only encloses that order. I traced the operation-lock sites in logging, backup and restore. Retry, reconciliation and already logged reissue completion acquire no settings lock. Their ability to commit an existing entry is why removal checks for undecided settings under both locks.

**Final log open.** I kept the digest and floor. D4 §14.2's authenticated-presence rule requires the reconciled entries to survive opening. The floor checks length. The digest binds the final read to the prefix just witnessed, including when the second copy is silent and the constructor has no second proof. Reconciliation compares earlier reads. The ordinary final-open floor test still covers one copy, two copies and a silent second copy.

**Open.** F-RP70R-03 remains the two-fault limit. On F154, a damaged local frame plus a shorter second copy gave `log_conflict`, and the invalid extra secondary frame case gave `invalid_chain`. P73 adds no chain assembly across the two copies. Independent Claude review and owner acceptance remain pending.

**Realized results and null envelope.** I produced, ran and inspected synthetic fixture and mutation results. Material findings are the observations above, the pending-settings path found in code inspection, and the run exceptions below. No agents were delegated. The envelope covers disposable PostgreSQL and standby, synthetic records and rights, fixture log copies and archives, and controlled faults. It excludes production data, live providers, actual power loss, custody qualification, production timing and scientific observations.

**D1 and D2.** I searched D1 1.22 §11 and F-46/F-53, W22 and revision 2, W26, semantic history and the applicable local owner records. D-209 settles SC-16C8C-01/F-080-01 for waiting spans, D-214 settles F-A4-14/F-A4-21, and W22 records P24's answer to P14's F-46.2 preview objection. D-220 refers the F-W26-01 marker reading to D1. F-D122-01 remains open. For D2 I found the recorded answer to SC-D205-R3-01 and the open wording F-D207-R3-01, the A6 single-span measurement and F-FS7-04. I found no new tension in P73. The standalone D2 1.18 authority and D-208 were outside the available record set, as were hosted issues, private deliberations and unexported studies.

## Runs

All 11 requested modules ran via `python -m tests` with the pinned environment and nice 19. Native Unix sockets were available. The fixture root needed a short spelling, and the daemon init test now honors the launcher temporary directory. During the initial path troubleshooting three launchers overlapped briefly. The subsequent runs used at most two.

| Whole module | Result |
| --- | ---: |
| `test_logged` | 40 pass |
| `test_p65` | 12 ran. Two methods produced 36 failing and two erroring subtests. The F154 product overlay reproduced the same subtests and symptoms. |
| `test_p47` | 91 pass |
| `test_restore_assembly` | 70 ran. Three scratch-load failures passed on rerun with a shorter socket spelling for the same fixture directories. Twelve owner-control cases returned `release_unavailable`. The F154 overlay reproduced this at both owner entry points in representative cases (`ReplicaArchiveContinuity` and `PreviewReferenceContained`). |
| `test_recovery_log` | 33 pass |
| `test_backup` | 146 pass |
| `test_backup_p51` | 32 pass |
| `test_backup_p51_policy` | 14 pass |
| `test_opening` | 29 pass |
| `test_lifecycle` | 29 pass |
| `test_daemon` | 36 pass |

The P65 matrix compares protocol replies with expectations that omit the identifier or expect an empty success reply. The fence test first refers to an undefined `DEADLINE`, then its following subtest errors while looking up a sender result. The affected P65 fixture is outside this repair. No requested case was skipped for lack of Unix sockets. The secondary retry and stale-settings controls passed. The returning secondary cleared its pending entry and matched the local copy without a restart.

Log names are `p73-test_<module>.txt`, `p73-f154-answers.txt`, `p73-f154-log-removal-native.txt`, `p73-f154-p65.txt`, `p73-restore-short-sockets.txt`, `p73-f154-restore-owner-controls.txt`, `p73-control-floor.txt`, `p73-control-log-removal.txt` and `p73-control-stale-settings-and-secondary.txt`.

## Faults and variants

Each new fault failed in its named test. The failed assertion or error is recorded in the text log named for the fault.

| Fault | Observed failure |
| --- | --- |
| `p73_capture_accounting_outside_reply` | `save_note` returned a database refusal envelope. |
| `p73_coordination_accounting_outside_reply` | `record_coordination` returned the database refusal envelope. |
| `p73_opening_ignores_current_write_rights` | Redaction returned the waiting receipt after withdrawal. |
| `p73_retry_exits_on_damage` | The damaged copy still differed after the second round was due. |
| `p73_removal_holds_operation_lock` | The permission commit timed out behind the paused removal. |
| `p73_removal_overlooks_pending_settings` | Unlink was attempted with an undecided setting. |

The retained `p51r_config_change_during_check`, `p54x_damage_is_retried`, `p70_log_not_asked_after_the_reads`, `p70r_removal_policy_read_unlocked` and `p70r_final_open_drops_floor` also failed in their named tests. The catalogue has 4,183 definitions and zero invalid anchors. All 4,122 Python derivatives compile. The other 61 definitions had their anchors checked.

I evaluated 13 product configurations. F154 was the control and P73 its repair, chosen after the baseline reproductions using the ratified clauses. The other 11 were independent single-fault derivatives of P73. The F154 follow-up overlay reverses the four P73 product edits and uses the same test environment. No held-out data were used.

## Changed files

The four product files add 24 lines and remove 15. SHA-256 values bind the implementation and tests. This report records those hashes.

| File | SHA-256 |
| --- | --- |
| `src/upms/backup.py` | `63261d7336aeec658c47292ec56ccb84ecd799c4255a96b2b019825325217d57` |
| `src/upms/daemon.py` | `6b1c8c7134315ba5bac0203f35b7bab316e455632f62b7b1b05657b2ccad284e` |
| `src/upms/delivery.py` | `1e5ef32a3dfc64f22468d644bf06a3c80768142db17fd48f065b09aa98c3852c` |
| `src/upms/logged.py` | `4a6f4230c893592ba1d288c5a2e843c4ad77b62a23bd97e3c8cb07f45ce023b4` |
| `tests/review_mutants.py` | `973e12bccd912cc06e015604c472285c62caaa21b1044428b2596e6892fc480f` |
| `tests/test_backup_p51.py` | `d1aa7fcc084f0d1e2d05770b490d54e1f496e7002611cd3d5bf9af03da986476` |
| `tests/test_backup_p51_policy.py` | `0593fcff94cf1a2532818f382bb16e6251441a3e07a9ade5d368b61d550097c8` |
| `tests/test_daemon.py` | `ff57d8fa06e8dfa469af668ddac3fe99f625eba3ef1ea84b398cb0fb90f95306` |
| `tests/test_opening.py` | `9f98555bb33323774992b5abbb2b7f4d2d0aa4d20892fe11613652ec1fc51a84` |
| `tests/test_p47.py` | `3d0c61a63ab017a6938af4ce98f8dcad0bf9a5e36fa1a3e5d4557d86539ec4b2` |
| `tests/test_replica.py` | `899772bbd70e19a5075871c91e5885d15b11fc5ce40f0af68effaee1bf092746` |
| `tests/test_restore_assembly.py` | `887ce0d6c70d8b5660776717f57d105985c1e09cc4ae504b5fdf34968fac4128` |
