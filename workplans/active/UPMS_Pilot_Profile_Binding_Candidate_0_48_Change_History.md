# UPMS Pilot Profile Binding, Change Map (Candidate 0.47 → 0.48)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.48 names D4 0.42 and evidence 1.44 and rebinds §3.5, §3.6 and §6 for optional backup (D-163, D-164; core candidate 6.29 §12.7), conditional like them on the owner's ratification of core 6.29 and annex 6.28.
- **Off-machine protection.** The pilot binds archive mode with one cloud-drive target, chosen by the owner, and one local target. The second machine becomes optional.
- **Key store.** It is the local key store plus the owner's recovery kit; OpenBao is needed only with the online replica.
- **Gate 0 probes.** New probes P-13 (archive round trip) and P-14 (provider behavior) become required. P-2, P-3 and P-10 qualify the optional replica. P-8 runs on the local key store.
- **Open questions.** §7 is updated.

Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_47.md` | `1cf3f6cbe58bd1916e5404bdd9514c8cbdb2b9bdb6ec763cb197848805d12000` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_48.md` | `6141a4de2f0e7aa8a31c896d368bc1f29af940e544117b3e3321c69299146312` |

## Edits

### 0.48.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.47
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.48
````

### 0.48.2 kind: revision 0.48

Was:

````text
revision 0.47 names D4 0.41 and evidence 1.43, with no change of binding. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_47_Change_History.md`.
````

Now:

````text
revision 0.47 named D4 0.41 and evidence 1.43, with no change of binding; revision 0.48 names D4 0.42 and evidence 1.44 and rebinds §3.5, §3.6 and §6 for optional backup (D-163, D-164), conditional on the owner's ratification of core 6.29 and annex 6.28. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_48_Change_History.md`.
````

### 0.48.3 date

Was:

````text
**Date:** 9 November 2026
````

Now:

````text
**Date:** 15 November 2026
````

### 0.48.4 parents

Was:

````text
owner decisions D-121 to D-137.
````

Now:

````text
owner decisions D-121 to D-137; for revision 0.48, core candidate 6.29 §§12.7, 14.2, 16 with annex 6.28 (technical PASS, not yet ratified) and D-163 and D-164 (`UPMS_Owner_Decisions_Optional_Backup_2026-11-15.md`).
````

### 0.48.5 companions

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_41.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_43.md`
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_42.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_44.md`
````

### 0.48.6 §3.5 backup methods and targets

Was:

````text
### 3.5 Secondary node and off-site copies

Core §14.2 and D-65 together require: no loss of acknowledged commits when the primary node is lost; a recovery log whose off-site copy is synchronous ("its recovery point is zero"); and canonical backups that survive the loss of the site. One secondary node off the primary's site meets all three.

| Item | Binding | Status |
| --- | --- | --- |
| Secondary node and services | **Decided in direction (D-125)**, with the recovery-log copy on a third location if practical: a second machine the owner controls, on another site, reachable over an authenticated channel (for example SSH or a VPN). It hosts two **separate services with separate endpoints**: the **data replica** (a synchronous PostgreSQL standby and the payload mirror) and the **recovery-log copy**; plus a copy of the **KMS state** (D4 §15) and the encrypted backups. The owner states whether the two services share a failure domain (one machine and one network path do). Only an outage of the log copy alone keeps captures and recall going (core §12.4); an outage of the data replica, or of both, withholds acknowledgement and release (core §13; D4 §14.3). Placing the log copy on a third location, such as an object store with conditional writes, removes the shared failure domain. Identities, locations and retention are recorded; credentials are entered by the owner and never stored in the repository | **OWNER** names the machine, its site, endpoints and failure domains; blocks Gate 0 and P-2, P-3, P-8, P-10 |
| Without a secondary node | The instance may run for development, but it cannot claim the single-node row of §14.2 and Gate 0 is not passed on it (D4 reading R-10) | — |
| Recovery-log copy | Each log entry is acknowledged only when the secondary has made it durable (D4 §14.2) | Core §12.4 |
| Payload mirror | Each payload object is acknowledged only when the secondary has made it durable (D4 §8.2) | Proposed |
| Backups | Base backups daily and continuous write-ahead-log archiving with `archive_timeout` of 60 s, encrypted before they leave the primary, stored on the secondary with payload and key-inventory snapshots at matching recovery cuts (D4 §14.3); rotation within 7 days (core §14.2) | Proposed |


````

Now:

````text
### 3.5 Backup methods and targets

Core 6.29 §12.7 makes backup optional and highly recommended (D-163, D-164). This profile binds the pilot's methods. The online replica of revision 0.47 stays available as an option.

