# Slice 1a-core study machinery

16c-1 repair round one · GPT-6.2 Sol (OpenAI) · SSDP 7.2.1. The worktree baseline is `eee9807b218a563548ec365e09bfaea7151c9c61`. Claude Opus 5.5 (Anthropic) integrates and reviews under D-147. The independent NO-PASS review is `UPMS_Slice_1a_Core_Increment_16c1_Claude_Independent_Review.md`, SHA-256 `057a6506183fb4d669b80572ac03d43e39c4839ec0370e6032c257de279b1193`.

| Main-checkout source | SHA-256 |
| --- | --- |
| Evidence 1.71, D-203 | `b18c1cdfc581bcf6e0239c93c3f32930c9df25fbccc9ac3297da0795b31c8f77` |
| Evidence 1.73, proposed round-one readings | `451af779bedb7b35c6153ab85e3076de06fdf3b3ce725cb5531360df7f87094f` |
| Retrieval D2 1.14 | `77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a` |
| Retrieval bench plan 1.2 | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` |
| Pilot profile 0.60 | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| Theory–evidence D1 1.22 | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |

## Programs

Run with the pinned offline Python, `PYTHONPATH=src:.`, and `ORT_DISABLE_TELEMETRY=1`. A packet is a JSON object whose fields are the named arguments of the corresponding function. Commands use `python -m tools.study COMMAND INPUT.json NEW_PRIVATE_RUN_DIR` except generation. Tests use `python -m tests tests.test_study_plant tests.test_study_kstar tests.test_study_analysis tests.test_study_qualification tests.test_study_reports`. The mutation driver is `python -m tools.study.mutants --output REPORT.md`. [Behavioral mutation outcomes](mutants_result.md)

| Authority | Commands and owners |
| --- | --- |
| Evidence §§6.1, 6.3, 6.6, 6.9, 6.10 | `generate`, `plant-audit`, `plant-audit-result` in `plant.py`, with heuristic checks in `diagnostics.py` |
| Evidence §6.3 | `detect-leak` and `isolation.launch` |
| Evidence §6.4 | `kstar-inventory`, `kstar`, `kstar-sample`, `kstar-disagreement` in `kstar.py` |
| Evidence §6.6 | `compare` in `analysis.py`, `judge-sample` and `judge-report` in `reports.py` |
| Evidence §§6.2, 6.5 and D2 §§7.2, 10.6 | `calibration` in `analysis.py`, `calibration-rates`, `check-freeze` and `lineage-init/enroll/assess` in `qualification.py` |
| Evidence §§6.7–6.9 | `declaration-sample/report`, `retrieval-sample/report` and `coordination-sample/report` in `reports.py` |
| D2 §10.7 and Evidence §7 | `context-report` in `reports.py` and `evidence` in `records.py` |

### Generation and custody

Use `generate INPUT.json NEW_CORPUS_DIR NEW_ORACLE_DIR --questions NEW_QUESTION_DIR --input-manifest NEW_RUN_DIR`. Comparative packets supply `purpose: "comparative"` and an integer `seed`. The comparative split is 100/100 with at least 10 held-out episodes per category. For `"bench"` or `"supplementary"`, supply `development`, `held_out` and `category_minimum`. Corpus, question and oracle stores are disjoint. Exact generator input bytes live in the oracle store, with their digest in the run manifest. The oracle binds keys, seeds, overlap, episode provenance, per-part bundles and leak decisions. It keeps the original packet of each void episode. The corpus holds only sessions and capture actions. The question store holds prompt text and evaluator metadata. Supply a worker only its approved prompt and task context.

Each episode owns its project namespace. Within it, four different dated sessions present the same subject with a prior value, a proposal, a production or confirmed outcome and a sandbox alternative. Episode duration and fact-count draws retain their uniform ranges. The three language weights apply independently to episodes. Each present correction asks for values the transcript can support. The original statement is its own earlier turn and capture. Orientation and continuation draw from distinct signed sessions. Every answer part has its own bundle list. Roles, scenario value choices and incidental handoff length vary independently of the operative value. Bench structure is assigned across all capture events. The benchmark consumes separate descriptive and identifier queries. The realized chunk crossing rate belongs to increment 17. [All diagnostic scores, ceilings and search lineage](generator_diagnostics.md)

Replay user saves through `capture_direct` and agent saves through `upms_save_note` in the bound session. Dialogue with a null capture remains dialogue. A deletion's `before_save` step requires synthetic-owner preview and confirmation of the resolved earlier capture. The replay harness maps fixture capture IDs to canonical revisions. It records the actual outcome and does not feed the fixture's reference acts to the scripted agent. The generators' absolute comparison inputs and transcript-level historical part keys carry no expected production revision IDs.

`plant-audit` produces a Markdown reading sheet and JSON form. Each item lists question, expected values, justifying text and same-subject statements. Full episodes appear once in the episode table. Complete the form and run `plant-audit-result` to record the version disposition. The human audit needs to authorize use of that generator version before an evaluation.

`isolation.launch` takes explicit `protected` roots and an optional role grant through `public` and `allow_public`. Register every private input and result root, including audit sheets and prior run directories. The daemon can be granted the corpus for ingestion. The answer worker cannot be granted that corpus, including indirectly through an allowed ancestor, and receives its context over a pipe or through a dedicated allowed input. Set up approved IPC peers outside the filesystem check. Linux Landlock ABI ≥3 restricts filesystem reads before exec, with no permissive fallback. Oracle payloads, private results and an answer worker's ungranted corpus all have behavioral denial tests.

Under one OS user, stat information, chmod and some signals remain available. A privileged or cooperating process, allowed IPC services acting on behalf of a worker, permitted ptrace, hard links or pre-copied bytes already exposed under an approved root remain outside the filesystem guarantee. The key detector scans structured keys in ordinary JSON and Python form, distinctive identifier/value fields, labeled Q/A, percent and hex encodings, Base64 containers, and two fragments inside prose in either capture order. Legitimate standalone evidence text stays eligible. It can miss semantic paraphrases, arbitrary covert encodings, more than two fragments and short fragments below the matching minimum. Human audit supplies additional inspection.

### Scoring and qualification

Build the comparative roster from generated questions with `plant.comparative_roster` and one independently determined, pre-results B2 fit decision per held-out episode. Freeze that inventory with question IDs and part counts, seeds, budget and build identities. The `compare` packet takes `episodes`, `freeze_record` and the independently retained `freeze_digest`. Keep the freeze in protected custody. The CLI requires the comparative population of 100 held-out episodes. Result rows carry `episode`, `split`, `context_budget`, `invariants_pass`, category-to-part counts and IDs in `questions` and `question_ids`, and `systems`. Each system has three fixed-seed `outcomes` by category. B2 supplies a `not_applicable_reason` only where the frozen fit decision says the history exceeds budget. Missing rows remain explicit and incomplete. Changed identities, settings and applicability are refused.

The primary is UPMS minus B1, with equal episode weight and equal question weight within each episode. Both the baseline totals and each bootstrap sum use integer scores. BCa uses 10,000 draws with the frozen seed and a mid-rank tie calculation. Interpolate integer order statistics before scaling. The exact endpoint controls the zero comparison. Constant intervals are labeled degenerate. All full-coverage baselines must meet each category's regression bound. Partial B2 has a paired descriptive report on its common episodes. The primary status remains inconclusive when the fixed category minimum or a required result is missing.

`check-freeze` validates the nested identities and requires exactly the populations and sizes of the declared scopes. `lineage-init` takes `root`, `schedule` and the previously exposed independence origins. `lineage-enroll` takes `root` and a preregistered `plan` with the freeze, claim scopes, class set and fixed request roster. Generated units require seed and fact identities, and real units require source session identities. `lineage-assess` takes `root`, `number` and evaluated `rows`. It keeps raw JSON and its SHA-256 receipt before starting evaluation. Validation errors consume the attempt. An interrupted assessment with recorded input and no result requires custody resolution, with no alternate-input retry. The caller owns the product-wide lineage and attestations of prior exposures outside that directory.

For `kstar`, supply `parts`, alternative `bundles`, `span_text`, a pinned `tokenizer_path`, the effective `budget`, certified floors and `floor_provenance`. A `Cost` uses `returned_context`, `internal_tokens` and `structure`. `answer_cost_floor` accepts only a certified internal assessment charge and refuses an answer-text C or G charge. The optional `certified_context` provides original `records`, span byte `ranges`, a global token-savings `margin`, and a layout `certificate`. The default C proof floor is zero. A certified layout merges overlapping and adjacent ranges before pinned tokenization. The branch search checks that joint C at complete assignments so boundary merges cannot cause an invalid prefix prune.

The CLI's trusted `--adapter MODULE:SYMBOL` implements `WitnessRunner`. It gets exact identifiers first, followed by its named alternatives. It reports separately measured resources, released spans, grounded parts, and an execution digest. The command journals each started and finished attempt. Malformed adapter responses and adapter errors yield failed constructions, with the earlier attempts retained. Timing failures provide no size proof. A useful lower bound comes from an executed witness. With no witness, the record shows the trivial nonnegative bound and keeps `kstar` unknown.

Other review and report commands preserve the adjudicator, judgment, independent companion where applicable and explicit resolution. The reference matcher for `retrieval-report` is a trusted local adapter. The program must receive all eligible originals and separately recorded exact and similarity groups. Supply `"unknown"` for unavailable context measurements. Context setup and first-task push stay separately attributable.

## Repair-round evidence map

| Finding | Repair and behavioral anchor | Mutation witness |
| --- | --- | --- |
| F-01 | Exact integer resample totals and real zero-endpoint fixture | `touching_zero_passes` |
| F-02 | Full-coverage regression gate and partial-B2 counterexample | `r1_partial_b2_hides_full_regression`, `r1_full_b2_ignored` |
| F-03 | Earlier source turn and transcript-answerable correction values | `correction_requires_capture_uuid` |
| F-04 | Dated same-subject competitors, descriptive prompts, independent orientation/continuation parts and four-heuristic search | `foils_use_different_subject`, `r1_facts_always_direct`, `r1_facts_always_first_value` |
| F-05 | Run-purpose namespaces, 555 independent units and required seed/fact provenance | `r1_shared_purpose_seeds` |
| F-06 | Fully absent category and measured absence elsewhere | `r1_absence_category_mostly_present`, `rounded_down_absence` |
| F-07 | Frozen episode/question identity, B2 fit, settings and missing-row tests | `r1_question_identity_unbound`, `r1_missing_episodes_ignored` |
| F-08 | Constant positive, negative and null intervals with category minimum | `constant_interval_missing`, `r1_category_minimum_one` |
| F-09 | Mid-ranks, exact ties and both tied baselines checked | `r1_strict_bias_ties`, `r1_some_tied_baseline_enough` |
| F-10 | Shared 100-token evidence, no answer-prose charge | `r1_answer_prose_charged` |
| F-11 | Pinned merged-range floor, default-zero fallback and per-part evidence | `r1_range_merges_ignored`, `tokenizer_undercount` |
| F-12 | Encodings, text around fragments and scope-aware legitimate statement controls | `encoded_key_missed`, `split_key_missed`, `legitimate_fact_voided` |
| F-13 | Nested identity and exact population coverage checker | `r1_missing_nested_build_hash` |
| F-14 | Irrevocable qualification input and explicit witness-attempt journal, exercised with malformed structures and missing time | `r1_witness_journal_omits_start`, `r1_input_digest_recorded_after_evaluation` |
| F-15 | All capture events counted and disjoint bench paraphrases | `bench_structured_share`, `r1_bench_shares_answer_word` |
| F-16 | Fifteen reviewer survivors reapplied as single-change behavioral faults | `r1_` matrix in the mutation report |
| F-17 | Separate questions and corpus, complete protected-root list and role-specific access | `r1_only_first_root_protected`, `oracle_read_access` |
| F-18 | Question-first Markdown sheet, same-subject excerpts and single copy of each episode | `r1_audit_duplicates_transcripts` |

## Proposed readings and handoff

- **Proposed, evidence 1.73.** Apply the round-one brief's full-coverage baseline gate, degenerate intervals and integer mid-rank calculation. The round-one code and controls do not ratify 1.73.
- **Proposed, sampling and evidence.** Every question in the designated absence category has an absent key. Elsewhere take the ceiling of 10% within category and split. Keep the existing stratified sampling and unknown-measurement readings. Use before-results B2 fit and deterministic frozen roster order.
- **Proposed, generator diagnostics.** Record all four heuristic rates and test their ceilings per cell. Question-category metadata remains in evaluator custody. These are corpus diagnostics, with no inference about product benefit, Chinese naturalness under native review or the eventual gate.
- **Proposed, proof and custody.** Use a documented merged-range certification to enable nonzero context floors and check caps against actual witnesses. Register all private roots in the process launcher. Keep qualification inputs and witness attempts even when evaluation fails.

SC-I16C1-01's code implication is implemented under D2 1.14 §§2, 7.3 and 10.1. The agent's own answer is outside UPMS release accounting. The 1.72 change history and proposed 1.73 record the documentary disposition. The D2 1.7 independent review's open applicability concerns about actual episode independence and the binomial model remain empirical boundaries. The 555-unit synthetic check establishes distinct declared identities in the tested stream. It does not establish the fit of the binomial model in a live study.

Before freeze, supply the B0–B2 and answer/replay harness, B2 fit calculation, live product witness and reference-matcher adapters, human audit, judge validation, and owner-set values. The **16c-2** product remainder, **16c-3** independent chunker, **16c-4** assembled closure and Appendix B, and **17** retrieval bench remain with their respective owners.
