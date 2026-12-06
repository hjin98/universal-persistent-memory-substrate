# Review of increment 16c-8b, round two

- **Reviewer:** Claude (Anthropic), Opus 5.5. The code is by GPT-6.2 Sol (OpenAI). This review is cross-family to the author. I am the same family as the integrator and as the authors of the closure audits, so it is not independent of either.
- **Subject:** branch `upms-increment-16c8b` at `561d142`, the diff against `bb720fe` (3 paths: `src/upms/index.py`, `tests/test_increment16c8b_db.py`, `tests/review_mutants.py`). Tests ran in the extracted copy `.dev/rev8b2`; `index.py`, `e2.py`, the test module and the mutant registry there equal the commit's blobs.
- **Scope:** the round-two diff only. Round-one findings (record `bb720fe`) are not raised again; Sol repairs them in round three.
- **Protocol:** SSDP 7.2.1. Falsification only. I changed no candidate code and committed nothing.
- **Verdict: PASS with recorded limits** for the branches round two claims, provided F-R2-01 is repaired or carried as an open row. The T145 cause Sol found is real: a cached index key with less than a millisecond of life left, which my round-one view called the most likely cause. The E1 repair is correct and bounded. The same defect remains in E2's read path, which T145's plan mix also uses (F-R2-01). The BK-5, BK-10, T13, X27 and CH-2 tests drive real owners. All 11 sampled registered mutants were killed.

## Inputs (SHA-256)

| Input | SHA-256 |
|---|---|
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md` | `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `.dev/wip/i16c/closure/audit_C.md` | `76e779580f440622703aeea60619c996ca5f6d1d35e0f8aa7893a8aa3d2ce5a1` |
| `.dev/wip/i16c/closure/audit_B.md` | `b149b730cff38ebc811e7ac0e8919aab2f13f324463a8d1fb9cbfc3c73e16b6b` |
| `.dev/runs/s16c8b2/brief.md` | `e5434fd5931b06a4ce9945d1b276acee5e16eaf7e46c5f59bfcaf09625487664` |
| `.dev/runs/s16c8b2/report.md` | `e7e219f8332eed46679defb4bea90ce4df4e727decb9716e9f1fc6922644886a` |
| `.dev/wt8b/.dev/wip/s8b/r2-REPORT.md` | `65be07d2f29dbfc557441ef0b8604ef575fc0fbbea5975043fcc85cae3329ce2` |
| `.dev/wt8b/.dev/wip/s8b/r2-shared-rebuild.log` | `9dd1d29ce02c936de0b67be61b59d0d7c15161e6156056d04bc2b9a353a3f80c` |
| `.dev/wt8b/.dev/wip/s8b/r2-shared-fixed.log` | `494954e0a076bb2e7a56065eaa212f52d5b49d938e39167da0568b6b578eeac1` |
| `src/upms/index.py` at `561d142` | `a99cb3640750e5bd0e042d0ec43b079acc6270e284692880ef2dffd1e3c58969` |
| `src/upms/e2.py` at `561d142` (unchanged; read for F-R2-01) | `245030c09831f01e0274f639dc6d8e3ec858dad85935996765b4ac9671dbe9b3` |
| `tests/test_increment16c8b_db.py` at `561d142` | `2970f88c1d2afd646d02920a1cf12b8b16768cbdd949f99c711a6f73da6fd2de` |
| `tests/review_mutants.py` at `561d142` | `55fae5b3753ea20335eaa7889ba7934956343153144b746338b0f19171da8507` |
| `src/upms/worker.py` at `41a0b3d` (16c-8a, for the merge question) | `f48f91ddd6998eacb939e0b8480a6f7a2259ccdada93e6982ca1f0f0e8bae3e9` |
| Round-one record `UPMS_Slice_1a_Core_Increment_16c8b_Claude_Independent_Review.md` | `8a979293cee9eea9cd8a76d9baf8f14ea4aa3fdba8231707410eb1443de1ee05` |

## Question 1: the E1 lease repair

**The cause is real.** Sol's `r2-shared-rebuild.log` reproduces the round-one failure in the shared fixture. The diagnostic line reads `comparison mismatch missing 1 extra 0 missing_evaluated 0 deadline {'key_deadline': 1}`. `KeyCache.get_with_time` returns a cached key until 60 s after its unwrap, so a read can receive a key with almost no life left. `lexical.statement_deadline` then refuses any SQL with less than 1 ms left (`key_deadline`). Before the repair, E1 reported that segment `unevaluated`. That was honest incompleteness, never a wrong match or a false absence, so I would call it an availability defect in the read path rather than a data-owner defect. Sol's `test_T145_rebuild_exact_match_survives_index_key_renewal` reproduces it with an injected clock 0.5 ms before expiry, for both segment selection and canonical confirmation.

