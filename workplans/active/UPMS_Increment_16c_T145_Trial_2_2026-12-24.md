# UPMS increment 16c: second trial of the proposed T145 case

- Date: 24 and 25 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Method: SSDP 7.2.1. Base: export of commit 667c022 with the first trial (`UPMS_Increment_16c_T145_Trial_2026-12-24.md`, SHA-256 `4810adf1…`, unchanged). Amendments 1 to 6 bind. Amendment 8 was ratified on 25 December (D-219), after this base; it is not in the tree I tested.
- **The text under trial is Amendment 7, draft 2** (SHA-256 `349dd0881a3fbfde48b2447524a6abb6a06b9cfd106284b49530337038b21057`). **It is proposed, not ratified and not reviewed. Nothing here is evidence, and no case is closed.** "The note" is its note T145.
- Only tests, the mutant list, `tests/README.md` and this report changed. `src` and `tools` are as in 667c022.

## Result in short

- **(a) in full: passed** in eight shares. **(c) in full: passed.** No plan disagreed.
- **(b) at a tenth: every plan was compared, no wrong answer, but the run counts as failed.** After the merge and after the rebuild, one of 1,000 plans came back as incomplete, a different one each time. The likely cause is the 60 s life of a cached key (F-T145-19).
- **(b) in full cannot pass draft 2 as written**, for three reasons: the issue plans (F-T145-09), the ten plans per segment (F-T145-10) and, very likely, F-T145-19. (b) in full was not run.
- With 130 alternatives and twelve numbers in each issue plan, all plan rules of (b) hold at both comparisons. That is computed with the reference over all 100,000 records, without a store.
- **(b) in full would take about 26 to 40 hours**, not the 15 to 19 of the draft.
- Two wrong products pass draft 2's own checks, and more could (F-T145-11 to -14). Wording for each is below.

## What was built

- **Part (c)**, with its own size: 88 records as the product tags them, 400 plans. The switch for probes is gone.
- **The plan rules**, in one function, `t145.unmet`. It names every rule that a list of plans does not meet. A test without a store breaks each rule once and checks that it is named.
- **"Only through a term that a single record holds"** is now computed (`t145.telling`): without the record's own terms, the summary of the segment would rule it out. The first trial only counted plans with few matches.
- **The exact check of each segment.** After the merge and after the rebuild, the summary of every published segment equals the terms that the reference finds in its records. I check more than the note asks: the postings too, and E2 as well (F-T145-12).
- **The sequence.** New checks: both deletions in the merge inputs are not purged when the merge starts, all others are gone from every segment; one input holds the rendering; exactly the waiting records are outside E1, nothing is outside E2; neighbours are in different segments.
- **What production searched** must equal the eligible spans, in every comparison. The eligible spans come from the canonical table and from the test's own list of captures and deletions.
- **Divided runs.** `python -m tests.t145 LOG...` accepts the logs only if every share is there once and all have the same plans, deletions, expected matches and segments, with no disagreement. A test breaks each of these once.
- **Order.** The records that wait for E1 are now all small. Plans take one record of each segment in turn, so that every share finds every segment.
- **Repaired in the first trial's test.** It looked for the two appended batches two places too far. In part (a) this did no harm, because a check covered it. With the product's own tags the deletions missed the merge, and the check was switched off there. It is on again.

## Runs

All on a host that other work kept at a load of 10 to 40 on 32 cores.

| Part | Compared | Result | Time |
| --- | --- | --- | --- |
| (a), eight shares, at most four at once | 1,000 plans at both comparisons | All shares pass; they are one run by the check of the shares | 13 to 17 minutes for each share |
| (c), one process | 400 plans at both | Pass | 3 minutes |
| (b), a tenth of the store, one process | 1,000 plans at both | 999 agree each time, one incomplete each time: **failed** | 3 h 49 min |

Fewest plans that find a segment, against the rule:

