# P37R2 · third round of P37 · 25 December 2026

SSDP 7.2.1, D4. Author: Claude (Opus 5.6). Not reviewed yet. Source: `UPMS_Increment_16c_Boost_P37R_Sol_Review_2026-12-25.md`. No contract or schema was changed, and none of `worker.py`, `release.py`, `restore.py`, `overview.py`, `checkpoint.py`, `coordination.py`, `hub_storage.py`. F-B26-08 is not part of this piece.

## The one cause

The key store raised its own kind of error. Every caller had to know it, and each round found callers that did not. The error is now typed where it arises.

## Repaired

1. **F-B26-01, F-P37R-01.** `crypto.KmsUnavailable` is now a `UpmsError`: `payload_unavailable`, reason `kms`. The store raises it for an outage and also when its own file is missing, unreadable, damaged or cannot be written, and for a stored key that is not a key. An absent scope key stays a different error: `ScopeKeyAbsent`, reason `key`. The guard `_kms_answers`, the catch in `daemon._dispatch` and the translations in `committer.py`, `index_jobs.py` and `archive_ops.py` are gone.
2. **F-B26-02.** The answer now says how far a change came.
   - Before the log: the plain refusal. Nothing has happened.
   - In the log and undecided: the same error with `pending: true` and the `request_id`. A repeat gets the same answer until one of them gets the outcome.
   - Committed, but the stored result cannot be opened: the error with `outcome`.
   - A deletion that blocks already, but whose result cannot be sealed: the error with `deletion_id` and `status: serving_blocked`.
   - All these fields exist already in other answers.
3. **F-B26-03.** The language step no longer publishes a missing file. Others do: a repeat of the save or of the change, and every start of the daemon. The step only looks whether the staged copy is there. If so, the note waits and is tried again. If not, it looks once more for the file, because somebody may have published it in between, and only then the text counts as lost. Both looks are inside the time-limited read. So the step waits for no publication and does not hold the commit lock for one.
4. **F-B26-05.** The sealed edits of a rendering are read under the limit of the operation around them. Where there is none, 60 s apply, as before P37R. E2 now sets its own lease as the limit around the whole match, as E1 did.
5. **F-B26-06.** The tests, below.
6. **F-B26-04.** The list "Remaining places of F-B23-01" in the P37R report is a **sample**, not a complete list. The place that the review adds is not one: see F-P37R2-01.

## What is checked

- **Saves.** Over the daemon's own frame loop, the key store's file is taken away for each call to it in turn, during a note and a checkpoint, with and without a rotation just before the commit. The agent gets its envelope, and the envelope has its release record. Before the repeat there is no new event, request, result or log entry. The next two requests on the same connection commit once.
- **Changes.** The same for `correct`, `redact`, `add_restriction_tag` and `set_session_grant`. Each is sent five times: one call fails, then all, then none twice, then all again. The expected answer follows from the log's position. The change is in the log once.
- **Store.** Nine operations against a missing, empty, cut, wrongly typed and too deeply nested file, four kinds of damaged key, and a write that fails.
- **Overlap of barriers.** The older sender now keeps its right until every barrier was answered. Each must fail, and not before 2 s after the barrier's own mark. The repeats then find it clear.
- **The abandoned read.** Its own duration is limited: at least 4 s and less than 5 s.
- **The language step.** Lost, staged, staged with a stalled look (the commit lock is free meanwhile), and published between the two looks.
- **The SQL limit.** Read from the connection at the statement itself: alone, inside a limit of 3 s, in E1 and in E2.

Five older tests were changed because the behaviour changed.

- `test_replay_with_kms_down_reports_payload_unavailable` now also expects `outcome: committed`.
- `test_KMS1_outage_does_not_prevent_the_barrier` now also expects the `deletion_id` and the `status`.
- `test_X32_controller_error_detail` expects `kind=KmsUnavailable` in the log line of `upmsd`, where it was `kind=UpmsError`.
- `test_p20_a_redaction_during_the_step_wins…` and `test_L2_redaction_retains_deferral_for_surviving_bytes` ran a redaction without its last step, which publishes the new text, and relied on the language step for it. They now take that step, as the daemon does.

