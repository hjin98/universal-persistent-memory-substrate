# UPMS increment 16c: what the full sizes of seven cases would cost

- Date: 24 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Method: SSDP 7.2.1 (no `protocol_version` is assigned). Base: export of commit 7d804a4. Amendments 1 to 6 are read with D4 0.85 and evidence 1.89.
- **Nothing here is acceptance evidence.** The product will still change (F-CT2-01 and F-CT2-02). Every full-size figure is an estimate, except where it says "measured".
- Only tests and `tests/README.md` changed. `src` and `tools` are identical to 7d804a4.

## Result in short

| Case | Full size | Expected cost of one full run | Can it pass today? |
| --- | --- | --- | --- |
| T159 | 100,000 F-ENV records | 14 to 20 h, 85 to 110 GB of disk, 3 to 8 GB of memory | **No.** The search budget runs out, and the index is larger than the default allocation |
| T145 | 100,000 records, 1,000 plans after each publication | More than a year (about 350 to 460 days in one process) | **No**, not as the test and the product stand |
| T168 | Burst of 1,000. No text fixes the store | Empty store: 18 to 30 min. Store of 100,000: 13 to 19 h | Empty store: nothing found that stops it. Large store: the hour for the requests is at risk |
| T97 | 100,000 events in the **year**, burst of 1,000 | 6 to 13 h, 4 to 6 GB of disk, 2 to 9 GB of memory | Unsure. The burst may not fit into its hour |
| T155 | No text fixes a size | Seconds without a store. 9 to 10 h with 100,000 records | Yes. The store made no difference to the result up to 2,000 records |
| X6 | 1 capture per second at the bound workload | **2.4 min, run: passed** | Yes, on the simulated clock |
| BK-1 | 100,000 F-ENV records | 5 to 8 h, 33 to 40 GB of disk, under 1 GB of memory | Nothing found that stops it |

## How the numbers were made

- F-ENV has 10,000 records of 512 bytes, then 90,000 of about 119 KB. A prefix says nothing about the large ones. So small and large records were measured apart (`UPMS_F_ENV_FIRST=10000`). Estimate = 10,000 x small cost + 90,000 x large cost.
- Host: 32 cores, 62 GB of memory, a fast local disk, lowest priority. Load 4 to 9, mostly 5 to 7. **Usually three other runs stood beside a timed one, at times four** (about 14:51 to 15:01 and 15:23 to 15:27).
- Captures vary by a factor of 2 with the load (65 to 156 ms per record in T97). The test process used little processor time there. The likely cause is waiting for the disk; this was not traced.
- The ranges cover the spread between runs. They do not cover a cost that appears only above the measured sizes (3,000 small or 1,000 large records, 0.3 to 3 % of the full size).
- F-ENV's text is almost all spaces. Real text would cost more in language detection (F-CT2-02) and in the index.
- "Peak memory" is the test and its database server. About 1.4 GB of it is the loaded language model.

## The cases

### T159 (evidence 1.89 §2.1 and the T159 row; annex 6.32, T159)

Full: 100,000 records. Suite: 240. The assessment is right.

| Records | Build | Index | Narrow, first / second | Discover | Peak memory | Disk |
| --- | --- | --- | --- | --- | --- | --- |
| 240 small | 19 s | 14 s | 0.4 / 0.3 s | 0.1 s | 1.7 GB | 66 MiB |
| 1,000 small | 126 s | 61 s | 0.9 / 0.7 s | 0.1 s | 1.5 GB | 100 MiB |
| 3,000 small | 327 s | 181 s | 2.1 / 1.7 s | 0.3 s | 1.6 GB | 197 MiB |
| 240 large | 36 s | 97 s | 11.4 / 11.5 s | 0.1 s | 2.4 GB | 569 MiB |
| 1,000 large | 144 s | 434 s | 49.6 / 50.1 s | 0.1 s | 3.0 GB | 2,030 MiB |

