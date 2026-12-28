# UPMS increment 16c: test T145 repaired after its review

- Date: 26 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Method: SSDP 7.2.1. Base: snapshot F78. Text: row and note T145 of evidence 1.89, Amendment 7 (D-222). Review: `UPMS_Increment_16c_Boost_T145_Sol_Review_2026-12-26.md`, NO-PASS, F-B41-01 to -10.
- This report replaces the claims of `UPMS_Increment_16c_Boost_T145_Report_2026-12-26.md`, which stays as it was. Only the test and the mutant list changed, not the product.

## Result

- **(a) and (c) each ended without a disagreement, once, at full size, on the files named below.** Whether they close is for the review to say.
- The reviewer's three faults that had passed now fail for the reason they name. The order fault still passes; the row does not ask for the order.
- **No wrong product answer was found.** (b) was not run; the test refuses it.

| | (a) | (c) | small |
| --- | --- | --- | --- |
| Records, deletions, plans | 1,152, 12, 1,000 | 88, 6, 400 | 56, 6, 160 |
| E1 segments before the merge, after it, after the rebuild | 18, 17, 18 | 22, 21, 21 | 14, 13, 13 |
| Matching spans over all plans, at each comparison | 11,353 | 1,678 | 909 |
| Prunes checked, at the two comparisons | 13,341 and 14,698 | 6,078 and 6,066 | 1,330 and 1,423 |
| Fewest plans that find an E1 segment by one record's term | 28 and 24 (10 needed) | 14 and 15 (1 needed) | 8 and 10 |
| Plans through the English, Chinese, fallback rule | not asked | 206, 7, 7 (5 needed) | 68, 7, 7 |
| Ranking gaps | none | none | none |
| Time | 27 min | 2.7 min | 1.5 min |
| Peak memory (PSS) of test and database together | 297 MiB | 226 MiB | 219 MiB |

**The small part is a regression test and closes nothing.**

## What each run is bound to

All three: test `5cc04ec4…`, product tree `f1d77904…`, seed 164805. Each log prints these on its first line, and each record holds them with the settings and the whole manifest. The product digest is the SHA-256 of the lines "digest, two spaces, path" for all files of the package in path order.

| Part | Manifest digest | Record, SHA-256 |
| --- | --- | --- |
| a | `0c85f8358c17f0962b2bb6ae2397ed3c087ea2147f9f8bd4cb64364cde5bc255` | `5b88af066325011d8552f589fafa8cf7274f8fb2939594908bff7f8a21d093ac` |
| c | `8f965515faec4e4cf95acf2a1229f1999eedac5c8b7ae469d5fc0283f30a5c1c` | `8682afd97e92e8373f681f1b50a500551fdb1b05fc5526f2d60c4e832c04d6d3` |
| small | `0d1e17c4e772058bb303e1b6340a56dbc2e2b71c1103004f06b9d865d3f4b381` | `c679479ee83e75c653ce28e7a9507aaa4279360c9c98b6a91376c7d018d44d26` |

(a) started with 17.5 GB of free disk. Other jobs then took it down to 14.2 GB while (a) ran; I did not stop it. It used 0.14 GB itself.

## The findings, judged

I accept all of them. F-B41-07 needed no repair.

| Finding | What changed |
| --- | --- |
| -01 groups | Each evaluator call is compared before the calls are joined. The exact groups and the complete list before the page are compared with repeats, each with its own record, scope, and cited sources and representations. |
| -02 plans | Plans count as distinct by the terms they ask for. The five repeated plans are gone. A word must be one word and a phrase several in the Chinese rule's dictionary lane, which reads Latin text too. Every atom must be representable under all three rules. |
| -03 sequence | The held deletions pass their barriers first and are kept back by identity; then the others are purged. Both tiers are checked after every append and at the hold. The merge inputs must be exactly the two appended batches. |
| -04 reference | The fixture keeps its own ledger of texts, sources and requested edits. The reference analyses the ledger's text; what is read back must equal it. Tags and declarations are read independently. The inventory of segments comes from the catalog table. |
| -05 reads | Each judgment is tied to the segment whose postings were opened last, and each confirmed identifier to its place. Every read from the store must be explained by a judged span or the source that a rendering cites. A ruled-out segment may not be judged at all. |
| -06 publications | A trigger logs every change of a segment or stored body with its transaction. Every commit is judged, also one that lasts a moment. A rebuild may open no old segment, and each new segment must hold only spans that its own job analysed. Repeated postings count. |
| -07 ranking | The record now names the plan and the number of spans of each gap. None occurred, so the cause of the earlier one stays unknown. |
| -08, -09 | This report, and the mutants below. |
| -10 length | See below. |

**Corrections to the old report.** Its first full run of (a) *failed*: one plan of 1,000 was reported as incomplete. I then changed the check so that gaps in the ranking statistics are counted and do not fail. Its passing run of (a) had one such gap and would have failed the old check. That (c) passed twice, that a restart cut one run, and the class of the first failure are my observations; the records do not prove them.

## Length

The test has 733 lines, 83 more than before. The tuning of the plans is gone: they take one record of each batch in turn. What F-B41-03 to -06 ask for costs more: the ledger, the commit log, the trace of reads and the checks after each append.

- I kept a short generator instead of a file of fixed plans, because the note asks for a fixed "plan generator and seed". Schedule, deletions and plans are complete before the first capture.
- I kept the adapter for spans analysed once. The matcher takes texts, and it lies in the product tree, which I may not change.

## Mutants

All 25 fail in the small part, each at an assertion about its own fault.

| Group | Mutants |
| --- | --- |
| Stopped by the exact content of a segment | merged summary of the first input only (now the real boundary); summary or postings without one whole record; purged terms kept; paths left out |
| Stopped by the membership or the commits | merge of only the last input; merge that keeps, drops or moves a whole record; merge published twice; purge in place, now with a correct survivor set; barrier that waits for the purge (caught at the first purge, before any comparison) |
| Stopped at the rebuild | copies the old index without reading; reads the texts and still copies |
| Stopped by the comparison | lost match; segment wrongly ruled out; index never used; every record judged; other spans judged; rendering's hit lost; group loses a hit; group names another record; loss before the page; waiting span passed over |
| Stopped by the ledger | rendering with a word nobody asked for |

The old in-place purge mutant had never edited anything: the database refused it. In the first round six mutants crashed during capture and one ended in an error of its own. I did not count them. All seven were caught properly when repeated. A full disk is the likely reason, but was not recorded.

## Limits and open points

- Reads and judgments are seen at five product functions and at the store. A product that judged by another path without reading from the store would not be seen.
- Decryption, the key function for naming a term, and the matcher's module are shared with the product, as the note or the review allows.
- No record of the fixture has a tag or declaration, so that part of the E2 comparison is empty.
- Not run: the full suite, (b), other seeds.
- Proposed by me, not accepted: layout, number of deleted pairs, shapes of the plans, and counting combinations with a positive word for the rule quotas.

**Variants.** One seed. Five versions of the test ran on the small part: the first missed a plan quota, the second had a fault of its own at the rebuild, the last three agreed. No check or plan was changed because of a disagreement. The quotas of (a) were computed once without the product before its run.

## Files

| File | SHA-256 |
| --- | --- |
| `tests/test_t145_db.py` | `5cc04ec4cb6cae76be9daa198715b28714970d765f0cf1f8244cc2c864452d3e` |
| `tests/review_mutants.py` | `601ffdb6a820c1eabd7e73ad9afe218dff1fa23e8e3670810b3f035e2bdb2b26` |
