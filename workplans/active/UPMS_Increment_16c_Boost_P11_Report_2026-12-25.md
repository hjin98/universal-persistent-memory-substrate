# UPMS increment 16c, piece P11: the index worker comes back, drops its text in time, and lets healthy notes pass

25 December 2026. Findings F-M-01, F-B2-02, F-B2-03, F-B2-04 and the exact-path rest of F-B7-04. Base: `boost/F21`.
Governing SSDP version: none assigned, so 7.2.1. Author: Claude (Opus 5.6). Nobody has reviewed this yet.
No contract text and no schema was changed.

## 1. F-M-01: nothing restarted a worker that ended itself

**What was wrong.** A worker that cannot let go of a revoked lease ends with 125, one that holds a lease at its deadline with 124. Both are
right. But no process followed, and `upms status` did not show it.

**What changed.**

- `upms-worker` without `--once` runs its work in a child process (`worker._lasting`). After 125 a new child
  starts at once, after 124 after 1 s. Ends that repeat without a completed job in between lengthen the pause: 1 s, doubled up to 30 s.
  Every other exit is passed on; a signal gives 128 plus its number.
- The child holds the connections and the leases, so its exit still clears the barrier's row. The parent holds no key and no session.
- The kernel ends the child when the parent is gone (`process.end_with`, `PR_SET_PDEATHSIG`). So SIGTERM and SIGKILL to the parent end
  both. On SIGINT the parent ends the child and returns 0.
- `upms status` has `processing.waiting_without_worker_seconds`. It is 0, or the seconds (60 or more) for which work waited and no
  worker asked for any. A running job counts as a worker that is there.

**How long work stands still** after one end with 125, from the exit, two runs with a worker on loopback TCP and a load of about 15:
new process 5 to 7 ms, first request for work 77 to 90 ms, first completed exact job 217 to 255 ms. Not in these numbers: the embedding model,
which a new process loads at its first embedding job (1.97 to 1.99 s wall, 3.5 s processor time, three loads), and up to 1 s before the exit,
in which the old process tries to let go. The model load falls on the lane that has the embedding job; the other lane goes on. If the exit
becomes the normal way to clear a barrier, each barrier during a job costs these 2 s once for embedding. Script: `scratch/p11_standstill.py`.

**Weak points.** A worker killed by the kernel for lack of memory (137) is not restarted, as the brief says; the status shows it. The status
field is visible to every caller of `status`, like its neighbours. A worker whose jobs all fail but which goes on asking is not "missing".

**Proposed sentence for D4 §16 (`upms status`), not in force:** "It also shows for how long work has waited while no worker asked for
any, once that exceeds a minute." D4 has no field for this. D4 also does not say who restarts a worker. Proposed for §3.1: "A lasting
`upms-worker` replaces its working process after an exit over its leases."

## 2. F-B2-02 and F-B7-04: text that outlived its lease

**Tier A.** The witness of F-B7-04 (one copy used at 59 and 61 s) no longer holds: `_embedding_copy` ends its iterator with the copy's
deadline. One small rest was left: a vector that could not be added stayed in `_seal_a` after the watch ended. It now ends with its unit.

**Exact path.** Three things were left. `fields` stayed until the end of the job. After a caught failure `items` and `batch` stayed, with
the iterator and the text it had not read. A failed opening dropped the watch while the failure still held the text. Now all of them
end before `watchdog.hold` lets go of the unit's lease. A revocation leaves the block through the watchdog's own cleanup, as before.

**Deadline across pages.** The worker takes the unit's lease before it asks for the first page of fields. `upmsd` unwraps anew for every page.
So the worker's own deadline is the earliest, and no change was needed. This is from reading, not from a test.

## 3. F-B2-03: one bad span kept others waiting

- **Division.** After a batch failed as a whole, its spans are tried apart from new ones: at most 16 together, after the next failure each
  alone. This applies to `index_input`, `key_deadline` and repeated ends of a worker. The store's and other key failures are not divided:
  they say nothing about a span, and single jobs would slow the recovery. The seek point never passes over a new span.
- **Failures that stopped the worker.** An unexpected exception while a body was built (not only `MemoryError`) used to end the lane, and with
  it the process. It is now a failed batch, with one line in the log that names only the exception's type.
  Failures of the store, the database and `upmsd` are passed on as before, and so is an injected fault, which stands for the end of the process.
- **Long texts.** A text of more than 262,144 characters is analyzed in parts. A new copy starts at the unfinished part instead of the
  beginning. Only numbers are kept between copies. A part ends where the result is the same as for the whole text: after a
  space, a line end or a few CJK marks, before a letter. For identifiers a quantity such as `5 kg` is never cut.

**Weak points.** A long text without any such place is still one part. It can fail with `key_deadline` as before; it then waits alone.
Progress lasts across copies, not across processes: when the process ends, the span starts again. Tier A still splits a long text from its
beginning for each copy; that is `similarity`, outside this piece. The cut rule is **the part most worth an outside look**.

