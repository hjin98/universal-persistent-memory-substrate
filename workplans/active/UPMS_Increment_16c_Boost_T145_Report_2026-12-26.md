# UPMS increment 16c: test T145, parts (a) and (c)

- Date: 26 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Method: SSDP 7.2.1. Base: snapshot F71 of the merged code. Text: row and note T145 of evidence 1.89 as Amendment 7 leaves them (D-222), analysis versions E1 "2" and E2 "2" (Amendments 10 and 12). Only tests, the mutant list and `tests/README.md` changed, not the product.

## Result

- **(a) passed at full size, in one run:** 1,000 plans agreed at both comparisons, for each route and in the exact groups.
- **(c) passed at full size, in one run:** 400 plans agreed at both comparisons.
- **(b) was not run and is not ready.** It closes at increment 20. The sequence, the reference and all comparisons are shared; its joined issue numbers, its 130 alternatives and its candidate cap are not built, and the test refuses to start it.
- **No wrong answer of the product was found.**
- The suite runs a small part (56 records, 160 plans). **It is a regression test at reduced size and no pass of the row.** The mutants use it.

## Sizes and times

| | (a) | (c) | small |
| --- | --- | --- | --- |
| Records (small + large) | 1,152 (1,024 + 128) | 88 | 56 |
| Plans, deletions | 1,000, 12 | 400, 6 | 160, 6 |
| E1 segments before the merge, after it, after the rebuild | 18, 17, 18 | 22, 21, 21 | not recorded |
| Lawful prunes at the two comparisons | 13,338 and 14,749 | 6,099 and 6,078 | 1,334 and 1,416 |
| Matching spans, summed over the plans | 11,125 each | 1,627 each | 891 each |
| Plans that match nothing | 248 | 100 | 40 |
| Fewest plans that find an E1 segment through one record's term | 36 and 11 (10 needed) | 17 and 16 (1 needed) | 9 and 8 |
| Most records matched by one plan | 1,140 (over 100 needed) | 82 | 50 |
| Plans matched through English, Chinese, fallback rule | not asked | 136, 9, 5 (5 needed) | 46, 9, 5 |
| Ranking gaps | 0 and 1 | 0 | 0 |
| Time | 26 min | 2.6 min | 1.7 min |
| Peak memory of the test process | 278 MiB | 225 MiB | 213 MiB |

The seed is 164805 for the records and for the plans. The runs shared the machine with other work. **Layout of (a).** An indexing batch now also ends at 1 MiB, which is newer than the sizing in the note. Eight large records fill a batch. So 104 large records make 13 segments, and three full segments hold 256 spans each. The note reopens if fewer than three segments are full; that is not the case.

## What shows which sentence

| Sentence of the row or note | Check in `tests/test_t145_db.py` |
| --- | --- |
| Neighbours in different segments; deletions from three or more; each merge input holds a held deletion; the rendering is merged | assertions in the test method |
| Quotas of the plans, at both comparisons, before the product runs there | `unmet`, from the reference alone |
| Reference from canonical state only | `eligible`: own query, compared with the harness's own list and the captured bytes; renderings rebuilt from their edits |
| Production and reference agree, per route and in the exact groups | `faults`: hits, representation, provenance, cited ranges, groups before pagination |
| Nothing skipped, cut or incomplete in the exact answer | `faults`: each span is searched once; any gap fails and its reason is printed |
| Every prune is lawful, at least one at each comparison | `route`, with `possible` for D2 1.18 §3.3 |
| The postings select; only permitted spans are judged and read; the delta is scanned | `faults` and `route`, from what the evaluator opened, read and judged |
| Each purge and merge publishes fresh segments with exactly the survivors; others stay as they were | `look` after every purge step, merge and rebuild; `purge` |
| Exact dictionaries and postings, per span | `exact`, for every segment ever published, in both tiers |
| Rebuild from the texts, complete | every live record is read again for each tier; no old segment is left |
| Record | plans, deletions, versions, expected counts, and every segment's members and content digest at five moments |

`possible`, the matcher and the token and identifier rules come from the independent reference module. The product's key and key function are used only to name a term, as the note allows.

## Mutants

All 20 are caught in the small part, on the final files. Each fails at the check meant for it, not by a crash.

