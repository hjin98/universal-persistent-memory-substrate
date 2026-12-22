# UPMS repair of the stop signal and the start-up tracer · revision R2

21 December 2026 · SSDP 7.2.1 · D4 defect repair. **Claude (Opus 5.6) wrote this code and this report.** It revises `50a5cfa` after the Gemini review recorded in `UPMS_Stop_Signal_and_Tracer_Repair_R1_Gemini_Review_2026-12-21.md` (PASS with repairs). Revision R1 and its report stay as they are.

## Answers

| Finding | Answer |
|---|---|
| F-R1-01 (Medium, test tool, before binding): the supervisor is counted before its report pipe is bound | Repaired. It is counted only when the pipe is bound. The other counter on Gemini's list, `daemon_execs`, is left: the daemon itself dies in that case, and the tracer then returns a failure. |
| F-R1-02 (Low, before binding): `shutdown` is skipped when serving fails | Repaired with `try` and `finally`, and a test. |
| F-R1-03 (Low): the signal handlers are not put back | Not changed, on purpose. The process is closing its database then. The default handlers would let a second signal end it in the middle. Before this work a second signal did not end it there either. |
| F-R1-04 (Low, test tool): a forked process can stay stopped until the time limit | Repaired: the tracer fails at once. A dying thread, the case of F-FS-02, is still tolerated. This removes the matching limit of the R1 report. |
| F-R1-05 (Low): workers start although a stop came first | Carried. They end by themselves, and the older code did the same. |
| F-R1-06 (Low, older): SIGINT after SIGTERM does not wait for the archive | Carried. Whether a second, different signal should cut the archive short is a contract question for D4 0.77. |
| F-R1-07 (Low, tests) | The test now also requires the last processing window in the log. The Linux x86-64 number stays; the tracer has the same limit. |

## Evidence

| Check | Result |
|---|---|
| New: the socket is removed when serving fails | Passes. Without the `shutdown` call this test and the waiting test both fail. |
| Fault injection, supervisor killed while its pipe is bound | `50a5cfa`: exit 0. Now: exit 126. |
| Fault injection, parent killed at a fork | `50a5cfa`: skipped. Now: exit 125, `get child failed`. |
| Fault injection, process killed at a thread's creation | Tolerated in both |
| The other eleven injected cases | Same as `50a5cfa` |
| `HostEntryPoint` (HC-1(c)) | 16 of 16 repeats pass |

The injection program is Codex's probe with three added cases.

Runs on the final code:

| Module | Tests | Result |
|---|---:|---|
| `test_increment16b` | 38 | pass |
| `test_increment16c8a_db` | 32 | pass |
| `test_gateb_routing` | 66 | pass |
| `test_skeleton` | 37 | pass |
| `test_daemon`, `test_migration_contract`, `test_lifecycle`, `test_serving_exclusion_db`, in one run | 118 | pass |
| `test_restore_assembly`, class `ArchiveRestoreCommands` only | 11 | pass |
| `test_increment16c8f_db`, BK-7 case only | 1 | pass |

## Limits

The limits of the R1 report stay, except the one about a forked process. The changes of this revision follow Gemini's findings, but **no other model family has reviewed them**. The full suite was not run.

## Variants

Third state of one design. Each change followed a review finding. No other variant was run.

## Files

| File | `50a5cfa` | R2 |
|---|---|---|
| `src/upms/daemon.py` | `ad638db82755be78626b2451f01e10dbabb889d9235359be5e90cc36cd5e4f46` | `f5e19c4a27ee0f89b8a500a504d6a5bb78d3b52e8db31a7d4b358904b5849f4b` |
| `tools/hostcheck/trace_upmsd.c` | `18fa1bd9fb57d6b9aea1ef9b2ec867107e156129d9b39d5eb7ec22126010bd5e` | `91b103b21309c6c93238c993f182ccce285c35d4ab817d18efe927d514c6c1fe` |
| `tests/test_increment16b.py` | `030fde3d2eda2c8e9d61fabb785995927845405603992043a5b4b15381c001ca` | `261671ba52239d0799cc092f3eff718becea3931dda9923ec7ba42f9aa4b37b4` |
| `tests/test_increment16c8a_db.py` | `2420de99f8df7d146edb32a5955d7ac6c8ffc237a5653852a06d7ec69944df7b` | `4d3f282379f062cebaa21f5d115b3da1f65588dfa80ea81ebf14a54a5486b705` |
| `tests/review_mutants.py` | `1490a049c6cd901bc4d2137fe9544462a17ccc42dd01ac7c27ca46ad70f735b7` | `3d3d5f16a6ff14573ce8b8788a0262eec9ce0f9898a3f27bd5132cdfdcc3f77b` |
