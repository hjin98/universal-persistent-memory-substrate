# UPMS Slice 1a-core · search waiting spans · Claude recheck of repair R3

23 December 2026 · SSDP 7.2.1 (no `protocol_version` assigned) · Reviewer: Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code; the reviewer wrote none of it. Claude wrote the D4 text it is judged against and the dispositions, so this is outside review of the code only.

**Subject.** Commit `ec66c94`, compared with R2 (`1379dd8`). Judged against D4 0.85 §§9.3 to 9.7, 10.3, 10.5, 10.6, 10.10 and the disposition of the R2 recheck.

| File | SHA-256 |
|---|---|
| `src/upms/index.py` | `561cb0a19d392692fc3d97066221e84dd04199c03dfeab68078a29070d714ed1` |
| `src/upms/index_jobs.py` | `c35a6f0d7e3efce682b9e0996d1db98d5f9ffe5a60ec52070b78ca8907b8892b` |
| `src/upms/purge.py` | `070ae3d9df55194abe1cf19efb7d48ff9c3a3e465fb36f0a1b5ce1ed71620cdd` |
| `src/upms/search.py` | `e7ecdf81067b7e9d8979879840f2ca4b882f3176102651dc85999e6b35f100d9` |
| `src/upms/similarity.py` | `326fcb0175a006b09c915a901dbcea18726930f3eaf19ec5386eb90f8f24f983` |
| `tests/test_index_rebuild_db.py` | `fda2fd35f0d98a01cbcbfb93032aa04dfc5f4a47c0f9a9a16a52e97803af6f86` |
| `tests/test_search_waiting_db.py` | `45edee6093cc274bdd075afd8c1736816b82dd9ece163fe22a130f9e3c18463d` |
| `tests/test_increment16c_db.py` | `5750cc9a3c214f4c1c27fa74da77deb3215737b97230cc509dfa69d33acd643a` |
| `tests/review_mutants.py` | `ec5f9947cd76bcc7f6511949295d8a0e74131434e46af9a2ece32e2fe0912035` |
| D4 0.85 (as ratified) | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| Evidence 1.89 (as ratified) | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |

## Verdict: NO-PASS

The three blocking defects of R2 are repaired. In every history I ran on R3, the stated numbers were right. All 63 valid random histories drained to zero. The directed cases below do not. Two new defects block. Both need lost index data, and both have a small repair.

1. **F-SWSR3-01.** When a damaged part is dropped, its spans can wait for ever. No work is offered for them. The count stays honest.
2. **F-SWSR3-02.** Each unreadable part adds its own entry to the answer. With about 200 such parts, `search` returns nothing in any class, although the exact index is healthy. With 46, recall returns nothing.

R2 passes the rebuild cases of the first and all cases of the second. I tried small repairs for both. The failing cases then pass.

## SERIOUS CHALLENGE

None. The defects are in code, and D4 can be met.

## State of the old findings

| Finding | State | Evidence I saw |
|---|---|---|
| F-SWSR2-01, a purge during a rebuild loses vectors | **Closed** | My earlier cases on R3: deletion and correction in both configurations, redaction in configuration 1. No chunk lost, and the numbers are right |
| F-SWSR2-02, an old part hides new vectors | **Closed** | Both forms, both configurations: search compares all six chunks |
| F-SWSR2-03, a damaged part is kept and the rebuild repeats | **Closed as reported** | One rebuild, scope ready, the record counted as waiting, then healed to 0. The way damaged parts are now dropped causes F-SWSR3-01 |
| F-SWSR2-04, a second build is not charged | **Closed** | My ledger case: one fresh build costs 698 ms, two cost 1,349 ms. The ordinary path costs 684 and 1,341 ms |
| F-SWSR2-05, guards without a test | **Closed as asked** | My edits k01, k06, k08, k11, k12, k13 and k15 are each rejected by the two modules. New gaps: F-SWSR3-04 |
| F-SWSR2-06, cost of the rule | **Partly, recorded limit** | One sweep fewer at publication. The time at 120,000 spans and the duplicate vectors after a merge remain, as the author says. I did not time it again |