| Item | Binding | Status |
| --- | --- | --- |
| Pilot method | **Archive mode** (D4 §14.5), with two targets: one **cloud drive** as the off-machine target and one **local** directory on this host, which protects against corruption and operator error but not machine loss. Both use the **single-copy** policy (D-164), on the D4 §22 schedule (daily at 03:00, at orderly shutdown, after a deletion) | Proposed; the cloud provider is **OWNER** |
| Cloud provider | One of Google Drive, OneDrive or MEGA (D-164), reached through rclone with a remote the owner creates and signs in to with `rclone config`. Google Drive requires the owner's own OAuth client, since rclone's shared client ID is being retired during 2026, and uses the `drive.file` scope. OneDrive uses an app folder where available. MEGA signs in with email, password and an optional 2FA code. The owner enters every credential; the author never does, and none enters the repository or any UPMS record | **OWNER** chooses the provider and signs in |
| Deletion on the provider | rclone's hard-delete option for the chosen backend (`--drive-use-trash=false`, `--onedrive-hard-delete` or `--mega-hard-delete`), so a replaced copy is not kept in the provider's trash. Earlier **versions** of a replaced file may still be kept by the provider | Proposed; P-14 confirms |
| Provider retention statement (D4 §24 R-23) | `unknown` until probe P-14 measures what the provider keeps after a hard-deleted replacement. With `unknown`, deletion status keeps provider-held copies listed until the owner attests (core 6.29 §12.7). Published figures (about 30 days for Google Drive revisions and trash, and for MEGA's rubbish bin and versions; 30 or 93 days for OneDrive's recycle bin; see `UPMS_Owner_Decisions_Optional_Backup_2026-11-15.md` §5) are not relied on | Proposed |
| Online replica (optional) | As revision 0.47 bound it, if the owner enables it later: a second machine the owner controls on another site, reachable over an authenticated channel, hosting the **data replica** (a synchronous PostgreSQL standby and the payload mirror) and the **recovery-log copy** as separate services with separate endpoints, plus a copy of the KMS state and the encrypted backups. The owner states whether the two services share a failure domain. An outage of the data replica withholds acknowledgement and release until the owner disables the replica (D4 §14.2, §14.3). D-152 applies only then | Optional (D-163); **OWNER** names the machine only if enabled |
| Backups with the replica | Base backups daily and continuous write-ahead-log archiving with `archive_timeout` of 60 s, encrypted before they leave the primary, stored on the secondary with matching snapshots; rotation within 7 days | Proposed, replica mode only |


````

### 0.48.7 §3.6 KMS and recovery kit

Was:

````text
| KMS | **Decided (D-126): option (a) with OpenBao** (erratum 1: Vault or another product only as a D4 substitution with its own evidence), from: (a) a local OpenBao or HashiCorp Vault server with its transit engine, run as a separate process with a **replicated storage backend whose second member runs on the secondary node**, so that scope keys, their versions and the recovery-log key survive the loss of the primary, with unseal material held off both nodes by the owner; (b) a cloud KMS in an account the owner controls, whose durability is the provider's, with the account's recovery credentials held off the primary; (c) a file-based key store on the same host. Option (c) is **not** a qualifying KMS: choosing it does not make it one, and per-unit erasure stays unclaimable for the life of the instance. Whichever is chosen, every new or rotated key is durable on the secondary (or in the provider) before use (D4 §15) | **Decided (D-139):** the unseal material and recovery credentials are kept offline, off both nodes, in the owner's password manager with a printed copy kept apart from both machines; the OpenBao deployment itself is still to be set up; blocks Gate 0 and P-8 |
````

Now:

````text
| KMS | **Archive mode (D-163):** option (c), a file-based key store on this host, holding scope keys and the log key wrapped under a host key in a file of mode 0600 outside the data directory. It is **not** a qualifying KMS, so per-unit erasure stays unclaimed (annex R11 item 3). Its state reaches another machine only inside archives, wrapped under the archive's content key (D4 §14.5). **With the online replica:** option (a), OpenBao with a replicated storage backend whose second member runs on the secondary node (D-126, as revised by D-163), and every new or rotated key durable on the secondary before use (D4 §15) | Proposed for archive mode; D-126 holds with the replica |
| Recovery kit | When archives are enabled, UPMS shows the owner a kit once: the recovery private key, the archive signing public key and the instance identity (D4 §15). The owner keeps it as D-139 keeps unseal material: in the owner's password manager, with a printed copy kept apart from this machine. Without the kit no archive can be restored; with it, every archive under that key can be read | **OWNER** stores the kit (D-139 extended by D-163) |
````

