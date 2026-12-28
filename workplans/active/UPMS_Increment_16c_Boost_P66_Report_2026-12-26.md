# UPMS increment 16c · P66 · Amendment 26, parts B, C, D and E

26 December 2026 · SSDP 7.2.1 · base `boost/F135` · Claude (Opus 5.6) · for independent review

D-237 ratifies Amendment 26, draft 6 (`c980bdf23a1077a27dfc90231ce047e908e38892a79dad858e3db3d1b7287311`). This piece builds its parts B, C, D and E. Part A (key time limits) is left out. No migration.

## SERIOUS CHALLENGE

**W-66 and RETRY-1(e), part E: "Separately … exceed the fence deadline".** The product cannot reach this control. Core 6.34 §9.4 says: "Permission narrowing no longer uses it (§6.7)", where "it" is the release fence. No `set_permissions` therefore opens a fence, so none can exceed its deadline. I did not decide this. The code does look at a fence of the commit, and the test gives the change a fence in the fixture. The owner of the text has to say whether that fixture is the intended control, or whether the control goes.

## What was wrong, and what changed

**B.** The refusal existed. Reading I-51 now cites the new sentence of §14.4 step 3. A new test covers X17 and C-14.4-16. The product code did not change.

**C.** A primary database outage closed the connection, or ended a start, without a name.

- `db.serving.is_outage` is the one test of an outage: the server opened no session for this instance, or it ended a session that the program had not closed. The error class and the SQL state are not used. A disk that is full, a statement that cannot be sent and a session that the program closed are no outages. A fault of the standby is none either.
- A request gets `payload_unavailable{reason: database}`. Inside a logged operation the fields of §14.2 are proved on a new session. Authorization, a restore hold, the fence and M5 come first. Memory requests, a captured turn and the accounted owner controls have their entry (§13.1). If that entry fails, the answer is `release_unavailable` alone.
- A start names the outage for the first connection, for its loss before the registry is read, and for the ordinary replay. A start whose replica is active stays up, closed, and repeats the replay.
- A reissue called every operational error of the database an outage. It now uses the same test.

**D.** A configured replica hid both archive warnings, even if it had never counted. Now only a replica that counts hides them. The status warns at once. L0 leaves out these two warnings, and no other, while the same enabled replica counted less than 300 s ago in this run. The time comes from the existing `process.elapsed()` (`CLOCK_BOOTTIME`), which counts sleep. The time and the replacement are kept in memory only. If the clock cannot be read, L0 warns.

**E.** An owner without `manage` could read the phase and the result of any earlier permission change of theirs. This bypass is gone. Only the change that itself took the right is acknowledged, with `result: {outcome: "committed"}` and the protocol identifier. The code proves the exact binding, the committed row, the durable commit decision with the same result, that the revision is still current, that the owner is the same, that `manage` is absent, and that no restore hold applies. It proves this again in the transaction of the entry. If `manage` came back meanwhile, the ordinary reply goes out. `upms set-permissions` prints its request ID to stderr before it connects.

Size of the product change without README: 201 lines added and 54 removed, in nine files.

## What is now checked

| Part | Test | Cases |
| --- | --- | --- |
| B | `test_contained_restore_db.UnappliedPermission` | The failure at the restore, after a restart, and as an error of the program; then the right handler opens the same restore with its cut and applied position |
| C | `test_p47.DatabaseOutage` (7), `test_p47.LiveCaptureAccounting` (1) | Real sessions ended by the server: a read before its entry and at delivery, for owner and agent; a correction in three phases; an owner control; a captured turn; a send right; authority; M5; program errors |
| C | `test_contained_restore_db.BlockedReissue` | One reissue, ended in each of three phases, then finished once |
| C | `test_serving_exclusion_db.StartOutage` (3) | First connection, loss before the registry, registry refusal, blocked replay, M5, program error, start with a replica |
| D | `test_deletion` `test_T178_…`, `test_backup_p51_policy` (2) | Both warnings, never counted, 0, 299.9 and 300 s, credit regained, another replica, the next run, unreadable clock |
| E | `test_p47.SurrenderedManage` (9) | With and without `read`, reply loss, every control of the text, separate withdrawal of a pending, a decided and a void request, `manage` restored |
| E | `test_contained_restore_db.SurrenderedManageRestored`, `test_increment16b_db` `test_W66_…` | A proven restore with only the receipt; the request ID on stderr |

The restore pause stays covered by `test_restore.BlockedReplay` and `PausedRestore`.

## Findings and weak points

