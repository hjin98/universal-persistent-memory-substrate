# UPMS increment 16c · Piece P34: Chinese text whose script cannot be told

25 December 2026 · SSDP 7.2.1 · D4 implementation · Written by Claude (AI, Opus 5.6) · **Built and tested by its author, not accepted.** It needs an outside review and the owner's look at the measurements in section 4.

Authority: Amendment 10, draft 3, question 3 (D-221): D4 §9.1, evidence row W-46. D2 §3 item 1 for the identity of an analyzer. D4 §9.5 for the rebuild.

## 1. What was wrong

"部署" is written alike in simplified and traditional Chinese. The splitter tags it `zh` with script `Hani`. The analyzer then used the fallback, whose units are three characters long. An exact search for this two-character word missed the note.

## 2. What changed

| Place | Change |
| --- | --- |
| `analyzer.py` | `zh` with script `Hani` uses the Chinese rule. `query_rules` names the rules for a query: all three for `und`, the Chinese rule and the fallback for `zh` with `Hani`, else one. The version is `2` |
| `lexical.py` | A plan unites the routes of the rules that `query_rules` names |
| `eq.py` | The version of rule-based E2 is `2`. Its rules are unchanged; see section 6, point 1 |
| `index_reference.py` | The same two sentences of §9.1, written from the text. It shares no rule with the product |
| `lang.py` | Its description only. The tags are as before |
| `search.py` | Nothing. It analyzes every query under all three rules already (I-203), and these contain the two that the text asks for |

A clearly traditional note, and every note with the tag `zh-Hant`, stays with the fallback. No migration was needed: the segment rows carry the version already, and the present code neither prunes with nor reads a segment of another version.

## 3. What is checked

`test_increment16c8a_db.UntoldScript` and `.IndexOfAnotherAnalyzer` (W-46), with the tags of the real splitter and the owner's corrections:

- "部署" finds the shared note and the explicit `zh-Hans` note, at their exact bytes. Their postings of this word are words and pairs only.
- The two `zh-Hant` notes are named `atom_not_representable`, and absence is withheld. The search reports the same two spans.
- "中文字" finds the second `zh-Hant` note. Its postings are trigrams. Without the fallback in the query the hit is lost.
- The independent reference gives the same hits.
- An index of version 1, built with the old rule: no body of E1 or E2 is opened by the new program. E1 answers from the text. E2 reports the note as not evaluated, as it does for every foreign version. Both tiers are due without a request, and after the build only version 2 is published.
- The reverse: with the old identity, no body of version 2 is opened.

`test_index` also checks the table of rules. Eight places in four test files held the old version as a literal (`test_increment16c8a`, `test_index`, `test_index_e2`, `test_long_text_index_db`). They now hold the new one or name the constant. No other expectation changed.

## 4. Measurements

Old and new source ran side by side on the same data, with the real splitter; both gave the same tags. **The data are small and partly artificial. They say nothing about quality, and I claim no gain.**

- **Fixed texts:** 45 notes, 8,259 bytes: F-MIX (3), the evaluation set of `test_lang` (18), the notes of W-23 (4) and W-46 (3), 9 texts of the database tests, and the 8 structure fixtures with Chinese. One of these repeats "x1中" 173 times and gives most of the 181 `zh`/`Hani` spans.
- **F-ENV:** its first 200 notes, 102,400 bytes. Each is filled up with blanks to 512 bytes. 81 of its spans are `zh`/`Hani`: "接口。" and the blanks after it.

| E1 | Fixed, old | Fixed, new | F-ENV, old | F-ENV, new |
| --- | --- | --- | --- | --- |
| Postings: words | 1,156 | 1,422 | 3,577 | 3,658 |
| Postings: pairs | 921 | 939 | 600 | 681 |
| Postings: trigrams | 832 | 415 | 35,388 | 1,216 |
| Postings: all | 2,909 | 2,776 | 39,565 | 5,555 |
| Entries (term and span) | 976 | 1,145 | 5,398 | 5,074 |
| Different terms | 612 | 601 | 440 | 424 |
| Bytes: postings | 117,870 | 123,777 (+5.0 %) | 898,666 | 347,819 (−61 %) |
| Bytes: dictionary and statistics | 44,344 | 43,554 | 32,406 | 31,242 |

The fall in F-ENV comes from its blanks: the fallback makes a trigram of every three blanks, the Chinese rule makes none. It is a property of the fixture.

