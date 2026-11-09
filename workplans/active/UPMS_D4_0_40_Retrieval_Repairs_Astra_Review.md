# UPMS D4 0.40 Retrieval Repairs Review (Astra)

**Reviewer:** OpenAI family, Codex AI reviewer; requested model identity GPT-6 Astra.  
**Harness:** Codex read-only tool harness; caller-specified invocation `codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only`. The model identifier was supplied by the caller, not independently inspected.  
**Date:** 9 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1.  
**Independence:** Outside the Claude/Anthropic author family. This review is not blind: I read the previous review and repair histories. Previous OpenAI reviews provide same-family evidence, not independent-family corroboration. No subagents were used.

## 1. Inputs, hashes and coverage

Checkout HEAD: `2955c6607d511f771861629aaa1c2cadd8155ef1`.

All **19 supplied hashes matched**, including the final recheck. No file was written, created, renamed or deleted. No tests, mutants, embedding models or database processes were run. This response is the review record for the caller to save.

Below, `W/` means `workplans/active/`.

### Supplied package

| File | SHA-256 | Check |
| --- | --- | --- |
| `AGENTS.md` | `db8ca5c167c97b8057356786127a194fa64c17938724a665221616100adf8b63` | Match |
| `W/UPMS_D4_0_39_Retrieval_Design_Astra_Review.md` | `88100df977a53a501656e31db7dade6c2b26c907834bc8d0a37d479dfb1359e2` | Match |
| `W/UPMS_Owner_Decisions_Retrieval_Design_2026-11-09.md` | `cc04af7605644fb84b2f22d231a2a05c9bf1880c249603e97341d9af72d2e49f` | Match |
| `W/UPMS_Owner_Decisions_First_Hand_Form_Graph_Route_2026-11-09.md` | `fe1922502c3e6729c72cbec667fede3ad594f1f70db2193782efe402248efdc6` | Match |
| `W/UPMS_Owner_Decisions_Primary_Form_GraphRAG_2026-11-09.md` | `3fe1c85cd8f07c49e4b3cab9558ba0e41b405f0c9fa57d31708591852ee77b1a` | Match |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_39.md` | `346b6f033b83753449e5eb8d9f849f348662d5fbf2eb6b8db04e0739e6db7dbb` | Match |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_41.md` | `0ff28a3629314981820fb417267640ebecefe48694fc8fcbb2ca49f97100ba70` | Match |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_45.md` | `6e5b7f4561b5045642c7cab65b27031f2a9308f8a2ef0c9abbdc643fd7b64c94` | Match |
| `W/UPMS_Retrieval_Bench_Plan_Candidate_1_0.md` | `4b3ba3e8576e9874e3f6200aaffc0a598a5c816ad1807536b85efaf4f2d3ffad` | Match |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_40.md` | `db8e61558475dad297e7327c187e4064ffe9710beda70523134f7a883aa536d1` | Match |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_40_Change_History.md` | `a897a36c5b8bfba8d20748ed615f141fd8ba3b12de057aad57afd261ddae8d48` | Match |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_42.md` | `5aa747e3ddc59fb3ec91d51885dbf454ca423484246fa0ca3eb9a27333eb2665` | Match |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_42_Change_History.md` | `fe317e85b6e178cfdfd5d2351debe157fbb955a7e0800a26ee73179a338843c3` | Match |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_46.md` | `631c32f9e201823196bbb82022ce5ed59ac7c7c67de691d089e9e694b7ef5b35` | Match |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_46_Change_History.md` | `958edd95f87e8b25e35f384e6eaa773e5865945b4bf3c34cd80ae41d4662e136` | Match |
| `W/UPMS_Retrieval_Bench_Plan_Candidate_1_1.md` | `3e6f915f9671d727b42128362741888e2e1d56d293e42056e661bf244fe5fe4f` | Match |
| `W/UPMS_Retrieval_Bench_Plan_Candidate_1_1_Change_History.md` | `7acc1e771b5dc4a06f100e0de97ca77dbdb444f435e72e14c8b62ac4b562600d` | Match |
| `tests/review_mutants.py` | `9115b7fb941ff5896123f241258cbbed12287a3598e38c4ea91081e4af91a559` | Match |
| `tests/review_mutants_result.md` | `5186b14e7f785743163979508520ff5193e484c6bda37fa352c60288e4e4d670` | Match |

### Governing and supplementary inputs

“Match” below means match against the previous review’s recorded hash or the supplied ratification binding. “Observed” means computed here without an independently supplied expected hash.

| File | SHA-256 | Check |
| --- | --- | --- |
| `W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` | Match |
| `W/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Match |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` | Match |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_26_Annex_Retrieval_Scale.md` | `8659f2ce308921939c83c051793f7125894bf7a070d4d5f735de56caea39a7ab` | Match |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_3_Annex_Checking.md` | `e507f9bb72f018e48fe0582ac8a4b22d8a5b8175d787c57a268db2a1de127e51` | Match |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38.md` | `d6e0a9a6e71957140f03df43a02b2e78fc46ca78bc9abbf00a1bbf8e1b88bc7f` | Match |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40.md` | `09d5aab85c2af3112f2990b90e2693274385cd4c16c735d601c62308a040701b` | Match |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_44.md` | `02176730d6c5807efdfe9063eb7901895d6314b14613ae9ff78d760cb8abb5cb` | Match |
| `W/UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` | Match |
| `W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` | Match |
| `W/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` | Match |
| `W/UPMS_Owner_Ratification_D4_0_38_Evidence_1_40_2026-11-08.md` | `38bc907d8766239f0099b80c3c9fa7a778cb627b0e7a1c54ec7ebbfca7a05831` | Match |
| `W/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` | Match |
| `W/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` | Match |
| `history/SEMANTIC_EVOLUTION.md` | `5a1cf5a46aee6068b2d5ebcb51e43201057ce8794839735c353765d88bd78109` | Match |
| `src/upms/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` | Match |
| `tests/test_logged.py` | `4c1577ef6a6ee365ad3cc7416e4a12d6a5a81c9fad9406a4c7f7ebe4514e4e15` | Match |
| `probes/gate0/p7_processors.py` | `408cfde3548e9a38a42b617f68a2dde1c066582bcc29160aba6f2b243634500c` | Observed |
| `probes/gate0/results/p7_threads8.json` | `76bf0b240d5ac92833dffbb5d9424046a7054e1f9b0cfd099706a98d366963ca` | Match |
| `W/UPMS_Review_Request_D4_0_40_Retrieval_Repairs.md` | `a4159d91d524a9c33f5a93d19f5918612515fc930ed8665631c8d6b691f7175d` | Observed |

