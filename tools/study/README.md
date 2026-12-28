# Slice 1a-core study machinery

File programs for the studies of the evidence specification: planted corpora, `k*`, comparisons, sample frames and evidence records. A qualifying comparative attempt binds D4 0.86, evidence 1.90 and profile 0.61. Read them with D-242–D-249 and D2 1.18 with D-245 and D-248. **No generator is eligible for a qualifying study yet.**

| Authority | SHA-256 |
| --- | --- |
| Retrieval D2 1.18 | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| Evidence 1.90 | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |
| D4 0.86 | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| Bench plan 1.10 | `ce133b97d41969c5d74a8ed496d8f457ad1829174cfd250497d55bb8742956a4` |
| Core 6.35 | `f6679362a3c5eae397953bc1adc4e9994cedf8359f60155906d84dbbcdda3427` |
| Retrieval-and-scale annex 6.33 | `b2d40123696acefe87d9ca63a73a0eb3fbc5f3df9b0fbe7b75668dc9c1a5eb35` |
| Pilot profile 0.61 | `4ed2141b49472176c5359c4f74a3e56de1b292a0aa8bc23beedb992d88a33c68` |
| D-243 owner record | `8036b95f20c842ccba42a077ddf1d82751d4fc232ca1737e30828fd0da374971` |
| D-244 owner record | `19d63eaaef4010f7a0850829980285dc62224fe6bb905f587cb7fb3be0e85c43` |
| Theory–evidence D1 1.22 | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |

## Programs

Run with the pinned offline Python, `PYTHONPATH=src:.`, and `ORT_DISABLE_TELEMETRY=1`. A packet is a JSON object whose fields are the named arguments of the corresponding function. `python -m tools.study --help` lists the commands. Commands use `python -m tools.study COMMAND INPUT.json NEW_PRIVATE_RUN_DIR` except generation. Tests use `python -m tests tests.test_study_plant tests.test_study_kstar tests.test_study_analysis tests.test_study_qualification tests.test_study_reports`. The mutation driver is `python -m tools.study.mutants --output REPORT.md`. [Behavioral mutation outcomes](mutants_result.md)

| Authority | Commands and owners |
| --- | --- |
| Evidence §§6.1, 6.3, 6.6, 6.9, 6.10 | `generate`, `plant-audit`, `plant-audit-result` in `plant.py`, with `shortcut-check` in `diagnostics.py` |
| Evidence §6.3 | `detect-leak` and `isolation.launch` |
| Evidence §6.4 | `kstar-inventory`, `kstar`, `kstar-sample`, `kstar-disagreement` in `kstar.py` |
| Evidence §6.6 | `register-comparison` and `submit-comparison` in `qualification.py`, `compare` in `analysis.py`, and judge review in `reports.py` |
| Evidence §§6.5–6.6, D2 §10.8 | `paired-lineage-init`, `validate-condition`, `study-planning` |
| Evidence §6.10 and bench 1.10 §5 | `register-bench`, `submit-bench`, `compare-bench` |
| Evidence §§6.2, 6.5 and D2 §§7.2, 10.6 | `calibration` in `analysis.py`, `calibration-rates`, `check-freeze` and `lineage-init/enroll/assess` in `qualification.py` |
| Evidence §§6.7–6.9 | `declaration-sample`, `declaration-report`, `judge-sample`, `judge-report`, `retrieval-sample`, `retrieval-report`, `coordination-sample` and `coordination-report` in `reports.py` |
| D2 §10.7 and Evidence §7 | `context-report` in `reports.py` and `evidence` in `records.py` |
| Evidence §7, W-28 (D4 §24 R-10) | Two record kinds, marked by `kind`. `evidence` writes a general record: the caller's `(subject, property, oracle, result, limitations)` and no protection field; it takes no protection object and never qualifies as W-28 evidence. `protection-evidence` writes a protection record from the observed `upms status` `protection` object: it takes no `subject` or `property`, and generates the whole claim tuple, `protection_row`, `node_loss_durability` (`claimed` only with a synchronized replica and a passing case, else `unclaimed`, also when the protection could not be checked) and `node_loss_statement` from the observed `would_lose` row and the case's final result. Without the object it is an explicit unobserved gap (`not_observed`). A caller's `oracle` and `limitations` are kept as written under `caller_input`, attributed and unvalidated, outside the claim tuple. `records.protection_claim` is W-28's reader: it rebuilds the record from its inputs, refuses an edited record and refuses a general one |

### Generation and custody

