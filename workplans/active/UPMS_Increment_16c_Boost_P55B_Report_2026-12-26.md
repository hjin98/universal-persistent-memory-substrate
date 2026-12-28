# P55B: long batches and second openings under one attempt

26 December 2026 · SSDP 7.2.1 (no task assigns a version) · D4 · base F128 · by Claude (AI, Opus 5.6). Not independently reviewed. Slices 3 and 4 of `UPMS_Increment_16c_Boost_P55_Design_2026-12-26.md`, under Amendment 15 draft 11 (D-227).

## What was built

**Slice 3, long batches.** An index job is one attempt of 60 s. Each of its requests runs in it, up to the publication, and no other key renews it.
- `IndexJobs` keeps the `Attempt` of a job. `daemon.handle` gives it to each request of that job.
- The worker takes one lease for the index key and one for each unit. The code that renewed them is gone.
- With less than 15 s left the worker begins no more spans. It seals and publishes the finished ones. The others fail with `key_deadline`, and the existing retry splits them into smaller batches.
- `publish` checks the attempt before its commit. An expired batch is refused as a whole. Its spans are recorded with `key_deadline` and come again.

**Slice 4, second openings.**
- The second try of `lexical.open_copy`, `index.renewing`, the renewals in `e2.lookup` and the second scan in `similarity._eligible_vectors` are gone.
- Every use now asks the attempt that it belongs to: `seal`, `open_sealed`, `wrap`, `open_wrapped_key` and `new_key`.
- A request of `upmsd`, a transaction, a logged request, the label step, the language step and the backfill are one attempt each. The resolution of a log entry has its own, since it uses only the log and the store.
- `backup_` and `restore_` requests, and the checks in `archive`, `physical_restore` and `upgrade_source`, take one attempt for each unit.
- **The 15 s rule.** A cached key or copy with less than 15 s left is opened anew, because it would soon end the work that takes it. If the KMS is down, it serves until its end (KMS-1). The background refresh now runs 20 s before the end, not 5 s, so that searches do not decrypt it themselves.

**Lines** (without README): +278/−373, net −95, in 21 modules. The design estimated +70/−160, net −90. The net aim is met. The added lines are not: +278 against +70. More modules needed a small change than planned, and much of the worker's loop was rewritten rather than only cut.

## Points settled

- **`Attempt` has no lock.** One thread uses it at a time. A new thread has it only through `copy_context`, and the thread that starts it waits for its use of keys. I read every place in `src` that starts a thread. None breaks this.
- **`Txn.unit_key`** asks the outer attempt when it returns a held key.
- **Is a slice not worth its lines?** Both are. One follow-up is open: `analyzer.Place` and the analysis in parts were made so that a second copy could go on where the first stopped. Now they only bound the memory of the analysis. They could go in a later change (about 40 lines, not measured).

## Tests and planted faults

**Modules.** 86 modules with 2,991 tests ran to their end (192 skipped), over TCP, for a short time with five processes instead of four. At the end these results are not "OK":

| Module | Result | Cause |
| --- | --- | --- |
| `test_increment16c8a_db`, `test_increment16c6c_db` | 1 and 2 errors | Unix sockets are refused here |
| `test_upgrade_image` | 25 errors of 46 | 25 on F128 too: the old server does not start here |
| `test_increment16b` | 2 failures, 2 errors | The same tests fail on F128 |
| `test_backup_p51r`, `test_backup_p51t` | 2 and 1 errors | The same tests fail on F128: stand-ins without `ops` or `logged` |
| `test_increment11e_repair3_db` | 1 test fails at times | Also on F128. Random words sometimes leave no room for a hit on the first page. In runs with a clear label it failed 2 of 13 times on F128 and 6 of 14 times here. The parts of the answer have the same sizes in both trees, so I take the difference for chance, but I have not proved it |

Four more modules had failures from tests that had to change with this piece (`test_increment16c8c_db`, `test_increment16c5_round1`, `test_increment16c8d_db`, `test_restore_assembly`). The last two passed as a whole afterwards. For the first two I ran only the corrected tests again. `similarity.py` got one last line after most modules had run: a decryption that the KMS refuses is no longer counted. The modules `test_increment16c7_db` (two classes) and `test_increment16c8d_db` ran on that code.

Not finished: `test_bulk_delay_db` (stopped by its limit of 25 minutes, three tests passed) and `test_gateb_scope_a2` (needs Unix sockets). Not run: the other `test_gateb_*`, `test_study_*`, `test_allocation_growth_db`, `test_index_rebuild_db` on the final code (it passed before the last corrections).

**New tests:** 14 (`test_p55b_*`). They cover U1 (a search whose time ends), U3 (an expired batch is refused, the rebuilt one is published), U5 (index work, archive, restore, upgrade), W-41 and KMS-1.

**Tests that changed their meaning.** Several tests asked for a renewal or a second opening. That was the older reading of D4 §9.6. Draft 11 forbids it (§15; core §14.2; row U3). They now ask that the work ends, says what it lacks and asks for no more keys. T145 itself asks only for the same groups as the reference. An outside reviewer should check these first: `test_increment16c8b_db`, `test_long_text_index_db`, `test_overview` (`LateCopies`), `test_increment16c7_db` (`CopiesThatEnd`), `test_increment16c8a`.

