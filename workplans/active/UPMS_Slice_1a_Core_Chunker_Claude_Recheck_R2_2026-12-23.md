# Recheck of the Slice 1a-core chunker, repair R2 · 23 December 2026

## Verdict: PASS for §9.7 with Amendment 1, with three findings that do not block

The code does what the amendment's points 1 to 6 say. I found no text at the real limits that is counted, cut or embedded against them. All four findings of the last round are closed. Version 1 is unchanged, byte for byte. No plan, continuation, rebuild batch or staged part uses a vector of the earlier version 2.

**One condition.** F-CHR2-01 is serious where it applies: on an instance that already holds vectors of the earlier version 2, deleting a record from them never finishes. The project's records say that no such instance exists, so it does not block. Repair it before this code opens one. The repair I tried changes two lines.

**Who reviewed.** Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code. Claude also wrote the amendment and the reference chunker, so this is outside review of the code only. SSDP 7.2.1. It accepts nothing.

## Subject

Commit `6e48d69` against `faf359f`, as an export. I changed no subject file.

| File | SHA-256 |
| --- | --- |
| `src/upms/chunks.py` | `80395d9b41e1b17f58afb44294772bbd2bfe621b7372f677855001dfe53bfb04` |
| `src/upms/chunk_markdown.py` | `8905f7b84f99c89f9d14b09ecb0004d9cff2743e388ba05fb8969c341e197b9d` |
| `src/upms/embedding.py` | `b929a8193887b49b1bbcef805d9cc156170afa360c1f43ee6cc694dc343a9605` |
| `src/upms/similarity.py` | `e27316cce3c55677259dd030ee960bc068c3d525afb5f7960199e332539cbda4` |
| `src/upms/worker.py` | `29547c53601991cc3657f335192737f60698a15331d9ac1917bdcfcab3161583` |
| `tests/test_chunk_structure.py` | `aff3315821919719b1b3b46d5391f78f256a170d522f98e4489403f526e13705` |
| `tests/test_increment10b.py` | `ed77fdb85dd25c9ed4348684a06dcfda809e963d52640b2d8749b50582ec9b09` |
| `tests/test_increment10b_db.py` | `c6ff0341941873ef766383650785e7202722f71947145df1edaf0745bb34e66f` |
| `tests/test_increment16c8b_db.py` | `14c6c094c349b515727b3b46d1aac12f7ea10967bd402224b475a0bc28bb73fd` |
| `tests/test_increment16c8d_db.py` | `ccce21facae3b7b11c771491dd06018f9430bba029381672a4570463d3e12208` |
| `tests/review_mutants.py` | `513e6b37a08e4e639eeb56421923fecdcd85eb2b567c031aa2d737d7c43311ad` |
| Author's report R2 | `69095240d5c2093b9ca3edc1446569912d35c07271ed95c2262ec4d3c802be92` |
| Amendment 1 | `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820` |
| D4 0.85 | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| Evidence 1.89 | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |

All code and test hashes match the author's report except `test_increment16c8b_db.py` (the report has `99334e63…`). Against the code before, that file differs only in the two lines the author describes. The integrator should say where the other difference comes from.

## SERIOUS CHALLENGE

**I raise none, and the author's is not one.** The ratified text does not contradict itself here. §10.5 says to count every span with some byte in a chunk whose vector is not published, and the amendment points to it. The code cannot do that in some cases. That is a defect in the code: F-CHR2-02.

## New findings

### F-CHR2-01 · high where it applies, no known instance · does not block · a deletion never finishes while segments of the earlier version 2 exist

**Rule.** D4 §12.7: the purge "rewrites every segment holding a target into a new segment without it".

**Case, run on the database.**
1. Two records are embedded and published under the earlier identity `e5-2-38d8…`.
2. The code changes to `e5-2-a0be…`, and version 2 is rebuilt. The old segment stays published.
3. One of the two records is deleted, and the purge runs 20 times.

| | Identity changed | Control, identity not changed |
| --- | --- | --- |
| Deletion state | `purge_failed` | `complete` |
| Segment with the deleted record's vector | published, key live, body present | gone, key destroyed |
| The deleted payload and canonical fields | still pending | erased |

The result is the same with version 1 as the serving version. Building either version again does not help.

**Cause.** `similarity.vectors` looks up the version by its number (2) and compares the identity of today's version 2 with the segment's. They differ, so the rewrite is refused. Also, a rebuild retires only segments of its own identity, so the old ones stay.

**Why it does not block.** The code is older than this round, and any change of an identity would show it. This round is a change of identity, and CH-1 now starts from exactly this state. But D-210's text says that version 2 was never served, that no bench has run on it and that no instance is deployed. Searches stay right in the meantime.

**Smallest repair.** In `similarity.vectors`, compare the number with the segment's own identity: `if not segment.version.startswith(f"e5-{locator.version}-")`. Search does not depend on the check there, because `published_vectors` compares the full identity first. In a scratch copy the deletion then completes, the old key is destroyed and the control still passes. Add the case as a test. Retiring segments of an identity that the code no longer knows would be a further step, not needed for this.

