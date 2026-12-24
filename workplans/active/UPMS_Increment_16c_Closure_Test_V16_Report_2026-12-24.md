# UPMS increment 16c: closure test for V-16 after Amendment 5

- Date: 24 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Case text: V-16 as amended by `UPMS_D4_0_85_Amendment_5_Draft_4_2026-12-24.md` (D-215). Method: SSDP 7.2.1.
- Only tests, the mutant list and `tests/README.md` changed. `src` and `tools` are identical to commit 940e88f.

## Result in short

**The product fails V-16, and it is not a matter of seconds (F-S1-05).** After a base backup the archive command stops for good. No later segment reaches the secondary, and the day's first base is never published. The real-time test is red for this reason.

| Part | State |
| --- | --- |
| Real-time cases (three) | Built. **Red on the product**, all three |
| The same cases on a throwaway copy with a two-line repair | Pass: 21 commits, highest age 305.7 s of 900 s |
| Faults of the delivery and the deadline | Built, pass on the product; the four named mutants fail |
| Eight simulated days | The existing test did not cover it. New test, passes; both mutants fail |

**The stand-in.** This sandbox refuses Unix sockets, and the replica's log service needs one. All tests here with a replica ran in a throwaway copy where loopback TCP replaces the sockets. PostgreSQL, the archive command, the worker and the files are real. **Nothing of this has run with real sockets.**

## F-S1-05: the archive command refuses PostgreSQL's backup history file

- **What happens.** After every base backup PostgreSQL also gives the archive command a small file, for example `000000010000000000000002.00000028.backup`. `replica_backup.spool` accepts only names of 24 hexadecimal digits and answers with an error. PostgreSQL then retries this file and does not go on to later segments.
- **Seen.** In each of the three cases: 2 segments archived, then 15 failed attempts on that file, no base backup on the secondary. In a separate probe four more switched segments stayed on the primary, waiting.
- **When it starts.** With the first `pg_basebackup`: the one that creates the standby is enough. The daily base of the product does it too.
- **Consequence.** In replica mode the write-ahead-log leg to the secondary is dead from the start. I infer, and have not tested, that the primary's log directory then grows without limit, and that the `.history` file after a promotion is refused in the same way.
- **Why no test saw it.** The older tests hand the segments to the spool themselves, and the superseded test ran without a base backup.
- **For the repair.** The code comment says that a history file must not be claimed as archived. Whether to acknowledge it without keeping it, or to ship it, is a decision for the owner of D4 14.3. My throwaway repair acknowledges it and keeps nothing; that is a probe, not a proposal.

## Measured ages

**All values are from the throwaway copy with the repair, not from the product.** One run of the final test, with other test runs on the machine at the same time.

| Case | Commits | Highest age | Outcome |
| --- | --- | --- | --- |
| Steady, three timer switches, a commit just after each | 18 | 63.6 s | delivered |
| First commit after a normal restart | 1 | 305.7 s | delivered |
| Last commit after 150 s without one (and the one before) | 2 | 45.8 s (last commit: 16.4 s) | delivered |

- No case was masked. The timer closed each segment of a timed commit after 60.0 to 60.7 s; after the restart, after 299.8 s.
- An earlier run gave 63.0, 305.6 and 45.4 s. In it the restart case was judged inconclusive, see "Variants".

**Build and settings.** PostgreSQL 16.15; segments of 16 MB; `archive_mode = on`, `archive_timeout = 60 s`, `archive_library` empty, `checkpoint_timeout = 5 min`, `max_wal_size = 1 GB`, `wal_level = replica`, `fsync` and `full_page_writes` on, `synchronous_commit = local` with one synchronous standby named. The test prints them with each case.

**Secondary.** A directory on the same machine and disk as the primary.

**Workload.** User captures of one short text through the product: every 10 s in the steady case, otherwise single ones. The product's own commits run beside them, for example when the worker records a shipped segment: 85, 30 and 46 commits in the log of the three cases, the captures included. So the primary is never quite idle.

**Restart.** The daemon's instance is closed, PostgreSQL is stopped with `pg_ctl -m fast` and started, then the instance and the worker start again.

## How the test judges (`tests/test_replica.py`)

- **What is required** comes from the primary's log: the capture's transaction number, its commit record with first and last byte (`pg_walinspect`), and PostgreSQL's own names for every segment from the verified start to that byte.
- **The start** is the last segment of the day's base backup on the secondary. It is compared like the others.
- **The content**: each file on the secondary is decrypted and compared with the primary's whole segment. A replication slot of the test keeps the primary's files.
- **The time** runs from before the capture is sent until the first sync of the directory that began with the name in place and the file itself synced. The test watches the real `fsync` calls.
- **Inconclusive** is a failure. It is given when a timed segment was full, was closed after less than 59 s, or holds a backup or shutdown record after the first commit, and when PostgreSQL's log names a checkpoint that was not started by time.
- The test ends when every outcome is known, 900 s after the last commit at the latest. I read "through the final deadline" in this way: waiting longer cannot change an age. The reviewer should check this reading.

