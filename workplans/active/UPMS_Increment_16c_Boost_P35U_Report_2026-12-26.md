# UPMS P35U implementation report · 26 December 2026

SSDP 7.2.1 · D4 0.85 and evidence 1.89 with their ratified amendments. Base: F113. This piece answers the six test cases that the cut-off review B56 left for the start after a restore. No contract change and no schema step. Independent review and owner acceptance are pending.

## The six points

| Point | Judgement | What changed, or the answer |
| --- | --- | --- |
| 1. The newest restore is chosen by its wall time | Right, repaired | The restore with the last `restore_record` by commit position is the newest. That number only grows. Four places used the clock: the gate (`awaiting_proof`), the log copy that the start takes from the restore, the renames of the credentials (`load_completed_restore`), and the status. A restore without a record is not complete, and comes first. |
| 2. A sending right of an ended process ends the start | Right, repaired | The start goes on after `release_unavailable` from this step and logs `right_unsettled`. The gate stays closed. |
| 3. One code of a kit confirms two changes | Right, repaired by a simpler rule | A code is used up when a committed backup configuration names the key of its kit. No later step has to remember it, so the clearing in memory is gone. |
| 4. An outage after the last look and before the stored proof | Right, repaired | The last look, the comparison of the outage count, the stored proof and the opening now hold the lock under which an outage is counted. See below. |
| 5. A status call reports an outage late, and it is dropped | Right, repaired | The outage is counted before the early return. This moved four lines. |
| 6. A turn for an ended session, and an agent without a session | No difference from the texts | See below. Tests now fix both answers. |

**Point 4, from which moment the ordinary rules hold.** D4 §18 (Amendment 9): "The refusals end when the secondary is repaired or the replica is disabled (§14.5); from then on an outage of the log copy follows §14.2". An outage that is counted before the lock is taken makes the proof void. One that comes while the lock is held is counted after the opening, and §14.2 applies to it. A copy can always fail in the instant after it was looked at. No check can exclude that.

**Point 6.** The same row of §18 refuses "every read, capture and change of the memory until the new secondary is ready, with the first `reason` that applies". It makes no exception for a session that the restore ended. §13.1 wants an entry for every such answer, and the turn has one. An agent without a session has nothing to account to. Reading I-78 gives `initialize` the same answer for the same cause, so the agent learns nothing new. An empty text also gets the reason, because the capture itself judges the text. The order of these checks for an ended session is a reading. The texts do not state it.

**Other errors on the start path (point 2).** I read each step after the first round of the retry. The purge controller and the archive operations only build objects there. `backup_work.custody` reports a failed place and goes on. A round that fails already goes on for the log copy, the key service, the mirror and the standby. A failure of the primary database or of the primary payload store still ends the start, as before.

**Places that still use the clock.** Two queries read the restore that is not open (`_start`, `Committer.acquire`). A restore starts in a fresh instance or from the backup of a serving one, so there is at most one such row. `index_jobs` uses the time of the last restore as a time, not as an order.

## Limits

- A send that could not be settled at the start stays `sending` until a barrier over its scope or the next start settles it. Until then, replacing the live instance is refused with `outstanding_send`.
- A code could confirm a second change if the first is still undecided and the caller names the revision number that the first will get. The caller would have to guess that number.
- An outage report for an earlier replacement now also voids the running check. The next round, one second later, repeats it.
- `load_completed_restore` does not name the tenant, as before. An instance has one tenant.

## Runs

All runs were in the sandbox, over TCP. The logs are in `DEV/logs/boost/P35U`.

- Passed: `test_restore_assembly` (67 tests, 33 skipped); `test_archive_ops` and `test_session_capture` (96, 1 skipped); `test_restore`, `test_contained_restore_db`, `test_increment16c5_round1` and `test_upgrade_one_transaction` (118, 2 skipped); `test_replica` (85, 46 skipped).
- `test_deletion`, `test_logged` and `test_credentials`: 118 tests, one failure, `test_p42r_the_status_shows_what_the_mirror_task_saw_last_and_when` ("nothing acknowledged"). It fails with the same message on an unchanged copy of F113. I left it alone.
- The skipped database tests of `test_replica` need Unix sockets. I ran them with a private helper that keeps the log copy in files: 37 tests, 34 passed. Three failed because they need the socket client: `test_W66_W67_live_capture_cuts_and_disable_with_key_block`, `test_p42r4_inflight_log_keeps_protection_but_send_failure_ends_it` and `test_RL1f_g_each_copy_precedes_its_ack_and_existing_outcome_is_reused`.
- The full suite was not run.

