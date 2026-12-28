# UPMS increment 16c, P55E: the 60 s limit at the last boundary, and a late reply that keeps what is known

26 December 2026 · SSDP 7.2.1 · on F154 · author: Claude Opus 5.6 (same model family as earlier authors, so this is no independent review)

Subject: F-B67-01 to -07 and the part of -10 that belongs to them. In force: Amendments 1 to 23 and 25 to 27 of D4 0.85, above all Amendment 15 (draft 11), Amendment 14 §§13.1 and 14.2, Amendment 16 "At release" and Amendment 26, part A. No contract text and no schema changed.

## What was wrong, in short

The product checked the 60 s of a key where the caller was ready. The commit, the log and the file then still waited for something: a statement of the replica, a second read of the log, the opening of a file. In that gap the time could end, and the write was accepted all the same. And when time ended after a change was decided, the answer kept the time and lost the change.

## The rules, each in one place

1. **Who accepts, checks, as its last act** (`crypto.transaction`, `crypto.admit`). A transaction of the committer, of the replica and of a worker's lease checks directly before its COMMIT. The log copy checks inside its lock and fence, just before its first write. The object store checks after the name in the staging folder is open. The worker's own transaction checks before its COMMIT. The checks in the callers are gone.
2. **What has happened has no time to pass** (`crypto.apart`). A decision in the log and the sending of a kept entry to the other place are written also after the time. Before, a caller had to know which entry was which.
3. **A key is taken only if its right and its time hold under one hold of the lock** (`KeyCache._accepted`). Cached and uncached keys use the same lines now. The start of the expiry timer is a wait and comes before the two looks.
4. **A late item is not judged** (`KeyCache.timed`). Any fault of a late item, not only a failed seal, now ends as `key_deadline`.
5. **A late reply says what is proved of its own request** (`crypto.answers`, `crypto.late`). The code that decides a request also gives the proof: `LoggedOperations._reply_errors` with P66R's checks for a logged change, the committer's stored row for the others. `daemon._refusal` asks for it in one place. The accounting entry checks the right once more (`_validate_reply`, P66R).

## Findings

All seven are accepted. Parts that I reject are named at the finding.

| Finding | What a user would have seen | Repair | Checked by |
| --- | --- | --- | --- |
| -01 | Nothing at once. With a data replica, a note or a search part whose keys were over could still be saved after a slow replica. | Rule 1. The check now follows the replica's statement and the reader cutoffs. The worker's batch has a check of its own before its COMMIT. A COMMIT that was submitted in time may end late. | `…U2_the_check_is_the_last_act_before_the_commit`, `…U2_a_batch_is_staged_only…` |
| -02 | A change could get its log entry after a slow disk had used up the time. | Rules 1 and 2. A refusal writes no byte, and the next entry is accepted at once. | `…U2_an_entry_is_admitted_after_the_last_wait…` |
| -03 | A redaction could use the text that it had opened more than a minute before. A list of receipts could go out with an old one. A change of the backup settings had no limit at all. | The kept plan has the time of its text. If that is over, the plan is made anew from the saved text. Each receipt of a list has its own time. The row of a lease, the fields for a worker and the staged file are checked after their last wait. `backup_config_set` and `restore_review` are one attempt each, like the other controls. | `…U2_a_kept_plan_ends…`, `…U8_each_receipt_of_a_list…`, `…U2_a_key_and_the_fields…`, `…U2_a_staged_copy…` |
| -04 | A key could be handed out just after its text was removed or restricted. | Rule 3. The worker decides time and withdrawal under its lock too, and still counts a late lease. | `…a_key_is_taken_only_if_time_and_right_hold_under_one_lock`, `…U2_a_batch…` ("the lock") |
| -05 | "Too late", without a word that the note was saved. The user could save it twice under a new number. For the owner's commands, only `release_unavailable`. | Rule 5. The reply now carries `result_available:false`, the request number and the outcome. If its entry cannot be recorded, it is still only `release_unavailable` (§13.1). | `…U8_every_late_reply…`, `…U8_a_late_envelope…`, `…U8_a_late_reply_needs_the_right…`, `…takes_no_proof_of_another_request` |
| -06 | A later page of an overview ended with the name of a key time that says nothing to a reader. | A late later page is `position_unsatisfied{reason:incomplete}`, and the same token goes on. A late first page is the cut page without rows. | `…the_end_of_the_keys_time_is_the_cutoff…` |
| -07 | A slow check of an archive could report a good text as damaged, and a slow look could say that no copy exists. | Rule 4, for stored results, index copies, payloads, the sample key of an archive, the proof of a publication and the check of a replacement text. | `…U11_no_opened_item…`, `…U11_a_late_look_at_a_publication…`, `…U11_a_check_whose_time_ends…` |
| -10 (this part) | | The finished answer is compared byte by byte. Another connection and a barrier are refused with the time over. The faults now sit at the real boundaries. | `…p55c_U7…`, `…p55e_U7…`, the planted faults |

