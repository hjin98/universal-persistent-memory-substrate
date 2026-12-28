# P109 · Claude review

28 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6), not an author of this piece · Built by Codex · D-250 point 3, core §5.1, D4 §§5.2 and 5.4, W-115.

**Verdict: PASS.** No must, three limits, two wishes.

## Answers

1. **The field.** Capture and checkpoint replacement are the only writers of marks, and both write `checkpoint_part`. Redaction and rendering refuse checkpoints. A redaction copies `notation` from the view, so true notation survives. Replay of a decided correction applies the stored span number and writes no mark. Of the statements that still name `canonical.span`, only `opening.span_rows` reads `notation`. It checks hidden redaction copies, which are never checkpoints. No reader misses the translation.
2. **Search.** Every search population uses `retrieval_eligible`: E1, E2 and A input, delta, discover and deferred language. I read rows with old marks through both trees. All 48,746 core rows and all gap maps were equal. In the new tree the worker's rows equal the core's. A checkpoint with only reference lists gives no rows. An ordinary span with `latex` keeps it and stays searchable. So would an ordinary span with the field set; the sentence limits only checkpoints. The worker may read the two new view columns. It is refused `notation`, `origin_ref`, the event channel and both raw columns.
3. **Step 51.** It adds a nullable column with a check and replaces the view. It changes no row. The tests compare all rows after the real command from 14 registries; I read them and their logs. I ran the restore of a schema-50 archive with replay of a correction by ordinal, and it passed. The pin of the private source stage is right: replay there uses `apply_decided`, which updates language by stored number and never publishes a replacement.
4. **Index identity.** No rebuild. Core selection, ranges, generations, the checkpoint flag and gap maps are equal for old marks. The one difference is F-RP109-03.
5. **Cost.** No reader went from an index to a scan on `span` or `event`. The range scan of `span` dates from step 49. See F-RP109-02.
6. **Tests and faults.** The changes follow §5.2, §5.4 and W-115, except F-RP109-04. In the assertion log, the six new faults die at fitting places.

## Findings

| Finding | Kind | What and where | Shortest repair |
| --- | --- | --- | --- |
| F-RP109-01 | limit | Rows of older builds keep the marks in the stored `notation`. §5.2 holds for them through `open_span` only. | None now. Read through the view. |
| F-RP109-02 | limit | The owner's census of waiting languages took 19.1 ms instead of 12.0 and now scans `record`; it already scanned `event`. The next deferred note took 72.9 ms instead of 66.3. Planning a batch takes about 4 ms more. | None now. |
| F-RP109-03 | limit | A checkpoint from before the marks stays unsearchable (F-RP103-04, open). The worker formerly read its spans, though the core never selected them. Now both leave them out. | Owned by F-RP103-04. |
| F-RP109-04 | wish | `test_migration_contract` now makes its folder in the default temporary place instead of a fixed one. Neither report names this. | Name it in the report. |
| F-RP109-05 | wish | `lexical._LIVE_SPANS` now has one use. | Fold it into `SURVIVING`. |

## Measurement

About 300,000 spans in 30,000 synthetic records, the base code on the schema-50 view against this tree on step 51, seven interleaved samples each, medians in ms.

| Query | Base | P109 |
| --- | ---: | ---: |
| Next batch, 4,000 spans | 218.3 | 224.8 |
| Next batch, caught up | 34.5 | 33.1 |
| One revision | 2.21 | 2.37 |
| Next deferred note | 66.3 | 72.9 |
| Deferred census | 12.0 | 19.1 |

## Scope

I ran four tests (W-115 marks, native reads, archive restore, unmarked spans), which passed, and two probes in `scratch/rp109-probes`. I did not run the upgrade module, the faults, T145 or the whole suite. I did not measure the status or merge queries, or a store with many corrections or openings.
