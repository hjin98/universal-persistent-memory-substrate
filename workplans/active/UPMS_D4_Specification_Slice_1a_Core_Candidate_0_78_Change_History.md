# UPMS D4 Specification, Change Map (Candidate 0.77 → 0.78)

4 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.78 closes the readings found by the reference chunker's review and the deletion and recovery review. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_78.md` | `c28af7c2065b3eb80b8e00ea4a9c82620dda9b5c05d4a95670c582e4fc8d5fcf` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-I16C3-01 and the readings of `UPMS_Slice_1a_Core_Increment_16c3_Independent_Astra_Review.md` | §9.7 |
| A re-issue whose text is lost (`UPMS_Slice_1a_Core_Increment_16c5_Claude_Independent_Review.md`) | §14.4 |

## Edits

### 0.78.1 title

Was:

````text
Slice 1a-core, Candidate 0.77

````

Now:

````text
Slice 1a-core, Candidate 0.78

````

### 0.78.2 date

Was:

````text
**Date:** 3 December 2026

````

Now:

````text
**Date:** 4 December 2026

````

### 0.78.3 revision 0.78

Was:

````text
**Revisions 0.76 and 0.77** change references only. It is bound with core candidate 6.34, the retrieval annex 6.32, D2 candidate 1.18 and evidence candidate 1.79. Change maps:
````

Now:

````text
**Revisions 0.76 and 0.77** change references only; 0.77 was ratified (D-208, `UPMS_Owner_Ratification_D207_Package_2026-12-03.md`). **Revision 0.78** states the chunker readings that the reference chunker and its review found open (§9.7; `UPMS_Slice_1a_Core_Increment_16c3_Independent_Astra_Review.md`, SC-I16C3-01), and what a re-issue does when the text it needs is lost (§14.4; `UPMS_Slice_1a_Core_Increment_16c5_Claude_Independent_Review.md`). It is bound with core 6.34, the retrieval annex 6.32, D2 1.18 and evidence candidate 1.80. Change maps:
````

### 0.78.4 change maps

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77_Change_History.md`;
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_78_Change_History.md`;
````

### 0.78.5 parents

Was:

````text
**For revisions 0.75 to 0.77:** D-207, core candidate 6.34 and D2 candidate 1.18; this revision is conditional on their ratification.
````

Now:

````text
**For revisions 0.75 to 0.78:** D-207, core 6.34 and D2 1.18, ratified with 0.77 (D-208).
````

### 0.78.6 bound with

Was:

````text
Candidate_1_79.md` (the acceptance evidence)
````

Now:

````text
Candidate_1_80.md` (the acceptance evidence)
````

### 0.78.7 §9.7 the Markdown reading

Was:

````text
a fenced code block inside a list item or quotation is a fenced code block too, and a heading may be underlined. A **heading line**
````

Now:

````text
a fenced code block inside a list item or quotation is a fenced code block too, and a heading may be underlined. Where their text leaves the structure open, CommonMark's parsing strategy (its appendix) decides it: a line is tried as a new block before it continues a paragraph, and as a table after every other block. A **heading line**
````

### 0.78.8 §9.7 white space

Was:

````text
and never forms a region.

````

Now:

````text
and never forms a region. White space is Unicode's `White_Space`, in whole lines: the indentation of a line with text stays with that line.

````

### 0.78.9 §9.7 blocks and sentences

Was:

