# UPMS increment 16c · Piece P34R: short Chinese notes, second part

25 December 2026 · SSDP 7.2.1 · D4 implementation · Written by Claude (AI, Opus 5.6) · **By its author, not accepted.** It needs an outside review. It answers the Sol review of P34 (F-B21-01 to -07) and gives the measurements for Amendment 12, draft 1, which is a proposal.

## 1. What is repaired

Only tests changed. The product, the search rules and the version numbers are as before.

| Finding | Repair |
| --- | --- |
| F-B21-05 | The W-46 test now asserts that each tier of another version is due as a **rebuild and nothing else** (D4 §§9.3, 9.5). It then runs that very job through the worker's own dispatch. New mutant `p34r_append_for_another_analyzer` fails at this assertion: `['append'] != ['rebuild']` |
| F-B21-07, mutant | `c9_und_uses_one_rule` now limits the rules in `lexical.py`, after the complete table is built. It fails at the assertion on the hits. It no longer reaches the direct count of analyses, so `p34r_und_analysis_by_one_rule` covers that (`1 != 3`) |
| F-B21-07, fixture | The offline E2 segment of `test_index_e2.py` sets its own version |

F-B21-01 to -04 are questions 1 to 4 of the amendment. F-B21-06 is answered in section 4.

## 2. The trial

A throwaway copy of this tree could switch between four states. Nothing of it is in the tree; its difference is `trial.diff` in the log folder.

- **Old:** before P34. **P34:** as built. **Shared:** `zh`/`Hani` under both rules. **All Chinese:** `zh-Hans` under both rules too.
- "Both rules" means the Chinese tokens and, beside them, the fallback's trigrams. **The fallback's own words of Latin, Cyrillic and Greek letters are not stored a second time.** They would need a stream of their own. So the postings and bytes for both rules are slightly too low where such words occur in a Chinese span.
- All four states used one store per text set, with the same notes and tags. The index was rebuilt five times in each state, in changing order. Each of the 28 queries was evaluated three times per rebuild.

**A more natural Chinese text.** The repository has no real Chinese notes. The nearest is the phrase bank of the study generator (`tools/study`). I took its Chinese sentence patterns with its own record names filled in, its Chinese details and its Chinese structures: 41 notes, 2,561 bytes. They were written for tests. I invented nothing.

## 3. Results

| E1 | Old | P34 | Shared | All Chinese |
| --- | --- | --- | --- | --- |
| **Fixed texts** (45 notes, 8,259 bytes): postings | 2,909 | 2,776 | 3,193 | 4,852 |
| Bytes, postings | 117,870 | 123,777 | 132,423 | 179,592 |
| Bytes, all three parts | 162,214 | 167,331 | 177,705 (+6 %) | 240,786 (+44 %) |
| Build, processor time (wall), s | 0.169 (1.06) | 0.173 (1.05) | 0.174 (1.04) | 0.179 (1.03) |
| 28 look-ups, processor time (wall), ms | 192 (293) | 210 (316) | 206 (309) | 242 (347) |
| **Phrase bank** (41 notes): postings | 1,265 | 1,265 | 1,265 | 2,062 |
| Bytes, all three parts | 139,231 | 139,231 | 139,231 (0 %) | 264,328 (+90 %) |
| Build, s | 0.119 (0.74) | 0.121 (0.77) | 0.116 (0.79) | 0.122 (0.78) |
| 28 look-ups, ms | 61 (140) | 61 (134) | 62 (142) | 75 (153) |
| **F-ENV** (200 notes, 102,400 bytes): postings | 39,565 | 5,555 | 39,727 | 90,563 |
| Bytes, all three parts | 931,072 | 379,061 | 938,882 (+148 %) | 1,796,328 (+374 %) |
| Build, s | 0.872 (4.26) | 0.693 (3.60) | 0.865 (3.90) | 1.091 (4.34) |
| 28 look-ups, ms | 745 (988) | 664 (914) | 874 (1,132) | 1,111 (1,392) |

Percentages are against P34. Times are medians of five; wall times are noisy (load 15 to 23 on 32 cores). The F-ENV notes are filled up with blanks, and the fallback stores a trigram for every three of them. **All 42 Chinese spans of the phrase bank are tagged `zh`/`Hans`**, so the state "shared" does nothing there.

