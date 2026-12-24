# UPMS increment 16c: closure tests, part 2 (T36, T46, W-18)

- Date: 24 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Method: SSDP 7.2.1. Base: export of commit a9156c9.
- Case texts: evidence 1.89 (`deaeb988…`) and D4 0.85 (`6e3a640c…`), with Amendments 1 to 5.
- Only tests, the mutant list and `tests/README.md` changed. `src` and `tools` are identical to a9156c9, compared file by file.

## Result in short

| Case | State |
| --- | --- |
| T36 | Passes. Every item of D4 §11.1 and §11.2 is compared with a replay of all commits, up to the open points below |
| T46 | Passes, with the same comparison after every step while the outbox is paused |
| W-18 | Passes in the full run (`UPMS_W18_FULL=1`). About 98% of the growth in bytes is captured files; see "What stays uncovered" |

There is one product finding outside the three cases, **F-CT2-01**: indexing of very large texts can end the worker.

## What each case checks now

**Reference** (`tests/reference_overview.py`, evidence §2.2).
- It plays every canonical commit from the first one and then projects. It covers coordination records with conflicts, cues and decision labels, the latest checkpoint of each open task, controls, permission and grant changes, recent events, the overlay with its count, the coverage line, sources, classes and tags.
- It is written from D4 §§5, 7.1, 11 and 12 and imports nothing of the product. The first version was finished before I saw a served page or the product's projection code. Its hash is `14ca8164…`. Later changes are listed under "Variants".

**T36.** The memory holds all listed kinds, written by two sessions and the owner. It includes a hidden record, attempts by a session that is not the author, and commits 10 days, 7 days 1 hour and 6 days 23 hours old.
- The reader gets only the released pages. L0 and L1 are compared in both directions: nothing missing, nothing extra.
- Eight fixed questions are answered from L0 alone and from the reference. Main answers are also compared with what the fixture wrote, so that both cannot be wrong together.
- This is done without a checkpoint, with checkpoints, and by a fresh session.
- A record is then corrected. The next L0 page shows it before the outbox has delivered anything.

**T46.** Each step is read with undelivered commits in the outbox: an obligation, a contradiction from another session, then supersession, fulfilment, release and withdrawal.
- An unprocessed event adds no known line (W-9).
- Beyond the commit limit all pages and lines are stale and partial, without a token.
- After delivery, the caught-up page agrees with the complete replay again.

**W-18** (`tests/test_allocation_growth_db.py`). 12 GiB allocated, 8 GiB used. An empty file holds only the starting fill and its size is checked at the end.
- The PostgreSQL cluster lies inside the data directory, as `upms init` places it. The daemon's own monitor measures the directory. The test measures it separately, about every 0.15 s.
- Two capture loops for files, one for notes, both worker lanes and a purge loop run side by side.
- At the boundary, with these still running, capture, E1, E2 and embedding are refused with `disk_reserve`. A suppression, a restriction tag, a deletion barrier and a purge that rewrites its segments complete.
- Work that began after the directory had been at the boundary for 3 s was never admitted.
- Admitted files that are not yet written count: the next file is refused while the disk still has room for it.
- The separate 2 GiB run refuses everything nonessential at once.

| Full run | Value |
| --- | --- |
| Growth | 1,638 MiB in about 97 s; objects 1,615, database 8, write-ahead log 16 |
| Highest measured size | 9,830 MiB, less than 1 MiB over the boundary; allocation 12,288 |
| Completed | 293 captures, 110 index jobs, 33 embedding jobs, 10 purges |

These figures are from the third full run. The final full run passed too; its figures were not recorded.

**Test tolerances that are mine, not D4's:** the size must come within 30 MiB of the boundary and stay within 256 MiB above it; the full run needs at least 3 index jobs, 3 embedding jobs and 3 purges beside captures.

The older tests of the same names in `test_increment16c8a_db`, which compared commitments only or grew an empty file, are removed.

## What stays uncovered

- **W-18, share of the bytes.** Indexing, embedding and purges run throughout but add only about 8 MiB to the database. If the case needs them to carry a larger share, this run does not show it.
- **W-18, the large files are not indexed.** The test leaves the second person's files waiting because of F-CT2-01.
- **W-18, processes.** Daemon and worker share one process and there is no socket. The worker's own exit on an expired key is recorded instead of ending the test. Peaks shorter than the sampling interval can be missed.
- **T36 and T46.** One scope and full read rights. Token budgets (V-13, OVL-1) and the 200 ms limit (X31) are other cases; the 200 ms limit is raised to 30 s here. The author of a captured user turn and the wording of a change entry are not compared.

## Places where D4 is open

`reference_overview.OPEN` names 15 points. The comparison neither demands nor forbids what depends on them. The main ones:

- **"Recent" events.** The reference uses 168 hours by commit time. This is point 3 of the proposed Amendment 6, draft 2, and **not ratified**. It stands in one function, `recent`.
- **Count of earlier changes** when the overlay starts at a checkpoint. The product then shows 0 although earlier changes exist.
- **"The reader's last checkpoint":** the session's or the person's. The product takes the person's.
- **A withheld latest checkpoint:** no line, or the one before it.
- **Grant changes of other sessions,** commits that hold only operational records, and events with M mixed with R or X.

