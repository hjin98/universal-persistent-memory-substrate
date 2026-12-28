# P26 · Finish the serving session · Claude review · 25 December 2026

**NO-PASS.** SSDP 7.2.1. Claude reviewing the code and tests of GPT-6.2 Sol. Measured against D4 0.85 §§5.4, 13.2, 14.2 with Amendments 4 and 8.

The central idea holds: one check at the start of each transaction, and a transaction that has begun may commit. One new fault must be repaired before use (F-RP26-01), and one test of the merged tree is broken by this piece (F-RP26-02). The rest is small. The merge lost nothing.

## Findings

**F-RP26-01 · Repair before use · A worker that stores a large index part cannot answer a deletion.**
Place: `worker.py`, `Guard.admit` and `Guard.write`; `client.py`, `IndexClient._exchange`; the `Custody` client in `worker._run`.
`Guard.write` holds the guard's lock for the whole INSERT. P26 gave the custody connection the same guard, so each of its messages now needs that lock. While the INSERT runs, the worker can neither ask for revocations nor confirm a drop, although it holds no key any more. The user's deletion or correction then answers `barrier_deadline_failed`, and affected releases stay blocked until a retry finds the fence clear.
How I know: a real worker process, held in the INSERT by a table lock that stands for a slow disk, and a real deletion.

| Custody connection | Answer of the deletion | Time |
|---|---|---|
| with the guard (P26) | `barrier_deadline_failed` | 2.08 s |
| without it (as before P26) | success | 0.23 s |

Without any table lock, one INSERT of 8, 32 and 128 MiB took 0.11, 0.87 and 2.79 s here, and a concurrent check waited up to 0.06, 0.82 and 2.72 s. The allowed body is 128 MiB, so the 2 s of Amendment 4 can be missed on this machine without a fault. One run each, on a loaded machine.
Shortest repair: do not hold the lock that admission needs during the statement. While a write is running, admission reads only the sticky `lost` flag, because the write itself finds the loss. Keep the refusal after a loss. Add the case above as a test.

**F-RP26-02 · Repair with the merge · A deadline test no longer injects its fault, and fails.**
Place: `tests/test_worker_leases_db.py`, `test_ENC_1_i_nothing_that_the_wait_needs_extends_the_deadline`.
It replaces `psycopg.connect`. With a serving DSN the product now calls `_Session.connect`, so the hanging and the failing connection never happen. The hanging case fails with `None != 'barrier_deadline_failed'`; the failing case then ends in a follow-on error. The same test passes on the merged copy without P26. The product is not shown to be wrong, but nothing now proves the deadline for these two cases. The later move of the connection in `release._wait` is right; it is what exposed the test.
Shortest repair: let the test replace `release.connect`. I tried this in a copy; all four cases then pass.

**F-RP26-03 · Repair · A steady reader of a large answer is cut off after 5 s.**
Place: `protocol.send_frame`, `Daemon.hand_over`.
The 5 s count for the whole frame and not from the last progress. A reader that took 64 KiB every 80 ms lost a 6 MiB answer after 4.2 MB, at 5.2 s. Answers that fit in the socket's buffer are not affected, and the product's own clients read at once, so a pause of the client (a loaded or stopped machine) is the likely case. The daemon also logs this as `internal_error`.
Shortest repair: start the 5 s anew after each send that took bytes. `select.select` also refuses a descriptor of 1024 or more, which the earlier `poll` did not; use `poll`.

**F-RP26-04 · Repair, small · An ordinary stop answers `fenced` for finished work.**
Place: `Daemon.hand_over`.
Before P26 a session released on purpose was no loss, and a finished answer was still given. Now I stored a note, released the session as `Instance.close` does, and the client got `fenced` while the fence was not set. The note was stored, and the same request identity returned it afterwards. A client that asks again with a new identity can store it twice (reasoned, not run).
Shortest repair: in `hand_over`, withhold only when `fenced` is set.