## Places whose meaning changed

I read every `except UpmsError` and every catch of the two key-store errors in `src/upms`.

| Place | Before | Now |
|---|---|---|
| `backup.py`, build | an outage was recorded as a failed attempt | the same, but only because its clause now stands first; an outage while a key is unwrapped is recorded too. An outage before the build, at the signing key, is still not recorded |
| `restore_command.checked`, `upgrade_capture.py` (the check load) | a failure of the store's file was reported as a failed step | the same, because the type was added to the list |
| `upgrade_source.py` (two) | the catch of an outage at unwrapping was never reached | it is reached and refuses |
| start of `upmsd`, `bootstrap` | an unreadable store ended in a traceback | `startup_refused`, or "refused" |
| start with an active replica | only an outage at wrapping was tolerated | one at unwrapping too |
| the daemon's threads for labels, key rotation, refresh, projections and language | a raw error could end the thread | it is recorded and the thread goes on |
| `purge.py` | an absent key was a raw error | a failure that is tried again |
| log lines of `upmsd` for an outage | `kind=UpmsError` | `kind=KmsUnavailable`; code and reason are the same |
| `keys.py`, removal | a failed write of the store was raised | the removal stays pending |
| `committer._store_result` | a store's file error stopped a deletion's barrier | the barrier commits, its result stays pending |
| `logged.py`, enabling the replica | a file error of the store was raised | treated as an outage |
| `index_jobs.py`, new keys | an absent scope key was called `kms` | `key` |
| searches, reads and labels with an absent scope key | raw error, connection closed | unavailable, reason `key` |
| `restore.py:1047`, `:1061`, `:1083`, `:1271` | see F-P37R2-02 | not touched, not mine |

Most rows come from reading. Tests cover the rows on the build, `checked`, new answers of saves and changes, and the log line. The added type in `upgrade_capture.py` and the start of `upmsd` have no test of their own.

No changed meaning was found in the log itself (`recovery_log.py` calls no key store), `credentials.py`, `coordination.py`, `delivery.py`, `release.py` and `mcp.py`.

## Questions for the text

1. **§14.2 and §18, a change that is in the log while the KMS does not answer.** The only sentence for a pending change is: "`recovery_log_unavailable{pending, request_id}` | §14.2; the operation is not acknowledged; it completes or is voided when the off-site copy is reachable". It does not cover this cause. Said here, it would send the owner to a log that is in order. I took the nearest true answer, `payload_unavailable{reason, pending, request_id}`. Missing is a sentence such as: "If the KMS does not answer after the entry is in the log, the answer is `payload_unavailable{reason, pending: true, request_id}`; the change completes or is voided when the KMS answers."
2. **§18 lists only `payload_unavailable{reason}`.** The fields `pending`, `request_id`, `outcome`, `deletion_id` and `status` need a word there.

## Findings

- **F-P37R2-01, the review's example in F-B26-04 does not hold.** `deferred_language.py:187–191` of P37R closes the connection first and unwraps after it: the `return` stands outside the `with` block. An existing test asserts that the connection is closed at that moment. So I did not add the place to the list. Whoever builds F-A12-01 should not look for it.
- **F-P37R2-02, open, for the owner of `restore.py`.** An outage of the KMS during the replay (`:1061`, `:1083`) is now reported as `replay_cannot_apply`; before, only an outage at unwrapping was. An outage at `:1271` is reported as `reissue_replacement_lost`, as before; a failure of the store's file now is too. Both say something final about a passing cause. Letting `payload_unavailable` with reason `kms` through would repair both.
- **F-P37R2-03, open, older.** If a correction or redaction is completed by a *later* change's turn at the log, and not by its own repeat, nobody publishes its new text until its repeat or the next start. Until then the text cannot be read. The language step hid this for texts whose language was still open.
- **F-P37R2-04, open, older.** `replica_unavailable` after the log entry also does not say that the change is pending. Another cause, not repaired here.
- **F-P37R2-05, open, older: one test never ends.** `test_Q4_6_B7_capture_between_quota_check_and_reservation` (`test_increment16c5_db.py`) saves a text on the same thread that is inside a correction. The correction counts as a waiting barrier, so the save waits for it without end (`committer.wait_for_barriers`). It is the same with the source before this piece. A run of the whole suite stops there. I left the test alone.
- **F-P37R2-06, open, older: the overview tests of `test_lifecycle` are unstable.** In side-by-side repeats of the whole module, 2 of 5 runs failed with this piece and 2 of 5 with the source before it: `test_OV2_grant_narrowing…`, `test_OV2_T36…` or `test_SUPP1_context…`. Alone, the first and the last passed 4 of 4 on both. The overview may stop collecting after 0.2 s (`overview.SCAN_SECONDS`); that this is the cause on a busy host is a guess, not tested.
- `scope_key_rotate` takes no request ID, so its answer after an outage cannot name one.

