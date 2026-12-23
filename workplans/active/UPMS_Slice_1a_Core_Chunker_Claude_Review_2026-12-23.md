# Review of the Slice 1a-core chunker (D4 0.85 §9.7) · 23 December 2026

## Verdict: NO-PASS

Three defects break rules that §9.7 states plainly. All three are in embedding version 2, and all three are regressions: the chunker before this change handled the same inputs correctly.

- **F-CH-01.** The chunker can emit an empty chunk. When one falls between two spans, the worker fails and the capture never gets its version 2 vectors.
- **F-CH-02.** A line of only no-break or ideographic space becomes a chunk, and a vector, of its own.
- **F-CH-03.** A list item that begins with a heading is split although it fits.

The repairs are small. No windowing defect was found in version 1, the version served by configuration 1. The Markdown reading is otherwise strong. On the first 80,000 bytes of 1,650 of the project's own documents (100,130 chunks under version 2) the code and the oracle agreed everywhere. The defects need particular shapes.

**Who reviewed.** I am Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code. Claude wrote the D4 text and the oracle. So this is outside review of the code only, not of the text or the oracle. It accepts nothing.

## Subject

Commit `6100052`, as an export. I changed no subject file.

| File | SHA-256 |
| --- | --- |
| `src/upms/chunks.py` | `a4b94299d4787f826fe3ebf4f9f3aaac262b09505c684564e2fa1268a5d53f68` |
| `src/upms/chunk_markdown.py` | `2d597a286f5351c633c63964689d2851c4d319f1d356f0de8e1a01f189376647` |
| `tests/test_chunk_structure.py` | `e5325105866cdad73446bf70f91451af7e6aab297c69b910dd29204169fd76ea` |
| D4 0.85 | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| Evidence 1.89 | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |

Both authority hashes match the owner's ratification record of 22 December 2026.

## Ruling on SERIOUS CHALLENGE SC-CH-01: it stands, and it is narrow

The clauses of §9.7 item 3 that meet are:

1. "never more than 256 (**initial default**), counted with the version's tokenizer over the chunk's own text"
2. "no chunk boundary falls inside them unless the heading alone exceeds the maximum"
3. "whitespace between units belongs to the preceding chunk"
4. "The chunks of a revision cover every byte of its text"

A heading of exactly 256 tokens followed by a line that costs tokens cannot meet all four. No clause says which one yields.

**The report's example is not the clearest one.** There `Body.` follows the U+0085 line directly. CommonMark does not treat U+0085 as blank, so both lines are one paragraph, and one can argue that the white space is inside a unit. Put a blank line after the U+0085 line, or let nothing follow it, and that escape is gone. In both of those cases the oracle cuts the fitting heading into windows and the product keeps it whole. So the two readers of the text differ, and the report's "both agree" holds only for its own example.

**How narrow.** I counted a line of every `White_Space` character after a heading line. Only U+0085 adds tokens (two). The others are absorbed by the space the heading's own line end already costs. The conflict is not special to headings: any unit of 255 or 256 tokens has it.

**Smallest sentence that settles it,** in the Coverage clause:

> White space between units belongs to the preceding chunk or, when that chunk would then exceed the maximum, begins the next one.

**Meanwhile** today's behaviour for headings is acceptable. It keeps the maximum, the heading and every byte, and it is what the sentence above would require. This challenge does not block.

## Blocking findings

### F-CH-01 · high · an empty chunk, and a capture that never gets its vectors

**Place.** `chunks.py`, `_block_runs`, called from `_units` with an empty range.

**Cause.** After a region's own heading or fence, `_units` asks `_block_runs` for the rest of the region. If the enclosing list item continues into the next region, the rest is empty but the item still overlaps it, so an empty run is yielded. It becomes a chunk when the last piece before it is a window or is too full to join. A fence in a quotation followed by a white-space line can do the same.

**Input.** `"- # " + 300 × "one " + "\n  ## Next\n  text\n"`. Version 2 gives `[0,1019) [891,1204) [1204,1204) [1204,1221)`. The oracle and the old chunker give no empty chunk.

**Consequence, observed in a database test with the product's own span division:**
- When a span boundary falls at that point, the empty chunk cites no span. `worker.py` line 345 reads `locator.spans[0][0]` and raises. An unclosed 270-word English code fence in a list item, a line of U+3000, then a Chinese paragraph is enough.
- The revision failed with `index_input` in every attempt over eight builds, with growing delays between attempts. It stored no version 2 vector.
- The first rebuild of the scope published nothing, for the other captures too. They were published by the second.
- Otherwise the empty chunk is stored with a vector made from the header alone.

**Repair.** Yield nothing from `_block_runs` when `start >= end`. Add a test that every chunk has `start < end`. The report's stress pass checked coverage and numbering, but not this.

### F-CH-02 · medium · chunks of white space only

**Rule.** "whitespace between units belongs to the preceding chunk", with "White space is Unicode's `White_Space`, in whole lines".

