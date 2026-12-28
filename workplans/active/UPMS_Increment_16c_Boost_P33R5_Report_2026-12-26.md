# P33R5 · The times in the status, last round · 26 December 2026

D4 implementation, SSDP 7.2.1, on snapshot F115. It answers F-B57-04 to -08 of `UPMS_Increment_16c_Boost_P54U_P33R4_Sol_Review_2026-12-26.md`. The measure is Text 1 of Amendment 20 (D-231): an exact value shown is true, a bound holds, needed work does not vanish. More sharpness is not a goal. Not independently reviewed. Nothing was committed.

## Findings

| Finding | Answer | Sentence of Text 1, and what was done |
| --- | --- | --- |
| -04 poll and end just after the snapshot | answered otherwise | "Use the last observed request for that kind if there is no gap after it." The snapshot and the copy of the process state are two neighbouring statements. A poll between them was truly observed while the answer was made. No number is untrue and none contradicts another by more than the answer's own duration. The probe puts 20 s between the two statements by hand. |
| -04 older reading loses its bound | limit | "Otherwise give the greatest established age or lower bound as a lower bound, or say unknown." The older answer says unknown. That is weaker, not untrue. |
| -04 disk sample, backup and archive ages | answered otherwise | They are not work lines, and Text 1 does not govern them. They belong to other pieces. |
| -05 request and rotation after a restore | repaired | "Date outstanding work from the earliest still unserved … rebuild request, key rotation". Only the text counts from the restore now, because a part from after the backup can have served it. |
| -05 abandoned and failed attempts | repaired | "A failed or lost attempt does not change this time." An abandoned attempt, a failed append and a failed merge no longer count as an end of work. A failed rebuild still does: its last batch can fail and the rebuild is published all the same. |
| -06 child takes its predecessor's time | repaired | "A report must establish the interval it covers." The parent keeps the start of each child and takes no earlier time from it. |
| -06 one ID counts twice | repaired | "count each reported worker self-exit over its leases once". `upmsd` keeps one entry for each ID. |
| -06 revoke report with a deadline status | limit | The exit counts once and at the right time. Only the reason can be that of the other thread. |
| -07 stages from older code | answered otherwise | No store from before this version is installed. The special branch for parts without ranges is gone. The README says in one sentence that a store built by earlier code needs a rebuild of each tier. |
| -08 cost | limit | Text 1 sets no time limit. Nothing was measured this time. |

## What was taken away

- The branch of the age query for index parts without span ranges, with its test and its mutant.
- The rule by which a late reading changed what a newer one had stored. Now a late reading stores nothing. This costs sharpness: a loss that only the late reading saw earlier is dated from the newer one. The bound stays true. The expected value of `test_p33r4_W53_readings_that_end_in_another_order` changed for this reason from 20 s to 10 s. The case that nothing comes back which was gone is unchanged.

Lines, F115 → now: `index_jobs.py` 1563 → 1562, `resources.py` 389 → 388, `worker.py` 1061 and `daemon.py` 3305 unchanged. **Net two lines fewer.** The two repairs in the store query and the two in the process code used up the rest.

I kept the time of the cut in the pause queries, although it is more than this measure asks for. It answers F-B52-08, B57 found no fault in it, and taking it out would save about one line.

## What stays open

1. **A completion that the restore lost.** A rotation or request can have been completed after the backup. The restored store shows it as pending, and its age counts from its own time, without a mark. I read "still unserved" as said of the restored store. Nothing in that store says otherwise. If the owner reads the sentence differently, the age must be marked as a bound again.
2. An abandoned rebuild can drop the unusable parts of an older stage when it begins. If those parts were the only reason for the rebuild, work ended there without a record. The silence of a lane that nobody ever asked can then be too short and unmarked. I found this by reading and built no case.
3. A failed rebuild, a language found later and other commits still turn an exact silence into a bound. That is weaker, not untrue.
4. A child with no believable report still counts from when the parent noticed its end, and the coverage starts anew there.

