<!-- Gemini Helium (high effort, Antigravity CLI) review of 50a5cfa, run on an export by Claude's brief, 21 December 2026, after OpenAI's filter stopped the Codex review of cbf744a. Recorded unchanged below. -->

# Independent Review: Stop-Signal and Tracer Repair (R1)

**Reviewer:** Gemini Helium (cross-family review of Claude-authored code and reports)  
**Protocol:** SSDP 7.2.1  
**Verdict:** **PASS with repairs**

The repair fixes F-FS-01 and F-FS-02 in substance and is close to minimal. I found one narrow tracer bug where `supervisors` can be incremented before `pipe_identity` jumps out on `ESRCH` (allowing the tracer to exit `0` for an unbound supervisor), plus several low-severity lifecycle and edge-case items. None looks like a regression from `3f91e35` for ordinary stop paths, and there is no deadlock in `Daemon.shutdown`.

---

## Separate Repair List

### Must repair before the owner binds this
- **F-R1-01** (`tools/hostcheck/trace_upmsd.c:165`): increment `supervisors` (and `daemon_execs` at line 161 for symmetry) only *after* `pipe_identity` / `executable` succeeds.
- **F-R1-02** (`src/upms/daemon.py:2781-2784`): put `d.shutdown()` in a `try ... finally` inside `with _stop_signals(d):` so an exception from `serve_forever()` cannot skip waiting for an in-flight `stop` thread or leave the listener open.

### Can wait (follow-up or optional hardening)
- **F-R1-03** (`src/upms/daemon.py:1981-1986`): restore the previous `SIGTERM` and `SIGINT` handlers in `_stop_signals`'s `finally:` (easy 3-line addition if editing `_stop_signals` for F-R1-02).
- **F-R1-04** (`tools/hostcheck/trace_upmsd.c:321`): use `fail("get child")` instead of `refused("get child")` in `clone_event()` so a parent killed mid-fork cannot leave a non-thread child parked forever.
- **F-R1-05** (`src/upms/daemon.py:2077-2087`): check `self._stop.is_set()` before starting workers and `host_checks` in `serve_forever()`.
- **F-R1-06** (`src/upms/daemon.py:2285-2299, 2783`): pre-existing behavior where `SIGINT` after `SIGTERM` lets `_run_instance` return and call `inst.close()` while `terminate()`'s `finish()` thread is still in `orderly_shutdown()`.
- **F-R1-07** (`tests/test_increment16c8a_db.py:41, 718-721`): x86-64-only `SYS_TGKILL = 234` and missing `partial=True` assertion in the new non-main-thread signal test.

---

## Findings

