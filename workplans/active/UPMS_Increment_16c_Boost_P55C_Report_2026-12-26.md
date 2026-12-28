# P55C: the check where something is accepted, one name for a time that ended, and three checks of whole copies

26 December 2026 · SSDP 7.2.1 (no task assigns a version) · D4 · base F138 · by Claude (AI, Opus 5.6). Not independently reviewed. Slices 5 and 6 of `UPMS_Increment_16c_Boost_P55_Design_2026-12-26.md`, under Amendment 15 draft 11 (D-227), read with part A of Amendment 26 draft 6 (D-237). F-B62-04, F-B62-05 and F-B64-01 were added during the work.

## What was wrong

- Only the publication of an index segment asked for the time at its end, and even that came before the last statements of the transaction (F-B64-01). Any other commit, log entry or file could be accepted after the 60 s.
- An answer could be finished and sent after the time of what it holds.
- The transaction that records a failure or ends a right used the time of the work before it. After a late step it could be refused too.
- A time that ended was called `key`, `lease`, `payload_io` or `key_statement_timeout`, by place.

## What changed

**One place for the rule** (`crypto.py`): `admit()` asks the attempt that runs. Work that used no key and no text has no time to pass.

| Where it is asked | What happens when it is late |
| --- | --- |
| `Committer._transaction`, as its last act before COMMIT | Nothing is committed and the request binds nothing |
| `RecoveryLog.append`, before the write; not for a decision | No entry; the request can be sent again |
| `ObjectStore`, before the link and before the replacement | No file; the old one stays |
| `release.commit` and `release.account`: with their commit the bytes are finished | The caller gets `payload_unavailable{key_deadline}`; the right stays unused and is cancelled |
| The end of `LoggedOperations.run`, `daemon._commit_result`, the reply of `restore_resolve` | The change stands; the reply says what came of the request; a repeat gives the result |

- **Scopes of their own.** `Committer.internal(…, apart=True)` is for a transaction that only ends a right or records what happened. It is used in `release`, `capture`, `deletion`, `index_jobs`, `escalation`, `deferred_language`, `label_index` and `daemon`. After the finished answer, `begin_send`, `end_send` and `cancel` need no time.
- **The reply of a logged request** counts from the start of the entry's own attempt, since it holds the entry's result.
- **A kept log body** (its parts are there, its entry is not) keeps its first start. A repeat with less than 15 s left makes it anew.
- **The deferred language step** records a late publication as a failure and tries again. Before, it would have stopped without a record.
- **One name.** A time that ended is `key_deadline` everywhere: leases, a late correction (`lifecycle`), a blocked reissue (`restore`), an upgrade (`schema_unsupported{key_deadline}`), the start's printed cause, and the reasons of a search. `lease`, and `key` for an ended time, are gone. `key_statement_timeout` was accepted from a worker but nothing sent it.

**F-B64-01: yes, the general check covers it.** `in_time` is gone from `index_jobs`. The job's attempt surrounds the transaction, and the check runs after `_finish`, right before COMMIT. A new test lets 61 s pass there for append, merge and rebuild of E1, E2 and A, and for both steps of a key rotation: nothing is published. When the 61 s pass after the check, the segment stays. F-B64-02 is untouched: a rebuild whose last step writes nothing new still publishes staged parts in a new attempt.

**Part A of Amendment 26.** Archive check, physical restore and upgrade do what the sentence says. They keep names, digests and verdicts, and each item has its own time. Two small gaps are closed. An item whose time ended *and* that did not open was reported as damaged; now it is unchecked and the time is named (`KeyCache.timed`). The archive check opened the keys of the inventory without a time.

## F-B62-04 and F-B62-05

All parts still existed in F138.

