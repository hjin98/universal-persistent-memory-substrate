# UPMS increment 16c · P61 · Amendment 25

26 December 2026 · SSDP 7.2.1 · F126 export · Implementation for independent review

D-235 ratifies Amendment 25 draft 4 at `8d11e529b7944ab7793083c206ce1d019172bbe2c379ffb2be060c07f85dcef6`. Its cutoff clauses amend Amendment 16 draft 11 at `ab2f902843644ebd627a31bc55b72738cc498e0ad5f944d283ae445e40cef2dc`. The Claude review of the text covered the draft 3 to draft 4 difference and ran no tests.

## Findings and changes

- Later overview and context pages were priced partly against a restart even when their own cursor could serve the page. Delivery now chooses from the requested-layer pending price, the index pending price and the known or unknown price of an index restart. It uses the balance after any notice, retains the caller's cursor for a repeat and binds the approval to the pending cursor and budget. An approved read can serve that cursor at index, with its subsequent calls in that layer. The view continuations carry the relaxed bound.
- A cutoff found while rechecking a cached page could lose its refusal at the last attempt. That refusal now reaches delivery. A last complete readable projection keeps its stale and partial marks and runs the release checks. An unfinished first page can use the compact projection without a continuation. The tests compare the generic pending-page refusal at each projection cap, including release, and require an eligible fitting row to survive a commit cut.
- I-118 and I-214 use the ratified replacements. The merged I-118 had already split the obsolete sentence into two, so the replacement covers both. The MCP descriptions measure 1,974 and 2,000 reference tokens. There is no migration. Against F126 the product Python delta is 77 additions and 35 deletions, net **+42 lines**. The product README has two line replacements.

## Executed evidence

Fixture runs used `nice -n 19`, at most two runners, PostgreSQL 16 over Unix sockets and the pinned assets. The direct workspace path exceeded PostgreSQL's socket-length limit. A short alias into the workspace resolved startup. The completed fixture summaries reported zero real-host probes and zero payload lines in logs.

| Text log | Whole modules and result |
| --- | --- |
| `p61-final-replay-delivery-q3.txt` | `test_overview_replay_db`, `test_release`, `test_coordination`, `test_skeleton`, `test_increment11c_db` — 127 passed. |
| `p61-whole-q3-context.txt` | `test_increment11c_db`, `test_increment11e_db`, `test_increment11e_repair_db`, `test_increment11e_repair2_db`, `test_increment11e_repair3_db` — 93 passed and two failed. The final 127-test run includes the corrected Q3-9 approval witness. The pre-existing bilingual first-page hit assertion recorded in P33 passed on the focused rerun in `p61-final-witnesses.txt`. |
| `p61-final-context-q3.txt` | `test_increment11e_db`, `test_increment11e_repair_db`, `test_increment11e_repair2_db`, `test_increment11e_repair3_db`, and `test_increment16c6a_db`'s X13 tool-definition case — 54 passed, including the bilingual first-page case. |
| `p61-final-overview.txt` | `test_overview` — 94 passed. In the same batch, `test_hidden_changes` had one fixture assertion that counted coordination records left by other tests in the class. |
| `p61-final-hidden-changes.txt` | `test_hidden_changes` — 38 passed after the assertion was scoped to its own two fixture records. The dropped-row mutant still failed at that assertion. |
| `p61-final-cut-control.txt` | Six passed, including all five shared-database `AtRelease` tests and the later-page class rejection test in `test_overview.LineLogic`. |
| `p61-whole-context-8b.txt` | `test_increment16c8b_db` — 90 run, four failure reports across three archive cases. The context share and Q3-9 task-debit cases passed. P53R also records the missed BK11g scratch checkpoint and the BK6 warning mismatch. The rotated-secrets fixture separately reported a synthetic marker in a retained instance file. |
| `p61-whole-context-8a.txt` | `test_increment16c8a_db` — 46 passed, including `DeliveryAndCoverage`. |
| `p61-whole-context-8c.txt` | `test_increment16c8c_db` — 78 passed, including accounting and `ContextShares`. Scale fixtures used their defaults, including the 2,400-event, zero-burst T97 pilot. |
| `p61-whole-context-8d.txt` | `test_increment16c8d_db` — 30 passed, including context status, continuation binding and both long hub walks. |
| `p61-whole-restore.txt` | `test_restore_assembly` — 64 passed and three failed across the initial run and splits below. The initial watchdog interrupted `PhysicalAppendWindow`. The three failures were BK11g scratch loading, BK1 stopped-instance archive return and BK5 verified remote return. |
| `p61-restore-q3-contained.txt`, `p61-restore-q3-proven.txt` | Both Q3-9(j) restore cases passed in individual runners. |
| `p61-restore-remainder.txt`, `p61-restore-<class>.txt` | The remainder reported 48 passes before the watchdog interrupted `TerminalReplacement`. `PhysicalAppendWindow`, `TerminalReplacement`, `UnresolvedRestoreWithoutStandby`, `TerminalPhysical`, `TerminalPromotion` and `VoidedHistoricalCut` all passed in individual runs. |
| `p61-archive-failure-rerun.txt` | The three archive failures reproduced. BK11g missed `restore.mid_load`. BK1 and BK5 returned `restore_incomplete` at `load` with `server_not_running`. |

