# UPMS increment 16c: closure tests, part 5B (Q4-1, Q4-5, BK-2)

- Date: 24 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Method: SSDP 7.2.1. Base: export of commit 0721a6c.
- Case texts: evidence 1.89 and D4 0.85 with Amendment 6, points 5 and 6 (D-216).
- Only tests, the mutant list and `tests/README.md` changed. `src` and `tools` are identical to 0721a6c, compared file by file.

## Result in short

| Case | State |
| --- | --- |
| Q4-1 (c) | Passes in one process. **The two tests with separate daemon processes are changed but not run.** They need Unix sockets |
| Q4-5 | Passes, with the race itself. The fallback of the amendment is not needed |
| BK-2, captures during a stalled upload | Passes. One full run: 600 captures in 600 s, the slowest answered after 202 ms |

## What each case checks now

**Q4-1 (c)** (`WithdrawnRight` in `tests/test_increment16c5_db.py`).
- A session deletes its whole scope of four notes. An injected database clock makes the deletion due. The purge controller writes the entry in parts, and another operation commits between two parts. The controller is stopped after the entry and before the canonical commit.
- With the instance closed, a later revision of the session's grant is written. It has its own commit position and time, both the latest of the instance. A digest of every canonical table shows that only `session_grant` changed. The recovery log is byte for byte the same.
- This runs twice. The two later grants differ only in the right to write.
- With the right kept, start-up commits the entry: one barrier over all four notes. With the right withdrawn, start-up voids it with `preview_changed`, and every note can still be read. The controller then cancels the deletion.
- A second restart decides nothing more. The retry gets the stored receipt, and the log does not grow.
- The old process test gave the grant the session's original commit position. Both process tests now use the same fixture as above, the authorized twin included.
- No other branch uses such a fixture. The restart loop in the same file used to write a restriction with SQL. Now a real `restriction_tag` command commits it between two parts.

**Q4-5** (`DetectionRace` in `tests/test_increment16c6b_db.py`).
- Admission does not exclude the race. `deferred_language.run_once` commits its manifest, reads the span and calls the detector without a lock. It checks the span again only when it publishes.
- After a restore, two notes are captured in a closed scope, so their detection waits. The owner's review opens the scope. The daemon's own loop admits the first note and is paused inside the detector.
- The owner corrects that span to `zh-Hans`, and the correction commits. The detector then answers `en`.
- The tag, generation 1, the single correction in the history and the search by language all survive, also a restart. The detector is not called again for that span. The same loop detects the second, uncorrected note.
- The older tests stay: the sequence of corrections, history, restart and restore, and the race just before publication.

**BK-2** (`tests/test_stalled_upload_db.py`, new).
- The daemon runs with all its background loops, in real time. A real archive goes through the real transfer process. rclone's local backend stands in for F-REMOTE. A small program in front of rclone holds the copy.
- Each capture has its own monotonic deadline and its own thread. Latency counts from the deadline, so a late start counts too.
- After the last answer the upload is still held and nothing has reached the target. Then it is released and the archive becomes `current`. After a restart all 600 captures and their texts are there. PostgreSQL runs with `fsync` and `synchronous_commit` on.
- The full run needs `UPMS_BK2_FULL=1`. The default run takes 20 s and prints that it does not count for BK-2.
- The older test with a moved clock stays. Its text now says that it does not count.

## What stays uncovered

- **Process tests of Q4-1 (c).** To be run where Unix sockets work: `python -m tests test_increment16c8f_db`. My tests here end the controller inside one process; they do not kill a process.
- **BK-2.** The captures enter through the daemon's request handler, not through a socket. The upload is held before its first byte, not in the middle. No real remote is used.
- **Q4-1 (c)** uses four notes, not the volume of F-ENV.
- **Q4-5.** The detector's answer for the raced span is a fixture. The second note uses the real detector.

## Open points in the texts

- None that stopped the work. BK-2 says "within 2 s of its issue". I count from the scheduled time, which is the stricter reading.

## Findings

- **F-CT5B-01 (test evidence, not product).** `RestoreParts` and the process tests of Q4-1 still set `execute_at` with SQL, before the entry exists. Evidence §1 offers a controllable clock for due dates. `WithdrawnRight` uses that clock; the other branches do not. I left them, because the process tests cannot be run here.
- I found no product defect and no reason for a Serious Challenge in these three cases.