## Blocking findings

**F-SWSR3-01 · Major · spans of a dropped part are never offered for work.** `index_jobs.py` 1211 to 1224 (the swap) with `_missing` (the seek), and `purge.py` 116 to 124. Rule: D4 §9.3 (the indexer publishes before the delta is older than 60 s) and §9.5 (every serving structure can be rebuilt).

- *Case, run.* A rebuild has begun, so its cut is fixed. Note V is appended in part Q1, then note W in part Q2. Q1 loses its body. The rebuild publishes, drops Q1 and keeps Q2. Append looks for work only after the point recorded in Q2. V lies before that point and has no retry entry. No damaged part is left, so no rebuild is offered either.
- *A second form, run.* The damaged part is the first part of a long record, and Q1 holds its tail and V. Q1 is dropped as a dependent tail, although it is healthy.
- *Result.* The work done is one rebuild, then nothing. V has no vector. The answer says embedding 1, `exact`, for ever, and append refuses with `index_not_due`. Both forms fail in both configurations. R2 heals all four cases to 0.
- *A third form, run, fails in both configurations. R2 fails it too (configuration 1 run).* A part that has lost its body also holds a note to be deleted. A later note is appended under the new barrier before the purge runs. The purge drops the damaged part. Its healthy neighbour note is then stranded in the same way.
- *What ends it, by reading.* A new barrier in the scope, or a rebuild that a person asks for.
- *Smallest repair.* When a published A part is dropped without a replacement for its spans, clear the recorded seek point (`scan`) of the A parts that stay in the scope. Tried in the swap and in the purge: all six cases heal to 0, in both configurations.
- *Why it blocks.* The indexer never finishes, nothing reports that it has stopped, and the repair of F-SWSR2-03 made the first two forms.

**F-SWSR3-02 · Major · many unreadable parts leave no room for the results.** `search.py` 1571 to 1619. Rule: D4 §10.10 and §10.3 step 8. A page has a structure limit, and exact items are kept before proposals. §9.3 also says that exactness is unaffected when indexing falls behind in an outage. Each entry alone is allowed, since §9.3 asks for an unread part to be reported. What fails is the sum.

- *Cause.* R2 left a damaged scope out and named it once. R3 goes on after each failed part, which is right, but writes one `skipped` entry per part. The entries carry no part identity, so they are equal. Each takes about 75 to 85 reference tokens of the structure part.
- *Case, run.* One scope, six exact matches, page size 5, the class limits as shipped. Only the vector parts are unreadable. E1 and E2 are whole.

| Unreadable parts | R2, recall | R3, recall | R3, explanation and decision basis |
|---:|---|---|---|
| 46, bodies lost | 5 items | no page, sent to explanation | 5 items, 46 entries |
| 91, bodies lost | 5 items | no page, sent to explanation | 5 items, 11,856 of 12,000 tokens |
| 91, keys cannot be unwrapped | 5 items | no page, sent to explanation | 5 items, 11,653 of 12,000 tokens |
| 201, bodies lost | 5 items | no page, `page_over_limits` | no page, `page_over_limits` |

- *Result.* With 201 parts the reader gets nothing in any class and no next call, until the vectors are rebuilt. R2 answers all four cells. One unreadable part of 91 does no harm in R3.
- *When.* A full part holds 256 spans, so 46 parts are about 12,000 spans and 201 about 51,000. Many small parts reach it sooner. All of them must be unreadable: lost bodies, or a key service that does not answer. A restore empties the serving schema. The scope is then named once, so a restore is not affected.
- *Smallest repair.* Write one entry for each scope, part kind and reason, with a number if wished. Tried with 91 parts: recall gives 5 items and one entry.
- *Why it blocks.* An outage of the optional route takes the exact route down with it. R2 did not do this. It is the failure that D-209 removed for waiting spans (SC-16C8C-01).

## Minor findings

