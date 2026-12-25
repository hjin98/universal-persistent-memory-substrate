# D4 0.85 · Amendment 7, draft 3: a size for T145 that can be run

25 December 2026 · SSDP 7.2.1 · D4, evidence only · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified and not reviewed.** It needs an outside review and the owner's ratification. It replaces draft 2 (SHA-256 `349dd0881a3fbfde48b2447524a6abb6a06b9cfd106284b49530337038b21057`).

**Changes:** `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`): the row T145 of §4.3 and one note below that table. The text is in force by D-209 with the amendments listed at the end. No file is edited. "Old" is the exact text, found once in the named file.

## Why

T145 asks for 1,000 plans per sequence over F-ENV (100,000 records, 10 GiB), each compared with the reference matcher. The scaling study estimates about a year for that (F-FS7-04), because the reference analyses the whole store again for each plan. The accepted parents ask for sampled plans over the same population and fix neither the store nor the number of plans (annex 6.32, T145; D2 1.18 §9.4). By D-217 a small version closes at increment 16 and the full size at increment 20.

## Text

**1. The row T145.** Old:

> | T145 | RT3 | Run sequences of deletions, merges and summary rebuilds over F-ENV; sample 1,000 plans per sequence | Production and the reference matcher return identical exact groups over the same population | Merged summary built from one input segment |

New:

> | T145 | RT3 | Run the sequence of note T145 in three parts: **(a) mixed sizes**, **(b) the full F-ENV**, **(c) the product's own language tags** | At both comparisons, production and the reference return identical exact groups with identical cited ranges, for every plan. The checks of note T145 on segments, summaries and postings hold | Merged summary built from one input segment; a summary that omits one record's terms; a deleted record left in a merged segment; one segment wrongly ruled out; an index that is never used; a merge that drops a record from the index; postings that omit one record; a product that judges every record by its text |

**2. Note T145** is added after the last row of that table, before the heading "### 4.4 Overview and coordination":

> **Note T145.**
>
> **Parts.**
>
> | Part | Records | Language | Deletions, at least | Plans | Closes at |
> | --- | --- | --- | --- | --- | --- |
> | (a) | F-ENV ordinals 0 to 1,023 and 10,000 to 10,127 | one English span per record | 12 | 1,000, with no limit on matches | 16 |
> | (b) | all of F-ENV | one English span per record | 100 | 1,000, each matching at most 100 records | 20 |
> | (c) | F-ENV ordinals 100 to 187, with an indexing batch of 16 spans | as the product detects it | 6 | 400, with no limit on matches | 16 |
>
> **Sequence.** Capture the records in an order that puts neighbouring ordinals into different segments, and index them in E1 and E2. Append and index two batches that one merge can join, one of them with a rendering. Append further small records and a second rendering; they wait for E1, and their E2 extraction is complete. Delete records from at least three segments. One deleted record in each input of the merge is not yet purged when the merge runs; the other deletions are purged. Publish a merge of two segments in E1 and one in E2, and compare. Publish a complete rebuild of both, and compare again.
>
> **Plans.** Distinct, of undetermined language, drawn from a recorded seed before the first comparison: a quarter each of single words, phrases, combinations with an exclusion, and issue numbers. In each group at least a fifth match nothing, and some of these name a deleted record. Every single word or number in a plan has at least three characters, so that each analyzer rule can represent it.
>
> - In every E1 segment that is published at either comparison, at least one plan matches only through a term that a single record of the segment holds; in (a) and (b) at least ten do.
> - In every E2 segment that is published at either comparison and holds an identifier, at least one issue plan matches. In (b) an issue plan may join up to twelve issue numbers as alternatives.
> - In (b) at least 130 of the combinations with an exclusion hold alternatives and match 50 to 100 records.
> - In (c) at least five plans match a span of each analyzer rule (English, Chinese, fallback) through a word that they contain, not only through an exclusion.
>
> **Reference.** The reference matcher of §2.2 judges every plan on every span that the reference eligibility of §2.2 gives. These spans equal the ones that production searched. The matcher may analyse a record once and judge all plans on that analysis. It uses no index, summary, posting or token of the product.
>
> **What counts as agreement.** In every published segment the product takes the records to confirm from that segment's own postings, or it rules the segment out by its own intact summary. A comparison is a failure when it is incomplete, for whatever reason, skipped or stopped by a limit; when an eligible span was not searched; when summaries have been switched off; or when the product reads the text of a record in a published segment that the plan, taken without its exclusions, does not match. The test observes these reads itself. A rendering and its original count as one record. A plan that offers an exclusion as an alternative is exempt from the rule on reads.
>
> **Segments, summaries and postings.** After the merge and after the rebuild, no published segment names a deleted record. After the merge exactly the last appended records and the second rendering are outside the published E1 segments, and no record is outside those of E2. After the rebuild no record is outside either. The summary and the postings of every published segment, in E1 and in E2, hold exactly the terms or identifiers that the reference finds in the segment's records, the postings with their positions. To name a term the check may use the product's key and key function.
>
> **Record.** The seed, a digest of the plans, the plans per group, the deletions, and the content of every segment before and after the merge and the rebuild. The comparisons may be divided over processes that each build their own store. Then all shares run the same product and test, each share is present once and passes, and all these records and the reference's matches are equal. Every share meets the conditions under "Plans" on matches in segments; in (b) all shares together meet them.

A run with fewer records or plans is a regression test and closes no part.

## History

