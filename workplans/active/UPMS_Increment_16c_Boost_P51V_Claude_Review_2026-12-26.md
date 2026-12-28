# UPMS increment 16c boost P51V · Claude review

26 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6); builder: Codex (GPT-6.2 Sol) · Base F109 · Text: Amendment 23, draft 13 (not in force)

# PASS

As the trial build that waits for the owner's vote. No must. I found no way in which a warning is missing that draft 13 asks for. Two rare ways leave a warning on, or read a file again, without a reason (02, 03). The main lack is in the tests: the service's start could forget the looks and the tests of this piece would stay green (01). Add that test before the piece is merged.

## Findings

**F-RP51V-01 · limit, first to do · Nothing tests that the start of the service settles open reads.** `daemon.py`, the calls of `archive_looks.start` and `settle_looks`.
- I removed each call in turn. `test_backup_p51t`, `test_backup_p51s` and the three classes of `test_archive_ops` for looks stayed green both times; `test_backup_p51_policy` too, with both calls removed. The other tests that name the journal (`test_backup`, the upgrade tests) do so in helpers only; I found none that checks the calls at the start. The tests of the piece call the two functions themselves.
- Without `settle_looks`, a service killed after a read met bad bytes would keep its credit: the worst class of fault. The product is right today: with an open read and a real start in the same process it shows doubt, "interrupted". Without the call the same run shows none.
- The report of P51U lists the process kill as unbuilt; it does not say that the wiring is untested. Repair: take `scratch/rp51v/t2.py` as a test (about 15 lines) and two planted faults.

**F-RP51V-02 · limit · A copy whose place cannot be proved is read in full again and again, for nothing.** `backup_worker.py`, `look`; `archive_looks.compare`.
- The place is compared after the whole file was read. Run: a copy without a provable place, 22 hours in steps of two: 9 full reads, all "publication_place_unproved".
- It meets a remote copy that was saved before step 48 through an rclone alias, until a newer backup protects; and local folders whose device number changed at a restart (read, not run).
- Repair: hand the recorded place to `look` and compare it before the first byte. About three lines.

**F-RP51V-03 · limit · An entry whose commit loses its answer blocks the reads of that copy until the service restarts.** `archive_ops._observe`, `_enter_look`.
- The entry is in the database, but no thread holds it. `enter` then refuses every later read. Run: one lost connection at that commit after a repaired omission; the file is whole again, three more turns, no read, and "no verified off-machine archive" stays.
- One fault, but in a very small window, and the next day's backup has its own row. Repair: a read turn that finds an open entry on a proved copy closes it as given up. There is one read thread for each target, so nobody else can own it. About three lines.

**F-RP51V-04 · limit · F-RP51T-06 is not answered.** `archive_looks.proved`. While the outcome of an append to the recovery log is unknown, a sound archive gets N instead of C. Neither report mentions it. It goes away with the first saving below.

**F-RP51V-05 · limit · The wait after a failed read has no upper bound and is not reset by a good read.** `archive_looks.close`. Computed (60 s times 2 to the power of the failures): after ten failures 17 hours, after thirteen almost six days. A new backup or a computer restart ends it. The doubling was my own proposal; it lacked the bound. Repair: at most one day, and drop `retry` at a good read. Two lines.

**F-RP51V-06 · limit · A folder that is gone counts as "failed" on a local or declared target,** where the text calls it a definite answer (`LocalTarget.look`). Only the detail of the status differs; such targets never count as off-machine.

**Not of this piece, for the lead.** In the merged base F109, `test_upgrade_serving` already fails: its store at step 40 lacks a function of step 47. I ran `test_the_selected_archive_with_the_live_log` there: `UndefinedFunction`. The restore after an upgrade has no running test in that module until the fixture is repaired. The builder gave only `U6Starts` another store.