**Place.** `chunks.py`, `_block_runs` and `_item_runs`.

| Input | Result |
| --- | --- |
| A 220-token paragraph, a blank line, a line of U+00A0, a blank line, a 220-token paragraph | `[881,885)` is a chunk of white space |
| The same with U+3000, or after a windowed sentence | The same |
| `"\n- - "` + 300 tokens | `[0,1)`, one line end, is a chunk |
| `"- > - "` + 300 tokens + `"\n\n"` | The last line end is a chunk |

Lines with only U+00A0 are common in text exported from web pages, and U+3000 lines in Chinese text. Each such chunk is embedded, stored (observed) and can be proposed. When the next unit is short, the white space joins the following chunk instead of the preceding one. The last two rows are older than this change.

**Repair.** Do not treat a paragraph or indented code block of only `White_Space` as a unit. In `_item_runs`, give white space around nested items to the preceding run, or to the first run when there is none.

### F-CH-03 · medium · a fitting list item is split when it begins with a heading

**Rule.** "A unit wholly inside one region that fits the maximum is never split". A list item is a unit, and CH-1 tests this clause.

**Place.** `chunks.py`, `_units`: the region's heading is always taken as the first unit, even inside an item.

**Input.** `"- ## Step\n  " + 230 tokens + "\n\nAfter " + 100 tokens`. The item counts 234 tokens. The product gives `[0,10) [10,933) [933,1339)`, so the heading stands alone. The oracle and the old chunker give `[0,933) [933,1339)`.

**Repair.** Take the region's blocks from the outermost, as for any region, and reach the heading only when its item does not fit.

**One cause.** Which unit owns the text between units is decided in four places: the heading branch of `_units`, `_block_runs`, `_item_runs` and the sentence step. A scratch prototype that used one rule for the first two removed F-CH-01, F-CH-03 and most of F-CH-02. It passed all 46 tests of the four chunk modules. So the present tests cannot see these defects.

## Findings that do not block

- **F-CH-04 · low · both versions · a heading or fence is missed.** An item whose only content is an empty quotation is taken for an empty item, because quotations are not recorded as its children (`chunk_markdown.py`, three tests of `item.children`). `"10. >\n\n    # Title\n    Body text.\n"` has a heading by CommonMark's list item rule. The product finds none, so the path is empty and `expand` finds no section. Repair: mark the item as not empty when a quotation starts in it.
- **F-CH-05 · low · version 2 · a heading line is divided from its region.** After a fence, a line of U+00A0 directly above an underlined title is part of the heading by CommonMark, and "every line of its text included" begins the region. The product puts that line in the fence's region. Repair: end the fence's white space at the next heading's start.
- **F-CH-06 · low · both versions · a single `-` after link definitions.** In `"[a]: /u\n-\nTitle\n===\n"` the product starts an empty list item. By CommonMark's parsing strategy the paragraph is still open, and an empty item cannot interrupt it, so the heading is `- Title`. The text is thin here, and the case is very rare.
- **F-CH-07 · low · test gaps.** See the mutants.

## Recorded limits and open text

- **Marker-only quotation lines (`>`).** They are not white space, and §9.7 does not say who owns them. Product and oracle both count them with the paragraph before. A paragraph of nearly 256 tokens can then be split although it fits alone. This belongs with the SC-CH-01 sentence.
- **A white-space line directly above text after a heading.** The product gives it to the heading's chunk, the oracle to the paragraph. The text supports either. For a paragraph before it, the product does the opposite.
- **Cost constant.** Growth is linear, but packing recounts the chunk for each added unit. Version 2 needs about 43 s per MB for one-character lines. By extrapolation, a 10 MiB file of that kind takes about seven minutes. The old code cost the same.

**Oracle errors found.** In these the product is right:
- `<pre/>` alone on a line is not an HTML block.
- A heading whose first line is only Unicode white space was cut in two.
- A NUL in a heading's text should stay as written.
- A fitting nested item below a bare marker line was joined to the marker and then split.
- A fitting heading before a U+0085 line was cut into windows.

## Answers to the other questions

**Embedding identity (question 3).** Keeping the identities is right. Item 1 asks for a new version when a constituent of the definition changes. The ratified definition did not change; the code departed from it, and item 3 says so: "No deployed index holds such windows." It does matter for configuration 1:
- Taking the first 60,000 bytes of 62 project documents as one span each, version 1 windows differ between old and new code in 53.
- They also differ in 186 of 300 random Chinese spans.
- The affected segments are any A segments, of either version, built by earlier code under these identities.
- `expand` recomputes chunks, so an old proposal's number can name other bytes. `best` groups by revision and number, so old and new chunks of one revision can also collide.
- The version check cannot see this. Any instance that has A segments needs `upms rebuild --tier A` for each version it holds, before it serves or is measured. This is an operating step for the owner's hand-off, not a code defect.

