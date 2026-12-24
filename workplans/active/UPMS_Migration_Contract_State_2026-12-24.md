# UPMS: state of the rules for schema migration and upgrade

24 December 2026 · written by a Claude subagent (AI, Opus 5.6) for the lead session · **state report, not authority**. It decides nothing and accepts nothing. Sections 5 and 6 are proposals. Governing SSDP version: none assigned, so package 7.2.1.

Source: branch `upms-increment-16c-merged`, commit `776b45d`. Documents are in `workplans/active/`. Core 6.34, D4 0.77 and evidence 1.79 are only in the main checkout's copy of that folder. I computed every full SHA-256 below from the file. "Code" means `src/upms/`.

## 0. Short answer

- The ratified rules are short: one paragraph in core §9.6 and one in D4 §5.4. They say what a migration must preserve. They do not say how an owner runs one.
- The operator rules (M1 to M9) are **proposed only**, from draft 0.1 to draft 0.15.
- A longer design was ratified on top: a recovery image (D3 0.3) and its storage rules (Gate B, 0.28 and 0.42). It admits no upgrade yet. No recovery profile exists.
- `upms upgrade` therefore migrates nothing today. It refuses every pending migration, safely, before any migration write.
- The code can already load an old archive into a new schema. This is the only way across schema versions that exists in the product code today.
- A much smaller rule set seems possible, because the pending steps from schema 40 on are plain SQL steps that could run in **one** database transaction. The owner would have to set the ratified image route aside for such upgrades.

## 1. The rules

### 1.1 Ratified (accepted-current)

| Rule | File and section | SHA-256 | Owner record |
|---|---|---|---|
| Each durable schema has a READ, MIGRATE or REJECT rule. Migrations keep IDs, labels, permissions, controls, history and deletion restrictions, with staged validation, atomic publication and interruption recovery. Rollback cannot lift barriers or bring back erased content | Core 6.34 §9.6 (line 839); also lines 1366, 1491 (O2), 1532 (T16) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | D-208, `UPMS_Owner_Ratification_D207_Package_2026-12-03.md` |
| One transaction per batch with a resumable record. An interrupted migration resumes or rolls back and drops no restriction, tombstone, barrier or history row. An unknown version is rejected | D4 0.85 §5.4 (line 213) | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | D-209, `UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md` |
| An operation that finds an unsupported schema at its commit gets a durable `void`. At a start, every other undecided entry is decided against the current state | D4 0.85 §14.2, step 4 (line 730) and "Existence by authenticated presence" (line 742) | as above | D-209 |
| The test rows T16(a), X10, X23, V-54, W-21 and clauses C-5.4-1 to -4 | Evidence 1.89, lines 228, 277, 290, 359, 401, 817–820 | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | D-209 |
| Recovery image: one signed, encrypted logical image of the exact state before the upgrade. The refusal of pending upgrades stays until a profile is qualified and authorized | `UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md`; the refusal is on line 15 of the owner record | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` | `UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md` |
| Gate B: where the image and scratch data may live | `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md` | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` | OD-3, `UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md` |
| Gate B, amended | the same name with `0_42` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` | OD-8, `UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` |

Limits of these ratifications:

- Both Gate B records say: no implementation is accepted, no profile is qualified and no deployment is admitted (0.28 record line 28; 0.42 record line 60).
- 0.42 admits only an instance on an encrypted LUKS2 volume (line 114).
- Later Gate B records bind more texts and code, for example `UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md`. That one keeps the installed READER and the full verifier restore held (lines 75, 79).
- Amendments 1 to 6 of D4 0.85 do not touch §5.4, §20 or the five rows. I searched all six texts for them. Amendment 4 names the migration contract as still open (line 95).

### 1.2 Directions of the owner (binding on the work, not ratifications)

| Date | Direction | Record |
|---|---|---|
| 11 Dec | Adopt M1–M6 of draft 0.1 as the addition to §5.4; add `upms upgrade` in this slice, "now". The record says "a direction, not a ratification" | `UPMS_Owner_Decision_Migration_Serving_Contract_Direction_2026-12-11.md` |
| 14 Dec | After a failed migration, recover through a "qualified isolated reader" | `UPMS_Owner_Direction_Increment_16c_Isolated_Recovery_2026-12-14.md` |
| 14 Dec | Return to service only with a corrected build. Refuse, before any write, a plan with committed intermediate states that the archive format cannot represent | `UPMS_Owner_Direction_Increment_16c_Recovery_Build_And_Archive_Scope_2026-12-14.md` |
| 14 Dec | Keep the failed source as a sealed copy for forensic use only | `UPMS_Owner_Direction_Increment_16c_Forensic_Guard_2026-12-14.md` |

### 1.3 Proposed only

All are named `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_N.md`.

| Draft | SHA-256 | State |
|---|---|---|
| 0.1 (M1–M6) | `fac1dffb0421ea3c103bcb8b1a6e5dd498441e0e8d1338685c3c7a51c9fe92aa` | Owner direction only |
| 0.4 (M1–M9) | `2bd7b1ef57612312f5cd24dc8e953d19450e8b99661335fcc3ae9b775da36793` | NO-PASS (Sol). `src/upms/README.md` line 1130 says the owner chose it on 13 December; I found no owner record of that |
| 0.13 (M1–M9, always refuses) | `720ce1cdcf9cda7a09e89a4ebf90743eecc914d5a690ea2759cfdc7d243ffac1` | Claude's review confirmed only the refusal, with zero profiles (review line 172). The code follows this refusal |
| 0.14 | `4be9d229fc9fc2cd11094ff6c486c7bc775c0cfc8b3faf68d250ed1f8183392a` | NO-PASS (Claude) |
| 0.15 (0.13 plus the image) | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` | Drafted by Codex. Claude's review: PASS as a basis for staged work only, no D4 ratification (review lines 5, 12) |

