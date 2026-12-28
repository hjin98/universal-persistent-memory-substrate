# P26 · Finish the serving session · 25 December 2026

SSDP 7.2.1, D4 implementation candidate for Claude review. D4 0.85 and evidence 1.89 with amendments 1–6 and 8 govern. No migration or acceptance decision. Input bindings below use repository-relative names.

## Findings and cuts

- F-B15-01/08. A last check at COMMIT both missed the late cut and demanded rollback too early. The serving DSN carries one admission context. The session checks the first driver submission from idle, including implicit BEGIN, reused connections and autocommit. A correction cut after its row was written but before transaction exit commits in the witness. Its wire answer is **fenced**. Section 14.2 step 4 withholds acknowledgment until the decision is durable. On recovery the committed receipt decides the pending position once. An off-site timeout has its own pending reply. A universal rollback rule would exceed §5.4. The release test names the cut inside the transaction and observes the right and the wire separately.
- F-B15-02/03. Readiness admitted a blocking tail. Each nonblocking send now shares the loss mutex, with a deadline and disconnect on partial output. The worker client checks admission, sends under the guard and discards late replies. Tests cut a synthetic key request during encoding, a blocked notice after the scope lock, a reply before return and a large answer after one byte. Worker custody drops and exit are outside this piece.
- F-B15-04. Each queued log entry and each transport send checks admission. The archive checks the pin before subsequent work and closes its session on failure. Already submitted writes, syncs, dumps and bytes can finish. Expiry covers the abandoned pin. Detection orders new work. The daemon cannot cancel a kernel write or a dump already in flight.
- F-B15-05. The inventory now records privilege and delegation, identifies unhandled namespace dependencies outside serving, and follows membership from four roles. The PostgreSQL 16 fixture changed one recorded right. Independent rollback per probe covers the grant option, operator and unrelated prefixed role.
- F-B15-06/07. The command restored beside the original, acknowledged an unproven interval and restarted. A contradictory stored decision resisted set-aside and remained contained. Stop and preserve the original if the latest safe cut or loss is uncertain or outcomes conflict. The second check binds signed identity and ciphertext digest at verification with one build per ID and a stable kit. F-B11-05 remains with the owner.

## Scope and evidence

The shared-file edits are daemon.py (session and sends), committer.py (transaction boundary), worker.py (guard and client), release.py (guarded database opens and redundant check), restore.py, lifecycle.py and purge.py (session routing). Other session factories use the same connector. The stopped-instance restore guard acquires its session before database reauthentication. The boundary relies on synchronous psycopg 3.3 submitting on the first generator advance under its connection lock. Recheck it on driver changes. The tests exercise selected interleavings, not all schedules.

I produced, ran and reviewed synthetic engineering results. Realized scientific results produced, run or reviewed: zero. Null envelope for scientific comparisons, retrieval quality, model selection, deployment, operational recovery, qualification and acceptance. The supplied merged tree is the parent of a single, iterated repair. The separate variants are the single-edit falsification probes listed below. No agents or independent review. Material tool findings include an intermediate import indentation error on fresh launch and an idle cleanup check that raised fenced. The broader runs also exposed catalogue double counting, a replica wire fixture that lacked the new send interface, and stopped restore attempting database reauthentication before session admission. These were corrected. Earlier failed runs and setup errors do not count as mutant kills.

I searched local owner records, the W22 acceptance map, reviews and semantic history for D1 F-46.2 withheld counts, F-46.3 waiting coverage and F-D122-01 predecessor wording, and D2 SC-D205-R3-01 study accounting and F-D207-R3-01. The study answer and remaining editorial debt stand. No new D1 or D2 tension found. Unavailable here were full predecessor history, external issues and private owner deliberations.

## Verification

At most two low-priority runners used the isolated fixture environment and Unix sockets. The model environment was one directory higher than the supplied relative path. Paths in the child environment used a short process-relative alias for the socket limit. Counts overlap.