## Runs

TCP, nice 19, at most two test processes. During these runs the product code changed only once: an unused import was removed from `archive_ops.py`, and its module was run again.

| Module | Tests | Result on the final tests |
|---|---|---|
| `test_session_capture`, `test_keys`, `test_logged`, `test_committer`, `test_capture` | 42, 25, 22, 23, 27 | passed, 1 skipped in the first |
| `test_daemon`, `test_deletion` | 35, 51 | passed, 4 skipped in the first |
| `test_lifecycle` | 24 | passed once, then 2 failures; see F-P37R2-06 |
| `test_skeleton`, `test_index` | 38, 45 | passed, 1 skipped in each |
| `test_large_capture_db`, `test_index_e2`, `test_search_waiting_db` | 38, 27, 70 | passed, 2, 0 and 1 skipped |
| `test_worker_leases_db` | 49 | 1 failure: `test_ENC_1_i_after_a_restart…`, which is F-B26-08. Alone it failed in 1 of 4 runs, and in 4 of 6 with the source before this piece |
| `test_backup`, `test_archive_ops`, `test_credentials` | 117, 36, 11 | passed |
| `test_index_rebuild_db` | 84 | 1 failure, the log line named above; that test was corrected and passed alone |
| `test_increment11b_db`, `16c6a`, `16c6b`, `16c7`, `16c8b`, `16c8d` | 62, 78, 19, 14, 91, 29 | passed, 16 skipped in `16c8b` |
| `test_increment16c5_db` | 22 of 23 | passed, 4 skipped; the last one is F-P37R2-05 |
| `test_log_custody` | 6 | passed, 1 skipped |
| `test_replica`, `test_restore_assembly`, `test_increment16c8f_db` | 72, 51, 18 | passed, but 36, 31 and 17 skipped here |

The skipped ones need a Unix socket or a standby and must be run outside, above all these three modules.

**Mutants.** 19 new ones (`p37r2_`), and all fail in an intended test, some with a raw error where the test expects a typed one. Four older ones had lost their place in the code and are replaced by `p37r2_outage_untyped` and `p37r2_lost_key_untyped`: `p37_lost_key_untyped`, `p37r_first_wrap_untyped`, `p37r_commit_untyped`, `p37r_change_untyped`. Five follow the changed text and fail as intended: `c6a_key_decode_escapes`, `c15a_snapshot_omits_named_keys` (one of its two tests is skipped here), `c16c8d_enc1j_…`, `p25_outage_stops_a_note`, `p37r_key_before_the_edits`. Eight older ones of the changed tests were run again and fail. Among them `p37r_barrier_gives_up_early` first survived my new overlap test, because the sender never ended in time any more. The test now has both cases. Anchors: 2873 definitions, 0 invalid.

## Answers

- **Realized results and null envelope.** Only synthetic tests were run and read. No gate evidence. Examined: the paths above and the modules above. Not examined: owner data, a live KMS, real stalled disks, behaviour at scale, the whole suite, and every case that needs a Unix socket or a standby.
- **Variants.** One design was built for each repair. Weighed on paper and not built: `recovery_log_unavailable` for question 1 (its text would be false), and keeping the translations in each caller (the cause of three rounds). No product code was changed after a test result. Tests changed after a result: the frame number, one query and the moment of the outage in new tests, one assertion made sharper after a mutant, and the older tests named above. Selection: the smallest change that meets the finding.
- **D1/D2 tensions.** No judgment here rests on D1 or D2, so no search for recorded tensions was made. §§8.2, 8.3, 9.6, 13.2, 14.2, 15 and 18 are D4. Not reached: other branches and outside records.

