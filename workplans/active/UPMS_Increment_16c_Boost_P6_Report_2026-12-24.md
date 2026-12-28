# UPMS increment 16c: boost piece P6 · Amendment 4 points 1 and 2, and cached keys in the inventory

- Date: 24 December 2026, finished on 25 December. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Binding texts: D4 0.85 and evidence 1.89 with Amendments 1 to 6; for this piece Amendment 4 (draft 6), points 1, 2 and 9. Method: SSDP 7.2.1 (no `protocol_version` assigned).
- Amendment 8 was ratified on 25 December (D-219), during this work. I read its record and searched its text: it changes D4 §§5.4, 14.2, 18 and 20, not the sections of this piece. Nothing here builds it. It touches weak point 9 and the start of the worker.
- Base: commit d0a90b4. No contract change and no schema migration.
- The product change comes as three patches in `scratch/patches/`, in order: `p6-1` (point 1), `p6-2` (point 2), `p6-3` (F-S1-01, needs `p6-1`).

## Result in short

| Part | State |
| --- | --- |
| Point 1, keys and leases of a worker at a barrier | Built. S-7 and ENC-1 (h), (i) have tests, all green here |
| Point 2, the question about the surviving log | Built for the archive restore and the physical restore. BK-3 (i), (iv), (v), (viii) are green through the command's staging step. **The runs of the whole command need Unix sockets and have not run** |
| F-S1-01, cached copies in the key inventory | Repaired. The held test is in the tree and green |

No SERIOUS CHALLENGE. Weak points are listed below.

## Point 1

**What was wrong.** A barrier refused the old attempt's publication and its next key. It did not know what a worker already held. It answered the owner while a worker could still use a key and text of the deleted unit for up to 60 s.

**What `upmsd` does now.**
- `index_begin` writes a row for the attempt in the transaction that begins it, so before any reply: attempt, process identity (process ID, start time, boot) and epoch. The row is a `canonical.release_right` in state `sending`, whose connection is `worker:` and the segment. No new table was needed.
- Each lease is checked against the epoch and counted under the commit lock. All canonical commits take this lock, so the barrier comes either before (the lease is refused) or after (the lease is in the revocation).
- The barrier marks, in its own transaction, every row that it waits for: older send owners and workers. The mark is a key `barrier` in the existing JSON column `barrier_epochs_at_check`. So it survives a restart.
- While a marked row is open, `release.hold` gives no new right over the scope. It waits until the barrier's deadline and then answers `release_unavailable`. The table of rights grows with every release, so `upmsd` keeps the scopes with a possibly open fence in memory (`committer.fences`). It reads the table only at the first use after a start and after a barrier.
- One deadline of 2 s runs from the barrier commit, on the monotonic clock, for senders and workers. After it: `barrier_deadline_failed`, the request pending, the restriction in force.
- An acknowledgement must come from the bound process and name the barrier epoch and the number of leases. The end of an attempt, a closed connection or a signal clears nothing. The exit of the bound process clears its row. It is read from `/proc` with start time and boot, so it also works after a restart of `upmsd`, and a reused process ID does not deceive it.

**What the worker does now.**
- A second connection asks for revocations every 0.05 s while an attempt is open.
- A revoked attempt can use no lease and take no late reply; a request in flight is interrupted. The stage unwinds, and with it every lease and all plaintext. Only then does the worker acknowledge.
- If the stage has not unwound after 1 s, the worker ends itself with exit code 125.

| Case | How it is checked |
| --- | --- |
| Between lease and use; cooperating worker | Real process. It counts its live leases and plaintext objects at the acknowledgement: 0 and 0 |
| Reply on its way at the barrier | The daemon holds an authorized key reply until after the clearance. It is neither installed nor used |
| Hangs in a call | The process ends itself with 125; its exit clears the fence within the 2 s |
| Not confirmed (stopped by SIGSTOP) | `barrier_deadline_failed`, pending, reads blocked; the same on a retry, after a restart of the daemon and on another retry. SIGTERM pending: still blocked. Then two endings: killed, or continued and acknowledged to the new daemon |
| Sender and worker together | The worker is told at once although a sender still sends; the sender alone keeps the fence |
| Barrier while a lease is handed out | Both orders, with the race held open at the registration and at the unwrap |
| Invalid acknowledgements | Another registered worker with the current epoch; the bound process with an earlier epoch; a wrong lease count; the attempt's end |
| Unnamed inputs | Every other live key of `unit_data`, `scope_index`, `scope_hub` and `segment`, as unit and as prior segment |