**F-RP26-05 · Small · One statement can begin after the loss.**
Place: `db/serving.py`, `_admitted`.
On an autocommit session psycopg sends PREPARE first when a statement is run for the sixth time, waits, and then sends the statement. Only PREPARE is checked. In a probe the INSERT began its transaction after the loss and committed. The canonical, lease and outbox writes that I read use an explicit BEGIN and are not affected; I found only reads in this position.
Shortest repair: `prepare_threshold=None` for autocommit sessions, or a sentence in the module that names the limit.

**F-RP26-06 · Not from P26 · A second test of the merged tree fails.**
`test_serving_exclusion_db`, `test_loss_before_begin_excludes_the_lease_and_consumer` expects no lease row. Since P19 a registered attempt starts with `{"count": 0, "held": []}`. The predecessor of this test fails in the same way on the merged copy without P26. Repair: expect that value.

## The five points asked

1. **A way round the check.** Explicit and implicit BEGIN, COPY, server-side cursors and `executemany` all pass through `wait` and are checked, except for F-RP26-05. The `psycopg.connect` calls left in `src` are the guard itself, bootstrap, upgrade, restore and Gate B commands that run in their own process, and the scratch database of an archive check. No wrapped DSN is rebuilt as a plain one, except on purpose for the guard. `pg_dump` opens its own session; the archive checks directly before each start.
   **Deadlock:** none found. The order is always session lock, then admission lock, and nothing under the admission lock opens or uses an admitted session. **Delay:** in `upmsd` the lock covers one short query and one send that does not wait. In the worker it covers a whole INSERT (F-RP26-01).
2. **The late cut.** Reply, settlement and retry agree. The client got `fenced`; the next settlement decided `committed` from the receipt; the same request twice gave the same revision with `replayed: true`; one control record in all. The same correction under a new identity got `revision_conflict`. Nothing was lost or doubled.
3. **Sends.** A partial frame ends without its newline and the connection closes. 4 MiB through the test's small buffer took 0.06 s. A slow healthy client can be cut off (F-RP26-03).
4. **The merge.** I compared the tree with the merged copy before P26 and with P26's own tree. In `committer.py`, `release.py`, `restore.py`, `worker.py` and `review_mutants.py` the difference is exactly P26's change, adapted to the newer lines. All 2,776 mutant anchors are valid. The missing lines of P25 in `capture.py` and `committer.py` were removed by P28 on purpose.
5. The SERIOUS CHALLENGE on PhysicalCutYes was left aside as asked. I raise none.

## The brief's questions

1. F-B15-01, -02 and -08 are repaired at their cause, apart from F-RP26-05. F-B15-03 is repaired, but its repair causes F-RP26-01. F-B15-04 is repaired by reading: each queued entry and each archive step is checked. F-B15-05: the delegation and the operator are now seen; I read the query and did not search for further kinds. F-B15-06 and -07: the text now says stop where no safe cut can be shown. F-B11-05 stays open, and the report says so.
2. Weakened: the 2 s of a barrier (F-RP26-01) and an answer at a stop (F-RP26-04). The changed tests that now allow a late commit follow §5.4 and §14.2; they do not demand too little.
3. The mutants that I ran each failed on their own assertion.
4. It is a small change for what it does. Nothing further to remove.

## Runs

- The whole of `test_serving_exclusion_db` (26 tests): one failure, F-RP26-06.
- The whole of `test_worker_leases_db` and `test_long_text_index_db` (81): F-RP26-02, and the SIGINT case below.
- The modules replica, daemon, committer, release, logged, recovery log, backup, index and restore (394, 41 skipped): green.
- `test_upgrade_one_transaction`, `test_upgrade_serving` and `test_migration_contract` (90, 3 skipped): 39 errors, all in `test_migration_contract`, because its fixture writes directly to the system's temporary folder and my sandbox forbids that. These 39 tests say nothing here, for or against.
- Mutants `p26_rollback_late`, `p26_unchecked_tail`, `p26_late_key`, `p26_unchecked_key`, `p26_delegation`: each failed.
- The witnesses for the findings are in `scratch/test_rp26.py`, a disposable file.

