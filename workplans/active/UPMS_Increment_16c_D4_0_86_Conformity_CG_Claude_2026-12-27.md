# Increment 16c: the program against annex 6.32 and D2 1.18, piece CG

**Reviewer:** Claude (Opus 5.6). This is the same model family as the authors, so it is **not** an independent review. Not accepted by anyone.
**Texts:** annex 6.32 (SHA-256 `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b`), D2 1.18 (`d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d`), D4 0.86 (`acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb`).
**Program:** the copy given for this piece. No product file was changed.
**Probes:** 11 tests, all ran to the end, about 142 s in all. They print what the program answers; only one of them asserts a result, so "OK" alone proves nothing. The findings rest on the printed answers.

| File | SHA-256 | Tests |
| --- | --- | --- |
| `tests/test_cg_probe.py` | `863ba85083201bf0b5a90908ee08bc68e1dfdef437ab61b4accda198fbdd767d` | 3 |
| `tests/test_cg_probe2.py` | `116fb54d77f4a5eaf9372df7a33ba2a2a9bb8c90adc233cd646a91c3f2474846` | 4 |
| `tests/test_cg_probe3.py` | `23ab26775ddde6c7b193d31823703f3315aa13d65e6bea0a5a284afcb0a7f501` | 2 |
| `tests/test_cg_probe4.py` | `3c79dd1dd98452ddb82556133c4d8c14dab0b7e26d1a6b5c0f98f9cd1095a9e3` | 2 |

**Result:** one `must` (F-CG-01), three `should` (F-CG-02 to 04), three notes (F-CG-05 to 07). No SERIOUS CHALLENGE. F-CG-04 to 06 need an answer from the owner of a text.

## Findings

### F-CG-01 · must · A search for an identifier that stands in a note says that nothing matches

- **Sentence.** Annex R3, early subset: mentions resolve only by "declared referents, and exact identifiers. Every other mention stays unresolved, is shown as unresolved in the plan, and is searched lexically." D4 §10.2 item 2 says the same of "exact identifiers of records, keys, paths and issues".
- **Place.** `search.py`, `compile_request`: every word of 26 characters `a-z2-7` goes to the identifier route and is left out of the words to search. Whether it names anything is not asked. `_identifiers` then finds no target and reports nothing.
- **What happens.** Session, plan, release, job and deletion identifiers have this form, and so can identifiers of other systems. They name no record or key, so they are "other mentions". No fault is needed.
  - Identifier alone: the answer says "No item of the population satisfies the plan at these versions.", total 0 `exact`, nothing skipped. The plan says `resolved_to: identifier`. The note that holds the identifier is listed as a similarity proposal, "not an exact match".
  - Identifier with another word: the identifier is dropped. A note without it is returned as an exact item, and the total counts it.
- **Proof.** `test_1_identifier_in_note_text`: the note holds the identifier; the search gives the absence sentence. Control: the same identifier as a formula finds the note, total 1. `test_mixed_query_and_a_session_id`: two notes share a word, one holds the identifier. The query of word and identifier gives total 2 and puts the wrong note first. Control: the identifier in capital letters, which misses the form, finds the right note alone.
- **Known before?** Reading I-202 says that identifiers are taken out "after deterministic resolution". It does not cover one that resolves to nothing.
- **Smallest repair.** Take such a word out of the phrasing only if it names a record or key that the caller may read; otherwise leave it in the phrasing as unresolved. An unreadable target must look the same as no target. Not built or tested here.
- **Related, no finding.** When the identifier does name a readable record, other notes that cite it are not found by it. D4 §10.2 allows that.

### F-CG-02 · should · Vectors of a second embedding version make every search "partial" and stop the absence sentence for good

