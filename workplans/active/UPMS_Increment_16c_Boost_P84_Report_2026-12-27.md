# P84: two repairs after the conformity check CE

Author: Claude Opus 5.6, 27 December 2026. Base: export of commit d0a90b4. In force: D4 0.86 and evidence 1.90 (D-242), core 6.34 as amended. No contract change, no schema step. This text and the code are not independently reviewed.

## Result

| Point | Result |
| --- | --- |
| F-CE-01 | Right, and repaired. A label that meets an outage of the key store is now recorded as failed and waits 30 s, then twice as long each time, at most 1 h |
| F-CE-02 | Right, and repaired. A rotation of the index key now switches with a proven hole, as an ordinary rebuild does. The lead's reading holds, but §9.5 should say it (below) |
| Other loops | No other loop adds rows at each step while the whole key store is away. Two make commits without new rows: the purge in such an outage, and the begin of an index job at the disk reserve |

## F-CE-01: labels in an outage of the key store

**What was wrong.** `label_index.run_once` commits a manifest and an `uncertain` attempt, and then opens the label. `kms` and `key_deadline` were not in its list of failures that wait, so the error left the function, nothing was recorded, and the loop began a new attempt 0.5 s later. The same happened when the outage came after the inference, while the vector was sealed.

**What changed.** Both reasons are now in `TRANSIENT_REASONS`, and the publication of the vector stands under the same handling as the opening of the label. The attempt is recorded `failed` with its reason, and `serving.a_label.retry_after` holds the next try. This is the job's existing way for a failed inference.

**What it means for the user.** A label without a vector is reported as before: the key offer says `label_embedding` / `stored_vector_unavailable`. The test checks this during the wait, and that it goes away afterwards.

**Weak point.** The wait is not cut short when the key store comes back. After an outage of length t, a label waits at most about t + 30 s more, and never more than 1 h. An outage of 10 minutes can so delay a label by about 8 more minutes. Asking the key store before the attempt begins would remove both the rows and the wait. I did not build it, because the brief asks for the existing way.

**A changed test.** `test_p55c_the_vector_of_a_label_keeps_the_time_of_the_label` expected that a late vector raises `key_deadline` and leaves no row. It now expects no vector and the recorded failure `key_deadline`. That a late vector is never published is still checked.

## Loops of the daemon and the worker

"Measured" means ten calls of the step on a small fixture, old and new code. Per hour is calculated from the loop's pause. "Nothing" means no row and no commit.

| Loop (pause) | Key store away | Disk reserve reached | Worker away |
| --- | --- | --- | --- |
| Labels (0.5 s) | Old, measured: 1 manifest, 1 processing row, 1 record, 1 position per step, so up to 7,200 of each per hour. New: about 7 attempts per label in the first hour, then 1 per hour; each has 1 manifest, 2 processing rows, 2 records, 2 positions | Nothing (measured) | Not concerned |
| Deferred language (0.5 s) | By reading: one failed attempt per note, then 30 s doubling to 1 h | By reading: nothing, the check stands before the commit | Not concerned |
| Replacement openings (0.5 s) | By reading: the reason is written once per change; own pause up to 60 s | Nothing (no such work in the fixture) | Not concerned |
| Worker, exact tiers and A (0.5 s for each lane) | Nothing (measured): each step connects anew, and the daemon refuses the worker as `unauthenticated` | Measured: no row, but one empty commit (a position) per waiting job and step, up to 7,200 positions per hour for each job | Nothing: only a worker begins a job. One that keeps dying is held back by pauses of 1 to 30 s |
| Purge (0.25 s; a failed item again after 1.25 s) | Measured at its own pace, for one deletion that waits for its purge: no new row; each try rewrites the one deletion row (`purge_failed`, `kms`) and makes 2 commits, so up to about 5,800 positions per hour. The purge ends as soon as the key store is back | Not measured; it frees space and does not ask for the reserve | Not concerned |
| Outbox and hubs (0.25 s) | Measured: only its ordinary work, once | Nothing (measured) | Not concerned |
| Index refresh, disk watch (1 s) | Nothing (measured) | Nothing (measured) | Not concerned |

The replica, archive, key-rotation, payload and staging loops run each second or more slowly. I read them but did not measure them.

**Still open, not repaired: empty commits at the disk reserve.** `IndexJobs.begin` commits an otherwise empty transaction when it is refused with `disk_reserve`. No table grows, but the position moves. This is the pattern that the brief asks about, in a milder form. The purge's repeated commits have a purpose, a prompt end of a deletion, and I would leave them.

**A correction of my own.** My first probe closed only the wrapping and unwrapping of keys and left the secrets readable. The worker could then connect, and each waiting exact-tier job wrote a manifest and an attempt at each step. The local key store has no such state: it is away as a whole. A key service that gives secrets but refuses scope keys would show it. I built a check for this and took it out again, because it repairs nothing that the present key store can do.

## F-CE-02: a rotation beside a lost text

**What was wrong.** An ordinary rebuild publishes with a hole if the text failed at least twice while another text could be read. For a rotation, `index_jobs.publish` had an exception: with a hole it stayed `staged`. One lost payload so kept `keys rotate-index` pending for ever, stopped all merges in the scope, and refused the next rotation.

**The reading, tested.** D4 0.86 has no §5.5; I used §§5.2, 9.3, 9.5, 9.6, 10.4 and 15.