No owner record ratifies M1–M9 as a whole. The closure status of 24 December found none either (line 139).

### 1.4 Contradictions and gaps

1. **X10 against D4 §5.4, after a process death (SERIOUS CHALLENGE F-S1-04, open).** See section 3.
2. **D4 §20 has no `upgrade` command.** The owner directed it, the code has it and the W-21 test expects it. Ten more commands of that test are also missing from §20: `save-checkpoint`, `record-coordination`, `close-coordination`, `lift-suppression`, `evidence`, `expand`, `set-scope-config`, `add-restriction-tag`, `ping`, `keys`. X23 asks that the command inventory match D4.
3. **D4 has no schema-version table.** X23 inspects "the schema-version table", and C-5.4-1 wants READ, MIGRATE or REJECT for each older version. D4 states only the principle.
4. **"Roll back" is unclear.** T16(a) and V-54 say "resume; roll back". D4 §5.4 describes only the rollback of an interrupted batch, no step back to an older schema. The tests use that reading.
5. **The image route is ratified, but D4 0.85 does not mention it.** D4 0.85 was ratified a week later, and its §5.4 equals that of 0.77. A smaller path needs the owner to limit D3 0.3 explicitly.
6. **Old bindings.** 0.15, 0.28 and 0.42 bind D4 0.77 and evidence 1.79, both replaced since. The text of §5.4 did not change.
7. **The code's own texts disagree.** `src/upms/README.md` line 1138 and the CLI help (`cli.py` line 519) say the command migrates or resumes. The code refuses. The confirmation flag `--confirm-offline-pilot` of drafts 0.13 and 0.15 is not in the code.

## 2. M8, M9 and the recovery profile

| Item | What it is | What it lacks | Who acts |
|---|---|---|---|
| **M8** (0.13, line 130) | The operator's procedure. One supervised host. Stop `upmsd`, workers, backups and clients, and everything that restarts them; stop PostgreSQL; keep the standard storage layout; upgrade; only then start the new build | A ratified text. The operator's confirmation in the code. A test of the whole procedure with a real migration | D4 author writes, outside review, owner ratifies |
| **M9** (0.13, line 136) | The maintenance server never waits for a standby. An instance with a synchronous standby is refused. So the optional online-replica mode has no upgrade path; archive-only mode is not affected | Only a ratified text. The refusal is in the code (`upgrade.py`, `Server.admit`) and has tests | as M8 |
| **Recovery profile** (0.13 M7; 0.15, "M2 and M8", line 36) | A versioned list that says for which exact case an upgrade is safe to undo: configuration, program digests, the ordered steps, every state between them, readers, storage, faults tested. The first would cover schema 44 to 45 only | Everything that would make one valid; **none exists** | see below |

What the profile route still needs, by the gates of 0.15 (lines 75–81):

- **Gate A** (old state measured, roles, erased data): full qualification is open.
- **Gate B** (encrypted custody): texts ratified and much code written, but installed READER and full verifier restore are held. OD-5 (how two seal records are read) was still open on 20 December; I found no later decision.
- **Gate C** (real migration, failed-source reader, sealed copy, corrected build, exchange, credentials): not reachable from the command.
- **Gate D** (full campaigns and the operator text): not started, as far as I found.
- After that: ratification in D4 and evidence, then the owner's authorization of one exact profile.

