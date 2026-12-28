# Report on piece P57 (four gaps from the audit of the ratified texts)

26 December 2026 · SSDP 7.2.1 (no `protocol_version` assigned) · D4 · base F123 · by Claude (AI, Opus 5.6). Not independently reviewed; Codex reviews it later.
Authority: Amendments 12 (D-224), 14 (D-226), 17 (D-229) of D4 0.85 and evidence 1.89.

**Result:** gaps 3, 5, 8 and 9 are closed. Gap 4 is not built; section 2 hands over the choice. Product code: 23 net lines (`restore.py` +46 −25, `daemon.py` +2). No migration.

**For the lead:** one name needs your word. No text gives a code for a blocked main database after a restore is over. I use `payload_unavailable{reason: database}`: the code that the same check already gives for the key store and for files, with the word that Amendment 17 uses for the cause. This is a **proposed reading**, noted in I-50.

## 1. What changed

**Gap 3, the open fence without the log (§14.2 "The deadline", F-B55-10).** The new request's identity came only from two log entries. The main database holds the same facts:
- the committed resolution, found by its own request. The digest covers the position and the choice;
- the identity that it gave the new request, in the resolution's log entry or, if that cannot be read, in its sealed result;
- who asked the old request, in the row that the resolution closed.

`_reissued_fence` puts them together and looks for that request's committed row. It now runs for every log failure of a `--reissue`, also when nothing of the log can be read. The older way, through the log entry of the old request, is taken out. If the resolution's entry and its result are both closed, nothing names the request, and the log failure stays the answer.

**Gap 5, a database fault in `--reissue` (§14.4 step 3).** The owner now gets `payload_unavailable{reason: database}` on the same connection. Entry, hold and log stay as they were. An open fence still comes first. If the refusal cannot be recorded, the answer is `release_unavailable` alone (§13.1); this needs two lines in `daemon.py`, at the end of `_dispatch`, where P54X also works. A lost serving session still gives `fenced`.

**Gap 8, BK-10 (g).** `test_W66_resolution_commit_without_disposition_is_pending` goes on after both decisions. It blocks the opening of the resolution's own result, requires the delivery refusal, and then the original result.

**Gap 9, W-57.** `RulesOfASearch` has the row's three notes, the real tag of the query, and the bytes of all three. The hit that only another rule gives is the note tagged `en`. The `ko` note is also found by the query's own rule, through the fallback of W-46.

## 2. Gap 4: the choice

- **Asked** (Amendment 17, §14.4 step 3; C-14.4-14): an entry proved unable to be applied, for a reason apart from any block, keeps its scope closed. The rest of the restore goes on.
- **I-51:** a known committed outcome that cannot be applied refuses the whole restore. It must never be set aside as if it were unknown (F-R6A-08).
- **The four places:** 1117 and 1144 in F123 mean "no handler". Only the kind `tombstone` has none, and I found nothing in the product that writes it. 1137 and 1160 mean that applying failed. That failure is taken as the proof.
- **What closing one scope needs:** a hold that survives a restart, no way to set the entry aside, a line in the restore record, and the replay going on.
- **Why I did not build it:** later steps do rely on such an entry in other scopes. A deletion names one scope, but blocks targets in several (`deletion.py:624`). With only the named scope closed, **deleted text in the others would be served again**. Session grants, backup settings and copy records also reach beyond one scope.
- **Recommendation:** keep I-51 and give the owner one sentence to vote on: "If the entry's effect can reach beyond its scope, or this is not proved, the restore stays closed." Until then the code departs from C-14.4-14, on the safe side. A narrower build for kinds that stay in one scope can follow if a real case appears.

I raise no SERIOUS CHALLENGE, but the sentence of Amendment 17 is unsafe for deletions if read alone. The lead may want to route it as one.

## 3. Runs (at most two processes, `nice -n 19`)

| Run | Result |
| --- | --- |
| New and changed tests, in their first form, against the code of F123 | Gap 3: 7 failures. Gap 5: 4 errors. Gap 8 passes, as expected: only the test was missing |
| `Reissue`, `test_increment16c5_db` | 31 run, 4 skipped (Unix sockets), none failed |
| `test_p47`, `test_restore` (`SurvivingLog`, `BlockedReplay`, `ReissuedDeletionAnswer`) | 76 run, **2 failed**, both also on F123 (below) |
| W-57 and both W-46 tests | 3 pass |
| After the last edits: the four tests of gaps 3, 5 and 8 | 4 pass |
| Planted faults | Seven new (`p57_`), all stopped at an assertion; `p47i_unreadable_log_…` (new anchor) and `p50_blocked_reissue_is_lost` too |
| Anchors | 3,816, none invalid |

**Two old failures.** `test_p47.Refusal.test_W66_authorization_and_restore_hold_…` fails on unchanged F123. By reading, the test is out of date: it blocks `authorize`, but the reply now asks `authorize_reply`. `test_W66_durable_decision_…` fails after it in the same class and passes alone. I left both.

`p35t_missing_entry_hides_the_failure` is taken out, because its code is gone. It survived a first new anchor. The cases of a missing entry stay in the test, now through the whole command.

**Needs Unix sockets, not run:** the skipped classes of `test_increment16c5_db` and `test_increment16c5_round1`, above all the owner's commands at a terminal. No new test needs them.

## 4. Weak points

- The faults are injected. No real disk, key store or database was taken away.
- After a restore, the resolution's result may survive only as a receipt. Then only its log entry names the new request, as before.
- A database fault after the disposition gives the same short answer. It does not say that the old entry is already decided; a retry does.
- `--set-aside` with a database fault still closes the connection. The brief names `--reissue` only.
- If the daemon's own check of the owner fails, a `--reissue` now gets `release_unavailable`. That path has no test.

## 5. Closing questions

- **Findings:** the reach of deletions in section 2, the two old failures, and the missing code name. None about science.
- **Realized results:** the runs above. Not examined: sockets, a replica, real faults, timing, and the other test modules.
- **Variants:** one design for each gap. After first results I corrected one expectation in W-57 (the `ko` note, from W-46), made two tests fail at an assertion instead of an error, and took out one old planted fault. No held-out data.
- **D1/D2:** no judgment relied on them, so I did not search for tensions.

## 6. Files (SHA-256)

```
d3c26079585eafc3c8e5de2672770c4db194394ec146082001befef5c22d6322  src/upms/restore.py
98a9e18354a18a2ae8577b437a2746a9d4a991d7a1406ecdfe11c713ad6c680c  src/upms/daemon.py
44570975ce0f42e49c927eb26d7f2707de086c4248e0bf70bf2504f79b6dec39  src/upms/README.md
cd3e7f8bbf823c55f2eeeb842f1ce0dffb5c318ec2b03617d1a14f59cdfe14ed  tests/review_mutants.py
5054ee4552bca8da9331d883f92c7c2cc2c3736b2a974e75a56e04a98df77f76  tests/test_increment16c5_round1.py
7f7f66af02ce90d1c748dc0aebc1a974e43f7e6da24f952195f62d08179a2769  tests/test_p47.py
e72b9c7ff73a21c2a76e6e24c20238a1de47fb0990041ede4cd8afd2dbaabc84  tests/test_increment16c8a_db.py
```
