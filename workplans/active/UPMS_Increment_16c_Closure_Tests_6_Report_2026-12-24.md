# UPMS increment 16c: closure tests, part 6 (TE-02, O4, T149, Q4-1, W-26)

- Date: 24 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Method: SSDP 7.2.1. Base: export of commit 3c4d14e.
- Case texts: core 6.34, annex 6.32, D4 0.85 and evidence 1.89 with Amendments 1 to 6 (the last is D-216).
- Only tests, the mutant list, `tests/README.md` and this report changed. `src` and `tools` are identical to 3c4d14e, compared file by file.

## Result in short

| Case | The gap was real? | State |
| --- | --- | --- |
| TE-02, retried results | Yes | JSON passes. **The text of a key offer fails: F-CT6-01** |
| TE-02, archive round trip | Yes | Passes |
| O4 | Yes | Passes for every state that this slice can have. **The languages are not named: F-CT6-02** |
| T149 | Partly. CM-2's test covers a resume, by `search` only | Passes at the product's boundary. A real compaction stays uncovered |
| Q4-1 | Yes, and four more test classes shared the helper | In-process tests pass. **The three process tests are changed but not run.** They need Unix sockets |
| W-26 | Yes | Passes. F-W26-01 stays open |

**Two tests fail on purpose.** Each waits for a product repair and says so in a comment.

## What each case checks now

**TE-02, retried results** (`StatusSurvives` in `tests/test_increment16c8d_db.py`).
- A key offer over six open commitments is asked for again with the same request. One record was put under embargo after the first offer. It is neither shown nor counted.
- A confirmation whose preview changed is retried. Each unit keeps its effect and its kind.
- Both run at the exact size of the answer, where one page suffices, and at one token less, where the answer pages. The pages together hold the same rows and marks.

**TE-02, archive round trip** (`ArchiveRoundTrip` in `tests/test_contained_restore_db.py`).
- A `recorded` decision, a fulfilled commitment, an unconfirmed interpretation and a checkpoint are read by `search`, `expand`, `get_overview` and `get_context`. The same assertions run before the archive and after the machine is lost, restored, acknowledged and reviewed. They cover JSON and text.
- On the restored instance, `search` pages at one token below its size. `expand` of one decision gives the envelope only, with the call that recovers it.

**O4** (`CoverageConditions` in `tests/test_increment16c6a_db.py`). One instance goes through all states. A complete search that finds nothing is the control, and it alone states absence.

| State | How it is built | Where it is reported |
| --- | --- | --- |
| Unprocessed | A record whose issue number nothing has extracted yet | Waiting spans; the skipped delta |
| Unindexed beyond the cap | The time for the delta ends before the record is read | The skipped delta, `work_budget` |
| Unavailable | The stored text is gone and no index holds it | `unavailable_parts` |
| Unstructured | A Korean record, served by n-grams | Found, and counted as n-gram only |
| Untraversed | A walk over relations cut at four | `ancestry_coverage: truncated` |
| Unscreened | Two opposite commitments under different keys | The overview's coverage sentence |
| Archived | Not possible: this slice archives nothing (D4 §10.1) | `archive_included` is false; a request for archived records is refused |

**T149** (`test_T149_*` in `tests/test_increment16c8b_db.py`).
- The texts: annex R9 item 4 and D4 §10.9 say that every response carries the spans it cites. D4 §4.3 says that a compaction keeps the session. The client sends no signal, so to the product a compaction is one more call in the same session. A resume is a new connection with the same session key.
- `search`, `expand` (excerpt and full) and `get_history` are asked first, again in the same session, and again after a resume. Each answer holds the source's text, has its own release record that names the source, and mentions no earlier release.

**Q4-1.** The helper that made a deletion due now moves the injected database clock to one second after `execute_at`. No stored time is rewritten.
- In one process: `LargeDeletion`, `RestoreParts`, and the classes that borrow its helper (`ScheduledDeletion`, and three restore classes of `test_increment16c8b_db`). In `ScheduledDeletion` the restored database gets the clock too, because its own clock would lie an hour back.
- Process tests: with the daemon stopped, the clock is installed in the instance's database. The test checks that the deletion was not due before, is due after, and has the same `execute_at`.

