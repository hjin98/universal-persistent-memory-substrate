# Slice 1a-core study machinery

16c-1 repair round two · GPT-6.2 Sol (OpenAI) · SSDP 7.2.1. Baseline `e77019a`. Claude Opus 5.5 (Anthropic) integrates and reviews under D-147. The round-two NO-PASS record is `UPMS_Slice_1a_Core_Increment_16c1_Claude_Independent_Review_2.md`, SHA-256 `29fa6b4d787c05f991944ea97764fb40ac67a30cc9426c2d6218579bb818e21c`.

| Main-checkout source | SHA-256 |
| --- | --- |
| Evidence 1.71, D-203 | `b18c1cdfc581bcf6e0239c93c3f32930c9df25fbccc9ac3297da0795b31c8f77` |
| Evidence 1.76, proposed containment of SC-D205-R3-01 | `113e83fd1e31259236171c15553bb638018ddb48f68fad028bbab6bebe574e2f` |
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
| Evidence §6.6 | `register-comparison` and `submit-comparison` in `qualification.py`, `compare` in `analysis.py`, and judge review in `reports.py` |
| Evidence §§6.2, 6.5 and D2 §§7.2, 10.6 | `calibration` in `analysis.py`, `calibration-rates`, `check-freeze` and `lineage-init/enroll/assess` in `qualification.py` |
| Evidence §§6.7–6.9 | `declaration-sample/report`, `retrieval-sample/report` and `coordination-sample/report` in `reports.py` |
| D2 §10.7 and Evidence §7 | `context-report` in `reports.py` and `evidence` in `records.py` |

### Generation and custody

Use `generate INPUT.json NEW_CORPUS_DIR NEW_ORACLE_DIR --questions NEW_QUESTION_DIR --input-manifest NEW_RUN_DIR`. Supply a high-entropy integer `seed` drawn with at least 128 random bits. The program rejects integers shorter than 128 bits. Actual entropy is the seed producer's responsibility. A comparative packet uses `purpose: "comparative"` for the fixed 100-development-episode cohort. For `"bench"` or `"supplementary"`, supply `development`, `held_out: 0` and `category_minimum`. While SC-D205-R3-01 is open the CLI refuses held-out generation. Library fixture generation can exercise the prescribed 100/100 shape in memory.

Corpus, question and oracle stores are disjoint. Keep exact generator input bytes and private seeds in oracle custody. The manifest binds their digest. Each episode has a randomly drawn reproducible project name and an explicit exclusive replay scope key. The replay harness must give that episode its own actual memory scope. Namespaced identities prevent literal ID reuse, while visible subject and value combinations may recur across independently seeded episodes.

For each subject, four dated captures carry prior, proposed, trial and approved statements. The kind-specific body can appear in any stage, with its frame determining which sense applies. Each question part's exact subject or description and its requested field occur together in a capture about that subject. That capture is in the transcript and occurs on a different day from its answer evidence or recorded near miss. The generator verifies locators before publication. Each absent question has an unapproved suggestion for one of several fields on that subject. Present answers retain per-part bundles. Temporal order and cross-session links remain properties of the corpus. In bench mode, the paraphrase target record omits the locator note, and the generator checks the query against the whole target record for shared content words. [Round-two diagnostic results](generator_diagnostics_r2.md) · [Historical round-one diagnostics](generator_diagnostics.md)

#### Comparative corpus limits owed to the study redesign

Claude Opus 5.5's independent round-three review of `ef8cf15` measured these shortcuts on synthetic development data (F-16C1-R3-02).