## 4. F-B2-04: three kinds of interruption

| What happened | What is recorded against the spans |
| --- | --- |
| `upmsd` stops in order, or is killed | nothing |
| the connection is lost, the worker process goes on | nothing |
| the worker process ends, first time | `worker_lost`, no wait. An earlier count, reason, isolation and due time stay |
| the worker process ends again on the same span | one more attempt, and the usual growing wait |
| the input fails | as before |

An end of the process has to count when it repeats: point 2 of the brief asks for division "also when the worker process dies".
`upmsd` cannot tell a stop by the owner from a crash. So two owner stops on the same batch cost 1 s.
`upmsd` waits up to 0.5 s for the exit, because a dying process closes its connections first.

The attempt stays `uncertain`. At its start `upmsd` closes the rows of attempts and sends whose process is gone (`release.settle_exited`,
unchanged). A live worker's row stays open; the worker ends it itself. If worker and `upmsd` die together, nothing is counted.

## 5. Tests

- `test_worker_leases_db.LastingWorker`: a deletion during a job ends the real worker, and a later note is indexed and found. `Restarts`:
  which ends are followed, the pauses, and stops by SIGTERM, SIGKILL and SIGINT.
- `test_increment16c8c_db.QueueCases.test_F_M_01_…`: the status field.
- `test_long_text_index_db`: `Copies`, `Parts`, `Neighbours`, `Interruptions` and one new case in `LongSpans`.

**Changed fixtures.** (a) `WorkerProcess.once` now gives `upmsd` the worker's process ID; the socket pair named the test's own process.
(b) The 10 MiB file that "does not fit" now fits in the 192 MiB of the test, so the test gives 64 MiB. Its demands are the same.
(c) `LongSpans` passes the new argument on.

**Not run here, they need Unix sockets:** `test_allocation_growth_db.ServedGrowth` (four times side by side),
`test_increment16c8c_db.StoppedDaemon` (new), `test_increment16c8c_db.QueueProcesses`, `test_long_text_index_db.RealWorker`, `test_increment16c8f_db` (ENC-1 (i)),
`test_migration_contract`, the socket cases of `test_increment16b` and `test_increment16c6c_db`, and
`test_worker_leases_db` once more with real peers. **F-M-01 is not closed until `ServedGrowth` has passed.**

## 6. Runs

| Module | Result |
| --- | --- |
| `test_long_text_index_db` | 27, OK, 2 skipped (final code) |
| `test_worker_leases_db` | 22, OK (final code, loopback TCP) |
| `test_index`, `test_index_e2` | 43 and 23, OK (final code) |
| `test_increment16c8b_db` | 89, OK (skipped=16) (final code) |
| `test_increment16c_db`, `test_index_rebuild_db` | 24 and 84, OK |
| `test_increment16c8a`, `test_increment16c8d`, `test_release`, `test_search_waiting_db` | 10, 8, 13, 70, all OK |
| `test_gateb_routing`, `test_gateb_integration` | 69 and 52, both OK |
| `test_increment16c6c_db` | 85, 23 skipped, 2 errors: the sandbox refuses their sockets, the same 2 in F21 (final code) |
| `test_increment16c8f_db`, cases ENC-1 (i) | both skipped here, so **not run** |
| `test_increment16c8c_db` | 36, 1 skipped, 1 error: the new `StoppedDaemon`, which needs sockets. It is skipped without them since then (final product code) |
| `test_increment16b` | 4 failures, the same 4 in F21: the sandbox refuses sockets and the system-call filter |
| `test_migration_contract` | 39 of 45 could not start: it writes to `/tmp` directly. **To be run outside** |

- **An open failure.** `ContextShares.test_X21_reused_hub_lines_yield_…` failed in the first of two runs of the whole module, at a precondition of its fixture
  (page size 1363, wanted above 1500). It passed in the second, once alone and twice with its class. In F21 it passed in all four such runs. I
  did not find the cause. Chance in the fixture is likely, but a link to my change is not excluded.
- The modules not marked "final code" ran before the last small edits in `worker.py`: the vector of tier A for some, the first pause of zero and the
  injected fault for all of them.
- **A regression of my own, found late and repaired.** My wider `except` in `Worker.build` also caught the injected fault `index.mid_build`.
  Three cases of `test_increment16c6c_db` failed that pass in F21 (`S5_S9`, `S7`, `T10_X29`). The fault is passed on now.
- The whole suite did not run. For some minutes a third short test process ran beside the two allowed.

**Mutants.** 27 with prefix `p11_`, each run once against its test. All fail at an intended assertion. Two failed with an error first; I
sharpened their tests and ran them again. Six `p2_` mutants whose anchors I
had to move were run again and fail, and so do `c9_no_fallback`, `c9_bad_original_offsets` (with a decoding error, not an assertion),
`c10a_e2_omits_tags` and `c16c8b_r2_ch2_posts_channel_header`. New anchors only, **not run**: `c16c8f_enc1_worker_keeps_expired_lease` (its test is
skipped without sockets) and `o5_w23_words_across_spans`. `--check-anchors`: 2,576 definitions, 0 invalid.

