# UPMS Slice 1a-core, increment 16c-2 (product remainder): independent review

**Reviewer:** Claude Opus 5.5 (Anthropic), 3 December 2026. **Author of the code:** GPT-6.2 Sol (OpenAI). **Governing protocol:** SSDP 7.2.1. This is a review record; it accepts nothing.

**Subject:** commit `071b85ca1e6fa662f3c4f5a37966696a76af16d6` on `upms-increment-16c` (one commit on `6a333a8`).

**Authority:** accepted D4 0.69, evidence 1.71, D2 1.14 and annex 6.28. D4 0.74 is proposed and was used only for the section "What D4 0.74 changes here".

## Verdict: NO-PASS

Publication itself is sound. In 270 random steps on E1 and E2 (commits, batches, barriers, deletions, crashes, stale job entries) no span was lost or covered twice, no partial set was visible, and sampled exact answers agreed with the reference matcher. Migration 25 is sound.

**Five High findings block:**
- **F-16C2-01:** after a batched replacement, queries scan nearly the whole scope.
- **F-16C2-02:** every new span, and every deletion, causes the whole scope to be embedded again.
- **F-16C2-03:** a purge can complete while a worker can still write the deleted text's postings.
- **F-16C2-04:** the sweep serves spans that are already indexed before spans that are not.
- **F-16C2-05:** any barrier restarts a replacement from the beginning.

The last two also undercut deliverables 1 and 2 as claimed.

## SERIOUS CHALLENGE

**None new.** Sol's possible challenge is confirmed, and it bites far earlier than Sol states. D4 0.69 §9.3 measures the delta from the **lowest** watermark of the published set, while annex 6.28 R6 item 3 uses the **newest**. Sol gives 10,257 spans as the case. The conflict does harm as soon as a scope holds more than one batch, about 256 spans (F-16C2-01). D4 0.74 §9.3 resolves it, so this layout needs 0.74 ratified and realized first.

## High

### F-16C2-01. After a batched replacement, queries scan nearly the whole scope
`src/upms/index_jobs.py:445-473`; `src/upms/index.py:393-394, 598`; `src/upms/e2.py:154`; `src/upms/similarity.py:190` · **demonstrated**

A replacement used to leave one segment. It now leaves one segment per 256 spans, and the query counts every span above the **first** segment as delta.

- **Scenario (`probe_exact`, P1):** 13 spans, a search for one word that occurs once. With one segment: 1 payload read, delta 0. After a batched rebuild into 5 segments: **10 payload reads, delta 10**. With the 10,000-span bound lowered to 5, the query reports the cadence target missed although every span is published.
- **At scale (arithmetic, not run):** a scope of 100,000 spans decrypts and analyzes about 99,700 of them per exact query, against a 2 s work budget.
- **Similarity:** each A segment repeats a query over the whole population up to its end. Measured: 1 query and 8 rows with one segment, 4 queries and 20 rows with four. This grows with the square of the number of batches.
- **Breaks:** D4 §9.3, "The indexer publishes before the delta exceeds 10,000 spans or 60 s". It also defeats E1's purpose under D4 §16's work budget.
- **Repair:** realize 0.74's delta (spans no used segment covers) in `index.py`, `e2.py` and the scheduler before this layout is merged. Compute the A population once per query. Until then, keep E1 and E2 replacements in one segment.

### F-16C2-02. Every new span, and every deletion, embeds the whole scope again
`src/upms/index_jobs.py:583, 347-363`; `src/upms/worker.py:163-166` · **demonstrated, with the base commit as control**

`carry = prior if mode == MERGE and complete and not scheduled` turns vector carry-forward off for every production job. A MERGE is scheduled 45 s after any new span. `discard_batch` also removes the "finished" mark at each purge and each correction, so the scheduler then sees an old delta and compacts again.

| `probe_base`: 8 spans, then one arrival at a time | `6a333a8` | `071b85c` |
| --- | --- | --- |
| Embeddings 45 s after each arrival was already embedded | 0, 0, 0 | 9, 10, 11 (the whole scope) |
| Work 46 s after one deletion, nothing captured since | none | MERGE of E1, E2 and A; 10 embeddings |

