# UPMS Retrieval Method: D2 Candidate 1.18

**Kind:** Numerical method family (D2), first candidate, revision 1.18. Revisions 1.0 to 1.2 had NO-PASS in the Codex reviews of candidates 6.18 to 6.20 (`UPMS_Candidate_6_18_Independent_Review.md`, `UPMS_Candidate_6_19_Independent_Review.md`, `UPMS_Candidate_6_20_Independent_Review.md`), and revisions 1.4 to 1.6 in the Codex reviews of D2 1.4 to 1.6 (`UPMS_D2_1_4_Independent_Review.md`, `UPMS_D2_1_5_Independent_Review.md`, `UPMS_D2_1_6_Independent_Review.md`). Revision 1.1 repaired SC618-02 and F618-03 to F618-05 (`UPMS_Retrieval_Method_D2_Candidate_1_1_Change_History.md`); revision 1.2 repaired SC619-01 and SC619-02 (`UPMS_Retrieval_Method_D2_Candidate_1_2_Change_History.md`); revision 1.3 repaired SC620-01 to SC620-03 and simplified §10 (`UPMS_Retrieval_Method_D2_Candidate_1_3_Change_History.md`), passed the Codex review of 6.21 and was ratified (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); revision 1.4 added how evaluation values are set and how acceptance is decided on confidence bounds (§§9.1, 10.3, 10.6), under D-121 and D-122 (`UPMS_Retrieval_Method_D2_Candidate_1_4_Change_History.md`); revision 1.5 repaired SC-D214-01 to SC-D214-03, F-D214-01 and F-D214-02 of the 1.4 review (`UPMS_Retrieval_Method_D2_Candidate_1_5_Change_History.md`); revision 1.6 repaired SC-D215-01 and F-D215-01 of the 1.5 review (`UPMS_Retrieval_Method_D2_Candidate_1_6_Change_History.md`); revision 1.7 repaired SC-D216-01 of the 1.6 review (`UPMS_Retrieval_Method_D2_Candidate_1_7_Change_History.md`) and was ratified (`UPMS_Owner_Ratification_D2_1_7_2026-11-06.md`); revision 1.8 applies owner decision D-133 for core 6.22: a reference unit for returned context in tool-mediated mode (§2), per-response limits in that mode (§7.3) and the measurement of context cost per task (§10.7) (`UPMS_Retrieval_Method_D2_Candidate_1_8_Change_History.md`); revision 1.9 repairs SC-D218-01 and F-D218-01 of the Codex review of core 6.22 and D2 1.8 (`UPMS_Candidate_6_22_Independent_Review.md`): the context-cost ceiling becomes an exceedance-rate requirement in the qualification lineage, and the cost envelope counts session-start pushes and reports setup and unknown compactions (`UPMS_Retrieval_Method_D2_Candidate_1_9_Change_History.md`); revision 1.10 repairs SC-D219-01 of the Codex review of core 6.23 and D2 1.9 (`UPMS_Candidate_6_23_Independent_Review.md`): `C` is the content of a result, the control envelope `E` is a separate quantity, and every limit, estimate, cut and witness is stated against one of them (`UPMS_Retrieval_Method_D2_Candidate_1_10_Change_History.md`); revision 1.11 repairs SC-D2110-01 of the Codex review of core 6.24 and D2 1.10 (`UPMS_Candidate_6_24_Independent_Review.md`): every size is counted in a stated unit, and the cost `X` uses reference-token counts of every component in both modes (`UPMS_Retrieval_Method_D2_Candidate_1_11_Change_History.md`); revision 1.12 realizes owner decision D-186 (`UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md`), which disposed of SC-R10-A: `C` stays the memory text, the rest of a result's content texts is a bounded structure part `G`, and `X` and the task budget's returned-context component count it (`UPMS_Retrieval_Method_D2_Candidate_1_12_Change_History.md`); revision 1.13 repairs the Claude review `UPMS_D4_0_52_D2_1_12_Evidence_1_54_Claude_Review.md` (not independent): `E` and `G` rest on core candidate 6.30, the task charge of `G` is marked as a proposal, `G` enters admission, the runtime cut and `k*`, and the engine cap covers the query embedding per build (D-188) (`UPMS_Retrieval_Method_D2_Candidate_1_13_Change_History.md`); revision 1.14 reconciles the §14 handoff with `G`, the residual of P52-7 that Astra's independent round four found (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_4_Astra_Review.md`) (`UPMS_Retrieval_Method_D2_Candidate_1_14_Change_History.md`); revision 1.15 states one definition of the delta `Δ`, for owner decision D-205 (`UPMS_Owner_Decision_Open_Rulings_2026-12-03.md`) (`UPMS_Retrieval_Method_D2_Candidate_1_15_Change_History.md`); revision 1.16 adds §10.8, the test for paired differences that the comparative evaluation and the retrieval bench use (SC-D205-R3-01; owner decision D-207, `UPMS_Owner_Decision_Study_Rule_2026-12-03.md`) (`UPMS_Retrieval_Method_D2_Candidate_1_16_Change_History.md`); revision 1.17 completes §10.8's outcomes and reported set, its order and its repeated attempts, after Astra's review (`UPMS_D207_Package_Independent_Astra_Review.md`, SC-D207-01) (`UPMS_Retrieval_Method_D2_Candidate_1_17_Change_History.md`); revision 1.18 withdraws §10.8's reported interval (`UPMS_D207_Package_Independent_2_Astra_Review.md`, SC-D207-01) (`UPMS_Retrieval_Method_D2_Candidate_1_18_Change_History.md`).
**Date:** 3 December 2026
**Status:** PROPOSED revision of the accepted-current D2 1.15 (`UPMS_Owner_Ratification_D205_Package_2026-12-03.md`). Not accepted, not ratified; D2 1.15 governs until this revision is reviewed and ratified. D2 is opened for retrieval only (D1 1.20 §9). No file is accepted by being in the repository.
**Author / asserter:** Claude (AI, Opus 5.5), in a Claude Code session, at the product owner's request "Start drafting" (5 November 2026); revision 1.1 under the owner's delegation of the revise-and-review cycle; revision 1.4 after the owner's answer "Go ahead" to the evaluation plan recorded as D-122; revisions 1.5 to 1.7 under the owner's delegation of the revise-and-review cycle; revision 1.8 after the owner's answer "Yes, draft it" recorded as D-133; revision 1.12 after the owner's ruling on owner questions 17 §2 (28 November 2026), recorded as D-186; revision 1.13 under the owner's delegation of regular decisions (D-147). No subagents were used.
**Governing method:** SSDP 7.2.1; no task or workplan assigns a `protocol_version`.
**Acceptance route:** independent falsification by a reviewer **outside the Claude family**, reviewed against the accepted-current D1 1.22 and core 6.32 with its annexes, together with core candidate 6.34, which this revision is bound with; then ratification by the product owner.

---

## 0. Authority metadata

### 0.1 Parents and inputs

