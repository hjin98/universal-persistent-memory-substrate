# UPMS, increment 16c: piece P70, report

26 December 2026. Written by Claude (Opus 5.6). Base: the snapshot `boost/F140`. Protocol: SSDP 7.2.1.
Authority: D4 0.85 with its ratified amendments; here §§5.4, 13.1, 14.2, 14.4, 14.5, 15, Amendments 14, 19, 22 and 23.
Input: Codex's review B62, findings -01, -02, -03, -06, -08, -09, -11 and -12. An author does not accept its own text. This piece
needs an outside review. No contract, no table and no migration changed. No SERIOUS CHALLENGE.

## 1. What was wrong and what the product does now

Each finding was reproduced: its new test fails over the source of F140 and passes over this tree. For -12 the failing test is B62's own.

| Finding | Was wrong | Now | Net lines |
| --- | --- | --- | --- |
| -01, a damaged log becomes a shorter one | A start gave the reconciliation no lower bound, except when the copy was silent. An impossible length after the last entry was cut off as a torn tail. After proved damage the next entry was still written | `recovery_log.floor` is the last position that the store names. Each branch of the start and the restore use it. `read_frames` gives an impossible rest as a last frame, which no key authenticates, so every reader sees damage; restore's own check for this is gone. After damage the writer reads the whole log again before its next entry, on both copies | +19 |
| -02, the last usable copy removed | The newer copy was checked first. The listing that no longer showed it was then used only to find the older one | The older copy's owner first, then the newer copies, then one listing that must show all of them, then the log's proof and the settings, then the removal. An older name that first appears in that last listing is not removed | +8 |
| -03, the first failure loses its name, or recorded outcomes are lost | See section 2 | See section 2 | +30 |
| -06, a pending answer labelled refused | The retry beside its own running answer has `error: pending` and no flag | Both forms are `pending` | 0 |
| -08, bad bytes seen, the copy still credited | Retention kept only yes or no. It recorded a second read, and only if the background had no read open | One read, entered before it begins as a look of its own kind (`kept`). A bad one is recorded with that same observation. A stream that breaks off is no answer, not a wrong file | −1 |
| -09, damage told without its entry | `LogError` passed the accounting of the owner's operations | The exception is gone. Damage is accounted like every refusal; without the entry the reply is `release_unavailable` | −2 |
| -11, the background settles the log before admission | `settle()` came before the first admission | It runs inside the admission, and cuts and syncs only while the serving session is held | +1 |
| -12, W26 flags a ratified confirmation | The name oracle did not know D-233 | Test only: exactly `deletion_outside_question` is allowed, and only for the command line. The refusal of a question page stays | 0 |

Product: +170, −115, net +55 (`recovery_log` +30, `backup` +37, `restore` −9, `daemon` −5, `archive_ops` +1, `replica` +1, others 0).

## 2. F-B62-03: one rule, and where it is used

`_recording(reason)` is the rule: what fails while a known failure is recorded does not take its name. It is used where a failed target,
a failed check or a failed attempt is recorded (six places). The end of a build that failed uses `suppress` for the same purpose, because
the first exception goes on by itself. `Writer.run` keeps the list of outcomes and puts it beside a refusal that ends the run (`outcomes`).
A fault after the publication was recorded stands in `retention_failure`, and the publication stays `current`.
A silent key service is named as such, and is no lack of newer copies. The log's size comes from memory, so that question cannot fail.

**This is not the single place that the brief hoped for.** The records are made at six places with different reasons, and a wrapper
around the whole run cannot know which failure came first. A smaller form without `_recording` would save about 15 lines and leave this open:
a target that failed is reported as a fault of the log or the database.

## 3. Behaviour that changed beside the findings

- A run with two targets whose log is damaged after the first publication now ends with the refusal and the first outcome beside it.
  The second target is not written. **`test_p54x_a_log_that_is_damaged_during_a_run_hides_the_outcome_of_no_target` expected the second
  publication. That was the write after proved damage which -01 names, so its expectation changed.**
