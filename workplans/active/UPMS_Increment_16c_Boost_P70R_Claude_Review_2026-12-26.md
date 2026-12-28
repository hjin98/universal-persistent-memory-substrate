# P70R · Claude review of the log's start and of the archives' removal · 26 December 2026

Reviewer: Claude (Opus 5.6), not the author. State: F154. **Verdict: NO-PASS**, two musts. No start went on with less than the store proves, and no entry was lost.

## Findings

**F-RP70R-01 · must · A running service never repairs a damaged log copy; it stays closed until a restart.**
Place: `daemon.py:2916–2919`. The retry thread ends at any `LogError`. The new repair (`logged.py:745–747`) waits for a next round that never comes.

`LiveMirror` in `scratch/rp70r-probes/test_live.py` runs the daemon's own thread:

| Fault | F154 | With the repair |
| --- | --- | --- |
| The second copy loses power during an append, and its last frame reads as zeros; it returns | Thread ended. Writes get `recovery_log_unavailable`; entry 3 stays pending | Repaired in the next round, nothing pending |
| One bad byte in the local copy, the second copy sound | Thread ended, writes refused; a restart repairs it | Repaired in the next round |

Against §14.2 (Amendment 14): "When the log copy returns, the resolver retries the blocked log step and completes it". The author's test calls `retry_replica()` itself. `test_restore_assembly.py:799–802` still expects the thread to end ("no round repairs damage"), which P70R made untrue. The `return` is older than P70R.
Repair: end the thread only at `PositionConflict`; let another `LogError` go to the branch below. Change that older test.

**F-RP70R-02 · must · A provider that stalls during a removal stops every logged change.**
Place: `backup.py:1807–1820`. The lock of all logged operations is now held during `target.stamps` and `target.delete`.
`test_removal.py` holds a removal for 8 s: a capture takes 0.6 s, a correction 7.9 s. Deletions and changes of permission take the same lock. The limit of one provider call is 3600 s (`backup.py:1093`, `backup_worker.py:25`). So the answer to a deletion can be missing for up to an hour.
Repair: F-B66-03 needs only a policy change to wait. Give `set_config` and the removal a lock of their own, taken before the operation lock. Not built.

**F-RP70R-03 · limit · A sound pair can be refused at every start, after two faults.**
`recovery_log.py:473–489`. With a bad byte in local entry 3 of 5, and entry 5 only local, the start says `log_conflict` each time (`test_reconcile.py`). Together the copies hold all five, and by §14.2 an entry in either copy exists. A bad frame in the second copy beyond the local end is refused likewise.
Repair: build the chain from the authenticated frames of both copies.

**F-RP70R-04 · limit · No test pairs the thread with the repair, or has a slow provider.**

## The questions

1. **Closed?** F-B66-01, -03, -04, -05 and -06 read as closed; -02 is closed at a start, not in a running service. Of eight cases of copies, six were joined or refused rightly; two are F-RP70R-03.
2. **What can go?** The digest beside the floor at the last opening: `daemon.py:59`, the second value at `382`, `392` and `396`, the argument at `397`, and `recovery_log.py:529` (argument) and `543–544`. `reconcile` has just compared the frames, and the number of entries carries the floor. Keep the digest at `recovery_log.py:566`. Not run. No second mechanism found.
3. **One fault.** A start recovers from one lost or damaged copy. A running service recovers from an emptied second copy, not from a damaged one.
4. **The join:** see P66R.
5. **Planted faults.** I planted seven of the sixteen again. Six fail in their named tests. `p70r_final_open_drops_floor` was skipped: it needs Unix sockets.

## Closing statements

**Material findings:** F-RP70R-01 and -02.
**Realized results:** synthetic runs on disposable PostgreSQL with a standby, an in-memory link to the log copy, and local folders. Not examined: real providers or power loss, tests that need Unix sockets, whole modules, owner data, and a log fault while an older interrupted copy is settled.
**Variants:** nine: F154, F154 with the repair of F-RP70R-01 (made after seeing the failure, chosen by the sentence quoted), and seven planted faults across log, removal and outcomes. No held-out data.
**D1 and D2:** no judgment here relies on them, so I made no search of my own for recorded tensions.