## 3. The five test rows

| Row | What it asks | What exists | What blocks it |
|---|---|---|---|
| **T16(a)** | Interrupt a migration mid-batch; resume; roll back. History, restrictions and tombstones stay; an unknown version is rejected | `tests/test_migrate.py` (`UnknownVersion`, `BatchedResume`, `DdlAtomic`) and `tests/test_upgrade_matrix_db.py` (four older parents; killed inside steps 41, 43, 44, 45). All call the migrator directly. Closure report 4 records 19 passed, together with the credential tests | **Rule:** what an owner-run upgrade is, and the meaning of "roll back". **Code:** the command never migrates. Not covered: a killed server or machine, and an interrupted catalogue rewrite (steps 32, 40) |
| **V-54** | A barrier set before the interruption still blocks after resume and rollback | `test_V54_barrier_survives_aborted_migration_and_resume` (`tests/test_increment16c6c_db.py` line 842). It uses an invented batched step and an in-process instance | As T16(a). No product step is batched, so the case can only use an invented one |
| **X10** | Between log entry and commit: narrow the grant, delete the target, install an unsupported schema. Each gives a durable `void`, a stored answer to a retry, and no effect in a restore | All three causes in one living process (same file, lines 1119, 2298). Grant and target after a process death (line 2569). Refused start with an unknown schema (line 2633), which says it is no evidence for X10 | **Rule only:** F-S1-04, below. It does not need the upgrade path |
| **X23** | Structure matches D4, including the schema-version table and the command inventory | Many `test_X23_*` tests. The recorded registry is compared with the code, not with D4 | **Text only:** D4 has no such table, no `upgrade` in §20, and no words on the worker's read access to the registry (migration 45) |
| **W-21** | Sharing, import, export, groups, team overviews and deletion markers are not exposed | `tests/test_increment16c6c.py` line 153 checks the exact command set and the tool names | **Almost nothing.** The row itself does not depend on migration. Only the test's exact list contains `upgrade` |

**My reading, for the lead to check:** the text of T16(a) and V-54 asks about an interrupted migration, not about the production command. The demand to go through the command comes from the reviews of the drafts and the closure ledger, not from evidence 1.89. The small rule set could state this openly. It would not remove the need to test the command itself.

**F-S1-04 in detail.** Sol confirmed it as a SERIOUS CHALLENGE (`UPMS_Increment_16c_Closure_Tests_1_Sol_Review_2026-12-24.md`, line 11). Its recheck keeps the schema cut open.

- A correction is in the log and `upmsd` dies. An unknown schema version is then found at the start.
- D4 §5.4 refuses the start. So nothing can write the `void` that X10 asks for.
- When a fitting schema was back, the next start **committed** the entry. This was seen in the reviewer's extension of the test and in the implementer's throwaway probe.
- That result follows D4 §14.2 (line 742): an undecided entry is decided against the state at that start. So D4 already has an answer. It is X10's expected `void` that does not fit it.
- Missing: one sentence in D4 that says this for a refused start, and a changed X10 row.

## 4. What an ordinary owner-run upgrade does today

From `cli.py` lines 639–670 and `upgrade.py` lines 471–502 and 738–825. I read the code; I did not run it.

1. The owner stops `upmsd`, workers and PostgreSQL, and runs `upms --config <file> upgrade`.
2. If the instance is enrolled in Gate B, another route starts. It prepares and takes an inventory over several runs, then refuses at READER. The rest of this list is for an instance that is not enrolled.
3. It takes the cutover lock and the runtime lock, or refuses `instance_busy`. It refuses if private restore or custody files are present.
4. It checks the stopped cluster: identity, no running server, no synchronous standby, no WAL archiving, preloaded code or extra tablespaces, a usable socket path. Each failure is a typed refusal.
5. It looks for an earlier launch record. A record in phase `migration_started` is refused. The ordinary command itself never writes that phase.
6. It writes a synced launch record with phase `prepared`. From here `upmsd` refuses to serve.
7. It starts PostgreSQL as its own child on a private socket, open to the bootstrap administrator only.
8. It reads the registry in a read-only transaction. Unknown, changed or missing registry: typed refusal.
9. **A pending migration stops here:** `schema_unsupported` with `reason=recovery_profile_unavailable`, exit code 3. The child is stopped, private files and the record are removed. The database is not migrated. By the code, the old build can start again.
10. Only if the schema is already current does it go on: check again, stop, clean up, remove the record, and print `applied: []`.