- **Sentence.** D4 §10.3 item 4: the similarity route compares with "the published A segments of the plan's embedding version". Annex R6 item 3: the delta is what "no used, published segment of the plan's own version covers". T146 asks for a report of segments "not yet rebuilt". D4 §9.7 item 6 lets the indexer build "any version under evaluation" beside the served one.
- **Place.** `search.py` line 1660 (`cause = "version"`) and `similarity.py` line 260. No job retires the parts: `index_jobs.begin` and `publish` look only at parts of the version being built.
- **What happens.** All spans have vectors of the served version. As soon as one part of the other version exists, each search in that scope says similarity `partial`, one A segment skipped for `version`, and never states absence. This happens when the bench version is built beside configuration 1, and after a change to configuration 2, when the old parts stay. The text errs on the safe side, but it is untrue: nothing was left out.
- **Proof.** `test_a_absence_beside_another_version`: with version 1 alone the absence sentence stands; after version 2 is built it is gone under both configurations. `test_scheduler_after_switch`: after a full rebuild of version 2 the old part is still published and no job is planned.
- **Limit.** The default instance builds one version only, so it is not affected today.
- **Reading.** D4 §9.3, "a segment of another version is … reported unevaluated", can be read to ask for this report. Then D4 needs one sentence.
- **Smallest repair.** Report `version` only for eligible spans that the served version does not cover, and retire the old parts when the new version is complete and adopted.

### F-CG-03 · should · Some counts are called exact although the count was cut

- **Sentence.** Annex R4: "Every count names its unit and its status". RT14: "every count carries its status". D2 §6 item 3: a count that stopped at a cap is a lower bound.
- **Place.** `search.py`, `_memory_result`, lines 3313, 3336 and 3337: `_n(...)` without a status means `exact`.
- **What happens.** (a) `execution.population` is 0 spans, `exact`, when the work budget ended before the scope was read. (b) `interpretation.interpretation_only_matches` counts only the window and is `exact`. (c) By reading: `availability.unavailable_coordination_records` is `exact` when the scan of coordination records was cut. (d) By reading: `n_gram_only_spans`, `und_share` and `confidence_range` have no status.
- **Proof.** (a) `test_2_counts_after_a_cut`: 9 spans exist; the answer says 0 `exact`, beside `skipped: population … work_budget` and a total that is correctly `lower_bound`. The budget was set to 0 for the probe. (b) `test_d_interpretation_only_under_the_cap`: 6 such matches without a cap; with a cap of 2 the answer says 2 `exact`.
- **Weight.** The text for the agent shows neither number, and the total beside them is right. So `should`.
- **Smallest repair.** Give these fields `lower_bound` when their part of the work was cut, as the total and `coordination_records` already have.

### F-CG-04 · should, question to D3 and D4 · The daily processing limit is not kept

- **Sentence.** Annex R9 item 1 and R15: internal tokens stay "within the §14.2 processing limits". D2 §7.3 quotes them: "100 model calls and 1 million input+output tokens per principal per day". D4 §10.6 repeats the reference and says that `T` counts the query-embedding tokens.
- **Place.** None. By keyword I found no counter per principal and day in the source, and no statement in D4, the evidence text or the README that the limit is left out.
- **Proof.** `test_c_more_than_100_embedded_queries`: 103 searches of one principal in one run all got a query embedding (309 tokens). A limit of 100 calls would have stopped the last three.
- **Question.** Is a local query embedding a "model call"? If yes, similarity would stop after 100 searches a day, which is hardly meant. If no, the token limit alone applies, and at 3 to 512 tokens a query it is far away.
- **Smallest repair.** One sentence in D4 §10.6 that local query embeddings do not count against the daily limits in this slice; or a counter per principal and day.

### F-CG-05 · note, routed to D2/D3 · After a change of the embedding version, the finished old vectors are not used

- D2 §5 item 4: "both versions serve until the new one is complete and measured, and each proposal names its version." D4 §9.7 item 1: "a plan uses only segments of its own version." The program follows D4. This is the D2 side of the known point on annex R7.5; both should be settled together.
- Proof: `test_b_switch_before_version_2_is_built`. A note embedded only in version 1 is proposed before the change and not after it. The answer names both of its spans as waiting for embedding, so it is honest.

### F-CG-06 · note, routed to D2/D4 · The queue has no place for a first retrieval, and no processing window

