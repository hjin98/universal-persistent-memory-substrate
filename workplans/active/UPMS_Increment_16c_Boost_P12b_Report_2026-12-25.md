# Serving under Amendment 8 (piece P12b, `upms upgrade` part 2)

25 December 2026 · Written by Claude (AI, Opus 5.6). Not reviewed, not accepted. No gate evidence. Tree: P12b, base F17. SSDP: no version assigned, method 7.2.1. Authority: D4 0.85 §5.4 and §14.2 as Amendment 8, draft 9 has them (ratified, D-219).

## Result

- **Serving is built** as §5.4 and §14.2 now say, for `upmsd` and for every worker, on the session, the guard and the committer that were there.
- **`upms upgrade` refuses an instance of Gate B** (`schema_unsupported`, reason `gate_b`). Gate B's modules are unchanged.
- **The evidence that part 1 left open has tests**: U4, U6, X10 V1 to V4, V-54, and U5's archive that no restore admits, through the command. Parts of U4 stay open (below).
- **One contradiction in the ratified evidence text**: see "SERIOUS CHALLENGE".
- No migration and no contract was changed.

## SERIOUS CHALLENGE: U4 and §14.4 step 3 disagree about a lost replacement

- U4 says of the redaction's replacement: it "is served where a copy survives and is listed as missing where none does". The branch with a surviving copy is the one that keeps the archive which the restore writes of the live instance first.
- §14.4 step 3 says: "A redaction whose replacement is in neither still applies", "and the replacement is listed as missing". "Neither" means the restored state and the log, by the sentence before it. An archive made in step 1 is neither of the two. The table of entry kinds in D4 leans to U4's side ("where no copy of the replacement survives, §14.4 lists it as missing"). The code does what §14.4 says. The existing test `test_BK1_X12_proven_pre_redaction_cut_purges_original_and_labels_missing_replacement` demands the same, and there the live archive is kept.
- So no code can satisfy both. My tests follow §14.4: the replacement is missing in every branch. Either U4's sentence changes, or §14.4 must say that a restore takes a missing replacement from the archive it has just written. That is a decision of D4's owner. I did not read the architecture's text on this; it is not in the tree.

## What was wrong, and what changed

1. **A worker went on after it had lost its registry session.** It checked the session only between jobs. It now watches the session (`Guard.watch`) and ends itself at once with status 4, also inside a long analysis. Its build checks the session before it stages, before it publishes and before it cleans up after a refusal. `upmsd` still counts its keys as held until the exit is confirmed; that code was right.
2. **An answer that was ready when `upmsd` lost its session was given out.** The old contract 0.4 allowed that. §5.4 says "releases nothing more" and "answers `fenced`". `Daemon.dispatch` now looks at the session once more before it returns an answer. An agent whose release could not commit still gets `release_unavailable`.
3. **`upmsd` went on after a changed registry.** It refused each request and stayed. It now exits with status 3. The requests that it had admitted may end first, for at most five seconds, so that a refused entry gets its void receipt.
4. **The check in the committing transaction came late.** It ran after the first reads of `canonical`. Under a schema without those tables the commit failed for another reason, and `upmsd` did not learn of the registry. The check now comes first in the transaction (`Committer._commit`), in a savepoint, so an unreadable registry leaves the transaction usable for the void receipt.
5. **"Unreadable" meant only a missing right.** A renamed column gave an untyped failure. Every such failure is now `registry_unreadable`. A lost connection is not: that says nothing of the registry.
6. **Neither program checked that the session is on its own instance.** `upmsd` now looks for its tenant. A worker may read no table with the tenant, so it compares the cluster's system identifier with the one in the data directory.
7. **`upms upgrade` entered Gate B's PREPARE on an enrolled instance.** It now refuses. PREPARE is the internal function `upgrade.prepare_gate_b`. Gate B's tests call it and demand what they demanded.

## Small edits near other pieces

