# UPMS Retrieval Bench Plan, Candidate 1.10

**Kind:** Evidence design proposal: the calibration procedure that chooses Slice 1a-core's retrieval configuration by measured performance (D2 1.11 §§5.3, 6, 9.1, 9.3, 10.6; D-155). It is bound into the evidence specification as its §6.10. Revision 1.1 repairs the Astra review `UPMS_D4_0_39_Retrieval_Design_Astra_Review.md` (NO-PASS): the incumbent is the accepted predecessor's retrieval (F-A39-03); selection and component removal use development data only, and held-out data confirms one frozen configuration (F-A39-04); the primary measure's population and the resampling unit are defined (F-A39-05); proposals per page stay within D-154's ceiling (F-A39-02); and the header carries no person identity (F-A39-01). Revision 1.2 repairs the Astra review `UPMS_D4_0_40_Retrieval_Repairs_Astra_Review.md` (NO-PASS): admissibility on development data precedes any cost comparison, and the complete configuration is checked against the incumbent before the freeze (SC-A40-01); the latency limits are the pilot's targets, warm and cold, for every class (F-A40-01). Revision 1.3 states the overlap of version 1's windows as D4 0.70 does and names the current bound texts (owner decision D-205). Revision 1.4 names D4 0.71's contracts throughout (F-D205-07 of `UPMS_D205_Package_Independent_Astra_Review.md`). Revision 1.5 names the D4 and evidence specifications without their revision in its text, so that only the line below binds them. Revision 1.6 binds them through the evidence specification that names this plan. Revision 1.7 suspends items 2 to 5 of §5 while the interval method is open (F-D205-R4-01 of `UPMS_D205_Package_Independent_4_Astra_Review.md`). Revision 1.8 decides by D2 §10.8's test and makes the margins and unit numbers the owner's, from development data (D-207). Change maps: `UPMS_Retrieval_Bench_Plan_Candidate_1_1_Change_History.md` to `UPMS_Retrieval_Bench_Plan_Candidate_1_10_Change_History.md`. Revision 1.9 makes real-session results descriptive until their independence is established (`UPMS_D207_Package_Independent_Astra_Review.md`).
**Date:** 3 December 2026
**Status:** PROPOSED. Not accepted, not ratified. Nothing here has been run; it contains no result.
**Author / asserter:** Claude (AI, Opus 5.5), in a Claude Code session, after the owner's answer "Yes, draft them" (9 November 2026), recorded as D-154; revision 1.1 under the owner's delegation of the revise-and-review cycle (D-147). No subagents were used.
**Governing method:** SSDP 7.2.1; no task or workplan assigns a `protocol_version`.
**Parents (accepted-current):** D2 1.11 §§5, 6, 9, 10; D1 1.20 as D2 cites it, F-39 among it; owner decisions D-121, D-122, D-154 and D-155.
**Bound with:** the evidence specification that names this plan as its §6.10 ("evidence §n"), and the D4 specification ("D4 §n") and pilot profile which that specification binds.

---

## 1. Purpose and limits

D4 specifies two embedding versions, two ordering versions and the query-form guidance, and serves **configuration 1**, the accepted predecessor's retrieval, until this bench adopts another (D4 §9.7 item 6). This plan says how a configuration is adopted. **Performance decides** (D-155): every new component, D4's configuration 2 included, is a **challenger**. A challenger replaces the incumbent only if it is selected on development data and then confirmed on fresh held-out data, by a margin fixed before the held-out run, within the latency targets. A failed or inconclusive confirmation keeps the incumbent.

The bench holds fixed, for every configuration, D4's page rule (at most five proposals, §10.3 step 8), `expand` (§10.8) and the response contract (§10.5). It compares retrieval configurations only.

The bench does **not**:
- accept anything: the contract cases of evidence §4 decide conformance, and the comparative evaluation and rate qualification of evidence §§6.1 and 6.2 decide the gate; their lineage is separate from this bench's;
- adopt a configuration D4 does not specify: that needs a revision of D4 (and, for a new model or a reranker, of the profile) with its own review;
- adopt a weighted score sum without a D2 revision, since D2 §6 names only reciprocal rank fusion as a candidate.

## 2. Variants

