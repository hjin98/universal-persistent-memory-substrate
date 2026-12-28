# P33R · Repairs of the status lines · 25 December 2026

SSDP 7.2.1, D4 implementation. Author: Claude (Opus 5.6). It repairs the findings of my own review of P33, so Codex must check both. Base: merged state F61. In force: D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13. No migration and no contract change.

## What changed

| Finding | Cause | Now | Test, all in `test_increment16c8c_db` unless named |
| --- | --- | --- | --- |
| F-RP33-01 | Any retry row made the age `null`, and one `null` blanked the lane | A failed or lost attempt does not touch the age. A key rotation is dated by its own commit. A job without a recorded origin is counted in `jobs_of_unknown_age` and hides no other | `DueSince`: `…a_lost_attempt…`, `…a_key_rotation…`, `…unknown_age…` |
| F-RP33-02 | A span was always dated by its note | A span that a published part holds with its earlier language is dated by the first change that the part has not taken up. A span that no part ever held keeps the date of its text | `…a_language_correction…`, `…a_language_found_later…` |
| F-RP33-03 | Without a poll the job's age was printed as "last asked" | `last_asked_seconds` is `null` if the work is older than this `upmsd` and the lane has not asked since the start. If the work is newer, its due time counts, as §20 says | `…nothing_is_claimed_of_the_time_before_upmsd_started` |
| F-RP33-04 | No report was printed as 0 ends | `count` is `null` until the lane has asked once | The same test; `test_p33_worker_ends_age_without_another_poll` |
| F-RP33-05 | The W-52 witness copied the product's table list | The witness takes the tables from the database's catalogue. A new binary column under another name fails until someone places it. A tombstone of a logical record is now covered | `StatusEvidence` |
| F-RP33-06 | No reader but the owner was tested | Another person's status has none of the five owner lines | `StatusForAnother` |

Code: `IndexJobs.due_by_lane`, new `_due_since` and `_language_changes` (`index_jobs.py`), new `allowed_since` (`embedding.py`), `Processing.due_work` and `status` (`resources.py`). `daemon.py` is unchanged. Nothing was touched in the files of P41 to P44.

**Two older expectations changed.** `test_increment16b` (X6/X25) and `test_p33_worker_ends_age_without_another_poll` read 0 ends from a scheduler that nobody had asked. They now expect `null` there. After a poll the second one still demands 0 and `null`, as W-54 does.

## What the texts do not settle, and is printed as unknown

- A merge, a rebuild for a lost or outdated index part, and embedding before its first part in a scope: `jobs_of_unknown_age`.
- Text written while embedding was not allowed in its scope: the same.
- When a lane last asked before `upmsd` started: `null`.
- The number of ends before the first poll: `null`. W-54 says "`0` and `null`" for no end; "not known" needs the proposed sentence too.

The proposed sentence for D4 §20 is in the review of P33. It would let these cases say "at least". It is not in force and not built.

## Weak points

1. **A lost part found during a purge.** If a purge finds the body of an exact part missing, it drops the part and offers its spans again. They are then dated by their text, which is too old. No record tells them from spans that were never indexed, because dropped build steps look the same. Repairing this needs a stamp, so a migration, or the memory of `upmsd`, so the proposed sentence. Not repaired.
2. **During a retry's pause the job is not listed.** It is not due then (at most 256 s). Afterwards it returns with its full age.
3. **A host without a model that gets one again** is not seen: text written meanwhile is dated by its commit if the scope had a first part of the same version.
4. **A rebuild that was asked for and is also needed for a lost part** is dated by the request alone.
5. **After a restart of the worker's supervisor and of `upmsd` together** the first poll reports no ends, although there may have been some. The status then says 0. P33 named this; it is unchanged.
6. The status costs more while an old note waits after a language change: all waiting spans of that scope and tier are read. With one note of 18,000 such spans, `due_by_lane` took 0.95 to 1.04 s and the whole status 1.9 to 2.0 s, at a load of about 18. Otherwise one more lookup per due job.

## Checks

Sandbox with TCP, niceness 19, two test processes, load 14 to 19.

- **Old code against the new tests:** six of the seven `DueSince` tests failed on the fault they name. The seventh (embedding) stopped with an error, because it calls the new function. The W-52 tests and `StatusForAnother` passed on the old code: there the product was right and only the witness was missing.
- **New code:** the 11 status tests, `LastingWorker` and `CliAndResources` on the final files; the whole of `test_increment16c8c_db` (49, 2 skipped, reduced sizes: T97 with 2,400 events and no burst, T159 with 240); `test_worker_leases_db` (58, with `PGCTLTIMEOUT=150`); `test_increment11e_repair_db` (19); `test_index_rebuild_db` (84); `test_daemon` (35, 4 skipped); `test_increment16c6b_db` (20). All passed.
- After the two long modules `test_increment16c8c_db` and `test_worker_leases_db` had started, I moved one line in `due_work` (see below). It changes no result. The status tests ran again after it.
- **`test_increment16b` and `_db`:** 63 run, four not passed: `HostWiring` (three, a Unix socket is refused here) and `EgressDevelopment.test_profile_egress_counts_…` (the x32 call). The old code fails on the same four here.
- **Mutants:** all 14 `p33r_` mutants fail at an assertion on the fault they name. Of the P33 mutants I ran the five on the changed lines. `p33_age_resets_when_due_head_changes` survived at first, because I had moved the line that its edit hangs on. I put the line back in its order, and it fails again. Anchor check: 3,082 definitions, none invalid.

To run with Unix sockets: `tests.test_increment16b.HostWiring`, `tests.test_increment16b.EgressDevelopment`, and `tests.test_daemon` for its four skipped cases. None of my new tests needs one.

Not checked: a real second person's sign-in (the test sets the person on the connection as `hello` does); a real restart of the `upmsd` process (the test puts in a new scheduler object); a real restore; the full sizes of T97 and T159. The lost attempt in the first test goes through the real scheduling, beginning and closing of a worker's connection, with an identity whose process has exited.

## Required answers

- **Findings:** the weak points above. No agents were launched.
- **Realized results:** synthetic tests, mutants and one timing. Not examined: real owner data, a deployment, qualification.
- **Variants:** one design. One correction after a surviving mutant, some corrections of my own fixtures after first runs, 14 new and 5 older mutants. No selection by result.
- **D1/D2:** no accepted D1 or D2 text was relied on, so no tensions were searched.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `3211b0401ac61ac447bd346add4ba58d3c4722b64d817954a11c0f210763b658` |
| `src/upms/embedding.py` | `fcb02c721af9a0149b6e881b1c75c110ca4fcfdc5d2628922b80c8927ce89746` |
| `src/upms/index_jobs.py` | `5285318f67750f3dfe7f4896836929ce6eb75701fcb58c1eac2a4da7cecae5ef` |
| `src/upms/resources.py` | `6f8c27e092ea14e53f3b5219434944b5b46ff2c66c672b40b32d5ed3ce55fba1` |
| `tests/review_mutants.py` | `d928ad329d8cdf9c14ea268d7f924ff70951d0a529eab7cd1eb77f97dd67d1a9` |
| `tests/test_increment16b.py` | `50150518f232f01b0c0c501c97ad803e884820b59b48b18d74959655e67f1cf4` |
| `tests/test_increment16c8c_db.py` | `44012937a05b219080ac47150373fd10d172f88c5c2a38fa2cd7aeda3bd72804` |
| `tests/test_worker_leases_db.py` | `cfd8012dd2e9152e93221c3a94a5409d10470e05644be14fccda2a6e28d9772f` |