**Authority clarification:** profile 0.44 remains a **proposal**, as the 8 November ratification explicitly states. D4 0.38 and evidence 1.40 are accepted-current; their companion-profile reference does not ratify that profile.

**Semantic reading coverage:** all substantive repair passages and affected predecessor passages; the bench plan; profile bindings; CH-1–CH-3, Q2-1–Q2-2, PG-1, EXP-1, ORD-1, SRCH-1, TOPK-1, V-30, X27, T165 and affected Appendix B rows; configuration authorization; applicable D1 person-guard clauses, D2 retrieval/selection/evaluation rules, core delegation and pilot constraints, retrieval-annex contracts and checking-annex §9.8. I inspected the mutant’s changed location, `_resolve`, its intended test and the retained run.

**Not read exhaustively:** unchanged specification and evidence clauses, unrelated implementation/test bodies, the rest of D1, later-slice architecture and anonymous-review machinery, dependency internals, model/tokenizer assets, historical test tracebacks or database logs. Historical ledgers were searched selectively. Hashing a file or parsing its change history does not constitute exhaustive semantic review.

## 2. SERIOUS CHALLENGE

### SC-A40-01 — Blocking: the development-selection rule gives incompatible decisions for a cheaper nonwinner

**Owner:** bench 1.1’s proposed evidence procedure implementing D-155; this does not challenge accepted D2 1.11.

**Exact locations:** bench §5 item 1, line 73; consequentially §5 items 2–5, lines 74–77; incorporated through evidence 1.42 §6.10, line 455.

Item 1 requires a variant to improve mean unit `R1` by at least `δ` before replacing the current choice, and says otherwise the current choice stays. It then says that, where variants are within `δ`, the cheaper one wins. It does not restrict this latter rule to challengers that have already cleared the improvement condition.

**Concrete counterexample:**

| Development result | Current choice | Challenger |
| --- | ---: | ---: |
| Mean unit `R1` | 60% | 60% |
| Cost | Higher | Lower |
| Language and latency constraints | Pass | Pass |

