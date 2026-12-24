# D4 0.85 · Amendment 7, draft 2: a size for T145 that can be run

24 December 2026 · SSDP 7.2.1 · D4, evidence only · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified, not yet reviewed.** It needs an outside review and the owner's ratification. It replaces draft 1 (`UPMS_D4_0_85_Amendment_7_Draft_1_2026-12-24.md`), which nobody outside this model family has reviewed.

**Changes:** `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), the row T145 of §3 and one note below its table. It is in force by D-209, with Amendments 1 to 6 (D-210 to D-212, D-214 to D-216). D4 0.85, the profile and the product stay as they are.

## Why

T145 asks for sequences of deletions, merges and summary rebuilds over F-ENV (100,000 records, 10 GiB), with 1,000 plans per sequence, each compared with the reference matcher. The scaling study estimates about a year for that (`UPMS_Increment_16c_Full_Size_Scaling_2026-12-24.md`, F-FS7-04), because the reference analyses the whole store again for each plan. The accepted parents ask for less: "sampled plans agree with an independently implemented brute-force matcher over the same population" (annex 6.32, T145; D2 1.18 §9.4). They fix neither the store nor the number of plans. By D-217 a small version closes at increment 16 and the full size at increment 20.

**A trial of draft 1** (`UPMS_Increment_16c_T145_Trial_2026-12-24.md`, SHA-256 `4810adf133330a61836aa11078944749f790c2c831f4891a6c0930054fba2fff`) ran part (a) in 9 to 13 minutes on eight processes. 998 of 1,000 plans agreed; two could not be completed, for a reason in the text. It found eight weak points in the text, F-T145-01 to -08. Two of them would have let a wrong product pass (-04, -05). The trial is no evidence.

## Text

**1. The row T145** reads:

> | T145 | RT3 | Run the sequence of note T145 in three parts: **(a) mixed sizes**, **(b) the full F-ENV**, **(c) the product's own language tags** | At both comparisons, production and the reference return identical exact groups with identical cited ranges, for every plan. The checks of note T145 on segments and summaries hold | Merged summary built from one input segment; a summary that omits one record's terms; a deleted record left in a merged segment; one segment wrongly ruled out; an index that is never used |

**2. Note T145** is added below that table:

> **Note T145.**
>
> **Parts.**
>
> | Part | Records | Language | Deletions, at least | Plans | Closes at |
> | --- | --- | --- | --- | --- | --- |
> | (a) | F-ENV ordinals 0 to 1,023 and 10,000 to 10,127 | one English span per record | 12 | 1,000, with no limit on matches | 16 |
> | (b) | all of F-ENV | one English span per record | 100 | 1,000, each matching at most 100 records | 20 |
> | (c) | 88 F-ENV records of 512 bytes, with an indexing batch of 16 spans | as the product detects it | 6 | 400, with no limit on matches | 16 |
>
> **Sequence.** Capture the records in an order that puts neighbouring ordinals into different segments, and index them in E1 and E2. Append and index two batches that one merge can join, one of them with a rendering. Append further small records and a second rendering; they wait for E1, and their E2 extraction is complete. Delete records from at least three segments. One deleted record in each input of the merge is not yet purged when the merge runs; the other deletions are purged. Publish a merge of two segments in E1 and one in E2, and compare. Publish a complete rebuild of both, and compare again.
>
> **Plans.** Distinct, of undetermined language, drawn from a recorded seed before the first comparison: a quarter each of single words, phrases, combinations with an exclusion, and issue numbers. In each group at least a fifth match nothing, and some of these name a deleted record. A number that stands alone in a plan has at least three digits. In every E1 segment that is published at the first comparison, at least one plan matches only through a term that a single record of the segment holds; in (a) and (b) at least ten do. In every E2 segment that holds an identifier, at least one issue plan matches. In (b) at least 50 plans are alternatives that match 50 to 100 records.
>
> **Reference.** The reference matcher of §2.2 judges every plan on every span that the reference eligibility of §2.2 gives. These spans equal the ones that production searched. The matcher may analyse a record once and judge all plans on that analysis. It uses no index, summary, posting or token of the product.
>
> **What counts as agreement.** Every published segment is answered from its own postings, or ruled out by its own intact summary. A comparison is a failure when it is incomplete, skipped or stopped by a limit; when an answer for an indexed segment is read from the records' text; or when summaries have been switched off.
>
> **Segments and summaries.** After each publication, no segment that it made names a deleted record. The summary of every published E1 segment holds exactly the terms that the reference finds in the segment's records.
>
> **Record.** The seed, a digest of the plans, the plans per group, the deletions, and the content of every segment before and after each publication. The comparisons may be divided over processes that each build their own store, if all these are equal and every share meets the conditions under "Plans" on matches in segments.

A run with fewer records or plans is a regression test and closes no part.

## What changed from draft 1

| Finding | Repair |
| --- | --- |
| F-T145-01: a number of one or two digits cannot be judged in a span of undetermined language, and the product says so | Such numbers do not stand alone in a plan |
| F-T145-02: any span that waits for E2 makes every issue plan incomplete | Spans wait for E1 only |
| F-T145-03: neighbouring F-ENV records share a number, so a lost record often went unnoticed | The order of capture, the rule on terms that a single record holds, and the direct check of the summaries |
| F-T145-04: no comparison can see a deleted record left in a merged segment | A direct look into the segments, with deletions that are not yet purged |
| F-T145-05: a run could agree without using the index | "What counts as agreement" |
| F-T145-06: no tier was named | E1 and E2, both merged and rebuilt |
| F-T145-07: the language tags were not fixed, and the costs mixed two settings | One English span per record in (a) and (b); the product's own tags in the new part (c) |
| F-T145-08: a wrong reason for the store size | Corrected below |

## Choices, proposed

| Choice | Value | Why |
| --- | --- | --- |
| Store of (a) | 1,024 small and 128 large records | At 256 spans per batch: three full segments, two appended batches that can merge, and spans that wait. Both record sizes occur |
| Limit of 100 matches in (b) | 100 of 100,000 | The product analyses each matching record again, about 0.11 s for a large one. Broad plans are in (a) and (c) |
| One analysis per record | allowed | It changes the cost, not the independence |
| English tags in (a) and (b) | yes | With the product's own tags the reference alone would need one to two weeks for (b), and the index about 65 GiB. The other analyzers are in (c) |

## Expected cost, estimated from the trial and the study

- **(a)** a little over an hour in one process, most of it the product's side; 9 to 13 minutes on eight.
- **(b)** 11 to 14 hours for the store and its two publications, 2.5 to 3 hours for the reference's analysis, and one to two hours for the plans. Opening some 390 segments for each plan costs 0.5 to 1.5 s, extrapolated from up to 512 small segments. The index stays well under the default allocation.
- **(c)** about a minute.

**Not built yet:** the check that each summary is exact, the plans with 50 to 100 matches, and the plan rules for part (c). The trial passed a small part with the product's own tags, before this text existed.

## What is given up

- Over the full store no plan matches more than 100 records. A fault that shows only with many matches in many segments must show in (a).
- The full store is indexed with the English analyzer only. A fault of the other analyzers that shows only at size is not found here.
- Plans for a number of one or two digits are left out. That the product reports such a comparison as incomplete is not checked by T145.
- One sequence per part. The present row says "sequences" without a number.

## Not changed

T145 still tests agreement, not speed. Latency over F-ENV is W-27. Which text F-ENV should hold (F-FS7-03) stays open for the next evidence revision.

## What would reopen it

A disagreement in (b) that (a) could not show; a pruning rule whose errors depend on the number of matches; another indexing batch size that leaves (a) with fewer than three full segments.