## Files (SHA-256)

- `src/upms/archive_ops.py` `5499dedc1fef5708034c15e9a5a369f382f19c73c33b6c46c934a14b20eb9a74`
- `src/upms/backup.py` `18f19c0f29bea93d16a10b2a8c2410fa482ef956541e879b183634d8995b85f1`
- `src/upms/capture.py` `d9a8d3627f51af6b0dd675ea3c6a7813d8dbc170d43674e79202795ceb807fe4`
- `src/upms/committer.py` `799f6f66789c3e1dae9205b2f83dd58c1e3136d702ca8fb5e90b7f42f4947593`
- `src/upms/crypto.py` `3b80a68980ee8c8c977291dd77d8d02073af136809c08f5dbb9f35ee2a2dea4b`
- `src/upms/daemon.py` `05ecb14988a280f5a4e3503eb6c70d2ef8e10d9f8b7ea5685656522aaae55c59`
- `src/upms/deferred_language.py` `9398ef1d3b95fc7b2c8ffb169c380c7bab1fd089db17417dcb76c0db9c3f4894`
- `src/upms/e2.py` `d00086e575f99ad39c3add08b128e468e3a561c4657f82056a0a902f0eab67b0`
- `src/upms/index_jobs.py` `2d3594df7e9cd2020fd6b9ff7db5c9f9f52435335855aece541ee8e60d8ece84`
- `src/upms/logged.py` `1e353a44b4c03f3c8255980b9ed0db8fb9c58281082f1dc2dedec3c6bd214399`
- `src/upms/restore_command.py` `80bc03865c5b75387f6942fca68bf359d143bd198d1de59835f793f4d2b8ba48`
- `src/upms/upgrade_capture.py` `38b824ab0ad9775dbf38497e85eb16e6327d0822986d9d11257550c4dad96b6c`
- `src/upms/README.md` `487aadfefe3454d721ea7f33ef9442fcc4cad08e66da253ff53ec947d1f4b604`
- `tests/review_mutants.py` `5f67200c7635df54c89806f5d9323f4161af544d6a9de5c32a646e31f0d8fcec`
- `tests/test_backup.py` `033db4257812b2f4b55660f5de8eb9872f0d66c8b43a058ba28c0be2f0abee9d`
- `tests/test_committer.py` `bf6a72b940c176b4c65da5718d3aaf267cbe59cdc45b7b17a734e655a11348c1`
- `tests/test_deletion.py` `8a6005f19ab83e5be1fe5fdabc787a06144a85198eb962342e2e2f6dc110d0e2`
- `tests/test_increment16c6b_db.py` `e773dd090d905baec3fb2f9563a35439267def1bfbc1a3199ac90126f79f7626`
- `tests/test_index_e2.py` `397362a63b14809c32f3ece9513299a884063c80a3de36b7cf469450d82ae4d8`
- `tests/test_index_rebuild_db.py` `188fc6c95cb68a7925ecb8c9a70dc3cdf663966125fd4dc33877b6c4b1f627fb`
- `tests/test_keys.py` `15ed8702383a3f92753cc2163362be66d4bd3b15dab641ff8d4081a40bfbfbe7`
- `tests/test_large_capture_db.py` `57308c3f361ca1b73244c84ac90d3df1a940110897f20ced19da2f1c59a95686`
- `tests/test_logged.py` `2497fd968b83f39a3200eaf7af092b2a9a9df6116342ca14a43bdbdd62d6a9e9`
- `tests/test_restore_assembly.py` `71bd277e1b15aa677e454f59f6267b2c6d3860b62f1ee6e5000b8291b3bd50db`
- `tests/test_session_capture.py` `eae3ca05f969d54524954782ba705fd14ba06e8dcb33476a90da96f73f70cab6`
- `tests/test_worker_leases_db.py` `9f52ae8c96db1d8aec9fe92b11658e18e0576c757551ec10ef60827e9c92cd81`
