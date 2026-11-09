# UPMS Executable Evidence Specification, Slice 1a-core, Change History (Candidate 1.41 → 1.42)

9 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.42 is the evidence for D4 0.40 and repairs the Astra review `UPMS_D4_0_39_Retrieval_Design_Astra_Review.md` (NO-PASS): SC-A39-01 and SC-A39-02 (CH-1 and CH-2), F-A39-01 (no person identity embedded), F-A39-02 (PG-1), F-A39-06 (version constituents, alternative length, source lifecycle of rendering vectors), F-A39-07 (TOPK-1, V-30), and the served configuration (ORD-1, SRCH-1, §6.10). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_41.md` | `0ff28a3629314981820fb417267640ebecefe48694fc8fcbb2ca49f97100ba70` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_42.md` | `5aa747e3ddc59fb3ec91d51885dbf454ca423484246fa0ca3eb9a27333eb2665` |

## Edits

### EV1.42.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.41
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.42
````

### EV1.42.2 Kind

Was:

````text
and the matching rows of §8.1 and Appendix B. Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_41_Change_History.md`.
````

Now:

````text
and the matching rows of §8.1 and Appendix B. Revision 1.42 is the evidence for D4 0.40 and repairs the Astra review `UPMS_D4_0_39_Retrieval_Design_Astra_Review.md` (NO-PASS): CH-1 and CH-2 follow chunker 2's regions and the header without person identity (SC-A39-01, SC-A39-02, F-A39-01); PG-1 keeps five proposals at most (F-A39-02); every embedding-version constituent, the alternative length and the source lifecycle of rendering vectors are stimulated (F-A39-06); TOPK-1 takes the top `k` over chunks (F-A39-07); ORD-1 and SRCH-1 cover the served configuration; §6.10 follows bench plan 1.1. Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_42_Change_History.md`.
````

### EV1.42.3 Bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_39.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_45.md` ("profile §n"); `UPMS_Retrieval_Bench_Plan_Candidate_1_0.md` is part of this specification as §6.10.
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_40.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_46.md` ("profile §n"); `UPMS_Retrieval_Bench_Plan_Candidate_1_1.md` is part of this specification as §6.10.
````

### EV1.42.4 F-STRUCT

Was:

````text
trailing whitespace; each with its context frame (one with `speaker: unknown`) and its expected chunks (byte ranges, sections, covered spans) |
````

Now:

````text
trailing whitespace, a short section holding a subsection (`# A`, `Introduction.`, `## B`, `Detail.`) and a short section holding a fenced code block; two revisions with identical text and different speakers; each with its context frame and its expected chunks under versions 1 and 2 (byte ranges, regions, heading paths, covered spans) |
````

### EV1.42.5 V-30 by chunk

Was:

````text
| V-30 | C-9.2-5 | "Exact flat index" and the pinned model are unchecked (X27 checks windows only) | X27: production top-50 = brute-force cosine over stored eligible embeddings; model hash in processing record = pinned. Mutant: HNSW index |
````

Now:

````text
| V-30 | C-9.2-5 | "Exact flat index" and the pinned model are unchecked (X27 checks windows only) | TOPK-1, X27: production top-50 chunks = TOPK-1's reference (every eligible vector, best score per chunk, top 50 chunks); model hash in processing record = pinned. Mutant: HNSW index |
````

### EV1.42.6 T165 returned

Was:

````text
| T165 | RT14, D4 §10.3 step 8 | A complete plan with 120 exact matches and page size 30 whose similarity hits all overlap exact items; then the same plan over a corpus that adds 8 similarity-only hits | First: an exact total of 120 with 30 returned and the event `page_limit`. Second: 25 exact items and 5 proposals on the first page, the exact total still 120, and the proposals not counted in it | Reporting the page size as the total; counting proposals in the exact total |
````

Now:

````text
| T165 | RT14, D4 §10.3 step 8 | A complete plan with 120 exact matches and page size 30 whose similarity hits all overlap exact items; then the same plan over a corpus that adds 8 similarity-only hits | First: an exact total of 120 with `returned` 30 and the event `page_limit`. Second: 25 exact items and 5 proposals on the first page, `returned` 25, the exact total still 120, and the proposals not counted in it | Reporting the page size as the total; counting proposals in the exact total or in `returned` |
````

### EV1.42.7 CH-1

Was:

````text
| CH-1 CHUNK-1 | D4 §9.7 items 1, 3; §9.3 | Chunk every F-STRUCT text and 1,000 F-ENV revisions with the production chunker, twice, and with the reference chunker (§2.2); then change the chunker version and run a plan before A is rebuilt | Every byte of each revision is in a chunk; chunks are disjoint outside the last-resort windows; no chunk crosses a revision, a heading line or a fenced code block boundary; no unit that fits 256 tokens is split; no chunk exceeds 256 tokens; repeated runs and the reference agree byte for byte; after the version change the plan uses no segment of the old embedding version and scans or reports the rest as §9.3 states | Fixed 256/32 windows; a chunk crossing a heading; a trailing run left out of every chunk |
````

Now:

````text
| CH-1 CHUNK-1 | D4 §9.7 items 1 to 4, 6; §9.3 | Chunk every F-STRUCT text and 1,000 F-ENV revisions under versions 1 and 2 with the production chunker, twice, and with the reference chunker (§2.2); then change **each** constituent of the embedding version in turn (model hash, tokenizer hash, numeric form, prefix rule, header rule, chunker parameters, rendering vectors) and run a plan before A is rebuilt | Under version 2: every byte of each revision is in a chunk; chunks are disjoint outside the last-resort windows; no chunk crosses a revision boundary, a heading line or a fenced code block; `# A` … `## B` gives two chunks with heading paths `A` and `A > B`; a region that fits 256 tokens is one chunk; no unit inside one region that fits is split; no chunk exceeds 256 tokens of the version's tokenizer. Under version 1: windows of at most 256 tokens overlapping by 32 within each span. Repeated runs and the reference agree byte for byte. After each constituent change the plan uses no segment of the old version and scans or reports the rest as §9.3 states | Fixed windows under version 2; a chunk crossing a heading; a trailing run left out of every chunk; an embedding version that omits the header rule, or any other constituent |
````

### EV1.42.8 CH-2

Was:

````text
| CH-2 EMBED-1 | D4 §9.7 items 1 (records), 2; §9.6; §9.2 | Embed F-STRUCT with known context frames, including `speaker: unknown`; recompute each vector independently from the model; inspect A segment files, E1 and the embedding job's input manifest; embed a query | Each stored vector equals the model's output for `passage: `, the header (speaker label, channel, heading path; unknown fields omitted; at most 48 tokens, shortened from the root), a line break and the chunk text; the query vector equals the output for `query: ` and its text; chunk records hold numbers and identifiers only, no heading text; no header token is in E1; the manifest lists the context-frame inputs | `query: ` on stored text; heading text stored in the segment; the header indexed in E1 |
````

Now:

````text
| CH-2 EMBED-1 | D4 §9.7 items 2, 4, 5; §9.6; §9.2 | Embed F-STRUCT under versions 1 and 2 with known context frames; recompute each vector independently from the model; inspect A segment files, E1 and the embedding job's input manifest; embed a query; use a channel label word that occurs in no text, and a heading term that also occurs in the body | Version 2: each stored vector equals the model's output for `passage: `, the header (channel and heading path only, at most 48 tokens, shortened from the root), a line break and the chunk text; the two same-text revisions with different speakers have identical vectors. Version 1: each equals the output for `query: ` and the window text. The query vector equals the output for `query: ` and its text. E1's postings and positions equal those of the independently analyzed original and rendered text: the channel word has no posting, and the heading term keeps its body posting. Chunk records hold numbers and identifiers only, no heading text; the manifest lists the channel and heading inputs | `query: ` before stored text under version 2; the speaker in the header; heading text stored in the segment; header tokens posted to E1 |
````

### EV1.42.9 CH-3

Was:

````text
| CH-3 RENDER-VEC-1 | D4 §9.2, §9.4; §12.3, §12.6 | Span "He fixed it yesterday."; author rendering "He [Bob Lee] fixed it yesterday [4 November]."; similarity-only query "Bob Lee repaired the login bug"; then correct the rendering, and separately delete it | Before: the proposal reached through the rendering vector reports `representation: rendering`, cites the original span and is labeled as interpretation; after either barrier commit, no query uses the old rendering vector and the purge controller removes it within its target | The rendering vector kept after deletion; the hit reported as an original match |
````

Now:

````text
| CH-3 RENDER-VEC-1 | D4 §9.2, §9.4; §12.3, §12.5, §12.6 | Under version 2: span "He fixed it yesterday."; author rendering "He [Bob Lee] fixed it yesterday [4 November]."; similarity-only query "Bob Lee repaired the login bug"; then, each on a fresh copy of that state, correct the rendering, delete the rendering, redact the source span and delete the source revision | Before: the proposal reached through the rendering vector reports `representation: rendering`, cites the original span and is labeled as interpretation. After each of the four barrier commits, checked separately: no query uses the rendering vector (barrier rejection), and the purge controller rewrites the segment without it within its target (physical purge) | The rendering vector kept after its source span is redacted or deleted; kept after the rendering is deleted; the hit reported as an original match |
````

### EV1.42.10 Q2-2 length

Was:

````text
| Q2-2 ALT-1 | D4 §10.1, §10.2 item 3, §9.2 | Over F-MIX: English query "rollback plan" with `alternatives: ["回滚计划"]`; an item matched by both the query and the alternative; 9 alternatives; alternatives with an explicit lexical formula | The Chinese span is in `exact` with the alternative's route match; the plan shows the alternative; the doubly matched item appears once, and its lexical rank is its best member's; 9 alternatives return `plan_invalid{reason: too_many_alternatives}`; with a formula, `plan_invalid{reason: alternatives_with_formula}` | Each alternative a separate route group, so matching several raises an item; alternatives ignored |
````

Now:

````text
| Q2-2 ALT-1 | D4 §10.1, §10.2 item 3, §9.2 | Over F-MIX: English query "rollback plan" with `alternatives: ["回滚计划"]`; an item matched by both the query and the alternative; 9 alternatives; alternatives of 256 and of 257 reference tokens; alternatives with an explicit lexical formula | The Chinese span is in `exact` with the alternative's route match; the plan shows the alternative; the doubly matched item appears once, and its lexical rank is its best member's; 9 alternatives return `plan_invalid{reason: too_many_alternatives}`; the 256-token alternative is accepted and the 257-token one returns `plan_invalid{reason: alternative_too_long}`; with a formula, `plan_invalid{reason: alternatives_with_formula}` | Each alternative a separate route group, so matching several raises an item; alternatives ignored; no length check |
````

### EV1.42.11 PG-1 five proposals

Was:

````text
| PG-1 PAGE-1 | D4 §10.3 steps 4, 5, 8; §10.8 | A corpus with 40 exact matches and 20 similarity hits, of which 6 overlap exact items' spans and one chunk has both an original and a rendering hit; page size 30; then 3 exact matches; then a content bound that cuts the first page; page through with continuations | First page: 25 exact items and 5 proposals; overlapping hits only as similarity route matches on their exact items; one proposal per chunk, scored by the better vector; each proposal's index excerpt starts at its chunk's start and is cut at a word boundary; with 3 exact matches, 3 exact items and 10 proposals; the cut keeps exact items before proposals and is reported; continuations page both groups; totals unchanged | Exact items fill every place; a span shown both as exact and as a proposal |
````

Now:

````text
| PG-1 PAGE-1 | D4 §10.3 steps 4, 5, 8; §10.8 | A corpus with 40 exact matches and 20 similarity hits, of which 6 overlap exact items' spans and one chunk has both an original and a rendering hit; page size 30; then 3 exact matches; then a content bound that cuts the first page; page through with continuations | First page: 25 exact items and 5 proposals, `returned` 25; overlapping hits only as similarity route matches on their exact items; one proposal per chunk, scored by the better vector; each proposal's index excerpt starts at its chunk's start and is cut at a word boundary; with 3 exact matches, 3 exact items and 5 proposals, the other places empty and the remaining proposals on continuation pages; the cut keeps exact items before proposals and is reported; continuations page both groups; totals unchanged | Exact items fill every place; more than 5 proposals on a page; a span shown both as exact and as a proposal |
````

### EV1.42.12 EXP-1 span branch

Was:

````text
| EXP-1 EXPAND-1 | D4 §10.8 | `expand` a proposal's chunk in a section that fits the content bound, in one that does not, with `neighbors` 0, 1 and 2, with `detail: full`, and after the revision becomes unreadable | The section when it fits; otherwise the chunk with the requested neighbours; `full` returns the revision; the unreadable revision is refused indistinguishably (D4 §7.2) | Returning only the chunk when the section fits; ignoring `neighbors` |
````

Now:

````text
| EXP-1 EXPAND-1 | D4 §10.8; §9.7 item 4 | `expand` a proposal's chunk and an exact item's span, each in a section that fits the content bound and in one that does not, with `neighbors` 0, 1 and 2, with `detail: full`, and after the revision becomes unreadable | The enclosing section when it fits (a heading with its subsections); otherwise the target with the requested neighbours; `full` returns the revision; the unreadable revision is refused indistinguishably (D4 §7.2) | Returning only the target when the section fits; ignoring `neighbors` |
````

