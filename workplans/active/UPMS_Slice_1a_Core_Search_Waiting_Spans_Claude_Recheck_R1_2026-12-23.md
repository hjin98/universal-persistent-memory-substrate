# UPMS Slice 1a-core · search waiting spans · Claude recheck of repair R1

23 December 2026 · SSDP 7.2.1 (no `protocol_version` assigned) · Reviewer: Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code; the reviewer wrote none of it. Claude wrote the D4 and evidence text it is judged against, so this is outside review of the code only, not of that text.

**Subject.** The repairs of F-SWS-01 to -07 in the export of commit `8d7543a`, compared with the first version (`5393d01`) and with the search code before the change (`baa56b5`). "R1" below means the repaired code. Judged against D4 0.85 §§10.3, 10.5, 10.6, 10.10, 13.1, 13.2, evidence 1.89 (Q4-7, Q4-8) and the disposition of 23 December.

| File | SHA-256 |
|---|---|
| `src/upms/search.py` | `4a882740ea03dd8e09face30a1da44e17ff0c5379933cad0ae44bc764de5f0fb` |
| `src/upms/escalation.py` | `b0d0adbfb2af0a597b87ff2b1fcb20cb235607a72bd3adafbceb022cb3f80dc3` |
| `src/upms/release.py` (unchanged) | `51f677924db455f91b697f0d87553f212817da97c8376fc1b6471c830e53edfe` |
| `src/upms/delivery.py` (unchanged) | `80648e8942d97792ae1ba4c8c3f107babf732ad006216bdf6b3e8c2edeaf8975` |
| `tests/test_search_waiting_db.py` | `1380a0eaabbd47983b7c002100257fa78c91f880763af34225ca979e3ca3160f` |
| `tests/review_mutants.py` | `2f5ce87914643c3df7a3d5123a45f1b826cefc9b50f6cd3c3c74e8d84e85aeb7` |
| D4 0.85 | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| Evidence 1.89 | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |

The D4 and evidence hashes match the ratification of D-209.

## Verdict: NO-PASS

The seven repairs do what they were asked to do, and `search` again finds what it found before the change. One new defect blocks:

- **F-SWSR1-01.** The count now runs last, and one time check in front of it turns both numbers into `unknown` once the engine cap is used up. The numbers are already in memory at that moment. At orientation, a scope of 5,120 captured spans, with everything indexed and embedded, answers `unknown` in 20 of 20 calls. The first version said 0, correctly, in all 20.

The repair is a few lines. A trial of it gave exact numbers in nearly all of those calls and found no fewer records.

A second defect is serious but is **not part of this change** and does not count against it: an index rebuild can lose vectors for good, also in the served configuration, and the answer can then state an exact 0 (F-SWSR1-02). It belongs to the index build and needs its own repair.

## SERIOUS CHALLENGE

None. Both defects are in code. D4 0.85 §10.5 can be met.

## State of the seven findings

| Finding | State | My evidence |
|---|---|---|
| F-SWS-01, `unknown` that never ends | **Closed** for its cause | Records whose published parts keep a continuation pointer give exact numbers, 0 included (up to 7 pointers left in one history). F-SWSR1-01 brings back the same outcome by another cause |
| F-SWS-02, the count takes the time of the search | **Closed** for finding records | In my subset R1 finds the record as often as the old code, within the agreed noise (table below). The price is F-SWSR1-01 |
| F-SWS-03, stored estimate without a check | **Closed** | The refusal goes through the checked release and states a fresh estimate. Its budget comparison is incomplete: F-SWSR1-03 |
| F-SWS-04, refused reservation forgotten | **Closed** | The refusal lasts over rebuilds and the partial reservation is returned once. The mutant that keeps it is rejected |
| F-SWS-05, partly published records | **Closed**, beyond the recorded limit | Numbers counted from stored locators equal the reference: 658 locator counts over 1,255 records. Limit for very long records: F-SWSR1-04 |
| F-SWS-06, unsteady test | **Closed** | `test_Q4_8c` passed 12 of 12 repeats, 6 at a time |
| F-SWS-07, conditions without a test | **Closed** as asked | The 26 mutants of the report are rejected by their named tests, as its logs show. I read these logs and did not run them again. Other gaps: F-SWSR1-05 |