**ENC-1 (h).** Path, URL and issue reference join date, quantity and code. The literal key ID goes through a search: an exact identifier hit on the one record whose `key_ref` is that ID, the released field compared with the canonical one, and a record with the same label under another key left out.

**One older test changed.** `test_release.test_barrier_does_not_wait_for_newer_rights` (F-I7-03) took a new right while an older sender still held the fence. The amendment forbids that. The test now expects the refusal, and after the older sender ends it checks the old rule: a newer sender does not hold up the barrier.

## Point 2

**What was wrong.** `upms restore` over an existing instance took the log at the configured path as proof without asking. A log put back from a volume copy would have opened as proven.

**What changed.**
- After the owner's re-authentication the command shows the head (position, time, digest) and the log's identity (digest of the first frame, device and inode), and asks the question of the amendment. Only `yes` makes a witness. `no`, `unknown`, other input and no answer withhold the proof; the log still supplies entries.
- Just before use the file is read again. Other bytes, another file or no file: `restore_incomplete{reason: surviving_log_changed}`, and nothing is restored.
- The answer, head and identity are in `restore_state.continuity_candidate` and in the restore record's `continuity`, under `local_log`. The replica's offer, its digest and its attestation do not contain them.
- The rules on heads are unchanged: a `yes` for a log behind the archive or the replica proves nothing.
- `upms restore --fault-class corruption` with a physical cut took the same log as proof and never authenticated the owner. It now asks for the live owner's credential, checks it against the credentials in the cut, and asks the same question. Without a server key or a credential it asks nothing and takes no local proof. A wrong credential is refused.

**Existing tests.** The restores over a live instance get one more input line (`yes`), the physical ones the credential and `yes`. No expectation was changed.

## F-S1-01

`keys.inventory_copies` listed lasting copies only, although D4 §5.2 and §15 name caches. It now lists a `cache` copy for each holder: `upmsd`, or a worker process with an unexpired lease of an open attempt. The held test is `KeyCopies.test_ENC_1_g_the_inventory_lists_exactly_the_cached_copies_that_exist`, unchanged. A new test covers the worker as holder.

## Weak points and limits

1. **Not run here: every test that needs real Unix sockets** (list below). The process tests of point 1 ran over loopback TCP; the child names its own process ID, which a socket's peer credentials would give. The staging tests of point 2 replace the scratch cluster, the terminal input and the reader of the replica log.
2. **A worker busy for more than 1 s in one call is ended at a barrier.** This can happen during an embedding batch or a long database statement. The attempt is lost and repeated. I found no unit file in the tree that restarts `upms-worker`; whoever operates it must restart it on exit 125, as already on 124.
3. **A worker that stays stopped blocks all content reads of the scope** until it exits. The amendment asks for this. `upmsd` itself ends no process.
4. "Dropped" means that no Python object holds the key or the text. Python does not overwrite freed memory (existing reading I-97).
5. Rows written by an older version keep a bare process ID. If another process has reused that ID, the row stays blocking until that process exits.
6. After a restart `upmsd` does not know the number of leases. The acknowledgement then names the attempt and the epoch.
7. A permission change is no barrier commit under D4 §13.2. It still refuses the old attempt but revokes nothing. This is my reading; a test records it.
8. The inventory sees cached copies only when the running `upmsd` itself is asked. A worker that has already let a key go stays listed until its attempt ends or 60 s pass.
9. The internal restore step of a version upgrade (`restore._stage_archive_at_source`) also uses a surviving log as proof. It is not `upms restore`, so I left it.
10. `restore_command.guard_archive` no longer counts a worker's row as an outstanding send. The restore stops the instance and its log position is unaffected.

11. A `/proc` check cannot tell a worker in another process namespace from an exited one. I assumed that `upmsd` and the worker share one; no test covers the other case.

