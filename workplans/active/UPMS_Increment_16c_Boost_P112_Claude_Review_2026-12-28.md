# P112 · Claude review

28 December 2026 · cross-family review of code by Codex. Subject by SHA-256: `index_jobs.py` `1a00c702…`, `resources.py` `21fd4e52…`, `search.py` `7c7e7ceb…`.

**Verdict: NO-PASS**.

## Must

**F-RP112-01. A search splits the note that it reached, and then no search of the scope can say "none".** The ordinary path keeps a note in one E1 part (`_e1_batch`). The hint path takes only the spans that were hit. Under Amendment 6 a border entry counts only in the segment that holds the whole run. So the note's borders stay possible for every query.
Seen: one search hits the first of a note's three touching spans. The builds make parts `[0,1)` and `[1,3)`. Nothing is unprocessed, yet a search for "wolfram" gives no absence and names three spans as `span_border`. Without the first search it gives the absence. Only a merge (from 16 parts) or a rebuild joins the note again.
Repair: `scratch/rp112-probes/must.diff`. It takes all missing spans of a hinted note, uses the normal batch rule and drops the second check of rights (finding 06). With it the probe and the W-103 tests pass.

## Limits

- **F-RP112-02. The sweep can leave the oldest work.** With credit, the oldest job goes to the ordinary lane, which takes only the hinted spans, and the sweep takes a younger job. In a simulation with the real `lane` and `Processing` (ten hours), 65 to 86 of about 1,170 sweep jobs went to the oldest scope. The 20 % is kept, but not "by age" (D4 §16). It needs lasting hits and a second backlog. In `simpler.diff` the sweep with credit takes nothing younger; then every sweep job was the oldest.
- **F-RP112-03. Overdue embedding depends on uptime.** Tier A counts at most from the start of `upmsd`. Work 40 days old is not flagged one hour after a restart; the age is marked as a lower bound.
- **F-RP112-04. Cost of a scheduling round.** 8,000 spans, 72 parts: 354 ms without hints, 589 ms with 1,024 hints already built, 1,199 ms with 1,024 waiting in A. Built hints are never dropped.
- **F-RP112-05. The overdue tests miss their rule.** The "undated cause" test passes a job without `overdue_since`, so it cannot fail. Three faults planted together (unproved dates accepted; permission and restore dates ignored) survive the overdue tests.

## Wishes

- **F-RP112-06. Size.** `simpler.diff` removes the second mark, the stored `Processing`, the caller and both checks of rights. The span is due without the hint. One test goes too. Changed lines in `index_jobs.py` fall from 135 to 96. Keep `_reached_spans` and `sweep_can_yield`.
- **F-RP112-07.** The README's description of `due_work` does not name `overdue`.

## Answers

1. **Rights.** By reading, nothing is built that would not be allowed without the hint: tags, barrier epoch and binding are the normal ones. I found no hint in an answer, count or status line. **The SERIOUS CHALLENGE does not hold.** AC1 and D1 F-46.2 protect the content and existence of records. An observer sees only the order of spans that they may read, and D2 §8 requires that order.
2. **Fairness.** By reading: a failed hint gets the normal pause and isolation, and a barred one is left to the sweep. Rebuilds with a serving set ignore hints; others progress with each batch. So both end.
3. **Coverage.** By reading: exact ranges decide what is missing, so no span is skipped or built twice.
4. **Overdue.** The flag appears after 30 days and goes with the work. Paused retries count rightly (D4 §20). The reading of "open obligation" fits D2 §8.
7. **W-106.** Both can be true: the test depends on its neighbours. Alone it fails on the baseline: the second scope has no version 2, and `a_unbuilt` carries no number. Sibling tests make that scope ready. In my whole-module runs, baseline and P112 alike, it was refused with `index_not_due`: a sibling had left a stage and, I infer, a retry pause, so timing decides. I never saw it pass. P112 is not the cause.
8. The changed older tests only follow the code. My own faults: finding 05.

**Not examined:** version 2 in service, a live rotation under hints, Unix-socket tests, full size.
