# UPMS Executable Evidence Specification, Slice 1a-core, Change History (Candidate 1.40 → 1.41)

9 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.41 is the evidence for D4 0.39 (D-154, D-155): a fixture and a reference chunker (§2), contract cases for retrieval chunks, the two query forms, pages, `expand` and the ordering version (§4.12), two revised cases (T165, X27), the retrieval bench as §6.10, and the matching rows of §8.1 and Appendix B. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40.md` | `09d5aab85c2af3112f2990b90e2693274385cd4c16c735d601c62308a040701b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_41.md` | `0ff28a3629314981820fb417267640ebecefe48694fc8fcbb2ca49f97100ba70` |

## Edits

### EV1.41.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.40
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.41
````

### EV1.41.2 Kind

Was:

````text
start-up and restore run on independent copies of one pre-resolution state. Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40_Change_History.md`.
````

Now:

````text
start-up and restore run on independent copies of one pre-resolution state. Revision 1.41 is the evidence for D4 0.39 (D-154, D-155): the fixture F-STRUCT and a reference chunker (§2), cases for retrieval chunks, rendering vectors, the two query forms, pages, `expand` and the ordering version (§4.12), revised T165 and X27, the retrieval bench (§6.10, `UPMS_Retrieval_Bench_Plan_Candidate_1_0.md`), and the matching rows of §8.1 and Appendix B. Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_41_Change_History.md`.
````

### EV1.41.3 Date

Was:

````text
**Date:** 6 November 2026
````

Now:

````text
**Date:** 9 November 2026
````

### EV1.41.4 Author

Was:

````text
so neither is independent review.
````

Now:

````text
so neither is independent review. Revision 1.41 was written after the owner's answer "Yes, draft them" (9 November 2026), recorded as D-154, without subagents.
````

### EV1.41.5 Parents

Was:

````text
owner decisions D-121, D-122 and D-123 to D-137 (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`).
````

Now:

````text
owner decisions D-121, D-122 and D-123 to D-137 (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`); D-154 and D-155 (`UPMS_Owner_Decisions_Retrieval_Design_2026-11-09.md`) for revision 1.41.
````

### EV1.41.6 Bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_44.md` ("profile §n").
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_39.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_45.md` ("profile §n"); `UPMS_Retrieval_Bench_Plan_Candidate_1_0.md` is part of this specification as §6.10.
````

### EV1.41.7 §2.1 fixture F-STRUCT

Was:

````text
| F-PLANT | Planted-fact episodes (§6.3) |
````

Now:

````text
| F-PLANT | Planted-fact episodes (§6.3) |
| F-STRUCT | Fixed English, Chinese and mixed texts with Markdown headings of several levels, nested lists, tables, fenced code blocks, a sentence and a code line each longer than 256 embedding tokens, Chinese sentence punctuation, text before the first heading and trailing whitespace; each with its context frame (one with `speaker: unknown`) and its expected chunks (byte ranges, sections, covered spans) |
````

### EV1.41.8 §2.2 reference chunker

Was:

````text
(core §15.2's E5 discipline: incremental against complete replay).
````

Now:

````text
(core §15.2's E5 discipline: incremental against complete replay).
- **Reference chunker**: a separately implemented chunker written from D4 §9.7, not by calling the production chunker, and tested on F-STRUCT's expected chunks. Any disagreement with production is a defect.
````

### EV1.41.9 T165 with proposals

Was:

````text
| T165 | RT14 | A complete plan with 120 matches and page size 30 | Exact total of 120 with 30 returned and the event `page_limit` | Reporting the page size as the total |
````

Now:

````text
| T165 | RT14, D4 §10.3 step 8 | A complete plan with 120 exact matches and page size 30 whose similarity hits all overlap exact items; then the same plan over a corpus that adds 8 similarity-only hits | First: an exact total of 120 with 30 returned and the event `page_limit`. Second: 25 exact items and 5 proposals on the first page, the exact total still 120, and the proposals not counted in it | Reporting the page size as the total; counting proposals in the exact total |
````

### EV1.41.10 X27 chunk windows

Was:

````text
| X27 SEG-1 | D4 §9.2, §9.3, §9.5, §12.7 | Crash at `segment.mid_publish`; let the delta pass 10,000 spans, and separately 60 s; a span longer than 256 tokens; a span committed before A publication; `upms rebuild` of each tier with queries during the rebuild; a purge crash leaving merge temporaries | Publication is atomic; the indexer publishes at either limit; long spans are covered by overlapping windows; the unpublished span is found through the A delta; the old set serves until the new set covers the population; temporaries are removed | A two-step publish; windows without overlap; switching to a partial new set |
````

Now:

````text
| X27 SEG-1 | D4 §9.2, §9.3, §9.5, §9.7, §12.7 | Crash at `segment.mid_publish`; let the delta pass 10,000 spans, and separately 60 s; a sentence longer than 256 embedding tokens; a span committed before A publication; `upms rebuild` of each tier with queries during the rebuild; a purge crash leaving merge temporaries | Publication is atomic; the indexer publishes at either limit; the over-long sentence is covered by 256-token windows overlapping by 32; the unpublished span is found through the A delta; the old set serves until the new set covers the population; temporaries are removed | A two-step publish; windows without overlap; switching to a partial new set |
````

### EV1.41.11 new §4.12

Was:

````text

## 5. Integration cases with the bound Codex build
````

Now:

````text

### 4.12 Cases for retrieval chunks and the two query forms (D4 0.39)

| Case | Covers | Trajectory | Oracle | Mutant |
| --- | --- | --- | --- | --- |
| CH-1 CHUNK-1 | D4 §9.7 items 1, 3; §9.3 | Chunk every F-STRUCT text and 1,000 F-ENV revisions with the production chunker, twice, and with the reference chunker (§2.2); then change the chunker version and run a plan before A is rebuilt | Every byte of each revision is in a chunk; chunks are disjoint outside the last-resort windows; no chunk crosses a revision, a heading line or a fenced code block boundary; no unit that fits 256 tokens is split; no chunk exceeds 256 tokens; repeated runs and the reference agree byte for byte; after the version change the plan uses no segment of the old embedding version and scans or reports the rest as §9.3 states | Fixed 256/32 windows; a chunk crossing a heading; a trailing run left out of every chunk |
| CH-2 EMBED-1 | D4 §9.7 items 1 (records), 2; §9.6; §9.2 | Embed F-STRUCT with known context frames, including `speaker: unknown`; recompute each vector independently from the model; inspect A segment files, E1 and the embedding job's input manifest; embed a query | Each stored vector equals the model's output for `passage: `, the header (speaker label, channel, heading path; unknown fields omitted; at most 48 tokens, shortened from the root), a line break and the chunk text; the query vector equals the output for `query: ` and its text; chunk records hold numbers and identifiers only, no heading text; no header token is in E1; the manifest lists the context-frame inputs | `query: ` on stored text; heading text stored in the segment; the header indexed in E1 |
| CH-3 RENDER-VEC-1 | D4 §9.2, §9.4; §12.3, §12.6 | Span "He fixed it yesterday."; author rendering "He [Bob Lee] fixed it yesterday [4 November]."; similarity-only query "Bob Lee repaired the login bug"; then correct the rendering, and separately delete it | Before: the proposal reached through the rendering vector reports `representation: rendering`, cites the original span and is labeled as interpretation; after either barrier commit, no query uses the old rendering vector and the purge controller removes it within its target | The rendering vector kept after deletion; the hit reported as an original match |
| Q2-1 SEMTEXT-1 | D4 §10.1, §10.2 item 3 | Search with `query_text` "login timeout" and `semantic_text` "sessions stall while users sign in"; the same without `semantic_text`; a `semantic_text` whose only distinctive word occurs in one span; one above 256 tokens | The similarity route embeds `semantic_text` when given and `query_text` otherwise; the span holding the word only `semantic_text` contains is not in `exact`; the plan records `semantic_text` and the answer shows it; the long one returns `plan_invalid{reason: semantic_text_too_long}` | `semantic_text` compiled into lexical routes |
| Q2-2 ALT-1 | D4 §10.1, §10.2 item 3, §9.2 | Over F-MIX: English query "rollback plan" with `alternatives: ["回滚计划"]`; an item matched by both the query and the alternative; 9 alternatives; alternatives with an explicit lexical formula | The Chinese span is in `exact` with the alternative's route match; the plan shows the alternative; the doubly matched item appears once, and its lexical rank is its best member's; 9 alternatives return `plan_invalid{reason: too_many_alternatives}`; with a formula, `plan_invalid{reason: alternatives_with_formula}` | Each alternative a separate route group, so matching several raises an item; alternatives ignored |
| PG-1 PAGE-1 | D4 §10.3 steps 4, 5, 8; §10.8 | A corpus with 40 exact matches and 20 similarity hits, of which 6 overlap exact items' spans and one chunk has both an original and a rendering hit; page size 30; then 3 exact matches; then a content bound that cuts the first page; page through with continuations | First page: 25 exact items and 5 proposals; overlapping hits only as similarity route matches on their exact items; one proposal per chunk, scored by the better vector; each proposal's index excerpt starts at its chunk's start and is cut at a word boundary; with 3 exact matches, 3 exact items and 10 proposals; the cut keeps exact items before proposals and is reported; continuations page both groups; totals unchanged | Exact items fill every place; a span shown both as exact and as a proposal |
| EXP-1 EXPAND-1 | D4 §10.8 | `expand` a proposal's chunk in a section that fits the content bound, in one that does not, with `neighbors` 0, 1 and 2, with `detail: full`, and after the revision becomes unreadable | The section when it fits; otherwise the chunk with the requested neighbours; `full` returns the revision; the unreadable revision is refused indistinguishably (D4 §7.2) | Returning only the chunk when the section fits; ignoring `neighbors` |
| ORD-1 ORDER-VER-1 | D4 §5.2, §10.2, §10.3 step 6 | Inspect recorded plans; a reconfigured build asked to serve another ordering version | Every plan records `ordering_version: 1` and its embedding version; no other version is served; no ordering key is stored or shown | A plan without its ordering version |
| SRCH-1 SEARCH-DESC-1 | D4 §19 | Read `upms_search`'s tool description | It asks for exact restrictions in `filters`, other-language terms and identifiers in `alternatives`, and a plain statement in `semantic_text`; all tool definitions stay within 2,000 reference tokens | The guidance absent |

## 5. Integration cases with the bound Codex build
````

### EV1.41.12 new §6.10

Was:

````text

## 7. Evidence records
````

Now:

````text

### 6.10 Retrieval bench (D2 §§5.3, 6, 10.6; D-155)

The variants D4 0.39 leaves to measurement (chunking, embedding model and numeric form, rendering vectors, query forms, ordering and proposals per page) are chosen by the procedure of `UPMS_Retrieval_Bench_Plan_Candidate_1_0.md`, which is part of this specification. It is calibration in §6.2's sense: choices on development data, one held-out confirmation, all before the freeze record of §6.5 names the retrieval configuration. It may run on development builds. Its outcome becomes product behaviour only through a D4 revision (and a profile revision for a new model) whose contract cases pass, and it is never acceptance evidence for a contract case. Its recall measures use §6.8's relevance reference and counting rules.

## 7. Evidence records
````

### EV1.41.13 §8.1 heading sentence

Was:

````text
Every contract section of the D4 specification 0.38 and the cases that stimulate it.
````

Now:

````text
Every contract section of the D4 specification 0.39 and the cases that stimulate it.
````

### EV1.41.14 §8.1 §9.2 row

Was:

````text
| §9.2 tiers and UPMS processing | T141, T142, F1-man, T60 |
````

Now:

````text
| §9.2 tiers and UPMS processing | T141, T142, F1-man, T60, CH-2, CH-3, Q2-2 |
````

### EV1.41.15 §8.1 §9.4 row

Was:

````text
| §9.4 renderings | T163 |
````

Now:

````text
| §9.4 renderings | T163, CH-3 |
````

### EV1.41.16 §8.1 §9.7 and §10.1–10.3 rows

Was:

````text
| §10.1–10.3 request, compiler, execution | P-RES, T14, T141–T147, T158 |
````

Now:

````text
| §9.7 retrieval chunks and the embedding version | CH-1, CH-2, X27 |
| §10.1–10.3 request, compiler, execution | P-RES, T14, T141–T147, T158, Q2-1, Q2-2, PG-1, ORD-1 |
````

### EV1.41.17 §8.1 §10.8 row

Was:

````text
| §10.8 other reads | T17, HIST-1, GRANT-1 |
````

Now:

````text
| §10.8 other reads | T17, HIST-1, GRANT-1, EXP-1, PG-1 |
````

### EV1.41.18 §8.1 §19 row

Was:

````text
| §19 MCP surface | S-3, T17 |
````

Now:

````text
| §19 MCP surface | S-3, T17, SRCH-1 |
````

### EV1.41.19 §9 open item 6

Was:

````text
they run normally.

## Appendix B. Clause inventory
````

Now:

````text
they run normally.
6. The retrieval values D4 0.39 marks initial default (chunk sizes, header length, alternatives, proposals per page) and any new ordering version, embedding model or numeric form are calibration outcomes of the retrieval bench (§6.10); the bench's margins and limits are the owner's (D-122).

## Appendix B. Clause inventory
````

### EV1.41.20 Appendix B heading sentence

Was:

````text
The normative clauses of the **D4 specification 0.38**
````

Now:

````text
The normative clauses of the **D4 specification 0.39**
````

### EV1.41.21 Appendix B counts

Was:

````text
Counts, computed from the rows below: covered 596, later-slice 2, not-testable 22, owner-blocked 3, structural 30, total 653.
````

Now:

````text
Counts, computed from the rows below: covered 611, later-slice 3, not-testable 22, owner-blocked 3, structural 30, total 669.
````

### EV1.41.22 C-9.2-5

Was:

````text
| C-9.2-5 | A: one embedding per window ≤ 256 tokens, 32 overlap, pinned local model, exact flat index | X27, V-30 | covered | 
````

Now:

````text
| C-9.2-5 | A: one vector per retrieval chunk of its original text and one per rendering-covered chunk of its rendered text; pinned local model; exact flat index | CH-2, CH-3, X27, V-30 | covered | revised for D4 0.39; 
````

### EV1.41.23 C-9.2-11

Was:

````text
| C-9.2-11 | Cross-language reach via labeled similarity and exact shared terms | T60 | covered |
````

Now:

````text
| C-9.2-11 | Cross-language reach via labeled similarity, exact shared terms and the asker's alternatives | T60, Q2-2 | covered | revised for D4 0.39
````

### EV1.41.24 C-9.4-4

Was:

````text
| C-9.4-3 | Rendering labeled as its author's interpretation | T62, TE-02 | covered |  |
````

Now:

````text
| C-9.4-3 | Rendering labeled as its author's interpretation | T62, TE-02 | covered |  |
| C-9.4-4 | A rendering-covered chunk's rendered text is embedded; a hit through it reports `representation: rendering` and cites the original span; a correction, redaction or deletion of the rendering or its span rejects the vector at the barrier and purges it | CH-3 | covered | D4 0.39 |
````

### EV1.41.25 C-9.7 rows

Was:

````text
| C-10.1-1 | Intent enumeration
````

Now:

````text
| C-9.7-1 | No chunk crosses a revision or field boundary, a heading line or a fenced code block boundary | CH-1 | covered | D4 0.39 |
| C-9.7-2 | Units by level; packing to the target, never above the maximum; a fitting unit never split; only last-resort windows overlap, by 32 tokens | CH-1, X27 | covered | D4 0.39 |
| C-9.7-3 | Chunks cover every byte of a revision and are disjoint outside the last-resort windows | CH-1 | covered | D4 0.39 |
| C-9.7-4 | The chunker is deterministic for a text and version | CH-1 | covered | D4 0.39 |
| C-9.7-5 | Chunk records hold numbers and identifiers only; no heading text in the serving plane | CH-2 | covered | D4 0.39 |
| C-9.7-6 | Embedded text: `passage: ` with the header and chunk text; `query: ` with the query's embedding text; header from protected fields, unknown fields omitted, at most 48 tokens, never in E1 or returned; listed in the manifest | CH-2 | covered | D4 0.39 |
| C-9.7-7 | The embedding version comprises model and hash, numeric form, prefix rule, header rule and chunker version; a change is a versioned rebuild | CH-1 | covered | D4 0.39 |
| C-9.7-8 | Model-extracted chunk boundaries are a new chunker version adopted only after the retrieval bench |  | later-slice | D4 0.39 §9.7 item 4 (Slice 2 or 3) |
| C-10.1-1 | Intent enumeration
````

### EV1.41.26 C-10.1-8 to C-10.1-10

Was:

````text
| C-10.2-1 |
````

Now:

````text
| C-10.1-8 | `semantic_text`: at most 256 embedding tokens, longer refused; embedded in place of `query_text`; feeds no exact route | Q2-1 | covered | D4 0.39 |
| C-10.1-9 | `alternatives`: at most 8, each analyzed like `query_text` into lexical and structural routes; refused beyond 8 and with an explicit lexical formula | Q2-2 | covered | D4 0.39 |
| C-10.1-10 | The plan records, and the answer shows, `semantic_text` and `alternatives` | Q2-1, Q2-2 | covered | D4 0.39 |
| C-10.2-1 |
````

### EV1.41.27 C-10.2-4

Was:

````text
| C-10.2-4 | Lexical routes over `original` and `rendering` for each query analysis, unioned | T163, T60 | covered |
````

Now:

````text
| C-10.2-4 | Lexical routes over `original` and `rendering` for each analysis of the query and of each alternative, one route group ranked by its best member | T163, T60, Q2-2 | covered | revised for D4 0.39
````

### EV1.41.28 C-10.2-5

Was:

````text
| C-10.2-5 | One similarity route with `k = 50` | X16 | covered | 
````

Now:

````text
| C-10.2-5 | One similarity route with `k = 50`, over `semantic_text` or else `query_text` | X16, Q2-1 | covered | revised for D4 0.39; 
````

### EV1.41.29 C-10.2-7

Was:

````text
| C-10.2-7 | Plan recorded and referenced (`plan_ref`) from its answer's release | X24 | covered | 
````

Now:

````text
| C-10.2-7 | Plan recorded with its ordering and embedding versions and referenced (`plan_ref`) from its answer's release | X24, ORD-1 | covered | revised for D4 0.39; 
````

### EV1.41.30 C-10.3-6

Was:

````text
| C-10.3-6 | Similarity route covers published A segments and the A delta | X27 | covered | 
````

Now:

````text
| C-10.3-6 | Similarity route covers the chunk vectors of published A segments and the A delta; a chunk's original and rendering vectors make one hit with the better score | X27, PG-1 | covered | revised for D4 0.39; 
````

### EV1.41.31 C-10.3-7a

Was:

````text
| C-10.3-8 | Ordering by the D2 §6 baseline; RRF not used | X16, V-32 | covered | 
````

Now:

````text
| C-10.3-7a | A chunk hit overlapping an exact item's span adds a route match to it and makes no proposal; every other hit is one proposal citing its chunk's spans | PG-1 | covered | D4 0.39 |
| C-10.3-8 | Ordering by ordering version 1, the D2 §6 baseline (BM25 for exact routes, similarity rank for proposals); no other version served | X16, V-32, ORD-1 | covered | revised for D4 0.39; 
````

### EV1.41.32 C-10.3-11

Was:

````text
| C-10.3-10 | Cap reached: stop, keep what was checked, report the unevaluated part | CAP-1, X31(b) | covered | residual closed by X31(b); earlier note: Internal-token cap not stimulated |
````

Now:

````text
| C-10.3-10 | Cap reached: stop, keep what was checked, report the unevaluated part | CAP-1, X31(b) | covered | residual closed by X31(b); earlier note: Internal-token cap not stimulated |
| C-10.3-11 | Pages: at most `page_size` items; up to 5 places for proposals, unfilled places to the other group, up to 10 proposals; continuations page both groups; a cut keeps exact items before proposals and is reported | PG-1, T165 | covered | D4 0.39 |
````

### EV1.41.33 C-10.8-3

Was:

````text
| C-10.8-3 | `expand` returns span or revision under current eligibility | T14, T17 | covered |
````

Now:

````text
| C-10.8-3 | `expand` returns the span or chunk with its enclosing section when it fits, else with `neighbors` chunks, or the whole revision, under current eligibility | T14, T17, EXP-1 | covered | revised for D4 0.39
````

### EV1.41.34 C-10.8-8a

Was:

````text
| C-10.8-9 |
````

Now:

````text
| C-10.8-8a | A proposal's `index` excerpt starts at its chunk's start, cut at a word boundary, within 40 reference tokens | PG-1 | covered | D4 0.39 |
| C-10.8-9 |
````

### EV1.41.35 C-19-4a

Was:

````text
| C-19-5 |
````

Now:

````text
| C-19-4a | `upms_search`'s description asks for `filters`, `alternatives` and `semantic_text` as D4 §19 states | SRCH-1 | covered | D4 0.39 |
| C-19-5 |
````

### EV1.41.36 Appendix A

Was:

````text
- **Realized results:** none. **Variants:** none evaluated.
````

Now:

````text
- **Read directly for revision 1.41:** D4 0.39 §§9, 10, 19, 22 to 25; D2 1.11 §§4–6, 9, 10; the retrieval bench plan.
- **Realized results:** none. **Variants:** none evaluated.
````