**For the merge with piece P7.** In `restore.py` this piece changes `begin`, `stage_loaded`, `attest_continuity`, `Continuity.prepare`, `_complete` and `status`, and adds `_offer` and `_answered`. In `keys.py` it changes `inventory_copies`, one import line and the module's docstring. It touches none of `_load`, `_archive_registry`, `_migrate_loaded` and `backfill_versions`.

**Change in piece P2's file** (`index_jobs.py`): `begin` and `lease` take an optional callback `register`; without it they behave as before.

## Runs

All runs used the sandbox, TCP and `nice 19`. The host was shared. The product code did not change after the marker cache was added, and every run in this table used that final code.

| Modules | Result |
| --- | --- |
| `test_worker_leases_db`, `test_release` | 29 tests, OK |
| `test_worker_leases_db`, `test_restore`, `test_restore_assembly`, `test_increment16c8e_db`, `test_keys` | 144 tests, OK, 34 skipped (Unix sockets) |
| `test_logged`, `test_deletion`, `test_increment10b_db`, `test_index`, `test_index_e2`, `SurvivingLogAnswer`, `KeyCopies`, `RetrievalCases` | 232 tests, 1 error in a new test of mine (a) |
| `RetrievalCases`, `test_increment16c8d_db`, `test_overview`, `test_lifecycle`, `test_skeleton`, `test_daemon` | 209 tests, 1 failure in the same new test (a), 7 skipped |
| `test_increment16c6c_db`, `16c7_db`, `test_serving_exclusion_db`, `16c8c_db`, `test_index_rebuild_db`, `16b_db`, `16c_db` | 277 tests, 3 errors (b), 24 skipped. Includes T97 over twelve months |
| After the repair of (a) and (b): `RetrievalCases` | 49 tests, OK |
| After the repair: `LongCapture`, `test_index`, `test_index_e2`, `test_logged`, `test_release` | 100 tests, OK, 1 skipped |
| `test_committer`, `test_increment16c5_db`, `test_increment16c5_round2`, `test_gateb_routing` | 122 tests, 1 error (the sandbox), 3 skipped |
| `test_increment16c8a_db` | 32 tests, 1 error (the sandbox), 5 skipped |

- (a) `test_ENC_1_h_a_literal_key_id_finds_its_own_coordination_record`. The product's exact group was right each time. My test wrongly expected one result item in total; the class's shared scope adds items in the separate group `similarity_only`. Whether they appear depends on the earlier tests. The test now checks that every other item belongs to that group.
- (b) Two are `RoundTwoMirror` tests: the sandbox refuses their Unix socket. The third was mine: `LongCapture` replaces `lease` by a function that did not accept the new optional argument. The stand-in now passes it on.
- `test_migration_contract` (36 tests) and one test each of `16c5_round2` and `16c8a_db` cannot run here either: they need `/tmp` or Unix sockets.
- **Failures under load.** Three tests of `test_lifecycle.HistoryAndVisibility` failed at a load of 40 to 60, on the untouched baseline too. At a load of 15 both trees passed (7 tests each). `StatusSurvives.test_TE_02…` failed once under load; it passed in three repeats and in the whole module on the quieter host. I did not find its cause.
- For a few minutes four test processes ran at once instead of three. I stopped the fourth.

**Mutants.** 29 new ones with the prefix `p6_`. Each fails at an assertion in every test that is now named for it. Two needed a change after the first run: one named test of `p6_worker_not_awaited` and one of `p6_ack_before_drop` ended in an error instead of an assertion. I replaced the first by two other tests and removed the second. One older mutant, `c16a_r1_continuity_uses_stale_offer`, got a new anchor. Its test needs Unix sockets, so this mutant has not run and belongs to the outside runs. Anchor check: 2312 definitions, 0 invalid (2283 before).

**Time.** Not measured: the cost of the marker check in `release.hold` and of the worker's question every 0.05 s.

**To run outside, with Unix sockets.** New:
- `test_increment16c8f_db.WorkerCustodyProcesses.test_S7_the_real_worker_that_cannot_let_go_is_ended_at_a_deletion`
- `test_increment16c8e_db.CopiedLogCommand`: `test_BK3_i_command_takes_the_live_writers_log_on_the_owners_yes`, `test_BK3_viii_command_with_no_is_closed_and_then_contained`, `test_BK3_viii_command_with_unknown_is_closed_and_then_contained`
- `test_restore_assembly.PhysicalCorruptionCut.test_BK3_physical_cut_takes_the_surviving_log_only_on_the_owners_yes`

