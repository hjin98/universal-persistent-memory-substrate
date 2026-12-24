# UPMS increment 16c: closure tests, part 1 · repairs after the review

- Date: 24 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Answers `UPMS_Increment_16c_Closure_Tests_1_Sol_Review_2026-12-24.md` (F-S1R-01 to -07). Method: SSDP 7.2.1.
- Case texts: evidence 1.89 and D4 0.85 with Amendments 1 to 4. V-16 is not part of this report; it has its own.
- Only tests and the mutant list changed. `src` and `tools` are identical to commit 940e88f.

## Result in short

All seven findings are true, and all are repaired within the limits named below. No product change. One test is red on purpose: the cached copies of ENC-1 (g), finding F-S1-01.

| Finding | State |
| --- | --- |
| F-S1R-01 X10 | Repaired for the grant and target cuts. The schema cut stays open |
| F-S1R-02 ENC-1 (g) | Repaired. The cache test stays red until the product lists cached copies |
| F-S1R-03 ENC-1 (i) | Repaired |
| F-S1R-04 T148/T167 | Repaired, with the identifier controls of Amendment 4 point 9 |
| F-S1R-05 X25 | Repaired. The reserve witnesses are left |
| F-S1R-06 BK-10 (i) | Repaired, with the real prompt before the answer |
| F-S1R-07 X3 | Mutant added |

**The stand-in.** This sandbox refuses Unix sockets. X3, X10 and the D4 5.4 test ran in a throwaway copy where loopback TCP replaces the sockets and a file supplies the peer's process number. The upmsd processes, their kill with signal 9 and their restart are real. **The repaired versions of these three tests have not run with real sockets.**

## Per finding

**F-S1R-01, X10** (`test_increment16c6c_db.VoidAfterProcessDeath`).
- Before the retry the test now takes the narrowed grant, or the deletion mark, back. A fresh validation would then allow the request. The retry must still return the stored refusal: same result identity, same log head, nothing applied. As a control, the same correction under a new request identity is allowed.
- Mutant `s1_x10_retry_validates_afresh` fails at `recorded().head == log.head` in both cuts (18 against 16, 28 against 26).
- The schema test is now `test_D4_5_4_a_start_that_finds_an_unknown_schema_version_is_refused_and_writes_nothing`. Name, docstring and mutant (`s1_d4_5_4_unknown_schema_is_served`) credit D4 5.4 only. What becomes of the pending entry stays open for the migration contract (F-S1-04).

**F-S1R-02, ENC-1 (g)** (`test_increment16c8d_db.KeyCopies`).
- The test of the lasting copies leaves `cache` entries out. Each wrapped form, in the store and in the archive, must unwrap to the very key the daemon worked with, not to one of the same length. Mutant `s1_enc1_stored_form_holds_another_key` (another valid 32-byte key) fails at "a stored copy holds another key".
- The red test is on its own: `test_ENC_1_g_the_inventory_lists_exactly_the_cached_copies_that_exist`. It compares the cache with the inventory in both directions in three states: after the workload, after a scope's keys are dropped, and after 60 s, when nothing may be listed. It fails in the first two.
- To check that the test can turn green for the right reason, I tried two throwaway product repairs. One that lists what is held passes. One that never removes an entry fails in all three states.
- For the repair: the test calls `keys.inventory_copies(conn, tenant, key, version, kms)` and reads `kind` and `identity`. If the repaired function needs the cache as an argument, that one call in `listed()` has to follow.

**F-S1R-03, ENC-1 (i)** (`KeyShutdown`). At the moment of the shutdown the cache must hold the segment and hub keys, and the segment cache the decrypted body. Mutant `s1_enc1_shutdown_keeps_bodies` fails at `segments(jobs.segment_cache) == []`.

**F-S1R-04, T148/T167** (`test_increment16c8a_db.DeliveryAndCoverage` and `WithheldKeys`).
- No size or balance is ignored any more. Each is compared with what the reader can compute: `envelope_ref` and content plus structure with a count of the received bytes, `task_remaining` with the allowance less what earlier answers cost.
- Sealed tokens are compared by what they say (kind, scopes, watermark position). Their length must be the length of D4 5.1's five fields.
- The offer is followed in every hidden world and gives what it gives in the clean world.
- The elapsed time of all matched answers is recorded as the residual. One run on this machine: complete 107, 116 and 121 ms (none, one and three hidden records), stopped 77, 81 and 80 ms. This is one sample each and no claim about timing.
- Amendment 4 point 9: `..._the_identifier_of_a_hidden_key_answers_like_that_of_no_key`, and `..._a_readable_record_with_a_withheld_key_is_only_counted`, which includes the resolver with an absent key. "Absent" is made by giving the key another identity in the database, so the population stays the same.
- New mutants: `s1_t148_balance_differs_when_stopped` and `s1_t148_structure_size_differs_when_stopped` fail in `assert_sizes`; `s1_t148_hidden_key_is_announced` at the comparison of the two worlds; `s1_t148_absence_over_withheld_keys` at `absence is None`.

**F-S1R-05, X25** (`test_increment16c8c_db.QueueCases`).
- Indexing and embedding now ask on separate connections. Mutant `s1_x25_only_embedding_ignores_capture` fails at `assertRaises` for tier A alone.
- A new test runs the worker's own lane while a real capture is held. Everything it asks for is refused; after the release every indexing job starts before the first embedding. Mutant `s1_x25_worker_reverses_the_queue` fails at the comparison of the order of starts.

**F-S1R-06, BK-10 (i)** (`test_increment16c5_db.SetAsideThenRepair`).
- The released text and the stored bytes are compared exactly, for both originals and for what the redaction leaves. Mutant `s1_bk10_redaction_leaves_a_byte` fails there.
- Both entries are set aside through the owner's own command function. The offer and the warning are on the terminal before the question, and nothing is decided before the answer. Mutant `s1_bk10_no_warning_for_a_redaction` fails at the wording. The terminal, the daemon's re-authentication and the socket are stood in for.

