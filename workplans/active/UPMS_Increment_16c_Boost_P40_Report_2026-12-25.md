# P40 · what a save does before it is acknowledged (W-45) · 25 December 2026

SSDP 7.2.1, D4. Author: Claude (Opus 5.6). Not reviewed yet. In force: D4 0.85 and evidence 1.89 with Amendments 1 to 10. Sources: the brief P40, row W-45 (Amendment 10, draft 3), annex 6.32 R13.

**W-45 is not met yet.** The test exists and its small form passes. The full form has not run, so the 2 s are not proved. One finding (F-P40-01) concerns the time of corrections in a large store, and the full form may not show it.

## What was built

`tests/test_save_work_db.py`, one module with two forms. No product file changed.

- **Small form** (normal suite). 12 saves, the same ones, in a store of 100 records and in one of 150: two of each kind and size. It reports times and does not judge them.
- **Full form** (`UPMS_W45_FULL=1`). The 60 saves of the row, in a store of 100 records and in one that ends at 100,000. It also judges the 2 s.
- Both use the same code. A save is a frame on a connected socket pair to the daemon's own connection loop. Its time runs from the first byte sent to the last byte of the answer.
- The large store is filled by the existing `EnvironmentFixture.environment` (F-ENV, indexed in every tier).

## What is checked, and how it is seen

| Clause | Observed at |
| --- | --- |
| No index segment, extraction, embedding or summary written | PostgreSQL's insert and update counters of every `serving` table and of `canonical.segment`. They also count work that was rolled back |
| None started, and no merge | The job records in the commit positions of the save; calls of the embedding model; processes started |
| No payload of another record read | Every open of an object file by any process (inotify); every key unwrapped, with an empty key cache; reads of the TOAST relation that holds long coordination texts |
| Statements, rows, bytes | `pg_stat_statements` and the table counters, for the product's database roles only. The sum of used space stands apart |

In each store the forbidden work is first done on purpose: an index of each tier, a merge, a summary, and the text of another record. Each clause fails if its observer does not see that. So a blind observer cannot pass, in the full form either.

## What is not proved

1. **The 2 s, and anything about 100,000 records.** Only the full form can.
2. **Work that a background loop does at the same moment.** The loops of `upmsd` do not run, so that each effect belongs to the save. I read the row as "what the save does".
3. **Short coordination texts read in SQL without being decrypted.** Texts of about 2 KB or less lie in the row itself, which the sum reads too. Decrypting one is seen at the key store.
4. **The transport of a real client**: the listening socket and the peer check are left out.
5. **PostgreSQL uses the fixture's settings**, not those of `upms init`.

## Findings

- **F-P40-01 (product, material, for D4 and the owner of R13). A correction's work grows with the store.** `similarity.queue_rewrite`, called in the correction's commit, joins every A segment with every record in its range and unpacks the segment's span list for each record. R13 asks for bounded work before the acknowledgement.

  | Records | Pages read by this statement | Its time |
  | --- | --- | --- |
  | 100 | 5.1 MB | not taken |
  | 300 | 13.2 MB | 7.9 ms |
  | 900 | 46.5 MB | not taken |
  | 1,500 | 78.2 MB | 47.3 ms |

  A straight line gives **about 3 s at 100,000 small records** for this statement alone. That is an extrapolation by a factor of 66, one sample for each size, on a busy host.

  **The full form may hide this.** F-ENV has only 10,000 small records. Its 90,000 large ones go about eight to a segment (a batch holds 1 MiB), so their lists are short. From the small ones I expect about 0.3 s; the part of the large ones I have not measured. The row does not say what the store holds. The brief asks for the existing filler, which is F-ENV.

  **Case:** correct any record in a store of 1,500 indexed small records and read `pg_stat_statements`. The row sets no limit on growth, so no test fails for it today. A possible repair is to look up the target's segments first; I did not try it.
- **F-P40-02 (text). "Qualified host" and "idle" have no numbers** in the row, D4 or evidence 1.89. My bounds are below, as proposals.
- **F-P40-03 (information). The sum of used space runs twice in each save** and reads every record each time: 1.1 MB of pages for both at 1,500 records. The row foresees it. Direct entries and notes show no other growth from 300 to 1,500 records.
- **No clause is broken by the product at the sizes run.** A correction writes one row each to `serving.a_cleanup` and `serving.a_rewrite`. These ask for a later erasure of old vectors.

## Choices that the row leaves open (all proposed)

Fixed before the first result:

- **Record** = one captured event or coordination record, as in F-ENV. The processing records that belong to it are not counted.
- **Texts and order:** seed 45; half of the texts mix English and Chinese. No warm-up save, and none is left out.
- **Key cache emptied before each save**, so that each key that is used is seen. This can only slow a save.
- **Payload read** = opening another record's object file, unwrapping another record's key, or reading the TOAST relation of coordination records or key entries. The record that is corrected counts as another record.
- **Corrections** come from the owner, on the first 20 F-ENV records, which both stores share.
- **Suitable host** = the profile's (0.60 §3.1): x86-64, 32 threads, at least 60 GiB of memory, NVMe, PostgreSQL on a socket only. I add 45 GiB free. **Idle** = at most 5 % of all processors in use and at most 5 % of the time waiting for the disk, over ten seconds. This is checked before the run and before and after the saves of each store.

