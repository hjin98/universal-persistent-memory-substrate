# UPMS, increment 16c: piece P54W, report

26 December 2026. Written by Claude (Opus 5.6). Base: the snapshot `boost/F117`. Protocol: SSDP 7.2.1.
Authority: D4 0.85 with its ratified amendments; here §5.4 Serving (point 1 of Amendment 8, Draft 9, D-219) and §14.2 (d).
An author does not accept its own text. This piece needs an outside review.

## 1. What was wrong

**The product is right. Three tests were wrong.** Nothing is rolled back at the point that the brief names, and `before_commit` plays no part.

- Since P47B (merged in F82), `correct` runs in a thread of its own (`LoggedOperations._watch_fence`), and the caller's thread
  watches the store every 25 ms, so that a reply does not wait for the log.
- The test ends the serving session while the operation is inside its transaction. The watching thread finds the loss and answers
  `fenced` at once. In F80 the same thread did both, so the answer came after the commit.
- The test then read the row before the operation had committed. A probe measured it: answer at 16.099 s with the operation still
  running; later the row is there, `committed`, and the next start decides the entry from it.
- The entry left undecided made the next two tests fail.

**One test was also blind.** `test_an_entry_paused_before_its_append…` looked at the log before the operation had tried its append.
With the guard taken out (mutant `p21_append_after_the_loss`) it still passes in F117. So since F82 it proved nothing about
an append after the loss. It does now, and the product passes.

## 2. The sentences

| Question | Answer | Sentence |
| --- | --- | --- |
| Is a rollback required there? | No. It is allowed, not required and not forbidden. A transaction already begun ends on its own session, by a commit or a rollback | §5.4 Serving: "A process that loses it stops at once: it answers `fenced`, releases nothing more, begins no further transaction, closes its sessions and exits" |
| Is `fenced` right in both cases? | Yes. It claims no outcome and no waiting request | the same |
| Does the next start decide the entry in both? | Yes. With a row: from the row. Without a row: steps 3 and 4 run again | §14.2 (d): "if the canonical store has its idempotency row with a committed outcome, a `commit` decision is appended; … otherwise steps 3 and 4 run against the current canonical state" |
| Is an entry without a row void? | **Only if its preconditions fail.** If they hold, the correction is committed. The brief expected void in every case; the text says otherwise | §14.2 (d): "an entry without a row whose preconditions fail never applied: it is decided `void`" |

Amendment 8 says that it takes the owner's direction M1 to M6 into §5.4 and replaces it. So the serving contract 0.4 decides nothing here.
For the user: a correction that was answered `fenced` can still take effect. A repeat with the same request ID gives its result.

## 3. What changed

No product line. Only `tests/test_serving_exclusion_db.py` (+66, −20 lines) and `tests/review_mutants.py` (+18).

- `lost_correction` sends the correction, checks `fenced`, and waits for the end of the operation before anything is read.
- The test of the receipt keeps its rule: the row commits, the decision waits, the next start appends `commit`, a second start nothing.
- New: `test_a_correction_rolled_back_by_the_loss_is_decided_from_the_current_state`. The transaction's own session ends too, so no row
  stays. The next start decides `committed` if the target is unchanged, and `void` if there is a newer revision.
- Each test now ends with every entry decided, so no test sees an entry of another.
- One more dependence, older than this piece: the open worker attempt of `test_loss_before_begin…` kept the barrier of a later
  correction open. In some orders this blocked the release test. The test now ends its attempt.

## 4. Runs

All in P54W, at most two test processes. "Round" is the whole module.

| Run | Result |
| --- | --- |
| Rounds, natural order | 6 of 6 OK, 29 tests each; the last 3 on the final text |
| Rounds in mixed order, seeds 1 to 4 | OK. Seed 1 failed in the release test until the last point of section 3 was repaired. Seed 2 ran before that repair, seeds 1, 3 and 4 after it |
| The four tests, each alone | OK |
| Two planned failures before the four tests | the four pass; only the planned ones fail |
| F117, mixed order | 3 failures, the three of the brief |
| F117, the attempt test, then a correction, then the release test | the release test fails there too |
| `test_mutant_launcher` | 5 OK |
| `--check-anchors` | 3786 definitions, 0 invalid |

Mutants, all killed at an intended assertion: `p54w_no_row_is_void`, `p54w_start_trusts_the_entry`, `p54w_decided_after_the_loss` (two tests),
and the older `p26_rollback_late` and `p21_append_after_the_loss` (two tests). In F117 the first test of `p21` lets it live.

## 5. Test modules without a run since F80

Compared: the 121 modules of `tests/` in F117 with the logs of the lead's runs `f80a` to `f116a`. **26 have none.** The last lead run is in brackets.

- **No run in a piece either (10):** `test_allocation_growth_db` (w18-r2, one class), `test_bulk_delay_db` (f51b), `test_increment16c6b_db` (f71a),
  `test_increment16c8a` (f51b), `test_increment16c8c` (f71a), `test_increment16c8d` (f71a), `test_index_e2` (f42sock),
  `test_language_worker` (f42sock), `test_objectstore` (f70a), `test_stalled_upload_db` (f56b).
- **Only in the pieces P49 to P49T or P35S (5):** `test_gateb_integration` (f57a), `test_increment11b_db` (f56b), `test_increment11e_db` (f56b),
  `test_increment11e_repair2_db` (f71a), `test_search_waiting_db` (f56b).
- **In P54M, whose base was F107 (11):** `test_capture` (f70a), `test_committer` (f70a), `test_credentials` (f51a), `test_increment11e_repair_db` (f56b),
  `test_increment16c_db` (f56b), `test_log_custody` (f56b), `test_migrate` (f56b), `test_outbox` (f56b), `test_release` (f57a),
  `test_save_work_db` (f59a), `test_serving_exclusion_db` (f51b).

The module of this piece did run after F80: in P49 (28 OK) and in P35S (2 failures).
Two modules ran since F80 and never passed in a lead run: `test_archive_custody` (f110a, 3 errors in
`test_no_target_bytes_until_both_decisions_are_durable`) and `test_upgrade_serving` (f93a, 3 failures in `U4OverTheInstance`). I did not look for their causes.

## 6. Findings, limits, variants

- **Material findings:** none in the product. In the tests: the blind test of section 1.
- **Examined:** the reply path of `correct`, the loss before the append, inside the transaction and before the decision, and the next start.
- **Not examined:** redaction, deletion, permissions and restore at the same cut, although they use the same reply path; the online replica;
  a real process that exits (the tests restore the session in one process); the 26 modules.
- **Weak points.** The newer revision in the void case is written by SQL. The tests wait on the private lock `LoggedOperations._lock`.
- **Variants (3).** (a) Let the reply wait for the operation: a product change that the text does not ask for, and it undoes P47B's purpose.
  (b) Wait in the test until the row appears: it cannot show that a row is absent. (c) Wait for the end of the operation: chosen, it serves both cases.
- **D1 and D2:** not relied on, so no search for recorded tensions.

## 7. Files

| File | SHA-256 |
| --- | --- |
| `tests/test_serving_exclusion_db.py` | `c98d03498c7c6e8ad9189b86f846026a733da1d30dc5a7948efc7ee06cf81ef4` |
| `tests/review_mutants.py` | `a33e1677138a252be7423f9fa797c0cf7d2df0711cbfbd7d1cd5947acf68a26b` |
