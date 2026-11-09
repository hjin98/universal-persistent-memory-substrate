# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.38 → 0.39)

9 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.39 realizes the owner's retrieval design (D-154, D-155, `UPMS_Owner_Decisions_Retrieval_Design_2026-11-09.md`). It changes the similarity route and the request, page and `expand` contracts of Slice 1a-core; exact routes, pruning, absence, eligibility, release and every other contract are unchanged. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38.md` | `d6e0a9a6e71957140f03df43a02b2e78fc46ca78bc9abbf00a1bbf8e1b88bc7f` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_39.md` | `346b6f033b83753449e5eb8d9f849f348662d5fbf2eb6b8db04e0739e6db7dbb` |

## Edits

### E4.39.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.38
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.39
````

### E4.39.2 Kind

Was:

````text
it names evidence 1.40 and profile 0.44. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38_Change_History.md`.
````

Now:

````text
it names evidence 1.40 and profile 0.44. Revision 0.39 realizes the owner's retrieval design (D-154, D-155, `UPMS_Owner_Decisions_Retrieval_Design_2026-11-09.md`): the similarity route searches structure-aware retrieval chunks mapped to the original text by byte ranges and embedded with the model's prefixes and a context header (§9.7); author renderings are embedded too (§9.4); the calling agent may give `alternatives` for the exact routes and `semantic_text` for the similarity route (§10.1, §10.2); a page carries exact items first and at most five proposals (§10.3); `expand` returns a chunk's enclosing section when it fits (§10.8); ordering is versioned, with the baseline as its only version until the retrieval bench shows another wins (§10.3 step 6). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_39_Change_History.md`.
````

### E4.39.3 Date

Was:

````text
**Date:** 8 November 2026
````

Now:

````text
**Date:** 9 November 2026
````

### E4.39.4 Author

Was:

````text
("Continue working autonomously … Leave questions for me to the end", 6 November 2026). No subagents were used.
````

Now:

````text
("Continue working autonomously … Leave questions for me to the end", 6 November 2026); revision 0.39 after the owner's answer "Yes, draft them" (9 November 2026), recorded as D-154. No subagents were used.
````

### E4.39.5 Parents

Was:

````text
owner decisions D-1 to D-144 as recorded, D-123 among them (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`).
````

Now:

````text
owner decisions D-1 to D-144 as recorded, D-123 among them (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`); D-154 and D-155 (`UPMS_Owner_Decisions_Retrieval_Design_2026-11-09.md`) for revision 0.39.
````

