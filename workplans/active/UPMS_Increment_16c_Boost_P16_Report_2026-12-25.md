# Increment 16c, boost P16 — 25 December 2026

Implementer's record (Claude Opus 5.6), SSDP package 7.2.1 with no `protocol_version` assigned. Measured against D4 0.85 and evidence 1.89 with Amendments 1 to 6. The base is `boost/F14`. There is no migration and no contract change. Outside review and owner acceptance are open.

## What was wrong, and what changed

**1. F-B7-01, the proof of a restore.** Each caller could tell the restore that a surviving log was "in place". The common decision point believed it. A caller that forgot the owner's answer, or had an answer for another log, got a proof.
Now `restore.prove` decides alone. It takes a witness and compares it with the chain that it has verified itself. For a restore the witness is an `OwnerAnswer`: the verified owner, the head that was shown, and the answer. Only an owner, a "yes" and exactly this head prove. Anything else gives "unproven", and the log still supplies its entries. The parameter `surviving_log_in_place` is gone. The physical restore uses the same path. Without a re-authenticated owner nobody is asked.
The private stage of an upgrade has its own witness, `SourceHead`: the position and digest of the source's head.

**2. F-B7-02, the signal of a drop.** The worker set "dropped" in a `finally` block, also when the clean-up itself had failed.
Now the worker follows each lease until the object is gone. It reports the drop only if the frames of a failure were released and no lease is left. If that cannot be shown, for whatever reason, the process ends with code 125 before its next request. `upmsd` then sees the exit.

**3. F-B7-03, one deadline.** The deadline was known only to the running `upmsd` and was checked only when something was still open.
Now the 2 s run from the barrier's commit for workers and senders. The time stands in the rows that the barrier waits for, so a retry and a restart get what is left, not a new deadline. If the last clearance came after the deadline and was only seen later, the first wait fails; a retry then finds the fence clear. The questions to the database are bounded. An acknowledgement needs the process, the epoch and the lease count; the count is in the row and survives a restart. A missing epoch or count is refused.

**4. F-B7-05, the inventory.** It knew one key per attempt, and only since the start of `upmsd`.
Now each lease is written to its attempt's row, with key, version, kind and deadline, before the key leaves `upmsd`. The inventory reads these rows. The worker says every 0.05 s which leases it still holds, and one that it let go leaves the list. The existing JSON column holds all this, so **no schema change is needed**.

**5. F-B7-06, the process tests.** The physical test stopped at its first refusal and never reached the later answers. It is now five tests, one per answer. The deletion test used a deletion that waits an hour; it now deletes one of two units, which runs at once. New cases: a slow database, a late sight of the clearance, a retry, a restart before and after the deadline, stale acknowledgements after a restart, two lanes with several leases, a failed clean-up under memory pressure, and the inventory across a restart.

## What P12 has to pass

Nothing new. `_stage_archive_at_source(..., surviving=, expected_head=, expected_head_digest=)` keeps its signature. The head and digest must come from the source that the journal binds, as now. A path that publishes a replacement instance is a restore: it must pass `surviving_log_answer=OwnerAnswer(...)` to `restore.begin`, or it gets "unproven". The upgrade's commands were not touched.

P11 must keep one rule in `worker._seal`: no lease may leave it, not even in a stored exception. Otherwise the process ends with 125.

## Checks

All final runs used the final source. At most two test processes ran at once, at nice 19, next to other work on the machine (load 12 to 25).

| Run | Result |
| --- | --- |
| `test_worker_leases_db`, `test_release`, `test_index`, `test_index_e2`, `test_increment16c8a`, `test_long_text_index_db` | 134 run, OK, 3 skipped |
| `test_increment16c8e_db`, `16c8d_db`, `16c8f_db`, `16c8b_db`, `test_contained_restore_db` | 147 run, OK, 41 skipped |
| `test_increment16c5_db`, `16c5_round1`, `16c6b_db`, `16c6c_db`, `16c8a_db` | 172 run, 3 errors, 34 skipped. All three errors are the refused Unix socket (`PermissionError` in `socket()`) |
| `test_restore`, `test_credentials` | 56 run, OK |
| `test_deletion`, `test_keys`, `test_committer`, `test_lifecycle`, `test_logged` | 132 run, OK, 2 skipped |
| `test_daemon`, `test_skeleton`, `test_increment16c7`, `16c7_db`, `16c_db`, `test_bulk_delay_db` | 120 run, OK, 6 skipped |
| `test_index_rebuild_db`, `test_gateb_routing` | 153 run, OK |
| `test_restore_assembly.RestoreLogic` | 20 run, one test fails as in F14 (see "Findings outside this piece") |