| Part | State now |
| --- | --- |
| Key accepted or kept after the cache's lock | Checked under the lock, before it is kept |
| `unwrap_with_time` without the cache: the look for a removal comes after the check | The look is now inside the timed act |
| `Txn.unit_key`: the row of a new key comes after the check | Checked after the row |
| Each retry of a key request had a new time if nothing was around it | The whole request is one attempt |
| Language pipe: ready after the deadline, still written | Checked between the wait and the write |
| Answers of the language process used after its end | Checked before the first use |
| Worker: the key was decoded and kept after `client.forget` | Checked after it. A late key is never decoded. The lease is still counted, so that the worker reports it as let go |
| A holder left the key inventory when its time was over (`cache_holders`, `register_lease`) | Only the drop or the exit of the process removes it |

**Judged limits.** (1) The timers of the cache and of the worker's watchdog use waits that do not count sleep. After a resume they act within one polling step (`crypto.EXPIRY_SECONDS`). Each use asks the true clock anyway, and the record of the holder now stays until the drop. (2) `call_each` can return answers that were ready before its own earlier end. The caller checks the true time before it uses them.

## What is covered

| Claim or part | Test | Still open |
| --- | --- | --- |
| C-15-4, C-15-11, U1 | `test_p55_*` and `test_p55c_a_key_is_checked_again…`, `…makes_ask_again_has_one_time` (`test_committer`); `test_p55b_a_search_whose_time_ends…` | Waits at the replica; a redaction |
| C-3.2-10 | `test_p55c_a_key_that_waited_past_its_deadline_is_not_installed`, `test_ENC_1_g_*` (`test_worker_leases_db`), `test_p55_time_that_a_wait_does_not_count…` | A real suspend |
| C-9.6-1a, C-9.6-5a | `test_p55b_a_scan_does_not_begin…`, `test_ENC1_cache_hit_expiry…` (`test_increment16c7_db`), `test_T145_an_e1_read…` | F-B64-03 to F-B64-05 (another piece) |
| C-15-10, KMS-1 | `test_p55_a_live_copy_serves_until_its_end_without_the_kms`, `test_KMS1_outage_does_not_prevent_the_barrier` | The joint run with Amendment 14 (a barrier before the outage and a recovery after it) |
| U2 commit, log, file | `test_p55c_U2_*` in `test_committer`, `test_logged`, `test_objectstore`, `test_long_text_index_db`; each before and after the acceptance | The private act that is paused after its check |
| U3 | `test_p55b_U3_an_expired_batch…`, `test_p55c_U2_no_segment…` | An input that is removed between the two builds; F-B64-02 |
| U5 | `test_p55b_U5_*`, the three `test_p55c_U11_*` | The pin after a time refusal is not asserted by itself |
| U7 | `test_p55c_U7_*` in `test_release` and `test_skeleton`; the end of `test_p39_a_reissue_that_the_kms_stops…` | A changed source after the check; each missing authorization |
| U8 | `test_p55c_U7_U8_*`, `test_p55c_U8_an_upgrade…`, `test_p39_a_reissue…`, the X32 `lease_expired` cases, `test_p55b_a_slow_log…` | Torn and one-copy appends with a stopped process; an unknown entry blocked by time alone |
| U9 archive keys | None by itself | Open. By reading: `export_scope_keys` and the wrap for an archive ask no attempt; U5's tests show the refusal of the ordinary use beside it |
| U10 | The list below | Both attended cases (suspend a host, stop a process); expiry at each place |
| U11 | The three `test_p55c_U11_*`: control, changed bytes, withdrawn, expired, expired and damaged, deleted | See weak point 4 |
| W-41 | `test_W41_*`, `test_p35r…` faults | The run with a real worker process needs Unix sockets |
| W-58, the new line | `test_p37r3_an_outage_does_not_decide_the_script…`, case `late` | |

U4 and U6 are not part of draft 11.

## Where a key or a text is opened, and which attempt covers it

Two programs made the list. One reads the code: 89 functions open, seal or wrap. The other counts at run time which attempt each act belongs to, over 12 test modules (`test_daemon`, `test_skeleton`, `test_deletion`, `test_backup`, `test_increment16c5_round1`, `test_session_capture`, `test_coordination`, `test_upgrade_source`, `test_increment16c7_db`, `test_keys`, `test_long_text_index_db`, `test_increment16c6b_db`). A function that these modules do not reach is known by reading only.