**Waits without a second check, and their bound.** The hex form of a 32-byte key (F-B67-03) follows `lease.use` in the same thread, with no lock, file or process between them. The comparisons right after `open_result` (F-B67-07: the upgrade and the publications) follow its last check in the same way, for one record. I reject a second check there: §15 asks for it "after each wait", and there is none.

**A reason from a closed list.** A replacement whose check ran out of time waits with reason `unknown`. Amendment 18 has a closed list of reasons without one for time. `unknown` blames neither the key service nor the text, and the check is repeated.

**A request without a right.** A late reply to someone who has no right now in the scope is `not_found_or_unauthorized`, as for every request there. A14 §14.2: "Disclose an `outcome` only if independently established for that binding and currently authorized."

## Open and weak points

- **Pruning incident (part of F-B67-04).** `index_jobs.py` compares the pruned and the confirmed matches without a check of its own before it stores the incident. That file belongs to P55D. I left it alone.
- `suppress` without a log entry names its outcome in a late reply, and does not say whether the wait for open sends had ended. `open_outcome` did the same before.
- I ran late replies for `save_note`, `capture_direct`, `add_restriction_tag`, `set_scope_config`, `backup_config_set`, `correct`, `redact`, `suppress`, `delete_preview`, `delete_confirm` and the outside answers. Cancelling a deletion, `attest_copy`, restore review, restore resolution, permissions, session grants, coordination, checkpoints and `session_open` go through the same two proofs. I did not run a late reply for each of them.
- **A neighbour, not repaired.** If the key service is away when a saved note is repeated, `committer.open_outcome` adds only `outcome`, without `result_available:false` and the request number (A14 §14.2). I read this in the code and did not run it. It is no expiry, so it lies outside the brief.
- A lease that is recorded in time and then refused stays counted until its attempt ends. That is the safe side: a removal waits a little longer.
- The committer's proof also compares the arguments of the request. Only the case "nothing decided" is tested there, not other arguments under the same number.
- An index batch that is late sends its INSERT and takes it back before COMMIT. Nothing is kept.

## Size

Product: +196, −70, net **+126 lines** (README apart: one line). That is more than +80. About 27 of the added lines are comments or empty. Some 45 lines are the proof for a late reply, which did not exist. Some 13 each are the list of receipts and the cut overview page. The checks themselves are about even: what came in at the last boundary went out at the callers.

## Runs

Host shared, load 13 to 24, `nice -n 19`, at most two test processes. For a short moment three ran; I stopped one. PostgreSQL over TCP.

- **Defects first.** On unchanged F154, copies of Codex's probes showed the log entry after a 61 s read, the late COMMIT behind the replica's statement, the withdrawal that was not seen, the late malformed item, the late batch, the reply without its outcome and the overview page. All new tests ran on F154's product too. Each failed there, except the two controls on finished answers, which pass on both.
- **Whole modules on the final product that passed:** `test_archive_ops` 42; `test_backup` 146; `test_backup_p51_policy` 15; `test_backup_p51t` 45; `test_committer` 46; `test_contained_restore_db` 13; `test_coordination` 24; `test_daemon` 36 (4 skipped); `test_deletion` 90; `test_hidden_changes` 49; `test_increment10b_db` 60; `test_increment16c8a` 11; `test_increment16c8c_db` 78 (2 skipped); `test_keys` 26; `test_lifecycle` 29 (2 skipped); `test_logged` 40; `test_long_text_index_db` 36 (2 skipped); `test_objectstore` 23; `test_opening` 30 (1 skipped); `test_overview` 98; `test_p47` 93; `test_recovery_log` 34; `test_release` 23; `test_replica` 95 (52 skipped); `test_restore` 62; `test_restore_assembly` 70 (33 skipped); `test_serving_exclusion_db` 33; `test_session_capture` 55 (1 skipped); `test_skeleton` 41 (1 skipped); `test_upgrade_source` 21; `test_worker_leases_db` 69.
- **First failures that my change caused.** `test_worker_leases_db` had five errors: three old test lines called `Attempt.received` without its new clock argument. `test_long_text_index_db` had one failure: a replacement of `_write` in the test did not take its new argument. `test_hidden_changes` had two (see "Existing tests that changed"). I corrected the tests, and each module then passed whole. The product did not change for it.
- **`test_p65` does not pass whole, and does not on F154 either.** Of its 12 tests, `test_C18_37_every_operation_names_the_primary_database` (36 cases) and `test_W66_the_loss_of_the_session_that_watches_the_fence_is_no_answer` (2) fail. The same 38 cases fail on unchanged F154. The cause is in the merged test file. It has the tests of P65B with the `Request.send` of P66R: P65B's own version drops the `id` of a reply, and its constant `Fence.DEADLINE` is missing. I left the file alone. The other ten tests pass.
- **Five more modules fail on F154 as they fail here.** They are not in the brief's list; I ran them because they touch the same code. I ran the failing classes or modules on unchanged F154 and got the same failures. I left the tests and the code alone.
  - `test_increment16c8b_db`: 2 errors in `VoidReplayCases`, `recovery_log_unavailable`. A test cuts the log file back and reads it again. The log now remembers damage that was once proved (F-B62-01), so it stays closed.
  - `test_increment16c_db`: 1 error, `test_F03_writer_excludes_purge_after_daemon_lease_loss`. The lost connection of the index lock ends as a raw `OperationalError` and not as `revision_conflict{reason:index_lease}`. This may be a defect of the product (`daemon._check_index_lease`), not of the test.
  - `test_increment16c5_round1`: 8 errors in `Reissue`, `recovery_log_unavailable`, by the same path as the first module; and 1 failure, `test_p69_reissue_checks_logged_and_unlogged_kinds`. It expects a call of `_reply_fence` without the argument `authorize`, which `restore.py` of F154 passes.
  - `test_increment16c7_db`: 1 error, `test_ENC1_atomic_index_rotation_rebuild_resumes_and_pins_live_search`. It expects an `OperationalError` when the database session is cut and gets `payload_unavailable`. I did not look for the cause.
  - `test_increment16c6b_db`: 3 errors in `test_F16C6B01_upgrade_keeps_partial_rendering_custody_until_each_purge` and 1 failure in `test_Q4_5_a_correction_survives_the_detection_that_had_already_admitted_its_span` (`barrier_deadline_failed`). I did not look for the cause here either.
