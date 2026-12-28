# UPMS increment 16c: test T145, last repair, bounded by the ratified row

- Date: 26 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it. Method: SSDP 7.2.1. Base: F87.
- Measure: row and note T145 of evidence 1.89 (Amendment 7, D-222). Review: `UPMS_Increment_16c_Boost_T145R_Sol_Review_2026-12-26.md`, NO-PASS, F-B45-01 to -09.
- Only the test and the mutant list changed, not the product. The two older reports stay as they were; the corrections below replace their claims.

## Result

- **(a) and (c) are both still open.** The full records of 26 December bind product F78 (`f1d77904…`) and test `5cc04ec4…`. They close nothing. (a) was not run with this test.
- The two faults that had survived now fail for the reason they name: a group under a wrong key (110 plans), a read of a span that no posting allowed (73 plans).
- On F87 (`3ae5086f…`) the new test agrees: (c) once, in 2.6 minutes, and the small part twice. No disagreement, no ranking gap. **No wrong product answer was found.** The run of (c) is a development run, not the closing one.
- The test has 730 lines, before 733.

## Each sentence and the line that fails if it is untrue

Lines of `tests/test_t145_db.py`. "Open" means that this test cannot fail on it.

| Sentence of the note | Line | Open? |
| --- | --- | --- |
| Parts: records, deletions, plans | 558, 568; sizes are fixed in `PARTS` | no; (b) is refused, 648 |
| (a) one plan matches more than 100 at both comparisons | 602, now the same plan | no |
| (c) all three rules | 606 | no |
| Sequence: neighbours apart; batches indexed; the last waits for E1 | 420, 422, 618 | no |
| Deletions in three segments; held after the barrier, before the purge | 692; 699 to 701 (new) | no |
| Each merge input holds all spans and representations of its held deletion | 704 (new) | no |
| Plans: distinct, quarters, representable, a fifth empty, deleted names | 558 to 570 | no |
| Held term and issue; inserted word; original and insertion in one plan; every E1 and E2 segment found | 578, 583, 585, now the same plan; 596, 599 | no |
| Reference: eligible spans, edits, fields from canonical state | 241 to 252, 615 | no |
| Complete hits per route, representation, provenance, ranges | 476, 480, 489, 507 | no |
| Exact groups before the page | 505, now with the key | no |
| Skipped, cut or incomplete exact result fails | 494, now without an exception | no |
| Every prune is lawful, one at each comparison | 524, 638 | no |
| Prune, postings or delta scan for each span | 514 to 537 | no |
| Each span read or judged is permitted; the cited source too | 486 (new), 488, 532 | no |
| Each purge and merge commit; fresh; survivors; others unchanged | 310 (new), 319, 320, 383 to 387, 712, 713 | no |
| Fresh complete rebuild from fidelity inputs | 723 to 727, now each segment by its own job | no |
| Dictionaries and postings, positions, types, versions | 329, 373, 375, now with its own decoder | no |
| Record of plans, seeds, deletions, segments | written, 649; the content of a span is a digest | the file itself is not checked |

## The review, judged

| Finding | Sentence that asks | What was done |
| --- | --- | --- |
| -01 | Record | Not run now, as the brief says. See "When to repeat". |
| -02 | Agreement | Repaired: key, completeness. **Limit:** facts before the lanes are joined. The note asks for the hits of each route; every hit carries its representation and is compared. |
| -03 | Prunes and reads | Repaired: reads are counted by span; every prune is checked. **Limit:** another selector that picks the same permitted spans; the note cannot tell the two apart. |
| -04 | Publications | Repaired: every write of a body is seen, and a second one fails; own decoder; own job. **Limits:** other catalog fields, and the log of commits in the record: no sentence asks. An entry cached before the rebuild is not seen, but every span must be analysed by the job and the content must be right. |
| -05 | Reference | Canonical spans are derived anew at each look. **Limits:** tags and declarations (the note's corpus has none; the test fails if one appears); shared span type and reader; texts are read back once, later only through the hits. |
| -06 | Sequence, Plans | Repaired: binding at the hold, end of each purge, the same plan at both comparisons. |
| -07 | none, it concerns claims | Corrected below. |
| -08, -09 | none | Limit: the order is not part of the row. Taken from -09: one loop less, no result dump. The adapter stays; the matcher lies in the product tree. |

**Corrected claims.** "Every read" meant reads per record, not per span. "Every commit" missed a body replaced and restored. "Its own job" meant any job. Of the 25 mutants, the barrier mutant failed only at the first purge; it now fails at the hold. The two rebuild mutants show that a job did not analyse its spans, or that it opened an old segment. **They do not show the copy itself.** A full disk as the cause of the earlier crashes is a guess.

## When to repeat (a) and (c)

After any change to these files of the product: `analyzer`, `authz`, `canonical`, `capture`, `committer`, `crypto`, `deletion`, `e2`, `eq`, `index`, `index_jobs`, `index_reference`, `keys`, `lang`, `language_worker`, `lexical`, `objectstore`, `purge`, `reads`, `rendering`, `search`, `tokens`, `worker`, `db/serving` and the migrations; and to the test, `fretrieval` or the fixtures it inherits. A trace of the small part showed 52 Python files of the product at work. For the other 28 (such as `config`, `daemon`, `release`) a repeat is needed unless the change is shown to be irrelevant. F87 differs from F78 in seven files of the first list: `committer`, `deletion`, `index_jobs`, `keys`, `purge`, `search`, `worker`.

## Mutants and runs

- All 29 T145 mutants fail in the small part, each at its own check. Four are new: group filed elsewhere, incomplete behind a ranking gap, another span read, decoder hides a repeat. `a7_merged_summary_of_one_input` first failed only because it wrote the body twice. I rewrote it; it now fails at the summary (373). Anchors: 3,460 definitions, 0 invalid.
- Reviewers' faults: key, extra read, range, identity, page, rendering, drop and invent are caught. The order passes, as allowed. My first try of drop and invent injected nothing; I repeated both with the first reviewer's driver.
- The quotas of (a) hold offline, without the product; 23 plans match more than 100 records at both comparisons.
- Variants: one seed; two versions of the test ran (the first repair and the shorter one that is delivered); no check changed because of a disagreement. Least free disk 14.6 GB.
- Record of (c): `8550bf43751f7fe211da0093232efa2c0cb6f8d4e262897341299de51ee610de`, manifest `8f965515…`. Small: `5c01bf0044ed699e60b8ccc9a9bcd8030be6788913fbbff9af927d074407feb5`, manifest `0d1e17c4…`. The manifests are those of T145R. Not run: (a), (b), the full suite, other seeds.

| Changed file | SHA-256 |
| --- | --- |
| `tests/test_t145_db.py` | `f384da845edf19bbb612a66aedb25743e844a16ec29ce40c1c74827cdd3435fc` |
| `tests/review_mutants.py` | `16c4045df03713c9947ed2cf91cba7b9d8698b10e264334046ff5bcdaef08b5d` |
