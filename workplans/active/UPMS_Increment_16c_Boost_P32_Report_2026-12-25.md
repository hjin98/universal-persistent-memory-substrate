# Increment 16c, piece P32: the checkpoint and the overview

Date: 25 December 2026. Implementer: Claude (Opus 5.6). Not independently reviewed yet.
Texts: Amendment 10 (D-221), question 4 and defaults a, b and c (D4 §§11.1, 12.2; W-47 to W-51); Amendment 9 (D-220), A19 (W-44); D4 §§9.6, 11.2, 11.3. Added by the coordinator during the work: F-B19-01, F-B19-04, F-B19-05 and the part of F-B19-02 that is in `overview.py` (`UPMS_Increment_16c_Boost_P27_P28_Sol_Review_2026-12-25.md`).

## Result

| Subject | Outcome |
|---|---|
| Continuing a task | It took the newest checkpoint of the task only if the reader had written it. Now it takes the latest one that the reader may read and that is not suppressed, by any author, for the checkpoint shown and for the changes since. |
| Start of the overview | It looked for the reader's own checkpoint only among the newest of each task, so a colleague's newer one hid it. Now it is the last one that the reader's principal wrote. A line `overlay_start` names it, its task and its time. |
| Overview with a `task_ref` | The argument names the task's token allowance, but it also chose the start. It no longer does. |
| Hidden checkpoint | It changes no line, count or start. An agent session gets the fixed line once in every answer; the owner does not get it. |
| a, grant changes | The program did this already, in both places. Only tests were added. |
| b, earlier changes | Exact count without a checkpoint. With one it is `null`, and the text says "not counted". It was 0. |
| c, text and data | The text of a hub line now repeats key, time, precision of the time, and the kinds of change. A checkpoint line has its commit time. |
| W-44, mixed events | The program did this already. Only a test was added. |
| F-B19-01 | Repaired for the hub. Every line that omits sources has a token that starts after the last source named. |
| F-B19-02, overview part | The key of the hub is dropped before the file of an event is read, and asked for again afterwards. |
| F-B19-04, -05 | Each discarded partial answer is checked. The unused search cursor is gone from the source walk. |

## How the checkpoint is chosen

`checkpoint.latest_rows` reads the checkpoint rows of the scopes once. It makes one descending history for each task and one of the reader's own checkpoints. The next rows of all undecided histories are judged with one set query (`prefetch` of P27). The step doubles, so a task with many hidden checkpoints does not ask many times. The task's state and the context are derived after the choice.

## Readings to check

1. **Scopes.** "For any task and in any session" says nothing of scopes. The start is chosen among the scopes that the answer shows. An L1 page of one scope can therefore start earlier than the reader's last checkpoint in another scope. It then lists more, never less.
2. **`get_context` without a task.** It follows the rule of the overview. It leads with the latest readable checkpoint of the task of the reader's last checkpoint, and searches with that objective.
3. **Index layer.** §10.8 gives titles, handles, status and counts there. The new line names checkpoint, task and time at each layer. Keys and times of other lines stay out of the index data, and so out of its text.
4. **Locators.** They keep `kind` (the channel, as the source) and `time_precision` (part of the time). Nothing else beyond what every line has.
5. **`expand`.** The text of a single expanded record does not repeat its key. The amended sentence is about hub lines. With the key twice, a record with a very long key no longer fitted its page.
6. **A second person.** The text says what the owner and what a session sees of grant changes. It says nothing of another person without a session. The slice has one person, so nothing was built.

## Left open

- `get_context` with a `task_ref` looks for the task in the session's home scope only, as before. `save_checkpoint` accepts another scope. Such a task is not continued. Neither amendment speaks of it.
- `expand` of a coordination record names eight sources and counts the rest. Its operation accepts no page token for such a record; that is in `daemon.py`, which was closed to this piece. The hub's token reaches all of them.
- `checkpoint.latest` is used by tests only. It returns nothing if the newest checkpoint is hidden, which is not the new rule. It was left alone.
- The exact count of earlier changes reads every change since the first. With a long history the 200 ms end first and the page is partial, as before.
- F-B19-02 names more places where a key waits for a disk (index jobs, capture, lifecycle). They are not in this piece.

## Measurements

Synthetic records, shared host with a load of 17 to 20. `scratch/p32_probe.py`.