**Planted faults.** 30 new (`p55b_`), all caught by the intended test through an assertion. 33 old ones were retired: 31 planted a fault in renewal code that is gone; `p11_long_text_from_its_beginning` now changes nothing that can be seen; `p32r2_shared_key_never_asked_again` had its line replaced. 91 older faults had a repaired anchor or a changed test, and I ran them: 82 are caught by an assertion; 6 end in an exception (`c9_watchdog_disabled`, `c16c7_missing_decrypt_timing`, `p18_every_cancel_is_the_key`, three `p22_`); 2 need Unix sockets; `p42_reissue_error_untyped` survives, and it survives on F128 too. All 3,882 anchors match.

My runner is a private script, not `tests/review_mutants.py`. Its first run was void: it did not write the edits, so everything survived. I corrected it and ran all again.

## What needs Unix sockets

They are refused here. Not run, or skipped: `test_increment16c8f_db` (17 skipped, among them the reworked worker and barrier test, **which has never run in its new form**), the child in `test_increment16c8c_db`, `RetiredNamesMirror` in `test_increment16c8a_db`, `RoundTwoMirror` in `test_increment16c6c_db`, and the faults `c16c8f_r2_enc1_worker_publishes_across_barrier` and `c16c8f_r2_enc1_refresh_uses_stale_cache`.

## Weak points

1. **Very long texts.** A text whose analysis, or whose split for vectors, takes longer than about 45 s is never indexed there. It stays unevaluated and is tried again with growing pauses. This is the owner's known question on very large notes.
2. **More batches for long texts.** Each batch that goes on with a long text splits all of it again. A comment in the code gives 39 s for one such split. That leaves about 6 s for vectors in each batch. Not measured.
3. **Healthy spans fail with a slow one.** They are recorded as failed too, until the retry separates them.
4. **U3 is not fully tested.** The tests cover the refused and the rebuilt publication, not the case in which an input is removed between them.
5. **Work outside any scope** is not refused: a covered act without an attempt has no end. The scopes above cover the entries that I found by search.
6. **Large transactions.** The rotation of a scope's keys is one attempt. At 42 µs a key (P55 probe, unwrap and wrap alone) this is far from the limit, but a purge or rotation above 60 s would now fail.
7. For a moment the old and the new copy of a vector body are both in memory.

## If SC-P55-01 is answered with no

Nothing here uses the wording of Amendment 26. If a bare verdict counts as a derivative, the attempts for each unit must become one over all units. The places are `archive._check_cut` (`opened`), `physical_restore._populate`, the payload loop in `upgrade_source.verify_starting_cut`, and the exception for `backup_` and `restore_` in `daemon.handle`. Those checks could then not finish at full size.

## Open for the next slices

- **Slice 5:** the check before every commit, log append and publication (only the index publication has it now); the check of a finished answer; the reply of a logged request, which is built in the entry's own attempt; the publication in `deferred_language`; own scopes for transactions that only cancel a right or record a failure.
- **Slice 6:** the reasons `key` and `key_deadline` still differ by place; `_as_refusal` in the upgrade; `payload_io` for a late correction.

## The four questions

- **Material findings:** the weak points above. No product defect outside this piece was found. No agents were launched.
- **Realized results:** test and fault runs only. Examined: the results listed here. Not examined: a real suspend, real embedding batches near 60 s, timing under load, Unix sockets, the whole suite, modules not listed.
- **Variants:** (1) the limit for a short copy: "more than 15 s" and then "at least 15 s", changed after a boundary test; (2) the lead of the refresh: 5 s and then 20 s, changed by reading, since 5 s lies inside the 15 s; (3) tier A without any finished passage: at first the text was put off, then failed with `key_deadline`, because putting off could repeat for ever; (4) many test fixtures were corrected after their first runs. Selection was by the ratified text, not by a measured result.
- **D1 and D2:** not relied on, so I made no search for recorded tensions.

