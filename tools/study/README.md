# Slice 1a-core study machinery

16c-1 round four · GPT-6.2 Sol (OpenAI) · SSDP 7.2.1 · baseline `7a5b024`. Claude Opus 5.5 (Anthropic) integrates and reviews under D-147. D-208 supersedes the suspended bootstrap procedure and ratifies these main-checkout inputs.

| Authority | SHA-256 |
| --- | --- |
| Retrieval D2 1.18 | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| Evidence 1.79 | `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |
| D4 0.77 | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| Bench plan 1.10 | `ce133b97d41969c5d74a8ed496d8f457ad1829174cfd250497d55bb8742956a4` |
| Core 6.34 | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| Pilot profile 0.60 | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| Theory–evidence D1 1.22 | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |

## Programs

Run with the pinned offline Python, `PYTHONPATH=src:.`, and `ORT_DISABLE_TELEMETRY=1`. A packet is a JSON object whose fields are the named arguments of the corresponding function. Commands use `python -m tools.study COMMAND INPUT.json NEW_PRIVATE_RUN_DIR` except generation. Tests use `python -m tests tests.test_study_plant tests.test_study_kstar tests.test_study_analysis tests.test_study_qualification tests.test_study_reports`. The mutation driver is `python -m tools.study.mutants --output REPORT.md`. [Behavioral mutation outcomes](mutants_result.md)

| Authority | Commands and owners |
| --- | --- |
| Evidence §§6.1, 6.3, 6.6, 6.9, 6.10 | `generate`, `plant-audit`, `plant-audit-result` in `plant.py`, with `shortcut-check` in `diagnostics.py` |
| Evidence §6.3 | `detect-leak` and `isolation.launch` |
| Evidence §6.4 | `kstar-inventory`, `kstar`, `kstar-sample`, `kstar-disagreement` in `kstar.py` |
| Evidence §6.6 | `register-comparison` and `submit-comparison` in `qualification.py`, `compare` in `analysis.py`, and judge review in `reports.py` |
| Evidence §§6.5–6.6, D2 §10.8 | `paired-lineage-init`, `validate-condition`, `study-planning` |
| Evidence §6.10 and bench 1.10 §5 | `register-bench`, `submit-bench`, `compare-bench` |
| Evidence §§6.2, 6.5 and D2 §§7.2, 10.6 | `calibration` in `analysis.py`, `calibration-rates`, `check-freeze` and `lineage-init/enroll/assess` in `qualification.py` |
| Evidence §§6.7–6.9 | `declaration-sample/report`, `retrieval-sample/report` and `coordination-sample/report` in `reports.py` |
| D2 §10.7 and Evidence §7 | `context-report` in `reports.py` and `evidence` in `records.py` |

### Generation and custody

Use `generate INPUT.json NEW_CORPUS_DIR NEW_ORACLE_DIR --questions NEW_QUESTION_DIR --input-manifest NEW_RUN_DIR`. Supply a high-entropy integer `seed` drawn with at least 128 random bits. For comparative and bench generation, supply a positive `context_budget` in reference tokens and the pinned local `tokenizer_path`. Comparative packets draw 100 development episodes by default. An explicit `held_out: 200` and its prepared `paired_attempt` request the fixed holdout. Bench packets supply both sizes and `category_minimum: 0`. Supplementary rate fixtures retain the legacy generator path. Historical comparative and bench fixture reproduction requires an explicit library flag and is ineligible for the new comparison.

Corpus, question and oracle stores are disjoint. Keep exact generator input bytes and private seeds in oracle custody. The manifest binds their digest. Each episode has a randomly drawn reproducible project name and an explicit exclusive replay scope key. The replay harness must give that episode its own actual memory scope. Namespaced identities prevent literal ID reuse, while visible subject and value combinations may recur across independently seeded episodes.

F-PLANT/4 independently draws each episode’s language, category count and uniformly sampled categories in private seed order. Each subject carries four dated captures. The shared phrase bank supplies 30 English, 30 Chinese and 30 mixed cover lines to each of the approved, proposed, tried, reported and superseded variants. The record source and kind-specific clause supply the statement's role. The before-freeze human audit must review the phrases and their instantiated answers. Pilot and full-rollout fields are drawn independently of absence. Each part's subject and field appear together in a capture and the transcript on another day. Context expansion adds dated handoff details to the captured records for at least half the questions, measured in reference tokens for each subject. Bench paraphrase targets still omit locator notes and the scorer checks shared content words against the whole target record.

`shortcut-check` takes development `pairs`, the declared `context_budget` and `tokenizer_path`. It keeps the six program decisions and part evidence for each whole question. A category/language cell blocks strictly above 75% at 20 or more questions. Smaller cells are reported, and only always-absent in the absence category is exempt. Each program shares the budget over all parts. [Round-four scores](generator_diagnostics_r4.md) · [Round-two scores](generator_diagnostics_r2.md) · [Round-one versions and scores](generator_diagnostics.md)

#### Historical F-PLANT/3 shortcut findings

Claude Opus 5.5's independent round-three review of `ef8cf15` measured these shortcuts on synthetic development data (F-16C1-R3-02).

- Every approved statement alone carries a fixed approval sentence (“That's the entry we agreed to use.” or “后续以这条为准。”). The reviewer's word-count classifier picked the planted fact in **2,486 of 2,486** cases.
- The six absence-only fields appeared in **566 of 566 absent parts** and **0 of 2,405 present parts**.
- A keyword rule adapted to those two cues scored **1.00 in all eight categories**, on captures and on the transcript.
- Always answering “not recorded” scored **1.00 in the absence category**.

These findings bind the historical generator. Round four measured the ratified shortcut suite on the revised generator.

Replay user saves through `capture_direct` and agent saves through `upms_save_note` in the bound session. A deletion's `before_save` step requires synthetic-owner preview and confirmation of the resolved earlier capture. Comparative correction questions are recall. Supplementary qualification input can carry correction and deletion requests with exact capture targets in oracle custody. These requests are kept apart from replay saves. The harness maps fixture targets to canonical IDs and records actual outcomes; the generator executes no command.

`plant-audit` produces a Markdown reading sheet and JSON form. Each item lists question, expected values, justifying text and same-subject statements. Full episodes appear once in the episode table. Complete the form and run `plant-audit-result` to record the version disposition. The human audit needs to authorize use of that generator version before an evaluation.

`isolation.launch` takes explicit `protected` roots and an optional role grant through `public` and `allow_public`. Register every private input and result root, including audit sheets and prior run directories. The daemon can be granted the corpus for ingestion. The answer worker cannot be granted that corpus, including indirectly through an allowed ancestor, and receives its context over a pipe or through a dedicated allowed input. Set up approved IPC peers outside the filesystem check. Linux Landlock ABI ≥3 restricts filesystem reads before exec, with no permissive fallback. Oracle payloads, private results and an answer worker's ungranted corpus all have behavioral denial tests.

Under one OS user, stat information, chmod and some signals remain available. A privileged or cooperating process, allowed IPC services acting on behalf of a worker, permitted ptrace, hard links or pre-copied bytes already exposed under an approved root remain outside the filesystem guarantee. The key detector scans structured keys in ordinary JSON and Python form, distinctive identifier/value fields, labeled Q/A, percent and hex encodings, Base64 containers, and two fragments inside prose in either capture order. Legitimate standalone evidence text stays eligible. It can miss semantic paraphrases, arbitrary covert encodings, more than two fragments and short fragments below the matching minimum. Human audit supplies additional inspection.

### Scoring and qualification

D-208 ends the suspension and answers SC-D205-R3-01. The machinery can read a valid freeze and held-out roster. No study has been frozen or run here.

1. `paired-lineage-init` takes the private `root`, `study_lineage`, `kind` (`comparative` or `bench`), `attempt_schedule` and earlier development `episodes` and `origins` in `development`. Use one directory per lineage. An attempt occupies `root/00000001`, `root/00000002`, and so on. The schedule cannot change, and enrollment checks earlier origins and assessments. Keep this directory in oracle custody.
2. `prepare-comparison` exclusively binds the qualifying settings and master seed before holdout generation. `register-comparison` takes the attempt `root`, the private `generator_record` (`oracle.json`), predeclared `b2_applicable` keyed by its episode IDs, and `settings`. Bind `generator_versions["f-plant"]` and `generator_seeds["development"]` or `["held_out"]`. Development uses `analysis_use: "development"` and the 100-episode development roster. Qualification uses `analysis_use: "qualification"`, the 200-episode held-out roster, the D-208 revisions, and the prerequisite digests (analysis validation, owner-facing planning, human audit, shortcut check, invariant suite and independence). The oracle's generated order becomes the frozen roster.
3. `submit-comparison` takes `root`, `registration_digest` and the evaluated `episodes`. It exclusively deposits the result packet with the exact question IDs, part counts, budget, B2 fit and repetition seeds. `compare` takes only `root`. It verifies and uses the registration draw order, and a favorable development calculation reports `development_pass`.
4. `register-bench`, `submit-bench` and `compare-bench` use an independent bench lineage. Freeze the identified configurations, query roster in unit-draw order, owner margins and minimum, planning, latency bounds, class set, seeds and variant history. A result includes query relevant/hit counts and measured warm and cold p95 per class. Queries without relevant spans do not enter unit means. A confirmed result is input to the separate adoption process at increment 17.

The test retains each ordered pair as exact fractions and the exact prior-only stake and double-precision log capital per unit. It applies the running maximum and the guard in each direction. Improvement uses B1 minus UPMS below zero and reports the improvement in the opposite sign as well. Regression uses baseline minus UPMS below 5 points overall and 20 per category. Every fully applicable baseline gates its panel, including B2 in any category it fully covers. A category under 30 units cannot establish its conditions. No interval is calculated. For a qualification attempt the same registered input is kept with the retained assessment.

`validate-condition` implements the unmasked boundary check of §6.6(b) with exact discrete populations and the planned count and level. It retains every sample’s draw indices and rejection decision, and applies a one-sided 99% exact upper bound. `study-planning` evaluates the entire rule on predeclared simulated development cohorts for 5, 10 and 15 points of advantage. Choosing and validating a joint development-based simulation, running the pre-freeze checks, and obtaining owner and independent review remain due. The digests identify those records. A trusted operator must verify their contents and custody, including outside exposures and when the record was written.

`check-freeze` validates the nested identities and requires exactly the populations and sizes of the declared scopes. `lineage-init` takes `root`, `schedule` and the previously exposed independence origins. `lineage-enroll` takes `root` and a preregistered `plan` with the freeze, claim scopes, class set and fixed request roster. Generated units require seed and fact identities, and real units require source session identities. `lineage-assess` takes `root`, `number` and evaluated `rows`. It keeps raw JSON and its SHA-256 receipt before starting evaluation. Validation errors consume the attempt. An interrupted assessment with recorded input and no result requires custody resolution, with no alternate-input retry. The caller owns the product-wide lineage and attestations of prior exposures outside that directory.

For `kstar`, supply `parts`, alternative `bundles`, `span_text`, a pinned `tokenizer_path`, the effective `budget`, certified floors and `floor_provenance`. A `Cost` uses `returned_context`, `internal_tokens` and `structure`. `answer_cost_floor` accepts only a certified internal assessment charge and refuses an answer-text C or G charge. The optional `certified_context` provides original `records`, span byte `ranges`, a global token-savings `margin`, and a layout `certificate`. The default C proof floor is zero. A certified layout merges overlapping and adjacent ranges before pinned tokenization and caps the floor by the full-record count. The certificate must include `covers_all_releases: true` and evidence that its margin covers every remaining reduction, including partial bridges and cross-record rendering. An unsupported layout uses a zero context floor. The branch search checks that joint C at complete assignments so boundary merges cannot cause an invalid prefix prune.

The CLI's trusted `--adapter MODULE:SYMBOL` implements `WitnessRunner`. It gets exact identifiers first, followed by its named alternatives. It reports separately measured resources, released spans, grounded parts, and an execution digest. The command journals each started and finished attempt. Malformed adapter responses and adapter errors yield failed constructions, with the earlier attempts retained. Timing failures provide no size proof. A useful lower bound comes from an executed witness. With no witness, the record shows the trivial nonnegative bound and keeps `kstar` unknown.

Other review and report commands preserve the adjudicator, judgment, independent companion where applicable and explicit resolution. The reference matcher for `retrieval-report` is a trusted local adapter. The program must receive all eligible originals and separately recorded exact and similarity groups. Supply `"unknown"` for unavailable context measurements. Context setup and first-task push stay separately attributable.

## Round-four controls and proposed readings

| Contract | Behavioral evidence |
| --- | --- |
| D2 §10.8 | Direct exact-product stake oracle, separate direction decisions, first two levels, threshold guard and adversarial draw order |
| Evidence §6.6 | Synthetic positive, negative and null effects, overall and category margins, insufficient category, partial/full B2, missing repetitions and CLI registration |
| Evidence §6.5 | Required lineage and level, frozen generator source, fresh numbered holdout, fixed result slot and development label |
| Evidence §6.6 corpus | Prefix-invariant draws, shared phrasings, both field verdicts, exact pinned-token exposure, whole-question shared budget, ceiling and exemption controls |
| Bench §5 | Ordered unit-level relevant-query means, both latency bounds, attempt level and shared paired test |

- **Proposed, wording and absence.** A source label carries the evidential role and each neutral cover sentence is shared across roles. The requested lane and absence are independent fair draws. A realized held-out absence-share shortfall cannot pass, and the cohort is retained. The ratified instructions combine a finite absence floor with independent draws and do not specify an explicit absence-shortfall disposition, as they do for category counts. This is a possible Serious Challenge at evidence 1.79 §6.6 if it means a generator guarantee on every finite draw. Refer it to D2/D4 before a freeze.
- **Proposed, context diagnostics.** Measure subject exposure by summing reference-token counts of matching captured records. Charge each released record once within the question. The check uses the strict ratified threshold and makes no inference about untested shortcuts.
- **Proposed, records.** Use exact keyed pairs and preserve the qualification and bench schedules in different directories. Freeze prerequisite digests point to private evidence under trusted operator custody. Retain the exact emitted stake and log capital, using the allowed double-precision representation of capital.
- **Proposed, proofs.** The certified `k*` context floor remains capped by whole-record cost with a certified margin for remaining alternative renderings.

Before freeze, the condition-specific 20,000-sample validation, the development planning and owner review, the phrase and answer-key human audit, B0–B2 and answer/replay harness, and actual episode and judge isolation remain due. D2 1.7's empirical independence and binomial applicability limits remain. The owner still sets the bench margins and sizes. Product remainder, reference chunker, assembled closure and live bench remain with **16c-2**, **16c-3**, **16c-4** and **17**.
