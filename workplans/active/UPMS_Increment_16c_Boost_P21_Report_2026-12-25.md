# Repairs after the review of the upgrade and of serving (piece P21)

25 December 2026 · Written by Claude (AI, Opus 5.6). Not reviewed, not accepted. No gate evidence. Tree: P21, base F27. SSDP: no version assigned, method 7.2.1. Authority: D4 0.85 §5.4 and §14.2 as Amendment 8, draft 9 has them (ratified, D-219). The review (`UPMS_Increment_16c_Boost_P12_Sol_Review_2026-12-25.md`) is not in this tree; I read the copy in tree M.

## Result

F-B11-01, -02, -03, -04 and -06 are repaired. **F-B11-05 (U4) waits for the owner and is not built.** No migration and no contract was changed. One small gap before a commit of `upmsd` remains (below). The repaired test of F-B11-06 needs Unix sockets and **has not run**.

## What was wrong, and what changed

1. **Effects after the loss of the serving session (F-B11-01).** A check stood before each effect, and the session could end between the two.
   - **Worker.** It stores and removes index bodies through the session that holds its guard (`Guard.write`). A lost session cannot write. Every request to `upmsd` checks the session first, requests for keys included.
   - **Commits of `upmsd`.** The check is now also the last statement before the commit (`Committer._transaction`, the lease of a key, each outbox consumer). A transaction begun before the loss no longer commits after it.
   - **Log.** An entry is written while the session is checked and held (`Instance.while_serving`), directly at the write. This covers entries, decisions and prepared parts.
   - **Answers.** `Daemon.hand_over` is the one way out: greeting, errors and answers. It waits until the socket has room, checks, and writes at most 64 KiB; then again. **The instant of handoff:** an answer is handed over when the socket has taken its last piece. What is in the socket then is delivered. An answer cut off by the loss ends without its newline, which is no frame.
   - **Admission.** `upmsd` checks the cluster's system identifier and the database's name beside its tenant. A restored copy has the same tenant.
2. **The comparison (F-B11-02).** `schema_record.INVENTORY` lists each kind of object and each property that is compared, and the queries are made from it. New in it: every role that a chain of memberships joins to a UPMS role, with its options; settings of roles and of the database; versions of extensions; rights of the UPMS roles on foreign objects and server parameters. The module's text names what is not compared. `recorded_schema.json` is written anew.
3. **Names, duplicates and the mark (F-B11-03).** A step with another name, or recorded twice, is refused before a mark is settled and before an instance is served. **A way back** stands in `src/upms/README.md` ("A way back without the mark"): a restore beside the instance, whose directory stays as it is. The command's refusals name it. No refusal became weaker.
4. **The list of steps and the target (F-B11-04).** `migrate.step_list` is the one strict check (ascending, no duplicates, right types) for mark, manifest, fallback and restore. After the owner's yes, directly before the mark, the archive is checked again at its target: identity and the instance's signature over every byte. It needs no recovery key.
5. **The restore over the instance (F-B11-06).** The test starts the daemon before it reads, on the configured socket. It still expects the replacement to be missing and says that U4 is open with the owner.
6. **Smaller.** The fallback now asks the restore's own admission of archives; that is no shorter, but there is one rule instead of two. **The word scanner stays.** A list of allowed statements was not shorter, because steps that the later comparison must catch would have to pass it. Product code, without README and the recorded schema: 151 lines went and 342 came; 120 of the new ones are the list of what is compared.

## Weak points and open matters