| Part | E1 after the merge | E1 after the rebuild | E2 after the merge | E2 after the rebuild |
| --- | --- | --- | --- | --- |
| (a), in the poorest share | 15 (10) | 12 | 4 (1) | 3 |
| (c) | 17 (1) | 17 | 1 (1) | 1 |
| (b), a tenth | 22 (10) | 20 | 55 (1) | 49 |
| (b) in full, computed without a store | 22 (10) | 12 | 5 (1) | 2 |

**The tenth took four starts.** All are kept in the logs.

1. Stopped by me, to use 70 alternatives instead of 50.
2. Ended by an error in my test: it chose the wrong matcher for alternatives of issue numbers.
3. Ended by a plan rule: no issue plan found the last E2 segment, which has only 18 records. My way of drawing plans had overlooked it.
4. Complete, as in the table. For it I raised the alternatives to 130 and the numbers in an issue plan from 3 to 12, and gave the small last segments their own share of plans.

(a) and (c) ran before the last changes to the test. Those changes concern (b), the wording of a failure and one added check; the plans of (a) and (c) are the same by digest. (c) ran before matches were asserted after the rebuild; its recorded numbers meet the rule.

## Findings

| No. | Finding | Evidence |
| --- | --- | --- |
| F-T145-09 (cannot be met) | **(b): too few issue plans for its segments.** At least one issue plan must match in every E2 segment. (b) has 391 of them. An issue number names one record, and at most 200 issue plans may match | Arithmetic. With three numbers in each issue plan every segment is found after the merge, but 31 of 391 are missed after the rebuild, which moves every boundary. With twelve numbers none is missed |
| F-T145-10 (cannot be met as it stands) | **(b): ten plans per E1 segment are not reached with 50 alternatives.** After the merge 11 of 390 segments get 8 or 9. After the rebuild about 99 are below ten, and 2 below five. A divided run makes it worse, since each share holds only its part of the plans | At 50 after the merge, and at 130 for both: computed with the reference over all of F-ENV. The rest is estimated from the numbers in the plans. With 130 alternatives the least is 22 and 12 |
| F-T145-11 (cannot be met, read literally) | **"When an answer for an indexed segment is read from the records' text" fails every correct match.** The product finds a record in the postings and then always confirms it in the text. Read more kindly, the sentence lets a wrong product pass: one that opens the postings and then judges every record by its text | `index.py`, `confirm`. Mutant `o8_t145_every_record_a_candidate`: `verify_against_reference` and the status of every segment show nothing. Only a look at what was read does |
| F-T145-12 (a wrong product passes) | **Nothing checks the postings, or E2.** Answers come from the postings, but the note checks E1 summaries only. In (a) and (c) a common word shows a record that the E1 postings lost. (b) has no common words: with 50 alternatives its plans name 6.4 % of the records. In E2 only issue numbers are asked for, so all other identifiers may be missing in every part | `o8_t145_e2_omits_paths`: the small part passes when only the checks of draft 2 run. My check of all postings finds it and takes under a second in (a). The 6.4 % are counted from the drawn plans |
| F-T145-13 (a wrong product passes) | **A merge or rebuild in E1 may drop a record.** The record then counts as waiting and is read from its text. All answers agree, and each summary is exact for the records that its segment still declares | `o8_t145_merge_loses_a_record`: the small part passes when only the checks of draft 2 run. It fails at the check that exactly the waiting records are outside the segments |
| F-T145-14 (a wrong product passes) | **(c) never needs the Chinese analyzer.** The plan rules allow a list without a Chinese word. With the words of the first trial, 10 of 400 plans matched a Chinese span, all of them only because an exclusion was true there | I added six Chinese words. Now 12 plans find a Chinese span through a term, and 8 a span of the fallback rule |
| F-T145-15 (text) | **The rule on short numbers is too narrow.** In spans of the fallback rule a Chinese word of two characters, such as `网络`, is as unanswerable as a two-digit number. One or two of the four spans of each record in (c) are such spans | The reference finds no path for `网络` under the fallback rule, and one for `请检查` |
| F-T145-16 (text) | **(c) names no ordinals.** From ordinal 0 on, 88 records have only numbers below 100, too short for a plan | F-ENV numbers its records by ordinal. The test takes 100 to 187 |
| F-T145-17 (text) | **The alternatives of (b) belong to no group.** Four quarters are 1,000 plans already | I count them as combinations with an exclusion |
| F-T145-18 (text) | **"After each publication" and "divided" are open to a weak reading.** Appends and purges publish too. For shares, the note asks for equal records, not that every share is present and passed | A purge that leaves a deleted record's terms in the summary shows only in the exact check: mutant `o8_t145_purge_keeps_the_summary` |
| F-T145-19 (cannot be met reliably) | **An honest "incomplete" fails the case.** The product keeps an index key for at most 60 s. If that time ends while E2 evaluates a segment, E2 reports the segment as unevaluated, with reason `key`. E1 renews the key and goes on. D4 §9.3 lets a segment be reported unevaluated in comparable cases (a missing or damaged summary, another version); it does not name an expired key. The tenth met one such answer at each comparison; (b) in full has ten times the segments, so it would probably meet several | Shown with a controlled clock: E1 agrees, E2 is incomplete. **For the two answers of the tenth this is probable, not proven:** the log did not hold the reason. The same plans were complete at the other comparison. With real time and a key life of 0.02 s, 300 tries on a small store did not show it. The test now prints the reason |

