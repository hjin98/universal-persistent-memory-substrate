**UPMS increment 16c-3 — Independent review of the reference chunker**

4 December 2026 · **Decision: NO-PASS as CH-1’s oracle.**

Reviewer and asserter: GPT-6 Astra, OpenAI family, AI. The attributed author is Claude/Opus 5.5, outside this reviewer’s family. No subagents were used. This review was not blind: it used the supplied request, author comments and historical reviews. Shared specifications and earlier OpenAI reviews remain common-mode limitations.

Governing method: **SSDP 7.2.1**. I followed the main checkout’s `AGENTS.md` and its D-208 authority binding. This was read-only: no candidate, test, authority document or Git state was changed. This response is the complete record for the designated saving step; it does not claim that I wrote the destination file.

**SERIOUS CHALLENGE SC-I16C3-01 — Medium — The exact heading-path representation remains underdetermined.**

**Owner and location:** D4 0.77 §9.7 item 4; `tests/reference_chunker.py:26–45`, reading 10; `tests/reference_markdown.py:185–187,198–203`.

The specification defines the heading path as the chain of enclosing headings, but does not specify whether each entry contains source inline markup or interpreted heading text. Reading 10’s “title without its marks” does not resolve that distinction.

Concrete input:

```python
"# *A*\nX\n"
```

The reference returns one version-2 chunk, bytes `[0,8)`, region `0`, spans `(0,)`, with heading path `("*A*",)`. A plain-text interpretation gives `("A",)` with the same chunk bounds. Likewise, `"# A &amp; B\nX\n"` produces the source spelling `"A &amp; B"` rather than `"A & B"`.

The byte ranges are determined; a uniquely correct path string is not. These alternatives change embedded headers under the same embedding version. Production/reference agreement cannot settle which representation D4 intended.

**Bounded repair:** obtain a D4 decision and add the missing sentence to item 4. For example, if retaining the reference’s source-oriented choice:

> Each heading-path entry preserves the heading’s inline source markup and entity spellings, after removal of container and heading delimiters; trim spaces and tabs from each content line and join multiple content lines with one space.

That wording is a proposed choice, not a ratification by this review. Add discriminating expectations for emphasis, escapes, entities and multiline headings after the decision. No D1 or D2 change is needed for this representation decision.

**Verified subject and authority.**

HEAD was `76bd23b8f75a5fe0ef912b9b66e34547e2283062`. The worktree was clean before and after execution. All six supplied hashes matched; the four subject hashes were checked again at completion.

Here, `W/` denotes `workplans/active/` in the main checkout.

| File | Verified SHA-256 |
|---|---|
| `tests/reference_markdown.py` | `3476afebcf9b3f45052619d3b2397c892b4ebe818e83ffe9279d9ca16ccc26fb` |
| `tests/reference_chunker.py` | `5428a65bf162179153c37b448a844a564688c63af25734baf96040011fbdb785` |
| `tests/fstruct.py` | `14c5ed824611fcaccd48600dfb31cb916cbc903887844adaad6aa4f66febd477` |
| `tests/test_reference_chunker.py` | `ac4a2f36542afb6ac64c8ea93c10d0de6e1e6d9baff6c80f00e922967da7287c` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md` | `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |
| `W/UPMS_Owner_Ratification_D207_Package_2026-12-03.md` | `ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0` |
| `.dev/downloads/multilingual-e5-small-614241f/onnx/tokenizer.json` | `0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39` |

The execution environment reported Python `3.12.16`, `tokenizers 0.23.3` and `regex 2026.9.29`. The tokenizer was loaded without added sequence special tokens through the candidate’s `Tokens` adapter.

**Blocking implementation and evidence findings.**

All ranges below are half-open UTF-8 byte ranges. Unless stated otherwise, inputs have one span covering the entire text; every expected chunk therefore has spans `(0,)`. The counterexamples were executed against the unchanged reference.

**F-I16C3-01 — High — Invalid link destinations move a setext heading’s hard boundary.**

**Location:** `tests/reference_markdown.py:84–95,198–203`.

Input:

```python
"[x]: foo(\nHeading\n---\n"
```

