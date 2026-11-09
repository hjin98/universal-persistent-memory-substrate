# UPMS Retrieval Bench Plan, Change History (Candidate 1.0 → 1.1)

9 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.1 repairs the Astra review `UPMS_D4_0_39_Retrieval_Design_Astra_Review.md` (NO-PASS): F-A39-03 (the incumbent), F-A39-04 (development-only selection and one held-out confirmation), F-A39-05 (the primary measure's population and the resampling unit), with F-A39-01 and F-A39-02 carried into the variants. Most sections changed, so each changed block is quoted whole. Applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_0.md` | `4b3ba3e8576e9874e3f6200aaffc0a598a5c816ad1807536b85efaf4f2d3ffad` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_1.md` | `3e6f915f9671d727b42128362741888e2e1d56d293e42056e661bf244fe5fe4f` |

## Edits

### EB1.1.1 header

Was:

````text
# UPMS Retrieval Bench Plan, Candidate 1.0

**Kind:** Evidence design proposal: the calibration procedure that chooses Slice 1a-core's retrieval variants by measured performance (D2 1.11 §§5.3, 6, 9.1, 9.3, 10.6; D-155). It is bound into the evidence specification as its §6.10.
**Date:** 9 November 2026
**Status:** PROPOSED. Not accepted, not ratified. Nothing here has been run; it contains no result.
**Author / asserter:** Claude (AI, Opus 5.5), in a Claude Code session, after the owner's answer "Yes, draft them" (9 November 2026), recorded as D-154. No subagents were used.
**Governing method:** SSDP 7.2.1; no task or workplan assigns a `protocol_version`.
**Parents (accepted-current):** D2 1.11 §§5, 6, 9, 10; D1 1.20 as D2 cites it; owner decisions D-121, D-122, D-154 and D-155.
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_39.md` ("D4 §n"), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_41.md` ("evidence §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_45.md`.

---
````

Now:

````text
# UPMS Retrieval Bench Plan, Candidate 1.1

**Kind:** Evidence design proposal: the calibration procedure that chooses Slice 1a-core's retrieval configuration by measured performance (D2 1.11 §§5.3, 6, 9.1, 9.3, 10.6; D-155). It is bound into the evidence specification as its §6.10. Revision 1.1 repairs the Astra review `UPMS_D4_0_39_Retrieval_Design_Astra_Review.md` (NO-PASS): the incumbent is the accepted predecessor's retrieval (F-A39-03); selection and component removal use development data only, and held-out data confirms one frozen configuration (F-A39-04); the primary measure's population and the resampling unit are defined (F-A39-05); proposals per page stay within D-154's ceiling (F-A39-02); and the header carries no person identity (F-A39-01). Change map: `UPMS_Retrieval_Bench_Plan_Candidate_1_1_Change_History.md`.
**Date:** 9 November 2026
**Status:** PROPOSED. Not accepted, not ratified. Nothing here has been run; it contains no result.
**Author / asserter:** Claude (AI, Opus 5.5), in a Claude Code session, after the owner's answer "Yes, draft them" (9 November 2026), recorded as D-154; revision 1.1 under the owner's delegation of the revise-and-review cycle (D-147). No subagents were used.
**Governing method:** SSDP 7.2.1; no task or workplan assigns a `protocol_version`.
**Parents (accepted-current):** D2 1.11 §§5, 6, 9, 10; D1 1.20 as D2 cites it, F-39 among it; owner decisions D-121, D-122, D-154 and D-155.
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_40.md` ("D4 §n"), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_42.md` ("evidence §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_46.md`.

---
````

### EB1.1.2 1. Purpose and limits

Was:

````text
## 1. Purpose and limits

D4 0.39 fixes the retrieval contracts and leaves several choices to measurement: the chunking, the embedding model and its numeric form, the query forms, the ordering and the number of proposals per page. This plan says how those choices are made. **Performance decides** (D-155): a variant replaces the current one only if it wins on development data and then on held-out data, by a margin fixed before the held-out run, within the latency targets.

The bench does **not**:
- accept anything: the contract cases of evidence §4 decide conformance, and the comparative evaluation and rate qualification of evidence §§6.1 and 6.2 decide the gate;
- change a contract: a winner other than D4 0.39's default needs a revision of D4 (and, for a new model, of the profile) with its own review;
- adopt a weighted score sum without a D2 revision, since D2 §6 names only reciprocal rank fusion as a candidate.
````

Now:

````text
## 1. Purpose and limits

D4 0.40 specifies two embedding versions, two ordering versions and the query-form guidance, and serves **configuration 1**, the accepted predecessor's retrieval, until this bench adopts another (D4 §9.7 item 6). This plan says how a configuration is adopted. **Performance decides** (D-155): every new component, D4's configuration 2 included, is a **challenger**. A challenger replaces the incumbent only if it is selected on development data and then confirmed on fresh held-out data, by a margin fixed before the held-out run, within the latency targets. A failed or inconclusive confirmation keeps the incumbent.

The bench holds fixed, for every configuration, D4 0.40's page rule (at most five proposals, §10.3 step 8), `expand` (§10.8) and the response contract (§10.5). It compares retrieval configurations only.

The bench does **not**:
- accept anything: the contract cases of evidence §4 decide conformance, and the comparative evaluation and rate qualification of evidence §§6.1 and 6.2 decide the gate; their lineage is separate from this bench's;
- adopt a configuration D4 does not specify: that needs a revision of D4 (and, for a new model or a reranker, of the profile) with its own review;
- adopt a weighted score sum without a D2 revision, since D2 §6 names only reciprocal rank fusion as a candidate.
````

### EB1.1.3 2. Variants

Was:

````text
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
````

Now:

````text
## 2. Variants

| Factor | Levels | Incumbent (configuration 1) |
| --- | --- | --- |
| **C** Chunking | C0: version 1's windows (256 tokens, 32 overlap, within a span). C1: chunker 2 without a header. C2: chunker 2 with the header of D4 §9.7 item 4 (channel and heading path; no person identity) | C0 |
| **E** Embedding model and prefixes | E0x: `multilingual-e5-small` with `query: ` before stored text too (version 1). E0: the same model with `passage: ` before stored text. E1: one stronger small multilingual model, named at freeze after a licence check (shortlist: `bge-m3`, `Qwen3-Embedding-0.6B`) | E0x |
| **N** Numeric form | `float32`; `int8` with the same exact search | `float32` |
| **V** Rendering vectors | without; with | without |
| **Q** Query-form guidance | Q0: no guidance. Q1: the guidance of D4 §19, with the bound agent writing `alternatives` and `semantic_text` itself, never the generator | Q0 |
| **O** Ordering | O1: the baseline (ordering version 1). O2: reciprocal rank fusion (ordering version 2). O3: a weighted sum of normalized BM25 and similarity scores, one weight tuned on development data. O4: O1 followed by one local multilingual cross-encoder over a group's leading 30 candidates, named at freeze after a licence check (shortlist: `bge-reranker-v2-m3`), measured both for every class and for `explanation` and `decision_basis` only | O1 |
| **P** Proposals per page | 3; 5 (D-154's ceiling) | 5 |

O3, O4, E1 and `int8` are not specified in D4 0.40: if one is selected, its adoption needs the revisions §1 names first, and the bench reports it as a candidate, not an adoption.

**Staging on development data**, so that the number of variants stays small:
1. **C × E** with N `float32`, V without, Q0, O1, P 5: six variants (C0 with E0x, the incumbent; C0, C1 and C2 with E0; C0 and C2 with E1).
2. **V and N** on the stage-1 choice: three variants.
3. **Q** on the stage-2 choice: two variants.
4. **O** on the stage-3 choice: five variants (O4 counted twice for its two scopes).
5. **P** on the stage-4 choice: two variants.
6. **Removal**: for each component of the stage-5 choice that differs from the incumbent, the choice without it, one at a time.

Every stage and the removal step use development data only. Eighteen variants are planned before removal; every variant actually run, including reruns after a fix, is counted in the run record (§6).
````

### EB1.1.4 3. Data

Was:

````text
## 3. Data

- **Planted-fact episodes** from evidence §6.3's generator, in English, Chinese and mixed text, with the generator extended to write structured content: notes with headings, lists and tables, code blocks, tool output and logs, in at least 40% of events. To keep the generator from favouring structure-aware chunking, each planted fact is placed at a uniformly random position relative to the structure, and the share of facts that cross a unit boundary is reported.
- **Real sessions**, if the owner permits: the UPMS development sessions themselves (English), and a Chinese source the owner names. Without permission, the bench reports planted-fact results only and says so as a claim limit.
- **Queries.** For each episode, the questions of evidence §6.6 plus paraphrase queries that share no content word with their answer (to exercise the similarity route) and identifier queries (to exercise exact routes); at least 30% of queries in Chinese or mixed text.
- **Relevance.** Every span of each bounded episode (at most 2,000 spans) is judged relevant or not per query by two adjudicators, as evidence §6.8 states; a chunk is relevant if it covers a relevant span.
- **Splits.** Episodes are split by generator seed into development and held-out sets; proposed sizes 300 development and 300 held-out queries (to be set at freeze). Held-out queries are used only in §5's confirmation.
````

Now:

````text
## 3. Data

- **Planted-fact episodes** from evidence §6.3's generator, in English, Chinese and mixed text, with the generator extended to write structured content: notes with headings, lists and tables, code blocks, tool output and logs, in at least 40% of events. To keep the generator from favouring structure-aware chunking, each planted fact is placed at a uniformly random position relative to the structure, and the share of facts that cross a unit boundary is reported.
- **Real sessions**, if the owner permits: the UPMS development sessions themselves (English), and a Chinese source the owner names. Without permission, the bench reports planted-fact results only and says so as a claim limit.
- **Queries.** For each episode, the questions of evidence §6.6 plus paraphrase queries that share no content word with their answer (to exercise the similarity route) and identifier queries (to exercise exact routes); at least 30% of queries in Chinese or mixed text.
- **Relevance.** Every span of each bounded episode (at most 2,000 spans) is judged relevant or not per query by two adjudicators, as evidence §6.8 states; a chunk is relevant if it covers a relevant span.
- **Independent units.** The unit of independence is the **episode** for planted-fact data and the **source session** for real data. Splits are made by unit, never by query, so that no unit contributes to both development and held-out data.
- **Splits.** Development data for every stage of §2; one held-out set, fresh for each confirmation (§5), of at least 60 independent units with at least one relevant span per unit (proposed; the owner may set more). A held-out set used in one confirmation is never used to select or confirm another configuration.
````

### EB1.1.5 4. Measures

Was:

````text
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
````

Now:

````text
## 4. Measures

| Measure | Definition | Role |
| --- | --- | --- |
| **First-page recall** `R1` | For a query with at least one relevant span: the share of its relevant spans that an item on its first page cites, with the page released under D4 §10.10's bounds for the `recall` class, exact items and proposals together. A unit's `R1` is the mean over its queries that have a relevant span | **Primary**; its population is the queries with at least one relevant span |
| Absence behaviour | For a query with no relevant span: whether the exact group is empty, and how many proposals the first page shows | Reported separately, never averaged into `R1`; a challenger that raises the false exact-match rate on these queries is reported with its count |
| Candidate recall `R_pass` | D2 §9.3's passage recall of the exact group alone, and with proposals, before pagination | Secondary |
| nDCG@10 per group | Graded by the relevance judgments, in display order | Secondary |
| Proposal precision | The share of shown proposals that are relevant | Secondary |
| Latency | p50 and p95 per component (D2 §12: engine, embedding of the query, reranking), warm and cold | Constraint |
| Cost | CPU-seconds per query; indexing throughput (spans per second); A footprint; time to re-embed the pilot corpus | Reported; enters the tie rule |

Each measure is reported per language and per query kind (paraphrase, identifier, planted-fact question) with denominators and versions (D2 §2).
````

### EB1.1.6 5. Decisions

Was:

````text
## 5. Decisions

1. **Within a stage**, on development data: a variant is preferred to the stage's current choice only if its mean `R1` is higher by at least the margin `δ` (proposed 2 percentage points), no language's `R1` falls by more than 3 points, and its p95 latency meets core §14.2's 500 ms warm for the classes it serves (2 s for a variant restricted to `explanation` and `decision_basis`). Otherwise the current choice stays. Where variants are within `δ` of each other, the cheaper one wins.
2. **Freeze.** Before the held-out run, one record names the chosen configuration, `δ`, the language limit, the latency limits, the model and data identities, the seeds and the variant counts (D2 §10.6; evidence §6.5's discipline).
3. **Held-out confirmation.** The chosen configuration is compared with D4 0.39's default configuration and with D4 0.38's (C0, E0x, O1, no proposals cap) on the held-out queries: paired difference in `R1` with a 95% bias-corrected and accelerated bootstrap interval over queries (10,000 resamples, fixed seed). The chosen configuration is adopted only if the interval's lower end exceeds `δ` against the default; otherwise the default stays. An ablation removes each component that differs from the default, one at a time, on the same held-out queries; a component whose removal does not lower `R1` by at least `δ` is dropped as unproven. The ablation reuses the held-out queries, and the record says so.
4. **Values.** `δ`, the language limit and the latency limits are the author's proposals; the owner sets them before the freeze (D-122).
````

Now:

````text
## 5. Decisions

1. **Within a stage**, on development data: a variant is preferred to the stage's current choice only if its mean unit `R1` is higher by at least the margin `δ` (proposed 2 percentage points), no language's `R1` falls by more than 3 points, and its p95 latency meets core §14.2's 500 ms warm for the classes it serves (2 s for a variant restricted to `explanation` and `decision_basis`). Otherwise the current choice stays. Where variants are within `δ` of each other, the cheaper one wins. In the removal step, a component whose removal lowers development `R1` by less than `δ` is removed.
2. **Freeze.** Before the held-out run, one record names the complete challenger configuration and the complete incumbent configuration (every factor's level, every model, tokenizer and data identity), `δ`, the language limit, the latency limits, the seeds and the variant counts (D2 §10.6; evidence §6.5's discipline).
3. **Held-out confirmation**, once, on a fresh held-out set: the frozen challenger against the incumbent. The statistic is the paired difference of unit `R1`, challenger minus incumbent, averaged over units, with a 95% bias-corrected and accelerated bootstrap interval that resamples **units**, each with all of its queries (10,000 resamples, fixed seed). The challenger is adopted only if the interval's lower end exceeds `δ`, no language's upper bound of incumbent minus challenger exceeds 3 points, and the latency limits hold. The result is **inconclusive**, and the incumbent stays, if every paired difference is zero, if the interval cannot be computed, or if fewer than the frozen minimum of independent units have a relevant span.
4. **After confirmation.** Held-out ablations may be reported as description only. Any change to the challenger after its held-out run needs a new freeze and a fresh held-out set (item 3); the used set is not reused for selection or confirmation.
5. **Adoption record.** An adopted configuration is written up with its freeze record, its held-out result and its development history. If D4 specifies it, the owner's ratification of the record makes it the served configuration (D4 §9.7 item 6); otherwise it waits for the revisions of §1.
6. **Values.** `δ`, the language limit, the latency limits and the held-out minimum are the author's proposals; the owner sets them before the freeze (D-122).
````

### EB1.1.7 6. Records

Was:

````text
## 6. Records

Every run records: the build and model hashes; the chunker, embedding, analyzer and ordering versions; the configuration; the data seeds and split; the hardware and thread counts; each variant tried with its stage and data; any fix made after seeing results; and any reuse of held-out data (D2 §9.1, §10.6). Results that fail the decision rule are reported, not discarded.
````

Now:

````text
## 6. Records

Every run records: the build and model hashes; the embedding, analyzer, compiler and ordering versions and the retrieval configuration; the data seeds and split by unit; the hardware and thread counts; each variant tried with its stage and data; any fix made after seeing results; and every use of a held-out set (D2 §9.1, §10.6). Results that fail the decision rule are reported, not discarded.
````

### EB1.1.8 8. Outputs

Was:

````text
## 8. Outputs

A bench report with every measure and decision; proposals for D4 and profile revisions for adopted variants; and, for the owner, the values the decisions used.
````

Now:

````text
## 8. Outputs

A bench report with every measure and decision; an adoption record for an adopted configuration; proposals for D4 and profile revisions for a selected configuration D4 does not specify; and, for the owner, the values the decisions used.
````

### EB1.1.9 9. Owner questions

Was:

````text
## 9. Owner questions

1. May the bench use the UPMS development sessions as real-session data, locally, and run candidate models on them?
2. Which source of real Chinese text should the bench use, if any?
3. Do you accept the proposed margin of 2 points, the language limit of 3 points and core §14.2's latency targets for the decisions, or set others?
````

Now:

````text
## 9. Owner questions

1. May the bench use the UPMS development sessions as real-session data, locally, and run candidate models on them?
2. Which source of real Chinese text should the bench use, if any?
3. Do you accept the proposed margin of 2 points, the language limit of 3 points, core §14.2's latency targets and a held-out minimum of 60 independent units, or set others?
````

### EB1.1.10 Appendix A. Independence and coverage

Was:

````text
## Appendix A. Independence and coverage

- **Family:** written by Claude (AI, Opus 5.5), the author of D4 0.39 and its parents. A reviewer outside the Claude family is required before acceptance.
- **Read directly:** D2 1.11 §§2, 4–12; evidence 1.40 §§6.1–6.8; D4 0.39 §§9, 10, 19; probe P-7's results.
- **External facts used:** that e5 models are trained with `query: ` and `passage: ` prefixes; the shortlisted models' names. Neither is used as a measured property of UPMS; the licences are checked at freeze.
- **Realized results:** none. **Variants:** none evaluated; §2 plans twenty.
````

Now:

````text
## Appendix A. Independence and coverage

- **Family:** written by Claude (AI, Opus 5.5), the author of D4 0.40 and its parents. A reviewer outside the Claude family is required before acceptance.
- **Read directly:** D2 1.11 §§2, 4–12; evidence 1.40 §§6.1–6.8; D4 0.40 §§9, 10, 19; probe P-7's results; for revision 1.1, the Astra review of 1.0.
- **External facts used:** that e5 models are trained with `query: ` and `passage: ` prefixes; the shortlisted models' names. Neither is used as a measured property of UPMS; the licences are checked at freeze.
- **Realized results:** none. **Variants:** none evaluated; §2 plans eighteen and the removal step.
````
