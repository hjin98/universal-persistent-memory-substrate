# P31 · When a deletion waits an hour · 25 December 2026

SSDP 7.2.1 · D4 implementation. Author: Claude (AI). Base: the tree with 31 merged pieces. Authority: Amendment 10, draft 3, question 1 (D-221): D4 §12.6, reading R-12 and evidence row W-40. Section 3 of its record corrects another question and does not touch this piece. This text is a proposal until an outside reviewer has read it.

## 1. What the present program did

The W-40 tests were written first and run on the unchanged code. A second run added only the display of the delay, so that the tests reach the class itself.

| Case | Before | Now |
| --- | --- | --- |
| (a) rendering, (b) one note beside it | Right | Unchanged |
| (c) hidden record, answers | Right | Unchanged |
| (c) hidden record, statements | One more fetch per hundred hidden records | None for records that a tag or the owner withholds |
| (d) key entry | **Wrong:** a key entry counted as left, so the deletion ran at once | Waits |
| A rendering in another scope than its event | **Wrong:** only the scope of the targets was judged | Every touched scope is judged |
| Only a key entry is deleted, nothing else readable | **Wrong by reading:** it waited | Runs at once: "there is at least one" is not met |
| (e), (f) confirmation and re-delivery | Right for the class | Right for class and delay |
| Preview shows the delay | **Missing** | `delay_seconds`, 3600 or 0 |
| (g) unrelated note during the hour | **Wrong, now tried:** the deletion was cancelled at its hour | It runs at its time |

The cause of (g): one digest held the class together with targets, effects and rights. The controller compared that digest at the hour. A new note changed the class, so the digest differed.

## 2. What changed

All in `src/upms/deletion.py`, but for one line in `purge.py`. `lifecycle.py` needed nothing: deletions are scheduled in `deletion.Operation`.

- **Class.** For each scope where the deletion removes a readable event, checkpoint, rendering or coordination record, the new function `_remains` asks whether another readable one stays. If in one scope none stays, the deletion is bulk.
- **Hidden records.** The database now leaves out what a tag or the owner withholds. `authz.readable` still decides about the rest.
- **Two digests.** `effect_digest` holds targets, effects and rights. `digest` holds `effect_digest` and the delay. Preview, re-delivery and confirmation compare `digest`. The hour compares `effect_digest`.
- **Token.** It carries `bulk` and `delay_seconds`. It also names the recorded preview, whose digest holds the delay.
- **A cancelled schedule** still gives a fresh preview, and that one is judged anew.

No migration, table or column was added. The column `deletion.effect_digest` existed and now holds what its name says.

**Upgrade.** `effect_digest` keeps the form that earlier bulk schedules hold. A probe compared the old and the new module on one deletion: the values are equal, so a schedule that waits during the upgrade goes on. A preview that was made before the upgrade and is not yet confirmed gets `preview_changed` once.

## 3. What is checked

`test_bulk_delay_db.WholeScopeBoundary` has ten tests, with the injected clock and the daemon's own controller:

- (a) to (g), with the class and delay in each preview, and the confirmation that follows it.
- For (c): the replies to preview, confirmation and cancellation are equal with and without the hidden record. Identities and tokens are left out of the comparison.
- For (g), the other side: a new note that cites the target, or another session grant, still cancels. The fresh preview states the new class, and its token works.
- Checkpoints and coordination records count as left. Every touched scope counts, also when the preview has no room for the rendering.
- A program with another delay refuses the old preview by reference and by token.

`test_deletion.DeletionCase` has two more tests: 350 further hidden records add no statement (counted in the PostgreSQL protocol trace), and the original of a redaction is not left.

**One old test was rewritten.** `test_T168_hidden_population_and_survivor_after_two_fetches` used tagged records to fill two fetches. The database now drops those. The test uses renderings of a hidden source instead, and its mutant `p14_first_fetch_only` still fails. Two helpers moved from `DeletionCase` to `DeletionFixture`.

## 4. Mutants

Twelve new ones, `p31_`. Each fails at an intended assertion. Nine older ones had their anchors adapted, because the code under them moved. Eight of the nine were run again and fail as intended. `c16c8f_q41_barrier_skips_current_grant` was not run: its test needs Unix sockets.

`p4_deleted_record_remains` **survived** its old test. It survived there before this piece too: I ran it on the old code. It now names the new test of a redacted original, and fails there. All anchors are valid.

## 5. Runs

TCP on 127.0.0.1, nice 19. Logs: the piece's log folder.