**The repair is right for E1.**
- **Work bound:** `with_key_renewal` retries once, only for `key_deadline`, `key_statement_timeout`, or `key` with an expired active lease. It drops the old lease, checks `stop(out.matches)` before the retry, and fetches a fresh KMS unwrap (`fresh=True`). The retry's statements are bounded by the new lease's deadline. If the retry fails, the part is `unevaluated`, as before.
- **No double counting:** the state the first attempt may already have written is `out.evaluated`, `out.satisfied` and `prune`, all sets or flags set to the same value, and `checked[ref]` is written only on success. The retry therefore counts nothing twice.
- **No key held past its lease:** every key use still goes through `Lease.use`, which refuses after the deadline.

**Interaction with 16c-8a (`41a0b3d`, `worker.py`):**
- No textual overlap: 16c-8a does not touch `index.py`, and 16c-8b does not touch `worker.py`.
- No semantic coupling: 16c-8a's 15 s renewal margin works on keys the daemon issues to workers through `IndexJobs.lease`, which already unwraps fresh (`fresh=True` for index and segment keys, uncached for unit keys). The cached-key hazard lives only on the daemon's in-process read paths.

I see no conflict if both merge. The two repairs do use different strategies: a margin before use in the worker, a retry after failure in E1. One rule at the lease owner would serve both (F-R2-01).

### F-R2-01 (Medium): the same defect remains in E2's read path

- **Where:** `src/upms/e2.py` `lookup` (around lines 172-178) renews `current` only when `clock() >= current.deadline`. `_checked_key` takes the cached index key, and `statement_deadline(conn, min(lease.deadline, current.deadline))` raises `key_deadline` when less than 1 ms remains. The segment becomes `unevaluated`.
- **Evidence:** reviewer probe `probe8b2_db`, with the same injected-clock method as Sol's test (`r2-run1-probe.log`):

| Plan | Outcome | Matches | E2 parts |
|---|---|---|---|
| E1 `Term`, near expiry | agreement | 1 | — |
| E2 `issue:#4711`, ordinary | agreement | 1 | evaluated |
| E2 `issue:#4711`, near expiry | **mismatch** | 0 | `(unevaluated, key_deadline)` |

  T145's 1,000-plan mix includes `issue:` predicates, so the T145 sequence can still fail this way. The A read path is not affected: it fetches segment keys fresh (`similarity.py:220`).
- **Repair required:** apply the renewal to E2's lookup, or better, at the lease owner. For example, `IndexJobs.index_key` on read paths could refuse to hand out a cached key with less remaining life than one bounded statement needs, and unwrap fresh instead. Add the near-expiry test for E2 with a killed mutant.

### F-R2-02 (Low): the retry's work-bound check is untested, and coverage reasons changed

- **Untested check:** reviewer mutant `rev_r2_retry_ignores_work_bound` removes the `stop()` check before the retry, and it survives `test_T145_rebuild_exact_match_survives_index_key_renewal`. The claim "under the same work bound" therefore has no test.
- **Reason strings:** `select_candidates` no longer converts a key failure in its decode and candidate loop into `index_key`. `evaluate_segment` now reports the raw reason, such as `key`. The public `skipped` reasons for those failures therefore change. This is harmless, but it is not recorded.
- **Repair required:** a test where the budget is exhausted at the retry point, and either a README line for the reason change or a restored `index_key` reason.

## Question 2: test strength of the rows closed in round two

| Row | Driven through | Assessment |
|---|---|---|
| BK-5 | Real deletion, purge, archive writer and rotation on local and rclone-local targets, injected `_now`, `deletion_attest` through the daemon | Real; covers audit C's gap (one deletion with the 1-day, `unknown`, unreachable and hand copies). The "hidden version" is a file copied outside UPMS, so `assertTrue(hidden_version.is_file())` tests nothing of UPMS (F-R2-04). Not run here (Unix sockets) |
| BK-10 (a), (c), (f), (g), (h) | Real logged operations, archive writer with an injected prefix wait, restores from surviving logs, `restore.resolve` with crash points | Real outcomes asserted: archive positions, closure, idempotency outcomes, unresolved entries. One mutant was killed by an unrelated error (F-R2-05) |
| T13 (c), (d, f) | Full replica promotion and corruption restore through the CLI and daemon, resumed sessions reading through `expand` | Real; asserts the narrowed session is refused and the default one keeps read. Not run here (needs standby and daemon endpoints) |
| X27 triggers | `Snapshot.evaluate` with an injected `now`, `jobs.schedule()`, manual `run_scheduled` | Partly a proxy (F-R2-03) |
| X27 reads during rebuild | Real `upms rebuild` through the CLI, with searches at each staged batch | Real for E1 and E2. For A, the test asserts similarity is `worker_saturated` during the rebuild, not that the old A set serves (F-R2-03) |
| CH-2 (part) | Stored vectors against an independent ONNX Runtime recomputation; E1 postings against `index_reference` | Real, but independent of UPMS's code only, not of its library and tokenizer. Sol keeps the rest open |

