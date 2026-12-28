# UPMS increment 16c · Boost P54T · Three repairs after review B52

26 December 2026 · SSDP 7.2.1 · Written by Claude for review by another model family. The author accepts nothing here.

Base: snapshot F102. Authority: D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 to 17, 19 and 20. Source of the findings: `UPMS_Increment_16c_Boost_P54S_P33R3_Sol_Review_2026-12-26.md`. F-B52-01, -03 and -04 are repaired. F-B52-02 is named as a limit. F-B52-05 belongs to the text and is untouched. No contract and no schema changed. Product code: 69 lines added, 50 removed, **19 net**.

## What was wrong and what changed

**F-B52-01 · `purge.py`. Repaired.** Two places did more than one operation in a step.
- *The write of finished deletions first took its own read snapshot*, to see whether anything had changed. That look is now part of the page read. The page keeps only the deletions that this sweep's look at custody would change. A write step is one write. It judges custody, the configuration and the row again, inside its transaction and with the custody of its own sweep.
- *The clock was looked at before a snapshot was opened, not before its page was read.* It is now looked at again after the opening. If the time is over, the page is not read, no cursor moves, and that queue keeps its place at the front.

The one step that a long walk still gets is one page read or one write. What it read is written by a later sweep.

**F-B52-03 · `backup_work.py`. Repaired.** `realpath` turns a link that leads nowhere into a path that is missing, and a missing path counted as an absent place. One function now answers the question: `presence(path)` says `absent`, `present` or `unresolved`. It goes up from the name to the first part that exists. If that part is a link that leads nowhere, or cannot be looked at, the answer is `unresolved`. The custody check drops an error only when the answer is `absent`. Any other answer is a hold that names the place, with the cause `unresolved` for such a link.

**F-B52-04 · `daemon.py`, `checkpoint.py`. Repaired.** The check of the name stood in front of the whole save. It now stands in `checkpoint.prefix`, which the capture calls after it has looked for the stored result.
- D4 §6.1, in order: "authenticate and authorize (§7); check the idempotency row; check expected revisions and dependencies".
- D4 §6.2: "same `request_id` with a different digest returns `idempotency_conflict`".
- D4 §6.2: "The first result of every mutating call, success or error, is stored as a **result record**". So a first save with such a name stores its refusal and uses up its request identity. In P54S it stored nothing.
- A first use still answers `plan_invalid{reason: task_ref}`, before the quota check and before anything is staged.
- The bound of §10.3 for an agent's argument is unchanged. The dispatcher checks it before the operation runs.

There is now one rule for a task name, `checkpoint.task_name`. The other operations use the same function.

## The places that ask "absent, present or unresolved"

| Place | How it asks |
| --- | --- |
| A former data place, its name and what is above it | `presence`; repaired |
| A configured local target | `presence`; repaired |
| The same former place when its folder is opened | `presence` |
| The work folders of a data place | `presence` |
| A claimed archive folder | `presence` |
| A target reached through a proved alias | every error is a hold, also a truly missing path; unchanged |
| The present data place, the folder beside a data place, the physical spool | every error is a hold; unchanged |
| A name inside a folder that is already open (`_former_work`, `remove_tree`, `_verify_removal`) | `stat` in the open folder, which does not follow a link. The folder was reached, so a missing name is absent; unchanged |

Outside the custody check I read two more places and left them.
- `backup._staging_state` looks with `lstat`. Behind a dangling folder link it would say "gone". Before the record is deleted, the code opens and syncs that folder, which fails. I read this and did not test it.
- `restore_command._staging_dirs` uses `exists()` on the folder above the present data place. The service cannot run while that folder is missing.

## Weak points and what stays open

1. **Limit, F-B52-02.** A page of 64 keys that fail one by one can still delay the next read of deletions by about 65 steps. This is a bound in steps, not in time. New rows ahead of a cursor can delay its return to the start. A walk or a single operation that hangs holds producers out for as long as it hangs.
2. A step that has begun is finished, however long it takes. A page read of deletions is one query for the page and then a few for each of its at most 16 rows, in one snapshot.
3. If custody or a row changes between the read and the write, the write can find nothing to change. It then commits an empty transaction.
4. A place that vanished for real, or an empty mount point, still counts as absent. This is the limit of P45R2 and P45R3.
5. A dangling link that an owner left at a former place now holds every deletion until it is removed. The hold shows the path and `unresolved`, and gives no advice. The review asks for the hold.
6. **Changed answer.** A correction that gives a checkpoint a malformed task name now answers `plan_invalid{reason: task_ref}`. It was `capture_rejected{reason: checkpoint_fields}`. I found no text that names the second answer.
7. The other writes with a `task_ref` (`save_note`, `add_rendering`) still judge the name before their record. There the name belongs to the delivery, and the review names only the checkpoint. I left them.

## Tests

Final product code, over TCP, at nice 19. Logs: `.dev/logs/boost/P54T`.