| Point | Change from draft 2 |
| --- | --- |
| F-T145-09, -10; 7-2 | Draft 2's plan rules for (b) could not be met. Now 130 alternatives, twelve issue numbers in a plan, and all shares together |
| F-T145-11; 7-3 | Reads are judged by what the plan matches, and the test observes them itself |
| F-T145-12, -13; 7-1 | Summaries **and postings**, E1 **and E2**; which records are outside the segments |
| F-T145-14 to -18; 7-4, 7-5 | Each analyzer rule is needed in (c); three characters; ordinals 100 to 187; the group of the alternatives; matches after the rebuild too; what a divided run is |
| F-T145-19 | **The product changes here, not the text:** E2 will renew an expired index key as E1 does, also while it decodes and confirms. T145 cannot close before that code is built and reviewed: until then an incomplete answer can come at any time, most likely in (b) |
| Corrected | The row stands in §4.3; draft 2 said §3 |

F-T145 numbers are from the two trials, 7-1 to 7-5 from a critical reading by the same model family. Neither is an independent review.

**One addition of this draft:** the rule on reads also covers plans with an exclusion. The trial's report left them out, and with them the 130 broad plans of (b); its test already checks them.

## What the owner should know: the trial

**No evidence.** The trial ran a test of draft 2, with the plan numbers changed as below, on the product without Amendments 8 to 10.

- **(a) and (c) passed** in full.
- **(b) at a tenth of its store failed by the rule:** two of 2,000 comparisons were incomplete. No answer was wrong. The probable reason, not proven, is a cached index key whose 60 s ended during the work.
- **(b) in full was not run.** It is estimated at 26 to 40 hours in one process. How the product's cost grows with the number of segments is the uncertain part.
- **The numbers 130 and twelve** were chosen with the reference alone, before any run of (b) in full, so that the plan rules can be met. The reason was that a run of the tenth with 70 alternatives and three numbers had missed a rule. Over all 100,000 records at least 12 plans then find each E1 segment and at least 2 each E2 segment, at the poorer of the two comparisons.
- **Amendment 10 changes the analyzer** for Chinese text whose script cannot be told. (c) holds such text, so its result must be won again with the new analyzer.

## Choices, proposed

| Choice | Value | Why |
| --- | --- | --- |
| Store of (a) | 1,024 small and 128 large records | At 256 spans per batch: three full segments, two appended batches that can merge, and spans that wait |
| Limit in (b) | 100 matches | The product analyses each matching record again, about 0.11 s for a large one. Broad plans are in (a) and (c) |
| English tags in (a) and (b) | yes | With the product's tags of the trial, the reference alone would need one to two weeks for (b). Not measured with Amendment 10 |

## What T145 does not cover

- **No plan has a stated language.** A probe with 40 English plans over the English spans of (c) agreed; it is not part of the case.
- **No ranking, no concurrent writers, no crash.**
- One sequence per part. In (b) no plan matches more than 100 records, and only the English analyzer meets the full size.
- That the product reports a word of one or two characters as incomplete, where a rule cannot represent it.
- Speed. Latency over F-ENV is W-27.

## What would reopen it

A disagreement in (b) that (a) could not show; a pruning rule whose errors depend on the number of matches; another indexing batch size that leaves (a) with fewer than three full segments; another text of F-ENV (F-FS7-03).

## Bound texts

| Text | File | SHA-256 |
| --- | --- | --- |
| Evidence 1.89 (D-209) | `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| D4 0.85 (D-209) | `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| Annex 6.32 (D-206) | `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| D2 1.18 (D-208) | `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| Amendment 1 (D-210) | `UPMS_D4_0_85_Amendment_1_2026-12-23.md` | `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820` |
| Amendment 2 (D-211) | `UPMS_D4_0_85_Amendment_2_Draft_4_2026-12-23.md` | `2ab45d85ae7f554bb49e78e1e6ce75930690cef3c8b631f47a1cee99764e7c9c` |
| Amendment 3 (D-212) | `UPMS_D4_0_85_Amendment_3_Draft_4_2026-12-23.md` | `62ecb59b56471b890db9d2a37e4b0814bf34c61eb8ef6fbb3849514dc76af826` |
| Amendment 4 (D-214) | `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` |
| Amendment 5 (D-215) | `UPMS_D4_0_85_Amendment_5_Draft_4_2026-12-24.md` | `89d6ffb651de1db49183c12db98289339b2d10816acf33188c0234de530a49af` |
| Amendment 6 (D-216) | `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` |
| Amendment 8 (D-219) | `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` |
| Amendment 9 (D-220) | `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` |
| Amendment 10 (D-221) | `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` |
| D-217, the owner's decision on full sizes | `UPMS_Owner_Decision_Full_Size_Runs_2026-12-24.md` | `23267587b6f904877eb7e0618f1cb4c9785f1c21d66662fda170985f214d5879` |
| Scaling study (F-FS7), no authority | `UPMS_Increment_16c_Full_Size_Scaling_2026-12-24.md` | `0f19045e4d9f461c57480e8a9c87c581b9adaef83d75b6d7f33d2edf589159e1` |
| First trial, no authority | `UPMS_Increment_16c_T145_Trial_2026-12-24.md` | `4810adf133330a61836aa11078944749f790c2c831f4891a6c0930054fba2fff` |
| Second trial, no authority | `UPMS_Increment_16c_T145_Trial_2_2026-12-24.md` | `48a422477985761fd5d3ceba44fcc09068a2453190df4788f92c5e7aff0ad592` |
| Critical reading (7-1 to 7-5), no authority | `UPMS_Amendments_7_8_Pre_Review_Same_Family_2026-12-24.md` | `7dafa6061e65c2a33dcc504f54df04cf1a79c72102b3f49a232ca79c7f0d98a6` |
