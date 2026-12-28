# UPMS increment 16c, piece P50: a restore that meets unfinished work

26 December 2026. SSDP 7.2.1. Written by Claude (AI, Opus 5.6), who also wrote the code. This is not a review and accepts nothing.

Authority: Amendment 17 of D4 0.85 and evidence 1.89 (draft 9, SHA-256 `17f8472a305f338c…`, ratified as D-229). Base: F77.

## 1. In short

- **F-B29-01 is repaired.** A check that is blocked for now pauses the restore. It leaves no hold and no decision, and the same restore goes on later.
- **SC-P36R-01 needed no product change.** Both tests that the text names exist now and pass.
- **An older fault was found on the way and repaired:** a closed scope hid the ordinary refusal for a deleted record.
- **Not run:** every test that needs a Unix socket (section 6).

## 2. What was wrong

1. Some blocks in step 3 escaped as raw errors, with a raw path in them (the database, a file). Others were named without the restore's identity.
2. The restore wrote its record before the purge. If the last older sends could not be closed, it opened all the same.
3. When a key's lease ran out during `--reissue`, the program said that the text was lost, and set the entry aside.
4. While a restore was paused, the daemon answered `restore_unproven`, although nothing waited for an acknowledgement. It did not account for the refusals. A block at the start stopped the daemon.
5. `get_evidence` and `get_history` first took a right over all scopes that the reader may read. If one of them was closed, a deleted or absent record gave `restore_unresolved`. D4 §7.2 requires `not_found_or_unauthorized`, and §14.6 says that visibility checks run first. `expand` already did this. The unchanged base fails the same test (`base_u4.log`).

## 3. What changed in the product

| File | Change | Net lines |
| --- | --- | --- |
| `restore.py` | One function says which errors are blocks, and their cause. Step 3 turns them into `restore_incomplete{restore_id, cause?}`. The purge and the close of older sends come before the record. | 45 |
| `daemon.py` (shared with P47) | `_start`: stays up while a restore is paused. `_dispatch`: the new code. `_closed_refusal`: the accounted refusal, or `release_unavailable` alone. | 29 |
| `history.py` | The target is checked before the right is taken. | 11 |
| `errors.py` | The command line prints the restore's identity and an allowed cause, never a raw one. | 7 |

About 92 net lines. No migration and no change of a contract. `committer.py`, `logged.py`, `deletion.py`, `backup_work.py`, `restore_command.py`, `purge.py`, `backup.py` and `overview.py` are not touched.

## 4. What is checked now

- **W-68** (`test_restore.BlockedReplay`): eight blocks, one in each run. They are the outcome row, the sealed receipt, the append of the decision, its lost reply, the surviving replacement, a restriction, the purge, and a barrier after the purge. Each time: the exact answer, no hold, no record, no second decision, and after the block the same end state as an undisturbed restore.
- **X17, fourth run**: an absent row and a damaged row both close the scope. The test also requires which of the two the replay found.
- **W-68 at the daemon** (`PausedRestore`): the refusal has one size-only entry. If the entry cannot commit, only `release_unavailable` is sent.
- **W-68, `--reissue`**: an outage and an ended lease are not a loss.
- **U4, stopped installation** (SC-P36R-01): the start for the safety archive decides the open request once. The surviving log and the safety archive hold that decision, and the replay follows it.
- **U4, "unknown"**: the same start leaves alone what an earlier restore had left unresolved.
- **U4, lost store, and BK-10 (c)**: the entry is listed, its scope refuses the owner too, there is no effect and no decision, also after two ordinary starts.
- **Refusal order**: a deleted and an absent record get the ordinary refusal while another scope is closed.

The replay's report has a new field, `conditions`. It says why each entry was left. It also appears in the report of a test restore.

## 5. Weak points