All 3,839 mutant definitions have valid anchors. Each `p61_` mutation ran in an isolated source copy and failed at the intended assertion. The individual text logs use the mutant names.

| Mutant | Failed assertion |
| --- | --- |
| `p61_without_repeat` | The limited pending page offers one call in both routes |
| `p61_ignores_notice_charge` | Both routes escalate after the applicable notice debit |
| `p61_approves_the_restart_price` | The pending estimate is below the known first-page estimate |
| `p61_approval_reuses_the_old_estimate` | A different budget for the same page earns a distinct approval reference |
| `p61_restart_borrows_a_later_window` | A context restart has a null price when the first window is unobserved |
| `p61_last_cached_cap_is_a_fence` | The final cached recheck returns the generic incomplete refusal |
| `p61_drops_a_fitting_cut_row` | The result contains the required readable coordination row |
| `p61_compact_reply_continues` | The compact reply carries a null continuation |

Q3-9(g), (k) and (q) exercise the repeat and restart calls, zero `max_content`, allowance after the notice, known and unknown prices, the approved pending cursor, terminal class and coverage reasons, and release debits. The Q3-9 context restart fixture scripts a retrieval-window boundary while retaining the daemon, cursor, authorization and ledger paths. W-75 retains separate release-fence tests. C-10.3-22 and C-10.10-21 remain partial evidence. Independent Claude code review and owner acceptance remain open.

## Evidence boundary

I produced, ran and reviewed realized **software fixture results**. My null envelope used the F126 source as the implementation baseline, synthetic tenants and records, fixture owner actions, controlled projection clocks and window inputs, and the pinned local tokenizer and model where the suites call for them. This supports the asserted paths and tested mutations. Production timing, real-owner outcomes, inference frequency and scientific retrieval performance were outside the experiment. Material findings from code and tools are above and in the run results. No agents produced findings in this implementation session.

I evaluated fifteen executable variants. Seven snapshots came from one implementation line descended from F126, including the final candidate. Eight isolated descendants each applied one catalogue fault to the final product. I also counted alternative MCP wording with the pinned tokenizer. The experiment used the same synthetic fixture families throughout.

I searched D1 1.22 F-46.2 and F-46.3, the local W22 revision 2 register, the P32R review, Amendment 16, the D-235 papers and semantic history for withheld coverage, stale projections and D2 budget or study tensions. F-B28-01 and -02 are the prior D1 F-46.2 hidden-change and hidden-close findings addressed textually by D-228. The register also records F-A4-14/21 and SC-16C8C-01/F-080-01 as settled, D2 SC-D205-R3-01 as answered, and F-D207-R3-01 and F-FS7-04 as carried or open outside P61. I found no new D1 or D2 conflict in the P61 paths. The separate D-208/D2 1.18 package, private issues and other branch history were outside this export and were not reached.

## Changed-file SHA-256

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `9b00c19f9d962537dce394733e97c3913a38a4197f94610127f60b16a3f74b09` |
| `src/upms/delivery.py` | `55dae54c6183ec4bfa5b4b5ad3bf8e4ca27bd04643b664d49720efcee6759fd0` |
| `src/upms/escalation.py` | `df46c1d9f75cb790bb6209816255bdb102704d78f776c6ee14d76e75988c60d7` |
| `src/upms/mcp.py` | `fdbf18ded3faea48cbe4578eb87f43ebf48c30f2c1929cd97dfd9e9536815d83` |
| `src/upms/overview.py` | `923e6fc04761944920bfe9d2a57ce7a862c781b9c1f7e32b942bd92e10769803` |
| `tests/review_mutants.py` | `2fdb44ef9c6ccff7d3ad8315add53aa78a44e02090102fd721f0458caaf84c67` |
| `tests/test_hidden_changes.py` | `a1ece2e7cd01ae03e23148859accfd32c09dae3f7604b0b580e30cbce76bb7b4` |
| `tests/test_increment11c_db.py` | `890670cd75677e0d37fa9e7c5489e5bfc174a706e589a904a6a0a5eb40fc2408` |
| `tests/test_overview.py` | `2fa3c00973480b1643c0dbc476c7133e68e8f8ea306ddce45364fb416c183db3` |

## P61b · B61 findings 03, 04 and 12