**Where chunking runs (question 4).**

| Place | Bound |
| --- | --- |
| Worker, `similarity.vector_inputs` | Outside the daemon. A slow input delays one lane |
| `search._missing_chunks`, version 2 only | The deadline is checked between records, not inside one |
| `reads.expand`, both versions | No bound. The whole revision is chunked in the daemon with its snapshot open |

One native tokenizer call holds the interpreter: 2.8 MB in one sentence paused another thread for 1.18 s. These limits are older than this change. No input raised an exception, lost a byte or grew faster than about linearly.

**Same structure and numbers (question 5).** `expand`, the worker and `_missing_chunks` call the same `split` with the revision's spans in order. Version 2 numbers depend only on the text. Version 1 numbers depend on the spans, and `_missing_chunks` does not run for version 1. `_section` uses the same `_structure`. `search` skips a stored chunk without spans; the worker does not (F-CH-01).

**`revision_conflict` in T04 (question 6).** Not the chunker. The test failed while publishing an E1 or E2 rebuild, and neither tier calls the chunker. The test drives its own worker against a restarted daemon whose background work (purge, language detection) can change the state the build was bound to. The test already waits for one such case. I judge it an older race in the test. The log keeps only the code, not the reason, so I cannot name which condition fired. The test is skipped in my sandbox, so I could not repeat it.

**Tests (question 7).** No expectation was weakened.
- The changed region case in `test_increment10b.py` follows the white-space rule of §9.7.
- The three expected-failure marks were rightly removed.
- CH-2 lost its exception table and now compares every stored chunk with F-STRUCT, which is stricter.

**Size (question 8).** 805 lines are mostly justified. Container, HTML, definition and table rules all decide where headings and fences are. Two things could be smaller:
- The four places that own gaps (above). One rule would be shorter and would have avoided the three blocking defects.
- `_Counts` (about 55 lines) relies on how this tokenizer treats line ends. It is correct on everything I tried and avoids repeated counting in nested lists. It is worth keeping only with its test.

## What was run

Host load was 5 to 12 on 32 cores, everything at `nice -n 19`, at most 6 processes.

| Check | Amount | Result |
| --- | --- | --- |
| Differential fuzz of the product | 104,200 inputs | Differences resolved as above |
| The same with known classes neutralised | 280,000 inputs | Found F-CH-03 to F-CH-06 |
| The same on two scratch prototypes | 490,000 inputs | No gap or empty chunk |
| Odd Unicode windows, both versions | 4,400 inputs | No difference |
| `_Counts` against direct counts | 144,000 slices | No difference |
| Project documents, first 80,000 bytes, version 2 | 1,650 files | No difference |
| Cost cases at 100, 200 and 400 KB, both versions | 53 kinds | Linear, factor at most 1.6 |

Many fuzz runs used a smaller maximum (5 to 40 tokens) in both chunkers, so that block boundaries show. The blocking findings were then repeated at 200 and 256.

Slowest cases at 400 KB, version 1 and version 2 in seconds: one-character lines 0.69 and 17.90; `x` with carriage returns 0.97 and 17.67; `A! ` repeated 0.57 and 9.86; `[a` lines 0.64 and 8.77.

**Suite.** Nine modules, all passed: `test_chunk_structure` 15, `test_reference_chunker` 8, `test_increment10b` 18, `test_increment16c8b` 5, `test_increment10b_db` 37, `test_increment11b_db` 57, `test_search_waiting_db` 34 (1 skipped), `test_increment11e_db` 17, `test_increment16c8d_db` 10. The database modules ran over TCP.

**Blocked.** `test_increment16c8b_db` needs Unix sockets, which my sandbox blocks. I tried its T04 case, and it was skipped. I did not run the other modules the report lists.

**Mutants.** Codex's: I ran 31 of its 32 chunk mutants and all 31 were killed by an intended test. The remaining one needs the database and was not run.

Mine: 38, of which 22 were killed and 16 survived.
- **Real gaps, 8:** a region of exactly the maximum; an HTML block cut by lines instead of sentences; an item's own text between nested items as one unit; the descent into that text; a blank line inside a quotation within an item; five spaces after a list marker; a tab that crosses a container's edge; a ten-digit list number.
- **No difference found, 8:** the overlap restart (two), a window joining a unit, sorting the token starts, the white-space cursor after a fence, the first-count cache, the empty text, the end of indented code.

**Clean-up.** I stopped two of my own runs early and removed the two temporary clusters they left. Four small `rclone` and volume folders from the same minutes may also be mine. I left them, because I could not show whose they are.

## Not examined

- The D4 text and the oracle as subjects of review.
- Full CommonMark and GFM conformance. I judged from the specifications as I know them. I had no network and did not use a third parser.
- Inputs above 2.8 MB, and the tokenizer's native worst case.
- Search quality, the retrieval bench, and any deployed index.
- The report's own timings and its counts for modules I did not run.