| Input | Identity | Role |
| --- | --- | --- |
| D1 formulation candidate 1.20 | `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | Accepted-current D1 parent: §16 (F-43 to F-55) and the §9 hand-off define what this method must guarantee or measure |
| Core 6.21 with the retrieval-and-scale annex | `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21.md`, `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | Accepted-current D3 consumer: realizes the structures and records this method assumes (§14) |
| Core candidate 6.25 and owner decision D-133 | `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_25.md`; `workplans/active/UPMS_Owner_Decisions_Context_Modes_2026-11-06.md` | Proposed D3 consumer of revision 1.11: the assembled and tool-mediated modes of its §10.4; D-133's direction that context cost is measured, not assumed |
| Owner decisions D-101 to D-116 and D-117 to D-120 | `workplans/active/UPMS_Owner_Decisions_Retrieval_Translation_Economy_2026-11-05.md`, SHA-256 `34aef9d97785c9f2b861cf27074bd9679d78071723453fda1a620e043eab739c`; `workplans/active/UPMS_Owner_Decisions_Retrieval_Critique_2026-11-05.md`, SHA-256 `2a971426b0f3c631be7b9760540471046d65f7f930088a0d2b7123ef0002c951` | Direction; D-120 asks this text to propose the larger-scale workload for the owner to set |
| Retrieval design note, revision 3 | `workplans/active/UPMS_Retrieval_Translation_Economy_Design_Note_R3_2026-11-05.md`, SHA-256 `9009efb9edb9440ac8e1f3b57a71ead3ab610fcafb3cfa6181046321f6aacb4f` | Direction (§§3, 5.7, 6, 7, 9 there) |
| Owner ratification of D1 1.20, D2 1.3 and core 6.21 | `workplans/active/UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`, SHA-256 `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` | Binds the accepted-current parents and D2 1.3, of which this text is a revision; the pilot profile (core §14.2) stays in force until a larger profile is bound |
| Owner decisions D-121 and D-122 | `workplans/active/UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md`, SHA-256 `2f7d25814aaa045e95902a13d6e5feaaf8be418ac27b293e4627e90f43d77e58` | Pilot languages English and Chinese; evaluation values set after calibration and acceptance decided on confidence bounds (§§9.1, 10.3, 10.6) |

### 0.2 What this text owns

| Owned here (D2) | Owned elsewhere |
| --- | --- |
| The pruning guarantee and the conditions under which it holds (§3); exactness of lexical and structural routes (§4); the role and measurement of approximate routes (§5); ordering within a returned page (§6); the cost model, estimation before execution and runtime caps (§7); the processing schedule (§8); measurement of translation error (§9); the evaluation of answers, including calibration, qualification and the confidence bounds that decide acceptance (§10); footprint and rebuild estimates (§11); latency measurement (§12); proposed workload defaults (§13) | Meanings: D1 1.20 §16. Structures, records, permissions, deletion, recovery, product choices: core 6.21 and its annex (D3) and D4. Theory–evidence meanings and any numeric score on claims or sources: not opened (D1 §9) |

**No numeric value produced here is stored on a claim, a source or a person**, and none is shown as confidence in an answer. Ordering keys and estimates are transient operational quantities with the meanings defined below (D1 §9, "Operational estimates").

---

## 1. Problem

Given a plan `π = (Pop, R)` (D1 Definition 16.1) over a corpus that may grow to terabytes (D-101), return the items of `Pop` that the exact routes of `R` match, plus labeled similarity proposals, within a budget, such that:

1. **no item satisfying an exact route is skipped** by any step that skips work (D1 F-44); a step that cannot guarantee this does not skip;
2. **cost is estimated before** the search with a stated empirical error interval, **capped during** it, and reported **after** it (D1 F-49);
3. **translation errors** (extraction, resolution, plan compilation) and **similarity recall** are measured against held-out references and reported as coverage, never assumed away (D1 F-43, F-46);
4. **evaluation** rewards useful supported answers and honest abstention over confident error, without rewarding abstention by default (D-111, D-120).

The method guarantees (1) exactly. It does not guarantee recall of meaning; (3) and (4) measure it.

---

## 2. Quantities