- `worker.py` (P16, P11): `Guard.__init__`, `watch`, `_watch`, `close`; the new function `own_cluster`; the new method `Worker._require_serving`, called at three places (`build` twice, `_insert_body` once); two lines in `main`. **Nothing in `Custody`, `Attempt` or `_seal`.**
- `daemon.py` (P16): `require_serving`, `start`, `hold_serving`, `_own`, `dispatch`, `_unless_fenced`, `_watch_registry` and one line in `serve_forever`. Nothing in the lease records.
- `index_jobs.py`, `release.py`, `restore.py`, `keys.py`: not touched.

## Findings and limits

1. **After this change no command starts Gate B's PREPARE.** The gate is paused, so this is what the brief asks for. It needs a decision when the gate goes on.
2. **A host whose Gate B state is itself damaged** is still refused with that gate's own reason, not with `gate_b`.
3. **`upmsd` notices a lost session without a request only at its poll, once a second.** Every request, answer and commit finds it at once.
4. **The five seconds are my choice.** An entry whose request takes longer stays undecided, and the next admitted start decides it. The purge's own work is not waited for; the same rule covers it.
5. **`ping`, the greeting and the owner's notices are not checked against the registry**, only against the lost session at the next frame. They carry no stored content.
6. **Before the registry check, `upmsd` removes leftovers of restores** (`sweep_staging`, `sweep_test_jobs`). They are files beside the store, and no database session is opened. Whether "before any recovery" covers them, the text does not say. I left the order alone.
7. **Two clusters made from one base backup have the same system identifier.** A worker cannot tell them apart.
8. **A read that covers several scopes is refused as a whole when one of them is `restore_unresolved`.** One person has one scope today, so this shows only in the test, which has a second scope. The test then takes that scope out of the owner's reads.

## What is checked

| Part | State |
| --- | --- |
| U6, starts | `upmsd` and a worker as processes on readable 40, an unknown step, no right to read, and a renamed column: each exits with status 3, and every row and log byte is as before |
| U6, running | A worker process inside an analysis that never ends: it exits with status 4, publishes nothing, and its keys are held until then. `upmsd` in the test's own process: the unsent answer becomes `fenced`; the exit after a changed registry has status 3. The real `upmsd` on its socket: `test_migration_contract`, outside |
| X10 V1 to V4 | All cuts of the text. A "kill" is a request that ends at the named point, followed by a new start on the same files. Killed processes: `VoidAfterProcessDeath`, outside |
| V-54 | In branches of U1, U2 and U4: both deleted records and the derivative are refused in reading, evidence, search and through the old cursor; the one that stays is found; the held purge ends with its first deadline, and is late when it is |
| U4 | The selected archive with the live log, before the first start and after the decision, and the answer "unknown". Undecided positions, missing references and missing results are derived from the log and compared by identity |
| U5 | The newest archive with a step 7 of another text, through the command. Gate B: enrolment pending, active, and prepared |

**Open in U4.** (a) The branch with every copy of the replacement destroyed is not made; under §14.4 it has the same result. (b) The restore *over the instance* by the command is `U4OverTheInstance`, which needs Unix sockets. **I wrote it and could not run it once.** It covers the branch after the decision only. In the other tests the restore goes into a new database, with the same functions.

## Runs

In the sandbox, with TCP in place of the clusters' Unix sockets, at most two test processes at a time. After the modules had begun, the product changed in one comment only.

| Module | Tests | Result |
| --- | --- | --- |
| `test_upgrade_serving` | 10 | OK, 1 skipped (Unix) |
| `test_upgrade_one_transaction` | 27 | OK |
| `test_serving_exclusion_db` | 16 | OK |
| `test_long_text_index_db` | 19 | OK, 2 skipped (Unix; large files) |
| `test_gateb_integration`, `test_gateb_upgrade`, `test_gateb_routing` | 53, 55, 69 | OK |
| `test_committer`, `test_logged`, `test_migrate`, `test_release` | 23, 21, 17, 13 | OK |
| `test_restore`, `test_backup`, `test_contained_restore_db` | 46, 115, 3 | OK |
| `test_deletion`, `test_index_rebuild_db`, `test_increment16c8a` | 41, 84, 10 | OK |
| `test_daemon`, `test_lifecycle` | 35, 24 | OK, 4 and 2 skipped |
| `test_index`, `test_skeleton`, `test_increment16c_db` | 43, 38, 24 | OK, 1 skipped each |
| `test_increment16c6c_db` | 85 | 2 errors, 23 skipped. Both errors: a Unix socket is refused here |
| `test_increment16c8a_db` | 33 | 1 error, 5 skipped. The error: the same |
| `test_migration_contract` | 45 | 39 errors: it makes its folders in `/tmp`, for short socket paths, which is read-only here. **So its changed lines did not run** |

