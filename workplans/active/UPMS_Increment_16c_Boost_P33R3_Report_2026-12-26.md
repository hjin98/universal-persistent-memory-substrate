# P33R3 · The status times, made smaller · 26 December 2026

D4 implementation, SSDP 7.2.1, on snapshot F87. It answers `UPMS_Increment_16c_Boost_P33R2_Sol_Review_2026-12-26.md` (NO-PASS) against Text 1 of Amendment 20 (D-231). Not independently reviewed. Nothing was committed.

## What was wrong, and why

The old code asked the queue what can run and then tried to add back what cannot. So two parts of the program had a view of a job, and they differed. It also took times from "a part names this text", although that does not prove that the part ever served it. The design came first (`scratch/DESIGN.md`).

## What changed

1. **One view of a job.** `_outstanding` lists the jobs for the dispatch and for the status. For the status it adds what only a pause or a purge holds back, and the causes. `lane` divides both lists. `purge_hold` is the test that the purge gate raises. What the dispatch sends is unchanged.
2. **Exact only with proof.** SQL gives the four causes that have a record. A small keeper in memory gives "at least" for all others.
3. **One cut.** Database time, process time, last requests and ends are read together at the start of the status.
4. **Ends.** A process writes down its own time when it ends. A report says from when until when it is complete. An end outside its report is refused.

## Size

Lines, F87 → now: `index_jobs.py` 1559 → 1562, `resources.py` 384 → 383, `daemon.py` 3217 → 3212, `worker.py` 1056 → 1057. **Together 6216 → 6214.** 201 lines went and 199 came. **The target is met by only two lines, and the four files grew by 1466 characters.** The code is not clearly smaller. It does more in the same space. The sentence of Text 1 that costs most is "Date outstanding work from the earliest still unserved input, language change, …". It needs the history of the index parts of each waiting span.

## Findings ("Old code" is the new test against the F87 product, run alone)

| Finding | Judged | Now checked by | Old code |
| --- | --- | --- | --- |
| F-B43-01 pauses in the wrong lane | right | `paused_work_is_shown…`, `a_merge_is_shown…`, `what_the_purge_gate_refuses…` | first fails: 15 s for 95 s, no pause. Merge passes. Gate stops on the changed call |
| -02 exact without proof | right | `a_known_cause…`, `a_stage_left_behind…`, `after_a_purge…` | all fail: exactly 60 s for "at least 150 s"; a pause that is not shown; unknown for "at least 35 s" |
| -03 several cuts | right | `one_cut_for_all_times` | stops on the changed call. The reviewer's probe shows 180 s for 10 s |
| -04 silence on the first run | right | `silence_begins_with_the_work…`, `the_ordinary_lane_is_busy…` | both fail: unknown for a known start; 170 s for 70 s |
| -05 ends and coverage | right | `W54_a_count_of_ends…`, `a_report_of_ends…` | second fails: a false report is taken. First stops on a missing field |
| -06 old callback | right | `Restarts` | the whole module fails there on F87 |
| -07 missing witnesses | right | all of these | |
| -08 cost | limit, open | see Measurements | |
| -09 discarded work | right | `pending_spans` and the second catalogue read are gone | |

**No finding was wrong.** One more fault was found: after a restore the old code shows an exact age (530 s) although an index can have been lost with the restore (30 s is proved). It is repaired and tested. `Truth` in `test_increment16c8c_db.py` is the reference. It keeps what the harness did and when, and divides the lanes by D4 §16. It reads nothing of the product. Most W-53 cases compare every number with it, in data and in the text of the command. In the W-54 case the real supervisor runs with a clock of its own, and its reports go through the real endpoint. The kept `p33r_` and `p33r2_` cases still carry their true times as numbers.

## What stays open

1. After a restart of `upmsd`, first sights and requests are forgotten. The age of embedding work is then only a bound. Text 1 allows this.
2. For embedding, a stage left behind is not proved to be unused. Its text stays "at least" or unknown.
3. If work ended after the lane's present work began, first-run silence is "at least". A lane that was busy without a break then shows less than the truth. No record proves more.
4. Between two polls the reports nearly always cover a little less than 300 s, so `covered_seconds` is usual.
5. A step of the clock can still make an age wrong.
6. The status keeps its database snapshot while it reads (F-B43-08). Contention was not measured.
7. The lanes of the status follow the dispatch during a purge: work that the purge holds back goes last.
8. The seconds that a restore proves are tested with a restore record that the test writes, not with a real restore.
9. `test_W41_the_work_of_a_killed_worker…` fails now and then, `5` for `4`. The same happened once on the unchanged F87. It is outside this piece.
10. **P35R** changes the same line of the `CLOCKED` fixture. Both give `serve` a third argument, `since`.

