# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.39 → 0.40)

9 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.40 repairs the Astra review `UPMS_D4_0_39_Retrieval_Design_Astra_Review.md` (NO-PASS): SC-A39-01 (the chunker's hard boundaries), F-A39-01 (speaker identity as a ranking input), F-A39-02 (at most five proposals), F-A39-03 (the incumbent is the accepted predecessor's retrieval), F-A39-06 (the alternative length refusal) and F-A39-07 (top `k` by chunk), with the `returned` count made explicit. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_39.md` | `346b6f033b83753449e5eb8d9f849f348662d5fbf2eb6b8db04e0739e6db7dbb` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_40.md` | `db8e61558475dad297e7327c187e4064ffe9710beda70523134f7a883aa536d1` |

## Edits

### E4.40.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.39
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.40
````

### E4.40.2 Kind

Was:

````text
ordering is versioned, with the baseline as its only version until the retrieval bench shows another wins (§10.3 step 6). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_39_Change_History.md`.
````

Now:

````text
ordering is versioned, with the baseline as its only version until the retrieval bench shows another wins (§10.3 step 6). Revision 0.40 repairs the Astra review `UPMS_D4_0_39_Retrieval_Design_Astra_Review.md` (NO-PASS): the accepted predecessor's retrieval is the served configuration until the bench adopts another (§9.7 items 2 and 6, F-A39-03); chunker 2 divides text into regions at hard boundaries before packing (SC-A39-01); no person identity is embedded (F-A39-01); a page carries at most five proposals (F-A39-02); an over-long alternative is refused (F-A39-06); the top `k` is taken over chunks (F-A39-07); and `returned` counts exact items. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_40_Change_History.md`.
````