## Checks

Sandbox with TCP, niceness 19, load 9 to 19, at most two test processes, 19 to 22 GB of free disk.

- **New tests:** five. On F115 four fail as they should: 50 s for 150 s after a restore, 80 s "at least" for 110 s after an abandoned attempt, a second child whose old time was taken, one ID counted twice. The fifth, for the failed last batch of a rebuild, passes on F115 and guards the new rule.
- **Passed:** `test_worker_leases_db` (64), `test_increment10b_db` (59), `test_increment16c_db` (24), `test_index` with `test_daemon` (83). Of `test_increment16c8c_db` only `DueSince`, `LaneSilence` and `StatusForAnother` (37).
- **Failed, not from this piece:** `test_allocation_growth_db` one case, `test_W18_two_gib_allocation…` (`forbidden`), also on F115. `test_increment16b` the four sandbox cases already named in P33R3 and P33R4, not repeated on F115.
- **Mutants:** all 7 `p33r5_`, 23 `p33r4_` and 49 `p33r3_` fail at an assertion. One of mine, `failed_rebuild_ends_nothing`, survived the first run; its test was made sharper. `p33r4_exit_without_an_id` stopped at an unpacking error in the new code; it now removes only the check of the ID and fails at its assertion. Two older ones were removed with the code that they changed (`p33r3_old_parts_not_read`, `p33r4_slow_reading_forgotten`). `p19_ends_not_in_the_status`, `p19_reason_not_told` and `p29_worker_ends_outlive_window` fail at an assertion, `p19_ends_of_both_lanes_counted` at a missing row, as before. Anchors: 3769 definitions, 0 invalid.
- **The reviewer's probes** ask for the old faults. The four for -05 and -06 now fail: 150 s, 110 s, a gap, and one end. The three for -04 and -07 still pass, as the answers above say.
- **Needs Unix sockets, to be run outside:** the skipped cases of `test_daemon`, `QueueProcesses` and `StoppedDaemon`, and the three `HostWiring` cases of `test_increment16b`. Nothing new of this piece needs them.

## Required answers

- **Material findings:** -05 and -06 were right and are repaired; open points 1 and 2 are mine. No SERIOUS CHALLENGE. No agents were launched.
- **Realized results:** I produced and ran synthetic tests, mutants and the reviewer's probes. Not examined: owner data, a deployment, a real restore (a restore record was inserted), Unix sockets, the cost, the full suite, the full mutant list, and the index and deletion modules that P33R4 ran.
- **Variants:** one design. The list of outcomes that end work had two forms; the shorter one stayed. Three fixtures of new tests were corrected after first runs: one had an undefined name, and the one for the failed last batch needed more notes, a note that no part had held, and an earlier stage. All data are synthetic and none was held out.
- **D1/D2:** no accepted D1 or D2 text was relied on, so no tensions were searched.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/index_jobs.py` | `d51e4bad100109edbc89999458c2679193a821e3c8973bf8a836f814fe28d79f` |
| `src/upms/resources.py` | `7e1143668463d25b94d92797147d64857a23b0922023149016eb5a1c087d7873` |
| `src/upms/worker.py` | `9153937dde489bce5ea8c905b910b06cc69c49aa8729da5b2c0dd0a38a04e6ea` |
| `src/upms/README.md` | `180ac5b15c0f6b5ad81ec0c0d9c36f5a530cee83115720f7403ea09d67df9c3d` |
| `tests/test_increment16c8c_db.py` | `31c5887353e7534c625e0a7583e94f0504d6c00e68cc0d01d9630892590fc1f7` |
| `tests/test_worker_leases_db.py` | `f7b2f34cb876763b79b95c79617313a1333739472e608f5186bab516dc71560e` |
| `tests/review_mutants.py` | `e11a1e39ba38d85b1158d2dbc16610a0de9c85acfd0f24e780a8157d1b21c6a0` |