**To run with Unix sockets:** `test_replica` (above all `test_BK6_disable_names_its_result_when_the_local_log_fails`, `test_145_a_code_is_used_up_when_the_decision_of_its_change_comes_late` and the three tests above) and `test_restore_assembly` with `TerminalReplacement`.

**Tests.** Three new tests in `RestoredGate`: the newest restore, the outage after the last look, and the old send. The late report is one more case in the test of a void proof. The two answers of point 6 are in the test of the agent and the capture adapter. The kit case extends the two tests in `test_replica`.

**Planted faults.** Eight new ones with the prefix `p35u_`. Each fails at an intended assertion. So do nine older ones on the same code: `p35s_outage_ignored`, `p35s_binding_ignored`, `p35s_proof_not_kept`, `p35t_outage_by_the_clock`, `p47i_kit_code_is_used_twice`, `clock_step_keeps_old_checks`, `p42r4_first_failure_lost`, `p11_restart_settles_nothing` and `c14b_kit_confirmation_ignored`. The anchor check reports 3738 definitions and none invalid.

- `p47i_kit_code_is_used_twice` and `p11_restart_settles_nothing` have new anchors.
- `p42r4_first_failure_lost` used a name that no longer exists, so it could only fail by an error. It now plants the fault that it names.
- `c14b_kit_confirmation_ignored` failed by a `KeyError`. One word in its test (`test_archive_ops`) makes it an assertion.
- `p35t_late_decision_keeps_the_code` is removed, because the line that it changed is gone. `p35u_code_of_an_older_kit` and `p47i_kit_code_is_used_twice` cover the rule.

Product code: 28 lines added, 21 removed, net +7. Five of them are the start that goes on (point 2). No README line became untrue.

## The four questions

1. **Material findings.** The five repaired points above. Within point 1, the start could also take the log copy of an earlier restore, and an earlier restore could hide one that waits. No serious challenge to a ratified text.
2. **Realized results.** Examined: the start, the gate, the outage count, the kit code and the four choices of the newest restore, on a real primary and standby with a log copy in files. Not examined: the real log socket, a real clock step of the host, a physical restore with two restores in its history, and load.
3. **Variants.** Point 1: one other rule, a proof bound to the restore, was set aside because the other three places would still use the clock. Point 3: three rules. Clearing the code at the log entry needs one more step to remember. Comparing only with the configuration in force frees the first code again once a second kit is used. The search in all committed configurations has neither fault. Point 4: a second comparison of the count after the stored proof would leave a proof that opens the next start. The lock does not. The choice was made by reading the code and the texts, not by measurement.
4. **D1 and D2.** This piece does not rely on them, so I did not search for recorded tensions.

## Changed files (SHA-256)

- `src/upms/credentials.py` `50e0e8860041087e0bc3bb7d09f8fa52023f4a5dc5b43f92e643831e74348a00`
- `src/upms/daemon.py` `e18176482794ea825219ea1a155d6eab0896082ba0d792af68732e56ebada0ca`
- `src/upms/replica.py` `5b0ab4907d66a05335b2a4a539740df9b48633d8c0fb31dc82c91923d8515853`
- `src/upms/restore.py` `1f908c4409b0aed7a938184c43e735cf0297c63bc2c4de53e6054dc096dff42c`
- `tests/review_mutants.py` `2212dec76b7ebdf1a73228f3b5a48b390e9c9740434b8dd397f3d255354ab6ab`
- `tests/test_archive_ops.py` `0501d4d1f03167b20dc5845411c23c3caeb128a618614995f6c5270813ef914b`
- `tests/test_replica.py` `f946717cc7b8669350e2655b1a091101d2a25e22e83f6cae85f13a809c4130e4`
- `tests/test_restore_assembly.py` `22b24ba57f5a280d8dd22d648c0f74935fe627984d6efd61c4cbb85fe0a71ce1`