- **F-B61-03.** The discarded build and its successor were both counted for one hidden judgment. A fresh build clears its hidden judgments while sharing the request's time and work limits. A retained build keeps its judgments. W-75 checks the cutoff deltas, including a replacement that does no judging and a cached page that rechecks at release.
- **F-B61-04.** A later context page still in the queried first retrieval window could quote 542 stand-in tokens from its older retrieval position. Its restart now has a `null` estimate. The pending page still has its own measured price, and a no-query first window can still be priced. The change applies to later-page recovery under §10.10.
- **F-B61-12.** P61 still returned `incomplete` when the last attempt to release a fresh page ran out of projection budget. It now finishes the bounded, stale and partial reply through ordinary release accounting and safety checks, with one final attempt if necessary. The regression covers a late check with and without an eligible change, confirms that projection does not restart and checks for null read time, consistency and continuation. W-75 retains the generic pending-page refusal and the release-fence refusal.

All three findings reproduced against P61 before product edits. `p61b-before.txt` records three tests and four expected assertion failures, two from the fresh-page subcases. The first repair run (`p61b-focused.txt`) exposed two fixture issues. The tally assertion used a cumulative total, and a pending-page case in the shared W-75 matrix reused an old token. The final witnesses take a tally delta and mint a current pending token. P61b adds a net 16 product lines to P61, for a combined net 58 against F126. No new ratification wording was required.

I produced, ran and reviewed realized software fixture results. The null envelope used P61 as the baseline, disposable synthetic stores, fixture-only owner calls, deterministic cap clocks and stand-in sizes for the isolated restart calculation. The module runs used the pinned local assets. This does not cover production timings, real-owner outcomes, disclosure frequency or retrieval quality. The prior archive failures were not rerun. Independent review and owner acceptance remain open. The findings above came from local code and tool checks of the B61 record. No agents or network were used.

I checked D1 1.22 F-46.2 and F-46.3, W22 revision 2, the P32R and B61 reviews, and semantic history for previously recorded hidden changes, honest coverage and D2 budget and scale tensions. This reached F-B28-01/-02 (D-228), F-A4-14 and SC-16C8C-01/F-080-01, plus the recorded dispositions of D2 SC-D205-R3-01, F-D207-R3-01 and F-FS7-04. I found no new D1 or D2 tension in these repairs. The separate D-208/D2 1.18 package, private issues and other branch records were not reached.

### P61b runs and hashes

All runs used `nice -n 19`, at most two test launchers, and disposable local PostgreSQL over Unix sockets.

| Text log | Result |
| --- | --- |
| `p61b-whole-hidden-overview.txt` | `test_hidden_changes`, `test_overview` — 135 passed. |
| `p61b-whole-delivery-context.txt` | `test_overview_replay_db`, `test_release`, `test_coordination`, `test_skeleton`, `test_increment11c_db`, `test_increment11e_db`, `test_increment11e_repair_db`, `test_increment11e_repair2_db`, `test_increment11e_repair3_db` — 179 passed and one failed. The bilingual context test repeated the P61 assertion that the first excerpt page must include a hit. |
| `p61b-bilingual-rerun.txt` | The bilingual test passed in isolation. The whole-run failure remains recorded. |
| `p61b-context-neighbors.txt` | 17 passed from `test_increment16c8a_db.DeliveryAndCoverage`, `test_increment16c8b_db.ContextCases` and its Q3-9 debit case, `test_increment16c8c_db.ContextShares`, and `test_increment16c8d_db.ContextStatus` and `ContinuationBinding`. |
| `p61b-anchors.txt` | All 3,842 mutant anchors resolved. |

I evaluated five executable product variants. The baseline was P61. P61b is its single successor. Each of the other three variants applied one fault to an isolated copy of P61b and ran once. The text logs use the mutant names.

| Mutant | Assertion that failed |
| --- | --- |
| `p61b_retry_inherits_hidden_judgments` | The time tally increased by two instead of one. |
| `p61b_quotes_the_old_first_window` | The restart price was 542 instead of `null`. |
| `p61b_no_final_cut_reply` | Both fresh-page subcases failed the successful-result assertion with `release_unavailable`. |

These hashes supersede the corresponding entries in the P61 table.

| File | SHA-256 |
| --- | --- |
| `src/upms/delivery.py` | `1bbfd6c2efa01d5f01258ca978a858233e22c2383bddc99430564550b61118de` |
| `src/upms/overview.py` | `7e62317ce131511a5031c89b1ae2d087c5c7f36c3b38888a91974b864441369a` |
| `tests/review_mutants.py` | `fc780ecd0a4aa79fcbcebcb0e9fbe1f529684a060e530725aab58a1ff13c8fae` |
| `tests/test_hidden_changes.py` | `7bb1ae481f49cbd5ab8e3d976462c1f400b9bc8a1dbaf6388e89e9f2c528e155` |
