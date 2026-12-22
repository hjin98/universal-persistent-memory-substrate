# UPMS Gate B · Full test suite at `5e0ee46` · Record and findings

21 December 2026 · SSDP 7.2.1 · Run and recorded by Claude (Opus 5.6). Evidence only; it binds and accepts nothing.

## 1. Subject and result

An export of commit `5e0ee464eeec0402f55bfba0d09a7b0ab58bcd66` (round A0 of R13, layout round L1 with R1 and R2, and the sparse status rule R3). PostgreSQL ran outside the sandbox on Unix sockets, with the relocatable build for the B-3 cases.

| Run | Result |
|---|---|
| Full suite, 228 parts, 2,708 tests, 1 skipped | 224 parts passed, 4 failed. Zero real-host probes. |
| Rerun of three failed parts on the same export | All passed. At least 27 GB of disk was free. |
| Fourth part (`HostEntryPoint`), 20 repeats | 16 passed, 4 failed (§2, F-FS-01). |
| The same part before layout round L1 (`1c382bd`), 20 repeats | 11 passed, 9 failed. |

The failed parts:

| Part | Cause |
|---|---|
| `test_increment16c6a_db` (22 errors), `test_increment16c6b_db.Correction` (6 errors) | Every error is `disk_reserve`, the product's own refusal to write on a nearly full disk. Free space was not logged during the failure. It was about 14 GB shortly after. |
| `test_increment16c8d` (tokenizer memory check) | **Not explained** (F-FS-03). |
| `test_increment16c_db.HostEntryPoint` | A race in the test's tracer (F-FS-02). The repeats failed in another way, from F-FS-01. |

## 2. Findings

None of these comes from the subject. Lines refer to `5e0ee46`.

**F-FS-01 · Medium · A stop signal can go unnoticed until the next client connects.** `src/upms/daemon.py` 2046–2062 and 2744–2755. Python runs a signal handler only in the main thread, and that thread waits in `accept()`. If another thread receives the signal, nothing wakes the main thread. The service goes on serving.
- *Executed.* With the signal sent straight to another thread and no tracer, the service did not stop in 12 s. It stopped cleanly after one client connection (3 of 3). Under the tracer the same happened in 4 of 25 runs with an ordinary signal, again ended by one connection (4 of 4). In an earlier set of 25 traced runs, 3 hung with the main thread in `accept()` and no signal pending.
- *How likely without a tracer.* 25 of 25 ordinary stops took under 0.1 s. The kernel normally gives the signal to the main thread. So this should be rare, and a service manager would end the process by force after its timeout.
- *Repair.* Let the signal wake the accept loop itself, for example with a wake-up descriptor. It needs a test that sends the signal to another thread. Planned with layout round L2, which changes the same file.

**F-FS-02 · Low, test tool · The tracer stops when a watched thread ends at the wrong moment.** `tools/hostcheck/trace_upmsd.c` 224. A thread killed between `waitpid` and the next request gives `ESRCH`. Line 289 tolerates that and line 224 does not. Seen once in the suite and once in 25 traced probe runs. *Repair:* treat `ESRCH` as an ended thread at every request. Until then this test can fail without a product defect.

**F-FS-03 · Open · One leftover copy in the tokenizer memory check.** `tests/test_increment16c8d.py` 333, call `count`: one standalone copy of a request word was found where none is allowed. It did not come back in 551 repeats of that call in fresh processes without the second tokenizer that the test also loads, in 12 repeats of the test, or in the rerun. The subject changed `embedding.py` only by importing one constant from another module. The cause is unknown, and a product residue is not excluded.

**F-FS-04 · Low, test · The memory scan fails if a region is unmapped while it reads.** Seen once in those 12 repeats. The scan refuses an incomplete reading, as designed.

## 3. Variants and limits

The probes were written after the failures were seen. Two probe versions and one correction (the choice of the thread) are behind F-FS-01; the uncorrected version never reached its signal. The machine was under load from other work throughout. The suite does not cover a real device, an installed host or the later round A1.

## 4. Logs

| Log | SHA-256 |
|---|---|
| Suite, stream 0 | `877410fe840a865d6b8ed42655b0739c694594b80a7e698f2145c3aa03f0de87` |
| Suite, stream 1 | `8d5d1ce54f3f97133a208fd2ef7283bd7ab3524bc2a9ff5fba6178b96c7ae481` |
| Rerun | `2ccf3f6ae919555f6b30ece94bd10d4e2c6450c0614c1ea297d198a5aeeaca7f` |
| `HostEntryPoint` repeats | `7c187ab4ba8da3217dd5377e523a29528ad7002c631b95d105e5db2ca5b56c53` |
| Stop probe, no tracer | `831356dad05dff26060a3fceec309497c3d1358d863445b177f43a173c5d87f9` |
| Stop probe, tracer | `faf079299b56d91672cb4c90e526e8495928112906c01a64be4d4b1c46e54680` |
| Stop probe with one connection, tracer | `52c6dfd283819e32a81ca35762d1afed915c1f24764ba21db1415159d1e0abc0` |
| Stop probe, signal to another thread | `65166c3acef1ead3a9e0162a8c5e761cb1972df1df82038c0eadcdf57786dec6` |
