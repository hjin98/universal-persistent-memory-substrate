**UPMS D4 0.78, Evidence 1.80 and reference chunker — independent review**

4 December 2026 · Reviewer and asserter: **GPT-6 Astra, OpenAI family, AI** · Governing method: **SSDP 7.2.1**

**Decisions**

| Subject | Decision |
|---|---|
| D4 0.78 with Evidence 1.80, fit for owner ratification | **NO-PASS** — the shortcut-check population requirement conflicts with the fixed development population. |
| Reference chunker, fit to serve as CH-1’s oracle | **NO-PASS** — two demonstrated parsing defects change governed regions or heading paths. |

The attributed author is Claude/Opus 5.5, outside this reviewer’s family. No subagents were used. This review was not blind: it used author explanations and previous reviews. Shared specifications and earlier OpenAI reviews remain common-mode limitations.

**SERIOUS CHALLENGE SC-078-01 — High — The required shortcut-check cells cannot fit in the specified development population**

**Owner/location:** Evidence 1.80 §6.6, “Shortcut check,” against §6.1’s episode count and accepted D3 core 6.34 §15.2.

The revised check requires at least 20 answerable questions in every non-exempt category/language cell. There are seven non-absence categories and three language populations: English, Chinese and mixed.

For each answering shortcut, the required minimum is therefore:

```text
7 categories × 3 languages × 20 answerable questions = 420 questions
```

But §6.1 and core §15.2 specify **100 development episodes**. Each episode covers at most three categories, with one question per covered category:

```text
100 episodes × 3 questions = at most 300 questions
```

Even a draw containing no absent questions outside the absence category cannot supply 420 answerable questions. Actual absent questions reduce that capacity further. Repeating an answer-model run does not create another generated question.

The conflict is consequential: either the check cannot complete, or an implementation silently enlarges the development population beyond the bound study design. The instruction to use “enough development episodes” does not reconcile the other operative counts.

**Bounded repair:** explicitly define a supplementary development-only shortcut-validation population, its sampling and stopping rule, and its relationship to the 100 development/200 held-out study split. Reconcile §6.1 and core §15.2 wherever their population boundary changes. Alternatively, revise the cell requirement through its owner. Preserve held-out isolation, report all development draws and revisions, and do not redraw a qualifying held-out sample to meet category counts.

This is a candidate evidence-contract conflict. Changing the accepted D3 population requires D3 reconciliation; no defect in D2’s paired-test mathematics is established.

**F-078-01 — High — Table recognition precedes list recognition and suppresses a required heading boundary**

**Location:** `tests/reference_markdown.py:218–234`; D4 0.78 §9.7 item 3, Regions.

Concrete input:

```python
text = "a | b\n- | -\n    # H\n"
```

The new rule tries a table after other block starts. Consequently, `- | -` starts a list item. The following line has two spaces of indentation remaining after the item’s indentation, and is an ATX heading.

Expected version-2 output, with one span covering the text:

```text
bytes [0,12),  region 0, heading_path (),     spans (0,)
bytes [12,20), region 1, heading_path ("H",), spans (0,)
```

Observed:

```text
bytes [0,20), region 0, heading_path (), spans (0,)
```

The implementation recognizes a table at lines 218–224 before reaching `_ITEM`. It subsequently interprets the four-space-indented heading as code outside a list.

