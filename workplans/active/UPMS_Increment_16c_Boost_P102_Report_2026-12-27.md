# UPMS increment 16c · P102 study-tool repairs · 27 December 2026

SSDP 7.2.1, D4 implementation, for Claude review. Bound D4 0.86 and evidence 1.90 with Amendments 1/2/3/4/6, core 6.35, annex 6.33 and profile 0.61 under D-242–D-248. Checked D1 1.22, amended D2 1.18 and bench plan 1.10. [Authority hashes](../../scratch/logs/authority.log)

## Reproductions and repairs

| Finding | Unchanged-tree result and repair |
| --- | --- |
| **F-B79-04** | Repeated writes moved the wrong rate from 1/2 to 1/10. Evidence §6.7 now has unique write and within-write mention IDs checked before drawing and again on the report input. |
| **F-B79-05** | An extra UPMS-only task moved its median from 20 to 11. D2 §10.7 summaries use the declared task/condition roster and matching task metadata. The report names missing and extra IDs by condition and retains the observations. |
| **F-B79-06** | Three zero-atom labels and empty audit files passed. Evidence §6.6 now requires named results for every listed condition and planned size, distinct boundary populations, complete draws and consistent rejection counts and upper bounds, and typed prerequisite dispositions. |
| **F-B79-07** | The isolated revision check accepted profile 0.60 and refused 0.61. Comparative qualification now binds 0.61 and both owner-record hashes. Updated the core, annex and profile citations and the consolidated protection comment. |
| **F-B79-08** | The scorer accepted absence rows without exact/proposal measurements. Caller extras could survive in raw rows, but the report did not require or summarize them. Bench §§4–5 now have frozen query kinds, per-configuration absence counts, and warm/cold component percentiles and denominators by language and kind. Each configuration's class p95 is checked. |
| **F-B79-10** | One unanimous repeat scored 1/3. Evidence §6.6 now has exactly three distinct integer seeds checked by both planner and scorer, with a declared ordered cohort inventory reconciled before power calculation. |

All six reproductions held. [Baseline probes](../../scratch/logs/baseline.log)

Implementation choices for review. Category validation sizes are prospective and cover potentially gating B2 conditions. Shape checks use opposite-sign support for spread, a minority full-loss atom for rare loss, and a mixture containing smaller gains and that loss. Context and planning rosters are supplied before calculation, with custody timing attested externally. Bench null timings denote skipped embedding or reranking. Updated packet formats are in the study README. Changes are confined to the study tools and tests plus this report. `src` **+0 / −0**.

## Verification and limits

All **127** cases across the five whole `tests.test_study_*` modules passed. **35/35** selected single-edit faults died at assertions, including **22** new faults and **13** earlier mutants. All **16** targeted clean controls passed. Study registry **195** anchors valid. `tests/review_mutants.py --check-anchors` found **4,943** definitions and zero invalid anchors. [Tests](../../scratch/logs/study-tests.log) · [Fault assertions](../../scratch/logs/study-mutants.log) · [Repository anchors](../../scratch/logs/review-anchors.log)

Variants were the unchanged B79 tree, its P102 repair, and 35 independent one-edit descendants of the repair used for falsification. Realized results were the synthetic fixtures, boundary checks, report probes and fault outcomes. This envelope covers those input packets only. No socket-blocked study tests. The pinned environment and downloads resolve at `../../../../` in this copy. The full historical mutation matrix, prospective calibration and validation runs, full shortcut check, human audit, live bench and any real study or freeze were outside execution. [File hashes](../../scratch/logs/lineage.log)

## Material findings left open

- **F-P102-01/02.** Duplicate judge items can hide an unused judgment. Duplicate coordination episodes and k* reviews inflate denominators.
- **F-P102-03/04.** Duplicate development pairs can enable a calibration fit and inflate rate counts. Reordered answer keys can change shortcut outcomes without an identity error.
- **F-P102-05.** A first-task push can be charged to the second task when the first task's release stream is unknown. [Five synthetic witnesses](../../scratch/logs/open-findings.log)
- **F-P102-06/07.** Bench secondary recall, nDCG, precision and cost remain unimplemented in this report path. The shortcut prerequisite trusts a digest-bound pass flag without reconciling its cells. These emerged from reading the implementation.
- **F-B79-09** remains the generator blocker pending a new phrase bank and human review. **F-B79-01/02/03/11/12** were routed elsewhere. No other agents ran.

**Recorded tensions.** Searched local active/archive records and semantic history, including S90, B79, D-208 and D1 F-45/F-46. Found the answered SC-D205-R3-01, SC-I16C1-R4 and SC-078-01, open wording F-D207-R3-01, and the recorded empirical independence and binomial applicability limits. Hosted issues, private deliberations and the primary F-LEAD-E2-01 record were not reached.
