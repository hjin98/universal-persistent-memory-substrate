# P72 · Amendment 21 review repairs · 26 December 2026

SSDP 7.2.1, D4 implementation against F143. D-232 binds Amendment 21 draft 5 at `a2c67ba4259676636227a7d0b05f7dfe46bf001ba32b401932365c5b30a0fd12`. The Claude review is `a763082dacd509ceb0b9a920b8870ff57b68a16596b0f823c60bbbbf184a4f5a`. Its trial diff is `6f14fb5a751f406839ff90407646ef6736da0160e5384f56c46c9237f283213c`.

| Review finding | Repair and evidence |
| --- | --- |
| F-RP67-01/06 | The trial was right to take the invalidation count before the release right. A reader that already held a right could otherwise start an old snapshot between the cache drop and SQL commit. Delivery uses the count through assembly and release validation. Rendering capture and logged revision preparation remember it before authorization. `open_copy` checks that same read before opening, after opening, and after local consumption. The per-opening `read_check` closure and the three `current` arguments are gone. |
| F-RP67-02 | A delivery holder joins under the same committer lock as its right, before opening. Rendering and revision preparation enroll before the authorizing read. A removal records the affected live readers in memory alongside the existing send and worker fence. The committed result identity lets reply handling discover a holder-only fence before the decision append completes. The commit takes the record of custody without waiting for clearance. A read can clear after its private work unwinds, or after assembling fixed output for a committed send right. Its old source material cannot be counted as fixed send bytes. |
| F-RP67-03 | Real delivery paths exercise expand, coordination opening and a materialized hub line. The hub probe pauses after the right and during the interval between drop and commit. A separate probe opens with a snapshot that predates the invalidation. Rendering and redaction preparation have their own cuts. |
| F-RP67-04 | The original writer takes the tenant committer row `FOR UPDATE` before changing the epoch. The reconciliation session takes that row `FOR SHARE` with a 2 s lock limit and checks the generation before reading the epoch in a later statement. The retained lock orders the epoch read after the original transaction ended. A missing row, generation change, timeout or database error keeps the restrictive floor. The rollback and commit controls hold the original transaction open and verify that the epoch is read only after it ends. |

A hung reader leaves the removal committed and unacknowledged. Matching retries can return `barrier_deadline_failed` repeatedly while it holds material, on the original deadline. Delivery has a 30 s outer limit, shortened by the applicable key attempt. Protected preparation has a 60 s outer limit and the key attempt still applies. A separate daemon watchdog polls every 100 ms and exits the process if a reader remains live past its limit. The watchdog test intercepts that exit call. Expiry alone never clears custody. A suspended interpreter may prevent the watchdog from running. After process exit the in-memory registry and its material are gone. Existing serving and restore admission still apply.

The protected logged preparation path still runs inside the existing serialized admission turn. The registry adds no wait for holder clearance inside a commit. Evidence for arbitrary stalled resolver turns, a suspended interpreter, cross-process recipient installation, and the full W-90 outage and clock matrix remains open.

Material findings include the stale snapshot, early confirmation and unproved rollback above, plus the holder-only reply window before decision append. Full overview and deletion runs found that only removals should get the new reader wait and that older purge tests expected immediate acknowledgement of an outstanding reader. The revised purge and X9 controls require the deadline reply followed by a successful retry. No agents were used. No authority text changed. Independent review remains pending.

I produced and ran synthetic fixture and fault-injection results and reviewed their logs and Claude's reported trial results. The null envelope is disposable PostgreSQL and KMS fixtures, synthetic records and test worker or daemon processes. It excludes production data, retrieval, performance and deployment claims. I compared two implementation variants, Claude's trial on the reviewed P67 code by inspection and P72 on F143 (P67 plus P65) by local execution. P72 takes the trial's early snapshot placement. I also ran nine new single-fault derivatives of P72 and three retained P67 fault definitions against that base.

Searched D1 1.22 F-46 and F-53, the D-209 reading of F-46.3, D2 1.18 §§7.2, 9.4 and 10.5, and their local review, ratification and semantic history. F-D122-01 and F-D207-R3-01 are editorial. D-208 dispositioned SC-D205-R3-01 for the comparative study. No new D1 or D2 tension was found in the searched records. Hosted issues, private discussions and other off-tree records were outside the read scope.

## Runs and file identities

Product Python against F143 is **+95 lines** (214 added, 119 removed), excluding tests and prose. The shared opening primitive and its three direct callers shrink by 14 lines. The complete repair grows because it tracks reader custody through commit and reply, bounds it with a watchdog, and proves rollback. The full product is larger than requested. There is no migration.

All nine requested modules passed, 385 tests in total. Tests ran with `nice -n 19`, at most two test runners at a time. Local Unix sockets worked and the fixture sentinel reported zero real-host probes. The W-79 publication case, X9 stale assembled reply, and W75 overview rebuild also passed as focused regressions. Their final logs are `p72-publication-cut.txt` and `p72-prior-controls-final.txt`. No whole-suite run was made.

