# P55A: one time for each attempt, and one key at a time in the check of an archive

26 December 2026 · SSDP 7.2.1 (no task assigns a version) · D4 · base F120 · by Claude (AI, Opus 5.6). Not independently reviewed. Slices 1 and 2 of `UPMS_Increment_16c_Boost_P55_Design_2026-12-26.md`.

## What was built

**Slice 1** (`archive._check_cut`). The check of an archive kept every unit's data key until its end. It now keeps the sealed wraps and opens each key for one file or record. Counts and diagnostics are as before. The price is one more unwrap for each unit (42 µs for unwrap and wrap together, P55 probe).

**Slice 2.**
- `process.elapsed()` reads `CLOCK_BOOTTIME`, which counts sleep and is the same for all processes of a host. A clock that cannot be read gives infinity, so every check of a deadline refuses.
- `crypto.Attempt` holds the start of the 60 s. `check()` sets it before the first act and refuses with `key_deadline` when the time is over. Taking a cached copy can only shorten it.
- `KeyCache.attempt()` is the scope. An inner scope joins the outer one. `KeyCache.timed()` checks before a request and again on its return. A late reply is neither returned nor kept.
- The cache, `Txn.unit_key` (making a key too), unwraps that are not kept, the lease list, the worker and the language process use this clock and start.
- Timers of caches and the worker's watchdog look at the clock at least every 5 s, because their own wait does not count sleep.
- A lease stays in the list of holders while the clock cannot be read: that shows no end.
- The deferred language step is one attempt. Its process and its key now count from the same start.

**Lines.** Product: +115/−58, net 57, without the README. The estimate was +90/−45, net 45. **This misses the aim.** About 20 of the added lines only move `LeaseEnded` or rename a clock. The rest is `Attempt` with its two helpers.

## Which acts still run without a shared attempt

- **One attempt for each key request** (so an operation with several keys has several times): reads, search, `get_context`, coordination, hub, session capture, index work and its leases, the refresh of segments, transactions, stored results, lifecycle, restore replay, `upgrade_source`.
- **No attempt at all:** `capture.seal_new` and the wrap in `rewrap`; the stage key in `lifecycle`; a new scope key (`index_jobs._new_scope_key`) and segment key; `Committer._check_archive_result_key`; rotation in `keys.py`; `physical_restore`'s direct unwrap; the check of an archive (one key at a time, no clock).
- **No check at the use itself:** direct `crypto.seal` and `open_sealed` outside a `Lease`. A key that a transaction holds is compared with its own end, not with an outer attempt.

Nothing refuses these yet. That is slice 4.

## Tests and planted faults

**New tests:** six in `test_committer` (`test_p55_*`: the start before the request, the late reply, the unreadable clock, the shared time, the hit without the KMS, new and unkept keys), one in `test_increment16c8a` (a clock that jumps ends keys, copies and the worker), one in `test_backup` (at most one key alive, none while a file is read). Two in `test_worker_leases_db` also read the list of holders with an unreadable clock.

**Modules.** 43 modules with 1738 tests ran (95 skipped), at most two at once, over TCP. Results that are not "OK":

| Module | Result | Cause |
| --- | --- | --- |
| `test_deletion` | 1 failure of 71: `test_p42r_the_status_shows_what_the_mirror_task_saw_last_and_when` | Fails in the same way on F120 (two runs each) |
| `test_increment16c6c_db` | 2 errors of 85 (`RoundTwoMirror`) | Unix sockets are refused here |
| `test_increment16c8a_db` | 1 error of 45 (`RetiredNamesMirror`) | Same |

**Needs Unix sockets** (the owner's terminal): the three errors above, and the skipped tests of `test_increment16c5_db`, `16c6c_db`, `16c8a_db` to `16c8f_db`, `test_large_capture_db`, `test_long_text_index_db`, `test_save_work_db`, `test_search_waiting_db`, `test_lifecycle`. Some skips there need a flag, `strace` or `rclone` instead. `test_replica`, `test_daemon` and `test_restore_assembly` were not run.

Slice 1 was shortened after the first modules had begun. `test_backup`, `test_archive_ops` and all others that use `archive` ran on the final code. The product files of slice 2 did not change during the runs.

**Planted faults:** 17 new (`p55_`), all caught by the intended test through an assertion. Seven older faults had anchors in changed lines. They were repaired and are caught. All 3,821 anchors match.

**Changed tests.** Leases that tests hand to the product now use the product's clock. Three tests asked for one timer of exactly 60 s or 55 s. They now ask that no wait passes the deadline and that the copy ends exactly at it. The language test asks for the exact distance of the two deadlines instead of their order.

## What the next slices must know

1. `open_copy`, `renewing` and `_eligible_vectors` still open a second time after a late first reply. Inside a shared attempt that second opening is refused at once. Slice 4 removes them, and must then decide about hits with under 15 s left. No test here shows an answer that fails without a refresh, so none was added.
2. `Attempt` has no lock. If threads share one, two checks at once could lose a shortening. Slice 4 needs one thread for each attempt, or a lock. New threads do not inherit the scope unless the context is copied.
3. `Lease.use` still gives the reason `key` for an ended lease; slice 6 changes it.
4. A transaction that cancels a right or records a failure needs its own scope once acceptance is checked (slice 5).
5. `Txn.unit_key` must check the outer attempt when it returns its held key.

## Findings

- **SC-P55-01** is still open. Draft 1 of Amendment 26 is beside this file.
- **Weak point:** after a sleep of the host, a timer may come up to 5 s late. Every new request to the cache checks the clock first, but a computation that already holds an opened copy runs on until its next check.
- **Limit kept:** very large notes in dense scripts (on the owner's list).

## The four questions

- **Material findings:** those above; no others.
- **Realized results:** test and fault runs only. Examined: the results of the modules listed. Not examined: a real suspend or a stopped host, T180 as a whole with real processes, embedding batches near 60 s, timing under load. No scientific result was produced.
- **Variants:** two forms of slice 2. The first had the checks written out at each place and a helper for the end of a lease. The second, with `timed()`, was kept because it is shorter. The choice was made on line count, before any test ran. Slice 1 also had two forms, chosen the same way, after its new test had passed on the first. The second was corrected once by reading, so that a missing wrap still counts as invalid; no test covers that case.
- **D1 and D2:** not relied on, so no search for recorded tensions.
