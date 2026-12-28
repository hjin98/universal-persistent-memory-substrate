# UPMS, increment 16c: piece P54L, report

26 December 2026. Written by Claude (Opus 5.6). Base: the snapshot `boost/F98b`. Protocol: SSDP 7.2.1.
Authority: D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 to 17, 19 and 20. The piece decides by D-226 (Amendment 14),
D-229 (Amendment 17), D-230 (Amendment 19), Amendment 9 A9 and D4 §§14.2, 14.4, 14.5, 18.
An author does not accept its own text. This piece needs an outside review.

## 1. What was wrong, and why it came back three times

A disk error of the local recovery log was a plain `OSError`. So was a disk error of a payload, an archive target or a hook.
Each caller had to guess which one it held. `LoggedOperations._log_answers` guessed "log" for all of them, around about 45
separate calls. Each review found a call without the wrapper, or a wrapper that was too wide.

## 2. What changed

**The cure at the source works.** `recovery_log.CopyUnavailable` is now a typed refusal, as `crypto.KmsUnavailable` is.
Its code is `recovery_log_unavailable`. It has no fields, because §14.2 gives a request none there. It carries the copy and the reason
as attributes (`offsite`/`unreachable`, or `local`/`io_error`), and only `recovery_log.refusal` shows them, to the owner of a start or
a restore. `FileLogCopy` and the two readers of `RecoveryLog` raise it where their own open, read, write or sync fails. A hook,
a payload or a target that fails between two log steps keeps its own error.

`_log_answers` is gone, with all its uses.

| Finding | What the code does now | The sentence |
| --- | --- | --- |
| F-B48-04 | Every local log fault in a restore is typed at the source: attestation, `instance`, `_stage_loaded`, `_bind_restore_copy`, the final binding. In step 3 the answer is `restore_incomplete` with the restore's identity and `cause: log`. Elsewhere it is the log refusal. A stage that is already proved to need the off-site copy reads no log after that proof | Amendment 17, §18: "Replay has entered §14.4 step 3 and a required check is blocked." and "Preserve specific refusals at their own checks." |
| F-B48-04, beside it | A local fault is no longer answered with the off-site copy (start, `retry_replica`) | Amendment 14: "Report the first required step that is blocked." |
| F-B48-05 | `Instance.retry_replica` keeps the fault that stopped it. The gate of an ordinary instance answers with it: log, key service (`payload_unavailable{kms}`), payload (`payload_io`) or replica. After a restore the gate is unchanged | Amendment 14: "A required key-store access blocked by an outage returns `payload_unavailable{reason:kms}`. A data-replica failure returns `replica_unavailable` where that replica blocks the required step." Amendment 9 A9 for the restored instance |
| F-B48-06, inventory write | A fault beside the log is an `InventoryFault`. It is neither a log fault nor a target fault, so no file of a write that may be committed is removed. The run settles the log, records the attempt and answers `archive_failed{incomplete}` | Amendment 19, §18: "The build failed (`disk_reserve` or `incomplete`) …" |
| F-B48-06, archived prefix | A log that cannot be read during the build answers `recovery_log_unavailable`. The attempt is still booked as `incomplete` | Amendment 14, as above |
| F-B48-06, rotation | `Writer.proved(required=True)` raises the log fault. The older copy stays, and so does the new one. A status still says only that it has no proof | §14.5: "If the check fails, keep the older copy and report why." |
| F-B48-06, deferred result | Missing or contradicting rows answer `payload_unavailable{reason: result}`. A missing or disagreeing entry or decision, or a log that cannot be read, stays `recovery_log_unavailable` | Amendment 14: "If the proof is unavailable or disagrees, use the applicable refusal and disclose no derived fields." |
| F-B48-07 | A run that ends with an `OSError` answers `archive_failed` after its attempt is recorded. The reason is the recorded one | Amendment 19, §18, as above |
| F-B48-08 | A limit, as the brief says. One part is better for free: a local disk fault at the start now prints `recovery_log_unavailable copy=local reason=io_error` | none needed |

Net product lines: -3 (172 added, 175 removed) (limit: +40).

## 3. What is checked now

- `FailingFiles` (test_recovery_log): each file operation of the local log fails at the operating system's call, and each gives the typed fault. Four hooks that fail beside the log keep their own error.
- `test_p54l_each_read_of_the_local_log_is_named_and_the_same_restore_goes_on`: one opening of the log after the other fails during a whole acknowledged restore. The answers are first the pause of step 3, then the log refusal, never a raw error. The same restore ends open.
- `test_p54l_a_build_that_cannot_read_the_live_log_…`: the same, for each read inside the build.
- The start gate, seven faults, with the replica active and not, and the restored instance beside it.
- The rotation, the size estimate, the inventory write and the deferred result, each with its files or rows afterwards.

## 4. Tests that I changed, and why none is weaker