### EV1.42.13 ORD-1 configurations

Was:

````text
| ORD-1 ORDER-VER-1 | D4 §5.2, §10.2, §10.3 step 6 | Inspect recorded plans; a reconfigured build asked to serve another ordering version | Every plan records `ordering_version: 1` and its embedding version; no other version is served; no ordering key is stored or shown | A plan without its ordering version |
````

Now:

````text
| ORD-1 CONFIG-1 | D4 §5.2, §9.7 item 6, §10.2, §10.3 step 6 | Inspect plans of a default build; then a build configured, as a ratified adoption record would set it, for configuration 2, and for configuration 1 with ordering version 2; a configuration naming an unspecified version | Every plan records its retrieval configuration, `ordering_version` and embedding version; the default build serves configuration 1 (version 1 embeddings, ordering version 1, no guidance); configuration 2 serves version 2 embeddings and the guidance; ordering version 2's order equals a reference computation of `Σ_g 1 / (60 + rank_g)` with version 1's order breaking ties; the unspecified configuration is refused at start; no ordering key is stored or shown | Configuration 2 served by default; a plan without its configuration; fusion that counts each alternative as its own group |
````

### EV1.42.14 SRCH-1 guidance

Was:

````text
| SRCH-1 SEARCH-DESC-1 | D4 §19 | Read `upms_search`'s tool description | It asks for exact restrictions in `filters`, other-language terms and identifiers in `alternatives`, and a plain statement in `semantic_text`; all tool definitions stay within 2,000 reference tokens | The guidance absent |
````

Now:

````text
| SRCH-1 SEARCH-DESC-1 | D4 §19; §9.7 item 6 | Read `upms_search`'s tool description under configuration 1 and under configuration 2 | Under configuration 2 it asks for exact restrictions in `filters`, other-language terms and identifiers in `alternatives`, and a plain statement in `semantic_text`; under configuration 1 it carries no such guidance, while the fields remain accepted; all tool definitions stay within 2,000 reference tokens | The guidance absent under configuration 2, or present under configuration 1 |
| TOPK-1 TOP-K-1 | D4 §10.3 step 4 | Under version 2: 25 chunks each with an original and a rendering vector scoring above every other vector; 25 chunks with one lower-scoring vector; 20 further chunks lower still; a tie in score between two chunks | The similarity route returns 50 distinct chunks, equal to a reference that scores every eligible vector, takes each chunk's best, and ranks chunks by score with ties broken by `(revision_id, chunk_no)` | Ranking the top 50 vectors and then grouping them by chunk, which returns 25 chunks |
````

### EV1.42.15 §6.10

Was:

````text
are chosen by the procedure of `UPMS_Retrieval_Bench_Plan_Candidate_1_0.md`, which is part of this specification. It is calibration in §6.2's sense: choices on development data, one held-out confirmation, all before the freeze record of §6.5 names the retrieval configuration. It may run on development builds. Its outcome becomes product behaviour only through a D4 revision (and a profile revision for a new model) whose contract cases pass, and it is never acceptance evidence for a contract case.
````

Now:

````text
are chosen by the procedure of `UPMS_Retrieval_Bench_Plan_Candidate_1_1.md`, which is part of this specification. Configuration 1, the accepted predecessor's retrieval, is the incumbent, and every other configuration is a challenger (D-155). It is calibration in §6.2's sense: selection on development data, then one confirmation on a fresh held-out set, all before the freeze record of §6.5 names the retrieval configuration. It may run on development builds. Its outcome becomes product behaviour only through the owner's ratification of its adoption record, choosing among the configurations D4 §9.7 specifies, or through a D4 revision (and a profile revision for a new model or reranker) for any other; it is never acceptance evidence for a contract case.
````

### EV1.42.16 §8.1 §9.7 row

Was:

````text
| §9.7 retrieval chunks and the embedding version | CH-1, CH-2, X27 |
````

Now:

````text
| §9.7 embedding versions, retrieval chunks and the served configuration | CH-1, CH-2, X27, ORD-1, SRCH-1 |
````

### EV1.42.17 §8.1 §10.1–10.3 row

Was:

````text
| §10.1–10.3 request, compiler, execution | P-RES, T14, T141–T147, T158, Q2-1, Q2-2, PG-1, ORD-1 |
````