## New findings

### Blocking

**F-SWSR1-01 · Major · numbers that are known are stated as `unknown`.** `search.py` 797–798 and 836, called at 1659–1661.

- *Cause.* `execute` computes both coverage deltas for the search itself, whatever time is left. The spans that wait are these deltas. The count starts after the retrieval routes, under the same deadline. When the cap is used up, `_metadata_window` stops it before it reads the deltas. Both numbers become `unknown`.
- *Rule.* D4 §10.5: "An execution that stopped early leaves the numbers it established exact." Evidence Q4-7 (e) names the mutant "an established number turned unknown by a later stop". Here the routes stop and the known delta is dropped.
- *Failing case.* Any search that uses its whole engine cap. Of the R1 calls I timed:

| Store | Class | R1 `unknown` | First version | Trial repair `unknown` |
|---|---|---:|---:|---:|
| 1,024 and 2,560 captured spans, nothing waiting | orientation | 0 of 40 | 0 of 40 | 0 of 40 |
| 2,560 captured, 300 waiting | orientation | **10 of 10** | 0 of 10 | 0 of 10 |
| 5,120 captured, nothing waiting | orientation | **20 of 20** | 0 of 20 | 0 of 20 |
| 10,240 captured, nothing waiting | orientation | **20 of 20** | 20 of 20 | 0 of 20 |
| 20,224 captured, nothing waiting | orientation | **20 of 20** | 20 of 20 | 2 of 20 |
| 20,224 captured, nothing waiting | recall, with vector | **7 of 10** | 0 of 10 | 0 of 10 |
| 20,224 captured, 300 waiting | orientation | **10 of 10** | 10 of 10 | 2 of 10 |
| 20,224 captured, 300 waiting | recall | **10 of 10** | 0 of 10 | 0 of 10 |
| 20,224 captured, 300 waiting | decision basis | 1 of 10 | 0 of 10 | 0 of 10 |
| 3,000 to 8,000 cloned spans | orientation | **80 of 80** | 60 of 80 | 2 of 80 |
| 25,000 to 60,000 cloned spans | recall and decision basis | **60 of 60** | 60 of 60 | 10 of 60 |

- *Effect.* The answer cannot say how much waits in just the stores where much can wait, and it hints at a gap where none exists. This does not end by itself. It is worse than the first version in six of the rows.
- *Not disclosed.* The report's table of store sizes shows found records and times. It does not say that the numbers were `unknown` in these cells.
- *Smallest repair.* Take the indexing number and the embedding number of records that are not mixed without the time check. Keep the check for `_missing_chunks` alone. The two short queries (policy and exclusions) can run in the same place or before the similarity route. I tried this edit: `test_search_waiting_db` (34 run, 1 skipped) and `test_increment11a_db` (90 run) pass, and one random history stays right. In the timings it found as many records as the old code, within noise. The count takes 1 to 15 ms.
- *Test to add.* Let the engine cap run out in the routes for real, and require both exact numbers. Q4-7 (e) injects its stop after the count, so it cannot see this.

### Serious, outside this change; needs its own repair

**F-SWSR1-02 · Major · an index rebuild can lose vectors for good.** `index_jobs.py`, `begin` (the parts a rebuild retires), `_missing` and `publish` (which clears retries). The file is the same in the first version. The search code reads the catalog correctly; the catalog is wrong.