- Tests that put an `OSError` in place of a method of the log now put the typed fault there. That is what this method gives. `FailingFiles` proves the step from the real error to the typed one.
- `test_p41_pending_current_write_…` failed a hook and expected the log's name. The review names this as the wrong place. The fault now sits at the append of the decision. The hook has its own test, with the archive's name.
- Tests that expected a raw `OSError` from a backup run now expect `archive_failed` with the exact reason (F-B48-07).
- `test_RP47_lost_marker_…` and `test_W66_missing_marker_…` expected the log's name for a lost row. They now expect `payload_unavailable{reason: result}` with the delivery details of Amendment 14, and still no `deletion_id` and no `status`.
- Injections in test_replica, test_increment16c5_round1 and test_increment16c6c_db moved in the same way.
- `test_backup_p51_policy` has a stand-in of `Writer.proved`, which now takes the new argument.

## 5. Runs

Sandbox, PostgreSQL over TCP, no Unix sockets, at most two test processes, logs in `.dev/logs/boost/P54L`.

| Modules | Result |
| --- | --- |
| test_recovery_log, test_logged, test_p47, test_backup (final state, `e1`) | 247 tests. 10 errors, all in `test_p47.BarrierResult`, whose captures were refused. The disk was near the 13.74 GB reserve; a neighbouring run at that time names `disk_reserve`. The class passes alone (10 of 10) |
| test_restore (`c3`; before the change of section 7, item 5) | 58, OK |
| test_backup_p51_policy, test_backup_p51r, test_backup_p51s | OK |
| test_session_capture, test_deletion (`c4`) | 125, 1 failure: `test_p42r_the_status_shows_…`. **The base F98b fails it, too** (three runs). Not mine |
| archive_ops, backup_work, committer, contained_restore, keys, lifecycle, 11e_repair, 16b, p51, restore_assembly, upgrade_image, upgrade_source (`d1`) | 390 tests. 11e failed by `disk_reserve` and passed alone (`f1`). The failures in 16b, upgrade_image and p51 (31 tests) are the same in the base (`g1`). One more error was a stop of PostgreSQL during a test's clean-up; it did not come back |
| 16b_db, 16c5_db, 16c5_round1, 16c5_round2, 16c6c, 16c8e_db (`d2`) | 103 tests, 1 error: PostgreSQL did not start within its minute, still syncing the disk. Passed alone (`h3`) |
| test_replica (`h2`) | 82, OK, 43 skipped for want of Unix sockets |
| gateb_routing, 16c8b_db, 16c6c_db (`d3`) | 326 tests, 82 skipped, 5 errors. The same five fail in the base with the same errors (`g3`, `h4`) |

Not run: the rest of the suite.

**Needs Unix sockets:** `tests.test_replica` with the new `test_p54l_a_local_fault_at_the_start_is_no_outage_of_the_copy` and the changed `test_RL1e_f_g_i_…`;
`tests.test_increment16c6c_db`, whose changed injection sits in a test of the restored daemon; the daemon cases of `test_restore_assembly` and `test_increment16b_db`.
**Mutants that need them:** `p54l_start_takes_a_local_fault_for_an_outage`, `c15a_operation_without_remote_ack`, `c15a_decision_without_remote_ack`,
`c15a_replay_waits_for_unrelated_log_work`, `c15a_restart_omits_log_resync`.

## 6. Planted faults

`--check-anchors`: 3615 definitions, 0 invalid. 34 new ones with the prefix `p54l_`. 33 ran, and each fails at its test. One needs sockets.
15 older ones whose place moved ran again, and each fails: `i4_02_no_reload`, `p43r_uncertain_identity_is_free`, `p43r_disk_work_under_the_commit_lock`,
four `p43r4_*`, `p50r2_store_fault_named_log`, `p47b_restore_gate_claims_admission`, `p39_reissue_without_a_disposition`, `p41_abandon_pending_current`,
`p51r_retry_escapes_second_log_outage`, `p47_ack_with_lost_marker`, `p47d_non_log_failure_named_log`, `p47_skip_required_copy`.
`p42r3_failed_check_keeps_protection` has its new place and was not run: its test fails in the base.
11 were removed, because each took away one wrapper that no longer exists. `p54l_*_has_no_name` replaces them at the source:
`p43_uncertain_append_has_no_name`, `p43r_part_check_has_no_name`, `p43r_after_commit_has_no_name`, `p43r_stored_flush_has_no_name`,
`p43r2_pass_after_a_disable_is_internal`, `p43r2_replay_is_internal`, `p43r2_resolution_is_internal`, `p43r2_reissue_check_is_internal`,
`p50r2_uncertain_identity_is_internal`, `p50r2_backup_check_is_internal`, `p50r2_backup_settlement_is_internal`.

## 7. Open, and weak points

1. **`reason: result` for a damaged row is my choice.** Amendment 14 says "the applicable refusal" and names no reason. The word follows the reasons beside it. An owner of D4 may want another.
2. A fault of the primary database that holds an ordinary start has no code of its own in the text. The gate says `replica_unavailable`, since the replica is what is not ready.
3. An `InventoryFault` outside a backup run (a rescan, a reconciliation of targets) reaches the client as a closed connection, as every other raw disk error of a logged operation does. Before, it was called the log, which was false.
4. A backup run that ends with a database error still passes it on raw, as before. F-B48-07 is about the size estimate.
5. A clean-up that fails with an `OSError` after the attempt is recorded took the typed reply away. The run now answers `archive_failed{incomplete}` with the detail `staging_not_cleared`, which the other staging checks use. This is one step beyond the brief, at the same boundary.
6. A rotation whose proof is blocked ends the run with the log refusal, though the new copy is published and stays in force. `_reconcile_log`, one line before, did the same already.
7. `CopyUnavailable` is now an `UpmsError`. An `except UpmsError` that stands before an `except CopyUnavailable` takes it first. I reordered the two places that I found (the start, `restore_command.main`).

