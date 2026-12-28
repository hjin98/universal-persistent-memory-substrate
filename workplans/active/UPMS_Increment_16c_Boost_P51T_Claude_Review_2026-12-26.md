# UPMS increment 16c boost P51T · Claude review

26 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6); builder: Codex (Sol) · Base F100 · Text: Amendment 23, draft 10

# NO-PASS

The rule for doubt is built rightly: I found no way to get credit where doubt stands. The faults lie beside it. One failed database call can leave a sound backup without credit until the service restarts (01). The record grows by up to 0.9 GB a year for each target (02). The upgrade tests no longer run (03). Several runs that the text names have no test (04). The repairs of 01 and 02 are small; I tried both.

## Findings by weight

**F-RP51T-01 · MUST, high · After one failed database call, a target is never listed again until the service restarts.** `archive_ops.py`, `_observe`.
- A look is entered, then sent, then closed. If the close fails (database briefly unreachable, disk full, connection refused), the error is logged and the entry stays open. The open entry holds the only place for a listing of that target, so each later turn enters nothing. A full read of one archive can stick in the same way.
- Run: a sound archive, one planted `OperationalError` at the close of a listing. Three later turns: no listing, "protection could not be checked" each time. Only the settling that belongs to a start freed it, and that puts the archive in doubt, so the whole file is read again.
- The owner sees C with an old date and no failed look: nothing says why.
- Repair, tried: keep the result in the thread and try the close again every 15 seconds until it is recorded or the service stops. With it the same run keeps its credit, without doubt.

**F-RP51T-02 · MUST, medium · The record of looks grows without end.** `archive_looks.close`; `0046_archive_looks.sql`.
- Each listing leaves a row for good: one a minute for each target, with the scope and the result. Nothing deletes it and the service has no right to. Nothing reads a closed row either.
- Measured: 20 listings, 20 rows; about 0.55 KB with one copy, 1.7 KB with seven. Computed: 0.3 to 0.9 GB a year for each target, plus log and backups of the database.
- Repair, tried: `close` deletes the row and takes its closing number in the same statement; grant DELETE; drop the columns `closed` and `result` and the condition of the index. A late delivery finds no row and is discarded as now. The 13 tests of `test_backup_p51t` pass. Do it before 0046 is committed anywhere, since the step cannot be changed afterwards.

**F-RP51T-03 · MUST, medium · The upgrade tests fail before they begin.** `tests/test_upgrade_one_transaction.py`, `Box`; `daemon.py` 404.
- The fixture makes a store at step 40 by starting the present service on it. The start now reads the new table, which step 40 does not have: `UndefinedTable`.
- Run: `test_registries_that_the_table_rejects_are_refused` passes in F100 and errors here; `test_the_selected_archive_with_the_live_log` (`test_upgrade_serving`) errors the same way. By reading, all 27 tests of the first module that use the fixture, and those of the second, are hit. These are the tests that protect the owner's data in an upgrade.
- The builder changed the first module and lists it, but its report does not say that these tests no longer run.
- The product is right to demand its table: a real start on step 40 is refused earlier. Repair: let the fixture make its old store without the look journal (one shim over `settle_looks` and the journal calls), then run both modules.

**F-RP51T-04 · MUST, medium · Runs that BK-6 names have no test, and the report does not say so.** Four planted faults left `test_backup_p51t`, `ArchiveObservation` and `ArchivePublicationObservation` green:
- only the newest archive ever gets a turn for a read (BK-6: "While a bad newest archive waits, an older sound one is read");
- older archives are read although a newer one protects (needless downloads);
- a listing entered before the final name exists counts as if the name were there (BK-6, "New archive"); a good new backup would then be found bad;
- a read is due only after its date has expired ("nearing expiry").
- The product does the first two rightly (run with three copies). Repair: one test for each, and a list in the report of the BK-6 runs that are not built.

## Limits
- **F-RP51T-05 · A file that needs more than an hour is tried again and again.** Publication accepts the provider's digest; after a computer restart a full read is due, is cut off after 3600 s and never succeeds. The wait grows by one minute each time. Computed: 21 tries of one hour on the first day, 94 in a week. The reason `read_time_limit` appears only in the detail of the status. Repair: double the wait instead of adding a minute.
- **F-RP51T-06 · "No verified archive" while the log's head is uncertain.** After an append to the recovery log whose outcome is unknown, `proved` returns nothing and status and start page say N for a sound archive, until the log is settled. Run with the state set by hand. Repair: say C when the proof cannot be read.
- **F-RP51T-07 · The monthly read starts one minute before the date expires.** Every read that takes longer brings C for the rest of its time. Only an owner without new backups for 30 days meets it. Repair: one day instead of `INTERVAL`.
- **F-RP51T-08 · Every computer restart costs one full read** of the newest archive on each target, and C until it ends. The text allows it.
- An archive whose place was named through an alias before this change stays without credit (the report says so).
- `test_increment16c8b_db` now asks for the last success where it asked for a copy that protects. That fits the text, but demands less.

