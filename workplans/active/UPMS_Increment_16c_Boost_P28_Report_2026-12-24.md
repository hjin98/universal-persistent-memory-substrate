# P28 report: repairs after the merged review of P25 · 25 December 2026

SSDP 7.2.1, D4 implementation. Author: Claude. This is not a review and accepts nothing. The subject is `UPMS_Increment_16c_Boost_P25_Sol_Review_2026-12-25.md`, F-B17-01 to -05. The base is F36 with 29 merged pieces.

## What was wrong, and what changed

**F-B17-01, a key that waits.** `upmsd` unwrapped the key and then read the file. A stalled disk kept the key in memory for as long as it stalled. The same order stood in four places: the deferred language step, `IndexJobs.read` (search and index), `e2._canonical_match`, and `reads._text` (reading, history, overview, checkpoints, redaction).

- `lexical.payload` now also takes a function for the lease and calls it after the read. The first three places use it. `reads._text` has the same new order.
- In the deferred step the check that the note is unchanged moved with the key. It now also comes after the read.
- The write to the identifier's process is nonblocking and ends at the step's deadline.
- The short form was enough. The step's process gets its deadline before the key is unwrapped, so its copy ends within the 60 s of D4 §9.6. No supervised attempt was built.
- The callback `texts` stays. It is needed because the process must be ready before the text is opened. The rule that only its frame may hold the key is gone: the key now lives only inside `lexical.payload`.

**F-B17-02, barriers first.** By the coordinator's later decision the 60 s exception is removed, not moved. A capture gives way to waiting barriers every time. D4 §16 has no exception. One README sentence states the limit: a very long save beside steady removals has no promised end.

- The last batches still run without a stop. This is bounded: after the last look for a barrier at most 3,072 span rows follow, then the rest of the transaction. A capture of at most 1,024 spans never looks. Time: three saves of 3,072 spans took 0.43 to 0.51 s from their only look to the answer, and one of 1,024 spans 0.34 s in all (language identification left out, load about 15, wall time, one run). These are samples, not a bound.
- `committer.py` has one small edit: `wait_for_barriers` lost its time argument. No lock class changed.

**F-B17-03, turns between notes.** After a failed step the whole note waits. If the text was open, its first span waits longer each time and the later ones wait the shortest time (at least 30 s, or four times the length of the step). So a span that always fails does not hold up the rest of its note either.

**F-B17-04 and the rest of -03.** Two places in `src/upms/README.md`. I-49 no longer says that no earlier instance exists. It says that older receipts are not supported and need a fresh installation. I-188 now says that not every note is promised to finish, that a refused key counts as waiting, and that the status shows no cause.

**F-B17-05.** The lock test waits until all five are in the queue instead of sleeping. The overlap test requires all five replies. It accepts a missed deadline only when the test itself needed 2 s or more. The unused reply times are gone. A test with several spans and two notes is new. The test of the endless barrier went with the exception it tested.

## The text in the identifier's process between a barrier and the publication check

I found no ratified sentence that forbids it, and changed nothing.

- Amendment 4 of §13.2 requires "discarding those leases and their dependent plaintext" of **workers** with registered leases. The identifier gets no key and no lease.
- §13.2 makes a barrier wait for release rights. The identifier releases nothing, and publication is refused after the barrier.
- §9.6 and reading R-14 bound a decrypted copy at 60 s. The process ends before that.
- Nearest text: core §14.2, "Plaintext and key caches | ≤ 60 s TTL plus barrier invalidation before any new release". I read this as caches that later releases draw on. A stricter reader could include this copy. That is a question for the owner of the text.

## Other places where `upmsd` holds a key and waits (listed, not changed)

1. `index.py`, `confirm`: the scope's **index** key stays in a local lease while the callback reads the text of a span.
2. `overview.py`, recent events: the **hub** key leases of one answer stay in a dictionary while `reads._text` reads files. P27 works there.
3. `capture.py` (`stage`) and `lifecycle.py` (`stage`, `_publish`): a **new** data key is held while the sealed bytes are written to disk.
4. The shared key cache holds keys for up to 60 s by design (§15). `reads._text` takes its key from there.

In 1 to 3 a stalled disk can keep a key in memory beyond 60 s. Each needs a change of its own. F-B17-01 is closed for payload keys on the reading side only.

## Weak points

- Removing the exception means that a long capture can wait without end. No test shows the endless case. In the test with a stream of barriers, the save finished 1.4 s after the first one, on its second attempt.
- When both the key and the file are missing, the answer now names the file (`object`, `payload_integrity`) and not the key.
- A stalled read still blocks the lane of the deferred step. It holds neither key nor text then, but no other deferred note runs.
- After a failure all waiting spans of a note are updated in one transaction. For a note with very many spans that takes longer than before. Not measured.
- Notes that keep failing still take part of the lane. Each waits at least four times as long as its step took.

## Checks

TCP on 127.0.0.1, nice 19, at most two test processes, load 14 to 21. Logs are in the piece's log folder.