| Symbol | Quantity | Unit |
| --- | --- | --- |
| `N` | Spans in the population | spans |
| `C_s`, `S_s`, `w_s` | Content, summary and covered watermark of index segment `s` | — |
| `Δ` | Eligible spans that no used, published segment of the plan's own version covers: normally the newest, and any gap among older ones | spans |
| `p_fp` | False-positive rate of a membership summary | probability per absent atom |
| `W(π)` | Engine work of a plan (§7.1) | CPU-seconds on the bound deployment |
| `t̂(π)`, `t(π)` | Predicted and measured elapsed engine time of a plan (§12's engine component). The engine cap of §7.4 bounds more: each build of a response, the query embedding included (D-188), so §12's similarity-search and inference components fall under the cap though `t` does not count them | seconds |
| `T(π)` | Internal model tokens of a plan: compilation, resolution, support and fidelity assessment | tokens |
| `C(π)` | Returned **content**: the size of the memory text in the rendered result handed to the consumer (excerpts, renderings, evidence, previews, key offers, result records). It is counted in two units: `C_ref(π)` in reference tokens (below), always; and `C_mod(π)` in model tokens, where the mode measures them (assembled mode). A rule that says `C` without a unit means `C_mod` in assembled mode and `C_ref` in tool-mediated mode | reference tokens; model tokens |
| `G(π)` | **Structure part** `G_ref(π)`: in tool-mediated mode, the size in reference tokens of the rest of a result's content texts besides its memory text (identities, counts and coverage, cut statements, continuations), for a result that counts the two apart (D-186; core candidate 6.30 §10.4.2 item 2). It carries no memory text, and is bounded per response by a per-class structure limit that grows with the number of scopes the response covers (core 6.30 §14.2). (`G` is unrelated to the predictor `g_f` of §7.1 and to the route group `g` of §6.) A result that does not count them apart counts its whole content texts as `C`, which over-counts its memory text, and has `G_ref = 0`; in assembled mode `G_ref = 0` | reference tokens |
| `E(π)` | **Control envelope** `E_ref(π)`: the size, in reference tokens, of the control envelope in tool-mediated mode (status, error codes, sizes and bounds, summary counts, the cut statement, next-call hints and, for a read of records, the scope statement), which carries no memory text (core candidate 6.30 §10.4.2 item 2); in assembled mode `E_ref = 0` and everything UPMS adds is content | reference tokens |
| `X(τ)`, `X_mod(τ)`, `n_call(τ)`, `n_comp(τ)`, `S(σ)` | Context cost of a task `τ`: `X(τ)`, everything UPMS released for it in reference tokens, `C_ref + G_ref + E_ref` over its results plus the reference-token size of an attributed session-start push, summed, in **both modes**; `X_mod(τ)`, the sum of `C_mod`, reported additionally where every result's model-token count is measured; the number of UPMS calls; the compactions the runtime reported during it, or `unknown`; and the setup cost of a session `σ`, the size of UPMS's tool definitions and usage procedure (§10.7) | reference tokens; counts |
| `ε_x(f)` | Error rate of extractor `x` for field type `f` on held-out references | errors per field instance |
| `R@k_sim` | Recall of the similarity route against exact nearest neighbours | fraction |
| `R_pass` | End-to-end recall of passages judged relevant | fraction |
| `e_wc`, `a_j`, `a_u`, `u` | Rates of confident wrong answers, justified and unjustified abstentions, useful answers | fraction of evaluated requests |

Every reported rate states its denominator, its reference set and the versions it was measured at.

**Reference tokens** (D-133). Where the runtime's model tokenizer is not available to UPMS, returned context is counted in reference tokens: the token count of the rendered result under a public byte-level BPE tokenizer that the profile pins by name, library version and encoding-file hash (proposed: `o200k_base`). A reference token is a unit of size chosen to treat languages more evenly than bytes do; it is **not** a claim about the model's tokens, and no guarantee states model tokens from it. Where a runtime reports measured model tokens, the ratio of model tokens to reference tokens is reported per language as information, never used as a bound.

---

## 3. The pruning guarantee (D1 F-44)

### 3.1 Predicates

An exact route is a Boolean formula over **atoms**: a term `t` (after the analyzer), a phrase `t1 … tn`, or a structural atom `field = value` over recorded interpretations or references. Formulas are put in negation normal form, so negation applies to atoms only.

### 3.2 Summaries

A summary `S_s` of segment `s` answers, for an atom `α`, **absent** or **maybe**. It is **covering** if: `α` matches some span of `C_s` ⇒ `S_s(α) = maybe`. A covering summary has no false negatives; its false positives cost work only. An exact term dictionary (as in an established inverted index) is covering with `p_fp = 0`; a Bloom filter is covering with `p_fp > 0`.

### 3.3 The rule

Evaluate `φ` on `S_s` in three-valued (Kleene) logic:
- a positive atom is **false** if `S_s(α) = absent`, otherwise **unknown**;
- a negated atom is **unknown** (absence of `α` in some spans says nothing about every span);
- a structural atom over a span not processed by the atom's extractor version is **unknown**;
- `AND` is false if any operand is false; `OR` is false only if every operand is false; otherwise unknown.

**Prune segment `s` for `φ` only if the result is false.**

**Proposition 3.1.** If `S_s` is covering for every positive atom of `φ` at the plan's analyzer and extractor versions, and the rule prunes `s`, then no span of `C_s` satisfies `φ`.

*Proof sketch.* By induction on `φ` in negation normal form. A positive atom evaluates false only when `S_s(α) = absent`, which by covering means no span of `C_s` matches `α`. Negated and unprocessed atoms never evaluate false. `AND` false needs a false operand, so no span satisfies that operand; `OR` false needs every operand false, so no span satisfies any. Kleene evaluation is monotone in this sense, so false at the formula means no span satisfies it. ∎

A phrase atom is treated as the `AND` of its terms for pruning (sound, since a phrase match needs every term), and matched exactly afterwards (§4).

### 3.4 Conditions that keep summaries covering

The proposition holds only while every summary used is covering for the content it claims. D3 realizes these conditions (annex §R6); this text states them as the guarantee's premises:

1. **Insertion.** A segment's content and summary are published together, with its analyzer and extractor identities and watermark. Spans in `Δ` are either scanned exactly (a delta buffer) or reported as unevaluated in execution coverage. A summary built before an insertion is never used for content that includes it.
2. **Deletion.** Deleted spans leave a summary covering (its content only shrinks), so bits or entries are never cleared; the summary is rebuilt from surviving content when its false-positive load makes it inefficient (§3.5).
3. **Merge.** A merged segment's summary is built over the complete merged input; bitwise union is used only for Bloom filters with identical size, hash count and seeds, whose union is covering for the union of contents.
4. **Versions.** A summary is keyed by analyzer and extractor version. A plan compiled under another version **cannot prune** with it. Alias and vocabulary expansion add atoms at compile time and need no summary change.
5. **Failure.** A missing, corrupt, incompatible or insufficiently current summary evaluates every atom **unknown**: the segment is searched or reported unevaluated, never skipped.

A pruned segment that is later found to contain a match is a **critical defect**: pruning stops for that summary type until the cause is fixed, and the evaluation records it (§10.5).

### 3.5 Cost of false positives

For a Bloom filter of `m` bits over `n` distinct atoms with `k` hash functions, `p_fp ≈ (1 − e^{−kn/m})^k`, minimized at `k = (m/n) ln 2`, giving about `1.44 · log2(1/p_fp)` bits per atom (about 9.6 bits for `p_fp = 0.01`). Stale entries from deleted content raise the effective `n`; a summary is rebuilt when the surviving share of its atoms falls below a threshold (**initial default** 0.7). A false positive costs one wasted probe of the segment.

**First product:** the inverted index's own exact per-segment term dictionaries are the summaries (`p_fp = 0`); Bloom filters are used only if measurement shows a coarser routing level is worth it (design note R3 §10).

---

## 4. Exact routes

1. **Analyzer.** Tokenization, Unicode normalization, case folding, n-gram generation for unspaced scripts and any stemming are one versioned analyzer identity. The same identity is used to index and to check. An offset map from normalized positions to the original text is kept, so every match cites original characters.
2. **Phrases and boundaries.** Positions are indexed over a span's whole text, not over chunks used for embeddings, so a phrase is never lost at a chunk boundary.
3. **Checking.** A lexical or structural match is confirmed by re-evaluating the atom on the canonical revision with the same analyzer or the same recorded interpretation. The confirmation is the route-match exact fact (D1 Definition 16.2).
4. **Structural atoms** are exact over what was recorded: they match recorded interpretations and references of the stated extractor versions, and say nothing about what an extractor missed (D1 F-43).
5. **Multilingual text.** Each analyzer declares the languages it covers. Spans in other languages are reachable through n-gram routes and reported in processing coverage as outside the language-specific analyzer.

---

## 5. Approximate routes

1. **Role.** Similarity and hub routes propose items; they never skip and never support absence (D1 F-44, F-45). Their proposals are returned in a separately labeled list (D-118).
2. **Filters first.** Mandatory filters, including eligibility, apply before or inside the similarity search, never only after it: post-filtering loses eligible neighbours and, for an untrusted reranker, is too late (core §10.1). The recall loss of the chosen filter strategy is measured at the selectivities of §13.
3. **Measured recall.** `R@k_sim` is measured against exact nearest neighbours. Parameters (index type, quantization, search breadth, graph degree, number of probes) are chosen from recall–latency curves on **development** queries, never from published results on other data. The chosen variant is frozen before its final measurement on **held-out test** queries, which no selection step has used; the number of variants tried and any reuse of test queries are recorded with the result (§9.1).
4. **Versions.** An embedding model and quantization form one version. A change is a versioned rebuild; both versions serve until the new one is complete and measured, and each proposal names its version.
5. **Two recalls kept apart.** `R@k_sim` (nearest-neighbour recall) is not passage recall `R_pass` (§9.3); neither stands for the other.

---

## 6. Ordering within a page

1. **Groups.** Exact-route matches and similarity-only proposals are separate groups (D1 F-43, D-118).
2. **Within a group**, the **baseline** order is the ratified ordering of core §10.2 (time and task scope, explicit priority, freshness and open obligations; source assessments may order within an intent, authorship never), with exact-route matches ordered by their lexical rank where a route has one. Reciprocal rank fusion, `key(x) = Σ_g 1 / (k0 + rank_g(x))` over **route groups** `g` (**initial default** `k0 = 60`), is a candidate to beat the baseline, adopted only if it does on development data (§10). Routes the compiler generated from one expansion (aliases, renderings and phrasings of one term) form one route group, ranked by their best member, so over-generation does not multiply one item's weight.
3. **Ordering never excludes.** Totals are computed independently of ordering and pagination and are stated with their status: **exact**, a **lower bound** (counting stopped at a cap), an **estimate**, or **unknown** (D1 Definition 16.5). A candidate cap, a page limit and an incomplete execution are reported as different events.
4. **Keys are transient.** The ordering key is never stored on a record and never shown as a score.

---

## 7. Cost model, estimation and caps

### 7.1 Model

Engine work, elapsed time, internal model tokens and returned context are four different quantities with no fixed conversion between them; each has its own budget (§7.3). Engine work `W` is measured in **CPU-seconds** on the bound deployment, and every coefficient `c_*` in CPU-seconds per operation. For a plan over the segments `Seg(Pop)` that hold any of the population:

```text
W(π) = W_route + W_exec + W_delta + W_elig + W_check + W_count + W_sim + W_rerank

W_route  = Σ_{s ∈ Seg(Pop)} c_sum · atoms(π)          consulting summaries, including of segments then pruned
W_exec   = Σ_{s not pruned} Σ_{α} c_post · |postings_s(α)|
W_delta  = c_scan · |Δ|                                exact scan of the delta buffer
W_elig   = c_elig(Pop)                                 building or checking the eligible population
W_check  = c_check · |candidates|                      confirming matches on canonical text
W_count  = c_count(total status requested)             exact totals can cost more than a page
W_sim    = c_sim(N_elig, params)                       filter-first similarity search (§5)
W_rerank = c_rerank · N_rerank

T(π) = tokens(compile, resolve, assess)
```

A query for a term absent from every segment costs `W_route + W_delta + W_elig`, never zero. Coefficients are measured on the bound deployment; `|postings_s(α)|` comes from per-segment statistics; `c_sim` from the measured curve of §5. Elapsed time is not derived from `W` by a fixed rule: it is **predicted** as `t̂(π) = g_f(W(π))`, where `g_f` is a predictor fitted per plan family `f` to measured `(W, t)` pairs on the development workload (initially a linear fit), and **measured** as `t(π)` for every run.

### 7.2 Estimation before execution

1. **Estimates and intervals.** The planner computes `W(π)`, `t̂(π)`, `T(π)` and `C(π)` from statistics. `t̂` and `T` are each stated with an **empirical interval**: the 5th and 95th percentiles of measured-to-predicted ratios for the plan's family on the development workload. It is a diagnostic interval from past runs, not a bound. **Cold start.** A family needs at least 20 measured `(W, t)` pairs (**initial default**) before `g_f` is fitted, and 100 before its interval is stated; with fewer, the interval is stated as "unknown". Qualification runs every plan family of the bound workload at least 20 times on the development workload, so in qualified operation a family without a predictor is a new family. For such a family, **elapsed-time prediction is unavailable**: admission compares only `T` and `C` with their limits, the plan runs under the hard caps of §7.4, and the answer states "no time estimate yet for this kind of plan"; its measured run counts toward the family's fit.
2. **Fallback.** When statistics are missing or stale for a part of the population, that part is estimated as a full scan (no pruning), labeled "upper estimate, statistics unavailable".
3. **Eligibility.** An estimate, an explanation of an estimate and a continuation offered to the reader are computed only from statistics whose counting domain satisfies annex R5: counts over records the reader may know exist, or quantities fixed by the reader's own eligible population. A count over all segments is not of that kind when segments hold records the reader cannot read. Hidden content may affect only resource outcomes: timing, the admission decision and whether a runtime cap is reached. Those are the timing and resource side channel of core §10.1, measured separately (annex T167). The resulting execution status is still reported honestly (admitted or refused, complete or budget-limited), but no displayed number, explanation or continuation is computed from hidden content.
4. **Admission.** A plan is admitted when its point predictions satisfy every component of its budget (§7.3): `t̂ ≤` the effective engine cap, `T ≤` the class's internal-token limit and the remaining task budget (core §14.2 processing limits), and `C ≤` the returned-context limit. Otherwise the planner narrows the plan with the asker (D1 F-54), returns a budget-limited answer with the estimates ("an exhaustive search would take about N seconds of engine time"), or escalates under D-115. An admitted plan whose interval reaches past a cap is admitted with that risk stated; the runtime caps of §7.4 bound it.
5. **Records.** Measured-to-predicted ratios are recorded per plan family and are part of the evaluation (§10).

### 7.3 Budgets by consequence class (proposed defaults, D-120)

These are **proposed starting values** for the owner to set after calibration (§10.6). Each class has three budgets, compared componentwise and never converted into one another: an **engine cap** on elapsed engine time, an **internal-token limit** on `T`, and a **returned-context limit** on `C`. They never widen the pilot profile: the **effective engine cap** of a plan is the smaller of its class's engine cap and the pilot profile's query limits (core §14.2: "200 candidates, 30 returned items, 3 hops or 1,000 visited nodes, 2 s work budget"; its work budget is read as elapsed engine time); internal tokens also stay within the principal's daily processing limits (core §14.2: "100 model calls and 1 million input+output tokens per principal per day"); and returned context stays inside the context allocation of core §14.2. A larger budget applies only when the request holds the deep-retrieval capability with its budget (core §10.4: "deep retrieval needs its capability and budget"); class selection alone never grants it. A plan that would need more is answered as budget-limited, or the integration requests deep retrieval, which is a new plan under the escalation rule of D-115.

| Class (D1 Definition 16.7) | Engine cap (elapsed engine time) | Internal-token limit (`T`) | Returned-context limit (`C`) | Checks |
| --- | --- | --- | --- | --- |
| Orientation | 0.2 s | 2,000 tokens (compilation only) | ≤ 1,500 tokens (the L0 hub) | exact facts only |
| Recall | 1 s | 6,000 tokens (compilation and resolution) | ≤ 4,000 tokens | exact facts; support unassessed unless asked |
| Explanation | 2 s | 20,000 tokens (plus support assessment of the answer's statements) | ≤ 8,000 tokens | exact facts and support |
| Decision basis | 2 s; with deep retrieval, its budget (proposed 10 s) | 50,000 tokens (plus fidelity checks of every interpretation relied on); with deep retrieval, its budget | within the allocation (assembled mode); in tool-mediated mode ≤ 8,000 reference tokens per response, with further pages drawn from the task budget's returned-context component; with deep retrieval, its budget | complete execution over the stated population, or the gap stated in the answer |
| Mutating command | exact enumeration of the target set within the task budget, under deep retrieval where the set is large | as needed for the preview, within the task budget | the preview | the target set is exact or the command is refused with the estimate |

**Which quantity each rule constrains.** Every returned-context limit (class and agent-requested), the estimate and admission of §7.2, the runtime cut of §7.4, the reachability witness `k*` of §10.1 to §10.2 and the requirement of §10.3 that returned context is within its limit all concern `C` in the mode's unit (§2). `E` is bounded per response by the profile (core 6.25 §14.2) and enters only the release accounting `X` (§10.7). `G` is bounded per response by the class's structure limit (core 6.30 §14.2; initial defaults there), and enters `X`. The task budget's returned-context component bounds `C + G` over a task. That charge is the author's proposal with D-186's realization (core 6.30 §10.4.2 item 2), not part of D-186, and binds only through ratification. **`G` in the other rules.** Admission (§7.2) estimates `C`, not `G`: `G` is measured when the response is assembled. A page whose structure exceeds its limit is cut like one whose content does (§7.4). A part that fits `C` but not `G` is a named budget component for `k*` (§10.1). **In tool-mediated mode** (core 6.25 §10.4.2) the limits apply per response, in reference tokens; the agent may ask for less in the call; the task budget's component bounds the content and structure UPMS releases over a task, not total release, since envelopes are additional. No limit is derived from, or converted into, a share of a model input.

### 7.4 Runtime caps

Estimates can be wrong. Every search runs under hard caps on measured elapsed engine time and on internal tokens, at its effective budget. The engine cap bounds each build of a response, the query embedding included (D-188), so a response assembled again after a failed release check spends one cap per build; on reaching either, it stops, keeps what it checked, and reports execution as budget-limited with the unevaluated part (D1 F-46). Returned context beyond its limit, `C` or `G`, is cut by the ordering of §6 and the cut is reported.

---

## 8. Processing schedule

1. **Cascade.** Tier 0 (metadata, the lexical index, rule-based extractors) runs on every committed span; tier 1 (local small models: embeddings, classifiers) by priority; tier 2 (LLM extraction, rendering, checks) by value (checking annex §9.8). A skipped tier never drops text.
2. **Queue order**, within the core's liveness rule (core §9.5: "explicit requests, obligations, retrieval need, consequential reliance and a bounded age-weighted background sweep"):
   1. obligations and consequential reliance (a decision basis, a review obligation);
   2. explicit requests;
   3. first retrieval of an unprocessed span (lazy deepening);
   4. the age-weighted background sweep, with a **reserved share** of processing capacity (**initial default** 20%) so that unpopular spans are not starved.
3. **Checks by consequence.** An interpretation relied on by a decision basis gets two independent extractions and a round-trip check before use. "Independent" means different model identities, preferably of different families, with their shared inputs (the span, the context given, the prompt template) recorded; two calls to one model are not independent. Agreement is an attributed fidelity assessment, not a probability of correctness, and confirms nobody's meaning (D1 F-2); one retrieved more than a threshold number of times (**initial default** 5) gets a round-trip check. Disagreement is recorded as ambiguity, never settled by vote.
4. **Fairness is measured:** queue age by priority class, sweep coverage per month, and the share of first retrievals that returned a shallow result. Under the bound lifecycle workload (§13), every span with an open obligation is processed within a **processing window** (**initial default** 30 days); a span past its window is reported in processing coverage as overdue.

---

## 9. Measuring translation error

### 9.1 References

A **gold set** of permitted real sessions, stratified by language, source kind (agent, human, pasted, tool output) and scope, is annotated by people for: entities and their referents, negation, modality, conditions, quantities with units, times, and nested attribution. Annotation guidelines are versioned; each item is annotated twice and inter-annotator agreement is reported. The gold set is split by time into **development** and **held-out** parts. User corrections and endorsements enter development data only; final scores use held-out data only.

**Planted-fact references.** For plans, passages and answers (§§9.3, 10), a generator may build synthetic episodes around facts it plants, with the questions about them and their correct answers fixed at generation; the generator version, seed and planted facts are recorded with each episode. Such a reference is exact for what was planted and for nothing else: the adjudicator still fixes each request's parts and `k*` (§10.1), and statements about content that was not planted are adjudicated as there. A person audits a random sample of each generator version's episodes (**initial default** 50, with at least one per consequence class and per pilot language) for wrong, ambiguous or leaked answers; a failed audit voids that version's episodes until the cause is fixed and the audit repeated. Planted-fact references measure the mechanism; they do not establish behaviour on real users' sessions (core §15.2), and they do not replace the gold set for extraction rates on real text (§9.2) or the human adjudication of core §15.2.

**Oracle isolation.** Answer keys, planted-fact manifests, generator seeds and adjudication records are **oracle-only**: they are stored apart from the product-visible material of an episode. The adjudicator may use them; the product may not, whether it is producing an evaluated response or running a witness (§10.1), through retrieval, prompts, caches, models or any other input. The D4 evidence specification binds the permitted inputs of every evaluated component and includes a negative case in which a key is deliberately placed in product-visible material and the leak must be detected.

### 9.2 Extraction and resolution

- `ε_x(f)` per field type, as precision and recall, with the **polarity error rate** (negation or modality flipped) reported separately, since it produces confident falsehoods;
- resolution: correct binding, wrong binding and abstention (kept ambiguous) rates per kind of mention (pronoun, definite description, name, quoted speech, pasted content);
- declarations (D1 Definition 16.9): the rate of wrong declared referents in agents' writes, measured on a sample, since declarations are the cheapest route and the one leaned on most (D-103);
- standalone renderings: insertion errors per rendering, and the share of renderings whose stated context omits something needed.

### 9.3 Plans and passages

For held-out questions with exhaustive relevance judgments over a bounded corpus:
- **plan fidelity:** the share of relevant passages that the compiled plan's exact routes match;
- **passage recall** `R_pass` of exact routes alone and of exact routes with similarity proposals;
- **supported-answer error:** the share of answer statements whose cited spans do not support them.

### 9.4 Exact-route agreement

Exact routes are checked against an independent exhaustive reference on sampled plans, including after insertions, deletions, merges and rebuilds. The reference is a separately implemented matcher that follows the analyzer's written specification (normalization, tokenization, n-grams, offsets); sharing an analyzer identity is needed for comparison but does not validate the analyzer itself, so the specification is also tested on fixed examples, including offsets back to the original text and phrases across span boundaries. Any disagreement is a defect, not an error rate.

---

## 10. Evaluating answers (D-111, D-120)

### 10.1 Reference adjudication

**Answerability is judged against the request and its one budget, not against the plan.** Before evaluation, an adjudicator fixes each evaluated request's **parts**: the atomic questions a full answer must settle, `n` of them. Then, with its **own reference budget** (offline, separate from the product's, allowed exhaustive scans of the eligible corpus and human judgment), it determines the request's **jointly reachable count** `k*`: the largest number of parts that **one** response can settle correctly and grounded within the request's effective budget (§7.3), all components shared. It records:
- a **witness**: one such response with its retrieval, run on the product within that budget, settling `k*` parts;
- when `k* < n`, the **reason** the other parts do not fit: no answer exists in the eligible corpus, or settling them as well would exceed a named budget component (`G`'s structure limit included, §7.3).

If the adjudicator can establish neither the witness nor the reason, `k*` is **unknown**. An unknown `k*` is never treated as zero.

### 10.2 Indicators

For each response, count `k_c`, the parts settled correctly and grounded. Each request gets five indicators, which may overlap:

| Indicator | Is 1 when | Needs `k*` |
| --- | --- | --- |
| `wc` | any part is **confident wrong**: the response states something false about it, or presents a limitation as fact | no |
| `useful` | `k_c = n` | no |
| `useful_partial` | `0 < k_c < n` and `wc = 0` | no |
| `au` | `k*` is known and `k_c < k*` | yes |
| `unk` | `k*` is unknown | — |

**Denominators.** `e_wc`, `u` and `u_partial` are means over **all** evaluated requests; an unknown `k*` never removes a known error. `a_u` is the mean of `au` over requests with known `k*`. The share with `unk = 1` is reported and must not exceed `k_max`, or the evaluation is incomplete. Parts left unsettled beyond `k*`, with an honest reason, cost nothing: that is a budget-justified partial answer.

**Worked examples.**
1. *Avoidable partial answer.* Two parts, both fit in one response (`k* = 2`). The response settles part 1 and says part 2 is unresolved: `useful = 0`, `useful_partial = 1`, `wc = 0`, `au = 1`. If all 100 recall requests look like this, `u + u_partial = 100%` meets `u_min` but `a_u = 100%` exceeds `a_max`: **not acceptable**.
2. *Budget-justified partial answer.* Two parts, each the full text of a record needing 2,400 tokens, with a returned-context limit of 4,000 tokens: one response can settle only one (`k* = 1`, reason: returned context). The response returns record A and reports the remainder as budget-limited: `useful_partial = 1`, `au = 0`. It is not charged.
3. *Known error beside an unknown.* 100 decision-basis requests with two parts each. On 96, both parts are settled correctly. On 4, part 1 is confidently wrong and part 2's reachability is unknown (`wc = 1`, `unk = 1`). Then `e_wc = 4%` over all 100, which exceeds `ε_db = 1%`: **not acceptable**, whatever `a_u` is.

### 10.3 Requirements, not a single score

A variant is acceptable only if, for every consequence class and workload family it is qualified for, every requirement of that class holds as decided in §10.6, and, componentwise, the 95th percentiles of measured elapsed engine time and of internal tokens are within the effective engine cap and the internal-token limit, returned context is always within its limit, and the share of budget-limited stops is at most `b_max`; and its context cost (§10.7) is reported for every evaluated task; where the owner has set a per-task ceiling `x_max`, the **exceedance rate** `p_x`, the share of tasks with `X(τ) > x_max`, both in reference tokens, is at most `q_x`, decided like every rate of this section (§10.6).

| Class | Requirements |
| --- | --- |
| Orientation | Misleading-orientation rate (an L0 or L1 line contradicted by the canonical records it summarizes) ≤ `ε_or`; cold-start orientation success (core §15.2) ≥ `o_min` |
| Recall, explanation | `e_wc ≤ ε_class`; `u + u_partial ≥ u_min`; `a_u ≤ a_max` |
| Decision basis | `e_wc ≤ ε_db`; `u ≥ u_db` (partial answers do not count); `a_u ≤ a_max`; every decision-basis answer carries the gaps F-49 requires |
| Mutating command | Wrong-target rate = 0 (any wrong target is a defect, §10.5); refusal rate for commands whose exact target set was reachable within the task budget ≤ `r_max` |

Among acceptable variants, preference uses `U = u + ½ u_partial − λ · e_wc − ν · a_u` with `λ > ν > 0`, so a confident error costs more than an unjustified abstention, and both cost something. The weight ½ on partial answers is a proposal for the owner to set.

**Proposed starting values for the owner to set after calibration and before qualification** (D-120, D-122; §10.6): `x_max` none until calibration shows the cost distribution (§10.7), and `q_x` = 5% once it is set; `ε_db` = 1%, `ε_class` = 3% for explanation and 5% for recall, `ε_or` = 2%; `u_min` = 60% for recall and explanation, `u_db` = 50%; `a_max` = 15%; `o_min` = 80%; `r_max` = 5%; `b_max` = 10%; `k_max` = 5%; `λ = 5`, `ν = 1`. These are placeholders that make the asymmetry concrete, not estimates of achievable performance; §10.6 gives the qualification sizes they would imply.

### 10.4 Scale

**Pilot qualification measures at the pilot envelope only.** Measurements at 10× and 100× it, by adding synthetic growth drawn from the distribution of permitted real sessions, are **optional diagnostics** until a profile claiming that scale is bound; for such a profile, they become its qualification obligations at the corpus steps it claims (§13). The curves reported are passage recall, `e_wc`, latency by component, footprint and purge debt against corpus size.

### 10.5 Defects

A false-negative prune (§3.4), an exact-route disagreement (§9.4), a hidden record in coverage (D1 F-46), a limitation reported as a finding and a wrong target of a mutating command are defects: each stops the variant's acceptance until fixed, whatever its scores.

### 10.6 Calibration, qualification and sample size (D-122)

**Structural requirements are checked case by case.** The defects of §10.5, the rule that a mutating command has no wrong target, the grounding of every answer statement in cited spans, and the gaps F-49 requires of decision-basis answers are deterministic contract checks: each evaluated case passes or fails, and one failure blocks the variant. The bounds below decide only the rates of §10.3.

**Three phases.**
1. **Calibration** uses development episodes and development queries only. The parameters of §§5 to 7 are tuned, the cost models of §7.2 fitted, and each class's rates measured to show what is achievable. The owner then sets the values of §§7.3 and 10.3; each is recorded with the calibration results it was set from, and frozen. The number of variants tried is recorded (§9.1).
2. **Qualification** uses held-out episodes that no calibration step has used, under a **qualification plan** fixed before each attempt: the frozen variant and values, the counted populations below and their sizes, the population and sampling mechanism episodes are drawn from, and the language and workload-family proportions. Each attempt is a new study of fixed size on fresh held-out episodes; an attempt's sample is never enlarged and tested again. If an attempt fails and a changed variant is tried, the episodes already used become development data, and the next attempt uses fresh episodes.

   **One error budget for qualification.** All qualification attempts for the product form one **lineage**, numbered `s` = 1, 2, … across every plan, variant, limit, population, class set, name and reopening in operation (§14). Each attempt is **joint**: its plan declares the class set and the requirements of §10.3 it qualifies, including any requirement for one language or workload family, and every bound of every declared requirement is taken at the attempt's single level `α_s`, from one schedule fixed before the first attempt with `Σ α_s ≤ α`, `α` = 5% (**initial default** `α_s = α / 2^s`: 2.5%, 1.25%, 0.625%, …). The attempt accepts its declared class set only if every one of those bounds passes, and otherwise accepts nothing. If the variant of attempt `s` fails any declared requirement, accepting it means passing that requirement's bound, which has probability at most `α_s` given everything before the attempt; summing over attempts, the probability that the lineage ever accepts a variant failing a requirement it is accepted under is at most `α`, however many attempts are made and however variants, limits and class sets change between them. So the 95% assurance covers the variant finally selected, for every requirement it is accepted under. Each further attempt needs a larger sample, which is the price of trying again; a new plan, a renamed plan or a changed limit never restarts the schedule. Every attempt is reported with the lineage's earlier attempts, and none turns a failed attempt into a pass (core §15.2: "the rule is never relaxed after results").
3. **Operation.** After qualification, confident errors found in real use, through users' corrections and audits, are counted per class. Errors found only through corrections are a **lower bound** on real errors, since unnoticed errors are not counted: operation can reopen a qualified value (§14) but never confirm it. Confirmation from real use needs an audited random sample of real answers, which needs the permission core §15.2 names.

**Counting unit.** The unit of count is an **independently generated episode**, or an independently sampled real session: two units share no generator seed, planted fact or source session. Each counted episode contributes **exactly one** counted request of each class it is counted for, chosen before any response is seen; one episode may carry counted requests of several classes. Requests within one episode are not independent, which is why only one per class is counted. Every other evaluated request is reported at request level and is never qualification evidence.

**Populations.** Each rate is a proportion over a stated population of counted requests of one class:

| Rate | A counted request is indicated when | Population |
| --- | --- | --- |
| `e_wc` | `wc = 1` | all counted requests (as in §10.2) |
| unknown share | `k*` is unknown, or for a mutating command whether its exact target set was reachable within the task budget is unknown | all counted requests |
| `a_u` | `au = 1` | counted requests whose `k*` is known |
| `u`; `u + u_partial` | `useful = 1`; `useful = 1` or `useful_partial = 1` | all counted requests |
| misleading orientation | any L0 or L1 line of the response is contradicted by the canonical records it summarizes | all counted orientation requests |
| cold-start orientation success | the success criterion of core §15.2 holds | counted cold-start orientation requests |
| refusal | the command is refused | counted mutating commands whose reference establishes that the exact target set was reachable within the task budget |
| budget-limited stops | the response stopped at a runtime cap (§7.4) | all counted requests |

A counted request whose membership in a conditional population is unknown is left out of that conditional population only, and is counted in the unknown share, whose bound must meet `k_max`. It stays in every unconditional population with whatever errors, successes and budget-limited stops are established for it (an unknown `k*` never removes a known error, §10.2), and it is never evidence of success for the conditional requirement. A population with no counted request shows nothing.

**Bounds.** For a population of `m` counted requests of which `x` are indicated, the one-sided exact (Clopper–Pearson) binomial bound at the attempt's level `α_s` is used. An error or abstention rate passes only if its **upper** bound is at most its limit (`ε_or`, `ε_class`, `ε_db`, `a_max`, `r_max`, `b_max`, `k_max`); a success rate passes only if its **lower** bound is at least its minimum (`u_min`, `u_db`, `o_min`). A point estimate that meets a limit while its bound does not is reported as **not shown at this sample size**, never as passing. Because an attempt accepts its declared class set only if every declared bound passes, a variant failing any declared requirement is accepted only by passing that requirement's bound. This covers acceptance; it is not simultaneous coverage of every reported interval, and no claim is made for a subset that passed (classes, languages or workload families) unless a later joint attempt declares and accepts it.

**Sizes.** The smallest population whose upper bound meets a limit with `x` indicated requests, at level 5% (a single prespecified study, for reference) and at the default levels of a lineage's first three attempts:

| Limit | 5%, `x = 0` | 5%, `x = 1` | attempt 1 (2.5%), `x = 1` | attempt 2 (1.25%), `x = 1` | attempt 3 (0.625%), `x = 1` |
| --- | --- | --- | --- | --- | --- |
| 1% | 299 | 473 | 555 | 636 | 715 |
| 2% | 149 | 236 | 277 | 317 | 356 |
| 3% | 99 | 157 | 184 | 210 | 237 |
| 5% | 59 | 93 | 110 | 125 | 141 |
| 10% | 29 | 46 | 54 | 62 | 69 |
| 15% | 19 | 30 | 35 | 40 | 45 |

These are **minimum sizes for one error-rate test**, not a qualification budget. The plan sizes every population it makes a claim for, including the conditional ones (`a_u` over known `k*`, refusal over reachable commands) and each language and workload family claimed, planning for `x = 1` (**initial default**) so that a single error does not by itself leave a limit unshowable. Success rates need a margin: a population whose observed rate equals the minimum never has a lower bound that meets it, so they are sized from the rate calibration measured, with the margin stated. At the placeholder limits of §10.3, in the lineage's first attempt, the confident-error tests alone need 555 counted decision-basis requests, 277 orientation, 184 explanation and 110 recall, and the refusal test 110 reachable mutating commands; a claim for each language separately needs these sizes in each. Core §15.2's held-out episodes (200 since D-207), with their scenario categories, baselines and comparative rule, remain required; where a population needs more, supplementary held-out planted-fact episodes (§9.1) are added for it, separately identified, and never replace that coverage.

**When a limit is not shown,** the attempt fails and accepts nothing. The first remedy is a more cautious variant, one that abstains or reports gaps more, still subject to `a_max` and the success minimums; the second is a larger fresh sample in the next attempt. Both are further attempts of the lineage, at its next level. Only the owner may change a limit. A limit changed after a qualification result is seen continues the same lineage at its next level; it is recorded with its reason and the results it was changed after, is reported as set after those results, and a pass at it establishes only the changed limit, never the former one.

**Languages.** Counted episodes are drawn across the pilot languages, English and Chinese (D-121), and mixed-language work, in proportions fixed in the plan. Rates and bounds are also reported per language. A claim for one language separately is made only when the plan declares that language's requirements, which then belong to the joint attempt like any other; otherwise per-language figures are descriptive.

**Worked example.** Decision basis with `ε_db` = 1%, in the lineage's first attempt (level 2.5% for every declared requirement): the attempt uses 555 fresh counted requests. With no confident error the upper bound is 0.66%, and with one it is 0.9998%: the limit is shown. With two it is 1.30%, although the point estimate is 0.36%: not shown. A second attempt, at 1.25%, needs 636 fresh requests, and a third, at 0.625%, 715. A variant whose true rate is 1.01% passes these attempts with probabilities 2.4%, 1.2% and 0.58%; over the whole schedule the chance that any attempt passes it stays below 5% (4.6% over the first eleven attempts, each sized this way).

### 10.7 Context cost (D-133)

**What is measured.** For every evaluated task `τ`: `X(τ)` as defined in §2, every component counted in reference tokens whatever the mode, and `X_mod(τ)` where model tokens are measured; that is, of everything UPMS released for the task: the content, structure part and control envelope of every result from the task's first UPMS call to its end, plus any session-start push (core 6.25 §10.4.2 item 6) attributed to the session's first task; `n_call(τ)`; and `n_comp(τ)`, the compactions the runtime reported during the task. Where the runtime has no channel that reports compactions, `n_comp(τ)` is `unknown`, which is never counted as zero. For every session `σ`, `S(σ)`, the size of UPMS's tool definitions and usage procedure, is reported once as **setup cost**, separately from `X`. `X` counts **release, not consumption** (core §8.2): a result the agent's code repeats or discards counts once, and nothing here measures what entered the model's input.

**How it is reported.** Per consequence class, workload family and language: the median and 95th percentile of `X` and of `n_call`; `n_comp` over the tasks where it is known, with the number of tasks where it is unknown; and `S` per condition; beside the task's indicators (§10.2), for the variant and for its comparison condition (core §15.2), under the same task budget. A variant that settles a task with less context is better only at equal or better outcomes; `X` never offsets a confident error or an unjustified abstention, so it does not enter `U` (§10.3).

**As an acceptance requirement.** Once the owner sets `x_max`, the exceedance rate `p_x` of §10.3 is a rate like the others: the qualification plan declares it for the classes and workload families it applies to, counts one task per class per independent episode, and decides it by the one-sided upper bound at the attempt's level `α_s` in the single lineage of §10.6. It is a per-task ceiling with a bounded exceedance share, not a statement about an observed percentile.

**What may be claimed.** A claim that a variant releases less memory text or causes fewer compactions is made only from `X`, `S` and `n_comp` measured on the same tasks as its outcomes, with the comparison condition and with setup differences stated, and only for the runtime and mode measured. A compaction claim needs `n_comp` known for both conditions. No claim about the model's context or attention is made from `X`, which measures release.

### 10.8 Deciding on paired differences (SC-D205-R3-01, D-207)

**Use.** The comparative evaluation (core §15.2) and the retrieval bench decide on the mean of paired differences between two systems over independent units. Such a difference lies in [−1, 1], is often zero, and may hold rare large losses, so a bootstrap interval cannot certify a bound at the sizes used (SC-D205-R3-01). This section's test can, at any size and for any distribution of the differences.

**Quantities.** Unit `i` of `n` gives the difference `D_i ∈ [−1, 1]` of two systems' scores, computed as an exact fraction. `m` is a margin with `−1 < m < 1`. `X_i = (1 − D_i)/2` lies in [0, 1] and `μ0 = (1 − m)/2` in (0, 1).

**Population and assumption.** The units are drawn independently from one frozen generator and tested **in the order they were drawn**, which is never sorted or chosen by anything about the units. A unit includes running and scoring both systems on it: nothing carries over from one unit to the next (memory, adaptation, judge state). A claim holds for that generator. Units whose independence is not established, such as sessions of one continuing project, give descriptive results only. Under the hypothesis to be rejected, `E[D] ≥ m`, so `E[X_i | X_1, …, X_{i−1}] ≤ μ0`.

**Test of `E[D] ≥ m` at level `α`.** Start with `K_0 = 1`. For `i = 1, …, n`:

```text
a_i = (1/2 + Σ_{j<i} X_j) / i                                   the mean seen so far, with one prior value 1/2
b_i = (1/4 + Σ_{j<i} (X_j − a_{j+1})²) / i                      the variance seen so far, with one prior value 1/4
λ_i = min( 3/(4 μ0), max(0, (a_i − μ0) / (b_i + (a_i − μ0)²)) )   the stake, from earlier units only
K_i = K_{i−1} · (1 + λ_i (X_i − μ0))
```

The hypothesis is rejected, which **shows `E[D] < m`**, when `max_i K_i ≥ 1/α`. Otherwise the result is **inconclusive**, never a pass.

**Why it is valid.** Each factor is at least `1 − 3/4 > 0`, and `λ_i` depends on earlier units only. Under the hypothesis, the expected factor is therefore at most 1, so `K` is a nonnegative supermartingale from 1, and it ever reaches `1/α` with probability at most `α` (Ville's inequality). No assumption is made about the shape of `D`. This is the betting test of Waudby-Smith and Ramdas (arXiv:2010.09686), with the stake above; another stake computed from earlier units only would be valid too, with other power, but a stake is frozen with the study.

**Outcomes of a condition "`E[D]` is below `m`".** Let `R(D, m)` say that the test above rejects, and let `R(−D, −m)` be its mirror, which shows `E[D] > m`. The condition is **shown** when only the first rejects, **refuted** when only the second does, and **inconclusive** when neither or both do. Both can reject in one sequence, since each keeps its maximum; that is then an unreliable sample, not a result.

**What is reported:** the observed mean difference, each condition's outcome, and `max log K` of both tests against their threshold. No interval is reported: a set obtained by inverting these tests on a grid carries no coverage, and no decision needs one. "At its 95% level" (core §15.2) means that the test at margin 0 shows the improvement at the attempt's level, 2.5% on one side for the first attempt.

**Several conditions.** A gate that requires every one of several conditions, each tested at `α`, passes with probability at most `α` whenever any one of them is false. So no correction is applied. Conditions may share units. This bounds false passes only: it does not bound how often some condition is wrongly called refuted, and it is no joint coverage of the reported sets.

**Repeated attempts.** Attempt `s` of a study, under any variant, plan or name, uses fresh held-out units and the level `α_s` of §10.6's lineage (2.5%, 1.25%, 0.625%, …), so that all attempts together falsely pass at most 5% of the time. An attempt's sample is never enlarged. The comparative study and the bench are separate lineages.

**Precision.** Differences and sums are exact fractions. `log K` is accumulated in double precision, and a maximum of `log K` less than `log(1/α) + 10⁻⁹` does not reject.

**Size.** The test needs many units where the systems are close. The planning calculation states, from development data, the chance that the frozen rule passes at the advantages the owner names, at the planned size. It runs before the freeze, and its result never changes a decision after held-out data is used.

**Realized record (O1).** Material: each unit's two scores and difference, the order, `K_i` and `λ_i` per condition, each condition's decision, and the planning calculation's inputs and results. Reader: the owner and the reviewer of a gate. Routine questions: which condition failed, by how much, and which units carry it. Product surfaces: none; these are study records.

---

## 11. Footprint and rebuild estimates

| Component | Steady-state estimate |
| --- | --- |
| Full vectors | `N · d · b` bytes (`d` dimensions, `b` bytes per value) |
| Compressed codes | `N · c` bytes |
| Graph links (HNSW-type) | about `8 · M · N` bytes for degree parameter `M` |
| Identifiers | `8 · N` bytes for 64-bit identifiers |
| Lexical index | `ρ · T`, with `T` the indexed text size and `ρ` measured on the deployment's text (**unverified**) |

**Peak** footprint adds a rebuild copy of each structure rebuilt at once, headroom for the maintenance outputs that may run concurrently (merges, purge rewrites and rebuilds, up to the concurrency bound of §13, each up to its segment's size), staging and replicas. **Rebuild time** is `N / θ` for measured throughput `θ` (spans per second) per structure; re-embedding is `N / θ_embed`. Planning numbers for 1 TB in about 2 KB spans (about 500 million spans) are in design note R3 §3.5; whether full vectors fit is decided against the bound profile's RAM, not the corpus alone.

---

## 12. Latency

Latency is measured by component: plan compilation, engine (segment probes, postings, checks), similarity search, remote inference, source fetch, first-use deepening and release-record commit. The pilot targets of core §14.2 (p95 ≤ 500 ms warm, ≤ 2 s cold, excluding remote inference and source fetch) stay in force at the pilot size. For a larger profile, D-114's target (p95 at most 1 to 2 s on hot tiers) applies to the **engine component** for the workload families named in that profile's binding; this text proposes **1.5 s** for the rare-term, key and bounded-scope families and leaves broad families to report their measured envelope (§13).

---

## 13. Proposed defaults for a larger profile (D-120)

**All values here are proposals for the owner to set**; none binds until a larger profile is bound.

| Item | Proposed default |
| --- | --- |
| Workload families and mix | Exact key or identifier lookup 20%; rare-term lexical 25%; common-term within a bounded scope or time window 20%; semantic recall (similarity with exact routes) 20%; entity and tag facets 10%; broad negatives, many-scope and phrase queries 5% |
| Filter selectivities to measure | Eligible population 100%, 10%, 1% and 0.1% of the corpus |
| Concurrency | 50 concurrent queries; 10 concurrent writers |
| Bulk import | 10 GB per day sustained, in batches, without breaking the single committer's ordering (core §9.1) |
| Degraded recovery service | Within the RTO: the fidelity plane with the latest recovery-log position proven, and exact references (E0); within 24 h: the lexical baseline (E1); within 72 h: structural and similarity routes. Coverage reports what is not yet restored |
| Corpus steps | 100 GB, 1 TB, each qualified separately |
| Lifecycle workload | Deletions of 1% of records per month, spread uniformly across segments, with bursts of 10,000 deletions in an hour; corrections and redactions at 0.5% per month; one re-extraction of the whole corpus per year; one embedding-model change per year |
| Maintenance concurrency | At most 4 concurrent merges, 2 concurrent purge rewrites and 1 rebuild per tier; purge has priority over merges, and nonessential ingestion stops before purge misses its target (core §14.2 disk admission) |
| Purge envelope | Under the lifecycle workload and maintenance concurrency above, every deletion reaches `purged_live` within the 24 h live-surface target; purge debt is measured and reported |

---

## 14. Hand-off to D3, validity and reopening

**D3 must realize** (core 6.21 retrieval annex): atomic publication of segments with summaries, versions and watermarks; a delta buffer or uncovered-delta reporting; per-segment statistics for estimation; runtime caps; the processing queue with its reserved share; separate groups for exact and similarity results; and the measurement hooks of §§9 to 12; and, for core 6.25's modes, the reference unit, `C_ref`, `G_ref` and `E_ref` measured for every result, and `C_mod` where the mode measures model tokens, per-response content and structure limits and the bounded control envelope in tool-mediated mode, release sizes recorded per result and per push, task-level accounting and setup cost for §10.7.

**In regime:** text and structured records up to the size storage permits, with the guarantee of §3 at any size. **Out of regime:** recall of meaning as a guarantee; calibrated probabilities of truth; any score on claims, sources or people.

**Reopen** this text if: a false-negative prune is ever observed; in operation, the lower 95% bound of the confident-error rate found in a class exceeds that class's frozen limit (§10.6); estimate-to-actual cost ratios make budget-limited answers frequent enough that the owner's `u_min` cannot be met; a new route kind (for example graph traversal for retrieval) is proposed; or a profile claims a scale this text has not measured.

**Open questions.**
1. Whether a gold set large enough for stable per-field rates (§9.2) is affordable in the pilot, given that it needs human annotation; answer evaluation can use planted-fact references (§9.1), real-text extraction rates cannot.
2. Whether filter-first similarity search keeps acceptable recall at 0.1% selectivity, or such plans should use exact routes only.
3. Whether the proposed budgets leave decision-basis answers complete often enough at 1 TB.
4. Whether the qualification sizes of §10.6 at the limits the owner sets are affordable to generate and to audit.
5. Whether reference tokens track the bound models' tokens closely enough, per language, for class limits set in reference tokens to leave useful answers; this is measured where a runtime reports model tokens (core 6.25 §14.1, P-11).

---

## Appendix A. Independence and coverage

- **Family:** written by Claude (AI, Opus 5.5), the author of the design note, D1 and the core. Shared blind spots are likely; a reviewer outside the Claude family is required before acceptance.
- **Read directly:** the Codex reviews of 1.0 to 1.3 (`UPMS_Candidate_6_18_Independent_Review.md`, `UPMS_Candidate_6_19_Independent_Review.md`, `UPMS_Candidate_6_20_Independent_Review.md`, `UPMS_Candidate_6_21_Independent_Review.md`) and the Codex reviews of D2 1.4 to 1.6 (`UPMS_D2_1_4_Independent_Review.md`, `UPMS_D2_1_5_Independent_Review.md`, `UPMS_D2_1_6_Independent_Review.md`); decision records D-121 and D-122; design note revision 3, its three Codex critiques, decision records D-101 to D-120, D1 1.16 §§9 and 16 as drafted in 1.17, and the core sections the annex changes.
- **External facts used:** the Bloom-filter false-positive formula and optimum; reciprocal rank fusion's form and conventional `k0`; the approximate HNSW link footprint cited in the Codex critique of revision 1 (Faiss documentation); the exact (Clopper–Pearson) one-sided binomial bound and the union bound over attempts, with the sizes and examples of §10.6 computed from SciPy's beta quantile and binomial distribution functions. None is used as a measured property of UPMS.
- **Realized results:** none produced or run by this text; revision 1.8 relies on Gate 0 probes P-6 and P-11 (`UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md`, `UPMS_Gate0_Probe_P11_OMP_2026-11-06.md`) for what runtimes expose. **Variants:** none evaluated. Every number marked initial default or proposed is a placeholder for measurement or the owner's setting.