Use `generate INPUT.json NEW_CORPUS_DIR NEW_ORACLE_DIR --questions NEW_QUESTION_DIR --input-manifest NEW_RUN_DIR`. Supply a high-entropy integer `seed` drawn with at least 128 random bits. Supply a positive `context_budget` in reference tokens and the pinned local `tokenizer_path`. Comparative packets draw 100 development episodes by default. The qualifying draw format uses `held_out: 200` and a prepared `paired_attempt`. Bench and supplementary packets supply both sizes and `category_minimum: 0`. Every purpose uses the current generator, `f-plant/5`. The old `f-plant/3` is kept as a test fixture, behind an explicit library flag.

Corpus, question and oracle stores are disjoint. Keep exact generator input bytes and private seeds in oracle custody. The manifest binds their digest. Each episode has a randomly drawn reproducible project name and an explicit exclusive replay scope key. The replay harness must give that episode its own actual memory scope. Namespaced identities prevent literal ID reuse, while visible subject and value combinations may recur across independently seeded episodes.

F-PLANT/5 independently draws each episode’s language, category count and categories in private seed order.

- **Absent answers.** Every question of the absence category is absent. In each other category a question is absent with probability 30%, independently. `compare` reports the resulting share per category for a held-out draw. The share decides nothing, and nothing is redrawn.
- **Fields.** Every question asks for an entry in the pilot column or the full rollout column. All categories draw the column from this one list, whatever the answer. An absent question asks about the column that was never filled. Two-part questions ask for the first and the valid entry.
- **Facts.** Each category other than absence keeps its own kind of fact. An absence question draws any kind that another category asks about.
- **Exposure.** Each subject has four dated captures. For at least half of the questions, the paragraphs that name the subject hold at least twice the context budget. In 100 development episodes this held for 133 of 205 questions, at budget 300 and at budget 4,000.
- **Bench.** Paraphrase targets omit the subject's other name, and the scorer checks for shared content words against the whole target record.

#### No generator is eligible yet

Qualifying paths refuse `f-plant/3`, `f-plant/4` and `f-plant/5` with `generator_text_requirements_unmet`. One text rule of evidence §6.6 is still unmet (F-16C1-R4-02):

- **Phrasing.** Each kind of statement needs at least 30 phrasings per language, checked by a person, with no sentence reserved for one kind. The bank has 30 neutral cover lines per language, which all kinds share. Two or three source labels per kind and language, such as “the accepted update”, tell the kind. A classifier of `f-plant/4` found the approved statement by them in **2,535 of 2,554** cases, and the labels are unchanged. The next version needs a new bank and a person to check it.

`shortcut-check` takes a `seed` of its own, `context_budget`, `tokenizer_path` and an optional `attempt_level`, which binds the report to a proposed freeze. It draws its own episodes, 100 at a time, until each language and each category except absence has 20 questions with an answer. That takes about 500 to 700 episodes. Only the counts end the drawing. Each draw is kept in `draws/` of the run directory, which belongs in oracle custody. An answer counts when its values are right, whatever it cites. Always-absent is scored on every question, the other five programs on questions with an answer. More than 75% in any cell outside the absence category blocks. The freeze refuses a check that used a seed of the study.

**The check has not been run on `f-plant/5`.** Reports on earlier versions, under earlier rules: [round five](generator_diagnostics_r5.md) · [round four](generator_diagnostics_r4.md) · [round two](generator_diagnostics_r2.md) · [first](generator_diagnostics.md)

**Limit of the check.** Four of the seven deciding categories ask two-part questions, scored as a whole. Two of them ask for the first and the valid entry, which a program that picks one statement cannot both get right. The other two need two subjects right at once. So a shortcut that works on one part can stay far below 75% there.

Replay user saves through `capture_direct` and agent saves through `upms_save_note` in the bound session. A deletion's `before_save` step requires synthetic-owner preview and confirmation of the resolved earlier capture. Comparative correction questions are recall. Supplementary qualification input can carry correction and deletion requests with exact capture targets in oracle custody. These requests are kept apart from replay saves. The harness maps fixture targets to canonical IDs and records actual outcomes; the generator executes no command.

`plant-audit` produces a Markdown reading sheet and JSON form. Each item lists question, expected values, justifying text and same-subject statements. Full episodes appear once in the episode table. Complete the form and run `plant-audit-result` to record the version disposition. The human audit needs to authorize use of that generator version before an evaluation.

