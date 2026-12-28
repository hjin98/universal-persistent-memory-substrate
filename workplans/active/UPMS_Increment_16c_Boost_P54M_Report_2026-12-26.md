# UPMS, increment 16c: piece P54M, report

26 December 2026. Written by Claude (Opus 5.6). Base: the snapshot `boost/F107`. Protocol: SSDP 7.2.1.
Authority: D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 to 17, 19 and 20. The piece decides by D-226 (Amendment 14),
D-229 (Amendment 17), D-230 (Amendment 19), Amendment 9 A9 and D4 §§14.2, 14.4, 14.5, 18.
It answers review B55 (`UPMS_Increment_16c_Boost_P54T_P54L_Sol_Review_2026-12-26.md`), findings F-B55-04 to -10.
An author does not accept its own text. This piece needs an outside review.

## 1. What was wrong

The design of P54L stands: a fault gets its name where it happens. B55 found places that still guessed.
A restore helper and a deletion helper claimed a waiting request. The start guessed a payload for any file error.
A restore that was over long ago still changed the answers of the instance. A damaged log could pass for a lack of backups.

## 2. What changed

| Finding | Now | The sentence |
| --- | --- | --- |
| -04, the gate | The special answers of a restored instance are gone, with the attribute `Instance.restored`. While the gate stands, A9 answers. Without it the step that holds the start answers, whether or not there was a restore. A later request learns no copy | Amendment 9 A9: "The refusals end when the secondary is repaired or the replica is disabled (§14.5); from then on an outage of the log copy follows §14.2." |
| -04, the guess | `_start_block` no longer calls each file error a payload. `recover_payloads` names its own faults already. A file error without a name comes from the replica's payload mirror | Amendment 14: "A data-replica failure returns `replica_unavailable` where that replica blocks the required step." |
| -04, the look at the parts | A database error in that look no longer replaces the failure before it (one line) | Amendment 14: "Report the first required step that is blocked." |
| -05, the guard | `FileLogCopy.append` types its own open, write, sync and close. The guard of the serving session runs outside them | as above |
| -05, the off-site copy | A frame of impossible length from the off-site copy is named `copy=offsite` | Amendment 14: "Keep the existing refusals for proved damage or failed authentication." |
| -06, the proof | A required proof with a damaged log answers `recovery_log_unavailable{reason: invalid_chain}`. The older and the new copy stay. A status still says only that it has no proof | §14.5: "If the check fails, keep the older copy and report why." |
| -06, the clean-up | A clean-up that fails after another failure no longer takes its name (two lines). The next run clears | Amendment 14: "Report the first required step that is blocked." |
| -07 | `_bind_restore_copy` and `deletion.finish` claim no request. Only `logged._reply_errors` adds the phase. `finish` adds no copy and no reason | Amendment 14: "Include the pending pair if and only if the named condition is proved for this request." |
| -08 | A missing deletion row, or one without its scope, answers `payload_unavailable{reason: result}`. The purge task takes this code already | Amendment 14: "If the proof is unavailable or disagrees, use the applicable refusal and disclose no derived fields." |
| -09 | Checked, see section 3 | Amendment 9, W-39 |

Net product lines: -3 (45 added, 48 removed).

**A finding beside -06.** A log file damaged on the disk raises no `LogError` when it is read. `RecoveryLog.entries` then returns the shorter
part that authenticates. The rotation found too few proofs, kept the older copy and said nothing. `Writer.proved` now compares the
length with the head that the writer knows. The new test damages one bit of the real file.

**Where I differ from the lead's sorting.** Nowhere in the result. Two remarks:
- A missing off-site endpoint in step 3 keeps its own refusal, `copy=offsite reason=not_configured`, now without `pending`. No read or write is
  blocked there, and the owner must act. Amendment 17: "Preserve specific refusals at their own checks." A silent copy pauses the
  restore (`restore_incomplete`, `cause: log`).
- The list of registered reasons lost `copy_pending` and `decision_missing`. Nothing produces them now.

## 3. The start test (F-B55-09)