The first run of `test_long_text_index_db` had four failures. All came from my two new tests: they left work behind in the scope that the class shares. The tests were corrected, not the product.

Two older test texts changed their demand, because the ratified text did: the committed release that was "handed over" is now withheld (`test_serving_exclusion_db`), and a docstring in `test_increment16c6c_db` pointed to a missing rule. Two fixtures that run a worker against the shared test cluster leave out the check of the worker's own cluster, because that cluster is not in the instance's directory.

**To run outside (Unix sockets):** `test_migration_contract` · `test_upgrade_serving` and `test_upgrade_one_transaction` without `UPMS_PG_TCP` · `test_increment16c6c_db` (23 skipped here, 2 errors of `RoundTwoMirror`) · `test_restore_assembly` · `test_index` (1 skipped) · `test_increment16c8a_db` (5 skipped, 1 error) · `test_skeleton` and `test_increment16c_db` (1 skipped each) · `test_long_text_index_db` (2 skipped) · `test_daemon` (4 skipped) · `test_lifecycle` (2 skipped) · `test_increment16c8f_db`.

## Mutants

23 with the prefix `p12b_`, in one block at the end of `tests/review_mutants.py`. Each is caught by the test that it names, at an assertion of the rule it breaks.

- X10's six named ones: an append after a mismatch at admission (`p12b_admission_without_the_registry`), a write after the session is lost (`p12b_write_after_the_loss`), a refused start that decides (`p12b_refused_start_decides`) or shortens the log (`p12b_refused_start_shortens_the_log`), a retry that computes anew (`p12b_retry_computes_anew`), a restore that applies a void entry (`p12b_restore_applies_a_void`). Also `p12b_undecided_entries_voided`.
- V-54's three: `p12b_barriers_empty`, `p12b_barriers_not_enforced`, `p12b_purge_clock_anew`.
- Serving: `p12b_started_without_the_registry`, `p12b_registry_unreadable`, `p12b_another_instance_served`, `p12b_worker_takes_any_cluster`, `p12b_worker_not_watched`, `p12b_keys_free_before_the_exit`, `p12b_worker_goes_on_after_the_loss`, `p12b_answer_after_the_loss`, `p12b_goes_on_after_a_mismatch`, `p12b_goes_on_after_a_refused_commit`, `p12b_registry_checked_late`, `p12b_exit_before_the_receipt`.
- Gate B: `p12b_gate_b_upgraded`.

**Two survived at first.** `p12b_refused_start_decides` and `p12b_retry_computes_anew` each removed one check where the code has two (`Committer.acquire` checks the registry again; the retry looks once more under the commit lock). I made the mutants remove both. The tests were not changed for that.

Three older mutants have new anchors. `i5_01_reservation_after_authorize`, `c16c6c_r2_x10_schema_at_commit` and `c16cm5_registry_unreadable_untyped` are caught. The last two end their test with an error, not at an assertion: a missing row, and the untyped failure itself. `c16cm6_committed_release_withheld` is retired: it was the old rule's opposite, which is now the rule. The anchor check finds no invalid one among 2,532.

## Cost

One more check of the registry in each transaction that commits a logged entry, on its own session: 0.14 ms at the median (400 calls, `test_serving_exclusion_db`, load about 17). No other measurement was made.

