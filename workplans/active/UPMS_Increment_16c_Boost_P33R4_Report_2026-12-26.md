# P33R4 · The times in the status, one cut · 26 December 2026

D4 implementation, SSDP 7.2.1, on snapshot F102. It answers F-B52-06 to -10 of `UPMS_Increment_16c_Boost_P54S_P33R3_Sol_Review_2026-12-26.md` against Text 1 of Amendment 20 (D-231). Not independently reviewed. Nothing was committed.

## The design in short

The first statement of the status fixes the store and the wall time. Directly after it `Processing.cut` copies everything the process knows, under one lock and at one time. Every later number and every pause is of that moment. This answers -08 by itself. It gives -07 its time axis and no more. -06 and -09 were lost evidence and have their own rule (`scratch/DESIGN.md`).

## Findings ("Old code" is the new test against the F102 product)

| Finding | Judged | Repair | Checked by (`p33r4_…`) | Old code |
| --- | --- | --- | --- | --- |
| F-B52-06 lost correction | right | An index part that is dropped before it was published gives up its spans in the same transaction (`span_ranges`, an existing column). So it never looks like a part that served. The inference from older parts is gone. | `a_dropped_stage_and_a_purge…`: E1 and E2, stage before and after the purge | fails: 10 s for 20 s |
| -06 limit of 100 marks | right | The limit is gone. There are never more marks than waiting spans, and the same status already loads all spans. | `many_later_losses…`: 120 later losses | fails |
| -07 silence before the lane's work | right | Each job gives its text and its other causes apart. The sweep counts from its text. The ordinary lane counts from its second job, or from its first if no text came before the second. What is not proved is a bound. | `the_first_text_begins…`; `LaneSilence`: every order of up to three jobs against a reference that plays each second | fails: 110 s for 10 s |
| -08 several moments | right | One cut, also for the old silence counter. Append, rebuild, merge pauses and the queue depth take the time of the cut. A late answer of an earlier reading can only make an existing first sight older. | `a_pause_that_ends_during…`, `everything_this_process_knows…`, `readings_that_end_in_another_order` | first two fail; the third stops on the changed call |
| -09 reports of ends | right | One write, one line. The parent takes the first whole line and checks reason and time. Each exit gets an ID, and `upmsd` counts by it. A report over no time is not kept; its ends come again with the next. | `the_supervisor_takes_one_true_report…`: two threads end one child, and twelve more reports, eleven of them damaged; `each_exit_counts_once…` | first fails: the supervisor stops with `ValueError`; the second stops on the changed form |
| -10 cost | limit | One join and one expansion less. See Measurements. | | |

No finding was wrong. **Text 1: every sentence can be met. No question goes to the owner.**

## Size

Lines, F102 → now: `index_jobs.py` 1563 → 1563, `resources.py` 383 → 389, `daemon.py` 3292 → 3292, `worker.py` 1057 → 1061. **Together 6295 → 6305, ten more, and 1572 more characters. The aim of no growth is missed.** The rule for the ordinary lane costs six lines and the checked report four. I did not hide them by longer lines.

## What stays open

1. A stage that was dropped before this version keeps its spans. Until the next rebuild a correction that it held can then show a bound below its true age. No store in use is known to me that has one; it was not searched for.
2. An observed empty lane is not remembered. No number reaches back over a time in which records do not prove work, so none needs it.
3. If a child leaves no readable report, its exit counts from when the parent noticed it, with the reason `lease_deadline`. For the other exit status that reason is a guess, as before.
4. If one thread reports an end and another ends the process with a different status first, the supervisor stops as for that status, and the report is lost with it.
5. A worker and an `upmsd` of different versions do not understand each other's reports of ends: a poll that reports an end is refused. Both come from one installation.
6. After a restart of `upmsd`, first sights and requests are forgotten. Text 1 allows this.
7. The mark for embedding now follows the same rule for a dropped stage. No own case tests it.
8. The status still reads the catalogue twice, for the queue depth and for the work lines, and holds its snapshot while it does.

## Measurements (-10)

The store and script of P33R3: 20,003 spans, median of 7, in ms. Final code, two runs of each product in turn, one process, load 12 to 13. Each cell has both runs. "Lines" is the work lines alone, "status" the whole command.

| Case | F102: lines / status | Now: lines / status |
| --- | --- | --- |
| Only new spans | 206, 204 / 838, 828 | 212, 210 / 846, 827 |
| Also an older corrected note | 217, 215 / 844, 838 | 218, 214 / 860, 823 |
| Also held by at least 20 retired parts, each with all spans | 2324, 2443 / 2917, 3049 | 2361, 2361 / 2987, 2943 |

**The cost did not change beyond the noise.** The two joins that went were not what costs. The plan of the last case shows it: 400,041 pairs of a waiting span and a part that held it are opened and then sorted, and the opening takes a little more than half of the time. That grows with waiting spans times old parts. A cheaper way would need a record on each span, which is a migration. It is not proposed: Amendment 20 sets no ceiling. Three runs under more load, before the last query change, gave 2483 and 2513 (F102) and 2675 (new). The case for which the new filter was meant, one waiting note under large old parts, was **not measured**: that run was stopped after some minutes without a result.