| Named by the row | Mutant |
| --- | --- |
| Merged summary of one input | `a7_merged_summary_of_one_input` |
| Summary omits one record's terms | `a7_summary_omits_one_record` |
| Deleted record left in a merged segment | `a7_merge_keeps_a_deleted_record` |
| Merge drops a record, or moves it | `a7_merge_drops_a_record`, `a7_merge_moves_a_record` |
| Purge edits a summary in place | `a7_purge_edits_in_place`, `a7_purge_keeps_the_terms` |
| Rebuild copies the old index | `a7_rebuild_copies_the_old_index` |
| Postings omit one record | `a7_postings_omit_one_record` |
| Segment wrongly ruled out | `a7_one_segment_ruled_out` |
| Index never used; every record judged by its text | `a7_index_never_used`, `a7_every_record_judged` |
| Other spans of a permitted record judged | `a7_other_spans_judged` |
| Rendering's hit lost when the original matches | `a7_rendering_hit_lost` |
| Route hit lost by the groups | `a7_group_loses_a_hit` |

Two more serve the note (`a7_e2_omits_paths`, `a7_waiting_span_passed_over`). Three older ones still point here. I ran them with a small driver of my own, not with the full runner, whose control run is the whole suite. The anchor check reports 0 invalid. Nine anchors lie in `index.py`, `lexical.py` and `index_jobs.py`, which another agent is changing: check them again after the merge.

## Changes made after seeing results

1. **Ranking gaps.** The trial run of (a) failed on one of 1,000 plans: the hits were right, but the answer named a skipped part. My check failed every skipped part. The note fails only skipped **exact-route** input, and review 3 of Amendment 7 (F-A7-19) chose those words for this case. The test now counts gaps in the ranking statistics and still fails every other gap. The trial did not record its reason. The final run met one such gap after the rebuild, with the reason `statistics_unavailable`; that supports the reading but does not prove it for the trial's plan. **So (a) passed only after this correction; under the first check it would have failed again.**
2. **Plans.** The first small run met no issue plan for one E2 segment. One record of the merged and of the last segment now comes first. No product comparison had run.
3. **Two slips in the test:** a declaration of kind "none" counted as a declaration, and a wrong way of counting spans.
4. **The rebuild mutant** was rewritten three times. Its first forms crashed instead of copying.

Between the trial and the final runs the test was also shortened, with the same checks. (c) ran twice and passed both times. (a) ran three times: the trial above, one run that a restart of the machine's application cut off during the second comparison (all plans of its first comparison had been run, no result), and the final one. Seed, sizes and plans did not change after a comparison.

## Findings and open points

- **T145-1, small, product.** `term_statistics` does not renew a key that expires while it reads a segment (read in the code; the cause of the one gap was not observed directly). Exact hits stay right; the order of hits can change, and the answer says so. E1 and E2 evaluation do renew. This was already known from review 3 of Amendment 7. No change made.
- **Length.** The test has 650 lines (about 570 without blank ones), more than the 500 asked for. It replaces 91 lines of the old test.
- **The three rules in (c).** Five plans match through the fallback rule, exactly the least that the note allows. A change of language detection can break this quota.
- **Not shown:** (b); the full suite was not run with these changes, only this test and the six other T145 tests of the edited module, which pass.
- Choices of mine, proposed and not accepted: the layout above, six deleted pairs in (a) and three in (c), the shapes of the plans, and the rule that ranking gaps are counted and do not fail.
- Review by another model family is still needed.

## Files

| File | SHA-256 |
| --- | --- |
| `tests/test_t145_db.py` (new) | `1b46d3e21fb9ba4f71db646082212d1a056a20ba5e6db98c96be20a5c7f708c5` |
| `tests/test_increment16c8b_db.py` (old sequence removed) | `8b2b12e88eee445e203e1110d20603d14bb0a16392d9c47cb77cedff684fd5fd` |
| `tests/review_mutants.py` (17 mutants added) | `e08cc694e40a7deca2853e2c4397af893872c26245060de00b8faae5fbdb570d` |
| `tests/README.md` (size switch) | `9f7e0396d21ad627f62599c3f80f80d7783ee9adcd564fceb12c478ceffa7f48` |
| Record of (a), `scratch/t145_runs/a.json` | `ec59055e0565b4b17a04910e6fff65a8419d2b6f5b02ddf9ae0a0a9ee51e1d9d` |
| Record of (c), `scratch/t145_runs/c.json` | `d9a0f3d7ff966d948d6a77c7c813002224418ee8e8789f328f25e43ce40d289c` |
