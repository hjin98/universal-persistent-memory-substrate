# UPMS increment 16c, piece P1: language identification leaves the daemon (F-CT2-02)

- Date: 24 December 2026, second part (long sentences, many spans, turns) 25 December. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Method: SSDP 7.2.1. No task or workplan assigns another version. Base: export of commit d0a90b4.
- Governing texts: D4 0.85 §§8.2, 8.3, 9.6, 14.6, 15, 16 and 18, and evidence 1.89, with Amendments 1 to 6.
- No contract, migration or schema changed.

## Result in short

- **Repaired.** With the identifier bound and the product's own disk monitor, prose and JSON of 64 KiB, 1 MiB and 10 MiB commit. A second client is answered within 1 s, and the disk status stays measured.
- **F-P1-01 is repaired:** a very long sentence is divided, so the time grows with the length and not with its square. Sentences of up to 2000 characters keep exactly their old result.
- **F-P1-02 is reduced:** 182,909 span rows are written in 27 s instead of 74 s. That is still the time for which the commit lock is held.
- **At most two large texts are identified at a time.** Small notes never wait.
- **Which tests ran where.** The database tests here call the daemon's connection handlers inside the test process, with a real PostgreSQL. "Client" below means such a handler. The coordinator ran the two socket tests (`test_large_capture_db.Processes`) outside the sandbox on the first part of this work: they passed at 1 MiB and at 10 MiB, with prose. **They have not run on the second part**, which also sends JSON.

## What was wrong

`lang.tag` ran inside `upmsd`. It makes native calls that hold the interpreter lock. The disk monitor could not finish its walk within the 3 s for which a sample is valid, so the capture was refused as `disk_reserve`. Other clients waited too.

## What changed

- **A process for each text** (`language_worker.py`). `lang.tag` starts it, writes the text to its standard input, and reads the spans from its standard output. It exits after one answer, so nothing of the text is kept. The order in `capture.py` is unchanged: manifest and processing record first, then the input.
- **Batches** (`lang.py`). The steps of the old rule now take many sentences at once and use half the processors. The rule is the same, except for the next point.
- **Long sentences** (`lang.py`, reading I-12). The lead decided that this reading may change without an amendment, because D4 §8.3 calls the detector an initial default. A sentence of more than 2000 characters also ends at the last line end within that length. If there is none, it ends at the last white space within it. A longer run without white space is never divided. Only the detector sees such a run in pieces of 2000 characters, because its own time grows with the square of a word's length.
- **Span rows** (`committer.Txn.insert_all`). One `COPY` in the same transaction replaces one `INSERT` for each span. The rows are the same.
- **Turns** (`language_worker.py`). At most two texts above 64 KiB are identified at a time.
- **Span lookup** (`capture.spans_for`). It searched all spans for every span. With 183,000 spans that would have held the lock again. It now uses a binary search.
- **The deferred path** (`deferred_language.py`), three small changes:
  - It stops once two different tags are known, because such a span stays `und` whatever follows. Without this, 10 MiB would outlive the key.
  - The process gets only the time that is left of the key's 60 s lease (D4 §9.6).
  - A lost identifier now counts as a failed attempt. The next one waits 30 s, or four times as long as the failure took. Before, the error would have left the span due at once.
- **Reused:** `process.disable_dumps`, the way `backup_worker` starts its child, and the parent signal of `upgrade.py`.

## What happens when something goes wrong

| Case | Behaviour |
| --- | --- |
| The process dies, cannot start, or gets no memory | The capture is refused: `processing_deferred`, reason `language_identifier_failed`. No event or payload is stored. The manifest and an `uncertain` attempt remain, as before after a crash of the tagger. A retry with the same request can commit |
| It hangs | It is killed after 60 s plus 60 s per MiB. Same code, reason `language_identifier_timeout` |
| It wants too much memory | Its own limit is 4 GiB (`RLIMIT_DATA`) |
| Two large texts are being identified | A third waits for up to 10 minutes, then it is refused: `processing_deferred`, reason `worker_saturated`. Its own time starts with its turn. In the deferred path the wait counts against the key's 60 s |
| `upmsd` ends | The kernel kills the process |
| The client leaves | The capture goes on and commits, as before. The retry finds it (socket test) |
| Deferred detection fails | A `failed` record, and a later attempt |

**Care for the text.** Crash dumps are off and the process is not dumpable before it reads the first byte. The text is in no argument, environment variable or file. Its error output is discarded. It gets only `PYTHONPATH` and a thread count from `upmsd`'s environment.

## Is the output the same?

Yes, in everything I compared, for texts whose sentences have at most 2000 characters. The reference is the old serial code.