- **Commits of `upmsd`.** Between the last check and the COMMIT lies one message. A session that ends in it is not noticed. Closing that needs the commit on the guard's session or a check in the database, which is a migration. The review asked for order "at the last moment"; this is that, not proof against every instant.
- **Not gated:** the off-site copy of log entries that are already local, and the pins of a running archive.
- **Cost.** Each commit of `upmsd` has one more round trip on the serving session (median 0.13 to 0.2 ms in the suite's own record). A large answer is checked per 64 KiB. The second look reads the archive once more, a remote one by a second download.
- **The way back loses work after a damaged mark.** The new instance has what the newest archive holds; later work stays only in the old directory. With a contradictory log a last archive by the old code avoids that. The test walks the functions behind the commands, not `upms restore` itself.
- **A worker's large body** occupies the serving session while it is stored; the other lane's checks wait for it.

## Changed demands of tests

- `test_a_transaction_begun_before_the_loss_ends_on_its_own_session` followed contract 0.4 (not ratified). It is now `..._does_not_commit_after_it`: the agent gets `release_unavailable`.
- Two tests that read `Daemon.dispatch` now read what `hand_over` writes, because the check moved there.
- `test_every_kind_of_change_is_seen` compares with the description before the change. Before, a property left out of the list went unseen.

## Runs (sandbox, TCP)

| Modules | Tests | Result |
|---|---|---|
| `test_serving_exclusion_db`, `test_upgrade_serving` `U6Starts` and `TheWayBack` | 25 | pass (final code) |
| `test_long_text_index_db`, `test_worker_leases_db` | 47 | pass, 2 skipped (final code) |
| `test_index`, `test_index_e2`, `test_index_rebuild_db` | 150 | pass, 1 skipped (final code) |
| `test_migrate`, `test_upgrade_one_transaction.U5Refusals` | 33 | pass (final code) |
| `test_upgrade_one_transaction`, all | 32 | 1 failure in a new test of mine, which expected the wrong field; repaired, passes |
| `test_upgrade_serving`, all | 12 | 2 failures in new tests of mine; repaired, pass; 1 skipped (`U4OverTheInstance`) |
| `test_daemon`, `test_archive_ops`, `test_backup`, `test_session_capture`, `test_sessions` | 227 | pass, 5 skipped |
| `test_committer`, `test_logged`, `test_recovery_log`, `test_release`, `test_outbox` | 79 | pass |
| `test_restore` | 48 | 1 error, also in F27 (below) |
| `test_migrate`, `test_upgrade_matrix_db`, `test_overview`, `test_overview_replay_db`, with the worker and index modules | 253 | 5 failures, both mistakes named below; the affected modules pass since |
| `test_gateb_routing`, `test_migration_contract`, `test_upgrade_image`, `test_upgrade_source`, `test_increment16c5_db`, `test_increment16c6c_db`, `test_increment16b_db` | 308 | 86 failures and errors, all in F27 too; 27 skipped |

After the runs without the note "final code" only `worker.py` changed among the product files. The full suite has not run.

**Failures that the base F27 has too, with the same names:** the 86 of the last row (`test_migration_contract`, `test_upgrade_image`, `test_upgrade_source`, `test_increment16c6c_db.RoundTwoMirror`). Many need Unix sockets or write under `/tmp`; others compare schema 45 with a code of schema 44. I compared the names, not each reason. One in `test_restore` is under question 1.

**To run outside, with Unix sockets:** `test_upgrade_serving` (above all `U4OverTheInstance`), `test_upgrade_one_transaction`, `test_migration_contract`, `test_upgrade_image`, `test_upgrade_source`, `test_increment16c6c_db`, `test_daemon` and `test_gateb_routing`.

## Mutants

18 new ones (`p21_`), each failing at an intended assertion. Six older ones moved with their code: `c8a_failed_hello_continues`, `p12_archive_from_inventory_only`, `p12_archive_steps_not_checked`, `p12b_worker_takes_any_cluster`, `p12b_worker_goes_on_after_the_loss`, `p12b_answer_after_the_loss` (each run, each fails at an assertion). Anchors: 2625 definitions, none invalid. Three new ones survived at first and showed weak tests: the request for a key, role settings, and the extension's version. I strengthened the tests, not the mutants.

## Two mistakes of mine that the suites found

- The clean-up of a failed build had lost its time limit when no guard is there.
- A worker and its attempt referred to each other, so a failed build kept its connection and its scope's lock (`worker_lock`). The attempt now holds the guard only.

## Small edits near other pieces

`worker.py` (P11, P19): `Guard.write`, `Worker._write`, `Attempt`, `own_cluster`. `committer.py` (P20): `require_serving`. `overview.py` (P18), `purge.py`, `backup.py`, `outbox.py`: one to four lines. `release.py`, `restore.py` (P19): one line and the list of steps.

## The four questions

1. **Findings.** The items above. No serious challenge. `test_restore.OlderSchemas.test_the_scratch_check_runs_the_steps_that_the_restore_runs` fails in F27 too: it restores a registry of 40 without step 36, which §5.4's table rejects. The test is older than Amendment 8; I left it. No agents were started.
2. **Realized results.** None of a scientific kind, and no gate evidence. Examined: the runs named here. Not examined: search quality, language and Gate B behaviour, and anything that needs Unix sockets.
3. **Variants.** One design. Changes after seeing runs: the two product repairs above, about eight corrections of my own new tests, and one narrowing of the role chains, which first took in every member of `pg_monitor`. Criterion: the texts and the suites. No data, no held-out set.
4. **Accepted D1/D2 authority.** Not relied on for a consequential judgment. No search for tensions was made.

## Changed files (SHA-256)

- `src/upms/archive.py` `abd1a5d3af9778125082d6a1b13f04724513dd73c47f587fec7589fc99332850`
- `src/upms/backup.py` `2004347b9775d61036e97a3a5e85646b33873c94431ed3a24b228b97c23e1aad`
- `src/upms/cli.py` `0d0f8e3b52b56749dc6c9b3cabb8f0e34c07e56cb39c2f9de795791d0f7ca3f5`
- `src/upms/committer.py` `9ffb5039ca19300cf8f216dc469567d52752131e43f5394b6ed6c7ae74237611`
- `src/upms/daemon.py` `b4c9310e4490bea89f7f075172b113d07ae8110e76dd3278d7472c40cb8f83bd`
- `src/upms/db/migrate.py` `20446c79c600bad784270d6760c890ae48cf4c88b51515443c435c927f21a990`
- `src/upms/db/recorded_schema.json` `579fd7b601cef5792b150f36322df1fcceb2e7a98231bbe086a0209a57e2e2ea`
- `src/upms/db/schema_record.py` `609bc8ebb5fa1b4fb9a681d8af2133d2fc0a01f80e72d71ffcffdd891f17d980`
- `src/upms/outbox.py` `78287b35ed51fd87a13f3e146fcb8c9d8d5807bb99e99c60ac4cc51864de5c98`
- `src/upms/overview.py` `cbc9b41b65446701fb9858b779d768f4b795ec021a717283862b354d691ea617`
- `src/upms/protocol.py` `b5855e9e002ca683f6ab7750da3ac4822874b724f03079f6e8c6a712c9619a5a`
- `src/upms/purge.py` `7ee63d8f1c58e7785d70b8555ca5e111b814473fcfb0a2792578f92e9d8e7668`
- `src/upms/README.md` `8475826402e751b003c00029e55f293637457966304df529d217e7133669903e`
- `src/upms/recovery_log.py` `c9fa1d8831408e4fa37cc5362daaaaddfd0dc81cec04a1b741c408126246688c`
- `src/upms/release.py` `2264274c0c93a2cb44efdc6c17688f5e123abfada61d4ec421709d57566b4da6`
- `src/upms/restore.py` `998b5b37f69664488a8ee75e952880982978ff6eaad5693fb5bef0fa097dc2fe`
- `src/upms/upgrade_fallback.py` `1a139f8a003402cbf6d7a4b4cff919d0d13e342de408d81e113a7cb63bda9267`
- `src/upms/upgrade_in_place.py` `d7be736b14a68ecbcba85d34e1e19efe0700a514a9e4c812bd9a08b49b63a004`
- `src/upms/upgrade_mark.py` `dedd7d18ba0e2b40f5b359b16ee7f7b9db975e050efe6aa5f44717d6f746b8ec`
- `src/upms/upgrade.py` `43ef2fa991b947653a2fe3b62ae60e47cf7b8fe68921e6e0f675a02f3f9ae331`
- `src/upms/worker.py` `57a2cc92a2dac6542fd13dc076125946766b5f5c0618ebfd6b7a652ba38c11ff`
- `tests/README.md` `6a222315c8a165fbe841fabb087d96a961c8dc24522480088f1b0407024003c0`
- `tests/review_mutants.py` `f9d2ea8f4ff87e1747ab64e06aa5a08a9cc4053988b84c75893ab0b16980f4ef`
- `tests/test_long_text_index_db.py` `250a3348e4df8500feeba5ac703cd2761ff042c7edd2ecb3fcbf92545a98fb47`
- `tests/test_serving_exclusion_db.py` `b692b4135b91b6782951d843550e0e66a20e2564fa9ba96ab761e8c35aba8ede`
- `tests/test_upgrade_one_transaction.py` `89d00fc3f0bac57a6037e89858464d869807a3e86b906b53e6c7ac500317293e`
- `tests/test_upgrade_serving.py` `2eb020f1f0944e92ad2b166d5c03bc5ef6a6ee514eb587d01f9e778166868e43`
- `tests/upgrade_child.py` `48115b537f5270f56ed96df181a2638e91e79b4800c0443fd81c6c15054c2460`