| Factor | Levels | Incumbent (configuration 1) |
| --- | --- | --- |
| **C** Chunking | C0: version 1's windows (D4 §9.7 item 3, within a span). C1: chunker 2 without a header. C2: chunker 2 with the header of D4 §9.7 item 4 (channel and heading path; no person identity) | C0 |
| **E** Embedding model and prefixes | E0x: `multilingual-e5-small` with `query: ` before stored text too (version 1). E0: the same model with `passage: ` before stored text. E1: one stronger small multilingual model, named at freeze after a licence check (shortlist: `bge-m3`, `Qwen3-Embedding-0.6B`) | E0x |
| **N** Numeric form | `float32`; `int8` with the same exact search | `float32` |
| **V** Rendering vectors | without; with | without |
| **Q** Query-form guidance | Q0: no guidance. Q1: the guidance of D4 §19, with the bound agent writing `alternatives` and `semantic_text` itself, never the generator | Q0 |
| **O** Ordering | O1: the baseline (ordering version 1). O2: reciprocal rank fusion (ordering version 2). O3: a weighted sum of normalized BM25 and similarity scores, one weight tuned on development data. O4: O1 followed by one local multilingual cross-encoder over a group's leading 30 candidates, named at freeze after a licence check (shortlist: `bge-reranker-v2-m3`), measured both for every class and for `explanation` and `decision_basis` only, under the same latency limits (§5 item 7) | O1 |
| **P** Proposals per page | 3; 5 (D-154's ceiling) | 5 |

O3, O4, E1 and `int8` are not specified in D4: if one is selected, its adoption needs the revisions §1 names first, and the bench reports it as a candidate, not an adoption.

**Staging on development data**, so that the number of variants stays small:
1. **C × E** with N `float32`, V without, Q0, O1, P 5: six variants (C0 with E0x, the incumbent; C0, C1 and C2 with E0; C0 and C2 with E1).
2. **V and N** on the stage-1 choice: three variants.
3. **Q** on the stage-2 choice: two variants.
4. **O** on the stage-3 choice: five variants (O4 counted twice for its two scopes).
5. **P** on the stage-4 choice: two variants.
6. **Removal**: for each component of the stage-5 choice that differs from the incumbent, the choice without it, one at a time.

Every stage and the removal step use development data only. Eighteen variants are planned before removal; every variant actually run, including reruns after a fix, is counted in the run record (§6).

## 3. Data

- **Planted-fact episodes** from evidence §6.3's generator, in English, Chinese and mixed text, with the generator extended to write structured content: notes with headings, lists and tables, code blocks, tool output and logs, in at least 40% of events. To keep the generator from favouring structure-aware chunking, each planted fact is placed at a uniformly random position relative to the structure, and the share of facts that cross a unit boundary is reported.
- **Real sessions**, if the owner permits: the UPMS development sessions themselves (English), and a Chinese source the owner names. Without permission, the bench reports planted-fact results only and says so as a claim limit. Sessions of one continuing project share history, so their results are descriptive and adopt nothing until a reviewed account establishes the independence D2 §10.8 needs.
- **Queries.** For each episode, the questions of evidence §6.6 plus paraphrase queries that share no content word with their answer (to exercise the similarity route) and identifier queries (to exercise exact routes); at least 30% of queries in Chinese or mixed text.
- **Relevance.** Every span of each bounded episode (at most 2,000 spans) is judged relevant or not per query by two adjudicators, as evidence §6.8 states; a chunk is relevant if it covers a relevant span.
- **Independent units.** The unit of independence is the **episode** for planted-fact data and the **source session** for real data. Splits are made by unit, never by query, so that no unit contributes to both development and held-out data.
- **Splits.** Development data for every stage of §2; one held-out set, fresh for each confirmation (§5), of at least 60 independent units with at least one relevant span per unit (proposed; the owner may set more). A held-out set used in one confirmation is never used to select or confirm another configuration.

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

## 5. Decisions

**Before item 2,** the owner sets `δ`, the language limit and the number of held-out units, from D2 §10.8's planning calculation on this bench's development data. The values below are the author's earlier proposals, and they may need more units than the bench can afford.

1. **Within a stage**, on development data. A variant is **admissible** against the stage's current choice only if its mean unit `R1` is higher by at least the margin `δ` (proposed 2 percentage points), no language's `R1` falls by more than 3 points, and it meets the latency limits of item 7. **If no variant is admissible, the current choice stays, whatever the costs.** Only among admissible variants does cost count: those within `δ` of the best admissible variant's `R1` are compared by cost, and the cheapest wins. In the removal step, components that differ from the incumbent are tried for removal one at a time in a fixed order recorded before the step; a component is removed only if the configuration without it loses less than `δ` of development `R1` **and** stays admissible against the incumbent. Before the freeze, the complete configuration is checked against the incumbent on development data under the same admissibility conditions; if it fails, the incumbent stays and nothing is frozen. The examples of item 8 are part of this rule.
2. **Freeze.** Before the held-out run, one record names the complete challenger configuration and the complete incumbent configuration (every factor's level, every model, tokenizer and data identity), `δ`, the language limit, the latency limits, the seeds, the attempt's number in the bench's lineage with its level `α_s` (D2 §10.8), and the variant counts (D2 §10.6; evidence §6.5's discipline).
3. **Held-out confirmation**, once, on a fresh held-out set: the frozen challenger against the incumbent. The statistic is the paired difference of unit `R1`, challenger minus incumbent, averaged over units, decided by D2 §10.8's test over units, each with all of its queries, at the attempt's level `α_s` per condition (2.5% for the first). The challenger is adopted only if the test shows that the mean difference exceeds `δ`, and, for each language, that incumbent minus challenger is below the language limit, and the latency limits hold. The result is **inconclusive**, and the incumbent stays, if any of these is not shown, or if fewer than the frozen minimum of independent units have a relevant span.
4. **After confirmation.** Held-out ablations may be reported as description only. Any change to the challenger after its held-out run needs a new freeze and a fresh held-out set (item 3); the used set is not reused for selection or confirmation.
5. **Adoption record.** An adopted configuration is written up with its freeze record, its held-out result and its development history. If D4 specifies it, the owner's ratification of the record makes it the served configuration (D4 §9.7 item 6); otherwise it waits for the revisions of §1.
6. **Values.** `δ`, the language limit and the held-out minimum are the author's proposals; the owner sets them before the freeze (D-122).
7. **Latency limits.** Every configuration, for every class it serves, must meet core §14.2's pilot targets as profile §2 carries them: retrieval p95 at most 500 ms warm and at most 2 s cold, excluding remote inference and source fetch. Both are frozen with the configuration and checked warm and cold, on development data for admissibility and on the held-out run for confirmation. D2 §7.3's class engine caps are execution caps, not latency targets, and relax neither; a configuration restricted to `explanation` and `decision_basis` meets the same targets. Relaxing a target needs an owner decision and a profile revision first.
8. **Examples** (incumbent `R1` 60%, `δ` 2 points, every variant within the language and latency limits):

   | Case | Development results | Decision |
   | --- | --- | --- |
   | A cheaper nonwinner | Challenger 60%, cheaper than the incumbent | Not admissible: the incumbent stays |
   | An eligible cheaper winner | Challenger A 63%, costly; challenger B 62.5%, cheaper | Both admissible; B is within `δ` of A and cheaper, so B is chosen |
   | Removal that would destroy the margin | Configuration with components A and B at 62.5%; without A, 61.9%; without B, 62.1% | A is kept, since without it the configuration is not admissible; B is removed, leaving 62.1% with A alone (B's removal lost 0.4 points and the rest stays admissible); the final check passes at 62.1% |
   | A configuration that fails the final check | Stage choices leave a complete configuration at 61.5% against the incumbent | Not admissible: the incumbent stays and nothing is frozen |

## 6. Records

Every run records: the build and model hashes; the embedding, analyzer, compiler and ordering versions and the retrieval configuration; the data seeds and split by unit; the hardware and thread counts; each variant tried with its stage and data; any fix made after seeing results; and every use of a held-out set (D2 §9.1, §10.6). Results that fail the decision rule are reported, not discarded.

## 7. Processing and permissions

- The bench runs the production chunker, analyzer, compiler and embedding job on an offline corpus, on the pilot host, with no external processor.
- Candidate models that the profile does not bind (E1, the reranker) run only inside the bench process. Running them on real sessions is processing that no profile binds, so it needs the owner's explicit permission. On planted-fact data it needs none.
- Real-session data stays on the pilot host. Results are reported as counts, rates and versions, without memory text.

## 8. Outputs

A bench report with every measure and decision; an adoption record for an adopted configuration; proposals for D4 and profile revisions for a selected configuration D4 does not specify; and, for the owner, the values the decisions used.

## 9. Owner questions

1. May the bench use the UPMS development sessions as real-session data, locally, and run candidate models on them?
2. Which source of real Chinese text should the bench use, if any?
3. Do you accept the proposed margin of 2 points, the language limit of 3 points and a held-out minimum of 60 independent units, or set others? The latency limits are core §14.2's, unchanged.

## Appendix A. Independence and coverage

- **Family:** written by Claude (AI, Opus 5.5), the author of D4 0.40 and its parents. A reviewer outside the Claude family is required before acceptance.
- **Read directly:** D2 1.11 §§2, 4–12; evidence 1.40 §§6.1–6.8; D4 0.40 §§9, 10, 19; probe P-7's results; for revision 1.1, the Astra review of 1.0; for revision 1.2, the Astra review of 1.1, core 6.26 §14.2 and profile §2.
- **External facts used:** that e5 models are trained with `query: ` and `passage: ` prefixes; the shortlisted models' names. Neither is used as a measured property of UPMS; the licences are checked at freeze.
- **Realized results:** none. **Variants:** none evaluated; §2 plans eighteen and the removal step.
