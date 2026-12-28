# UPMS increment 16c · P69

26 December 2026 · SSDP 7.2.1 · D4 implementation on F140 · For independent review

## Repairs

- **F-B63-01, W-54.** Two revocation paths could write reasons before the child exited. The supervisor now identifies the winning reason from the private child status. It attributes a timestamp only to a unique, valid report of that reason. The one-shot worker retains its existing exit codes.
- **F-B63-02.** A child identity could resolve to another operation in the ordinary and unlogged paths. All three paths now check the operation family after tenant, principal and request identity are bound. Either confirmed deletion kind is legal. A logged deletion confirmation must name this reissue in its authenticated selection. The unavailable-log fallback leaves the original dependency refusal standing on a mismatch.
- **F-B63-03 to -05, W-65 and W-75.** The late cutoff reused plaintext after expiry, discarded its position and dropped safe rows. Compaction now uses the original cut and the same suspend-aware attempt. It keeps established marks, counts and checkpoint information while safe to disclose, removes rows whose dependencies no longer qualify, and tries fitting rows past an oversized one. The compact reply can take a new right if its final right is fenced. Its release transaction rechecks any changed eligibility and records the actual body and dependency set. A compact first page is stale and partial, with null time and no continuation. The expiry case stops before repacking.
- **F-B63-06, Q3-9(q) and W-77.** A no-query source walk can have different measured sizes in index and excerpt. In one synthetic source walk the local native `o200k_base` tokenizer measured 486 for the pending index page, 496 for its excerpt equivalent and 1,346 for the first page. With 486 left after the notice, the unknown-price path offered the first page and the measured path escalated for the pending page. This was the first separating draw in that fixture. The witness is preserved as `p69_token_probe.py`. The built path supplies the known empty retrieval descriptor without calling search. The tests check the repeat and the measured restart.
- **Tests.** The late-release test now requires the independent row beside a restriction, suppression and deletion. It checks the original watermark, checkpoint watermark and stale marks. R2 still requires one assembly. The fit tests check actual sizes and omissions instead of an eight-row ceiling. The no-objective tests check the descriptor and the absence of a search call.

## Design comparison and scope

| Design, both derived from F140 | Changed source lines | Guarantee |
| --- | ---: | --- |
| Reserve the last tenth of the build clock for a fresh projection | +6 / −8 | A fresh projection can finish on a new cut. It can run out of its reserve before reaching a safe row already finished on the original cut. Its result also cannot preserve the original cut's facts. Static sketch. |
| Compact the original cut under a fresh release right, using the original key lifetime | +151 / −47 | Preserves finished independent rows, their known original cut, and the actual release accounting. Expiry or an unavailable current right can still prevent release. Selected. |

**Net product lines against F140.** +129 (+192 / −63 in Python). The README replacements have no net lines. The change adds no migration. The release and delivery hooks are limited to the compact reply. Parallel pieces still need their own merge review.

**Open.** A receipt-only restore followed by a recovery-log outage can leave the fallback unable to discover an outstanding child's identity. The shared kind check cannot recover that missing binding. Unlogged rows have the bound request identity and operation but carry no authenticated preview selection. The repair does not establish production timing or apply P55C, P66, P67 or P68. No new SERIOUS CHALLENGE established.

## Runs