### F-R2-03 (Low): X27's triggers are a report flag plus eager scheduling, and its A-tier branch asserts unavailability

- **Triggers:** `DELTA_SPAN_TARGET` and `DELTA_AGE_TARGET` only set `cadence_target_missed`. The scheduler offers APPEND for any waiting span (`index_jobs._work`), and the test calls `run_scheduled` itself. Evidence X27 says "the indexer publishes at either limit". The test shows that a job is schedulable and that a manual run publishes, not that the daemon's indexer runs it.
- **A tier during rebuild:** the test asserts `similarity.reason == "worker_saturated"` while an A rebuild holds the ordinary lane. So no proposal is served during an A rebuild, whereas X27 expects that "the old set serves until the new set covers the population". Sol records this as a proposed reading ("subject to ordinary-lane admission"). It fits R-28's closed reason set, but it means similarity is unavailable for the whole A rebuild. The D4 owner should accept or reject it explicitly.
- **Repair or record:** drive the daemon's own scheduling loop at both limits, or record the eager-scheduling reading. Put the A-rebuild reading to the owner.

### F-R2-04 (Low): BK-5's "hidden version" check is vacuous

The test copies an archive file to a path outside every target and asserts that the file still exists. UPMS never sees that file. Evidence BK-5's hidden-version behavior belongs to its lost-inventory branches (b) and (e), which this test does not claim. Drop the assertion or replace it with a provider-held version that UPMS lists.

### F-R2-05 (Low): one BK-10 mutant is killed by an error, not by its claim

`c16c8b_r2_bk10_conflicting_resolution_replayed` failed with `psycopg.errors.UndefinedFile: could not open file "base/16384/…"`, not on an assertion about a conflicting resolution. The unmutated test passed in run2, so the mutant does change behavior, but this kill does not show that the test discriminates the claim. Re-check that the mutant's path reaches the "changed position or choice conflicts" assertion.

### F-R2-06 (Low): `ArchiveCases` lost its Unix-socket skip guard

At `d6b4a75`, `@unittest.skipUnless(... "requires real daemon and PostgreSQL Unix sockets")` decorated `ArchiveCases`. At `561d142` that decorator sits on the new `CopyCustodyCases`, and `ArchiveCases` has none. In an environment without Unix sockets, its five tests now error at `pg_ctl start` instead of skipping (run2). Sol's environment is unaffected. Restore the decorator.

## Question 3: mutants

All 28 `c16c8b_r2_` anchors occur exactly once and every intended test exists. I ran 11, each in a fresh copy against its intended test only (controls: run2):

| Mutant | Result |
|---|---|
| `t145_withhold_on_renewable_lease` | killed (`mismatch`) |
| `t145_retry_holds_old_lease` | killed (old lease still held) |
| `bk10_prefix_ignores_void` | killed |
| `bk10_pending_reissue_not_resumed` | killed (`restore_unresolved`) |
| `bk10_conflicting_resolution_replayed` | killed by an error (F-R2-05) |
| `bk10_nested_resolution_runs` | killed |
| `x27_delta_span_limit_shifted` | killed |
| `x27_append_unscheduled` | killed |
| `x27_incomplete_rebuild_swap` | killed |
| `ch2_stored_v1_prefix` | killed |
| `ch2_posts_channel_header` | killed |

Reviewer mutant `rev_r2_retry_ignores_work_bound` was **not killed** (F-R2-02). I could not run the BK-5 and T13 mutants: their tests need Unix sockets or standby endpoints that my sandbox refuses.

## Question 4: audit C's count

Confirmed. `audit_C.md` has 68 case rows: 30 `realized`, 37 `partial`, 1 `none` (T97). Its header says "67 cases ... 36 `partial`", and the ledger copies that. The 68th row, last in the table, is `Q4-6 SMALL-RULES` (`partial`), as Sol says.

## Question 5: sending T97's pilot year and the sustained T155, T168 and X6 measurements to increment 20