- Growth: all phases about linear. Per large record: build 0.15 s, index 0.40 to 0.43 s, each narrowing 0.05 s.
- Full size: build 4 h, index 10 to 11 h, each narrowing about 75 min if nothing stopped it.
- What stops it:
  - **The work budget.** The product allows 2 s. The test raises it to 60 s, which is reached at about 1,200 large records. With the product's 2 s the test already fails at 240 large records (measured, F-FS7-02).
  - **Disk.** See F-FS7-03. The full index does not fit the default allocation of 64 GiB, of which 13.74 GB are reserved.
  - The old test's loop stopped after 60 rounds of 256 spans, about 3,840 records. Its scope quota was 1 GiB. Both are now sized by the store.

### T145 (evidence T145 row; D2 1.18 §9.4)

Full: 100,000 records and 1,000 plans per sequence. Suite: 12 records, all 1,000 plans after each of two publications. The assessment is right for the records only; the plans are at full size.

| Records | Build | Index E1 | Merge and E2 | Per plan |
| --- | --- | --- | --- | --- |
| 12 small | 0.4 s | 0.1 s | 0.3 s | 0.034 s |
| 60 small | 4.2 s | 0.4 s | 1.0 s | 0.14 s |
| 250 small | 18 s | 1.4 s | 3.9 s | 0.58 s |
| 1,000 small | 66 s | 5.7 s | 12 s | 2.1 s |
| 12 large | 0.5 s | 0.8 s | 2.5 s | 2.4 to 2.7 s |
| 60 large | 4.0 s | 6.1 s | 9.8 s | 11.2 s |

- From 60 records on, and for the large ones, the runs used fewer plans (12 to 200). Memory stayed under 350 MB.
- Full size: the store and the two publications take 11 to 14 h. One plan then takes 4.5 to 5.5 h, and there are 2,000.
- **Caching in the reference matcher is not enough.** At 12 large records production took 107 s and the reference 185 s of the same comparisons (120 plans). Production analyses every candidate's text again (F-FS7-04).
- Other bounds: the merge needs two neighbours with at most 256 spans together. 100,000 records give such a pair; other sizes may not.

### T168 (evidence T168 row; annex 6.32 T168; profile 0.60 §3.7, D-128)

Full: 1,000 deletions requested within an hour. Suite: 8. No text names a store. 100,000 background records is my reading of "scaled to the pilot envelope".

| Burst, store | Capture and index targets | Requests | Purge | Ticks |
| --- | --- | --- | --- | --- |
| 8, none | 2.3 s | 0.7 s | 5.6 s | 40 |
| 40, none | 12 s | 4.8 s | 31 s | 200 |
| 100, none | 30 s | 12 s | 82 s | 500 |
| 200, none | 47 s | 27 s | 139 s | 1,000 |
| 400, none | 150 s | 98 s | 447 s | 2,000 |
| 40, 1,000 small | 16 s | 10 s | 66 s | 200 |
| 40, 300 large | 15 s | 6.9 s | 89 s | 200 |
| 40, 3,000 small | 16 s | 21 s | 85 s | 200 |

- Growth: exactly 5 ticks per deletion, 0.14 to 0.22 s per tick. Disk grew faster than the burst (109, 224, 594 MiB for 100, 200, 400); at 1,000 expect 1.5 to 3 GB. Memory 1.5 GB.
- Purge ticks looked slower with a store. That was the queue of index events left by building it, worked off once. It is not a scaling fault.
- With 100,000 records: build 3 to 4 h, index 6 h, requests 1 to 3 h, purge with the rebuild 3 to 4 h.
- Bounds: the hour for the requests (F-FS7-01). The old loop stopped after 600 rounds and charged 60 simulated seconds per tick, so 1,000 deletions would have missed the 24 h by construction. Now a tick costs the larger of one second and its real time.

### T97 (Amendment 4 point 6, D-214)

Full: 100,000 new events in the **year**, and 1,000 deletions in one simulated hour of month 7. **"100,000 events a month" in the request is twelve times too much**; the W-22 map has it right. Suite: 2,400 a year, no burst.

| Events a year | Ordinary month | Month 6, re-index | Month 9, embedding change | Burst | Run |
| --- | --- | --- | --- | --- | --- |
| 2,400 | 26 to 28 s | 53 s of 78 s | 52 s of 78 s | none | whole year, 448 s |
| 3,600 | 54 to 67 s | 80 s of 144 s | 78 s of 134 s | 100: requests 43 s, purge 28 s | **cut at 895 s, after month 10** |
| 6,000 | 85 to 115 s | 132 s of 242 s | not reached | not reached | **cut at 890 s, after month 6** |