**The 28 queries.** The complete lists, with note, span and byte ranges, are in `measure.*.json` in the log folder; the served order is there for the first two sets. No hit of the old state is lost in any other state. The served order is the same in P34, shared and all Chinese. The four queries whose notes changed from old to P34 on the fixed texts, in served order (the same in both orderings):

| Query | Old | P34 | Places of the old hits |
| --- | --- | --- | --- |
| 部署 | 32, 24, 31 | 21, 23, 32, 24, 25, 31 | 1, 2, 3 → 3, 4, 6 |
| 恢复 | 29, 5 | 33, 29, 5 | 1, 2 → 2, 3 |
| 接口 | none | 2 | |
| 工作 | none | 25 | |

On F-ENV only "接口" changes (0 → 81 notes). On the phrase bank nothing changes. One difference in positions: for "接口。" the old state cites the word with its full stop, P34 cites the word, and both rules together cite **both ranges, so one place appears twice**.

**The substring probe.** Every different string of 1 to 6 characters of each Chinese span, if it holds a letter or a digit. "Missed" means evaluated, not found, although it is there.

| | Old | P34 | Shared | All Chinese |
| --- | --- | --- | --- | --- |
| 3 to 6 characters: fixed texts, shared spans | 0 of 60 | 4 of 60 | 0 of 60 | 0 of 60 |
| fixed texts, `zh-Hans` rule | 124 of 812 | 124 of 812 | 124 of 812 | 0 of 812 |
| phrase bank, all `Hans` | 131 of 2,844 | 131 of 2,844 | 131 of 2,844 | 0 of 2,844 |
| P34's four sentences, shared | 0 of 54 | 17 of 54 | 0 of 54 | 0 of 54 |
| 2 characters, not both Han: fixed, shared spans | not evaluated | 4 of 6 | 4 of 6 | 4 of 6 |
| fixed, `zh-Hans` rule | 44 of 60 | 44 of 60 | 44 of 60 | 44 of 60 |
| 1 character: fixed, shared spans | not evaluated | 24 of 199 | 24 of 199 | 24 of 199 |
| fixed, `zh-Hans` rule | 170 of 204 | 170 of 204 | 170 of 204 | 170 of 204 |

- **No run of two or more Han characters alone was ever missed** by the Chinese rule.
- **New finding, F-P34R-1. P34 also turned "not evaluated" into "nothing found" for single characters.** In the note "完成，然后部署" the exact route answered "部" with "not evaluated" before P34. Now it states absence, and so for "成，" too. Both rules together do not repair this. Every choice therefore needs a sentence on coverage.
- The sentence proposed in the amendment was tried on all strings of 1 to 8 characters of the fixed texts, the phrase bank and P34's four sentences: 5,297 strings that it counts as fully decided were all found. The 1,165 missed strings with a Han character all fall under its exception. 13 strings of digits and marks alone, such as "9:4", are missed as parts of a number, as in English.

**Question 2, a narrower search.** For 219 words of the texts, all three rules and the rule of the word's own tag gave the same 311 hits. The 26 of the 28 queries that have one tag gave the same 52. The tags agreed there. The witness of F-B21-01, a corrected tag, shows the difference; these data do not show how often it occurs.

**What the numbers cannot show.** Search quality; how often people search for such fragments; size and time at 100,000 records; the share of notes in shared characters in real use; similarity beside the hits; long spans of more than one part (the trial refuses them). E2 was not measured again; the trial does not touch it.

## 4. Corrected labels of the P34 report (F-B21-06)

The reviewed file is not edited. Read it so:

- "Different terms" is the **sum of the dictionary sizes of the segments**. A term in two segments counts twice (fixed texts: 2 segments, F-ENV: 4).
- "Both gave the same tags" compares **counts and bytes for each tag**, not each span.
- The fixed texts hold the notes of W-23 and W-46 **without the owner's tag corrections**.
- "The evaluation order (2, BM25)" is **reciprocal rank fusion with BM25 as its lexical input**.
- "As before, both orders" holds for the order **among** the old hits. Their places move; see the table above.
- F-ENV shows **which notes** the exact route gives, sorted by number. It says nothing on rank.
- The substring probe counts **different strings for each span** and leaves out strings without a letter or digit. It was made after the results were seen. Its 4 fixed losses cross a line break and Markdown marks.