The working migrator is `db/migrate.py`. The upgrade command never calls it. `init` and the restore and archive paths do.

**The route that works across versions today:** `restore.py` (`_schema_admissible`, `_load`; reading I-41) loads an ordinary archive of an older known schema into a new cluster at the current schema, if all later steps are plain SQL. Its limits are under B in section 5.

## 5. My proposal: the smallest safe rule set (not reviewed, not accepted)

Scope: one user, one host, archive-only, supervised.

### A. One transaction, in place (recommended)

The basis: from schema 40 (complete), the pending steps 41, 43, 44 and 45 are plain SQL (`ddl`) steps without work outside a transaction. All of them can then be one batch in the sense of D4 §5.4. Either the whole upgrade is committed or none of it.

| # | Rule |
|---|---|
| R1 | Offline and supervised (M8 without the image parts). Everything that can write is stopped, and the operator confirms it. A synchronous standby is refused (M9) |
| R2 | Keep today's admission: locks, checks of the stopped cluster, launch record, private child server |
| R3 | Admit only a plan whose steps are all plain SQL with no work outside the transaction. Refuse any other plan before writing. Older sources use archive and restore |
| R4 | Refuse unless a verified ordinary archive covers the present state, no log entry is undecided, and no purge or restore is pending. To clear these, start and stop the old build normally |
| R5 | Record `migration_started`. Then, in one transaction: run all steps, write their registry rows, and compare IDs, permissions, controls, history, tombstones and barriers with the state before. Commit only if all agree |
| R6 | After a crash, read the registry before anything else. Exactly the old one: nothing happened; retry, or retire the record and keep the old build. Exactly the new one: validate and publish. Anything else: stay closed |
| R7 | No step back after the commit. A fault found later is repaired by a corrected build, or by restoring an archive |
| R8 | Take a new verified archive before normal use continues |

How this meets the ratified text: the comparison before the commit is the staged validation; the commit is the atomic publication; PostgreSQL's own rollback is the interruption recovery. The direction to refuse intermediate states is met, because none is ever committed.

**Gives up:** an exact way back to the state before the upgrade once the transaction is committed. Upgrades from schemas older than 40. Any future batched step, until it gets its own rule.

**Not proven:** the steps have run one transaction each, never all in one. Time, locks and disk use on a full-size store are unmeasured. R4 to R6 are not in the code.

### B. Archive and restore as the only upgrade route

Take a verified archive with the old build, restore it with the new build, keep the old instance until the owner retires it. The command keeps refusing.

**Gives:** almost no new code, an untouched original, and older sources than A, as long as their recorded steps have the same digests.

**Gives up:** an exact copy. The restore replaces the credentials, and D3 0.3 records three complete results and three key rows lost in its test with archive and replay (line 24). By reading, the new build cannot take the closing guard archive of a stopped old-schema instance, so an in-place replacement would refuse; I found no test of this. On a separate target the latest position is unproven and the owner must acknowledge that. It also needs room for a second instance.

A raw file copy as a third way is not compared: D3 0.3 already rejected it, because it can copy erased content that is still on the disk (line 36).

### What A needs from the long Gate B machinery

| Part | Needed by A? |
|---|---|
| Runtime and cutover locks, pinned cluster, private child server, launch record (built before Gate B) | Yes |
| Ordinary archive with its verification (built before Gate B) | Yes |
| Recovery image, its signature and encryption; encrypted scratch volumes, ledger, nonces | No |
| READER, verifier restore, separate helper processes and their containment | No |
| Reader of a failed source, sealed forensic copy, corrected-build recovery, exchange of directories | No: a failed transaction leaves the old state |
| Capacity model of Gate B | No; but a simple check of free disk space is needed |
| Refusal of an instance enrolled in Gate B | Yes, stays as it is |

### The rule for F-S1-04 (needed with A or B)

- A start refused for its schema decides nothing and writes nothing. The entry stays undecided.
- The next start by a fitting build decides it by D4 §14.2 against the state then: commit, or a typed `void`.
- X10's schema cut then has two cases. A schema change found while `upmsd` lives gives the `void`. After a process death, the expected result is: refusal, then the decision, the stored retry answer, and a restore that agrees with it.

## 6. Decisions

### 6.1 For the owner

**1. Is there an instance with data you want to keep, on an older schema?**
- Yes: its exact schema decides whether A covers it. One early development version cannot be upgraded at all (F-CT4-01).
- No: nothing is urgent, and the rules can be tested on throwaway instances.
- No recommendation; I found no record of such an instance.