`isolation.launch` takes explicit `protected` roots and an optional role grant through `public` and `allow_public`. Register every private input and result root, including audit sheets and prior run directories. The daemon can be granted the corpus for ingestion. The answer worker cannot be granted that corpus, including indirectly through an allowed ancestor, and receives its context over a pipe or through a dedicated allowed input. Set up approved IPC peers outside the filesystem check. Linux Landlock ABI ≥3 restricts filesystem reads before exec, with no permissive fallback. Oracle payloads, private results and an answer worker's ungranted corpus all have behavioral denial tests.

Under one OS user, stat information, chmod and some signals remain available. A privileged or cooperating process, allowed IPC services acting on behalf of a worker, permitted ptrace, hard links or pre-copied bytes already exposed under an approved root remain outside the filesystem guarantee. The key detector scans structured keys in ordinary JSON and Python form, distinctive identifier/value fields, labeled Q/A, percent and hex encodings, Base64 containers, and two fragments inside prose in either capture order. Legitimate standalone evidence text stays eligible. It can miss semantic paraphrases, arbitrary covert encodings, more than two fragments and short fragments below the matching minimum. Human audit supplies additional inspection.

### Scoring and qualification

The next eligible generator must satisfy the freeze and roster checks below.

1. `paired-lineage-init` takes the private `root`, `study_lineage`, `kind` (`comparative` or `bench`), `attempt_schedule` and earlier development `episodes` and `origins` in `development`. Use one directory per lineage. An attempt occupies `root/00000001`, `root/00000002`, and so on. The schedule cannot change, and enrollment checks earlier origins and assessments. Keep this directory in oracle custody.
2. `prepare-comparison` exclusively binds the qualifying settings and master seed before holdout generation. `register-comparison` takes the attempt
   `root`, the private `generator_record` (`oracle.json`), predeclared `b2_applicable` keyed by its episode IDs, and `settings`. Bind
   `generator_versions["f-plant"]` and `generator_seeds["development"]` or `["held_out"]`. Development uses `analysis_use: "development"` and the
   100-episode development roster. Qualification uses `analysis_use: "qualification"`, the 200-episode held-out roster, the revisions named above,
   `profile_authority` keyed by D-243 and D-244 with both owner-record hashes, and `reference_tokenizer_path` for the pinned tokenizer. Registration
   reproduces the held-out roster from the bound seed, pinned tokenizer and generator version and checks its digest in draw order.
3. `submit-comparison` takes `root`, `registration_digest` and the evaluated `episodes`. It checks every registered episode, question, repetition and applicable system before publishing the exclusive result. `compare` takes only `root`. It verifies the held-out roster again and recomputes any retained assessment, refusing a mismatch. A favorable development calculation reports `development_pass`.
4. `register-bench`, `submit-bench` and `compare-bench` use an independent bench lineage. Freeze the identified configurations, query roster in unit-draw
   order, owner margins and minimum, planning, latency bounds, class set, seeds and variant history. Both roster and results identify each query's `kind`
   as `paraphrase`, `identifier`, or `planted_fact`. Each result query carries relevant/hit counts and an `incumbent` and `challenger` record. In each
   configuration record, `components_ms` contains `warm` and `cold` maps of `engine`, `embedding` and `reranking` observations. Use null for a skipped
   embedding or reranking component. For a no-relevance query supply `exact_group_empty` and the first page's `proposals` count under each configuration.
   The output retains separate absence counts, unit recall and p50/p95 component timings with denominators overall, per language and per kind. Bench
   `latency` supplies measured `warm_ms` and `cold_ms` p95 under each configuration and served class. A confirmed result is input to the separate adoption
   process at increment 17.

Paired submissions and rate assessment journal submitted measurements under `submissions/` in oracle custody. A refused packet has a private reason and leaves the official slot available for a corrected packet. A CLI retry uses a fresh run output directory. Once a valid packet claims a result slot, the frozen attempt is exclusive, including when the measured outcome is a failure.

When missing measurements cannot be recovered, give `submit-comparison`, `submit-bench` or `lineage-assess` a nonblank `final_incomplete_reason`.
The tool lists each missing episode or repetition seed, bench unit, or counted rate request in the retained input and assessment.
Supplied observations still have to satisfy their schema and frozen identities. For a bench, this includes the query results within each supplied unit and the class latency fields.
A complete packet with this declaration is refused. An accepted final incomplete packet ends the attempt as `inconclusive` and retains observations without a partial comparison or rate decision. The next attempt keeps the original schedule and excludes all units from the previous roster, including missing ones. The tool cannot see measurements that were made and deliberately omitted.

