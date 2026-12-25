# D4 0.85 · Amendment 8, draft 3: schema upgrades in one transaction

25 December 2026 · SSDP 7.2.1 · D4 and evidence, with a limit on one D3 text · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified.** It needs an outside check of this draft and the owner's ratification. The owner's direction D-218 asks for this text and does not ratify it. It replaces draft 2, which Codex's review did not pass (`UPMS_D4_0_85_Amendment_8_Sol_Review_2026-12-25.md`, SHA-256 `3c4a0e1fec614f25490fd327c48b0aeb89934c0e32ef5932183669a0a0788e57`).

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

> **Upgrade of an existing instance.** `upms upgrade` applies all pending steps in one PostgreSQL transaction, in place. That transaction is the batch of this section. It leaves the old schema with every row unchanged, or the complete new one. Every refusal is `schema_unsupported{reason}` and leaves the registry, the schema and every row outside `serving` as they were.
>
> 1. **Offline.** The owner first stops `upmsd`, every worker and `upms-backup`, those of an older build included. The command holds the instance's runtime locks from before its first check until its own server is confirmed stopped. The locks stay held while any process of that server lives, also if the command dies. It starts the stopped PostgreSQL cluster as its own child, on a private socket that admits only the bootstrap administrator. It does not wait for a lock: if another process holds the instance or the cluster, the reason is `instance_busy`. It also refuses an instance whose online replica is enabled or resynchronizing or whose cluster names a synchronous standby, and one with any enrolment, custody or attempt of Gate B.
> 2. **Which plans.** The table below admits the registry. Every pending step is declared in this code as plain SQL that needs no work outside the transaction, leaves no effect after a rollback, and changes no existing row or sequence outside `serving`. The refusal of any other plan names archive and restore as the way.
> 3. **The fallback is looked at.** The last verified archive (§14.5) is at its target, and its outer signature verifies there now; `upms-backup` reads it, since only it holds the target's credentials. The local log authenticates from its first entry to its last, with no torn tail, and holds every log position that the store names. Otherwise the command refuses and says what is missing. It then shows the archive's time and cut and says how many records were committed since. It states that a restore would lose those which the log does not hold, and that this check does not prove that a restore succeeds. The owner confirms.
> 4. **Check, then commit.** In the same transaction, after the last step and with no deferred check left:
>    - the registry is exactly this code's;
>    - the schema outside `serving`, with its constraints, functions, triggers, roles' rights and sequences, equals the one that this code records for a new instance;
>    - every other row outside `serving`, compared by identity, is present once and unchanged in the columns that it had before.
>
>    A difference, or a check that cannot be made, ends the transaction and is reported. Nothing is written between these checks and the commit. The commit is durable before success is reported. Content of `serving` that the new schema cannot use is invalid and is rebuilt.
> 5. **After an interruption.** Before the transaction the command writes a mark, durable and whole or not at all, that names the instance, the old registry and the new one, each with the digests of its steps. While the mark stands, no `upmsd` and no worker of this or a later code starts. The command looks for a mark before anything else, after PostgreSQL's own crash recovery:
>    - The registry is the mark's old one: the attempt never happened. The owner runs the upgrade again with every check of points 1 to 4, or gives it up, which removes the mark.
>    - The registry is the mark's new one: the attempt is complete, since point 4 came before the commit. It cannot be given up. The command removes the mark. A later code then begins an upgrade of its own.
>    - Anything else is refused, and the mark stays.
>
>    The removal is durable before the instance may start.
> 6. **No way back.** "Rolls back" in this section means the rollback of an interrupted batch. A committed upgrade is never undone. A fault found later is repaired by a corrected build. A restore (§14.4) with every rule of that section is for damage; a restore that is not proven is never a way to undo an upgrade.
>
> **Serving.** `upmsd` and every worker check the registry on a session of their own before any recovery, work or other database session, and serve only while that session lives. On a mismatch they refuse with `schema_unsupported` and exit. A process that loses the session answers `fenced`, begins no further transaction, closes its sessions and exits; it never clears its own fence. `upmsd` checks the registry again when it admits a request and inside the transaction that commits a logged entry. A mismatch found there is a failed validation of §14.2 step 4: the void is written first, and then `upmsd` exits. A worker may read the registry and may not change it.
>
> **Versions of the database schema.** The first row that fits decides.
>
> | Steps recorded as applied | At start | `upms upgrade` | Restore of an archive |
> | --- | --- | --- | --- |
> | No registry, an unknown step, a step whose definition differs, or a step begun and not finished | `REJECT` | `REJECT` | `REJECT` |
> | Every step of this code | `READ` | Nothing to do | `READ` |
> | Every step of this code up to 40, with or without any of 41, 43 and 44, and without 45 | `REJECT` | `MIGRATE` | `MIGRATE` |
> | The steps of this code up to some step below 40, none left out | `REJECT` | `REJECT` | `MIGRATE` |
> | Any other set | `REJECT` | `REJECT` | `REJECT` |
>
> There are no steps 27 to 29, 34, 35, 37 and 42. A restore that migrates builds the present schema and loads the archive's rows. For these rows it then makes, in the order of the steps, every change of rows that belongs to a step which the archive's registry lacks, and no other. Rows that a missing step's constraint refuses end an upgrade or a restore with the old state unchanged and the step named. A later step extends this table when it is added.

