# P71R · Long replacement repairs

26 December 2026 · SSDP 7.2.1 · F153 · Codex author. D-238 governs opening, D-232 governs holder clearance, and D-237 governs the applicable restore and clock rules. D-223 question 1 and I-5 still require qualified timing. This is the submission for independent Claude review.

| P71 finding | Disposition |
| --- | --- |
| F-RP71-01 | The opening check enrolls its home scope, then takes a fresh snapshot and verifies the saved bytes within the reader lifetime. Deferred language enrolls before its key snapshot and retains enrollment until the identifier returns or is reaped. The opening witness commits a second removal while the first worker holds the text and checks that confirmation waits. |
| F-RP71-02 | Preparation keeps its checked text-free rows. The first commit patches retained pieces of source spans whose analysis generation advanced. It reuses the packed plan when no retained piece changed and can still rebuild from durable staging after restart. Full projection agrees for a language tag, a class change, a neighbour's suppression and no change, including split origins. |
| F-RP71-03 to -05 | A resumed batch clears the stale reason in its own commit and preserves the check-failed rebuild signal. An authorized opening refusal overtaken by publication now returns `release_unavailable`. Retry waits double per note from 0.5 s to a scheduled cap of 60 s. Opening-row, barrier-epoch, containment, disk and payload-file changes bypass the delay when observed. Unsignalled KMS recovery is discovered on the next due look. Barriers take priority, due retries precede new arrivals, and cooling notes never enter the capture lane. |
| F-RP71-06, -07 | Both limits stand. A waiting plan is still decoded for class and language filters. A compact class/language pair summary needs cut-consistent updates, a format or schema transition and conservative old-plan handling. The span view still computes a position for each row. A seek repair needs separately bounded ordinary and opened-position scans merged in citation order. F152's UNION probe recovered the seek index for a newest-record query and still took 102–165 ms for the two bounded seeks. |
| F-RP71-08 | Startup recovery can copy committed bytes later. The normal acknowledgement path requires a staged or durable mirror copy already. The first commit now stages the prepared bytes on the mirror bound at that cut. The fixture switches the mirror after primary preparation and verifies the final bytes in both stores. |
| F-RP71-09 | A plan value rejected by a row constraint can still remain `queued`. Its retries are bounded by the same per-note schedule. W-93(c)'s other-read and export wording awaits a text correction. |

Question 5 yielded one consolidation. Inline redactions now share span projection and bulk insert with long replacements. FIFO by caller could let an already queued group of captures precede an opening, so the implementation retains alternation by kind under W-93(d). A disk check at commit admission still covers the wait after the preliminary check under §16. Net product change is **+63 lines**.

The holder audit also found restore-resolution redaction preflight in `RestoreResolution.prepare` and staged correction reopening in `replacement_for_reissue`. Those restore paths need a separate custody review. Live search payloads use delivery readership, index subprocesses use worker leases, and transaction-local lifecycle and hub opens run under the commit lock. Archive and physical-restore verification handle separately authorized copies under §15. The identifier witness covers live enrollment and the normal reap boundary. Independent child clearance across daemon death and restart remains unqualified.

## Timing and checks

The 10 MiB fixture used 182,909 spans, synthetic capture tags, Unix sockets and a shared host with 32 CPUs in the process affinity mask. The one-minute load at request start ranged from 12.89 to 17.97. The full path forced the submitted code's durable-stage fallback. The patched path used the retained rows. Both paths advanced the scope epoch, with or without a change to one retained span. Times are seconds from the request through acknowledgement and for the canonical commit call, including lock wait. The acknowledgement measurement includes the fixture’s send-right handling. No secondary was active for these timings.

| Source span changed | Path | Acknowledgement, runs 1 and 2 | Commit call, runs 1 and 2 |
| --- | --- | --- | --- |
| One | full | 2.070, 1.623 | 0.867, 0.626 |
| One | patched | 1.321, 1.285 | 0.307, 0.287 |
| None | full | 1.686, 1.486 | 0.695, 0.618 |
| None | patched | 1.243, 0.970 | 0.117, 0.116 |

The patched path stayed below 2 s in these four runs. The full path reached 2.070 s once. Plan decoding alone took 0.234–0.285 s. The no-opening SQL plan retained the span index by revision but dropped its commit-position range condition through the view. I-5 and the D-223 decision remain for a qualified host. See `timing.log`.