- For it: §9.6 says that a new key version "rebuilds E1 and E2 for its scope (§9.5)", so a rotation is a rebuild. §15 says "Keep the existing rebuild coverage rule" and, for a rotation, "check both exact tiers, then switch atomically". §9.3 counts "any gap among older ones" to the delta, which is searched or reported as unevaluated.
- Against it: §9.5 says that the old segments serve "until the new set covers the population", and X27 names "switching to a partial new set" as a planted fault. Read strictly, this also forbids the ordinary rebuild with a hole. That rebuild has a test of its own (`test_R4_rebuild_publishes_local_hole_but_preserves_incumbent_in_outage`).
- **Proposed sentence for §9.5, for the owner:** "A span whose text repeatedly failed to open while other texts of the scope could be read does not hold back the switch, of a rotation either; it stays in the delta and is reported."

**The old key.** The index key protects index parts and registry entries. The text itself lies under its own unit key, which a rotation does not touch. So the lost text needs nothing from the old index key. The test destroys the old key, puts the file back, and finds the text by a search under the new key.

**What changed.** The exception is gone (two lines). All checks for a hole are the existing ones.

**What is only shut for a time.** With every payload shut, six rounds leave the rotation pending and the old set in service. After the outage it ends without a hole. A fault of one single file is taken for a hole after two failures, about 3 s apart. If that file comes back, its text is indexed by the next try, at most about 256 s later; until then it is reported.

**Still open.** By reading, not proven: a coordination registry entry that can never be opened, or a damaged hub line, still stops a rotation for ever (`coordination.rekey_scope`, `hub_storage.rotate`). These are not payloads, and no text says what a rotation may do without them.

## Tests and planted faults

- New: `LabelsInAnOutage` in `test_increment10b_db` (outage before the opening and before the sealing); `RotationWithAHole` in `test_increment16c7_db` (lost text; outage).
- On the old code the label test, the changed p55c test and the lost-text test fail at their assertions. The outage test guards behaviour that was already right. In that run it ended in an error, because the test before it had left its rotation pending.
- Seven planted faults with the prefix `p84_`, all run and all killed at an intended assertion. `--check-anchors`: 4,490 definitions, 0 invalid.
- Existing fault `p55c_label_failure_in_the_old_time`: run again and killed.

Affected modules, run in full on the new code:

| Module | Tests | Result |
| --- | --- | --- |
| `test_increment16c7_db` | 22 | OK |
| `test_increment16c_db` | 24 | OK (skipped=1) |
| `test_increment10b_db` | 61 | OK |
| `test_readers` | 22 | OK |
| `test_worker_leases_db` | 71 | OK |
| `test_search_waiting_db` | 72 | OK (skipped=1) |
| `test_keys` | 27 | OK |
| `test_index_rebuild_db` | 105 | OK |
| `test_hidden_changes` | 55 | OK |
| `test_long_text_index_db` | 41 | OK (skipped=2) |
| `test_index` | 50 | OK (skipped=1) |

Not run: the whole suite, and tests that need Unix sockets. I wrote none that need them.

## Changed files (SHA-256)

| File | SHA-256 |
| --- | --- |
| `src/upms/index_jobs.py` | `c22121a39951a80da0a97dbf6cf425cf52a0e5d14b38819d787df25c15bd0943` |
| `src/upms/label_index.py` | `a9e39ea5c477f2b3a21b92e82c410e434f14f88801a3d20cbd34e615c2fbc082` |
| `src/upms/README.md` | `cfd7064dfb55e0500142ca4e28bf9e900f9bd4ee4f59cb5a7068cec3a79e5f56` |
| `tests/review_mutants.py` | `dc846dd8e92758759d42711fa594d0d5933685e03dc5dbe79d557839cbb2b684` |
| `tests/test_increment10b_db.py` | `8f45d67a4246300a5689f21ca36b8d1eae9f8aab7c781859c89d1cbaf1b17867` |
| `tests/test_increment16c7_db.py` | `7b6d6379f960a144246f1692c19de3ea233b9ac251df56f0a2f90e7b8aae2fb5` |

In the program's README only row I-199 changed: it named the inference as the only failure that waits.

## Required answers

- **Material findings:** the two findings of CE are right. Its remark that the index jobs "do wait longer after each failure" does not describe an outage of the key store: they write nothing then, because the worker cannot connect. Open: the empty commits at the disk reserve, the registry entry or hub line that can stop a rotation, and the missing sentence in §9.5. No agents were used; the probes and tests found nothing else.
- **Realized results, null envelope:** only tests and small probes of the program, no scientific results. Not examined: the pace at real size, a real key service, faults of a real disk, a real worker process in an outage, and the slower loops named above.
- **Variants:** two for the index jobs in an outage, a check before the attempt begins (built, tried, taken out) and no change (kept). Criterion: whether the present key store can reach the state. One form each for the two repairs. No held-out data. Lineage: this piece alone, after the probes of CE.
- **Recorded tensions with D1 and D2:** searched D4 §§5.2, 9.2 to 9.6, 10.4, 15, 16, 20 and 23, evidence X27 and ENC-1, and annex 6.32 on rebuilds and the delta. Found: SC-I11A-02, named in the CE report and not touched here, and the owner's reading of D1 F-46.3 on unprocessed spans (D-209). I assert no new tension with D1 or D2. Not searched: archived workplans, the history folder and native issues.