## 1. The findings on P51T, and draft 13
| P51T | Now |
| --- | --- |
| 01 failed close | answered: result and place in the queue are kept, tried again every 15 s |
| 02 growth | answered: one row for each living copy, one for the service |
| 03 upgrade tests | answered for `test_upgrade_one_transaction` (35 by the builder's log; the registry test rerun, green) |
| 04 missing tests | answered: four tests, four faults |
| 05 repeated long reads | answered by doubling; see 05 |
| 06 N while the log is uncertain | open; see 04 |
| 07 margin of the 30 days | answered: one day |
| 08 a full read at each computer restart | answered. Run: three copies, new boot: no full read, no warning |
| 09 time zone in `epoch` | answered: UTC |

| Draft 13 | Result |
| --- | --- |
| A cut-off listing raises no doubt | yes. Run: stop with an open listing: same dates, no doubt, no read |
| Five minutes, 30 days | yes, at the limit and just after it |
| A fault already seen is recorded again until it holds | yes, while the service runs. If the service lost its right to serve, the result is dropped, but then it stops |
| Earlier ages are placed once, at the first start in this boot | yes: one row, written before the reads are settled, and kept by later starts |
| A later wall time gives nothing back | yes: an unavailable first sample is stored as such |

## 2. Warnings and reads
- **Missing warning:** none found. Tried by run: reboot, stop with an open listing, a real start with an open read, a missing file. By reading: a late listing from before the last start (number of the start), a late read (its entry must still be open), order against doubt, removal and return, restore, a clock moved either way, two closures of one look, a copy pruned under a running look. The text itself accepts a wrong clock at the first start.
- **Warning without a reason:** 03, 04, and after the upgrade (below).
- **Needless full reads:** 02; and by the text, after a read that was cut off.

## 3. Step 48, restart, restore, new configuration
- The table starts empty. At the first start each living copy with proof gets a row; status says C until one listing and one full read of the newest copy have run on each target. Draft 13 leaves no other way, since old publications have no entry order. Tell the owner: **the upgrade costs one full download for each remote target.**
- Restart: run, see 1. Restore and a target removed and added again: derived from the restore record and the configuration, so there is no gap between the change and the doubt; the builder's two tests are rerun and green. A change of the hour keeps all dates.
- An upgrade from the complete registries through 45, 46 and 47 is admitted; the registry test is rerun and green.

## 4. What can go
443 net lines, 13 of them generated schema and README. Largest first; estimates, not built:

| Part | Lines | Asked for by draft 13? | Price |
| --- | --- | --- | --- |
| Second check of each proof against log and sealed result at every status (`looks.proved`, receipt, `_same_archive_cut`). Instead: check all proofs once at each start and at publication, and keep "proved" in the row | about 40 | No: it asks for proof, not for a new check at each question | Damage to the log after a start shows at the next start. The start page then opens no log file, and 04 is gone |
| `landed` and the two writes around the move (`about_to_land`, `reached_final_name`, `definite`). Instead: one row, written right after the final name exists | about 14 | Partly: "If that order is unclear, report a failed look". A listing entered in the moment between would leave no report | That sentence should then say "has no effect" |
| Binding a local folder by its open descriptor | about 12 | Only "bound to the place"; comparing the place before and after does that | A folder swapped and swapped back during one look; local copies never count |
| `wait` in `check_protection` | 5 | No, only tests use it | Tests join `look_threads` |
| Two readings of a missing folder in `_listing`. Use the exit code for both | 4 | No | A publication then also relies on the exit code |
| Hash in the worker's scratch name; `full=`, which no product code passes; the branch for a given-up listing in `compare`, which nothing calls | about 6 | No | none |
| Times beside revision and restore number in `epoch` | about 3 | No | The doubt would show the time from its own record |

Together about 84: **about 360 lines, 345 without the generated ones.** With the repairs of 02, 03 and 05 (about 8 lines) 330 is not quite reached. I would not cut further: the rest carries order, closure, one result for each copy, the two clocks, pacing and the four warnings.

## 5. Do the faults and runs cover the words?
The 18 faults are killed by the tests they name (builder's log; I ran one of them as a control). I planted six others; all six stayed green in the five modules and classes named in 01:

| Fault | Weight |
| --- | --- |
| The start does not settle open reads | worst: credit after a kill (01) |
| The start stores no first clock and no start number | warning without reason after a reboot; a late result could count |
| A read turn ignores the first clock | each computer restart costs a full read again: the very reason for the third change of draft 11 |
| A declared folder hides "could not be checked" in the loss row | the owner reads the wrong row; also green in 16 status tests of `test_backup` |
| A configured but silent replica does not silence the two warnings | not decided: `test_replica` and `test_increment16c8c_db` may catch it; I did not run them |
| Rows of retired copies are never removed | slow growth |

Missing runs of BK-6, worst first (the list in the report of P51U is honest, and P51V refers to it): the kill after bad bytes with three copies on two targets; restore with a valid file but lost proof; an older copy past its limit beside a bad newest and a declaration; two conditions on one line; the retention control behind an unchanged listing; a move with a look in flight; a real read longer than a listing turn; the read limit of one hour.

**SERIOUS CHALLENGE F-RP51-01 stays open** until the vote: A19 asks for evidence for each statement.

## What I ran and did not check
Realized results that I produced (`scratch/rp51v`): `t1.py` (reboot, first start with step 48, lost commit), `t2.py` (start with an open read, with and without the settling), `mut.py` and `mut2.py`. Rerun and green: `test_backup_p51t`, `ArchiveObservation`, `ArchivePublicationObservation` (38 tests), `U3Registries`. On the base: one test of `test_upgrade_serving`. Fixtures: synthetic archives, a local folder for the provider, PostgreSQL over TCP, a changed boot identity for the reboot.
Only read: product diff in full, builder's reports, most of the test changes only in part, the logs only for the faults and `test_upgrade_serving`.
Not checked: Unix-socket tests, real providers and sizes, a real reboot, kill, sleep or power loss, a physical restore, an upgrade with a real provider, time of the start page (unchanged way, 2.2 ms with seven copies in P51T), the full suite.
Variants: the product, six single faults, one control, and one copy with both start calls removed. D1 and D2 were not relied on; no tensions were searched.

SHA-256: product diff `f998bc272505eddb1b9e408ec6324fa4ccfb0e01cbd350c3301c31221df088d2`; test diff `f1f180359fb2b602b9c9ff4b7fe1e7a4e14d788e783aa9fdf029818e4735e2f5`; builder's report `38da7a4a00cf3e644a538677230a4a953b0b2f150c56a997944597b6f151251c`; draft 13 `bb83a73d7756469e95fc93143a33586b63cf51f052798f596920acad67b5b763`. All files in the builder's table match.