### F-CHR2-02 · low, not reachable at the real limits · does not block · the count of skipped passages can be wrong

**Rule.** Amendment point 1 with §10.5. **Cases, each with a forced length of 513 for one passage:**

| Case | Expected | Code |
| --- | --- | --- |
| Record of three spans, the middle one skipped, one batch | 1 span | 3 spans |
| The same after an ordinary merge of segments | 1 span | 0 |
| The three spans in two rebuild batches | 1 span | 0 |
| One span whose first passage is skipped and that continues in the next batch (the author's case; I repeated it with appends) | 1 span | 0 |

The author reported the last row only.

**Cause.** The skip is kept per record, not per span or chunk. `_embedding_coverage` in `index_jobs.py` deletes the record's row whenever a batch or merge covers any of its spans. `worker.py` drops a skip whose span is not finished. `search.py` counts all spans of a record that has a row.

**Can it happen?** Not at 256 and 48. A model input is two special tokens, the prefix (3), the header (at most 48), a line break (at most 1) and the body (at most 256). Each part is counted alone, and the tokenizer splits at the white space between them. That gives about 310. In 38,311 passages built from added tokens, combining marks, U+FDFA, controls and long headings, renderings included, the longest was 309. All five channel names have at most 5 tokens, so the header "channel alone" cannot break this.

**Whose files.** The repair needs `index_jobs.py` and `search.py`, which were reserved, besides `worker.py`. It can do without a new table: keep the row until the record's passages are all covered without a skip, and let search work out the exact spans with `_missing_chunks`, as it already does for mixed records. It should come before any version with larger limits.

### F-CHR2-03 · low · does not block · some rules have no test

These single edits pass `test_chunk_structure`, `test_increment10b` and `test_reference_chunker`, and each gives a wrong result:

| Edit | Input that shows it |
| --- | --- |
| Windows recount the raw piece instead of its body | A long indented code line with words, combining marks and runs of U+0085; two window ends move |
| A marker run keeps the blank line before it | `250×"one " + "\n\n>\n> " + 250×"two " + "\n"`: the first chunk must end at 1002, the edit gives 1001 |
| Header limit `<` instead of `<=`, both places | Channel `cli`, headings `Root` and `42×"one " + "x"`: exactly 48 tokens, `Root` must stay. With 45 words, the shortened heading loses one word too many |
| A bare pipe line as delimiter row | `"\|\n\|\nTitle\n===\n"` is a heading, the edit makes it a table |
| Delimiter row that begins or ends with U+000B; header row that begins with one | `"a \| b\n\v- \| -\n"`, `"a\n-\v\n"`, `"\v\| a \|\n\|-\|-\|\n"` |

One more edit passes `test_increment10b_db`: not discarding staged parts of an unknown identity. The code does discard them, as I saw in my own run. I did not try that edit against other modules.

**Repair.** Add the inputs as fixed cases.

## State of the prior findings

| Finding | State | What I saw |
| --- | --- | --- |
| F-CHR1-01 | Closed | The heading is whole: `[0,1016) [1016,1030)`; with four markers `[0,1004) [1004,1024)` |
| F-CHR1-02 | Closed | `[0,2) [2,1025) [897,1207) [1207,1214)`, no empty chunk; two full paragraphs around U+0085 give `[0,1026) [1026,2047)`. The author's log shows the first edit killed; the function that held the second is gone |
| F-CHR1-03 | Closed | Version 2 leaves no such chunk; the version 1 window of white space has the path of its own section |
| F-CHR1-04 | Closed | `[0,2) [2,1026) [1026,1429)` |

## The other questions

**The body rule.** Counting, packing, windows, renderings and the model input all take the body, with Unicode's `White_Space`.

- **Long texts.** I lowered the length at which counts are put together from lines from 4,096 to 4 characters. 664,095 sums over 57 kinds of pieces (added tokens, combining marks, U+0085, joined emoji, Hangul parts, private use, controls) all equal the true count of the body.
- **The cache** holds exact counts by exact text, within one call.
- **Structure.** The product and the reference agree in 25,200 generated texts with the pinned tokenizer at maxima 7, 12, 20 and 256. I compared regions, heading paths and spans too, which the integrator's programs do not. They also agree in 646 project files, whole up to 150,000 characters. My own checks, which use neither program's idea of a unit, found no chunk above the maximum, no gap, no split region that fits and no chunk of white space beside other text. The one exception is at a maximum of 7 with an overlap of 1: two U+FDFA have 8 tokens, so a window can end where the one before it ended. The window rule itself gives that, and the reference does the same. At 256 and 32 it cannot happen, since no character has more than 6 tokens; 6,000 hostile lines showed none.
- **Both programs wrong together?** I wrote 87 examples from the CommonMark and GFM texts as I remember them, with the block tree worked out by hand. All match the product.

**Results that the ratified text gives and that are of little use.** They are no errors.
- A lone `>` line can be a chunk of its own when neither neighbour can take it within the target (point (a) of the last round). None occurs in 2,216 project files; a lone `---` does, a few times.
- A line that holds several hundred U+0085 between two words has a window of white space only, embedded as the header alone.

**Version 1.** Identity, windows, spans, model inputs and heading paths are equal in 2,500 hostile texts with random spans and 500 project files. 76 vectors are equal byte for byte. The key purpose of the label index, which contains the identity, is equal too.

**Old and new version 2.**
- Plans, waiting counts and ready scopes select by the full identity. If the comparison in `published_vectors` is removed, the CH-1 test fails.
- A part staged under the earlier identity is discarded by the first batch of the new one, and its rows are not used.
- The new CH-1 start is real: a published old segment, a record in the delta and a live page token. The old search does evaluate similarity. During the build, neither the new search nor the old token opens a vector, and the search names both records as waiting. For the token the test accepts either a refusal or a page without similarity; both satisfy the text.

**Time and memory.** 25 hostile inputs at 100 and 400 KB, old and new in turn. The ratio new to old is 0.02 to 1.02. For four times the size the time grows by 3.3 to 6.3. I ran the five steepest cases again up to 1.6 MB: four times the size takes 4.8 to 5.6 times as long, against 4.7 to 5.9 before. So this is a little more than linear, but not new; the worst of them takes 15.7 s, 16.4 s before. The slowest case is nested items with own text: 7.9 s for 400 KB, 8.2 s before, linear. A 5 MB text of repeated lines takes 0.8 s, 27 s before; with varied lines the time is equal (26 s for 3.6 MB). Peak memory is within 5 MB of the old code in three cases.

**Are tests weaker?** No. The changed expectations follow the amendment. `part.strip()` in some tests also removes U+001C to U+001F, which `White_Space` does not, but a separate test fixes that difference.

**The three stale mutant entries.** Two lost their anchor on 4 December (`93f1aa8`), one on 6 December (`b15652f`). They do not matter for this subject: I made the same three edits on today's code, and the named tests kill all three. The entries should get new anchors, or else they only look like evidence.

## What was run

Everything at `nice -n 19`. I kept to five processes at once, except for about ten minutes when two groups of four overlapped.

- **Tests:** `test_chunk_structure` 46, `test_reference_chunker` 58, `test_increment10b` 20, `test_increment10b_db` 43: all pass over TCP. Also `test_increment16c8b` 5, `test_increment16c8d_db` 10 and `test_search_waiting_db` 46 (one skip): all pass. `test_increment16c8b_db` ran into my limit of 590 seconds: no failure in the 69 results it had printed, 16 of them skips. I ran its CH-2 case for stored vectors separately, and it passes.
- **Database cases of my own:** deletion after the change of identity (four runs and the repaired copy), skipped passages (four cases), staged parts of the earlier identity.
- **Mutants:** 30 of my own. 15 were killed, among them the three stale ones. Of the 15 others, nine break a rule (F-CHR2-03: eight in windows, runs, header and tables, and the staged parts). Four showed no effect that I could find: the prefix sum without trimming, marker runs or own text cut by sentences, and header suffixes tried from the heading's start. Two concern cases that cannot occur or are checked twice: skipping also for version 1, and the identity check in `vectors`.

## Not examined

- Tests that need Unix sockets and the modules not named above. For those I rely on the author's logs. I did not check the author's total of 1,751 tests or repeat the 93 registered mutants.
- The amendment and the reference as subjects, beyond the points above.
- Full CommonMark, GFM and Unicode conformance. I had no third parser.
- Inputs above 5.3 MB, search quality, and an upgrade of a real instance.
- Correction and redaction of a record in an old segment. They use the same rewrite as F-CHR2-01, so I expect the same failure, but I did not run them.

## Required answers

- **Material findings:** the three above. I launched no agents.
- **Realized results and null envelope:** yes, development evidence only. I examined chunk ranges, counts, regions, paths, model inputs, fixture vectors, catalog and deletion states, waiting counts, timings, memory and mutant outcomes. Materially not examined: the list above.
- **Variants:** the code before and after and the reference; one copy with a lowered threshold; one scratch repair for F-CHR2-01, the only one I tried; 30 mutants. Selection was by the clauses of the amendment and of §§9.3, 9.7, 10.5 and 12.7. The project files are the same ones the author and the integrator used; there was no held-out set. The author reports at least nine timed states, and I know no more about earlier ones.
- **Recorded tensions with accepted D1/D2 authority:** no judgment here rests on D1 or D2; the governing text is D4. In D4's own records I read SC-CH-01, which the amendment settles, and D-210's note that the last edits of the amendment had no reviewer. I did not search the other project records for tensions.