The lead's correction is right: the fixture now sets the start bit, and its seven faults reach the reply. I added an eighth fault (the payload
mirror), and a gate that stands, for each fault. With the gate the answer is A9's.
`RestoredGate` holds the real gate, on a real primary, standby, mirror and key store: each missing part by its name, the clearance, the restart after it.
It asked only for the error code after the restart. It now asks for the exact reply, with the log copy out and with the
second key store out, and checks that no gate stands. It runs here (5 tests, OK).
Two old expectations of `copy_pending` after a restore are gone. They contradicted the sentence of A9 above.

## 4. Limits

- **A fault of the primary database at the start** answers `replica_unavailable`. The caller sees a wrong name, is refused before admission, and is shown nothing.
  No sentence names this dependency. It needs one in the next D4 text.
- **A failing close of a file that was only read** (`RecoveryLog.entry`, `flush_pending`) stays a raw error. The connection ends without an answer, the
  service log has `internal_error`, and nothing deleted is shown. The cure needs about seven lines.
- **A second failure while a failed backup is recorded** still answers in place of the first, or ends the connection. The record of the
  staging stays, so the next run records the attempt as interrupted. The older copy stays.
- **F-B55-10.** If the scan and the indexed read of the log both fail, the retry of a reissue gets `recovery_log_unavailable` in place of
  `barrier_deadline_failed`. The restriction is committed and stands, so nothing deleted is shown. A cure needs a durable binding outside the log.
- **A log damaged before a request** still ends the connection of an ordinary request (`internal_error` in the service log). This was so for every
  instance that never was restored. It now holds after a restore, too. For a backup run this means: damage found at its start is not named in the reply, no copy is touched,
  and the retry of the retention logs `LogError`. A typed reply for an agent would also need the accounting of §13.1. I did not add it here.

## 5. Tests

- `test_p54m_an_append_names_each_step_…`: open, truncate, seek, write, sync and close fail in turn at the operating system's call. A raw fault of the guard comes back as it is, and nothing is written.
- `test_p54m_damage_that_the_off_site_copy_sends_…`: the header of an impossible frame. The connection is a stand-in, so no socket is needed.
- `test_p54m_the_off_site_copy_of_a_restore_…`: the missing and the silent copy, alone and in step 3.
- `test_p54m_a_deletion_whose_decision_is_out_…`: no decision, another outcome, a decision not yet sent.
- `test_p54m_a_rotation_whose_log_is_damaged_…` and `test_p54m_a_clean_up_that_fails_as_well_…`: a real writer with its files and rows; the next run repairs both.
- `DeferredProof` now runs the real row lookup, with two more cases.

## 6. Runs

Sandbox, PostgreSQL over TCP, no Unix sockets, at most two test processes, nice 19. Logs in `.dev/logs/boost/P54M`.

- **Passed:** recovery_log, p47, logged, restore_assembly (32 skipped), backup, restore, replica (45 skipped), session_capture, 16c5_round1, 16c5_round2,
  16c5_db, 16c6c, 16c8e_db, 16b_db, 16c_db, archive_ops, backup_work, backup_p51r, backup_p51s, backup_p51_policy, gateb_routing, daemon, structure,
  keys, lifecycle, credentials, log_custody, upgrade_serving, upgrade_source, committer, capture, release, save_work_db, migrate, outbox, coordination, contained_restore_db.
- **Failed in F107, too, in runs of today:** `test_deletion…test_p42r_the_status_shows_what_the_mirror_task_saw_last_and_when`; four in test_increment16b;
  three in test_serving_exclusion_db (`…a_correction_lost_inside_the_transaction…`, `…a_decision_paused_before_its_append…`,
  `…an_entry_paused_before_its_append…`). The third depends on what the first two leave: it failed in 4 of 4 last rounds in F107 and in 3 of 4 here, and passes alone.
  Its check that nothing was appended after the loss held in the failure that I read. This is a finding outside my piece: these tests hold an accepted rule and no one has them on a list that I know.
- **Failed as in the base F98b, by name, not run again in F107:** 25 in test_upgrade_image; `test_backup_p51…test_two_remote_targets_keep_separate_outcomes_after_restart`; two in
  test_increment16c6c_db (`test_S6_T112…`, `test_V29…`, the sandbox refuses a socket).
- test_increment11e_repair_db failed once (`budget_limited`, a busy machine) and passed when run again.
- The probes of B55 run on this tree: the six that pinned the faults of -04 to -07 no longer hold. The one for -08 puts a stand-in in place of the row
  lookup, so it cannot see the repair. `DeferredProof` checks it with the real lookup.