With `δ = 2` percentage points:

- the improvement condition and “otherwise” sentence retain the current choice;
- the cheaper-within-`δ` sentence selects the challenger.

If that challenger subsequently passes a fresh held-out confirmation, §5 items 3 and 5 can carry it to adoption without a development recall win. A held-out win does not retroactively establish the development win required by D-155.

The problem is a contradictory decision procedure, not evidence that such measurements have occurred. Choosing the restrictive interpretation would avoid the bad outcome, but the specification must establish that precedence.

The removal step also needs an explicit final check: the complete configuration frozen after removals must satisfy the development adoption conditions against the incumbent. Intermediate stage wins are not that check.

**Bounded repair:**

1. Make development admissibility precede cost comparison.
2. Apply the cost tie rule only among admissible challengers; otherwise retain the incumbent.
3. After component removal, check the resulting complete configuration against the incumbent’s development `R1`, language and resource conditions before freezing it.
4. Include decision-procedure examples distinguishing a cheaper nonwinner from an eligible cheaper winner, and a configuration whose removals destroy its development margin.

No new statistical machinery or upstream relaxation is required.

## 3. Other findings

### F-A40-01 — Blocking: the bench substitutes a class-dependent warm-latency limit for the unchanged pilot target

**Exact locations:** bench §5 item 1, line 73, and items 2–3, lines 74–75; profile 0.46 §2; core 6.26 §14.2, “Retrieval latency”; D2 1.11 §7.3.

The bench permits **2 seconds** for a variant restricted to `explanation` and `decision_basis`, while describing its constraint as core §14.2’s latency target.

Core §14.2 specifies p95 **500 ms warm and 2 seconds cold**, without that class exception. Profile §2 explicitly carries those parameters unchanged. D2’s longer class execution budgets do not themselves replace the pilot’s warm-latency target.

**Concrete counterexample:** a restricted variant has p95 engine latency of 1 second warm and 1.5 seconds cold. It satisfies the bench’s stated 2-second exception, but fails the profile’s 500-ms warm target. Thus the bench’s latency predicate can report compliance for a configuration outside the bound target, irrespective of its recall result.

**Bounded repair:** distinguish the warm/cold performance targets from class execution caps. Apply the unchanged pilot targets, or obtain the appropriate owner decision and reconcile the profile and dependent evidence before using a relaxed target. Freeze and check both warm and cold limits explicitly.

This is a candidate conformance defect, not a contradiction in the accepted parents.

## 4. Repair dispositions

“Closed” below concerns the specified counterexample and its affected documentary surfaces. It does not claim execution of the proposed cases.

| Previous finding | Disposition | Basis |
| --- | --- | --- |
| **SC-A39-01** | **Closed** | D4 §9.7 item 3 partitions at hard boundaries before packing and confines indivisibility to units inside a region. Sections are separate from packing. F-STRUCT and CH-1 include the subsection and fenced-block examples; the embedding identity includes tokenizer and chunker parameters. C-9.7-1–7 carry the repair. |
| **SC-A39-02** | **Closed** | CH-2 compares E1 postings and positions with independently analyzed original/rendered text. It preserves legitimate heading/body postings and introduces a header-only channel marker. D4 §9.7 item 4 and C-9.7-9 require no additional header posting. |
| **F-A39-01** | **Closed** | Speaker/author/addressee metadata is excluded from the header. CH-2 compares identical text under different speakers. D4, R-18, the bench factor and inventory agree. Attribution remains available through provenance. |
| **F-A39-02** | **Closed** | D4 §10.3 step 8, PG-1, T165, C-10.3-11 and the bench all retain the five-proposal ceiling. Three exact hits permit five proposals, with remaining proposals continued. |
| **F-A39-03** | **Open, narrowed** | Configuration 1 now serves initially and configuration 2 is a challenger: the original default-exemption example is removed. The broader requirement that adoption follow a development win remains unresolved because of SC-A40-01. |
| **F-A39-04** | **Closed** | Selection and removals occur on development data; confirmation evaluates one frozen complete configuration. Held-out ablations are descriptive, and any subsequent change requires a fresh freeze and fresh held-out set. SC-A40-01 concerns development selection, not renewed held-out ablation selection. |
| **F-A39-05** | **Closed** | `R1` excludes zero-relevance queries explicitly; absence behavior is separately reported. Resampling uses paired episodes/source sessions with their queries retained together. Zero differences, uncomputable intervals and insufficient relevant independent units produce inconclusive results. |
| **F-A39-06** | **Closed** | CH-1 independently varies embedding-version constituents; Q2-2 distinguishes 256 from 257 reference tokens and names the refusal; CH-3 separately changes rendering and source lifecycle, checking barrier rejection and physical purge. The affected inventory rows are reconciled. |
| **F-A39-07** | **Closed** | D4 scores vectors, takes each chunk’s maximum, then ranks chunks with deterministic ties. TOPK-1 has 70 chunks and duplicate leading vectors. V-30 and C-10.3-6 use the chunk-level reference; X27 retains publication/delta/rebuild coverage. |
| **F-B39-01** | **Closed** | The mutation now occurs after the canonical-row branch. Its anchor is unique. The retained report lists only `test_stale_entry_at_startup_is_voided` as failing for this mutant. Execution remains author-reported. |

