# Review of P101: faster load of an archive's payloads

27 December 2026 · Claude; the code is by Codex · **Verdict: PASS, no must**

## Answers

1. **Durability holds.** For each shard the loader makes the folder, syncs `objects`, then writes. Each file is synced before its rename. The shard is synced after at most 128 renames, and again after the last, smaller group. Per payload these syncs are gone: the staging file and folder, the second sync of the finished file, and the repeated ones of the shard and of `objects`. The write goes straight to the shard, so nothing needs them.
   I modelled a power loss: bytes survive only from the file's last sync, names only from the folder's. After the load everything was there in 45 cases: none, 1, 127, 128, 129, 256, 128+128, 128+1+300 and 40 shards; each into an empty store, over good files, over half-written temporaries, over both, and with every reference twice. The model notices when any of the three syncs is removed.
2. **A half-loaded folder is not taken for a whole one.** `restore._load` is the only caller of the loader. It is reached from `restore.begin` (product caller: `restore_command._stage_archive`, for service and test restores) and from `_stage_archive_at_source` (no product caller today). The row `loading` stands before any payload is written, and only `_stage_loaded` moves it. `_fresh` refuses a used database. The command makes a new folder each time and sweeps old ones. Over leavings the loader still writes every payload anew.
3. **No error is lost.** I let each file call of a small load fail once (93 calls in an empty store, 104 over leavings). Every failure was raised, and nothing was written or synced afterwards. A database connection cut during the load gives `restore_incomplete{load}` and leaves `loading`.
4. **The check is the same.** The bytes are compared with the digest in the loaded event's reference, then read back before and after the rename. A damaged part and a missing part give the same answers as before. Modes and owner are equal. One payload is in memory at a time. The staged copy on disk is gone. One answer changed, see 01.
5. **Ordinary saving is unchanged.** `stage`, `publish`, `put` and `make_durable` are untouched. `_shard` has a new switch whose default keeps the sync.
6. **Tests and faults.** I ran 6 of the 12 faults again; all fell at the intended assertion. Older ones are unchanged.
7. **The gain is real.** Both of the builder's old runs came before both new ones, but the sync counts do not depend on order or caches. My one repeat with 500 payloads, same archive, old then new, load about 5: 22.2 s and 5,002 syncs before, 8.2 s and 1,262 after (2.7 times). There are at most 1,024 shards, so 100,000 payloads need roughly 102,000 syncs in place of 1,000,000. This is arithmetic, not a measurement.

## Findings

- **F-RP101-01, limit.** If a payload reads back wrongly from the new disk, the answer is now `archive_failed{verification_failed, part: payloads}`. Before it was `restore_incomplete{load}`. The archive is good in this case, and an owner could give it up. The report does not say so. The load is refused either way, and this is rare. Repair: in `_load`, raise `OSError` in place of that `UpmsError`, and expect `restore_incomplete` in the test.
- **F-RP101-02, limit.** Four parts of the loader can be removed without any P101 test failing: the check of the bound folder before the rename, the same check after a group, the clock check before the write, and `ORDER BY`. The last costs only speed.
- **F-RP101-03, wish.** The empty folder `.serena/memories` is no part of the change. Leave it out.

## Limits of this review

Not examined: a real power loss, file systems other than ext4, a full disk (I read the builder's log only), 100,000 payloads, the whole modules, and the six other faults. The older T04 fault ends in a `TypeError`, as the builder says; P101 did not change it.

No judgment rests on D1 or D2. I searched both and the semantic history for recorded tensions on restore and durability: none found. Records outside the repository were not reached.
