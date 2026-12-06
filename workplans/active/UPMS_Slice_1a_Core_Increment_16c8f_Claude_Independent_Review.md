# UPMS Slice 1a-core increment 16c-8f: Claude independent review

**Reviewer:** Claude (Opus 5.5, Anthropic family), independent of the author Sol (GPT-6.2, OpenAI family). Governing protocol SSDP 7.2.1 (no task or workplan assigns another `protocol_version`). This is a reading review. Socket tests could not run in this reviewer's sandbox. The integrator is running them outside it (`.dev/runs/m8f/`). When this review was written, `tests.test_increment16c8e_db` showed "Ran 8 tests in 119.045s OK". The `tests.test_increment16c8f_db` run was still in progress, so it is not evidence here.

**Verdict: NO-PASS.** The tests are well built, the mutant anchors are valid, and the logs bind to the commit. However, Sol marks the BK-7 SIGTERM branch closed, and no test reaches its protected outcome: abandoning a transfer that is still stalled (F-16C8F-01). Three more closures or repairs claim more than they witness (F-16C8F-02 to -05). The fixes are new tests or corrected dispositions. No product change is indicated.

## Inputs (SHA-256)

| Input | SHA-256 |
| --- | --- |
| Candidate commit `337bd83` (parent `25cb122`); `git diff 25cb122 337bd83` | `75771bc8854f129676663290e4ed964357e90095f81502211090fa74c643c6cc` (diff text) |
| `tests/test_increment16c8f_db.py` @337bd83 | `87022ed879d6c9ca8d6f486151ce3550f646991debc7b755076ee997d450af8e` |
| `tests/test_increment16c8e_db.py` @337bd83 | `f289c5e16cae65f60006a72635929d696bbe660d477d9036c863ce45628f6d6c` |
| `tests/review_mutants.py` @337bd83 | `55f8c23584f3f93c82cf6b5581a1da26e43a8c3f50a52f916f0b63a43fc5ffa3` |
| `tests/key_cache_build.py` @337bd83 | `251fb23dc3b47d0ea5588a7be57c66de4376b175304d51d0f2d2cbd60a6e74e7` |
| `tests/test_restore_assembly.py` @337bd83 | `2d2dc62c574066d656578c23b783c4810af67cff8d9536d60b1256780b75bec4` |
| `tests/test_archive_ops.py` @337bd83 | `114e3ffe78f727a13716bd6b5b1e9be94f7534bb295d0726d7212f0f504e8f64` |
| `tests/test_increment16c8b_db.py` @337bd83 | `68b26e5c644c0d8982564afc5d4d1893786acbbeb99b5f55d14ce5d6a3982cf7` |
| `src/upms/archive_ops.py` @337bd83 | `c76f77811ada9ca1536daadc545c93a4e33fdc13485e3fee05e1113ffa370237` |
| `src/upms/config.py` @337bd83 | `cb45d15e721c1c8f8c79b4c7b0706fadb1353567b305827df6800cdcbc467fb0` |
| `src/upms/restore_command.py` @337bd83 | `a7f0089b9965a15bd53e5173d6c6ee3314f2ad273187f310e9b9238e028fd0a2` |
| `src/upms/authz.py` @337bd83 | `96f674db8ff595630661dc0cb4a6b9f91a667af7b3db420bd902c1dc298e70ef` |
| `src/upms/e2.py` / `src/upms/eq.py` @337bd83 | `c5ed13f5cd40747714f758d6e9a8ebfa0f1c951febbc78cceec7ea067db7a781` / `661ea8c9744752d178b0acbd11bc1e53cd5dfa1cbf0e78ed2e3dcbaae9041880` |
| `src/upms/process.py` @337bd83 | `45e7c2dbdb6e0ab0e8f5b850f005924799a7aa1b2a0913f1067cc764ed80b7d0` |
| D4 `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| Evidence `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md` | `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |
| Workplan `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| Brief `.dev/runs/s16c8f/brief.md` | `173fd912145b94c978d44f5005be9e026a5ccf5c92042bcfa288f4083c2a8d80` |
| Report `.dev/runs/s16c8f/report.md` | `5439e05ee2bfce161a09109488cb86889e1f44d623ab29c67b7c7c612a7f1a7c` |
| Report `.dev/wt8f/.dev/wip/s8f/REPORT.md` | `191edc332e4ccd597e30a0886f2bf8f185b3046f8e733d37907f0c1a92d52096` |
| `.dev/wt8f/.dev/wip/s8f/mutants.py` / `run.sh` | `3080a13d45d9a36a153066c030fbe4b4de7ef4368070775a18745a01a174d3d0` / `ad5769833fb5e4c8a4a0d46802a4ad3664b2c55eaa17f513d8f3b927796b67be` |
| `controls-1.log` / `final-mutants.log` / `socket-mutants.log` | `a01ae6a2e6c69172e5ac689737661ee68aa630a0de2274ea26c926d84c60f3ea` / `6c55c34620de16f57c9f26c276fba1b6d6691e07f8cf3173c39c0dac94ad0ec1` / `28731168584d71dd8b38fa12d2ce872c55d1f9d4e7df058a7a8b2660505843e2` |
| 16c-8e report `.dev/wt8e/.dev/wip/c8e/REPORT.md` | `12f725c9cf5a0a3e7e90ceb0efe1c3cc70710866a16f8f03c9982251c6932ae3` |
| Integrator log `.dev/runs/m8f/tests.test_increment16c8e_db.log` | `6161c46011276bda6fb7d996bf9ce365c258b11c845ee41e082e4ffb91fa493b` |
| Earlier review `.dev/wip/i16c/review8b/..._16c8b_Claude_Independent_Review_3.md` | `c5d3fedab0f1c6aed8a7c719a68356d31f1649a27cd1bf65c2210d629b52a7de` |

**Log binding.** The file digests that `controls-1.log` and `final-mutants.log` print for the three changed test files and for `key_cache_build.py`, `archive_ops.py`, `deletion.py` and `worker.py` equal the blobs at `337bd83`. The logs therefore bind the committed tree. The `.dev/rev8f` copy holds the same test files (by hash). Its anchor check found 15 definitions, 0 invalid, each anchor occurring exactly once.

## Findings

### F-16C8F-01 (High): BK-7 "closed", but the stalled transfer is never abandoned

- **Location:** `tests/test_increment16c8f_db.py` 583–674 (`_start_remote_stall`, `test_BK7_...`); product `src/upms/archive_ops.py` 376–421; mutant `c16c8f_bk7_shutdown_budget_240`.
- **Evidence.** `orderly_shutdown` bounds the wait with `finished.wait(max(0, deadline - monotonic()))` (line 415), which is a real-time `Event.wait` of about 120 s. When that wait expires with the archive still running, it calls `transfer.abort()` and `_record_timeout`. The fixture's injected clock affects only `archive_ops.monotonic()` reads. The test writes `!`, which sets `advanced = 121` and then **releases the held `put` to the real transfer**. The upload completes. The next `check()` raises `Cancelled`, `final_archive` sets `missed` and `finished`, and the main thread wakes long before its real-time timeout. So `shutdown_timeout` is recorded on the post-transfer path. The transfer was never abandoned, because it completed. The path BK-7 protects ("abandoned at 120 s ... and shutdown completes") is not reached: an F-REMOTE transfer that is *still* stalled when the bound expires, with `transfer.abort()` ending the worker. The earlier unit test `test_archive_ops.py:724` has the same shape. By reading, mutants that replace line 415 with `finished.wait()` or delete the post-wait `transfer.abort()` would survive both tests. I did not run them, because they need sockets. The only BK-7 mutant changes the constant.
- **Repair.** Add a branch whose `put` never returns before the bound (real time, marked slow, or a product-read wait that the fixture can drive). Assert that shutdown completes, the backup-worker process is gone, the copy is `failed/shutdown_timeout`, and captures during the stall are acknowledged. Add the two mutants above. Until then, record BK-7's SIGTERM branch as open.

### F-16C8F-02 (Medium): BK-2's "ten-minute injected stall" uses a time no product decision reads

- **Location:** `test_increment16c8f_db.py` 676–714; `archive_ops.py` 101–103 and 137–146.
- **Evidence.** In a manual `backup_run`, `self.deadline` is `None`, so `check()` never consults `monotonic()`. `backup.py` does not import `archive_ops.monotonic`. Each `t` byte increments a fixture counter that is printed as `fixture elapsed=600`. Nothing in the product reads it. The run is 600 back-to-back captures during an upload held for their real duration (seconds to about a minute), not ten minutes and not 1 event/s. This is acceptable as a "held upload with 600 captures" witness, and it is stronger on capture load. It does not exercise any time-dependent effect of a 10-minute hold: key-cache deadlines during the build, snapshot or pin hold, transfer or socket timeouts. Sol's report says the "injected elapsed times exercise product scheduling and admission". For BK-2 that is not true.
- **Repair.** Relabel BK-2 as "held upload, 600 captures acknowledged (local ceiling 2 s, proposed)". Either run a real-time 10-minute branch at integration, or name the product clocks a 10-minute hold could reach and drive those. Correct the report sentence.

### F-16C8F-03 (Medium): BK-11(d)'s "launch environment" witness is fixed by the fixture

- **Location:** `tests/test_increment16c8e_db.py` 281–284 and 324–333; `test_restore_assembly.py` 357–358; `src/upms/process.py` (`prctl(PR_SET_DUMPABLE, 0)`).
- **Evidence.** `child_env()` returns `{**os.environ, PYTHONPATH, UPMS_TEST_SIZER, PYTHONDONTWRITEBYTECODE}`. The test runner computes it, and nothing the product does can change it. The assertion therefore checks the runner's environment, and it would pass if `upmsd` placed the server key or new secrets in its own environment or in the environment of any child it spawns (worker, backup worker, rclone, `pg_*`). BK-11 requires scanning "the process environment" for those bytes. The repaired line's mutant (`c16c8e_resumed_renames_skip_services`) is killed by the pending-file assertion, not by this scan. `test_increment16c8b_db.py:2778` has the same proxy. Sol's REPORT does say "Runtime changes inside the protected daemon's environment remain beyond that observation", but the row is labelled "Repaired".
- **Repair.** Record the environment scan as an open limit. A real witness could be PATH shims that record the exec environment of every child the daemon spawns, a test-build probe that reports a digest scan of `os.environ` inside `upmsd`, or a `/proc/<pid>/environ` read with `CAP_SYS_PTRACE` at integration. Add a mutant that places a secret in the daemon's or a child's environment.

### F-16C8F-04 (Medium): The BK-3(viii) repair checks the archive-alone branch, not (viii)

- **Location:** `tests/test_increment16c8e_db.py` 122–169; `src/upms/config.py` 68–69; `restore_command.py` 745.
- **Evidence.** `local_log_path(data_dir)` is `<data_dir>/log/local.log`. Line 141 (`shutil.rmtree(data)`, commented "archive alone") deletes the copied log before the restore that becomes `restore_unproven`. The acknowledgment, the search coverage line and Sol's new `expand` check therefore witness the generic archive-alone unproven branch. The (viii)-specific witness is only the earlier refusal (`restore_incomplete ... live_instance_unreadable`), which is what `c16c8e_log_only_dir_taken_as_machine_loss` kills. Evidence 1.79 BK-3 states (viii)'s outcome as *unproven*, "rejected on provenance alone, since its head passes the numerical check". Through the command, the product refuses instead. The 16c-8e builder recorded this as proposed reading (1), and it is not accepted. The `expand` repair itself is sound for "the archived record survived". However, `assertIn("coverage", ...)` does not check that the history read *names* the restore (`rid` or the interval), which BK-3 requires. The dropped search assertion on `kept` also leaves "E0 serves" unasserted at the search level.
- **Repair.** Route the refusal-versus-unproven question to the D4/evidence owner with both texts. Assert that the `expand` coverage names `rid` and the interval. State in the row that the post-acknowledgment checks belong to the archive-alone branch.

### F-16C8F-05 (Medium): T04 "closed" with no serving check on the pre-redaction restore

- **Location:** `test_increment16c8f_db.py` 440–492.
- **Evidence.** After restoring the pre-redaction cut `source`, the test checks only canonical tombstones (2 rows) and `missing_references`. It runs no `expand` or `search` and no A rebuild on that instance, whose loaded archive physically holds the original payload and the derived rendering. It then restores the *post*-redaction `replacement_cut` and runs every serving and A-rebuild check there. The T04 hazard "removed spans and old derived forms never return" after "restore an old backup" is witnessed at the serving and A level only for the newer cut. The tombstone count is a real owner, and the mutant is killed on it.
- **Repair.** On the first restored instance, drive purge and run the worker. Assert that A publishes nothing from `original` or `derived`, that `expand` refuses both, and that search does not return them. Then keep the second restore as the replacement-bytes witness.

### F-16C8F-06 (Low): Q4-1(c) withdrawal is a canonical row the product cannot write

- **Location:** `test_increment16c8f_db.py` 83–87.
- **Evidence.** The fixture inserts `session_grant` revision 1 directly into the database, using the session's own `commit_position` (which predates the pending entry), with no log entry, fence or outbox. `authz.grant_selection` takes the latest `revision_no` regardless of position, so the void outcome is a real recheck. The positive control and `c16c8f_q41_barrier_skips_current_grant` show causation. The state cannot be reached through the product, because logged operations serialize behind the pending entry. Sol discloses this as a proposed reading.
- **Repair.** Keep it as a proposed reading and record the limit. If any realizable withdrawal path exists (session end, or a non-logged revocation), add it. Otherwise ask the owner whether Q4-1(c)'s "withdrawn meanwhile" can occur at all.

### F-16C8F-07 (Low): Q4-2's precondition is not established

- **Location:** `test_increment16c8f_db.py` 505–574.
- **Evidence.** The purge was not completed and X's key was not destroyed in the live instance before cloning. No later archives were built or rotated. The unwrap uses the clone's copied KMS. The post-load inventory row comes from the archive by construction, and the pre-serve purge (killed mutant) is real. However, the test does not show that the oldest archive was the *only* holder of X's key. "Closed for the separate-copy restore" is accurate only with that scope.
- **Repair.** Complete the purge, assert that X's key is absent from live and later archives, then restore the oldest archive in the clone.

### F-16C8F-08 (Low): Mutant logs do not show which assertion failed; one mutant kills on schema, not on key bytes

- **Location:** `.dev/wip/s8f/mutants.py`; `c16c8f_enc1_worker_probe_exposes_key`; test 256–282; `tests/key_cache_build.py`.
- **Evidence.** The runner prints only "assertion-killed": a FAIL in the intended test method with no ERROR. It does not show the failing assertion, so "killed on its intended assertion" is inferred, not shown. I traced each of the 15 by reading. Thirteen fail on the assertion their claim names. `c16c8e_log_only_dir_taken_as_machine_loss` fails on the refusal (see F-04). `c16c8f_enc1_worker_probe_exposes_key` adds a field, so the schema check (`set(item) == {...}`) fails before the key-byte scan. The byte scan is therefore not mutation-witnessed. For ENC-1(l), the probe in `tests/key_cache_build.py` itself derives `kind`, `key_id` and `version` from SQL, so "metadata only" holds by construction of test code. The product-side witness is lease lifetime: empty after the stage.
- **Repair.** Print the failing assertion message, or the line, per mutant. Add a mutant that keeps the schema and puts key bytes into an existing field's value.

### F-16C8F-09 (Low): X31(d) is open in 16c, not "owed", and nothing runnable was left

- **Evidence.** Workplan §4.1 sends only owner-adopted values (to 18) and W-27/N-27 (to 20) past 16. A second OS UID is neither. Sol's "owed to 16c integration" correctly keeps it in 16c, and the brief allowed "owed with the reason". However, no skip-gated test exists for the integrator to run on a host with a usable second UID.
- **Repair.** Label it open in 16c. Add a test gated on a second usable UID that asserts the peer-UID refusal and its trace point before authentication.

### F-16C8F-10 (Low): BK-7 privacy scans omit the data directory and local archives

- **Evidence.** The row asks for "the data directory, every archive, every export and every log". The test scans the export, daemon diagnostics, the local log and the top level of the remote target. The marker is a comment in `rclone.conf`, which stands in for the token. That is acceptable as a stand-in.
- **Repair.** Scan the data directory and any local archive staging recursively.

## Row-by-row judgment (question 2)

| Row | Sol | This review |
| --- | --- | --- |
| 8e BK-11(d) repair | Repaired | Rename-completion witness real. Environment scan is a proxy (F-03). |
| 8e BK-3(viii) repair | Repaired | `expand` sound. Post-acknowledgment checks are archive-alone; (viii) outcome via command is refusal, owner question (F-04). |
| Q4-1(c) withdrawal and commit-once | Closed | Real start-up owner, causal mutants. Fixture-injected state (F-06). |
| Q4-1 multipart restart | Closed | Real. Part sizes shrunk in the child (disclosed). Tally mutant targets "one barrier covers every unit". |
| ENC-1 (g), (i), (l) | Partial | Agree partial. (i) uses a clock the worker reads (honest). (l) caveats in F-08. |
| X31(v) | Closed | Real. Agree. |
| X31(d) | Owed | Open in 16c (F-09). |
| T04 | Closed | Partial (F-05). |
| Q4-2 | Closed (separate copy) | Scoped closure. Precondition unestablished (F-07). |
| BK-7 | Closed | **Not closed** (F-01, F-10). |
| BK-2 stall | Closed | Held-upload capture witness only. Injected time not read (F-02). |
| BK-11 C1 (a), (c), (e) | Closed | Real staged-cluster checkpoint. Agree. |
| BK-3(v) | Closed | Real command and replica endpoint. Agree (local truncation injected at the guard, disclosed). |
| BK-1 | Open | Honest. |

**Injected seconds (question 2).** ENC-1(i) is honest: the worker's watchdog reads the injected clock. BK-7 is honest about the clock it reads, but it reaches only the post-transfer check (F-01). BK-2 is nominal (F-02). There is no real waiting anywhere.

## Question 5: ENC-1(h) reconciled

The texts are: D4 §9.2 E2 holds "Declared index terms and referents, coordination keys, restriction tags, rule-extracted identifiers, each with extractor version and span". §9.6 says "coordination-key identifiers are stored as keyed hashes". §10.3 step 10 says coordination records "are matched on their text in the canonical tables ... Structural atoms do not reach them". §9.1 item 4, extractor v1, lists paths, URLs, issue references, dates, quantities and code identifiers. §5's `declaration.kind` is `referent`, `index_term` or `none`. The earlier Claude reviewer's point (16c-8b review 3) is correct but incomplete. §9.2 and §9.6 do not say coordination keys come from the rule extractor, so the extractor's silence does not dispose of them. However, no D4 rule creates a coordination-key E2 entry from any source: not the extractor, not the declaration kinds. The one natural source, coordination records, is placed out of structural reach by §10.3 step 10. The code agrees: `eq.KINDS` admits a `key` atom, and nothing indexes one. So this is not a strict contradiction, because §10.3 does not forbid key entries on other spans. It is a D4 under-specification that makes ENC-1(h)'s key branch vacuous: an empty match equals an empty reference. Sol is right to route it to the owner. The question to ask is: "should D4 define which spans carry a coordination-key E2 entry, or should evidence ENC-1(h) drop the key?" It is low-materiality and does not block 16c-8f.

## Dispositions (question 4)

BK-1 open is honest. The ENC-1 remainder (all-version and all-copy enumeration, repeated refresh and barrier sequence across workers) is honestly partial. X31(d), see F-09. The BK-3 nonlocal-endpoint owner question is carried correctly.

## Null envelope and limits

- **Examined:** the full diff, all 15 mutant definitions against their anchors and tests, Sol's logs (headers, hashes, results), and the product paths each test claims (deletion recheck, grant selection, archive shutdown, manual run, worker watchdog, restore command, config paths, E2 kinds).
- **Executed:** the anchor check in `.dev/rev8f` only.
- **Not examined:** execution of any socket test or mutant, the integrator's 8f run (in progress), the 16c-8d branch, and the rest of the suite.
- **Unexecuted reasoning:** the survival of the F-01 mutants and the assertion traces in F-08.