### 0.48.8 §6 intro

Was:

````text
Core §16 requires evidence, bound to this profile, of storage, KMS, backup and restore with the recovery log and its off-site copy, and of
````

Now:

````text
Core 6.29 §16 requires evidence, bound to this profile, of storage, KMS, backup and restore with the recovery log, including an archive round trip and, where the online replica is enabled, the log's off-site copy. **Under D-163, P-13 and P-14 are required for Gate 0 in archive mode, and P-2, P-3 and P-10 qualify the optional online replica.** P-8 runs on the bound key store. Core §16 also requires evidence of
````

### 0.48.9 §6 P-8 on the bound key store

Was:

````text
| P-8 KMS | Wrap, unwrap, rotate and destroy for scope keys; behavior when unavailable; completeness of the key inventory | Run the chosen KMS;
````

Now:

````text
| P-8 KMS | Wrap, unwrap, rotate and destroy for scope keys; behavior when unavailable; completeness of the key inventory | Run the bound KMS (the local key store in archive mode; OpenBao with the replica); search the archives too;
````

### 0.48.10 §6 P-13 and P-14

Was:

````text
| P-10 Secondary node | The synchronous standby and payload mirror meet the barrier and capture latency targets | Run captures and barrier commits with the secondary bound | Capture acknowledgement and barrier acknowledgement (≤ 2 s) measured; promotion tested in P-2 |
````

Now:

````text
| P-10 Secondary node (optional replica) | The synchronous standby and payload mirror meet the barrier and capture latency targets | Run captures and barrier commits with the secondary bound | Capture acknowledgement and barrier acknowledgement (≤ 2 s) measured; promotion tested in P-2 |
| P-13 Archive round trip (Gate 0, archive mode) | D4 §14.5 and §14.4 work end to end at the corpus envelope through the bound cloud target | Load F-ENV-like synthetic data at the §14.2 envelope. Archive it to the cloud target and record the archive's size, build time and upload time. Destroy the instance's data directory, local log and local key store. Restore from the cloud target with the kit. Repeat with a surviving local log | The restored instance matches the cut record for record, and every payload decrypts. The unproven restore stays closed until acknowledged, then opens contained; the restore with the local log is proven. Total restore time is within the 4 h RTO. Sizes and times are recorded |
| P-14 Provider behavior (Gate 0, archive mode) | What the chosen provider does with uploads, verification, replacement and deletion | Upload, verify by hash and by download, and replace a single-copy archive several times with hard delete; interrupt an upload; list the provider's versions, trash and recycle bin through rclone and the provider's web view (the owner looks; the author reads only rclone listings) | Hash verification is available or download verification works; an interrupted upload leaves the earlier copy. What remains after a hard-deleted replacement (versions, trash) and for how long is recorded and becomes the target's retention statement (§3.5) |
````

### 0.48.11 §6 P-2 and P-3 optional

Was:

````text
| P-2 Backup and restore, per fault class |
````

Now:

````text
| P-2 Backup and restore, per fault class (optional replica) |
````

### 0.48.12 §6 P-3 optional

Was:

````text
| P-3 Recovery log off-site |
````

Now:

````text
| P-3 Recovery log off-site (optional replica) |
````

### 0.48.13 §7 owner actions

Was:

````text
2. **Owner actions and facts still needed:** which second machine, at which site, how it is reached, and its failure domains, and whether the recovery-log copy can sit on a third place (D-125); setting up OpenBao on both machines and storing its recovery material as D-139 says; and, optionally, encrypting or disabling swap (D-143 makes the encrypted volume unnecessary). Each needs root or credentials the author does not hold.
````

Now:

````text
2. **Owner actions and facts still needed** (D-163, D-164):
   - choose the cloud provider and sign in to it with `rclone config`, which for Google Drive means first creating your own OAuth client;
   - store the recovery kit when archives are first enabled;
   - optionally, encrypt or disable swap (D-143 makes the encrypted volume unnecessary);
   - only if the online replica is wanted: the second machine, its site, how it is reached and its failure domains (D-125, D-152), and OpenBao on both machines with its recovery material kept as D-139 says.

   Each needs credentials the author does not hold.
````

### 0.48.14 appendix: 0.48

Was:

````text
- **Observed facts:**
````

Now:

````text
- **Read directly for revision 0.48:** core 6.29 §§12.7, 14.2, 16; D4 0.42 §§14.5, 14.6, 15, 22; the research notes of the D-163 record.
- **Observed facts:**
````
