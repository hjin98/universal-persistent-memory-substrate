# UPMS increment 16c · P112 (round 2) and P113 · Review by the lead · 28 December 2026

Reviewer: Claude (Opus 5.6), the lead; another model family than the author of both pieces (Codex). SSDP 7.2.1. I read both source differences whole and the reports, and ran `test_p86` (48 tests) and `test_index_rebuild_db` (106 tests, on round 2 of P112 with the repair below) on TCP. No acceptance.

**P112, round 2: PASS after one repair by the lead.** F-RP112-01 to -07 are answered. One new finding:

- **F-RP112-08, limit, repaired.** A batch held only the first note that a search had reached. One search that reached 60 short notes led to 60 batches and 60 parts in each of the three tiers (6 to 8 seconds in all for each tier). It now takes further reached notes, each whole, until the batch is full: one part (1 to 2 seconds). Test `test_W103_the_notes_that_one_search_reached_share_a_batch`, fault `p112_one_note_in_each_batch`.

What stays: overdue work of the embedding tier is known only from the start of the service (F-RP112-03); the answer says "at least".

**P113: PASS.** It repairs F-B84-01, -02, -04, -06, -07 and -09. The author agrees that F-B84-03 and -05 need no change and found no path that uses a failed load. F-B84-08 stays open as a limit. One simplification by the lead: tokens of the form before this change get no treatment of their own, because no store of that code is in use. They are refused as changed.

**Limits of this review.** By reading, except for the tests named. Later runs of the merged state are recorded with that state. The two edits of the lead need a look by another model family.

**Material findings:** F-RP112-08. **Realized results:** the two test modules and one measurement on a synthetic store of 61 notes; not examined: a live service, full size, a key rotation under hints. **Variants:** two forms of the batch, the second chosen after the measurement. **Recorded tensions:** none searched; no judgment rests on D1 or D2 beyond D2 §8 as quoted in the order.
