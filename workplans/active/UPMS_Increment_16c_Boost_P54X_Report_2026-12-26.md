# UPMS, increment 16c: piece P54X, report

26 December 2026. Written by Claude (Opus 5.6). Base: the snapshot `boost/F119`. Protocol: SSDP 7.2.1.
Authority: D4 0.85 and evidence 1.89 with their ratified amendments; here Amendment 9 (A9, D-220), 14 (D-226) and 19 (D-230).
Input: Codex's review B59 of P54M (F-B59-01 to -08). An author does not accept its own text. This piece needs an outside review.

## 1. What was wrong and what the product does now

| Finding | Now | Sentence |
| --- | --- | --- |
| -01, a payload fault in the first step ended the start | Repaired. The start goes on, the gate stays closed, the retry thread begins with the same step again. Before the proof of a restore `status`, `hostcheck`, backup status and inventory answer. After it the reply is `payload_unavailable{payload_io}` | Amendment 9 A9, D4 §18: the refusals end when the part is repaired |
| -02, a close that fails | Repaired. `_opened` names the opening and the close of a file of the local copy. A fault between them keeps its name, also when the close fails after it. `append`, `entry` and `flush_pending` use it | Amendment 14, "The refusal": "Report the first required step that is blocked" |
| -02, the guard inside the off-site catch | Repaired. A fault of the serving guard leaves `LogClient._call` as it is | the same |
| -03, proved damage closed the connection | Repaired at the source: `LogError` is now a `UpmsError`, `recovery_log_unavailable{reason}`. Each request, each backup run and the start get it where the log is required. It passes the fence first, and says nothing of a waiting request. Restore commands still name the copy, too | Amendment 14: "Keep the existing refusals for proved damage or failed authentication" |
| -03 and -05, a short prefix passed for the whole log | Repaired in `RecoveryLog.entries()`: fewer entries than the known head are `invalid_chain`. The backup's start, the retention, the archive build and the reissue all read there. No `KeyError` | the same |
| -05, both log reads fail during a reissue | Repaired, not left as a limit: a disk that fails is one fault and hits both reads. The sealed result of the resolution already names its child, so its fence is found without the log | Amendment 14, "The deadline": "On a retry with that deadline past and a fence still unfinished, select the same code without another wait" |
| -06, one proof for all removals | Repaired. The proof is made for each removal, before the newer copies are looked at | Amendment 19, §14.5: "Before each removal under retention, take the newest proved publications" |
| -07, a refusal of the retention hid the outcomes | Repaired. It stands in `retention_failure` of its own target, with code and reason. The other outcomes stay | Amendment 19, step 4: "Report retention failures separately. Show each recorded target outcome separately" |
| -04, a second fault while a failed attempt is recorded | **Limit.** It needs two different faults. One fault of the log that lasts gives the same refusal at each step: a probe with a log that cannot be read, and with a damaged one, from the build on. The older copy stayed in both | — |
| -08, a fault of the primary database at the start | **Question for D4's owner:** which refusal names it? The test of the start no longer calls it the replica. It only checks that nothing is served | — |

Not covered in -05: the sealed result cannot be opened either (the key service is out as well), or only its receipt survived a restore.
Then the refusal is the log's, as before. That needs a second fault or an earlier restore.

## 2. Product lines: +99, −90, net +9

| File | + | − | What the added lines buy |
| --- | --- | --- | --- |
| `recovery_log.py` | 34 | 28 | `_opened` (16 lines) for the close and the first fault; five lines for the short prefix |
| `replica_log.py` | 16 | 3 | The guard outside the catch |
| `restore.py` | 27 | 25 | The child's fence without the log |
| `logged.py` | 2 | 0 | Damage behind the fence, without a claim about the request |
| `backup.py` | 11 | 15 | One proof for each removal; the outcomes |
| `daemon.py` | 9 | 19 | The two lists of start errors are one, and so are the replies |

The aim of fewer lines than F119 is missed by nine. The 13 lines of `replica_log.py` are the reason. **Weak point:** today's guard
(`Instance.while_serving`) raises only `UpmsError`, so only an injected fault reaches these lines. The brief asks for them.

## 3. Behaviour that changed beside the findings

- Damage that appears while a backup is being built now ends the run with its own refusal. As with a log that cannot be read, the attempt
  is recorded by the next run whose log is whole.
- The purge worker now puts a deletion off when the log is damaged, as it does when the log cannot be read. Before, it logged a retry.
- `retention_failure` of a run's outcome is text for `archive_failed`, as before, and `{error, reason}` for another refusal. Backup status is unchanged.
- The text in a `LogError(...)` call is no longer part of the exception. The reason is.

## 4. What is checked

New tests: `test_p54x_*` in `test_recovery_log` (short prefix), `test_backup_p51` (damage at the first and at the second removal, in a
run and in a retry; two targets with a log that stays damaged) and `test_restore_assembly` (a real start before and after the proof;
the child under each principal). Extended: the tests of P54L and P54M for each file step, the start, the ordinary reply and the retry
thread; the paused restore; the reissue under a held append (six kinds of unreadable log); the off-site guard.

**Changed expectations.** The two rotation tests of P54L and P54M expected the refusal in place of the outcome. That was F-B59-07.
The start test expected damage without its reason (-03) and the replica's name for the primary database (-08). One part of the reissue test
checked the fallback over log entries, which is gone.

**Runs** (TCP, no Unix sockets, at most two processes; logs in `.dev/logs/boost/P54X`).