## 5. Configuration structure, cases and bench

### Configuration authority and realizability

Specifying two embedding versions and two ordering versions is compatible with core §§14.1 and 17.1. A specified family, its served instance and evidence for that instance are distinct.

D4 §9.7 item 6 now makes configuration 1 the initial served configuration and requires owner ratification of a bench adoption record before serving another. D4 §7.3 reserves configuration changes to the owner’s direct-entry path; §17 requires an attributed, committed configuration revision. ORD-1 and SRCH-1 distinguish default and selected configurations, and existing configuration cases cover the owner/MCP boundary.

These are coherent **written authorization requirements**. ORD-1 supplies configured builds “as a ratified adoption record would set” them; it does not itself demonstrate a realized adoption workflow or live owner-authorization enforcement. No such execution was claimed or performed here.

The repair cases are realizable at their intended boundaries:

- **CH-1:** independently compare chunk boundaries and version isolation. The short nested-heading example now admits two nonoverlapping chunks without violating indivisibility.
- **CH-2:** compare independently computed embedding inputs/outputs and independently analyzed E1 postings. Legitimate original heading terms no longer cause a false failure.
- **TOPK-1:** exercise the production similarity-selection owner with controlled eligible vectors and compare against maximum-per-chunk followed by top-50. Selecting 50 vectors before grouping yields 25 chunks and fails this oracle. Such controlled-vector evidence tests selection, while CH-2 separately tests embedding construction.

### Bench assessment

The incumbent/challenger restructuring removes the original automatic promotion of the new default. Complete configurations are frozen, failed or inconclusive confirmation retains the incumbent, and unspecified configurations require specification/profile revisions.

The fresh-held-out and unit-resampling repairs are sound within the proposed calibration study. I found no remaining authorization to use held-out ablations to choose the served configuration. The bench also does not acquire D2 rate-qualification status merely by using a 95% bootstrap interval; the separate qualification lineage remains applicable.

`R1` now has a defined nonzero-denominator population. Unit averaging and unit resampling are consistent with one another. Absence queries remain visible through exact-group emptiness and proposal counts; these descriptive measures are not substitutes for exact-route correctness cases or qualification of answer behavior.

The remaining blockers are the conflicting development selection instructions and the latency constraint in §§2–3 above.

D-156–D-159 introduce no current-slice conflict: the candidates do not promote derived verbalizations to original text or introduce graph retrieval. Their later-slice statements remain subject to the future D1/D2/D3 revisions and measured adoption those decisions require.

### Readings R-15 to R-19

| Reading | Decision |
| --- | --- |
| **R-15** | **Admissible.** Embedding chunks may differ from the span unit, while exact routes, checks and citations retain spans and their byte ranges. |
| **R-16** | **Admissible.** Asker-written alternatives and semantic text are recorded request inputs to deterministic compilation; they confer no confirmation or permission. |
| **R-17** | **Admissible as same-item deduplication.** A similarity hit can add a route match to an exact item without creating a duplicate proposal. Overlap does not invent exact matches for other spans. |
| **R-18** | **Admissible in its repaired form.** The channel/heading header is processing input with manifest provenance; it adds no E1 posting and no author-identity metadata to ranking input. |
| **R-19** | **Admissible as an explicit incumbent concretization, with a claim limit.** D4 0.38 specified no prefix. P-7’s inspected code uses `query: ` for all embedded text. This supports freezing that convention for the comparison; it does not prove that an implemented D4 0.38 retrieval system used it or establish retrieval quality. A contrary implementation record would require reconciliation as R-19 states. |

