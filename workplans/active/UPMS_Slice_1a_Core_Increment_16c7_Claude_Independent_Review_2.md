# Review of increment 16c-7, round two

- **Reviewer:** Claude (Anthropic), Opus 5.5. The code is by GPT-6.2 Sol (OpenAI). This is a cross-family review.
- **Subject:** branch `upms-increment-16c7` at `0adc30cbed2900c547b81ceb4247bcbc3cdc63dd`, the diff against `dedb195` (20 paths, new migration `0040_hub_custody.sql`). My round-one record is `record.md` (committed at `dedb195`).
- **Protocol:** SSDP 7.2.1, independent-review contract of `software-design`.
- **Authority:** as in round one (D4 0.77 §9.6, §10.9, §11.2, §13.2, §15; evidence 1.79 ENC-1, S-7; core 6.34 §14.2; D2 1.18 §12).
- **Verdict: PASS with recorded limits.** All seven round-one findings are closed. I found no new defect in the repair. SC-16C7-01 remains with the product owner.

## SERIOUS CHALLENGE

- **SC-16C7-01: open, unchanged.** Workers still hold their lease bytes until the lease's deadline plus grace. As before, the code meets D4 §3.2 and §15. The literal ENC-1(i) oracle ("from every cache") is still the owner's question.

## Round-one findings

| Finding | State | Evidence I ran |
|---|---|---|
| F-16C7-01 deleted text in `pg_statistic` | **Closed** | P1r2 (below) |
| F-16C7-02 result cache | **Closed** | Code reading; `test_F16C7_02` passed |
| F-16C7-03 overview fails when the KMS is down | **Closed** | P2r2 (below) |
| F-16C7-04 idle timer not moved earlier | **Closed** | P3 rerun (below) |
| F-16C7-05 no background refresh | **Closed** | P7 (below); the timing is Sol's |
| F-16C7-06 observers filter what they observe | **Closed** | Code; offline and database tests passed |
| F-16C7-07 claims without tests | **Closed** | 13 database tests passed; P6 |

### F-16C7-01: closed

- **Statistics:** `sealed` now has `attstattarget = 0`. After an explicit `ANALYZE`, `pg_stats` holds samples only for `handle`, `key_version`, `scope_id` and `tenant_id`. Those columns are identifiers and are not encrypted.
- **Rewrite:** the pre-base rewrite and its frozen-XID certificate now include `serving.hub_line`.
- **P1r2 (deletion):**
  - the marker line is present before the deletion and absent after the barrier;
  - it is still absent after the projection consumer catches up;
  - no statistics sample decrypts to the marker (0 found).
- **P1r2b (late consumer):** the unit was deleted before the projection consumer ran. Its line was never stored, because the tombstone written in the barrier removes the owner's proactive read. The overview did not show it.
- **Upgrade:** `test_F16C7_01_upgrade_rewrites_catalogue_with_legacy_hub_samples` passed in my run of `tests.test_migrate`. That test migrates to 39, samples a row, then migrates on: the sample is gone and `pg_statistic` has a new file node.
- **Older proofs:** 0040 and `restore.py` both clear `key_rewrite_position`, so backups certified before 0040 stay listed as copies.
- **Retry proof:** a hub-row exit now invalidates the rewrite proof that a later base backup would reuse (`replica_backup.py:489-496`).

### F-16C7-02: closed. The stored lines are hub lines, not a result cache

- **Source-driven:** lines are written only by the projection consumer, from outbox entries for event commits, corrections, redactions and suppressions (`overview.py:43-96`). The consumer recomputes from current canonical rows under the committer.
- **Independent of readers:** a line holds one revision's caller-independent fields, under the hub key. Nothing in delivery writes the store; mutant `c16c7_r2_retain_delivered_lines` guards that.
- **Permissions on every read:** the reader's query selects events from canonical rows and runs `usable(rev)` per caller before joining a stored line (`overview.py:291-323`). The unit's data key is unwrapped before a stored excerpt is used, so a derived excerpt never bypasses its source key.
- **Same content:** a revision is immutable and its excerpt comes from that revision's own payload (`reads.target`). A stored line therefore equals the canonical reconstruction.
- **The window before the outbox catches up:**
  - a deletion tombstones the revision in the barrier transaction, so it is never shown and never stored again (P1r2b);
  - a correction or redaction drops the target's line in the barrier, and the read reconstructs it from canonical rows.
  - I found no path by which a stale or deleted line is shown.
- **Fit with D4:** this is §9.6's stored hub projection. Removing lines at a barrier and reconstructing until the consumer catches up keeps §11.2's effect.