**F-SWSR3-03 · Minor, does not block · a healthy vector is dropped although nothing replaces it.** `index_jobs.py` 1211 to 1224. Rule: D4 §9.5 (the old segments serve until the new set covers the population). *Case, run, both configurations:* the first part of a long record is damaged. The part with its tail also holds healthy note H. H fails for good in the rebuild. R3 drops the tail part, and H loses its vector. R2 keeps it. The answer states 1, `exact`, and by reading H keeps a retry entry. The author names this limit. It needs damage and a lasting failure together. *Repair:* keep a tail part whose dangling record is complete in the new set. Not tried.

**F-SWSR3-04 · Minor, does not block alone · guards without a test.** Of 20 new edits of mine, 12 survive (see Mutants). The one to add first is q07: the purge of a damaged published part must also drop its dependent tails. Without that guard my directed case (configuration 1) ends with chunks 0 and 1 lost and embedding 0, `exact`. R2 has that defect and R3 repairs it, but none of the three modules I ran covers it. The cases of F-SWSR3-01 and -02 also need tests.

**F-SWSR3-05 · Minor, recorded limits, by reading.**
- While one published A part is damaged, append is neither offered nor accepted. New notes then wait for the whole rebuild. The count shows them.
- A budget stop inside a part can write two `work_budget` entries.
- A body that exists but does not authenticate counts as embedded and starts no rebuild. This was so before R3, and the author says so.

## Answers to the review questions

1. **Old findings.** Five closed, one partly (a recorded limit).
2. **The new rule.** Right for the numbers and for what search compares. I found no vector lost with a false 0, no chunk shown twice and no unreadable vector compared. No rebuild repeated without end. It fails to drain in F-SWSR3-01.
3. **Budgets.** Each build is charged once. A failed build is settled. Three calls at once on one offer gave one answer and two refusals. The unused reservation is returned, and the fresh token and content limits are used. The author's ledger log holds only a shell error, so the report's 1,324 and 1,337 ms are not supported by it. My own run gives the same picture.
4. **Changed tests.** None is weaker. `test_increment16c_db` now expects both copies of a chunk to be compared and one result, which is what §10.3 step 4 asks. `test_index_rebuild_db` now expects the old first part to stay when a later append holds the tail. That follows from the retention rule, and the vectors and numbers are still checked. The author changed this expectation after a first failing run; I checked it against the text, not against the log.
5. **New tests.** The seven guards of F-SWSR2-05 that I edited again now each have a test that fails without them. Of 20 further guards, 8 have one. The directed damage tests hold one scope with few parts and no append after the cut, so they do not reach either blocking case. The author's random walks take 24 steps a seed on average, and their logs show no loss of index data.
6. **Text and code.** Apart from the findings I saw nothing that the text refuses, and no refusal of what it admits.

## Tests

Shared host, load 7 to 25, `nice 19`, PostgreSQL over TCP. For some minutes seven of my test processes ran instead of the agreed six; I then stopped one batch and ran it later.

- **Repository modules, code unchanged:** `test_index_rebuild_db` and `test_search_waiting_db`, 72 tests, no failure, 1 skipped. With `test_increment16c_db` as the control of the mutants: 96 tests, no failure. The other modules of the report rest on the author's logs.
- **Random histories of the count:** fresh seeds 9101, 9102 (60 steps, both configurations) and 9103 (40 steps, mixed). No wrong number. 15 `unknown` with seed 9101, all with an injected fault.
- **Random histories of vectors and numbers:** new harness with an independent reference that recounts bytes from the text and reads only usable parts. After each step it checks the numbers, the set of vectors compared, duplicates and vectors taken away. At the end it lets the scheduled work run until none is left. Steps: writes, append, rebuild, merge, corrections, redactions, deletions, tags, failures, batch and size changes, events between build and publication, dead workers, and lost bodies, summaries, keys and staged parts.
  - *With loss of data:* 39 histories, seeds 401 to 404, 78 and 301, both configurations (301: configuration 2 only). 10,516 scope entries, 1,814 vector checks, 344 damage steps, 89 purge steps. Nothing wrong, and all drained to zero.
  - *Without loss:* 24 histories, seeds 405 to 407. 6,236 entries, 1,104 vector checks, 51 purge steps. Nothing wrong, and all drained to zero.
  - 454 numbers were `unknown`, all with an injected fault. One history needed 38 merges at the end and met the harness's limit of 40 rounds. I ran it again with a higher limit: the merges fall from 44 parts and stop.
  - These histories did not reach F-SWSR3-01. The directed cases did. On R2 the same harness reported a wrong number in its first history and then stopped with an error in its own explanation step. So it can see errors.
