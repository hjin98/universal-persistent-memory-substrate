# UPMS increment 16c: closure tests, part 1

- Date: 24 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Base: commit 940e88f, exported. Method: SSDP 7.2.1 (named by the task; no workplan assigns a version).
- Only tests, the mutant list and one sentence of `tests/README.md` changed. `src` and `tools` are identical to the commit.
- The case texts are those of evidence 1.89 and D4 0.85, with Amendments 1 to 3.

## Result in short

| Item | State |
| --- | --- |
| 1. T148/T167 case B | Built, passes |
| 2. X25 real capture | Built, passes |
| 3. BK-10 (i) | Built, passes |
| 4. ENC-1 (g), (i) shutdown | Built. The shutdown and the lasting copies pass. The cached copies of (g) **fail on the product** (F-S1-01) |
| 5. V-16 measured gap | Built. **Both tests fail** (F-S1-02, F-S1-03) |
| 6. X3 with a killed upmsd | Built. **Not run with real Unix sockets**; passes in a stand-in copy |
| 7. X10 with a killed upmsd | Two of three cuts built in full; the schema cut in part. **Not run with real Unix sockets**; passes in a stand-in copy |

**The stand-in.** This sandbox refuses Unix sockets, and upmsd needs one. For items 6 and 7 I made a throwaway copy of the product and the tests in which loopback TCP replaces the sockets and the peer's process number is supplied by a file. Real upmsd processes ran in it, were killed with signal 9 and were started again. It checks the logic of the tests and the mutants. It is not a run of the real thing: run the three tests once with real sockets before relying on them.

## Per item

**1. T148/T167 case B** (`test_increment16c8a_db.DeliveryAndCoverage.test_T148_T167_case_B_shows_no_count_estimate_explanation_or_offer_from_hidden_work`). The case asks that hidden work which makes one world budget-limited shows no count, estimate, explanation or continuation computed from hidden content, while each world reports its own status honestly. The test compares a complete clean world, a clean world stopped at the same point (the oracle), and worlds with one and three hidden records. It also follows the offer.
- `s1_t148_offer_counts_hidden` fails at the comparison of `next_calls`. The older T148/T167 tests still pass under it.
- `s1_t148_stopped_part_counts_every_row` fails at `observable(limited) == stopped`.

**2. X25** (`test_increment16c8c_db.QueueCases.test_X25_a_real_capture_goes_before_waiting_indexing_and_embedding`). The case asks for capture before indexing before embedding. A user's own `capture_direct` call is held while it writes its payload; an indexing job and an embedding job are then refused with `processing_deferred`. Afterwards the first indexing job starts, and it does not hold back another capture.
- `s1_x25_capture_unseen_by_the_scheduler` and `s1_x25_embedding_ignores_capture` fail at `assertRaises(UpmsError)` around the start of a job. The older X25 test passes under the first.

**3. BK-10 (i)** (`test_increment16c5_db.SetAsideThenRepair.test_BK10_i_a_refused_reissue_writes_nothing_and_repaired_originals_are_served_and_redactable`). The refusal leaves the raw log and a digest of every table unchanged. After setting aside and repairing, the originals are served and a new redaction commits. The command line's wording is already covered by `test_increment16c5_round2.SetAsideWarning`.
- `s1_bk10_disposition_before_refusal` fails at the comparison of table digests; `s1_bk10_refusal_stored` fails at `assertRaises`.

**4. ENC-1** (`test_increment16c8d_db`).
- (g), `KeyCopies.test_ENC_1_g_every_key_version_and_lasting_copy_is_in_the_inventory_and_the_reverse`: every key version, wrapped copy and archive copy, compared in both directions. Mutants `s1_enc1_retired_key_archive_unlisted` (copy comparison) and `s1_enc1_retired_key_destroyed_early` (retired set against archived set).
- (g), `KeyCopies.test_ENC_1_g_every_cached_copy_is_listed_by_the_inventory`: fails, see F-S1-01.
- (i), `KeyShutdown.test_ENC_1_i_repeated_use_denied_and_allowed_refresh_then_shutdown_leaves_nothing_cached`. Mutants `s1_enc1_shutdown_cache_reopens` (`assertRaises` during the shutdown), `s1_enc1_shutdown_keeps_keys` (empty cache afterwards), `s1_enc1_denied_refresh_keeps_key` (key absent after a denied refresh).
- Missing: (h) and the barrier part of (i), left out as ordered (SC-16C7-01); copies in the replica and physical backups (only the Unix-socket tests `test_increment16c8f_db.ReplicaArchiveKeys` reach them); worker caches at the shutdown (`WorkerCustodyProcesses`, Unix sockets).