- *Case, configuration 1 (served) and configuration 2.* (1) A long record's embedding stops at the body limit: part P1 holds chunks 0 to 2 and a pointer. (2) A rebuild starts, the record fails once in it, and the batch goes on past it. (3) An append finishes the record: part P2 holds chunks 3 to 5, and the shared retry entry is deleted. (4) The rebuild ends. Nothing tells it that the record is missing.
  - If P2 also holds a later record, P2 stays and P1 is retired. Chunks 0 to 2 have no vector. The catalog calls the record complete, and **the answer states embedding 0, `exact`**.
  - If P2 holds nothing later, both are retired. All six vectors are gone. The answer counts the record, correctly.
  - In both, a further append says `index_not_due`: nothing brings the vectors back before another rebuild.
- *Evidence.* A fixed test reproduces the first form in both configurations and the second in configuration 1. The random histories found it first. In them it appeared in some runs of one seed and not in others, because record names are random and the work then runs in another order.
- *Effect.* Similarity silently misses the lost text, and the exact number is wrong under §10.5 ("whose vector is not published, whatever the state or outcome of its job").
- *Smallest repair.* An append must not delete a retry entry that a running rebuild still needs; or the rebuild, before it publishes, checks without its seek point that every span up to its cut is in its own parts. A part with a pointer may retire only when the replacement holds that record.
- *Not checked.* Tiers E1 and E2 share this code. Their delta is searched and counted, so I expect no wrong answer there, but I did not test it.

### Minor; recorded limits are enough

**F-SWSR1-03 · Minor, latent · a spent estimate that now fits is still refused.** `search.py`, the refused-reservation branch in `build` (about 2136–2146). The product's `escalation.estimate` returns nothing today, so only a patched estimator reaches this.
- Stored estimate 7,000 ms over two scopes, 6,500 ms left, one scope withdrawn: the fresh estimate is 6,000 ms and fits. The answer is `escalation_required{6000}`. D4 §10.3 step 2 and §10.6 ask for approval only when the estimate does not fit.
- Each repeat refuses again and makes a new pending approval: three repeats, three approvals. The first version returned the same one.
- With no fresh estimate the answer is `recovery_unavailable{coverage_unavailable}`. §10.10 keeps that reason for restore coverage that cannot be read, and for cases where no call can help. A plain search does complete here.
- *Repair.* Try the reservation once more with the fresh estimate, and refuse only if it does not fit. Without an estimate, offer the plain search. Do this before an estimator is bound.

**F-SWSR1-04 · Minor · a very long mixed record overruns the cap.** `_missing_chunks` (751–790). The loop that cuts the record again does not check the deadline. A mixed record of 264 KB at recall (cap 1 s) spent 1.33 s there; the call took 1.98 s and embedding was `unknown`. Every search repeats this while the record is mixed. Configuration 2 only, which serves no one yet. *Repair:* check the deadline in the chunk loop.

**F-SWSR1-05 · Minor · conditions without a test.** See Mutants. The most useful to close: an embedding failure must leave the indexing number exact (n11), the engine cap must really stop the count (n12, n15), and the refusal must check the epochs of all scopes (n19).

## Answers to the review questions

- **Is every stated number exact?** Yes with respect to the published catalog, on every history I ran. The one wrong number came from F-SWSR1-02. The reference cuts the chunks again and reads the stored vectors; it shares no counting code with the product.
- **`unknown` only when not established?** No: F-SWSR1-01.
- **Refusal paths.** Budget accounting, the release right over all scopes and the owner's approval after a refusal are right. A page approved by the owner and rebuilt after a withdrawal is drawn down once. A second use is refused. Remaining: F-SWSR1-03. The checked refusal now builds again when any scope's epoch moves, up to the four builds that D4 allows; that is acceptable.
- **Simplicity.** The reuse of the deltas is the right design and is shorter than the query it replaced. Two parts can go: the branch for `embedding_input_too_long`, a state that today's worker never reports, and the `continued` clause, for which I found no case that changes a number (n05). The repair of F-SWSR1-01 also removes time checks.

## Tests

