# D4 0.85 · Amendment 8, draft 9: schema upgrades in one transaction

25 December 2026 · SSDP 7.2.1 · D4 and evidence, with a limit on one D3 text · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified.** It needs an outside check of this draft and the owner's ratification. The owner's direction D-218 asks for this text and does not ratify it. It replaces draft 8: Codex's seventh review passed its rules and every earlier finding, and asked for one more refused input in U5 (`UPMS_D4_0_85_Amendment_8_Sol_Review_7_2026-12-25.md`, SHA-256 `1e8f2bc8503a3d80d46d192635f43e4fc1ed274eee2b81abbf7f776004b9e774`). That input is added in the review's wording.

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
> 2. **Which plans.** The table below admits the registry. Every pending step is declared in this code as plain SQL that needs no work outside the transaction, leaves no effect after a rollback, and changes no existing row outside `serving`. A step that can move a sequence is refused before anything runs, whatever its declaration says, because a rollback does not undo that. The declaration names the step's digest and is reviewed with the step. The refusal of any other plan names a restore as the way, from an archive that the table admits.
> 3. **The fallback is looked at.** The command reads the archive and the log through the programs that hold their keys and credentials (§3.2), started for this alone and serving nothing. Of the verified archives (§14.5) it takes the one with the newest cut; of two with the same cut, the one with the greater identity. That archive is at its target now, with its recorded identity and a valid outer signature; no older one takes its place. The owner gives the recovery key for this one check. It opens the archive, every part has the digest that the manifest names, and the steps in the manifest, with their digests, are a set from which the table admits a restore. The key is used for nothing else and is not stored. The local log authenticates from its first entry to its last, with no torn tail. It holds every position that the store names, and no decision in it contradicts the store. Otherwise the command refuses and says what is missing or contradicts. It then shows the archive's identity, time and cut and the number of commit positions in the store after the cut, and says:
>
>    *"A restore can lose work done after this time: records that the recovery log does not hold, and results, contents or keys of work that it does hold. A scope with an undecided operation can stay closed, and credentials are replaced. The archive opens with your recovery key. This does not show that the log is complete, and it does not prove that a restore succeeds."*
>
>    The owner confirms.
> 4. **Check, then commit.** The command reads the whole store before the first step and again after the last, in the same transaction, with no row hidden from it by a policy. Before the first step the registry is the one that the table admitted. After the last step, with no deferred check left:
>    - the registry is exactly this code's;
>    - the schema outside `serving`, with its constraints, functions, triggers, policies and rights, equals the one that this code records for a new instance;
>    - in every table outside `serving` but the registry, no row is missing, none is new, and none has changed in the columns that it had before;
>    - every sequence stands where it stood.
>
>    A difference, or a check that cannot be made, ends the transaction and is reported. Nothing is written between these checks and the commit. The commit is durable before success is reported. Content of `serving` that the new schema cannot use is marked invalid in the same transaction and is rebuilt.
> 5. **After an interruption.** Before the transaction the command writes a mark, durable and whole or not at all. It names the instance, the old registry and the new one, each with the digests of its steps. While a mark stands, no `upmsd` and no worker of this or a later code starts. After the commit the command removes the mark, and the removal is durable before it reports success. A registry is the one that the mark names only if every step and every digest agrees. Every run looks for a mark first, after PostgreSQL's own crash recovery:
>    - The registry is the mark's old one: the attempt never happened. The owner gives it up, which removes the mark, or runs the upgrade again with every check of points 1 to 4; the new attempt's mark replaces the old one.
>    - The registry is the mark's new one: the attempt is complete, since point 4 came before the commit. It cannot be given up. The command removes the mark. A later code then begins an upgrade of its own.
>    - Anything else, another instance's mark included, is refused, and the mark stays.
>
>    Without a mark, the table below decides alone.
> 6. **No way back.** "Rolls back" in this section means the rollback of an interrupted batch. A committed upgrade is never undone. A fault found later is repaired by a corrected build. A restore (§14.4) with every rule of that section is for damage; a restore that is not proven is never a way to undo an upgrade.
>
> **Serving.** Before any recovery, work or other database session, `upmsd` and every worker open a session of their own, check that it is on their instance, and check the registry. If the registry does not fit or cannot be read, they refuse with `schema_unsupported` and exit. They serve only while that session lives, and only on the server that it is on. A process that loses it stops at once: it answers `fenced`, releases nothing more, begins no further transaction, closes its sessions and exits; it never clears its own fence. The keys that a worker held stay fenced until its discard is acknowledged or its exit is confirmed (§13.2). `upmsd` checks the registry again when it admits a request, and inside the transaction that commits a logged entry. A mismatch at admission refuses the request before anything is logged. A mismatch in that transaction rolls it back, and §14.2 step 4 writes the void if the store can still hold the receipt; if it cannot, the entry stays undecided for the next admitted start. In each case `upmsd` then exits. A worker may read the registry, in addition to its rights of §3.2, and may not change it.
>
> **Versions of the database schema.** The first row that fits decides.
>
> | Steps recorded as applied | Start | `upms upgrade` | Restore of an archive |
> | --- | --- | --- | --- |
> | No registry or an empty one, an unknown step, a step whose definition differs, or a step begun and not finished | `REJECT` | `REJECT` | `REJECT` |
> | Every step of this code | `READ` | `READ`: nothing to do | `READ` |
> | Every step of this code up to 40, with or without any of 41, 43 and 44, and without 45 | `REJECT` | `MIGRATE` | `MIGRATE` |
> | The steps of this code up to some step below 40, none left out | `REJECT` | `REJECT` | `MIGRATE` |
> | Any other set | `REJECT` | `REJECT` | `REJECT` |
>
> There are no steps 27 to 29, 34, 35, 37 and 42. The table is about the registry of the database schema; other durable formats keep their own checks. A promoted standby or a restored base backup (§14.4) is opened only if its start is `READ`; otherwise it is an existing instance for `upms upgrade`. A restore of an archive reads the registry of its source before it loads anything. One that migrates takes the source's rows as they are, makes, in the order of the steps, every change of rows that belongs to a step which the source lacks, and no other, and then checks the constraints, rights and identities of the present schema. All this happens before anything is published. If a row does not fit, the restore or the upgrade ends, names the step, and leaves an existing instance as it was. A later step extends this table when it is added.

