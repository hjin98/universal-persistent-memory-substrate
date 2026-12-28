# P29 review · 25 December 2026

**NO-PASS, with two short repairs.** SSDP 7.2.1, D4. Reviewer: Claude (Opus 5.6). Author: Codex. The main work holds: the first key is watched, one clock reading serves a whole commit, each scope has its own deadline, the restore asks for itself, and the log cannot stop a replacement. F-RP29-01 and -02 must be repaired. I tried both repairs in a copy and they work.

## Findings

**F-RP29-01 · must repair · A short poll can still decide the barrier (F-B18-03, -07).** `release.py`, end of `wait_for_senders`: `barrier.began + deadline_seconds <= time.monotonic()`. The purge step polls with `deadline_seconds=0` (`purge.py`, `_live_step`). If the database gives no answer for about 1 s, the poll marks the barrier `timed_out`, although its own 2 s are not over. The marker then speaks for every later wait.
- Measured with the poll's connection failing for 1 s, and the first real wait begun 2.4 s after the commit:

| Right ended at | Poll undisturbed | Poll stalled |
| --- | --- | --- |
| 1.4 s | success, stored `clear` | success, stored `failed` (wrong) |
| 2.2 s, late | `barrier_deadline_failed`, stored `failed` | **success**, stored `failed` |

- For the user: a deletion can be confirmed without anybody hearing that its fence was late. Amendment 4 point 1 says that such a barrier fails. No content is released, because the fence itself still blocks. It needs a stalled poll and a first real wait that begins after the deadline, so it is rare.
- Repair: `barrier.began + BARRIER_DEADLINE_SECONDS` in that line. With it all four cases are right and `tests.test_release` passes. Add the stalled poll to `test_p29_a_short_poll_does_not_answer_an_open_barrier`.

**F-RP29-02 · must repair, older than P29 · A likely cause of the unexplained exit 125.** `worker.py`, `Custody._watch`: `Fenced` is an `Exception` that the inner handler does not name, so it reaches `except BaseException` and the process ends with 125, `revocation_thread_stopped`. `Fenced` comes in two ordinary cases:
- **The normal end of `--once`.** `_run` closes the guard while the custody thread still runs. If that thread asks once more before the process is gone, a good run ends with 125. `Guard._watch` knows `_closing`; `Custody._watch` does not. With the real `Guard` and `Custody` and a stand-in for the socket: 1 of 30 runs ended with 125 with no delay before the exit, 10 of 10 with 0.1 s. `strace` and load give such delays, and the failed case ran `--once` under `strace`.
- **A lost serving session.** The custody thread can win against `Guard._watch`: 1 of 40 runs ended with 125 instead of 4. The supervisor then starts a new process where it should stop.

This fits the failed run, but does not prove it: `--once` has no pipe to a parent, so `_end` drops its reason. Repair: `except Fenced: return` before `except BaseException`. The guard's own thread ends the process if the session is lost. With it: 43 of 43 runs ended with 0, and 40 of 40 with 4. Also let `_end` try one non-blocking line on stderr when `_note` is `None`.

**F-RP29-03 · limit · The first verdict can still be lost at a restart (F-B23-10, F-B26-08).** See the answers below. The report should name this window.

**F-RP29-04 · should repair · Two new guards have no test.** Each of these edits survived the tests I ran for it:
- `watch.limit(result["deadline"])` removed in `_lease` (`DropSignal`). The process test sets the request bound to 0.6 s and the reply's deadline to 0.2 s, but accepts any exit within 5 s. F-B18-01 asks for the real unwrap deadline. Assert the time, or set the request bound to 60 s in the phases after the reply.
- `_check()` removed from `hold` (`DropSignal` and `test_increment16c8a`). This is the expired deadline that the P11 review saw erased. Set a passed deadline on a watchdog whose thread is held, call `hold()`, and expect 124.