- D2 §8 item 2 orders obligations, explicit requests, "first retrieval of an unprocessed span (lazy deepening)", then the sweep. Item 4 asks for a 30-day window and a report of overdue spans. Annex R9 item 6 takes over the order. D4 §16 has other classes, and neither D4 nor the program names these two. By reading and keyword search only.
- In this slice every span is indexed and embedded without a model queue, so the effect is small. One sentence in D4 §16 that both start with model processing (Slice 2) would do.

### F-CG-07 · note · Configuration 2 only: a language filter hides a chunk that is partly in another language

- D4 §10.3 item 4: "every vector of eligible spans' chunks". D2 §5 item 2: filtering must not lose "eligible neighbours".
- `search.py` line 1754, `eligible`: all spans of the chunk must pass the filter. In `test_a_language_filter_over_a_mixed_chunk`, a note with an English and a Chinese sentence in one chunk is proposed without a filter, and under configuration 1 with the filter `en`. Under configuration 2 with that filter it is missing, and no part of the answer says so.
- The program's rule keeps filtered text out of the excerpt, so it may be the better one. Then D4 should say it and the answer should count such chunks. Configuration 2 is not served by default.

## Constants

"D4" means D4 0.86. All values agree with the text unless the last column says otherwise.

| Constant | Text | Code | Value |
| --- | --- | --- | --- |
| Fusion constant | D2 §6 item 2, D4 §10.3 item 6 | `search.RRF_K0` | 60 |
| Similarity depth `k` | D4 §10.2 item 3 | `search.K` | 50 chunks |
| Page, largest page | D4 §10.3 item 8, core §14.2 | `search.PAGE_DEFAULT`, `PAGE_MAX` | 20, 30 |
| Proposals on a page | D4 §10.3 item 8 | `search.PROPOSALS_MAX` | 5 |
| Candidate cap | core §14.2 (quoted in D2 §7.3), D4 §16 | `search.CANDIDATE_CAP` | 200 |
| Work budget | the same | `search.WORK_BUDGET` | 2 s |
| Class budgets: engine, internal, returned | D2 §7.3 | `search.CLASS_CAPS` | 0.2 s/2,000/1,500; 1 s/6,000/4,000; 2 s/20,000/8,000; 2 s/50,000/8,000 |
| Structure limits | core §14.2, D4 §10.10 | `search.STRUCTURE_LIMITS`, `STRUCTURE_PER_SCOPE` | 2,500; 6,000; 12,000; 12,000; 600 a scope |
| Margin of a re-issue | D4 reading R-36 | `search.reissue_margin` | 5% + 32 |
| Alternatives; tokens of one; tokens of `semantic_text` | D4 §10.1 | `search.ALTERNATIVES_MAX`, `ALTERNATIVE_TOKENS`, `SEMANTIC_TOKENS` | 8; 256; 256 |
| Names of waiting spans | D4 §10.5 | `search.WAITING_NAMES` | 10 |
| First block, largest block | D4 §10.3 | `search.FIRST_BLOCK_ITEMS`, `BLOCK_ITEMS` | 256, 20,000 |
| BM25 | delegated (README, R11-1) | `search.BM25_K1`, `BM25_B` | 1.2, 0.75 |
| Excerpt | not looked up in the texts | `search.EXCERPT_TOKENS` | 40 |
| Shares of the engine time | program only (README I-211 for the first) | `search.UNEXPLORED_SHARE`, `CONFLICT_SHARE` | 0.25, 0.1 |
| Filters of `discover` | D4 §10.7 | `discover.FILTER_TOKENS` | 256 |
| Delta before publication | annex R15 | `index.DELTA_SPAN_TARGET`, `DELTA_AGE_TARGET` | 10,000 spans, 60 s |
| Windows of version 1; chunks of version 2 | D4 §9.7 | `embedding.VERSIONS` | 256/32; 200/256/32, header 48 |
| Prefixes; model limit | D4 §9.7 items 2 and 4 | `embedding.VERSIONS`, `MODEL_LIMIT` | `query: `, `passage: `; 512 |
| Dimensions | D4 §9.6 | `embedding.DIMENSIONS` | 384 |
| Vector cache; background refresh | D4 §9.6 | `segment_cache.DEFAULT_BYTES`, `REFRESH_RECENT_SECONDS` | 4 GiB; 600 s |
| Processing sweep | D2 §8 item 2, annex R15, D4 §16 | lanes and `sweep_share` in `resources.Processing` | 20% at least; place found, share not measured |
| Summary rebuild below a surviving share | D2 §3.5, annex R15 | no constant | 0.7; not needed as read, since a rewrite builds dictionaries from the surviving text |
| Missing declarations | annex R15 | no constant | 1%; a measurement of the qualification, not a rule of the program |
| Daily processing limits | core §14.2, D2 §7.3 | no constant | F-CG-04 |
| Processing window | D2 §8 item 4 | no constant | 30 days; F-CG-06 |

