**UPMS round-four independent review — 4 December 2026**

Reviewer/asserter: **GPT-6 Astra, OpenAI family, AI**, outside the author’s family. **SSDP 7.2.1**; software-design review workflow. No subagents. Shared specifications and prior OpenAI reviews remain common-mode limitations.

**No new Serious Challenge. Decision: NO-PASS as CH-1’s oracle.** Unaffected prior passes stand.

**F-079-R3-01: repair confirmed.** All four new fixed expectations pass, including the ordinary setext-heading control.

**F-079-R4-01 — High — Definition-only paragraphs become spurious tables**

Location: `tests/reference_markdown.py:204–234`, particularly `228–233`; D4 0.79 §9.7 items 3–4.

Concrete generated build notification, plausibly pasted into Markdown chat; every line ends with LF, and `-- ` includes one trailing space:

```text
Build passed; see [log].

[log]: /build/42
-- 
CI bot
---
Next deployment: staging.
```

The signature delimiter is an established email convention. [RFC 3676 §4.3](https://www.rfc-editor.org/rfc/rfc3676#section-4.3)

CommonMark 0.31.2 and GitHub’s GFM renderer both produce a level-two heading whose source title becomes `-- CI bot` under D4. The link definition contributes no heading text. [CommonMark §4.7](https://spec.commonmark.org/0.31.2/#link-reference-definitions)

The reference recognizes that the initial paragraph contains only a definition, rejects an empty setext heading, but then reuses that definition as a table header with delimiter `--`. The final `---` becomes a thematic break, suppressing the heading and its mandatory boundary.

Executed version-2 output, one default span:

```text
Expected:
(0, 43, 0, (), (0,))
(43, 84, 1, ("-- CI bot",), (0,))

Observed:
(0, 84, 0, (), (0,))
```

A blank line after the definition makes the reference agree; Chinese notification text reproduces the omission.

**Bounded repair:** reconcile the active paragraph after setext processing consumes its link definitions, before table recognition, while retaining their bytes for coverage. Preserve pipe-free headers. Add fixed witness/control expectations.

**Verification:** commit `2d3dce461e26c6fef6667b0a5902b4a1ed082f5c`, branch `upms-increment-16c-chunker`. Supplied hashes matched and were rechecked; worktree remained clean. No files changed. Requested pinned execution used `nice -n 19` and the specified environment:

```text
Ran 8 tests in 29.302s
OK (expected failures=2)
```

Expected failures concern production comparisons. No database suite ran.

`W/` denotes `workplans/active/`.

| Input | Verified SHA-256 |
|---|---|
| `tests/reference_markdown.py` | `6c288587c88edee3e3c6970a760a7e45d28c4ee6c87188a67867ec53c63208c3` |
| `tests/reference_chunker.py` | `4fa61b65a389c671c34c47a72731ce26f861992e366a1b94ac46c83b9ca86426` |
| `tests/fstruct.py` | `65b9510bbfa72a7ed9bd88705a814b131b1dbcb3160474488053f06df19d010f` |
| `tests/test_reference_chunker.py` | `f0684667c2a82fcb0d0dd9f3429da7b6223ddd214d8baf6484254fabab9ab32c` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_79.md` | `ab13f7e63ffcba109a285e4f145b245d42468754a8e8ba18effb17e885459ebc` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_81.md` | `48a8a37539651fa5485e195cd62c938b6b1c731c0dd3dd29f3e1698ac85bb0ec` |
| `W/UPMS_Slice_1a_Core_Increment_16c3_Independent_3_Astra_Review.md` | `b16079c5bbf73daa8466f916d9d29dea9f9a191d9fe28fe15911bd0df658371d` |
| `W/UPMS_D4_0_79_Evidence_1_81_Reference_Chunker_Independent_2_Astra_Review.md` | `6b07db9938249c6edb3a232896d5dc71bf62061ce8843c0224f4ad92903fef04` |
| Main checkout `AGENTS.md` | `af69fa7430787541bcac1d455a9683c01564a4f0a9c57261cbe4ed20fa431f5b` |
| `../downloads/multilingual-e5-small-614241f/onnx/tokenizer.json` | `0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39` |
| `commonmark@0.31.2/dist/commonmark.js` | `4d124568b8d4490df72fea8aa0f9a144c5b581b0de0eb63d3a996104b2797edc` |

**Material findings:** F-079-R4-01 blocks oracle fitness; the requested repair itself holds.

**Realized results/null envelope:** produced, ran and reviewed deterministic diagnostics. Examined structure and chunk metadata; did not establish exhaustive conformance, retrieval quality, database integration or assembled CH-1 qualification.

**Variants:** one unchanged candidate; four suite mutations; exploratory corpora of 12,000, 18,000 and 2,816 texts; 652 official CommonMark examples; adaptive witnesses/controls. Reruns overlap. No held-out study data; earlier search history limited to supplied records.

**Tension search:** searched prior chunker reviews, workplan index and semantic history for CH-1, §9.7 and predecessor findings. No new upstream challenge established. Broader D1/D2 evidence and remote issues were not re-reviewed.