| Attempt | What it covers |
| --- | --- |
| One request of `upmsd` (`daemon.handle`), also `restore_resolve` | `capture` (`seal_new`, `rewrap`), `reads`, `rendering`, `coordination`, `discover`, `search`, `similarity`, `index`, `e2`, `hub_storage`, stored results, previews, `store_declaration`, keys of new segments |
| One index job (its requests share it) | `index_key`, unit keys, `render_input`, `publish` |
| `LoggedOperations.run` | The preparation of an entry, `lifecycle.Barrier.stage` |
| `LoggedOperations._resolve`, one for each entry; the switch of the replica | `Barrier._open_stage`, `_sealed_payload`, the replayed effect, its result |
| A transaction with nothing around it (`_transaction`, `internal`) | `Txn.unit_key`, `Txn.seal`, `rotate_scope_key`, `hub_storage.rotate`, `rekey_scope`, `purge` |
| The loops for labels, languages and old declarations | `label_index`, `deferred_language`, `referents.backfill` |
| Each item by itself (`KeyCache.timed`) | `archive._check_cut`, `physical_restore._populate`, `upgrade_source._payloads` |
| One key request or one stored result with nothing around it | `unwrap_with_time`, `open_result`, one refreshed segment |

**Without an attempt:**
- **The worker's process** (`worker`, `index`, `e2`, `similarity`, `lexical.open_payload` there). It has the deadline of its lease and asks its own clock before each use.
- **`backup.py`, two checks of a scope key before a backup** (`_check_archive_result_key`). They look at the length of the opened key and keep nothing. Each act is short, but no clock is asked.
- **The outer loops** of purge, payload publication, segment refresh and replica. Each transaction or key request inside has its own attempt.
- **Tests** that call `seal`, `open_sealed` or a capture directly.

## Tests, runs and planted faults

All runs used TCP, at low priority, two processes at a time. 49 modules ran as a whole.

**Passed:** `test_committer`, `test_recovery_log`, `test_objectstore`, `test_logged`, `test_release`, `test_deletion`, `test_capture`, `test_session_capture`, `test_coordination`, `test_skeleton`, `test_p47`, `test_overview`, `test_language_worker`, `test_worker_leases_db`, `test_index`, `test_index_e2`, `test_index_rebuild_db`, `test_increment10b`, `test_increment10b_db`, `test_upgrade_source`, `test_lifecycle`, `test_daemon`, `test_increment16c5_round1`, `test_increment16c6a_db`, `test_increment16c6b_db`, `test_increment16c7_db`, `test_increment16c5_db`, `test_increment16c8b_db`, `test_increment16c8c_db`, `test_increment16c8d_db`, `test_increment16c_db`, `test_large_capture_db`, `test_search_waiting_db`, `test_backup`, `test_backup_work`, `test_long_text_index_db`, `test_restore`, `test_restore_assembly` (33 tests skipped here), `test_contained_restore_db`, `test_hidden_changes`, `test_upgrade_one_transaction`, `test_upgrade_serving`, `test_t145_db`, `test_increment11c_db`, `test_keys`, `test_replica` (46 skipped here), `test_authz`, `test_archive_custody`, `test_archive_ops`.

- Eight of them failed in their first run and passed as a whole later. In seven the cause was in the tests: a new test met data of other tests (`test_skeleton`, `test_increment10b_db`, `test_increment16c8b_db`), a stand-in for `internal` did not take `apart` (`test_p47`, `test_search_waiting_db`), or a test expected the old partial answer (`test_increment16c7_db`, `test_overview`: see below).
- `test_large_capture_db` failed once in `test_p15_barriers_continue_until_capture_finishes`. This test measures seconds, and the host's load was near 40. The test passed twice alone, and later the whole module passed at a load near 12. I take the load for the cause; I have not proved it.
- **Failed, as on F138:** `test_increment16b`, the same 2 failures and 2 errors in both trees.
- **Not run:** the rest of the suite, among it `test_increment16c8a*`, `test_increment16c8f_db`, `test_increment16c6c_db` and the `test_gateb_*` modules. Unix sockets are refused here. The lead should run `test_increment16c8f_db` (the real worker at a barrier; the worker now reports a late lease) and the tests that were skipped.

