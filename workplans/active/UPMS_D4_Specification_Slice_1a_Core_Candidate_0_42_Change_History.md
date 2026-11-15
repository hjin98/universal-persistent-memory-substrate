# UPMS D4 Specification, Change Map (Candidate 0.41 → 0.42)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.42 realizes optional backup: owner decisions D-163 and D-164, as core candidate 6.29 §12.7 with retrieval annex 6.28 states them, which Astra passed in `UPMS_Core_6_29_Astra_Review.md`. It is **conditional on the owner's ratification of core 6.29 and annex 6.28**; until then, D4 0.41 governs.

What it adds:
- the backup configuration and the effective mode;
- the archive format, its cut, keys, manifest and outer signature;
- local, remote (rclone) and declared targets, with verify-then-replace;
- single and dated copy policies with an inventory;
- triggers and the protection statement;
- the recovery log's off-site copy and outage rule, only while the online replica is enabled;
- restore from an archive, with proof, acknowledgment and containment (§14.6);
- the deletion states `managed_complete` and `complete`, with copy exits, attestation and the unresolved-copy entry;
- configuration, errors, command line, inspection, initial defaults, readings and reopen triggers.

Astra's nonblocking F629-01 is carried into the evidence specification (CASE BK-5). Every other rule of 0.41 is kept. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_41.md` | `302bc3e637fe27e479be60d5bcf8072a609268b1b76de8a1c5b46a44135d64e0` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_42.md` | `ed6c5fad9405f24ef5be70a0242f49f7b823e4ea6eeb64ed5b3db6931fdbd4cd` |

## Edits

### 0.42.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.41
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.42
````

### 0.42.2 kind: revision 0.42

Was:

````text
Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_41_Change_History.md`.
````

Now:

````text
**Revision 0.42** realizes optional backup (owner decisions D-163 and D-164; core candidate 6.29 §12.7 with retrieval annex 6.28, passed by Astra in `UPMS_Core_6_29_Astra_Review.md`). It adds §14.5 (archives, targets, copy policy, triggers, the protection statement) and §14.6 (containment after an unproven restore). The online replica becomes optional, and §14.2's off-site step applies only while it is enabled. §14.4 gains the archive restore path, and deletion gains `managed_complete`. **It is conditional on the owner's ratification of core 6.29 and annex 6.28;** until then D4 0.41 governs. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_42_Change_History.md`.
````

### 0.42.3 date

Was:

````text
**Date:** 9 November 2026
````

Now:

````text
**Date:** 15 November 2026
````

### 0.42.4 author: 0.42

Was:

````text
revision 0.39 after the owner's answer "Yes, draft them" (9 November 2026), recorded as D-154.
````

Now:

````text
revision 0.39 after the owner's answer "Yes, draft them" (9 November 2026), recorded as D-154; revision 0.42 under the owner's instruction "Continue working with codex autonomously. Leave questions that you cannot decide to me in the end" (15 November 2026), realizing D-163 and D-164.
````

### 0.42.5 parents: 0.42

Was:

````text
D-154 and D-155 (`UPMS_Owner_Decisions_Retrieval_Design_2026-11-09.md`) for revision 0.39.
````

Now:

````text
D-154 and D-155 (`UPMS_Owner_Decisions_Retrieval_Design_2026-11-09.md`) for revision 0.39. **For revision 0.42:** core candidate 6.29 with retrieval annex 6.28 (technical PASS; not yet ratified, and this revision is conditional on their ratification) and D-163 and D-164 (`UPMS_Owner_Decisions_Optional_Backup_2026-11-15.md`).
````

