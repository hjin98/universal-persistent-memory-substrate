# UPMS Slice 1a-core, increment 16c-2 (product remainder): independent review, round three (confirmation)

**Reviewer:** Claude Opus 5.5 (Anthropic), 4 December 2026. **Author of the code:** GPT-6.2 Sol (OpenAI). **Governing protocol:** SSDP 7.2.1. This is a review record; it accepts nothing.

**Subject:** commit `17ed6a3a06ac5d65f81522be31a0cc37bef74435` on `upms-increment-16c`, read as its diff from `196442b` in `src` and `tools`. Round two: `workplans/active/UPMS_Slice_1a_Core_Increment_16c2_Claude_Independent_Review_2.md`.

**Authority:** D4 0.77, evidence 1.79, D2 1.18 and core 6.34 (D-208), annex 6.32 (D-206). I checked D4 0.77 only for the rule cited below.

## Verdict: NO-PASS, for one small defect

All six round-two findings are closed. **One new finding blocks:** a retried span can stay indexed twice, which makes search ranking wrong. The repair is small.

**SERIOUS CHALLENGE:** none.

## Blocking

### F-16C2-R3-01. A span retried during a rebuild stays covered by two segments, and ranking counts it twice
`src/upms/index.py:141-163` (`coverage`); `src/upms/index_jobs.py:713, 940` · **demonstrated**

A rebuild retires only segments that end at or before its cut. A retried span from before the cut and a new arrival can share one segment, which ends after the cut and so stays beside the rebuilt one.

- **Reproduction (`q_twice.py`):** one read of a span fails. The owner's rebuild starts. A new text arrives, and the retry is indexed with it. The rebuild finishes.
- **Result at rest, with no work left:** two segments cover the span. The ranking statistics report 7 documents of 6 and double the span's term counts (`beta` 4 instead of 2). Later arrivals do not correct it. Another owner rebuild does.
- **How common:** 120 of 600 tier checks in the random run with failures. Round two's run, without failures, had none.
- **What stays right:** exact matches, similarity results, and deletion, which reaches both copies.
- **Broken rule:** D4 0.77 §10.3: BM25's "document frequencies and lengths are counted over the caller's eligible spans only". `6a333a8` gave each span to one segment.
- **Smallest repair:** in `index.coverage`, give a span to the first compatible segment that covers it and skip it in later ones. Test it with this reproduction.

## Round-two findings

| Finding | Result at `17ed6a3` |
| --- | --- |
| F-16C2-R2-01 | **Closed.** Store directories away during a rebuild: the served segments stay (10 of 10 spans covered), and the rebuild completes afterwards |
| F-16C2-R2-02 | **Closed.** The 1,000,000-byte capture: 958 vectors in 4 jobs with the real model, none missing or doubled, the later note served. Read errors and unusable keys no longer stop the sweep |
| F-16C2-R2-03 | **Closed.** Commit lock per 1-span append: 7 to 11 ms at 2,001 spans, 8 to 15 ms at 12,002 (before: 248 to 263 ms) |
| F-16C2-R2-04 | **Closed.** With one unreadable span, 12 of 12 merges succeeded and the count stayed at 18 segments |
| F-16C2-R2-05 | **Closed** by reading: such attempts are recorded as `failed` or `partial`, and no empty segment is published |
| F-16C2-R2-06 | **Closed** by reading and by Sol's test: the sweep may run a rebuild when nothing can serve |

## The new mechanisms

- **Memoized authorization: safe (reading).** The decision is kept for one revision, one caller and one read-only snapshot, inside one constructor. It cannot outlive a permission change, purge or restriction. Released items are authorized again (`release.py:236`).
- **Saved scan position and retry list: sound.** After 5 seeds and 200 steps with 30% read failures at times, no span was left unindexed in any tier.
- **Retry delays:** they grow from 1 to 256 s and never end, and an owner rebuild clears them.
- **Deletion reaches every body.** The large capture's vectors, spread over several segments, were all gone after its purge. In the random run no purged record appeared in any stored E1 or A body.
- **Lease renewal and the recheck at binding:** no defect found.

## Recorded limits, not blocking

- **One unreadable record keeps a version change from finishing.** After an analyzer version change with one such record, no new segment was served: 11 of 11 spans were scanned at every query, and new spans were not indexed. It recovered once the record could be read. Exact answers stay right until the work budget ends them. **Repair this before the first version change:** when nothing compatible serves, switch to the staged set and leave the failing span in the delta.
- **The same record holds an owner's rebuild open**, and merging waits for it. The count grew to 28 segments after 25 arrivals.
- **Search:** 2.7 s at 12,002 spans (10.8 s in round two), above the 2 s budget. Planned for the next round. No correctness problem found.
- **Scheduling poll:** 30 ms at 2,001 spans and 25 ms at 12,002. I saw no growth in this range.

## What ran, and what did not

All on PostgreSQL over loopback TCP, one database test process at a time, `nice -n 19`, on a loaded host. Scripts and logs are beside this file: `q_poison`, `q_long3`, `q_random3`, `q_twice`, `q_cmp3`. `q_random3` and `q_cmp3` use stub vectors.

**Not covered:** the test suites and the mutants (Sol's results are claims here), HC-1(c) and the tracer change, separate worker processes, a daemon restart, a 10 MiB capture, and embedding version 2 under the new continuation code.

## Closing answers

- **Material findings:** F-16C2-R3-01 and the limits above. No agents were launched.
- **Null envelope:** synthetic development evidence, no gate evidence. Examined: the source diff and the cases above. Not examined: the list above.
- **Variants:** no analysis variants. The probes are round two's, adapted to the new interface; no held-out data.
- **Recorded tensions with D1/D2:** no new search this round. Round one's keyword search covered owner questions, reviews, both READMEs and the semantic history; D-206 has since ratified the delta and sweep rules. I did not search the D-208 texts. External issue services and private owner conversations were out of reach.
