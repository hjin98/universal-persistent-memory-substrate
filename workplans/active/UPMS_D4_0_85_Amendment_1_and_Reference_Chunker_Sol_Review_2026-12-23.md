# D4 0.85 Amendment 1 and reference chunker review

**Amendment 1, draft 1 — NO-PASS.**  
**Reference chunker and tests — NO-PASS.**

Codex, outside reviewer of Claude’s two subjects · 23 December 2026 · SSDP 7.2.1.

## SERIOUS CHALLENGE SC-CH-01 remains open at D4

Let `H = "# " + "one " * 254 + "\n"` and `G = "\x85\n\n"`. At the default limits, `H` costs 256 tokens and `H+G` costs 258. The old preceding-chunk rule covers gaps between units. Extending it to this terminal gap cannot preserve both coverage and the cap. Draft point 2 gives the reference a way out, emitting `[0,1019)` and `[1019,1023)`. The second chunk is a three-token gap. The retained Packing clause authorizes last-resort windows for an oversized sentence or line. State expressly that an isolated gap may be one chunk even when it fits, and may use windows when it exceeds the cap. The following cases also require an owner decision.

## Findings, highest weight first

1. **High · Gap assignment has no single order or window rule.** At default limits take `G+A+G+B`, with `A = "one " * 253 + "\n"` and `B = "two " * 255 + "\n"`. `A` costs 254, either gap alone adds two, both add four, and `B` costs 256. Point 2 leaves the leading gap out. Giving it to `A` first yields chunk ends 1017, 1021, 2042, as observed. Assigning the interior gap first and handling the leading gap afterward yields ends 4, 1021, 2042. Before a windowed sentence, `H+G+"one "*300+"\n"` also pits the right-fit test against cutting a prefix with the oversized unit. After a windowed unit, attaching a gap extends the emitted chunk beyond the window rule’s input. Keep the fitting-region shortcut, descend to the fitting units and oversized leaves, then assign whole-line gaps left to right in each region. Try the preceding emitted unit or last window, then a fitting following unit, then emit the gap alone. State explicitly whether an oversized following leaf can take the gap before tokenization, and whether a last window’s chunk can extend past its computed end. Give an all-white nonempty input one region with no units. This single pass can replace the overlapping prose once the owner chooses the prefix rule.