### E4.39.6 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_44.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40.md` (the acceptance evidence).
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_45.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_41.md` (the acceptance evidence).
````

### E4.39.7 §2 terms: span and retrieval chunk

Was:

````text
| **Span** | A contiguous byte range of one event revision's original text, or of a record field; the index unit (R2) |
````

Now:

````text
| **Span** | A contiguous byte range of one event revision's original text, or of a record field; the index unit (R2) |
| **Retrieval chunk** | A contiguous byte range of one event revision's original text, or of a record field, cut at structural boundaries by the chunker (§9.7); the unit of A vectors and of similarity proposals. A chunk may cover several spans of its revision and cites each by byte range; exact routes, checks and citations still refer to spans (R2; §24 reading R-15) |
````

### E4.39.8 §2 terms: segment

Was:

````text
| **Segment** | A published, immutable set of E1 postings and A vectors over spans committed up to its covered watermark (R6) |
````

Now:

````text
| **Segment** | A published, immutable set of E1 postings over spans, or of A vectors over the retrieval chunks of spans, committed up to its covered watermark (R6) |
````

### E4.39.9 §5.2 plan row

Was:

````text
| `plan` | `plan_id` | The R3 plan fields, *`query_text`*, `compiler_version` | Recorded with the release of its answer (R3) |
````

Now:

````text
| `plan` | `plan_id` | The R3 plan fields, *`query_text`*, *`semantic_text?`*, *`alternatives[]`*, `compiler_version`, `ordering_version`, `embedding_version` | Recorded with the release of its answer (R3) |
````

### E4.39.10 §9.2 tier A

Was:

````text
| A | Per segment: one embedding per span window (at most 256 tokens, 32 overlap) from the pinned local model, in an exact flat index, encrypted at rest (§9.6) | Proposals only (R2, D1 F-44) |
````

Now:

````text
| A | Per segment: one vector per retrieval chunk (§9.7) of the chunk's original text, and one more for each chunk that an author-supplied rendering covers, of its rendered text (§9.4); from the pinned local model under the embedding version of §9.7, in an exact flat index, encrypted at rest (§9.6) | Proposals only (R2, D1 F-44) |
````

### E4.39.11 §9.2 cross-language recall

Was:

````text
a query in one pilot language reaches text in another through the similarity route (labeled proposals) and through terms the texts share (exact); coverage says so
````

Now:

````text
a query in one pilot language reaches text in another through the similarity route (labeled proposals), and through terms the texts share and `alternatives` the asker writes in the other language (exact, §10.1); coverage says so
````

### E4.39.12 §9.4 rendering vectors

Was:

````text
it never appears as an original-text match (RT13, T163). A rendering is labeled as its author's interpretation.
````

Now:

````text
it never appears as an original-text match (RT13, T163). A rendering is labeled as its author's interpretation.

Where a rendering covers bytes of a retrieval chunk, the chunk's rendered text (the original with the rendering's insertions in place) is also embedded (§9.7). A similarity hit through that vector reports `representation: rendering` in its route match and cites the original span. The vector derives from the rendering: a correction, redaction or deletion of the rendering or of its span rejects it through ancestry at the barrier commit and purges it, as for every UPMS-derived representation (§12).
````

### E4.39.13 new §9.7 retrieval chunks and the embedding version

Was:

````text
Plaintext is never revealed.

## 10. Retrieval
````

Now:

````text
Plaintext is never revealed.

### 9.7 Retrieval chunks and the embedding version (Contract: the chunker and the embedded-text rule are versioned; changing either creates a new embedding version)

The similarity route searches **retrieval chunks** cut along the text's structure, not fixed windows. E1, E2, exact matching, phrases and citations keep the span (§9.1, §9.2); only A vectors, similarity proposals and their excerpts use chunks (D2 §4.2: positions are indexed over a span's whole text, "not over chunks used for embeddings").

1. **Chunker, version 1.** Deterministic code over one event revision's original text, or one record field:
   - **Never crossed:** the revision or field boundary; a Markdown heading line, which starts a new section; the boundary of a fenced code block.
   - **Units**, from the largest: sections (a heading and the text up to the next heading of the same or a higher level; text before the first heading is one section); blocks inside a section (a fenced code block, a table, a list item, a paragraph ended by a blank line); sentences inside a paragraph or list item (UAX #29 sentence boundaries, and for Chinese also after `。`, `！`, `？` and `；`); lines inside a code block, a table, or text with no sentence boundary.
   - **Packing.** Adjacent units of one section are packed in order into a chunk up to a target of 200 tokens of the embedding model's tokenizer (**initial default**), never more than 256 (**initial default**). A unit that fits the maximum is never split; a larger unit is split into its next smaller units; a single sentence or line above the maximum is cut into 256-token windows overlapping by 32 tokens, the only overlap.
   - **Coverage.** The chunks of a revision cover every byte of its text and, outside the last-resort windows, are disjoint; whitespace between units belongs to the preceding chunk. A revision not yet embedded is reported in `processing.unprocessed` (§10.5).
   - **Determinism.** The same text and chunker version give the same chunks.
   - **Records.** Each A segment stores, per vector, `(revision_id, chunk_no, byte_start, byte_end, spans[], section_no, vector_kind, chunker_version)`, with `vector_kind` `original` or `rendering`: numbers and identifiers only (§9.6). Heading text is not stored in the serving plane.
2. **Embedded text.** A chunk's vector is computed from `passage: `, a header, a line break and the chunk text; a query's vector from `query: ` and its embedding text (§10.2 item 3). The **header** gives the speaker's label, the channel and the chunk's heading path, read from the revision's protected fields and context frame for the embedding job, which records them in its input manifest (core §8.4; §24 reading R-18). Fields that are `unknown` are omitted; the header is at most 48 tokens (**initial default**), its heading path shortened from the root. The header is never indexed in E1 and never returned as memory text.
3. **Embedding version.** The model's identity and file hash, its numeric form (`float32` in this slice), the prefix rule, the header rule and the chunker version together form the embedding version (D2 §5.4). A change to any part is a versioned rebuild under §9.3 and §9.5.
4. **Later structure.** A structure extracted by a model (Slice 2 or 3) may later supply chunk boundaries or further vectors mapped to byte ranges of the original text. That is a new chunker version, adopted only if the retrieval bench shows it wins (D-155; evidence specification §6.10).

## 10. Retrieval
````

### E4.39.14 §10.1 request

Was:

````text
`search{query_text, intent, consequence_class, filters?, routes?, min_position?, continuation_token?, page_size?, request_id}`:
````

Now:

````text
`search{query_text, semantic_text?, alternatives?, intent, consequence_class, filters?, routes?, min_position?, continuation_token?, page_size?, request_id}`:
````

### E4.39.15 §10.1 routes, semantic_text and alternatives

Was:

````text
- `routes`: optional explicit lexical formula (`AND`, `OR`, `NOT`, phrase in quotes) and structural atoms (`key:`, `path:`, `url:`, `issue:`, `tag:`, `declared:`); absent, the compiler builds them from `query_text`.
````

Now:

````text
- `routes`: optional explicit lexical formula (`AND`, `OR`, `NOT`, phrase in quotes) and structural atoms (`key:`, `path:`, `url:`, `issue:`, `tag:`, `declared:`); absent, the compiler builds them from `query_text` and `alternatives`.
- `semantic_text`: the asker's restatement of what it seeks, for the similarity route only; at most 256 tokens of the embedding tokenizer (**initial default**), longer text refused with `plan_invalid{reason: semantic_text_too_long}`. It is embedded in place of `query_text` and feeds no exact route. Absent, the similarity route embeds `query_text`.
- `alternatives`: at most 8 further phrasings of `query_text` (**initial default**), each at most 256 reference tokens, such as its terms in the other pilot language, synonyms or exact identifiers; more are refused with `plan_invalid{reason: too_many_alternatives}`. Each is analyzed like `query_text` (§9.1) and compiled into lexical and structural routes. With an explicit lexical formula in `routes`, alternatives are refused with `plan_invalid{reason: alternatives_with_formula}`, since a formula carries its own alternatives.
- `semantic_text` and `alternatives` are the asker's own reading of its question: the plan records them and the answer shows them, so the asker sees what was searched (R3; §24 reading R-16).
````

### E4.39.16 §10.2 routes

Was:

````text
3. builds routes: a lexical route over `original` and one over `rendering` for each analysis of the query (§9.1), unioned; structural routes for identifiers E2 can match; one similarity route with `k = 50` (**initial default**);
````

Now:

````text
3. builds routes: a lexical route over `original` and one over `rendering` for each analysis of `query_text` and of each alternative (§9.1), unioned into **one route group** in which an item ranks by its best member (D2 §6 item 2); structural routes for identifiers E2 can match in any of them; one similarity route over the embedded `semantic_text`, or `query_text` when it is absent (§9.7), with `k = 50` (**initial default**);
````

### E4.39.17 §10.2 plan record

Was:

````text
The plan is recorded (§5.2 `plan`) and referenced from the release of its answer (R3).
````

Now:

````text
The plan is recorded (§5.2 `plan`), with its `ordering_version` and embedding version, and referenced from the release of its answer (R3).
````

### E4.39.18 §10.3 similarity route and groups

Was:

````text
4. **Similarity route**: compare the query embedding with eligible spans' embeddings in published A segments and the delta; return the top `k` as proposals.
5. **Groups**: an item matched by any exact route is in `exact`; an item found only by similarity is in `similarity_only` and never counted in the exact total (R4, T141).
````

Now:

````text
4. **Similarity route**: compare the query vector with the vectors of eligible spans' chunks in published A segments and the delta; a chunk's original and rendering vectors make one hit, with the better score; return the top `k` chunks.
5. **Groups**: an item matched by any exact route is in `exact`; an item found only by similarity is in `similarity_only` and never counted in the exact total (R4, T141). A chunk hit that overlaps a span of an exact item adds a similarity route match to that item and makes no proposal; every other chunk hit is one proposal, citing the spans its chunk covers by byte range (§24 reading R-17).
````

### E4.39.19 §10.3 ordering

Was:

````text
6. **Ordering** within a group: the D2 §6 baseline (core §10.2: time and task scope, explicit priority, freshness and open obligations, then lexical rank by BM25 over segment statistics for exact routes); reciprocal rank fusion is not used until it beats the baseline on development data (D2 §6 item 2). Ordering never excludes; totals are computed before pagination (D2 §6 item 3).
````

Now:

````text
6. **Ordering** within a group, by the plan's `ordering_version`. Version 1, the only one this slice serves, is the D2 §6 baseline (core §10.2: time and task scope, explicit priority, freshness and open obligations, then lexical rank by BM25 over segment statistics for exact routes and similarity rank for proposals). Reciprocal rank fusion over the route groups (lexical, structural, similarity) and a local reranker of a group's leading candidates are candidates the retrieval bench measures (evidence specification §6.10); one becomes a new ordering version only by a revision of this text after it beats version 1 on development data and then on held-out data (D2 §6 item 2; D-155), and a reranker also needs its processor bound by the profile. A weighted sum of normalized scores is measured too, but adopting it needs a D2 revision, since D2 §6 names only reciprocal rank fusion as a candidate. Ordering never excludes; totals are computed before pagination (D2 §6 item 3); ordering keys are never stored or shown (D2 §6 item 4).
````

### E4.39.20 §10.3 pages

Was:

````text
7. **Caps**: execution runs under hard caps on elapsed engine time and internal tokens; on reaching one it stops, keeps what it checked and reports the unevaluated part (D2 §7.4).
````

Now:

````text
7. **Caps**: execution runs under hard caps on elapsed engine time and internal tokens; on reaching one it stops, keeps what it checked and reports the unevaluated part (D2 §7.4).
8. **Pages** (**initial defaults**): a page holds at most `page_size` items (default 20, at most the §14.2 limit of 30). Up to 5 of its places go to similarity proposals when there are any, and the rest to exact items in order; places proposals do not fill go to exact items, and places exact items do not fill go to further proposals, up to 10 per page. A continuation pages both groups. When the content bound of §10.10 cuts a page, exact items are kept before proposals, and the cut is reported (§10.5).
````

### E4.39.21 §10.8 expand

Was:

````text
| `expand{revision, span?, neighbors?, detail?}` | The span's original text with its surrounding text (`detail: excerpt`, the default), or the whole revision (`full`), under current eligibility |
````

Now:

````text
| `expand{revision, span?, chunk?, neighbors?, detail?}` | At `detail: excerpt` (the default), the span, or a proposal's chunk, with its surrounding text: its enclosing section (§9.7) when that fits the content bound, otherwise the target with `neighbors` chunks on each side (default 1); at `full`, the whole revision; under current eligibility |
````

### E4.39.22 §10.8 layers: search excerpt

Was:

````text
| `search`, `discover` | Per item: handle, a short exact excerpt around the match (at most 40 reference tokens, **initial default**), source class
````

Now:

````text
| `search`, `discover` | Per item: handle, a short exact excerpt around the match, or for a similarity proposal from the start of its chunk, cut at a word boundary (at most 40 reference tokens, **initial default**), source class
````

### E4.39.23 §10.8 layers: expand

Was:

````text
| `expand` | — | The span with its surrounding text | The whole revision | `excerpt` |
````

Now:

````text
| `expand` | — | The span or chunk with its surrounding text (above) | The whole revision | `excerpt` |
````

### E4.39.24 §19 upms_search

Was:

````text
| `upms_search` | `search` (core: `search`) | §10 |
````

Now:

````text
| `upms_search` | `search` (core: `search`) | §10. Its description asks the agent to put exact restrictions in `filters`, key terms in the other pilot language and exact identifiers in `alternatives`, and a plain statement of what it seeks in `semantic_text` |
````

### E4.39.25 §22 embeddings and ordering

Was:

````text
| Embeddings | `multilingual-e5-small`, run locally with ONNX Runtime, exact flat index | §9.2 |
````

Now:

````text
| Embeddings | `multilingual-e5-small`, run locally with ONNX Runtime, `float32`, its `query: ` and `passage: ` prefixes, exact flat index | §9.2, §9.7 |
| Ordering | Version 1, the D2 §6 baseline | §10.3 step 6 |
````

### E4.39.26 §23 simplifications

Was:

````text
no result cache; a deterministic compiler. Each removes
````

Now:

````text
no result cache; a deterministic compiler; one ordering version, with rank fusion and reranking left to the retrieval bench. Each removes
````

### E4.39.27 §24 readings R-15 to R-18

Was:

````text
background refresh is removed and expired segments are decrypted on demand only (§9.6), with the latency cost reported |
````

Now:

````text
background refresh is removed and expired segments are decrypted on demand only (§9.6), with the latency cost reported |
| R-15 | Retrieval chunks are a unit of the similarity route only; the span stays R2's index unit for exact routes, checks and citations, and a proposal cites the spans its chunk covers | D2 §4.2 already separates positions over a span from "chunks used for embeddings"; R2 says citations refer to spans | A D3 statement that spans themselves must follow the text's structure |
| R-16 | `semantic_text` and `alternatives` are the asker's own expansions, not resolution by UPMS: they are recorded and shown in the plan and compiled like `query_text`, so the R3 early subset's deterministic resolution still holds | R3 and design note R3 §5.5 item 3 ask the compiler to over-generate discovery routes; in tool-mediated mode the asker is an agent that can write them at no model cost to UPMS | If the reviewer finds an asker-written expansion to be a resolution R3 reserves for Slice 2 |
| R-17 | An exact item that a similarity hit also reaches carries both route matches and stays in `exact`; an exact item never also appears as a proposal | R4: an item matched by any exact route is in the exact group | — |
| R-18 | The header embedded with a chunk is processing input, listed in the embedding job's manifest, and is never returned as memory text | Core §8.4's manifest records every input; the header comes from protected fields of the same revision | — |
````

### E4.39.28 §25 reopen triggers

Was:

````text
misses the §14.2 latency targets at the corpus envelope; or any reading
````

Now:

````text
misses the §14.2 latency targets at the corpus envelope; the retrieval bench (evidence specification §6.10) selects a chunker, embedding version, ordering version or reranker other than this text's, which needs a revision of this text and, for a new model, of the profile; or any reading
````

### E4.39.29 Appendix A

Was:

````text
- **Realized results:** none produced, run or reviewed. **Variants:** none evaluated. Every value marked initial default is the author's proposal.
````

Now:

````text
- **Read directly for revision 0.39:** D2 1.11 §§4–8, 11, 13; R2 to R4 and R17; the checking annex §9.8; design note R3 §§3, 5.5, 10; core 6.26 §§9.8, 10.2, 14.3; probe P-7's results.
- **Realized results:** none produced, run or reviewed. **Variants:** none evaluated. Every value marked initial default is the author's proposal; revision 0.39's retrieval values (chunk target 200 and maximum 256 tokens, header 48 tokens, 8 alternatives, 5 and 10 proposals per page, page size 20) are unmeasured proposals that the retrieval bench calibrates.
````