- Two older expectations were the defect of -03 and changed: `test_w02_*` (the first failure, not the log's fault that follows it) and
  `test_p54m_a_clean_up_that_fails_as_well_*` (the recorded outcomes stand beside the refusal).
- A restore whose own log lost entries is refused. Before, the retry failed with an assertion or went on contained.
- After a removal is withheld, the older copy keeps its state. It is `unreachable` only when something was wrong with that copy itself.
- An uncaught database error of a run that has recorded outcomes is answered as `archive_failed{incomplete, detail}` with them. Without
  outcomes it passes as before.

## 4. Limits

- A provider can lose the newer copy after the last listing. It has no conditional removal, so no check can close this.
- The settings are read last before the removal, but no lock is held across the provider's call. A change in between is not seen.
- Two copies of the log that are both shorter than the store refuse the start. No text gives a repair for that; a restore is the way.
- What `suppress` or `_recording` could not record is recorded by the next run as an interrupted attempt. Until then the status does not show it.
- `floor` knows what the store names. An entry that was lost before the store named it, with both copies cut at the same frame, needs two faults.

## 5. What is checked

New tests `test_p70_*`: `test_recovery_log` 3, `test_replica` 2, `test_daemon` 1, `test_restore` 1, `test_logged` 1, `test_deletion` 1,
`test_backup_p51` 9, `test_backup_p51t` 2, `test_backup_p51_policy` 1. One of them,
`test_p70_an_older_name_that_comes_back_unproved_is_not_removed`, does not fail over F140. It guards the new order and reproduces nothing.

**Stand-ins repaired** (the coordinator's request): `test_distinct_full_count_*`, `test_second_old_name_*` (also through
`test_backup_p51r`) and `test_p51u_failed_database_close_*` failed in F140 because their stand-ins lacked an attribute. Each reaches its
assertion again, and the mutants `p51_partial_count`, `p51_verify_once` and `p51u_drop_failed_close` fail there.

**Runs** on the final product code (TCP, at most two processes, nice 19; logs in `.dev/logs/boost/P70`). All pass.

| Module | Tests | Skipped |
| --- | --- | --- |
| `test_recovery_log`, `test_logged`, `test_increment16c8a`, `test_archive_ops` | 31, 38, 11, 42 | 0 |
| `test_replica` | 87 | 47 |
| `test_backup`, `test_backup_p51`, `_p51_policy`, `_p51r`, `_p51s`, `_p51t` | 145, 23, 12, 12, 9, 44 | 0 |
| `test_backup_p51w`, `test_backup_work` | 2, 72 | 2, 1 |
| `test_deletion`, `test_restore`, `test_contained_restore_db`, `test_upgrade_one_transaction` | 87, 62, 8, 35 | 0 |
| `test_daemon`, `test_restore_assembly`, `test_lifecycle`, `test_increment16c5_db` | 36, 70, 24, 23 | 4, 33, 2, 4 |

**Not run here, because the sandbox has no Unix sockets:** the skipped tests. Above all `ReplicaCases` (with the new
`test_p70_two_copies_that_both_lack_a_recorded_entry_refuse_the_start` and the older `RL1h_j` and `BK6_frame_boundary` starts),
`test_backup_p51w` and the process tests of `test_restore_assembly`. **The start with two reachable copies is therefore repaired
and read, but not run.** The full suite did not run.

## 6. Mutants

31 new ones, prefix `p70_`. 30 ran once and each failed at its intended place. `p70_two_copies_without_the_floor` did not run: its
test needs a Unix socket. In five of them the fault itself comes out as an error at the checked step
(`p70_damage_is_for_ever`, the two `p70_outcomes_lost*`, `p70_log_size_from_the_disk`, `p70_damage_without_an_entry`).

18 older mutants had lost their anchor in the changed code. Each is repaired with its meaning kept, and each fails again. Two changed their
test: `p54x_owner_is_not_told_the_damage` (its rule is now the reason in the reply; its old test needs a socket) and
`p54m_damage_is_no_proof` (its old test now meets the damage one step earlier, so it passed; the test of each removal fails).
Together with these, 76 older mutants in the changed functions ran again. All fail except two: **`p51_unsealed_result` and
`b5_unverified_current` survive, in F140 as well.** I did not look for the reason. They are not mine and are not changed.
All 3979 anchors are valid and every fault parses.

## 7. Review questions

- Material findings: the eight above, and the two older mutants that survive (section 6). None else. No agent was started.
- Realized results: I ran tests, probes and mutants over disposable PostgreSQL clusters and local folders. Not examined: a real provider, a
  Gate B host, real suspend, a real key service, the owner's data, the full suite, and everything that needs a Unix socket.
- Variants: three drafts of the design, chosen by reading and by existing tests, not by a measured result. (a) A field on the error that
  lists withheld reasons was dropped for a constant. (b) A damage mark that lasts until the restart was dropped: existing tests repair the log
  under a running process. (c) The delivered form. No held-out data. The mutants are single faults of the delivered form.
- D1 and D2 were not relied on. -12 rests on D-233, a D4 record.

## 8. Files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `46d495a9b778e87d6c53c532ae27e8602288f15c802db1ea84edf87281248597` |
| `src/upms/archive_looks.py` | `a63b2408691891a83446ca68275c832639c2bb0545d72980b11b0db2ed82d750` |
| `src/upms/archive_ops.py` | `9a525f8875b22beb132586fa6976aadd778d5f266970c0cc135435ae5d2b5b71` |
| `src/upms/backup.py` | `51ae46be21135ae62f6ff862c20e68bea380b212992527c7eb8796f4b79749a9` |
| `src/upms/daemon.py` | `0f0ee7681a23e6584333718c5b5cd2516035e07c9d368be04f7fbb50f45a940a` |
| `src/upms/deletion.py` | `d827661148e438633106268338506e78e8d42cd78feb37c628a58ca07a89562e` |
| `src/upms/recovery_log.py` | `78264465028e84c5b7335409097fdd1e9ed44338f664c7e44f26a594cb48d0a2` |
| `src/upms/replica.py` | `870acee1b02a23c9e08f61ec06b0ac9a19a2698316edcfce81e6b801616655f0` |
| `src/upms/replica_log.py` | `d23d4b9e52e46bc5d695a3abf9d3a17b78de001056d535b8a37f9f47cc1b4662` |
| `src/upms/restore.py` | `83f9e72c895b57d0af192ed47a929dc10a5d2005fa7119ace9af855c8a58a271` |
| `tests/review_mutants.py` | `bf06bc056dab103edd7267b3c47532766711b62dd31e6bf69ee60c151add603f` |
| `tests/test_backup.py` | `1024a9d6328cd7a4ec5f05cd853438a8686a781f6cb6695f890d276ee5055d81` |
| `tests/test_backup_p51.py` | `d26517732d015d587c7e28c002f97dfb7ae3a8b5f93ece63957510c5e0d815d1` |
| `tests/test_backup_p51_policy.py` | `f2e23ae841e16ef9aab7d731b4a2ab2bd15004dd3a3cd5c04d22084c0b2840a5` |
| `tests/test_backup_p51r.py` | `690ca8c39baa4fcc262d265f445f9daa4d168458d94024042221ef8ccb55db7e` |
| `tests/test_backup_p51s.py` | `acad7f5e7052667fa8f55eca0b482ce44b79f03087cda7f894a8f08fc7aa28c7` |
| `tests/test_backup_p51t.py` | `2133fcfdc94305b2c17fa6bb0110a5b0bf10b18167eae60d630adcb25f5a9973` |
| `tests/test_daemon.py` | `e6c657a4fc0ea94bb083d45e3d441deefe7a7004ef3532df2ceaebf66e81c69f` |
| `tests/test_deletion.py` | `bcfd40778bc8295613084934fb506d8db33ed8a81aca105a96f9211b4dedee71` |
| `tests/test_increment16c8a.py` | `366e0d61932244ca85fc04b2c5cebee4e5153ea78f16410fe232b0bef9a95e9b` |
| `tests/test_logged.py` | `5e5410b62ba0a44b2ea13d63bc03cd7cf9ada68a7e8ee6808195e3eb0b4a8485` |
| `tests/test_recovery_log.py` | `e263db44a7f49182d1dc71c79d30733221abcdf53b0f11b1d8d6ec51722aae59` |
| `tests/test_replica.py` | `c21515c6fbe38065fbf9ac7890e6b731f8bf9557f289e0605697d85984712aad` |
| `tests/test_restore.py` | `b7568f8dbd6d578620d005e2d05ba757dcbd7175e0eaff3d6923b50126c5aa64` |