- **Newer spans wait.** While a replacement runs, the scheduler offers only its next batch. In `probe3`, one span that arrived during an A replacement was embedded only after 7 more jobs and 21 embeddings in total.
- **At scale:** one passage took 62 ms here (2 threads, loaded host). At 100,000 passages one pass takes about 1.7 hours (arithmetic), and the next arrival starts another.
- **The progress row grows too (reading).** For A it lists every revision embedded so far, is rewritten at each batch, and is read by each scheduling poll.
- **Breaks:** D4 §9.3's 60 s bound; D4 §16, indexing before embedding within bounded capacity.
- **Repair:** carry compatible vectors forward batch by batch. Schedule a replacement only when it is needed (version, key, damage, request or too many segments), never because an already covered span is old. Let APPEND continue beside a replacement.

### F-16C2-03. A purge can complete while a worker can still write the deleted text's postings
`src/upms/worker.py:128, 196-201`; `src/upms/daemon.py:1425, 1441-1446`; `src/upms/purge.py:226` · **demonstrated with an injected interleaving**

Purge relies on "the worker excluded". Before, the connection that inserted a body also held the worker lock. Now `upmsd` holds the lock on its own connection and the worker inserts on another that holds nothing.

- **Scenario (`probe3`, residue):** `index_stage` answers; `upmsd` ends (crash or restart); the owner deletes a record and its purge reaches `managed_complete`; the worker's INSERT then commits. The unpublished body **holds the deleted record's posting and decodes with the scope's live index key**. Eight further purge ticks leave it, and the scheduler sees no work. Only a later publication or purge in that scope removes it.
- **Control (`probe2`):** on the accepted path the purge lock is still held at that point. On the new path it is free.
- **How likely:** for an `upmsd` restart the window is the INSERT itself. If only `upmsd`'s lock connection is lost, it is the rest of the job, since nothing checks that the lock is still held (reading).
- **Breaks:** annex R11 item 2 and D4 §12.7, "removes temporary merge outputs"; a missed target is "never hidden".
- **Repair:** the inserting connection must hold a lock that purge also needs, taken before the body is written. Check at publication that `upmsd`'s lock is still held.

### F-16C2-04. The sweep serves spans already indexed before spans that are not
`src/upms/index_jobs.py:368-372, 422-427` · **demonstrated**

For a replacement, a job's age is that of the oldest span it has yet to copy, even if that span is published. Such spans are always the oldest, so the sweep takes the replacement first.

- **Scenario (`probe4`, sweep):** 20 indexed spans a day old, one unprocessed span, a requested E1 rebuild, and sustained capture, so only the sweep runs. The unprocessed span was indexed in E2 after **22** sweep jobs: 11 rebuilding E1, then 11 recopying E2.
- **X6 cannot see it.** All that time counts as sweep work. The sweep's 20% is reported while unprocessed spans wait, which is the failure X6's mutant names.
- **Breaks:** D4 §16, "At least 20% of processing capacity sweeps **unprocessed** spans by age"; D2 §8 item 2.
- **Repair:** rank by the oldest span that no published segment covers, and count replacement work as ordinary work.

### F-16C2-05. Any barrier restarts a replacement from the beginning
`src/upms/index_jobs.py:451-454` · **demonstrated**

A barrier on any record discards every completed batch of its scope.

- **Scenario (`probe_exact`, P3):** with a barrier after every two batches, 12 batches all covered the same first two ranges and the requested rebuild stayed `pending`. No arrival was appended meanwhile.
- The base commit also needed a whole job between two barriers, but its jobs were short. With F-16C2-02, an A replacement takes hours at pilot scale, so ordinary corrections and deletions can stop A from ever catching up.
- **Breaks:** deliverable 1 ("the next job resumes where it stopped"); X27, "the indexer publishes at either limit".
- **Repair:** discard only the batches whose range holds an affected span, as purge selects segments, and rebuild those. Append new spans independently.

## Medium

### F-16C2-06. One unreadable span stops the sweep for good
`src/upms/index_jobs.py:422-427` · **demonstrated** (`probe2`, poison)

With one corrupt payload, six sweep passes tried the same E1 batch and failed. No later span and no other tier was reached. The ordinary lane serves others only when no capture is active. The base commit fails in the same way, but bounded batches make isolation possible and do not provide it. **Breaks:** D2 §8, "so that unpopular spans are not starved". **Repair:** after a bounded number of failures, record the span as unprocessed, publish without it, and move on.

### F-16C2-07. A stale job entry starts a second replacement or discards a running one
`src/upms/index_jobs.py:445-459` · **demonstrated at the operation** (`probe_exact`, P2); the two-lane timing is by reading