**E2 is the same before and after:** fixed texts 1 posting and 539 bytes, F-ENV 400 postings and 45,706 bytes.

**Results of 28 queries** (the terms of F-MIX, the queries of W-23 and W-46, and Chinese words of the other tests). On the fixed texts through the search, similarity not built, in the served order (1) and the evaluation order (2, BM25):

| Query | Hits, old | Hits, new | Gone | Order of the earlier hits |
| --- | --- | --- | --- | --- |
| 部署 | 3 | 6 | 0 | as before, both orders |
| 接口 | 0 | 1 | 0 | – |
| 工作 | 0 | 1 | 0 | – |
| 恢复 | 2 | 3 | 0 | as before, both orders |
| the other 24 | | the same | 0 | as before, both orders |

On F-ENV through the exact route, which has no order: 接口 0 → 81; the other 27 as before. For each two-character Chinese query the spans that are not evaluated fall from 371 to 190 and from 281 to 200.

## 5. A price that the text does not name

**Some strings of three or more characters are no longer found in a note in shared characters.** I looked for such cases after the queries above had shown none. Every run of 2 to 6 characters of the `zh`/`Hani` spans was asked:

| | Two characters found | Three to six characters found |
| --- | --- | --- |
| Fixed texts, old | 0 of 24 | 60 of 60 |
| Fixed texts, new | 20 of 24 | 56 of 60 |
| Four sentences of my own with digits, a comma or a Latin letter, old | 0 of 23 | 54 of 54 |
| The same, new | 21 of 23 | 37 of 54 |

The lost ones cross a digit or a punctuation mark and begin or end inside a dictionary word. In "工作部署在2月3日完成" the query "2月3日完成" is found and "3日完" is not. In "完成，然后部署" the query "成，然后" is not. The pairs do not cross digits or marks, and the word route asks for whole words. Such a note counts as evaluated, so the answer can say that nothing was found. Notes tagged `zh-Hans` behave so already. The text asks for exactly this rule, so I changed nothing. The amendment does not mention it, so the owner should know it before the change is accepted.

## 6. Open points

1. **The version of E2.** §9.1 item 4 calls the extraction "version 1" and is itself a part of the analyzer whose identity changes. Amendment 10 says that E2 is rebuilt. E2 carries only its own version, so without a new one nothing would rebuild it. I took the new number. The other reading, that E2 may stay because its content is the same, is possible.
2. **A correction to `zh` on a span with script `Zyyy`** (found, not built; `lifecycle.py`, `_chinese_script`). A note that waits for its language, or a rendering with several tags, has script `Zyyy`. If the owner corrects its tag to `zh` and its characters do not tell the script, `Zyyy` stays. The note then uses the fallback, and "部署" is not found. A probe shows it: the same text with script `Hani` is found. D4 §9.1 speaks of script `Hani` only. The repair would be to record `Hani` there.
3. **The tag `zh-Hani`** written out by a caller stays with the fallback, as `zh-CN` does. The text names `zh` with script `Hani`.
4. **An upgrade of a store with an old index** was not tried through the upgrade program. No instance is in use.

## 7. Runs

TCP on 127.0.0.1, nice 19, two test processes at a time; for about two minutes, during one mutant, there were three.

| Run | Result |
| --- | --- |
| W-46, both classes | 2 pass |
| `test_index`, `test_index_e2` | 68 run, pass, 1 skipped |
| `test_increment16c8a_db.MixedQuery` and the W-46 classes, `test_increment11a_db`, `test_search_waiting_db`, `test_increment16c6a_db`, `test_increment16c8b_db`, `test_increment10b_db` | 385 run, pass, 17 skipped |
| `test_lang`, `test_language_worker`, `test_increment16c8b`, `test_index_rebuild_db`, `test_increment16c_db`, `test_increment16c6b_db`, `test_increment16c7_db` | pass |
| `test_long_text_index_db` | 33 run, 2 skipped; one test failed on the old literal. After its repair its class passes (3); the whole module was not run again |
| `test_deletion`, `test_increment10b`, W-46 again | 71 run, pass |
| `test_increment16c8a.Structural` | **4 failures, not from this piece.** The unchanged tree fails alike: the stand-in connection of the test gives no row (`'NoneType' object has no attribute 'fetchone'`) in two tests, `test_S7_r2_healthy_builds_…` and `test_S7_r2_sealing_renews_…`. I left them |