**2. How should an instance move to a newer schema in this slice?**
- (a) *In place, in one transaction (A).* Simple and testable soon. After the commit there is no exact way back.
- (b) *Only by archive and restore (B).* Very little new code. New credentials, and some stored results may be lost.
- (c) *Finish the ratified recovery image.* An exact way back. Gates A to D and a profile stay ahead, and the first profile covers one step only.
- (d) *Keep refusing for now.* Safe. But then new versions of UPMS cannot open an old instance directly, and T16(a) and V-54 need a ruling that tests of the migrator are enough.
- **Recommendation: (a)**, with (b) as the stated fallback for older sources.

**3. If (a) or (b): may the ratified recovery image and the directions of 14 December be set aside for such upgrades?**
- Yes: D3 0.3 stays ratified, but applies only to plans that need several commits. The refusal ends for one-transaction plans, once the code is reviewed.
- No: only (c) or (d) remains possible.
- **Recommendation: yes.** Without this, a smaller rule set contradicts ratified text.

**4. If yes: what happens to the open Gate B work?**
- Pause it: the code stays, keeps refusing, and is not a condition for closing 16c.
- Continue it beside the small path: an exact way back later, at the cost of the remaining gates.
- Remove it: less code to maintain, but the work is lost if a multi-step upgrade comes.
- **Recommendation: pause.**

**5. A correction was accepted into the log, UPMS died, and the next start was refused because of the schema. What should happen to it once a fitting version runs?**
- Decide it then, by the normal checks: it is applied if it is still valid. This is what D4 §14.2 says and the code does.
- Always void it: the user must repeat it. This needs a new rule and new code.
- **Recommendation: decide it then**, and change X10 to match.

**6. Should D4 §20 list the commands that exist, `upgrade` included?**
- Yes: the text catches up with the product, and X23 can be judged against it.
- No: eleven commands stay outside the specification, or must be removed.
- **Recommendation: yes**, in the same amendment.

The final amendment of D4 and evidence, and any later acceptance of code, also need the owner's own ratification.

### 6.2 The lead can settle without the owner

- Wording of the amendment, including a schema-version table made from the existing steps, and the worker's registry access.
- The stated meaning of "roll back" as rollback of the interrupted batch, in the draft; it binds with the ratification.
- How to split the seven proposed clauses of 0.13 (C-5.4-5 to -11) and which the small path needs.
- Refusal names, the form of the operator's confirmation, and how "nothing undecided" and "archive is current" are checked.
- Tests: all steps in one transaction; a kill before and after the commit; a killed server; a failed comparison; a refused plan; the way back to the old build after a refusal; the mutants of T16(a) and V-54.
- Correcting the README, the help text and the module text that still follow 0.4.
- Separating W-21 and X10 from the group "waits for migration": X10 waits only for question 5, W-21 only for question 6.
- The outside review. An author cannot accept this text, and a Claude review is not independent of it.

## 7. Not read, not settled, and required statements

**Not read:** the bodies of drafts 0.2, 0.3, 0.5 to 0.12, and 0.16 to 0.41, except by search; most Gate B texts and code; logs of the test suite and of the mutants; most of D4 outside §§1.2, 5, 14, 18 and 20; the bodies of D1 1.22 and D2 1.18.

**Not settled:** whether a real older instance exists; whether OD-5 was decided after 20 December; whether the owner's choice of 0.4 is recorded elsewhere; whether an in-place restore works when old and new builds are mixed; whether another D4 section allows the ten commands under other names (I searched for the command names only).

**Material findings:** the seven points of 1.4; the undecided entry is already covered by D4 §14.2 (section 3); the rows T16(a) and V-54 do not name the production command (section 3). I launched no agents.

**Realized results:** I produced and ran none, and prepared no gate evidence. I read others' reports of test results. Null envelope: examined were the documents, code and tests cited here; not examined were raw logs and whether the reported runs are correct. I found no other material finding in what I examined.

**Variants:** two designs (A and B) compared on paper, after reading the image route as the reference. Criteria: safety after an interruption, what is lost, size of the new machinery, fit to core §9.6. No runs and no data. I dropped a third idea, migrating a full copy and swapping it in, in favour of B, because D3 0.3 rejects raw copies.

**D1/D2:** no conclusion here rests on accepted D1 or D2 authority, so I did not search for tensions against it. The one open challenge I relied on is F-S1-04. It concerns D4 and evidence, was asserted by Codex Sol (AI) after a Claude implementer reported it, and is open.
