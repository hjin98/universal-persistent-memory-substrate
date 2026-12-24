# UPMS increment 16c: full-size scaling study: integration check

- Date: 24 December 2026. Author: Claude (Opus 5.6), as integrator. Same model family as the author of the study, so this is **not an independent review**. No case is counted as closed, and **no figure here is acceptance evidence**.
- Subject: `UPMS_Increment_16c_Full_Size_Scaling_2026-12-24.md`, on commit 7d804a4. `src` and `tools` are unchanged. The report is kept as it was written. Where this record says more, it is the later one.

## The findings, checked against the source and the texts

**F-FS7-01 (product, scaling). Confirmed by reading.** `_remaining` in `src/upms/deletion.py` selects every live record of the scope, and `_descendants` tests every record of the tenant, on each request. The timing was not repeated here. The repair goes to Codex. It must keep the exact purge set and the exact test for a bulk deletion.

**F-FS7-02 (text). The code does what the report says.** The unexplored parts are counted inside the search's own deadline, and a stop makes the answer `budget_limited`. Whether such an answer satisfies T159 is a question for the evidence text.

**F-FS7-03 (text and fixture, not a product defect).** D4 §9.1 asks for character trigrams of the normalized text for `und` and for every language without its own analyzer. It makes no exception for spaces. F-ENV's large records are almost all spaces, so their index is large by construction. Real text would give another figure. For the next D4 revision: whether runs of spaces need entries. For the evidence: whether F-ENV should hold text.

**F-FS7-04 (text, T145).** As written, the case cannot be run. D2 1.18 §9.4 asks for "sampled plans" and fixes no size; the size comes from the evidence row alone.

**F-FS7-05 (test, repaired).** The old test of the simulated year passed although its yearly re-index and its embedding change never finished. Both now run to the end, and the test checks that each step makes progress.

**F-FS7-06 (test, open).** The rebuild in T168 ends long before the last purge. The case asks for a rebuild beside the deletions.

**The size of T97** is 100,000 events in the year (Amendment 4 point 6). The request for this study said "a month"; that was my error, and the study corrects it.

## What the rule says today

Workplan candidate 4 closes every deterministic case of evidence §§3 and 4 at increment 16. It moves only W-27 and N-27 (latency over F-ENV) to increment 20. The evidence fixes F-ENV at 100,000 records and 10 GiB. So the full sizes belong to increment 16 until the owner decides otherwise. That decision is open.

## Tests, run with real Unix sockets

At the default sizes, split into 103 independent parts: 282 tests, 281 passed, 1 skipped, none failed. No log scan found payload.
- The modules are the four that the study changes, and three that use the changed helpers or sizes (`test_increment11c_db`, `test_increment16c6a_db`, `test_increment16c8b`).
- Skipped: `PeerUidProcesses`, which needs a second system user. It was skipped before as well.
- The three older mutants of the Q4-1 process tests fail at the assertions of the tests that they name.

**Reading.** I read every change to the tests. Default sizes are as before, except that T97's year now does all its re-indexing. 2,283 mutant definitions, 0 invalid anchors. The 12 mutants that name the changed tests were run by the author, not again here.

The whole suite was **not** run on this tree.
