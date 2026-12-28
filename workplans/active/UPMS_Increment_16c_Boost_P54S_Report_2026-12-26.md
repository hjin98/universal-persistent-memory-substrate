# UPMS increment 16c · Boost P54S · Five repairs after review B48

26 December 2026 · SSDP 7.2.1 · Written by Claude for review by another model family. The author accepts nothing here.

Base: snapshot F98b. Authority: D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 to 17, 19 and 20. Source of the findings: `UPMS_Increment_16c_Boost_Lead_Repairs_Sol_Review_2026-12-26.md`. This piece takes F-B48-01, -02, -03, -09 and -10. No contract and no schema changed. Product code: 77 lines added, 57 removed, **20 net**.

## What was wrong and what changed

**F-B48-01 · `purge._retire`. Repaired.** Each sweep read both pages before it wrote anything, keys always first. A slow, empty key page used the time, and the finished deletion that had been read stayed unwritten in every sweep. The deletion page was read even after the time was over.
Now one loop takes one step at a time: one write or one page read.
- A page that waits is written before another page is read.
- The queue that had a step goes behind the other one. This order lasts from sweep to sweep, for reads too.
- The clock is looked at before each step, so also after custody is held and before a snapshot is opened. A snapshot serves one page.

So before its next read a queue waits for at most one page of the other: 64 keys, or 16 deletions.

**F-B48-02 · `purge._settle`. Repaired.** A lost connection (`InterfaceError`) and `fenced` now end the sweep after one attempt, as `OperationalError` and `replica_unavailable` did. When the key service does not answer, that queue has no further step in this sweep, and the other queue goes on. The batch that failed is found again when the scan comes round. It is not kept at the front, so one bad batch cannot stop the keys for good.

**F-B48-03 · `backup_work.py`. Repaired, with one sibling.**
- `Path.resolve` reports a loop of links as `RuntimeError`, which nothing caught. `os.path.realpath` leaves the loop in place, and the walk that follows refuses it. The hold `backup_work_data_directory` names the former place.
- The same call stood at the configured local target. A target path that became a loop stopped the whole sweep. It is now a hold `backup_work_local_target`. This case was not in the review.
- The advice "Remove only the link" now needs `os.path.samefile`. A dangling link gets the general advice, which says to check the target and account for copies first.

**F-B48-09 · task names. Repaired.** `save_checkpoint` applies the check of the continuation (`_budget_task`) before the capture starts. The answer is `plan_invalid{reason: task_ref}`. D4 §10.3 step 9: a longer one "is refused with `plan_invalid{reason: task_ref}` before the operation runs". The text names the length only. That a NUL is refused too is the present rule of every other operation, not a sentence of D4.
A correction can also give a checkpoint a new name. `checkpoint.prefix` now refuses a NUL there, with `capture_rejected{reason: checkpoint_fields}` as for its other malformed names.

**F-B48-10 · the check of repaired texts. Repaired.** It has its own loop with the same five minutes. One loop runs it, so two checks never overlap. D4 §8.2 step 7 (Amendment 20, Text 2): "Recheck in the background at an initial interval of five minutes. A stalled check can leave the list stale until a check completes." A stalled clean-up is not such a reason.

## Weak points and what stays open

1. **The custody walk has no bound, and a slow one stops the work.** The five seconds start before the walk. If the walk alone takes them in every sweep, no key is destroyed and no deletion is completed, and nothing says so. F98b behaved the same: it read pages and wrote nothing. The review asks for the look at the clock after the walk, so I kept it. A decision is needed: one step after each walk, or a message.
2. A page of keys whose rows fail one by one, slowly, and not as an outage, can hold back the next read of deletions for up to 64 steps. Taking strict turns would cut this to one step, but a page that waits would then see new reads go first. The brief and the review ask for the opposite.
3. The clock is looked at before a snapshot and its one page together, not between them. A step that has begun can end late.
4. A refused name no longer uses up its request identity, because the refusal comes before the operation. A name of more than 32 reference tokens already behaved so. Before, an empty or overlong name left a void result. A repeat of a stored request with a bad name now gets `plan_invalid`, not `idempotency_conflict`.
5. **Open: names of more than 32 reference tokens.** The dispatcher checks this bound only for an agent, and only in the argument `task_ref`. The owner's own `save-checkpoint`, and the new name inside a correction, can still store a name that no agent can continue. D4 bounds "`task_ref` of an agent operation". I found no sentence that lets the owner's entry be refused, so I left it.
6. The hold for a loop above a former place shows only the kind of the error (`NotADirectoryError`) beside the path. It gives no advice.

## Tests

Whole modules, final code, over TCP, at nice 19. Logs: `.dev/logs/boost/P54S`.

| Module | Result |
| --- | --- |
| `test_backup_work` | 61 run, 1 skipped, passed |
| `test_coordination` | 23 passed |
| `test_session_capture` | 55 run, 1 skipped, passed |
| `test_lifecycle` | 24 run, 2 skipped, passed |
| `test_increment16c7_db` | 14 passed |
| `test_increment16c8d_db` | 30 passed |
| `test_increment16c5_round1` | 17 run, 2 skipped, passed |
| `test_gateb_routing` | 69 run, **1 error**, also on F98b, see below |
| `test_deletion` | 71 run, **1 failure**, also on F98b, see below |