## Sections

"Reading" means that I compared text and code and ran nothing.

| Section | State | How checked |
| --- | --- | --- |
| Annex R1, R2 | conforms | reading |
| R3, early subset | F-CG-01 | probe |
| R4 | F-CG-03 | probe, partly reading |
| R5 | conforms for search: filters and rights before every route and statistic | reading |
| R6 items 1, 2, 5, 6, 7 | conforms | reading |
| R6 items 3, 4 | F-CG-02 | probe |
| R6 item 8 | conforms: pruning stops and the incident is recorded | reading |
| R7.1 to R7.3 | conforms in search and rule extraction; capture side not reached | reading |
| R7.4 | not in this slice | |
| R7.5 | known point, not repeated | |
| R8 | not reached | |
| R9 items 1, 6 | F-CG-04, F-CG-06 | probe; reading |
| R9 items 2, 3 | the time estimate waits for increment 17 (known); escalation only read | reading |
| R9 items 4, 5 | not reached | |
| R10 to R13 | not reached, except the delta limits of R15 | |
| R14 | conforms: counts, units, unexplored parts | reading |
| R15 | see the constants | reading |
| R16 | used as test wording for the rows above; the rest not reached | |
| R17, R18 | nothing that binds the program | reading |
| D2 §§1 to 4 | conforms, except the identifiers of F-CG-01 | reading, probe |
| D2 §5 items 1, 3, 5 | item 1 conforms; 3 and 5 are bench rules, not reached | reading |
| D2 §5 items 2, 4 | F-CG-07, F-CG-05 | probe |
| D2 §6 | order conforms; status of counts F-CG-03 | reading, probe |
| D2 §7.1, §7.2 | predictor and intervals wait for increment 17 (known) | reading |
| D2 §7.3, §7.4 | caps conform; daily limits F-CG-04 | reading, probe |
| D2 §8 | F-CG-06; item 3 is not in this slice | reading |
| D2 §§9, 10 | bench and qualification, not reached | |
| D2 §§11 to 14 | sizes, latency and larger profiles, not reached | |

## Required answers

- **Material findings.** F-CG-01 to F-CG-04. The rest are notes.
- **Realized results.** The 11 probe tests above, on small synthetic notes on one machine that carried other work.
- **Null envelope.** I did not run the project's own test suite, mutants or the reference matcher. I did not test a repair. Rows marked "reading" can hide faults that only a run shows. Not reached: annex R8, R9 items 4 and 5, R10 to R13, most of R16; D2 §§9 to 14; the measured share of the sweep; latency and memory; several readable scopes in one probe; ordering version 2 in a run.
- **Variants.** No product variant and no repair was evaluated. The first form of the probe for F-CG-04 stopped after 22 embedded searches, because the content allowance of the task was used up. The second form gives each search its own task and is the one reported.
- **Recorded tensions with D1 and D2.** Searched by keyword: the README, the reports CA to CE, the draft Amendment 2 of D4 0.86, the increment 11a reviews, and the D4 0.86 readings. **Found:** annex R7.5 against D4 §9.3 (draft Amendment 2, point 1), which F-CG-05 extends to D2 §5; reading R-46 on waiting spans and D1 F-46.3; reading I-202 on the words of a query. **Not found:** any record on F-CG-02, 03, 04, 06 or 07. **Not reached:** the full reviews of D1 1.22 and D2 1.18, and the owner decisions beyond a keyword search.
