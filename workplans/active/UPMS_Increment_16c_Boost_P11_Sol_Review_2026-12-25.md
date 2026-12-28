# P11 worker review · 25 December 2026

**NO-PASS overall. Q1 restart NO-PASS · Q2 copies NO-PASS · Q3 failures NO-PASS · Q4 cuts PASS within the checks below · Q5 evidence NO-PASS.** GPT-6.2 Sol, cross-family D4 review of the merged export under SSDP 7.2.1. Claude authored P11. No acceptance decision.

## Serious challenges and shortest repairs

**F-B13-01 · Q1 · Indexing can still stop after a deletion.** In `worker.py:863–872` I gave the real supervisor a closed stderr pipe and a child exiting 125. One child entered. The restart print raised BrokenPipeError before the second fork. The same write precedes replacement after 124. Worse, custody prints before its mandatory exit at 323. A blocked sink there can delay release of a revoked key past the barrier deadline. Make diagnostics best effort and nonblocking. Remove I/O before mandatory exits and log the reason from the parent. Test a closed and a full pipe.

**F-B13-02 · Q2 · A revoked vector survives removal of its watch.** In the P11 tier A weak-reference fixture I changed the builder refusal to `worker.Revoked`, which can arise from the real attempt lease check. At `worker.py:710–719` the ordinary Exception handlers miss it. The finally block clears the local vector and calls `hold()` while the unwound callee still owns the vector through the traceback. Observed live counts were **1 at unwatch, 0 after failure-frame clearing**. The outer stage clears later. This establishes a custody gap. I saw neither a false barrier acknowledgement nor a measured 60-second exposure. Keep the earliest watch through unwinding by moving each watched operation into a helper and clearing escaping frames before disarming. Include the carry path. For P19 bind exit to the actual child. Replace weak-reference/drop acknowledgements and normal attempt-end clearance in `Attempt.let_go`, `Custody.settle`, daemon `_end_attempt` and `release.end_worker`. A lasting child that keeps its keys across jobs would delay confirmation indefinitely. End each key-bearing child at the chosen proof boundary.

**F-B13-03 · Q3 · Healthy work can be delayed by the other lane or a stop.** Both lanes share a PID. If one hits 124/125, both active connections can satisfy `daemon.py:1874–1885`. Two such losses add delay to every selected span of the innocent lane (`index_jobs.py:1348–1367`). No span has to be defective. I also switched stopping from false to true inside the simulated peer wait. The real close handler still called abandonment. A disconnect followed by exit for an unrelated reason within 0.5 s has the same ambiguity. Conversely, a worker that closes its descriptors and takes longer than that to die misses attribution entirely. Startup settles rights but reconstructs no split history. Keep the attempt uncertain, recheck shutdown under the settlement lock, and route confirmed ambiguous exits to durable batch division without increasing individual failure counts. Bind a fault to a lane before charging it. Retry delayed exit observation by attempt ID. The existing immediate retry, subdivision and due-time filtering help ordinary append jobs. I found no permanent discard in those paths.

**F-B13-04 · Q1 · A repeating fault can look healthy.** Any completed job in either lane resets the shared pause. Keep one lane completing small jobs before the other repeatedly exits 125 and every restart can be immediate. Scheduling alone resets the silence counter. A controlled clock gave 549 seconds then zero on one poll with zero completions. An active lane also masks silence. The field can count idle time before work arrived. Track queued time and last actual progress separately, keep a rolling restart limit across lanes and expose the count and last cause. Keep the small fork loop. The shared byte and separate silence bookkeeping solve less than a single progress record would. The catch-all in `Worker.build:411–422` is also too broad. It logged a serving fence as an input failure during the long-text run. Propagate fencing explicitly and narrow division to known build failures.

**F-B13-05 · Q1 · The supervisor forgets the serving generation.** Wait-before-fork serializes siblings. Linux parent-death kill plus the parent check covers the ordinary death and installation race, with a brief possible orphan before the check. Separate launches can coexist under §3.1. A keyless parent that never serves is sound. Status 4, other ordinary exits and external signals stop replacement. But lose the serving session just before a deadline, let the deadline thread win before the guard observes loss, and the parent sees only 124. A compatible replacement server can admit a new child. The same gap exists during backoff. Each child checks admission afresh and rejects an incompatible registry. Amendment 8 §5.4 fences the serving process. The brief's stronger lifetime-wide stop needs an instance and serving-generation check across replacements. Bind the original generation and require matching admission on replacement. This is a code trajectory, not a reproduced cross-server release.

**F-B13-06 · Q5 · The merged restart proof fails on real Unix peers.** `test_worker_leases_db.LastingWorker` exited 3 before reading the note. A diagnostic repeat captured `schema_unsupported / another_instance`. The fixture substitutes its database DSN but bypasses the data-directory identity check only when the loopback port is set. Forcing that existing loopback branch passed once, with a socket-close BrokenPipe in a daemon thread. Use a matching local cluster for both peer paths and require both to reach deletion, replacement and search. The serving-session death test uses a single pass. Exercise the lasting parent through a simultaneous deadline and session loss too.