- **Not run:** the rest of the suite.

**Needs Unix sockets:** the skipped cases of `tests.test_replica`, the daemon cases of `tests.test_restore_assembly`, and the two of
`tests.test_increment16c6c_db`. No new test needs them.

## 7. Planted faults

`--check-anchors`: 3718 definitions, 0 invalid. 20 new ones with the prefix `p54m_`, all run, and each fails at its test.
`p54m_restored_start_has_its_own_answer` also fails at the real gate's test. 24 of `p54l_` and `p47b_restore_gate_claims_admission` ran again, and each fails.
Two of P54L are gone: the append as a whole (now five of `p54m_`) and the special answer of a restored start (its rule is gone).

## 8. Neighbours (trial merges, written nowhere)

P33R4 merges cleanly. P35T, P54U and P53R conflict in the same places as with F107 alone, and at two more: the end of the mutant list (P54U), and
`RestoredGate…whole_secondary…` in `test_restore_assembly.py` (P35T). There, keep P35T's check of the long correction, and then my loop in place of its last three lines.
P51U had no tree yet.

## 9. What the rules ask

- **Material findings:** the damaged log file that a rotation passed over in silence (section 2), and the three failing tests of test_serving_exclusion_db in the base (section 6). No SERIOUS CHALLENGE.
  Missing in the text: a name for a fault of the primary database at the start.
- **Realized results:** synthetic fixtures only: PostgreSQL, files, injected faults, planted faults. Not examined: owner data, real provider or disk failures, Unix-socket paths, the whole suite, timings.
- **Variants:** one product design. Two parts were extended after a first form: the proof also compares the length of the chain, and the rotation test damages the real file in place of a stand-in.
  Two test fixtures were corrected after a failed run (a frame object, the order of the next run). Chosen because each removes a guess or puts the name at the source. No held-out data.
- **D1 and D2:** not relied on. The piece decides by D4 only, so no search for recorded tensions was made.

## 10. Changed files (SHA-256)

| File | SHA-256 |
| --- | --- |
| `src/upms/backup.py` | `063ed8b526f69a25ef48cbdb5e7c60eafd0c07f8bc1438d8f23b5709989f175d` |
| `src/upms/daemon.py` | `50aea50e15060ce5650260068693c695a1c720dcc0d2b23a0e39d181c3afe9f9` |
| `src/upms/deletion.py` | `908d38fe0613640895b95ee0137427b68e6ee42e4e0add3fc8f0ac5ceabb5bbe` |
| `src/upms/errors.py` | `e26a6b8daefee2cd0e13816efe883f0842eadca6c3b74e6c48fd74156b939bc0` |
| `src/upms/purge.py` | `0e6533927035e8cba1eae268173f1f3d4165a243e97cee177020b65c51db7835` |
| `src/upms/recovery_log.py` | `74a20e1b140e949b62c7184525887a427d77896cbae8529d41887df529b9fbab` |
| `src/upms/replica_log.py` | `d9726ca0807fd29ef93ef6f1675f81611f69d72ed8ca6e5bc1e0ea619dc39809` |
| `src/upms/restore.py` | `3d40702d3f45ff5534cd773375d1805829b436c1d28837c63963e7bff92d07eb` |
| `tests/review_mutants.py` | `ef5c2cf6f855255828666cb6bc9be515a338f8f013a4f8f283f3e0c4ccd74948` |
| `tests/test_backup.py` | `9662e333fbb00517b3c3f825e3aa5a9fcecefb83c6828adf7d0b5e8b61df5e0e` |
| `tests/test_p47.py` | `93f2228b3e96481ce63ba0ad665ba9e8ad95b6b395ddb23c782e0b07f3d1602a` |
| `tests/test_recovery_log.py` | `2e0e24c052cf3bc16698b351fbebfdd56cf31217c9669d1cb373a6d41a59f767` |
| `tests/test_restore.py` | `6a257f41ea08e4576d7770c213d99743ae7472358409d2164ada039be7e547c0` |
| `tests/test_restore_assembly.py` | `d7f636cd473eff8e4bd533ceb9f7e0081885bc6da74b7afe8bbc899c18327a2f` |