**2. §14.2**, added after "it is decided `void` with its reason class and terminal receipt, as in step 4 (D-150)":

> A start that is refused for its schema changes neither the store nor the log; every undecided entry stays undecided. The next start whose schema check passes applies (a) to (d) and the rules above, against the state at that start.

**3. §18**, the row of `schema_unsupported` becomes:

> | `schema_unsupported` | §5.4. A refusal of `upms upgrade` adds `reason` |

**4. §20**, added to the list of commands:

> `save-checkpoint`, `record-coordination`, `close-coordination`, `lift-suppression`, `evidence`, `expand`, `set-scope-config`, `add-restriction-tag`, `keys`, `ping`, and `upgrade` (§5.4)

**5. Limit of the recovery image.** An upgrade that §5.4 admits needs no recovery image, no Gate B enrolment and no recovery profile. D3 0.3, the allocations 0.28 and 0.42 and the owner's directions of 14 December do not apply to it. The sentence of the ratification of 15 December 2026 that keeps the refusal "until a production profile is qualified and authorized" does not apply to it either. For everything else these texts stand and the refusal stays: a plan that §5.4 refuses, and an instance with any enrolment, custody or attempt of Gate B. A check that fails under §5.4 permits no other kind of migration. The owner's direction of 11 December (M1 to M6) is taken into §5.4 and replaced by it.

**6. Evidence.** The rows read:

> | T16(a) | O2 | Parts U1 to U6 below | As stated with each part | Steps committed one by one; a migration that drops tombstones; each comparison of point 4 skipped in turn; the archive read only from the inventory; the mark ignored at the start; the mark written after the first step; the mark removed before the commit; a `void` entry applied; a change of rows left out or repeated |
>
> | V-54 | C-5.4-2 | Barrier rows across an interrupted migration not asserted | The fixture holds, at the cut of the archive: a deleted record whose content is still stored, with an indexed derivative and a held purge; a second record that is already erased; and a record that stays and can be found by search. The last one and the purge lie outside every scope with an undecided entry. In every branch of U1, U2 and U4 that serves: both deleted records and the derivative are refused in every read, in search and through an old cursor, and the one that stays is found by the owner's direct search in its own scope. In one branch of each, release the hold: the purge completes, its deadline is the first one, and it is reported as late when it is. Mutants: barriers rebuilt empty; the barrier rows kept and not enforced; the purge's clock set anew |
>
> | X10 VOID-ALL | D4 §14.2, §5.4 | Parts V1 to V4 below | As stated with each part | Re-checking only revisions and previews; an append after a mismatch at admission; a write after the guard is lost; a refused start that decides the entry; a refused start that shortens the log; every entry left by a refused start voided; a retry that computes its answer anew; a restore that applies a `void` entry |

**Parts of T16(a).** The instance is at schema 40, with history, restrictions, tombstones, the records of V-54, an undecided log entry and at least two archives. Each branch starts from its own copy.

> - **U1, interruptions.** Kill the command with its server alive, or stop PostgreSQL with `immediate`: inside every step, after the checks and before the commit, and after the commit with its answer lost. End the whole host's state at the writing and at the removal of the mark: keep only what was made durable. After each, look at store and mark before any program starts. *Expected:* the mark is there from before the first change until after the durable commit. Schema, rows, sequences and registry equal the old ones before the commit and the new ones after it, by the test's own comparison of every table outside `serving`. With a mark, no `upmsd` and no worker of this code starts. Without one, the table's column "Start" and §14.2 hold.
> - **U1a, the locks.** Kill the command before the commit and after it, and delay the shutdown of its server. *Expected:* until that server has stopped, the locks are held without a gap, and a second `upms upgrade` is refused with `instance_busy`. Then the server stops by itself, and a new run gets the locks.
> - **U2, going on.** From each state with a mark, in separate branches: run the command again and start; give the attempt up; run a code with one more step; put another instance's mark there; change one digest in the instance's own mark, once of the old registry on the old side and once of the new registry on the new side. *Expected:* the retry succeeds, and the instance serves. Giving up works on the old side, after which the code of schema 40 serves; on the new side it is refused, and the mark stays until the command has finished. The later code finishes the attempt on the new side, begins its own on the old side, ends at its own schema and is then started. The other instance's mark and the changed ones are refused and stay, store and log are unchanged, and no start is admitted. Wherever a start is admitted, §14.2 decides the entry. History, restrictions and tombstones are preserved, and nothing erased is readable.
> - **U3, registries.** For every registry that the table admits, with rows that fit: upgrade it where the table says so, and restore an archive of it where the table says so. *Expected:* both work, each tested by itself. The schema, rights included, equals that of a new instance. For the restore, take the rows after the load and its changes, before credentials are replaced and before the log is applied: they equal rows that the test derives by itself from the source and the text of each step, and no change of rows is made twice. The replaced credentials are checked apart from them.
> - **U4, restore after the upgrade.** Branch before the first start, and again after the entry is decided. After the archive's cut the log also holds a committed redaction and one operation with neither outcome nor decision, which has an identity and a scope of its own. The selected archive holds the redaction's original. In each branch restore the archive selected at point 3 over the instance, and keep it as the source also when the restore has written its own archive, with the branch's own live log in place and never interrupted, and a true "yes" to the question of §14.4 step 2 (Amendment 4). The restore first writes its archive of the live instance (§14.4 step 1). Once with that copy kept, and once with every copy of the replacement destroyed after it is written and before the replay. Once more, answer "unknown". *Expected:* a recorded outcome or decision decides first: every `commit` has its effect and no `void` has one. Every operation without either, that one among them, is `restore_unresolved`, and its scope is closed. Independently derive and compare by identity both unresolved lists, missing references and missing-result notices under §14.4 step 3 from the cut, log and copies surviving in that branch. The replacement is served where a copy survives and is listed as missing where none does. In both cases the original is blocked and purged before serving. With "unknown" the instance stays closed before the acknowledgement, and is contained and open to the owner alone after it (§14.6).
> - **U5, refused inputs.** Another process holds the instance; a step fails; a plan needs work outside the transaction; the newest archive has steps that no restore admits, with an older usable one present; the recovery key is another one; steps declared as harmless change a row, delete a tombstone, add a row, hide a row by a policy, leave out a right, or change a barrier function; separately, all steps succeed with correct schema and data but the last applied step is missing from the registry at point 4; a step declared as harmless sets a sequence back; a row that 43 refuses; of two whole archives, the newest is then missing, damaged or another one at its target, while the older one stays whole; an online replica that is enabled, and one that is resynchronizing; a named synchronous standby; each state of Gate B that point 1 names; a log that is torn, one that is whole and too short, and one that contradicts the store; every kind of registry that the table rejects for that action, among them each admitted one with a single step left out where the rest is not admitted. *Expected:* each is refused with its reason, and the old state is unchanged, the sequences too; the step with the sequence is refused before it runs. With both archives whole and post-cut work present, require the selected identity, time, cut, exact count and warning before confirmation. Decline and separately interrupt at the prompt. Require no migration or mark and unchanged store and log. Confirm in a fresh run and require success.
> - **U6, serving.** Without a mark start each of `upmsd` and a worker separately on readable 40, on an otherwise current registry with an unknown step, and with an unreadable registry. Each must refuse with `schema_unsupported` and exit before recovery or work. End the registry session of a running `upmsd` and of a worker that holds a key and an unsent answer. *Expected:* the last two release nothing, answer `fenced` and exit, and the keys stay fenced until then.