| Module | Result |
| --- | --- |
| `test_bulk_delay_db.WholeScopeBoundary` | 10 pass |
| `test_bulk_delay_db.Classification`, `WholeScope`; `test_increment16c5_round1` | 16 run, 2 skipped, pass |
| `test_bulk_delay_db.ThousandEvents` | pass, 1,779 s under load |
| `test_deletion` | 50 pass; the redaction test was added later and passes alone |
| `test_lifecycle` | 24 run, 2 skipped, pass |
| `test_increment11c_db`, `test_archive_ops`, `test_increment16c5_round2`, `test_increment16c7_db` | 40, 36, 8 and 14 pass |
| `test_increment16c5_db` | 23 run, 4 skipped, pass |
| `test_increment16c8b_db` | 91 run, 16 skipped, pass |
| `test_increment16c8a_db` | 33 run, 5 skipped, **1 error**: the sandbox refuses a Unix socket (`test_S6_offsite_*`) |
| `test_increment16b_db`, `test_increment16b` | 63 run, 1 skipped, **5 fail**: the same 5 fail with the old `deletion.py` and `purge.py` |
| `test_restore_assembly` | 51 run, **31 skipped**, pass |
| `test_increment16c6c_db` | 85 run, 23 skipped, **2 errors**: the sandbox refuses a Unix socket (`RoundTwoMirror`) |

**To be run outside, with Unix sockets:** `test_increment16c8f_db` (pending barriers at start-up), `test_restore_assembly`, `test_increment16c8a_db.RetiredNamesMirror`, `test_increment16c6c_db.RoundTwoMirror`, `test_increment16b.HostWiring`, and the mutant `c16c8f_q41_barrier_skips_current_grant`.

## 6. What stays open

- **A smaller trace of hidden records.** A rendering without a tag, whose source or link is hidden, passes the first filter. `_readable` drops it with one set query per hundred such renderings. So one more statement can still depend on hidden records. To avoid it, the rights rule would have to stand in SQL a second time. I did not do that.
- **Time.** The database still reads the hidden rows of the scope. No index leads to the readable ones only. The time therefore still grows with the scope. I made no timing measurement.
- **A shared temporary folder.** `$TMPDIR` is shared with the other pieces. I first put a comparison copy into `$TMPDIR/base`, and another process removed it. I repeated that comparison in a private folder; the result is the one in section 5.
- **The name `delay_seconds`** is mine. The text asks for the delay and names no field.
- **The command `upms delete`** still prints its own sentence "for one hour". It is true today.
- **A rendering in a second scope** was put there by SQL in the test. `add_rendering` takes a scope argument, but I did not drive that path.
- **Copies beyond the preview's room.** To judge all scopes, the program now checks every readable rendering, also those the preview does not list. This costs time only when a preview has more than 1,000 entries.

## 7. The questions of the common rules

- **Findings.** The table in section 1. No SERIOUS CHALLENGE: the text could be met as written.
- **Null envelope.** This work ran tests and mutants, which can serve as gate evidence. Examined: classification, preview, re-delivery, confirmation, the hour and hidden records, on small stores over TCP. Not examined: Unix-socket processes, restores that carry a waiting schedule made by this version, load, timing, and a real second person.
- **Variants.** One product design was built. On paper I compared it with a flag that repeats the judgement as confirmed; I chose two digests because they also bind the delay. Test fixtures were changed after seeing failures: the second scope three times, the protocol trace three times, the rewritten T168 test twice. The expected results did not change. Lower bound: eight revisions. No held-out data.
- **D1/D2.** The test for hidden records leans on D1 F-46.2, as the existing code and tests quote it. I did not open D1 itself and did not search for recorded tensions against it. No D2 authority was used.

## 8. Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/deletion.py` | `6148ebfa1accd360cb07d9ed989a00cb1b8638f7a6b669aa5134685b361ea21b` |
| `src/upms/purge.py` | `ef8134c53f433833fb8242c9a26c719ece49ed7bd3eb5ca368489906b3f4747d` |
| `src/upms/README.md` | `2ccdd8f607002c5387fd01f7a9c926ce2652683c6dac684c560aed01fc90d8b7` |
| `tests/test_bulk_delay_db.py` | `d9ea589553a3d0c7e82fa142d4521d2b1722c8038de0c0cbc218ef3eb8420f67` |
| `tests/test_deletion.py` | `bc113adb0b5c266317d1938f10fc7c1425e8cc7b1d347bd75f0da8c32eac5205` |
| `tests/review_mutants.py` | `e0ffb3f2468edc5306aa33430464136355551b7cf9a668a3489fd15078e959ed` |
| `tests/README.md` | `b60ed03b017ec0e68a94cc83c78f39509683dd2b8d8daf226e25c6473f69d500` |