### F-16C7-03: closed

- **P2r2:** with the KMS down and the key cache cleared, `get_overview` returned no error, at both `detail=excerpt` and the default.
- **Result:** 13 lines, 5 of them marked `payload_unavailable`.
- **Why:** a hub-key failure in `read_event` falls back to canonical reconstruction.

### F-16C7-04: closed

- **P3 rerun (`p3b_timer.py`):** a copy with an earlier unwrap replaced the pending 59 s timer with a 55 s one, and the old timer was cancelled.
- At 60.0 s the late copy was gone and only the other copy remained. At 61.0 s the cache was empty.
- A stale timer that fires after a reschedule does nothing.

### F-16C7-05: closed

- **Fresh unwrap (P7):** a refresh made exactly one KMS unwrap. The new copy's unwrap time is the refresh time (157.0), so the copy's life is never extended past 60 s from its own unwrap.
- **Recency:** `last_used` is kept from the original use, so a refresh does not count as access.
- **Barriers:** after a non-bulk deletion barrier, the affected copy was evicted and the refresh did nothing (0 refreshed, 0 unwraps). With a `due` list computed before the barrier, it still did nothing (0, cache empty). `put(replaces=...)` refuses when the old copy is gone, and the epoch floor refuses an older snapshot.
- **Sol's numbers (not rerun):** after a 71 s gap, refresh off took 2.075 s with partial coverage; refresh on took 1.727 s and was complete. The warm and first-use runs still miss D2 1.18 §12 and core §14.2; that is owed to the qualification increments.

### F-16C7-06: closed

- The observers no longer prune, filter or purge before reading.
- Keys missing from the inventory are reported as `unknown`.
- `test_F16C7_06_observers_do_not_hide_overdue_residency` and `test_F16C7_06_daemon_observer_reports_uninventoried_and_expired` passed.

### F-16C7-07: closed

- New tests passed for:
  - wrapper removal (in the retirement test);
  - the MVCC hold;
  - the APPEND reset;
  - a barrier between the two tiers, with a real keyed-dictionary check.
- **Sol's new catch.** Sol found what my round-one P5 missed: a pre-barrier staged body could be reused. My P5 hid it by running the purge.
- **P6 rerun without a purge:**
  - the pre-barrier v2 stages were retired;
  - exactly one v2 E1 segment was published, with no overlap (4 spans, 4 assigned, 0 delta);
  - the deleted term is absent and the kept term is present;
  - search finds the kept record.

## New issues from the repair

- **No defect found.**
- **Observation (Low, does not block):** stored lines older than the 7-day window are removed only when the consumer next projects an event. In a quiet scope, an unused encrypted copy can therefore outlive the window. Deletion still removes a line at its barrier. Owner's choice whether to sweep these.
- **Observation:** the refresh thread logs only the error's type, which carries no content.

## Limits

- **Not run:**
  - the full suite;
  - Sol's 18 round-two mutants (I read them; they target the claims);
  - the 50,000-span benchmark;
  - 0040's projection-watermark rewind on an upgraded database with real outbox history (the upgrade test has no events);
  - a real base backup containing dead `hub_line` tuples.
- **Still unverified from round one:** the nested-transaction fence pop.
- **Socket:** I used PostgreSQL over TCP.

## What I ran (`nice -n 19`, one process at a time)

| Run | Result |
|---|---|
| `tests.test_increment16c7` | 5 passed in 0.29 s |
| `tests.test_increment16c7_db` | 13 passed in 58.5 s |
| `tests.test_migrate` | 15 passed in 12.9 s |
| `tests.test_overview` | 48 passed in 44.3 s |
| `tests.test_deletion` | 38 passed in 37.1 s |
| `probe7r2_db` (P1r2, P1r2b, P2r2, P6, P7) | all passed; output as above (`log_r2probe.txt`, `log_r2probe_c.txt`) |
| `probe7r2b_db` (P7 debug) | My first P7 deleted the scope's only record. That is a bulk deletion, so it was `scheduled` with no barrier yet; the rerun deleted one of four |
| `p3b_timer.py` | `p3b.out` |

Logs are in `.dev/wip/i16c/review7/`. No cluster was left behind and no git state was changed.

- **Variants:** one code version. The P7 rerun corrected my own fixture (a bulk deletion versus a non-bulk one); it did not select between code variants.
- **D1/D2 tensions:** the only reliance is F-16C7-05's latency context (D2 1.18 §12, core §14.2), and no verdict depends on it. I did no new search; round one's searches of `workplans/active` and `archive` found none. I did not search `history/`, `.dev/runs`, or hosted and private records.