**F-RP29-05 · the report · Status per kind of work is no longer optional.** The report says that a per-lane contact status goes beyond the repair. Amendment 10 (§20, W-53, W-54) now requires, per kind of work, the age of the oldest due job, the time since a worker last asked for that kind, and the ends "in the last 300 s", with `null` at zero. `silent_seconds` is one number for both lanes, and any worker resets it. `worker_ends` keeps its last value when the lane stops asking. P29 need not build this, but it must be listed as owed, and the README sentence "The value can stay stale" describes a gap and not a rule.

**F-RP29-06 · limit, by reading only, older than P29 · Text in the reader's buffer.** `forget` runs after a key reply and at the end of a stage, not after `index_fields`. The end of the last E2 page can stay in the buffer after its unit lease is dropped, while the body is sealed under the index lease alone. That can pass the 60 s of R-14. I-97 now says that the watch covers the reader buffer; that is true for keys. Repair: `forget` at the end of `_fields`.

**F-RP29-07 · wish · Code that can go.** `decision.proof = None`, the unfrozen `_Decision` and its `None` type. The row lock on state `loading` already refuses a second use, and `SurvivingLogAnswer` passes without the line.

## The four points I was asked to judge

- **F-B13-05, children and the serving generation: no owner's text is needed.** Amendment 8 §5.4 binds each process to the session that it opened itself, and a replacement is a new process with a new admission: it checks its instance, the registry and the upgrade mark, and a refusal (3) ends the supervisor. Amendment 9 A15 says that repeated ends never stop the starts. The child runs the parent's old code, so a changed schema is refused. I found no release of a key or text on this way. What remains is F-RP29-02, where a lost session is reported as a lease end. A binding for the supervisor's whole life would be a new rule, and I do not recommend it.
- **Exit 125:** F-RP29-02.
- **The verdict up to 50 ms after the cutoff: acceptable.** The extra time is only for writing. A fence seen clear after the deadline counts only if its end is known to be in time. The caller's answer came at most 2.038 s after the commit in 25 runs at a load of about 17 (median 2.010 s). A thread that goes on after the caller has its answer can still store `clear` for an end that was in time. That record is true and differs from what the caller heard.
- **F-B23-10 and F-B26-08: repaired for the usual case, not closed.** The verdict is now stored before the reply when a database step is quick. The named test passed 6 of 6, and the verdict was there at the reply in 25 of 25. With 80 ms added to each connection it was missing in 12 of 12. After a simulated restart 4 of 12 callers heard the failure a second time; the other 8 were saved by the old thread, which a real restart would end. The cause: `settle_exited` opens a connection in the same round, runs over the cutoff, and `_wait` returns without writing. The error is on the safe side, and one more retry succeeds. To narrow it, write the verdict on the open connection as soon as the time is over, before any further `settle_exited`. Until then the test can fail on a correct product on a slow host.

## The four questions

1. **Causes.** F-B18-01, -02, -04 and -05 are repaired at the cause. F-B18-03 and -07 are repaired except for F-RP29-01 and -03. Ends are not stored across a restart; the README says so, and the result is one false failure. F-B18-06 is documented, not built (F-RP29-05). F-B13-05: above.
2. **What held before.** I found no weaker right, deletion or restore. The caller supplies no answer any more, and the question is bound to file, head, tenant and restore. A daemon that needs more than 60 s for a key now costs the worker its process (124); the work goes on under A15. The changed lease expectation in `test_serving_exclusion_db` follows the merged inventory. The added wait in `test_release` is right: the poll no longer decides.
3. **Tests.** They fail for the named reason, except as in F-RP29-04. Sensitive to load: the restart test (above).
4. **Size.** Reasonable. Only F-RP29-07 can go.

## What I ran, and what I did not check

