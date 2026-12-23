# D4 0.85 · Amendment 1: version 2 counts and embeds a text without the white space at its ends

23 December 2026 · SSDP 7.2.1 · D4 · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified.** It needs the owner's ratification. The outside reviews and their answers are listed in `UPMS_D4_0_85_Amendment_1_Reviews_Disposition_2026-12-23.md`.

**Changes:**
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (SHA-256 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`), §9.7 items 2, 3 and 4, and §10.1;
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), CH-1 to CH-3, Q2-1 and row C-9.7-9.

Both were ratified by D-209. Everything else in them stays. This text replaces drafts 1 to 12.

## Why

SC-CH-01, raised by Codex: four rules of §9.7 can contradict each other. A chunk holds at most 256 tokens; a unit that fits is never split; no boundary falls inside a heading that fits; every byte is in a chunk, white space in the one before. When white space costs tokens, a heading of exactly 256 tokens and the blank line after it have no lawful chunk.

Earlier drafts made white space free by relying on what the pinned tokenizer does. Each time, a further case broke that: U+0085, combining marks, the literal text `<mask>`. This draft no longer depends on that. **White space at the two ends of a chunk is not counted.** So a chunk that takes in the white space around its units keeps its size, whatever the tokenizer does with white space, and the conflict cannot arise.

The reviews also found a few cases that the text leaves open, such as a line that holds only list or quotation markers, or a query longer than the model takes. Points 2 to 6 settle them. Point 3 replaces a whole paragraph, so that no older sentence stands beside a newer one.

## Text

**1. §9.7 item 2, the table.** After the row "Model, tokenizer, numeric form" insert:

> | What is counted and embedded | The text as written | The text's **body**: the text without white space at its start and end |

and after the table:

> Under version 2, wherever items 3 and 4 and §9.4 count the tokens of a stored text or rendering, cut it into windows or embed it, they take its body. Regions, units, positions, chunks and excerpts are those of the text as written. This rule belongs to the version's identity (item 1). Version 2 without it was never served; no plan, delta or continuation uses vectors of that identity, also not while the new ones are built. After all cutting, the whole model input of each passage is counted, special tokens included. A passage of more than the model's 512 positions is not embedded and is reported as §10.5 states; the other passages of the same text are embedded.

**2. §9.7 item 3, Regions.** After "and never forms a region" insert:

> , except that a text of white space only, if it is not empty, is one region and one chunk

and after the sentence that ends "the indentation of a line with text stays with that line." insert:

> A line of white space only that is one of a heading's source lines, or inside a fenced code block, stays with it.

**3. §9.7 item 3, Units.** Replace the paragraph "Units inside a region" by:

> - **Units inside a region**, from the largest. The Unicode version belongs to the chunker's identity (item 1); version 2 uses Unicode 18.0.0.
>   - **Blocks**, as CommonMark reads them: a table, a list item with the items nested in it, a paragraph with its link reference definitions (definitions that leave no text of a paragraph are a paragraph too), a heading, a code block, an HTML block, a thematic break. A quotation is read as the blocks in it, and a block that a region boundary divides is a smaller block in each region. A list item ends where CommonMark's parsing strategy closes it: before the line that closes it, or at the end of the text. Blocks of white space only are left out. Each run of lines that then belongs to no block, and is not white space only (a list marker or quotation markers alone on a line), is one unit.
>   - **Sentences**, inside a paragraph, heading, HTML block or list item. A sentence ends after any run of `。`, `！`, `？` and `；`, and what lies between such ends is divided at UAX #29's sentence boundaries. Closing quotation marks and brackets (Unicode categories Pe and Pf, `"` and `'`), the characters UAX #29 ignores, and the spaces and line end after a sentence's last mark stay with the sentence.
>   - **Lines**, inside a code block, a table (a one-column table included), a run of lines that belongs to no block, or text with no sentence boundary.
>
>   A unit that does not fit is divided by the first of these rules that applies: a list item with nested items, into the items directly inside it and its own text, each run of its own text before, between or after these items being one unit; a unit that holds blocks, into these; any other, into its sentences or lines. White space between units is no unit, and neither is a sentence or line of white space only, nor such lines at the start of a block or of a run of lines.

**4. §9.7 item 3, Coverage.** Replace "whitespace between units belongs to the preceding chunk" by:

> white space that belongs to no unit goes to the chunk before it in the same region, or to the region's first chunk if none is before it there, and white space at the start and end of a unit cut into windows goes to its first and last window

**5. §9.7 item 4.** After "white space at the chunk's start aside" insert:

> (a chunk of white space only is taken whole)

and after "the heading path shortened from its root" insert:

> : the channel, then, if any heading is left, ` | ` and the headings joined by ` > `, each as written. The whole header is counted, without special tokens. While it has more than 48 tokens, the heading nearest the root is dropped, except the deepest one. If the header with the deepest heading alone still has more, that heading is shortened from its start: the places where the sources of its last 48 tokens begin, or of all its tokens if it has fewer, are tried in order, and it begins at the first one with which the header fits. If none fits, the header is the channel alone

**6. §10.1, `semantic_text`.** Add at the end:

> When `semantic_text` is absent and the model input for `query_text` is longer than the model's 512 positions, the similarity route is not evaluated, and the answer says so (§10.4). The exact routes are not affected.

**7. Evidence specification 1.89.** CH-1's "no chunk exceeds 256 tokens" counts the chunk's body, and the constituents changed in turn include the rule of point 1. CH-2's and CH-3's expected vectors of version 2 are computed from the body, and both check that no model input exceeds 512 positions. In row C-9.7-9, "chunk text" is its body. Q2-1 gains a search without `semantic_text` whose `query_text` is too long for the model: the exact items are returned and similarity is stated as not evaluated; with a short `semantic_text` added, similarity is evaluated. CH-1 also starts from a published segment, a delta entry and a live continuation of version 2's earlier identity, and then changes to the identity of this amendment. While the new version is built, a new search whose plan binds the amended version 2, and that continuation, are run: neither uses a vector of the earlier identity, and the search states what is not yet embedded.

## Effect

- **Version 1, the serving one:** its windows, vectors and identity do not change. Point 5 can change the heading path of a window of white space only; version 1 neither stores nor embeds a path.
- **Version 2:** its identity changes. White space at a chunk's ends no longer counts, so a chunk can hold more text, and some chunk boundaries move in ordinary texts. For example, `one ` 256 times followed by one LF (`\n`) were two chunks, ending at bytes 1019 and 1025, and are now one. The embedded text loses its outer white space.
- **Header, inputs and queries:** the header's format, the limit of 512 positions and point 6 write down what the product already does.
- **Schema:** unchanged. The values of `embedding_version` for version 2 change, and so do byte ranges and chunk numbers where chunks move.
- **By the project's records** version 2 was never served, no retrieval bench has run on it, and no instance is deployed. The indexer builds it anew under §9.3 and §9.5.
- **Tests:** fixed cases, worked out by hand, that the reference chunker and the product must both meet.
- **Material realized record:** no field is added or removed. Inspectability surfaces: none.

## What would reopen it

A measured loss of retrieval quality that comes from leaving out the outer white space.
