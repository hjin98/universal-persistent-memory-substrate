# Report on piece P50R (repair of P50 after the Gemini review)

Base: F87. Method: SSDP, protocol version `none`. Author: Claude; this is not an acceptance and not an independent review. 19 net product lines (33 added, 14 removed), no migration, no contract change, README unchanged.

## 1. The findings
| Finding | First seen failing? | What changed |
|---|---|---|
| F-GP50-01, high | Yes, four cases: the restore opened beside a `sending` right, an `uncertain` right, a right whose process name proves nothing, and without the commit lock | `release.settle_exited` now returns `Settled(ended, left)`. Nothing to settle is `(0, 0)`, all settled `(n, 0)`, not settled `left > 0`, could not look `left = None`. A database error still raises. The restore pauses unless `left` is 0, with `restore_incomplete{restore_id}` and no `cause`, because none is established |
| F-GP50-02 | Yes: `cli` got an accounted envelope, `mcp` got `session_required` | `ping` gets the bare `restore_incomplete{restore_id}` and writes nothing |
| F-GP50-03 | **No. Not reproduced, code left** | See section 2 |
| F-GP50-04 | Yes, for `get_history` and `get_evidence` | Visibility is checked before any scope. A history whose only fault is a closed scope now answers `scope_contained` instead of "not found" to a caller that could read it otherwise |
| F-GP50-05 | By reading | One short query of `restore_state` replaces the full status, about the same size |
| F-GP50-07 | New test, passes | A proven restore pauses, pauses again at the next start, and opens at the one after |
| F-GP50-08 | New assertion, passes | `still_open` checks the refusal for the third scope too |

Limits that stay: F-GP50-06 (the refusal is accounted through the replica; without it the answer is `release_unavailable`). F-GP50-07: only a restart resumes a proven restore.

Other callers of `settle_exited`: `hold` and `_wait` use only "something ended" and wait or refuse at their deadline; the result keeps that truth value. `Instance.settle_exited` at the start ignores the result. I left it: every later barrier looks again for itself.

Other reads: `expand`, `get_overview` with a scope, and `get_history`/`get_evidence` are tested with an absent target in a closed scope. `explain_access`, the overview of a revision, coordination pages and the deletion preview and status check the target first by reading. `search` and `discover` name no target.

## 2. F-GP50-03 and a neighbour outside this piece
The review's crash needs a session's allowance. While a restore is paused no `mcp` connection can have a session: only `session_open` gives one, and it is refused. `cli` has no allowance. Five invalid values, a lone surrogate and a NUL among them, gave the proper refusal on `cli` and `forbidden` on `mcp`, before any change. The test stays.
**In ordinary service the defect is real:** `expand` from an `mcp` session with `task_ref` of `"\ud800"` or with a NUL escapes as `UnicodeEncodeError` or `DataError`. Five other operations were probed and are right. `op_expand` passes the raw value to `_refusal`. Not repaired here. Smallest repair: `_refusal` applies `_budget_task` and uses none if that refuses.

## 3. The restore command that hangs (added by the coordinator)
**Cause: a defect of the P50 test, not of the product, as far as I can show without sockets.** The log holds an entry that no start may decide. The archive of the instance waits ten minutes for it (D4 §14.5 step 4, `PREFIX_DEADLINE_SECONDS = 600`). The test shortened this in the command, but the command's child, the restore job, writes the archive, and there the value was still 600. Measured in the two processes: 600 before, 0.2 now. The test killed the command after 240 s; the job went on, asked its question later, and the test then read that question. This fits the 540 s with 7 s of processor time. It is the only test of the class with such an entry.
The two suspects: a job does not stay up in a paused restore. It starts the instance only to archive it and ends with `live_instance_unreadable`; this is now tested. `staging_cleanup_pending reason=backup_work_busy` is only logged; nothing waits for that lock there.
**Killing the command alone leaves the job running** (shown with a stand-in job). It then goes on to its own end and stops its own database server there; by reading, a lost answer counts as "none", so the restore is unproven. This is older than P50. The test now kills the whole group. Whether the product should end the job with its command needs a decision: a hard kill would leave the server behind.
An owner also waits up to ten minutes without a message when an earlier restore left an entry open.

## 4. Runs (at most two at a time; logs in `boost/P50R`)
- `test_restore` 55 pass. `test_contained_restore_db` 8 pass, the proven case again after its last change. `U4RestoreAfterTheUpgrade` 4 pass. History users (`11c`, `11e`, `16b`, `test_skeleton`) 119, 1 skipped.
- `test_release`, `test_overview`, `test_long_text_index_db`: 150, 2 skipped, 1 fails: `...loses_its_registry_session_stops_at_once...` (last error line missing). It fails on F87 too.
- `test_restore_assembly`, `test_increment16c5_round1`: 72, 34 skipped, 2 errors. One came from the short query and a mocked status; the test now supplies the row and checks the interval, and passes. The other, `test_W39_the_refusals_last_until...` (`_mirror_lock` is missing in the fixture), fails on F87 too.
- **Not run: every test over Unix sockets**, `U4OverTheInstance` above all, and `test_deletion`. The mutant `p36r3_pending_restore_misnamed` has a new anchor and needs sockets, so it was skipped.
- Six new `p50r_` mutants, all stopped at an assertion. Six `p50_` mutants run again, all stopped at an assertion; two of them have new anchors. Anchors: 3462, 0 invalid.
- My P50 change of `ReplicaArchiveContinuityLostAck` was not lost in the merge.

## 5. Weak points
A process name that proves nothing keeps a restore closed for good; Amendment 17 wants no way past it, and the owner sees no reason. The lock case uses a second thread, the blocked database a patch. Without a real outage or kill.

## 6. Closing questions
(a) Material: F-GP50-01, -02, -04 confirmed and repaired; -03 not reproducible as stated, with the real neighbour in section 2; the hang in section 3. (b) Realized: the runs above. Not examined: sockets, replica, real faults, timing. (c) One candidate. One earlier shape of the proven test waited for input and was corrected. Fixtures reused from P50; no held-out data. (d) D1/D2 not relied on. No SERIOUS CHALLENGE.

## 7. Files (SHA-256)
```
1ec8080a3b22a9e01764f9589142953dafec1aa1b4bd3412f00b82de3989c29a  src/upms/release.py
7ba77e4aa499d853badc0b43968cc4738dd50b322cc94f8775582ade36690583  src/upms/restore.py
9ddfbb7f6251b331ffd20521407fd9b27145cabb02e40b4c24c226004cb9393d  src/upms/daemon.py
6486764a242eebc5415d39c672c0dc2771b894d8628e482bceefe80fc7ac076b  src/upms/history.py
2020256ba0c19ff619565ea187ddef0ca9179b8631d4680806d561b5dbd68b27  tests/review_mutants.py
bc83ce5b417fb96eb759a804163fdcc00a97661167fb73af85e6a307e5c7d80f  tests/test_contained_restore_db.py
a13ee0da0c7fb801f8fb9998ec9077e28704bb7aee25c8089d19374df50bf188  tests/test_restore.py
b198a9a31a7d43a4c847995d1a8f4c73eb68f0f2139a3b451e032de5a137783e  tests/test_restore_assembly.py
42454ba18b681fce0aae68342853c36ad69d10622afbce5c04c38abfeb25904b  tests/test_upgrade_serving.py
```