**Workplan §4.1 does not allow it as written.** Its closure rule names exactly two exceptions to "close at increment 16": "a branch that needs an owner-adopted value closes at 18" and "an obligation that needs qualification closes at 20 on the frozen candidate: W-27 and its row N-27". Its dependency table ("not exhaustive") lists late dependencies, not further exceptions. Audit C made the same point ("Workplan §4.1 sends only W-27/N-27 to 20"), and the ledger lists the deferrals as an authority question.

- **T97 is weakest:** evidence asks for "a year of simulated operation at the pilot workload with an accelerated clock". That is a development run with an injected clock and needs neither the bound hardware nor real time.
- **T155, T168 and X6:** they name the bound workload or sustained capture. Measuring them on the bound host is qualification-like, but §4.1 does not say so.

The round-two brief allows rows that need "sustained pilot load" to be owed, which goes beyond §4.1. The product owner must either amend §4.1 to name these rows or keep them due at 16. Sol's proposal should stay marked proposed until then, and T97's accelerated-clock run should be built now.

## What I ran

All runs used `nice -n 19`, one process at a time, in `.dev/rev8b2` (the extracted `561d142` tree), with the pinned Python, model and tokenizer and `ORT_DISABLE_TELEMETRY=1`. PostgreSQL ran over TCP (`UPMS_PG_TCP=1`) because my sandbox refuses Unix sockets. Logs are in `.dev/logs/r16c8b/`.

| Run | Result |
|---|---|
| `r2-run1-probe.log`: `review_probe2.probe8b2_db` | E1 agrees near expiry; E2 `issue:` mismatches with `key_deadline` (F-R2-01) |
| `r2-run2-modules-tcp.log`: `tests.test_increment16c8b_db tests.test_index` | 109 ran in 305.7 s. 5 skipped (BK-5, T13 ×2, X18, `S1_live_worker`) and 5 errors (`ArchiveCases`, refused Unix sockets; see F-R2-06). Every other test passed, including T145 ×2, BK-10 ×3, X27 ×2 and CH-2 ×2 |
| `r2-mutants.log`: `probe2/run_mutants8b2.py` | 11 registered killed (one by an error); 1 reviewer mutant not killed |

| File (`.dev/logs/r16c8b/`) | SHA-256 |
|---|---|
| `r2-run1-probe.log` | `8ee60e09dd330e58bb34e788c93f99c91bbe494db8af39801ba0ec3a2d015cfe` |
| `r2-run2-modules-tcp.log` | `71e755bab525b6f1034ff22963c9488dc0afada84a93ca18fd4544ea55d5b8c0` |
| `r2-mutants.log` | `d7d80629d0eecf549fb029970249f802baad6552e4d424d43b55ea9a951791c6` |
| `probe2/review_probe2/probe8b2_db.py` | `292be972269d2028217d76d5285b2d1e412349a10ffb684a3708faa388fdd2de` |
| `probe2/run_mutants8b2.py` (the first version had a string-literal error and ran nothing; this is the version that ran) | `b9310a8b265b5be83bc954f66cbd9330f5fd0c023f87452e2c20e0a28edafec3` |

**Not run:**
- the whole suite;
- `tests.test_increment16c8b`, the 16c6a and E2 modules in this round;
- the BK-5 and T13 tests and their 9 mutants (sockets and endpoints);
- the other 8 sampleable `c16c8b_r2_` mutants;
- a merge of `41a0b3d` with `561d142`. My conclusion on the merge comes from reading the code.

## Answers

- **Material findings:**
  - F-R2-01 (Medium): E2's read path has the same near-expiry key defect.
  - F-R2-02 to F-R2-06 (Low): the retry's work-bound check is untested; X27 proxies and the A-rebuild reading; BK-5's vacuous hidden-version check; a BK-10 mutant killed by an error; a lost skip guard.
  - Question 5: workplan §4.1 does not permit the proposed deferrals.
  - I launched no agents.
- **Realized results:** development checks on synthetic fixtures only.
  - Examined: the round-two diff, one module pair over TCP, 12 mutant runs, one probe.
  - Not examined: the whole suite, socket-bound tests (BK-5, T13, `ArchiveCases`, X18), F-ENV at scale, timing envelopes, gate evidence.
- **Variants:** the mutant runner was fixed after a syntax error and rerun; no result had been produced before the fix. No model, data or parameter selection, and no held-out data.
- **D1/D2 authority:** none relied on. My judgments rest on D4 0.77, evidence 1.79 and workplan §4.1. I did not search D1/D2 records.
