**UPMS round-three independent review — 4 December 2026**

Reviewer/asserter: **GPT-6 Astra, OpenAI family, AI**; outside the author’s family. Governing method: **SSDP 7.2.1**. No subagents. Shared specifications and prior OpenAI reviews remain common-mode limitations.

**Decision: NO-PASS as CH-1’s oracle.** No new Serious Challenge. One D4 implementation blocker. All unaffected prior passes stand.

**F-079-01: repaired.** Escaped pipes retain cell content. The three fixed expectations pass, including escaped-only first and last cells and explicit outside pipes.

**F-079-R3-01 — High — Valid one-column tables become headings**

Location: `tests/reference_markdown.py:228–229`; D4 0.79 §9.7 items 3–4.

Concrete realistic status table, with a final newline:

```text
Status
| --- |
Ready
---
```

GFM permits optional outside pipes and inconsistent use between rows. Here both header and delimiter have one cell; the result is a table followed by a thematic break. No earlier block rule competes with `| --- |`. [GFM §4.10](https://github.github.com/gfm/#tables-extension-)

The reference requires `"|" in paragraph.lines[-1]`, rejects the header, and subsequently converts the accumulated paragraph into a setext heading.

Executed version-2 result with one default span:

```text
Expected: (0, 25, 0, (), (0,))
Observed: (0, 25, 0, ("Status | --- | Ready",), (0,))
```

GitHub’s Markdown renderer produces identical table HTML for this witness and its `| Status |` control. The reference passes that control. Chinese `状态`/`就绪` and colon-aligned `:---` variants also reproduce the defect. `markdown-it-py` shares this omission, demonstrating why comparator agreement alone is insufficient.

**Bounded repair:** remove the mandatory header-pipe condition; retain delimiter validation, equal cell counts and §9.7’s precedence. Add fixed chunk/path expectations for headers without outside pipes, including Chinese and aligned variants. No specification change is needed.

**Verification and custody:** commit `f89f5b5d6a85aa5f29333bbddb8991926c2f4f5c`, branch `upms-increment-16c-chunker`. All supplied hashes matched and were rechecked; worktree remained clean. No files changed. The requested pinned Python/tokenizer execution used `nice -n 19` and the specified environment:

```text
Ran 8 tests in 29.162s
OK (expected failures=2)
```

The expected failures concern production comparisons. No database suite ran.

`W/` denotes this worktree’s `workplans/active/`.

| Input | Verified SHA-256 |
|---|---|
| `tests/reference_markdown.py` | `339162c21089ee59d296446443a25b90b3f9e4671546cb2b49abea78acfa4aa4` |
| `tests/reference_chunker.py` | `4fa61b65a389c671c34c47a72731ce26f861992e366a1b94ac46c83b9ca86426` |
| `tests/fstruct.py` | `06ced1851d61b5ae226774a9d1214a51592fdaf199733d40c0f712463fb22f60` |
| `tests/test_reference_chunker.py` | `f0684667c2a82fcb0d0dd9f3429da7b6223ddd214d8baf6484254fabab9ab32c` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_79.md` | `ab13f7e63ffcba109a285e4f145b245d42468754a8e8ba18effb17e885459ebc` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_81.md` | `48a8a37539651fa5485e195cd62c938b6b1c731c0dd3dd29f3e1698ac85bb0ec` |
| `W/UPMS_D4_0_79_Evidence_1_81_Reference_Chunker_Independent_2_Astra_Review.md` | `6b07db9938249c6edb3a232896d5dc71bf62061ce8843c0224f4ad92903fef04` |
| Main checkout `AGENTS.md` | `af69fa7430787541bcac1d455a9683c01564a4f0a9c57261cbe4ed20fa431f5b` |
| `../downloads/multilingual-e5-small-614241f/onnx/tokenizer.json` | `0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39` |
| `commonmark@0.31.2/package/dist/commonmark.js` | `4d124568b8d4490df72fea8aa0f9a144c5b581b0de0eb63d3a996104b2797edc` |

**Material findings:** F-079-R3-01 blocks oracle acceptance through incorrect structural metadata; F-079-01 is repaired.

**Realized results/null envelope:** produced, ran and reviewed deterministic diagnostics and review evidence. Examined parser structure and chunk metadata; did not establish exhaustive conformance, retrieval quality, database integration or assembled CH-1 qualification.

**Variants:** one unchanged candidate, four suite mutations, three exploratory corpora containing 6,000/15,716/40,000 texts, 652 official CommonMark examples, and adaptive witnesses/controls. Comparator reruns overlap; no held-out study data was used. Earlier search history is limited to supplied records.

**Tension search:** searched prior chunker reviews, the workplan index and semantic history for CH-1, §9.7 and predecessor findings. No new upstream challenge established. Broader D1/D2 evidence and remote issues were not re-reviewed.