**Parts of X10.** Each cut lies between an operation entry's append and its canonical commit, unless it says otherwise.

> - **V1, `upmsd` lives, the void can be stored.** Narrow the session grant; delete the target; install an unsupported schema version that leaves the guard and the tables of the receipt usable. *Expected:* durable `void` decisions with `forbidden`, `not_found_or_unauthorized` and `schema_unsupported`, each with its receipt. For the third, put the schema back and start before the retry.
> - **V2, `upmsd` lives, no void can be stored.** Install an unsupported version that makes the receipt impossible to store; separately, end the guard session. Also install an unsupported version before a request is admitted. *Expected:* in the first two, neither effect nor decision before `upmsd` exits, and §14.2 decides the entry at the next admitted start. In the third, nothing is appended.
> - **V3, a refused start.** Kill `upmsd` after the append and before the commit, install an unknown version and start; then put the schema back and start: as it was; with the grant narrowed in between; with the target deleted in between. In a history of its own, the kill comes after the canonical commit and before the decision, so the outcome is in the store. Separately, the entry was left unresolved by a restore of §14.4 before the refused start. *Expected:* the refused start leaves every row of the store and every byte of the log as they were. The next start commits the entry once with its allocated identities; voids it with `forbidden`; voids it with `not_found_or_unauthorized`; adds the missing `commit` decision and applies nothing again; leaves it undecided and its scope contained.
> - **V4, afterwards.** For every decided case of V1 to V3, retry with the same identity on the live instance; then restore, once from an archive that holds the stored result and once from one that does not, and retry again. *Expected:* the live retry returns the stored result or exactly the stored error. After the restore the retry returns the same where the result record survives; otherwise it returns the receipt, with the record listed as missing since the restore (§14.4 step 3). The decision is the same, nothing has a second effect, and a voided operation has none, checked in the store itself, live and after the restore.

In X23, "the schema-version table" is the table of §5.4, and the command-line inventory is §20 with the addition above.

## Answers to the seventh review

F-A8-01 to F-A8-36 pass there. F-A8-37 (U5: a last step missing from the registry at point 4) is taken over in the review's wording.

## Choices, proposed

| Choice | Why | What it gives up |
| --- | --- | --- |
| The recovery key at every upgrade | An archive's schema and its content stand only in its encrypted part. The key opens it, so the check needs no new record, and a lost or a wrong key is noticed while the instance still works | The key is on this machine for a moment, as in a restore. The owner must have it at hand |
| No test restore before an upgrade | The upgrade changes no existing row, and point 4 proves that before the commit. A failed upgrade goes back by PostgreSQL's rollback and needs no archive. The archive protects against damage, as on every other day. A test restore would need room for a second instance each time | A fault that only a full restore shows is not noticed at this moment. The owner is told so |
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