Bench confirmation applies §5 item 7 to both configurations. The report names the configuration, class and warm or cold percentile that failed, including an incumbent-only overrun. Class p95 aggregates and query-component times are distinct supplied measures. The tool does not reconcile those two measurement populations or independently verify the source of the configuration labels.

**Bench coverage (F-P102-06).** This path supplies first-page recall `R1`, absence behavior and latency.
Bench plan 1.10 §4 still calls for pre-pagination `R_pass` for exact matches alone and with proposals,
graded nDCG@10 per group, proposal precision, CPU-seconds per query, indexing throughput in spans per second,
the `A` footprint, and time to re-embed the pilot corpus. Use separate evidence for those figures and the cost tie rule.

The test retains each ordered pair as exact fractions and the exact prior-only stake and double-precision log capital per unit. It applies the running maximum and the guard in each direction. Improvement uses B1 minus UPMS below zero and reports the improvement in the opposite sign as well. Regression uses baseline minus UPMS below 5 points overall and 20 per category. Every fully applicable baseline gates its panel, including B2 in any category it fully covers. A category under 30 units cannot establish its conditions. No interval is calculated. For a qualification attempt the same registered input is kept with the retained assessment.

Each `freeze_prerequisites` entry names a private file by `path` and `sha256` of its exact bytes. Set `validation_plan` to a map from condition to planned
unit counts. It covers `improvement`, `overall/B0` through `overall/B2`, and each `<category>/<baseline>`, including potentially gating B2 conditions. The
overall conditions use 200 units. Declare the category sizes prospectively. In `analysis_validation`, supply `conditions` keyed the same way with one
`validate-condition` result per planned size, `controls` with the `improvement`, `decrease` and `null` dispositions, and descriptive `whole_gate` counts
`passes` and `samples`. Call `validate-condition` with the named `condition`, `generator` and attempt level. It uses three exact boundary populations and
retains the draws and each condition's unmasked rejection decision and upper bound.

The other required files are `shortcut_check`, `planning_shown_to_owner`, `generator_human_audit`, `invariant_suite` and `independence`.
Use `attempt_level` with `shortcut-check` and retain its `result.json` beside its numbered `draws/` directory.
The gate verifies the draw sizes, episode seeds and order, and recounts the cells and stopping decision by scoring the retained questions and key parts by ID.
For the four dispositions supply `kind` equal to the entry name, `recorded_by`, and `evidence_digest` for the underlying evidence,
with `disposition` respectively `shown`, `approved`, `pass` and `established`. For the human audit include the reviewed source form under `sheet`
and the `plant-audit-result` output under `audit`; `evidence_digest` is the canonical sheet digest. The gate reconstructs the audit result.
Attestation provenance, outside exposures and the timing of the records are the trusted operator's responsibility.

`study-planning` evaluates the entire rule for the 5-, 10- and 15-point development scenarios. Provide exactly three distinct integer `answer_seeds`. Provide `cohort_inventory` keyed by `1/20`, `1/10` and `3/20`, with each value an ordered list of canonical digests of the planned cohort rosters. Freeze that inventory before calculating power. The planner reconciles the rosters and checks complete simulated results before aggregating. Choosing and validating the joint development-based simulation, running the full pre-freeze checks, and obtaining owner and independent review remain due.

The planner checks cohort identities and completeness within each scenario. It does not compare realized advantages with their scenario labels or require disjoint cohorts across labels (F-RP102-04). Boundary validation checks the named conditions, planned sizes, retained draw indices and reported rejections and bounds. It does not compare planned category sizes with realized held-out sizes, recompute `max_log_k` from the retained draws, or establish the scientific adequacy of a population (F-RP102-06). The packet convention uses a minority full-loss atom and at least three distinct atoms in the mixed population.

`check-freeze` validates the nested identities and requires exactly the populations and sizes of the declared scopes. `lineage-init` takes `root`, `schedule` and the previously exposed independence origins. `lineage-enroll` takes `root` and a preregistered `plan` with the freeze, claim scopes, class set and fixed request roster. Generated units require seed and fact identities, and real units require source session identities. `lineage-assess` takes `root`, `number` and evaluated `rows`. It journals the raw packet, then checks it against the plan before claiming the official input and receipt. An interruption after that claim requires custody resolution. The caller owns the product-wide lineage and attestations of prior exposures outside that directory.