- **Not run here:** tests that need Unix sockets are skipped in this sandbox (`test_opening`, `test_skeleton`, `test_lifecycle`, `test_daemon` and others name them as skipped). None of my new tests needs one. They should run once outside, with `test_worker_leases_db` over real peers.
- No timing was measured. The change adds clock reads and, for a late reply only, one more read of the request's row.

## Planted faults

40 faults `p55e_*`, all caught, each at an assertion of the test that it names. Two first survived (`p55e_worker_lock_is_no_wait`, `p55e_plan_renewed`), because a later check hid them; I made the tests stricter. Three first ended in another error; two tests and one fault were corrected.

28 anchors of older faults had moved, all are repaired, and `--check-anchors` finds 4,217 definitions and no invalid anchor. I ran 39 older faults at the changed places. 35 were caught. Four survived, and they survive on F154 as well: `p37r2_outcome_hidden`, `p39_outcome_without_authorization`, `p69r_key_time_at_fit_only` and `p55b_request_without_an_attempt`. The last now names a new test that catches it. The other three are left as they are: another line of the product gives the same answer.

## Existing tests that changed

`test_p55c_U7_U8_…` expected a late reply without the request and its outcome. A14 §14.2 asks for them, so the expectation follows that text. Its third case, a request without a right, is now `not_found_or_unauthorized` (see above), and a refused secret text takes its place as the stored refusal. Two tests of `test_hidden_changes` (`test_p69r_release_checks_the_key_clock_after_compacting`, `test_p69_W75_an_expired_projection_cannot_be_repacked`) wanted `key_deadline` for a late first page. Amendment 16 says "Use the same public outcome for all caps" and lets "the bounded incomplete reply" finish after the cutoff, and F-B67-06 asks for it. They now want the cut page, still with one build and with no line that was opened before. **This is the one place where I turned an existing expectation round. A reviewer should look at it.**

The helper `late` moved from `test_skeleton.py` to `DaemonCase`.

## The four questions