## Findings

**F-CT2-01. A batch of very large texts can end the worker (product, not repaired).**
- A batch takes up to 256 spans whatever their size (`src/upms/index_jobs.py:23`). The last step encodes the whole index under one key lease (`src/upms/worker.py:290–293`, `src/upms/index.py:105`). When the lease ends, the worker process exits with 124 (`worker.py:104`).
- Observed: two files of 10 MiB of ordinary words, in a scope without the language processor, ended the process with 124. One file of 4 MiB took 36 s and added 275 MiB to the directory. With one file of 10 MiB the process reached about 7 GB of memory in 88 s, and the job was then refused because the size sample was too old. That refusal comes from my one-process setup.
- Not established: the same with a separate worker process, and whether the retry meets the same batch again. From the code I expect that it does, and that exact indexing of that scope then stops.

**No defect** was found in the overview or in disk admission within what these tests cover.

**Seen beside W-18.** While captures run without a pause, the ordinary lane hardly starts: one embedding job was completed in 87 s. D4 §16 gives captures priority, so this is not reported as a defect.

## Runs

| Run | Result | Duration |
| --- | --- | --- |
| `test_overview_replay_db` | 2 passed | 47 s |
| `test_allocation_growth_db.FullGrowth`, `UPMS_W18_FULL=1` | 1 passed | 125 s |
| `test_allocation_growth_db`, default | 2 passed, full run skipped | 49 s |
| `ShortGrowth`, two repeats | passed | 46 s, 39 s |
| `test_increment16c8a_db` | 33 run: 27 passed, 5 skipped, 1 error | 65 s |
| `test_increment16b` with `test_overview` | 86 run: 2 failures, 2 errors, 1 skipped | 51 s |
| Anchor check | 2,204 definitions, 0 invalid | |

- **Errors and failures.** `RetiredNamesMirror` in `test_increment16c8a_db` and three tests of `HostWiring` in `test_increment16b` need Unix sockets, which this sandbox refuses. `EgressDevelopment` (x32) in `test_increment16b` counted 0 denied calls; I did not look for the cause. I did not run the unchanged base for comparison. `test_increment16b.py` itself is unchanged.
- **Sockets.** None of the new classes needs one.
- The whole suite was not run.

**Mutants.** 18 new for the overview (`o1_`), 8 new for W-18 (`o2_`), and the three older `c16c8a_` ones for these cases. Each fails at an assertion of every test it names. The two mutants that W-18 asks for (host volume only, reliance on a host quota) were also run against the full case and fail there.

## Required statements

- **Material findings:** F-CT2-01. No other agent worked on this.
- **Realized results.** I produced and ran the results above, on synthetic data and temporary databases. I did not examine real sockets, separate daemon and worker processes, the pilot host, or any real UPMS service. Of Amendments 1 to 3 I read only the passages a search for the hub, the disk and purges returned.
- **Variants of the reference.** After the first look at served pages I changed it in three rounds: a cleanup without effect; one set of adjustments (for example, permission changes counted once, four more open points, sources required per line); and one correction after a failing run (a checkpoint's replaced citation is not a required source). Each has its ground in D4 or names an open point. The product was not taken as the measure, but I had seen it by then.
- **Variants of the T36 and T46 tests.** About five states: a missing helper, the correction above, stronger checks of decision wording, a limit of one backup line, and an import.
- **Variants of the W-18 test.** About 15 states and three full configurations before the final one. Most repaired the setup: two people in one database, pacing, a busy loop, the worker's exit. Three changed what is asserted after I had seen results:
  - Admitted files may be refused again at commit. I had first required that they commit; D4 asks only that they are counted.
  - Refusal at the boundary is now tried directly for each kind, not awaited from the running loops.
  - The minimum of three jobs per kind was added after a thin first full run. The second full run failed it with one embedding job, and I then lengthened the pauses between captures.
- **D1 and D2 tensions.** These tests rely on D4 and evidence 1.89, not directly on D1 or D2. I searched the core findings ledger, the two 16c ledgers, `history/SEMANTIC_EVOLUTION.md` and the list in the Sol recheck for the overview and for disk admission. I found no open tension about either. I did not find D2 1.18 in this export, and I did not search the other branches.

## Changed files

| File | SHA-256 |
| --- | --- |
| `tests/reference_overview.py` (new) | `766ae66f4bfbb28a3f4aca8dc2d6a24d67c3a293678495435828a00057cd188c` |
| `tests/test_overview_replay_db.py` (new) | `491d3f80afa0761dd2cfd717cedbab07bd329122bfe78ffe63f89eef9685a81e` |
| `tests/test_allocation_growth_db.py` (new) | `3365b4fc1dedf052b92562627b3226101ad2bbd20ed674c34b862d711f56e932` |
| `tests/test_increment16c8a_db.py` | `30aa06eeba42dcd688a362ae53baae5f776e152a5efb1ccda0bc0c18b3583ac6` |
| `tests/review_mutants.py` | `819e308d3fc999de699062ace1ca13eff41ccf4ee868002cfb5062defdc07578` |
| `tests/README.md` | `82bced400b849f11e997c380eefb35207f535add440a328a6c8ce07210132d57` |
