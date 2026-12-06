# Review of increment 16c-7

- **Reviewer:** Claude (Anthropic), Opus 5.5. The code is by GPT-6.2 Sol (OpenAI). This is a cross-family review.
- **Subject:** branch `upms-increment-16c7` at `b15652f05c30d37b97b7186eb940364193808e7d`, the diff against `3f517a5` in `src/upms` and `tests` (24 paths).
- **Protocol:** SSDP 7.2.1, independent-review contract of `software-design`.
- **Authority (main checkout):** D4 0.77 §3.2 (KMS row), §5.2 `key_inventory`, §9.3, §9.5, §9.6, §10.9, §13.2, §15, §24 R-14 and R-27; evidence 1.79 ENC-1, S-7 and Appendix B rows C-9.6-*, C-15-*; core 6.34 §14.2; D2 1.18 §12.
- **Verdict: NO-PASS.** Rotation and the decrypted-segment cache hold under every attempt I made. The new hub-line store does not: it keeps deleted memory text where the custody machinery cannot reach it (F-16C7-01), it is a result cache that §10.9 excludes (F-16C7-02), and it makes `get_overview` fail whole when the KMS is down (F-16C7-03).

## SERIOUS CHALLENGE

### SC-16C7-01: does a barrier have to clear keys that a worker already holds? (to the D4 and evidence owner)

- **D4 text.** §3.2's KMS row says workers hold received keys "for at most the key-cache bound of 60 s". §15 says a barrier drops derived keys "from the cache", and its second bullet names that cache as `upmsd`'s. Neither asks a barrier to reach a worker.
- **Evidence text.** ENC-1(i) expects the barrier to remove the scope's index and hub keys and the affected segment keys "from every cache before the next release". It reads the introspection of `upmsd` and every worker throughout. S-7 also holds a key "across a barrier".
- **Code.** `upmsd` drops its own cached keys inside the barrier transaction (`release.py:378-387`). A worker keeps its lease bytes until it finishes or its deadline plus grace passes, when its watchdog exits the process (`worker.py:55-65`). Publication from a stale attempt is refused by the epoch check, so no release can come from those bytes.
- **Consequence.** The code meets D4. It cannot meet the literal ENC-1(i) oracle without a revocation and acknowledgement protocol to workers, which D4 does not describe and which would interact with §13.2's 2 s acknowledgement target.
- **Ask.** Either narrow ENC-1(i) and S-7 to `upmsd`'s cache plus the 60 s bound for workers, or add the worker revocation to D4 §15 with its deadline and failure outcome. Sol raised the same question; I confirm it is real.

## Findings

### F-16C7-01 (High, blocks): deleted memory text survives in `pg_statistic`, readable with the live hub key

- **Where:** `src/upms/db/migrations/0039_index_rotation.sql:30-40` (`serving.hub_line`); the omission is against `0032_physical_custody.sql` (column statistics off and the pre-base `CLUSTER` list).
- **Cause:** `serving.hub_line.sealed` holds hub lines, and those carry event excerpts (`overview.py:258`). The column keeps default statistics, and the table is not in `upms_meta.rewrite_key_inventory()`. A deletion barrier deletes the rows (`release.py:377`) but never changes the hub key. Every other sealed table has `SET STATISTICS 0` and is rewritten before a base backup.
- **Failure scenario:** a unit is shown in an overview, then deleted. Auto-analyze has already sampled `sealed`. After the deletion completes, the statistics sample still decrypts to the deleted text with the hub key, which stays `live`. A base backup taken after the rewrite can also carry the dead `hub_line` tuples, because `CLUSTER` never touches that table. I inferred this from the code and did not run it.
- **Evidence:** `probe7_db.HubCustody` (`review7/probe7_db.py`) gave 7 hub rows, `attstattarget = -1`, and a rewrite function that does not mention `hub_line`. After an explicit `ANALYZE` and a real deletion: 0 rows, the samples still in `pg_stats`, hub key `live`. **1 of 7 samples decrypted to text containing the deleted marker.**
- **Broken rules:** D4 §15 (the custody basis of the pre-base rewrite), the deletion's `hubs` and `keys` surfaces (§12.6), and core §14.2's plaintext rule, because the copy outlives its barrier under a live key.

### F-16C7-02 (Medium, blocks): the hub-line store is a result cache