**No wrong answer of the product was found.** No SERIOUS CHALLENGE: the text is a draft, and the incomplete answers were reported as incomplete.

**For the product's owner (F-T145-19):** E2 could renew the key as E1 does. `body_with_renewal` in `src/upms/e2.py` covers only the reading of the body, not the decoding and confirming after it. I recommend this over a softer test. I changed nothing in `src`.

## Replacement wording

| Place in the note | Now | Suggested |
| --- | --- | --- |
| Parts, (c), records | "88 F-ENV records of 512 bytes" | "F-ENV ordinals 100 to 187" |
| Row, mutants | five | Add: "a merge that drops a record from the index; postings that omit one record; a product that judges every record by its text" |
| Plans, short words | "A number that stands alone in a plan has at least three digits." | "Every single word or number in a plan has at least three characters, so that each analyzer rule can represent it." |
| Plans, E1 segments | "published at the first comparison"; "in (a) and (b) at least ten do" | "published at either comparison"; the ten can stay if (b) has 130 alternatives (next rows) |
| Plans, E2 segments | "In every E2 segment that holds an identifier, at least one issue plan matches." | Add: "In (b) an issue plan may join up to twelve issue numbers as alternatives." |
| Plans, alternatives | "In (b) at least 50 plans are alternatives that match 50 to 100 records." | "In (b) at least 130 of the combinations with an exclusion hold alternatives and match 50 to 100 records." |
| Plans, new sentence for (c) | none | "In (c) at least five plans match a span of each analyzer rule (English, Chinese, fallback) through a word that they contain, not only through an exclusion." |
| Agreement, first sentence | "Every published segment is answered from its own postings, or ruled out by its own intact summary." | "In every published segment the product takes the records to confirm from that segment's own postings, or it rules the segment out by its own intact summary." |
| Agreement, failures | "when an answer for an indexed segment is read from the records' text" | "when, for a plan without an exclusion, the product reads the text of a record in a published segment that does not match (a rendering and its original count as one); when an eligible span was not searched" |
| Agreement, new sentence, only if E2 is not changed | none | "A comparison that is incomplete only because a key's 60 seconds ended is repeated once; the number of repeats is recorded, and a second incomplete result is a failure." |
| Segments, first sentence | "After each publication, no segment that it made names a deleted record." | "After the merge and after the rebuild, no published segment names a deleted record. After the merge exactly the last appended records and the second rendering are outside the published E1 segments, and no record is outside those of E2. After the rebuild no record is outside either." |
| Segments, second sentence | "The summary of every published E1 segment holds exactly the terms that the reference finds in the segment's records." | "The summary and the postings of every published segment, in E1 and in E2, hold exactly the terms or identifiers, with their positions, that the reference finds in the segment's records. To name a term the check may use the product's key and key function." |
| Record, division | "The comparisons may be divided … if all these are equal and every share meets the conditions …" | "The comparisons may be divided over processes that each build their own store. All shares run the same product and test, each share is present once and passes, all these records and the reference's matches are equal, and every share meets the conditions under "Plans" on matches in segments; in (b) all shares together meet them." |

