# P8 and P10 merged review · 25 December 2026

**NO-PASS overall.** SSDP 7.2.1, D4 review by Sol of the supplied B8 export and Claude-authored work. Material findings from my reading and tools follow. No agents participated.

## Findings in order of user impact

**F-B8-01 · High · A disputed key can end another task’s context.** I extended the TE-02 fixture to 12 open commitments on one key, a separate commitment and a checkpoint. I followed continuations beyond the last retrieval hit. Both index and excerpt ended with `budget_limited`, `page_over_limits` and no body. In each walk **13 hub lines remained** at the last successful page. The ordinary test passes because it stops when the hits have been seen (8d:1017).

`overview.assemble` (601) selects coordination across readable scopes even with a task filter. A line carries up to eight named peers plus sources, repeated in structured and text forms. Halving names at 986 shrinks only retrieval. In `pack` (870–937) a hit can advance while the hub stays put. After hits run out the first unsent line must fit alone. If that fails, later lines are unreachable. A different checkpoint objective changes the hits but still reaches that same hub. I reproduced terminal refusal and traced the unrelated task statically. I found no infinite loop on a fixed snapshot. The all-eight context mutant exercises hit size only.

**Shortest repair.** Shrink hub conflict names in both forms, add displaced peers to omitted and unknown counts, preserve attribution and authorization dependencies, and measure the single-line page. If still oversized, emit a bounded locator with conflict qualifications and expansion, advancing once. Test an unrelated task and a later unrelated line through exhaustion. L1 alone cannot enumerate beyond the same eight-peer cap.

**F-B8-02 · High · Cancelled work runs again with a live key.** `lexical.statement_deadline` (208–226) uses the smaller of two timeouts, then labels every PostgreSQL `QueryCanceled` as a key timeout. `index.renewing` (428–442) retries that reason without consulting expiry. A synthetic cancellation with clock 1, deadline 60, expiry false and no work stop ran [ordinary, fresh] and returned the second success. A shorter existing timeout takes the same path. E2 also checks *any* retained version for expiry, so an unrelated stale version can qualify a generic key failure. Preserve cancellation unless the active lease caused it. Bind expiry to the failing lease and test both cases.

**F-B8-03 · High · A batch can use a key after expiry.** E1 takes raw bytes at `index.py:678`, checks digests, decodes summary and statistics and keys the query before checking again at 691. E2 reuses one byte string for three decodes and the term lookup (`e2.py:181–191`). Pause after the first decode until expiry. The next decode still receives the old key. Discarding the result cannot undo that use. Check immediately before each protected operation and retain the final check. This is a source trace. The passing stepped-clock test jumps only at clock reads. Add a jump *between* decodes.

**F-B8-04 · Medium · The scratch test contradicts Amendment 8.** Schema through 40 missing 36 raises `schema_unsupported` in the shared registry before the first migration. Real restore rejection passed. `test_restore.py:502–519` expects success, so its comparison never runs. My scratch-only substitution of 43 without 41 passed the comparison and current-schema check. Use that admitted branch for success, assert pre-load refusal for the hole on both paths, and keep a later-row rejection witness. The two scratch mutants lack a passing intended control. Test the launcher path separately. Its anchor check returns at the verified cut before the ordinary scratch path’s later migrations.

## Answers

