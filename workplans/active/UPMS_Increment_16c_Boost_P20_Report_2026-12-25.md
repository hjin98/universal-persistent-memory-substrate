# P20 · Repairs of P17 · 25 December 2026

SSDP 7.2.1 · D4 implementation. Author: Claude. Base: the tree F26. Read against D4 0.85 §§6.2, 8.3, 9.5, 9.6, 12.5, 13.2, 14.5, 16 and 21 with Amendments 1 to 6 and 8. This text is a proposal until an outside reviewer has read it and the owner has accepted it.

## Result

- **F-B10-01 is repaired in part.** Barriers are now admitted in the order of their arrival, and no barrier holds up the next one while it waits for old senders. **The largest redactions still miss 2 s.** I tried to prepare the spans before the lock. It does not hold, so the present form stays. The numbers and the sentences for the owner are in section 1.
- F-B10-02, F-B10-03 and F-B10-04 are repaired.
- F-B10-05: the comparison in the database exists. It found no fault in the copy.

## 1. F-B10-01: large redactions and the order of barriers

### Preparing the spans before the lock: tried, not built

**The idea.** A second connection opens a transaction, writes the replacement's record and spans, and does not commit. Nobody can see such rows: no reader, export, archive or index. A crash, a refusal, a deletion or a restore removes them without any cleanup. No new table is needed. The same transaction then takes the lock, checks, restricts the original and commits.

**Why it fails.** Every canonical row carries its commit position and commit time (§5.1). Both are known only under the lock. So all prepared rows must be written a second time there.

Two runs of `scratch/p20_prestage.py` (one for the last line), 182,909 spans, load 16 to 24, a bare database with the full schema and nothing else at work:

| Step | Time |
| --- | ---: |
| Prepare: COPY in an open transaction, no lock held | 20.0 to 22.2 s |
| Under the lock: set position and time | 17.8 and 19.1 s |
| Under the lock, if the position were reserved before and the pages half empty: set the time only | 6.6 and 6.9 s |
| Under the lock: copy from a staging table | 21.1 s |

- The position is a column of the index `index_span_seek`, so PostgreSQL writes every index entry of the row again.
- The third line needs a migration step, `ALTER TABLE canonical.span SET (fillfactor = 40)`. Amendment 8's table could declare it harmless: it is plain SQL and changes no row. It also needs gaps in the commit positions. It still misses 2 s by a factor of three.
- A position and a time that are both fixed before the lock would need no second writing. The stored commit time would then be untrue, or the commit would have to wait for it. I did not build or measure that.
- **The preparation alone takes 20 to 22 s.** Until the commit the removed words can still be served. So no form that prepares first can restrict the original within 2 s *of the request*. It could only spare the barrier beside it.

### Sentences for the owner

**SERIOUS CHALLENGE to D3/D4, still open** (core §§12.5 and 14.2, D4 §§12.5 and 13.2). Amendment 4 starts the hard deadline at the barrier's commit, and that holds at every size. No text says from when the *target* of 2 s counts. Counted from the request, it cannot hold together with "one canonical transaction publishes the replacement and commits the barrier" for a text with more than about 12,000 spans.

I recommend the reviewer's first option. Proposed for §12.5, and for core §12.5 in the same sense (so this starts at D3):

> When the original has more than 10,000 spans, one canonical transaction commits the original's deletion barrier together with the replacement's identity, its retained bytes, the offset map, the ancestry edges and the state `redaction_pending`. The redaction is acknowledged when this commit is durable in both copies and its fence is complete. The spans follow in bounded transactions, and each of them lets a waiting barrier pass.
>
> While a replacement is `redaction_pending`, no way of reading serves it or a part of it: search, expansion, history, evidence, overview, the retry of an earlier result, export, and every index and embedding job. A direct read answers `payload_unavailable{reason: redaction_pending}`. A search whose authorized population contains it counts it in its coverage as not evaluated. An archive holds it only as pending.
>
> One last transaction checks that the spans cover the retained bytes, that the replacement is neither deleted nor restricted further, and the current permissions. It then makes all spans visible at once. The work resumes after a crash or a restore without a second effect. A deletion ends it and removes what was prepared.