| Run | Result |
| --- | --- |
| `test_large_capture_db.LargeDeferred`, `test_increment16c6b_db` | 35, OK |
| `test_large_capture_db.BarrierArrival` | 6, OK, after the exception was removed; slowest acknowledgement 1.2 s |
| `test_capture`, `test_session_capture`, `test_language_worker` | 92, OK (1 skipped), after the exception was removed |
| `test_index_e2`, `test_capture`, `test_lifecycle` | 74, OK (2 skipped) |
| `test_archive_ops`, `test_session_capture`, `test_index` | 120, OK (2 skipped) |
| `test_worker_leases_db`, `test_increment16c8a_db`, `test_increment16c8b_db`, only names with `test_p25`, `key`, `lease` or `payload` | 67, OK (1 skipped) |
| `test_worker_leases_db`, `test_p25` again after the last test edit | 3, OK |
| `test_increment16c_db`, `test_increment11a_db`, `test_overview` | 165, **1 error** (1 skipped) |

**The error is older than this piece.** `test_increment16c_db.Restart.test_X27_rebuild_resumes_each_exact_tier_after_worker_loss_and_restart` ends with `fenced`. It fails the same way with the eight product files as they were before P28 (`restart_before.log`). The test calls `acquire` on an instance that it has closed, and `Instance.require_serving` refuses that. I left the test and that code alone. It belongs to whoever merged the serving check.

Rows 1, 4, 5 and 6 ran before that last small change in `capture.py` and `committer.py`. The row with the error started at about the time of the change. Tests that need Unix sockets were not run (`test_large_capture_db.Processes`).

**Mutants.** `p28_` has five: the key before the file (shared function, `reads`), a write without a limit, only the first span steps back, all spans wait alike. Removed: `p25_capture_gives_way_for_ever` (its rule is gone) and `p17_failure_stops_the_whole_step` (it described what is now decided; `p28_all_spans_wait_alike` guards the part that still matters). `p20_text_inside_the_snapshot` and `p25_text_kept_until_the_answer` have new anchors.

All five fail at their intended assertion. So do seven older ones whose code or test changed: `p20_text_inside_the_snapshot`, `p20_wait_does_not_grow`, `p25_text_kept_until_the_answer`, `p25_text_opened_before_the_process`, `p25_outage_stops_a_note`, `p25_wait_without_a_cap`, `p25_waiting_operation_starves`. The last one first failed with an attribute error in my new wait; I corrected the test, and it now fails at the assertion. The anchor check finds 2,758 definitions and none invalid. The mutants in `tests/mutants_increment16c6b.py` keep their anchors by reading; I did not run them.

**Changed expectations in older tests.** `test_p17_a_step_is_bounded...` and `test_p15_progress_survives...` expected later spans to be due at once after a failure. Point 3 of the task decides otherwise. `test_p20_nothing_of_a_note...` now looks at the moment of decryption, because the key no longer exists outside `lexical.payload`.

## Questions of the hand-back

- **Findings.** The list of other places above, items 1 to 3. No Serious Challenge. No agents were launched.
- **Realized results.** Software tests and one small timing only; no scientific results and no gate evidence. Examined: the paths above and the modules under Checks. Not examined: the full suite, Unix sockets, the full 10 MiB size, a real stalled disk, production.
- **Variants.** Two for F-B17-02: the start of the 60 s moved (built and tested first), then the exception removed (delivered, by decision and not by result). One for each other repair. The SQL of F-B17-03 was reordered once so that existing mutants still fit. Tests were corrected after first runs, as listed.
- **Accepted authority.** No consequential D1 or D2 judgment. For the copy in the identifier's process I searched D4 §§9.6, 13.2, 15 and R-14, Amendment 4 and core §14.2. I did not search the D1/D2 objection records.

## Changed files, SHA-256

```text
1ce8c4c7d7d1edf63cf7fc9dc30fe90a69c89ebbdc1c74334258d5d6b191518e  src/upms/capture.py
2cae9c858ed7c7287fae2cd4ac0945b1a142205e75363780e065465ffb1c2f6e  src/upms/committer.py
b020cf8dd77b31db2d24b195fde7ec76317a36157e53dd67400604a03291e9bb  src/upms/deferred_language.py
a02cac72f89f4c43bb2132a3423a2a8ef13cc6bd41a0986bc9199813ded28157  src/upms/e2.py
8c121c5dae1c279b894f50af9cf4247f3a5c47a75e2edae8f953802c817e9a57  src/upms/index_jobs.py
87fad3211a1c3864d4810ab5333bf6db320fed7321b2d14d0d54f981009e1d2c  src/upms/language_worker.py
02ab13d254649b7133dd1ebb9b7e6d8540f71fb351c8240ed424759bd2cf5562  src/upms/lexical.py
7993c68f2ed42f45cdd6913b1c62ae4d8c219651b17ee15d833f33e97e2c6e0f  src/upms/reads.py
1e8e530041e8afe3c567251941e7d4203c7c133e893215fbf088fe189152ece6  src/upms/README.md
137674b8932a1c4c723ecdf941531feafb6a3f5ad5460543504d695fae24ed53  tests/README.md
5f73eb1d21cb0bb47c0dc5cf7db9e01eac2ef4fb7ebf59114e8a7e60639e6aab  tests/review_mutants.py
c1eddb75cae09eaaf038383b81d81bc6f057e88b7e7ed8d23d14c1efe1430735  tests/test_language_worker.py
0cb56243e997322c8119fa68c596d8ec34436ab5f3e060080b837ab598b3ca9e  tests/test_large_capture_db.py
ea186e17beba180e3490573ebbccf6fc7983d3ccb7c9e014622728f558b32bbc  tests/test_worker_leases_db.py
```