- Growth: capture 65 to 156 ms per event, index 43 ms, re-index 42 ms per stored record, embedding change 27 ms. All linear. Deletions get dearer with the store (F-FS7-01).
- Full size: capture 2 to 4.5 h, index 1.2 h, re-index and embedding change 1.2 h, 1,000 ordinary deletions and 500 corrections 1 to 3.5 h, burst 0.7 to 2.5 h.
- Memory grew by about 80 MiB per 1,000 records. If that goes on, it reaches 9 GB, below the 14 GB of our test scopes.
- Bounds: the simulated clock runs at the real rate, so slow requests can push the burst past its hour. `finish_purge` allows 32 ticks per deletion, which was enough.
- Open in the text: "spread evenly" does not say whether within a month too. The test still captures on day 1 of each month.

### T155 (evidence T155 row; annex T155; D4 §12.7)

**No text fixes a store or a duration.** "At most 900 simulated seconds" in the assessment has no basis I could find. The rate, 1 event per simulated second, is already the full one.

| Store | Build | Index | Read all segments | Delete and purge |
| --- | --- | --- | --- | --- |
| none | - | - | 0.01 s | 0.9 s |
| 1,000 small | 71 s | 50 s | 0.1 s | 3.0 s |
| 2,000 small | 272 s | 98 s | 0.1 s | 5.8 s |
| 300 large | 33 s | 71 s | 0.03 s | 2.7 s |
| 1,000 large | 133 s | 235 s | 0.1 s | 7.0 s |

- The purge took 5 ticks each time. A run with 3,000 small records was cut at 600 s while indexing (build 452 s, under load).
- With 100,000 records: build 3 to 4 h, index 6 h, 13 to 16 GB of disk, 1.4 GB of memory.
- Not covered: the target always lies in a small segment of its own. A rewrite of a full segment of 256 large records was not timed.

### X6 (evidence X6 row; core 6.34 §14.2; D4 §16)

- Read as real captures at 1 event per second: 60 per simulated minute, 1,800 in all. **Measured at the full rate: passed, 142 s, 1.5 GB, 97 MiB.** With 20 per minute 55 s, with none 10 s.
- The windows still use the simulated clock, and the index jobs are begun and dropped, not worked. No text gives a backlog size. The peak rate of 10 per second for 60 s is not in the case.
- A real run of three windows (30 min with the daemon) would be a new test. It is described here, not built.

### BK-1 (evidence BK-1 row)

Full: 100,000 records. Suite: 24. The assessment is right.

| Records | Seed | Archive and checks | Restore | Disk |
| --- | --- | --- | --- | --- |
| 500 small | 26 s | 5 s | 27 s | 74 MiB |
| 2,000 small, twice | 99 / 85 s | 23 / 16 s | 187 / 100 s | 111 MiB |
| 4,000 small | 232 s | 67 s | 297 s | 142 MiB |
| 500 large | 39 s | 11 s | 62 s | 245 MiB |
| 2,000 large | 171 s | 42 s | 235 s | 801 MiB |

- Growth: linear within the spread. The two runs of 2,000 differ by a factor of 1.9 in the restore, through load.
- Full size: seed 2 to 2.5 h, archive 0.5 to 1 h, restore 3 to 4 h.
- Bounds: about three copies of 10 GiB on disk at once. The archive pin lasts 2 h, and building the archive should stay below it. The records are seeded in SQL with one span each, so the archive holds no large index.

## Findings

