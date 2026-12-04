# UPMS Slice 1a-core, increment 16c-2 (product remainder): independent review, round two

**Reviewer:** Claude Opus 5.5 (Anthropic), 3 December 2026. **Author of the code:** GPT-6.2 Sol (OpenAI). **Governing protocol:** SSDP 7.2.1. This is a review record; it accepts nothing.

**Subject:** commit `196442b` on `upms-increment-16c` (`071b85c` plus Sol's re-derivation), read against `6a333a8` as a whole. Round one: `UPMS_Slice_1a_Core_Increment_16c2_Claude_Independent_Review.md`.

**Authority:** D4 0.74, evidence 1.76, core and annex 6.32, D2 1.15 (D-206). Analysis generations (D4 §12.3) are out of scope.

## Verdict: NO-PASS

**The new design is right.** Eleven of the twelve round-one findings are closed, two with a remainder noted below. Over 200 random steps on E1, E2 and A, with both lanes running at once, nothing was lost, doubled, stale or resurrected.

**Three High findings block:**
- **F-16C2-R2-01:** a short loss of the object store during a rebuild removes good text from the index for good.
- **F-16C2-R2-02:** one span that fails for any other reason stops its tier's indexing. A capture of 1 MB does this by itself.
- **F-16C2-R2-03:** every indexing job holds the commit lock for a time that grows with the corpus, so captures wait for indexing.

**SERIOUS CHALLENGE:** none. Sol's possible challenge (one span whose vectors exceed a segment) is not one. D4 §9.2 leaves the storage layout to the implementation, so a span's vectors may be spread over several segments.

## High

### F-16C2-R2-01. A short loss of the object store removes good text from the index for good
`src/upms/index_jobs.py:321-325, 541, 779, 825-839`; `src/upms/worker.py:230`; `src/upms/lexical.py:228` · **demonstrated**

A missing object counts as a damaged one. After three failures a span is never tried again under that program version. The three tries can take a second or two.

- **Scenario (`q_poison`, Shards):** 10 indexed spans and a requested rebuild. The store's directories are away for three passes, then come back intact. The rebuild **publishes as complete and retires the good segments**. Coverage falls from 10 spans to 0.
- **Nothing retries it.** The scheduler has no work, and a later `upms rebuild` covers 0 spans, because a rebuild skips exhausted spans too.
- **Effect:** exact search stays right but scans all of that text at every query. Similarity loses it until the embedding version changes.
- **Not affected:** a KMS outage or disk pressure refuses the job without counting a failure (reading).
- **Breaks:** D4 §9.5, "the old segments serve until the new set covers the population".
- **Repair:** retry with growing delays, as `label_index` already does. Let an owner's rebuild clear the counts. Never retire a segment that covers a span the new set does not.

### F-16C2-R2-02. One span that fails for any other reason stops its tier's indexing
`src/upms/worker.py:230, 262-303`; `src/upms/index_jobs.py:541` · **demonstrated**

Only integrity failures are counted. Any other failure refuses the whole batch, and the same oldest span heads the next one.

- **A large capture does this by itself (`q_long`, real model and clock).** A's vectors for one span must finish within one 60 s key lease. A 1,000,000-byte text stopped after 532 passages with `key`. The limit for an inline capture is 1 MiB, and for a file 10 MiB. Later spans in that scope are then never embedded.
- **Others (`q_poison`, Kinds):** a read error (EIO) on one object and an unusable unit key each failed six sweeps out of six, with a good later span unserved.
- **Partly older.** The 60 s limit fails in the same way at `6a333a8`. Round one missed it. The round-one finding F-16C2-06 is therefore only half repaired.
- **Breaks:** D4 §16, "sweeps unprocessed spans by age"; D2 §8, "so that unpopular spans are not starved".
- **Repair:** renew the unit's lease between passages, and let one span's vectors continue in the next segment. Isolate a failing span whatever the reason, with F-16C2-R2-01's delays.

### F-16C2-R2-03. Every indexing job holds the commit lock for a time that grows with the corpus
`src/upms/index_jobs.py:315-387, 494-541` · **measured on both commits**; the projection is arithmetic

`begin` reads the scope's whole population, twice, inside the committer's transaction. Captures need the same lock.

| `q_cmp`: commit lock held to begin one 1-span append | 2,001 spans | 6,002 | 12,003 |
| --- | --- | --- | --- |
| `6a333a8`: E1 / E2 / A | 10 / 10 / 26 ms | 10 / 13 / 51 ms | 9 / 9 / 90 ms |
| `196442b`: E1 / E2 / A | 48 / 42 / 42 ms | 116 / 134 / 127 ms | 263 / 248 / 260 ms |

- **Projected:** about 2 s per job at 100,000 spans. One arrival needs three appends and, as measured, about two merges, so at the pilot's 1 event per second the lock would never be free.
- The scheduling poll grows too: 409 ms at 12,003 spans (32 ms before), for each lane twice a second.
- **Breaks:** D4 §16, priority order "capture; indexing; embedding".
- **Repair:** choose the batch from a snapshot before the transaction, and recheck only the chosen spans and the catalog inside it. Find uncovered spans in SQL or above a saved floor, not by loading the scope.

## Medium

### F-16C2-R2-04. One unreadable indexed span stops merging for good
`src/upms/index_jobs.py:339-354`; `src/upms/worker.py:128` · **demonstrated** (`q_poison`, MergePoison)

A merge always takes the first pair that fits. If that pair holds one unreadable span, every merge fails: 12 of 12 did, and the count grew from 18 to 30 segments, one per arrival. **Repair:** merge postings instead of reading the payloads again, or try the next pair.

### F-16C2-R2-05. A failed span is reported as completed
`src/upms/index_jobs.py:762-772`; `src/upms/reads.py:125-129, 317` · **demonstrated** (`q_cap`)

This answers Sol's open point. For a span over the cap:
- **Search is honest:** `processing.unprocessed` counts it.
- **`expand` is not:** it lists `embedding … completed` for that record three times, once per failed try.
- **Cost:** each try computes the vectors up to the cap again and publishes an empty segment.
- **It is not reached in practice.** At the real cap the 60 s lease ends first, and F-16C2-R2-02 applies.

**Repair:** record the attempt as `partial` or `failed` for those spans, and publish no empty segment.

### F-16C2-R2-06. After a version upgrade the sweep has nothing to do
`src/upms/index_jobs.py:383-387, 451-455` · **demonstrated** (`q_more`, Upgrade)

All spans are then unindexed under the new version, but the only work is a rebuild, which the sweep refuses. The ordinary lane defers it while a capture is active. **Repair:** let the sweep build rebuild batches when no compatible segment exists.

## Limits, not blocking

- **The segment count is not bounded.** A segment holds at most 256 spans, so the count follows the corpus: 51 per tier at 12,003 spans. Up to there, queries cost the same as with two segments at `6a333a8`.
- **Merges read a lot.** 150 arrivals at about 3,000 spans cost 22,078 payload reads, 148 each, and 149 embeddings.
- **Search is slow at both commits:** about 1 ms per span, 11 s at 12,003 spans, against a 2 s work budget (the tests lift it). Not caused here, and I did not profile it. It needs an owner before the pilot.
- **Tracer:** a fork without an exec in `upmsd` itself still passes and can write a file (shown with a stand-in).
- **A rebuild requested while one is running** completes with pieces built before the request (reading).

## Round-one findings

| Finding | Result at `196442b` |
| --- | --- |
| F-16C2-01 | **Closed.** 5 segments: 1 payload read, delta 0 |
| F-16C2-02 | **Closed.** No embedding 45 s after an arrival or after a deletion |
| F-16C2-03 | **Closed.** Purge stays `purging` while the worker can write, then completes with nothing left |
| F-16C2-04 | **Closed** for ordinary work; see R2-06 |
| F-16C2-05 | **Closed.** 12 batches with barriers between them covered 12 different ranges |
| F-16C2-06 | **Open:** R2-01 and R2-02 |
| F-16C2-07, -08, -12 | **Closed** |
| F-16C2-09 | **Closed.** In 200 random lane histories the buckets equal lane time exactly |
| F-16C2-10 | **Closed** for the two cases found; see limits |
| F-16C2-11 | **Closed in substance:** one build path, and the older suites now run through it |

## Code that can go

- `span_trigger`, `age_trigger`, `SPAN_TRIGGER`, `AGE_TRIGGER` and the `spans` and `seconds` arguments of `index_schedule`: nothing uses their values.
- `Execution.gaps` and its three uses in `index.py` and `search.py`: nothing sets it now.

## What ran

PostgreSQL over loopback TCP (the project's `UPMS_PG_TCP=1`), since this sandbox refuses Unix sockets. Scripts and logs: `.dev/wip/i16c/review16c2/r2/`.

| Run | Result |
| --- | --- |
| `test_increment16c_db`, `test_migrate` | 27 run, OK, 1 skipped (HC-1(c)) |
| `q_random`: 5 seeds, 200 steps, E1, E2 and A, with split captures, two lanes at once, merges, rebuilds, corrections, redactions, deletions with purge, barriers and lost workers | No span covered twice; no purged record in any stored E1 or A body; exact answers equal the reference; the A set equals one rebuilt segment |
| Embedding version 2 with a rendering and a capture split over segments | Same vectors at 3 batch sizes |
| `q_scale`, `q_cmp`, `q_poison`, `q_long`, `q_cap`, `q_more`, `q_old` | As stated above; `q_cmp`, `q_long` and `probe_base` also ran on `6a333a8` |

`q_scale`, `q_cmp`, `q_cap` and `q_random` use stub vectors in place of the model.

## Not covered

- HC-1(c) against the real `upmsd`, the 34 mutants, and the 10b, 11a, index, E2, deletion, 16b and restore-assembly modules: Sol's results are claims here.
- Separate worker processes, and a full daemon restart inside the random run (lost connections were included; Sol's own restart test passed here).
- Corpora above 12,003 spans, the real 128 MiB cap, and an idle host: the machine was loaded.

## File digests (SHA-256)

```
80291303f53001099b43805d6a53981e9f0bbfe7739e817ce0711155d4855464  src/upms/README.md
2e317a7f6ac64fa8fb3549c91cdc84f585f2f2a85c3dc61221eb27617f528e1b  src/upms/daemon.py
6aa8488d6bc82404f60f038995c61a113bff803f9b3a72044d45d05815021308  src/upms/db/migrate.py
a107ba26c5981aa053753d4e18aefc5fd136549e5259623bd852ce5eb2ede64b  src/upms/db/migrations/0025_index_batch.sql
3c0e53384ddd72f13ea249e3c0190913376c1204e3307df962285e8489395545  src/upms/deletion.py
cd911a3630693a633e0b8848fa4b03384ed37d78a87f3c0035b994d62f30a37f  src/upms/discover.py
0ff5a81ffbbd0f2f5c4db494d7341e859a0f28bca456f21a4626af7dcdbf0bc4  src/upms/e2.py
055b94cca09e04101674218d6de7e1b00a849218ab2ea91c74c45d33c32a0d05  src/upms/index.py
fbb9906ce55ab731160b8ed274e7ab03b4040f36e443e879cce33920dfb3f6b9  src/upms/index_jobs.py
b48cccb1d25a2e13239be78949a0bec2bb19e2cd7e7c11ae18844060acfcb688  src/upms/lexical.py
45af4935947fc2abdcdb4c681a2a13c48e4ed2ce8940ce764d021e596fc055df  src/upms/purge.py
0198114517093e90aa9845384cb7c018713af37a58aefbd7e449de6d0c812957  src/upms/resources.py
c4b72b741575dcbeafb70d81b7853ade17ed8229677edd4d1c60a8735ff22445  src/upms/search.py
06d56d37e4f6be6848c8c162a169512b11cb5546e094d55c70a8353d8287c2d1  src/upms/similarity.py
3c0c57a94bdba9d10348e23ebceb98171e996f7b8fd6188259a3ae304fe0eae9  src/upms/worker.py
bbb99a2d0debdc709e0a46ae79e240d16f7d7957ddbf3702613081493cd5b35c  tests/README.md
ea42a301af8a5236360753155a8d833256de273233a1c81402304971202be984  tests/review_mutants.py
57a72a95b4495306264cad75c2b0e06b946fcabb79754f40e62e017467647554  tests/review_mutants_result_increment_16c.md
a13f469f2dd5fbf4ff71918d4fff5054110eee8b5dfda46781d5be444a2053e5  tests/review_mutants_result_increment_16c_r1.md
f57e3706a28dc79a272e188bb696cf63a631f95770ecc0347e717f688015f314  tests/test_increment10b_db.py
8d21692a27b8d96444e54f7e7b736ac1f2b545716a1941cd0c24c80443c85ec3  tests/test_increment16b.py
1bf379069ed8268ea10641da2480b9964caaae310d447cf8150bbe17fb441648  tests/test_increment16c_db.py
1b9abc57b0c1cc33f36071e49f51d7d7cb751511d1c0244c2cfd37acb7c1774a  tests/test_index.py
d1211dc625d0b105450cca813a27f2ac3b77a4a5410f61111470e8e6df3469a5  tests/test_index_e2.py
5355feaf14cf6b8644ce0df2b129817220ac8f788dc9b36cb0c966380242f6a0  tests/test_migrate.py
2d2dc62c574066d656578c23b783c4810af67cff8d9536d60b1256780b75bec4  tests/test_restore_assembly.py
fd619939a62319e5b7de4b07315a30bf557a18ae97c81385934951630436c0fc  tools/hostcheck/README.md
3f3faaf0e3fd37786c6288ccc06b5831a66eb672220d78fbe9ce8a796b9f5840  tools/hostcheck/trace_upmsd.c
```
