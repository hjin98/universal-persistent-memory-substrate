# Increment 16c, boost piece T3: the obligations that the W-22 map calls open

Date: 24 December 2026. Author: Claude (Opus 5.6), as a subagent. Base: export of `d0a90b4`.
Status: author's report, not an acceptance. Tests only. Nothing under `src` or `tools` was changed.
In force: D4 0.85 and evidence 1.89 with Amendments 1 to 6, core 6.34, annex 6.32.

## 1. What was wrong and why

The map (`UPMS_Increment_16c_Acceptance_Map_W22_2026-12-24.md`) lists 31 obligations that are not fully shown: 28 "does less", 2 "no test", 1 "not mapped".
I compared each with the tests of this tree. Most of what is missing needs a study, a real client or a full-size run.
Some of it only needed a better test. Those tests are written (section 3).

## 2. The 31 rows today

Reason: **t** test possible now, **p** product repair, **x** text decision, **r** study, real client or full-size run.
"Done" means done in this piece. The numbers x1 to x10 refer to section 4.

| # | Row | Still missing today | Reason |
| --- | --- | --- | --- |
| 1 | D1 | I-2 with the real Codex client | r |
| 2 | F5 | I-2, as above | r |
| 3 | H1 | T97 at full size | r. Monthly check: t, done |
| 4 | O2 | T16(a), see 8 | p, x |
| 5 | O4 | The answer does not name the languages that only n-grams serve (F-CT6-02) | p. The states as one set: done in closure tests 6 |
| 6 | TE-02 | The text of a key offer lacks kind and status (F-CT6-01) | p. Retried results: done in closure tests 6 |
| 7 | TE-12 | T97 at full size | r |
| 8 | T16(a) | An upgrade of a real installation through `upms upgrade`; the migration contract is not ratified as a whole | p, x. Erased bytes after rollback and resume: t, done |
| 9 | T56 | 50 scopes; this slice has one personal scope | x (x1). Real budget of 1,000 commits: t, done |
| 10 | T97 | 100,000 events and the burst; who reports the live inventory; "delete suggested" | r, x (x2, x3). Monthly report, live events, witness: t, done |
| 11 | T173 | An evaluated task with its cost beside its outcome (I-6) | r |
| 12 | Purge evidence | Full size of T155 and T168 | r, x (x4) |
| 13 | RT3 | T145 at full size | x (x5), then r |
| 14 | RT6 | Supported-answer error (evidence §6.8) | r |
| 15 | RT7 | Declaration error rates (evidence §6.7) | r |
| 16 | RT10 | T159 at full size | r, x (x6) |
| 17 | RT11 | T155 and T168 at full size | r, x (x4) |
| 18 | T145 | 100,000 records. One plan costs hours there (F-FS7-04) | x (x5). Longer sequence: t, done |
| 19 | T149 | A compaction by a real client (I-1) | r. Product boundary: done in closure tests 6 |
| 20 | T150 | The share of missing declarations (I-3). I found no tool that computes it | r |
| 21 | T155 | The time to rewrite a full large segment; size of the store | r, x (x4) |
| 22 | T159 | Full F-ENV; sizes when the search budget is used up (F-FS7-02) | r, x (x6). Count of unknown structure: t, done |
| 23 | T168 | Burst of 1,000; size of the store | r, x (x4). Overload and crash: t, done |
| 24 | R6 | As T145 | x, r |
| 25 | R7.2 | As T150 | r |
| 26 | R9 | As T149 | r |
| 27 | R11 | As T155 and T168 | r, x |
| 28 | R14 | As T159 | r, x |
| 29 | Matched recall and continuity evaluation | The study has not run | r |
| 30 | Coordination capture measured | The measurement has not run | r |
| 31 | R13 | No evidence row | x (x7), measured once in section 5 |

I did not judge what belongs to T1 or P6.

## 3. What is now checked