| Module | Result |
| --- | --- |
| `test_backup_work` | 65, OK, 1 skipped |
| `test_session_capture` | 55, OK, 1 skipped |
| `test_coordination` | 23, OK |
| `test_lifecycle` | 24, OK, 2 skipped |
| `test_increment16c5_round1` | 17, OK, 2 skipped |
| `test_increment16c7_db` | 14, OK |
| `test_increment16c8d_db` | 30, OK |
| `test_gateb_routing` | 69, OK |
| `test_deletion` | 71, 1 failure: `test_p42r_the_status_shows_what_the_mirror_task_saw_last_and_when`, known before this piece |

The skipped tests need Unix sockets or a peer process handle: one in `test_backup_work`, one class in `test_session_capture`, one in `test_lifecycle`, and those marked `UNIX` in `test_increment16c5_round1`. No new test needs a Unix socket. The rest of the suite did not run.

New tests: `test_p54t_a_page_is_not_read_when_its_opening_took_the_time`, `test_p54t_a_finished_deletion_is_judged_again_in_the_sweep_that_writes_it`, `test_p54t_a_former_place_behind_a_link_that_leads_nowhere_is_a_hold`, `test_p54t_only_a_name_missing_in_a_reached_directory_is_absent`.

Existing tests that changed:
- `test_p54s_a_walk_that_takes_the_time_leaves_one_step` also checks that two queues with waiting rows are written in turns.
- `test_p54s_a_target_that_became_a_loop_holds_custody` also covers a dangling link and a target that is gone.
- `test_checkpoint_refused_first_request_keeps_its_identity` and `test_checkpoint_success_conflicts_with_differently_refused_retry` also use bad names.
- `test_a_task_reference_that_is_no_text_stores_and_shows_nothing` expected no stored result for any operation. It now expects one stored refusal for a checkpoint (§6.2) and none for the others. It also expects the changed answer of point 6. For a checkpoint it now watches the quota check and the staging, not the start of the capture.

## Planted faults

`--check-anchors`: 3659 definitions, 0 invalid. All 11 `p54t_` faults were caught by an assertion. Of the older faults near this change, 25 were run. Twenty-one were caught by an assertion at once. `p54s_parent_loop_escapes` and `p54s_target_loop_escapes` end their tests with the `RuntimeError` that they let through.

Two older faults survived the first run, because my change had split what they changed. `p45r2_unbounded_pages` now removes both looks at the clock, and `p45r4_one_queue_goes_first` both changes of order. Both were then caught. Each remaining half has its own new fault: `p54t_write_after_the_time` and `p54t_writer_keeps_its_turn`. Six older entries needed new anchors, `p45r4_one_queue_goes_first` among them.

## Statements

- **Material findings:** points 6 and 7 above. Otherwise none beyond the review.
- **Realized results:** I produced, ran and read synthetic engineering results on throwaway PostgreSQL clusters, files and request fixtures. Not examined: Unix sockets, a real key service or replica outage, a volume that is really disconnected, production timing, owner data, the merge with the neighbours, and the rest of the suite. I read the reviewer's probes and did not run them, because they assert the defects. No scientific results and no gate evidence. No agents ran.
- **Variants:** one design was built. On paper I weighed dropping the look for changes altogether. That would commit an empty transaction in every sweep for each page of waiting deletions, so the look moved into the page read. After the first test run I corrected one product line, a missing pair of brackets that gave a hold the wrong cause, and one fixture. After the fault runs I extended two tests, changed two older entries and added two new ones. I also put back a count of stored results that I had first dropped from the test of task names.
- **D1 and D2:** no judgment here rests on them, so I did not search their recorded tensions.
- **Neighbours at the merge:** P53R changes the inner function `changes` of `_completion`. It is now the method `_changes`, with the same loop. Its two lines belong at the top of that loop, and they then also apply to the page read.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/backup_work.py` | `7861e6bdc3a907d92c61d6e255e5e2e5c6b5f4c8b4f11a5aa2713cae4ca181d1` |
| `src/upms/checkpoint.py` | `1c207f4d6c729a3f2ef91cf34a5994149cdf89e3a6a5e46ef18e25d8894d9bed` |
| `src/upms/daemon.py` | `235f047840b6b6c159d1a3f5fce7676171fc2c891e7cce1b47fd23d7738c789f` |
| `src/upms/purge.py` | `ccb9a01a5e9b39888c7c1e388a196ff4d05b92a0cc75c7ad5930f3a0fb10929a` |
| `tests/review_mutants.py` | `fac9b04bff71e46306160a9634ae96f4299b28c17fa992e265d07b6d08ac1963` |
| `tests/test_backup_work.py` | `d0e9b7833a10c97c1690f7aece93bfc00b221fb1896d37407c20fec0a24c55a2` |
| `tests/test_coordination.py` | `c5750613a79254f79d4cf8c4c20b2b97707b4a02ab861e60894abaa522982a38` |
| `tests/test_session_capture.py` | `3d72502bdf671e5f5422bd09764b752b57289e54ba996c7023f8a42ba2f4fedc` |
