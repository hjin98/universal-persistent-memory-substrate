# UPMS increment 16c: closure tests, part 6 (TE-02, O4, T149, Q4-1, W-26): integration check

- Date: 24 December 2026. Author: Claude (Opus 5.6), as integrator. Same model family as the author of the tests, so this is **not an independent review**, and no case is counted as closed.
- Subject: `UPMS_Increment_16c_Closure_Tests_6_Report_2026-12-24.md`, on commit 3c4d14e. `src` and `tools` are unchanged.
- The report is kept as it was written. Where this record says more, it is the later one. The hashes in the report are those of the hand-over; three test files and `tests/README.md` changed after it, as stated below.

## Two product defects, and their tests held back

I confirmed both by reading the source and the ratified text. The repairs go to Codex. Until then **TE-02 and T60 are not met**.

**F-CT6-01 (low).** The text of a key offer names revision, author and key, but neither kind nor status. The JSON has both. `offer_result` in `src/upms/coordination.py` builds that text. The test, in `test_increment16c8d_db.StatusSurvives` (it needs `import re`):

```python
    def test_TE_02_the_text_of_a_key_offer_names_kind_and_status_too(self):
        # F-CT6-01: fails until the product's text rendering of an offer carries both.
        _, _, owned, size, retry = self.retried_offer()
        text = retry(size)[2]
        for revision, who in owned.items():
            row, = [row for row in text.splitlines() if revision in row]
            self.assertIn(who, row)
            self.assertTrue({"commitment", "open"} <= set(re.findall(r"\w+", row)),
                            "the offer's text names no kind and status")
```

**F-CT6-02 (low).** D4 §10.5 says that `processing.unprocessed` names the languages served by n-grams only. `search.py` gives only a number. Row C-10.5-10 is marked covered in the evidence, but the older tests check the number only. The test, in `test_increment16c6a_db.CoverageConditions`:

```python
    def test_T60_the_answer_names_the_languages_that_n_grams_alone_serve(self):
        # F-CT6-02: fails until ``processing.unprocessed`` names them (D4 §10.5). Today it holds a number.
        korean = "설명을 확인합니다"
        self.put(korean, ((korean, "ko", "Hang"),))
        self.build()
        answer = self.asked("확인합니다")
        self.assertGreater(answer.n_gram_only, 0)
        self.assertIn('"ko"', json.dumps(answer.result["coverage"]["processing"]["unprocessed"]),
                      "the coverage names no language that only n-grams serve")
```

## F-CT6-03: cause found, test repaired

The BK-4 test failed once with `release_revoked`.
- **Cause.** Text captured while a scope is contained waits for its language detection. The owner's review lets that detection run. It publishes with a barrier, and a barrier revokes an answer that is committed but not yet sent (D4 §13.2). The test read the scope at that moment.
- **Shown by** forcing that order: the detection's barrier was made to commit between the answer's commit and its send. The test then failed at the same line with the same code.
- **The product is right.** The test now waits until the two texts that it captured in the contained scope are no longer waiting. It passes four times out of four, run together, and also with the forced order.
- The repair covers this test only. I did not search the other restore tests for the same race.

## The other pieces

- **Q4-1 (F-CT5B-01, now closed as a finding).** The database's clock passes `execute_at`; no test of Q4-1 rewrites the column. Five tests of other cases still do, and `tests/README.md` names them.
- **T149.** The product sees a compaction as one more call in the same session. That the real client keeps its session key is I-1 and stays uncovered.
- **O4.** "Archived" cannot be built in this slice (D4 §10.1). The test checks that a request for archived records is refused.
- **W-26.** The structural test reads the names of tools, commands, operations, tables, columns and configuration keys. A new field in an existing answer would still be missed. F-W26-01 stays open.

## Tests, run with real Unix sockets

Without the two held-back tests, split into 104 independent parts: 266 tests, 265 passed, 1 skipped, none failed. No log scan found payload.
- The modules are the nine that part 6 changes, and two that use the changed clock helper (`test_increment16c8c_db`, `test_bulk_delay_db`). They include the process tests of Q4-1, which the author could not run.
- Skipped: `PeerUidProcesses`, which needs a second system user. It was skipped before as well.
- The three older mutants of the Q4-1 process tests (`c16c8f_q41_*`) need Unix sockets. Each fails at an assertion of the test that it names.
- The repaired BK-4 test ran here in its repaired form.

**Reading.** I read every change to the tests. The 21 new mutants were run by their author, not again here. 2,283 mutant definitions, 0 invalid anchors.

The whole suite was **not** run on this tree.

## Limits

- Open points in the texts, for the next D4 revision: whether an offer needs a `recorded` mark; whether `get_evidence` and `get_history` must say "interpretation, unconfirmed"; D4 §20 omits 11 commands that exist.
- Codex's check of parts 2 to 6 is due.