1. **Restore step 3 still goes by the error class.** `restore._blocked_by` takes every operational or interface error of psycopg for a database outage. An error of the program there gives `restore_incomplete{cause: database}`. The restore stays closed, and nothing is decided. Amendment 26 says that these answers stay, and `upms restore` uses plain sessions that carry no mark, so I left it. It is against the brief's rule that a program error is never called an outage.
2. **Two operations and the index worker keep their closed connection:** `begin_send` and `end_send`. Only the end of the connection shows the service that nothing was written (§13.2). The text names no exception. The reviewer should judge this reading.
3. **The start.** Steps other than the first connection and the replay, such as the read of the restore state, keep their earlier answer. The text names no code for them. The replay includes `complete_key_destructions`, which runs with it.
4. **Bounded wait.** After its own commit a request waits at most 2 s for its decision, and then gets the authorization refusal. A retry gets the acknowledgment.
5. **An unreadable log** right after such a commit can still give the code of the fence deadline without a new authorization. `_reply_fence` did this before, and two older tests ask for it.
6. **A self-removing change that a restore reissues** gets the authorization refusal. It is not the owner's direct request.
7. **An owner operation without an entry of its own** (`status`, `backup_status`) gets the plain code, as it does for `restore_incomplete`.
8. **D uses a stand-in** for the standby's answer and for the clock. Only `test_replica` has a real standby.
9. **An agent's logged request** during M5 can get `fenced` or `release_unavailable`, depending on which thread finds the loss. The base does the same.

## Runs

TCP on 127.0.0.1, `nice 19`. The host was busy (load 12 to 45). Logs are in `DEV/logs/boost/P66`.

| Log | Modules | Result |
| --- | --- | --- |
| `C_p47` | `test_p47` | 71, OK |
| `A_test_restore` | `test_restore` | 61, OK |
| `A_test_contained_restore_db` | `test_contained_restore_db` | 11, OK |
| `E_deletion` | `test_deletion`, `test_backup_p51_policy` | 99, 2 errors, both also on the base (1) |
| `B_backup` | `test_backup`, `test_backup_p51*`, `test_archive_ops`, `test_archive_custody`, `test_backup_work` | 365, 5 errors: 3 distinct tests, all also on the base (1) |
| `B_core` | `test_logged`, `test_committer`, `test_daemon`, `test_lifecycle`, `test_release`, `test_migrate`, `test_upgrade_serving`, `test_upgrade_source`, `test_allocation_growth_db`, `test_serving_exclusion_db` | 235, OK |
| `B_inc` | `test_increment16b`, `16b_db`, `16c6a_db`, `6b_db`, `6c`, `6c_db`, `8a`, `8a_db`, `8b_db`, `8c_db`, `8d_db`, `8e_db`, `8f_db` | 559, 3 failures and 5 errors, all also on the base (2) |
| `D_over` | `test_overview`, `test_skeleton`, `test_session_capture`, `test_restore_assembly`, `test_increment16c5_round1`, `test_worker_leases_db` | 338, 24 errors, all in one class of the last module (3) |
| `E_leases` | `test_worker_leases_db` alone | 64, OK |
| `A_test_replica` | `test_replica` | 86, 47 skipped (Unix sockets) |
| `c1a` | `test_migration_contract` with two others, before part D | 39 errors, all from the refused socket path; one failure (4) |

(1) `Retention.test_distinct_full_count_…`, `Retention.test_second_old_name_…` and `Journal.test_p51u_failed_database_close_…`. Their stand-ins lack a field that the product reads. I rebuilt none of them.

(2) Three `HostWiring` tests, the `x32` case of `EgressDevelopment`, `RoundTwoMirror` (2), `RetiredNamesMirror`, and `Structural.test_S8_W26_…`. The sandbox causes the mirror errors. The last one says that the daemon offers operations that D1 section 11 has not accepted. It is outside this piece, and I left it.

(3) A crash test restarts the shared PostgreSQL. It needed more than 50 s to sync a large data directory on the busy disk, and the rest of its class failed after that. Alone, the module passes.

(4) `LastingWorker.test_W41_the_work_of_a_worker_whose_lease_ended_…` failed once in three runs: one extra poll was seen. I take it for timing under load, but have not proved that.

## Mutants

46 mutants `p66_`, 48 runs, final code. Each failed its test, and each test passes without the mutant (whole `test_p47`, 71 tests, and the module runs above). Seven fail with an error and not with a compared value: the raw database error escapes, the refusal has no envelope, or the reply lacks the ordinary fields. Anchors: 3,990 definitions, 0 invalid.