No SERIOUS CHALLENGE.

## 8. For the merger

- **P47F:** one conflict, in `restore._deliver_reissue`. Take its `_reissue_entry`, and drop the line `with ops._log_answers():` in it.
- **P53, P54S:** `git merge-file` gives no conflict in the state of this morning.
- **P35S, P33R3:** older bases, not tried. Any `_log_answers` that comes in with them can go. A test that puts an `OSError` in place of a method of the log must raise `CopyUnavailable(copy="local", reason="io_error")`.
- After the merge `grep -rn _log_answers src tests` must be empty.

## 9. Statements

- **Material findings:** those of section 7, and the failure of `test_p42r_the_status_shows_…` in the base.
- **Realized results:** none. This piece produced, ran and reviewed test runs only, no scientific results and no gate evidence. I did not examine the retrieval, index and upgrade code.
- **Variants:** one design, the cure at the source. The start gate changed once before it was first run: the payload fault is named in the gate, not in the payload recovery. No selection by results.
- **D1 or D2:** not relied upon.

## 10. Changed files, SHA-256

- `src/upms/README.md` c9fc4e6f9833490a86909cbf6288f4a916b04ae264c0cbdbd7df2abe78429eb8
- `src/upms/archive_ops.py` 4cf0681b10a7840c299eb9f1f2480b4018f299e4ebe1e690ec455c1cbcf5f9f3
- `src/upms/backup.py` 2646d425f074770b795c6b1d8f472105ac351c9d8f624b5aa4d14eb630f56bd3
- `src/upms/daemon.py` 32a72c1647e80b51feab1bbef127e2e17529ab6603f2cb4f178290d1438fded3
- `src/upms/deletion.py` 29a51f432210e08c2ce152650bbf0a2c1348affe0c3c9d33d89c15eb2448e511
- `src/upms/lifecycle.py` 7bd772bd24473ba490bd9db91b490ac4d5d4e8517833bf9603066a76102076c6
- `src/upms/logged.py` 55607a4fb145bba03c541315609e97b236bfcb5fc89a92f05a15878cf855ab77
- `src/upms/recovery_log.py` 79da2d674203734912b8c61d35f6a4b0f781aa81343fcdd4665057a8b31d5fc7
- `src/upms/replica_log.py` 36df1093388746845c475aa4f9521e1aa6b2a55039f83806da06f5d337b72814
- `src/upms/restore.py` 596705bbae6709b6cfc5d077e331e062f732d89bbe822b2252563742eda3e590
- `src/upms/restore_command.py` 4e426cada035a0641f0e837f467808c5ba1e75dcca8c46433a9481a0a8784273
- `tests/review_mutants.py` 880929fb846dba1b50b8f6f216ab7ace966b3350f9e6e1cb5303315158275cd0
- `tests/test_backup.py` a78c6389a6cc3f2147cf97bb16329279edea649104b4e2ff5c6103c6f14d238b
- `tests/test_backup_p51_policy.py` 4e0542a4ea8145bac241c2d91f787916d7f86dd03c0524e4c62a0b1a99cdd0a7
- `tests/test_backup_p51r.py` aed3b0a073a5eb87e575b6b8890c8183a7378d9adf5270b2c384b1264d1b5c7e
- `tests/test_increment16c5_round1.py` 5eee990651ff39b7884c7e84d9aaf3d1a360cb23f9110d70ff94dc4d58999cde
- `tests/test_increment16c6c_db.py` 2e0afa0b7886e41a8fa116ad30478b080eedb43b8cd2e75623c1dc9670decd2c
- `tests/test_logged.py` ff63f519e7d2008ea9c56bcd27e5bdb4468e67b1e0b7a219934a6f72011a1308
- `tests/test_p47.py` 134bd9fe0a67cf2ac17c5197ddefcc17b544549b7c9a129bb3372655bbb9702d
- `tests/test_recovery_log.py` c21c31d85bd3ddbbc4f591dfe90edd4f927df121ea211b7d3f8355f493bd8900
- `tests/test_replica.py` 1c4a83b29c0e14d9cda6525309d298d01c0c4908261bef095279e562911c1c71
- `tests/test_restore.py` ad54555e6a4a8848941ecee857085996deae54b610af40bdafad9d083a5fb4e4
- `tests/test_restore_assembly.py` f502bc222c66c0db5b9cfacd6dc076dd40008b8a90acdd0f771edfeb1894c7c4
- `tests/test_session_capture.py` a675255a0e4a46f7f8e78bac28f6b077a0837785e5467a80891ba1fd4737e71f
