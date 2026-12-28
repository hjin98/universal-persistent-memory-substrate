# UPMS increment 16c · P111 · 28 December 2026

SSDP 7.2.1 · schema 51 · F-RP110-02 · D4 0.86 §§8.2, 12.6, 13.2, 14.2–14.5 and 18, as amended.

| Path | Former wait and governing limit |
|---|---|
| CLI start, enable, retry | Path resolution, mirror open, mark and verification. Only the mark probe was bounded. §18 keeps restored reads gated during startup. |
| Commit, release, capture | Availability, staging and publication could hold the request, transaction or commit lock. §13.2 allows two seconds for barrier waits. §§8.2 and 14.3 require durable capture and release. |
| Payload recovery, repair, expiry | Mirror reads, copies, sync, publication and staging walks could hold retry or commit. Naming checks generation and tombstones. |
| Purge and resync | Mirror unlink, stage scan and durable absence could hold a transaction or retry. §12.6 requires verified exit or owner attestation. |
| Repository tick, rotation, custody | Resolve, list, sync, WAL and base publish, unlink and cleanup could hold commit, spool or work exclusion. Attestation could wait on reachability. Status and inventory use cached evidence. |
| Disable, shutdown | Both could wait behind stuck holders. §14.5 admits disable with a complete local log. The final archive has 120 seconds. |

One worker per target replaces the mark-only probe. D4 sets no per-mount deadline. P111 allows 0.5 s
without I/O progress. A timed-out lane accepts no work until it drains. While naming waits for the commit
lock, the same worker serves the lock holder's check. Timeout preserves the outage refusal and custody
holds. Binding and reservations precede bytes. Gate B checks again before first use. All 14 loader pins
matched F175. See `io-audit.log` and `gateb-pins.log`.

**SERIOUS CHALLENGE (D3).** An issued kernel link can still take effect after timeout. The worker
attempts removal before readmission. Purge proof and current records wait for evidence. Failed
cleanup or host loss leaves custody unproved. The shutdown path exits without joining the worker.
The kernel can still leave its process unreaped.

**Evidence.** Baseline/P111, 100 acknowledged captures each in balanced ten-capture blocks. Mean
471.2/474.2 ms, median 470.2/479.2 ms, p95 543.3/528.5 ms. The median paired block rose 2.8 ms.
All eight requested modules passed 541 tests with Unix sockets. The Gate B path witness and two
dependency probes passed. Shortened V-16 delivered after restart in 305.6 s. The sandbox blocked none.
All 19 single faults (17 new) failed at their intended assertions. All 5,114 anchors held.
Logs are in `scratch/logs/`.

**Findings and limits.** CLI preflight, repository reuse and lock-order faults surfaced in one repair
lineage. The log probe returned in 5.025 s. A simulated standby query outlasted the two-second replay
timer. Standby has a 500 ms server statement timeout and lacks a client query deadline. Searched
F-RP110, D-249, D4 outages and custody, Gate B pins and P106 tensions. F-RP110-03 and F-P106-01/-02
remain open. No agents ran. External issues, D1/D2, live mounts, power loss, the full V-16 window
and offline physical recovery were outside the run.