- The blocks are injected faults. No real key store, disk or database was taken away.
- The earlier restore's hold in the "unknown" test is made by the operation that writes it, not by a whole earlier restore.
- The safety start is called in the test process, with "is the database running" answered by the test. The command itself is covered only by the socket tests.
- Both safety-start tests skip the ten-minute wait for undecided entries (§14.5 step 4).
- The refusal at the memory endpoint does not name the cause. The text allows this ("or omitted").
- A raw database error during `--reissue` stays raw. It claims no loss and writes nothing.
- A test restore whose purge fails now reports `payload_unavailable{payload_io}` instead of a raw file error.
- If step 4 itself fails, the closed daemon also answers `restore_incomplete`. Step 4 is outside the text's pause. The old answer, `restore_unproven`, was wrong there too, since nothing waits for an acknowledgement.

**Left open by the text, and not built:** a way past a lasting block; blocks in loading, proof and step 4; a text that survives only in another archive (F-B11-05).

## 6. Tests that did not run here

They need Unix sockets. I changed the first four, so please run these first:

- `test_upgrade_serving.U4OverTheInstance.test_the_restore_command_before_the_first_start`: now expects the single decision of the safety start.
- `…test_the_restore_command_over_the_upgraded_instance`: its shared helper changed.
- `…test_the_restore_command_with_a_log_that_the_owner_does_not_know`: now has an operation that an earlier restore left unresolved.
- `test_restore_assembly.ReplicaArchiveContinuityLostAck`: after the second lost reply it expects `restore_incomplete`.
- `test_upgrade_serving.TheWayBack`, and the X12 test in `test_restore_assembly` that holds at `restore.after_purge`. That point is now before the restore record.

In `U4OverTheInstance`, the checks that a text comes back from the command's own archive are still expected to fail. That is F-B11-05 with Amendment 11, which is not decided.

## 7. Findings

- **F-P50-01, repaired.** The refusal order of section 2, point 5. P46R had reported it as open.
- **F-P50-02, open, for the owner of §14.5.** A second restore over an instance that still has an unresolved entry waits ten minutes, because its safety archive waits for a decision that no rule will ever make. This follows the text. It is slow, not wrong.
- **No serious challenge** to a ratified text.

## 8. Runs

All ran in the sandbox over TCP, with at most three test processes. The logs are in `.dev/logs/boost/P50`.

| Tests | Result | Log |
| --- | --- | --- |
| W-68 on the unchanged code | 4 failures, 3 errors: the fault is shown | `red_restore_unchanged_code.log` |
| Ended lease at `--reissue`, unchanged code | fails: the text is called lost | `red_reissue_unchanged_code.log` |
| `U4RestoreAfterTheUpgrade`, unchanged base | fails: the older refusal order | `base_u4.log` |
| `test_restore` | 54 pass | `r_restore.log` |
| `U4RestoreAfterTheUpgrade`, final form | 4 pass | `r_unknown.log` |
| `test_upgrade_serving` | 17 run, 5 skipped, 1 error in my own test, since corrected (row above) | `r_u4.log` |
| `test_contained_restore_db`, `test_increment16c5_round1` | 21 run, 2 skipped, **1 failure** | `r_contained.log` |
| `PausedRestore`, after a last change of the test | 1 passes | `r_paused.log` |
| `test_restore_assembly`, `test_lifecycle` | 76 run, 33 skipped, no failure | `r_assembly.log` |
| `test_deletion`, `test_credentials`, `test_logged` | 106 pass | `r_deletion.log` |
| `test_increment11c_db`, `11e_db`, `16b_db`, `test_skeleton` | 119 run, 1 skipped, no failure | `r_history.log` |
| `test_increment16c8a_db`, `16c8e_db`, `16c5_db` | 85 run, 17 skipped, **1 error** | `r_16c8.log` |

