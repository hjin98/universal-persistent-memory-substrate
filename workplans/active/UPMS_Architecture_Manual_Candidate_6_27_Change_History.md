# UPMS Architecture Manual, Change History A.37 (Candidate 6.26 → 6.27)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 6.27 realizes owner decisions D-163 and D-164 (`UPMS_Owner_Decisions_Optional_Backup_2026-11-15.md`).
- **Optional backup.** Backup becomes optional and highly recommended. It uses two methods, usable together: a portable archive (compressed, encrypted and complete, with one-step restore) and an online replica.
- **Archive targets.** These include local folders and cloud drives.
- **Copy policy.** Each target keeps either one updated copy (the default) or dated copies, of which the latest N are kept.
- **Protection statement.** The instance always states what protection it has.
- **Restore from an archive.** When a restore cannot prove that it holds the latest recovery-log position, it opens only after the owner acknowledges the unproven interval. Grants are then suspended, and the interval is disclosed.
- **Deletion.** Deletion lists every archive copy that may still hold the deleted content.

D-65 and D-84 now hold only while the online replica is enabled. Every other rule of 6.26 is kept, and the retrieval-and-scale, anonymous-review, checking, Slice 4 and mathematics annexes are unchanged. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

**Inspectability (authority content).** The material realized records are:
- the protection statement;
- archive manifests, with each archive's time and positions;
- restore records, including an unproven interval;
- the copies listed in deletion status.

Their reader is the tenant owner and administrators. The routine questions are: what protection the instance has now, when the last verified off-machine archive was made, what a restore may have lost, and which copies still hold deleted content. The protection statement is a product inspectability surface **within** the requested deliverable (D-163: "always states what protection it has"). No other surface is added.

**Predecessor tensions** (assessed by Claude, AI, Opus 5.5; proposed until this revision's acceptance considers them):
- **D1 1.22, the "as held then" rule** ("Where explicit deletion or a restore from backup removed records …, 'as held then' is incomplete and says so, naming the interval"): applicable and preserved. An unproven restore names its interval.
- **D-53, D-65, D-84:** applicable. They are revised by D-163 as its §3 states, and nothing else changes.
- **T13 (U1 to U3):** applicable. It is kept for the online replica and for restores with a surviving log, and it gains the acknowledged case.
- **D2 1.11:** no clause on backup or restore was found, so it is inapplicable.
- **Search:** D1 1.22 and D2 1.11 for restore, recovery log, resurrect and deletion; the core and its annexes for off-site, secondary, replica, backup, single-node and site loss; the owner decision records for D-53, D-65, D-84, D-125, D-126, D-139 and D-152.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` |
| `UPMS_Architecture_Manual_Review_Candidate_6_27.md` | `6c0cfeb55c217440dc9148337a9970f8700d95fa8d39d77c88f2f6fd748e488e` |

## Edits

### A.37.1 title and date

Was:

````text
# UPMS Architecture Manual (Review Candidate 6.26)

Nov 7, 2026 ·
````

Now:

````text
# UPMS Architecture Manual (Review Candidate 6.27)

Nov 15, 2026 ·
````

### A.37.2 §1 status

Was:

````text
**Status: proposed D3 architecture, review candidate 6.26; not accepted-current and not implementation-qualified.** Core 6.25 with the retrieval-and-scale annex of 6.21 and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`).
````

Now:

````text
**Status: proposed D3 architecture, review candidate 6.27; not accepted-current and not implementation-qualified.** Core 6.26 with the retrieval-and-scale annex of 6.26 and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md`).
````

### A.37.3 §1 revision 6.27

Was:

````text
it changes no rule (change history A.36, `UPMS_Architecture_Manual_Candidate_6_26_Change_History.md`). The review package (D-56) is:
````

Now:

````text
it changes no rule (change history A.36, `UPMS_Architecture_Manual_Candidate_6_26_Change_History.md`). **Revision 6.27** realizes owner decisions D-163 and D-164. Backup becomes optional and highly recommended, with two methods, a portable archive and an online replica. Archive targets include cloud drives, each with a copy policy. The instance always states its protection (§12.7). D-65's synchronous off-site copy and D-84's outage rule now hold while the online replica is enabled; a restore that cannot prove its log position opens only on the owner's acknowledgment of the unproven interval. No other rule changes (change history A.37, `UPMS_Architecture_Manual_Candidate_6_27_Change_History.md`). The review package (D-56) is:
````

### A.37.4 §4.3 backup operations

Was:

````text
| `recall`, `export`, `import` | Operator or caller capability; scoped disclosure and migration validation | `read` on exported scopes; `write` on import target; investigator role for recall | Core for imported records; recorded release otherwise |

````

Now:

````text
| `recall`, `export`, `import` | Operator or caller capability; scoped disclosure and migration validation | `read` on exported scopes; `write` on import target; investigator role for recall | Core for imported records; recorded release otherwise |
| `configure_backup`, `create_archive`, `restore_archive`, `test_restore` | Tenant owner or administrator in administrator mode; a restore also needs the archive's recovery key, and an unproven restore needs the tenant owner's acknowledgment (§12.7) | Admin role | Core (configuration revision, archive manifest, restore record) |

````

### A.37.5 §12.4 backups

Was:

````text
**Backups.** Encrypted backups rotate under the deployment's backup policy (§14.2).
````

Now:

````text
**Backups.** Encrypted backups, archives included (§12.7), rotate under their copy policy (§12.7, §14.2).
````

### A.37.6 §12.4 restore and the log's copies

Was:

````text
**Restore never resurrects, keeps every restrictive control and all dissent, and discloses anything else it may have lost**
````

Now:

````text
**Restore never resurrects what its recovery log covers, keeps every restrictive control and all dissent the log holds, and discloses anything else it may have lost**
````

### A.37.7 §12.4 log copy

Was:

````text
The log has monotone, authenticated positions and a **synchronous off-site copy**, so its recovery point is zero and a restore can prove that it holds the latest position. A restore applies the log before any serving or new derivation, and the sealed store restores to the same consistent point as the canonical store; otherwise the restore stays closed (U3).
````

Now:

````text
The log has monotone, authenticated positions. With the online replica (§12.7) it has a **synchronous off-site copy**, so its recovery point is zero and a restore can prove that it holds the latest position; without the replica, its off-machine copies are those inside archives. A restore applies the log before any serving or new derivation, and the sealed store restores to the same consistent point as the canonical store; otherwise the restore stays closed (U3). A restore from an archive that cannot prove the latest position opens only as §12.7 states, on the owner's acknowledgment of the unproven interval.
````

### A.37.8 §12.4 off-site outage

Was:

````text
- **Off-site outage.** A commit that writes the log is acknowledged only once the off-site copy holds its entry.
````

Now:

````text
- **Off-site outage.** While the online replica is enabled (§12.7), a commit that writes the log is acknowledged only once the off-site copy holds its entry; the owner may disable the replica, and that change is recorded.
````

### A.37.9 §12.7 added

Was:

````text
never their historical source class (proposal §10.2, as clarified by the Codex review §6).

## 13. Failure Behavior
````

Now:

````text
never their historical source class (proposal §10.2, as clarified by the Codex review §6).

### 12.7 Backup methods and the protection statement

**Backup is optional and highly recommended** (D-163, D-164). The tenant owner, in administrator mode, enables and disables each method at any time, and each change is a recorded configuration revision (§14.2). The two methods may be used together:
- **Portable archive.** A complete, compressed and encrypted file of the instance at one consistent cut. It holds the canonical store, the sealed store at the same point, the payloads, the recovery log, the key material needed to read them, the configuration and the schema versions. Derived indexes may be left out and rebuilt after restore (retrieval annex R11). An authenticated manifest names the instance, the archive time, the canonical and recovery-log positions it holds and the schema versions. An archive is written to one or more **targets**.
- **Online replica.** A second machine reached over an authenticated channel. It holds a synchronous copy of the canonical store and the payloads, the recovery log's synchronous off-site copy (§12.4), and the backups the deployment's policy keeps there.

**Encryption and the recovery key.** An archive is compressed, then encrypted, before it leaves the UPMS process. Its keys travel inside it, wrapped under a **recovery key** that the owner holds outside UPMS, as D-139 holds unseal material. UPMS keeps only what it needs to check that a presented key is the right one. Without the recovery key no archive under it can be restored; with it, every such archive can be read. Both facts are stated to the owner when the method is enabled. A new recovery key protects later archives only.

**Triggers.**
- **Periodic,** on the configured schedule. A run missed while the instance was down runs at the next start.
- **On events:** an orderly shutdown, and a deletion reaching `purged_live`, so that a single copy stops holding the deleted content.
- **Manual,** by command.

An event trigger is best-effort: a crash or power loss runs none, so the periodic schedule bounds the loss. Archiving runs beside ordinary work. It never blocks a commit and never changes a record.

**Targets.** A target is one of:
- a local folder, including a removable drive or a folder that a desktop sync client uploads;
- a remote store reached through a storage adapter: a cloud drive such as Google Drive, OneDrive or MEGA, an object store, or an SFTP server.

The target's binding records its class: on this machine, or off it.
- **Off this machine.** A remote store counts as off this machine once the adapter has verified the write. A folder uploaded by a sync client that UPMS does not control counts only by the owner's declaration, and it is shown as declared.
- **Credentials.** Credentials for a remote store are entered by the owner through the provider's own sign-in. They use the narrowest scope the provider offers, such as an app folder or only the files the adapter created. They are kept outside the memory: never in a record, an archive, an export or a log.
- **What a target sees.** A target receives only ciphertext, its size and time, and a file name made of the instance identity and the archive time.

**Copy policy, set per target** (D-164):
- **Single copy (default):** one current archive per target, replaced by each new archive.
- **Dated copies:** each archive is named by its time, and the target keeps the latest N, with N ≥ 1 set by the owner.

Under either policy, a new archive is written under a temporary name and verified (size and hash, read back where the target allows) before it replaces or rotates out any earlier copy. A backup that fails or is interrupted leaves the earlier copies intact. Earlier versions and trash kept by the provider are **provider-held copies** outside UPMS's control, and the target's binding names their stated retention.

**Protection statement.** The instance always states its protection, derived from the enabled methods and their last verified success:

| Enabled | Survives | Lost if this machine is lost |
| --- | --- | --- |
| Nothing, or only targets on this machine | Process failure and restart | Everything |
| Archive with a target off this machine | Loss of this machine, up to the newest verified off-machine archive | Everything committed after that archive, including deletions, restrictive controls and objections |
| Online replica | Loss of this machine or its site | Nothing acknowledged (§14.2) |

The statement is shown on the administrators' status surface, with every enable or disable, and before every restore. It is a product inspectability surface within the requested deliverable (D-163). The status warns, and the tenant owner's session-start orientation carries one warning line, in two cases: no off-machine method is enabled, or the newest verified off-machine archive is older than twice its period. The warning never blocks work.

**Online replica outage.** While the online replica is enabled, §12.4's outage rule holds: commits that write the recovery log wait, or fail with `recovery_log_unavailable`.
- The owner may disable the replica. The change is recorded, commits continue under the weaker protection, and the statement says so.
- Re-enabling resynchronizes the replica before the statement changes back.

Nothing falls back silently.

**Restore from an archive.**
- **Starting it.** A restore is one action in administrator mode, given the archive and its recovery key. It is a restore under §12.4.
- **The log position.** Before any serving, the restore applies the latest recovery-log position it can prove from any surviving copy: the archive's own log, the local log if it survived, or the replica.
- **Proven position.** When the restore can prove that it holds the latest position, it proceeds as §12.4 states.
- **Unproven position.** When it cannot (this machine is lost, and no log copy newer than the archive survives), it stays closed until the owner acknowledges the **unproven interval**. Before acknowledging, the owner is told that content deleted inside the interval may return and can be deleted again.
  - The restore record then names the interval as unproven.
  - Every coverage line and "as held then" read that the interval could affect says "records committed after ⟨archive time⟩ may be missing, including deletions, restrictive controls and objections (restore ⟨id⟩)".
  - Every session, and every grant to a principal other than the tenant owner, is suspended until the owner reviews it, since a revocation inside the interval may be lost.
- **Over a live instance.** A restore over a live instance whose positions are later than the archive's needs the owner's confirmation. It first writes a fresh archive of the live instance to a location on this machine.
- **Test restore.** A test restore checks an archive in an isolated scratch instance that never serves and never changes the live instance.

**Archives and deletion.** Archives are backups under §12.4. `purged_live` lists every copy UPMS wrote that may hold the content, with when it leaves:
- a single copy, at its next verified replacement;
- a dated copy, when it rotates out;
- a provider-held copy, when the provider's stated retention passes;
- a copy on a target UPMS can no longer reach, when the owner confirms it destroyed.

`complete` is reached only when no copy is listed. Copies that the owner made outside UPMS's targets are not tracked, and deletion status says so. For that reason, once archives have been enabled, tombstones are kept for the life of the instance (§14.2).

**An archive is not an export** (§12.6). It is the whole instance, kept for that instance's own restore. Only administrators make and restore it; it is never filtered per reader, and it is never imported into another instance as records.

**Keys.** With the online replica, the KMS has a member on the replica (§14.3). Without it, the KMS is local, and its keys reach another machine only inside archives under the recovery key. Per-unit cryptographic erasure stays unclaimed (§12.4); an archive outside UPMS's reach is one more reason. The archive carries the sealed store's keys too, so a holder of an archive and its recovery key has the operator's residual access to sealed attribution (§7.7, §7.8, §14.3), and no more; this is stated at enablement.

## 13. Failure Behavior
````

### A.37.10 §13 restore row

Was:

````text
| Restore cannot prove it holds the latest recovery-log position | Stay closed; no serving or derivation |
````

Now:

````text
| Restore cannot prove it holds the latest recovery-log position | Stay closed; no serving or derivation. A restore from an archive opens only on the owner's acknowledgment of the unproven interval, with grants suspended and the interval disclosed (§12.7) |
````

### A.37.11 §13 off-site row and archive rows

Was:

````text
| Off-site copy of the recovery log unreachable | Commits that write the log wait or fail with `recovery_log_unavailable`; none is acknowledged canonical-only; retries commit at most once; recall continues (§12.4, D-84) |
````

Now:

````text
| Online replica enabled and the recovery log's off-site copy unreachable | Commits that write the log wait or fail with `recovery_log_unavailable`; none is acknowledged canonical-only; retries commit at most once; recall continues; the owner may disable the replica, which is recorded (§12.4, §12.7, D-84) |
| Archive target unreachable, or an archive write or verification fails | Earlier copies kept; retried; the protection statement shows the last verified archive; commits continue (§12.7) |
| Recovery key lost | Archives under it cannot be restored, as stated at enablement; a new key protects later archives only (§12.7) |
````

### A.37.12 §14.2 backups and tombstones

Was:

````text
| Backups | Encrypted; rotate within 7 days; deletion reports `purged_live` until rotation |
| Deletion tombstones | Kept while any compatible backup or export could reintroduce the target |
````

Now:

````text
| Backups | Optional and recommended (D-163). Automatic archives are on by default, daily and at orderly shutdown, to a target the owner chooses at setup, which is on this machine until an off-machine target is added. Single copy by default (D-164); dated copies keep the latest N (proposed default N = 3). Online-replica backups rotate within 7 days. Deletion reports `purged_live` while any listed copy holds the content (§12.7) |
| Deletion tombstones | Kept while any compatible backup or export could reintroduce the target; for the life of the instance once archives have been enabled (§12.7) |
````

### A.37.13 §14.2 recovery

Was:

````text
| Recovery | No loss of acknowledged commits for process or single-node failure; site-loss RPO ≤ 15 min for the canonical store and 0 for the recovery log (synchronous off-site copy, D-65), RTO ≤ 4 h; proof of the latest recovery-log position required before serving; every restore commits a restore record (§12.4) |
````

Now:

````text
| Recovery | By the protection statement (§12.7). Always: no loss of acknowledged commits for process failure. With the online replica: no loss for single-node failure; site-loss RPO ≤ 15 min for the canonical store and 0 for the recovery log (synchronous off-site copy, D-65); RTO ≤ 4 h. With archives only: the recovery point for loss of this machine is the newest verified off-machine archive. With neither: no recovery from loss of this machine. Before serving, proof of the latest recovery-log position is required, or the owner's acknowledgment of an unproven interval (§12.7). Every restore commits a restore record (§12.4) |
````

### A.37.14 §14.3 adapters and residuals

Was:

````text
Concrete KMS and storage products, supported schema versions and availability layout are D4 choices if they meet these contracts;
````

Now:

````text
Concrete KMS and storage products, the archive's storage adapters and cloud-drive products, the replica's transport, supported schema versions and availability layout are D4 choices if they meet these contracts (§12.7). The metadata a target provider sees (file names, sizes, times) and the copies it keeps are explicit residuals;
````

### A.37.15 §15 invariant D1 and B1

Was:

````text
| D1 | Barriers reject every later affected release and UPMS derivation, including after restore | 9.4, 12.4 | 1a-core |
````

Now:

````text
| D1 | Barriers reject every later affected release and UPMS derivation, including after a restore that proves its log position; after an unproven restore, the interval is disclosed and grants are suspended (§12.7) | 9.4, 12.4, 12.7 | 1a-core |
| B1 | Backup is optional; the protection statement is truthful; a restore from an archive is complete to its cut and proves its log position or discloses its unproven interval; deletion status lists every copy UPMS wrote | 12.7 | 1a-core |
````

### A.37.16 T13 restore without the log

Was:

````text
a restore whose only log copies were on the lost site does not serve;
````

Now:

````text
a restore whose only log copies were on the lost site does not serve until the owner acknowledges the unproven interval (§12.7, T176);
````

### A.37.17 T13 outage

Was:

````text
a commit that writes the log while the off-site copy is unreachable is never acknowledged,
````

Now:

````text
a commit that writes the log while the online replica is enabled and its off-site copy is unreachable is never acknowledged,
````

### A.37.18 T174 to T179 added

Was:

````text
| T173 | Context cost is measured (D2 1.11 §10.7): each evaluated task reports released reference units, UPMS calls and compactions beside its outcome, for the variant and its comparison |

````

Now:

````text
| T173 | Context cost is measured (D2 1.11 §10.7): each evaluated task reports released reference units, UPMS calls and compactions beside its outcome, for the variant and its comparison |
| T174 | Archive round trip (D-163). Make an archive without derived indexes, wipe the instance, and restore it in one step with the recovery key. The restored instance matches the archive's cut record for record, the sealed store is at the same point, the indexes are rebuilt, and the restore record names the archive and its positions. With a wrong key nothing is restored. A test restore never serves and leaves the live instance unchanged |
| T175 | Copy policy (D-164). Single copy: a replacement interrupted mid-write, and one that fails verification, each leave the earlier archive intact and still listed. Dated copies with N = 3: after five archives exactly the latest three remain, and each older copy is removed only after its successor is verified |
| T176 | Unproven restore. After the newest archive, delete a record, revoke a grant and record an objection; then lose the machine and its log, and restore the archive. The restore stays closed until the owner acknowledges, and the owner is first told that deleted content may return. After acknowledgment, the restore record names the interval as unproven, and coverage lines and "as held then" reads name it. Every session, and every grant to a principal other than the tenant owner, is suspended. The same restore with a surviving local log is proven: the deletion stays in force, and the revocation and the objection survive |
| T177 | Archives and deletion. After a deletion, `purged_live` lists the single copy, the dated copies, the provider-held copies with their stated retention, and any copy on an unreachable target. The deletion trigger's verified replacement removes the single copy from the list. `complete` is reached only when nothing is listed, and the status says that copies made outside UPMS's targets are not tracked |
| T178 | Protection statement and switching. Enabling and disabling each method is recorded, and the statement matches its row in §12.7 in each configuration. It warns, without blocking work, when no off-machine method is enabled or the newest off-machine archive is older than twice its period. With the online replica unreachable, disabling it lets commits continue under a weakened statement, and re-enabling resynchronizes before the statement returns |
| T179 | Archive privacy and triggers. What a target receives, file name included, holds no payload text, no record names and no credentials. Target credentials are in no record, archive, export or log. A crash runs no shutdown archive, and the next start runs the missed scheduled archive |

````

### A.37.19 §16 Gate 0 evidence

Was:

````text
(storage, KMS, backup and restore with the recovery log and its off-site copy,
````

Now:

````text
(storage, KMS, backup and restore with the recovery log, including an archive round trip and, where the online replica is enabled, the log's off-site copy (§12.7),
````

### A.37.20 §18.1 KMS, backups and restore

Was:

````text
Concrete service and copy inventory, including the recovery log and its off-site copy as payload-bearing surfaces;
````

Now:

````text
Concrete service and copy inventory, including the recovery log, its off-site copy where the online replica is enabled, and every archive target and provider-held copy, as payload-bearing surfaces;
````

### A.37.21 §18.2 D-163 and D-164

Was:

````text
| D-133 | Two context modes, assembled and tool-mediated; the tool-mediated guarantee and exposure procedure; context cost measured; the OMP harness tests assembled mode (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`) | §10.4, §14.1, §14.2, T169 to T173; D2 1.11 |