Each lane works through a list it fetched earlier. If the sweep finishes a replacement first, the ordinary lane's old REBUILD entry starts another full one, with nothing scheduled or requested. A stale APPEND deletes a replacement in progress. **Repair:** recheck in `begin` that the mode is still due; refuse otherwise.

### F-16C2-08. Staged batches keep the disk reserve closed
`src/upms/index_jobs.py:498-509` (`begin`) · **demonstrated** (`probe4`, disk)

Completed batches stay on disk when `disk_reserve` refuses the next one. Five refused jobs left the same 5 bodies (24,117 bytes against 12,501 published), and captures were refused. Nothing reclaims them, because the refusal comes before any discard. The base commit deleted a refused job's body. **Breaks:** D4 §16's purpose for the reserve: rebuildable copies now block new evidence. **Repair:** discard staged batches when the reserve is reached, or admit a replacement only if the whole set fits.

### F-16C2-09. X6's record cannot support either counting rule
`src/upms/resources.py:180-194, 223-227`; `src/upms/daemon.py:1859-1870` · **demonstrated** (`probe4`, clock), except the restart case

Every worker-second lands in exactly one bucket, and window edges are right. The buckets are wrong in four ways:
- **Purge-held time is guessed from refusals.** The README says at most one polling backoff (0.5 s) counts. With the monitor busy in a disk walk, 30 s counted. With it running, time beyond 0.5 s becomes idle although purge still holds the scope.
- **Deferred work counts as idle.** 300 s in which capture held the ordinary lane off was recorded as idle capacity.
- **The public counter includes lock waits.** 50 s spent only waiting for a lock added 50 s to `sweep_worker_seconds`.
- **A restart loses the open window (reading).** A daemon restarted within ten minutes emits none.

**Repair:** take purge-held time from the deletion's own state, add a "deferred" bucket, and emit the partial window at shutdown and mark it.

### F-16C2-10. Two violations pass the host-check tracer
`tools/hostcheck/trace_upmsd.c:117-148` · **demonstrated with a stand-in daemon**

The design is sound: an allow-list, applied from the interpreter's exec, that denies 32-bit calls (shown) and io_uring (reading). Two things pass with zero denials and exit 0:
- **An untraced thread.** `thread_clone` accepts `CLONE_THREAD | CLONE_UNTRACED`. Such a thread created and wrote a file.
- **A further process started by `upmsd` for the check.** Only a process whose arguments name the checker script is confined or counted. A `touch` started beside it wrote its file.

**Breaks:** HC-1(c), "denies any write except …" and "process creation other than the one check process". **Repair:** refuse `CLONE_UNTRACED`; count every exec below the daemon and require exactly the declared one. The tracer is test-only: nothing under `src/` uses it.

### F-16C2-11. The tests now mostly exercise a path production no longer uses
`src/upms/worker.py:163-185`; `tests/test_increment16c_db.py:107-140` · **reading**

- `_serve_lane` always passes a lane, so production always takes the `scheduled` path. The older path (worker-held lock, vector carry, one segment) is reached only from tests. The 10b, 11a and index suites cover that path, and their carry mutants are still killed there. Two new tests cover production.
- **X6's test does not schedule anything.** It enters the sweep at 360 s by hand and checks that 240 / 1,200 = 0.2. A disabled or starved sweep passes. No mutant disables or starves the sweep.
- `tests/test_index.py` and `tests/test_migrate.py` themselves are not weaker.
- **Repair:** remove the old path or make it the only one, and run the existing suites through it. Drive X6 through `lane()` and `_serve_lane` with aged spans.

## Low

### F-16C2-12. A version change leaves half-built sets behind
`src/upms/index_jobs.py:475-484, 871-876` · **demonstrated** (`probe4`, version)

Progress is kept per program version. After an upgrade in mid-replacement, the old row and its bodies are never discarded except by a purge. **Repair:** discard progress of any version that is neither served nor under evaluation.

## The owed-work table

Sampled: all nine cited commits are ancestors of the subject, and the cited tests, classes and mutant record exist. **Three "Done here" rows are not yet true:** SC-I16B-01 with X6 (F-16C2-04, -05, -09, -11), X27 with "10b limits" (F-16C2-01 to -03) and HC-1(c) (F-16C2-10). The statement that a refusal occupies at most one backoff is false (F-16C2-09).

## What D4 0.74 changes here