## Changed files (SHA-256)

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `830a7818de5e37122e5343080813025564ab2e66495ec4af17160d852d8f1519` |
| `src/upms/cli.py` | `035ec74833e4659bb4544d97ee70eef1eb60e9bf94e36b94139b3f4980f61793` |
| `src/upms/committer.py` | `411a2eddae49f0fb758ce02c087817b2d3c9624649aa2dc145365fd37d0ebef6` |
| `src/upms/daemon.py` | `00f5a9be77752d42ffedc7ef3a2a8d10fc4b5b8e8ba2f4ed0d7bef3a028c30a4` |
| `src/upms/db/migrate.py` | `983419acc9d970c7339c59f03d193866fac98c05e7a92b858524675d05268508` |
| `src/upms/logged.py` | `bcee88e50ed06baf245f94cc23739ae656f848633d2a88939d1295f81a65ada4` |
| `src/upms/upgrade.py` | `73a0e64ed39b0ce3e89f1a314d96a26ddc69432bc920c3c2a56b56f6604a5404` |
| `src/upms/worker.py` | `6d0ac30848486a96b3457f8f31a6750e87d37f0d8aa1919c17fe4863c2bd8be5` |
| `tests/README.md` | `d8a6d0976218f03aca596515df493e11dbcb36335e81b50df6f4615c145ef489` |
| `tests/review_mutants.py` | `8aa8baf5deeba2260e20506f05b8f587fe5e6f1b593087f273e8969cf7ba5aa8` |
| `tests/serve_child.py` | `38ec8ef56949bf6127861590b89f691589c7521096ed90225f6436033883d281` |
| `tests/test_gateb_integration.py` | `da2116d7acdd80570a026e9fe9f09b50ce106dc12d8bd54f7e299e301f8ddd45` |
| `tests/test_gateb_routing.py` | `93016c5efb07185abd86979e03c4a8f555e7eba9bbe6966f307ae31c13ce797a` |
| `tests/test_gateb_upgrade.py` | `f34ce585308786f682214f2ce19a0559c40611b406cc361f651b68a5e0e221a4` |
| `tests/test_increment16c6c_db.py` | `8c3009ab7cc646139d49c1dfae0e44cc01af6f4b5abed5dac6d32af6b1fb090b` |
| `tests/test_index.py` | `428bf29e95ab8d74bd82c25525e2142ada669205297257797634332e00736b97` |
| `tests/test_long_text_index_db.py` | `941392620580d34dab79b08d5df97c7ed1d51291e80ca8f33e863b9919473857` |
| `tests/test_migration_contract.py` | `ea3252434c1217d24c9738008a08f39c0995181834eee0127dd1979d5c4ee929` |
| `tests/test_serving_exclusion_db.py` | `87de4dc3c61ef70b057969d4f1c0f1c909fc4b3c659008c60ea7f6187fd336f4` |
| `tests/test_upgrade_one_transaction.py` | `affa9a5406d20f3886f537d4c88743f0da2d94b44ff6a5646cab0682f59e7d9d` |
| `tests/test_upgrade_serving.py` | `315a8111cd330423308d09dbb2099b235bc5d19ad2726779c2ca97960ef8e2ee` |

New: `tests/serve_child.py`, `tests/test_upgrade_serving.py`, this report.

## The four questions

1. **Material findings:** the SERIOUS CHALLENGE and findings 1 to 8 above. No agents were started.
2. **Realized results:** no scientific result and no gate evidence. Software test runs only. Examined: the modules under "Runs". Not examined: everything that needs Unix sockets, a power loss, a full disk, a large store, a real Gate B host.
3. **Variants:** none was compared by a measure. Changes after seeing results were bug fixes: in the product, the holder of the instance check moved from `hold_serving` to `start`, the code of the `gate_b` refusal, and who gets `fenced`; in the tests, a dozen repairs of my fixtures. No number was selected.
4. **Accepted D1/D2 authority:** none was relied on for a scientific judgment. The tension found is within D4 and its evidence text. D-205 and the architecture's text on restore were not searched.