Load 7 to 24 on 32 cores. Another job was running. Mine used `nice 19` and mostly up to eight processes.

- **Repository modules, code unchanged.** 15 modules, 554 tests: `search_waiting_db` 34, `11a_db` 90, `11b_db` 57, `11c_db` 40, `11e_db` 17, its three repair modules 19, 11 and 4, `16c6a_db` 69, `16c8a_db` 32, `16c8b_db` 88, `16c8c_db` 22, `coordination` 20, `release` 13, `skeleton` 38. All pass except one error: `test_S6_offsite_authenticated_log_excludes_names_from_purged_frame` needs a Unix socket.
- **Blocked or skipped here.** 22 skips: 16 in `16c8b_db`, 4 in `16c8a_db`, 1 each in `search_waiting_db` and `skeleton`. The skip conditions I read name Unix sockets, a local daemon or `rclone`. The report's logs have these modules without skips.
- **Not run.** The other 15 modules of the report.
- **Random histories.** Capture, index, embed, merge, rebuild, retry, correct, redact, delete, suppress, embargo and render; filters, later pages, two scopes; injected deadline, missing key, missing body, unreadable payload. 15 seeds of up to 110 steps, 6 of them in both configurations: about 8,900 number entries, none wrong, none `unknown` without an injected fault.
- **Histories of partly published records.** 6 seeds, 3,636 entries in their last runs, none wrong. One of these seeds gave a wrong embedding number in about half of its repeats: F-SWSR1-02.
- **Probes.** Four refusal paths, three sizes of long mixed records, and the fixed test of F-SWSR1-02.

## Timings

Timed apart from my other runs. Load 7 to 12. Four engines took turns on the same store: old, first version, R1 and the trial repair. "Found" means the one matching record was returned. Numbers are found calls and median time.

| Store | Class | Old | First | R1 | Trial |
|---|---|---|---|---|---|
| 3,000 cloned | orientation | 20/20, 257 ms | 9/20 | 20/20, 265 ms | 20/20, 263 ms |
| 5,000 cloned | orientation | 20/20, 277 ms | 0/20 | 20/20, 277 ms | 20/20, 280 ms |
| 6,500 cloned | orientation | 20/20, 285 ms | 0/20 | 18/20, 288 ms | 20/20, 299 ms |
| 8,000 cloned | orientation | 6/20, 295 ms | 0/20 | 12/20, 302 ms | 5/20, 295 ms |
| 25,000 cloned | recall | 10/10, 1,224 ms | 0/10 | 10/10, 1,218 ms | 10/10, 1,269 ms |
| 25,000 cloned | decision basis | 10/10, 2,228 ms | 0/10 | 10/10, 2,226 ms | 10/10, 2,262 ms |
| 40,000 cloned | recall | 10/10, 1,369 ms | 0/10 | 10/10, 1,381 ms | 10/10, 1,420 ms |
| 40,000 cloned | decision basis | 10/10, 2,377 ms | 0/10 | 10/10, 2,411 ms | 10/10, 2,440 ms |
| 60,000 cloned | recall | 0/10, 1,381 ms | 0/10 | 0/10, 1,377 ms | 0/10, 1,397 ms |
| 60,000 cloned | decision basis | 10/10, 2,524 ms | 0/10 | 10/10, 2,565 ms | 10/10, 2,617 ms |
| 5,120 captured | orientation, with vector | 10/10, 254 ms | 10/10 | 10/10, 258 ms | 10/10, 253 ms |
| 10,240 captured | orientation, with vector | 10/10, 289 ms | 0/10 | 10/10, 285 ms | 10/10, 292 ms |
| 10,240 captured | recall, with vector | 10/10, 562 ms | 10/10 | 10/10, 546 ms | 10/10, 540 ms |
| 20,224 captured | orientation, with vector | 0/10, 371 ms | 0/10 | 0/10, 363 ms | 0/10, 357 ms |
| 20,224 captured | recall, with vector | 10/10, 1,021 ms | 10/10 | 10/10, 1,067 ms | 10/10, 1,039 ms |
| 20,224 captured | decision basis, with vector | 10/10, 966 ms | 10/10 | 10/10, 1,011 ms | 10/10, 979 ms |