- **Delta by coverage.** `index.py` (`_evaluate`, `_unavailable`, and the `uncovered_range` gap, which becomes delta), `e2.lookup`, and the scheduler's `low`, `high` and "finished" mark. An old gap must become schedulable: today APPEND starts after the highest watermark and can never fill one.
- **Sweep share.** Leave purge-held time out of capacity, measured from deletion state. Leave lock waits out of sweep time, in `status()` too. Emit the share itself.
- **Analysis generation.** Spans need a stored generation, and every posting, extracted entry and dictionary must carry it through staging, publication, merge and purge rewrite. The final publication must treat a span whose generation moved since its batch as delta. A language-tag correction is a barrier, so today it would discard the whole replacement, A included, although vectors do not depend on the tag.

## What ran

PostgreSQL ran over loopback TCP through the project's own `UPMS_PG_TCP=1` mode, because this sandbox refuses Unix sockets. My driver relaxed the socket path length check, since no socket is created. One process at a time at `nice -n 19`. Scripts and logs are in `.dev/wip/i16c/review16c2/`.

| Run | Result |
| --- | --- |
| `test_increment16c_db`, `test_migrate` | 18 run, OK, 1 skipped (HC-1(c) needs Unix sockets) |
| `test_increment10b_db`, `test_index`, `test_index_e2` | 101 run, OK, 1 skipped |
| Probes (`probes.log`), with `probe_base` also on `6a333a8` | As stated in each finding |
| Random interleavings (`probe6`): 6 seeds, 45 steps each, E1 and E2 | No gap, overlap or disagreement |
| Migration 24 to 25 | Applied; owned by `upms_owner`; `upms_core` has read and write; `upms_worker` has nothing |
| Tracer on a stand-in daemon | F-16C2-10 |

## Not covered

- HC-1(c) against the real `upmsd`, the 16 mutants, and the 11a, deletion, 16b and restore-assembly modules: not rerun. Sol's results for them are claims here.
- Real concurrency of two worker processes, and any timing or scale beyond the arithmetic above.
- Random interleavings for tier A. Equality of several A segments with one was checked by the new test and by reading `similarity.best`, which ranks one flat set with a fixed tie order. Version 2 renderings across batches: by reading only.
- The 128 MiB cap at its real size, and memory under it.

## File digests (SHA-256)

```
29cd313e38b65debbc9f6520f2150689cbc902e25f9a25e831303d40cc2cfb90  src/upms/README.md
017a365d1b05dac2c154feefe71bbddc54e47376572da268f0259a4f66325930  src/upms/daemon.py
6aa8488d6bc82404f60f038995c61a113bff803f9b3a72044d45d05815021308  src/upms/db/migrate.py
a35dd087e849da06ceda6ea89ab8d9369c727ed35bedf7434e73a5953cc2c5ec  src/upms/db/migrations/0025_index_batch.sql
95a33f0e224fe287713bb7d8001575dd8ae6c8485dd4237889915cc11f4d391f  src/upms/index_jobs.py
b48cccb1d25a2e13239be78949a0bec2bb19e2cd7e7c11ae18844060acfcb688  src/upms/lexical.py
4f6d2f7c36893e4cb497b74449b986b06516254e0e418a18d81c848d2b310e0c  src/upms/purge.py
b8e9877aa6206d1c680792a28066c9c4505db840f6efa3483a87bbbb3402f77c  src/upms/resources.py
261583c79ea7b1ed18a3994a3ce821cb5d80ee823187d85b71a263851985dad7  src/upms/similarity.py
990210aa99478fb0c0c659ded0025392ad02d41c663662b644480d31aa61451e  src/upms/worker.py
00c147a7849e7c6ee7bba495efbe4a6b70ba39cc20b2550c56b4b7b5c20f5ff7  tests/README.md
3bed6051e78b9287f16c4a7bbc171c2951dd139ce848ad351d17a25584dab074  tests/review_mutants.py
57a72a95b4495306264cad75c2b0e06b946fcabb79754f40e62e017467647554  tests/review_mutants_result_increment_16c.md
a4074c7d3bc4002d8332c503052e9314c60b548d1d0e10350ce30aacaf3a996c  tests/test_increment16c_db.py
7aca53ef80fc034f27003690ae575f6c4e9d1a06a01a52543b5a6eb6db7b76c2  tests/test_index.py
c10a41e605e21b2d82306f66a6ab58e33306bfb812c132591c500beab6153427  tests/test_migrate.py
fd619939a62319e5b7de4b07315a30bf557a18ae97c81385934951630436c0fc  tools/hostcheck/README.md
ce7879234093d35b7b058ddf921c1234677eca974dbc22f5da5a55f7312f84a3  tools/hostcheck/trace_upmsd.c
```
