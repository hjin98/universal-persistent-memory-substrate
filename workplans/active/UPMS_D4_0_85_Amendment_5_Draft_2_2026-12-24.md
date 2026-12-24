# D4 0.85 · Amendment 5, draft 2: local WAL staging target in replica mode

24 December 2026 · SSDP 7.2.1 · D4 · Written by Claude (AI, Opus 5.6), with most of the wording taken from Codex's review · **PROPOSED, not ratified.** It needs the owner's ratification. It replaces draft 1 (`UPMS_D4_0_85_Amendment_5_Draft_1_2026-12-24.md`), whose review is `UPMS_D4_0_85_Amendment_5_Sol_Review_2026-12-24.md`.

**Changes:**
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (SHA-256 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`), §14.3;
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), V-16 and C-14.3-6;
- `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` (SHA-256 `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc`), §3.5, the row "Backups with the replica".

The first two are in force by D-209, with Amendments 1 to 4 (D-210 to D-212, D-214). This amendment concerns only the mode with the online replica. WAL is PostgreSQL's write-ahead log.

## Why

D4 §14.3 fixes `archive_timeout = 60 s`, and V-16 asks for "WAL gaps ≤ 60 s". The first test that measures the gap misses it (F-S1-02), and the first interval after a start of the database is much longer (F-S1-03).

| Measured on a test cluster under steady commits | Seconds |
| --- | --- |
| Gap between two archived segments, timer 60 s | 59.92 to 60.49 |
| Age of the oldest commit in a segment when it is archived | 60.06 to 60.72 |
| The same for the first segment after a fresh start, two runs | 300.31 and 300.35 |
| The same with a checkpoint requested shortly after the start, one run | 60.38 |

These test-cluster observations show that a 60 s switch setting can miss a 60 s local publication criterion. A checkpoint request shortened the first interval in one trace. The precise cause and the 50 s product path still require qualification. The 10 s difference is nominal headroom for switching, queueing and durable publication. Site-loss recovery requires its own evidence.

## Text

**1. The timer.** In D4 §14.3, "(`archive_timeout = 60 s`)" becomes "(`archive_timeout = 50 s` with the online replica enabled; see Archive interval)".

In the profile, §3.5, Backups with the replica, replace "`archive_timeout` of 60 s" with "`archive_timeout` of 50 s (D4 §14.3, Archive interval)". The row requires encryption before transmission, secondary storage, matching snapshots and rotation within 7 days.

**2. The interval and the start.** In D4 §14.3, after the table of fault classes, add:

> **Archive interval.** In online-replica mode the local WAL staging target is 60 s from each WAL-logged commit on the writable primary to durable publication of the complete segment containing its commit record in the primary spool. V-16 qualifies the target under its declared conditions. A missing or late segment misses the target even if the archive command later succeeds. The site-loss, recovery-log and recovery-cut rules in §§14.3–14.4 govern recovery claims.
>
> Before the first UPMS write transaction with replica backups active on each writable-primary start, the replica startup path establishes that the archive timer is active, including when it attaches to an already-started primary. If replica backups are enabled on a running primary, establish the same condition at enablement before claiming the target. The initial implementation uses a successful PostgreSQL checkpoint through an authorized startup principal once the primary is writable. On failure, report replica archive initialization failed and leave the timing target unqualified. Preserve the existing commit, replication and recovery-log rules.

**3. The evidence.**

> **V-16.** In replica mode use the eight-day simulated case for one base per day, matching payload and key-inventory snapshots, and seven-day rotation. Keep the weekly-base and 14-day-rotation mutants. Separately, record the PostgreSQL build, effective settings and workload. Assert 50 s. Use the normal replica startup path and real archive command. Drive low-volume WAL-logged commits through at least three timer-driven switches and from the first commit after restart. Also commit once after idling, then go idle again. Map each stimulus commit record to its expected segment and timeline, and verify the intervening segment sequence independently of the files that arrive. Measure commit and durable spool publication on the same elapsed-time basis. Fail on a missing segment or age over 60 s, including at the final commit's deadline. A measurement whose uncertainty straddles 60 s does not pass. Exclude fixture-triggered switches, checkpoints and base backups from timing windows. The settings check rejects a 60 s mutant. The startup check detects omitted initialization even if another wake-up masks the delay. The publication oracle rejects both a command that acknowledges every second segment without publishing it and a successful publication after the deadline.
>
> **C-14.3-6.** Daily base backups, matching snapshots and seven-day rotation (T13(d), T84, V-16 structural branch); effective WAL setting, startup initialization and local staging target (V-16 real-time branch). Revised timing evidence pending.

## Choices, proposed

| Choice | Value | Why |
| --- | --- | --- |
| The timer | 50 s | The number of 60 s in V-16 stays; the spare 10 s are nominal |
| What is measured | The age of each commit, not the time between files | It is what the local archive lacks. An empty measurement window has no deadline |
| The weaker way | Not taken; the owner may prefer it | Keep the timer at 60 s, require it and a complete local chain, and have V-16 only report the measured ages. It is coherent with core 6.34, since the bound for a lost site is 15 minutes, and it needs less. It gives up the local target of 60 s |

## Effect

- **Product.** One setting and its check in the backup service; the initialization on the replica's startup path.
- **An existing instance.** An existing replica-mode primary must use the new effective setting. A mismatch makes the physical backup tick fail with `archive_failed` at `wal_configuration`; the current status surface records the exception kind and time. No instance is deployed.
- **Capacity.** At 16 MiB per segment, timer-driven switches every 50 s produce about 72 segments per hour versus 60, or about 189 versus 157.5 GiB over seven days if all such output is retained. This is an illustrative volume per retained stream. Size-driven and forced switches can add files, and a stalled archive can accumulate WAL. Qualify the primary reserve and secondary capacity before enablement.
- **Upstream.** Core 6.34 names no timer; nothing in it is narrowed.

## Changes from draft 1

F-A5-01 to -04 are taken in the reviewer's words, with the optional wording. Draft 1 promised the 60 s "while the archive command succeeds"; that exception was circular, and success of the command does not show that the file was on time.

## What would reopen it

Any reproducible deadline miss at the start, idle or under load; a failure of the archive's continuity or of a recovery cut; a capacity breach in the bound deployment.
