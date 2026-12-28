# UPMS increment 16c · P102 report 2 · 27 December 2026

SSDP 7.2.1, D4 implementation, for Claude review. Authority and scope follow the [first P102 report](UPMS_Increment_16c_Boost_P102_Report_2026-12-27.md). `src` **+0 / −0**.

**F-P102-01/02/03/04/05/07.** The accepted P102 tree reproduced all six. Reports now share an identity index, match question and part keys by ID, and reserve the session-start push for the first task even when its stream is unknown. The shortcut prerequisite replays the retained draws and reconciles their ordered identities, scored items, cells, stopping point and disposition. [Baseline](../../scratch/logs/p102r2-baseline.log)

### Input audit

Rows group entry points with their readers. “Packet” means the trusted operator supplies the prospective or product-captured population.

| Function or entry point | Identity and order | Count and completeness |
| --- | --- | --- |
| `main`, `parse_packet`, `unique_index`, `read`, `write` | Unique JSON fields, array order retained, CLI byte digests | Exclusive output, entry point checks packet inventory |
| `_generate`, `episodes`, `episode_pairs`, `write_stores` | Seeded split/draw order, public episode ↔ oracle | Split counts, one version, separate stores and void results |
| `question_keys`, `_episode_questions`, `validate_question_locators`, `roster_entry`, `development_roster` | Question/part/capture IDs, public order, episode/category IDs | Exact key/part/B2 coverage, transcript text and dates |
| `audit_sheet`, `audit_markdown`, `audit_result` | Unique episodes/items, sheet manifests and public order | Size, class/language coverage, complete dispositions; Markdown displays the sheet |
| `check_leaks`, `separate`, `launch` | Unique question/key IDs, stable payload locations, explicit roots | Scans supplied material, denies ungranted roots; no independent corpus census |
| `measure`, `_scores`, `_capture_pairs`, `_shortcut_items`, `shortcut_check`, `verify_shortcut_report` | Episode/key/part IDs, transcript order, seed order and retained digests | Counts and outcomes from retained draws through first sufficient coverage |
| `declaration_sample/report`, `judge_sample/report`, `adjudication`, `stratified` | Write/mention or item/part IDs, distinct adjudicators, sample order | Declared draw sizes/strata, exact judgment coverage, visible resolutions |
| `retrieval_sample/report`, `coordination_sample/report` | Episode/question/span/statement and episode/act/record IDs; release order and one-to-one links | Exhaustive relevance, released statement roster, coordination census; optional second reviews counted visibly |
| `context_report` | Condition/task/session/release IDs, fixed first task and budget | Roster gaps named, known/unknown counts, only complete condition rosters enter summaries |
| `_kstar`, `inventory`, `bound_span_costs`, `ContextFloor`, `adjudicate`, `integer_candidates`, `_witnesses` | Parts, eligible spans, certified ranges, distinct bundles, exact construction first, duplicate attempts marked | Complete inventories declared by adapter; budgets and proved versus unknown cardinality checked |
| `second_sample`, `disagreement` | Request ID, frozen first judgment and sample order | Stratified 20%, exact second-review coverage |
| `calibration`, `calibration_rates` | Unique pair/request IDs, development split | Observed population, valid measurements/exclusions, actual fit and ratio counts |
| `paired_condition`, `comparative`, `_assess`, `_compare`, `_episode_scores`, `planning` | Unique units, roster draw order, outcome parts and three seeds, ordered cohort digests | Missing results named or refused, gating counts and complete simulation cohorts |
| `initialize_paired_lineage`, `_paired_history`, `freeze`, `prepare_comparison`, `comparison_draw_plan`, `register_comparison`, `comparison_registration`, `submit_comparison` | Lineage/origins, attempt order, generator and result bindings | Schedule and frozen scopes, exact preregistered cohort, exclusive results |
| `validate_condition`, `_check_boundary_result`, `_check_analysis_validation`, `_freeze_prerequisites` | Condition/size/level, replayed draw indices, file digests, reconstructed shortcut and audit | Three populations, ≥20,000 draws each, counts and bounds, typed dispositions |
| `Lineage.initialize/enroll/assess/_evaluate`, `_measure`, `_structural` | Request/episode/class/origin IDs, fixed numbered plans and receipts | Roster for rates and resource percentiles; supplemental percentiles separate, structural failures retained throughout |
| `register_bench`, `bench_registration`, `submit_bench`, `bench_comparative`, `_bench_result` | Configuration/episode/query IDs, frozen unit/query order | Missing units named; recall, absence and latency checked. Class p95 aggregates supplied externally |
| `evidence`, `protection_evidence`, `validate`, `protection_claim` | Named claim, observed protection row, reconstructed record | Execution, failpoint and mutant dispositions; caller evidence attributed |

**Material findings.** Fixed additional paths for JSON shadowing, skipped audit/judgment rows, duplicated released statements, reordered captures and validation draws, repeated witnesses and diluted resource percentiles. **F-P102-06** remains open. The README names the missing bench figures. **F-B79-09** still blocks qualification. Product instrumentation, genuine chronology and external attestation custody remain operator evidence. No other agents ran.

**Verification and variants.** 144 tests across all five whole study modules passed. 40/40 selected one-edit faults died at assertions, including 31 new and nine earlier mutants. All 25 targeted clean controls passed. Study registry 226 anchors valid; repository anchor check 4,943 valid. Variants were the accepted P102 tree, this repair, and 40 independent one-edit descendants of this repair. [Tests](../../scratch/logs/p102r2-study-tests.log) · [Faults](../../scratch/logs/p102r2-mutants.log) · [Anchors](../../scratch/logs/p102r2-review-anchors.log) · [File hashes](../../scratch/logs/p102r2-lineage.log)

**Realized results and null envelope.** Synthetic packet and fixture outcomes only. No socket-blocked tests. The full historical fault matrix, full shortcut qualification, live bench, human audit and actual study/freeze were outside execution.

**Recorded tensions.** Rechecked local D1 F-45/F-46, D2 §§7.2/10.6–10.8, evidence §§6.3–6.10 and D-208, S90 and B79. SC-D205-R3-01, SC-I16C1-R4 and SC-078-01 are answered; F-D207-R3-01 and independence/binomial applicability limits remain. Hosted issues, private deliberations and primary F-LEAD-E2-01 were outside reach.