## Changed files (SHA-256)

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `6e4597ef67706dc49372f94d9baa02b1f1cbf19d0174bcd155e0db61f8c81166` |
| `src/upms/analyzer.py` | `7f2419521a761801fa0a6dc88e6c2f8e89b88ac56bd2a2ead76332a81ce6de6e` |
| `src/upms/archive.py` | `e4bc5e3dd98bd246c8065a158bfeaf15ea64b858ba4555fbbfe5791b9873633d` |
| `src/upms/capture.py` | `93f9d16a23968f44cbfff917a5980cdf3b25df735410fd2d788a6936a3436ce9` |
| `src/upms/committer.py` | `d99204c8cfa7089ee034d43d4f19b43db03262782d94d4c3de3718f37355c854` |
| `src/upms/coordination.py` | `fdd73d07f3f1f7394b44414cfb2ef0fb96d4ea6b78b4839b4d7d4217422cd0c2` |
| `src/upms/crypto.py` | `29d1d51cb0238fe96b4103c5d3c8b81e284a8865654728e3bc1a38d2520433dd` |
| `src/upms/daemon.py` | `8a076c0b636387e3a90dce60bb5a0cc2fb6a6a3d0b4e40fc16aecebb437e0397` |
| `src/upms/e2.py` | `a371e63c798448b0229b17657376d3082ce26f9ec41b0f6185a726fa3a8dd8cd` |
| `src/upms/hub_storage.py` | `29a3ca71353b5898736a9011577efdd296fab7feff4a2b49dfa612281b79cf21` |
| `src/upms/index.py` | `b79926937b3bbd6db6ec20a0688788103880ea48bcfc92d65b7be81142d31d3c` |
| `src/upms/index_jobs.py` | `31bfbcb2a0f4812d690137bcee8431d497659fd1207b822f0f619082500d4605` |
| `src/upms/lexical.py` | `51918b8ad3d145475a0a7c0adbf856252d2b762989228008a4580a4def919651` |
| `src/upms/lifecycle.py` | `517aa9332e2f1724a04ba209233b49eeb03e9dbb1fe1fb9831b421deaf2accd4` |
| `src/upms/logged.py` | `6addce18f8a627a934eba0633c36d3720274f499271a89acb6baa559d5f9d53a` |
| `src/upms/physical_restore.py` | `54df31e796941b37c52f21e5043b83d4b70887534438a34db2d1b3b86459dc59` |
| `src/upms/purge.py` | `e1bdfeba5290bcc505106a9ca4a4637ff104614a19d05bfdc75abd28a016e444` |
| `src/upms/reads.py` | `984c50bb322f28af02129aa1cc7137525b121b94c87cbf15eea4596abdd4869c` |
| `src/upms/segment_cache.py` | `70fb0695b7281d8d0be38ac11a1a052d316362c0019bfe83a02a1a4ffc7a28e0` |
| `src/upms/similarity.py` | `486adf649a2ab87400be73328fa65cde1ef99b51f5e4f1618b8bf9d1c0ac5710` |
| `src/upms/upgrade_source.py` | `1ed2dcd8f980fce501449285a1ad282b2327c59f79c80ee3de0ca294b69ba459` |
| `src/upms/worker.py` | `39699093ebc6de863ec8c4ec33b30d88717eb83e36d4d2147c5aa19976fe9a6b` |
| `tests/review_mutants.py` | `2ad14d3415e1ff19d5b0ec345daa8bc023091fbe8511a70690df1fd68cf51eba` |
| `tests/test_backup.py` | `bf95895fc0fc882340f589cd680bf0d01f875f5de661bc0f2b69cd181a1b76e3` |
| `tests/test_committer.py` | `43e532f0ef81834728fab2fbb3c2b1362059b6cb7610d085a3abe2b10ad6eda8` |
| `tests/test_increment16c5_round1.py` | `c036c32221bd4c9a4b873716e9e09e6bb42e9b0c8e1ee875847ec540c896b596` |
| `tests/test_increment16c7_db.py` | `c1351229d0374367ac999d769ffbebfc4a4faaef3fdeedfd23e81ad3730e5772` |
| `tests/test_increment16c8a.py` | `8cbf27fb1804ec7e478d9fefb31e97b3c649cfee8c4d3373de0317ff730ae63b` |
| `tests/test_increment16c8b_db.py` | `05b776b2a255254a21513a9826e64f80e4b1e463b318f7a7e483614f1ff61f7c` |
| `tests/test_increment16c8c_db.py` | `952122f32f6e7e8e3c4080310add0d47d633bb5d73a9dca7a097eb03b0f5c146` |
| `tests/test_increment16c8d_db.py` | `d126828d9b0927a4435ce4f8ca0f26167ac377478be1cee6a5d1645d90448771` |
| `tests/test_increment16c8f_db.py` | `72f298cdca5942f7f8012c38ff3915124681cc4500a40d670244fbdc44f87e74` |
| `tests/test_increment16c_db.py` | `001e4ca50a8931bb802c8891016d72813e919cea6aeea01b4ffe2cb0fd2663b5` |
| `tests/test_index.py` | `5b2c05c0bc5c988e482d0b99583e892094b687c1bb8fdc561c68b546a3b04202` |
| `tests/test_logged.py` | `1e702c7c8d06e3341b0a6165c10d1c84e4975bb05994039473d1ca620c15a764` |
| `tests/test_long_text_index_db.py` | `10f50b2ce2ee8d26581dae0d295a59218f0486c50f41dfff75fc4e02a1e94d1c` |
| `tests/test_overview.py` | `fa0f3645a34bbe767f312a86a2f1f87406b4d646dce1c83e70f0ce0464dfe7b5` |
| `tests/test_restore_assembly.py` | `429772d9051c5735b5058b23014bd4972352972f110578fa974a53338a774bcd` |
| `tests/test_upgrade_source.py` | `7af181b0d7996ab83340fbeeb37416ff0e441889d58adba4d40cc7e91ba3c7d4` |
| `tests/test_worker_leases_db.py` | `4623042d59cde80a8231f8e81b29ce6de72aa4c0bda6ebbe0e4894c612c10fc3` |
