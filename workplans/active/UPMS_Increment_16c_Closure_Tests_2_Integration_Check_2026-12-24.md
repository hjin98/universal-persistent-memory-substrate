# UPMS increment 16c: closure tests, part 2: integration check, and two product findings on large texts

- Date: 24 December 2026. Author: Claude (Opus 5.6), as integrator. Same model family as the author of the tests, so this is **not an independent review**, and no case is counted as closed.
- Subject: `UPMS_Increment_16c_Closure_Tests_2_Report_2026-12-24.md` and its six changed test files, on commit a9156c9. `src` and `tools` are unchanged.
- The report is kept as it was written. Where this record says more, this record is the later one.

## Tests, run with real Unix sockets

| Run | Result |
| --- | --- |
| `test_overview_replay_db` (T36, T46) | 2 passed, 57 s |
| `test_allocation_growth_db.FullGrowth` (W-18, full run) | passed, 130 s |
| `ShortGrowth` and `WholeAllocationIsReserve` | 2 passed, 58 s |
| `test_increment16c8a_db` | 33 passed, none skipped, 161 s |
| `test_increment16b` | 38 passed |
| `test_overview` | 48 passed |
| 18 `o1_` and 8 `o2_` mutants | each fails at an assertion of every test it names |

- The report's errors, skips and the unexplained x32 egress failure came from its sandbox. None appears here.
- The whole suite was not run.
- I read the reference and all new tests. The reference imports nothing of the product.
- Two `o2_` mutants (indexing, embedding admitted) fail with "no answer about E1" or "A", after 200 attempts, and not with a direct "was admitted". That is a weaker signal. The reviewer should judge it.

## F-CT2-01, confirmed: large texts stop exact indexing of a scope (product, high)

Real daemon, and `upms-worker --once` as a process of its own. The scope has no language processor, so that the files could be captured at all (see F-CT2-02). Text: random words, 10 MiB per file, one span each.

| Memory | Worker runs, in order |
| --- | --- |
| One 10 MiB file | exit 124, exit 124, then success after 106 s; up to 5.7 GB of memory |
| Two 10 MiB files | exit 124 in all four runs; up to 6.1 GB of memory |

- **Effect.** With two files, no E1 segment was ever published. A small note saved afterwards got none either: it shares the scope's next batch. Every retry takes the same batch again.
- **Cause.** `BATCH_SPANS = 256` bounds a batch by spans and not by bytes. A span is a run of one language, so a whole file can be one span. The analysis of one span, or the final encoding of the batch, is one step under one index lease, which is renewed only between steps. When the step outlives the lease, the watchdog ends the process. F-16C8A-01 was the same failure between spans; its repair does not reach inside a step.
- **Repair.** Bound a batch by bytes, and divide the analysis and the encoding of one large span so that no step outlives a lease. Keep the watchdog: it does what D4 asks.
- **Tests.** One maximum file, two maximum files, and a small note beside them, with a separate worker process and a limit on its memory.

## F-CT2-02, new: with the default configuration, texts of 64 KiB and more are refused as `disk_reserve` (product, high)

Fresh `upms init`, default scope configuration (language identifier bound), nearly empty directory, 4 GiB allocated, one client capturing and a second one sending `ping`. Text: English prose.

| Size | Outcome | Time | Slowest `ping` |
| --- | --- | --- | --- |
| 16 KiB | 3 of 3 committed | 1.3 s | 1.0 s |
| 32 KiB | 3 of 3 committed | 2.4 s | 2.1 s |
| 64 KiB | 0 of 3 committed: `disk_reserve` | 4.7 s | 2.2 s |
| 128 KiB | 0 of 2 | 9.5 s | 3.2 s |
| 512 KiB | 0 of 1 | 37 s | 2.7 s |

- **Contradicts** D4 §8.2 (inline text up to 1 MiB, a declared file up to 10 MiB) and §16 (`disk_reserve` means that space is short).
- **Mechanism, inferred from the code and the timing, not traced.** Language identification runs inside `upmsd` (`capture.py:661`). It keeps the interpreter busy, so the disk monitor's walk of the directory does not finish within the 3 s for which a sample is valid. The capture then asks for admission again (`capture.py:682`, `:703`), finds the sample too old, and is refused. After a refusal the next attempt can be refused at once, for the same reason.
- **Why no test saw it.** The test fixtures replace the monitor with a fixed sample.
- **Second effect.** While one text is identified, every other client waits for seconds.
- **Third effect: time.** Identification took about 72 s per MiB in a direct measurement, in proportion to size (4, 16 and 64 KiB: 0.32, 1.14, 4.61 s). A 10 MiB file would therefore need about 12 minutes inside one capture, even if it were admitted. This is an extrapolation.
- **Repair.** Take the identification out of the daemon's interpreter, for example into a process of its own. That should remove the refusal and the waiting; it must be shown by test. It does not shorten the identification.
- **Question for D4 §8.3.** Either a capture may take minutes, or a large text is committed first and tagged later. D4 already has the second form for contained scopes (`language_processing: deferred`). This needs an amendment, drafted and reviewed before the owner is asked.
- **Not a repair:** a longer validity of the disk sample. It would hide the refusal and weaken disk admission.

## Limits

- Measured on the development host, not the pilot host, with synthetic text. Prose sizes above 512 KiB were not captured with the identifier bound.
- **Runs and variants.** The first probe run was stopped: its configuration call was wrong, and one 256 KiB file had already been refused. The second used random words (16 KiB committed; 64 and 256 KiB refused, two tries each), at the lowest priority. The third, in the table of F-CT2-02, used prose at normal priority, one size after another. All attempts at 64 KiB or more, in all three runs, were refused.
- **Tensions.** Neither finding rests on D1 or D2. I searched the active workplans for earlier records of a large file or of the batch limit; the one related record is F-16C8A-01.