**2. §14.2**, added after "it is decided `void` with its reason class and terminal receipt, as in step 4 (D-150)":

> A start that is refused for its schema changes neither the store nor the log; every undecided entry stays undecided. The next start whose schema check passes applies (a) to (d) and the rules above, against the state at that start.

**3. §18**, the row of `schema_unsupported` becomes:

> | `schema_unsupported{reason}` | §5.4: an unsupported schema at a start, in a logged operation or in a restore, and every refusal of `upms upgrade` |

**4. §20**, added to the list of commands:

> `save-checkpoint`, `record-coordination`, `close-coordination`, `lift-suppression`, `evidence`, `expand`, `set-scope-config`, `add-restriction-tag`, `keys`, `ping`, and `upgrade` (§5.4)

**5. Limit of the recovery image.** An upgrade that §5.4 admits needs no recovery image, no Gate B enrolment and no recovery profile. D3 0.3, the allocations 0.28 and 0.42 and the owner's directions of 14 December do not apply to it. The sentence of the ratification of 15 December 2026 that keeps the refusal "until a production profile is qualified and authorized" does not apply to it either. For everything else these texts stand and the refusal stays: a plan that §5.4 refuses, and an instance with any enrolment, custody or attempt of Gate B. A check that fails under §5.4 permits no other kind of migration. The owner's direction of 11 December (M1 to M6) is taken into §5.4 and replaced by it.

**6. Evidence.** The rows read:

> | T16(a) | O2 | On an instance at schema 40 with history, restrictions, tombstones, a held purge, an undecided log entry and at least two archives, run `upms upgrade`. Interrupt it by killing the command and by stopping PostgreSQL with `immediate`: while the mark is written, inside every step, after the checks and before the commit, after the commit, and while the mark is removed. After each: look at the store before any start; start `upmsd` and a worker; run the command again; start. Once before and once after the commit, try to give the attempt up instead; once after the commit, run a code with one more step. After the upgrade, restore from the archive and the log, once before the first start and once after the entry is decided. Also run the command: on a registry with 44 and without 41 and 43; while another process holds the instance; with a step that fails; a plan that needs work outside the transaction; a step that changes a row, one that leaves out a right and one that changes a barrier function, each declared as harmless; a row that 43 refuses; an archive that is missing or damaged at its target; a log that is torn, and one that is whole and too short; an unknown step and an altered one. Restore an archive of each kind that the table admits, below 40 too. End the registry session of a running `upmsd` and of a worker | Before the commit, schema, rows and registry equal the old ones; after it, the new ones; the comparison is the test's own, over every table outside `serving`. While the mark stands nothing starts. The retry succeeds, and the instance serves. Giving up works before the commit and is refused after it. History, restrictions and tombstones are preserved, nothing erased is readable, and the entry is decided by §14.2. The restore holds the effect of every entry with a `commit` decision and of no `void` one; an entry that is undecided there follows §14.4 step 3. The registry with 44 is upgraded. Every other case after "Also" is refused with its reason and the old state unchanged. The schema, rights included, equals that of a new instance. The rows of each restored archive equal those of the stepwise migration, and no change of rows is made twice. A process without its session answers `fenced` and exits | Steps committed one by one; a migration that drops tombstones; the comparison of rows skipped; the comparison of the schema skipped; the archive read only from the inventory; the mark ignored at the start; the mark removed before the commit; a `void` entry applied |
>
> | V-54 | C-5.4-2 | Barrier rows across an interrupted migration not asserted | T16(a) with a real deletion barrier, an erased unit, a pending purge and a record that stays: after every admitted start, a retry, giving up, success and a restore, the deleted record is refused in every read and in search, and the one that stays is found. The purge goes on, with its first deadline, and is reported when it is late. Mutants: barriers rebuilt empty; the barrier rows kept and not enforced; the purge's clock set anew |
>
> | X10 VOID-ALL | D4 §14.2, §5.4 | Between an operation entry's append and its canonical commit: narrow the session grant; delete the target; install an unsupported schema version while `upmsd` lives. Separately, end `upmsd` after the append, install an unknown schema version and start; then put the schema back and start: once as it was; once with the grant narrowed in between; once with the entry already committed in the store and not decided in the log; once with the entry listed as unresolved by a restore | In the first three: durable `void` decisions with `forbidden`, `not_found_or_unauthorized` and `schema_unsupported`. In the others the refused start leaves store and log byte for byte as they were; the next start commits the entry once with its allocated identities; voids it with `forbidden`; adds the missing `commit` decision and applies nothing again; leaves it undecided and its scope contained. In every decided case a retry with the same identity returns the stored result, with no second effect, and a restore gives the same decision and effect | Re-checking only revisions and previews; a refused start that decides the entry; a refused start that shortens the log; every entry left by a refused start voided; a retry that computes its answer anew |

In X23, "the schema-version table" is the table of §5.4, and the command-line inventory is §20 with the addition above.

## Answers to the review of draft 2

| Finding | Answer |
| --- | --- |
| F-A8-01 (Serious Challenge: the fallback was called possible without proof) | **Accepted in substance, with a smaller repair.** Point 3 no longer claims that a restore is possible. It finds a log that is too short, says what a restore would lose, and asks. Point 6 says what a restore is for. **Not taken over:** a complete test restore with the owner's kit and recovery key before every upgrade; see the first choice below |
| F-A8-02 (checks before the commit too weak) | Accepted: point 4 compares the schema with its rights and functions, sequences and rows by identity, with no deferred check left |
| F-A8-03 (the mark) | Accepted: the mark names both registries; three cases; looked for first; the locks outlive the command |
| F-A8-04 (admission and serving) | Accepted, with one code instead of two: `schema_unsupported{reason}` also carries `instance_busy` |
| F-A8-05 (table) | Accepted: the first fitting row decides; sets that are not listed are refused; each missing change of rows is made once; a replica that resynchronizes is refused |
| F-A8-06 (X10, refused start) | Accepted |
| F-A8-07 (scope of D3) | Accepted |
| F-A8-08 (weak rows) | Accepted |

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
- A code older than the mark does not know it. If it starts after an interruption before the commit, it serves the old schema, which is unchanged; the next run repeats every check. After the commit it refuses the new registry.
- Reading an archive at a remote target needs a download. The comparison reads the whole database outside `serving` twice; its time on a large store is not measured.
- Nothing here is built: the command still refuses, and a restore of a schema below 40 does not yet repeat the row changes of steps 18 and 30. Not tried: a full disk, a power loss, a large store.
- The first upgrade of a real instance should be rehearsed on a restored copy. This is advice, not a rule.

## What would reopen it

A pending step that is not plain SQL or changes rows; a PostgreSQL operation in a step that a rollback does not undo; a deployed instance below schema 40; a need for the online replica during upgrades.