| Mutant | Rule |
| --- | --- |
| `p66_owner_reads_after_withdrawal` | 14.2, RETRY-1(e): the owner learns an outcome without manage |
| `p66_no_acknowledgment` | 14.2, W-66: the change that took the right is refused |
| `p66_no_acknowledgment_without_read` | 14.2, W-66: only an owner who can still read is acknowledged |
| `p66_acknowledgment_says_more` | 14.2: the acknowledgment has the request identity |
| `p66_acknowledges_other_arguments` | 14.2, W-66: the binding is not compared |
| `p66_acknowledges_under_a_hold` | 14.2, W-66: a restore hold is not looked at |
| `p66_acknowledges_a_superseded_revision` | 14.2, W-66: another revision stands, and manage is absent there too |
| `p66_acknowledges_an_earlier_owner` | 14.2, W-66: the scope has another owner now |
| `p66_acknowledges_without_a_decision` | 14.2, W-66: the commit has no durable decision |
| `p66_acknowledges_another_outcome` | 14.2: the decision names another result than the row |
| `p66_does_not_wait_for_its_decision` | 14.2, W-66: the first reply is refused while its decision is written |
| `p66_acknowledges_over_an_open_send` | 14.2, W-66: the fence and its deadline are not looked at |
| `p66_acknowledges_without_accounting` | 13.1, W-66: the entry failed and the acknowledgment goes out |
| `p66_acknowledgment_is_not_proved_again` | 14.2: manage came back before the accounting |
| `p66_receipt_is_no_proof` | RETRY-1(e): after a restore only the receipt is there |
| `p66_identity_is_not_shown` | 14.2: after a lost reply the owner does not know what to repeat |
| `p66_unapplied_commit_is_unresolved` | 14.4 step 3, X17: a known commit gets a contained scope |
| `p66_unapplied_commit_is_passed_over` | 14.4 step 3, X17: the restore opens without a known commit |
| `p66_unapplied_commit_pauses` | 14.4 step 3, X17: a failure of its own passes for a blocked check |
| `p66_program_error_is_an_outage` | 18: every operational error is called an outage |
| `p66_outage_closes_the_connection` | 18: a request that the database stops gets no answer |
| `p66_send_right_is_answered` | 13.2: a connection with a right stays open after the outage |
| `p66_outage_without_an_entry` | 13.1: the refusal of a read is not accounted for |
| `p66_outage_of_the_entry_gives_a_reason` | 13.1: without its entry the refusal still names the outage |
| `p66_outage_without_its_phase` | 14.2: the outage leaves out what is proved of the request |
| `p66_lost_serving_is_a_refusal` | M5: the state read of an outage answers an agent for the lost session |
| `p66_first_connection_is_unnamed` | 18: the first connection does not open |
| `p66_loss_before_the_registry_is_unnamed` | 18: the first connection ends before the registry is read |
| `p66_registry_refusal_is_an_outage` | 5.4: a registry that refuses is called an outage |
| `p66_blocked_replay_is_unnamed` | 18: the replay of a start fails without a name |
| `p66_blocked_replay_hides_m5` | M5: a start whose serving session is lost names the outage |
| `p66_program_error_holds_the_start` | 18: a start waits for an error of the program to pass |
| `p66_held_start_names_the_replica` | 14.2, 18: the database holds the start and the replica is named |
| `p66_reissue_calls_a_program_error_an_outage` | 18: a reissue names an outage for every operational error |
| `p66_configured_replica_is_enough` | core 12.7: a replica that does not count hides the warnings |
| `p66_status_waits_too` | core 12.7: the status waits five minutes as well |
| `p66_page_does_not_wait` | core 12.7: L0 warns at once |
| `p66_page_waits_for_every_warning` | core 12.7: L0 also withholds a failed attempt |
| `p66_page_waits_longer` | core 12.7: L0 still waits at five minutes |
| `p66_page_waits_less` | core 12.7: L0 warns before five minutes |
| `p66_sleep_does_not_count` | core 12.7: the clock stops while the machine sleeps |
| `p66_unread_clock_waits` | core 12.7: L0 waits although the clock cannot be read |
| `p66_other_replica_waits` | core 12.7: the wait is taken over by another replica |
| `p66_new_run_waits` | core 12.7: a new run waits for a replica that never counted in it |
| `p66_check_of_an_unready_replica_is_a_credit` | core 12.7: a replica whose log conflicts keeps the page quiet |
| `p66_loss_is_a_credit` | core 12.7: a check that fails starts the five minutes |

Older mutants. Ten anchors had moved. I repaired eight. I removed two, because Amendment 26 reverses their rule: `m_reply_needs_the_right_given_up` (E) and `p51w_replica_leaks_archive_warnings` (D). I ran 35 older mutants whose code I touched. 28 are caught. Three survive here and on the unchanged base as well: `p39_outcome_without_authorization`, `p47i_unreadable_child_skips_its_fence`, `p47b_dependency_beats_fence`. The two `p57_database_fault_…` mutants survived at first, because the outage is now named earlier. I added a case to their test, and both are caught now. Four could not be judged, because their tests need Unix sockets: `c15a_r1_disabled_startup_ignores_kms_failure`, `c15b_healthy_replica_warning`, `c16c6c_r2_bk6_hide_warning`, `c16c8b_archive_failure_warning_removed`.