**F-S1R-07, X3** (`test_increment16c8a_db.CrashStorage`). `s1_x3_retry_reuses_first_identity` is in the mutant list. It fails where the old attempt's row must be unchanged. The test itself did not change.

## Still not covered

- X10: the fate of the pending entry when the schema is unknown.
- ENC-1 (g): cached copies in a real worker process; copies in the replica and in physical backups. ENC-1 (h) and the barrier part of (i).
- T148/T167: only the coordination route is cut; case B runs with similarity search off. The key controls do not cut resources.
- X25: the disk reserve that watches the host volume only, all three operations stopping at the reserve, and records kept under the reserve.
- BK-10 (i): the prompt over the real socket.
- X3: exact membership of the manifest, and other crash points of the embedding.

## Findings

- **F-S1-01 stands** (cached key copies are not in the inventory).
- **Observation, not a failure:** the older form of the sealed tokens (`v1.`) holds the log position as decimal text. Its length therefore grows by up to two characters when the position gains a digit, and hidden events count towards the position. No text of T148/T167 names token lengths. The owner of D4 5.1 may want to know.
- **SERIOUS CHALLENGE stands:** X10's schema ending (F-S1-04), for the owner of D4 and the evidence specification.
- My tools and scripts gave no other material finding. No agents were used.

## Runs

`nice -n 19`, at most six test processes. Every changed module ran completely on the final code.

| Run | Result |
| --- | --- |
| `test_increment16c5_db` | 22 tests, passed, 3 skipped |
| `test_increment16c6c_db` | 85 tests, 23 skipped, 2 errors: `RoundTwoMirror`, needs a Unix socket |
| `test_increment16c8a_db` | 36 tests, 5 skipped, 1 error: `RetiredNamesMirror`, needs a Unix socket |
| `test_increment16c8c_db` | 26 tests, passed |
| `test_increment16c8d_db` | 13 tests; only the red cache test fails, in two states |
| Stand-in: `VoidAfterProcessDeath`, `CrashStorage` | 4 tests, passed |
| T148/T167 classes, five times side by side | 5 of 5 passed |
| Mutants: 27 closure mutants (all but V-16's) and `c16c6c_r3_x10_apply_void_correction` | All 28 fail, each at the assertion named in this or the first report |
| `review_mutants.py --check-anchors` | 2157 definitions, 0 invalid |

## Statements

**Realized results.** I produced and read synthetic test results and one timing sample. I examined the logs of the runs above and, for each mutant, the failing assertion. I did not examine real sockets, the rest of the suite, a live host or real user data. Outside this list I make no statement.

**Variants.** Each test has one final version. On the way there were these earlier versions, all judged by the same criterion (the case's words hold on the unchanged product, and the named mutant fails):
- T148/T167 case B: 2 versions. The first compared token lengths between worlds and failed when the log position gained a digit. The product was right and the comparison was wrong.
- Identifier controls: 3 versions. In the first, similarity search was off; then no absence is ever stated, and the mutant survived. In the second, the withheld key spoiled later searches of the same class, and one world opened its segments cold. The third has a class of its own and warm segments.
- X25 worker order: 2 versions. The first expected all three tiers in the queue; the final one takes the kinds from the queue.
- ENC-1 (g) lasting copies: 2 versions. The first had not recorded the new hub key.
- BK-10 prompt: 2 versions. The first made the mutant fail by an error instead of an assertion.
No held-out data exists, and no product variant was selected.

**Recorded tensions with D1 or D2.** I relied on no text with an open tension against D1 or D2. F621-01 (T148 without a resource condition) is answered in evidence 1.89 by the two cases A and B, which I followed. SC-16C7-01 is settled by D-214 for the text I used.

## Changed files

| File | SHA-256 before | SHA-256 after |
| --- | --- | --- |
| `tests/review_mutants.py` | `a418f67d6b0df1cc40c1306b7358091b4403265f11364d2cc72a158206a5a4d0` | `9332584f672442257ca85d75e92d3d22cd98e1bc5bda46720a63a07d1d99eaad` |
| `tests/test_increment16c5_db.py` | `126d4dbb829d1b2a53fa02c542bc8bcabaedad2a16ade5f014630a7c50ab0b53` | `e7f47d86e898e7c1f83352786ff89a7085ac7b91cb40ad0e0b12384e83633431` |
| `tests/test_increment16c6c_db.py` | `043bf0886a11ffc42baf161ac75c7c4c1ea9c0bb5ad2a564180888438db9ac24` | `8370566644db86a69fb05489e0ac787734f807663a83790af559b25b565d4392` |
| `tests/test_increment16c8a_db.py` | `940c32bd19cde367fddedcabf4d49572a707ce541449a2b1373a69ddf6a4b585` | `bcf00f04d619dbaab2e6c7b7c82356e8bbaeeb351b2578e6d0493f4a2542e42e` |
| `tests/test_increment16c8c_db.py` | `b798ac91641fcbb5db597e4c7f798a2e63a772fdf6bca6806bb5d9d223015005` | `2cd747f55dfecd3de12f1ebd51ee58e34a84d709762341fa7ffdeb7b56499147` |
| `tests/test_increment16c8d_db.py` | `e8deda704932fd51eb9b92879025bcb7d1f4aeab5540e6b70cbaec73ca237300` | `3a0728a0c006ed97e7310e5201972d42382f4d9cbdf1a5d3ab144fb9683dc819` |

`tests/review_mutants.py` changes once more with the V-16 work; the value here is the state of this report.