| Case | New check | File |
| --- | --- | --- |
| T168, overload | Three targets instead of one. Every hour: all missed targets say `purge_failed`, and purge debt is reported. Every six hours: no target is found or readable, although every segment still holds it. At the end the purge finishes and the debt is zero | `test_increment16c8c_db.PurgeWorkload` |
| T168, crash | A crash inside the rewrite of each tier (E1, E2, A) during a burst of four deletions, then new daemon objects on the same store. No target is served by words, structure, similarity or reading. The catalogue is unchanged by the crash. The purge then finishes | same class |
| S-9 with T168 | A real daemon is killed in the rewrite. After its restart a search does not find the target, still finds another record, and the daemon finishes the purge by itself. **Not run: it needs Unix sockets** | `test_increment16c8a_db.CrashStorage.test_S9_daemon_killed_at_segment_publication_and_purge_rewrite` |
| T16(a), C-5.4-3 | An erased payload and its key stay gone after the interrupted migration and after the resume | `test_increment16c6c_db`, V54 |
| T56 | A gap of exactly 1,000 commits is current; 1,001 is stale and partial without a token. In both an embargoed and a deleted record stay hidden | `test_increment16c6a_db.AuditProjection` |
| T145 | One sequence, four comparisons with 1,000 plans each. New: a deletion at its barrier only, the same through a rebuild, and after its purge | `test_increment16c8b_db.IndexSequenceCases` |
| T159 | The count of spans with unknown structure equals a count made with D4 §9.1's rule, before and after indexing. Hidden spans are not counted | `test_increment16c8c_db.DiscoverEnvironment` |
| T97 | At the end of each month: growth by month, and every live event with its row and payload; no deleted or redacted one. One release record without a delivery right survives a processing commit more than 90 days later | `test_increment16c8c_db.PilotYear` |

One small repair in an old test: `test_T168_many_*` lowered `jobs.batch_spans` for the whole class. Later tests of the class then indexed only a part. It is now limited to that test.

## 4. Texts that are missing (group x)

Proposals only. The owner of each text decides.

| # | Missing | Proposed line |
| --- | --- | --- |
| x1 | Core T56 says "across 50 scopes". No text says that this slice shows it differently, except the evidence row itself (F-W22-07) | Core §16: "T56 is shown in Slice 1a-core with one scope and a gap of more than 1,000 commits; the read across 50 scopes belongs to the slice that adds shared scopes." |
| x2 | Amendment 4 point 6 says that the live inventory is "reported". No D4 clause names a report | D4 §20, `upms status`: "It reports the number and bytes of live event revisions beside the growth by month." Or in T97: "the test records the live inventory" |
| x3 | Core T97 says when "delete suggested" is offered. D4 has no such offer | Evidence T97: "This slice offers no 'delete suggested'; that part of core T97 has nothing to test here." |
| x4 | T155 and T168 name no store | Evidence T155 and T168: "The store holds N records of F-ENV before the first deletion." N is the owner's choice; 100,000 is the envelope |
| x5 | Evidence T145 asks for 1,000 plans per sequence over F-ENV. Annex T145 and D2 §9.4 only say "sampled plans" | Evidence T145: "1,000 plans per sequence over N records of F-ENV, and M plans over the whole of it." |
| x6 | T159 asks for sizes of unexplored parts. No text covers a search that has used its budget | D4 §10.7: "If the budget ends before a part is counted, the part is listed with the size `unknown`, never 0." |
| x7 | R13 has no evidence row | Section 5 |
| x8 | Evidence §8 does not list T169 to T173 and the parts of annex R17 | Evidence §8: add one row for each, naming its cases |
| x9 | T97 says "spread evenly", but not within a month | Evidence T97: "Within a month the arrivals may come on its first day." Or: "on every day of the month" |
| x10 | F-ENV text that is tagged `zh` with script `Hani` makes E1 far larger (F-FS7-03) | Evidence §2.1: "F-ENV is text in language L and script S", so that its index size is known |

## 5. R13: a row and one measurement

R13: "An acknowledged commit does bounded work under the bound workload; indexing, summaries, extraction and merges run after acknowledgement, within budgets that include their amplification."

**Proposed row.** "R13-1. Make 20 captures of each kind (direct entry, note, correction) in a scope with 100 records and in one with 10,000. Before the acknowledgement no segment, summary, vector or extraction is written and no model runs. The SQL statements for each capture are equal in both stores, and the rows and buffers read are at most twice as many in the larger one. Mutants: a commit that builds the E1 segment; a commit that reads every record of the scope."

**The owner must choose a meaning first.** "Bounded" can mean "does not grow with the store", as above, or "has a limit inside the envelope of 100,000 records". The factor of two is my proposal and has no source.

**Observation (not acceptance evidence).** 20 writes of each kind, one after another, one store growing in one scope. PostgreSQL counters, per write.

| Write | Statements, 100 / 10,000 | Buffers, 100 / 1,000 / 10,000 | Processor ms of the test process | Median wall ms |
| --- | --- | --- | --- | --- |
| Direct capture | 57 / 57 | 4,425 / 6,270 / **26,474** | 19 / 18 / 19 | 316 / 315 / 387 |
| Note | 84 / 84 | 5,228 / 6,777 / **27,077** | 20 / 21 / 23 | 378 / 370 / 387 |
| Correction | 121 / 121 | 6,466 / 7,868 / **27,574** | 17 / 21 / 19 | 409 / 343 / 503 |
| Restriction | 42 / 42 | 2,013 / 2,721 / 2,011 | 7 / 9 / 10 | 82 / 92 / 105 |
| Deletion preview | 106 / 106 | 3,049 / 5,572 / **28,250** | 12 / 12 / 27 | 113 / 110 / 198 |
| Deletion confirm | 85 / 85 | 5,350 / 8,001 / **29,264** | 17 / 17 / 26 | 133 / 161 / 212 |

