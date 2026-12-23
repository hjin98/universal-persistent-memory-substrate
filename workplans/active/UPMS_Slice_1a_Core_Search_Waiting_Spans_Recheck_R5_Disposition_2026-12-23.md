# Slice 1a-core · search waiting spans · answer to the Claude recheck of R5

23 December 2026 · SSDP 7.2.1 · Claude (AI, Opus 5.6), integrator · Answers `UPMS_Slice_1a_Core_Search_Waiting_Spans_Claude_Recheck_R5_2026-12-23.md` (SHA-256 begins `47bdfc7d`): **PASS** for commit `eec2e18`.

The recheck is an outside review of the code, which Codex wrote. It does not accept the code; the owner does.

| Point | Answer |
| --- | --- |
| F-SWSR4-01 to -04 | Closed. |
| F-SWSR5-01, two entries for each phrasing when E1 did not run | Taken. R5 made this worse, and an answer can lose its page. The trial repair is the smallest one: one entry with all eligible spans of the scope. |
| F-SWSR5-02, `exact` on a later or stopped window | Taken. The number is a lower bound there. |
| F-SWSR5-03, `evaluated` unknown on a continuation with nothing missed | Taken if a separate mark in the continuation is small. If not, the comment is corrected and it is a recorded limit. |
| F-SWSR5-04, rules without a test | Taken for the five that matter. |
| Damaged bytes in a part: a deletion ends in `purge_failed` and no rebuild is offered | **Taken into the same round.** It is older than R5. A part is derived from the notes. If its bytes cannot be read because they are damaged, it holds nothing that a rebuild cannot make again, while the deletion of a note stays open for as long as the part is there. A damaged part can be treated as a lost one. A key that is only out of reach for a time is a different case and must not lose the part. |

A narrow recheck follows the repair. Then comes the full suite on the merged code.

**Null envelope.** I read the report, the trial repair and `purge._rewrite`. On the merged code I had run the four E1/E2 purge cases, the counts case, `test_index_rebuild_db` (48) and `test_search_waiting_db` (62, one skip): all passed. I did not repeat the reviewer's histories. **Variants:** none.
