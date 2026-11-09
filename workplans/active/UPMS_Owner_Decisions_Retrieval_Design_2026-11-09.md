# UPMS Owner Decisions on the Retrieval Design, 9 November 2026

9 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · owner decision record

The owner asked where embeddings and vector search fit in the design, and whether retrieval could be made more accurate and efficient without machinery that brings no noticeable improvement. They then suggested hybrid lexical and semantic search, with the query "translated" into an embedding-facing form and a machine-executable form, and structure-aware chunking mapped to the original text. They asked for the author's own design: "The verdict is performance, not extra fancy machinery if not needed." The author answered in the Claude Code session that is implementing Slice 1a-core. Asked "Should I draft D4 0.39, evidence 1.41 and the retrieval test plan from this design?", the owner answered **"Yes, draft them"**.

This record does not ratify any text. It sets the direction of a D4 revision, its evidence and a test plan. Those need independent review and the owner's ratification before they become accepted-current; until then D4 0.38 with evidence 1.40 governs.

## Decisions

| ID | Decision | Basis |
| --- | --- | --- |
| **D-154** | **The retrieval design of 9 November 2026 is drafted as D4 0.39, evidence 1.41 and a retrieval bench plan.** In Slice 1a-core: <ul><li>the calling agent may give its query in two forms, `alternatives` for the exact routes (such as terms in the other pilot language) and `semantic_text` for the similarity route, both recorded and shown in the plan;</li><li>the similarity route searches **structure-aware retrieval chunks** cut by deterministic rules (sections, code blocks, lists, tables, paragraphs, sentences) and mapped to the original text by byte ranges, embedded with the model's query and passage prefixes and a short context header; spans stay the unit of exact routes and citations;</li><li>author-supplied renderings are embedded too;</li><li>a page carries exact items first and at most five similarity proposals;</li><li>`expand` returns a chunk's enclosing section when it fits;</li><li>ordering is versioned, and version 1 stays the ratified baseline.</li></ul> Measured before any is adopted: rank fusion, a weighted score sum, a local reranker, a stronger embedding model, quantized vectors, and the chunking variants. Deferred until a measurement calls for them: a vector database or approximate index, learned sparse or multi-vector retrieval, per-scope adapters, chunking by embedding similarity, a model inside UPMS's query path, and graph retrieval. | The author's brief and design in the session. Exact and similarity results stay in separate groups and similarity never excludes an exact match (D1 F-43, F-44; D-118). The calling agent is an LLM, so it can write both query forms at no model cost to UPMS. |
| **D-155** | **Performance decides.** A retrieval component or parameter is adopted only if it beats the current version on development data and then on held-out data, by a margin fixed before the held-out run, within the latency and resource targets; the number of variants tried is recorded (D2 §5.3, §6 item 2, §9.1). A component that does not win is not built into the product. | The owner's instruction of 9 November 2026: "The verdict is performance, not extra fancy machinery if not needed." |

## Unchanged

- D1 1.20, D2 1.11, core 6.26 with its annexes, and D4 0.38 with evidence 1.40 remain accepted-current.
- Owner decisions D-1 to D-153 are unchanged.
- Gate 0 is not passed.
