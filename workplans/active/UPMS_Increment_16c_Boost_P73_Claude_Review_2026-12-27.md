# P73 · Claude review of the reply code, the log's retry and the archives' removal · 27 December 2026

Reviewer: Claude (Opus 5.6), not the author. State: F155. Probes: `scratch/rp71r-probes`. **Verdict: NO-PASS**, two musts, both in the log's retry.

## Findings

**F-RP73-01 · must · One request before the retry thread's next look, and a damaged local copy is not repaired until a restart.**
`logged.py:198, 741`: The append fails on the damaged file and leaves an uncertain entry. The lock's `_settle` then raises in every round, before `retry_replica` reaches its repair.
`RequestFirst` in `test_log.py` damages the local copy, sends one request, then runs the daemon's thread for 12 s. The second copy is sound:

| Local damage | F155 |
| --- | --- |
| Last frame zeroed or gone, torn tail, file empty, a length in the middle, rubbish behind | Not repaired; logged changes and plain saves refused; a restart repairs it |
| Last byte wrong | F-RP73-02 |
| A byte in the middle | Repaired |

With the thread running freely it is a race: five of eight kinds stayed closed after a request at once, none of two after 1.5 s. F-RP70R-01 is still open.

**F-RP73-02 · must · In the same order, a wrong byte in the last local entry also refuses the restart.**
`recovery_log.py:774–790`: `append` writes behind the damaged entry unseen. The sending finds the damage, so the new entry exists only locally, behind the break. At the start `reconcile` raises `PositionConflict` (line 488). UPMS does not start.
§14.2: "An entry exists if a complete, authenticated copy of it is present in either log copy."

**Repair for both** (`log-repair.diff`): `retry_replica` takes the lock without settling, and `append` first compares the last local frame with the known digest. All eight kinds are then repaired in the running service, and 82 log tests pass.

**F-RP73-03 · limit ·** A change of settings waits for a stalled provider, up to 3600 s a call.

## The questions

1. **The four musts.** F-RP66R-01, F-RP66R-02 and F-RP70R-02 are closed. F-RP70R-01 is not.
2. **The locks.** Only `_run` and the removal take the settings lock, both before the operation lock. I found no wait for the archive provider under the operation lock. With `stamps` or `delete` stalled, permission changes took 0.05 s and a change of settings waited. One made earlier kept the old copy. None ran under old settings.
3. **The log.** Second copy: all eight kinds repaired within 2 s, no entry lost or invented. Local copy: see above. With the repair, 12 random damages under constant writing left 182 acknowledged changes and 182 entries.
4. **What can go.** Nothing in P73's lines. By reading, the older lock (`daemon.py:163, 1261, 1276`) can go: the revision number already refuses the second of two changes.
5. **Planted faults.** Seven of eight fail in their named tests. `p73_retry_exits_on_damage` needs Unix sockets; not run. Its test sends no request before the repair, so misses both musts.

## Closing statements

**Material findings:** F-RP73-01 and -02.
**Realized results:** synthetic runs on disposable PostgreSQL with a standby, and an in-memory link to the second copy. Not examined: real providers or power loss, Unix-socket tests, other whole modules, owner data.
**Variants:** eleven product states: F155, three forms of the repair and seven planted faults. Made after seeing the failures: the first missed F-RP73-02, the second broke an existing test of `settle`, the third stands. No held-out data.
**D1 and D2:** no judgment here relies on them, so I made no search of my own for recorded tensions.