## Not checked

The 39 tests above, among them the release cuts on a live socket and the upgrade's process cuts; tests that need Unix sockets, such as the way back from a damaged mark; `review_mutants.py` beyond the anchors and five mutants; the physical replica with a real standby; restores of large archives; the known findings F-B18-01 to -07, which P29 has; a full suite.

## Closing answers

- **Material findings:** F-RP26-01 and F-RP26-02; the others are smaller. No agents were launched. The runs' own findings are above. One failure was mine: a test that sends SIGINT failed when I ran it as a shell background job, and passed in the foreground.
- **Realized results:** synthetic engineering results only, produced and read by me as listed. No scientific result, no performance qualification. The times are single runs on a shared machine.
- **Variants:** one design. For F-RP26-01 the same case ran with and without the guard on the custody connection; two tests ran also on the merged copy without P26; five single-edit mutants. None was selected by its result.
- **D1 or D2 authority:** not relied on for a judgement, so no search for tensions was made.

## SHA-256

```text
6e53aa145f5df1091fa55fccb4b5e4b14c7916c4c494cc4e10b2d5369cd0b4cd  scratch/P26.diff
fa3ecbc9de86f762581a8ba32fe69c0c93b7218b51c0c11b35f1df466986e363  workplans/active/UPMS_Increment_16c_Boost_P26_Report_2026-12-25.md
53c7b4154ef5f14e7e752fa83224783116b6b47e5224ffd9b14d8e8696acd5b6  src/upms/archive_ops.py
ffee6b65fbd069baafc5b64742ffb96addf0322b91c305fda8477dca453a5f9c  src/upms/archive.py
acfb4477d458122ee3fd2ebb566d6ff20e34a44403fd6500f0053df51deb0e39  src/upms/backup.py
c46e49bcec677fa2304e7f34e8c72c4551498eaabfd0ddd389f8192a63d354c2  src/upms/capture.py
7bdecbd2029f232316d5b845110d7da52ce35b9aabf5c28f5616cb25ad86b900  src/upms/client.py
eaad971c9d8a2b5d580d3305434f275d4ae7be03495c8653d0c83a0346196d57  src/upms/committer.py
95e1c5a962512fcf05c0493f20a08c9b0219dc97c0fc8e44c0c03a13cefc8f7c  src/upms/config.py
08d6404ad3fc45a78eb096167e0cdaadc075fcea6dfa16e83e073b38668c362c  src/upms/credentials.py
1e37091a27fa517155d23877f78f17b0a217b07b89de63bc1cd728ec928df584  src/upms/daemon.py
6f47f6ccc75ba3c86a691bcc222c04a8dcfd3f5afa28af249970f002e732c404  src/upms/db/recorded_schema.json
a16391e60a35fbea83f9e0289a2bb537899eaec7de4feb3979a156d32e04b6e4  src/upms/db/schema_record.py
bc2d1bb39d24a540c404947400a4ca83ca297f97536fd713bf835bc0151b3d35  src/upms/db/serving.py
3b58501de83226d41e6d3fbd81b8cd4523f2c97a34918c5cab8bbab3cd7496e7  src/upms/delivery.py
ac05955211635998936f1cd592aeee4d6725566308c3ff134579799999288d70  src/upms/escalation.py
a5bc4934a4ee9f9a6da6e26046f5d4d19820d0d5ba7192799f48a9227e76e491  src/upms/index_jobs.py
420f2e7237bbf64549df690728d4d41d40b83e6b1a5e7162d94cf73475c345f4  src/upms/keys.py
b048399bcbfa6aebfcf466612d96017adbcc2e6f42ee6493d4a0f2b1c75f9f47  src/upms/lifecycle.py
f370f61b19e7020a08fb687c47412bf04692d82630422914cffea7de4a3bb7f4  src/upms/logged.py
fe130398b78c5ce565c455fb2b277e30cd66d1de585ef803c883e825d434f03f  src/upms/outbox.py
d953243b089a8e20c4f7434a35a9bbdb3a29c34fc8546e9083b61e9b346e8813  src/upms/overview.py
8522286fd02fdb49a52d5bb493fa9dd567010fc031248a3a06fd631bfbc5b89f  src/upms/protocol.py
c63c7c6f55dc1975bafd22e6a71016f1a598cf94649a4e451e058438d923910e  src/upms/purge.py
5d46a3d9c39093dde24c6d95bc64110ddc029ed84d7d4e0f1f30da1206c06768  src/upms/README.md
368b6c9e4c9d0f025878e06c0c03c509f847e80fe5b94ea126d5359ff269afed  src/upms/reads.py
05446a3c7c4192a1f21e15fc2795a67d8a89177ac6d305ebee898f23c7f7207c  src/upms/recovery_log.py
d72ca3cef5f17db2fd7d226c7db5ac764c8d58350d3cf193461526cf946dc0d4  src/upms/release.py
10ede4c63ba5455cfb9c78beca2a4e103da1e55170a9b6f500a89e6f23e37b7f  src/upms/replica_backup.py
4ab3cc7a885bda838e17503537868a1b4c6f071d6cf6e757926cf3fa7ea3e673  src/upms/replica_log.py
973db2664cfd026c9d536d34497bd66cfd581f1d43fa44b9713a5366efc6ff8f  src/upms/replica.py
8ffeecc0deec6efcc62d0de99ec1b564e3c2b44fcfeffffb9fd13ad322570a48  src/upms/restore_command.py
c2cc823d62948ba939c061b3da6d4c70d2c01d8f65e8452bdff6a2fb501657b0  src/upms/restore.py
b0c93fd037ff6aac76ba4b388bc794f1f411297ed3bcc0b8d1b9deeced40c267  src/upms/sessions.py
14ce1410710062325bb2f64161d12c5a4ad515f02789cd4a0d104037eb07b79d  src/upms/upgrade_fallback.py
5fe2985b91efad47629267f4bf83e18adbf422ead2f8e0acad51c4bef50a73fa  src/upms/worker.py
ab46dc03e275a95d51e3a86b77e61f1b89ab89e6950487ee63a1fe18664fb2f5  tests/review_mutants.py
b3e70d7749315ba9892be0a59d04ad7bd30741162c467f45cccd6a5a2c689dad  tests/test_backup.py
ee9dc24040a86a8378d5a3cee960bc3e98efa8a11a0edad288d9c5e1d680ccfd  tests/test_long_text_index_db.py
88977092050b34e0ced847a371b72f48df482b8a0fb1303e547be3d6dbe43cf3  tests/test_migration_contract.py
22b66383a65c0bb4f0f3e061a1c7b546b467833e16b3eeefc972ed160261da7a  tests/test_recovery_log.py
bbe9746324b798db54db3ec31dd2039fc9c1ed698f9e36ceeb153b713fcd9c96  tests/test_replica.py
71021ce371a1d2f3dba8fab704149ed3570e530266f5251004988d5faa9d3b69  tests/test_restore_assembly.py
1a4c5a15d374313e06e711d2c3c60d240ad0aa4b9756bcfece4babea74a550ff  tests/test_serving_exclusion_db.py
bb9c323354b043a0b664d5764380200b8f76192824c25f0fc2d861c5ce17717f  tests/test_upgrade_one_transaction.py
6e25707a58cc2f628a4338be40cea6162e4cdde3616b5a1a5f865b8bbc98db69  tests/test_upgrade_serving.py
```