## 6. Mechanical reconciliation and retained results

### Change-history replay

Each replacement anchor occurred exactly once. Applying the histories sequentially **in memory**, without writing files, reproduced the successors byte for byte:

| Successor | Edits | Result |
| --- | ---: | --- |
| D4 0.40 | 20 | Exact bytes and SHA-256 |
| Evidence 1.42 | 27 | Exact bytes and SHA-256 |
| Profile 0.46 | 4 | Exact bytes and SHA-256 |
| Bench plan 1.1 | 10 | Exact bytes and SHA-256 |

Appendix B’s reported counts also reconcile:

| Status | Evidence 1.41 | Evidence 1.42 |
| --- | ---: | ---: |
| Covered | 611 | 614 |
| Later-slice | 3 | 3 |
| Not-testable | 22 | 22 |
| Owner-blocked | 3 | 3 |
| Structural | 30 | 30 |
| **Total** | **669** | **672** |

These are evidence-design classifications, not test results.

### F-B39-01 and the mutant report

Static inspection confirmed:

- 47 mutant definitions and 47 report rows;
- every replacement anchor occurs once in current source;
- every reported edit digest matches its definition;
- all 47 rows report kills;
- `d150_startup_contains` reports only the intended startup test as failing;
- the production-source aggregate, computed using the runner’s documented path-and-byte algorithm, is:

```text
432b82a7185028154a38abd3acbb82919888ce96b49d3600a7890f89acb57b15
```

That matches both the retained report and the previous review.

The report states a passing 161-test control on Python 3.12.16 and PostgreSQL 16.15. I did not reproduce it. The report retains neither assertion tracebacks nor a cryptographic binding of the historical test tree. Its execution claims remain author-reported, with the identities and internal consistency checked here.

## 7. Decision

**NO-PASS for D4 0.40 with evidence 1.42, profile 0.46 and bench plan 1.1 as the proposed successors of D4 0.38 with evidence 1.40 and profile 0.44.**

The decision rests on:

1. **SC-A40-01:** the same development outcomes require retaining the incumbent under one sentence and choosing a cheaper nonwinner under another;
2. **F-A40-01:** a 1-second warm result can satisfy the bench’s stated exception while violating the unchanged pilot target.

The original chunking, header-posting, speaker-input, pagination, discriminating-stimulus and top-`k` counterexamples are repaired. The D-150 mutant repair is also closed within the stated evidence limits.

This decision does not revoke accepted D1, D2, D3 or D4 authority, accept a profile, pass Gate 0 or Gate 1a-core, qualify an implementation, or authorize deployment.

## 8. Review disclosures

**Material findings:** SC-A40-01 and F-A40-01. Their counterexamples are deductions from the written contracts, not observed benchmark results.

**Realized results reviewed:** the retained mutant report and P-7’s JSON, with the relevant runner, test and embedding-code passages. P-7 supports its recorded processor measurements; it does not establish retrieval improvement or corpus-scale performance. I produced read-only hash, replay, inventory and static report-consistency results. I ran no product tests, mutants, benchmark, model or database.

**Variants:** I compared predecessor/successor documents, both specified embedding versions and ordering versions, the proposed bench factors, and 47 recorded mutant definitions/results. I executed zero empirical product variants and selected no empirical survivor. The bench reports no variants executed; its eighteen planned evaluations plus removals are plans. Historical experiments and reruns beyond the supplied records remain unknown.

**Recorded tensions searched:** the supplied reviews and decisions, applicable ratifications, the core 6.25 findings ledger, R19/R20 closure record and semantic history. Relevant recorded entries include historical R-17’s closure under F-39, F618-03’s closure through development/held-out separation, and the subsequent ratification dispositions for F621-01, D-148 and D-149. Those entries remain attributed historical dispositions; they do not settle the new bench defects. No external issue tracker or exhaustive historical archive was consulted.

Historical memory was used only for review-binding discipline; current authority and package identities were checked from repository files. All new findings are asserted by this OpenAI AI reviewer. Reconsideration requires a new frozen repair and review of the affected decision rules; no repair was made here.