**5. V-16** (`test_replica.WalArchiveInterval`, two tests, up to about four minutes of real time). The case asks "WAL gaps ≤ 60 s". The tests commit steadily on a cluster with the settings the product demands and the product's own archive command, and read the time of each archived file: three gaps in normal running, and one gap across a clean restart.
- Both fail on the unchanged product (F-S1-02, F-S1-03).
- `s1_v16_every_other_segment_is_dropped`: the second gap fails at `assertIsNotNone` ("no segment in the 90 s after the last one"), which the unchanged product passes in that test.
- The tests can pass: in a throwaway copy with a 50 s timeout and a checkpoint after the restart, both passed.
- Missing: this is a test cluster, not one started by upmsd; and it is not the eight-day case.

**6. X3** (`test_increment16c8a_db.CrashStorage.test_X3_a_killed_daemon_leaves_the_embedding_attempt_uncertain_and_the_retry_is_its_own`). upmsd is killed at `processing.after_input_before_outcome` and started again. The first attempt stays `uncertain` with no completion, also after the retry; the retry has its own identity, manifest and outcome, and its part is published.
- `s1_x3_restart_completes_dead_attempt` fails at the first attempt's unchanged row after the restart; `s1_x3_retry_reuses_first_manifest` fails at `assertNotEqual(own_manifest, manifest)`. Both in the stand-in.
- The case's second named mutant, a retry reusing the attempt's *identity*, was not built.

**7. X10** (`test_increment16c6c_db.VoidAfterProcessDeath`, two tests). upmsd is killed after a correction's entry is appended and before its commit.
- `test_X10_lost_grant_and_deleted_target_are_voided_after_the_daemon_died`: the grant is narrowed, or the target deleted, while upmsd is down. After the start the durable decision is `void` with `forbidden` or `not_found_or_unauthorized`; the same request again returns the stored refusal and adds no log entry; a restore from an earlier archive plus the surviving log applies neither. The narrowing and the deletion are written by SQL, because no daemon is there to do them.
- `test_X10_an_unsupported_schema_found_after_the_death_stops_the_start_and_nothing_is_applied`: the start is refused with `schema_unsupported` (D4 §5.4), and the log and the canonical rows do not change.
- `s1_x10_restart_decides_without_rights` fails at `decision["kind"] == "void"`; `s1_x10_unknown_schema_is_served` fails at the wait for `startup_refused code=schema_unsupported`; the existing `c16c6c_r3_x10_apply_void_correction` fails at the restored record count. All in the stand-in.
- Left out: a durable `schema_unsupported` void after a process death, see F-S1-04.

## Findings

**F-S1-01. The key inventory lists no cached copy (possible Serious Challenge, D4).** D4 §5.2 and §15 and ENC-1 (g) say that the inventory lists every recoverable copy, caches included. `keys.inventory_copies` lists none: the entry was removed in 16c-6c, and reading I-65 in `tests/README.md` now says that the inventory reports persistent copies. The docstring of `keys.py` still claims the cache is listed. Smallest repair: list a `cache` copy while upmsd holds the key; or the owner amends the three texts. The test stays red.

**F-S1-02. In normal running the gap is just over 60 s (possible Serious Challenge, D4 and evidence).** The test measured six gaps on the unchanged product, in two runs, and one under the mutant before it drops anything: all were 60.08 to 60.12 s; the separate probe found 59.92 to 60.49 s. PostgreSQL acts only after 60 whole seconds, and the copy takes time on top. So the fixed `archive_timeout = 60 s` (D4 §14.3) and "WAL gaps ≤ 60 s" (V-16) cannot both hold. Smallest repair: choose a shorter timeout, in D4, the profile and the check in `replica_backup._tick`; or let V-16 state a small allowance.

**F-S1-03. After a database start the first segment can take 300 s.** The probe measured 300.3 s from the first commit to its archive, twice, on a fresh cluster under steady commits. After a clean restart the test found no segment within 90 s. My reading of the cause: PostgreSQL's checkpointer sleeps its full `checkpoint_timeout` (300 s) after a start and looks at `archive_timeout` only when it wakes. This fits the measurements; I did not trace it in PostgreSQL. In that time the archive can lack up to five minutes of commits, against the stated 60 s; that is still inside the 15 minutes of canonical RPO in D4 §14.3. Smallest repair: request a checkpoint after each start of the database in replica mode. I tried this only together with the 50 s timeout.

**F-S1-04. X10's schema cut has no ratified ending after a process death (possible Serious Challenge).** X10 asks for a durable `void` with `schema_unsupported`. After a death, D4 §5.4 refuses the start, so nothing can decide the entry. What decides it later depends on migration rules that are not ratified. In a throwaway probe I removed the unknown version again: the next start committed the entry. The in-process test `test_X10_schema_grant_and_target_rechecked_after_durable_append` still covers the void without a death.

I have no other material finding.

## Test runs

All on the final code of the module, in the sandbox, with PostgreSQL over TCP.

| Module | Tests | Failures | Errors | Skipped |
| --- | --- | --- | --- | --- |
| `test_increment16c5_db` | 22 | 0 | 0 | 3 |
| `test_increment16c6c_db` | 85 | 0 | 2 | 23 |
| `test_increment16c8a_db` | 34 | 0 | 1 | 5 |
| `test_increment16c8c_db` | 25 | 0 | 0 | 0 |
| `test_increment16c8d_db` | 13 | 3 (one test, three key kinds: F-S1-01) | 0 | 0 |
| `test_replica` | 64 | 4 (two tests: F-S1-02 three gaps, F-S1-03) | 0 | 33 |