`SecondaryWalInRealTime` runs the cases side by side, each on its own primary and secondary: about six minutes, set by the restart case. On the product it ends after two and a half minutes, because no verified start appears within 120 s of the switch by the fixture.

`WalOutcomes` checks the comparison without a database: exactly 900 s is delivered, 900.001 s is late, and each fault has its own name.

## Mutants

| Mutant | Fails at |
| --- | --- |
| `s1_v16_segment_acknowledged_but_omitted` | outcome "missing" |
| `s1_v16_segment_truncated` | outcome "differs from the primary" |
| `s1_v16_segment_left_in_the_spool` | outcome "left in the spool" |
| `s1_v16_name_not_synced_after_it_is_visible` | outcome "late"; the clock is moved past the deadline |
| `c15b_weekly_base` | one base on each simulated day |
| `c15b_fourteen_day_retention` | nothing older than seven days |

The first four fail in `SecondaryWalPath`, which uses the real archive command and worker, but closes the segments itself and takes the history files away. So it passes on the product and is no evidence about timing. The old mutant `s1_v16_every_other_segment_is_dropped` is gone with its test; the first row replaces it.

## Eight simulated days

`test_V16_T84_matched_physical_cut_and_rotation` counts nine bases at the end. It does not check each day, nor the moment just before seven days. New: `ReplicaDailyBases`, with three or four passes of the worker a day. It asks for exactly one base a day; payloads and keys at the base's own position; nothing seven days old in the inventory or on the disk; the first copies still there one second before seven days and verifiably removed at seven days.

## Not covered

- Real Unix sockets; a secondary on another machine or disk; a power failure. A finished `fsync` is taken as durable.
- High load, segments that fill up, a backlog, a daily base during the workload, an unclean restart, a promotion.
- Recovery after the loss of a site (X18). This test says nothing about it.
- Restoring from the shipped files.

## Runs

| Run | Result |
| --- | --- |
| `tests.test_replica`, complete, here | 67 tests, passed, 36 skipped (no Unix sockets) |
| `tests.test_replica`, complete, stand-in | 67 tests, no skips; only `SecondaryWalInRealTime` fails, in its three cases |
| `SecondaryWalInRealTime`, throwaway repair | passed, 351 s |
| Six mutants above, stand-in | all fail as named |
| `review_mutants.py --check-anchors` | 2160 definitions, 0 invalid |

## Statements

**Findings.** F-S1-05 above. It is material: V-16 fails and the physical backups of replica mode do not work. My tools gave no other finding. No agents were used.

**Realized results.** I produced and read synthetic test results and the ages above. I examined the printed records of the final and the earlier run, the module logs and the failing assertion of each mutant. I did not examine other settings, other machines or real data.

**Variants.** Real-time test: 4 versions, on one line of development. The first two broke while looking up the start segment, before any commit was timed. The third measured everything, but called the restart case inconclusive because the segment held the shutdown record of the restart itself. That record comes before the timed commit and cannot close its segment, so the fourth looks only at the log after the first commit. I made this change after seeing the ages; it changes no limit and no age. The other new tests have one version each. Product variants: the unchanged product and one throwaway repair.

**Recorded tensions with D1 or D2.** I relied on no text with an open tension against D1 or D2. The criterion was loosened after a failed test (F-S1-02, F-S1-03); the owner knew this (D-215 section 4).

**SERIOUS CHALLENGE.** None new. The text can be met: the throwaway copy meets it.

## Changed files

| File | SHA-256 before | SHA-256 after |
| --- | --- | --- |
| `tests/test_replica.py` | `44629f978a1c55d66dc85cd3cda4e09bd35ec0186133700bcaede88c43cf551c` | `a115b6b0cd0af48bf28cbb461a6f0061f1ecb618e5756779b6b53cc23229e3ea` |
| `tests/review_mutants.py` | `9332584f672442257ca85d75e92d3d22cd98e1bc5bda46720a63a07d1d99eaad` | `76c23c00565c9c08685adea872b1f7ade3c7673f8d8d2da7b53911c44f36d047` |
| `tests/README.md` | `72475577a1e21993b449cb987a112829302367ce10f1f54c7cb92c44db740b07` | `fb50fc182aca7ecf72f32453b2c5dde5b4eeafa780153fe21942681c856e93c7` |

"Before" is the state after the repairs of part 1 (its own report).
