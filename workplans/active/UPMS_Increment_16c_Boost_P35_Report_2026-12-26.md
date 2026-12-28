# UPMS P35 implementation report · 26 December 2026

SSDP 7.2.1 · D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13. Amendments 14 to 17, 19 and 20 were ratified while this piece was being finished (D-226 to D-231). They were not used. Amendment 14 changes W-39 for a correction during an outage of the log copy, not after a restore; that part is not built or checked here. Base: snapshot F73. No schema change and no contract change. Independent review and owner acceptance are pending.

## What was wrong, what changed

| Row | What held already | What was built | What is checked now |
| --- | --- | --- | --- |
| W-39, Amendment 9 A9: refusals after a restore | An instance restored with its replica enabled refused all but the five named operations. It knew two of the three reasons. With no copy, or an unreachable copy, it answered `recovery_log_unavailable`. | `Core.missing` names the first missing part in the order of the text. It asks the log copy at each refusal, so a copy that stops later is named. The refusals end only when the new standby has caught up with what the restore brought back. | Order of the reasons, the five operations, an unproven restore that admits no switch, end of the refusals, later loss of the secondary (§14.2 answer again). |
| W-41, Amendment 9 A15: worker restarts | The product held every sentence. | Tests only. One scaled real-time test was replaced by a test with a controlled clock and the product's real values. | The pause grows to 30 s and no further, and starts again after a long quiet time. A result that comes after the work was given out again is refused. The work of a killed worker is done after the next start. |
| W-43, Amendment 9 A17: later pages of `get_context` | `search` kept the reason of a window without a vector. `get_context` did not: after a publication of tier A its next page was refused, or the window was evaluated anew. | The continuation token carries the reason of its window (`v`). The next page uses it and starts no inference. | The walk goes on after a publication of tier A alone. It is refused after a new checkpoint. It is refused when the right to the next hit is gone. |
| `_chinese_script` | Amendment 13 Text 4 is followed since P43: a correction to `zh` records the script that the new text shows, and keeps the recorded one without Han characters. | Nothing. | Existing `test_W58_*` tests, run again. |

One old test expected `recovery_log_unavailable` where Amendment 9 now names `replica_unavailable`. It was replaced, not weakened: the three new tests ask for the ratified codes and reasons.

## Shared files, for the merge

- `daemon.py`: the refusal branch in `_dispatch`, and five lines in `_check_replica`.
- `replica.py`: one new method, `Core.missing`.
- `overview.py`: one field of `Page`, its reading and writing in the token, one argument of `context_hits`. The token field `g` is gone, since `h` says the same. An old token that has `g` is still read.
- `search.py`: two small functions for the token, and one argument.
- `t5_wrong_outage`, an existing mutant, now points at `replica.py`, where the choice of the reason has moved. Its meaning is the same.

Net product lines: +40 (58 added, 18 removed).

## Readings, limits and open points

1. A configured standby that does not answer, or is still behind, is reported as `replacement_standby_required`. The text names only "no new standby" for this reason and has no reason for a silent one. This is a reading. An owner may prefer another word.
2. Nothing stored says that a once restored instance has had a ready secondary. So a later restart of such an instance gives the answers of A9 again until the secondary is there. It was refused before as well, with another code.
3. `backup_config_set`, other than the disable, still answers `recovery_log_unavailable` while the copy is out.
4. Not run here: `TerminalPromotion.test_RL1m_promotion_recovers_durable_void_before_serving` (`tests/test_restore_assembly.py`). It needs Unix sockets, which the sandbox refuses. It was extended with the W-39 checks against a real daemon. Until it is run outside, W-39 rests on logic tests with stand-ins for the standby and the copy. No test here repairs a real secondary after a real restore.
5. W-41: a worker that ends because its lease deadline passed with real work in hand is not shown. The end at the barrier and the kill are shown.
6. W-43: a `get_context` window past the first says `first_window_only` for similarity, without the counts that `search` gives. A17 does not speak of it.
7. The first form of the W-43 rights check was weak. It hid a hit that need not come next, and the mutant that skips the rights survived. The test now hides the hit that is known to come next, and that mutant fails.
8. The planned mutant `p35_worker_outlived` was dropped. It repeated the existing `p11_worker_outlives_its_parent`, whose edit left invalid Python (an `IndentationError`) in F73. That mutant had therefore shown nothing. Its anchor was repaired here, and it now fails at two assertions: the worker, and a process of the worker, outlived the parent.
9. One run logged `index_job_unsettled kind=UpmsError` in the late-result and interruption tests, which passed. The likely cause is that the fixture closes the job's connection on purpose. This was not established.

## Measurements

The token of `get_context` counts against the page. The existing test allows 500 tokens for the fixed parts of a page. Three encodings of the reason were tried on the same fixture:

| Encoding | Fixed parts, tokens | Result |
| --- | --- | --- |
| The whole mark as a dictionary | 554.7 | over the bound, the first page lost its hit |
| Nested lists with cause numbers | 504.6 | over the bound |
| One flat list, and `g` left out | 492.1 (478.1 with tier A built) | kept |

F73 measured about 491. The margin to the bound is now 8 tokens. A walk over many scopes has a longer token, three numbers for each scope and cause; this was not measured.

## Runs