| Question | Verdict | Evidence and limits |
|---|---|---|
| 1 · Renewal | NO-PASS | F-B8-02/03. One retry per helper call, one vector renewal per stalled row. The scan resumes by offset and checks epoch and work stop. E1, E2, vector expiry and release after a barrier or rights change passed. I found no duplicate publication or barrier escape in the examined paths. |
| 2 · Quota | PASS | At one snapshot every scoped sum selects a subset of the global rows. Event uses EXISTS, so it cannot multiply rows. Migrations 1, 12 and 15 enforce nonnegative event, coordination and key-entry bytes and positive paired reservations. Both sums ignore null reservations. Commit serialization and capture.py:744 recheck the final payload. Concurrent, foreign-scope and fast-path checks passed. Full sums still grow with row count. |
| 3 · Text | NO-PASS | F-B8-01 defeats the every-page claim. I found no authored quotation or line escape in the reviewed search, context, evidence, history, offers, checkpoint, deletion preview, CLI and MCP paths. Forgery, named and unknown peers, checkpoint and offer probes passed. Context adds unnamed JSON peers to both applicable text counts. Checkpoints distinguish own classes from the cited union. The hub failure also compromises the suggested route to further rivals. |
| 4 · Context | NO-PASS | F-B8-01. Require progress and exhaustion of both hub and retrieval, including records beyond the disputed key. |
| 5 · Archives | NO-PASS | F-B8-04. The merged registry correctly rejects the hole. Per-target earliest uncovered purge and branch admission passed. The pause is clamped and time rechecked after waking. A running migration may still finish late. |
| 6 · Existing expectations | PASS | I found no weaker P10 demand. Excerpt and size oracles account for JSON quoting. The checkpoint retains the success check and distinguishes two sets of classes. The rival check adds identities and remainder. Its stopping rule leaves hub completion untested. |
| 7 · T4 corrections | PASS within stated corrections | BK-11 checks a returned excerpt beyond the echoed plan. TE-02 compares ordered text offer IDs and counts search headers per page. T97 checks the simulated wall before moving it. T159 isolates embargo-only dates and expects zero unknown spans. Log custody deduplicates spellings and folded forms before word hashing. These checks leave arbitrary label swaps and full-size behavior unproved. |
| 8 · Mutants | NO-PASS | All 12 P8 and 31 P10 anchors matched. Three single edits failed at the intended assertions against passing controls. Removing E2 confirmation renewal lost matches at 21 subtests. The two retry edits slept 0.2 s with 0.01 s left and made an extra attempt after expiry respectively. Repair F-B8-04 before crediting the scratch mutants. |

## Evidence and limits

I read both diffs, merged paths and relevant tests, P8/P10 reports, T3, the P5/P7 Sol and T4 Claude reviews, and the mutation definitions. I verified the ratified D4 0.85 and evidence 1.89 file hashes and Amendments 1–6 and 8, including Amendment 8 draft 9. I checked the requested sections, conflict and archive rules and related evidence rows. The export gave no independently verified merge commit.

I produced, ran and reviewed realized software results on generated disposable fixtures. The null envelope covers the named cases, injected times and exercised interleavings only. No full suite, owner data, full-scale T145/T159, retrieval qualification or exhaustive scheduling proof. Initial broad runs were interrupted. Socket-length, model-path and selector failures were superseded by focused runs. Two preliminary probes repeated page one and a third failed to load. I excluded them. The final walk checked that each subsequent request carried the token.

I evaluated **four product variants** from one merged lineage, the control and three isolated edits (`p8_e2_confirmation_not_renewed`, `p10_pause_past_the_limit`, `p10_try_after_the_limit`). Two further fixture variants extended the walk and substituted the admitted archive branch. The cancellation probe used a synthetic connection. No competing repair was selected by outcome.

I searched local records for D1 F-49 attribution and limitations, F-46.3 waiting spans, D2 retrieval work and answer budgets, and T3’s quota tension. R13’s scale reading remains open. D-209’s waiting-count reading and the recorded unknown-count and query-cost concerns give no basis to hide uncertainty. I found no new conflict requiring a D1 or D2 change. The accepted D2 1.18 text, external issues and branch-only records were beyond this export.

### Input identity

SHA-256 prefixes for the supplied diffs and principal merged files follow.

- `P8.diff` `f77880b2f26b23317de3`
- `P10.diff` `75b868a6e0d5a810a409`
- `src/upms/index.py` `0a3e55d985a64bed52ac`
- `src/upms/lexical.py` `1176a4ecc50671a1ef1b`
- `src/upms/e2.py` `4fa5c227804456a8d16e`
- `src/upms/similarity.py` `af19d6c627c6686758f1`
- `src/upms/capture.py` `fb2eb1223d9344cc070c`
- `src/upms/overview.py` `90ca3d8fab8400ff4e31`
- `src/upms/coordination.py` `d584e21ce38bbb41c741`
- `src/upms/archive_ops.py` `2f5ebe423e8c74bcb3ae`
- `src/upms/archive.py` `409ea5b507788cbac049`
- `src/upms/restore.py` `532728e8d170551d39e6`