**New tests:** 21 (`test_p55c_*`). Existing tests also got new cases.

**Planted faults:**
- 34 new ones (`p55c_`). Each is caught. Six were caught by an exception at first. I changed their tests so that an assertion fails, and ran them again.
- 36 older ones whose place or test changed were run again. 34 are caught. Two of these, `p55_late_reply_accepted` and `p32r3_late_copy_becomes_a_line`, first survived: a second check now stands behind the one they remove. Each has a new test that sees the first check alone.
- Two survive, on F138 too: `c16c_r1_reserve_keeps_staged_bodies` and `p20_failure_keeps_its_frames`. I left them.
- Two are caught by an exception, not by an assertion: `p43r2_empty_attempt_reserves` and `c16c7_missing_decrypt_timing`.
- Four are retired. `p6_expired_copy_listed`, `p55_unreadable_clock_ends_a_lease` and `p55_unreadable_clock_drops_a_lease` broke the rule that a holder leaves the list by time, which F-B62-05 forbids. `p55b_publication_unchecked` is now `p55c_commit_unchecked`.
- All 3,978 anchors match. My runner is a private script: it copies the tree, plants one fault and runs the named test.

## Tests that changed their meaning

An outside reviewer should look at these first.

- `test_p55b_a_search_whose_time_ends…` and `test_ENC1_cache_hit_expiry…`: a search whose time ended used to answer with what it had and say what it lacked. Now it is refused with `key_deadline`. §15 asks for an in-time check of the finished answer. The introduction of draft 11 says that a search "that can reply" says where it fell short and that it can refuse if it cannot finish safely.
- `test_p32r3_no_copy_is_used_after_60_s…` (`test_overview`): an overview in which one text opened too late used to arrive with a line that said so. Now it is refused. The next request shows the whole page. The text itself is still neither decoded nor used.
- `test_T145_an_e1_read_that_outlasts_its_key…` expects `key_deadline`, no longer `index_key`.
- `test_p55b_a_slow_log…` and `test_p55b_a_transaction_is_one_attempt`: the entry or the commit of a late request is now refused. A decision is not.
- `test_p37r3_an_outage…`, case `late`: `key_deadline`, no longer `payload_io` (Amendment 15, W-58).
- `test_ENC_1_g_*`: a holder stays on the list after its time.

## Weak points

1. **The overview page with kept lines** (`release_cut`, P69) is not changed here. If the page is read in a request whose time has ended, `release.commit` refuses it. If the lines alone are older than 60 s and the request is young, this check does not see it. P69 has to pass the start of the lines on.
2. **Acts outside any attempt are not refused.** A refusal is one line in `crypto.check()`, but many tests and the start of the service call these acts directly. The places are named above.
3. **A late reply just after `run`.** Between the end of `LoggedOperations.run` and the accounting of the reply a small gap remains. A reply that becomes late there says `key_deadline` without the outcome of the request. A repeat gives it.
4. **Withdrawal in U11.** For the archive it is the lost pin. It is seen after the check, not during it, and the archive is refused. For restore and upgrade I could withdraw only the database connection.
5. **Untested uses of `apart`:** the failure of a capture, the receipt of a deletion, a discarded index batch, the engine time of an escalation. The mechanism itself is tested.
6. **Late work leaves parts.** A kept log body that is thrown away leaves parts that no entry names, as after a restart.
7. **A label or a purge step that is late** is logged and tried again. It has no record of its own.

## Lines

Product code: +171/−108 in 26 modules, net +63. The design estimated +25/−5 for slice 5 and +15/−5 for slice 6. The miss has three causes. F-B62-04 and F-B62-05 were not in the estimate. The scopes of their own needed one word at many places. And a late reply of `upmsd` has to become a refusal that is accounted, which the design did not foresee (`daemon`, `delivery`, `release`). There is no migration.