- **F-T3-01 (product or text, R13).** The number of statements is constant, but a capture reads more as the store grows. At 10,000 records one direct capture read about 7,700 event rows by full scans and 6,800 record rows by index. The code explains it: `_quota` in `src/upms/capture.py` adds up the payload bytes of every event of the scope, and a direct capture calls it twice. A restriction does not call it and does not grow. In the "does not grow" meaning the product fails today.
- Deletions grow as the scaling report already says (F-FS7-01).
- **Limits.** The host was loaded (load 40 to 60 on 32 cores), so wall times are weak. The database server's processor time was not measured. Its counters arrive late, so row counts are approximate and include some work of earlier operations. WAL varied with full-page images and is not used. Seeding was done with fsync off, measuring with it on.
- **Coordination records are not measured.** My probe left many similar open keys and read only the first page of an offer, so the larger store refused the write as it should.
- The probe is not in the tree. It was deleted with my scratch files.

## 6. Runs and a finding

**F-T3-02 (product, structural search).** A structural search does not renew an index key that ends while it reads a segment.
- What happens: a key is held for at most 60 s. If the 60 s end after the segment body is fetched and before it is read, the part becomes `unevaluated` with the reason `key`. The answer says `incomplete` and leaves the match out. It is honest, but the match is lost for that call.
- Cause: `body_with_renewal` in `src/upms/e2.py` (line 169) renews only for `key_deadline` and `key_statement_timeout`, around the fetch. The word search in `src/upms/index.py` (`with_key_renewal`, line 516 and after) also renews when the key ends in the middle.
- Evidence: T145 failed once in this way, in the whole module under load: plan 174 after the purge, 1 match expected, 0 given. A probe with a controlled clock ended the key once during the reading: word search `agreement`, structural search `incomplete`.
- T145 is right to ask for identical groups, so I left it as it is. **It can fail now and then until the product is repaired.** It now compares four times instead of twice, so it meets the window more often.
- Proposed repair, for the owner of the code: renew once in E2 under the condition that E1 uses.


All on 24 December 2026, over TCP, beside other pieces (load 25 to 70). Logs: `.dev/logs/boost/T3`.

| Run | Result |
| --- | --- |
| `test_increment16c6a_db`, whole | 71 run, passed, 783 s |
| `test_increment16c6c_db`, whole | 85 run, 23 skipped, **2 errors**. Both are `RoundTwoMirror` tests that open a Unix socket, which the sandbox refuses. I did not touch them |
| `test_increment16c8c_db`: `PurgeWorkload` and `DiscoverEnvironment` | passed |
| `test_increment16c8c_db.PilotYear`, 2,400 events | 1 run, passed, 1,545 s under load |
| `test_increment16c8b_db`, whole | 85 run, 16 skipped, **1 failed**: T145, one plan of 4,000 `incomplete` (F-T3-02), 1,076 s |
| T145 alone, twice (first and last) | passed both times, 211 and 235 s |
| V54 alone, T56 alone | passed |
| `test_increment16c8a_db.CrashStorage` | **Not run.** Needs Unix sockets. Please run it outside |

The other classes of `test_increment16c8c_db`, the rest of `test_increment16c8a_db` and the whole suite were not run.

## 7. Mutants

Prefix `t3_`, 14 mutants, one block at the end of `tests/review_mutants.py`. Anchor check: 2,297 definitions, 0 invalid.

| Mutant | Fails at |
| --- | --- |
| `t3_t56_budget_one_less` | 1,000 commits called stale |
| `t3_t56_stale_hub_ignores_barriers` | The page is refused: the final check before the release stops it (`release_unavailable`). So a second guard holds, and the test's own list of shown records is not reached |
| `t3_t168_failed_debt_hidden` | debt 0 at hour 24 |
| `t3_t168_one_miss_at_a_time` | states at hour 24 |
| `t3_t168_missed_target_loses_its_barrier` | the search finds the targets |
| `t3_t168_crash_keeps_half_a_rewrite` | catalogue changed by the crash |
| `t3_t168_rewrite_keeps_the_target` | targets still in live segments |
| `t3_s9_rewrite_progress_lost` | T168 crash test: a published rewrite still waits. For the S-9 test: **not run** |
| `t3_t159_n_gram_spans_known`, `t3_t159_unindexed_spans_known` | the count of unknown structure |
| `t3_t145_barrier_waits_for_the_purge` | the deleted record is in the population at the barrier (run with 20 plans) |
| `t3_t97_report_omits_the_current_month` | growth at the end of January |
| `t3_t97_purge_takes_a_live_neighbour` | live events without a payload |
| `t3_v54_erased_object_kept` | erased payload present |

