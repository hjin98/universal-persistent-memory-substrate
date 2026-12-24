# UPMS D4 0.85 Amendment 3 · Sol review 4

23 December 2026 · SSDP 7.2.1 · D4 · Proposed text and developer evidence

## Draft 4 · PASS

- **F-A3-09 closed.** Effect now says “The catalog and rewrite queues show what was retired and what remains due. Deletion status reports failed surfaces. The daemon logs failed attempts and committed discards.” The sentence denying further inspectability surfaces is gone. §12.7 still gives the durable record precedence when logging is interrupted.
- **F-A3-10 closed.** §12.7 now says “The controller gives fresh deletions first turn. It also gives failed deletions and correction rewrites turns while their dependencies are available. It advances past a failed item and retries it on a later pass.”
- The full draft 3 to draft 4 diff changes the title, review history and the two passages above. I found no other change of meaning and raise no new draft finding. D-209 through D-211 remain the base authority.

## Repairs and evidence

| Finding | Change and check |
| --- | --- |
| F-A3C-05 | The daemon waits 0.25 s between ordinary ticks. A failed deletion, scheduled item or correction becomes eligible for retry after at least 1.25 s on the monotonic clock. Cooldowns live in the controller and expire even when the queue is quiet. In the clock-controlled daemon test, both failing rewrites ran at 0.25 and 1.50 s. The fresh deletion took its two steps at 0.50 and 0.75 s, and the healthy correction ran at 0.50 s. The same tick wait held with only failed work due. A separate test covers due scheduled work. |
| F-A3C-06 | Errors in acknowledging a barrier and entering `purging` are logged without writing a purge-failure status. The tests leave the first deletion `requested` and the second `purging` after a committed start loses its reply. One formerly pending unit witnesses the atomic cleanup batch through an indexed lookup. The lost-reply test observes three pending units drop to two while the deletion stays `purging`. The existing rewrite lost-reply test also checks the next entry. Case 4 retains the durable catalog record for a correction whose commit reply is lost. |
| F-A3C-07 | Both log paths compare and emit the exception class, UPMS code and registered reason, when present, with the relevant identities. Correction tests change an unreadable wrap to a KMS refusal. Daemon tests vary code and reason separately, repeat a cause, and pass an unregistered reason. The assertions compare the complete lines. |
| F-A3C-08 | A deferred first deletion allows the second to finish. An actual database error in a correction leaves the rewrite due and the outbox runs. All six remaining edits in Claude’s table have small witnesses and mutants, so none were left out. |

The README describes the timing, reporting and durable progress. The owner tool pins other files. I checked its file names and digest constants without running it.

## Final tests

Python 3.12.16 and PostgreSQL 16.15 over Unix sockets. Each log records zero real-host probes.

| Module | Passed | Skipped | Log |
| --- | ---: | ---: | --- |
| `test_index_rebuild_db` | 84 | 0 | `test_index_rebuild_db.log` |
| `test_deletion` | 38 | 0 | `test_deletion.log` |
| `test_daemon` | 34 | 0 | `test_daemon.log` |
| `test_restore_assembly` | 44 | 0 | `test_restore_assembly.log` |
| `test_replica` | 62 | 0 | `test_replica.log` |
| `test_increment16c8a_db` | 32 | 0 | `test_increment16c8a_db.log` |

**All 294 tests passed.** The index module includes 36 X32 cases. The Unix-socket cases ran.

## Mutants and controls

All 16 unmodified controls passed with zero skips (`mutant-controls.log`). All 18 new mutants and the three rebound mutants failed each named test on the changed copy. The scoped runner observed 20 assertion failures and two injected database errors, with zero skips. The anchor check found zero invalid anchors across the 42 Amendment 3 definitions (`amendment-anchors.log`). Each mutant has a log named by its full ID plus `.log`. The summary logs are `mutants-shard-0.log` and `mutants-shard-1.log`.

Add `a3r4_` to each new mutant name and `test_X32_` to each test name.

