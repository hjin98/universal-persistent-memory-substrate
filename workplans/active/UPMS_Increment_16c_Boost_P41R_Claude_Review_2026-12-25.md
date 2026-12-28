# P41R Claude review · 25 December 2026

**PASS.** SSDP 7.2.1, D4 implementation review. Claude (Opus 5.6) reviewed code and tests that Codex (GPT-6.2 Sol) wrote. All six findings of the P41 review are repaired at their cause. No must. One should: repair F-RP41R-01 before a large store relies on this code.

Method: the product diff in full, the changed tests, the D4 and evidence passages, my probe (`scratch/probe_p41r.py`) on the merged tree and on the tree before P41R (F65) as the control. The probe's remote is an in-memory stand-in.

## Findings

**F-RP41R-01 · should · With a replaced scope key, a failed backup holds the commit lock while it tries every key wrap.** `committer.py`, `_check_archive_receipt_key`.
- *What goes wrong.* The check stops at the first wrap that opens. If the scope key is wrong, none opens, so it reads and tries all of them inside the canonical transaction, once for the `staged` and once for the `failed` receipt of each target. Captures wait. While a deletion waits for its archive, a failing target is retried every minute (`trigger_status`).
- *The text.* D4 §14.5: archiving "never blocks a commit".
- *Evidence.* Run: 20,000 wraps that do not open took 0.62 s in one check. Extrapolated, not run: 100,000 wraps take about 3 s, so about 6 s per target and attempt. By reading: the check runs under the commit lock.
- *Why not a must.* It needs a key fault that already stops all backups. Captures are delayed, not lost, and the attempt is still recorded.
- *Shortest repair.* Add `LIMIT 64` to the query. If none of these opens, the existing clear, content-free receipt is used, as it is today when none opens at all. Add a test that counts the unwraps.

**F-RP41R-02 · small · The damaged key's name does not reach the owner on a scheduled run.** `archive.py` puts kind and identity in the error. The scheduler logs only the error's class (`archive_retry`, `daemon.py`), and the inventory keeps only `incomplete`. So the name is available only when the owner starts `backup run` by hand. By reading. *Repair:* say so in README I-24 or the report, or log the content-free fields `part`, `kind` and `key_id`.

**F-RP41R-03 · small · After a refusal at the disk reserve, the staging row outlives its directory.** The large files go, which was the must. The row stays until a run is admitted. Until then the deletion status can list a staging copy that is gone, and destruction of a scope-key version can be deferred (`keys.py`, `deletion.py`, by reading). *Evidence:* three refused runs, directory gone, one row left, log head unmoved; the next admitted run removed the row. This errs on the safe side, as README I-68 describes. No code change needed.

**F-RP41R-04 · small · Copies without a witness are streamed again although the provider offers SHA-256.** `_verified_copies` does not keep what a successful signature check has just proved. *Evidence:* `dated` keep 4, digest provider, witnesses removed: 3, 2, 1, 0, 0 streams in successive runs. The cost ends by itself after `keep_latest` − 1 runs. No repair needed.

**F-RP41R-05 · small · No test corrupts the final name on a provider without a digest.** A truncated or altered final file, a doubled listing and a crash after the move are not covered for that provider. My probe passed all four. *Repair:* add the altered final file to `HashlessProvider`.

## Answers

**1. Repaired at the cause?** Yes, each.

| Case (movable remote without SHA-256) | Merged tree | Control F65 |
| --- | --- | --- |
| First and second backup, `single` | `current`, `current`; one file | both `failed` |
| Final file truncated | `failed`; earlier copy kept, bad file removed | no copy existed |
| Final file with one changed byte | the same | no copy existed |
| Provider lists the final name twice | the same | no copy existed |
| Crash between move and record | earlier copy kept; next run `current`, leftovers removed | next run `failed` |
| `dated` keep 4 | 1, 2, 3, 4, 4 files | not run |

| Case (staging) | Merged tree | Control F65 |
| --- | --- | --- |
| Leftover, no space, three runs | leftover removed at the first | leftover stays |
| Leftover that cannot be removed | refused, attempt recorded, row kept; works once readable | the same |

- *Large leftovers:* the probe checks the order with a small leftover and an allocation below its reserve, not with real gigabytes.
- *Another tenant's run:* the sweep removes every directory with an archive's name under the staging root, whichever tenant it belongs to. That is unchanged. The root lies in the instance's own data directory, and an instance has one configured tenant (by reading).
- *Two writers:* the clearing runs under the tenant's `flock`, as before (by reading; no two-process run).
- *-04 to -06:* repaired, with F-RP41R-01 and -02 as remainders. The clear receipt remains the open SERIOUS CHALLENGE F-B33-01, and the report now says so.

