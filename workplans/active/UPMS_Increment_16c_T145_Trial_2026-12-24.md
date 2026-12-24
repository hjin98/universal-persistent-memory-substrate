# UPMS increment 16c: trial of the proposed T145 row, part (a)

- Date: 24 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Method: SSDP 7.2.1. Base: export of commit 667c022. Amendments 1 to 6 bind.
- **The row under trial is Amendment 7, draft 1. It is proposed, not ratified. Nothing here is evidence, and no case is closed.**
- Only tests, the mutant list, `tests/README.md` and this report changed. `src` and `tools` are identical to 667c022, compared file by file.

## Result in short

- **Part (a) can be built and run.** Eight processes took 9 to 13 minutes each.
- **It failed.** 998 of 1,000 plans agree in both comparisons. Two are `incomplete` in both, so by the row they are failures. No comparison gave a wrong group or a wrong range. The cause is known (F-T145-01). The text must settle it, so I left the test failing.
- **The draft should change before the outside review.** Taken literally, it cannot be passed (F-T145-01, -02), and it can be passed by a run that proves little (F-T145-03 to -06).
- **Part (b) is feasible only with a fixed language tag.** With the product's own tags the reference alone would need one to two weeks of computing (F-T145-07).

## What was built

- `SequenceComparison` in `tests/test_increment16c8b_db.py` replaces the old T145 sequence. `tests/t145.py` holds the sizes, the plans and the reference. `UPMS_T145_PART` chooses `small`, `a` or `b`; `UPMS_T145_SHARE=k/n` divides the plans.
- **Order of events.** Index a first store. Append two batches and index them. Append the rest, which waits for E1 only. Delete. Merge in E1 and E2, compare, rebuild both, compare.
- **Deletions.** All but two are purged before the merge. The two lie in the two merge inputs and are deleted but not yet purged when the merge reads them.
- **Small part.** 88 records, 400 distinct plans, about 36 s. The old test took 78 s for 1,000 plans with many repeats.

**The reference.** `index_reference` is unchanged. The test keeps each record's analysis, so that one analysis serves all plans.
- The comparison is still the product's `verify_against_reference`. Its raw-truth check and its handling of pruning incidents therefore stay.
- A separate test compares the one-pass result with the plain matcher: 14 plans in 3 query languages, over English, Chinese and undetermined spans, a record of two spans and a rendering. Groups and ranges are equal, and each span is analysed once.
- Every plan is also judged by the reference alone before the first comparison. That settles how many match nothing.

**Stricter than the product's function.** `t145.fault` also rejects an answer read from the records' text in place of the index, and an answer given without summaries.

## The run of part (a)

Eight shares of 125 plans, each with its own store, nice 19, one English span per record. Load 5 to 13 on 32 cores.

| Phase | Wall time per process | Sum of 8 |
| --- | --- | --- |
| Capture and index 768 records | 99 to 118 s | 919 s |
| Append 384 records and 2 renderings | 38 to 57 s | 434 s |
| 12 deletions | 8 to 14 s | 107 s |
| Merge, E1 and E2 | 9 s | 71 s |
| Reference: analyse each record once | 14 s | 110 s |
| Reference: judge all 1,000 plans | 7 to 8 s | 61 s |
| Compare after the merge | 230 to 339 s | 2,292 s |
| Rebuild, E1 and E2 | 39 to 40 s | 314 s |
| Compare after the rebuild | 56 to 176 s | 948 s |

- **Memory and disk per process:** at most 452 MiB and 118 MiB.
- **Plans:** 250 per group, all distinct. No match: 62 words, 62 phrases, 66 exclusions, 62 issue numbers. Seed 164805.
- **Index allocation:** 64 GiB, the default.

| Spans per published segment | E1 | E2 |
| --- | --- | --- |
| Before the merge | 253, 254, 252, 128, 128 (129 more wait) | the same, and 129 |
| After the merge | 253, 254, 252, 254 | the same, and 129 |
| Before the rebuild | unchanged | unchanged |
| After the rebuild | 256, 256, 256, 256, 118 | the same |