| Finding | Mutants | Intended tests that failed |
| --- | --- | --- |
| F-A3C-05 | `global_pause`, `fast_deletion`, `fast_correction` | `retry_delay` |
| F-A3C-05 | `fast_schedule` | `scheduled_retry_delay` |
| F-A3C-06 | `prep_marks_failed` | `acknowledgement_error`, `start_reply_lost` |
| F-A3C-06 | `batch_progress_lost` | `lost_batch_reply` |
| F-A3C-07 | `controller_has_no_detail` | `controller_error_detail` |
| F-A3C-07 | `daemon_compares_class_only`, `daemon_hides_detail`, `log_unregistered_reason` | `daemon_error_detail` |
| F-A3C-08 | `deferred_head` | `deferred_deletion` |
| F-A3C-08 | `correction_database_leaves_tick` | `correction_database_error` |
| F-A3C-08 | `lock_is_progress` | `locked_deletion` |
| F-A3C-08 | `fresh_not_in_order` | `productive_deletion` |
| F-A3C-08 | `correction_ignores_purge` | `correction_waits_for_deletion` |
| F-A3C-08 | `failure_record_leaves_tick` | `failure_record_database_error` |
| F-A3C-08 | `recurrence_silent` | `recurring_failure` |
| F-A3C-08 | `daemon_repeats_error` | `daemon_error_detail` |
| Rebound | `a3r3_failed_deletion_blocks_corrections` | `deletion_turns` |
| Rebound | `a3r3_fail_next_after_lost_reply` | `lost_rewrite_reply` |
| Rebound | `a3r3_fast_retry` | `retry_delay` |

## Bounds and variants

**Findings.** The four code findings in Claude’s recheck held in the cases exercised. The first focused run exposed a guard argument mismatch in the new daemon call. I corrected the guard. I found no other material issue. I launched no agents.

**Null envelope.** I produced and reviewed developer evidence on isolated PostgreSQL fixtures. It covers the two drafts, queue turns, synthetic database and commit-reply errors, log fields, the six named modules and the listed mutations. I used a clock under test control for the waits and an in-memory cooldown for daemon runs. Production timing, data, KMS and custody, the full suite, and the older mutants beyond the three rebound ones are outside this evidence. No owner gate was prepared.

**Variants.** I read the starting export and verified the six source digests in Claude’s recheck. I ran 23 code states, comprising two repair revisions and 21 mutant copies of the final revision. The first repair revision passed seven of eight focused tests (`targeted-1.log`), with the guard mismatch in the eighth and zero skips. The preliminary replica and restore runners started on that revision and passed 62 and 44 tests, respectively, with zero skips. I repeated both after the guard fix (`replica-preliminary.log` and `restore-preliminary.log`). The final tests include a separate scheduled retry case added after the first focused run. I kept the revision that preserves draft 4’s behavior and passes the named controls. The mutant copies are counterexamples. The synthetic tests served for repair and verification.

## SHA-256

Draft 3 is `21abf21926e9c84d47e8a0a2943c61f509cb8622597ba5001c8c7cf37b91e64f`. Draft 4 is `62ecb59b56471b890db9d2a37e4b0814bf34c61eb8ef6fbb3849514dc76af826`. Claude’s code recheck is `1a54f5d80404800e7c26ffdf832357dd72aef24a2bea5b20780902bd74e7d871`. Its disposition is `1120793d94d0392882cab05b7a3c3df108ae08ecbbeb167b6825f5b5d3866237`.

| Changed file | Before | After |
| --- | --- | --- |
| `src/upms/purge.py` | `fc192902893ce93a26725571de2212d47b116be722e53e02643fe4561b1fb653` | `51185bad7f3e98531a83070c9ced164c2cdcbad5890475408581910e5f920dd9` |
| `src/upms/daemon.py` | `9b9a586db29e156d7bda74bf86501295ec083b11a5318c94e648686ffe925f09` | `5065a640d422240fec1fc9fbde819fc3b08400047095d736078b9d241e437487` |
| `src/upms/README.md` | `a41bbd1dfc7c01c9a7fdfc64088ded97fe96b6240e75b11a84e002b2a120589b` | `cc6f01c4875dea4a20d774a4af144611ff3eab9df9527df151c2433ae403f0f0` |
| `tests/test_index_rebuild_db.py` | `2465e52e67f3a4e3847b541ccb3f49f68b5af087a38e2a7dc3f793be009aa018` | `944d731a1df3c9ed0099d28f3b29808ee0ad76d94f66bcdf385c1f8fa5eedc46` |
| `tests/review_mutants.py` | `d7d3efbe028013320989a00e655b70ed56cc2313bdbc571b849de357374285df` | `fc1b5ea97769bfd142f0bf021ad83989c06d31d9fd3327fc5e1c72ac88fc545b` |