2. **High · Region and marker rules need a priority.** In `"\x60\x60\x60\nx\n\x60\x60\x60\n\u3000\nTitle\n===\n"`, the fence ends at byte 10 and the complete setext heading begins there. The white-space region rule also sends the U+3000 line back to the fence. The reference now gives the heading priority. In `">\n> # A\n"` the marker is in a region with no leaf block to own it. In `"> one one one one\n>\n> Next\n"` at maximum 6 the reference packs the marker with `Next` after descending into the first block. Point 1 specifies block membership and leaves that marker’s fate at descent open. It also leaves physical white-space lines and white-space-only sentence fragments, such as the middle of `"One.\x85 \x85Two.\n"`, under competing rules. Give actual heading and fence source first claim, define marker ownership at each descent and when no leaf exists, and state which rule owns a white-only fragment within an otherwise nonblank physical line. [CommonMark 0.31.2](https://spec.commonmark.org/0.31.2/) · [UAX #29 sentence rules](https://www.unicode.org/reports/tr29/#Sentence_Boundary_Rules)

3. **High · The reference uses interval containment where point 3 requires the start position.** For version 1, use `"# A\n\n\u00a0\nB\n===\n"` with byte spans `[0,4), [4,8), [8,14)`. The all-white window `[4,8)` starts in section `A`. The next section starts at byte 5. The draft gives path `A`. The reference gives an empty path because it still tests the window’s end. Test only the start for an all-white chunk. Preserve the normal containment test for other chunks. In the text, make clear whether this path rule affects the header alone or also `expand`’s enclosing-section decision under §10.8, since `A` cannot enclose that entire window.

4. **High · The Effect and evidence claims need changes.** The amendment leaves version 1’s span windows and embedding inputs alone. Its path rule can change metadata, and the separate parser repairs also change paths of visible text. Version 2 inputs change even on ASCII. For `">\n" + "one "*254 + "\n\nNext\n"` the old reference emits ends 2, 1020, 1025 and the new one emits 1020, 1025. This changes vector inputs, stored chunk ranges and numbers, and the source of proposal excerpts. §9.7 item 1 requires a new identity and rebuild for a constituent change. D4’s statement about no deployed increment-10b windows and the 4 December statement about version 2 not serving do not establish the draft’s December inventory claim. Document the changed surfaces and follow item 1, or seek an explicit owner decision amending it with verified deployed and bench segment status. The existing F-STRUCT expectations passed. Evidence 1.89 CH-1 and Appendix B still need exact expected cases for the changed windows, regions and precedence, and CH-2 needs affected header/input cases. Agreement alone would allow the same unstated choice in both implementations.

5. **Lower · Very small caps lack a valid window.** With `"㌕\n"`, maximum 2, target 1 and overlap 1, four tokenizer source offsets begin at the first scalar. There is no legal positive endpoint. Old and new both raise `ValueError`. State and enforce which parameter sets are admitted, or specify the outcome when a scalar cannot fit.

## Five repairs and test checks

The named witnesses pass. The type-7 change distinguishes opening `<pre/>` from closing `</pre>`. The label preserves NUL and the heading retains its first Unicode-white line. The added tests keep a fitting nested item whole after a bare marker and a fitting heading whole before U+0085. The last repair relies on the proposed priority over accepted Coverage. F-079-01’s escaped-pipe table controls also passed. [CommonMark HTML blocks](https://spec.commonmark.org/0.31.2/#html-blocks) · [CommonMark NUL handling](https://spec.commonmark.org/0.31.2/#insecure-characters) · [GFM 0.29 tables](https://github.github.com/gfm/#tables-extension-)

The three new test methods caught all five isolated reversals and the reversal of the all-white path special case. They missed three reversals that changed valid test inputs in separate probes. Removing attachment **before** a cut unit made an extra gap window, removing attachment **after** its last window moved bytes 49–55 to the following unit, and retaining empty quote nodes restored the two-byte ASCII marker chunk. Add exact range and path checks for those cases and the cross-section window.

## What ran and what remains outside this review

D4 0.85 and evidence 1.89 matched D-209. I ran the requested reference suites (6 tests, including 1,200 corpus inputs under both versions) and the by-construction suite (1 test, 400 texts). I wrote 25 initial case predictions before running the reference, then followed up at the default limits and checked surviving mutants. The case record covers gaps around cuts, starts and ends, and gaps within items, quotations, fences and tables. Variants were the submitted code, the two old modules paired with the submitted tests, and nine one-change copies from the submission. The copies tested whether each named behavior was detected, with targeted controls for survivors. No variant was selected for adoption and no retrieval data was used for selection. No agents were launched. Runs used the supplied environment and tokenizer, `nice -n 19`, and one Python process at a time. [Predictions](../../scratch/sol-review/cases.py) · [Observed ranges](../../scratch/sol-review/cases.log) · [Default-limit checks](../../scratch/sol-review/default_cases.log) · [Mutation results](../../scratch/sol-review/mutations.log) · [Surviving-mutation witnesses](../../scratch/sol-review/survivors.log)

```sh
bash scratch/sol-review/run.sh -m tests tests.test_reference_chunker.ReferenceOnFStruct tests.test_reference_chunker.ReferenceOnCorpus
bash scratch/sol-review/run.sh -m tests tests.test_reference_chunker.ReferenceOnBuiltDocuments
```

This produced and reviewed deterministic review evidence on chunk ranges, ownership, heading paths, tokenizer counts and test sensitivity. Those can change index inputs or undermine CH-1. The envelope excludes full Markdown and Unicode conformance, the product and its product-comparison tests, real index contents, ONNX vectors, search and expand responses, retrieval quality and deployment. The product was not sought elsewhere.

For the upstream check I read hash-matched D1 1.22 and D2 1.18 (§4 item 2 and §5 item 4), and searched the D1/D2 reviews, the D4 retrieval and chunker reviews, Owner Questions 29 and semantic history for chunk boundaries, earlier versions, rebuilds and identity tensions. D2 keeps exact positions span-wide and requires a rebuild for a changed embedding model or quantization. The verdict on a changed *chunker* uses D4’s explicit additional constituent rule. Astra’s D4 0.39 F-A39-06 records constituent-coverage gaps. D-209 binds the later evidence requiring constituent changes. The F-39 history records the earlier header issue with speaker identity. I found no directly applicable recorded D1/D2 tension for these gap decisions. Native issue and deployment records were unavailable in this review.

## Subject SHA-256

| File | SHA-256 |
|---|---|
| `scratch/new/amendment-draft1.md` | `2800ed8d5e4129bb3f1ec51ac3e3bc9a34ed7a4ea9fa1e0fb128eb079622d1b2` |
| `tests/reference_chunker.py` | `0e56e7500cc0d560f3cf0d378a7f7692bf97e5d0fc41d310217931d95b5be69e` |
| `tests/reference_markdown.py` | `6f591455d65ea841a8cca664f18e2585e9f08f55afed2e987f23811e9728c59e` |
| `tests/test_reference_chunker.py` | `72c924a781256db48a8d6acacaff39d89b202df2b77ef021d9e2f56b9c9b42bf` |