## Cost of (b) in full, from the tenth

| Step | A tenth | (b), estimated |
| --- | --- | --- |
| Capture and first index | 3,868 s and 4,240 s in two runs (5,909 s on the overloaded host) | 11 to 12 h |
| Append, deletions, merge | 5 min | under half an hour |
| Reference: analyse every record once | 15 min | 2.5 h |
| Reference: judge every plan before the comparisons | 10 min | 1.8 h |
| Rebuild | 25 min | 4.3 h |
| Reference within the two comparisons | 24 min | 4.4 h |
| Product within the two comparisons | 83 min | 1.4 to 14 h |
| **Together** | **3 h 49 min** | **about 26 to 40 h** |

- Most steps are scaled by the number of records. The reference's judging took 11 times as long over the full records as over the tenth when I ran it without a store.
- **The product's part is the uncertain one.** The low end assumes that its cost follows the matches, the high end that it follows the number of segments. I did not measure which.
- Memory: 1.8 GiB at most in the tenth. Disk: 1.3 GiB, so about 13 GiB for (b).
- (a) takes about 45 minutes in one process, summed from the shares.
- The draft expects 15 to 19 hours. It leaves out that the reference judges each plan again in both comparisons, and 130 alternatives cost more than 50.

- With "all shares together" a divided (b) becomes possible. It does not pay: each process would build its own store, and that is a large part of the cost. My command that joins shares does not count matches over all shares, so it would need that for a divided (b).
- "Not built yet" in the draft can go. All three points are built.

## Mutants

Each was run with the small part and fails at the intended assertion.

| Mutant | Fails because |
| --- | --- |
| `o8_t145_merged_summary_of_one_input` | The merged summary lacks 18 terms |
| `o8_t145_summary_omits_one_record` (one in each segment) | Two summaries lack 2 terms each |
| `o8_t145_merge_keeps_a_deleted_record` | Two deleted records are in the merged segment |
| `o8_t145_one_segment_ruled_out` | A wrong exclusion, then no more summaries |
| `o8_t145_index_never_used` | No answer came from the index |
| `o8_t145_every_record_a_candidate` (new) | Records are read that the index does not lead to |
| `o8_t145_merge_loses_a_record` (new) | A record that did not wait is outside the E1 segments |
| `o8_t145_postings_omit_one_record` (new) | The postings of 20 terms differ, the summary is right |
| `o8_t145_e2_omits_paths` (new) | Summaries and postings of E2 lack the paths |
| `o8_t145_purge_keeps_the_summary` (new) | Summaries hold terms of purged records |
| `o8_t145_waiting_span_passed_over` (new) | A span was not searched and not reported |

- The mutant that keeps a deleted record now spares the purge. Before, it spoiled the purge as well, and a new check stopped it too early.
- Two older mutants that name this test were run again; both still fail.
- Anchors: 2,294 definitions, 0 invalid.

## Weak points

- **The wrong products above are the ones I thought of.** The mutants show that the checks notice them, no more.
- The exact check names terms with the product's key and its function for keyed terms. A fault in that function alone would not show here.
- It does not compare the statistics of a segment. They serve ranking, not matching.
- The check on reading leaves out plans in which an exclusion is an alternative. For those an index cannot help.
- `t145.fault` believes what the product reports about its segments and spans. The check on reading does not.
- The "at least five plans" of (c) is my number.
- One rendering per batch, one sequence, no concurrent writers, no crash.

## The critical reading of draft 2 (points 7-1 to 7-5)

I checked its points against the code and the runs. It comes from the same model family and is not an independent review.