## Checks

Sandbox with TCP, niceness 19, load 11 to 25, at most two test processes, free disk 16 to 22 GB.

- **Passed whole on the final product code:** `test_worker_leases_db` (62), `test_index_rebuild_db` (84), `test_daemon` (35), `test_index` (48), `test_index_e2` (27), `test_increment16c_db` (24), `test_increment16b_db` (24), `test_increment16c6b_db` (22), `test_increment16c8b_db` (90), `test_increment11a_db` (90), `test_increment10b_db` (59), `test_long_text_index_db` (34), `test_p47` (51), `test_hidden_changes` (24). Of `test_increment16c8c_db`: `DueSince`, `LaneSilence`, `StatusForAnother`, `StatusEvidence`, and the queue classes. Its other classes were not run.
- **Failed once, passed on repeat:** `test_increment11e_repair_db` (19): `test_F01_overview_context…` with `budget_limited`, at load 23 to 25. The repeat of the whole module passed. That load was the cause is my reading.
- **Failed, and the same case fails on F102:** `test_deletion` (71, one: `test_p42r_the_status_shows_what_the_mirror_task_saw…`); `test_increment16c6c_db` (85, two `RoundTwoMirror` cases, sandbox `PermissionError`). `test_increment16b` (39) has the four sandbox failures named in P33R3, not repeated on F102.
- **Must run outside the sandbox (Unix sockets):** the skipped cases of `QueueProcesses`, `StoppedDaemon`, `test_increment16c8b_db`, `test_increment16c6c_db` and `test_daemon`; the two `RoundTwoMirror` cases; `test_ENC_1_i_worker_exits_on_an_expired_live_lease…` with its mutant `c16c8f_enc1_worker_keeps_expired_lease`.
- **Mutants:** all 24 `p33r4_` and all 50 `p33r3_` fail, each at an assertion. In the first round one survived, `slow_reading_brings_back`; its witness was made sharper. Eight older ones with moved anchors were run too: seven fail at an assertion, `p19_ends_of_both_lanes_counted` at a missing row. Anchors: 3672 definitions, 0 invalid.
- **The reviewer's probes** on the new code: 70 s for the correction, no silence line at 110 s, no count of the later end, and the supervisor goes on. They ask for the old faults, so they stop or fail. The probe of the pause and that of the empty report stop on changed calls; my own cases cover them.

## Required answers

- **Material findings:** F-B52-06 to -09, all right and repaired; -10 stays a limit; open points 1 to 8. No SERIOUS CHALLENGE. No agents were launched.
- **Realized results:** I produced, ran and reviewed synthetic tests, mutants, one query plan and one timing. Not examined: owner data, a deployment, a real restore or restart, Unix sockets, contention, the full suite and the full mutant list.
- **Variants:** one design. For -06 three rules were weighed on paper: a longer inference, a mark on the span (a migration), and the emptied list of a dropped part. The last needs no history. The ordinary lane's rule had three written forms: the second repaired a job without its own text cause, the third is shorter. The parser of the report had two; the second is shorter. The query lost its second join after the first timing showed no gain. Two fixtures were corrected after first runs: one did not show the old fault until all notes were in one part, one counted deleted notes.
- **D1/D2:** no accepted D1 or D2 text was relied on, so no tensions were searched.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `317178e69fbca9972f8524be6f797fe6057eeb32dbb1663f45854a9b57dce062` |
| `src/upms/daemon.py` | `908f59da4024870c903378708753205255aa0e5ba0850b4c530c440fb8b4a9d3` |
| `src/upms/index_jobs.py` | `18c1ea9340317a321efdcdc44c69de36877bac43f2cfad27e52596b4b46db9f9` |
| `src/upms/resources.py` | `1b05f1198358df03fccb1df35477d2eafcaa178ecf62e1da666451b88892dddf` |
| `src/upms/worker.py` | `8fc632a1aa0fe598c4ff266b047017ebb975fa45e905282dbc54ceb7148b0868` |
| `tests/review_mutants.py` | `b156f13fd9f40540d379c5731d5deeebd2514dbd21c77ff6037e1af4a686d751` |
| `tests/test_increment10b_db.py` | `1640ada9ed1b35e85010aad90911de4dcfdf3e4bdce91b30d09942870c2f7adf` |
| `tests/test_increment16b.py` | `33f26d714d4239db4603bc6161783e354debe7cf03ee3bb59e68464a6d565a16` |
| `tests/test_increment16c8c_db.py` | `409bb57246f5f41d57f3a80c62983b19d926657b44f2ce0561da1b8990da1fed` |
| `tests/test_increment16c_db.py` | `8e2f00a867235bb1348ef00efd0d008143703b11902557659725bb0f397df1a4` |
| `tests/test_worker_leases_db.py` | `4cb8f395ae402bd1f064c3773bb0d38de5f6ca0ed6d1cab6911d53c8ad7c973f` |