**Wish · F-RP51T-09.** `epoch` stores times as text beside the revision number. The number alone is enough, and a session with another time zone could not then raise a needless doubt.

## 1. Is every sentence built?
| Sentence | Place | Test |
| --- | --- | --- |
| Which archives: proof, no exit, place still configured | `looks.proved`, `Publication.eligible`, `epoch`, `_archive_status` | yes |
| Off-machine as established at publication; declared stays declared | `_archive_status` | yes (older tests) |
| Read: all bytes; publication counts, also by digest, kind shown | `_publication_look`, `view` | yes |
| Listed: complete listing; publication alone does not supply it | `look_listing`, `compare` | yes |
| Expected value missing: no date, reason shown, no read | `compare`, `view`, `_enter_look` | yes; "no read started" not |
| Bound to place and name; unresolved is a failed look | `compare`, `LocalTarget.look` | yes |
| Bad, failed, missing folder | `compare`, `look_listing` (exit code 3) | yes |
| Own result for each archive; order at entry | `register`, `land`, `scope` | result yes, order no (04) |
| Doubt: entry first, one closure, start settles, late results dropped | `enter`, `close`, `settle_looks` | yes; a failed close no (01) |
| Restore, removal, return: doubt in the same change | `epoch`, `state` (derived, so no gap) | yes |
| Limits, sleep, clock steps, date ahead | `age`, `usable` (boot clock) | yes, by a controlled clock |
| Work: a listing each minute, turns, waits, no blocking | `check_protection`, `_enter_look`, `due` | blocking and waits yes, turns no (04) |
| Too large: say so | reason `read_time_limit` | none |

Beside the text I found only a wider error net in the backup worker (`ValueError`, `TypeError`, `KeyError` of any operation become "target unavailable"); it can hide a fault of our own in a publication. Limit it to `look`.