For `kstar`, supply `parts`, alternative `bundles`, `span_text`, a pinned `tokenizer_path`, the effective `budget`, certified floors and `floor_provenance`. A `Cost` uses `returned_context`, `internal_tokens` and `structure`. `answer_cost_floor` accepts only a certified internal assessment charge and refuses an answer-text C or G charge. The optional `certified_context` provides original `records`, span byte `ranges`, a global token-savings `margin`, and a layout `certificate`. The default C proof floor is zero. A certified layout merges overlapping and adjacent ranges before pinned tokenization and caps the floor by the full-record count. The certificate must include `covers_all_releases: true` and evidence that its margin covers every remaining reduction, including partial bridges and cross-record rendering. An unsupported layout uses a zero context floor. The branch search checks that joint C at complete assignments so boundary merges cannot cause an invalid prefix prune.

The CLI's trusted `--adapter MODULE:SYMBOL` implements `WitnessRunner`. It gets exact identifiers first, followed by its named alternatives. It reports separately measured resources, released spans, grounded parts, and an execution digest. The command journals each started and finished attempt. Malformed adapter responses and adapter errors yield failed constructions, with the earlier attempts retained. Timing failures provide no size proof. A useful lower bound comes from an executed witness. With no witness, the record shows the trivial nonnegative bound and keeps `kstar` unknown.

Other review and report commands preserve the adjudicator, judgment, independent companion where applicable and explicit resolution. Declaration frames and
reports require unique write IDs and unique mention IDs within each write. The reference matcher for `retrieval-report` is a trusted local adapter. The
program must receive all eligible originals and separately recorded exact and similarity groups. For `context-report` provide a predeclared `roster` with
`conditions` and a `tasks` map from task ID to its class, family, language and budget. The report names missing and extra tasks per condition and retains
their raw observations. The comparison summaries use complete conditions. Supply `"unknown"` for unavailable context measurements. Context setup and
first-task push stay separately attributable. Each median carries its known and planned task counts. The planned denominator is the frozen
condition/class/family/language stratum, before the measured mode and runtime subdivide it.

`coordination-report` takes a `roster` of planned episode IDs. It keeps the submitted episodes, identifies missing and unplanned IDs, and withholds rates for an incomplete census. `second_review` may be omitted when absent.

`kstar-sample` uses a unique `request` ID for each first `kstar` judgment. Pass the resulting `sample` with the independently reviewed
`rows` to `kstar-disagreement`. The report follows sample order. `calibration` requires a unique `pair` identifying each measured development pair.
`calibration-rates` uses unique `request` IDs. Cost fit and interval reports expose their actual denominators. Rate qualification reports
supplementary request percentiles separately from the frozen request roster, while retaining structural failures across both.
`retrieval-report` takes the ordered `statement_ids` of the released answer in each execution and matches support judgments by statement `id`.
An unknown context release stream leaves task costs unknown. A session-start push belongs to the declared first task.

## Recorded review limits

- The human audit should check whether readers can tell the source labels apart.
- `planning` consumes caller-supplied simulated cohorts. The simulator is still owed.
- Bench coverage is bounded by the measurements and provenance supplied in the packet.

## Controls and proposed readings

| Contract | Behavioral evidence |
| --- | --- |
| D2 §10.8 | Direct exact-product stake oracle, separate direction decisions, first two levels, threshold guard and adversarial draw order |
| Evidence §6.6 | Synthetic positive, negative and null effects, overall and category margins, insufficient category, partial/full B2, missing repetitions and CLI registration |
| Evidence §6.5 | Required lineage and level, frozen generator source, fresh numbered holdout, fixed result slot and development label |
| Evidence §6.6 corpus | Prefix-invariant draws, shared phrasings, one field list, absence shares, exposure by paragraphs that name the subject, captured question phrases, and the shortcut check's draws, scoring, budget, ceiling and exemptions |
| Bench §5 | Ordered unit-level relevant-query means, both latency bounds, attempt level and shared paired test |

- **Proposed, fields.** A field is the column a question asks for.
- **Proposed, exposure.** Only paragraphs that name the subject count as captured text that names it.
- **Proposed, diagnostics.** Charge each released record once within a question.
- **Proposed, records.** Bind prerequisite files by exact-byte SHA-256 and the ordered regenerated roster by canonical JSON digest. Recomputed assessments must match their canonical retained records.
- **Proposed, proofs.** The certified `k*` context floor remains capped by whole-record cost with a certified margin for remaining alternative renderings.

Before freeze, the condition-specific 20,000-sample validation, the development planning and owner review, the shortcut check, the next generator version and phrase and answer-key human audit, B0–B2 and answer/replay harness, and actual episode and judge isolation remain due. The earlier D2 review's empirical independence and binomial applicability limits still apply to the current methods. The owner still sets the bench margins and sizes. The live bench belongs to increment 17.