### F-R1-01 · Medium (test tool) · `tools/hostcheck/trace_upmsd.c:165` (and `:161`)
**`supervisors` is incremented before `pipe_identity()` can `longjmp` out.**
- **Concrete case:** At `exec_stop()`, `if (++supervisors != 1 || !pipe_identity(item->tid, STDOUT_FILENO, item->output_pipe))` increments `supervisors` to `1` before `pipe_identity()` reads `/proc/<pid>/fd/1`. If the supervisor dies right then, `readlink()` fails, `present()` gets `ESRCH` from `PTRACE_GETREGS`, and `longjmp(ended, 1)` leaves `supervisors == 1` while `item->role` is still `DAEMON` and `item->output_pipe` is empty. At exit, `main()` checks `denials || status_execs != 1 || supervisors != 1 ? 126 : root_exit`, so the tracer can report `summary 1 0 0 ...` and exit `0` even though no supervisor report pipe was ever bound. (In `HostEntryPoint`, the missing report would still fail the test, but the tracer's own verdict is wrong.) Line 161 has the same pattern (`++daemon_execs == 1 && executable(...)`), though `daemon_pid` dying yields a non-zero `root_exit`.
- **Evidence:** Reasoned from source; not reproduced.
- **Smallest repair:** Check `supervisors != 0` and `pipe_identity(...)` before incrementing `supervisors` (and check `daemon_execs == 0` and `executable(...)` before incrementing `daemon_execs`).

### F-R1-02 · Low (product) · `src/upms/daemon.py:2781-2784`
**`d.shutdown()` is skipped if `d.serve_forever()` raises.**
- **Concrete case:** If `accept()` raises an unexpected `OSError` while `_stop` is not set, `_run_instance` leaves `with _stop_signals(d):` without calling `d.shutdown()`. The wakeup descriptor is restored and `wake` is closed, the listener remains open, the socket remains on disk, and `inst.close()` can run concurrently with a `stop` thread that already received a signal and entered `shutdown()`. (Pre-existing code also skipped `shutdown()` on exception from `serve_forever()`, but did not have a separate `stop` thread.)
- **Evidence:** Reproduced with a standalone Python probe extracting `_stop_signals` and `_run_instance` via AST (`shutdown_called_on_serve_forever_exception: False`, `inst_close_called: True`).
- **Smallest repair:** Wrap `d.serve_forever()` in `try: d.serve_forever() finally: d.shutdown()` inside `with _stop_signals(d):`.

### F-R1-03 · Low (product) · `src/upms/daemon.py:1981-1986`
**`_stop_signals` restores the wakeup descriptor, not the `SIGTERM`/`SIGINT` handlers.**
- **Concrete case:** After exiting `with _stop_signals(d):`, both `SIGTERM` and `SIGINT` remain bound to `lambda signum, frame: None` during `inst.close()`, `pg_stop(cfg)`, and for any subsequent code in the same process. If `pg_stop(cfg)` hangs, neither signal interrupts it. (Before this change, handlers were not restored either, so they kept invoking `d.terminate()` / `d.shutdown()`.)
- **Evidence:** Reproduced with the standalone Python probe (`handlers_restored_after: False False`, `wakeup_fd_restored: True`).
- **Smallest repair:** Save `previous_handlers = {n: signal.signal(n, lambda signum, frame: None) for n in (signal.SIGTERM, signal.SIGINT)}` and, in `finally:`, restore `signal.set_wakeup_fd(previous)` first and then restore each handler.

### F-R1-04 · Low (test tool) · `tools/hostcheck/trace_upmsd.c:321`
**`ESRCH` in `clone_event()` can park an orphaned non-thread child forever.**
- **Concrete case:** At `PTRACE_EVENT_FORK`/`VFORK`/`CLONE`, the kernel has already created the child. If the parent is killed with `SIGKILL` before `PTRACE_GETEVENTMSG` runs, `refused("get child")` jumps out without registering the child. When the child's initial `SIGSTOP` arrives at `waitpid`, `lookup()` sets `known = false` and `main()` sets `parked = true`. For a forked process (not `CLONE_THREAD`), the parent's `SIGKILL` does not kill the child, so `while (tasks)` waits forever instead of exiting `125` and letting `PTRACE_O_EXITKILL` clean up. The R1 report acknowledges this as a timeout failure under Limits; it cannot pass wrongly.
- **Evidence:** Reasoned from source; not reproduced.
- **Smallest repair:** Call `fail("get child")` instead of `refused("get child")` at line 321.

### F-R1-05 · Low (product) · `src/upms/daemon.py:2077-2087`
**A stop signal arriving before the `accept()` loop starts still launches workers.**
- **Concrete case:** `_stop_signals` installs handlers and starts the `stop` thread before `d.serve_forever()`. If `SIGINT` arrives and `stop()` finishes `shutdown()` before `serve_forever()` starts, `serve_forever()` still calls `self.host_checks.start()`, starts `_watch_serving`, `_monitor_disk`, and `_monitor_processing`, and calls `self.start_workers()` (which opens a DB connection in `recheck_configuration()` and logs `serving`) before checking `while not self._stop.is_set():`. `HostChecks.close()` prevents spawning the checker, and loops checking `_stop.is_set()` exit quickly, so this is wasted startup work and confusing log order (`serving` after `processing_window partial=True`).
- **Evidence:** Reasoned from source; not reproduced.
- **Smallest repair:** Return early in `serve_forever()` if `self._stop.is_set()` is already true (or check before `start_workers()`).

### F-R1-06 · Low (product, pre-existing) · `src/upms/daemon.py:2285-2299, 2783`
**`SIGINT` after `SIGTERM` exits `_run_instance` while `orderly_shutdown()` is still running.**
- **Concrete case:** `SIGTERM` starts `finish()` in a daemon thread to run `orderly_shutdown()` and then `self.shutdown()`. If `SIGINT` arrives before `orderly_shutdown()` finishes, `stop()` calls `server.shutdown()` directly, waking `accept()`. The main thread's `d.shutdown()` waits only for `stop()`'s `shutdown()`, not for `finish()`, so `_run_instance` returns and calls `inst.close()` while `orderly_shutdown()` is still active. This existed before the diff.
- **Evidence:** Reproduced with the standalone Python probe (`sigint_after_sigterm_exits_while_archive_running: True`).
- **Smallest repair:** Defer any change to an owner decision on whether `SIGINT` should abort or wait for `orderly_shutdown()`; no repair needed inside F-FS-01/F-FS-02.

### F-R1-07 · Low (tests) · `tests/test_increment16c8a_db.py:41, 718-721`
**Minor test coverage/portability gaps.**
- **Concrete case:** `SYS_TGKILL = 234` is hardcoded for Linux x86-64 (matching `trace_upmsd.c`, which is also x86-64 Linux). `test_a_stop_signal_given_to_another_thread_stops_upmsd_without_a_client` checks exit status `0` and socket removal, but does not check that stderr logged `processing_window ... partial=True` (though `HostEntryPoint` checks that for `SIGINT`).
- **Evidence:** Reasoned from source.
- **Smallest repair:** Assert `b"partial=True"` in the daemon's stderr in that test (and note x86-64 Linux in the skip condition or comment).

---

## Answers to Review Questions

### 1. Stop signals across threads and timing
- **Before the `accept()` loop starts:** `set_wakeup_fd(wake.fileno())` runs before `signal.signal(...)`, so no signal is missed in between. A signal before `serve_forever()` still stops the server, though `serve_forever()` unnecessarily runs `start_workers()` (F-R1-05).
- **Second signal:** A second `SIGTERM` is ignored because `_terminating` is already set. A second `SIGINT` calls `shutdown()`, waits on `self._shutdown`, sees `_stop.is_set()`, and returns safely (`shutdown(SHUT_RDWR)` ignores `OSError`, `unlink` ignores `FileNotFoundError`).
- **`SIGINT` after `SIGTERM`:** Immediately closes the listener and exits `_run_instance` without waiting for `orderly_shutdown()` (F-R1-06, pre-existing).
- **Exception in the stopping thread:** If `_processing_windows(partial=True)` raises (e.g., `BrokenPipeError`), `finally:` still closes the listener and unlinks the socket so `accept()` unblocks; the `stop` thread dies after printing a traceback, and the main thread's `d.shutdown()` sees `_stop.is_set()` and returns cleanly (reproduced in probe: `after_broken_pipe_listener_closed: True socket_exists: False stop_set: True windows_calls: 1`).
- **Main thread leaving before the stopping thread finishes:** On normal return from `serve_forever()`, `d.shutdown()` waits on `self._shutdown` until the stopping thread completes. On an exception from `serve_forever()`, `d.shutdown()` is skipped (F-R1-02).
- **Descriptor reuse after close:** `finally:` restores `signal.set_wakeup_fd(previous)` *before* `with wake:` closes `wake`, so subsequent signals do not write to a reused descriptor. (There is only CPython's inherent atomic-load-to-`write` window for a signal already mid-flight when `set_wakeup_fd` returns.)
- **Child processes:** On Python 3.10.12 (checked in probe), `socket.socketpair()` creates non-inheritable sockets (`inheritable: False False`), so `exec`ed children do not inherit `wake` or `wakened`.

### 2. Deadlock or skipped `shutdown()` under `self._shutdown`
I checked all five callers of `Daemon.shutdown()`:
1. `stop` thread (`_stop_signals`): holds no lock.
2. `finish` thread (`terminate()`): calls `shutdown()` in `finally:` after `orderly_shutdown()` has exited `self.busy` and `gateb_entry.admit`.
3. `_watch_serving()`: calls `shutdown()` after exiting `gateb_entry.admit`, holding no lock.
4. Restore path (`serve()` after `restore_prepare_live`): calls `shutdown()` in `finally:` after `dispatch()` has already returned (releasing `self._admission` and `gateb_entry.admit`).
5. Main thread (`_run_instance`): holds no lock.

Lock ordering inside `shutdown()` is `self._shutdown` → `host_checks.condition` → `self._window_lock`. Neither `HostChecks` nor `_processing_windows` calls `Daemon.shutdown()`. No deadlock cycle exists. `shutdown()` is only skipped if `serve_forever()` raises (F-R1-02).

### 3. Behavior changes vs. accepted contracts and existing tests
- **Exit status:** Unchanged (`d.exit_status`: `0` normally, `4` when `_watch_serving` sets `FENCED_EXIT` before calling `shutdown()`).
- **Socket removal and last processing window:** Stronger than before — guaranteed to finish before `_run_instance` returns normally, and socket removal runs in `finally:` even when `_processing_windows(partial=True)` raises.
- **Archive on `SIGTERM`:** Unchanged for `SIGTERM` alone (`finish()` calls `orderly_shutdown()` then `self.shutdown()`, and main waits for that `shutdown()`).
- **Post-exit handlers:** Previously left pointing at `d.terminate()` / `d.shutdown()`; now left as no-ops (F-R1-03).

### 4. Tracer safety (`refused`, `present`, and C11 `setjmp`/`longjmp`)
**Every `refused()` and `present()` call site in `tools/hostcheck/trace_upmsd.c`:**
- Line 89 (`peek`, `PTRACE_PEEKDATA`): Called from `spelling()`, `clone_flags()`, and `syscall_stop()` exit (reading `pipe`/`pipe2` result). If `ESRCH`, the task is dying before running the exec/clone or after `pipe` returned (`pipe_write` stays `-1`). No denied call is lost.
- Line 125 (`present`, `PTRACE_GETREGS`): Called only from `pipe_identity()` (line 134) and `executable()` (line 146).
  - `pipe_identity()` in `exec_stop()` (line 165): **F-R1-01** — `supervisors` was already incremented to `1`.
  - `pipe_identity()` in `allowed()` for `SYS_write`/`SYS_writev` (line 202): on a live task with a bad fd, `present()` succeeds, restores `errno`, returns `false`, and the syscall is denied and counted. On a dead task, `present()` jumps out; the task does not execute the write.
  - `pipe_identity()` in `syscall_stop()` exit (line 265): `pipe_write` stays `-1`.
  - `executable()` in `exec_stop()` (line 161): `daemon_execs` was already incremented (F-R1-01); lines 163 and 171 do not increment `supervisors` or `status_execs` before `executable()`.
- Line 159 (`exec_stop`, `PTRACE_GETREGS`): `exec_pending` is cleared at line 152 and the `item->role != DAEMON` guard runs at line 153 before line 159. Unconfined exec still fails immediately.
- Line 249 (`syscall_stop`, `PTRACE_GET_SYSCALL_INFO`): runs before reading `nr`/`args` or incrementing `calls[item->role]`. On `ESRCH`, nothing is recorded; as R1 notes, a task killed at syscall-entry-stop does not execute the syscall.
- Lines 254, 257 (`syscall_stop` exit, `PTRACE_GETREGS`/`SETREGS`): reached only when `item->denied` is already true, so `++denials` and `fprintf` already ran at entry.
- Lines 307, 310 (`syscall_stop` entry, `PTRACE_GETREGS`/`SETREGS`): for `!reject_clone3`, `item->denied = true`, `++denials`, and `fprintf` all run at lines 296–303 *before* line 307, so the denial is recorded even if `ESRCH` occurs.
- Line 321 (`clone_event`, `PTRACE_GETEVENTMSG`): **F-R1-04** — can park a forked child forever.

**C11 `setjmp`/`longjmp` check:**
- `if (!setjmp(ended))` (line 426) is an allowed controlling-expression form (C11 §7.13.1.1p4).
- `longjmp(ended, 1)` (line 59) passes a non-zero value while `main()`'s frame is active.
- No automatic variable in `main()` (`argc`, `argv`, `diagnostic`, `root`, `status`, `first`, `root_exit`, `id`, `item`) is modified between `setjmp` and `longjmp`, so C11 §7.13.2.1p3 is satisfied. All mutated counters and list heads are file-scope `static` or heap-allocated.
- No heap allocation or file handle is leaked on `longjmp` (`lookup()` in `clone_event()` runs only after `PTRACE_GETEVENTMSG`).
- Compiles cleanly with `cc -std=c11 -O2 -Wall -Wextra -Werror`.

### 5. Tests, R1 evidence, and F-SR-04
- `test_a_stop_signal_given_to_another_thread_stops_upmsd_without_a_client` genuinely triggers F-FS-01 using `tgkill` on a non-main thread for both `SIGINT` and `SIGTERM`, and checks exit status `0` and socket removal (see F-R1-07 for `partial=True`).
- `test_upmsd_waits_for_a_stop_that_another_thread_is_making` genuinely checks both `d.shutdown()` at the end of `_run_instance` and serialization under `self._shutdown`.
- `test_a_failed_last_log_line_does_not_keep_upmsd_serving` genuinely checks the `finally:` around closing the listener and unlinking the socket.
- `tests/review_mutants.py` updates the existing `c16cm4_fenced_exit_zero` anchor cleanly and adds two targeted mutants (`ffs01_no_wakeup_descriptor`, `ffs01_exit_before_the_stop_ends`).
- The R1 report's SHA-256 table matches all 6 reviewed files byte-for-byte.
- **F-SR-04 is described accurately in mechanism:** `gateb_entry.admit()` runs on every RPC in `Daemon.dispatch()` (and in background loops), calling `_Entry.ordinary()`, which runs `DescriptorSession.revalidate()`. Inside `_bind()` (`src/upms/gateb_entry.py:541-552`), `verify()` calls `_readiness()` → `host.observe_readiness()` for *every* role in `model.ROLES`, and `Document` reads, `_measure()`, `observed_inputs()`, `_inventory()`, and `SupervisorAdapter._snapshot()` revalidate repeatedly. I confirmed the call fan-out structurally; I did not re-run the profiler or test module to confirm the exact `366` count or `4.7 s` timing.

### 6. Simplest sufficient repair
Yes for both F-FS-01 and F-FS-02. Using `set_wakeup_fd` with a small reader thread avoids rewriting `accept()` around `poll`/`select`. Using `setjmp`/`longjmp` in `trace_upmsd.c` is concise and C11-clean once F-R1-01 and (optionally) F-R1-04 are fixed.

---

## Reviewed Files and SHA-256

```
3405903a8d2d79d5c01e9b0249b2d67aec9386c86f4c4eed3cc3da6a6308ac46  review-evidence/change.diff
ad638db82755be78626b2451f01e10dbabb889d9235359be5e90cc36cd5e4f46  src/upms/daemon.py
18fa1bd9fb57d6b9aea1ef9b2ec867107e156129d9b39d5eb7ec22126010bd5e  tools/hostcheck/trace_upmsd.c
030fde3d2eda2c8e9d61fabb785995927845405603992043a5b4b15381c001ca  tests/test_increment16b.py
2420de99f8df7d146edb32a5955d7ac6c8ffc237a5653852a06d7ec69944df7b  tests/test_increment16c8a_db.py
66f625faea8e50485925fc885b9b936af72967a2b5e068e3743f374e8e5f1e6f  tests/test_gateb_routing.py
1490a049c6cd901bc4d2137fe9544462a17ccc42dd01ac7c27ca46ad70f735b7  tests/review_mutants.py
6aacce34767922ebffbaab52e409bf174adc3f0fb92487c66b041d26619facdf  workplans/active/UPMS_Gate_B_Full_Suite_Record_5e0ee46_2026-12-21.md
cc1f3277353ce4896ccc707b07e3e088cb6a47ae39be1aa15de385d8711dc98e  workplans/active/UPMS_Stop_Signal_and_Tracer_Repair_Report_2026-12-21.md
7808f1dfbfd0f4cb60e1c2f367f372a1b8e1d97d2cb1929910e747669e7859be  workplans/active/UPMS_Stop_Signal_and_Tracer_Repair_Report_R1_2026-12-21.md
```

**Also read (for context, not hashed):** `src/upms/hostcheck.py`, `src/upms/archive_ops.py` (around `orderly_shutdown`), `src/upms/gateb_entry.py` (around `_bind`, `_observed`, `ordinary`, `reconcile_automatic`, `admit`), `src/upms/gateb_adapter.py` (around `_readiness`, `_snapshot`), `src/upms/gateb_b0d_lock.py` (around `observe_readiness`), `src/upms/gateb_nonce.py` (around `observed_inputs`), `tests/test_increment16c_db.py` (around `HostEntryPoint`).

**What I ran:**
- `sha256sum` on the 10 files above.
- `cc -std=c11 -O2 -Wall -Wextra -Werror tools/hostcheck/trace_upmsd.c` to a temporary binary, removed immediately (exit 0, no warnings).
- One standalone Python 3.10.12 probe extracting `_start_thread`, `_stop_signals`, `Daemon.shutdown`, and `_run_instance` via `ast` (because system Python lacks `psycopg`) to check `socketpair` inheritability, handler restoration, wakeup descriptor restoration, non-main-thread `SIGINT` delivery via `pthread_kill`, `BrokenPipeError` in `shutdown()`, `SIGINT` after `SIGTERM` with an active archive thread, and `serve_forever()` raising.
- Read-only `ls` and `grep` checks.

**What I did not examine or run:**
- No test modules, suites, mutants, or live PostgreSQL/daemon processes were run (per brief limits).
- No fault-injection probe was run against the compiled tracer binary; F-R1-01 and F-R1-04 were reasoned from source.
- The R1 report's referenced prior logs (`HostEntryPoint` repeats, Codex fault-injection runs, full-suite logs) are not present in this export and were not inspected.
- F-FS-03, F-FS-04, and the rest of the repository outside the paths above were not examined.
- `F-SR-04`'s exact call count (`366`) and runtime (`4.7 s`) were not re-measured.

---

## Closing Answers

- **Material findings (including from tools/agents):** I launched no agents. Material findings are F-R1-01 (Medium, tracer `++supervisors` before `pipe_identity`) and F-R1-02 (Low, `_run_instance` skips `d.shutdown()` on exception), plus lower-severity items F-R1-03 through F-R1-07.
- **Null envelope (realized results / gate evidence):** Yes, I reviewed realized results reported in the R1 report and full-suite record and ran two standalone probes (C11 compile check and AST-extracted Python probe). I examined the diff, the 6 changed files, the two repair reports, the full-suite record, and the directly related caller/lock code listed above. I did *not* run any test module, suite, mutant, tracer execution, live database, or profiler, and did *not* inspect external log files referenced in the suite record.
- **Variants evaluated:** No repository files were modified. I compiled `trace_upmsd.c` once. I ran the standalone Python probe twice (the first attempt failed with `AttributeError: __enter__` because `ast.get_source_segment` omitted the `@contextmanager` decorator; the second wrapped the function in `contextmanager(...)` and completed). No design variants were compared.