Now:

````text
| §10.1–10.3 request, compiler, execution | P-RES, T14, T141–T147, T158, Q2-1, Q2-2, PG-1, ORD-1, TOPK-1 |
````

### EV1.42.18 Appendix B heading sentence

Was:

````text
The normative clauses of the **D4 specification 0.39**
````

Now:

````text
The normative clauses of the **D4 specification 0.40**
````

### EV1.42.19 Appendix B counts

Was:

````text
Counts, computed from the rows below: covered 611, later-slice 3, not-testable 22, owner-blocked 3, structural 30, total 669.
````

Now:

````text
Counts, computed from the rows below: covered 614, later-slice 3, not-testable 22, owner-blocked 3, structural 30, total 672.
````

### EV1.42.20 C-9.4-4

Was:

````text
| C-9.4-4 | A rendering-covered chunk's rendered text is embedded; a hit through it reports `representation: rendering` and cites the original span; a correction, redaction or deletion of the rendering or its span rejects the vector at the barrier and purges it | CH-3 | covered | D4 0.39 |
````

Now:

````text
| C-9.4-4 | Under an embedding version with rendering vectors, a rendering-covered chunk's rendered text is embedded; a hit through it reports `representation: rendering` and cites the original span; a correction, redaction or deletion of the rendering or of its source span rejects the vector at the barrier and purges it | CH-3 | covered | D4 0.39; source lifecycle stimulated in 1.42 (F-A39-06) |
````

### EV1.42.21 C-9.7 rows

Was:

````text
| C-9.7-1 | No chunk crosses a revision or field boundary, a heading line or a fenced code block boundary | CH-1 | covered | D4 0.39 |
| C-9.7-2 | Units by level; packing to the target, never above the maximum; a fitting unit never split; only last-resort windows overlap, by 32 tokens | CH-1, X27 | covered | D4 0.39 |
| C-9.7-3 | Chunks cover every byte of a revision and are disjoint outside the last-resort windows | CH-1 | covered | D4 0.39 |
| C-9.7-4 | The chunker is deterministic for a text and version | CH-1 | covered | D4 0.39 |
| C-9.7-5 | Chunk records hold numbers and identifiers only; no heading text in the serving plane | CH-2 | covered | D4 0.39 |
| C-9.7-6 | Embedded text: `passage: ` with the header and chunk text; `query: ` with the query's embedding text; header from protected fields, unknown fields omitted, at most 48 tokens, never in E1 or returned; listed in the manifest | CH-2 | covered | D4 0.39 |
| C-9.7-7 | The embedding version comprises model and hash, numeric form, prefix rule, header rule and chunker version; a change is a versioned rebuild | CH-1 | covered | D4 0.39 |
| C-9.7-8 | Model-extracted chunk boundaries are a new chunker version adopted only after the retrieval bench |  | later-slice | D4 0.39 §9.7 item 4 (Slice 2 or 3) |

````

Now:

````text
| C-9.7-1 | An embedding version fixes model and hash, tokenizer and hash, numeric form, prefix rule, header rule, chunker and its parameters, and rendering vectors; a change to any is a new version and a versioned rebuild; a plan uses only its own version's segments | CH-1 | covered | D4 0.40 |
| C-9.7-2 | Versions 1 and 2 as D4 §9.7 item 2 specifies them | CH-1, CH-2 | covered | D4 0.40 |
| C-9.7-3 | Chunker 2: no chunk crosses a revision or field boundary, a heading line or a fenced code block | CH-1 | covered | D4 0.40 (regions, SC-A39-01) |
| C-9.7-4 | Units inside a region; packing to the target, never above the maximum, in the version's tokenizer; a fitting region is one chunk; a fitting unit inside one region is never split; only last-resort windows overlap, by 32 tokens | CH-1, X27 | covered | D4 0.40 |
| C-9.7-5 | Chunks cover every byte of a revision and are disjoint outside the last-resort windows | CH-1 | covered | D4 0.39 |
| C-9.7-6 | The chunker is deterministic for a text and embedding version | CH-1 | covered | D4 0.40 |
| C-9.7-7 | Sections and heading paths computed from the text under every version, never used for packing | CH-1, EXP-1 | covered | D4 0.40 |
| C-9.7-8 | Chunk records hold numbers and identifiers only; no heading text in the serving plane | CH-2 | covered | D4 0.39 |
| C-9.7-9 | Version 2's embedded text: `passage: `, header (channel and heading path, at most 48 tokens, listed in the manifest), chunk text; `query: ` before queries; no person identity embedded; the header adds no E1 posting and is never returned | CH-2 | covered | D4 0.40 (F-A39-01, SC-A39-02) |
| C-9.7-10 | Configuration 1 serves until an adoption record is ratified; configurations are combinations of specified versions; the plan records its configuration | ORD-1, SRCH-1 | covered | D4 0.40 (F-A39-03) |
| C-9.7-11 | Model-extracted chunk boundaries are a new embedding version needing a revision and a bench win |  | later-slice | D4 0.40 §9.7 item 7 (Slice 2 or 3) |