- **The failure** is `AcknowledgedRestore.test_BK4_contained_instance_serves_the_owner_only_purges_and_opens_one_reviewed_scope`: `backup_work` is `unknown_custody`. The unchanged base fails at the same assertion (`base_bk4.log`). I did not look for the cause, and left the test failing.
- **The error** is `RetiredNamesMirror.test_S6_…`: the sandbox refuses the Unix socket of the replica's log server.
- An earlier round was stopped because free disk fell below 13.74 GB. Its results are not used (`regress_a.log`).
- The whole suite was not run.

## 9. Mutants

- **New: 16, prefix `p50_`. All fail at an intended assertion.** They include the six of W-68 and the one of X17 that the text asks for.
- Two were replaced or needed a better test first. One mutant for the lost store failed with an error, so it now removes the closing of the scope. `p50_block_stops_the_start` ended in an error until the test asserted that the daemon starts.
- **Older mutants whose anchors I moved.** These fail as intended: `p36r_original_kept_until_a_start`, `p36r_missing_text_unlisted`, `p39_outage_contains`, `p39_log_copy_outage_is_final`, `p39_a_lost_text_is_an_outage`, `p42_unread_replacement_is_lost`, `c16c8a_v61_unreadable_uncontained`.
- **Not checked, their tests need sockets:** `p36r2_open_before_the_purge`, `p36r2_purged_after_the_opening`, `c16a_missing_row_runs_like_startup`, `c16c6c_r3_rl1_restore_skips_containment`.
- `p36r2_agent_served_while_contained` can run again, and fails as intended.
- **`p42_reissue_error_untyped` survives**, on the unchanged base too. It is older than this piece and stays open.
- Anchor check: 3319 definitions, 0 invalid.

## 10. The four questions

- **(a) Material findings.** F-P50-01 (repaired), F-P50-02 (open), the BK-4 test that already fails on the base, and the surviving `p42_reissue_error_untyped`.
- **(b) Realized results.** I produced and read synthetic test runs only. Not examined: the socket tests of section 6, the command as its own process, real outages, power loss, run times, real data, and the whole suite.
- **(c) Variants.** One product design, derived from F77 and corrected as its tests ran. No variants were compared, and nothing was chosen by a score. No held-out data exists. The mutants are checks, not candidates.
- **(d) D1 and D2.** No judgment here rests on them, so I did not search for recorded tensions.

## 11. Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/restore.py` | `5fe77964c0f109b90ab7ef37e2397bc1cb7eb2e4f5de526bd5d51e4c5191ce1a` |
| `src/upms/daemon.py` | `f66b7b8098c3cf91972e61021818219df8e3024d9747c588cb3d595f6f4a6dfb` |
| `src/upms/history.py` | `94c089857427a345531ae5f582931368430c533e4baad2f9eeb185e7305ac690` |
| `src/upms/errors.py` | `21702ce7719faae31c760bc6ec21c961a23a3ccf3efb3b627e5b5c21cad160c3` |
| `src/upms/README.md` | `b9b89ea8504dd1dd7c3871286ff6d34abba799ffbb17139b4267de550fe6a3c8` |
| `tests/README.md` | `7d8a6525eb23cb9933d5fb1077002df9fa18dfe81c257c20b58f1913a6db33b2` |
| `tests/review_mutants.py` | `6e97dc3908778ae5d4335ec2b4233ce14ca85ad390644ed33f61b88918bf1083` |
| `tests/test_restore.py` | `8e96ebcd616a6412e438404efd9e9ca192dfdf19dc120e3919caeede44b0d737` |
| `tests/test_contained_restore_db.py` | `8c13930e859e41ec4796cf71889467f39f74611727f2fd3eafd7305e6cd11069` |
| `tests/test_increment16c5_round1.py` | `59cb1d430df3ba36f8bd629e9f6517488bd046eec5085129bc3ba60080365442` |
| `tests/test_restore_assembly.py` | `d12f63a6362a527f708fef2c62bb1ab2dc7cc6bf65c30b46a9076a092edf2dca` |
| `tests/test_upgrade_serving.py` | `c2160d3987cc53bdc2e9835230f8540361e6579e729d23634cb16e34dcb1b996` |