This finding follows the candidate’s explicit precedence rule. The competing table interpretation is plausible under the extension grammar, which is precisely why the new precedence matters. [GFM table syntax](https://github.github.com/gfm/#tables-extension-)

**Bounded repair:** try admissible list starts before table recognition, preserving the paragraph-interruption restrictions. Add this exact chunk/path expectation and the corresponding nested-fence discriminator:

```python
"a | b\n- | -\n    ```\n    x\n    ```\n"
```

The latter currently also loses its fenced-region boundary.

**F-078-02 — Medium — Escaped pairs bypass the link-label length limit**

**Location:** `tests/reference_markdown.py:88–93,204–209`; D4 §9.7’s CommonMark import.

Concrete input:

```python
label = "\\!" * 500
text = "[" + label + "]: foo\nHeading\n---\n"
```

The label contains **1,000 source characters**. CommonMark permits at most 999 characters inside a link label’s brackets; normalization does not remove source characters for this limit. [CommonMark link labels](https://spec.commonmark.org/0.31.2/#link-label)

The regex applies `{1,999}` to alternatives including `\\.`. It therefore counts each two-character escaped pair as one repetition and accepts this invalid definition.

Observed:

```text
definition lines consumed: 1
region starts: [0, 1008]
heading starts: [1008]
heading text: "Heading"
```

The invalid definition must instead remain part of the setext heading. Its heading source is:

```python
"[" + label + "]: foo Heading"
```

There is one region beginning at byte zero. The heading exceeds the maximum, so internal chunk splitting is permitted, but a second region and a shortened heading path are not.

Boundary controls with 998 and 999 source characters were also executed; the reference accepts all three lengths.

**Bounded repair:** enforce the limit on the source label’s character count, independently of escape recognition. Add 999/1,000-character controls with escaped punctuation and verify region numbers and heading paths. This is an additional definition-validation defect; the earlier unmatched-parenthesis witnesses themselves are repaired.

**Disposition of the previous review**

| Earlier finding | Assessment |
|---|---|
| SC-I16C3-01, heading representation | **Closed in the candidate text.** Source inline marks, escapes and entities are now explicitly retained. |
| F-I16C3-01, invalid destinations | **Original witnesses closed.** Unmatched parentheses are rejected. Definition validation remains incomplete through F-078-02. |
| F-I16C3-02, disputed lazy continuation | **Withdrawn.** The earlier asserted expected output was wrong under the strategy now expressly adopted. |
| F-I16C3-03, character classes | **Closed for the three recorded witnesses.** Literal NUL, non-ASCII ordered-list digits and NBSP in the HTML-start discriminator have fixed expectations. |
| F-I16C3-04, Chinese closers and ignored characters | **Closed for the recorded defect.** `sentences("甲；”\u0301”乙")` returns `[0,5]`; the packed-byte witness is included. |
| F-I16C3-05, heading-path whitespace | **Closed for the recorded defect.** Attribution uses Unicode `White_Space`, consistently with region handling. |
| F-I16C3-06, missing discriminators | **Closed for the enumerated omissions.** The 39 fixtures include multiline headings, contained fences, leading whitespace and standalone-retokenization shortening. Construction-based tests independently check additional boundaries, intact units, paths and span metadata. |
| F-I16C3-07, broad expected failures | **Closed.** Reference/production execution occurs outside the expected-failure assertion. An injected reference exception produces an error. |

For the disputed input:

```python
"> a\n2. # B\ntext\n"
```

I independently ran **markdown-it-py 4.2.0**, CommonMark preset. It renders a block quotation, then an ordered list starting at 2 containing heading `B`, then a paragraph. The candidate’s two regions and heading path agree. The appendix tries new block starts before deciding lazy continuation. [CommonMark parsing strategy](https://spec.commonmark.org/0.31.2/#phase-1-block-structure)

The withdrawn finding must not be used to require a repair.

**Assessment of the text revisions**

**D4 §9.7.** The additions resolve the earlier source-versus-rendered heading question and materially constrain packing, whitespace ownership, nested-item text runs, sentence tailoring and window isolation. I established no further input with two equally admissible outputs under the assembled new rules. That is a bounded review result, not proof of totality over every text.

The remaining demonstrated chunker defects have determined answers; they do not require changing those answers to accommodate the implementation. No measured evidence here establishes that source-oriented heading paths or the selected packing rules improve retrieval quality. Their performance remains a bench question.

**D4 §14.4 and BK-10(i).** The refusal is safe as specified: no disposition or other write occurs, and unresolved containment remains. Setting aside the unresolved request applies neither correction nor redaction. Original text can consequently become servable after payload repair, but BK-10(i) now explicitly requires the warning **before confirmation** and then observes unchanged originals and a successful fresh redaction.

This does not weaken the separate rule for replaying a **committed** redaction whose replacement is missing: its barrier and purge still apply before serving. The distinction between unresolved disposition and committed replay is material and preserved.

BK-10(i) is adequate evidence design for the reported lost-replacement trajectory. **It was not executed in this review.**

**Evidence §6.6.** The scoring revision repairs the reported mechanisms:

- An answering shortcut that always finds the leaked correct value scores 100% on answerable questions, even with an incorrect citation. It exceeds the ceiling.
- Absent questions no longer dilute answering-shortcut scores.
- Always-absent remains evaluated over all questions outside its explicit exemption.
- Unknown or untested shortcuts can still survive; the text expressly limits the check to known shortcuts.

The 30% draw and all-absent category do not themselves make the **held-out category minimums** unreachable. For example, 200 episodes covering two categories each can cover all eight categories 50 times. Actual draws remain fixed, and a category below 30 remains inconclusive.

A field must be sampled independently of answer presence, as the new sentence requires. Merely sharing a list while encoding presence through sampling weights would not satisfy that requirement.

I found no operative 10% absence floor or superseded single-exemption rule in the candidate pair or the bound bench procedure. The historical account of the former approximately-half-absent design is explanatory. **SC-078-01 remains the development-population blocker.**

**Appendix B and references.** Both change maps replayed byte for byte against the verified predecessors. Appendix B has 799 distinct clause identifiers:

| Status | Count |
|---|---:|
| covered | 737 |
| later-slice | 3 |
| not-testable | 21 |
| owner-blocked | 3 |
| partial | 3 |
| structural | 32 |
| **Total** | **799** |

The new C-14.4-34 row points to BK-10(i). The candidate pair binds reciprocally, and bench plan 1.10 inherits its D4/evidence binding through the evidence specification naming it. Inventory status remains designed coverage, not execution.

**Recorded limits, not additional blockers**

1. **Parser disagreement is not automatically nonconformance.** The exploratory comparison found 46 heading-map disagreements among 17,576 three-line inputs. These centered on link definitions followed by other text. For example, markdown-it-py treats `"[a]: b\n<span>\n# H\n"` differently from this reference. The adopted appendix detects definitions when a paragraph closes, so that differential alone does not establish a candidate defect. No implementation change is required by this observation. [CommonMark appendix](https://spec.commonmark.org/0.31.2/#phase-1-block-structure)
2. **The random property checker remains partly self-referential.** Its region-boundary check uses `reference.structure()`. Fixed expectations and the new construction-based tests provide additional independent discrimination; the random checker alone does not qualify arbitrary Markdown semantics.
3. **Unicode identity was environment-bound for this execution.** The reference uses the installed `regex` properties. This review does not qualify other package/Unicode combinations.
4. **Product superiority is unmeasured.** No selected sentence, heading or packing interpretation acquired a retrieval-quality claim through these checks.

**Verified inputs and custody**

Subject: branch `upms-increment-16c-chunker`, commit **`5a88d19f3ddbe5193bc32a01a84f0e90a815e4f6`**. The worktree was clean before and after the review. All eight supplied hashes matched and were checked again at completion.

In the following tables, `W/` means `workplans/active/`. “Main” identifies the main checkout; “review tree” identifies the subject worktree. These are location labels, not authority shortcuts.

| Review-tree input | Verified SHA-256 |
|---|---|
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_78.md` | `c28af7c2065b3eb80b8e00ea4a9c82620dda9b5c05d4a95670c582e4fc8d5fcf` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_78_Change_History.md` | `86bfe5089e81a2d33788c2cc6b2626b832e614e237ab1a1e011a5d5408f773aa` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_80.md` | `5b5f726daddb55c51a269d6f4edf59241e0b3eb9ff6fc5e2a882a2dcffc15bcd` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_80_Change_History.md` | `8302b18725195b698c5981132d0bdb59c6b857c0a55ce230f058a885d1f27c5b` |
| `tests/reference_markdown.py` | `3c7bd7e2e374653578c7fb514fe72ae7189c9a17d5a81c94590c9607b9938dbd` |
| `tests/reference_chunker.py` | `38510d567e8614e3b8ac6bae137d9effed7446737de00088e994ed82b632740b` |
| `tests/fstruct.py` | `f32759d4e888d04199ba3ff959e00356bf92fffe7141c270e1b11385931849b2` |
| `tests/test_reference_chunker.py` | `1cda77ef3269f8de5acd7a1645db8b6b52d0f05f54ee1928015ec16c61c63fc1` |

| Main-checkout authority or predecessor | Verified SHA-256 |
|---|---|
| `AGENTS.md` | `af69fa7430787541bcac1d455a9683c01564a4f0a9c57261cbe4ed20fa431f5b` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md` | `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |
| `W/UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `W/UPMS_Retrieval_Bench_Plan_Candidate_1_10.md` | `ce133b97d41969c5d74a8ed496d8f457ad1829174cfd250497d55bb8742956a4` |
| `W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `W/UPMS_Owner_Ratification_D207_Package_2026-12-03.md` | `ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0` |
| `W/UPMS_Owner_Ratification_D205_Package_2026-12-03.md` | `4ce12e0315bc725c61b04622d5f1ad28af958b633479431665aee8953ba50c30` |

| Review/history input | Location | Verified SHA-256 |
|---|---|---|
| `W/UPMS_Slice_1a_Core_Increment_16c3_Independent_Astra_Review.md` | Review tree | `69fdffc391cc61e8133e0a6478135d2ee7583ca5ebd6ed449543df87fc314627` |
| `W/UPMS_Slice_1a_Core_Increment_16c1_Claude_Independent_Review_4.md` | Main | `3ee52a6917f8e215af09eeee133802ec8960543b43cae30b27b57edbfb29f23e` |
| `W/UPMS_Slice_1a_Core_Increment_16c5_Claude_Independent_Review_2.md` | `wt16c5` | `9109beacdf17d6abe24b29940673148eb51016781e139673cfc24c2d1128ad44` |
| `W/UPMS_D207_Package_Independent_3_Astra_Review.md` | Main | `9af03454c272928b2629fd94700f1f2696b2f2b396e4e9298bec8f6c422b99ac` |
| `W/UPMS_D2_1_7_Independent_Review.md` | Main | `9c6e96ad98f0fe13376c7c64552785d8eb24cb9d86f79e3b139655e54395a7c8` |
| `W/UPMS_D4_0_39_Retrieval_Design_Astra_Review.md` | Main | `88100df977a53a501656e31db7dade6c2b26c907834bc8d0a37d479dfb1359e2` |
| `history/SEMANTIC_EVOLUTION.md` | Main | `6f55823efd1d9a7bada3ab86995d31e4a77bcdc2c463a2b5f76a97ed72a316e6` |

Tokenizer: `.dev/downloads/multilingual-e5-small-614241f/onnx/tokenizer.json`, SHA-256 **`0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39`**.

**Executed evidence**

The requested command ran with the pinned Python, `nice -n 19`, `PYTHONPATH=src:.`, `PYTHONDONTWRITEBYTECODE=1` and the pinned tokenizer directory:

```text
python -m tests tests.test_reference_chunker

Ran 7 tests in 29.279s
OK (expected failures=2)
```

Environment: Python **3.12.16**, `tokenizers` **0.23.3**, `regex` **2026.9.29**. The independent Markdown comparison used **markdown-it-py 4.2.0** from an existing installation.

Additional checks included:

- Exact replay of both change maps and independent Appendix B counting.
- A 17,576-input heading-map comparison, followed by semantic adjudication rather than treating every mismatch as a defect.
- The concrete parser and chunk-output probes reported above.
- An in-memory reference exception: **1 error, 0 expected failures**, unsuccessful result.
- An in-memory omission of standalone-retokenization shortening. The new fixed fixture discriminates it: the mutant’s second window ends at byte **800**, against the expected **797**; its third begins at **746**, against **745**.

No database suite ran. No files, accepted texts, candidates or Git state were changed. This response is the complete record for the requested saving step; it does not claim that the destination file has already been written.

**Closing disclosures**

**Material findings:** SC-078-01, F-078-01 and F-078-02 block the respective decisions. The original F-I16C3-02 is withdrawn. No empirical retrieval-quality improvement or degradation was established. Materiality rests on an impossible mandatory validation population and incorrect structural metadata in an oracle intended to decide exact conformance.

**Realized results and null envelope:** this work ran and reviewed deterministic test/probe results and prepared review evidence for an owner decision. It examined the changed specifications, their directly affected contracts, the reference parser/chunker, fixed and generated tests, and relevant historical findings. It did not qualify production chunking, execute recovery or deletion behavior, run the comparative generator or shortcut programs, perform a retrieval bench, validate human judgments, or establish real-user behavior. BK-10(i) remains inspected evidence design. No retention or projection behavior was changed.

**Variants:** one unchanged subject implementation was reviewed. The supplied suite exercised four production mutations; this review added two in-memory mutations, for **six deliberate executable mutations in this run**. One external Markdown implementation was used as a comparator. Inputs included 39 fixed fixtures, the suite’s 1,200 malformed revisions and 400 constructed documents, the 17,576-input exploratory grammar comparison, and targeted follow-ups. These sets overlap and are not claimed as a deduplicated total. Follow-up probes were chosen after observing disagreements; none is represented as held-out confirmation. Earlier author search/selection history was not reconstructed beyond the supplied records. No candidate repair or selected replacement was produced.

**Recorded-tension search:** I searched main-checkout active review, decision and ratification records and semantic history, plus the supplied review-tree and `wt16c5` records, using current/predecessor D1/D2 identities and the affected anchors: F-39, D1 §9, D2 §§4.2, 9.1, 10.6 and 10.8, D4 §§9.7 and 14.4, evidence §6.6, SC-I16C1-R4, SC-I16C3-01, the seven F-I16C3 findings, SC-D205-R3-01 and F-D207-R3-01.

The relevant recorded entries were:

- **Prior chunker review, Astra/OpenAI AI:** SC-I16C3-01 and F-I16C3-01–07 against D4 0.77 and the earlier oracle. Their present dispositions are stated individually above.
- **Increment 16c1 round four, Claude/Anthropic AI:** proposed SC-I16C1-R4, plus corpus phrasing/exposure and qualification-machinery findings. Evidence 1.80 repairs the reported shortcut-scoring mechanisms, but this review establishes no corpus or machinery closure.
- **Increment 16c5 round two, Claude/Anthropic AI:** safe lost-replacement refusal with a missing set-aside warning. The candidate text and BK-10(i) address that warning; executable closure was not examined.
- **D-207 round-three review, Astra/OpenAI AI, and D-206/D-208 ratification records recorded by Claude/Anthropic AI:** the historical comparative-method challenge was retained under D-206 and subsequently recorded as answered under D-208. D-208 still requires validation and planning before a freeze. F-D207-R3-01 remains recorded editorial debt; it changes no determined test decision.
- **D2 1.7 review, Codex/OpenAI AI:** historical lineage/population defects are recorded as repaired in that reviewed contract; actual episode independence, binomial applicability, oracle isolation and adjudication remain explicitly unverified. No current empirical closure is inferred.
- **D4 0.39 review, Astra/OpenAI AI:** historical boundary/indivisibility, header-indexing and speaker-ranking objections were checked against current regions/units and the retained prohibition on adding author identity. No new D1/D2 defect was established.

The native issue query failed to connect to `api.github.com`. Archived records, private discussions and other worktrees were not comprehensively searched. These are coverage limits, not findings of absence. Memory supplied review discipline only; substantive identities and conclusions were checked against current files.