The cells at 1,024 and 2,560 spans, those without a vector and those with 300 waiting show the same picture: R1 found as many as the old code in each. **The disposition's measure is met.** In the captured stores the vectors are random units, except those of the matching record, and a call "without vector" has the query's vector withheld.

One run was lost: the decision-basis cell at 2,560 captured spans with 300 waiting. It was not repeated.

## Mutants

26 edits of mine on the new code, each run against `test_search_waiting_db`, with an unmutated control that passed. Some survivors were also run on the random histories.

- **Rejected by the module, 6:** n01 name order, n06 mixed record keeps catalog marks, n16 reservation not returned, n22 any missing chunk marks the whole record, n23 age rounded up, n24 reason left out.
- **Survive the module but fail my histories, 8:** n03 part with only a pointer skipped, n04 vectors of another version used, n08 filtered neighbour's delta not merged, n09 filtered scope without pending spans skipped, n10 missing body ignored, n21 first chunk never missing, n13 configuration 1 counts renderings, n26 embedding of any version. The behaviour is right; the suite does not guard it.
- **Survive everything I ran, 12:**
  - n11 an embedding failure erases the indexing number; n12 no time check in the vector scan; n15 no deadline for the count. My histories cannot see these, since they accept `unknown` after an injected fault.
  - n17 a spent offer is consumed; n18 the plan runs without an estimate; n19 the refusal's epochs not checked; n20 an estimate that fits after a refused reservation. My histories do not reach these paths.
  - n02 a rendering's vector counts for the original; n14 exclusions of other versions; n25 indexing without the analysis version. Each changes behaviour in principle, or relies on a filter applied earlier. I did not settle which.
  - n05 the `continued` clause and n07 the `embedding_input_too_long` branch: removal candidates, see Simplicity.

Only one module was used here. Another module may catch some of these.

## Not examined

- Any path that needs a Unix socket, and the peer-process and offsite tests.
- Ingestion at the size of core §14.2, and stores above 20,224 captured or 60,000 cloned spans.
- E1 and E2 under F-SWSR1-02.
- An estimator bound in the product; there is none.
- The quality of ranking and of similarity.
- The parts of the change that the first review found right and that R1 did not touch, beyond the module runs.
- The D4 and evidence texts themselves.

## Disclosures

- **Realized results.** Test, timing and random-history results on synthetic stores. No study data and no gate evidence. Null envelope: outside the findings above I found nothing material in what is listed under Tests and Timings; "Not examined" lists the rest.
- **Variants.** Four engines were compared: old, first version, R1, and one trial repair of mine. The trial was made after a large-record probe and the report's timings suggested the cause, and before the timing runs. It was the only repair tried, so nothing was selected among repairs. My reference and harnesses were corrected during the work (a correction step, a rendering step, a diagnostic print, the timing parser, the configuration set in the fixed test). None of these changed how a number is judged. The 26 mutants are not variants for selection. The report's own history is known only as it states it.
- **Tensions with accepted D1/D2 authority.** The judgment rests on D1 1.22 F-46 item 3 in the reading accepted by D-209, and on D2 1.18's engine-cap clauses. Searched by keyword, with the main records read: `workplans/active/` and `history/SEMANTIC_EVOLUTION.md`. Found: the reading's section "What speaks against it" (asserted by Claude, AI; bound to F-46 item 3; settled by D-209); F-080-01 (asserted by Sol, AI, raised as a SERIOUS CHALLENGE on R-46 against D1; settled by D-209); and the orientation structure limit (D4 §22, open at D3). None bears on the findings. Not reached: the Git history, records outside this tree, and a full reading of all records behind D-209.