- Serving, recovery log, archive, database, worker and schema focus ran 66 green. Daemon, outbox, worker leases, recovery and process cuts ran 98 with one opt-in skip. The 52-test batch passed the serving and kit cases. Its five real-socket and six schema cases passed together after correcting the release cut and a catalogue double count. The point called release.before_commit is after the hold and before release BEGIN. The late correction tests the separate in-transaction cut.
- The 383-test run of committer, logged, outbox, overview, release, archive operations, backup, replica and restore had four errors in ReplicaLogLogic. Its in-memory peer expected sendall. It now models the nonblocking socket interface. The entire class passed on rerun with a new socket cut.
- The 86-test migration contract, upgrade transaction and upgrade matrix run exposed the release cut and duplicate namespace dependencies. The LiveSocket and RecordedSchema rerun passed 11. The complete upgrade transaction module and replica log class reran 38 green. The matrix skipped the opt-in schema-40 case for lack of a predecessor export.
- The later run of source upgrade, upgrade serving and opt-in two-file worker passed 30. The ordinary worker suite skipped that same two-file case by default. Two stopped-instance restore cases then passed with the session acquired before reauthentication.
- The coordination, deletion, upgrade-image and Gate B batch ran 169. Paths returned by the kernel differed from the short alias in the Gate B fixture, accounting for nine failing assertions and 22 errors. The complete Gate B module passed 55 when rerun with the normal workspace path.
- The index, long-text index, capture, credentials, keys, lifecycle, sessions, restore assembly, contained restore, language worker and log-custody batch ran 250. Two stopped-restore failures passed on rerun as above. The deliberate leak fixture is skipped at the outer level and exercised by its scanner test. PhysicalCutYes failed here and independently. See the open D4 issue below. No Unix-socket case was blocked.
- The anchor-only check validated 2,730 definitions. All 15 distinct single-edit p26_ variants in the final block failed a named assertion in isolated copies. The 15 variants descend from the same repair. No competing scientific or architectural variants were evaluated. The transaction mutant admitted an extra BEGIN, the rollback mutant lost the receipt and the unchecked tail completed a frame. Worker key, notice and reply, copy queue and socket, pin, delegation, object, role, stopped restore and contradiction cuts all distinguished their variants. Mutants used the anchor list as data. The review driver ran only in anchor mode.

## Open D4 issue

**SERIOUS CHALLENGE for restore ownership.** PhysicalCutYes expects a canonical restore record after accepting surviving-log proof with replica mode enabled. Both runs observed an empty record table after restart. The diagnostic read the state as replaying, the proof as proven and the replica endpoint as absent. Section 14.4 proof selection succeeded. The §14.2 off-site obligation still holds during replay. Resolve the fixture and recovery precondition with the D4 owner. No change to the physical restore policy or this test. This is separate from U4's missing replacement references, which remain F-B11-05.

## SHA-256 · inputs and touched paths