| No. | Finding | Evidence |
| --- | --- | --- |
| F-FS7-01 (product, scaling) | **Every deletion request reads all records of the scope and all of the tenant, five times each.** The two statements are in `src/upms/deletion.py` (lines 68 and 109). `ANALYZE` does not help. At 100,000 records a request takes 3.6 s or more. 1,000 in an hour leave 3.6 s each | Measured with cloned record rows: 0.16, 0.43, 1.1 and **3.6 to 3.9 s** at 1,000, 10,000, 30,000 and 100,000 rows. Real stores were slower at small sizes: 0.11, 0.19, 0.33 s at 100, 1,000, 2,500 records, a line that leads to about 9 s. Why they differ is not known |
| F-FS7-02 (product or text, T159) | The parts left unexplored are counted within the deadline of the search. When the search uses it up, the answer gives no sizes. T159 asks for the sizes | T159 with the product's own 2 s and 240 large records: one cell without a month and size 0, in place of three months. Whether "budget-limited, unknown" would satisfy T159 is for the owner of the text |
| F-FS7-03 (product, size) | A language without its own analyzer gets one index entry per character, also for spaces. The splitter tags part of F-ENV as `zh` with script `Hani`, which falls into that group (see F-CT5A-02). Full F-ENV would need about 80 GiB for E1 alone | One 119 KB record: 119,245 entries as `Hani` or `und`, 21 as English, 38 as `Hans`. 240 large records: 223 MiB of E1 for 27 MiB of text |
| F-FS7-04 (test and product, T145) | One plan over F-ENV costs hours, because both sides analyse the text again. The owner must choose: fewer plans, plans that match few records, or another store | The T145 table, and the time split at 12 large records |
| F-FS7-05 (test, T97) | **Before this change the year's full re-index and the embedding change never finished.** One job of 256 spans ran; the rest waited until the end of the year. The test passed all the same. Now both run to the end | Old test, segments counted each month: E1, E2 and A each keep one part in `building` from month 6 on, A two from month 9 on |
| F-FS7-06 (test, T168) | The rebuild "in progress throughout" is over at tick 11, whatever the burst: 11 of 40 ticks in the suite. The case asks for a concurrent rebuild. I corrected the comment, not the case | Tick count at bursts of 8 and 40 |

F-FS7-01 bears on "the burst in an hour" of D-128. If the full store is required, it should be repaired first. No SERIOUS CHALLENGE is raised. F-FS7-02 and F-FS7-04 may become one if the owner of the texts reads them strictly.

## What could be shared

- **T155 and T168** use the same store: same class, same capture, one English span per record. One store of 100,000 for both saves 9 to 10 h.
- **T159** needs the real language tags, so it needs its own store. T145 could use that one, but its test class differs.
- **T97 and BK-1** cannot share. T97 builds its store as the case itself. BK-1 has its own seeding.
- A way to do it: build once, then copy the database (`CREATE DATABASE ... TEMPLATE`) and the object folder per case. This is more than a small change: keys, services and the open instance belong to the class. Not built.
- Seeding in SQL as BK-1 does is about a third cheaper per large record than capturing, but it skips the capture path.

## Commands for the full runs (none was started, except X6)

From the root of the tree, with the usual test environment. T159, T145 and probably T168 with a store cannot pass today.

```
UPMS_T159_F_ENV_LIMIT=100000 python -W ignore -m unittest tests.test_increment16c8c_db.DiscoverEnvironment.test_T159_discover_over_the_seeded_environment_prefix_then_narrow_twice
UPMS_T145_F_ENV_LIMIT=100000 python -W ignore -m unittest tests.test_increment16c8b_db.IndexSequenceCases.test_T145_small_seeded_sequence_compares_deletions_merges_and_renderings_with_reference
UPMS_T168_BURST=1000 python -W ignore -m unittest tests.test_increment16c8c_db.PurgeWorkload.test_T168_many_deletions_during_ingestion_and_a_rebuild_each_reach_purged_live
UPMS_T168_BURST=1000 UPMS_T168_F_ENV_LIMIT=100000 python -W ignore -m unittest tests.test_increment16c8c_db.PurgeWorkload.test_T168_many_deletions_during_ingestion_and_a_rebuild_each_reach_purged_live
UPMS_T97_EVENTS=100000 UPMS_T97_BURST=1000 python -W ignore -m unittest tests.test_increment16c8c_db.PilotYear
UPMS_T155_F_ENV_LIMIT=100000 python -W ignore -m unittest tests.test_increment16c8c_db.PurgeWorkload.test_T155_term_leaves_every_live_tier_under_one_event_per_second
UPMS_X6_CAPTURES=60 python -W ignore -m unittest tests.test_increment16c8c_db.SweepWindows
UPMS_BK1_F_ENV_LIMIT=100000 python -W ignore -m unittest tests.test_increment16c8f_db.EnvelopeArchive
```

