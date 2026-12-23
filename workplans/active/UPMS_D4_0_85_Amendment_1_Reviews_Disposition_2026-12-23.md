# UPMS D4 0.85 · Amendment 1 · the outside reviews and their disposition

23 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6), the author of the amendment and of the reference chunker. It accepts nothing: the amendment waits for the product owner.

**Subject for ratification:** `UPMS_D4_0_85_Amendment_1_2026-12-23.md`, SHA-256 `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820`.

**Reviewer:** Codex (GPT-6.2 Sol), twelve reviews, `UPMS_D4_0_85_Amendment_1_and_Reference_Chunker_Sol_Review_2026-12-23.md` and `..._Review_2_...` to `..._Review_12_...`. Each names its subject by hash. Their links into `scratch/` point to working copies that are not in the repository.

## Where it stands

| Subject | Last verdict |
|---|---|
| Reference chunker, its parser and its fixed cases | **PASS** in review 10, for the changes of that round; the code is unchanged since review 8 |
| The amendment | **NO-PASS** in review 12, on one example alone: it did not say which line end it means |

After review 12 the author replaced "and a line end" by "followed by one LF (`\n`)", the repair that the review names, and brought the status lines at the top up to date. **No review has seen this last edit.** No finding is open against a rule of the amendment.

## What the reviews changed

| Reviews | What was found | Answer |
|---|---|---|
| 1 to 5 | The rules relied on how the tokenizer treats white space. Each time a further input broke them: blank lines, U+0085, combining marks, the text `<mask>`. | Given up. Version 2 now leaves out the white space at a text's two ends when it counts, cuts and embeds. This does not depend on the tokenizer. |
| 6 to 8 | The rule held, and SC-CH-01 is closed (review 8). The text left cases open: where paragraphs, list items and tables end, link definitions alone, lines of white space, the Unicode version, the header's format, a query that is too long. | Stated in points 1 to 6. Point 3 replaces a whole paragraph, so that no older sentence contradicts a newer one. |
| 9 to 12 | Closing checks of the changed sentences only. | Repaired one by one. |

## The author's own check

The reference and the product's chunker were written separately from the text. The author compared them at small limits (maximum 3 to 12), where each end of a block shows in the result. 54,000 random texts gave no difference in the final state. Two limits: the author first put one rule of the amendment into a scratch copy of the product, and left out table lines with a lone pipe, a vertical tab or a form feed, since the product does not have those rules yet. The header rule, written again from the text, agreed with the product on 30,000 random headers.

**Not relied on:** the author's count of project files whose chunks change ("74 of 240"). It already used the new way of cutting long texts on both sides, so it is too low, and its list of files cannot be bound. It is not in the amendment.

## Left for later

- The product's chunker does not follow the amendment yet. That is the next code round (F-CHR1-01 to -04).
- The key-offer label path of §12.1 does not say what happens when a label is too long for the model (reviews 8 to 12; it was so before this amendment).