````

### EV1.42.22 C-10.1-9

Was:

````text
| C-10.1-9 | `alternatives`: at most 8, each analyzed like `query_text` into lexical and structural routes; refused beyond 8 and with an explicit lexical formula | Q2-2 | covered | D4 0.39 |
````

Now:

````text
| C-10.1-9 | `alternatives`: at most 8, each at most 256 reference tokens, each analyzed like `query_text` into lexical and structural routes; refused beyond 8 (`too_many_alternatives`), above 256 tokens (`alternative_too_long`) and with an explicit lexical formula | Q2-2 | covered | D4 0.39; length refusal D4 0.40 (F-A39-06) |
````

### EV1.42.23 C-10.3-6

Was:

````text
| C-10.3-6 | Similarity route covers the chunk vectors of published A segments and the A delta; a chunk's original and rendering vectors make one hit with the better score | X27, PG-1 | covered | revised for D4 0.39; closed by X27 (§4.8); was: S: no unembedded-segment new span (X27) |
````

Now:

````text
| C-10.3-6 | Similarity route scores every eligible vector of the plan's embedding version in published A segments and the A delta, takes each chunk's best, and returns the top `k` chunks with ties by `(revision_id, chunk_no)` | TOPK-1, X27, PG-1 | covered | revised for D4 0.40 (F-A39-07) |
````

### EV1.42.24 C-10.3-8

Was:

````text
| C-10.3-8 | Ordering by ordering version 1, the D2 §6 baseline (BM25 for exact routes, similarity rank for proposals); no other version served | X16, V-32, ORD-1 | covered | revised for D4 0.39; V-32 (1.3) exercises: Each baseline key (task scope, priority, freshness/open obligation, BM25) not separately decisive in X16's unspecified fixture; earlier note: closed by X16 (§4.8); was: S: no ordering assertion (X16) |
````

Now:

````text
| C-10.3-8 | Ordering by the plan's ordering version: version 1, the D2 §6 baseline (BM25 for exact routes, similarity rank for proposals), served by configuration 1; version 2, reciprocal rank fusion with `k0 = 60` and version 1 breaking ties, only when adopted | X16, V-32, ORD-1 | covered | revised for D4 0.40 |
````

### EV1.42.25 C-10.3-11

Was:

````text
| C-10.3-11 | Pages: at most `page_size` items; up to 5 places for proposals, unfilled places to the other group, up to 10 proposals; continuations page both groups; a cut keeps exact items before proposals and is reported | PG-1, T165 | covered | D4 0.39 |
````

Now:

````text
| C-10.3-11 | Pages: at most `page_size` items; at most 5 proposals, places they leave to exact items, places exact items leave empty; continuations page both groups; a cut keeps exact items before proposals and is reported; `returned` counts exact items | PG-1, T165 | covered | revised for D4 0.40 (F-A39-02) |
````

### EV1.42.26 C-19-4a

Was:

````text
| C-19-4a | `upms_search`'s description asks for `filters`, `alternatives` and `semantic_text` as D4 §19 states | SRCH-1 | covered | D4 0.39 |
````

Now:

````text
| C-19-4a | `upms_search`'s description carries the query-form guidance only under a configuration with it | SRCH-1 | covered | revised for D4 0.40 |
````

### EV1.42.27 Appendix A

Was:

````text
- **Read directly for revision 1.41:** D4 0.39 §§9, 10, 19, 22 to 25; D2 1.11 §§4–6, 9, 10; the retrieval bench plan.
````

Now:

````text
- **Read directly for revision 1.41:** D4 0.39 §§9, 10, 19, 22 to 25; D2 1.11 §§4–6, 9, 10; the retrieval bench plan. For revision 1.42: the Astra review of 1.41, D4 0.40 §§9.7, 10.1–10.3, 16, 19, D1 F-39 and core §9.13.
````
