**UPMS round-two independent review — 4 December 2026**

Reviewer/asserter: **GPT-6 Astra, OpenAI family, AI**. Governing method: **SSDP 7.2.1**. Outside the author’s Anthropic family; no subagents. Shared specifications and prior OpenAI reviews remain common-mode limitations.

**No new Serious Challenge. One new implementation blocker.**

| Subject | Decision |
|---|---|
| D4 0.79 with Evidence 1.81, fit for owner ratification | **PASS** |
| Reference chunker, fit as CH-1’s oracle | **NO-PASS — F-079-01** |

These are review judgments, not ratification, production acceptance or study qualification. Unaffected round-one passes stand.

**F-079-01 — High — Escaped-pipe cells suppress valid tables and invent headings**

Location: `tests/reference_markdown.py:104–106`, `_cells`; D4 §9.7 items 3–4.

Concrete input, as a Python string:

```python
text = "\\| | OR\n--- | ---\npipe | either\n---\n"
```

This is a realistic operator table followed by a thematic break. Its header has two cells: literal `|` and `OR`. GFM permits escaped pipes as cell content and optional outside pipes. The delimiter has two cells, so this is a table. [GFM §4.10](https://github.github.com/gfm/#tables-extension-)

`_cells` deletes `\|`, trims the result, then mistakes the remaining separator for an outside pipe. It reports **one** cell. Table recognition consequently fails, and the final `---` turns the whole paragraph into a setext heading.

Executed version-2 result, with one default span:

```text
Expected: bytes [0,36), region 0, heading_path (), spans (0,)
Observed: bytes [0,36), region 0,
          heading_path ("\\| | OR --- | --- pipe | either",),
          spans (0,)
```

The symmetric header `"a | \\|"` also fails. Adding explicit outside pipes makes the control pass. Independent `markdown-it-py 4.2.0` renders both failing inputs as tables followed by thematic breaks.

**Bounded repair:** count structural separators while preserving the presence of escaped-pipe cell content; identify outside pipes without deleting that content first. Add fixed chunk/path expectations for escaped-only first and last cells, with and without outside pipes. This is a determined D4 implementation defect, not a reason to change §9.7.

**Disposition of requested repairs**

- **SC-078-01: repaired.** Evidence §6.6 now defines separate shortcut-validation episodes, with their own seeds, outside the study’s 300. Sampling inherits the stated generator; batches stop when every required cell reaches its count, never according to scores. Every draw and generator revision is retained. Core §15.2 and Evidence §6.1 still govern the unchanged comparative population, so neither requires amendment. Held-out isolation and the prohibition on redrawing its sample remain. Generator development is adaptive, but the stopping rule introduces no score-based sample selection.
- **F-078-01: repaired.** The heading and nested-fence witnesses now have the required boundaries. Trying lists first does not establish a GFM violation: the ambiguous `- | -` delimiter is resolved by §9.7’s explicit precedence. Controls `-| -`, `--- | ---`, and `| - | - |` remain tables. The independent parser agrees.
- **F-078-02: original defect repaired.** Escaped labels of 999 and 1,000 characters now produce the required distinct heading/region outcomes. A near-limit multiline label shortened by indentation stripping remains an exotic counting-boundary limit, not a blocker; the independent parser also accepts it.

No additional material precedence defect or realistic input with two admissible §9.7 answers was established.

**Verification and custody**

Subject: `upms-increment-16c-chunker`, commit `d6a44bcb4e0da87b7a86ea5f5428e5f753dbce33`. Worktree clean before and after; no files or Git state changed. All eight supplied hashes matched and were rechecked. Both change maps replayed byte for byte.

Requested pinned execution used `nice -n 19`, the specified environment and tokenizer:

```text
Ran 8 tests in 29.084s
OK (expected failures=2)
```

Those expected failures concern production/reference agreement. No database suite ran.

In the table, `W/` means this worktree’s `workplans/active/`; `M/` means the main checkout’s same directory.

| Input | Verified SHA-256 |
|---|---|
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_79.md` | `ab13f7e63ffcba109a285e4f145b245d42468754a8e8ba18effb17e885459ebc` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_79_Change_History.md` | `1d63f87fcd08a118f9f378da971424c567d54884497373569be94021d7023789` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_81.md` | `48a8a37539651fa5485e195cd62c938b6b1c731c0dd3dd29f3e1698ac85bb0ec` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_81_Change_History.md` | `1fdd7ecaadd56445733d06f7f0c038f713498326d3d9a4b27efa1c59cb98e8ac` |
| `tests/reference_markdown.py` | `963c5b75f83c3babbb859ae05919d99a72106ad84cb60fd1d47a53075cc54328` |
| `tests/reference_chunker.py` | `4fa61b65a389c671c34c47a72731ce26f861992e366a1b94ac46c83b9ca86426` |
| `tests/fstruct.py` | `6cc450e02ba1ec48bca846a2f43ef32fc0c59783903fa4514c80664c8e9094ab` |
| `tests/test_reference_chunker.py` | `f0684667c2a82fcb0d0dd9f3429da7b6223ddd214d8baf6484254fabab9ab32c` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_78.md` | `c28af7c2065b3eb80b8e00ea4a9c82620dda9b5c05d4a95670c582e4fc8d5fcf` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_80.md` | `5b5f726daddb55c51a269d6f4edf59241e0b3eb9ff6fc5e2a882a2dcffc15bcd` |
| `W/UPMS_D4_0_78_Evidence_1_80_Reference_Chunker_Independent_Astra_Review.md` | `9438cbf6b86c7ba1535fc157faa002ab18d9d8ec8d0e2e9d8bb23e471d5b860c` |
| Main `AGENTS.md` | `af69fa7430787541bcac1d455a9683c01564a4f0a9c57261cbe4ed20fa431f5b` |
| `M/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `M/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md` | `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |
| `M/UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `M/UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| `M/UPMS_Owner_Ratification_D207_Package_2026-12-03.md` | `ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0` |
| `M/UPMS_D207_Package_Independent_3_Astra_Review.md` | `9af03454c272928b2629fd94700f1f2696b2f2b396e4e9298bec8f6c422b99ac` |
| `M/UPMS_Slice_1a_Core_Increment_16c1_Claude_Independent_Review_4.md` | `3ee52a6917f8e215af09eeee133802ec8960543b43cae30b27b57edbfb29f23e` |
| `.dev/downloads/multilingual-e5-small-614241f/onnx/tokenizer.json` | `0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39` |

**Closing disclosures**

**Material findings:** F-079-01 blocks oracle acceptance because exact structural metadata is wrong. No empirical retrieval-quality finding was established.

**Realized results/null envelope:** ran and reviewed deterministic tests and probes, preparing owner-review evidence. Examined repaired contracts, parser/chunker behavior and directly affected dependencies. Did not run the generator, shortcut programs, retrieval bench, database/recovery suite or human adjudication. No production or scientific-performance qualification follows.

**Variants:** one unchanged candidate; four suite-supplied production mutations; one external parser comparator. Exploration covered 24,389 three-line inputs, producing 352 heading-map differences, followed by selected diagnostic probes. Differences were adjudicated against the explicit precedence rather than automatically called defects. No held-out study data was used; prior search history is limited to the supplied records.

**Tension search:** searched active reviews, ratifications and semantic history for current/predecessor D1/D2 identities, §10.8, §9.7, §6.6 and finding IDs. OpenAI’s historical comparative-method challenge is recorded as answered by D-208; its editorial F-D207-R3-01 remains. Anthropic’s SC-I16C1-R4 is addressed textually; its corpus/custody findings are not executable closure here. GitHub issues were unreachable; archives and private discussions were not comprehensively searched. Memory supplied review discipline only; substantive conclusions were checked live.