- **Directed cases:** the four stuck cases, purge after damage, purge of a damaged first part, the healthy neighbour, an emptied serving schema during a rebuild, and many unreadable parts, on R3 and for comparison on R2 where that says something.
- **Trial repair:** three small changes in a copy: the seek point cleared in the swap and in the purge, and one `skipped` entry per scope, part and reason. All directed cases of the two blocking findings pass. 36 random histories (seeds 401 to 404 and 78) pass. `test_index_rebuild_db`, `test_search_waiting_db`, `test_deletion` and `test_increment10b_db` pass too: 149 tests, 1 skipped. The purge change came after the first of these history runs (seed 401). F-SWSR3-03 stays, as expected.

### Mutants

Single edits of mine, against `test_index_rebuild_db` and `test_search_waiting_db`; the q edits also against `test_increment16c_db`. The control passes. Other modules may catch some of the survivors.

- **Rejected, 15:** the seven k edits named above; q02 a build trusts staged parts without a body, q06 a tail kept without its first part, q09 the count trusts a tail's mark, q10 the count reads unusable parts, q11 search reads a part without a key, q12 a damaged scope is not ready, q13 a lost key is ignored, q20 parts after the cut are dropped.
- **Survive, 12:**
  - q01 the scheduler trusts staged parts without a body.
  - q03 and q04 append is accepted, or offered, while a part is damaged.
  - q05 publication ignores a lost staged part.
  - q07 the purge drops a damaged published part alone. My directed case rejects it, with a false exact 0.
  - q14 a missing summary is ignored.
  - q15 the window of a rendering is ignored in the count.
  - q16 the compile time of a fresh run is not charged.
  - q17 a part that fails while it is read ends the scope.
  - q18 the dependency rule mixes embedding versions.
  - q19 the count is checked from the filtered spans only.
  - q21 a damaged part after the cut is kept.

## Not examined

- A real restore, the daemon's own worker loop, and processes killed inside a transaction. A dead worker was simulated by an error between build and publication and a released job slot.
- Two workers at the same moment. Work between the steps of a build was interleaved, not run in parallel.
- Paths that need a Unix socket; timings; ranking quality; a bound estimator (there is none).
- The chunker, and the D4 and evidence texts themselves.

## Disclosures

- **Material findings.** The five above. I launched no agents.
- **Realized results.** I produced and reviewed test, ledger and random-history results on synthetic stores. No study data and no gate evidence. Null envelope: apart from the findings I found nothing material in what Tests lists; "Not examined" names the rest.
- **Variants.** Three code states were compared: R2, R3 and one trial of mine. The trial grew in three steps after I saw failures: the swap, the grouped entries, the purge. Nothing was selected among repairs. My history harness was corrected five times: a simulated worker death kept its job slot; records under a restriction tag were counted as work; a check that itself ran a step; name clashes; cases that shared one database. Histories run before these corrections are not used as evidence for draining. No criterion for right or wrong numbers changed. The mutants are not variants for selection. The author's history is known only from the report: four states.
- **Tensions with accepted D1/D2 authority.** The findings rest on D4. For the numbers I rely on D1 1.22 F-46 item 3 as read by D-209. I searched `history/SEMANTIC_EVOLUTION.md` by keyword and the file names in `workplans/active/`. Found, as in the earlier rechecks: F-080-01 (asserted by Sol, AI; against the reading of F-46.3; settled by D-209) and the orientation structure limit (D4 §22, open at D3). The second touches F-SWSR3-02 only in that orientation has little room; the finding does not depend on it. Not reached: Git history, records outside this tree, a full reading of every record.
