# UPMS Retrieval Bench Plan, Candidate 1.0

**Kind:** Evidence design proposal: the calibration procedure that chooses Slice 1a-core's retrieval variants by measured performance (D2 1.11 §§5.3, 6, 9.1, 9.3, 10.6; D-155). It is bound into the evidence specification as its §6.10.
**Date:** 9 November 2026
**Status:** PROPOSED. Not accepted, not ratified. Nothing here has been run; it contains no result.
**Author / asserter:** Claude (AI, Opus 5.5), in a Claude Code session, after the owner's answer "Yes, draft them" (9 November 2026), recorded as D-154. No subagents were used.
**Governing method:** SSDP 7.2.1; no task or workplan assigns a `protocol_version`.
**Parents (accepted-current):** D2 1.11 §§5, 6, 9, 10; D1 1.20 as D2 cites it; owner decisions D-121, D-122, D-154 and D-155.
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_39.md` ("D4 §n"), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_41.md` ("evidence §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_45.md`.

---

## 1. Purpose and limits

D4 0.39 fixes the retrieval contracts and leaves several choices to measurement: the chunking, the embedding model and its numeric form, the query forms, the ordering and the number of proposals per page. This plan says how those choices are made. **Performance decides** (D-155): a variant replaces the current one only if it wins on development data and then on held-out data, by a margin fixed before the held-out run, within the latency targets.

The bench does **not**:
- accept anything: the contract cases of evidence §4 decide conformance, and the comparative evaluation and rate qualification of evidence §§6.1 and 6.2 decide the gate;
- change a contract: a winner other than D4 0.39's default needs a revision of D4 (and, for a new model, of the profile) with its own review;
- adopt a weighted score sum without a D2 revision, since D2 §6 names only reciprocal rank fusion as a candidate.

## 2. Variants

| Factor | Levels | D4 0.39 default |
| --- | --- | --- |
| **C** Chunking | C0: fixed windows of 256 tokens with 32 overlap (D4 0.38). C1: chunker version 1 without a header. C2: chunker version 1 with the header (D4 §9.7) | C2 |
| **E** Embedding model | E0: `multilingual-e5-small` with its prefixes. E0x: the same model with `query: ` on stored text too, as D4 0.38's probe used it (a check that the prefix rule matters). E1: one stronger small multilingual model, named at freeze after a licence check (shortlist: `bge-m3`, `Qwen3-Embedding-0.6B`) | E0 |
| **N** Numeric form | `float32`; `int8` with the same exact search | `float32` |
| **V** Rendering vectors | with; without | with |
| **Q** Query forms | Q0: `query_text` only. Q1: with `alternatives`. Q2: with `semantic_text`. Q3: with both. In Q1 to Q3 the forms are written by the bound agent from the `upms_search` description (D4 §19), never by the generator | Q3 when the agent writes them |
| **O** Ordering | O1: the baseline (version 1). O2: reciprocal rank fusion over route groups, `k0 = 60`. O3: a weighted sum of normalized BM25 and similarity scores, one weight tuned on development data. O4: O1 followed by one local multilingual cross-encoder over a group's leading 30 candidates, named at freeze after a licence check (shortlist: `bge-reranker-v2-m3`), measured both for every class and for `explanation` and `decision_basis` only | O1 |
| **P** Proposals per page | 0; 5; 10 reserved places (D4 §10.3 step 8) | 5 |

**Staging**, so that the number of variants stays small and each choice rests on its own data:
1. **C × E** with N `float32`, V with, Q0, O1, P 5: seven variants (C0, C1, C2 with E0; C2 with E0x; C0, C1, C2 with E1).
2. **Q** on the stage-1 winner: four variants.
3. **O** on the stage-2 winner: five variants (O4 counted twice for its two scopes).
4. **N, V and P** on the stage-3 winner: four variants (`int8`; without rendering vectors; P 0; P 10).

Every stage chooses on development data only. Twenty variants are planned; every variant actually run, including reruns after a fix, is counted in the run record (§6).

## 3. Data

- **Planted-fact episodes** from evidence §6.3's generator, in English, Chinese and mixed text, with the generator extended to write structured content: notes with headings, lists and tables, code blocks, tool output and logs, in at least 40% of events. To keep the generator from favouring structure-aware chunking, each planted fact is placed at a uniformly random position relative to the structure, and the share of facts that cross a unit boundary is reported.
- **Real sessions**, if the owner permits: the UPMS development sessions themselves (English), and a Chinese source the owner names. Without permission, the bench reports planted-fact results only and says so as a claim limit.
- **Queries.** For each episode, the questions of evidence §6.6 plus paraphrase queries that share no content word with their answer (to exercise the similarity route) and identifier queries (to exercise exact routes); at least 30% of queries in Chinese or mixed text.
- **Relevance.** Every span of each bounded episode (at most 2,000 spans) is judged relevant or not per query by two adjudicators, as evidence §6.8 states; a chunk is relevant if it covers a relevant span.
- **Splits.** Episodes are split by generator seed into development and held-out sets; proposed sizes 300 development and 300 held-out queries (to be set at freeze). Held-out queries are used only in §5's confirmation.

## 4. Measures

| Measure | Definition | Role |
| --- | --- | --- |
| **First-page recall** `R1` | The share of a query's relevant spans that an item on its first page cites, with the page released under D4 §10.10's bounds for the `recall` class, exact items and proposals together | **Primary** |
| Candidate recall `R_pass` | D2 §9.3's passage recall of the exact group alone, and with proposals, before pagination | Secondary |
| nDCG@10 per group | Graded by the relevance judgments, in display order | Secondary |
| Proposal precision | The share of shown proposals that are relevant | Secondary; guards the P factor |
| Latency | p50 and p95 per component (D2 §12: engine, embedding of the query, reranking), warm and cold | Constraint |
| Cost | CPU-seconds per query; indexing throughput (spans per second); A footprint; time to re-embed the pilot corpus | Reported; enters the tie rule |

Each measure is reported per language and per query kind (paraphrase, identifier, planted-fact question) with denominators and versions (D2 §2).

## 5. Decisions

1. **Within a stage**, on development data: a variant is preferred to the stage's current choice only if its mean `R1` is higher by at least the margin `δ` (proposed 2 percentage points), no language's `R1` falls by more than 3 points, and its p95 latency meets core §14.2's 500 ms warm for the classes it serves (2 s for a variant restricted to `explanation` and `decision_basis`). Otherwise the current choice stays. Where variants are within `δ` of each other, the cheaper one wins.
2. **Freeze.** Before the held-out run, one record names the chosen configuration, `δ`, the language limit, the latency limits, the model and data identities, the seeds and the variant counts (D2 §10.6; evidence §6.5's discipline).
3. **Held-out confirmation.** The chosen configuration is compared with D4 0.39's default configuration and with D4 0.38's (C0, E0x, O1, no proposals cap) on the held-out queries: paired difference in `R1` with a 95% bias-corrected and accelerated bootstrap interval over queries (10,000 resamples, fixed seed). The chosen configuration is adopted only if the interval's lower end exceeds `δ` against the default; otherwise the default stays. An ablation removes each component that differs from the default, one at a time, on the same held-out queries; a component whose removal does not lower `R1` by at least `δ` is dropped as unproven. The ablation reuses the held-out queries, and the record says so.
4. **Values.** `δ`, the language limit and the latency limits are the author's proposals; the owner sets them before the freeze (D-122).

## 6. Records

Every run records: the build and model hashes; the chunker, embedding, analyzer and ordering versions; the configuration; the data seeds and split; the hardware and thread counts; each variant tried with its stage and data; any fix made after seeing results; and any reuse of held-out data (D2 §9.1, §10.6). Results that fail the decision rule are reported, not discarded.

## 7. Processing and permissions

- The bench runs the production chunker, analyzer, compiler and embedding job on an offline corpus, on the pilot host, with no external processor.
- Candidate models that the profile does not bind (E1, the reranker) run only inside the bench process. Running them on real sessions is processing that no profile binds, so it needs the owner's explicit permission. On planted-fact data it needs none.
- Real-session data stays on the pilot host. Results are reported as counts, rates and versions, without memory text.

## 8. Outputs

A bench report with every measure and decision; proposals for D4 and profile revisions for adopted variants; and, for the owner, the values the decisions used.

## 9. Owner questions

1. May the bench use the UPMS development sessions as real-session data, locally, and run candidate models on them?
2. Which source of real Chinese text should the bench use, if any?
3. Do you accept the proposed margin of 2 points, the language limit of 3 points and core §14.2's latency targets for the decisions, or set others?

## Appendix A. Independence and coverage

- **Family:** written by Claude (AI, Opus 5.5), the author of D4 0.39 and its parents. A reviewer outside the Claude family is required before acceptance.
- **Read directly:** D2 1.11 §§2, 4–12; evidence 1.40 §§6.1–6.8; D4 0.39 §§9, 10, 19; probe P-7's results.
- **External facts used:** that e5 models are trained with `query: ` and `passage: ` prefixes; the shortlisted models' names. Neither is used as a measured property of UPMS; the licences are checked at freeze.
- **Realized results:** none. **Variants:** none evaluated; §2 plans twenty.