**W-26** (`test_S8_W26_*` in `tests/test_increment16c8a.py`). It replaces the search for 14 strings.
- It reads the MCP tools with their arguments and values, the commands and options from the real parser, the daemon operations, every name in the migrations (tables, columns, allowed values), and the configuration keys.
- It compares them with word stems for 13 of D1 §11's 16 surfaces. Of the other three, two are accepted by D-123 and one is F-W26-01.
- The tools must equal D4 §19, and the coordination kinds D4 §5.2. The commands must equal D4 §20 and 11 named others. So a new surface under any other name fails too. Decisions may store `reported` and `recorded` only.

## What stays uncovered

- **T149:** that the real client keeps its session key when it compacts, and that its next request then reaches UPMS. That is I-1.
- **Q4-1:** the three tests in `test_increment16c8f_db.RecoveryProcesses`. Run outside: `python -m tests test_increment16c8f_db`. I tried the clock step itself over TCP against a closed instance, and it worked. The mutants `c16c8f_q41_*` need the same run.
- **O4:** the delta is stopped by its time limit, not by 10,000 spans. The timing is simulated.
- **W-26:** a surface that hides in a new field of an existing answer, or a new daemon operation or table with a harmless name. No tool or command would lead to it.
- **TE-02:** the archive round trip checks no second bound for `get_overview` and `get_context`.

## Open points in the texts

- **F-W26-01** is unchanged: is the status `deleted` in a history one of D1's "deletion and withdrawal markers"?
- **Offers and `recorded`.** A key offer carries no `recorded` mark. D4 §11.1 asks for it on hub lines only. TE-02 names retried results without saying which marks an offer has.
- **Interpretations in the inspections.** `get_evidence` and `get_history` show a rendering by its kind and status, without the words "interpretation, unconfirmed". I found no clause that settles whether TE-02 wants them there.
- **Commands.** D4 §20 does not list 11 commands that exist, for example `evidence`, `expand` and `keys`. Other sections name their operations.

I saw no reason for a Serious Challenge.

## Findings

- **F-CT6-01 (product, TE-02).** The text of a key offer names revision, author and key, but neither kind nor status. The JSON has both. The cause is one line in `offer_result` of `src/upms/coordination.py`. It is the same kind of defect as F-A16C8-02, which was repaired for `get_context`. One can object that an offer holds only open records of the kind asked for. TE-02 makes no such exception. Owner: implementation.
- **F-CT6-02 (product, O4 and T60).** D4 §10.5 says that `processing.unprocessed` "names the languages served by n-grams only", and row C-10.5-10 repeats it. The product gives only a number, `n_gram_only_spans`. Row C-10.5-10 is marked covered, but the older tests check the number only. Owner: implementation.
- **F-CT6-03 (test evidence).** `test_BK4_contained_instance_…` failed once with `release_revoked`, in a run beside three other modules. It passed twice alone on this tree and three times on the base. I did not change that test, and I did not find the cause. A background barrier between commit and send would explain it; that is a guess.
- **F-CT6-04 (documentation, repaired).** `tests/README.md` said that no test changes `execute_at` with SQL. That was false. Five tests of other cases still do, and the README now names them.

## Runs

| Run (whole modules) | Result | Duration |
| --- | --- | --- |
| `test_increment16c8d_db` | 16 run, **1 failed on purpose** (F-CT6-01) | 145 s |
| `test_increment16c6a_db` | 71 run, **1 failed on purpose** (F-CT6-02) | 255 s |
| `test_contained_restore_db` | First run: 3 run, 1 failed (F-CT6-03). Two more runs: 3 passed each | 47 s |
| `test_increment16c8b_db` | 85 run, 16 skipped (Unix sockets), the rest passed | 356 s |
| `test_increment16c5_db` | 22 run, 3 skipped, the rest passed | 300 s |
| `test_increment16c5_round2` | 8 passed | 40 s |
| `test_increment16c8a` | 10 passed | 10 s |
| `test_bulk_delay_db` (uses the changed clock helper) | 5 passed | 594 s |
| `test_increment16c8f_db` | 17 run, **16 skipped** (Unix sockets) | 12 s |
| Anchor check | 2,283 definitions, 0 invalid | |

Several modules and the mutants ran side by side. The load average was between 6 and 8. I did not run the whole suite.