| Product time per plan | After the merge | After the rebuild |
| --- | --- | --- |
| No match (252 plans) | 1.7 s | 0.23 s |
| 1 or 2 matches (664) | 1.5 s | 0.10 s |
| More than 100 matches (84) | 10.4 s | 9.5 s |

The product's side took 53 minutes of computing in all, not the 3.5 hours of the draft. **About 22 of them are the waiting spans:** each word plan reads all of them again.

**Is a divided run still the same test?** For everything that follows from the records, their order and the segments: yes. All eight runs report the same plan digest, deletions and content of every segment. Not for what depends on random identifiers, keys or timing, since each store sees an eighth of the plans. The row should therefore demand that every share finds a record in every segment. Here each share did, with at least 12 narrow plans per E1 segment and 1 per E2 segment.

## Findings

| No. | Finding | Evidence |
| --- | --- | --- |
| F-T145-01 (text; the test fails on it) | **One rendering makes plans for short numbers incomplete.** A rendering is one span. When its text mixes languages, as F-ENV's does, it is stored as `und`. There the analyzer cannot represent a number of one or two digits, and for an English plan no number at all. The product says so and does not guess, which is right. By the row it is a failure | Failed plans: `8 without fixture` and `11 without fixture`. Reproduced alone: only the rendering stays open, reason `atom_not_representable`. In the first small run, with English plans, 204 of 400 were incomplete |
| F-T145-02 (text) | **Spans that wait for E2 make every issue plan incomplete.** The row lets "some spans" wait and calls an incomplete comparison a failure | Probe with one waiting span: `rule_extraction_pending_or_unavailable`. I let spans wait for E1 only |
| F-T145-03 (text) | **"A summary that omits one record's terms" usually changes nothing in F-ENV.** Records r and r + 1 share a number. Captured by ordinal, 1,116 of 1,140 records have no term of their own in their segment. A run with common words only meets the row and shows none of these errors | Calculation over the plans of (a). I capture even ordinals first, then odd. Then all records have a term of their own, and the 1,000 plans show the omission for 629 of 1,140 records (55 %) |
| F-T145-04 (text) | **No comparison can see a deleted record in a merged segment.** The product drops it when it reads the segment. After a purge, no record is left that a merge could keep | Mutant `o8_t145_merge_keeps_a_deleted_record` fails only at a direct look into the segment, with a deletion that is not yet purged |
| F-T145-05 (text) | **A run can agree without using the index.** With a damaged summary or body the product reads the records' text and reports the segment as evaluated. After one wrong exclusion it stops using summaries, so later plans test nothing. "Production evaluates every segment" is also untrue for a segment that its summary rightly rules out | Mutant `o8_t145_index_never_used`: the product's own function says "agreement" for all 300 plans that use E1 |
| F-T145-06 (text) | **The row names no tier.** The issue plans use E2, the others E1. A merge in E1 alone leaves the issue plans without a merge. E2's summaries are never used to rule out a segment, so no plan can show an error in them | `src/upms/e2.py`, `lookup`. I merge and rebuild both |
| F-T145-07 (text, cost) | **The language tags are not fixed, and the draft mixes two settings.** Its times per plan come from one English span per record. Its 80 GiB of index come from the product's tags | The table below |
| F-T145-08 (reason in the draft) | "Several segments, so there is something to merge" is wrong. A merge takes two neighbours with at most 256 spans together, so full segments never merge. Only small appended batches do | `_merge_pair`, and the segments above |

**No product defect was found.** No SERIOUS CHALLENGE: the text is a draft.

### The two language settings, 48 large records

| | One English span per record | The product's own tags |
| --- | --- | --- |
| Spans | 48 | 192 |
| Size of the E1 bodies | 0.1 MiB | 35 MiB |
| Product, one match | 0.12 s | 0.96 s |
| Product, common word | 5.1 s | 1.0 s |
| Reference, per plan, after the analysis | 0.001 s | 0.11 to 0.17 s |