````

Now:

````text
| D-133 | Two context modes, assembled and tool-mediated; the tool-mediated guarantee and exposure procedure; context cost measured; the OMP harness tests assembled mode (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`) | §10.4, §14.1, §14.2, T169 to T173; D2 1.11 |
| D-163, D-164 | Backup optional and recommended; portable archive and online replica, usable together; cloud-drive targets; a single updated copy by default, or dated copies keeping the latest N; D-65 and D-84 hold while the online replica is enabled (`UPMS_Owner_Decisions_Optional_Backup_2026-11-15.md`) | §12.4, §12.7, §13, §14.2, B1, T13, T174 to T179 |

````

### A.37.22 Appendix B, revision 6.27

Was:

````text
- **Sources** for retained claims about Codex integration and hippocampal indexing are candidate 5 Appendix B; this candidate adds none.
````

Now:

````text
- **Sources** for retained claims about Codex integration and hippocampal indexing are candidate 5 Appendix B; this candidate adds none.
- **Revision 6.27:** written by the same author from owner decisions D-163 and D-164. It relies on no realized result. The cloud-drive facts in the D-164 record come from web research for the profile, and the core binds no product. Read directly for it: §§12.4, 12.6, 13, 14.2, 14.3, 15, 16 and 18; the retrieval annex R11; D1 1.22 and D2 1.11, searched for restore and deletion rules.
````
