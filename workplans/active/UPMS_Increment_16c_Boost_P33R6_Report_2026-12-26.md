# P33R6 · Three small repairs after review B60 · 26 December 2026

D4 implementation, SSDP 7.2.1, on snapshot F121. It answers F-B60-04, -06 (one part) and -07 of `UPMS_Increment_16c_Boost_P54V_P33R5_P54W_Sol_Review_2026-12-26.md`. The lead set the other findings as limits. Not independently reviewed. Nothing was committed.

## What changed

| Finding | Repair | Checked by | Old code |
| --- | --- | --- | --- |
| -04 a dropped stage was the last reason for work | `discard_pieces`, which every retirement of a stage passes, notes the time in memory. The status takes it as a time at which work can have ended. So the silence is marked as a bound. Memory is enough: this time is used only in the first run of an instance, and it is complete for that run. | `test_p33r6_W53_a_stage_that_an_attempt_takes_away_ends_work` | exact 150 s, although the lane was busy for 190 s |
| -06 an exit without a usable time was dropped | The sender now also tells an end that lies exactly on the start of the coverage. The exit counts from when the parent noticed it. | `test_p33r3_W54_a_count_of_ends…` | 2 ends for 3 |
| -07 the replay tests did not use a start | The three tests start a fresh instance. They look at the entry, the row and the decision before any request, start once more and compare the log byte for byte. | the three tests in `test_serving_exclusion_db.py` | passes; the product was right |

Expected values that changed: in `test_p33r3_W54_a_count_of_ends…` an end without a time of its own is now expected when it was noticed. So the counts after it are 3, 2 and 1 where they were 2, 1 and 0. The brief asks for this: an observed exit must be counted.

**Size:** `index_jobs.py` 1562 → 1564, `worker.py` 1061 unchanged. **Two product lines more.** One README half-sentence.

## What stays open

1. A stage that is dropped while another reason remains also turns an exact silence into a bound, for example after a second rebuild request. That is weaker, not untrue.
2. If two children in a row end without a usable time and no poll lies between them, only the second is told. The count is then marked as partial.
3. **A flaw of an existing test class, not of the product, as far as I can see.** `LeaseAuthority` in `test_worker_leases_db.py` fails now and then with 14 to 16 errors, `processing_deferred` with the reason `worker_lock`. The test stops `upmsd` inside its own process. The old connection object keeps the lock until Python collects it. With collection turned off F121 and P33R5 are refused at the same three places, and each time one collection freed the lock. In normal runs F121 failed 2 of 5 times, this tree 2 of 2, P33R5 0 of 2. With a collection before each test and attempt all 23 pass here. A real stop ends the process and its connections. I did not change the class: it is outside this brief. One `gc.collect()` in its restart would do.

## Checks

Sandbox with TCP, niceness 19, load 13 to 16, at most two test processes, about 20 GB of free disk.

- **Passed:** `test_serving_exclusion_db` (29), `test_index` with `test_index_e2` (75). `test_worker_leases_db` (64): all but the errors of point 3. Of `test_increment16c8c_db` `DueSince`, `LaneSilence` and `StatusForAnother` (38): one failed in the whole run, the count of ends, because two expected values were still the old ones. After the correction it passed with the `p33r5_` and `p33r6_` cases; the whole run was not repeated.
- **Mutants:** all 4 `p33r6_` fail at an assertion; `start_does_not_replay` fails in all three replay tests. Run again: the 10 `p33r3_` on the count of ends, `p33r3_ended_work_forgotten`, the 5 `p33r5_` on work times, the 3 `p54w_`, and `p19_ends_not_told`, `p21_append_after_the_loss`, `p26_rollback_late`, `p29_worker_ends_outlive_window`. All fail at an assertion.
- Two of them had survived because of this change, `p33r3_lost_time_is_covered` and `p33r5_failed_rebuild_ends_nothing`. Their tests are sharper now. `p33r6_exit_before_the_coverage_told` first stopped at a refused call and got an assertion of its own. Two older mutants had moved places. Anchors: 3809 definitions, 0 invalid.
- **Unix sockets:** nothing of this piece needs them.

## Required answers

- **Material findings:** the three points were right and are repaired; open point 3 is new. No SERIOUS CHALLENGE. No agents were launched.
- **Realized results:** I produced and ran synthetic tests and mutants. Not examined: owner data, a deployment, a real process stop, Unix sockets, cost, the full suite, the full mutant list, and the rebuild and deletion modules.
- **Variants:** one design for each point. For -04 a stored time was weighed on paper and dropped: it needs a migration or a second meaning for a column. Tests were corrected after first runs: the first form of the new one asked for an exact value where the reference allows a bound, and the changes named above. All data are synthetic and none was held out.
- **D1/D2:** not relied on, so no tensions were searched.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/index_jobs.py` | `2b70aa39f78dcb8d3e71cf3ca99b29749e51ee5e4f7cdecba0baa2ec3de2df72` |
| `src/upms/worker.py` | `fc4a8f805a72fd56bf617ade0ff6394f9e971d19a1fae5f8b71e897aff560980` |
| `src/upms/README.md` | `526899b113f61033e4cac12bd646c4e15f4f33c772945a228b9b4da1717319b8` |
| `tests/test_increment16c8c_db.py` | `e45b72519e5bd3b6d09bf0892c7372a75e42ce4255ee1ab71943d2b45f5dd8b5` |
| `tests/test_serving_exclusion_db.py` | `05d7412569faa7b0ee00288ab2f86600a604e936ac0bce2b38f552bcdb69ef53` |
| `tests/review_mutants.py` | `f0e5121446384e7d7e30d7d142937957d71bddb6cbcf9c7137c920c5bd2c1e9b` |
