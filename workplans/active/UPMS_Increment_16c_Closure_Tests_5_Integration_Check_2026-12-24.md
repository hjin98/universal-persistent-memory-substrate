# UPMS increment 16c: closure tests, part 5 (Amendment 6): integration check

- Date: 24 December 2026. Author: Claude (Opus 5.6), as integrator. Same model family as the authors of the tests, so this is **not an independent review**, and no case is counted as closed.
- Subjects: `UPMS_Increment_16c_Closure_Tests_5A_Report_2026-12-24.md` (V-60, CM-1, CM-6, T17, W-23, V-3, T55) and `UPMS_Increment_16c_Closure_Tests_5B_Report_2026-12-24.md` (Q4-1 (c), Q4-5, BK-2), both on commit 0721a6c. They follow Amendment 6 (D-216). `src` and `tools` are unchanged.
- The reports are kept as they were written. Where this record says more, it is the later one. The hashes in the reports are those of the hand-over.

## What is committed, and what is held back

- Both parts are merged onto 3764498. They share two files, `tests/README.md` and `tests/review_mutants.py`; every added line of both is there. 2,262 mutant definitions, 0 invalid anchors.
- **Held back:** `CaptureTime.test_V3_a_clock_change_in_the_database_zone_leaves_168_hours`. It fails, and it should: it shows F-CT5A-01. It goes in with the repair. Its text (`at_the_cutoff` is in the committed file):

```python
    def test_V3_a_clock_change_in_the_database_zone_leaves_168_hours(self):
        (database,), = self.sql("SELECT current_database()")
        zone = sql.SQL("ALTER DATABASE {} SET timezone TO 'America/New_York'").format(sql.Identifier(database))
        reset = sql.SQL("ALTER DATABASE {} RESET timezone").format(sql.Identifier(database))
        self.sql(zone)
        self.addCleanup(self.sql, reset)
        # New York's week before the first cut has 169 hours, the one before the second 167.
        for cut in (datetime(2026, 11, 4, 12, tzinfo=timezone.utc), datetime(2027, 3, 17, 12, tzinfo=timezone.utc)):
            with self.subTest(cut=cut.isoformat()):
                before, recent, lines, stored = self.at_the_cutoff(cut)
                self.assertEqual((recent.keys() - lines.keys(), before.keys() & lines.keys()), (set(), set()),
                                 "served overview")
                self.assertEqual((recent.keys() - stored, before.keys() & stored), (set(), set()), "stored projection")
```

- One comment was rewrapped, and the README line about the failing test now says that V-3 is not complete.

## Tests, run with real Unix sockets

On the merged tree, without the held-back test, split into 85 independent parts: 211 tests, 209 passed, 2 skipped, none failed. The log scan found no payload in any part.
- The modules are all six that part 5 changes (`test_increment16c5_db`, `16c6b_db`, `16c8a_db`, `16c8b_db`, `16c8c_db`, `16c8f_db`), the new `test_stalled_upload_db`, and two that use the changed helpers (`test_overview_replay_db`, `test_contained_restore_db`).
- The process tests of Q4-1 (c), which the author of 5B could not run, are among them and pass.
- Skipped: BK-2's full ten minutes, which their author ran, and `PeerUidProcesses`, which this host does not allow and which was skipped before as well.
- The three older mutants of the Q4-1 process tests (`c16c8f_q41_*`) also need Unix sockets. Each fails at an assertion of the test that it names.

The whole suite was **not** run again on this tree.

**Reading.** I read every change to the tests and every new or changed mutant of both parts. The 31 new mutants were run by their authors, not again here.

## The findings of part 5

**F-CT5A-01 (product, low, open).** Confirmed by reading: `_project_events` in `src/upms/overview.py` uses `interval '7 days'` twice, and PostgreSQL reckons that in the session's time zone. The stored overview is an hour off across a clock change, if the database runs in a zone that has one. The served overview is right. The repair goes to Codex with the other open product findings. Until then **V-3 is not met**.

**F-CT5A-02 (raised as a Serious Challenge to W-23).** The word "部署" is written alike in both Chinese scripts, so the splitter cannot call it zh-Hans.
- My reading, for the outside reviewer to check: the case asks for a record that **is** zh-Hans, and the owner's correction (D4 §12.3) is the product's own way to say so. The splitter and the analyzer in the test are the real ones. So the case is met as tested, and D4 §9.1 is not contradicted: it names `zh` with script `Hans`, and leaves everything else to n-grams.
- What remains is a weakness for users, not of the test. A short Chinese note whose characters both scripts share is not found exactly by a two-character word. The answer reports the span as skipped. This belongs in the next revision of D4 §§8.3 and 9.1, and in the retrieval bench.

**F-CT5A-03 (raised as a Serious Challenge to point 2 of Amendment 6).** `explain_access` carries its result inside the envelope. Point 2 gives `detail: null` to an envelope alone, and CM-6 gives this read `index`.
- With room, the tests ask for the layer. That follows the same point 2: "a read that releases a layer states it", and this read is in the layer table. At a zero allowance the tests accept either.
- The next revision of D4 §10.8 needs one sentence for this read. Until then that one combination is not decided by any test.

**F-CT5B-01 (tests).** The other branches of Q4-1 still make a deletion due with SQL, before its entry exists. Evidence §1 offers a clock for due dates. **Open**; to be changed before Codex's closing check, or put to it as it is.

## Limits

- BK-2's full run (600 captures in 600 s, the slowest answered after 202 ms) was made by its author over TCP, with the captures entering at the daemon's request handler. The upload is held before its first byte. The remote is rclone's local backend.
- The timing of D4 §13.2 with the larger search answers of point 7 is not measured.
- Codex's check of parts 1 to 5 is due.