| Whole module | Tests | Run log |
| --- | ---: | --- |
| `test_release` | 22 passed | `p72-release-latest.txt` |
| `test_lifecycle` | 29 passed | `p72-lifecycle-latest.txt` |
| `test_committer` | 37 passed | `p72-committer-latest.txt` |
| `test_coordination` | 24 passed | `p72-coordination-latest.txt` |
| `test_deletion` | 87 passed | `p72-deletion-final.txt` |
| `test_overview` | 97 passed | `p72-overview-final.txt` |
| `test_worker_leases_db` | 64 passed | `p72-worker_leases_db-final.txt` |
| `test_increment16c7_db` | 16 passed | `p72-increment16c7_db-latest.txt` |
| `test_p65` | 9 passed | `p72-p65-final.txt` |

The two hub snapshot controls and W75 were also run on the final tree. The full overview module ran before the final closed-cache check and the cleanup for a provisional result identity reused after rollback.

The 10 unmutated controls passed (`p72-fault-control.txt`). All nine new faults failed at the intended assertions (`p72-mutants.txt` and the per-fault logs).

| New fault (`p72_` prefix) | Assertion reached |
| --- | --- |
| `snapshot_stamp_taken_at_opening` | A stale expand, coordination row and hub line each reached the key path. |
| `stamp_after_the_right` | The old hub snapshot rewarmed its key between drop and commit. |
| `rendering_opens_without_snapshot_check`, `revision_opens_without_snapshot_check` | Rendering and redaction each unwrapped the withdrawn key. |
| `wait_ignores_read_holders`, `no_reader_cutoff_before_decision` | A paused reader was ignored, or the deadline reply waited for the decision append. |
| `reader_timeout_does_not_end_process` | The watchdog failed to end the process. |
| `closed_cache_keeps_old_check` | The closed cache failed to withdraw the old read. |
| `epoch_read_without_writer_lock` | The epoch was read before either the committed or rolled-back writer released its lock. |

Three reanchored P67 faults still fail in `test_p67_an_opening_crossing_the_barrier_cannot_feed_a_second_act`. They are `p67_old_check_starts_after_wait`, `p67_second_act_after_barrier` and `p67_private_output_survives`. No P67 fault was retired. All anchors across 3,982 definitions are valid. All 3,921 Python, 51 SQL and nine C fault applications parse. The remaining definition mutates README prose and retains its anchor (`p72-anchors.txt`, `p72-fault-syntax-final.txt`, `p72-sql-faults.txt`, `p72-native-faults.txt`).

| Changed file | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `80e7196b35b301cd9f9c10398c95652840f32e68074bf931e14468d41a72ddb9` |
| `src/upms/capture.py` | `b3caabd59d3c406e2518cfbe56803d337c181d0108578b2352768852117863d7` |
| `src/upms/committer.py` | `de2b1f73a3bac2039cffd8eb8071b7f6b0eb0270d8437e52b4def7532a268174` |
| `src/upms/coordination.py` | `61de1c17575f284c5f1b5a3b1a4027acde971ec17af1fd05e1438945101ddf0c` |
| `src/upms/crypto.py` | `fd7321b66a15409ca7f4c73bce62cb657eaba83828db521b2e288bfa805c4127` |
| `src/upms/daemon.py` | `50a88677df3cb7da745fdbacbb6b1a4ab51a23a0f4e1ce39c9467daef511de07` |
| `src/upms/deletion.py` | `25fa6bd2ccb342765c6a8300a074018fadd338ecf5b698f7df2c418f283c86c1` |
| `src/upms/delivery.py` | `de9e1b1e25785a62600bfce72783cfef22a6c00856ca3d5ea6e4d0366eb1c503` |
| `src/upms/hub_storage.py` | `29a3ca71353b5898736a9011577efdd296fab7feff4a2b49dfa612281b79cf21` |
| `src/upms/lexical.py` | `1c27d754bd7e789f60d53741958f8ed47aeedddb3a21e3df46ae879b54fb8048` |
| `src/upms/lifecycle.py` | `4add2059f817b3730a9e7d0d0251b56e1e9a4757aec873f84c214602efbfe45f` |
| `src/upms/logged.py` | `a235d87229b21d88f86630bf9c19c281b9f58985bcc26b691074c20b877265c1` |
| `src/upms/overview.py` | `249c3c46f1dfca2cb467846477c7137ee17379c811dc805546fcdb61b8b2b36c` |
| `src/upms/reads.py` | `a75d280776586c08f091459ce053ea320f4b873000f87cb55b8778c5448a1b74` |
| `src/upms/release.py` | `6104aefea41aca13f63353471d2cb53b40ad40a9fa8148bc1044a63ea556a64f` |
| `tests/review_mutants.py` | `acb3df91763631935efe9cfdc88ead04795a3b3dc6c50d8d6ee40b63d094f58e` |
| `tests/test_committer.py` | `a25b227b901f8591a1e273ebf7c2b4c919a61eabf762fba2c9f12fcd15722639` |
| `tests/test_coordination.py` | `5a8e73eb17e7d3351d7845338d2c7e226fedc2652266b473568f157cad9bace7` |
| `tests/test_deletion.py` | `b20a42b2e028f9f2c04a24be9284617357b26d0c13a05efa65c0691b47727cd9` |
| `tests/test_increment16c6a_db.py` | `fa8c24f3c730ad75ee36ee1466f72c1eb664a1b9affced3c502abec0d98e42b8` |
| `tests/test_lifecycle.py` | `382f9212fb801fec8333cce3ac2cccb7d99adebf57a8c74b8a2e707aba54a2be` |
| `tests/test_overview.py` | `5f2c2e50703faf749ff55d503d4a306cca47598f85e28f958a9925793a1f740c` |