- **Where:** `src/upms/hub_storage.py:30-88`; `overview.py:443` and `503-507`.
- **Cause:** `save` writes "the last delivered page per scope" in the release-record transaction, replacing the previous page. `load` reuses a stored body only when its keyed digest equals the freshly projected line, so the store never changes an answer. It is a copy of released output, kept for reuse, that does nothing for any read.
- **Authority:** §10.9 says no result cache is kept in this slice (initial default). §9.6 does say hub lines are stored encrypted under a hub key, and §11.2 and §13.2 regenerate them at barriers. That describes the hub projection, not a record of what was delivered. Sol marks this a proposed reading, and no ratification covers it.
- **Effect:** the store's only purpose is to give the hub key something to protect, so that ENC-1(k) can be shown. It costs a new custody surface (F-16C7-01), a KMS dependency on reads (F-16C7-03) and a write on every overview read.
- **Repair options:** store the hub projection itself, regenerated at barriers as §9.6 and §11.2 say, with statistics off and the table in the pre-base rewrite. Or keep read-time projection and ask the owner whether ENC-1(k)'s hub branch applies while no hub line is stored.

### F-16C7-03 (Medium, blocks): `get_overview` fails whole when the KMS is unavailable

- **Where:** `hub_storage.py:13-19` (`_lease` lets `payload_unavailable{kms}` through), `load` at 46-51, and `save` at 66-82.
- **Cause:** with a stored line that matches, `load` must unwrap the hub key. `save` always needs it. When the KMS is down and the cached hub key has expired, the whole read fails.
- **Evidence:** `probe7_db.HubKms`. With the KMS down and the key cache cleared:
  - as built, the error was `{'error': 'payload_unavailable', 'reason': 'kms'}`;
  - with `hub_storage.load` and `save` bypassed and nothing else changed, the read succeeded with 5 lines.
- **Broken rule:** D4 §15's last bullet: when the KMS is down, only new reads of the affected payloads return `payload_unavailable{kms}`. Before this increment, an overview degraded line by line.

### F-16C7-04 (Low): an idle decrypted copy can outlive its 60 s

- **Where:** `src/upms/segment_cache.py:59-60` and `75-81`.
- **Cause:** the expiry timer is set only when none is pending. A copy whose unwrap came earlier but whose decryption finished later does not move the timer earlier.
- **Evidence:** `review7/p3_timer.py` (offline, fake timer). Copy A, unwrapped at 1 s, is put at 2 s, which schedules a timer for 61 s. Copy B, unwrapped at 0 s, is put at 5 s. At 60.5 s both copies are still resident (`['A', 'B'] bytes 2`).
- **Bound:** the overrun lasts up to the decryption time and applies only while idle, because any `get` or `put` prunes first. No use happens after the deadline (`Copy.check`).
- **Broken oracle:** ENC-1(e): "every decrypted copy gone within 60 s of the unwrap".
- **Repair:** reschedule when the new copy's deadline is earlier than the pending one.

### F-16C7-05 (Medium, does not block): background refresh was left out against the increment's own measurements

- **Where:** deliverable 2 of the brief, and Sol's report §3.
- **Cause:** Sol omitted refresh because warm runs performed no decryptions. With no refresh, though, every search more than 60 s after the last decryption of a segment is cold. Sol's log (`.dev/wt7/.dev/wip/s7/benchmark-controls.log`) gives cold at 2.813 s and, under the 2 s cap, `similarity: partial` with `work_budget`. Decryption was about 1.13 s of that.
- **Effect:** the brief said to build refresh if the budget needs it, and these numbers say it does: core §14.2 and D2 1.18 §12 set 2 s cold. Agent searches spaced more than 60 s apart will usually come back partial at 50,000 spans.
- I did not rerun the benchmark. The numbers are Sol's.

### F-16C7-06 (Low): the test observers filter what they should observe

- **Where:** `tests/key_cache_build.py:30`, `54` and `segments()`.
- **Cause:** the worker snapshot now hides any lease that is still referenced once it is past its deadline. `daemon_snapshot` calls `purge_expired()`, and `segments()` calls `_prune()`, before they read. The "never older than 60 s" checks in the database tests therefore pass by construction. Only the offline timer test exercises real removal. `snapshot` also lists only keys that appear in the inventory map it is given.
- **Repair:** report raw cache contents, and assert separately that the expiry mechanism removed them.

