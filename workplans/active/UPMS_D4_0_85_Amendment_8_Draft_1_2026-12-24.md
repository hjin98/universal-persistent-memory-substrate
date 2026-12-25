# D4 0.85 · Amendment 8, draft 1: schema upgrades in one transaction

24 December 2026 · SSDP 7.2.1 · D4 and evidence, with a limit on one D3 text · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified, not yet reviewed.** It needs an outside review and the owner's ratification. The owner's direction D-218 asks for this draft and does not ratify it.

**Changes:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.4, 14.2, 20 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | rows T16(a), V-54, X10; one note on X23 |
| `UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md` | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` | its scope only; the file is not edited |

Both specifications are in force by D-209, with Amendments 1 to 6. This draft does not touch what those amendments change.

## Why

D4 §5.4 gives the principle for migrations and no rule for an upgrade that an owner runs. The command therefore refuses every pending migration. The state report (`UPMS_Migration_Contract_State_2026-12-24.md`, not reviewed) lists the gaps. The steps after schema 40 are plain SQL, so PostgreSQL's own rollback covers an interruption. A trial on small databases supports this (`UPMS_Increment_16c_One_Transaction_Upgrade_Trial_2026-12-24.md`, no evidence).

## Text

**1. §5.4**, added at the end:

> **Upgrade of an existing instance.** `upms upgrade` applies all pending steps in one PostgreSQL transaction, in place. That transaction is the batch of this section. It leaves the old schema with every row unchanged, or the complete new one.
>
> 1. **Offline.** The command holds the instance's runtime locks and starts the stopped PostgreSQL cluster as its own child, on a private socket that admits only the bootstrap administrator. It never waits: if another process holds the instance or the cluster, it refuses. It refuses an instance with a synchronous standby.
> 2. **Which plans.** Every recorded step is known to this code and unchanged. Every pending step is plain SQL that needs no work outside the transaction and changes no existing row. Any other plan is refused before anything is written, and the refusal names archive and restore as the way.
> 3. **An archive first.** The last verified archive (§14.5) holds every canonical commit, except those that record the making of that archive. Otherwise the command refuses and says how far the archive reaches.
> 4. **Check, then commit.** In the same transaction, before the commit: the registry is exactly this code's, and every other row outside `serving` is unchanged in the columns that it had before. A difference ends the transaction and is reported. The commit is durable before success is reported.
> 5. **After an interruption** the registry decides. If it is the old one, the upgrade can be run again or given up. If it is this code's, the command checks it and finishes. Any other registry is refused. Until then the instance does not serve.
> 6. **No way back.** "Rolls back" in this section means the rollback of an interrupted batch. A committed upgrade is never undone. A fault found later is repaired by a corrected build or by restoring an archive.
>
> **Serving.** `upmsd` and every worker check the registry on a session of their own before they open any other database session, and serve only while that session lives. A process that loses it answers `fenced`, commits nothing more and exits. A worker may read the registry and may not change it.
>
> **Versions of the database schema.**
>
> | Recorded steps | At start | `upms upgrade` | Restore of an archive |
> | --- | --- | --- | --- |
> | All steps of this code | `READ` | Nothing to do | `READ` |
> | 1 to 40, and not all of 41, 43, 44 and 45 | `REJECT` | `MIGRATE` | `MIGRATE` |
> | Not all of 1 to 40 | `REJECT` | `REJECT` | `MIGRATE`, if every step above the archive's highest is plain SQL |
> | An unknown step, or a step whose definition differs | `REJECT` | `REJECT` | `REJECT` |
>
> There is no step 42. A later step extends this table when it is added.

**2. §14.2**, added after "it is decided `void` with its reason class and terminal receipt, as in step 4 (D-150)":

> A start that is refused for its schema decides nothing and writes nothing; every undecided entry stays undecided. The next start that this schema admits decides it by the rules above, against the state at that start.

**3. §20**, added to the list of commands:

> `save-checkpoint`, `record-coordination`, `close-coordination`, `lift-suppression`, `evidence`, `expand`, `set-scope-config`, `add-restriction-tag`, `keys`, `ping`, and `upgrade` (§5.4)

**4. Limit of the recovery image.** An upgrade under §5.4 needs no recovery image, no Gate B enrolment and no recovery profile. D3 0.3, the allocations 0.28 and 0.42 and the owner's directions of 14 December apply only to a plan that §5.4 refuses. For such a plan, and for an instance that is enrolled in Gate B, the refusal stays. The owner's direction of 11 December (M1 to M6) is replaced by §5.4.

**5. Evidence.** The rows read:

> | T16(a) | O2 | On an instance at schema 40 with history, restrictions, tombstones and a due deletion, run `upms upgrade`. Kill the command inside every step, after the last step before the commit, and after the commit; stop PostgreSQL with `immediate` at the last two points. After each: look, run the command again, start. Also: a registry with 44 and without 41 and 43; a step that fails; a plan that needs work outside the transaction; a step that changes a row; an archive that misses one commit; an unknown step | Before the commit, schema, rows and registry equal the old ones; after it, the new ones. The retry succeeds, and the instance serves. History, restrictions and tombstones are preserved, and nothing erased is readable. Each unfit case is refused with the old state unchanged. The schema equals that of a new instance | Steps committed one by one; a migration that drops tombstones; the comparison of rows skipped; the archive check skipped |
>
> | V-54 | C-5.4-2 | Barrier rows across an interrupted migration not asserted | T16(a): hold a barrier before the upgrade → still blocked after each interruption and after the upgrade. Mutant: barriers rebuilt empty |
>
> | X10 VOID-ALL | D4 §14.2, §5.4 | Between an operation entry's append and its canonical commit: narrow the session grant; delete the target; install an unsupported schema version while `upmsd` lives. Separately: end `upmsd` after the append, install an unknown schema version, start; then put the schema back and start | In the first three: durable `void` decisions with `forbidden`, `not_found_or_unauthorized` and `schema_unsupported`; stored retry results; no restore applies them. In the last: the first start is refused and writes nothing; the next one decides the entry by §14.2, the retry gets that stored answer, and a restore agrees with it | Re-checking only revisions and previews; a refused start that decides the entry |

In X23, "the schema-version table" is the table of §5.4, and the command-line inventory is §20 with the addition above.

## Choices, proposed

| Choice | Why | What it gives up |
| --- | --- | --- |
| One transaction for all steps | The state between two steps never exists, so it needs no rule | A step that must work outside a transaction, or in batches, needs its own rule |
| No step that changes existing rows | The comparison before the commit is then simple and complete | A future step that rewrites rows needs its own rule |
| Undecided log entries do not stop an upgrade | §14.2 decides them at the next admitted start, as after any crash | None known; the rows and the log do not change |
| A pending purge does not stop it | Its rows do not change, and the purge continues at the next start | As above |
| No new archive is demanded afterwards | The new build can restore the old archive, because all later steps are plain SQL | If the last archive is lost, the next regular one is the first |
| A pending correction is decided, not always voided | This is what §14.2 already says and what the product does | The user may see it applied after a refused start |

The state report proposed a refusal for the second and third group and a new archive afterwards. This draft leaves them out for the reasons above.

## Limits

- An instance with a synchronous standby has no upgrade in place.
- The table covers the database schema. Archives and the log carry their own versions (§§14.2, 14.5).
- The comparison of rows reads the whole database outside `serving` twice. Its time on a large store is not measured.
- Nothing here is built: the command still refuses. Not tried: a full disk, a power loss, a large store.
- The first upgrade of a real instance should be rehearsed on a restored copy. This is advice, not a rule.

## What would reopen it

A pending step that is not plain SQL or changes rows; a PostgreSQL operation in a step that a rollback does not undo; a deployed instance below schema 40; a need for the online replica during upgrades.