With the product's own tags the small part passes. Part (a) was tried once with a fortieth of the plans. It stopped before the first comparison, because the last E2 segment held no identifier, so no plan can match there. The reference took 395 s for 1,000 plans, and memory reached 1.7 GB.

## Growth with the segments, and part (b)

Median time per plan without a match:

| Published segments (2,048 records) | 8 | 32 | 128 | 512 |
| --- | --- | --- | --- | --- |
| E1 | 23 ms | 36 ms | 106 ms | 485 ms |
| E2 | 15 ms | 34 ms | 101 ms | 487 ms |

| Population (2 segments) | 512 | 5,120 | 25,600 | 99,840 |
| --- | --- | --- | --- | --- |
| E1 | 6 ms | 14 ms | 55 ms | 213 ms |
| E2 | 4 ms | 11 ms | 50 ms | 253 ms |

- Growth with segments is about linear: 0.5 to 1 ms for each small one. A full one costs roughly 1 to 2.5 ms, derived from few points.
- The populations above 512 are copies of spans in memory, not stored records.

**Part (b), estimated, one English span per record:**
- **Opening about 390 segments is no obstacle.** Together with the population it costs 0.5 to 1.5 s per plan, 15 to 50 minutes for 2,000 plans.
- **The waiting spans are the largest cost.** As built, about 145 large records wait. That is about 16 s for each of 750 plans, over 3 hours. Small waiting records would save it.
- **Reference:** 2.5 to 3 hours to analyse the records, then about 9 minutes per pass over 1,000 plans, about 5 passes. The kept analysis needs about 0.4 GB.
- **Index:** well under 1 GiB, not 80.
- The store and its publications: 11 to 14 hours by the scaling study, not measured again.
- **With the product's own tags:** about 65 GiB of index. The reference needs about 4 minutes per plan and pass, one to two weeks for all. Its analysis would not fit into memory, so it would have to go record by record.
- **At most 100 matches** is never tested. A single word that matches at most 100 records of F-ENV is a number, and it matches 2. All drawn plans of (b) match at most 2 (200 of them checked, without a store).

## Suggested wording

| Place in the row | Now | Suggested |
| --- | --- | --- |
| Store | "Build and index a store" | "Capture the records with one English span each, in an order in which records with neighbouring ordinals fall into different segments. Index them in E1 and E2" |
| Waiting | "Append records and one rendering, so that some spans wait in the delta" | "Append and index two batches that one merge can join, one of them with a rendering. Append further records and a second rendering. They wait for E1; their E2 extraction is complete" |
| Deletion | "Delete records from at least three segments" | Add: "One deleted record in each input of the merge is not yet purged when the merge runs; the other deletions are purged" |
| Merge | "publish a merge that joins at least two segments … a rebuild of every summary" | "publish a merge of two segments in E1 and one in E2 … a complete rebuild of both" |
| Plans | "250 each of single words …" | "1,000 **distinct** plans of undetermined language … Every number that stands alone in a plan has at least three digits, so that each analyzer rule in the store can represent it" |
| Hits | "find a record in every segment that is published" | "In every E1 segment, at least 10 plans match only through a term that one record of the segment holds. In every E2 segment that holds an identifier, at least one issue plan matches. A divided run meets this in every share" |
| Population | "over the same recorded set of spans" | "over the spans that the reference eligibility (§2.2) gives, which equal the spans that production searched" |
| Evaluation | "Production evaluates every segment" | "Every segment is answered from its own postings or ruled out by its own intact summary. An answer read from the records' text in place of an indexed segment, or given after summaries were switched off, is a failure" |
| New check | none | "No segment made by the merge or the rebuild names a deleted record. The summary of each published E1 segment holds exactly the terms that the reference finds in its records" |
| Division | none | "The comparisons may be divided over processes with their own stores, if plans, deletions and the content of all segments are recorded and equal" |
| Part (b) | "each matching at most 100 records" | "each matching at most 100 records; at least 50 are alternatives of numbers that match 50 to 100. The records that wait for E1 are small" |