### F-16C7-07 (Low): claims without a test or mutant

- These branches have no test or mutant:
  - wrapper removal for unused retired derived keys (`keys.py:635-639`);
  - the MVCC hold on destruction (`keys.py:547-552`);
  - the APPEND reset of a done tier during rotation (`index_jobs.py:1151-1152`);
  - a barrier between the two tiers' completion. My probe P5 shows this one behaves correctly.
- `c16c7_destroy_despite_backup` mutates the pre-existing backup query, not 16c-7 code.

## What held (attempted falsifications that failed)

- **Mixing key versions.** Each segment carries one `index_key_version`. Search keys each segment with its own version (`index.py:596-599`). REBUILD during a rotation builds only under the target version. An APPEND, MERGE or ordinary REBUILD that publishes across the cutover is refused (`index_jobs.py:1078-1083`). E1, E2 and the registry rekey cut over in one committer transaction, and commits are serialized by `_commit_lock`.
- **Barrier in the middle of a rotation.** P5 (`review7/probe7b_db.py`) ran rotate, E1 done, a deletion barrier, then E2 and E1. Because of the epoch check, cutover waited for E1 to rebuild at the new epoch. After cutover the v2 E1 dictionaries hold the kept term and not the deleted one. The deletion reached `complete`. Search found nothing for the deleted term and found the kept term.
- **Coordination keys.** They are rekeyed at cutover, and Sol's test shows a second `create` resolves to the same key.
- **Superseded keys.** None is `destroyed` while a segment, ready row, registry entry, hub line, older snapshot (`pg_stat_activity`) or un-exited backup still needs it. Removing the wrapper early is not destruction. A restore brings back the backup's own wrapped copy.
- **Barrier eviction from the cache.** It runs in the barrier transaction. The epoch floor blocks reinsertion from older snapshots and is reconciled after a rollback (`committer.py:282-309`). Access never extends a copy's life. A late decryption is refused in `put`. Shutdown closes both caches (`daemon.py:331-334`, called in `main`'s `finally`).
- **Migration.** 0039 on upgrade: existing rows get `rotation_target = false`, so the recreated unique index holds. `pg_dump -n canonical` carries `index_rotation` and the new column.
- **Production build.** The introspection lives only under `tests/`. The wheel test confirms it is absent, and its output carries no key bytes.

## Limits

- **Byte bound.** It counts the decrypted bytes of each vector record (vector plus encoded locator), which matches D4's 4 GiB ≈ 2.7 million vectors. Several things fall outside it:
  - Python object overhead;
  - copies being decrypted;
  - evicted copies that a running query still holds;
  - copies too large for the cache, which a query decrypts without caching.
- **Not run:**
  - the full suite;
  - Sol's 17 mutants;
  - the 50,000-span benchmark;
  - a real base backup with dead `hub_line` tuples;
  - a rotation of a scope that has no spans (my P4 reused a populated scope and is inconclusive);
  - nested committer transactions, which could pop a cache fence before an outer rollback (unverified).
- **Reconcile failure.** If the reconcile cannot reach the database after a rolled-back barrier, the scope's similarity route stays unavailable until the next barrier or restart. This is restrictive by design.

## What I ran (TCP PostgreSQL, `nice -n 19`, one process at a time)

| Run | Result |
|---|---|
| `tests.test_increment16c7` | 3 passed in 0.29 s |
| `tests.test_increment16c7_db` | 5 passed in 28.1 s |
| `tests.test_migrate` | 14 passed in 9.8 s |
| `probe7_db` (P1, P2, P4 plus the inherited rotation test) | 5 passed; output as above (`log_probe.txt`) |
| `probe7b_db` (P5) | 1 passed (`log_probe_b.txt`) |
| `p3_timer.py` | `p3.out` |

Logs and probes are in `.dev/wip/i16c/review7/`. No cluster was left in `review7/tmp`.

- **Variants:** one code version, the subject. The probes are stimuli, not variants.
- **D1/D2 tensions:** F-16C7-05 relies on D2 1.18 §12 and core §14.2 (2 s cold). I searched `workplans/active` and `archive` for records naming D2 1.18 together with latency, and for the "500 ms warm" row in the active reviews. I found only the authority texts and the manual's own rows; no tension is recorded. I did not search `history/`, `.dev/runs`, or any hosted or private record.