An unescaped, unmatched parenthesis makes `foo(` invalid as a link destination. Consequently, both preceding lines belong to the setext heading. [CommonMark 0.31.2, link destinations](https://spec.commonmark.org/0.31.2/#link-destination)

Correct version-2 output:

```text
[0,22), region 0, heading_path ("[x]: foo( Heading",)
```

Observed:

```text
[0,10),  region 0, heading_path ()
[10,22), region 1, heading_path ("Heading",)
```

The same failure occurs with `foo)`.

`_DEFINITION` accepts the invalid destination through its unrestricted non-whitespace alternative. `_definitions()` then removes that line from the heading’s source range.

**Bounded repair:** validate destination syntax, including balanced or escaped parentheses and prohibited characters, before consuming a reference definition. Add valid/invalid destination pairs immediately before setext underlines. Preserve original source coordinates.

**F-I16C3-02 — High — Lazy paragraph continuation is incorrectly reopened as a list containing a heading.**

**Location:** `tests/reference_markdown.py:171–172,219–228`.

Input:

```python
"> a\n2. # B\ntext\n"
```

An ordered list starting at `2` cannot interrupt the paragraph. The second line remains lazy continuation text, so it introduces neither a list nor a heading. [CommonMark 0.31.2, block quotes](https://spec.commonmark.org/0.31.2/#block-quotes), [list items](https://spec.commonmark.org/0.31.2/#list-items)

Correct version-2 output:

```text
[0,16), region 0, heading_path ()
```

Observed:

```text
[0,4),  region 0, heading_path ()
[4,16), region 1, heading_path ("B",)
```

The local `paragraph` variable becomes `None` when the current container prefix is absent. The subsequent list-opening check therefore loses the paragraph-interruption restriction.

**Bounded repair:** retain the open paragraph’s interruption constraints while deciding whether unmatched container prefixes permit lazy continuation. Add exact cases for non-1 ordered markers and empty list markers, alongside genuine interrupting lists.

**F-I16C3-03 — High — Character-class shortcuts invent and suppress Markdown headings.**

**Locations:** `tests/reference_markdown.py:15,39–55,63,71–82,125`.

Three independently reproduced cases:

| Input, as a Python string | Correct version-2 chunks and paths | Observed |
|---|---|---|
| `"a\n\0# B\nc\n"` | `[0,9)`, region 0, `()` | `[0,2)`, region 0, `()`; `[2,9)`, region 1, `("B",)` |
| `"١. # B\ntext\n"` | `[0,13)`, region 0, `()` | Same range, but path `("B",)` |
| `"<div\u00a0x>\n# B\n"` | `[0,9)`, region 0, `()`; `[9,13)`, region 1, `("B",)` | `[0,13)`, region 0, `()` |

The causes are distinct:

- Literal NUL collides with the parser’s tab-padding sentinel. CommonMark requires replacement with U+FFFD for interpretation.
- Python `\d` accepts the Arabic-Indic digit in the second input; ordered-list markers require ASCII `0–9`.
- Python `\s` admits NBSP after `div`; that character does not satisfy the HTML-block start condition.

These rules come from [CommonMark’s insecure-character rule](https://spec.commonmark.org/0.31.2/#insecure-characters), [list-marker definition](https://spec.commonmark.org/0.31.2/#list-items) and [HTML-block conditions](https://spec.commonmark.org/0.31.2/#html-blocks).

**Bounded repair:** distinguish synthetic tab padding from input characters, apply NUL replacement only to the parsing view, and use each grammar’s specified character classes. Preserve original bytes in emitted chunks. Add the three exact expectations above.

**F-I16C3-04 — High — Chinese sentence tailoring cuts before an Extend character and separates closing marks.**

**Location:** `tests/reference_chunker.py:241–251`.

Small discriminator:

```python
"甲；”\u0301”乙"
```

`sentences()` returns starts `[0,3]`: the new sentence begins at the combining acute accent, leaving the second closing quotation mark with the next sentence. The tailored boundary must follow the closing sequence, at character `5`.

The regex permits Extend/Format characters only immediately after the Chinese punctuation, before its closing marks. It does not preserve the ignore behavior through the closing sequence. UAX #29’s ignore rules apply through such sequences; sentence boundaries must not bisect a combining sequence. [UAX #29, sentence boundaries and ignore rules](https://www.unicode.org/reports/tr29/#Sentence_Boundary_Rules)

Concrete chunk-level witness:

```python
text = "甲；”\u0301”" * 80
```

The text is 1,120 bytes and 401 tokens. Thirty-nine complete sentence units count 196 tokens; forty count 201.

Correct version-2 chunks, all region 0 with empty heading paths:

```text
[0,546), [546,1092), [1092,1120)
```

Observed:

```text
[0,555), [555,1115), [1115,1120)
```

These are ordinary packed chunks, not last-resort windows. The first two cuts separate the combining mark and remaining closer from the preceding sentence.

**Bounded repair:** implement the Chinese tailoring over a boundary-aware sequence that preserves Extend/Format handling through terminators and closers. Add both sentence-offset and packed-byte expectations, including alternating closers and ignored characters.

**F-I16C3-05 — Medium — Heading paths can assign preceding non-whitespace text to a future section.**

**Location:** `tests/reference_chunker.py:118–128,385–386`.

Input:

```python
"\x1c\n# A\n"
```

U+001C is not Unicode `White_Space`; the candidate’s own `is_space()` returns false. Python’s parameterless `lstrip()` nevertheless removes it.

Correct version-2 output:

```text
[0,2), region 0, heading_path ()
[2,6), region 1, heading_path ("A",)
```

Observed: both chunks have path `("A",)`.

Under version 1, the sole `[0,6)` window should also have an empty path because it includes non-whitespace text preceding the section. The reference reports `("A",)`.

**Bounded repair:** use the same explicitly chosen whitespace predicate for section attribution and region construction. Do not permit stripping an entire non-whitespace preamble into a zero-length interval at the next heading. Add version-1 and version-2 expectations for U+001C–U+001F.

**F-I16C3-06 — High — F-STRUCT omits required discriminators, and the property checker accepts the demonstrated defects.**

**Locations:** `tests/fstruct.py`; `tests/test_reference_chunker.py:135–190`; Evidence 1.79 CH-1.

The 23 fixtures contain useful fixed expectations, but omit CH-1’s explicitly required:

- multiline underlined heading;
- fence inside a list item;
- whitespace before the first heading;
- window requiring endpoint shortening after standalone retokenization.

There is coverage for whitespace after a fence, nested items, one-column tables and duplicate-source-offset windows. These do not substitute for the omitted cases.

I replaced `windows()` **in memory only** with the same source-count window algorithm minus the standalone-retokenization shortening loop. **Every F-STRUCT expectation still passed.** This is a concrete wrong-window implementation surviving the fixed oracle examples.

The omitted behavior is exercised elsewhere in the generated corpus: seed `20261203`, zero-based revision `3`, span bytes `[887,4918)`, has an unshortened window at span-relative characters `[2314,2921)` counting **257 tokens** when tokenized alone. That corpus observation does not supply the missing hand-fixed expected window ranges.

Additional ready-to-use fixed examples, independently traced and checked against the reference, are:

| Text | Correct version-2 output |
|---|---|
| `"Title\ncontinued\n---\nBody.\n"` | `[0,26)`, region 0, path `("Title continued",)` |
| `"- before\n\n  ```\n  x\n  ```\n\n  after\n"` | `[0,10)`, `[10,27)`, `[27,35)`, regions 0, 1, 2; empty paths |
| `" \n\t\n# A\nX\n"` | `[0,10)`, region 0, path `("A",)` |

The current `violations()` checker returned `[]` for **all seven diagnostic inputs** covering F-I16C3-01 through -05, including the three character-class witnesses. It derives hard boundaries from `reference.structure()` itself and does not independently check sentence-unit integrity or heading-path correctness.

**Bounded repair:** add the mandated fixed examples and the new counterexamples; pin an endpoint-shortening witness’s exact ranges; independently check the material structural expectations. Include intact-unit preservation and path/span metadata checks. Randomized self-consistency remains useful supplementary evidence.

The fixture source documents hand derivation and contains explicit arithmetic without calling either chunker. That supports inspection of its construction, but does not independently establish the author’s historical derivation process. I found no demonstrated wrong existing fixed expectation; the material finding is incomplete discrimination.

**F-I16C3-07 — Medium — Broad expected failures can classify a broken reference as an expected production disagreement.**

**Location:** `ProductionOnCorpus.test_agrees_with_the_reference` and `ProductionOnFStruct.test_expected_chunks` in `tests/test_reference_chunker.py`.

I patched only `reference.reference_chunks` in memory to raise:

```python
RuntimeError("reference deliberately broken")
```

Running the corpus comparison yielded:

```text
reference_calls = 1
expected_failures = 1
errors = 0
failures = 0
```

The captured expected-failure traceback contained the forced reference exception.

Thus the decorator does not constrain failure to the known old-production/new-spec disagreement. The corpus comparison also stops at its first failing comparison, leaving later disagreements unexamined.

The normal reference-only tests provide some protection, so this does **not** mean every reference failure is hidden by the whole suite.

**Bounded repair:** keep oracle execution outside any expected-failure envelope. Record known production disagreements explicitly, distinguish exceptions from mismatched outputs, and compare all intended inputs. Remove the transitional allowance when production is reconciled. The seven witnesses above provide exact chunk expectations; an oracle exception on any of them must be an ordinary failure.

**Assessment of the twelve readings.**

| Reading | Assessment |
|---|---|
| 1 — Unicode whitespace; whole-line attachment | Reasonable declared interpretation, but implemented inconsistently: F-I16C3-05. D4 should name the whitespace property to make the choice reproducible. |
| 2 — Additional block kinds; flatten quotations | Reasonable use of the imported block grammar. Oversized heading/HTML fallback behavior is an additional choice not fully described here. |
| 3 — Clip a block at hard region boundaries | Supported by the hard-boundary rule. |
| 4 — Each run of an item’s own blocks | Admissible and preserves source order around nested items. |
| 5 — Indented code uses line units | Supported by “code block,” which is not restricted to fences in the unit rule. |
| 6 — Paragraph line endings invoke SB4 | Supported when applying UAX #29 to original source text. |
| 7 — Punctuation runs and closing marks | The stated intent is reasonable; the implementation violates ignored-character handling, F-I16C3-04. The category approximation is not a complete international quotation convention. |
| 8 — Target packing; repack split pieces; isolate windows | Consistent with the target, intact-unit exception and exact-window obligation. A sentence explicitly stating greedy packing and window isolation would remove remaining interpretive latitude. |
| 9 — Count chunk text without prefix/header/special tokens | Consistent with the separation of chunk text and embedding construction. State it directly in D4 for a byte-exact oracle. |
| 10 — Heading title representation | Material unresolved choice: SC-I16C3-01. |
| 11 — Leading whitespace and section attribution | Reasonable accommodation of the first-region rule, but does not authorize stripping non-whitespace or assigning a future heading: F-I16C3-05. |
| 12 — Empty input; version-1 region sentinel | Empty input follows the window rule. `None` is an admissible oracle API representation for absent version-1 regions. |

Other consequential choices missing from `READINGS` include the Unicode property-data version; preservation versus interpretation of inline heading syntax; sentence-based fallback for oversized heading and HTML nodes; and how retained reference-definition source bytes participate in block units. These should be documented and, where they affect normative output, fixed by the owning D4 text rather than inferred from production agreement.

**Rule-by-rule coverage and executed evidence.**

I reconstructed §9.7’s region, unit, packing and window requirements before probing the relevant code.

| Rule area | Result and limit |
|---|---|
| Regions and complete heading source lines | Ordinary ATX/setext and nested/unclosed-fence controls behaved as traced. Parser counterexamples invalidate general conformance. |
| Whitespace and byte coverage | Supplied coverage checks passed; F-I16C3-05 defeats path attribution despite complete coverage. |
| Blocks and nested items | Existing nested-item expectations passed. Lazy continuation is defective; complete container conformance was not established. |
| Sentences and closing marks | F-I16C3-04 is a concrete violation. Full Unicode sentence-test conformance was not run. |
| Target packing and intact units | Existing packing, above-target-unit, table and nested-item fixtures passed. Random checks do not independently establish intact-unit preservation. |
| Windows | Code inspection matches the current boundary/source-count algorithm, including duplicate offsets, endpoint retreat and overlap restart. Both `㌕` fixtures passed. No new window implementation defect was demonstrated; F-STRUCT lacks a shortening discriminator. |
| Covered spans and paths | Existing incidence expectations passed. Paths have demonstrated defects. The comparison adapter drops production span-range detail and therefore cannot validate that detail. |
| Determinism | Supplied production determinism test passed on its generated corpus. This is not semantic correctness. |

The authorized command was run using the pinned Python, `nice -n 19`, `PYTHONPATH=src:.`, `PYTHONDONTWRITEBYTECODE=1` and the specified tokenizer directory:

```text
Ran 6 tests in 17.371s
OK (expected failures=2)
```

This covers 23 F-STRUCT fixtures and the suite’s 1,200 generated revisions, seed `20261203`. The generated corpus is not evidence that CH-1’s specified F-ENV execution or embedding-version constituent/rebuild checks have been completed.

I consulted CommonMark 0.31.2, GFM 0.29’s table specification and UAX #29 directly. Ordinary table controls and existing one-column fixtures passed; no additional GFM-table defect was established. Tabs, HTML, definitions, containers, lazy continuation, setext headings and unclosed fences received targeted inspection or probes. This was not an exhaustive standards-conformance run.

The claimed 128,000-text comparison and its 208 disagreements were not reproduced or fully adjudicated. `markdown_it` was unavailable in the pinned environment, and direct retrieval of the machine-readable CommonMark corpus failed because the execution environment could not resolve its host. Those limits do not affect the demonstrated text-derived counterexamples.

**Disposition.**

Do not use this candidate as the authority for rewriting production. Resolve SC-I16C3-01 through D4, repair the demonstrated oracle defects, complete the mandatory fixed expectations and constrain transitional production failures. Then obtain a fresh independent review of the revised, hash-bound oracle. No implementation acceptance, retrieval-quality conclusion, configuration adoption or deployment authority follows from this review.

**Material findings and realized-result envelope.** This work produced and reviewed realized diagnostic results and prepared CH-1 review evidence: hash checks, the supplied suite, targeted parser/chunker outputs, tokenizer counts and two in-memory negative controls. The material findings are SC-I16C3-01 and F-I16C3-01 through -07. Their significance is an incorrect oracle transferring errors into production or failing to detect them. No empirical retrieval-quality improvement or degradation was measured. Materially unexamined areas include full CommonMark/GFM/UAX conformance, the author’s complete differential corpus, database integration, embedding inference, rebuild enforcement, performance and assembled CH-1 qualification. No database suite was run.

**Variants evaluated.** One unchanged candidate implementation was reviewed. Two deliberate in-memory variants were evaluated: removal of endpoint shortening and forced reference failure. Thirty-seven distinct targeted diagnostic strings were used, including sentence-helper probes and heading-length variants; repeated checks were not additional variants. The supplied 23 fixtures and 1,200-revision corpus were reused, not held-out confirmation data. Probes were chosen adaptively to falsify grammar and boundary assumptions. No repaired implementation was selected or retained. Earlier author searches, fixes and unexamined differential cases have unknown total lineage; these local counts are not whole-project search counts.

**Recorded-tension search.** I searched the main checkout’s workplan index, semantic history, current authority and targeted historical review/change/ratification records using §9.7, CH-1, F-STRUCT, chunk/window/heading/sentence/CommonMark, D1 F-39/F-44, D2’s span-versus-chunk rule and predecessor finding identifiers.

The material records located were:

- `UPMS_D4_0_39_Retrieval_Design_Astra_Review.md`, attributed to Astra/OpenAI: SC-A39-01 on hard boundaries versus indivisible units, SC-A39-02 on the header/E1 oracle, and F-A39-01 on speaker-bearing ranking input. Current D4 separates regions from units and excludes added speaker identity. These historical objections were not treated as current failures or runtime closure.
- `UPMS_D205_Package_Independent_Astra_Review.md`, attributed to Astra/OpenAI: F-D205-07 on insufficiently fixed chunking. Round two records partial repair and F-D205-R2-01’s token/source-coordinate residual; round three records that repair and F-D205-R3-01’s missing origin boundary; round four records specification/evidence-design closure of the latter, preserved in round five. Current D4 retains those repairs. The present missing F-STRUCT discriminators are implementation-evidence findings, not a reversal of that documentary disposition.
- D-206 and D-208 ratification records, recorded by Claude and attributing decisions to owner Sam: the former ratifies the repaired predecessor package; the latter binds D4 0.77 and Evidence 1.79 and accepts no implementation.
- `.dev/wip/i16c/s16c3_chunker/corrections.txt`: historical author notes record Chinese whitespace/Extend corrections and alternate closer/block readings. They are evidence of prior concern, not proof that the present implementation satisfies it.
- D1 1.22 F-39 and D2 1.18’s span/chunk separation were checked for relevant upstream tension. No new D1/D2 defect was established by these probes.

The native GitHub issue query failed to connect to `api.github.com`. Archive discovery was limited to locators; private correspondence and other worktrees were not comprehensively searched. These are coverage limits, not evidence of absence. Memory supplied review-format discipline only; substantive findings and current authority were checked live.