| Comparison | Texts | Different |
| --- | --- | --- |
| Seeded short texts, random batch sizes, against the old module | 4,031 | 0 |
| The same set again after the second part, with 64 KiB of prose, 200 KB of mixed languages and 400 KB of this project's records, against the first part | 4,065 | 0 |
| In the suite: 526 texts, three batch sizes each | 1,578 runs | 0 |
| Prose of 64 KiB, 1 MiB and 10 MiB; mixed languages of 1 MiB (hash of all spans) | 4 | 0 |

For longer sentences, `reference_language.py` states the new rule character by character, and 19 long texts agree with it.

The short texts have 13 language forms in 9 scripts, switches inside a sentence, clauses, marks alone, combining marks, emoji and empty text.

## Measurements

Development host, 32 logical processors, shared with other pieces at a load of 40 to 50. Synthetic text, 16 identifier threads for this table. The 64 KiB and 1 MiB mixed rows are old and new in the same minute (64 KiB three times each). The longer prose ran between 20:20 and 21:05, old and new partly at the same time.

| Text | Old, wall | New, wall | Old, processor | New, processor |
| --- | --- | --- | --- | --- |
| 64 KiB prose | 6.3 s | 0.6 s | 6.3 s | 8.5 s |
| 1 MiB prose | 134 s | 10 to 21 s | 133 s | 143 to 146 s |
| 10 MiB prose | 1,327 s | 99 to 129 s | 1,324 s | 1,434 to 1,453 s |
| 1 MiB mixed | 32 s | 2.8 s | 32 s | 45 s |

- **Whole captures** (request to commit), 8 identifier threads, load about 30:

| Text | Committed after | Longest wait between two answers to `ping` |
| --- | --- | --- |
| 64 KiB prose, JSON | 1.5 s, 2.0 s | 0.07 s, 0.07 s |
| 1 MiB prose, JSON | 15 s, 20 s | 0.10 s, 0.14 s |
| 10 MiB prose, JSON | 141 s, 197 s | 0.48 s, 0.74 s |

An earlier run of 10 MiB JSON, at a load of 60 to 75 with my own other runs beside it, committed, but its longest wait was 1.15 s and the test failed at its bound of 1 s. I kept the bound.

- **A note of 1 KiB, request to commit.** 40 notes per run, old and new in turn, load 27:

| Run | Old | New | Identification, old | Identification, new |
| --- | --- | --- | --- | --- |
| 1 | 427 ms | 467 ms | 109 ms | 115 ms |
| 2 | 512 ms | 470 ms | 105 ms | 125 ms |

  These are medians. The start of the process costs about 70 ms, and the batches win most of it back. So the difference is 6 to 20 ms, less than the scatter between runs. The first part of this report said 0.1 s, which was wrong. (Under the test suite's own start-up hook the process takes 0.2 s longer. The runs above leave that hook out for this process.)
- **If that ever matters:** `upmsd` could keep one process started, with its modules loaded and no text, and start the next one when it is used. That saves about 70 ms. It adds a process that must be watched and replaced. I do not recommend it now.
- **A machine with few processors is slower.** The process uses half of them. By calculation, with two threads (four processors) 10 MiB of prose needs about 12 minutes and would exceed its limit of 11. The pilot host was not measured.

## Findings

**F-P1-01 (product, high, repaired): a long sentence took time that grew with the square of its length.** The rule (reading I-12) examines a whole sentence at every comma, semicolon and colon followed by white space. A JSON file without a full stop is one sentence. Before the repair:

| JSON-like text | Wall, 16 threads | Processor |
| --- | --- | --- |
| 16 KiB | 2.3 s | 22 s |
| 32 KiB | 6.6 s | 78 s |
| 64 KiB | 23 s | 287 s |
| 96 KiB | 54 s | 628 s |

After it, 1 MiB needs 10 to 19 times the processor time of 64 KiB, where 16 is linear. From 256 KiB to 1 MiB it is 3.4 to 4.6 times, where 4 is linear. The last row had 8 threads, and so had the one word; the others had 16.

| 1 MiB of | Processor | Spans |
| --- | --- | --- |
| JSON by lines; on one line; without spaces between members | 274 s; 288 s; 83 s | 11; 15; 17 |
| JSON of numbers | 515 s | 63 |
| Table; CSV; CSV with a space after each comma | 65 s; 69 s; 558 s | 43; 5; 53 |
| Log; minified source code | 203 s; 79 s | 39; 1 |
| Words without punctuation; one word | 104 s; 1 s | 17; 1 |
| Python source (standard library); JSON made of this project's records | 96 s; 151 s | 5,569; 3,387 |

- **Spans before and after.** At 32 KiB, where the old rule could still run, the synthetic kinds had 1 span before and 1 to 3 after (length 1000). At 64 KiB, Python source, this project's records and JSON made of them have the same number before and after (358, 498, 383). Those many spans come from the old rule: it ends a sentence at every full stop. In every synthetic kind but the one word at least 99 % of the bytes stay `en`. The rest are pieces that fall below 0.8.
- **Why 2000.** I tried four lengths on 13 kinds of 256 KiB.

| Length | Example: JSON by lines | Example: CSV with spaces | JSON of numbers |
| --- | --- | --- | --- |
| 500 | 43 s, 11 spans | 127 s, 56 spans | 103 s, 67 spans |
| 1000 | 52 s, 5 spans | 115 s, 28 spans | 99 s, 35 spans |
| **2000** | 68 s, 5 spans | 134 s, 17 spans | 108 s, 9 spans |
| 4000 | 85 s, 1 span | 154 s, 9 spans | 148 s, 5 spans |

  2000 leaves more real sentences untouched than 1000 and gives fewer spans, for about 15 % more processor time in all (35 % at most in one kind).
- **What changes for the user:** a long text without sentence ends that was one span can now have some short `und` spans in it. In the deferred path a span with two tags stays `und`, so such a text can stay `und` there. Before, it was refused.
- The manifest still names the rule `I-12`, as after earlier changes of that reading. So a stored record does not show which form of the rule was used.

**F-P1-02 (product, medium, reduced): a file with very many spans holds the commit for a long time.** I profiled 10 MiB of mixed languages, 182,909 spans, old and new code.

| Part | Before | After |
| --- | --- | --- |
| Identification, without the lock | 33 s | 44 s (the host was busier) |
| The commit, all of it under the lock | 75.0 s | 27.6 s |
| of that, the span rows | 74.0 s | 27.3 s |
| Publishing the object, under the lock again | 0.4 s | 0.9 s |

- **What holds the lock.** `Committer._commit_lock` is held from the start of the transaction to its end, and the tenant's row in PostgreSQL with it. Every other write waits that long. Reads and `ping` do not.
- **Why `COPY`.** For 20,000 rows: one `INSERT` each 5.7 s, `executemany` 3.2 s, `unnest` 2.8 s, `COPY` 2.2 s.
- **What is left** is the server's work for each row, about 0.15 ms. I think that most of it is the constraint that spans are disjoint, but I did not measure that. Less would need another schema.

**F-P1-03 (text, for the owner of D4): the texts do not name this process.** I treated it as part of `upmsd`, like the host check's process, and gave it the rules of §9.6.
- §3.1 says "All five are one codebase and one trust boundary". §9.6 says "All four UPMS processes (`upmsd`, `upms-worker`, `upms-mcp` and `upms`, §3.1) disable crash dumps". Evidence ENC-1 (f) lists the same four. A sentence that includes the children of `upmsd` that hold text is missing.
- §18 describes `processing_deferred` only for a saturated queue and says "nothing was started". No code fits a lost identifier exactly. I chose this one because it can be retried and is not stored as the final result.

**F-P1-04 (product, low, bounded): how much several captures use together.**
- **Memory is small.** One process shows 220 to 320 MB, but about 180 MB of that is the library's file, which all of them share. Its own memory is 34 MB for a note and 72 to 79 MB for 1 MiB. 30 notes at once took 1.0 GB together, and the slowest took 1.1 s.
- **Time is the reason for a bound.** Each process takes half the processors. Many large texts at once would all slow down until all reach their time limit. Two fill the machine, so two may run.
- **Effect.** Four texts of 1 MiB sent at once end after 18, 18, 36 and 37 s. 196 notes sent beside them took 0.18 s in the median and 0.24 s at most, against 0.13 s alone (identification only, 8 threads).
- **No bound for small notes.** 100 at once would take about 3.4 GB, by calculation.

**F-P1-05 (text in the code, low, corrected): the module said that a sentence ends at a full stop "followed by white space".** The code never asked for the white space: `0.85` or `os.path` ends a sentence too. That explains the many spans of source code. I corrected the sentence in the docstring and left the rule alone.

## Tests and runs

Runs of the final code of both parts, in the sandbox, 8 identifier threads:

| Run | Result |
| --- | --- |
| `test_language_worker` (new, 19 tests) | passed |
| `test_large_capture_db.LargeCaptures`, `LargeDeferred` (new, 7 tests) at 1 MiB | passed |
| Prose and JSON up to 10 MiB (`UPMS_LARGE_TEXT_BYTES=10485760`) | passed, 397 s |
| `test_large_capture_db.Processes` (new, 2 tests) | **not run on the final code**; needs Unix sockets |
| `test_lang`, `test_capture`, `test_committer`, `test_session_capture`, `test_increment16c6b_db`, `test_increment16c8b`, `test_daemon`, `test_structure`, `test_restore`, `test_contained_restore_db` | passed; 5 skipped |
| `test_increment16c8b_db` | 69 passed, 16 skipped |

- The first run through `python -m tests` had one failure, in a test of mine: its memory limit of 48 MiB was enough for 8 threads. It is now 16 MiB, which is too little for one thread, and the test passes with 1, 8 and 16 threads. The log scan of that run found no text in 28 log lines.
- Only on the first part: `test_gateb_routing` and `test_credentials` passed. `test_increment16c8a_db` (1 error) and `test_increment16c6c_db` (2 errors) failed only where the sandbox refuses a Unix socket.
- The whole suite was not run.

**Mutants.** 31 `p1_` mutants: 18 of the first part, two of them with new anchors, and 13 of the second. Each fails at an intended assertion on the final code. All 2,314 anchors are valid. Nine older mutants of the changed files were run on the first part and failed too.

**Two existing tests changed in the first part**, only where they replace the identifier. In `test_increment16c6b_db`, the detector of the race test accepts the new arguments, and the threshold test runs `lang.identify` in its own process. Their assertions are unchanged.

## Weak points

- **Slow kinds at 10 MiB.** By calculation, CSV with a space after each comma needs about 5,600 s of processor time at 10 MiB. With 8 threads that is above its limit of 11 minutes, with 16 threads below it. It would be refused as `language_identifier_timeout`. I ran only prose, JSON by lines and mixed languages at 10 MiB.
- **A long wait is possible.** A client that sends a large file while others run can wait 10 minutes and then get a refusal. It gets no sign of the wait.
- While a large capture runs, the ordinary indexing lane waits, as D4 §16 gives captures priority. That can now last minutes. The sweep lane goes on.
- A deferred text with one single tag throughout must finish within 60 s, roughly 5 MiB on this host. A larger one fails at every attempt. I found no way within §9.6.
- The test at 1 MiB is the daily one. Only the full size proves 10 MiB.
- `reference_language.py` shares the script functions and the detectors with the product, so it does not check those.

## Disclosures

- **Null envelope.** I examined the outputs and times above. I did not examine real user text, the pilot host, other versions of the library, or the effect on search quality.
- **Variants of the second part.** Four sentence lengths on 13 kinds of synthetic text, chosen by time and number of spans on those same texts, with none held out. Four ways to write the rows, chosen by time. One form of turns. After a first run I added the pieces for the detector, because one long word still took quadratic time. I also corrected one test text of my own that had no confident language.
- **Variants of the first part.** Two forms of the batching (whole text at once; slices of 4,096 segments). I kept the second because it allows an early end. I measured 8 and 16 threads and kept half the processors; I did not search for a best value. Time and memory limits were chosen once. After first runs I corrected the measuring of `ping`, which could not see a held lock, one mutant that failed with an error, and one test that let an error through. Nothing was held out, since equality has no tuned parameter.
- **Accepted D1 or D2 authority.** None was relied on. I searched `workplans/active` of this tree for F-CT2-02 and found the two integration checks, the scaling report and the W-22 map. I made no search for tensions.
- No other agent worked on this.

## Changed files

Of both parts together, against commit d0a90b4.

| File | SHA-256 |
| --- | --- |
| `src/upms/lang.py` | `2d40d33e5c90ac642a89d9dec035f1c427a283f03a0f26d1085189d885635bed` |
| `src/upms/language_worker.py` (new) | `86b89629edb545c7b716f91cf3ab8860122b31fb96a14b3309e708eafac800a8` |
| `src/upms/capture.py` | `e9a560cc742f3cf11a65e5ba2f0c2f53bb933f9d4048685a5dfb4267a903120b` |
| `src/upms/committer.py` | `007d68c081c0be650fc2fbefbdc00049afb8aaec72cd182be9c61d8395443300` |
| `src/upms/deferred_language.py` | `d4be36f2e704347607f38b56b5f77487152bb7a932f91671ddf598b16616671d` |
| `src/upms/README.md` | `9efa86a57cf556a865ed6919cb37ca7480ba20ef1b54d72caf1feefadf24d895` |
| `tests/test_language_worker.py` (new) | `5823cfd264ea9d65f55e64ebbbcf2614949d9c4234bd252d016dbecdb4845437` |
| `tests/test_large_capture_db.py` (new) | `fd112ab4471143b9e79fccc80a828e63a1df7514bec889b821d95b1a6e8c7f6a` |
| `tests/reference_language.py` (new) | `407f8296f577440e2750ed13b30701a8e343b56902fe2a050d57274ba68e2180` |
| `tests/test_increment16c6b_db.py` | `4962ef6b652b58cc84b1e1d97e0631758108d2f674b495d08118dc6a6542317b` |
| `tests/review_mutants.py` | `47f4fa82377eb06fdc08dd2d032396e666860361e2adf54c5fe67722a5a269fd` |
| `tests/README.md` | `ec647363e0ab529bd9bf3fd0da288dc9449118d1d4b6ee1deed7a5f1ea9b3007` |