This needs a durable mark and thus a schema step. The step would add one table or one nullable column, which Amendment 8's table can declare harmless if it writes no existing row. Tests that must come with it: a cut at each step, a backup and a replay at each step (T04, T112), and each read way above.

The other two options of the P17 report stay possible. A limit of the target leaves removed words servable for up to 22 s. A limit of the text refuses valid input and does not help texts that exist.

### What changed

- **Order.** Each barrier request draws a number when it arrives (`Committer.barrier_request`). The lock of the logged operations admits the lowest waiting number first (`ArrivalLock`). `threading.Lock` promises no order. This lock is held from admission to the commit, so the order of admission is the order of commit positions. An operation that is no barrier draws its number at the lock, so nobody starves.
- **A second fault, found by the new test.** A restriction tag and a change of a scope's configuration waited for old senders and workers *inside* this lock, for up to 2 s. A barrier that arrived next was committed 2.05 s later. Both now wait after the lock, as corrections and redactions do. The clocks of the other barriers are untouched.

**The test** (`test_p20_barriers_commit_in_the_order_of_their_arrival…`): a sender and a worker hold rights. A redaction of a text with 4,000 spans, four corrections and a restriction arrive, and each reaches the queue before those that arrived earlier. The test compares canonical commit positions, and takes arrival, commit, clearance and reply as four times. Example, in seconds:

| | Redaction | Correction | Correction | Restriction | Correction | Correction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Arrival | 0.00 | 0.01 | 0.02 | 0.03 | 0.04 | 0.05 |
| Commit | 0.78 | 0.94 | 1.00 | 1.05 | 1.11 | 1.17 |
| Rights cleared | 1.24 | 1.24 | 1.24 | 1.24 | 1.24 | 1.24 |
| Reply | 1.30 | 1.27 | 1.29 | 1.26 | 1.28 | 1.29 |

A barrier whose rights are still held 2 s after its commit answers `barrier_deadline_failed`. The test accepts that on a slow host, and then requires that the repeat succeeds without a second commit.

## 2. F-B10-02: text and key of a deferred note

- One function (`_outputs`) holds the key and the text and nothing else does. It closes its database connection right after the key is unwrapped, before it opens the text. It asks the database nothing after that.
- A failure leaves `_attempt` as plain values. The frames of the exception are cleared first. The failure is recorded only afterwards.
- On success only language tags remain when the publication waits for the lock.
- The path for a staged object waited for the commit lock while it held the key. It now gives the key up and takes a new one.
- **The test** looks at every running frame and every frame that an exception keeps, at each moment when the database is awaited: after success, a known failure, an unknown failure and a staged object. A second test stops the identifier until the key ends, and looks when the failure is written.
- **Limit.** Python gives freed memory back but does not overwrite it. A file store that hangs while it reads can still hold the key; only the database was in question.

## 3. F-B10-03: an exact repeat

- The identity of a `backup_config` request now covers what the client sent, without the credential and the reason. Values that the daemon fills in are no longer part of it. So a repeat with omitted fields is the same request, a refusal included.
- This replaces P17's search for the first entry (`first_entry`, `current_config(through=…)`), which is removed.
- **The remainder of P17 is also closed.** The repeat of a call that confirmed a recovery kit now returns its result.
- **Two consequences.** A repeat that spells out a value which the first call left out is now another request (`idempotency_conflict`). A request that was sent before an upgrade to this code and is repeated after it also gets `idempotency_conflict`, if it left fields out.
- A call with a wrong kit code is refused before the operation begins and is not recorded, as before.

## 4. F-B10-04: progress of deferred notes