```text
949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03  workplans/active/UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md
60d3c2590a673c6c8b0b2a0f10a42e326a50d6ee7330d1c17d11c8d02ffe9677  workplans/active/UPMS_Increment_16c_Boost_P21_Sol_Review_2026-12-25.md
c59177c5be8fa5e0fdb45b3ae509c7e33501eccf2997ec43eaf0e41667608784  workplans/active/UPMS_Owner_Ratification_D4_0_85_Amendment_8_2026-12-25.md
b871856c57c1bc8f7b985b2ebf64eafbc06b9fb53a8b339bc11df5363a62d8f4  workplans/active/UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md

289868af1e56f3f22c6a4bc20ab7fa9be4534acaa0ee10edda63420228a12b59  src/upms/README.md
ffee6b65fbd069baafc5b64742ffb96addf0322b91c305fda8477dca453a5f9c  src/upms/archive.py
53c7b4154ef5f14e7e752fa83224783116b6b47e5224ffd9b14d8e8696acd5b6  src/upms/archive_ops.py
acfb4477d458122ee3fd2ebb566d6ff20e34a44403fd6500f0053df51deb0e39  src/upms/backup.py
c46e49bcec677fa2304e7f34e8c72c4551498eaabfd0ddd389f8192a63d354c2  src/upms/capture.py
235d4600bd4b4c0999e9ec9b5b4792c3f991981ed0b68a385ea4210fd713ac0b  src/upms/client.py
a4f684814127ea424585c59282c345959f44a76c2c606b4eb031140d996313c0  src/upms/committer.py
95e1c5a962512fcf05c0493f20a08c9b0219dc97c0fc8e44c0c03a13cefc8f7c  src/upms/config.py
08d6404ad3fc45a78eb096167e0cdaadc075fcea6dfa16e83e073b38668c362c  src/upms/credentials.py
01f5885912d77286d0f9c54bda31bc1c360653bfb3fbb11e36a1159686e6c843  src/upms/daemon.py
6f47f6ccc75ba3c86a691bcc222c04a8dcfd3f5afa28af249970f002e732c404  src/upms/db/recorded_schema.json
a16391e60a35fbea83f9e0289a2bb537899eaec7de4feb3979a156d32e04b6e4  src/upms/db/schema_record.py
bc2d1bb39d24a540c404947400a4ca83ca297f97536fd713bf835bc0151b3d35  src/upms/db/serving.py
3b58501de83226d41e6d3fbd81b8cd4523f2c97a34918c5cab8bbab3cd7496e7  src/upms/delivery.py
ac05955211635998936f1cd592aeee4d6725566308c3ff134579799999288d70  src/upms/escalation.py
a2f80a9d1125858eac982248d2b562383220ca9075e24796a0c7b1ea169ff6d4  src/upms/index_jobs.py
420f2e7237bbf64549df690728d4d41d40b83e6b1a5e7162d94cf73475c345f4  src/upms/keys.py
b048399bcbfa6aebfcf466612d96017adbcc2e6f42ee6493d4a0f2b1c75f9f47  src/upms/lifecycle.py
a40ae62e9392c71b9440782d5bd6426e42f7016660310a3f51c0d2f465452c42  src/upms/logged.py
fe130398b78c5ce565c455fb2b277e30cd66d1de585ef803c883e825d434f03f  src/upms/outbox.py
f11f9c0588010978412591ae883b72755215381e5ea8a0e272d3ee362af4d97b  src/upms/overview.py
8522286fd02fdb49a52d5bb493fa9dd567010fc031248a3a06fd631bfbc5b89f  src/upms/protocol.py
c63c7c6f55dc1975bafd22e6a71016f1a598cf94649a4e451e058438d923910e  src/upms/purge.py
efad7c1c56dc7b63ba11d00b0a184bee4d06c97aac9278213bdc722924f1b9f3  src/upms/reads.py
05446a3c7c4192a1f21e15fc2795a67d8a89177ac6d305ebee898f23c7f7207c  src/upms/recovery_log.py
52f1b39b217600ba45051c33df4b5cb0b8be92f955a3490155d6fda3419e00e0  src/upms/release.py
973db2664cfd026c9d536d34497bd66cfd581f1d43fa44b9713a5366efc6ff8f  src/upms/replica.py
10ede4c63ba5455cfb9c78beca2a4e103da1e55170a9b6f500a89e6f23e37b7f  src/upms/replica_backup.py
4ab3cc7a885bda838e17503537868a1b4c6f071d6cf6e757926cf3fa7ea3e673  src/upms/replica_log.py
39cf5505a1bcb0bc2f64fe2eb6f2e36f6aee84b0c505fecc312c624928034afe  src/upms/restore.py
cb1ba8d713cf01b14092f5ddf21218df2dacf4f25e32142996415f5537590fbd  src/upms/restore_command.py
b0c93fd037ff6aac76ba4b388bc794f1f411297ed3bcc0b8d1b9deeced40c267  src/upms/sessions.py
14ce1410710062325bb2f64161d12c5a4ad515f02789cd4a0d104037eb07b79d  src/upms/upgrade_fallback.py
66899e3758043e7b595e9b28bd79d5cfc0415709d0dca51c18bd4d7ddcde5582  src/upms/worker.py
2124afbb28f2bed6a55415fb0009dad8248da0f5192d0eade89a5563ead349e7  tests/review_mutants.py
b3e70d7749315ba9892be0a59d04ad7bd30741162c467f45cccd6a5a2c689dad  tests/test_backup.py
82c630232684a5606ae0eca1b08d9c5f5cdc77daec19e7bcddfa9694e455f0e1  tests/test_long_text_index_db.py
88977092050b34e0ced847a371b72f48df482b8a0fb1303e547be3d6dbe43cf3  tests/test_migration_contract.py
22b66383a65c0bb4f0f3e061a1c7b546b467833e16b3eeefc972ed160261da7a  tests/test_recovery_log.py
bbe9746324b798db54db3ec31dd2039fc9c1ed698f9e36ceeb153b713fcd9c96  tests/test_replica.py
256a4796c5597a913500e50aa7732d27e00ba243be3f62e2d65e7b2b1ab90ec1  tests/test_restore_assembly.py
1a4c5a15d374313e06e711d2c3c60d240ad0aa4b9756bcfece4babea74a550ff  tests/test_serving_exclusion_db.py
bb9c323354b043a0b664d5764380200b8f76192824c25f0fc2d861c5ce17717f  tests/test_upgrade_one_transaction.py
f495628974a85b3ab7a223c95c77b8fe240ae497d147a7ee484bfca3aeb2194e  tests/test_upgrade_serving.py
```