- Synthetic fixtures only, over TCP, at nice 19, two test processes. All logs and probes are in the tree's `scratch`.
- **Variants: 6.** The delivered tree, four single edits of it, and one copy with both repairs. The edits were chosen by reading, for guards without a visible test. Survived: the two of F-RP29-04 and the line of F-RP29-07. Caught: the ignored `timed_out` marker.
- One probe of the whole `--once` process was skipped: this sandbox allows no Unix sockets. So F-RP29-02 is shown on the real classes and not on the full command.
- Not checked: the author's 13 mutants and long module runs, the physical restore, the replica, a real restart of the process in the slow case, a power cut, the hashes of the ratified texts, and the full suite.
- SERIOUS CHALLENGE to a text: none. I relied on no D1 or D2 authority and searched no tensions there.

## Binding, SHA-256

- `P29.diff` · `21be5d6e78ce14e59246b1ab7743846e76c891f41a7cd4dc3268084f10427970`
- `UPMS_Increment_16c_Boost_P29_Report_2026-12-25.md` · `247f63c06645987e3baefeffb32e6d3aaaf1a53f69dfe1e5954927ca1d82ec8c`

Files as they stand in the reviewed tree. Those marked * differ from the report's table, because the merged copy carries other pieces. The diff's product hunks are all in the tree.

- `src/upms/client.py` · `706896cbe2107d650030b0f0cfb25df4516117b39bd62b27cb68461eec3e8354`
- `src/upms/committer.py` · `09205aec736fd9601a585e1393e325d3141bcc45c34b5478964cf7c96cd246ed`
- `src/upms/physical_restore.py` · `4b820d40f7f922a335b629348a9870255cd8e3cce3b32f1f6a9d19099321775e`
- `src/upms/README.md` · `7352f39a6e7a87f4d7345ad9aeec8d19e141457e9bf776e8db0026bc1df93331` *
- `src/upms/release.py` · `0c1e549b4f43e1a7cecbbf9da15f6292f9df93d3e49fee0fbe47d58924ccbf02`
- `src/upms/restore_command.py` · `b64aaf521080525e15f6e38403658d814d58e30c9b28d9bf5ecede189d350b21`
- `src/upms/restore.py` · `0958deef8d3f66f879284aa4119e638f0fce9170738209137df802a5a3a91f79`
- `src/upms/worker.py` · `25a64bc6de26ed87486de33ae151a375ce1802ad082524b476da6b54ef937c84` *
- `tests/review_mutants.py` · `8d889eb7b3998b2c212b669498c3472e8c5289d6db7f9542a3a893e104e6b723` *
- `tests/test_credentials.py` · `898f05037f2ba755a0d38c61ad5dc7537cbf1fd7fca8d0721d29af2342f5d71f`
- `tests/test_increment16c6c_db.py` · `20c575e9f20c3d7cb4135e28e4c6c63aec25aa5d936b1edc334d4282255ada38`
- `tests/test_increment16c8a.py` · `12ac016fc0b922f064f8b318e480bb3f00d27b5b313ac7e5534cf3858fe88983` *
- `tests/test_increment16c8e_db.py` · `79fbbdc6cc02776cffddc5c9ef3830bac7222b24d86d1d4ee73047eefba78a50`
- `tests/test_release.py` · `661c45aed74032ca9721cd10320e14a4c73a7db35ceed9bce19fc9639dc880e2`
- `tests/test_restore.py` · `28a29a1d876917f6c7462a116251f1ef8f5fa6433e8edff8c0dc5941f4ca5f00`
- `tests/test_serving_exclusion_db.py` · `5187a4366dbeef30cd906f7047e16534bc815abb2bb7674ae4346a04fa9b2063` *
- `tests/test_upgrade_serving.py` · `e9f4bb600838533ee2389a3b835038bbf6919c673ff799c1778c111a2ca7ad09` *
- `tests/test_worker_leases_db.py` · `30cec6d698dfe70d320909cdbc223bf9c2617c6d06f09f4063885089d58307a6` *