**Not run by me: every test that needs a Unix socket.** The sandbox refuses them. This includes the five new physical tests and the changed deletion test, so **the repair of F-B7-06 for these two process tests is written but not shown**. To run outside:

- `test_restore_assembly` (whole module; the new ones are `PhysicalCorruptionCut.test_BK3_physical_cut_*`)
- `test_increment16c8f_db` (whole module; above all `WorkerCustodyProcesses.test_S7_the_real_worker_that_cannot_let_go_is_ended_at_a_deletion`)
- `test_increment16c8e_db` (`CopiedLogCommand`, `RenameStopCommand`, `RemoteProtectionConsumers`)
- `test_increment16c6c_db`, `test_increment16c8a_db`, `test_increment16c8b_db`: the skipped classes and the two mirror classes `RoundTwoMirror`, `RetiredNamesMirror`
- `test_worker_leases_db` (whole module; here loopback TCP and the child's own process ID stood in for the socket and its peer credentials)

Faults found in my own tests on the way: a missing import; a stand-in lease that could not be followed; an attempt left open between two cases; and two "different" logs that were byte-identical, so that one check compared a log with itself. All are repaired, and the tests and mutants concerned were run again.

## Mutants

The anchor check gives 2498 definitions and 0 invalid. The 22 new `p16_` mutants, at least one per repair, all fail at an assertion of the named test: 5 for the proof, 3 for the drop, 8 for the deadline and the acknowledgement, 6 for the inventory.

14 older mutants were re-anchored because their lines changed. 12 of them fail as intended. The other two are the survivors named under "Findings outside this piece".

## Measurement

One `index_key` request, 400 per run, two runs each, old and new code in turn, on a loaded machine:

| | Wall time, median | Python processor time |
| --- | --- | --- |
| F14, nothing let go | 4.6 and 4.9 ms | 1.0 ms |
| P16, nothing let go (400 leases in the row) | 18.1 and 17.7 ms | 2.0 and 2.1 ms |
| F14, second series | 5.7 and 4.6 ms | 1.3 and 0.9 ms |
| P16, second series, let go after every fifth | 17.8 and 16.2 ms | 1.9 and 1.8 ms |

**A lease now costs about 12 ms more, three to four times as much as before.** About 11 ms of that is the disk flush: with `synchronous_commit = off` for this one write the median was 5.1 and 5.3 ms. For 1000 leases this is about 12 s more. The commit lock is held meanwhile. I kept the flush, because a database crash could otherwise lose the newest leases, and the inventory would miss a live copy. **This is a choice for the reviewer and the owner.** The effect on a whole index build was not measured.

## Weak points

- `OwnerAnswer.owner` is a name that the caller must have verified. Python code that calls the library directly can still make one up. The commands take it only from the credential check.
- The worker's word that it let a lease go is trusted for the inventory, from the bound process only. The barrier does not rely on it.
- "No lease is left" is shown for lease objects. A copy of the key inside a library during one call is not seen, and plaintext is covered through the frames that held the lease, not object by object.
- After a restart the let-go knowledge is missing until the worker's next poll. The inventory then lists a copy too many, never one too few.
- Two lanes of one process that hold the same key are one holder in the list.
- A clearance that was seen late is known only to the running `upmsd`. After a restart in between, a retry succeeds once the fence is clear.
- A stalled database can add up to 1 s for the last look and 2 s for the connection. The commit on the committer's own connection has no such bound.
- Writing the lease takes no commit position. It changes a control row, no canonical content.
- A proactive suppression has no barrier epoch. Its wait is as before.

## Findings outside this piece

- `test_restore_assembly.RestoreLogic.test_restored_replica_distinguishes_the_log_endpoint_from_the_standby` fails in F14 too: its stand-in instance has no `committer`, which `daemon.handle` now needs. Left alone.
- Two older mutants, `c9_exception_keeps_worker_leases` and `c16cm2_w6_exception_keeps_worker_leases`, survive their tests, in F14 too. The same fault is still caught by `p2_failure_keeps_its_frames`. The two tests no longer reach the line; this belongs to P11 (`_seal`).
- No finding disagreed with the ratified text. No SERIOUS CHALLENGE.

## The four questions

1. **Material findings.** The four product findings F-B7-01, -02, -03 and -05 were real and are repaired. The new finding is the cost of the durable lease, about 12 ms each. Two older mutants survive and one older test fails, both also in F14. I launched no agents.
2. **Realized results and null envelope.** I produced and read the development test, mutant and timing results above. Not examined: every path over real Unix sockets, a whole index build's duration, real key custody, a crash of PostgreSQL between two leases, a restore of real data. "Material" means here: it can change a proof, a clearance, an inventory entry or a mutant's verdict.
3. **Variants.** One product line. After its first test results only tests and stand-ins were changed; one product change (the process also ends if the clean-up check itself fails) came from rereading. One timing variant without the disk flush was measured and not adopted. 22 new and 14 re-anchored single-fault mutants. No selection by a result.
4. **Tensions with D1 or D2 authority.** This piece makes no judgment that rests on D1 or D2. I did not search for recorded tensions, and I met none in the texts that I read.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `c43ed1fbd8dd47ce647cb6ae8abc9b5c7b93d7f20a425ee4d394f98809dc36ba` |
| `src/upms/committer.py` | `bd2accfd2ad153ffb06df6f004f916efefb64bf67193519ed571b69ef507a492` |
| `src/upms/daemon.py` | `de8d8fdbfc37311e4436c5f5eaad153aa9d1f6da991fba1cf061c984a242fb86` |
| `src/upms/index_jobs.py` | `6ebdfef901cb9aee70949cd9c794f2be3523b9f4653412ad56bd31cdd22eeb49` |
| `src/upms/keys.py` | `e5e86f9eefc8a660403aea8a207f028177e0045bf5cadfb8d340ef592ea918a4` |
| `src/upms/physical_restore.py` | `8c2ea4c6384fb7c04721559b7bdf70eb27829be79d54c596434b27323b41c436` |
| `src/upms/process.py` | `f5a444f5bc20e6c1da1e412f479653d129e9aff3c1d176ccae96d3a679cfaa23` |
| `src/upms/release.py` | `9eebca728ded1a80a31639c65f084882076adb723693fb9e967b072045d067b7` |
| `src/upms/restore.py` | `a05bb489472aad44f4037969736bd669515afc8621fc69b08bc51a4f535a43ee` |
| `src/upms/restore_command.py` | `0a9c7cdf8ee5ea669963d1314291129f384aeef8544a24b7d6d2d5f1a6ea5538` |
| `src/upms/worker.py` | `902ad3271f6c9b68622d4e0ab305e84489111aa982e422650d21ea5a1b8cb9fe` |
| `tests/README.md` | `28672d03b8bd995068b93316add284aa1eb977d0dfbbc064edef53c4a8f9f86b` |
| `tests/review_mutants.py` | `32eea86f0795ed781b326f0d326ba3dc80148a1950b9383c8af7735bb326a850` |
| `tests/test_contained_restore_db.py` | `77f431df0955d1768b6dafcebf1939836addaf45858eafddae4c16de290364cd` |
| `tests/test_credentials.py` | `52f1d0b4093085b2e9bfbc5ebf65e3fe798869f35ce4204f09a949e2b156f275` |
| `tests/test_increment16c5_db.py` | `66d22a09f1ac459059e1e26b7f4be097e186e43cb2f66f0a5f59420a58366c17` |
| `tests/test_increment16c6c_db.py` | `69ed4681da412d173272fe53f89abb332f03fb08cbbe66498dde221fab59b375` |
| `tests/test_increment16c8a.py` | `b04032c5b91cea037f0d932aba369a6cdacc6fe9634c5a32ba5ce12d0d22048c` |
| `tests/test_increment16c8e_db.py` | `46cc9f7830da848c902f5432a4fc851e0d78730f924881f4214fad9d8495125b` |
| `tests/test_increment16c8f_db.py` | `1b01bbf55d21dfe43c9f20f28cb498967cf94aa293a0986d9788a5cd250378d8` |
| `tests/test_index.py` | `79c1a4a93c1f48470f6732589fc221f13a7ed34fd2e7abf86823c2b80920ea58` |
| `tests/test_long_text_index_db.py` | `9359ba19a13ec9c1b4c400318922034b237bd48f4e8bf221fdff17b17695cdd7` |
| `tests/test_restore.py` | `0019756926d59db0e7790b741753c0635fc1e732b6c52c412d33732e8069ddf7` |
| `tests/test_restore_assembly.py` | `23b1a2a9e8d9381839605ac8b9a4930804ecde4724db91bde701a7a90a5045b1` |
| `tests/test_worker_leases_db.py` | `9deee449c42e149b89e2951d480af47bcd43f4aef925f5c10de9295411459347` |

Not touched: `search.py`, `overview.py`, `deletion.py`, `capture.py`, the upgrade's commands, and every migration.
