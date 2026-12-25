# D4 0.85 · Amendment 8, draft 4: schema upgrades in one transaction

25 December 2026 · SSDP 7.2.1 · D4 and evidence, with a limit on one D3 text · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified.** It needs an outside check of this draft and the owner's ratification. The owner's direction D-218 asks for this text and does not ratify it. It replaces draft 3, which Codex's second review did not pass (`UPMS_D4_0_85_Amendment_8_Sol_Review_2_2026-12-25.md`, SHA-256 `1744f2c95d0484d9f569279fb6b2f1470313fdf1df19057175bdf091793c76f5`).

**Changes:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.4, 14.2, 18, 20 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | rows T16(a), V-54, X10; one note on X23 |
| `UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md` | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` | its scope only; the file is not edited |

Both specifications are in force by D-209, with Amendments 1 to 6. This draft does not touch what those amendments change.

## Why

D4 §5.4 gives the principle for migrations and no rule for an upgrade that an owner runs, so the command refuses every pending migration. The steps after schema 40 are plain SQL, so PostgreSQL's own rollback covers an interruption. A trial on small databases supports this (`UPMS_Increment_16c_One_Transaction_Upgrade_Trial_2026-12-24.md`, no evidence).

## Text

**1. §5.4**, added at the end:

> **Upgrade of an existing instance.** `upms upgrade` applies all pending steps in one PostgreSQL transaction, in place. That transaction is the batch of this section. It leaves the old schema with every row unchanged, or the complete new one. A refusal before the commit is `schema_unsupported` with a reason, and leaves the registry, the schema and every row outside `serving` as this attempt found them.
>
> 1. **Offline.** The owner first stops `upmsd`, every worker and `upms-backup`, and keeps programs of an older build stopped until the command has finished. The command holds the instance's runtime locks from before its first check until its own server is confirmed stopped. It starts the stopped PostgreSQL cluster as its own child, on a private socket that admits only the bootstrap administrator. If the command dies, that server shuts down by itself, and the locks stay held until it has. The command does not wait for a lock: if another process holds the instance or the cluster, the reason is `instance_busy`. It also refuses an instance whose online replica is enabled or resynchronizing or whose cluster names a synchronous standby, and one with any enrolment, custody or attempt of Gate B.
> 2. **Which plans.** The table below admits the registry. Every pending step is declared in this code as plain SQL that needs no work outside the transaction, leaves no effect after a rollback, and changes no existing row or sequence outside `serving`. The declaration names the step's digest and is reviewed with the step. The refusal of any other plan names archive and restore as the way.
> 3. **The fallback is looked at.** The command reads the archive and the log through the programs that hold their keys and credentials (§3.2), started for this alone and serving nothing. Of the verified archives (§14.5) it takes the one with the newest cut. That archive is at its target now, with its recorded identity and a valid outer signature. The local log authenticates from its first entry to its last, with no torn tail. It holds every position that the store names, and no decision in it contradicts the store. Otherwise the command refuses and says what is missing or contradicts. It then shows the archive's time and cut and the number of commits after the cut, and says:
>
>    *"A restore can lose work done after this time: records that the recovery log does not hold, and results, contents or keys of work that it does hold. A scope with an undecided operation can stay closed, and credentials are replaced. This check does not test the recovery key, does not show that the log is complete, and does not prove that a restore succeeds."*
>
>    The owner confirms.
> 4. **Check, then commit.** The command reads the whole store before the first step and again after the last, in the same transaction, with no deferred check left and with no row hidden from it by a policy:
>    - the registry is exactly this code's;
>    - the schema outside `serving`, with its constraints, functions, triggers, policies and rights, equals the one that this code records for a new instance;
>    - in every table outside `serving` but the registry, no row is missing, none is new, and none has changed in the columns that it had before;
>    - every sequence stands where it stood.
>
>    A difference, or a check that cannot be made, ends the transaction and is reported. Nothing is written between these checks and the commit. The commit is durable before success is reported. Content of `serving` that the new schema cannot use is marked invalid in the same transaction and is rebuilt.
> 5. **After an interruption.** Before the transaction the command writes a mark, durable and whole or not at all. It names the instance, the old registry and the new one, each with the digests of its steps. While a mark stands, no `upmsd` and no worker of this or a later code starts. After the commit the command removes the mark, and the removal is durable before it reports success. Every run looks for a mark first, after PostgreSQL's own crash recovery:
>    - The registry is the mark's old one: the attempt never happened. The owner gives it up, which removes the mark, or runs the upgrade again with every check of points 1 to 4; the new attempt's mark replaces the old one.
>    - The registry is the mark's new one: the attempt is complete, since point 4 came before the commit. It cannot be given up. The command removes the mark. A later code then begins an upgrade of its own.
>    - Anything else, another instance's mark included, is refused, and the mark stays.
>
>    Without a mark, the table below decides alone.
> 6. **No way back.** "Rolls back" in this section means the rollback of an interrupted batch. A committed upgrade is never undone. A fault found later is repaired by a corrected build. A restore (§14.4) with every rule of that section is for damage; a restore that is not proven is never a way to undo an upgrade.
>
> **Serving.** Before any recovery, work or other database session, `upmsd` and every worker open a session of their own, check that it is on their instance, and check the registry. On a mismatch they refuse with `schema_unsupported` and exit. They serve only while that session lives, and only on the server that it is on. A process that loses it stops at once: it answers `fenced`, releases nothing more, begins no further transaction, closes its sessions and exits; it never clears its own fence. The keys that a worker held stay fenced until its discard is acknowledged or its exit is confirmed (§13.2). `upmsd` checks the registry again when it admits a request, and inside the transaction that commits a logged entry. A mismatch at admission refuses the request before anything is logged. A mismatch in that transaction rolls it back, and §14.2 step 4 writes the void if the store can still hold the receipt; if it cannot, the entry stays undecided for the next admitted start. In each case `upmsd` then exits. A worker may read the registry, in addition to its rights of §3.2, and may not change it.
>
> **Versions of the database schema.** The first row that fits decides.
>
> | Steps recorded as applied | Start | `upms upgrade` | Restore |
> | --- | --- | --- | --- |
> | No registry or an empty one, an unknown step, a step whose definition differs, or a step begun and not finished | `REJECT` | `REJECT` | `REJECT` |
> | Every step of this code | `READ` | `READ`: nothing to do | `READ` |
> | Every step of this code up to 40, with or without any of 41, 43 and 44, and without 45 | `REJECT` | `MIGRATE` | `MIGRATE` |
> | The steps of this code up to some step below 40, none left out | `REJECT` | `REJECT` | `MIGRATE` |
> | Any other set | `REJECT` | `REJECT` | `REJECT` |
>
> There are no steps 27 to 29, 34, 35, 37 and 42. A restore reads the registry of its source before it loads anything. One that migrates takes the source's rows as they are, makes, in the order of the steps, every change of rows that belongs to a step which the source lacks, and no other, and then checks the constraints, rights and identities of the present schema. All this happens before anything is published. If a row does not fit, the restore or the upgrade ends, names the step, and leaves an existing instance as it was. A later step extends this table when it is added.

**2. §14.2**, added after "it is decided `void` with its reason class and terminal receipt, as in step 4 (D-150)":

> A start that is refused for its schema changes neither the store nor the log; every undecided entry stays undecided. The next start whose schema check passes applies (a) to (d) and the rules above, against the state at that start.

**3. §18**, the row of `schema_unsupported` becomes:

> | `schema_unsupported` | §5.4. A refusal of `upms upgrade` adds `reason` |

**4. §20**, added to the list of commands:

> `save-checkpoint`, `record-coordination`, `close-coordination`, `lift-suppression`, `evidence`, `expand`, `set-scope-config`, `add-restriction-tag`, `keys`, `ping`, and `upgrade` (§5.4)

**5. Limit of the recovery image.** An upgrade that §5.4 admits needs no recovery image, no Gate B enrolment and no recovery profile. D3 0.3, the allocations 0.28 and 0.42 and the owner's directions of 14 December do not apply to it. The sentence of the ratification of 15 December 2026 that keeps the refusal "until a production profile is qualified and authorized" does not apply to it either. For everything else these texts stand and the refusal stays: a plan that §5.4 refuses, and an instance with any enrolment, custody or attempt of Gate B. A check that fails under §5.4 permits no other kind of migration. The owner's direction of 11 December (M1 to M6) is taken into §5.4 and replaced by it.

**6. Evidence.** The rows read:

> | T16(a) | O2 | On an instance at schema 40 with history, restrictions, tombstones, a held purge, an undecided log entry and at least two archives, run `upms upgrade`. **Interruptions:** kill the command with its server alive, and stop PostgreSQL with `immediate`: while the mark is written, inside every step, after the checks and before the commit, after the commit with its answer lost, and while the mark is removed. After each: look at the store and the mark before any start; start `upmsd` and a worker of this code; run the command again; start. With a mark on the old side and on the new side, also: give the attempt up; run a code with one more step. Put another instance's mark there. **Restores:** after the upgrade, from the archive and the log, once before the first start and once after the entry is decided; and from an archive of every registry that the table admits. **Refused inputs:** another process holds the instance; a step that fails; a plan that needs work outside the transaction; steps declared as harmless that change a row, delete a tombstone, add a row, hide a row by a policy, set a sequence, leave out a right, or change a barrier function; a row that 43 refuses; an archive that is missing, damaged or another one at its target; a log that is torn, one that is whole and too short, and one that contradicts the store; every registry of the table's first and last rows, with each single step left out. **Serving:** end the registry session of a running `upmsd` and of a worker that holds a key and an unsent answer; start both on a registry that the table refuses | Before the commit, schema, rows, sequences and registry equal the old ones; after it, the new ones; the comparison is the test's own, over every table outside `serving`. While a mark stands nothing of this code starts. The retry succeeds, and the instance serves. Giving up works on the old side and is refused on the new one; the later code finishes there and then upgrades; another instance's mark is refused and stays. History, restrictions and tombstones are preserved, nothing erased is readable, and the entry is decided by §14.2. Every registry that the table admits is upgraded or restored. The schema, rights included, equals that of a new instance. The rows of a restored archive, compared before the log is applied, equal those of the stepwise migration, and no change of rows is made twice. The restore then holds the effect of every entry with a `commit` decision and of no `void` one, lists what is missing, and treats an undecided entry by §14.4 step 3. Each refused input is refused with its reason and leaves the old state. A process without its session releases nothing, answers `fenced` and exits | Steps committed one by one; a migration that drops tombstones; each comparison of point 4 skipped in turn; the archive read only from the inventory; the mark ignored at the start; the mark removed before the commit; a `void` entry applied; a change of rows repeated |
>
> | V-54 | C-5.4-2 | Barrier rows across an interrupted migration not asserted | T16(a) with a deleted record whose content is still stored, with an indexed derivative; a second record that is already erased; a purge of the first that is held; and a record that stays. After every admitted start, a retry, giving up, success and a restore: both deleted records and the derivative are refused in every read, in search and through an old cursor, and the one that stays is found. Then release the hold: the purge completes, with its first deadline, and is reported as late when it is. Mutants: barriers rebuilt empty; the barrier rows kept and not enforced; the purge's clock set anew |
>
> | X10 VOID-ALL | D4 §14.2, §5.4 | Between an operation entry's append and its canonical commit: narrow the session grant; delete the target; install an unsupported schema version while `upmsd` lives, then put the schema back and start. Separately, end `upmsd` after the append, install an unknown schema version and start; then put the schema back and start: once as it was; once with the grant narrowed in between; once with the target deleted in between; once with the entry already committed in the store and not decided in the log; once with the entry listed as unresolved by a restore | In the first three: durable `void` decisions with `forbidden`, `not_found_or_unauthorized` and `schema_unsupported`, each with its receipt. In the others the refused start leaves every row of the store and every byte of the log as they were. The next start commits the entry once with its allocated identities; voids it with `forbidden`; voids it with `not_found_or_unauthorized`; adds the missing `commit` decision and applies nothing again; leaves it undecided and its scope contained. In every decided case a retry with the same identity returns the stored result or exactly the stored error, and a restore gives the same decision; a voided operation has no effect, checked in the store itself, live and after the restore | Re-checking only revisions and previews; a refused start that decides the entry; a refused start that shortens the log; every entry left by a refused start voided; a retry that computes its answer anew; a restore that applies a `void` entry |

In X23, "the schema-version table" is the table of §5.4, and the command-line inventory is §20 with the addition above.

## Answers to the second review

The first review's findings F-A8-06 and F-A8-07 are settled. The others came back as these:

| Finding | Answer |
| --- | --- |
| F-A8-09 (Serious Challenge: the owner is told too little) | Accepted: point 3 names the archive by its cut, compares the log's decisions with the store, and gives the words that the owner sees. How the helper programs are started stays open for the code |
| F-A8-10 (Serious Challenge: the comparison can miss a lost or an added row) | Accepted: no row missing, new or changed, none hidden by a policy, sequences unmoved. The guarantee speaks of what the attempt found |
| F-A8-11 (dead command, later code, plain success) | Accepted: point 1 and point 5 |
| F-A8-12 (error code; mismatch at admission; a void that cannot be stored) | Accepted; the code keeps its name, and only the upgrade adds a reason |
| F-A8-13 (a worker's keys; the wrong server) | Accepted: "Serving" |
| F-A8-14 (labels, order of a restoring migration) | Accepted. An archive's own schema stands only in its encrypted part, so point 3 cannot check it; the words shown say that success is not proven |
| F-A8-15 to F-A8-17 (evidence rows) | Accepted |

## Choices, proposed

| Choice | Why | What it gives up |
| --- | --- | --- |
| No test restore before an upgrade | The upgrade changes no existing row, and point 4 proves that before the commit. A failed upgrade goes back by PostgreSQL's rollback and needs no archive. The archive protects against damage, as on every other day; archives are tested by §14.5's own rules. A test restore would need the recovery key and room for a second instance each time | A damaged archive or a lost recovery key is not noticed at this moment. The owner is told so |
| One transaction for all steps | The state between two steps never exists, so it needs no rule | A step that must work outside a transaction, or in batches, needs its own rule |
| No step that changes existing rows | The comparison before the commit is then simple and complete | A future step that rewrites rows needs its own rule |
| Undecided log entries and pending purges do not stop an upgrade | Their rows and the log do not change; §14.2 and the purge's own clock go on at the next start | A purge close to its deadline can miss it during a long download, and is then reported as late |
| No new archive is demanded afterwards | The new code restores the old archive (T16(a) tests it) | If the last archive is lost, the next regular one is the first |

## Limits

- An instance with an online replica has no upgrade in place while the replica is enabled.
- The log has no version of its own; a change of its entries needs its own rule.
- A code older than the mark does not know it. Point 1 asks the owner to keep it stopped. If it starts all the same after an interruption before the commit, it serves the old schema, which is unchanged; the next run repeats every check. After the commit it refuses the new registry.
- Reading an archive at a remote target needs a download. The comparison reads the whole database outside `serving` twice; its time and its need for space on a large store are not measured.
- Nothing here is built: the command still refuses, and a restore of a schema below 40 does not yet repeat the row changes of steps 18 and 30. Not tried: a full disk, a power loss, a large store.
- The first upgrade of a real instance should be rehearsed on a restored copy. This is advice, not a rule.

## What would reopen it

A pending step that is not plain SQL or changes rows; a PostgreSQL operation in a step that a rollback does not undo; a deployed instance below schema 40; a need for the online replica during upgrades.
