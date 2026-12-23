# UPMS Slice 1a-core · search waiting spans · Claude recheck of repair R2

23 December 2026 · SSDP 7.2.1 (no `protocol_version` assigned) · Reviewer: Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code; the reviewer wrote none of it. Claude wrote the D4 text it is judged against and the dispositions, so this is outside review of the code only.

**Subject.** Commit `968aa76` in the export of `3b4505f`, compared with R1. Judged against D4 0.85 §§9.3, 9.5, 9.7, 10.3, 10.5, 10.6, 10.10 and the two dispositions of 23 December.

| File | SHA-256 |
|---|---|
| `src/upms/search.py` | `fdcb805d1870e2b887ab1b60a46902ae2a05ee0f725b77061ae1895c0e3e49f0` |
| `src/upms/index_jobs.py` | `4e320721bfda8e4c4f69ceef0dba79f0fbd8f3df1cdbaa01df51b5c3e8780b21` |
| `src/upms/escalation.py` | `1bd186f98746c138e37bb85c15b0af63ce5d3ea76f1a09270e1d3ecb8167d92f` |
| `tests/test_search_waiting_db.py` | `eadb0c40d204d931c78cd7d4356c9d07ca0a79c4885ba7f5fa94a4c3b31843f8` |
| `tests/test_index_rebuild_db.py` | `f04b15b7294759b2d7d08ce1ffcad9199a897ac4b06a62920a8ecf7418657cc1` |
| `tests/review_mutants.py` (also holds the chunker round, so it differs from the report's hash) | `9fb33c8a1c74680dad4ee309f80209bc81366dd270578abaef70a7d2447090a4` |
| D4 0.85 (as ratified) | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |

## Verdict: NO-PASS

The search part is good: the numbers are right, and no record is found less often. Three defects in the rebuild of similarity vectors (tier A) block. All three occur in the served configuration 1 and in configuration 2. In each, the answer can state an exact 0 while text is missing from similarity search.

1. **F-SWSR2-01.** A deletion, correction or redaction during a rebuild still loses vectors for good. R1 has this too.
2. **F-SWSR2-02.** An old part that R2 keeps can hide the new vectors of another, healthy record. R2 makes this possible without any append.
3. **F-SWSR2-03.** If a kept old part is damaged, the rebuild repeats without end and similarity search is off for the whole scope. New in R2.

I tried small repairs for all three together. The failing cases then pass, and so do the modules listed under Tests.

## SERIOUS CHALLENGE

None. The defects are in code. D4 can be met.

## State of the old findings

| Finding | State | Evidence |
|---|---|---|
| F-SWSR1-01, known numbers as `unknown` | **Closed** | In my timings R1 says `unknown` in 37 of 108 calls, R2 in none |
| F-SWSR1-02, a rebuild loses vectors | **Not closed** | The append cases are repaired in A (1 and 2), E1 and E2. The purge case is open: F-SWSR2-01 |
| F-SWSR1-03, a fitting estimate is refused | **Closed** | The fresh budget runs, one offer gives one answer, a repeat returns the same approval. New minor gap: F-SWSR2-04 |
| F-SWSR1-04, locator loop ignores the deadline | **Closed** | By reading, and by the module's test |
| F-SWSR1-05, conditions without a test | **Closed** as asked | The author's logs show each named edit rejected; I did not run that list again. New gaps: F-SWSR2-05 |

## Blocking findings

**F-SWSR2-01 · Major · a purge during a rebuild loses a record's first vectors.** `purge.py` 116–118 (`_rewrite`), with the coverage check in `index_jobs.py`. Rule: D4 §9.5 (the old segments serve until the new set covers the population) and §10.5 (the exact number).

- *Case, run.* The rebuild has staged part B1 with a short note, chunks 0 and 1 of a long record and a pointer, and part B2 with chunks 2 to 5 and the record's coverage mark. The note is deleted. The purge discards B1 only. The full check from the start of the cut finds the record marked in B2, so the rebuild publishes and retires the old parts.
- *Result.* Chunks 0 and 1 have no vector. After the deletion the answer says embedding 0, `exact`, and a further append finds nothing to do. Deletion and correction fail in both configurations; redaction was run in configuration 1 and fails too. After a correction or redaction the number is 1, for the new text only.
- *How likely.* A batch ends after 256 passages, so in a large scope batches often end inside a long record. Any correction of a record in that part is then enough.
- *Report.* It says that a completed owner "has every chunk from the start of that rebuild's stream". That does not hold after a purge.
- *Smallest repair.* When a staged A part with a pointer is discarded, also discard the staged parts that continue that record, and follow their pointers in turn. Tried: no loss in the five cases.

**F-SWSR2-02 · Major · a kept old part hides new vectors of a healthy record.** `index_jobs.py` 1197–1206 (the keep rule) and `search.py` 1535 (`covers`) and 1562 (`owned`). Rule: D4 §10.3 step 4, "compare the query vector with every vector of eligible spans' chunks in the published A segments".

- *Case, run.* Old part P1 holds chunks 0 to 2 of record X and a pointer. P2 holds chunks 3 to 5 of X, its mark, and note H. In a rebuild H fails for good. P2 is kept because of H, and P1 is retired because X is complete in the new part N. Search gives each span to the first part that marks it. That is P2, so it skips X's vectors in N.
- *Result.* Search compares chunks 3 to 5 only. Before the rebuild it compared all six. The similarity status in configuration 1 is `evaluated`, and embedding is 0, `exact`. H is covered by P2, so no append retries it, and the state lasts until a later rebuild succeeds with H. The R1 rebuild code passes this case.
- *An older form, run, fails in R1 and R2.* No failure during the rebuild: an append that crosses the cut holds a retried earlier record, the end of X and a later note. It stays, sorts before N, and hides chunks 0 to 2.
- *Smallest repair.* Let search read every part that marks an eligible span, and drop the `owned` filter. `similarity.best` already groups by chunk. Tried: both forms pass, and my timings do not change.

**F-SWSR2-03 · Major · a damaged part is kept, so the rebuild never ends.** `index_jobs.py` 1197–1206, with `damaged` in `_work` and `ready_scopes` in `similarity.py`. Rule: D4 §§9.5, 10.5.

- *Case, run.* The published A parts of a scope have no body, which is what the rebuild should mend. One record fails for good. The partial publication keeps that record's old part although it has no body.
- *Result.* The part still counts as damaged, so the next rebuild is due at once. In 14 steps the scope was rebuilt and published 13 times. `ready_scopes` leaves the scope out, so similarity search is unavailable for all of it. The answer says embedding 0, `exact`, for a record with no vector. With the R1 rebuild code the same case ends after one rebuild: the scope is ready and the record is counted as waiting.
- *When.* Any loss of bodies. By reading, also after a restore, since archives hold no serving bodies; I did not run a restore.
- *Smallest repair.* Keep only old parts that have a body and a live key. Tried: one rebuild, scope ready, number 1. If only some parts of a record are damaged, the others must not go on claiming the whole record; I did not try that.

## Minor findings

**F-SWSR2-04 · Minor, latent, does not block · a second build under a fresh budget is not charged.** `search.py`, `build` and `assemble`. Rule: D4 §10.6 (drawn from the task budget). Run: two builds of about 0.65 s each cost the task 690 ms in the fresh path and 1,342 ms in the ordinary one. Up to three further builds can run free. Work after `execute` is not charged either (by reading). No estimator is bound today. *Repair:* settle every build that runs under the fresh budget, also with no reservation left, over the whole of `assemble`.

**F-SWSR2-05 · Minor, does not block alone · guards without a test.** See Mutants. The most useful to add: the scheduler must offer the rebuild step (k01), the kept part that marks the record (k06), and the return of the unused fresh reservation (k08). The author's 20 random histories (`r2-walk-*`) do not test purge with rebuild: none has a purge step. After a correction or deletion the A builds are then refused: 517 append and rebuild operations ended with `purge_priority`, 202 ran.

**F-SWSR2-06 · Minor, recorded limit · cost of the new rule.**
- The check from the start of the cut takes 0.15 s at 10,000 spans, 0.53 s at 30,000, 1.3 s at 60,000 and 3.3 to 3.5 s at 120,000. The seek takes 3 ms. It runs only when the seek finds nothing, which is right. A partial A publication runs it twice inside the commit transaction, so other writes wait. The first of these (k04) looks redundant: the worker lock and the check of the published parts already exclude a change.
- Merging a kept part with its replacement copies both vectors of each shared chunk. Each further lasting failure adds one copy: 1, 2, 3, 4 extra over four rounds. Results stay right. A merge should keep one.

## Answers to the review questions

1. **Old findings.** Four of five closed; see above.
2. **Rebuild.** Appends, merges, rotation, restarts of the stateless job and repeated failures did not lose or duplicate a stage, or loop, in E1, E2 or A, apart from the three findings. Two vectors for one chunk can be published; search groups them by chunk. I found no way to see a retired key or purged content: publication waits for the purge, and kept parts are rewritten like any published part.
3. **Budget path.** No double spending and no double refund. After an exception in `execute` the reservation is settled. Three calls at once on one offer gave one answer and two refusals. An offer can be used up without an answer if the run fails later, as before this change. One release per answer. Remaining: F-SWSR2-04.
4. **Numbers.** Right against the published vectors in all my random histories; `unknown` only with an injected fault. They are wrong in F-SWSR2-01 and -03. Records are found as often as with R1 in my cells. The comparison with the old code (`baa56b5`) rests on the author's table, which meets the measure.
5. **Tests.** Six of 15 edits are rejected.
6. **Simplicity.** The counting code is shorter and clearer. In the rebuild the keep rule works on whole parts while coverage works on spans; findings 02 and 03 come from that. The repair of 02 removes code.

**The chunker round.** It shares `worker.py`. A chunk without a span now makes the whole record fail for good. That is a new way to reach the partial publication of findings 02 and 03. I found no other interference.

## Tests

Load 11 to 21 on a shared host; `nice 19`; PostgreSQL over TCP.

- **Repository modules, code unchanged:** 15 modules, 540 tests, no failure, 5 skipped: `index_rebuild_db` 8, `search_waiting_db` 43, `11a_db` 90, `index` 42, `index_e2` 23, `deletion` 38, `10b_db` 39, `16c_db` 24, `11b_db` 57, `11e_db` 17, `16c8c_db` 22, `keys` 24, `lifecycle` 24, `coordination` 20, `16c6a_db` 69 (all with the prefix `test_` or `test_increment`). The other modules of the report, and what needs a Unix socket, rest on the author's logs.
- **Directed cases:** 14 on R2 and, for comparison, 10 of them with the R1 rebuild file.
- **Random histories of the count:** the earlier harness with purge steps added; 3 seeds, 80 steps, both configurations: 2,444 numbers, none wrong, 26 `unknown`, all with an injected fault.
- **Random histories of the rebuild:** 3 seeds, 120 steps each, for E1, E2, A1 and A2, with append, merge, rotation (E1, E2), purge, failures and a cleared segment cache; then quiet work. All 12 ended with nothing waiting or staged. They did not reach the three blocking states; the directed cases did.
- **Trial repair:** passes the 13 directed cases I ran on it, 8 random histories, and `index_rebuild_db`, `search_waiting_db`, `10b_db` and `deletion`.

### Timings

Captured stores, query vector included, 12 calls per cell, engines in turn. Each engine found the record in all 108 calls. Median ms.

| Store | Class | R1 | R2 | R1 `unknown` | R2 `unknown` |
|---|---|---:|---:|---:|---:|
| 5,120 | orientation | 276 | 272 | 12 | 0 |
| 5,120 | recall | 344 | 337 | 0 | 0 |
| 5,120 | decision basis | 335 | 343 | 0 | 0 |
| 10,240 | orientation | 301 | 300 | 12 | 0 |
| 10,240 | recall | 564 | 559 | 0 | 0 |
| 10,240 | decision basis | 573 | 578 | 0 | 0 |
| 10,240 + 300 waiting | orientation | 324 | 318 | 12 | 0 |
| 10,240 + 300 waiting | recall | 917 | 902 | 1 | 0 |
| 10,240 + 300 waiting | decision basis | 907 | 909 | 0 | 0 |

### Mutants

15 single edits of mine, run against `test_index_rebuild_db` and `test_search_waiting_db`; the control passes.

- **Rejected, 6:** k02 the batch chosen by the seek alone, k03 completeness by the seek alone, k05 the pointer part not kept, k09 a short reservation not returned, k10 consumed without a reservation, k14 the reissue without its task.
- **Survive, 9:** k01 scheduling by the seek alone (a case of mine rejects it: the scheduler then offers nothing and the rebuild stands still), k04 no second check in the transaction, k06 the marking part not kept, k07 the partial check by the seek alone, k08 the fresh run not settled, k11 the old token limit, k12 the old deadline, k13 content not compared, k15 no last locator check. k04 and k07 cover for each other. k13 is partly covered by `consume`.

Other modules may catch some of these.

## Not examined

- A real restore, the daemon's own worker loop, and processes killed in the middle of a transaction.
- Paths that need a Unix socket; stores above 10,240 captured spans; the old code `baa56b5`.
- The chunker round itself, ranking quality, and the D4 and evidence texts.
- A bound estimator; there is none.

## Disclosures

- **Material findings.** The six above. I launched no agents.
- **Realized results.** I produced and reviewed test, timing and random-history results on synthetic stores. No study data and no gate evidence. Null envelope: apart from the findings, I found nothing material in what Tests lists; "Not examined" names the rest.
- **Variants.** Three code states were compared: R1, R2 and one trial of mine, made after I saw the failures and tried once, so nothing was selected among repairs. My harnesses were corrected during the work: name clashes, a reference that read through its own injected fault, a rotation that needs both exact tiers, and a cost test that first ran on an incomplete store. No criterion for right or wrong changed. The 15 mutants are not variants for selection. The author's history is known only from the report: three rebuild versions.
- **Tensions with accepted D1/D2 authority.** The findings rest on D4. For the numbers I rely on D1 1.22 F-46 item 3 as read by D-209. I searched `history/SEMANTIC_EVOLUTION.md` and the file names and challenge headings in `workplans/active/` by keyword. Found, as in the R1 recheck: F-080-01 (asserted by Sol, AI; against the reading of F-46.3; settled by D-209) and the orientation structure limit (D4 §22, open at D3). Neither bears on the findings. Not reached: Git history, records outside this tree, a full reading of every record.
