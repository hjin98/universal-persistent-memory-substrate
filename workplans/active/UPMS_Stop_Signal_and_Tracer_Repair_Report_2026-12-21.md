# UPMS repair of the stop signal and the start-up tracer (F-FS-01, F-FS-02)

21 December 2026 · SSDP 7.2.1 · D4 defect repair. **Claude (Opus 5.6) wrote this code and this report.** A cross-family review is owed before any binding. The findings are in `UPMS_Gate_B_Full_Suite_Record_5e0ee46_2026-12-21.md`. The repair was planned with layout round L2 and is delivered on its own, because it needs nothing from that round.

## What changed

**F-FS-01, `src/upms/daemon.py`.** Python runs a signal handler only in the main thread, and that thread waits in `accept()`. A signal that another thread received was therefore not acted on. The same gap existed when a signal arrived just before the main thread entered `accept()`. Now:
- Python writes the signal's number to a wakeup descriptor, in whichever thread received it.
- A small thread reads the number and starts the same stop as before: `terminate` for SIGTERM, which first lets an archive finish, and `shutdown` for SIGINT.
- The handlers themselves do nothing. The accept loop is unchanged.
- The descriptor is set before the handlers, so no signal is lost between the two. The earlier descriptor is put back when serving ends.

A second effect: the stop no longer runs inside the main thread at an arbitrary point, so it cannot meet a lock that the interrupted code holds.

**F-FS-02, `tools/hostcheck/trace_upmsd.c`.** A traced task can be killed between `waitpid` and a request on it, which then gives `ESRCH`. Every such request now ends the handling of that stop, and `waitpid` still reports the task's end. Other errors still stop the tracer. The check that a denied call counts is unchanged.

**`tests/review_mutants.py`.** One anchor follows the moved lines, and there is one new mutant.

## Evidence

| Check | Old code | New code |
|---|---|---|
| New test: SIGINT, then SIGTERM, sent to another thread, with no client | Both hang past 20 s | 3 of 3 pass |
| The new test without the wakeup descriptor (mutant) | | Caught: both signals hang past 20 s |
| `HostEntryPoint` (HC-1(c)), repeated | 4 of 20 failed (suite record) | 20 of 20 pass |
| Tracer alone on a program that ends with eight busy threads | 6 of 115 failed with `ESRCH` | 0 of 115 failed |

Affected modules, complete runs:

| Module | Tests | Result |
|---|---:|---|
| `test_increment16c8a_db` | 32 | pass |
| `test_gateb_routing`, `test_increment16b`, `test_daemon`, `test_migration_contract`, in one run | 179 | pass |
| `test_increment16c8f_db`, BK-7 case only (SIGTERM during a remote transfer) | 1 | pass |

## Limits

- The tracer comparison used a small program written for it. It is not in the test suite, because a single run rarely shows the defect. `HostEntryPoint` remains the regression test.
- If a traced process is killed exactly when it creates another process, the new process stays stopped and the test ends at its time limit. It fails; it does not pass wrongly.
- The two reads of `/proc` in the tracer have no such handling. No failure there was seen.
- The full suite was not run on this change.
- F-FS-03 and F-FS-04 are untouched.

## Variants

One design for each repair was built and run. A design that polls the listener and a wakeup descriptor together was considered and not built, since it changes the accept loop. The tracer comparison was repeated with more runs because the first 25 were too few to decide.

## Files

| File | At `3f91e35` | Now |
|---|---|---|
| `src/upms/daemon.py` | `9279eda55735c47e92b89c30865d5b5e9bf392a8fb063f455054ba70d94b176e` | `bc7d0fae2a043ca620b2cb148d5c74413806acdfd47f4cb0f0df470e0d6ec5df` |
| `tools/hostcheck/trace_upmsd.c` | `4dac8e8346be53888a7f6e0ed102c41bd2cb43b0db113b3596d5aad6fec3e196` | `7d07ade088a9587167bf498de9e93f64bca0ef8ac11f8afa5a36277de1ed3fa3` |
| `tests/test_increment16c8a_db.py` | `55e8182c08b67b9709d613f82336188f44207e317dc64075a14c0b940d8b9fd1` | `2420de99f8df7d146edb32a5955d7ac6c8ffc237a5653852a06d7ec69944df7b` |
| `tests/review_mutants.py` | `ac226920321c1b3e63387d824ac582682f89e228dcebc0ddd6cc82c4a59334f2` | `39fff5de0831be08560d63850383ed3489f66a44d401a19725f5370f974296d8` |