## 2. Attempts to get credit where doubt stands
None succeeded. Run (builder's tests, which I reran and read): a good look entered before a doubt and delivered after; a bad late result after two newer good ones; a given-up look delivered late; settling interrupted between two closures; a target removed and added again, with both late results; a restore record with a late result; clock back and forward. Run (mine): stop with an open listing. Read: entry, closure and all file summaries are one transaction each; the order is one database sequence; one service holds the instance, and a second pair of threads would meet the unique index.

## 3. Sound without credit, bad with credit
| Case | How long | What the owner sees |
| --- | --- | --- |
| Close failed once (01) | until a restart | C, old date, no reason |
| Read longer than an hour (05) | for good, after a computer restart | C, "last tried"; reason in the detail |
| No expected digest, or place unproved | for good | C; reason in the detail |
| Proof cannot be read (06) | until the log is settled | N, wrongly |
| Two files of one name at the provider | while both stand | C, "listing incomplete" |
| Bad bytes of the same size, no digest in the listing | up to 30 days | credit; the text accepts this |
| File deleted | to the next listing, at most about two minutes | then N |

## 4. The start page
It reads only the record, by index, plus two entries of the local log for each living copy. Measured: 1.3 ms with one copy, 2.2 ms with seven (largest 6.5 ms). With 60,000 closed rows beside them, the two queries used the index and took under 0.1 ms. So the number of looks costs no time, only space (02).

## 5. Size
447 net product lines; 249 are the new module. The text really demands order, closure, scope, place, two clocks, pacing and the four warnings. **I do not think 200 is reachable with this text;** about 350 to 380 is (estimates, not built):

| What could go | Lines | Price |
| --- | --- | --- |
| A second check of the proof against the log at each status (`looks.proved`, the receipt) | 35 to 45 | The status would trust the proof stored at publication; damage to the log would show later |
| The listing's part of the journal (next paragraph) | 25 to 35 | A sentence of the text changes |
| Binding a local folder by its open descriptor | about 12 | A folder swapped during a look could be misread; local copies never count as off-machine |
| The shared lock over the workers' scratch copies: give each kind its own name | about 8 | none that I see |
| `closed`, `result`, times in `epoch` | about 6 | none |

**The sentence that costs more than it gives:** "A listing given up or found open raises doubt for every archive at that target that may already have reached its final name at entry."
- Cost to the owner, run with seven copies: one stop while a listing is open put 7 of 7 in doubt, the warning came on, and the newest archive was read in full again. A listing is open for some seconds of every minute, so a few in a hundred stops hit it.
- Gain: only an omission or a wrong size that was seen, not recorded, and gone again at the next listing a minute later.
- Proposal: "A listing given up or found open is a failed look." The doubt for a given-up **read** stays; it is worth its price. A listing then needs only its number and scope while it runs, and no stored row. That also removes most of 01 and 02. BK-6, "Open looks", and the third and fourth sentence of "Doubt" would have to follow.

**Second, smaller:** the two-minute limit beside one listing a minute. Turns come 60 to 75 seconds apart (read), so one failed listing already leaves a gap with a warning. Five minutes would bear it and cost the owner three minutes of freshness.

## 6. The earlier findings and the older tests
F-RP51S-01: repaired (publication counts, no 30-second cut, settings keep the dates), except 05. -02, -03, -04: repaired. -05: the four faults have tests; I read them and the builder's log, and did not run them again. -06: repaired; after bad bytes two reads, then the wait (run). -07: repaired. -08: a failed listing keeps the dates; sleep and clock are covered by the boot clock.
- `test_overview`, `test_overview_replay_db`: only "copy" became "archive" in the N line, which is the wording of the core. Right.
- `test_increment11e_repair3_db`: one word less in the synthetic checkpoint, because the new line costs one more stand-in token. The limits asserted are the same. Right.
- `test_increment16c8e_db`: the time left the line where no look decides; waits for the first listing. Right.
- `test_backup`: the fixture now takes the looks itself and goes round the worker process; the worker is tested in `test_archive_ops`. Acceptable.
- Upgrade tests: numbers follow the new step rightly, but see 03.

## 7. If the owner says No
Take back: `archive_looks.py`; `settle_looks`, the look threads and `_enter_look`; the journal calls in `publish`; credit by a provider's digest at publication; the dated status, its rows and the C wording; the tests P51T. Put back the check of A19 with its known fault: it does not fit the time of the start page. Stay, once committed: step 46 with its digest, its schema record and the upgrade path from 45, with an empty table that nothing uses. **So do not commit step 46 before the vote; then a No costs nothing.** Worth keeping either way: a missing folder known by the exit code, not by words in an error; N from the records alone; the replica's time.

**SERIOUS CHALLENGE F-RP51-01 stays open** until the vote: A19 asks for evidence for each statement.

## What I ran and did not check
Realized results that I produced (`scratch/rp51t`): `t1.py` (failed close, log state, growth, plan of the queries), `t3.py` (time, stop with an open listing), `t4.py` (turns), four planted faults and one control, the prototype `proto.diff`, the read bound with a stand-in program. Rerun and green: `test_backup_p51t`, `test_backup_p51_policy`, `test_backup_p51s`, `test_backup_p51r`, `ArchiveObservation`, `ArchivePublicationObservation`, one test of `test_overview`, five of `test_increment11e_repair3_db`. Synthetic archives, a local folder standing in for the provider, PostgreSQL over TCP.
Only read: diff, builder's report and logs, `test_overview_replay_db`, the other older tests.
Not checked: tests that need Unix sockets (the service-process runs of BK-6 and BK-7 in `test_increment16c8e_db`, `_8b_db`, `_8f_db`, and `test_replica`); real providers, sizes and speeds; true sleep, restart, power loss; a real restore; a real upgrade; the builder's nine faults; the full suite. The core 6.34 is not in the copy: I used its sentences as the draft quotes them.
Variants: the product, five single faults, one prototype of the repairs of 01 and 02 (kept because both runs then pass). D1 and D2 were not relied on; no tensions were searched.

SHA-256: diff `0fe1c8c5d857ec6f9932cddb849dfd884b3dd365b56e448a9ad68c2f9e0ada4a`; builder's report `08064d2e9facb78400ba79ce958da5337c4011c7d0c793d8d7aa72fefdc860a4`; draft 10 `f898fe6bf349bfcd0be3c7b9c2c05e74aafc0b6289211c0b73ae185377288821`. All 23 changed files match the hashes in the builder's report.