Whole-module runs passed for deletion and restore (151), opening and deferred language (29), search waiting and release (70 and 23), and lifecycle and daemon (65). Two initial errors were in the new fixtures. A combined rerun then exposed an order-dependent V-12 assertion, which now compares the opening count before and after the failed commit. V-12 passed isolated and in the final opening module. The invalid-plan probe reproduced the queued bad note beside a good note that opened. See `deletion-restore.log`, `opening-deferred-final.log`, `opening-lifecycle-daemon.log`, `opening-search-release-final.log`, `lifecycle-daemon-final.log` and `atomicity-invalid-plan.log`.

The whole large-capture module passed all 43 tests on its final rerun at the module's default 1 MiB workload. The first run exposed two W-55 fixtures that expected every save to reach the commit lock together and a payload fixture missing its opening field. The W-55 fixture now observes waiting at the real capture-turn gate and at the commit lock, then compares the same commit positions. All three W-55 queue controls and the payload key-order control passed their focused reruns. The isolated PostgreSQL and Unix-socket controls ran. See `large-capture-clean.log`, `large-capture-final.log`, `w55-queued-saves.log` and `deferred-key-order-final.log`.

All nine `p71r_` faults and all eleven prior `p71_` faults failed at their intended assertions. Eight older faults re-anchored to the shared span or language path also failed at their intended assertions. Registry preflight found 4,131 valid definitions and zero Python compilation errors. See `p71r-mutants.log`, `p71-legacy-mutants.log`, `anchors.log` and the individual fault logs.

## Evidence scope

I produced, ran and reviewed synthetic software results for reader custody, canonical transactions, publication, archive restoration, injected failures and timing. No other agent ran in this round. The null envelope covers scientific observations, owner data, actual remote outages, independent review, qualified idle-host timing and production acceptance. The timing compares two variants in one F153 lineage, the submitted incremental path and its forced full-projection fallback. Fault variants are counted separately above. Material findings from the work and tools are the repairs and limits in the table, the additional restore holders, and the test results above.

I checked D1 1.22 F-44 through F-46 and F-54, D-209's F-46.3 interpretation, D-223 question 5, F-080-01 and the P20, P25 and P42R4 records for hidden counts, incomplete execution represented as absence, and deferral described as coverage. I found the recorded F-080-01 meaning of “listed” and the hidden-view tension addressed by D-223. D-209 binds counts by scope and kind for unprocessed spans, and D-238 specifies the separate waiting-replacement count and names. I found no new contradiction with D1. D2 1.18's bound text and full review chain and the first Amendment 18 review containing F-A18-08 could not be reached in F153. The local records report the D2 delta and eligibility limits, SC-D205-R3-01, F-D207-R3-01 and the upstream F-B14-07. P71R changes no retrieval method.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/daemon.py` | `c15154c0658c774d1768ff91f5ae2e7038732e5e520848a3b37cfcdc4d514908` |
| `src/upms/deferred_language.py` | `c0acb3d5ffcded487baaadf4e72b7bd5fbc94c51551fd979c4ddd6fd0ccb437f` |
| `src/upms/delivery.py` | `375e3411e7e9aadf5be9e0ea7437413430dca6ee0dff41b60a1b212427f5a02a` |
| `src/upms/lifecycle.py` | `9eda1f0582c5ba90239a8e713b995cb9484e177857a50713141b0457b013cdc2` |
| `src/upms/opening.py` | `e0fdfb53a1acd63db17787e4b56f48c2243de69afe959e9662982efe19b1c301` |
| `tests/review_mutants.py` | `0cbd05c3dd71b9a0ef3657a9302941e0747851acb43d1db5420ca713c5c89c34` |
| `tests/test_deferred_language.py` | `4a2db9f42d21c02292afef1cbde54ee3e7fd4d676636badfd55fae1a3950583d` |
| `tests/test_large_capture_db.py` | `e6ca425f3465cc7dc49692884cd94d7d2b68bc81a4acc8d0e084b8ce3e0d70ee` |
| `tests/test_opening.py` | `cae8f2deb79e30cfbde4424c7a4e29397a7d08131e81efd0fb245ec409ed9204` |