## Regression and mutants

- At the default sizes, after the last code change of each: `test_daemon` (34 tests), `IndexSequenceCases` (5), `DiscoverEnvironment` (2), `PurgeWorkload` (4), `SweepWindows` (1), `PilotYear` (1), `EnvelopeArchive` (1) and `test_increment16c8b` pass. The other classes of the changed modules were not run.
- `PilotYear` at the default size now takes 450 to 570 s, because the re-index really runs.
- No new mutants; no rule was added. The anchor check passes (2,283 definitions). The 12 existing mutants that name the changed tests were run at the default sizes; all were killed.
- No test here needs Unix sockets.

## Runs that do not count

- Two runs (T168 with 200, BK-1 with 2,000) died because my launching command ended. Both were repeated.
- One probe of mine looped for ever, and one was stopped as useless. A probe with word-like text in a fallback language was cut at 300 s. The time goes into language detection at capture, which is the known F-CT2-02.

## Closing questions

**Material findings.** F-FS7-01 to F-FS7-06. No tools or agents were launched that report on their own.

**Realized results.** Yes: the runs above. Examined: wall time, memory, disk, ticks, which statements grow, and the state of segments in the old T97. Not examined: anything above 3,000 small or 1,000 large stored records, except the deletion request on cloned rows; real text at size; the daemon as a process of its own; the cause of the slow captures; the rewrite of a full large segment; the 14 GB memory limit in practice. Materiality: what would stop a full run, change its cost by a factor of two, or change what a case shows.

**Variants.** More than one size per case, all in the tables. The test code was changed seven times by script and three times by hand, some of it after seeing results. The T168 loop, its phases and its tick cost are my choice. No size was dropped for its result; cut and interrupted runs are named. No data was held out. The estimates use the runs of this day only. Lineage: one author, one session with one summary in between; short timing probes before it are not all listed, so this is a lower bound.

**Accepted authority relied on.** D2 1.18 §9.4 (T145), D3 core 6.34 §14.2 and annex 6.32 (T145, T155, T159, T168), only to state the full sizes. For recorded tensions I searched the closure reports and integration checks 2 to 6 and the W-22 map in this tree for the case names and the F-CT numbers. Found: F-W22-02 (sizes; unreviewed; asserted by Claude), F-CT2-01, F-CT2-02 (product, confirmed, repairs planned) and F-CT5A-02 (`Hani`). Also found: SC-16C8C-01 on T159 (page size and D4 §10.10; open in the closure evidence review by Sol, an AI; later review records state that the owner's D-209 settled its text). It does not touch the sizes. Not searched: the issue tracker, other branches apart from the texts named, and earlier revisions of these texts.

## Changed files (SHA-256)

- `tests/sizing.py` (new): `3bf5412d9f3a042b348e70319dea237769962c363a2ee5f72265d92ee768cf7a`
- `tests/fenv8c.py`: `96854e8e52376f34bba29ae918621c15842ea16e521dd74919ab1c9bafdd387b`
- `tests/fretrieval.py`: `68cc5c49d6b0fb602ce77d553eee3689134e0c30ec6482067ccb8a4a1406140d`
- `tests/test_daemon.py`: `afa2783dd0b9ac25eb4de3dc538ea15010fa11259752da3f6d643c27db296eb1`
- `tests/test_increment16c8b_db.py`: `f6bfe16a24d3669ec4ecac47a2e3260336f49ee52bba403c8371ec5946b36c6d`
- `tests/test_increment16c8c_db.py`: `92d61dbda5af79444077e3c2cdcc135a3d5ee23bc0833999475e5acfe5f096d6`
- `tests/test_increment16c8f_db.py`: `07a07c4e0da7e5252cf6280f96cbaa64a57c0713eb051a1f084b482b3c79f64a`
- `tests/README.md`: `3f139edee8c5f071174c91134d2ffb59ac285bbf5c8afac9b6af599ad16dfec4`