````text
blocks (a table, a list item, a paragraph ended by a blank line); sentences inside a paragraph or list item (UAX #29 sentence boundaries, and for Chinese also after `。`, `！`, `？` and `；`);
````

Now:

````text
blocks (a table, a list item, a paragraph ended by a blank line, its link reference definitions included, a heading, a code block, an HTML block, a thematic break; a quotation is read as the blocks in it, and a block that a region boundary divides is a smaller block in each region); sentences inside a paragraph, heading, HTML block or list item (a sentence ends after any run of `。`, `！`, `？` and `；`, and what lies between such ends is divided at UAX #29's sentence boundaries);
````

### 0.78.10 §9.7 nested items and closing marks

Was:

````text
one that does not fit is split into its own text and its nested items. Closing quotation marks and brackets after a sentence's last mark stay with the sentence.
````

Now:

````text
one that does not fit is split into its own text and its nested items, each run of its text between nested items being one unit. Closing quotation marks and brackets (Unicode categories Pe and Pf, `"` and `'`), the characters UAX #29 ignores, and the spaces and line end after a sentence's last mark stay with the sentence. The Unicode version belongs to the chunker's identity (item 1).
````

### 0.78.11 §9.7 packing

Was:

````text
   - **Packing.** Within one region, adjacent units are packed in order into chunks up to a target of 200 tokens (**initial default**), never more than 256 (**initial default**), counted with the version's tokenizer. A region that fits the maximum is one chunk. A unit wholly inside one region that fits the maximum is never split; a larger unit is split into its next smaller units; a single sentence or line above the maximum is cut into windows, the only overlap.

````

Now:

````text
   - **Packing.** Within one region, adjacent units are packed in order into chunks up to a target of 200 tokens (**initial default**), never more than 256 (**initial default**), counted with the version's tokenizer over the chunk's own text, without special tokens, prefix or header. A unit, or a piece of a split unit, joins the chunk before it when both together count at most the target; otherwise it begins a chunk. A region that fits the maximum is one chunk. A unit wholly inside one region that fits the maximum is never split; a larger unit is split into its next smaller units; a single sentence or line above the maximum is cut into windows, the only overlap; each window is a chunk that no other unit joins.

````

### 0.78.12 §9.7 item 4 heading text (SC-I16C3-01)

Was:

````text
4. **Sections and the header.** A **section** is a heading line with the text up to the next heading line of the same or a higher level; a chunk's **heading path** is the chain of headings whose sections contain it. Sections are computed from the text under every version, are used by the header and by `expand` (§10.8), and are never used for packing. Under version 2 a chunk's vector is computed from `passage: `, a header, a line break and the chunk text. The **header** gives the record's channel and the chunk's heading path, read for the embedding job from the revision's protected fields and listed in its input manifest (core §8.4; §24 reading R-18), at most 48 tokens (**initial default**), the heading path shortened from its root. **No identity of a record's author, speaker or addressees is added to embedded text**: only the original or rendered text, the channel and the heading path are embedded, since authorship is never a ranking input (D1 F-39; core §9.13). The header adds no posting or position to E1 and is never returned as memory text.

````

Now:

````text
4. **Sections and the header.** A **section** is a heading line with the text up to the next heading line of the same or a higher level; a chunk's **heading path** is the chain of headings whose sections contain it, white space at the chunk's start aside. A heading's text there is its source text: inline marks, escapes and entities as written, without the heading's own marks and those of its list item or quotation, trimmed, and the lines of an underlined heading joined by one space. Sections are computed from the text under every version, are used by the header and by `expand` (§10.8), and are never used for packing. Under version 2 a chunk's vector is computed from `passage: `, a header, a line break and the chunk text. The **header** gives the record's channel and the chunk's heading path, read for the embedding job from the revision's protected fields and listed in its input manifest (core §8.4; §24 reading R-18), at most 48 tokens (**initial default**), the heading path shortened from its root. **No identity of a record's author, speaker or addressees is added to embedded text**: only the original or rendered text, the channel and the heading path are embedded, since authorship is never a ranking input (D1 F-39; core §9.13). The header adds no posting or position to E1 and is never returned as memory text.

````

### 0.78.13 §14.4 a re-issue whose text is lost

Was:

````text
a fresh preview and confirmation where the operation needs them (§12.6), and a new `execute_at` for a bulk deletion.
````

Now:

````text
a fresh preview and confirmation where the operation needs them (§12.6), and a new `execute_at` for a bulk deletion. If the replacement text of a correction or redaction can no longer be recovered, `--reissue` is refused with `payload_unavailable{reason: reissue_replacement_lost}` and changes nothing: the entry stays unresolved and its scope contained until the owner sets it aside. Setting it aside applies neither the correction nor the redaction. The owner is told that the original stays in force, and that its text can be served again once its payload is available, and corrects, redacts or deletes it by a new request.
````