## The four questions

(a) **Findings.** The gaps in the tables above, and the seven weak points. F-B64-02 stays open. No SERIOUS CHALLENGE: the ratified texts could be carried out as written. I started no agents.

(b) **Realized results.** None in the scientific sense; no gate evidence. I ran software tests. Examined: the modules named above, each listed place by reading. Not examined: a real suspend, Unix sockets, a real worker process, the modules named as not run, performance.

(c) **Variants.** One design was carried out. No numerical variants were compared. After seeing test results I changed tests (all named above) and re-pointed or retired planted faults. The product code was also changed several times during the work; I kept no count.

(d) **Accepted D1/D2 authority.** No consequential judgment rests on it. The authority used is D4 0.85 with Amendments 15 and 26, and D3 6.34. I made no separate search for recorded tensions against D1 or D2.

## Changed files (SHA-256)

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `1690f2068ff5d1a6c0e1249519fef89a6a1b4a28da674d4f0f814b4cc7e164c1` |
| `src/upms/archive.py` | `9be1e2f1a2733fa4bbb178e67d11a81c2304b27bf3cb2bb892ee7f602c78a85d` |
| `src/upms/capture.py` | `e2654dbe2bc9aea232ce62809f595b5e1a30d545c3a21f490e254119115fa2c6` |
| `src/upms/committer.py` | `3ae5ea9a3eab3112ebfd682dcc6274a0675d2afc453f61af63cbce3c0a4c068e` |
| `src/upms/crypto.py` | `8e7a80e40832363090635b66597361de603683fb9235024ae542a278bc34338d` |
| `src/upms/daemon.py` | `d07666bb46a829de49401272c05741a3ae9403ca7d3c6a53dcd13562248d802f` |
| `src/upms/deferred_language.py` | `9550ff8bc49f6b4ff866603b8f7c99c2832d65322c0f7296dcd712db1ca7c422` |
| `src/upms/deletion.py` | `e83b9ed3e6e9c1a91007ebe33f044a8305730b9f504ce1da7bbdfc76ae9b1a5c` |
| `src/upms/delivery.py` | `13f07af2ced96674419f79d962deabeed088ae4cb829af8c32ebf4d07d715e4d` |
| `src/upms/e2.py` | `8fbd86a9458af37ebba1f12d8dfe0d96b5cc32ab019bbed76d5e2223cf1e6034` |
| `src/upms/errors.py` | `d4ebfe39036a6f682e39b7b0952ce13bb62eac6bbb898c952b703e32328e0bf9` |
| `src/upms/escalation.py` | `6aa39123a32ebbaf815ec740d418ba6007233cdb4501ecb2269568de9e02f316` |
| `src/upms/index.py` | `9812d6612ae74e552cdb0b13d092070ee9cf931018839e6be21c8be5a77003ba` |
| `src/upms/index_jobs.py` | `9993f42e5154b33a691e041651cd9500e9ed161d0b93b43b9b8265adf291e32f` |
| `src/upms/label_index.py` | `cbe280b9993cd331f796c9ae3e02e742b5e1d9c8c231b5a90c881207e9230d4f` |
| `src/upms/language_worker.py` | `3c39278055ade505ab51d9b40765f3261822c88458abc5c59c4359c114c198fe` |
| `src/upms/lexical.py` | `462fa9d7dddf5eec39442030df51455cffbfb20e23aaa168ad5efc139dac941a` |
| `src/upms/lifecycle.py` | `836396599b431f81b172a7f5ae95dee1bcc68af8bcbf59536b97a7140d96f493` |
| `src/upms/logged.py` | `79dc4e9a5cb56501f63d2bcdb0b82e50d1f94a506a8b1ef2840cbbf4d6c48afe` |
| `src/upms/objectstore.py` | `a184d28ac4339ca506b167c62dcae26dcc3bdab88c9b0e8284d769e401cc6e8d` |
| `src/upms/purge.py` | `03dde67f3d8765791342e1188c0f6bcab04d9c27af3c2d43cc606f70a8660836` |
| `src/upms/recovery_log.py` | `a1a3acf5398adde5236f84f123dcc674c7894cb06ea59c921903fed326856b99` |
| `src/upms/release.py` | `05f391a886b38e3886a04cf7aa70b2143ef710d38015f4cce8c4670c6ec3d15d` |
| `src/upms/restore.py` | `f1ed61d2226f03a998f597431224b6265bca5e12fe5ae66f3420a30f018d0df4` |
| `src/upms/search.py` | `b95590b82f11486b5982870303f2f2a0e4bfa1aa9af8f43ee7c2e448fc38c744` |
| `src/upms/upgrade.py` | `716d355a05eed43d936680f4a1e3d6285ba2b5c9a6a713527f7e6cbd5e9ef3db` |
| `src/upms/worker.py` | `a9a22e63e89602a339c8cc769f8f37348c324cf567a82465dc508e2e91722952` |
| `tests/review_mutants.py` | `5ada05e1405d7e6526a4654028838704dc8285ac5257d3ce91ed9b4e5daf65c5` |
| `tests/test_backup.py` | `50e1b896348325d8bf9c691bd2e537bec7fca1b0ce63c92e03616cd06fd778eb` |
| `tests/test_committer.py` | `e98ea3951b4b90157ee63243eb6175d91e773b4167cddfedd652a5051f471143` |
| `tests/test_increment10b_db.py` | `a9cb7c49b621f36de4ca268319dc8318e2c2b2461c0855dea792e6f175922cbc` |
| `tests/test_increment16c5_round1.py` | `7bde0b05a96abe7355e37d5383e3466f8f20693cb0c860feb8a4092df6b4cd24` |
| `tests/test_increment16c6b_db.py` | `d76c69d0ba63a8cfdd90e700ab0eeea960c72ae825294442a7e2d9cecc8d72fa` |
| `tests/test_increment16c7_db.py` | `fce3f3798b6b1f8806c434e583808187a48b6f4e027215591a6e6eda20514dd7` |
| `tests/test_increment16c8b_db.py` | `335a580f2208c9a4b56a9654fc4bccae6d0b3f01e9ada27e91be2272ad292153` |
| `tests/test_language_worker.py` | `b91d866b40a09871a807e947f94dd20ee36510813e229d6ef9521e2b165d715b` |
| `tests/test_large_capture_db.py` | `9d43542898dc4870404fcf2a4e178063ab92fabe67aca5ee56d62fd7db72d918` |
| `tests/test_logged.py` | `dc4df111ffff943de567cdc37d261dec0eeb41d8b51f4b562aa36d5ff78fa017` |
| `tests/test_long_text_index_db.py` | `8fc04713451839782097ce4cc76146380609211c0b9763eddaab269fa29fa709` |
| `tests/test_objectstore.py` | `790bbec15babdbc90dbc18babadaa1fc0f5ddec0cc27475ad9fb5b653b040c89` |
| `tests/test_overview.py` | `ca6f62bb400c60d9602b7b09a34e8c29722c2da345a2df9c6a5d0baa537c50df` |
| `tests/test_p47.py` | `c224ef6ebfa09f1dd641df28c26ae140ca8092da700b7283e340e9793710a099` |
| `tests/test_release.py` | `3ebf1565967d31465e9b27bede19e0ab8d28c5a596a45cb6ccef7f188148935d` |
| `tests/test_search_waiting_db.py` | `bed243a55393ced50f3025450f64f526f4f7ead7388201e38cb9ae942221ad57` |
| `tests/test_skeleton.py` | `25877bbe2d0b1f675529936e7109b6d8e0c7a0ff4d8f7dad121d6dcb031f4437` |
| `tests/test_upgrade_source.py` | `239ddd0b725710996c2ab1ecadcf32e59e1b30e15703895573e3c562d6c18aaf` |
| `tests/test_worker_leases_db.py` | `ddbc0f5e2a92afca44374632016eb4fc056142559a432b3773acd68784f41356` |
