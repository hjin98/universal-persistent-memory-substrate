# UPMS Slice 1a-core · chunker · disposition of the Claude recheck of R2

23 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6), as integrator under D-147. It reads ratified text and changes none. The product owner may overrule it.

**Reviewed:** commit `6e48d69`. **Review:** `UPMS_Slice_1a_Core_Chunker_Claude_Recheck_R2_2026-12-23.md`, SHA-256 `3b50486acb0ccfc83697e3aa407bc19a6e6de89ee93ed7f26b480371377eca26`, **PASS**. F-CHR1-01 to -04 are closed. All three new findings are accepted; none blocks.

| Finding | Disposition |
|---|---|
| F-CHR2-01, a deletion never finishes while a segment of the earlier version 2 exists | **Repair before the owner is asked to accept the chunker.** No instance holds such a segment, so nothing is affected today. But a deletion that cannot finish is a serious failure, the repair is small, and it also covers any later change of an identity. The test covers deletion, correction and redaction. The integrator confirmed the cause by reading `similarity.vectors` and did not run the case. |
| F-CHR2-02, the count of skipped passages can be wrong | **Repair in the same round.** It is the author's "SERIOUS CHALLENGE". The integrator agrees with the reviewer: the text does not contradict itself, the code falls short of D4 §10.5. It needs a passage over 512 positions; at the real limits the bound is about 310. If the repair is not small, it becomes a recorded limit that must be lifted before any version with larger limits. |
| F-CHR2-03, rules without a test | **Repair in the same round:** the reviewer's inputs as fixed cases, a case for staged parts of an unknown identity, and new anchors for the three stale mutant entries. |

**When.** The repairs touch `similarity.py`, `index_jobs.py` and `search.py`. Round 4 of the search repairs is changing these files now, so the follow-up starts when that round is in. It is one small round, with a narrow review.

**The different hash.** `tests/test_increment16c8b_db.py` differs from the author's report because the integrator changed another test in that file at `faf359f` (T04 waits for a queued purge). The author's change was applied on top of it.

**The integrator's own comparison.** Product and reference gave the same ranges in 174,000 random texts at small limits and in 180 project files at the real limits (their first 60,000 characters). The same programs did report differences for R1.

**Not accepted yet.** The product owner is asked after the follow-up and the full suite on the merged code.