Seven tests are new, all named `test_p54s_...`: six in `test_backup_work`, one in `test_session_capture`.

`test_r2_budget_resumes_both_page_cursors` has a new expected order in its second sweep: the keys come first there and go on where they were. It still wants both cursors to resume. `test_p42_the_status_reads_no_payload_...` runs both loops and also wants the second clean-up to run after a fault of the first. `test_a_task_reference_that_is_no_text_stores_and_shows_nothing` now uses a rendering that is first accepted with the same arguments, a checkpoint, its continuation, and both ways of `expand`. It fails if a read or a write begins.

`test_gateb_routing` failed twice on F98b before my change, and I ran both there. `test_W12_E05_E20_...` lacked `_record_mirror` in its fixture and stopped before its assertions. I added it, because my new line stands behind it; it passes. `test_U0_operands_outside_the_configuration_refuse_before_creation` names `backup.Writer._verified_copy`, which no longer exists. That belongs to the owner of `backup.py`; **it stays failing**.

`test_deletion...test_p42r_the_status_shows_what_the_mirror_task_saw_last_and_when` fails too: the time of the last check is missing in the text "nothing acknowledged". I ran it twice on F98b and twice here, and it failed each time. It concerns the replica's protection text, outside this piece. **It stays failing.**

No new test needs Unix sockets. The six skipped tests are older ones that do, and they did not run: the last class or test of `test_backup_work` (`test_real_killed_and_promoted_clusters_are_reclaimed`), `test_lifecycle` and `test_session_capture`, and two replica classes of `test_increment16c5_round1`. The first matters most here, because it runs the custody walk over real clusters.

## Planted faults

All 15 `p54s_` faults fail in their named test. `p54s_parent_loop_escapes` and `p54s_target_loop_escapes` end with the `RuntimeError` that is the defect, not with an assertion. The other 13 fail at the intended assertion. Three older faults whose tests I changed (`p50r2_note_stored_...`, `p50r2_text_read_...`, `p52r_recheck_waits_...`) are still caught. The anchor check of the whole registry finds no invalid anchor.

Twelve older faults had lost their anchors in `_retire`, `_settle` and `_former_work`. They have new anchors for the same faults, were run again, and are all caught.

## Merging

- `purge.py`: P47F changes one sentence of the `_settle` docstring. My docstring already has its meaning; take mine. P53 changes `_completion`, which I did not touch.
- `daemon.py`: `_expire_staging`, one line in `start_workers`, one line in `op_save_checkpoint`.
- `tests/review_mutants.py`: other entries that use anchors in the old `_retire` need new ones.

## Statements

- **Material findings:** points 1 and 5 above, the loop at a local target, and the two tests that fail on F98b.
- **Realized results:** I produced, ran and read synthetic engineering results on throwaway PostgreSQL clusters, files and request fixtures. Not examined: Unix sockets, a real key service or replica outage, a real slow disk, production timing, owner data, the merge with the neighbours, and the rest of the suite. No scientific results and no gate evidence. No agents ran.
- **Variants:** two designs of the loop were weighed on paper, strict turns and "what waits goes first". Only the second was built, because the brief asks for it. It had one product version; after it ran only two spots were rewritten for reading, before the first test run. Two test fixtures were corrected after they ran: the tables counted in the task test, and two missing names in the Gate B fixture. For about a minute three test processes ran at once, one more than allowed; I stopped one and ran it again. No held-out data.
- **D1 and D2:** no judgment here rests on them, so I did not search their recorded tensions.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/backup_work.py` | `0d656c05f990c4a5e596aef604e16f1d228d526861c2083fe28b89b1911ceda3` |
| `src/upms/checkpoint.py` | `c82aa652b54ab058ccad130f238d0272d5960b134f8e77a2def56e96f631f787` |
| `src/upms/daemon.py` | `8080fe4c99780db46b827ee5ba48f09690d5a6f7b8bcca2bd051b2f44b4b2d0f` |
| `src/upms/purge.py` | `47eb8a751de596629aef1e3a3fd7945ab4acebdb016914510e3f494246685643` |
| `tests/review_mutants.py` | `a4107932e8cc92ec8e8c10f558e2791246432fdc7201193a9b84856945fdc8aa` |
| `tests/test_backup_work.py` | `671a645fb4c509e8c3a7b28f9ae8e664cb8f4ea1ccd083f303fbae75595f93d7` |
| `tests/test_coordination.py` | `c34bc0054f8003e2ed801024faf2d454aa4157972227e6671e631ff0fadbf90f` |
| `tests/test_gateb_routing.py` | `e5c0712342fc6eacc18804a39187f28515f8a03581695ea48eb89e9b5b0b67cc` |
| `tests/test_session_capture.py` | `26b643970bf49a9fe98db1a10b8f9fbd9b72f5329b71d68cabc4519bbde535e1` |
