**UPMS round-five independent review — 4 December 2026**

Reviewer/asserter: **GPT-6 Astra, OpenAI family, AI**, outside the author’s family. **SSDP 7.2.1**, software-design review workflow. No subagents. Shared specifications and previous OpenAI reviews remain common-mode limitations.

**No new Serious Challenge. Decision: NO-PASS as CH-1’s oracle.** Unaffected previous passes stand. This is technical review, not ratification or production acceptance.

**F-079-R4-01: its concrete repair is confirmed.** The original notification now produces exactly:

```text
(0,43,0,(),(0,))
(43,84,1,("-- CI bot",),(0,))
```

However, the repair rejects another valid table class.

**F-079-R5-01 — High — Unconsumed definition-shaped table headers are rejected**

Location: `tests/reference_markdown.py:228–230`, particularly the new `_definitions(...)` guard; D4 0.79 §9.7.

Concrete input, expressed as a Python string:

```python
"[r]: /u\n| --- |\nReady\n---\n"
```

This can occur in a table documenting Markdown reference syntax. The first line is table-header content, not a consumed reference definition. Both cmark-gfm and GitHub’s renderer produce a one-column table followed by a thematic break. GFM allows inline content in table headers. [GFM tables](https://github.github.com/gfm/#tables-extension-)

```text
Required: (0,26,0,(),(0,))

Observed:
(0,8,0,(),(0,))
(8,26,1,("| --- | Ready",),(0,))
```

The guard prematurely interprets the header as a definition even though the delimiter never entered setext processing. A colon delimiter, `:---`, reproduces the defect; quotation and list wrappers also reproduce it.

**Bounded repair:** distinguish definitions actually consumed during the attempted setext transition from untouched definition-shaped paragraph content. Reject the exhausted paragraph in the former case; allow table recognition in the latter. Preserve coverage and add fixed pipe/colon, quotation/list, and original-notification controls. Reconcile this shared transition rather than adding another syntax-specific exclusion.

**Complete disagreement-class accounting**

Below, `C(a,b,p)` means byte interval `[a,b)`, heading path `p`; omitted paths are empty. Regions are numbered consecutively, with default covered span `(0,)`. Strings use literal `\n` escapes. `M` denotes `tests/reference_markdown.py`.

Besides F-079-R5-01, the recovered differential sets exposed these **nonblocking comparator limitations or intended differences**:

- **Source-coordinate bookkeeping:** `[r]: /u\nT\n===\n` requires `C(0,8), C(8,14,("T",))`; external ASTs retain definition lines in heading coordinates. `> ```\nx\n` requires `C(0,6), C(6,8)`; cmark-gfm includes the following line in the fence’s reported end. Its setext ends and table starts have analogous bookkeeping differences. Candidate ownership: `M:123–127,204–208,233`; retain actual source boundaries.
- **Pipe-free one-column headers:** `Status\n| --- |\nReady\n---\n` requires `C(0,25)`. markdown-it requires a pipe in the header; `M:228–233` correctly does not.
- **Block-before-table precedence:** `| A |\n---\n` requires `C(0,10,("| A |",))`; `- A | B\n  --- | ---\n` requires `C(0,20)` containing an item and table. markdown-it’s earlier table recognition disagrees; `M:204–233` implements D4’s ordering.
- **Headers later in paragraphs, including lazy continuations:** `p\na | b\n--- | ---\n---\n` requires `C(0,22)`. `M:233` correctly selects the last paragraph line; comparator recognition/coordinates differ.
- **Definition-paragraph lifetime:** `[r]: /u\n2. Task\n===\n` requires `C(0,8), C(8,20,("2. Task",))`. markdown-it eagerly removes definitions; `M:177–178,204–220` follows the pinned CommonMark strategy.
- **Older base-parser behavior:** `[r]: /u\n---\n===\n` requires `C(0,16)`; `> p\n<span>\n# H\n` requires `C(0,11), C(11,15,("H",))`; `-\n\n\t# H\n` requires `C(0,8)`. cmark-gfm differs in definition/setext transitions, lazy type-seven HTML, and empty-item continuation. `M:204–216,199,141–143` agrees with CommonMark 0.31.2; these affect headings, fences and items. [CommonMark](https://spec.commonmark.org/0.31.2/)
- **Failed-table-attempt suppression:** `p\n--- | ---\na | b\n--- | ---\n---\n` requires `C(0,32)` under D4’s linewise rule. cmark-gfm’s `TABLE_VISITED` optimization suppresses retries; `M:228–233` retries. Record this renderer limitation, rather than importing its optimization as authority.

**Inherited low-severity candidate limit:** `M:98` strips indentation before checking the 999-character label bound. For `L="a"*997`, `"["+L+"\n  b]: /u\nT\n---\n"` should be one `C(0,1014,("["+L+" b]: /u T",))`; observed chunks split at 1008. This exotic boundary remains recorded. Bounded repair: count original label characters before normalization.

**Execution and custody**

Subject: `9322dbb28cf91dd46c5793c15f25877244660179`, branch `upms-increment-16c-chunker`. Hashes matched and were rechecked; worktree stayed clean.

Pinned Python/environment/tokenizer, `nice -n 19`: **8 tests in 29.165s; OK, two expected production-comparison failures**. No database suite ran.

Reran all 652 CommonMark examples, eight official GFM table examples, and recovered corpora of **6,000; 12,000; 17,576; 18,000; 20,000; 24,389; 40,000; and 2,816** texts. Comparators: CommonMark 0.31.2, markdown-it-py 4.2.0, cmarkgfm 2025.10.22, plus targeted GitHub rendering. Remaining structural disagreements were minimized and classified, not stopped at the first failure.

`W/` means `workplans/active/`.

| Input | Verified SHA-256 |
|---|---|
| `tests/reference_markdown.py` | `a199121976cfa08cefff14e6677bf181c5966db3e57db6b8a52e64b25431956e` |
| `tests/reference_chunker.py` | `4fa61b65a389c671c34c47a72731ce26f861992e366a1b94ac46c83b9ca86426` |
| `tests/fstruct.py` | `092604afb1a8b967f3246f182d0835d95cbcb2268d72216144bf244f30dc8ec3` |
| `tests/test_reference_chunker.py` | `f0684667c2a82fcb0d0dd9f3429da7b6223ddd214d8baf6484254fabab9ab32c` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_79.md` | `ab13f7e63ffcba109a285e4f145b245d42468754a8e8ba18effb17e885459ebc` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_81.md` | `48a8a37539651fa5485e195cd62c938b6b1c731c0dd3dd29f3e1698ac85bb0ec` |
| `W/UPMS_Slice_1a_Core_Increment_16c3_Independent_4_Astra_Review.md` | `d61b50dc37f3659af628e8da8bb84f2af7a482f08bb8bdb7b1f08c2e58cd2581` |
| Main checkout `AGENTS.md` | `af69fa7430787541bcac1d455a9683c01564a4f0a9c57261cbe4ed20fa431f5b` |
| `multilingual-e5-small-614241f/onnx/tokenizer.json` | `0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39` |
| `commonmark@0.31.2/dist/commonmark.js` | `4d124568b8d4490df72fea8aa0f9a144c5b581b0de0eb63d3a996104b2797edc` |
| CommonMark 0.31.2 `spec.json` | `d431b29d97b6f73e69d547109cf5081578fac931e72afe95639ebe766c1b2a20` |
| cmarkgfm 2025.10.22 `cmarkgfm/_cmark.abi3.so` | `e0ebe71289db5a8feff0485858c116087f37c67d15ff2b1d53d0a2ddebcacbb7` |

**Material findings:** F-079-R5-01 blocks oracle fitness; the original R4 witness is repaired.

**Realized results/null envelope:** produced, ran and reviewed deterministic diagnostics. Examined structural parsing and chunk metadata; not exhaustive conformance, retrieval quality, database integration or assembled CH-1 qualification.

**Variants:** one unchanged candidate; four suite mutations; multiple comparator implementations and adaptive witness reductions. Corpus reruns overlap. No held-out study data used.

**Tension search:** prior chunker reviews, workplan index and semantic history, including predecessor findings and CH-1/§9.7. No new upstream challenge established. Broader D1/D2 evidence and remote issues were not re-reviewed.