- The final tree passed 118 tests across `test_overview`, `test_overview_replay_db` and `test_release`, all 43 in `test_hidden_changes`, and all 65 in the standalone `test_worker_leases_db` run. In the combined run, PostgreSQL recovery exceeded the fixture startup timeout during the worker crash test. Later tests sharing its cluster errored. The standalone reissue run passed all 18 in `test_increment16c5_round1` and two receipt checks in `test_restore`. Logs `p69-overview-release-final.txt`, `p69-hidden-worker-reissue-final.txt`, `p69-worker-final.txt` and `p69-reissue-final.txt`.
- The earlier broad run included the whole `test_worker_leases_db`, `test_increment16c5_round1`, `test_restore` and `test_logged`. Of 181 tests, one worker restart case errored because its reply had no result. That case passed on the final tree with the native-token witness. The earlier overview run exposed the fixture expectations corrected above. Logs `p69-worker-reissue-whole.txt`, `p69-native-worker-retry.txt` and `p69-overview-whole.txt`. Unix sockets worked on short paths. An early static check used the harness’s default temporary sentinel and removed it on exit. The final checks used workspace scratch.
- All 15 final controls passed. Ten of ten `p69_` faults failed the intended assertions. These cover the wrong exit reason, wrong logged and unlogged child kinds, renewed time, lost position, lost neighbours, both lost-right timings, the eight-row ceiling and the unpriced restart. All anchors in 3,958 registered faults matched and all Python fault forms parsed. Logs `p69-controls.txt`, `p69-mutants-summary.txt`, the individual `p69_*.txt` and `p69-mutant-registry-final.txt`.

**Material findings and realized results.** I produced, ran and inspected disposable software fixture and planted-fault results. The material findings are the supplied defects, the native-token separation, the two timings at which a fence could lose the cut, and the fixture assumptions corrected above. No agents ran. The null envelope is local synthetic records, PostgreSQL, controlled clocks, stand-in sizing and the pinned native tokenizer witness. It excludes owner stores, real suspend, a real archive outage, pilot-scale timing, and suites outside the named modules.

**Variants.** Two late-cut designs share F140 lineage. The reserved projection was examined statically. Three forms of the retained-cut design ran, with a wide expiry guard, a compact-only guard, and then the fresh right after a fence. The wide guard regressed an ordinary safe locator. Ten independent single-fault overlays derive from the final tree. The native control compared two descriptor variants on the same sealed-token inputs.

**Authority.** Read B63 and the related P61 and P55B records, the ratification records, and the ratified Amendment 12 draft 8, 14–16 draft 11, 25 draft 4 and 26 draft 6 (D-224, D-226–D-228, D-235 and D-237). Searched the local D1 1.22 F-46.2/F-46.3 text, both W22 maps, semantic history and prior reviews for known tensions in withheld changes, closures, coverage and retrieval bounds. Found SC-16C8C-01/F-080-01 (D-209), F-A4-14 (D-214), F-B28-01/-02 (D-228), and the recorded D2 dispositions of SC-D205-R3-01, F-D207-R3-01 and F-FS7-04, and the W22 entries for F-D122-01 and the single-span limit. The full D-208 package, other branches, hosted issues and private records were outside this export. No new D1 or D2 tension found.

## Changed files · SHA-256

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `d8243f42e0188e79433c4e3aa1af393d2e84292f2fb37404f365a2e9dde1dd75` |
| `src/upms/delivery.py` | `9acc37618e58ec4a0a02ab5cd27f3fd7af1d2858947b27a34cef073716f8b528` |
| `src/upms/overview.py` | `f7b85795f150547c94356a0ff19e250253b503e4fd274fb29909ea3015e74e24` |
| `src/upms/release.py` | `1d1ddaf29eed303b0e2284d075480e559c1048f0ab4a181263549c2b55275412` |
| `src/upms/restore.py` | `ec21c20f5459a348f7055dea943390096b55024db6dcdff690df014b01968f39` |
| `src/upms/worker.py` | `aae1d018b42337d06b9ec2f89adfdf1439d572d177858c8c96fea948bbca0557` |
| `tests/review_mutants.py` | `72c3d03015cc04ed7b44d5b597f566d5a2b12421e4fb31b92ea9ce71caec193a` |
| `tests/test_hidden_changes.py` | `df754f6b0bb282d9584392118b6f316be61c04f3f24309c9b6533c370e4fbb5f` |
| `tests/test_increment16c5_round1.py` | `60460abd71636be738908744f805340db393996238a6985280f31b02300b3547` |
| `tests/test_overview.py` | `ca01df2345dd5845da42ac45a33bd089afde3513951a9fc5f6b8643b8118d6c3` |
| `tests/test_worker_leases_db.py` | `8291cb2b46d09b1f8cf32a4f1a8193321e0f4a38623669830540d01e6a17e910` |