## Runs

| Run | Result | Duration |
| --- | --- | --- |
| `FullStall` (BK-2, full) | 1 passed. 600 of 600 captures. Latency in ms: median 98, 99th percentile 155, largest 202, last 91 | 604 s |
| `test_stalled_upload_db`, default | 1 passed, 1 skipped (the full run) | 24 s |
| `test_increment16c5_db` | 22 run, 3 skipped. `RestoreParts` and `WithdrawnRight` passed again after the last change to the file | 240 s |
| `test_increment16c6b_db` | 19 passed | 72 s |
| `test_contained_restore_db` | 2 passed | 29 s |
| `test_bulk_delay_db` | 5 passed | 495 s |
| `test_deletion` | 37 passed | 32 s |
| `test_increment16c8f_db` | 17 run, **16 skipped** (Unix sockets) | 13 s |
| Anchor check | 2,238 definitions, 0 invalid | |

The full BK-2 run was not alone on the machine. During it I also ran short database tests, and the load average rose from about 2 to 5. That makes the latencies worse, not better.

**Mutants.** Seven new, prefix `o5_`. Each fails at an assertion:
- Q4-1: the withdrawn right is ignored (`committed` instead of `void`); any later grant voids the entry (the authorized twin fails); a surviving void row is decided as a commit.
- Q4-5: a stale detection overwrites the correction (`en`, generation 2); a corrected span still waits for detection (the next span is never reached).
- BK-2: captures wait for the upload (0 of 20 answered); one early capture takes 3 s while later ones are fast. Both ran against the 20 s run.
- Two older mutants of the changed restart tests, `c16c5_parts_as_pending` and `c16c5_large_barrier_loses_last_unit`, also still fail. The older `c16c8f_q41_` mutants need Unix sockets and were not run.

## Required statements

- **Material findings:** F-CT5B-01. I launched no other agent.
- **Realized results.** I produced and ran the results above, on synthetic data and temporary databases. I examined the three cases, their mutants and the neighbouring modules listed. I did not examine Unix sockets, separate daemon processes, a real remote, the pilot host or the whole suite.
- **Variants, BK-2.** One state of the test. The short run and the full run each passed the first time, and nothing changed afterwards.
- **Variants, Q4-1.** `WithdrawnRight`: one state. The restart loop: four states. The first hung, because the peer's command was split into parts too. In the second the simulated crash also hit the peer. In the third I dropped that branch (`preconditions`). I then saw that this lost coverage, and the fourth brings it back with a crash that spares the peer.
- **Variants, Q4-5.** Three states. The first lacked a helper. In the second the search found nothing, and its coverage said that the exact index was not built. The third builds the index first. No expectation changed.
- **Selection.** The text of the case decided, not whether a test passed. All data are synthetic; none was held out.
- **D1 and D2 tensions.** I relied on D4 and evidence 1.89, not directly on D1 or D2. I searched `history/SEMANTIC_EVOLUTION.md` and `workplans/active` for the three case names. I found the reviews of Amendment 6 (Sol's round 1 and its answer in draft 2), the 16c ledger review and the closure status, which had listed these cases as open. None records a tension with D1 or D2. I did not search other branches.

## Changed files

| File | SHA-256 |
| --- | --- |
| `tests/test_stalled_upload_db.py` (new) | `d56651e10b30f0825a5b4ee312295f90b23ee7f373e2c04f4bfaac29bac7a268` |
| `tests/test_increment16c5_db.py` | `b0e95d98b67e63b3c22e22183d7460e79d003a4467f16d392e14f468e6f8eb28` |
| `tests/test_increment16c6b_db.py` | `8710804a136bd8bc9ddee0c47149947c096f3fb56cbe8869186eea8af79ed4bd` |
| `tests/test_increment16c8f_db.py` | `95cf63b05a2574dcc55bc47c1940ff53cec35927f1575830995e30f835b2cb65` |
| `tests/review_mutants.py` | `4823784159b7514fd65b5fce3e7438111410b7f1c806af29ff7ca885cae4d91b` |
| `tests/README.md` | `1ebec74a4e5aae04f6b959443758bc378efc1e2d03a420aa8d5af5c4c8a7ba55` |