With changed input lines or on changed paths: the whole modules `test_restore_assembly`, `test_increment16c8e_db`, `test_increment16c8f_db`, `test_increment16c8b_db`, `test_increment16c6c_db`, and `test_worker_leases_db`, `test_migration_contract`, `test_increment16c8a_db`, `test_increment16c5_round2`. Until these have run, the behaviour of the restore commands and of `upms-worker` over a real socket is not shown.

## Questions of the method

1. **Findings.** F-W22-11 and F-S1-01 confirmed and repaired. New: the physical restore took the surviving log as proof without any owner authentication (repaired with point 2). No other product defect found. No agents were used.
2. **Realized results.** Only test runs. Examined: the runs and mutants above. Not examined: Unix-socket runs, load at pilot size, the effect of the 1 s limit on real embedding batches, time cost of the new check in `hold`.
3. **Variants.** No analysis, model or parameter variants were compared. The constants 0.05 s, 1 s and the exit code 125 are my first choices, not tuned.
4. **Accepted D1/D2 authority.** Not relied on for a scientific judgment; no search for recorded tensions was made.

## Changed files (SHA-256)

| File | Before | After |
| --- | --- | --- |
| `src/upms/README.md` | `68693235b92a261cbd23d0a0ce5aff0f4df7adedc9cb25f63f0de626539a0e67` | `004ad4c3b2107f74a25f7c4304e0e1380f420c167d45b8b13f4a78753ee55127` |
| `src/upms/client.py` | `a90c946c4459bcc0ad0fab3034f3459d3fb87555090c00c2f9a23889bea9674b` | `612663cd61812a32f6b8ca3caa107ef5c1c0c373fa4e32d0790bf62ae586ab01` |
| `src/upms/committer.py` | `9e6adfd246a4da7463881f76b4d5e29fcbe5d187251c2d26432a9ff062b92767` | `2969189ab04a1af13aecd831b7d174d21dbcbb42c55dbc4bf8faf6d595c40b26` |
| `src/upms/crypto.py` | `fd89c3545de579f4b68a1e55bc6d818f13ed56cfb0aaf8b73a7feb18f96917a4` | `3b1af248d15f63c7c3b436f58c6a8630329aacff4375ca804f3103a7efccfede` |
| `src/upms/daemon.py` | `5065a640d422240fec1fc9fbde819fc3b08400047095d736078b9d241e437487` | `5f1067e7a799863d260738d8e6558157560100a2018ed8759d2cec711bc4065e` |
| `src/upms/index_jobs.py` | `cd38bffa62be86f846174f4a3b8469011954fa9016a2eda9151d74e468661802` | `5977fbfe4fc3582a580a271175047f3f262c37015ed8b7397b8a2dbf83b03034` |
| `src/upms/keys.py` | `c340865561b4c6d6fdbdcc075643da89fbf64960e775cd3913cc2a91ebb8f87e` | `6904e4a4c7a14ad2a0ee062e43d770d550022e17d9f52c1e228cb20d4c6cf9f4` |
| `src/upms/physical_restore.py` | `0fe5bc46d802a983ffa46916b1a47931f2b41990d6e29b58ccbfab452dc731fd` | `5f0060e2fee7a45f7fbbc3e60665cf15e9907be8e0a5e49f318c5fe4898fcf72` |
| `src/upms/process.py` | `45e7c2dbdb6e0ab0e8f5b850f005924799a7aa1b2a0913f1067cc764ed80b7d0` | `b5434d3e6e64c4f98779637972ead6e396734586db2f0da70a30df5b6a26de96` |
| `src/upms/release.py` | `51f677924db455f91b697f0d87553f212817da97c8376fc1b6471c830e53edfe` | `291e054a202e69dc1991556b44205d10c83ba5ab60516910f053257116e65e55` |
| `src/upms/restore.py` | `35193d3348644b115061861dc136a622d43aeb21b53e5d5074e570d85781dc21` | `06e78009d6610e966e5d2096ebb546fb308b2614077b14caf2183557d38a9027` |
| `src/upms/restore_command.py` | `d7bbe8e5f1e5125384634135a9a553014e12bcf74b391d7aa73c5a10d938db55` | `c1757bf55b21e707241ab3e7f3b58ce5cf1f56d886fb517efff8f8564f31c3d3` |
| `src/upms/worker.py` | `5af5f7ddf406267f8268ceaea7a4ea41f4ddc193371e5160bb371b2e1116a2e6` | `f8af33abe785b8d915a458c4ccefbc435629ecc6ed493e0225820ea106c02242` |
| `tests/README.md` | `3f139edee8c5f071174c91134d2ffb59ac285bbf5c8afac9b6af599ad16dfec4` | `3a2deb7d2a4e68ec947ee9d04160918ad5338724b88b174347668d3148ef2e1b` |
| `tests/review_mutants.py` | `668f5f7a8da8978445366578507321aa88df3ff6b17f40eac1e51ee1862d765c` | `e0e3b7c5363a21ec11508ef2b8d1589fb9d33b233baf17e84b31eade7d6f6e87` |
| `tests/test_increment16c6c_db.py` | `f6ec7ff2ed65433c7170fad5873565e223222cf6ae103400c418216ef9083f22` | `e8748e972c7ae7d9e4ec1624412133e74026514651f502e18044cf1922b077ca` |
| `tests/test_increment16c8b_db.py` | `f6bfe16a24d3669ec4ecac47a2e3260336f49ee52bba403c8371ec5946b36c6d` | `193df3bc235f987c2169936a29ab5d0b187d51c1824ce5959cd80abc554e54e4` |
| `tests/test_increment16c8d_db.py` | `6349a95a53b1de840ea7bdd0d846c39123075aa4fc7ad71a8e3d639320fa800f` | `28ee41900f7350197725eafecc40da3b6d48063e6cb2073afe82031db8048cea` |
| `tests/test_increment16c8e_db.py` | `e4efde8fd5930aee686977bac0dd8c79ee868ba95cf8427501ae724a33320a2f` | `27482b9b2f6be226462821a4f493198c12f2d2fa5c22db1db5ed801fa6c05952` |
| `tests/test_increment16c8f_db.py` | `07a07c4e0da7e5252cf6280f96cbaa64a57c0713eb051a1f084b482b3c79f64a` | `9cd2f183ec3ba5db7ffdbcea45574bde7e2afb12bb0ee2d19d8cdd5970c03323` |
| `tests/test_increment16c_db.py` | `28877ffaab0092ddaa55ef8f16e63d9abf58807497932d229a738b3aa1142bec` | `82efabfd019f09237bbec2f6fe2150d6c509cda4f22ccf9c94bde45df2a2b7fa` |
| `tests/test_index.py` | `b951ab92ef54ad1efc79f6e9d4251786e391e3498d626b4bb785eb411a822f40` | `98af92d9085682c18eb59c87e287d40d3ddf86b7f67a3f00a23a8b0e8fef70ae` |
| `tests/test_release.py` | `f6fd09bb29d620f157eb9cc2fa059f0e4a1d7074f8282735e0c2461fa0a79768` | `be409328a2722216f33847e4cc05727465d5213087917150aae72ff4d77483d4` |
| `tests/test_restore_assembly.py` | `5452a1432b53422d6c8b0d66cff952de995bed6338e63c3bfd325d053bf89c60` | `0301db20bcad362e550e8d49096e40e98bcba882feff40e7527c885749437de4` |
| `tests/test_worker_leases_db.py` | new | `8e9663e3d7f8f71373ce557a0c73b36094d6bede20e387a93dd37e2415a27ac1` |
| `scratch/patches/p6-1.patch` | new | `23d4ed008cad17bf1981a156247e39a2e8ab473a2dbd6b2a2fa26b0d57516a3f` |
| `scratch/patches/p6-2.patch` | new | `22b1b968c507662403a6eeee6752dc93670f5783762c481d974a619b78d0b029` |
| `scratch/patches/p6-3.patch` | new | `a16ae519a667eb8af68fcfdcca326eab4c8cf217f7a4df96f2bb9aded6332bfe` |