**Mutants.** 21 new, prefix `o6_`: six for TE-02, six for O4, one for T149, one for Q4-1, seven for W-26. All were caught, each at an intended assertion.
- `o6_te02_offer_drops_status` first removed the field and stopped the test with a `KeyError`. It now empties the field and fails at the assertion.
- `o6_te02_restore_loses_status` survived at first. It deleted the closing actions, but the status is stored with the commitment. It now resets that status and is caught.
- Older mutants of the changed Q4-1 tests, run again and caught: `c16c5_parts_as_pending`, `c16c5_large_barrier_loses_last_unit` (by the restore test), `c16c5_restore_loses_cancel`, `c16c5_r2_one_request_for_ever`, `o5_q41_void_row_decided_as_commit`.

## Required statements

- **Material findings:** F-CT6-01 to F-CT6-04. I launched no other agent.
- **Realized results.** I produced and ran the results above, on synthetic data and temporary databases. Examined: the five cases, their mutants and the modules listed. Not examined: Unix sockets, separate daemon processes, the real client, a real remote, the pilot host, the whole suite.
- **Variants.** Tests changed after I saw results, at least these times. The case text decided each time, and no expectation was loosened to pass, except as stated here:
  - TE-02 offer: four states. A larger fixture so that one token less pages; a label that no other test shares; the embargo after the first offer. Archive round trip: three states, each adding assertions.
  - O4: five states. A second waiting record, so that the clock stops before the target. A Korean word that n-grams can represent: the first one was reported as not representable. The reason for the unavailable delta is no longer fixed, because I had guessed its name. The overview now runs after the projection and is matched by its sources; before that, the check depended on timing.
  - T149, W-26: one state each. Q4-1: two states; the second gives the restored database the clock.
  - Two mutants were corrected, as said above. The O4 mutants ran again after the last change of that test.
- **Data.** All synthetic; none held out. This count is a lower bound, since small edits before a first run are not counted.
- **D1 and D2 tensions.** W-26 relies on D1 1.22 §11. The W-26 checklist records two tensions with it: SC-G0-01, raised by Codex (AI) and closed for three surfaces by the owner's D-123, and F-W26-01, raised by Claude (AI) and open. I took both from that checklist. My own search of `workplans/active` (this tree and the main checkout) and of `history/SEMANTIC_EVOLUTION.md`, for "SERIOUS CHALLENGE" together with D1 §11, matched D4 and evidence revisions, one Gate 0 review by Astra and that checklist. I did not read these hits, so a further tension could stand there. I did not search other branches or GitHub issues.

## Changed files

| File | SHA-256 |
| --- | --- |
| `tests/dbclock.py` | `b321a7c21bbb42a51f45d8c9d3b90aafc9e1cf0f886b7860fcf7340c7beeb20d` |
| `tests/README.md` | `509c54e8ee79032f5368f43e653b3ed441194ba5024577ab3254e3ef414e72ff` |
| `tests/review_mutants.py` | `668f5f7a8da8978445366578507321aa88df3ff6b17f40eac1e51ee1862d765c` |
| `tests/test_contained_restore_db.py` | `51bdf5641fe9dca13f185c0b1fd3f99b159b0110e9a1f7844f2e8bfd660cbe5d` |
| `tests/test_increment16c5_db.py` | `8980dc986b732cd723dfe9d108b120c1d58b2b2c88f57313ae9d47f6365a411b` |
| `tests/test_increment16c5_round2.py` | `7e475c1bd783e864130e4fe492e63e97be7ec0be9c354767ba6789ea4ff7d1d1` |
| `tests/test_increment16c6a_db.py` | `f3bf98eb2021e5fc3913f70bf1e22666d0b40aaae2797959303bda0f1b529533` |
| `tests/test_increment16c8a.py` | `ccbc518b7fe623a7484795b43c1592795d3c8cb44d312f267b5cd0bae6704f3e` |
| `tests/test_increment16c8b_db.py` | `f0f5e15f37ae706329116735f4babcf096bd045152ebc4d3121701411fc68f4b` |
| `tests/test_increment16c8d_db.py` | `fd88e783664be9b819be53def5289fa5db7215c9141a0959b5b99e0f4040c9a6` |
| `tests/test_increment16c8f_db.py` | `67942c2068ccc90c5b67bf5a75714dc218b511c75d5493a0f30ea440847c3166` |