| Point | My judgment |
| --- | --- |
| 7-1, E2 summaries | Right, and tested. It does not go far enough: the postings must be compared too (F-T145-12) |
| 7-2, a divided (b) | Right. But "all shares together" is not enough with 50 alternatives; there must be more of them (F-T145-10). Its "2 records each" for issue plans holds only for alternatives: one issue number names one record |
| 7-3, count the reads | Right, and tested. My check covers every plan that leaves something to look up, not only a word that matches nothing |
| 7-4, matches after the rebuild | Right, and now asserted at both comparisons. For (b) it needs more alternatives and more issue numbers than the pre-review assumed (F-T145-09, -10) |
| 7-4, no plan in a stated language | Right, not built. A probe with 40 English plans in (c): over all spans 26 are incomplete, over the English spans alone all 40 agree, at both comparisons. So "40 further plans in English over the English spans" can be met. Otherwise the gap belongs under "What is given up" |
| 7-5, ordinals of (c) | Right, and used (F-T145-16) |

- The mutants ran before the last changes to the test, which do not touch the small part's plans or checks.

## Closing questions

**Material findings.** F-T145-09, -10 and -19 (cannot be met), F-T145-11 to -14 (a wrong product passes). Two of the latter were shown by mutants with only the draft's checks switched on.

**Realized results.** Yes, all trials and no evidence. Examined: (a) and (c) in full, (b) at a tenth, and the plan rules of (b) over all its records without a store. No wrong answer was seen in 1,000, 400 and 1,000 plans, each at two comparisons. Not examined: (b) in full, plans in a stated language in the test itself, ranking, concurrent writers, crashes, and the reason of the two incomplete answers.

**Variants.** All were chosen by the same author after seeing earlier results, on the same records and seed; nothing was held out.

- Alternatives in (b): 50, 70 and 130 drawn; 60, 80 and 100 only counted. Numbers per issue plan: 3 and 12; 6 only counted. Criterion: the plan rules hold at both comparisons. Never chosen by whether the product agreed.
- Order of plans: shuffled, in turn over all records, in turn over the batches, last with a share for the small end segments of (b).
- (c): Chinese words added, first as words, then as phrases too. The threshold for each analyzer rule was 10 with exclusions counted, then 5 with only words counted.
- Mutants: three were reworked, one of them replaced.
- The tenth: four starts, listed above. Predecessor: the first trial.

**Accepted authority.** I relied on D2 1.18 §9.4 and annex 6.32 (T145) for what the case is for, and on D4 0.85 §§9.3 and 15 (keys kept at most 60 s) for the incomplete answer. For tensions I read those places, D-217 as the draft cites it, the draft, the first trial and the critical reading. Found: F-T145-19 is a tension between the draft's rule and how E2 treats an expired key; D4 does not say which is right. I did not search D1, other branches or the reviews of D2.

## Files

| File | SHA-256 |
| --- | --- |
| `tests/t145.py` | `7c8732a8ff5654b0c62581ddecec89c006ac402cc52f44074cc9016095d76a18` |
| `tests/test_increment16c8b_db.py` | `978eedbe268bbf940d1d88c75029d407a85a17c4f3e06aa5d4dd84cd7509f3d9` |
| `tests/review_mutants.py` | `fc19019865bced342f5af10b15c4dfb9c83ea8c9fab18d9b271cccb9cdccfd3d` |
| `tests/README.md` | `5f3798816471c83f26eb0863005d5036cbffae48c773defaca7a6d1652b6f609` |
| `workplans/active/UPMS_D4_0_85_Amendment_7_Draft_2_2026-12-24.md` (copied in, unchanged) | `349dd0881a3fbfde48b2447524a6abb6a06b9cfd106284b49530337038b21057` |
| `workplans/active/UPMS_Increment_16c_T145_Trial_2026-12-24.md` (unchanged) | `4810adf133330a61836aa11078944749f790c2c831f4891a6c0930054fba2fff` |

Logs: `T2` in the trial logs, with the probes used here.
