# D4 0.85 · Amendment 8, draft 2: schema upgrades in one transaction

24 December 2026 · SSDP 7.2.1 · D4 and evidence, with a limit on one D3 text · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified, not yet reviewed.** It needs an outside review and the owner's ratification. The owner's direction D-218 asks for this text and does not ratify it. It replaces draft 1, which had no outside review.

**Changes:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.4, 14.2, 20 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | rows T16(a), V-54, X10; one note on X23 |
| `UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md` | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` | its scope only; the file is not edited |

Both specifications are in force by D-209, with Amendments 1 to 6. This draft does not touch what those amendments change.

## Why

D4 §5.4 gives the principle for migrations and no rule for an upgrade that an owner runs. The command therefore refuses every pending migration. The state report (`UPMS_Migration_Contract_State_2026-12-24.md`, not reviewed) lists the gaps. The steps after schema 40 are plain SQL, so PostgreSQL's own rollback covers an interruption. A trial on small databases supports this (`UPMS_Increment_16c_One_Transaction_Upgrade_Trial_2026-12-24.md`, no evidence). A critical reading of draft 1 by another agent of the same model family found ten weak points (`UPMS_Amendments_7_8_Pre_Review_Same_Family_2026-12-24.md`, SHA-256 `7dafa6061e65c2a33dcc504f54df04cf1a79c72102b3f49a232ca79c7f0d98a6`). It is not an independent review.

## Text

**1. §5.4**, added at the end:

> **Upgrade of an existing instance.** `upms upgrade` applies all pending steps in one PostgreSQL transaction, in place. That transaction is the batch of this section. It leaves the old schema with every row unchanged, or the complete new one.
>
> 1. **Offline.** Before it, the owner stops `upmsd`, every worker and `upms-backup`, those of an older build included. The command holds the instance's runtime locks and starts the stopped PostgreSQL cluster as its own child, on a private socket that admits only the bootstrap administrator. It never waits: if another process holds the instance or the cluster, it refuses. It also refuses an instance with a synchronous standby and one that is enrolled in Gate B. Every refusal is typed and names its reason (§18).
> 2. **Which plans.** Every recorded step is known to this code and unchanged. Every pending step is declared in this code as plain SQL that needs no work outside the transaction and changes no existing row outside `serving`. Any other plan is refused before anything is written, and the refusal names archive and restore as the way. Point 4 catches a wrong declaration.
> 3. **A restore is possible.** The last verified archive (§14.5) is at its target and its outer signature verifies, read there now. The local log authenticates from its first entry to its last, with no torn tail. Otherwise the command refuses and says which of the two is missing. It shows the archive's time and cut before it goes on.
> 4. **Check, then commit.** In the same transaction, before the commit: the registry is exactly this code's, and every other row outside `serving` is unchanged in the columns that it had before. A difference ends the transaction and is reported. The commit is durable before success is reported.
> 5. **After an interruption** the registry decides. Before the transaction the command writes a durable mark, and `upmsd` of this code refuses to start while the mark stands. If the registry is the old one, the upgrade can be run again with every check of points 1 to 4, or given up. If it is this code's, it cannot be given up: the command checks it, removes the mark and finishes. Any other registry is refused.
> 6. **No way back.** "Rolls back" in this section means the rollback of an interrupted batch. A committed upgrade is never undone. A fault found later is repaired by a corrected build, or by a restore from the archive and the log (§14.4).
>
> **Serving.** `upmsd` and every worker check the registry on a session of their own before they open any other database session, and serve only while that session lives. A process that loses it answers `fenced`, begins no further transaction and exits; it never clears its own fence. `upmsd` checks the registry again at each request and before it commits a logged entry. A worker may read the registry and may not change it.
>
> **Versions of the database schema.**
>
> | Steps recorded as applied | At start | `upms upgrade` | Restore of an archive |
> | --- | --- | --- | --- |
> | Every step of this code | `READ` | Nothing to do | `READ` |
> | Every step of this code up to 40, and not all of 41, 43, 44 and 45 | `REJECT` | `MIGRATE` | `MIGRATE` |
> | Not every step of this code up to 40 | `REJECT` | `REJECT` | `MIGRATE` |
> | An unknown step, or a step whose definition differs | `REJECT` | `REJECT` | `REJECT` |
> | A step begun and not finished | `REJECT` | `REJECT` | Does not occur |
>
> There are no steps 27 to 29, 34, 35, 37 and 42. A restore that migrates builds the present schema, loads the archive's rows and then repeats, for these rows, every change of rows that a later step makes. A later step extends this table when it is added.

**2. §14.2**, added after "it is decided `void` with its reason class and terminal receipt, as in step 4 (D-150)":

> A start that is refused for its schema decides nothing and writes nothing; every undecided entry stays undecided. The next start whose schema check passes decides it by the rules above, against the state at that start.

**3. §20**, added to the list of commands:

> `save-checkpoint`, `record-coordination`, `close-coordination`, `lift-suppression`, `evidence`, `expand`, `set-scope-config`, `add-restriction-tag`, `keys`, `ping`, and `upgrade` (§5.4)

**4. Limit of the recovery image.** An upgrade under §5.4 needs no recovery image, no Gate B enrolment and no recovery profile. D3 0.3, the allocations 0.28 and 0.42 and the owner's directions of 14 December apply only to a plan that §5.4 refuses. For such a plan, and for an instance that is enrolled in Gate B, the refusal stays. For a plan that §5.4 admits, the sentence of the ratification of 15 December 2026 that keeps the refusal "until a production profile is qualified and authorized" no longer applies. The owner's direction of 11 December (M1 to M6) is taken into §5.4 and replaced by it.

**5. Evidence.** The rows read:

> | T16(a) | O2 | On an instance at schema 40 with history, restrictions, tombstones, a held purge, an undecided log entry and at least two archives, run `upms upgrade`. Kill the command inside every step, after the last step before the commit, and after the commit; stop PostgreSQL with `immediate` at the last two points. After each: look; start, which is refused; run the command again and start. Once before and once after the commit, try to give the attempt up instead. After the upgrade, restore from the archive and the log. Also: a registry with 44 and without 41 and 43; a step that fails; a plan that needs work outside the transaction; a step that changes a row; an archive that is missing or damaged at its target; a torn log; an unknown step; an archive of a schema below 40 whose rows a later step changes | Before the commit, schema, rows and registry equal the old ones; after it, the new ones. The retry succeeds, and the instance serves. Giving up works before the commit and is refused after it. History, restrictions and tombstones are preserved, nothing erased is readable, and the entry is decided by §14.2. The restore holds every operation that the log holds. Each unfit case is refused with the old state unchanged. The schema equals that of a new instance, and the rows of the restored old archive equal those of the stepwise migration | Steps committed one by one; a migration that drops tombstones; the comparison of rows skipped; the archive read only from the inventory; the mark ignored at the start |
>
> | V-54 | C-5.4-2 | Barrier rows across an interrupted migration not asserted | T16(a): hold a barrier before the upgrade → still blocked after each interruption and after the upgrade. Mutant: barriers rebuilt empty |
>
> | X10 VOID-ALL | D4 §14.2, §5.4 | Between an operation entry's append and its canonical commit: narrow the session grant; delete the target; install an unsupported schema version while `upmsd` lives. Separately: end `upmsd` after the append, install an unknown schema version, start; then put the schema back and start, once as it was and once with the grant narrowed in between | In the first three: durable `void` decisions with `forbidden`, `not_found_or_unauthorized` and `schema_unsupported`; stored retry results; no restore applies them. In the last: the first start is refused and writes nothing; the next one commits the entry once, with its allocated identities, or voids it with `forbidden` where the grant was narrowed; the retry gets that stored answer, and a restore agrees with it | Re-checking only revisions and previews; a refused start that decides the entry; every entry left by a refused start voided |

In X23, "the schema-version table" is the table of §5.4, and the command-line inventory is §20 with the addition above.

## What changed from draft 1

| Weak point | Repair |
| --- | --- |
| 8-1, 8-2, 8-4: the archive had to hold every commit. From the second archive on, or with a held purge, no instance meets that; and nobody checked that the file exists | Point 3 asks for what a restore needs, and checks it at the target |
| 8-3: "1 to 40" matches no database, since six of these steps do not exist | The table names the steps of this code |
| 8-5: nothing kept an interrupted instance from serving | The mark, and what may be given up |
| 8-6: a restore below schema 40 does not repeat two changes of rows | The sentence below the table; the product needs a repair |
| 8-7: a product that voids every leftover entry passed X10 | X10 asks for the commit |
| 8-8: a sentence of 15 December kept the refusal | Point 4 of this text |
| 8-9: rules of 11 December were lost | Points 1 and "Serving" |
| 8-10: four loose wordings | Corrected |

## Choices, proposed

| Choice | Why | What it gives up |
| --- | --- | --- |
| One transaction for all steps | The state between two steps never exists, so it needs no rule | A step that must work outside a transaction, or in batches, needs its own rule |
| No step that changes existing rows | The comparison before the commit is then simple and complete | A future step that rewrites rows needs its own rule |
| The fallback is the ordinary restore: the last archive and the log | That is the protection D4 gives against every other loss, and both parts can be checked at once | Work that no log entry holds, such as processing results since the archive, is done again or lost, as after any loss |
| Undecided log entries do not stop an upgrade | §14.2 decides them at the next admitted start, as after any crash | None known; the rows and the log do not change |
| A pending purge does not stop it | Its rows do not change, and the purge continues at the next start | As above |
| No new archive is demanded afterwards | The new build restores the old archive (T16(a) tests it) | If the last archive is lost, the next regular one is the first |
| A pending correction is decided, not always voided | This is what §14.2 already says and what the product does | The user may see it applied after a refused start |

The state report proposed to refuse undecided entries and pending purges, and to demand a new archive afterwards. This draft does neither, for the reasons above.

## Limits

- An instance with a synchronous standby has no upgrade in place.
- The table covers the database schema. An archive carries the schema's steps (§14.5). The log has no version of its own; a change of its entries needs its own rule.
- A build older than the mark does not know it and could start after an interruption before the commit. That is harmless, because the next run repeats every check.
- Reading an archive at a remote target needs a download.
- The comparison of rows reads the whole database outside `serving` twice. Its time on a large store is not measured.
- Nothing here is built: the command still refuses, and a restore of a schema below 40 does not yet repeat the row changes of steps 18 and 30. Not tried: a full disk, a power loss, a large store.
- The first upgrade of a real instance should be rehearsed on a restored copy. This is advice, not a rule.

## What would reopen it

A pending step that is not plain SQL or changes rows; a PostgreSQL operation in a step that a rollback does not undo; a deployed instance below schema 40; a need for the online replica during upgrades.