### 0.42.6 bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_47.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_43.md` (the acceptance evidence).
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_48.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_44.md` (the acceptance evidence).
````

### 0.42.7 how to read: core 6.29

Was:

````text
**How to read this text.** "Core §n" is core 6.25,
````

Now:

````text
**How to read this text.** "Core §n" is core 6.25, except that core §12.7 and the backup, restore and deletion rules of core §§12.4, 13 and 14.2 are core 6.29's,
````

### 0.42.8 terms: fault class and backup terms

Was:

````text
| **Fault class** | One of: process failure; loss of the primary node; loss of the primary site; logical corruption or operator error. Each has its own recovery contract (§14.3) |
````

Now:

````text
| **Fault class** | One of: process failure; loss of the primary node; loss of the primary site; logical corruption or operator error. Each has its own recovery contract (§14.3), which depends on the effective backup mode (§14.5) |
| **Archive** | A compressed, encrypted and signed file holding the instance at one cut (§14.5; core 6.29 §12.7) |
| **Target** | Where archives are written: `local`, `declared_off_machine` or `remote` (§14.5) |
| **Effective mode** | `replica`, `archive` or `none`, derived from the backup configuration (§14.5) |
| **Protection statement** | What the instance would lose if this machine were lost, computed from the configuration and the inventory (§14.5) |
| **Unproven interval** | After a restore from an archive that cannot prove the latest recovery-log position: the time after the archive's cut (§14.4) |
| **Containment** | The state of every scope after an acknowledged unproven restore until its restore review (§14.6) |
| **Unresolved-copy entry** | A restore's statement that archives may have been written after its cut to targets the restored inventory does not know (§14.5) |
````

### 0.42.9 processes: upms-backup

Was:

````text
| `upms` | Front end for the owner's direct entry | Nothing durable | `upmsd` socket |
````

Now:

````text
| `upms` | Front end for the owner's direct entry | Nothing durable | `upmsd` socket |
| `upms-backup` | Backup transfer | Target credentials (rclone configuration) and nothing durable of the memory | Receives sealed archives from `upmsd` over the socket and writes them to remote targets; reports outcomes to `upmsd`. It never receives plaintext or key material |
````

### 0.42.10 processes: one trust boundary

Was:

````text
All four are one codebase and one trust boundary on the owner's host
````

Now:

````text
All five are one codebase and one trust boundary on the owner's host
````

### 0.42.11 trust boundaries: targets

Was:

````text
| Processors | Only processors bound in the scope's configuration receive content (core §7.4). The profile binds local processors only |
````

Now:

````text
| Processors | Only processors bound in the scope's configuration receive content (core §7.4). The profile binds local processors only |
| Backup targets | `upms-backup` holds the target credentials in its own directory (mode 0600), outside the data directory and never in an archive. A target receives only the signed ciphertext and a name made of the instance identity and the time (§14.5). `upms_backup` (replication) is used only while the online replica is enabled |
````

### 0.42.12 tables: control kinds

Was:

````text
`control_kind` (`correction`, `suppression`, `redaction`, `deletion_request`, `scope_config`, `permission_revision`, `restore`)
````

Now:

````text
`control_kind` (`correction`, `suppression`, `redaction`, `deletion_request`, `scope_config`, `permission_revision`, `restore`, `backup_config`, `restore_review`, `attestation`)
````

### 0.42.13 tables: scope containment

Was:

````text
| `scope` | `scope_id` | `scope_type` (`personal`), `owner`, `parent?`, `config_revision` | One personal scope per user in this slice |
````

Now:

````text
| `scope` | `scope_id` | `scope_type` (`personal`), `owner`, `parent?`, `config_revision`, `containment?` (a restore identity, §14.6) | One personal scope per user in this slice |
````

### 0.42.14 tables: tombstone

Was:

````text
| No payload; kept while any compatible backup could reintroduce the target (core §14.2) |
````

Now:

````text
| No payload; kept while any compatible backup could reintroduce the target, and for the life of the instance once archives have been enabled (core 6.29 §14.2) |
````

### 0.42.15 tables: restore record and backup tables

Was:

````text
| `restore_record` | `restore_id` | `fault_class`, `backup_position`, `log_position_applied`, `gap_interval`, `missing_references[]` | §14.4 |
| `backup_inventory` | `backup_id` | `kind` (`base`, `wal_segment`, `payload_snapshot`, `key_inventory_snapshot`), `covered_positions`, `location`, `rotation_due` | Read by deletion status (§12.6) |
````

Now:

````text
| `restore_record` | `restore_id` | `fault_class`, `archive_id?`, `backup_position`, `log_position_applied`, `proof` (`proven`, `unproven_acknowledged`), `gap_interval`, `unproven_interval?`, `acknowledged_at?`, `missing_references[]` | §14.4 |
| `backup_inventory` | `backup_id` | `kind` (`base`, `wal_segment`, `payload_snapshot`, `key_inventory_snapshot`, `archive`), `covered_positions` (for an archive, its cut), `target?`, `name?`, `location`, `state` (§14.5 for archives), `exit_basis?` (`verified_removal`, `replaced`, `expired_by_provider_policy`, `attested`), `rotation_due` | Read by deletion status (§12.6) |
| `backup_config` | `revision_no` | `replica_enabled`, `targets[]` (`target_id`, `class`, `policy`, `keep_latest?`, `schedule`, `retention`, `locator` with no credential), `recovery_public_key`, `signing_public_key` | Changed only by the tenant owner by direct entry (§17); written to the recovery log |
| `unresolved_copy` | `restore_id` | `archive_time`, `state` (`open`, `reconciled`, `attested_none`), `named_targets[]` | §14.5; payload-free |
````

### 0.42.16 deletion: lifecycle

Was:

````text
**Lifecycle** (core §12.4): `requested → serving_blocked → purging → purged_live → complete` (preceded by `scheduled` for bulk deletions), with `purge_failed` on any failed surface or missed target.
````

Now:

````text
**Lifecycle** (core 6.29 §12.4): `requested → serving_blocked → purging → purged_live → managed_complete → complete` (preceded by `scheduled` for bulk deletions), with `purge_failed` on any failed surface or missed target.
````

### 0.42.17 deletion: surfaces

Was:

````text
payload object on the primary **and on the secondary's payload mirror**, and staging copies on both;
````

Now:

````text
payload object on the primary and, while the online replica is enabled, **on the secondary's payload mirror**, and staging copies on each;
````

### 0.42.18 deletion: backups and archive copies

Was:

````text
the standby database (purged once its replay position passes the purge commits); content-free logs (none hold payload by configuration); backups (listed with their rotation dates); content released outside UPMS (the release records that sent it, by session). `purged_live` requires evidence for every live surface on both nodes (core §12.3, "replicas").
````

Now:

````text
the standby database while the replica is enabled (purged once its replay position passes the purge commits); content-free logs (none hold payload by configuration); backups (listed with their rotation dates); **archive copies**: every `backup_inventory` archive row whose cut lies after the unit's creation, with its state and how it leaves (§14.5); the open **unresolved-copy entries** of restores after which the unit existed; content released outside UPMS (the release records that sent it, by session). `purged_live` requires evidence for every live surface on every enabled node (core §12.3, "replicas").

**Completion** (core 6.29 §12.7). The deletion becomes `managed_complete` when every listed backup and archive copy has an exit basis (`replaced` or `verified_removal`; `expired_by_provider_policy`, shown as "expired by the provider's stated policy, not verified"; or `attested`, after `upms deletion attest-copy ⟨deletion_id⟩ ⟨copy⟩`) and no unresolved-copy entry it depends on is open. It becomes `complete` in one of two ways:
- no archive was written while the content existed;
- the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no copy made outside UPMS's targets remains.

Until then, `deletion_status` carries the line "copies of archives made outside UPMS's targets may still hold it". Each attestation is an `attestation` log entry naming the deletion and the copy, with no payload.
````

### 0.42.19 deletion: status fields

Was:

````text
`deletion_status{deletion_id}` returns the state, every surface's state and evidence, the backups awaiting rotation,
````

Now:

````text
`deletion_status{deletion_id}` returns the state, every surface's state and evidence, the backups awaiting rotation, the archive copies with their states and exit bases, the open unresolved-copy entries, the attestations,
````

### 0.42.20 recovery log: new kinds

Was:

````text
| `restore` | Restore record identity, positions |
````

Now:

````text
| `restore` | Restore record identity, positions, `proof` |
| `backup_config` | Revision number, the complete configuration of §5.2 (no credentials) |
| `archive_copy` | Archive identity, target identity, name, cut, state, time |
| `restore_review` | Scope identity, restore identity, the revisions the review committed |
| `attestation` | Subject (`deletion` and copy, deletion and outside copies, or `unresolved_copy`), restore or deletion identity, time |
````

### 0.42.21 log first: off-site step conditional

Was:

````text
2. **Append** it to the local log and `fsync`, then send it to the off-site copy, which appends it at the same position idempotently and acknowledges after durability.
````

Now:

````text
2. **Append** it to the local log and `fsync`, then, while the online replica is enabled (§14.5), send it to the off-site copy, which appends it at the same position idempotently and acknowledges after durability.
````

### 0.42.22 log first: resolved

Was:

````text
An operation entry is **resolved** when a decision entry for it is durable in both copies.
````

Now:

````text
An operation entry is **resolved** when a decision entry for it is durable in every enabled copy: the local log, and the off-site copy while the online replica is enabled.
````

### 0.42.23 log first: outage

Was:

````text
**Outage of the log copy.** If the off-site copy does not acknowledge within 5 s at step 2 or step 4,
````

Now:

````text
**Outage of the log copy** (while the online replica is enabled). The owner may disable the replica, which completes pending entries with local durability (§14.5). If the off-site copy does not acknowledge within 5 s at step 2 or step 4,
````

### 0.42.24 log first: start-up copies

Was:

````text
At start, before serving: (a) the two copies are reconciled
````

Now:

````text
At start, before serving (with one copy, (a) and (b) apply to the local log alone): (a) the two copies are reconciled
````

### 0.42.25 fault classes: by mode

Was:

````text
| Loss of the primary node | No loss of acknowledged commits | Requires a **data replica** on another node: a synchronous PostgreSQL standby and the payload mirror; the off-site **log copy**, as a **separate service** with its own endpoint; and a copy of the **KMS state** (scope wrapping keys and their versions, and the log key), made durable before any new or rotated key is used (§15). Without them, the profile cannot claim this row (§24 reading R-10) |
| Loss of the primary site | Canonical RPO ≤ 15 min, log RPO 0, RTO ≤ 4 h | The secondary node off site; base backups and write-ahead-log archive copied to it |
````

Now:

````text
| Loss of the primary node, online replica enabled | No loss of acknowledged commits | Requires a **data replica** on another node: a synchronous PostgreSQL standby and the payload mirror; the off-site **log copy**, as a **separate service** with its own endpoint; and a copy of the **KMS state** (scope wrapping keys and their versions, and the log key), made durable before any new or rotated key is used (§15). Without them, the profile cannot claim this row (§24 reading R-10) |
| Loss of the primary site, online replica enabled | Canonical RPO ≤ 15 min, log RPO 0, RTO ≤ 4 h | The secondary node off site; base backups and write-ahead-log archive copied to it |
| Loss of this machine, archives only | Recovery up to the newest verified off-machine archive (core 6.29 §12.7, §14.2) | A restore from that archive (§14.4); unproven unless a log copy newer than the archive survives, and then opened only on the owner's acknowledgment, under containment (§14.6) |
| Loss of this machine, no off-machine method | None (core 6.29 §12.7) | The protection statement says so, and the status warns (§14.5) |
````

### 0.42.26 fault classes: corruption

Was:

````text
| Logical corruption or operator error | Restore to a point, then the log | Base backups daily and write-ahead-log archiving (`archive_timeout = 60 s`), encrypted before leaving the host; payload snapshots and key-inventory snapshots with matching positions; rotation within 7 days (core §14.2) |
````

Now:

````text
| Logical corruption or operator error | Restore to a point, then the log | Base backups daily and write-ahead-log archiving (`archive_timeout = 60 s`), encrypted before leaving the host; payload snapshots and key-inventory snapshots with matching positions; rotation within 7 days (core §14.2). Without the online replica: a restore from a local or off-machine archive, with the surviving local log, which proves the latest position |
````

### 0.42.27 restore: command and archive step

Was:

````text
`upms restore --fault-class <class> [--from <backup>]`:
1. **Node or site loss:** promote the secondary's standby; its payload mirror and log copy are the recovery state. **Corruption:** restore the base backup and write-ahead logs to a chosen recovery cut, with the payload and key-inventory snapshots of that cut.
````

Now:

````text
`upms restore --fault-class <class> [--from <backup>]`, or `upms restore --archive <path | remote:path> --recovery-key <file> --kit <file>`:
1. **Node or site loss:** promote the secondary's standby; its payload mirror and log copy are the recovery state. **Corruption:** restore the base backup and write-ahead logs to a chosen recovery cut, with the payload and key-inventory snapshots of that cut. **Archive:**
   - Verify the outer signature against the kit's signing public key (`archive_signature_invalid` otherwise).
   - Decrypt with the recovery private key (`recovery_key_mismatch` otherwise), and check each part's digest.
   - Load the database part, the payloads and the keys into a fresh instance. The recovery private key is used for this restore only and is never stored.
   - Over a live instance whose positions are later than the archive's, this needs the owner's confirmation, and a local archive of the live instance is written first.
   - Every archive restore writes an unresolved-copy entry (§14.5).
````

### 0.42.28 restore: proof

Was:

````text
2. Fetch the off-site recovery log, verify its chain and **prove that it holds the latest position** (the off-site head's authenticated position). If it cannot, the instance stays closed: no serving and no derivation (core §12.4, §13, T13).
````

Now:

````text
2. **Prove the latest position.** Gather every available recovery-log copy: the off-site copy, the surviving local log and the archive's log. Verify their chains, and **prove that one holds the latest position**:
   - The off-site head proves it only if the log's `backup_config` entries show the replica enabled without interruption up to that head.
   - A surviving local log proves it as the writer's own copy.
   - An archive's log alone never proves it.

   If nothing proves it, the instance stays closed: no serving and no derivation (core §12.4, §13, T13), and `upms status` shows `restore_unproven{restore_id, interval}`. For an archive restore the owner may run `upms restore acknowledge-unproven ⟨restore_id⟩`, after being shown core 6.29 §12.7's warning that deleted content may return and restrictions may be lost. Step 3 then runs with the latest available log, and the instance opens under containment (§14.6).
````

### 0.42.29 restore: record

Was:

````text
4. Commit a **restore record** naming the fault class, the cut and the log position applied.
````

Now:

````text
4. Commit a **restore record** naming the fault class, the archive if any, the cut, the log position applied and the proof (`proven` or `unproven_acknowledged`, with the unproven interval). After an unproven restore, the restore line reads "records committed after ⟨archive time⟩ may be missing, including deletions, restrictive controls and objections (restore ⟨id⟩)".
````

### 0.42.30 restore: service order

Was:

````text
5. Serve in R12's order: the fidelity plane with the log proven, then E0;
````

Now:

````text
5. Serve in R12's order: the fidelity plane with the log proven, or acknowledged unproven under containment (§14.6), then E0;
````

### 0.42.31 restore: resurrection

Was:

````text
Deleted content is never resurrected: a restored payload whose unit has a tombstone is purged before serving, and identity reuse is impossible (§5.1).
````

Now:

````text
Deleted content is never resurrected **by what the applied log holds**: a restored payload whose unit has a tombstone is purged before serving, and identity reuse is impossible (§5.1). After an unproven restore, content deleted inside the unproven interval may return; the owner is told so before acknowledging (core 6.29 §12.7).

### 14.5 Backup methods, archives and targets (Contract; formats and tools initial defaults; core 6.29 §12.7, D-163, D-164)

**Configuration and effective mode.** The backup configuration is a `backup_config` revision (§5.2), and each revision is written to the recovery log (§14.1). It holds:
- whether the online replica is enabled;
- the archive targets, each with a class (`local`, `declared_off_machine` or `remote`), a copy policy (`single`, or `dated` with `keep_latest` N ≥ 1), a schedule, and the provider's retention statement (a duration or `unknown`; profile);
- the recovery public key, and the public half of the archive signing key (§15).

Only the tenant owner changes it, by direct entry in administrator mode (§17, §20).

The **effective mode** is `replica` when the online replica is enabled, `archive` when only archive targets are, and `none` otherwise.

Disabling the replica is accepted during an outage. Its `backup_config` entry is appended to the local log first, ahead of the queued log-writing operations. Those operations then complete with local durability (§14.2), and the protection statement weakens at that position. Re-enabling starts resynchronization: the standby and the payload mirror catch up and the off-site log copy receives every entry it lacks. The statement returns to `replica` only when resynchronization completes.

**Archive content and cut.** `upmsd`'s archive writer builds each archive in five steps:
1. **Database.** It opens a repeatable-read transaction on the canonical database and exports its snapshot; the last commit position visible to that snapshot is the archive's **cut** `c`. The database part is a logical dump of every canonical table at that snapshot, sealed tables included, with the schema versions. Serving-plane tables are left out and are rebuilt after restore (§9.5).
2. **Payloads.** It copies every payload object referenced by a row in the snapshot. Objects are immutable (§8.2), so a later copy reads the same bytes.
3. **Keys.** It exports the key state: every scope key version that protects a unit in the snapshot, the log key, and the key inventory at `c`, all wrapped under the archive's content key.
4. **Log.** It copies the recovery log from its first entry up to its head, read after steps 1 to 3. Entries after `c` are decided at restore by §14.4 step 3, so a longer log is harmless.
5. **Configuration.** It adds the configuration revisions and the instance identity.

The parts form one tar stream of `manifest.json`, `db/`, `payloads/`, `keys/`, `log/` and `config/`. It is compressed, then encrypted to the recovery public key (§22).
- **Manifest.** It is inside the encryption. It names the instance, the archive identity, the cut, the first and last log positions included, the schema versions, each part's SHA-256 digest, the creation time, the effective mode and the targets known at `c`.
- **Outer signature.** The archive signing key (§15) signs the ciphertext's SHA-256 and the archive identity, so a target or a provider cannot substitute or alter an archive undetected.
- **Staging.** The archive is staged inside the instance's allocation. If staging would breach the disk reserve (§16), archiving fails with `archive_failed{disk_reserve}` and no record changes.

Archiving holds no canonical lock beyond the snapshot and never blocks a commit.

**Targets.** One archive is written to every target that is due:
- **`local`:** a directory. The archive is written as `⟨name⟩.partial-⟨archive_id⟩` and fsynced, then read back and checked for size and SHA-256. It is then renamed atomically over the final name, and the directory is fsynced.
- **`remote`:** a storage remote reached through rclone (§22), which the owner configures and signs in to. Its configuration file lives in `upms-backup`'s private directory (mode 0600), never in the data directory, an archive, an export, a log or the repository.
  - The archive is uploaded as `⟨name⟩.partial-⟨archive_id⟩`.
  - It is verified with the provider's hash when the provider offers the same algorithm, and otherwise by downloading and hashing it.
  - It is then moved server-side to the final name.
  - On a backend that cannot replace a file atomically, the verified temporary copy stays until the final name holds it. Restore discovery accepts either name once the signature verifies.
- **`declared_off_machine`:** a local directory that the owner declares a sync client uploads. It is written and verified as `local`, and it counts as **declared**, never as verified off-machine.

The final name is `upms-⟨instance⟩.upmsarc` under the single policy, and `upms-⟨instance⟩-⟨UTC yyyymmddThhmmssZ⟩.upmsarc` under the dated policy. A name carries nothing else.

**Copy policy and inventory.**
- **Single:** the verified new archive replaces the previous one.
- **Dated:** after the new archive is verified, the oldest copies beyond `keep_latest` are deleted, and each deletion is verified by listing.

Every write, verification, replacement, removal and failure is an `archive_copy` log entry (§14.1) and a `backup_inventory` row (§5.2). The row's states are `staged`, `verified`, `current`, `replaced`, `removed`, `provider_held`, `expired_by_provider_policy`, `attested_destroyed`, `unreachable` and `failed`. A replaced or removed copy on a remote target becomes `provider_held` until the target's retention statement says it has passed, and then becomes `expired_by_provider_policy`; with retention `unknown`, it stays `provider_held` until the owner attests otherwise.

**Triggers.**
- **Schedule:** a scheduler in `upmsd` runs each target's schedule (initial default daily, at 03:00 local time). A run missed while the instance was down runs at the next start.
- **Shutdown:** an orderly shutdown (`SIGTERM` from the service manager) runs one archive, bounded by 120 s (initial default). After that, shutdown continues and the attempt is recorded as failed.
- **Deletion:** a deletion reaching `purged_live` schedules an archive within 10 min (initial default) for every single-copy target.
- **Manual:** `upms backup run [--target ⟨t⟩]` runs one archive now.

**Protection statement.** `upms status` and `upms backup status` compute it from the backup configuration and the inventory, as core §12.7's table states. They show:
- the effective mode;
- for each target, its class, its last verified success (time and cut) and its last attempt (time and outcome);
- the newest verified off-machine archive;
- whether one of core §12.7's three warnings holds. The age threshold is twice the target's schedule period (initial default).

While a warning holds, L0 carries one line, `Backup: ⟨condition⟩; see upms backup status`, counted within the L0 budget (§11.1).

**Unresolved-copy entry.** Every restore from an archive writes one `unresolved_copy` row (§5.2) in state `open`. It ends in one of two ways:
- `reconciled`, through `upms backup reconcile ⟨restore_id⟩ --targets ⟨list⟩`, which names every target used since the archive. Their copies are then listed by `upms backup inventory --rescan`, which reads each named target's listing.
- `attested_none`, through `upms backup reconcile ⟨restore_id⟩ --none`, the owner's attestation that no target was used since the archive.

Each closing is an `attestation` log entry. The row holds only identities, times and states.

**Test restore.** `upms restore test --archive ⟨path | remote:path⟩ --recovery-key ⟨file⟩ --kit ⟨file⟩` runs §14.4 steps 1 to 3 into an isolated scratch instance (its own data directory, no socket, never serving). It reports the signature and digest checks and the record and payload counts against the manifest, then deletes the scratch instance. It changes nothing in the live instance and writes no unresolved-copy entry.

### 14.6 Containment after an unproven restore (Contract; core 6.29 §12.7)

An acknowledged unproven restore (§14.4) sets every scope's `containment` to its restore identity (§5.2). Only that scope's restore review clears it. While a scope is contained:
- **Who is served.** Only the tenant owner's direct entry is served on it. Any other caller gets `not_found_or_unauthorized`, as §7.2 requires. The owner's agent sessions get `scope_contained{restore_id}` until a session grant issued after the scope's review covers them. Every session that existed before the restore is ended.
- **Processors.** The processor gate (§3.2) admits no processor for the scope's content, local or not: embedding jobs, A-tier rebuilds and every model-based job are neither queued nor run. E0, E1 (analyzer version 1 runs no processor, §9.1), rule-based E2 and hub projections (§11.1, deterministic) rebuild as §14.4 step 5 states. A stays unavailable, and coverage names it.
- **What keeps running.** The committer, the recovery log, purge, payload cleanup and the backup writer keep running. The owner's direct-entry captures commit as usual.

**Restore review.** `upms restore review ⟨scope⟩` shows the scope's restored configuration (eligible processors, the permission revision, the default session grant, restriction tags) and core §12.7's interval warning. The owner then confirms or changes each item:
- Eligible processors are named by exact binding: processor identity, version, model hash and endpoint, as §7.4 of the core and profile §3.3 bind them.
- The review commits the resulting `scope_config` and `permission_revision` revisions, each with `restore_ref`, and a `restore_review` log entry. It then clears the scope's containment.
- It does not resolve any `restore_unresolved` scope of §14.4, which stays contained by that rule (D-150).

````

### 0.42.32 rebuild under containment

Was:

````text
`upms rebuild --tier E1|A|E2` rebuilds under the current version and publishes atomically; the old segments serve until the new set covers the population.
````

Now:

````text
`upms rebuild --tier E1|A|E2` rebuilds under the current version and publishes atomically; the old segments serve until the new set covers the population. In a contained scope (§14.6), A is not rebuilt until the scope's restore review.
````

### 0.42.33 keys: durability by mode

Was:

````text
each new or rotated key is made durable on the secondary node before it is used, and every fault class of §14.3 restores them before payloads are read (profile §3.6).
````

Now:

````text
while the online replica is enabled, each new or rotated key is made durable on the secondary node before it is used; every fault class of §14.3 restores them before payloads are read (profile §3.6). Without the replica, the KMS is the local key store (profile §3.6), and its keys leave this machine only inside archives (§14.5).
````

### 0.42.34 keys: recovery key pair and signing key

Was:

````text
- KMS unavailable: new unwraps are denied,
````

Now:

````text
- **Recovery key pair and archive signing key** (core 6.29 §12.7). Enabling archives generates both:
  - an X25519 recovery key pair, whose public half is stored in `backup_config` and whose private half is shown to the owner once, as part of a **recovery kit**, and never stored by UPMS;
  - an Ed25519 archive signing key, held by `upmsd` under the KMS, whose public half is in the kit.

  The kit is the recovery private key, the signing public key and the instance identity, printed and saved by the owner as D-139 holds unseal material. Archives are encrypted to the public half, so UPMS writes them unattended without holding the secret that reads them. A new recovery key pair applies to later archives only, and the earlier ones keep their key.
- KMS unavailable: new unwraps are denied,
````

### 0.42.35 configuration: backup

Was:

````text
Changes that widen exposure (adding a processor, widening a grant) need direct entry by the owner; narrowing changes are written to the recovery log (§14.1).
````

Now:

````text
Changes that widen exposure (adding a processor, widening a grant) need direct entry by the owner; narrowing changes are written to the recovery log (§14.1). The backup configuration (§14.5) is changed only by the tenant owner, by direct entry in administrator mode. Every change to it, enabling or disabling a method or adding or removing a target, is a `backup_config` revision written to the recovery log. Target credentials are entered by the owner through `rclone config` and are never part of a configuration revision.
````

### 0.42.36 errors: backup and restore

Was:

````text
| `restore_unresolved` | A scope contained after restore because an operation entry's outcome could not be established (§14.4) |
````

Now:

````text
| `restore_unresolved` | A scope contained after restore because an operation entry's outcome could not be established (§14.4) |
| `restore_unproven{restore_id, interval}` | The instance is closed after a restore that cannot prove the latest log position, until the owner acknowledges (§14.4) |
| `scope_contained{restore_id}` | An agent session's request to a scope contained after an unproven restore, before its review (§14.6) |
| `archive_signature_invalid`, `recovery_key_mismatch` | An archive restore whose signature does not verify against the kit, or whose key does not decrypt it (§14.4) |
| `archive_failed{reason}` | An archive could not be built, written or verified (`disk_reserve`, `target_unavailable`, `verification_failed`); earlier copies are kept (§14.5) |
````

### 0.42.37 command line: backup commands

Was:

````text
`config`, `backup`, `restore`, `rebuild`,
````

Now:

````text
`config`, `backup` (`enable`, `disable`, `target add|remove|set`, `run`, `status`, `inventory [--rescan]`, `reconcile`, `new-recovery-key`), `restore` (with `--archive`, `test`, `acknowledge-unproven`, `review`), `deletion attest-copy|attest-no-outside-copies`, `rebuild`,
````

### 0.42.38 command line: status

Was:

````text
`status` (purge debt, scheduled deletions,
````

Now:

````text
`status` (the protection statement and backup warnings, §14.5; containment, §14.6; purge debt, scheduled deletions,
````

### 0.42.39 inspection: protection

Was:

````text
| Who can see this memory, and why? | `explain_access` |
````

Now:

````text
| Who can see this memory, and why? | `explain_access` |
| What protection does the instance have, and what might a restore have lost? (core 6.29 §12.7, within the deliverable by D-163) | `upms status`, `upms backup status`, the restore record and its restore line (§14.4, §14.5) |
````

### 0.42.40 initial defaults: backup

Was:

````text
| Backup | `pg_basebackup` and write-ahead-log archiving; `age` for encryption | §14.3 |
````

Now:

````text
| Backup with the online replica | `pg_basebackup` and write-ahead-log archiving; `age` for encryption | §14.3 |
| Archive format | tar stream; zstd (level 3) compression; `age` encryption to the X25519 recovery key; Ed25519 outer signature (`cryptography`); logical dump by `pg_dump` from an exported snapshot | §14.5 |
| Remote targets | rclone, pinned by version and hash; verification by matching provider hash, else download and hash | §14.5 |
| Archive schedule | Daily at 03:00 local, at orderly shutdown (120 s bound) and within 10 min after a deletion reaches `purged_live`; warning threshold twice the period; dated copies `keep_latest` 3 (core 6.29 §14.2) | §14.5 |
| KMS without the online replica | The local key store of profile §3.6 | §15 |
````

### 0.42.41 readings: R-10

Was:

````text
| R-10 | Core §14.2's "no loss of acknowledged commits for … single-node failure" requires a data replica with synchronous copies; a one-node instance cannot claim it. While the replica is unreachable, captures and release records are not acknowledged (core §13), and only a log-copy-only outage keeps them going (core §12.4) | The row is a durability promise about losing the node that holds the data | The owner binds a data replica, or the profile row is changed through D3 |
````

Now:

````text
| R-10 | Core 6.29 §14.2's "no loss for single-node failure" holds only with the online replica, which needs a data replica with synchronous copies; without it, the protection statement states the archive or `none` row instead (core 6.29 §12.7). While an enabled replica is unreachable, captures and release records are not acknowledged (core §13), and only a log-copy-only outage keeps them going (core §12.4), until the owner disables the replica | The row is a durability promise about losing the node that holds the data | — |
| R-20 | The archive's cut is the exported snapshot's last visible commit; the log is copied up to its head read after the dump, so entries after the cut are decided at restore by §14.4 step 3 | Core 6.29 §12.7 requires one consistent cut with the log; a longer log is replayed idempotently | If the reviewer finds an entry after the cut that replay cannot decide safely |
| R-21 | A contained scope serves only the tenant owner's direct entry; the owner's agent sessions are refused until a grant issued after review | Core 6.29 §12.7 permits "agent sessions granted after the review of their scope" | — |
| R-22 | On a remote backend without atomic replace, a verified temporary copy stands in for the final name until it is replaced, and restore discovery accepts it when its signature verifies | Core 6.29 §12.7 requires that a failed or interrupted backup leaves earlier copies intact | A backend whose listing cannot distinguish the two names |
| R-23 | Provider retention is a per-target statement in the profile; `unknown` keeps a provider-held copy listed until attestation | Core 6.29 §12.7: the target's binding names the stated retention | — |
| R-24 | E1 under analyzer version 1, rule-based E2 and hub projections invoke no processor and rebuild under containment; A waits for review | Core 6.29 §12.7 permits deterministic rebuilds inside the core; Astra's review of 6.29 §4 | A future analyzer that uses a model |
````

### 0.42.42 reopen: backup

Was:

````text
or any reading of §24 is found to change a parent.
````

Now:

````text
an archive restore cannot reproduce the cut record for record, or a provider cannot verify an upload by hash or download; or any reading of §24 is found to change a parent.
````

### 0.42.43 appendix: 0.42

Was:

````text
- **Realized results:** none produced, run or reviewed. **Variants:** none evaluated.
````

Now:

````text
- **Read directly for revision 0.42:** core 6.29 §§4.3, 7.3.1, 7.4, 12.4, 12.7, 13, 14.2, 14.3, 15 and 18.2; annex 6.28 R11 and R12; the three Astra reviews of core 6.27 to 6.29; the research notes of the D-163 record (rclone, provider retention).
- **Realized results:** none produced, run or reviewed. **Variants:** none evaluated.
````