**Choosing the checkpoints**, old and new code in turn on the same snapshot, 15 rounds, medians. The newest checkpoint of every fourth task is hidden. Both gave the same answers.

| Tasks, checkpoints | Statements old / new | Wall ms old / new | Processor ms old / new |
|---|---|---|---|
| 10, 20 | 152 / 7 | 21.7 / 4.3 | 15.6 / 1.5 |
| 40, 140 | 591 / 7 | 75.9 / 4.6 | 54.4 / 2.1 |
| 100, 380 | 1476 / 7 | 205.6 / 8.5 | 146.4 / 4.5 |

With 100 tasks the old choice alone used up the 200 ms.

**Tokens of a whole overview walk.** Records are added on new keys: 4, then 12 more on one key, then 30 more on one key. In the last two rows 12 and 42 lines omit sources. "No token" is the new code with the source token on lines of more than 64 sources only. The stores were built separately, so differences of a few percent are noise.

| Records, view | Before: pages, tokens | New, no token | New |
|---|---|---|---|
| 4, L0 excerpt | 6, 8,011 | 7, 9,122 | 7, 9,307 |
| 4, L1 excerpt | 2, 4,996 | 2, 5,397 | 2, 5,607 |
| 16, L0 excerpt | 22, 30,696 | 23, 29,803 | 23, 31,675 |
| 16, L1 excerpt | 15, 30,883 | 15, 32,483 | 15, 34,415 |
| 46, L0 excerpt | 59, 84,563 | 62, 81,198 | 63, 87,699 |
| 46, L1 excerpt | 47, 96,420 | 48, 101,110 | 48, 107,369 |

- The source token costs at most one page more and 6 to 8 percent more tokens on the four walks that have such lines. Every page still fits.
- The fixed line and the longer text cost about 1,100 tokens on a small L0 walk (14 percent) and 400 on L1 (8 percent). One old test of suppression ran out of its task allowance through this. It now has a larger one.

## Tests

- New in `test_overview`: W-47, W-48, W-49, W-50, W-44, the key of the hub and the file (F-B19-02), and the number of steps of the choice.
- W-51 is in `test_overview_replay_db`: the text of every line of the rich memory is compared with its data. The reference model there had left four points open that Amendment 10 now decides (whose checkpoint, a withheld one, the count beside a checkpoint, a foreign grant). It now follows the text, and its comparison demands them.
- F-B19-01: the test that asked for no token at 64 sources is replaced. Lines of 8, 9, 64 and 65 sources are read to the end. A walk through the real service reads the 13 sources of each of twelve lines. It ends with a refusal once one source is withdrawn.
- **The other author in W-48 is a rewritten row.** The slice allows one human, so the test changes the author and owner of a saved checkpoint in the database.
- The hidden checkpoint of W-47 gets its tag by a direct change of the row, as an older test does. For "the owner sees the task closed" the test defines who satisfies that tag, because the product defines no tag yet.
- Changed old tests: the overview with a `task_ref` (`test_V28_OVL_1_…` expected the old start), the text of a checkpoint (its time), counts of leading lines, a larger allowance in one suppression test, and fixtures without a time.

## Runs

All on the final product code; logs in `logs/boost/P32` of the development folder.

| Modules | Result |
|---|---|
| `test_overview`, `test_overview_replay_db` | 60 pass |
| `test_increment16c8d_db` | 28 of 29 pass; the one failure was the old text of a checkpoint without its time. Corrected; its class then passed (2) |
| `test_increment16c6a_db` | 78 pass |
| `test_increment16c7_db`, `test_coordination` | 34 pass |
| `test_lifecycle` | 24 run, 2 skipped, 1 failure (the allowance, above). Corrected; its class then passed (7) |
| `test_increment11e_db` and its three repair modules | 52 pass |
| `test_session_capture` | 39 run, 1 skipped, no failure |
| `test_increment11c_db`, `test_increment16c8a_db` | 73 run, 5 skipped, 1 error: `RetiredNamesMirror` needs a Unix socket |
| `test_deletion`, `test_archive_ops` | 85 pass |
| `test_increment16b_db`, `test_increment16c8e_db`, `ArchiveRoundTrip` | 45 run, 8 skipped, no failure |
| `test_increment16c8b_db` | 91 run, 16 skipped, no failure |
| `test_increment16c8c_db` | 36 run, 2 skipped. All failures were in `ContextShares`. After its fixtures were corrected, 4 of its 7 tests pass and 3 fail as below |

