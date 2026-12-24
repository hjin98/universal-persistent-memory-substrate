# D4 0.85 · Amendment 5, draft 1: the write-ahead log reaches the archive within 60 s

24 December 2026 · SSDP 7.2.1 · D4 · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified.** It needs a review by another model family and the owner's ratification.

**Changes:**
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (SHA-256 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`), §14.3;
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), V-16 and C-14.3-6;
- `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` (SHA-256 `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc`), §3.5, the row "Backups with the replica".

The first two are in force by D-209, with Amendments 1 to 4 (D-210 to D-212, D-214). It concerns the mode with the online replica only.

## Why

D4 §14.3 fixes `archive_timeout = 60 s`. V-16 asks for "WAL gaps ≤ 60 s". The first test that measures the gap shows that the two cannot both hold (F-S1-02), and that the first interval after a start of the database is much longer (F-S1-03).

| Measured on a test cluster, with a commit at least every 0.1 s or so | Seconds |
| --- | --- |
| Gap between two archived segments, `archive_timeout = 60 s` | 59.92 to 60.49 |
| Age of the oldest commit in a segment when the segment is archived | 60.06 to 60.72 |
| First segment after a fresh start of the database: age of its oldest commit | 300.3, twice |
| The same, with a checkpoint requested shortly after the start | 60.4 |

PostgreSQL acts only after the whole timeout has passed, and the copy takes time on top. After a start, its checkpointer process seems to sleep for `checkpoint_timeout` (300 s here) before it looks at `archive_timeout` for the first time; a checkpoint request wakes it. That explanation fits the measurements and was not traced in PostgreSQL.

The bound of core §14.2 for a lost site, 15 minutes, is met in all of these cases.

## Text

**1. The timer.** In D4 §14.3, "write-ahead-log archiving (`archive_timeout = 60 s`)" becomes:

> write-ahead-log archiving (`archive_timeout = 50 s`, so that a commit is in a completed archive file on this machine at most 60 s after it was made; see "Archive interval" below)

The row of the profile says "`archive_timeout` of 50 s".

**2. The interval and the start.** After the table of fault classes, add:

> **Archive interval.** With the online replica enabled, every commit is in a completed file of the write-ahead-log archive at most 60 s after it was made, while the archive command succeeds. After each start of the database, `upmsd` requests a checkpoint before its first commit on it, so that the timer runs from the start. If the archive command fails or is late, the state is reported as before; the bound is not claimed for that time.

**3. V-16.** "WAL gaps ≤ 60 s" becomes: "the age of the oldest commit in a segment, when that segment is completely archived, is ≤ 60 s, measured in real time under steady commits: over at least three intervals in normal running, and over the first interval after a restart of the database under `upmsd`". Its stimulus reads `archive_timeout = 50 s`. The mutants of V-16 stay; add: "a timeout of 60 s; no checkpoint after the start; every second segment dropped". C-14.3-6 follows.

The case over 8 simulated days stays for the daily bases, the snapshots and the rotation.

## Choices, all proposed by the author

| Choice | Value | Why |
| --- | --- | --- |
| The timer | 50 s | The bound of 60 s stays. The spare 10 s cover the wake-up and the copy; the largest excess measured was 0.72 s, on a test cluster. |
| What is bounded | The age of the oldest commit, not the time between files | It is what could be lost. With no commits there is no file, and no loss. |
| The other way | Not taken | V-16 could allow "60 s and a little". The product would then promise less than it does today. |

## Effect

- **Product.** One setting and its check in the backup service; one checkpoint request after each start of the database.
- **Cost.** Up to 72 archive files per hour in place of 60, while there are commits. PostgreSQL's files have a fixed size (16 MiB by default), filled or not.
- **An existing instance** with the online replica must take the new setting, or its backup service reports `wal_configuration`. No instance is deployed.
- **Upstream.** Core 6.34 names no timer. Nothing is narrowed.

## What would reopen it

An archive target on which the copy regularly takes more than 10 s, or a measured age above 60 s with the archive command succeeding.