The first run of the index modules failed on the old literals; the table gives the state after their repair. The full suite and the tests that need Unix sockets were not run.

## 8. Mutants

All fail at an intended assertion: `p34_new_rule_for_queries_only`, `p34_new_rule_for_notes_only`, `p34_no_fallback_for_the_query` (the three of W-46), `p34_traditional_by_the_chinese_rule`, `p34_analyzer_keeps_its_identity`, `p34_extractor_keeps_its_identity`. Five older mutants lost their anchor by the change and have a new one with the same meaning: `c9_und_uses_one_rule`, `c16c8a_r2_query_first_language_only`, `c16c8b_fallback_removes_korean`, `c16cm2_fallback_query_analysis_is_zh`, `o5_w23_first_language_of_each_text`. All five still fail. `c16c8b_fallback_removes_korean` now changes `lexical.py`, so that it fails at the assertion and not by an error. The anchor check gives 2,772 definitions and no invalid anchor.

## 9. The questions of the rules

- **Material findings:** section 5, and points 1 and 2 of section 6.
- **Realized results, null envelope:** yes, tests and measurements. Examined: the exact routes, sizes and orders on the data of section 4. Not examined: a real collection of notes, search quality, similarity beside the new hits, time, F-ENV beyond 200 notes, a store above 10 MiB, Unix-socket tests, the upgrade of a store.
- **Variants:** one design. The measuring program had four forms, all changed after a failure: the first found no published index because it asked for the wrong kind of job; two ran into the output limit of a session; the last asks F-ENV through the exact route. Only the last form is reported. The valid answers of the earlier ones showed no lost hit either. The 28 queries were fixed before the first run. The four sentences of section 5 were chosen to find losses. No data were held out.
- **D1/D2 authority:** D2 1.18 §3 item 1. I searched the review records and reports in this tree and the main checkout for a `SERIOUS CHALLENGE` that names the analyzer, n-grams or Chinese, and the reviews of Amendments 9 and 10. Found: F-CT5A-02 (Claude, report of closure tests 5A) against the text of W-23, not against D2; F-A9-26 (GPT-6.2 Sol) on this question, answered in draft 3. Neither binds D2. I did not read all D2 reviews.

## 10. Files

| File | SHA-256 |
| --- | --- |
| `src/upms/analyzer.py` | `05b788becd6778d4dfbc066b7eafa2541decced49f16e9a2a3b599a337de2964` |
| `src/upms/lexical.py` | `18fd70b85eab03300988099c73b008ea3f991feea18f65f030a51993ba21831f` |
| `src/upms/eq.py` | `090ffc1ff2848d7285001014a676fd7c0efb8e3a23ffead282c5f56e1b7253f5` |
| `src/upms/index_reference.py` | `51b4677e7483dcdae0c21cc10392898d1b8a0b8dfaefcd4b0e8a2bf72ef5f6a7` |
| `src/upms/lang.py` | `a13c9057b80f77a468ffed69051002245d03472d5f56a0c8aaca429a4ec55834` |
| `src/upms/README.md` | `129c46ad3881dca430842b49bb3fdb4b33bed7b629c13ed4585e6b00deddb366` |
| `tests/test_increment16c8a_db.py` | `10259a2569c40371ff5c12a01f3508366b7174aa6a10bcee799fff938b47e7dd` |
| `tests/test_increment16c8a.py` | `48d14719bccdf8414b268f874f9b244c1ed8414bf15846975274f9309f3f703d` |
| `tests/test_index.py` | `e872269ea2c5116f2001bdd136cedd177de8b327544213bcc46d5f733268f48d` |
| `tests/test_index_e2.py` | `6adf931f00e02c391f3aa38a2eb8072945bb85d6ee91216febb4eb0c07e3c51e` |
| `tests/test_long_text_index_db.py` | `7270d7d5b870d21e6480c552ba99244532b160a6d236fe521e9e7439298b1939` |
| `tests/review_mutants.py` | `8bacde509e7cc510d277aa2d8c168975b7cf386f3f04e047dc8244bc0d39d3d6` |
| `tests/README.md` | `1c766417a03ee79937d32136296bed4609bfc2fa259d28b1d7a91a904d5279ca` |

Logs, the measuring programs and the raw results are in the log folder of this piece (`measure_*.json`, `compare.txt`, `substrings_*.log`, `probe_zyyy.log`).