- The three errors are older tests that open a Unix socket and are refused (`RoundTwoMirror`, two; `RetiredNamesMirror`, one). They fail the same way with the original test files.
- The skipped tests did not run, among them my three process tests (`VoidAfterProcessDeath`, two; the X3 test in `CrashStorage`).
- Stand-in copy: `VoidAfterProcessDeath` and `CrashStorage`, 4 tests, all pass.
- Mutants: 16 new ones. Each fails at the assertion named above; five of the X3 and X10 runs, including the existing mutant, were in the stand-in. Anchor check: 2145 definitions, 0 invalid.
- The full suite was not run.
- One slip: I called `review_mutants.py --help`, which has no such option and began its control run of the whole suite. I stopped it after about two minutes, checked that `src` was unchanged, and removed the temporary files it left. No result from it is used.

## Choices I made (proposed, not accepted)

- V-16 is judged strictly at 60 s, as written, from the times of the archived files. The probe ran before the test was written; the limit comes from the case, not from the probe.
- V-16's test gives up after 90 s. It affects only how long a failing run takes.
- X10's cuts use a `correct` request, as the existing X10 tests do, and a `per_session` binding, so that the same session can ask again after the restart.
- One sentence in `tests/README.md` now says that the gap is measured.

## Required statements

- **Findings:** the four above. No agent was started.
- **Realized results:** the work produced test results and WAL timings only, no scientific results. Examined: the seven items' cases and the modules in the table. Not examined: the rest of the suite, the real Unix-socket paths, the real eight-day backup cycle, and other cases of the ledger. These runs are not offered as gate evidence. Materiality basis: a case text not met by the product.
- **Variants:** no product variant was selected. Several new tests were corrected after first runs: T148 (normalizing tokens, a new task per world, caps, a fixed time), X25 (cleanup), BK-10 (fixture and helper use), ENC-1 (g) (one workload removed), X10 (the role that writes the schema row; one assertion split in two). At least eight corrections; the exact number of early T148 drafts was not kept. The criterion was always the case text; no expected value came from product output. One X10 mutant was replaced because it survived: the authorization is checked twice. The WAL probe ran in two forms, with and without an early checkpoint; both are reported.
- **Accepted D1/D2 authority:** no judgment here relies on D1 or D2 directly. I searched the open list, the audits and ledger r11 for recorded tensions and found SC-16C7-01 (ENC-1), which I left alone as told. I did not search other branches or records outside the working copy.

## Changed files, SHA-256

| File | Before | After |
| --- | --- | --- |
| `tests/README.md` | `b86d52e4bf27a68ad70819ed5999a33de826e865ec78037e7fd7d818fab0ffd1` | `72475577a1e21993b449cb987a112829302367ce10f1f54c7cb92c44db740b07` |
| `tests/review_mutants.py` | `fc1b5ea97769bfd142f0bf021ad83989c06d31d9fd3327fc5e1c72ac88fc545b` | `a418f67d6b0df1cc40c1306b7358091b4403265f11364d2cc72a158206a5a4d0` |
| `tests/test_increment16c5_db.py` | `202b7d5f1fd55420cf1dd57ef1a2f782e0c05ee331624c568338fe242db36e70` | `126d4dbb829d1b2a53fa02c542bc8bcabaedad2a16ade5f014630a7c50ab0b53` |
| `tests/test_increment16c6c_db.py` | `8bb027c1ce02a88b97b4b6c26a93afe4263c9cc3cf0d6c62fc430c7e3b38ed4c` | `043bf0886a11ffc42baf161ac75c7c4c1ea9c0bb5ad2a564180888438db9ac24` |
| `tests/test_increment16c8a_db.py` | `22680addb39ac7c2929c5b91e464ca1970ce1720d049b3f262fbdbfe307f12ea` | `940c32bd19cde367fddedcabf4d49572a707ce541449a2b1373a69ddf6a4b585` |
| `tests/test_increment16c8c_db.py` | `24e07fc837d253354c944b8472f51858c2ffebce373637126f549e0c8831dcb6` | `b798ac91641fcbb5db597e4c7f798a2e63a772fdf6bca6806bb5d9d223015005` |
| `tests/test_increment16c8d_db.py` | `ccce21facae3b7b11c771491dd06018f9430bba029381672a4570463d3e12208` | `e8deda704932fd51eb9b92879025bcb7d1f4aeab5540e6b70cbaec73ca237300` |
| `tests/test_replica.py` | `64c59d512b16de2bfa25188f860f0c38971c77b7bec4b361a9d732034f4855a0` | `44629f978a1c55d66dc85cd3cda4e09bd35ec0186133700bcaede88c43cf551c` |
