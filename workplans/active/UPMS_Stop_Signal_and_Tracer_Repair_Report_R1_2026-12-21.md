# UPMS repair of the stop signal and the start-up tracer · revision R1

21 December 2026 · SSDP 7.2.1 · D4 defect repair. **Claude (Opus 5.6) wrote this code and this report.** It revises `cbf744a` and its report `UPMS_Stop_Signal_and_Tracer_Repair_Report_2026-12-21.md`, which stays as the record of the first version.

## Why a revision

A Codex review of `cbf744a` was started. OpenAI's filter stopped it before it gave a verdict, so **that review does not count as done**. Its probes had already shown three cases that the first version got wrong. I confirmed each and repaired it. By the owner's rule the review now goes to Gemini.

| ID | Case | Repair |
|---|---|---|
| F-SR-01 (Medium) | A stop starts in another thread before the main thread reaches `accept()`. The main thread sees it and leaves. The process ends with status 0 before the socket is removed and the last processing window is logged. For SIGTERM the older code had the same gap. | `_run_instance` calls `shutdown` after serving. `shutdown` runs one caller at a time, so this waits for the other thread. |
| F-SR-02 (Low) | Writing the last log line fails, for example because standard error is closed. The listener then stays open and the service goes on waiting. | The listener is closed and the socket removed in a `finally` block. |
| F-SR-03 (Medium, test tool) | A forbidden call of a task that is killed at that moment was skipped without a record, so the tracer could report zero denials. The first version introduced this. | The denial is counted and printed before the call is changed. A failed `/proc` read now counts only if its task still exists. |

The wakeup descriptor and the rest of the first version are unchanged.

## Evidence

| Check | Result |
|---|---|
| New: exit waits for a stop in another thread | Passes. Fails without the call, and fails without the lock. |
| New: a failed last log line does not keep the service serving | Passes. Fails without the `finally`. |
| Stop signal sent to another thread, no client (SIGINT, SIGTERM) | 3 of 3 repeats pass |
| `HostEntryPoint` (HC-1(c)) | 20 of 20 repeats pass |
| Codex's fault injection against this tracer: `ESRCH` while a forbidden call is being denied (2 cases) | Both now end with one recorded denial. The first version recorded none. |
| The same tool, an error other than `ESRCH` | The tracer stops, as before |

Modules, complete runs:

| Module | Tests | Result |
|---|---:|---|
| `test_increment16b` | 37 | pass |
| `test_increment16c8a_db` | 32 | pass |
| `test_restore_assembly` | 44 | pass |
| `test_skeleton` | 37 | pass |
| `test_increment16c8f_db`, BK-7 case only | 1 | pass |
| `test_gateb_routing`, `test_daemon`, `test_migration_contract`, `test_lifecycle`, `test_serving_exclusion_db`, in one run | 184 | 183 pass, 1 error |
| `test_gateb_routing` again, after the change below | 66 | pass |

**The one error.** `test_W12_E05_E07_E20_enrolled_serving_reuses_startup_acquisitions` waits 5 s for one worker step. That step takes 4.7 s on this host when it passes, and in this run it took longer. The test gave 21 passes in 21 repeats on this code and 21 in 21 on `3f91e35`. The limit only guards against a hang and is not a product bound, so I raised it to 60 s.

## New finding, not repaired here

**F-SR-04 · Medium · enrolled hosts only · one admission verifies readiness about 120 times.** Profiled in that test: three calls of `_Entry.ordinary` made 366 calls of `gateb_lock.observe_readiness`. One admission takes 1.5 s or more in the fixture. Part of that is the test doubles and the profiler, so the time on a real host is not known. The service admits every request, so this could make an enrolled service slow. Installed use is held, and an unenrolled host does not take this path. It belongs with the entry work of R13 part B and needs a measurement before any installed permit.

## Limits

- A task killed before the tracer can read its stop leaves nothing to record: its call or its new program is unknown. The kernel does not run a call, or start a new program's code, for a task that is killed there. I rely on that behaviour and did not test it.
- If a traced process is killed exactly when it creates another process, the test ends at its time limit and fails.
- After a flood of several hundred unread signals, later ones are dropped. The first ones already stop the service.
- The full suite was not run on this change. F-FS-03 and F-FS-04 are untouched.

## Variants

This is the second state of one design. The three changes follow the stopped review's probes; the test limit follows the measured time of that step. No other variant was run.

## Files

"Same" means the same bytes as the column to its left.

| File | `3f91e35` | `cbf744a` | R1 |
|---|---|---|---|
| `src/upms/daemon.py` | `9279eda55735c47e92b89c30865d5b5e9bf392a8fb063f455054ba70d94b176e` | `bc7d0fae2a043ca620b2cb148d5c74413806acdfd47f4cb0f0df470e0d6ec5df` | `ad638db82755be78626b2451f01e10dbabb889d9235359be5e90cc36cd5e4f46` |
| `tools/hostcheck/trace_upmsd.c` | `4dac8e8346be53888a7f6e0ed102c41bd2cb43b0db113b3596d5aad6fec3e196` | `7d07ade088a9587167bf498de9e93f64bca0ef8ac11f8afa5a36277de1ed3fa3` | `18fa1bd9fb57d6b9aea1ef9b2ec867107e156129d9b39d5eb7ec22126010bd5e` |
| `tests/test_increment16b.py` | `f2ff673294523f8b4de19738d09091744a90bbc748f70bbae8df80b85dcd1480` | same | `030fde3d2eda2c8e9d61fabb785995927845405603992043a5b4b15381c001ca` |
| `tests/test_increment16c8a_db.py` | `55e8182c08b67b9709d613f82336188f44207e317dc64075a14c0b940d8b9fd1` | `2420de99f8df7d146edb32a5955d7ac6c8ffc237a5653852a06d7ec69944df7b` | same |
| `tests/test_gateb_routing.py` | `23b9c8215c4c73d5e4b9fb21f2112e419e45216aa01eddabbcf1670d95691704` | same | `66f625faea8e50485925fc885b9b936af72967a2b5e068e3743f374e8e5f1e6f` |
| `tests/review_mutants.py` | `ac226920321c1b3e63387d824ac582682f89e228dcebc0ddd6cc82c4a59334f2` | `39fff5de0831be08560d63850383ed3489f66a44d401a19725f5370f974296d8` | `1490a049c6cd901bc4d2137fe9544462a17ccc42dd01ac7c27ca46ad70f735b7` |