At most two processes, nice 19. Each module was run whole on the final code, unless noted.

Passed, with the number of tests: `test_overview` 90, `test_worker_leases_db` 59, `test_increment16c6a_db` 83, `test_increment11e_repair_db` 19, `test_replica` 77 (skipped=38), `test_increment11e_repair2_db` 11, `test_increment11e_repair3_db` 6, `test_increment16c8d_db` 30, `test_restore_assembly` 54 (skipped=31), `test_increment16c6b_db` 22, `test_increment11a_db` 90, `test_logged` 27. Of `test_increment16c8a_db` only the 3 `test_W58_*` tests were run, and they passed. `test_increment11e_db` 17 passed on the final product code. Almost all skipped tests need Unix sockets, one the long form of a large-text test. A run outside must cover them, since `daemon.py` and `replica.py` changed.

Two modules had one failure each. Both tests fail in F73 too, and I changed neither.

- `test_long_text_index_db` (34 tests, 2 skipped): `WorkerProcess.test_a_worker_that_loses_its_registry_session_stops_at_once_and_its_keys_wait_for_its_exit` expects the line `upms-worker: fenced`. The guard in `worker.py` now ends without a line on purpose (F-GP39-07). It failed in every repeat, here and in F73. The expectation looks out of date. It belongs to that change, so it was left failing.
- `test_increment16c8c_db` (49 tests, 2 skipped): `ContextShares.test_X21_reused_hub_lines_yield_before_any_hit_when_the_measured_page_overflows` fails by chance at a precondition of its fixture, which depends on random words. The P11 report names it too. Alone it failed in 6 of 16 runs here and in 4 of 16 in F73. This does not show a difference, and it does not exclude a small one: the token there is about two tokens longer. Four more runs of each tree ended with an error whose text was not kept. Free disk was near the tests' limit then; that cause is not established.

`review_mutants.py --check-anchors`: 3261 mutant definitions, 0 invalid anchors.

## Mutants

All 13 fail at an assertion: `p35_capture_without_the_standby`, `p35_log_copy_last`, `p35_log_copy_asked_once`, `p35_log_copy_behind`, `p35_configuration_refused`, `p35_standby_not_asked`, `p35_lasting_gate`, `p35_window_evaluated_again`, `p35_page_skips_rights`, `p35_mark_mixes_scopes`, `p35_pause_beyond_30_seconds`, `p35_no_pause`, `p35_late_result_accepted`. Four existing mutants of the restart rules were run with the changed tests and fail as well: `p11_pause_does_not_grow`, `p11_pause_not_reset`, `p11_first_restart_waits`, `p11_worker_outlives_its_parent`. In `p35_page_skips_rights` the release check still refuses the page, so nothing leaks; the test fails because the answer is another one.

## The four questions

- **Findings.** The defects of W-39 and W-43 above, both repaired. The broken mutant of point 8. No serious challenge to a ratified text.
- **Realized results.** Produced, ran and reviewed: software tests, mutants and token counts on synthetic fixtures. Null envelope: unchanged F73 behaviour on the same fixtures, and for each new rule the product with that rule removed. No scientific result, no production data.
- **Variants.** Three encodings of one token field, as measured above, each made from the one before it. Criterion: the existing 500-token bound and a hit on the first page. No other variant was compared.
- **Tensions.** No accepted D1 or D2 text was relied on for a consequential judgment, so no search was made.

## Changed files, SHA-256

- `src/upms/daemon.py` `5e2505aaa7ef34f40efa8d166d27c261696e3982519a8d92d33bdb30057ba9cb`
- `src/upms/overview.py` `62a6f4202aac9e4ce9505ab43a5caa78b55ad2a84586eb265d6ce8aef9910a5e`
- `src/upms/replica.py` `ab6476a1bcc87a8eb3af7ad19d014746dd6e63a940aea10d1f3a7f302f56b570`
- `src/upms/search.py` `4d1b9bda950c1f081c703c1923aae7f6ef57c4503a65bacac57578f8a5ad53dc`
- `src/upms/README.md` `ba16bd2922bbd787213d88e805d15cb152cd905c0c6a2e9ff8347ad7a35122a7`
- `tests/README.md` `c0ec57fcc70c7a921c4e752dbbe522617407fe62953f3b476cf78dffa27c4a42`
- `tests/review_mutants.py` `8f49b4fb60ea6a303026cd24c6873babeeddd3e1ab62231c5c3a5245a632b447`
- `tests/test_increment16c6a_db.py` `b78ba0deca18027b5178950ea147302308f62c09234c974357d65a54e7c5ae2d`
- `tests/test_increment16c8c_db.py` `6297565a8fdb9f01a1ff5a986a4d2630199318f9911622733831b0854b793cd7`
- `tests/test_long_text_index_db.py` `c50347926314e30a4cad1c1749ddd3c871682396d1c4bf09427cd4ca8b327d42`
- `tests/test_overview.py` `e51a76166f96186b8befd0151247a9b6308b5c760ffe149d1d8115498845e792`
- `tests/test_restore_assembly.py` `fd1978fa7dd55575637a5234b53d923a4c7be6d3df7e77257646a99038acec52`
- `tests/test_worker_leases_db.py` `ec07d73f3a0f8167b4507827bfb4750495ace4f14377d4236e7cb60f7a4053b1`