Older mutants on the changed tests still fail: `c16c8c_no_purge_backpressure`, `c16c8c_missed_reported_as_purging`, `c16c8c_counts_over_all_records`, `c16c8c_unexplored_hidden`, `c16c8c_growth_by_capture_day`, `c16c8c_release_cleanup`. I did not rerun other older mutants that name these tests.

## 8. Weak points

- The crash test of T168 ends the daemon's objects inside one process. Only the S-9 test kills a process, and I could not run it. Its new lines have never been executed.
- The overload is made by switching the rewrite off, not by real load.
- T56 fills the gap with commits that carry no record. The 200 ms limit of a read is switched off in this test. Another test covers that limit.
- `t3_v54_erased_object_kept` breaks the purge, not the migration. It shows that the check looks at the bytes. No mutant makes a migration restore them.
- T97 runs with 2,400 events and without the burst. T145 runs with 12 records, T159 with 240. None of these is evidence for the full case.
- T97 checks the live events, not the number that a user would see, because no report shows it (x2).

## 9. Required answers

- **Material findings.** F-T3-01 and F-T3-02. The rows that wait for the product: F-CT6-01, F-CT6-02 and F-FS7-01, all known before. No SERIOUS CHALLENGE. F-T3-01 becomes one only if the owner reads R13 as "does not grow" and holds that the text cannot be met. I launched no agent.
- **Realized results, null envelope.** I ran the tests of section 6 and one measurement. I examined the 31 rows, the tests that carry them, and the texts named in section 2. I did not examine the 83 other rows of the map, the studies, real clients, full sizes, Unix-socket tests, or anything of T1 and P6. I did not run the whole suite.
- **Variants.** Yes. Lower bound, all in this piece:
  - Tests changed after a first run: 3, and one assertion added to the crash test after a mutant showed a `KeyError`. T56 ran out of its reading budget and was slow, so the gap is now made by empty commits and each page has a task of its own. The T168 crash test read one page only, used a common word in the structural search, and met the leaked batch size. T97 first counted a redacted original as live. D4 §12.5 says that it follows the deletion lifecycle and that the replacement stands, so the ledger was wrong, not the product.
  - Mutants changed after a first run: 5. Two failed with a database error, one with a `KeyError` in the test, one for a time zone, and one damaged a record that no check looks at.
  - Selection criterion: the test must state what the text says, and the mutant must fail at that statement. No expected value was taken from the product.
  - T145 ran three times in full: passed, failed, passed. All three are reported; nothing was changed because of the failure.
  - The R13 probe ran twice. The first stopped at the second size because the reading allowance was used up. The table shows the second run only. No held-out data exists.
- **Accepted D1 and D2 authority.** I relied on D2 §9.4 ("sampled plans") for row 18 and x5. I read the scaling report, the report and the integration check of closure tests 6, and the map for tensions with it, and found one: F-FS7-04, recorded by Claude (AI), open, bound to evidence T145 and D2 §9.4. I did not search the review records of D2 or the Git history.

## 10. Changed files

| File | SHA-256 |
| --- | --- |
| `tests/README.md` | `49b2fa95963b0665925228458a11cde8695bab2192f3ffca73995635e246d412` |
| `tests/review_mutants.py` | `fcf60b3b71c4b75e7ee75cbc23d8407d814cfb4a35a09199ac9bd525fcb8c044` |
| `tests/test_increment16c6a_db.py` | `7a1fd59a2222050a9c1e42ee7a76e312f3d896c9f3e29fba2623f40528470b1a` |
| `tests/test_increment16c6c_db.py` | `af223101167f0d83a88ce5fe5f1f6ec1fb43f6f0042bf7f6b35c94c672f7c551` |
| `tests/test_increment16c8a_db.py` | `f00384f21b114afb8de1eac00ae1521a84cf3b33107b6654cc94200cf36e60e8` |
| `tests/test_increment16c8b_db.py` | `c5f69bcb973fcc9d6652e4d7caa9c1d2b09aad25357f3d3b12d23e9c9d198bf0` |
| `tests/test_increment16c8c_db.py` | `2e8cd2febe445ce59b68f4c983b457059f7456b1ecbd19e71c4296d608a44306` |