## Measurements

Synthetic store with 20,003 spans, median of 7, load about 17, one run of each code. "Lines" is the work lines alone, "status" the whole command.

| Case | F87, ms: lines / status | Now, ms: lines / status |
| --- | --- | --- |
| Only new spans | 209 / 845 | 211 / 858 |
| Also an older corrected note | 221 / 836 | 227 / 879 |
| Also held by at least 20 retired parts, each with all spans | 2136 / 2766 | 2938 / 3884 |

**The last case costs about a third more than before.** It is an extreme case. The cause was not examined.

## Checks

Sandbox with TCP, niceness 19, load 14 to 21. Meant were two test processes at most. **For some minutes three ran at once**, when I started a short run beside two others.

- **Passed whole, final code:** `test_worker_leases_db` (59), `test_index_rebuild_db` (84), `test_daemon` (35), `test_index` (47), `test_index_e2` (27), `test_increment11e_repair_db` (19), `test_increment16c_db` (24), `test_increment16c6b_db` (22), `test_increment16c8b_db` (90), `test_increment11a_db` (90), `test_increment10b_db` (58).
- **Failed, and the same case fails on F87:** `test_increment16c8c_db` (65, one: `test_V60_X15_writes_before_during…`), `test_long_text_index_db` (34, one: `…loses_its_registry_session…`). `test_increment16b` (39) has the four sandbox failures that P33R2 names; they were not repeated on F87. `test_increment16c8a_db` (41) has the sandbox failure `test_S6_offsite…` that P33R2 names, also not repeated.
- **Must run outside the sandbox (Unix sockets):** the skipped cases of `QueueProcesses`, `StoppedDaemon` and `test_ENC_1_i_worker_exits_on_an_expired_live_lease…`, with its mutant `c16c8f_enc1_worker_keeps_expired_lease`.
- **Disk.** Two runs of the lease module failed in 16 cases, and one with other errors, while free disk was near the reserve of 13.74 GB. My own leftover test clusters held 1.5 GB of it. With 20 GB free all 59 passed. That disk was the cause is my reading; the 16 refusals did not name it. One index module was stopped then and run again.
- **Mutants:** all 50 `p33r3_` on the final code, four kept older ones and ten older ones with moved anchors fail. All fail at an assertion, but `p19_ends_of_both_lanes_counted` at a missing row. In the first round five survived and two stopped without an assertion. New cases, a safe default and one deletion closed them. The old `p33r2_` status mutants were replaced. Anchors: 3468 definitions, 0 invalid.

## Required answers

- **Material findings:** the nine findings above and open points 1 to 8. No agents were launched.
- **Realized results:** I produced, ran and reviewed synthetic tests, mutants and one timing. Not examined: owner data, a deployment, a real restore, a real restart of `upmsd`, Unix sockets, a qualification run, and the full suite.
- **Variants:** one design. The mark of undated work had three forms: all parts, the last part with all rebuilt ones, all parts again to save lines. The second was kept, because the purge case failed with the third. The rule for ended work had three forms. The middle one was too wide, and the basic case failed. Lines were cut in four steps after the tests passed, and the tests were run again after each. Fixtures were corrected after first runs.
- **D1/D2:** no accepted D1 or D2 text was relied on, so no tensions were searched.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `289b2b93a847e9999c7a21a2cd7f5fed6842cddbfcd4001a7bb9adf0fc0c36b4` |
| `src/upms/daemon.py` | `bdad1704e1ac49a7786c2b669b51134649ccd84a7516953dee929adb9d26fbeb` |
| `src/upms/index_jobs.py` | `211a786ae8f2b36afc3e7f9d9a43a45474a3e42c3ec26ea86d354860f8ba8ea5` |
| `src/upms/resources.py` | `504d80866674afa41437696f3c91d1129f21743d3f3d9497d1c36154b3df9a21` |
| `src/upms/worker.py` | `70d25786bd81301482e959da6ae6b33baf8b53403a899f3e14ef3b4b73c9c7f8` |
| `tests/review_mutants.py` | `eb04bfeb5e561b3ebac924079fcacc2903e2a287d4c41fe6559c595f8f8ff18d` |
| `tests/test_increment16c8c_db.py` | `1b29eb9f017a92135bdf857f5923d1fa09892ec0cdf5e933d28bdd54af14c0b4` |
| `tests/test_worker_leases_db.py` | `094dba5dede069e6b4589c01ac1e5db5c47a96dc579a77ebf560afb29f43f16a` |