1. **Findings.** The seven findings are confirmed. New: the broken merge in `test_p65`, the failures in five more modules that F154 has too, the surviving older faults, and the neighbour in `open_outcome`. No SERIOUS CHALLENGE. No other agent ran.
2. **Realized results.** Synthetic software tests only, no scientific result and no gate evidence. Examined: the named boundaries with a moved clock. Not examined: a real suspend, a real slow disk or replica, owner data, full-size runs, Unix-socket workers.
3. **Variants.** Two product states: F154 and P55E. P55E changed several times while I worked (I did not count the states), each time because of a failing test, a surviving fault or a text, never because of a measured value. Tests changed after failures too; they are named above. 79 single faults (40 new, 39 older). The fixtures are the project's own and are reused; nothing was held out.
4. **Tensions.** The work relies on D4, not on a judgment under D1 or D2. I searched no tension records for that reason, beyond those that Codex's review lists. Reading them is open.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `522aa3506b21bb4d5d76596423da5024f23509e899a936781efdcad0b44f7e71` |
| `src/upms/backup.py` | `999e80a89c8c3f5a3034e94cad59ea9ca59bc7ce782cbf8143ffc8585f78c1a2` |
| `src/upms/committer.py` | `5ab30c0bebf87bed81dfb5346bfad42dadfb3467c98f4b640359f576cb23ffcc` |
| `src/upms/crypto.py` | `c88ae9316f6bde4b3076cc5f81e8e69f8adbe64e367e97d2684872fbe5898956` |
| `src/upms/daemon.py` | `33c30f4fa78f7bf85438158633ecc20f2e09b96a1a5a4c0082f03dd9cd5b73b3` |
| `src/upms/deletion.py` | `ea6bcaba1ffcafe96b58992135653d877484f9a4c6c153aad31dab7b2d41c2d0` |
| `src/upms/lexical.py` | `0a98d8008cdb228c9db6c2d3d233346d88dacf05deaef95398f14fc580cb8433` |
| `src/upms/lifecycle.py` | `61e3605fedcc46bbaca61f21bc885575c4beadd0157e301e9e73bca9f6a15ed1` |
| `src/upms/logged.py` | `23c3b95c52509c6c88f14807b22020f399665d28bfe34412f1d54e7eafe0264e` |
| `src/upms/objectstore.py` | `a216385a043d06a6a361077163d432ad43859bef8a4e51821666f50b80e0c84e` |
| `src/upms/opening.py` | `0e32f2b41958447501422fbdb7d1f150e4d020f3aa68950fbb4842d1e7eb3896` |
| `src/upms/overview.py` | `a2defdb605e3954c39f5ec6971323586d3e49c4fc8a395c78030c0da2de4cbbb` |
| `src/upms/recovery_log.py` | `f9cc757250f031cecb3b145a6406e0761f841381fea2591fc6cef3816c887adc` |
| `src/upms/release.py` | `aed64ec73ef6b214f0f0ebb591b58909dd637a98eb2b8d1068c4bfd2ec14c68a` |
| `src/upms/replica.py` | `b9fdc11b5c6d5c4f2a58aef3c262adeff0036920287b529adf495303c5d204c7` |
| `src/upms/worker.py` | `eea9cf50e8a8e393063917d37ea858f9362e4c91807f88b00b11ec1906ca6818` |
| `tests/review_mutants.py` | `18a29cc5d8327de7e9680e5e6ff4af8cd8cb81f1b62fb1366e8b5adbbb4e0530` |
| `tests/test_backup.py` | `37361dcfad2f28b9677215f913f46041437cf7d0fb1755f41e6620bf683c444e` |
| `tests/test_backup_p51_policy.py` | `a958ac0ce966b86070e9af4da8947e30b04ed5d7bebddfe0611d0e118092aa31` |
| `tests/test_committer.py` | `e9a55d5d8c99130c656c2a37cbba38dcff326274cc11ed90a663ca63353fd317` |
| `tests/test_daemon.py` | `d31a1fb5beb8146a539c59d2e1f2fa4d99d804d7eb66ef323ca529d4d5b668cb` |
| `tests/test_deletion.py` | `53f03c5fd55d29c4a655783b3ece9e35946caad3fc7c8962477527920bee3745` |
| `tests/test_hidden_changes.py` | `3f7129d59d752c7be1f37bffa91bb37f600c6c8f2cc0ca8ad6b3216c4a08b299` |
| `tests/test_long_text_index_db.py` | `02b5c15f1d7909274bb62d7f2ab5add5f4828f29b1c9188ccde1b4885e0b4ab8` |
| `tests/test_objectstore.py` | `78f36fa01186b5204b72c24b25101ea872631722bc4fae45d07925d82f57ef98` |
| `tests/test_opening.py` | `16475949393f46c126e246ce4ab4a1e12d2003c7c5a8977803d64e5f58230266` |
| `tests/test_overview.py` | `b6bb15e7d9fff444afef234713d9efc38a92639cfc3ce95b3c78d9050c466d3b` |
| `tests/test_p47.py` | `b318576dcc0dbb097a55172afb04293465a1aabb34f11e475822a77ffcb578c3` |
| `tests/test_recovery_log.py` | `1674c3904e7e53e830acb1b41d7a0a4ade64e81cec9b5cd6d69048f5cb9d9a69` |
| `tests/test_skeleton.py` | `1429b797b145812c2496c434ecf0f6e69a033ced8909b28b10f3f88c603c9df5` |
| `tests/test_worker_leases_db.py` | `b7eb0a2d24d4262fbdf899cb84f47484315f9be5ef3d111cab6c8e4a10c73932` |