- **Turn.** When captures have held up a due step for 30 s, one step runs beside them. Then the wait begins again. A step has the bounds of P17 (512 spans, 64 KiB, the key's lease). Barriers wait for no part of it except its two short commits.
- **Other barriers.** The step compared the scope's barrier epoch, so any barrier in the scope discarded it. It now compares what a barrier on *this* note changes: tombstone, activity, restriction tags, policy, review, and the generation of each span. A test corrects another note during the step, and one redacts this note.
- **An end.** Each failure doubles the wait. After 11 failures, more than eight hours, the span stops. A lost text stops at once, as before.
- **Visible.** `upms status` shows the owner the waiting spans, the stopped spans and up to 20 stopped notes (`coverage.deferred_language`).
- **Recovery.** `upms rebuild --tier E1` makes stopped spans due again. A span that has already failed 11 times gets one attempt each time. A correction of the tag ends the waiting as before.
- **Limits.** Failures of the key service count as failures of the note. Beside captures, one very large span can use one of the two identifier turns for up to 60 s. Without captures, the step still competes with ordinary index jobs for one lane.

## 5. F-B10-05: comparison in the database

PostgreSQL expands the original and the copy to single bytes and compares class, language, script, confidence, notation, deferred mark and origin in both directions (`EXCEPT ALL`). It also counts the pieces. The payload is decrypted and compared with the original bytes without the cut ones. The cuts touch the start, the end, a whole span, the inside of a span twice, and four spans at once. One span is corrected before the redaction, and one race redacts during a deferred detection. **No fault was found.**

A copied span does not keep the mark `language_corrected` or the detected tag before a correction. History finds both through the origin. No text says that the copy must carry them.

## Runs

At most two test processes at once, TCP connections, load 15 to 25. 

- **Passed:** `test_worker_leases_db` (29; its order test was then extended and passed again alone), `test_language_worker` (26), `test_increment16c6b_db` (19), `test_large_capture_db` (26, 2 skipped; one test then changed only in how it reports a failure), `test_backup` (115), `test_replica` (71, 36 skipped), `test_daemon` (35, 4 skipped), `test_logged` (21), `test_committer` (23), `test_archive_ops` (36), `test_deletion` (42), `test_lifecycle` (24, 2 skipped), `test_structure` (9), `test_gateb_routing` (69), `test_increment16c5_db` (23, 4 skipped), `test_restore_assembly` (51, 31 skipped), `test_increment16c8e_db` (19, 8 skipped), `test_increment16c8f_db` (18, 17 skipped), `test_increment16c8c_db` (34, 1 skipped), `test_increment16c8b_db` (89, 16 skipped), `test_upgrade_one_transaction` (27).
- **Failed here and in the same way on F26.** I ran each of these tests on both trees.
  - `test_restore` (48): `test_the_scratch_check_runs_the_steps_that_the_restore_runs` ends with `schema_unsupported`. **This is not a limit of the sandbox. It belongs to an earlier piece, and I left it alone.**
  - `test_increment16b` (38): three tests need Unix sockets, and one checks a refused system call (`x32`) that this sandbox answers differently.
  - `test_increment16c6c_db` (85, 23 skipped): `test_S6_T112_authenticated_secondary_log_…` and `test_V29_capture_waits_for_the_real_mirror_stage` need Unix sockets.
- **My own mistake, repaired.** `test_backup.ContainedSwitch` used the removed `first_entry`. It now reads the position from the stored row. Its assertions are unchanged.
- **Not run:** the whole suite, the 10 MiB size, and everything that needs Unix sockets. The skipped tests above, the five that failed for lack of sockets and `test_large_capture_db.Processes` should run outside.

**Mutants.** 18 new ones with the prefix `p20_`. Each fails at an intended assertion. The first run of `p20_other_barriers_discard_a_step` ended with an exception instead, so I changed the test to report it. `p20_refused_repeat_is_another_request` changes the same line as `p17_repeat_takes_the_new_revision`, which moved to `logged.py`, and is tested by another case. 15 older mutants whose code or anchor changed were run again and fail too: seven with `p1_`, `p15_` and `p17_` in the deferred lane, `p17_repeat_takes_the_new_revision`, `c13b_digest_ignores_replacement`, `c16b_capture_priority_ignored`, `c16c8c_capture_defers_sweep`, and four of `c16c6b_`. `s1_x25_embedding_ignores_capture` changes a line that I kept and was not run. `--check-anchors`: 2603 definitions, none invalid.

## Weak points

- The order holds among requests that wait at the lock. A request that arrived earlier but is still being read can be overtaken.
- The commit lock itself promises no order. Every barrier takes the ordered lock first, so barriers cannot overtake each other there; captures and short internal commits can go between.
- A barrier behind a redaction of 182,909 spans still waits about 22 s.
- `RESERVED_WAIT` (30 s) and `ATTEMPTS` (11) are my choices. I tried no other values.
- The trial of preparation ran twice on a shared host. Its rows were all alike.
- Not checked: a live replica, processes over Unix sockets, a restore during a large redaction.

## Small edits in files of other pieces

- `restore.py`: one condition in `_finish_reissue`. `scope_controls.py`: two methods removed. `resources.py`: `Processing.enter`.
- `daemon.py`: `op_backup_config_set`, `_scope_control`, `op_rebuild`, `op_status`. `backup.py`: `current_config` back to its older form.
- `worker.py`, `index_jobs.py`, `search.py`, `overview.py`, `index.py`, `e2.py`, `deletion.py` and `release.py` are not changed.

## The four questions

- **Findings.** The commit position and time defeat preparation before the lock. The restriction tag held the lock for 2 s. The staged-object path waited for the commit lock with a key in hand. `test_restore.OlderSchemas` fails on F26. I launched no agents.
- **Realized results.** No scientific results and no gate evidence. I ran tests, planted faults and time measurements on synthetic texts. Not examined: the points under "Weak points" and "Not run".
- **Variants.** For the preparation I measured three forms at one size (182,909 spans) and chose none, because all miss 2 s. After seeing results I changed the order test three times: its way to read commit positions, its handling of a deadline that passes on a slow host, and the 4,000 spans. The second of these showed the fault of the restriction tag. I also corrected faults in four other new tests: an infinite time, a percent sign, the backup keys of a fixture, and a probe that kept frames alive itself. No data were held out.
- **D1/D2 authority.** No consequential judgment relies on it. The 2 s come from core §14.2 (D3). I searched the P17 report and its review for tensions on this subject and found the SERIOUS CHALLENGE that section 1 continues. I did not search the wider history.

## SHA-256

```text
7d550b08f7dc8ffb49d551ebf81ac8b96766e1ff3705bc9acc547067cee4bdf1  src/upms/backup.py
abc27522fa7a474cf583723627f6495d31e648459ab66bb5349fc87a2584dd20  src/upms/committer.py
31784cb149f8c57440e81a6d3818fbaa2eb37bbb601f04201793d6a76e6281d0  src/upms/daemon.py
77dc832ead0d5ac816c514e15bac42452efd1fcf8f8885865f1d13662a9d8371  src/upms/deferred_language.py
59df06b72c9bdc780411ca7e251efca2cf8d985d670cd100766b69a094fac251  src/upms/logged.py
a205635ab9228641ba4a155d669a51a030a30af1b26d7618063ea2cd6ba5ef06  src/upms/README.md
27a4b70c27793b9eb5b9ddb5a8af2f2950a133391a04546d8dfb306994a662b4  src/upms/resources.py
c40bd4fe55b1e9a430cb617ce0333b3ec56c30bcffb18e10862601a6a1cdab4d  src/upms/restore.py
f429233665cc7d75d33da9e053208b94c3fa8b324fa848f357aab99157f6972f  src/upms/scope_controls.py
feee7b4627e1d977cbced77f7fd7abc5a0b11b78fe6ce533619b68cb9fc38770  tests/README.md
002b2faaba63d0b58f03be477e722f7fe7d8db81a4fc9349c513279c524d901b  tests/review_mutants.py
223fce791001ab3e0a8261b3fb46b6df9727848aed1acbfd7fd91b09abe52fc1  tests/test_archive_ops.py
a0970a2e290c2e0c33eb66fb6eafeb1d66afbfd78b74f121600e67906709c012  tests/test_backup.py
c6fcec9a3ca51c4c0479b7e3a58f7606ad9cdf652b17fb8c7c18b0594c332549  tests/test_large_capture_db.py
911f16b67e8f004d8d7ef9f8521b6533c9c9630933ca0ecd978f5fbf5fccd49a  tests/test_worker_leases_db.py
ff713a7673376bde20eee2c074ad817eb3b34fe2cd932b7c1648bb628e18e49d  scratch/p20_prestage.py
```