## 7. Measurements

One text of 4 MiB, one process, old and new one after the other, once each. The postings have the same SHA-256 in every pair.

| Text | Processor time, old → new | Added peak memory, old → new |
| --- | --- | --- |
| E1 words, en | 8.0 → 7.8 s | 257 → 25 MiB |
| E1 words, und | 23.0 → 23.6 s | 249 → 81 MiB |
| E1 Chinese sentences | 9.4 → 9.9 s | 104 → 74 MiB |
| E2 issues and paths | 3.8 → 3.8 s | 168 → 73 MiB |

Besides the tests, 81,576 random mixed texts were compared in parts and whole, with 438,999 cuts, in three languages and for E2: no
difference in the final rule. The check over all of Unicode found one bad letter in my first rule (U+0149); it is excluded.

## 8. Files that other pieces also change

`daemon.py` (P16: lease records; I touched `closed`, `status`, `_start`, `op_index_schedule`, `_leave_index_lane`), `e2.py` and `index_jobs.py` (P8, P16).
`worker.Custody`, `Attempt`, `release.py`, `restore.py`, `keys.py`, `search.py`, `overview.py`, `deletion.py` and `capture.py` are unchanged.
In `_seal_a` two lines changed; `_embedding_copy` is unchanged (P17).

## 9. The four questions

- **Findings.** Those above. No SERIOUS CHALLENGE. D4 has no words for the restart of a worker or for the status field; two sentences are
  proposed in point 1. I launched no agents.
- **Realized results.** Yes: test results, mutants and synthetic measurements. Examined: the exact path, tier A's cleanup, scheduling, the end
  of connections, start of `upmsd`. Not examined: anything over real Unix sockets, `ServedGrowth`, a real 10 MiB file under load, a host
  slow enough to need the parts, behaviour with P16 and P19. No owner data.
- **Variants.** Yes. The cut rule: 2 variants, the second after the U+0149 finding. The first pause: 2 (1 s, then 0 by request). The memory given
  in one test: 192, 96 and 48 MiB tried, 64 chosen because the file must not fit. The kept vector: 1 repair after reading. The wider `except`: 2, the second after three failed cases. Group sizes 16 and 1,
  the pause bound 30 s, the status bound 60 s and the part size are single choices of mine, not compared; D4 delegates them. No held-out data.
- **D1/D2 authority.** I relied on none for a consequential judgment. The parts give the same tokens and positions, so D2's exact retrieval is
  not touched. I did not search for recorded tensions.

## 10. Changed files, SHA-256

- `src/upms/analyzer.py` — `ad72197a85750f1d59e9b7315ca7c35dca95e23d9c4f3ba3cc4c61cfbf824122`
- `src/upms/daemon.py` — `fb839a9a2505c2fcec1725208ad5d4958b9949774c9f3fc44ec83ced2103cf60`
- `src/upms/e2.py` — `3cfceabeef98e28099fb5e8bb136ff7c7c4e5ca2825fd5da003ff158e5f0e9fb`
- `src/upms/eq.py` — `a333f2767a75c2db33172ed76a8a53377b66286285b4528af2412e9fc5da1636`
- `src/upms/index_jobs.py` — `0bfc8f4b3d2c5c5c63a5ebc0de15297815892947e406be890e1add5d038b6bbf`
- `src/upms/lexical.py` — `2d2d814b7c70bc5c5446ad5d096b80074c43207c50cafe57e9429bef139b5c1a`
- `src/upms/process.py` — `8e4b94c11b5fdc616b6ff435894af1144c2699bc1b3beeaf4102b1feee65c237`
- `src/upms/README.md` — `2997251e201b813bd5016d862329f22692a89b946fc5d5ba6b8b8d6ac11c67c7`
- `src/upms/resources.py` — `c848c0d7522367f43d278c58d80d2c317b2676e5e968d078698742c40787eaee`
- `src/upms/worker.py` — `09945cca0486d8ad49bc5a33beb10b002e412e1b5e36a98dd57bfd2a48c67aa3`
- `tests/README.md` — `7217ec9db71a36e3a38068cebdea8599834b46e39dd6bb91fc7146ab3b9ea6b3`
- `tests/review_mutants.py` — `43d61b235ac789b616785c65fb8a8aa092229fe1947042ea1d45ac5140f83af6`
- `tests/test_increment16c8c_db.py` — `47ad757c88714e1ecaeaf544976857f3bd8abc52a9fd1f19a2b37680e6f21d98`
- `tests/test_long_text_index_db.py` — `08b44ce7f54f9aa3631de2a2d5a782241e9a71b4e81898c9f658fe0fb4442c0b`
- `tests/test_worker_leases_db.py` — `1eee876d239de3cda659db6787c6c60445eb3a78ccee4f52a8defbf503440dd4`
