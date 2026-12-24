# D4 0.85 · Amendment 7, draft 1: a size for T145 that can be run

24 December 2026 · SSDP 7.2.1 · D4, evidence only · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified, not yet reviewed.** It needs an outside review and the owner's ratification.

**Changes:** `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), the row T145 of §3. It is in force by D-209, with Amendments 1 to 6 (D-210 to D-212, D-214 to D-216). D4 0.85, the profile and the product stay as they are.

## Why

T145 asks for sequences of deletions, merges and summary rebuilds over F-ENV (100,000 records, 10 GiB), with 1,000 plans per sequence, each compared with the reference matcher. The scaling study of 24 December estimates about a year for that (`UPMS_Increment_16c_Full_Size_Scaling_2026-12-24.md`, F-FS7-04). The accepted parents ask for less: "sampled plans agree with an independently implemented brute-force matcher over the same population" (annex 6.32, T145; D2 1.18 §9.4). They fix neither the store nor the number of plans.

By D-217 a small version closes at increment 16 and the full size at increment 20. The row says neither what the small version must hold nor how the full size can be run.

**What makes it slow.** I timed single plans with a probe. It is no evidence, and nobody has checked it.

| Store | Product, no match | Product, 1 match | Product, all match | Reference, per plan |
| --- | --- | --- | --- | --- |
| 100 records of 512 bytes | 0.004 s | 0.01 s | 0.14 s | 0.15 s |
| 400 records of 512 bytes | 0.006 s | 0.02 s | 0.55 s | 0.58 to 0.62 s |
| 16 records of 119 KB | 0.005 s | 0.11 s | 1.7 s | 2.2 to 2.3 s |
| 64 records of 119 KB | 0.005 s | 0.12 s | 6.8 s | 9.0 to 9.2 s |

The figures are for a word or a phrase; the product's first plan took 0.4 to 0.6 s more, and a search for an issue number costs the reference less. The product's time grows with the records that match. The reference's time grows with the whole store, because it analyses every record again for every plan.

## Text

**T145.** The row reads:

> | T145 | RT3 | **Sequence.** Build and index a store. Append records and one rendering, so that some spans wait in the delta. Delete records from at least three segments, among them records that sampled plans would match. Then publish a merge that joins at least two segments, compare, publish a rebuild of every summary, and compare again. **(a) Mixed store:** the F-ENV records with ordinals 0 to 1,023 and 10,000 to 10,127, at least 12 deletions, 1,000 plans, with no limit on what a plan may match. **(b) Full F-ENV:** at least 100 deletions, 1,000 plans, each matching at most 100 records by the reference. **Plans, both parts.** Drawn from a recorded seed before the first comparison: 250 each of single words, phrases, combinations with an exclusion, and issue numbers. In each group at least 50 match nothing; some of these name a deleted record. The other plans together find a record in every segment that is published at the first comparison. **Reference.** The matcher of D2 §9.4, on every record of the population and for every plan. It may analyse a record once and judge all plans on that analysis. It uses no index, summary, posting or token of the product. | At both comparisons, production and the reference return identical exact groups, with identical cited ranges, over the same recorded set of spans. Production evaluates every segment. A comparison that is incomplete, skipped or stopped by a limit is a failure, not an agreement. The run records its seed, the number of plans per group, the segments before and after each publication, and the size set for the index allocation | Merged summary built from one input segment; a summary that omits one record's terms; a deleted record left in a merged segment |

Part (a) closes at increment 16 and part (b) at increment 20 (D-217). A run with fewer records or plans is a regression test and closes neither.

## Choices, proposed

| Choice | Value | Why |
| --- | --- | --- |
| Store of (a) | 1,024 small and 128 large records | At 256 spans per indexing batch this gives several segments, so there is something to merge and to prune wrongly. Both record sizes occur |
| Limit of 100 matches in (b) | 100 of 100,000 | The product analyses each matching record again, about 0.11 s for a large one. Broad plans are in (a) |
| Plans with no match | at least 200 of 1,000 | They cost little, and a match that should not exist shows there |
| Every segment is hit | yes | A summary that wrongly rules a segment out shows only in a plan that has a match there |
| One analysis per record | allowed | It changes the cost, not the independence |

## Expected cost, estimated

- **(a)** Up to about 3.5 hours of computing for the product's side of both comparisons, which can be split over processes, and about a minute for one pass of the reference. It is a closing run, not part of the daily suite.
- **(b)** 11 to 14 hours for the store and its two publications (the study's estimate), about 4 hours for one pass of the reference, which can be split, and a few hours for the product's 2,000 plans. **Not measured:** what it costs to open several hundred segments for each plan.
- The index of the full F-ENV is estimated at about 80 GiB, above the default allocation of 64 GiB (F-FS7-03). The run sets a larger one and records it.

## What is given up

- Over the full store no plan matches more than 100 records. A fault that shows only when a plan matches many records in many segments must show in (a).
- The number of sequences becomes one per part. The present row says "sequences" without a number.

## Not changed

T145 still tests agreement, not speed. Latency over F-ENV is W-27. The question which languages F-ENV's text should have (F-FS7-03) stays open for the next evidence revision.

## What would reopen it

A disagreement in (b) that (a) could not show; a pruning rule whose errors depend on the number of matches; another indexing batch size that leaves (a) with fewer than three segments.