### E4.40.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_45.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_41.md` (the acceptance evidence).
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_46.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_42.md` (the acceptance evidence).
````

### E4.40.4 §2 retrieval chunk

Was:

````text
cut at structural boundaries by the chunker (§9.7); the unit of A vectors and of similarity proposals.
````

Now:

````text
cut by the chunker of its embedding version (§9.7): a fixed window under version 1, structural units under version 2; the unit of A vectors and of similarity proposals.
````

### E4.40.5 §5.2 plan row

Was:

````text
`compiler_version`, `ordering_version`, `embedding_version` |
````

Now:

````text
`compiler_version`, `retrieval_configuration`, `ordering_version`, `embedding_version` |
````

### E4.40.6 §9.2 tier A

Was:

````text
| A | Per segment: one vector per retrieval chunk (§9.7) of the chunk's original text, and one more for each chunk that an author-supplied rendering covers, of its rendered text (§9.4); from the pinned local model under the embedding version of §9.7, in an exact flat index, encrypted at rest (§9.6) | Proposals only (R2, D1 F-44) |
````

Now:

````text
| A | Per segment: the vectors of one embedding version (§9.7): under version 1, one per window of a span; under version 2, one per retrieval chunk of its original text and one more for each chunk an author-supplied rendering covers, of its rendered text (§9.4); from the pinned local model, in an exact flat index, encrypted at rest (§9.6) | Proposals only (R2, D1 F-44) |
````

### E4.40.7 §9.4 rendering vectors

Was:

````text
Where a rendering covers bytes of a retrieval chunk, the chunk's rendered text (the original with the rendering's insertions in place) is also embedded (§9.7).
````

Now:

````text
Under an embedding version with rendering vectors (version 2, §9.7), where a rendering covers bytes of a retrieval chunk, the chunk's rendered text (the original with the rendering's insertions in place) is also embedded.
````

### E4.40.8 §9.7 rewritten

Was:

````text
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

````

Now:

````text
### 9.7 Embedding versions and retrieval chunks (Contract: each embedding version is fixed here; one not specified here needs a revision)

The similarity route embeds **retrieval chunks**. E1, E2, exact matching, phrases and citations keep the span (§9.1, §9.2); only A vectors, similarity proposals and their excerpts use chunks (D2 §4.2: positions are indexed over a span's whole text, "not over chunks used for embeddings").

1. **Embedding version.** An embedding version fixes the model's identity and file hash, its tokenizer's identity and hash, the numeric form, the prefix rule, the header rule, the chunker with its parameters (target, maximum, overlap), and whether rendering vectors are made. A change to any of them is a new embedding version and a versioned rebuild under §9.3 and §9.5 (D2 §5.4); a plan uses only segments of its own version.
2. **Two versions are specified.**

   | | Version 1 (the incumbent: D4 0.38's windows) | Version 2 (D-154's design) |
   | --- | --- | --- |
   | Model, tokenizer, numeric form | `multilingual-e5-small` as pinned in §22, its tokenizer, `float32` | The same |
   | Chunker | Windows of at most 256 tokens overlapping by 32, within one span | Chunker 2 (item 3) |
   | Prefix rule | `query: ` before stored text and queries alike, as probe P-7 ran the model (§24 reading R-19) | `passage: ` before stored text, `query: ` before queries |
   | Header | None | Item 4 |
   | Rendering vectors | None | Yes (§9.4) |

3. **Chunker 2.** Deterministic code over one event revision's original text, or one record field, in two steps:
   - **Regions.** The text is first divided into nonoverlapping regions at hard boundaries, which no chunk crosses: the revision or field boundary; every Markdown heading line, which begins a region holding that heading line and the text up to the next heading line of any level; and every fenced code block, which is a region of its own. Text before the first heading line is a region.
   - **Units inside a region**, from the largest: blocks (a table, a list item, a paragraph ended by a blank line); sentences inside a paragraph or list item (UAX #29 sentence boundaries, and for Chinese also after `。`, `！`, `？` and `；`); lines inside a code block, a table, or text with no sentence boundary.
   - **Packing.** Within one region, adjacent units are packed in order into chunks up to a target of 200 tokens (**initial default**), never more than 256 (**initial default**), counted with the version's tokenizer. A region that fits the maximum is one chunk. A unit wholly inside one region that fits the maximum is never split; a larger unit is split into its next smaller units; a single sentence or line above the maximum is cut into 256-token windows overlapping by 32 tokens, the only overlap.
   - **Coverage.** The chunks of a revision cover every byte of its text and, outside the last-resort windows, are disjoint; whitespace between units belongs to the preceding chunk. A revision not yet embedded is reported in `processing.unprocessed` (§10.5).
   - **Determinism.** The same text and embedding version give the same chunks.
4. **Sections and the header.** A **section** is a heading line with the text up to the next heading line of the same or a higher level; a chunk's **heading path** is the chain of headings whose sections contain it. Sections are computed from the text under every version, are used by the header and by `expand` (§10.8), and are never used for packing. Under version 2 a chunk's vector is computed from `passage: `, a header, a line break and the chunk text. The **header** gives the record's channel and the chunk's heading path, read for the embedding job from the revision's protected fields and listed in its input manifest (core §8.4; §24 reading R-18), at most 48 tokens (**initial default**), the heading path shortened from its root. **No identity of a record's author, speaker or addressees is added to embedded text**: only the original or rendered text, the channel and the heading path are embedded, since authorship is never a ranking input (D1 F-39; core §9.13). The header adds no posting or position to E1 and is never returned as memory text.
5. **Records.** Each A segment stores, per vector, `(revision_id, chunk_no, byte_start, byte_end, spans[], region_no, vector_kind, embedding_version)`, with `vector_kind` `original` or `rendering`: numbers and identifiers only (§9.6). Heading text is not stored in the serving plane.
6. **Served configuration.** A **retrieval configuration** names an embedding version, an ordering version (§10.3 step 6) and whether `upms_search`'s description carries the query-form guidance (§19). Configuration 1 (version 1, ordering version 1, no guidance) is the accepted predecessor's retrieval and serves until the retrieval bench adopts another configuration under D-155 (evidence specification §6.10) and the owner ratifies that adoption record. Configuration 2 is version 2, ordering version 1 and the guidance; the bench may adopt it, configuration 1 with ordering version 2, or another combination of the versions specified here. Any other configuration needs a revision of this text. The indexer builds the served embedding version and, for the bench, any version under evaluation.
7. **Later structure.** A structure extracted by a model (Slice 2 or 3) may later supply chunk boundaries or further vectors mapped to byte ranges of the original text. That is a new embedding version, which needs a revision of this text and a win in the retrieval bench (D-155).

````

### E4.40.9 §10.1 alternatives length

Was:

````text
more are refused with `plan_invalid{reason: too_many_alternatives}`.
````

Now:

````text
more are refused with `plan_invalid{reason: too_many_alternatives}`, and a longer one with `plan_invalid{reason: alternative_too_long}`.
````

### E4.40.10 §10.2 plan record

Was:

````text
The plan is recorded (§5.2 `plan`), with its `ordering_version` and embedding version, and referenced
````

Now:

````text
The plan is recorded (§5.2 `plan`), with its retrieval configuration, `ordering_version` and embedding version (§9.7 item 6), and referenced
````

### E4.40.11 §10.3 step 4 top k by chunk

Was:

````text
compare the query vector with the vectors of eligible spans' chunks in published A segments and the delta; a chunk's original and rendering vectors make one hit, with the better score; return the top `k` chunks.
````

Now:

````text
compare the query vector with every vector of eligible spans' chunks in the published A segments of the plan's embedding version and in the delta; score each chunk by the best of its vectors (original or rendering); return the `k` chunks with the highest scores, ties broken by `(revision_id, chunk_no)`. Vectors are never ranked before they are grouped by chunk.
````

### E4.40.12 §10.3 step 6 ordering versions

Was:

````text
6. **Ordering** within a group, by the plan's `ordering_version`. Version 1, the only one this slice serves, is the D2 §6 baseline (core §10.2: time and task scope, explicit priority, freshness and open obligations, then lexical rank by BM25 over segment statistics for exact routes and similarity rank for proposals). Reciprocal rank fusion over the route groups (lexical, structural, similarity) and a local reranker of a group's leading candidates are candidates the retrieval bench measures (evidence specification §6.10); one becomes a new ordering version only by a revision of this text after it beats version 1 on development data and then on held-out data (D2 §6 item 2; D-155), and a reranker also needs its processor bound by the profile.
````

Now:

````text
6. **Ordering** within a group, by the plan's `ordering_version`. **Version 1**, served by configuration 1, is the D2 §6 baseline (core §10.2: time and task scope, explicit priority, freshness and open obligations, then lexical rank by BM25 over segment statistics for exact routes and similarity rank for proposals). **Version 2** orders by reciprocal rank fusion over the route groups (lexical, structural, similarity), `key(x) = Σ_g 1 / (60 + rank_g(x))`, ties broken by version 1's order (D2 §6 item 2); it serves only if the retrieval bench adopts it (§9.7 item 6; D-155). A local reranker of a group's leading candidates is measured by the bench but becomes an ordering version only by a revision of this text and of the profile, which must bind its processor.
````

### E4.40.13 §10.3 step 8 pages

Was:

````text
Up to 5 of its places go to similarity proposals when there are any, and the rest to exact items in order; places proposals do not fill go to exact items, and places exact items do not fill go to further proposals, up to 10 per page. A continuation pages both groups.
````

Now:

````text
At most 5 of its places go to similarity proposals (D-154's ceiling), the rest to exact items in order; places proposals do not fill go to exact items. Places exact items do not fill stay empty, and further proposals come on continuation pages. A continuation pages both groups. `returned` in the execution coverage counts the exact items on the page; the proposals shown are the entries of `groups.similarity_only`.
````

### E4.40.14 §16 page limit

Was:

````text
After complete execution the total is **exact**, `returned = 30`, and coverage records `page_limit`
````

Now:

````text
After complete execution the total is **exact**, `returned` is the number of exact items on the page (30 less the proposals shown, §10.3 step 8), and coverage records `page_limit`
````

### E4.40.15 §19 upms_search guidance

Was:

````text
| `upms_search` | `search` (core: `search`) | §10. Its description asks the agent
````

Now:

````text
| `upms_search` | `search` (core: `search`) | §10. Under a retrieval configuration with the query-form guidance (§9.7 item 6), its description asks the agent
````

### E4.40.16 §22 embeddings and ordering

Was:

````text
| Embeddings | `multilingual-e5-small`, run locally with ONNX Runtime, `float32`, its `query: ` and `passage: ` prefixes, exact flat index | §9.2, §9.7 |
| Ordering | Version 1, the D2 §6 baseline | §10.3 step 6 |
````

Now:

````text
| Embeddings | `multilingual-e5-small`, run locally with ONNX Runtime, `float32`, exact flat index; embedding versions 1 and 2, version 1 served first | §9.2, §9.7 |
| Ordering | Versions 1 (the D2 §6 baseline, served first) and 2 (reciprocal rank fusion) | §10.3 step 6 |
````

### E4.40.17 §23 simplifications

Was:

````text
one ordering version, with rank fusion and reranking left to the retrieval bench.
````

Now:

````text
the accepted predecessor's retrieval served until the retrieval bench adopts another configuration.
````

### E4.40.18 §24 R-18 and R-19

Was:

````text
| R-18 | The header embedded with a chunk is processing input, listed in the embedding job's manifest, and is never returned as memory text | Core §8.4's manifest records every input; the header comes from protected fields of the same revision | — |
````

Now:

````text
| R-18 | The header embedded with a chunk (channel and heading path, no person identity) is processing input, listed in the embedding job's manifest; it adds no E1 posting and is never returned as memory text | Core §8.4's manifest records every input; D1 F-39 and core §9.13 keep authorship out of ranking, so no person identity is embedded | — |
| R-19 | Embedding version 1 reproduces D4 0.38's embeddings as probe P-7 ran the model, with `query: ` before stored text too; it is the incumbent D-155 compares with, not a recommendation | D-155 requires the accepted predecessor's retrieval as the incumbent (Astra F-A39-03); D4 0.38 fixed no prefix rule, and P-7 is the only record of how the model was run | A record showing D4 0.38's implementation used another prefix rule |
````

### E4.40.19 §25 reopen

Was:

````text
selects a chunker, embedding version, ordering version or reranker other than this text's, which needs
````

Now:

````text
selects a retrieval configuration this text does not specify (another chunker, model, numeric form, header or ordering, or a reranker), which needs
````

### E4.40.20 Appendix A values

Was:

````text
8 alternatives, 5 and 10 proposals per page, page size 20)
````

Now:

````text
8 alternatives, 5 proposals per page, page size 20)
````