**Seven failures that this piece did not cause.** In `test_increment16c8c_db.ContextShares`, three tests fail in seven cases. The same seven fail, with the same assertions, on the source before this piece. They take the first measurement of a page for its fixed part. The packer now measures a trial of the first hit before that. As I read it, the tests are out of date and the packer is right, but I did not prove it. So the split of a page between hub and hits is not freshly shown for the new line sizes in these three tests. The other four of the class pass.

Not run: the full suite, `test_restore_assembly`, `test_serving_exclusion_db`, `test_replica`, `test_upgrade_serving`, and everything that needs a Unix socket. Please run `test_increment16c8a_db.RetiredNamesMirror` outside the sandbox.

**Mutants.** 21 with the prefix `p32_`; all fail at an assertion of their test. Two first failed with a `KeyError`; the tests now compare instead. Three older mutants got new anchors and still fail. `p27_token_on_every_long_line` is removed: it demanded what F-B19-01 calls the defect. All 2,786 anchors are valid.

## The four questions

- **Findings.** The seven older failures above. `expand` gives no way to sources after the eighth (needs `daemon.py`). A task saved in another scope is not continued. No SERIOUS CHALLENGE. I started no agents.
- **Realized results.** Yes: the runs, mutants and measurements above, on synthetic records. Not examined: a store of real size, a quiet host, several people, the full suite, Unix-socket tests, the 200 ms with a long history of changes.
- **Variants.** Yes. Two forms of the choice (old and new) and three of the page (before, without and with the source token) were measured on the same kind of synthetic data; nothing was held out. The new forms were kept because the texts ask for them, not for their numbers. After seeing results I changed one thing in the product (the key left out of the text of `expand`) and at least eight tests or fixtures. This is a lower bound.
- **D1 and D2.** No judgment here rests on them. I did not search them for tensions.

## Files outside the tree

Before the rule about the shared temporary folder arrived, I had put these there, all my own: `p32_base_src`, `p32_notoken`, `p32_basetree`, `mutwork`, `edit.py`, `two.sh`, `muts.sh`, `pages.sh`. I deleted nothing there but earlier copies of the second and third. They can go. `edit.py` and `mutwork` have general names; I did not look before writing whether another piece used them.

## Changed files, SHA-256

- `src/upms/checkpoint.py` — `d1916e34ed3488eaf8f784af8ed336e3d263b1664015b608777c8ee61be53d69`
- `src/upms/overview.py` — `cb8303a95bc931246041f8fedcdb7bf4c02403eae3c07b1fc86c1c9ed4a10bbf`
- `src/upms/README.md` — `5fe8604430c99fe5059075065be7d79d0b7047295ac0083afe148d33c85f7aee`
- `tests/test_overview.py` — `70a79b78e5a02ab8777d544a0f4ca9c2fa8064400f6331a438974c3b713b2820`
- `tests/test_overview_replay_db.py` — `8532ee66ebca93b4f4e53be175166c09dda21e4549de1b63904cbf008590e284`
- `tests/reference_overview.py` — `0aef6b5001d569f84cc98848eb59ad1fec725fc25d1e2231ef47581cbda25e8f`
- `tests/test_increment16c6a_db.py` — `89854844b6a7ac5c1a6b4d8d87d344880e333c3d7bac3e8e61ff3c76a5db24a5`
- `tests/test_increment16c8c_db.py` — `ca34cff6a079e7b2b1766cc4902ae9eed667160449e41fe2631b2ef1ea60eb47`
- `tests/test_increment16c8d_db.py` — `7000b1a770780f95b9293b31d704ad96b57d1983bfd82016f9530c6cba324dda`
- `tests/test_contained_restore_db.py` — `00afdc11392cdf8bdd0642989904e042db513002eed747d98b36503d97b290f7`
- `tests/test_lifecycle.py` — `981ba93eec8cdb5295377404346649ae3063232b0fa612d71239dc6e20991c8b`
- `tests/review_mutants.py` — `5a286d12eb1bcff86df4ae8a5cb2062c2c5b187e4f56e0f43c65149c68f8e6df`
- `tests/README.md` — `4ef5e179d48941248a5370d96aa52160c5196d9baa94d116e117e288b66f2060`
- `scratch/p32_probe.py` — `3123381569b00ebeb431eb366048564076e9a68f92ba0007ad3956b4fcdf108f`