- All tests that could run pass in: `recovery_log` 28, `logged` 36, `replica` 85 (46 skipped), `archive_ops` 41, `backup` 144,
  `backup_p51_policy` 10, `backup_p51r`, `backup_p51s`, `backup_work` 72 (1), `restore` 59, `restore_assembly` 69 (33),
  `contained_restore_db` 8, `p47` 53, `daemon` 35 (4), `session_capture` 55 (1), `serving_exclusion_db` 29, `committer`, `credentials` 11,
  `archive_custody`, `lifecycle` 24 (2), `write_tap` 93, `stalled_upload_db` 2 (1), `increment11e_repair_db` 19, `increment16b_db` 24,
  `increment16c5_db` 23 (4), `16c5_round1` 17 (2), `16c5_round2` 8, `16c6c` 10, `16c8a` 10, `16c8b_db` 90 (16), `16c8e_db` 21 (8),
  `16c8f_db` 18 (17), `gateb_integration` 53, `gateb_routing` 69, `upgrade_serving` 17 (5), `upgrade_one_transaction` 35.
- Five failures, none of this piece. `test_two_remote_targets_keep_separate_outcomes_after_restart` (`backup_p51`, 1 of 13),
  `test_p42r_the_status_shows…` (`deletion`, 1 of 71) and two in `16c6c_db` (Unix sockets) were there in earlier bases.
  `test_S6_offsite_authenticated_log_excludes…` (`16c8a_db`) needs a Unix socket and fails in the same way in F119.
- **Not finished:** `16c8c_db` (its load part) and `gateb_protocol` reached my limit of 25 minutes. Neither showed a failure by then.
  `upgrade_image` was not run: its 25 errors here are known from earlier bases.

**Planted faults.** 13 new ones (`p54x_*`), each fails at its test. 17 older ones were set on the new lines. 16 of them fail at their
tests. `c15a_r1_disabled_startup_ignores_kms_failure` needs Unix sockets and has no result here. `p35t_missing_entry_hides_the_failure`
now plants a missing row, since the entry is no longer read. `p39_log_copy_outage_is_final` has one place in the code instead of two.
Two new faults first passed (`p54x_damage_starts`, `p54x_damage_before_the_fence`): their tests were too weak and were made stronger.
All 3812 anchors are valid.

**Needs Unix sockets:** the 46 skipped tests of `test_replica` (with the real off-site process, and with the c15a fault), the 33 of
`test_restore_assembly`, the skipped ones of `16c8f_db`, `16c8b_db`, `16c5_db`, and the three socket failures above.

## 5. Material findings, results, variants

**Material findings: none new.** No ratified text had to change, and there is no SERIOUS CHALLENGE.

**Realized results.** Examined: injected faults on small synthetic logs, archives, one real primary with a standby (TCP), and the real
start. Not examined: a real failing disk, a real off-site process, owner data, timings, the whole suite, the whole list of mutants.
Null controls: each new test also has the whole log or the working step, and passes there.

**Variants: three.** (a) Translate damage at three places (dispatch, `locked`, `proved`): rejected, because each new reader of the log would
need it again, as `locked` showed. (b) Compare the proof once more directly before the deletion: rejected, because it needs a second rule
for "the same copies"; the chosen order is that of the text. What remains is the time in which the newer copies are looked at.
(c) The chosen one: the name at the source.

D1 and D2 were not relied on, so no search for recorded tensions was made.

## 6. Files

| File | SHA-256 |
| --- | --- |
| `src/upms/backup.py` | `6d4b44a90de117c6d9e48ed552191265c96f4f8209799261c199b65aa6290c34` |
| `src/upms/daemon.py` | `c7f69dc3595177037c20c39b4dc79d02c03109492bf825a8fc974cbb0506c2b3` |
| `src/upms/logged.py` | `b57beecbecb89fd5218f85ceac045cfdbd185c589944a1357d03dd3e1bd9b8d6` |
| `src/upms/recovery_log.py` | `ccd545f9eb976acf876983803d4c6bd44fad63f9f71756c41c3f51f4211209e6` |
| `src/upms/replica_log.py` | `48b75e1ed0d5200b93503eeeb1e3896eeffa3be5d9506a6da7191324aba674bb` |
| `src/upms/restore.py` | `225a46ead349790cad54c272ac357e1788c6a0ef9743f4d078e4a885e9d7f9d5` |
| `tests/review_mutants.py` | `4f63784550a88445b53a9f8f3f743112d4cf67fbd17f8a7b3cb3f57b68955a06` |
| `tests/test_backup_p51.py` | `fca297581ef25748fbd24eb30f0b2d9d196db270ccd68cb3c52f353d968a7c43` |
| `tests/test_backup.py` | `a0fb81e822bdc701c70b2f324ae2de1b56ea0b2969cd34a44b41c5c20d6cdb43` |
| `tests/test_contained_restore_db.py` | `662f84f3d3ae9a25803db218afa84d4313934e3b3e68a4fa6ffb2256a47a2e7a` |
| `tests/test_increment16c5_round1.py` | `47d6bb0379e86026bc2e97794880d30f9f4cd5c7acfaefdb6e6bbd3987d981ac` |
| `tests/test_logged.py` | `73d00b282169d3481aa5ff035ba0d22016b1073023966ec40fe4f33f7cc3e08f` |
| `tests/test_recovery_log.py` | `e445f3f4210f78fa4be00398b630ab32712485d623e3027e5c4eadd75e186521` |
| `tests/test_replica.py` | `556402deacc736469f88c54ae677a297390597deb17b4988bd2c84dd893139c5` |
| `tests/test_restore_assembly.py` | `effb10cb27b18305f342641e892b59ddc147df993ea975bc68fdc92ac8478078` |