**2. Can a wrong copy return as `current`?** I found no way. The signature covers the archive identity and the digest of the ciphertext, and the writer compares that identity with the inventory row. The identity is random for each build, so an older cut, another tenant's archive or another archive under the same name fails. The same archive on two targets has the same bytes. The transfer worker gets no verification key; the writer checks the signature itself. A new recovery kit reuses the signing key, so older copies keep verifying. `dated` deletes only after every survivor has been verified in that run.

*Cost.* A backup run is bounded by `keep_latest`: at most N streams in recovery, N − 1 in retention and two for the new copy. Measured for N = 4: 5 in the normal case, 9 while a damaged survivor holds up pruning. Files grew from 4 to 7 meanwhile and then returned to 4. While the count is above N the target is also due again every minute, so these runs follow each other closely (by reading; unchanged). An inventory rescan streams every listed `unreachable` copy, damaged ones each time (2 of 2 in repeated rescans). Its bound is their number, with up to one hour per stream under the archive lock. It does not block commits.

**3. The scope-key check.** It can hold the lock for long only when no wrap opens (F-RP41R-01). I found no path that loses the attempt: an unavailable key service, a missing key, a key of wrong length and wraps that all fail each lead to the clear receipt (by reading). With one healthy wrap early in the scan it took 14 ms with 20,000 bad rows present. The bounded query is the cheaper way. One limit remains: after a key was replaced, one later capture sealed under the wrong key makes the check pass. That adds no new harm, because that capture's own wrap already stops backups.

**4. Weaker anywhere?** No loss found.
- Deletion: not weaker; F-RP41R-03 only defers.
- Logs: new fields hold no content.
- Restore truth: the test restore uses the same cut check, now inside a transaction for its cursor.
- Reserve refusal: no log entry in three refusals. The inventory writes only through the log.
- Identity of an interrupted attempt: kept.
- Local copies: the signature proves the same bytes as the former witness.

**5. Tests and size.** The tests I read fail for the named reason. The wrong-identity cases use a genuinely signed other archive, as they should. The changed stream count now matches §14.5. The piece is close to the smallest; I name nothing to remove.

## Runs and limits

- Valid probe cases: six on the merged tree, four on the control (faults, lost witnesses, refusal, locked leftover). My first run of the cost, witness and receipt cases was void through errors in my fixture; I corrected and reran them, the cost case on the merged tree only.
- Timings are single measurements at host load 13.
- Not checked: a real provider; real multi-gigabyte leftovers; two competing processes; 100,000 wraps; the memory of the cut check; the 600-capture BK-2 case; Unix-socket runs. I did not repeat the merger's modules and mutants.
- Variants: two source states, the merged tree and F65 as control. No product variant was selected.
- No judgement here rests on D1, D2 or Amendments 11 and 14 to 21.

## SHA-256

| File | SHA-256 |
| --- | --- |
| `scratch/P41R.diff` | `7c8c98f33c90a9c69a5e7244a2976e412d6e838cab2513c741dd03107913850c` |
| `scratch/probe_p41r.py` | `f85cb378c806acfb35276f8eb1f9fa98274d74399da9694ca367ac037404d911` |
| P41R report | `7b630f40531a267dabc4a3127f57f834bc83be322b84e09a289262ee5e756e2d` |
| `src/upms/README.md` | `fc425026ba37d14c5124ecb444e86a2f285738b572747462ed1a702e22c00a55` |
| `src/upms/archive.py` | `3b3496b44f35463ae3194666687eea0bd798e57aa9b8a1103ba752108d58cea7` |
| `src/upms/backup.py` | `97254eb44fa27e6392d94be965a57945064a5d8cedf870ca25d9e4afc4d61a0c` |
| `src/upms/backup_worker.py` | `224bc4f1452c379a522eb016bb97feb9c386442576f14cdd4f54b4613bcdc491` |
| `src/upms/committer.py` | `2b14b27a01e06337ecff8d8601b00b12ab56a767e0bf7c4bb75ab3eac8a134f0` |
| `tests/review_mutants.py` | `1d083928fcb3ee7617bbeba1dd96860fc49b13d84fb44cae921df7b89e142717` |
| `tests/test_archive_ops.py` | `69ca2b23e8abd27b42f7ff4f3b195553534afa9a3de0e5dd0da4a63b818e69dc` |
| `tests/test_backup.py` | `07aa842af38fb8288c4166f0d035b4a7a6d5b281efdfea2e45b2244b52595753` |