- The check of the summaries finds every omitted record, not 55 % of them. It is not built.
- "Expected cost": (a) about 1 hour of computing for the product's side; (b) as above. Drop the larger allocation.
- "Choices", first line: replace the reason (F-T145-08).

**For the owner of the text:** are short numbers excluded from the plans, or does a comparison pass when production reports exactly the spans that it cannot represent? I suggest the first. The test then needs one more line: draw the number in that form from 100 on.

## Mutants

All fail in the small part, at the intended assertion.

| Mutant | Fails because |
| --- | --- |
| `o8_t145_merged_summary_of_one_input` | A wrong exclusion is found after the merge |
| `o8_t145_summary_omits_one_record` (one in each segment) | The same |
| `o8_t145_merge_keeps_a_deleted_record` | Two deleted records are in the merged segment |
| `o8_t145_one_segment_ruled_out` | A wrong exclusion is found after the merge |
| `o8_t145_index_never_used` | No answer came from the index |

Eight older mutants that name T145 tests were run again; all fail. Anchors: 2,288 definitions, 0 invalid. After the first wrong exclusion the product stops using summaries. So these runs do not show how many plans would have found it.

## Runs and changes

- `IndexSequenceCases` (5 tests) and `SequenceComparison` (1) pass at the default size, after the last change. The rest of the suite was not run. No test here needs Unix sockets.
- **After the run of part (a)** I changed in `tests/t145.py` a comment and the layout of one print statement. The plans are the same.
- **My own errors on the way.** I first wrote that every rendering is stored as `und`. A probe showed that this is so only for mixed text; comment and README are corrected. The first draw for the small part asked for more distinct plans than 40 records allow.
- **Not checked:** part (b), any store above 2,048 records, the product's comparisons in (a) with its own tags, faults that need concurrent writers, and recovery after a crash.
- The T145 sequence moved to a class of its own. Lists that name `IndexSequenceCases` for it need the new name.

## Closing questions

**Material findings.** F-T145-01 to F-T145-08. No agents were launched.

**Realized results.** Yes: the runs above, none of them gate evidence. Examined: agreement of groups and ranges, segments before and after each publication, time, memory, disk, and what each named wrong behaviour does. Not examined: see "Not checked". Materiality: what would make the row impossible to pass, let it pass without proof, or change its cost by a factor of two.

**Variants.** Three settings of the small part (40 records and 200 plans; 88 and 400; the same from ordinal 100 on). Two plan languages (`en`, then `und`), changed after 204 incomplete results. Two tag settings. One assertion was relaxed for the probe setting only. Part (a) ran once with a fortieth of the plans and once in full. Between them only the assertion for the probe setting changed; the plans have the same digest. Nothing was changed after the two failures except the comment and the print statement named above. No data was held out. Lineage: one author, one session.

**Accepted authority relied on.** Evidence 1.89 §2.2 (reference matcher, reference eligibility) and the T145 row, D4 0.85 §9, D-217. For recorded tensions I read the scaling study, its integration check and the draft. Found there: F-FS7-03 and F-FS7-04 (asserted by Claude, unreviewed). Not searched: the issue tracker, other branches, earlier revisions, and D2 1.18 and annex 6.32, which are not in this tree; I know them only as the draft and the study quote them.

## Changed files (SHA-256)

- `tests/t145.py` (new): `c6bd4323aeb891bb040bdb6d5115f2918e9227fb65797a0296645822db3cf1ef`
- `tests/test_increment16c8b_db.py`: `114aa55561c5b7b1881f4db231988eb431d2968a4a0ada6c1d606615ddd83c22`
- `tests/review_mutants.py`: `98361dc34fe2f8eeaff957038e772f0c7f602284737de6ac0836e912a614302c`
- `tests/README.md`: `387f5a47f6339d78b38fa9205117e97edc4ba7744f6075508053e207afc5bff4`

Logs and probe scripts: the log folder `c8`. In the run of part (a) `tests/t145.py` had the hash `f2471d97066f3bd9757d54933323f2fb0b2008ef6306f6dcc6c713fd49edbb48`; the test file was the present one.