- Every approved statement alone carries a fixed approval sentence (“That's the entry we agreed to use.” or “后续以这条为准。”). The reviewer's word-count classifier picked the planted fact in **2,486 of 2,486** cases.
- The six absence-only fields appeared in **566 of 566 absent parts** and **0 of 2,405 present parts**.
- A keyword rule adapted to those two cues scored **1.00 in all eight categories**, on captures and on the transcript.
- Always answering “not recorded” scored **1.00 in the absence category**.

The redesign owns these limits. The round-two ceilings covered the shortcuts tested in that round.

Replay user saves through `capture_direct` and agent saves through `upms_save_note` in the bound session. A deletion's `before_save` step requires synthetic-owner preview and confirmation of the resolved earlier capture. Comparative correction questions are recall. Supplementary qualification input can carry correction and deletion requests with exact capture targets in oracle custody. These requests are kept apart from replay saves. The harness maps fixture targets to canonical IDs and records actual outcomes; the generator executes no command.

`plant-audit` produces a Markdown reading sheet and JSON form. Each item lists question, expected values, justifying text and same-subject statements. Full episodes appear once in the episode table. Complete the form and run `plant-audit-result` to record the version disposition. The human audit needs to authorize use of that generator version before an evaluation.

`isolation.launch` takes explicit `protected` roots and an optional role grant through `public` and `allow_public`. Register every private input and result root, including audit sheets and prior run directories. The daemon can be granted the corpus for ingestion. The answer worker cannot be granted that corpus, including indirectly through an allowed ancestor, and receives its context over a pipe or through a dedicated allowed input. Set up approved IPC peers outside the filesystem check. Linux Landlock ABI ≥3 restricts filesystem reads before exec, with no permissive fallback. Oracle payloads, private results and an answer worker's ungranted corpus all have behavioral denial tests.

Under one OS user, stat information, chmod and some signals remain available. A privileged or cooperating process, allowed IPC services acting on behalf of a worker, permitted ptrace, hard links or pre-copied bytes already exposed under an approved root remain outside the filesystem guarantee. The key detector scans structured keys in ordinary JSON and Python form, distinctive identifier/value fields, labeled Q/A, percent and hex encodings, Base64 containers, and two fragments inside prose in either capture order. Legitimate standalone evidence text stays eligible. It can miss semantic paraphrases, arbitrary covert encodings, more than two fragments and short fragments below the matching minimum. Human audit supplies additional inspection.

### Scoring and qualification

**Development only.** SC-D205-R3-01 is open. Comparative and retrieval-bench qualification stay suspended pending the D2 redesign and owner decision. Undefined BCa intervals, including constant differences, are inconclusive. No comparative freeze, held-out confirmation or adoption is enabled under this procedure.

1. `register-comparison` takes a new `root`, the generator's private `generator_record` (`oracle.json`), `settings` with `analysis_use: "development"`, and `b2_applicable` keyed by every development episode. Supply the generator version under `generator_versions["f-plant"]` and the matching master seed under `generator_seeds["development"]`. The program derives its 100-episode roster from the complete generator output and exclusively writes the registration before the result slot exists. A caller-supplied roster or a qualification claim is refused.
2. `submit-comparison` takes `root`, the retained `registration_digest`, and evaluated development `episodes`. It deposits `results.json` once. Use the registered episode and question identities, part counts, budget, B2 fit and repetition seeds.
3. `compare` takes only `root` and reads the registered settings and result slot. It refuses qualification claims and held-out rows. Every output carries the development label and open-issue marker. A favorable calculation reports `status: "development_pass"`. Substituted identities and incomplete full-coverage baselines cannot establish a bound.

The digest binds inputs across program stages. A trusted operator must retain the generator and registration in custody. Filesystem controls do not attest when an external producer observed results or prevent a privileged operator from rewriting all records. The development calculation retains the paired mean, integer bootstrap totals, mid-ranks and full-coverage regression diagnostics. Its computed status has no qualification use.

`check-freeze` validates the nested identities and requires exactly the populations and sizes of the declared scopes. `lineage-init` takes `root`, `schedule` and the previously exposed independence origins. `lineage-enroll` takes `root` and a preregistered `plan` with the freeze, claim scopes, class set and fixed request roster. Generated units require seed and fact identities, and real units require source session identities. `lineage-assess` takes `root`, `number` and evaluated `rows`. It keeps raw JSON and its SHA-256 receipt before starting evaluation. Validation errors consume the attempt. An interrupted assessment with recorded input and no result requires custody resolution, with no alternate-input retry. The caller owns the product-wide lineage and attestations of prior exposures outside that directory.

For `kstar`, supply `parts`, alternative `bundles`, `span_text`, a pinned `tokenizer_path`, the effective `budget`, certified floors and `floor_provenance`. A `Cost` uses `returned_context`, `internal_tokens` and `structure`. `answer_cost_floor` accepts only a certified internal assessment charge and refuses an answer-text C or G charge. The optional `certified_context` provides original `records`, span byte `ranges`, a global token-savings `margin`, and a layout `certificate`. The default C proof floor is zero. A certified layout merges overlapping and adjacent ranges before pinned tokenization and caps the floor by the full-record count. The certificate must include `covers_all_releases: true` and evidence that its margin covers every remaining reduction, including partial bridges and cross-record rendering. An unsupported layout uses a zero context floor. The branch search checks that joint C at complete assignments so boundary merges cannot cause an invalid prefix prune.

The CLI's trusted `--adapter MODULE:SYMBOL` implements `WitnessRunner`. It gets exact identifiers first, followed by its named alternatives. It reports separately measured resources, released spans, grounded parts, and an execution digest. The command journals each started and finished attempt. Malformed adapter responses and adapter errors yield failed constructions, with the earlier attempts retained. Timing failures provide no size proof. A useful lower bound comes from an executed witness. With no witness, the record shows the trivial nonnegative bound and keeps `kstar` unknown.

Other review and report commands preserve the adjudicator, judgment, independent companion where applicable and explicit resolution. The reference matcher for `retrieval-report` is a trusted local adapter. The program must receive all eligible originals and separately recorded exact and similarity groups. Supply `"unknown"` for unavailable context measurements. Context setup and first-task push stay separately attributable.

## Round-two repair map

| Finding | Behavioral control | Mutant |
| --- | --- | --- |
| R2-01 | Validate every part's exact prompt locator in a capture and in the corresponding transcript on another day | `r2_locator_only_in_dialogue` |
| R2-02 | Score individual parts and separate named and described forms. Measure keyword rules on both views and nearest value on the transcript | `r2_parts_collapsed`, `r2_approval_always_last` |
| R2-03 | Varied near misses, undefined constant intervals, and development-only output | `r2_absence_repeated_field`, `r2_absence_near_miss_omitted`, `constant_interval_fabricated`, `r2_compare_label_qualifying` |
| R2-04 | Exclusive enrollment, generated roster, immutable result slot, changed-settings and duplicate-ID cases | `r2_roster_can_be_curated`, `r2_replace_preregistered_results`, `r2_reused_question_identity`, `r2_claimed_qualification_allowed` |
| R2-05 | Comparative recall and qualification-only requests with private live targets | `r2_correction_recall_mislabeled` |
| R2-06 | Reject short master seeds, retain randomly drawn project names and disjoint purpose streams | `r2_short_seed_accepted`, `r1_shared_purpose_seeds` |
| R2-07 | Bilingual kind-specific bodies with several shared forms across status frames | `r2_one_kind_for_all_competitors` |
| F-05 limit | Explicit isolated replay scope for every episode | `r2_fact_scopes_shared` |
| F-11 limit | Whole-record BPE counterexample, zero fallback and required rendering certification | `r2_whole_record_cost_ignored` |

## Proposed readings and handoff

- **Proposed, diagnostic ceilings.** Keep the prior four ceilings, use 75% for each new shortcut, and report every language and form cell. A 100% ceiling on the designated absence category remains descriptive. Any excess belongs to the owner-led corpus redesign. The measured candidate is not adjusted in this round.
- **Proposed, corpus custody.** Share typed locator phrases across both capture and transcript. Preserve pre-results B2 fit as a registration input. Keep exact mutation targets and seeds in oracle custody, and bind episode scope requests before replay.
- **Proposed, proofs.** Clamp a range-derived context floor by the full-record token cost. Use a certified margin for any remaining alternative rendering. The zero-context proof fallback stays available.

SC-D205-R3-01 is sustained in Astra's D-205 round-five review. D2 and the owner own the replacement interval method, sizes and corpus requirements. Corpus diagnostics do not resolve it. The D2 1.7 review's empirical boundaries around episode independence and binomial-model applicability remain open. The launcher requires callers to register the actual corpus and all protected roots. A missing corpus inventory or cooperating IPC peer remains outside its guarantee.

Before freeze, the B0–B2 and answer/replay harness, actual isolated scopes, live product and reference-matcher adapters, human audit and owner values remain due. The **16c-2** product remainder, **16c-3** independent chunker, **16c-4** assembled closure, and **17** retrieval bench retain their scope.