## Checks and limits

I read the patch, author report, P2 F-B2-02–04, P6 F-B7-04, merged paths and tests below. I checked owner hashes for D4 0.85, evidence 1.89 and Amendments 1–6 and 8. I used §§3.1, 5.2, 5.4, 9.2–9.6, 13.2, 15–16, R-14, S-7, X3, X6, T16(a) and ENC-1(i). Amendment 4 accepts a scoped drop or confirmed exit. A signal, a socket close and the supervisor's PID cannot prove the child's exit.

E1/E2 clear fields, batches and iterators on the ordinary paths I traced. Tier A reopens its inputs between copies. The deadline thread can lose a scheduling race. Advancing a synthetic clock past expiry before the watcher acquired its condition let `hold()` erase the expired deadline. Reject an already-expired watch before replacing or closing it. Hard timing during a stalled interpreter needs independent enforcement.

**Q4.** The cut keeps separators on the left, carries byte, character and position offsets and the gap bit, looks ahead for trigrams and keeps E2 quantities together. The seeded whole-versus-parts test and letter screen passed. My 8,064 additional synthetic comparisons with 7,200 cuts at a reduced threshold agreed as multisets of complete tokens including offsets and advances for English, simplified Chinese and fallback. Stream interleaving can change. This does not exhaust Unicode sequences, prove progress for an unsplittable run or reproduce the author's larger sample. Keep one cut predicate per grammar and the numeric continuation. No new analyzer version is justified by these results.

**Realized results and null envelope.** I produced, ran and reviewed local synthetic results and reviewed the author's claims. Long-text module 28 passed of 29, optional two-file memory case skipped. Real Unix process case ran. Worker leases 31 passed of 32, failure above. Thirteen focused controls passed on rerun. The loopback diagnosis and fault probes are supplementary. Two initial unqualified module names failed discovery and were rerun qualified. No owner data, production load, full sweep allocation window, exhaustive interleaving proof or independent reproduction of all reported runs. No agents. All material tool findings are above.

**Variants.** Three product lineages evaluated counting the merged control and two independent single-edit descendants from the merged mutant table. Both failed their target assertions. `p11_every_end_replaced` restarted on 1, 3, 4 and 126 and also timed out on the final sequence. `p11_gap_lost_between_parts` changed fallback positions. The other 25 were not run. Fault injections, peer transport and input changes were stimuli on the control. No alternative repair or held-out qualification.

**Recorded tensions.** Searched local reviews, closure records and semantic history for D1 waiting-span disclosure, correction/deletion confidentiality, D2 exact delta coverage, phrase positions, pruning, resource bounds and comparison accounting. Found SC-16C8C-01/F-080-01 resolved in text by D-209's F-46.3 counts reading, the SC-16C7-01 worker custody issue addressed in text by D-214, and prior SC-R10-A/B and F-D207-R3-01 accounting/editorial history. No new contradiction with accepted D1 or D2 found. Full D2 1.18, other checkouts and external issue records were outside the export. The installed D4 skill was under the excluded home directory. I used the supplied protocol and repository instructions directly.

**Inputs · SHA-256 prefixes**, relative to the export, with workplan basenames in this directory.

- `P11.diff` · `265e4bcb87d552e0`
- `UPMS_Increment_16c_Boost_P11_Report_2026-12-25.md` · `cad738cfc87a9061`
- `UPMS_Increment_16c_Boost_P2_Sol_Review_2026-12-25.md` · `b6554cddf7964072`
- `UPMS_Increment_16c_Boost_P6_Sol_Review_2026-12-25.md` · `75d8f5d1fbc48cd6`
- `src/upms/worker.py` · `af8f5c7e355c38fc`
- `src/upms/process.py` · `f0f9bc7f7a23014a`
- `src/upms/daemon.py` · `14a29b02bfb320bb`
- `src/upms/resources.py` · `c848c0d7522367f4`
- `src/upms/index_jobs.py` · `3dfe509e8626310d`
- `src/upms/lexical.py` · `8afce5d0b6457d3c`
- `src/upms/analyzer.py` · `ad72197a85750f1d`
- `src/upms/e2.py` · `d283fec369b578b4`
- `src/upms/eq.py` · `a333f2767a75c2db`
- `src/upms/index.py` · `5217fda70156dad4`
- `src/upms/release.py` · `9eebca728ded1a80`
- `src/upms/db/migrate.py` · `983419acc9d970c7`
- `tests/test_long_text_index_db.py` · `a9764fba51a41a95`
- `tests/test_worker_leases_db.py` · `ba667e6c872fdb7f`
- `tests/test_increment16c8c_db.py` · `916182e7abf32049`
- `tests/review_mutants.py` · `e51a9d814c926402`