## 5. Material findings

1. F-P34R-1, above.
2. Natural Chinese sentences are mostly tagged `Hans`. So the loss of F-B21-02 concerns mainly the notes that always had it, and the choice should cover both kinds.
3. **Three tests of `test_index.Analyzer` fail in this tree, not from this piece** (`test_S1_an_exception_before_the_analysis_…`, `…_escaping_seal_…`, `test_S1_failed_worker_releases_…`). `worker._write` opens a transaction without `force_rollback`; the tests' stand-in connection demands that argument. I changed neither file and left them failing.
4. Read in the code, not tried: `upmsd` counts the 60 s of a key with `time.monotonic`, which on Linux stands still while the computer sleeps (`crypto.py`, `KeyCache`). Question 6 of the amendment covers it.

I raise no SERIOUS CHALLENGE. One point is routed to D3 in question 6: whether "≤ 60 s" in core §14.2 limits use or presence while a computer sleeps.

## 6. Runs

TCP on 127.0.0.1, nice 19, at most two test processes.

| Run | Result |
| --- | --- |
| `test_increment16c8a_db.UntoldScript` | passes |
| `test_increment16c8a_db.IndexOfAnotherAnalyzer` | failed once by my own error (a scheduled build without a lane); passes after the repair |
| `test_index`, `test_index_e2` | 69 run, 3 failures (section 5, point 3), 1 skipped |
| Mutants `p34r_append_for_another_analyzer`, `p34r_und_analysis_by_one_rule`, `c9_und_uses_one_rule`, `p34_analyzer_keeps_its_identity`, `p34_extractor_keeps_its_identity` | all fail at an assertion |
| Anchor check | 2,846 definitions, 0 invalid |

Not run: the full suite, tests that need Unix sockets, the other `p34_` mutants (their code and tests are unchanged).

## 7. The questions of the rules

- **Findings:** section 5.
- **Realized results, null envelope:** yes: tests, sizes, times, result lists, probes. Examined: E1 on the three text sets, the exact route, the served order on two of them. Not examined: the areas under "What the numbers cannot show", an upgrade of a store, and the served absence sentence (the Sol review saw it; I saw the exact route's statement).
- **Variants:** four states of the index. The fourth was added before any measurement, because the brief asks about `zh-Hans`. No state was selected by a score; the recommendation weighs size against missed strings. The proposed coverage sentence had two forms: the first did not allow marks at the two ends; I changed it after seeing the missed strings. It was then checked on the same data, with no data held out. One start of the measuring program ended with its shell and left no result.
- **D1/D2 authority relied on:** D1 1.22 F-43 to F-46, D2 1.18 §§3.4 and 4. I searched the workplans of this tree for "SERIOUS CHALLENGE" together with analyzer, n-gram, absence, pruning, Chinese and F-44 to F-46, and read the P34 and P37 reviews. Found: F-CT5A-02 (Claude) on the text of W-23, answered by D-221; F-A4-14 (GPT-6.2 Sol) on F-46.2 and hidden records, settled in Amendment 4 (D-214); F-B21-02 (GPT-6.2 Sol), which reads F-46 as this report does. None contradicts the texts. Out of reach: discussions outside the repository; I did not read all older D1 and D2 reviews.

## 8. Files

| File | SHA-256 |
| --- | --- |
| `tests/test_increment16c8a_db.py` | `a68f98cceb45d7ca2baacb62a45f776da80b9ef22547e5f5713ec54facd72689` |
| `tests/test_index_e2.py` | `0a932c7a69585f39f553f087ca5e0bcd37089bf7f368e9a6b10e65edaf61c4da` |
| `tests/review_mutants.py` | `183bb31e9f3a4d3c20e8ca42b9c7cef6a268f4bbc6f810015eeba502974d0593` |
| `tests/README.md` | `3776ab05a53e1803dba09583a0e04a62e65e32f95ac8994b5cc5e6accfaf3187` |
| Amendment 12, draft 1 | `c244aba2dba3d6ac42a745bec5ff0a81af1a8dac6efee21540f6a7fd47a180fd` |

`UPMS_D4_0_85_Amendment_12_Draft_1_2026-12-25.md` is handed over beside the tree. Logs, programs and raw results are in the log folder of this piece.