Changed after I saw results:

- The two queue tables above no longer count as an embedding. The first run failed on them.
- A file on its way to its place (`.tmp.<revision>.…`) counts as that revision's. The first run took it for another record's.
- The small form went from 60 saves and 300 records to 12 and 150, for time only. It fills its stores without waiting for the disk; its saves do wait. The full form always waits.

## The full run

**Command,** outside the sandbox, on the idle host, with `TMPDIR` on the NVMe volume and `UPMS_PG_TCP` unset:

```
UPMS_W45_FULL=1 UPMS_W45_RECORD=<existing folder> python -W ignore -m unittest tests.test_save_work_db.FullForm
```

- **Time: 10 to 11 hours, perhaps 8 to 13.** Filling 3.6 h, indexing 6 h, the queue of committed events about 1 h, the 120 saves a few minutes.
- **Disk: 13 to 16 GB** while it runs. It asks for 45 GiB free. On 25 December 87 GiB were free.
- **Basis.** The scaling report of 24 December, T155: 133 s to fill and 235 s to index 1,000 large records, 71 s and 50 s for 1,000 small ones, carried on in a straight line. The queue is my own rough figure from 900 records on a busy host. Nothing above 1,500 records was measured by me, and nothing above 1,000 large ones by that report.
- **The record** is a JSON file with every save, the control, the host facts and the loads. It is written after each store, before anything is judged. It holds no text.
- **Before spending the hours,** decide on F-P40-01, and whether a store of 100,000 small records is wanted as well.

I rehearsed the full form's own code with 6 saves and 120 records, with the host check and the load replaced. It wrote its record and passed. The real host check refused this sandbox (`tcp: True`). An injected busy load was refused too. This rehearsal is no evidence for W-45.

## Runs

- Small form, final state: 10 tests pass, 9 of the full form are skipped; 105 s at a load of 20, with nice 19. That is under two minutes, but **not well under**. Most of it is the start of the cluster, the model and two migrations. I expect less on a quiet host; I did not measure it.
- Largest time of a save in that run: 1.24 s (100 KiB, direct entry). Not a result for the 2 s.
- **Unix sockets:** the small form needs none beyond a socket pair, which works here. The full form needs them for PostgreSQL. Please run the small form once outside without `UPMS_PG_TCP`.
- Logs: `DEV/logs/boost/P40`. No other module was run; none was changed.

## Mutants

Six, prefix `p40_`, all killed on the final test; the anchor check is clean (2,985 definitions).

| Mutant | Caught by |
| --- | --- |
| `p40_save_builds_an_index_segment` (row) | the segment clause; the merge clause still passes |
| `p40_save_starts_a_merge` (row) | the merge clause; the segment clause still passes |
| `p40_save_reads_every_payload` (row) | the payload clause, by files; the segment clause still passes |
| `p40_save_reads_every_text_in_a_row` | the payload clause, by the TOAST relation |
| `p40_correction_opens_the_old_text` | the payload clause, for corrections only |
| `p40_save_embeds` | the embedding clause, by the model's calls |

The clauses for summary and extraction have no mutant of their own. Their observers are shown by the control.

## Closing questions

- **Material findings:** F-P40-01 to F-P40-03. No agents were launched.
- **Realized results:** yes, the small runs, the growth probe and the rehearsal. Examined: every clause at 100 to 300 records, and pages and rows of six saves at up to 1,500. Not examined: the 2 s on an idle host, stores with large records, more than 1,500 records, the running daemon with its loops, the listening socket, the profile's PostgreSQL settings. Material is what would change whether a clause holds, or whether the full run can pass.
- **Variants:** one test design. Three sizes of the small form (60 saves with 300 records; 18 with 200; 12 with 150), chosen by run time. Two repairs of observers after the first results, named above. One change of transport (pipes to a socket pair), because the daemon's answer needs a socket. No data held out. One session, no earlier history.
- **Authority and tensions:** no judgment here rests on D1 or D2. For annex R13 I searched `workplans`, `history` and this tree's `workplans/active` by "annex R13", "bounded work", F-A9-25 and F-FS7-01. Found:
  - F-A9-25 (Sol, an AI, review 2 of Amendments 9 and 10): R13 already demands bounded work, and a growth limit was dropped from the row. Review 3 passes the idle sample only.
  - F-FS7-01 (Claude, scaling report): a deletion request reads all records. It concerns deletions, not saves.
  - I found no earlier record of F-P40-01. Not reached: the issue tracker, other branches and other pieces' trees.

## Changed files (SHA-256)

| File | SHA-256 |
| --- | --- |
| `tests/test_save_work_db.py` | `40fba41978396c75eb8f7ed30359e695805f182ca144eb23e27d4f4d84d32d08` |
| `tests/review_mutants.py` | `a712e89a2688632734d098cc038a69f9170730d672c8821e3889505bcb30ba2d` |
| `tests/README.md` | `eaf9d1c12b688a4d5211164cf2ff72b0d59f3b2a259a1402c90ce03b3129fc18` |