## Not run here

The sandbox refuses Unix sockets. Please run outside: `test_replica` (above all `test_C18_37_a_start_whose_replay_the_database_blocks_names_it_until_a_later_round`, `ReplicaCases` BK-6 and the `test_W39_…` start tests), `test_migration_contract`, and the process classes of `test_restore_assembly`, `test_archive_ops` and `test_backup_p51w`. `test_replica` has two changed expectations from part D: a replica that does not count now gives the warning. One of them ran here (`ReplicaCases` did not).

## Evidence boundary

1. Findings: the challenge and the nine points above. No tools or agents reported others; I started none.
2. These are software fixture results with synthetic data, and no gate evidence. Examined: the paths and mutants named here. Not examined: a real standby, a real sleep of the machine, a server crash under load, timing, and the live service.
3. One implementation line was evaluated, repaired after its own test runs. The mutants are single faults of the final code. Nothing was selected by a measured result.
4. No D1 or D2 authority was relied on for a consequential judgment. I searched Amendment 26, its record and core 6.34 §§6.7, 9.4 and 12.7 for contradictions, and found the one above.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `25dfea4dd533c9e8c76c1d0c043f36d60f68fe9178ff0744d15e27c6ed3643b5` |
| `src/upms/backup.py` | `721a97414c576fdfd59a742330999abe367535dc9b272f58ac0687afb4e0bcaf` |
| `src/upms/cli.py` | `e4cb93147f57260b4d3e86851b83e74bb3c3aa8db68f9fc7b2e2444f961ef5f8` |
| `src/upms/daemon.py` | `610b12cb49a8e58755267159110192af61bacbe04189981ddfe4506e2b50d64e` |
| `src/upms/db/migrate.py` | `e38776353da4dc4dec5a2b50939e1d44115bdd639970308226652d28b163e1ab` |
| `src/upms/db/serving.py` | `090b2a2fc0fb297019f26c7710947426e734e3fc3f6b32e299fac4ab6037e528` |
| `src/upms/delivery.py` | `345c4aaaf5098428c9ad3995676a2393dfdd871cc29dc08669a577479d8c28dd` |
| `src/upms/errors.py` | `9d81ddd87331028cc6bb330fd7d310d9c345caf3094033167a09a0fb186b4d9a` |
| `src/upms/logged.py` | `e6e30df5a703206613ad049f24a74990ce3c3bab8d619cfdaa336baec3757bbb` |
| `src/upms/restore.py` | `e9161ac1a8b494b81da734dd1a33e3e552b8050204afe5a6b850bdbcf782a036` |
| `tests/README.md` | `116719b3626cacc64d8b3cb193447f6787e219b72f56dacd4004cdd00a5f1d4c` |
| `tests/base.py` | `9fc639642be5a625a636e4f9f87b4482cd0a49b85dec0a56023525d18f51f5d5` |
| `tests/review_mutants.py` | `7e795fe8249393c48189060a14dc27d8dc8441e49a646a8b707a4c94315b1ab0` |
| `tests/test_backup_p51_policy.py` | `b0a4dcc3033835dc05d2dfa26e304a94eef2f2bededa01d6ab71189d7f7ad55a` |
| `tests/test_contained_restore_db.py` | `acc9a1da3db8d446afe647f8b6d45e0294d3ac8405794756ed2368e59d57f16c` |
| `tests/test_deletion.py` | `db85cf984f1d3568ce72f4c7ba89791a18ae273ec01905d5e1929ab0ea50ed2c` |
| `tests/test_increment16b_db.py` | `66f8e599336bd68f1951b3297011aeed168bb8fd4e5a9b9c64f3c0565c64d1f4` |
| `tests/test_increment16c5_round1.py` | `4fafb80779245db8ede5a1130a4fe982bea5869da26a2b3fa982ddb0e3bfd1a6` |
| `tests/test_p47.py` | `63bcedc17a94321dfa2a5275026689f75decb2581edfd02a74706bf5fb4a64cb` |
| `tests/test_replica.py` | `6aeb8d00d90a747e6797d065a52620d9e483b70e4395b306e520d2aa7a8dc3ba` |
| `tests/test_restore_assembly.py` | `c2d39a22cf7b78581056b17a834f84cf6ebbf061e9bc77509ad094f9823e1b34` |
| `tests/test_serving_exclusion_db.py` | `655381dc4f7907858e6954d50aa7bdbc22ed9e5f5af95df88ac87f875ca55b0d` |
