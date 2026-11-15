# UPMS D4 Specification, Change Map (Candidate 0.42 → 0.43)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.43 repairs Astra's NO-PASS of the D4 0.42 package (`UPMS_D4_0_42_Optional_Backup_Astra_Review.md`). It remains conditional on the owner's ratification of core 6.29 and annex 6.28.

| Finding | Repair | Where |
| --- | --- | --- |
| **SC-D442-01** | Restore never infers a historical success from preconditions that hold in an earlier replay state. An undecided entry without an outcome row contains its scope. The owner may resolve it with `restore resolve`: `--apply` is a new commit against the current state, and `--void` is a void. The archive writer copies the log only once every entry up to the copied head is decided, so the decisions travel with the archive. This tightens a rule kept from D4 0.41. | §14.4 step 3, §14.5 step 4, R-20 |
| **F-D442-01** | The replica's head proves latestness only with two witnesses: no newer disable marker on any reachable target, and the owner's continuity attestation. The absence of a disable entry is never a witness. A surviving local log proves latestness only as the live writer's log in place, with a head at least every other head found; the volume-rollback trust assumption is disclosed. | §14.4 step 2, §14.5 |
| **F-D442-02** | A disabled or unreachable secondary keeps its copies listed until resynchronization purges them or the owner attests that they are destroyed; they are listed copies, not live surfaces. The purge scheduler is mode-aware. | §12.6, §12.7, §14.5 |
| **F-D442-03** | Reconciliation closes only after a durably recorded, successful rescan of every named target; a failed scan keeps it open. Each named remote target without a provider-stated bound gets a provider-held residual entry. The reconciliation state is logged. | §14.5, §5.2 |
| **F-D442-04** | No archive is ever written over or renamed onto an existing name. Each archive has its own name and is recorded `current` before any earlier copy is deleted. Restore discovery validates candidates fully and offers the newest valid one with its cut. R-22 is rewritten. | §14.5, R-22 |
| **F-D442-05** | The signing private key travels in the archive, so a restored instance keeps signing under the same kit. An archive pin defers purge and key destruction for referenced objects and key versions while a build is open, and a missing one fails the build (`archive_failed{incomplete}`). | §14.5 steps 2–3, §15, §18 |
| **F-D442-06** | Containment: new spans are tagged `und`, with language processing deferred; queries are analyzed as `und`. Visibility checks run before `scope_contained`. | §8.3, §14.6 |
| **F-D442-07** | Backup administration uses re-authenticated direct entry with a reason (reading R-25), since this slice has no administrator mode. | §4.4, §14.5, §14.6, §17, R-25 |
| **F-D442-09** | Profile items; see profile 0.49 | — |
| **F-D442-10** | The signature's claim is qualified: it gives no freshness and does not survive signing-key compromise. The archive's identity must agree with the manifest, the instance and the kit, and its cut is shown before confirmation. The forging capability of a log-key holder is disclosed. | §14.4, §14.5 |

F-D442-08 is repaired in evidence 1.45. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_42.md` | `ed6c5fad9405f24ef5be70a0242f49f7b823e4ea6eeb64ed5b3db6931fdbd4cd` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_43.md` | `475c30b12ea86eac99d45eed08a97aeb1f69095400ac672bd66d5d00f62804bf` |

## Edits

### 0.43.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.42
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.43
````

### 0.43.2 kind: revision 0.43

Was:

````text
Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_42_Change_History.md`.
````

Now:

````text
**Revision 0.43** repairs Astra's NO-PASS of 0.42 (`UPMS_D4_0_42_Optional_Backup_Astra_Review.md`):
- restore never infers a historical success from an earlier state, and archives carry the decisions of their log (SC-D442-01);
- proof needs continuity witnesses (F-D442-01);
- disabled secondaries keep their copies listed (F-D442-02);
- reconciliation needs recorded scans and provider-held residuals (F-D442-03);
- archives are never written over or renamed onto an existing name (F-D442-04);
- the signing key travels in the archive and archive pins prevent incomplete archives (F-D442-05);
- containment captures with `und` and checks visibility first (F-D442-06);
- backup administration is re-authenticated direct entry (F-D442-07);
- the signature's claim is qualified (F-D442-10).

Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_43_Change_History.md`.
````

### 0.43.3 bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_48.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_44.md` (the acceptance evidence).
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_49.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_45.md` (the acceptance evidence).
````

### 0.43.4 §4.4 backup administration

Was:

````text
Agent sessions never enter administrator mode (core §7.3.1); there is none in this slice.
````

Now:

````text
Agent sessions never enter administrator mode (core §7.3.1); there is none in this slice. Backup and restore administration (§§14.4 to 14.6) uses the owner's re-authenticated direct entry instead (reading R-25).
````

### 0.43.5 §8.3 containment

Was:

````text
Each span gets a BCP 47 tag and script from a deterministic local language identifier, as a recorded processing output with its confidence; below 0.8 the tag is `und` (core §14.2).
````

Now:

````text
Each span gets a BCP 47 tag and script from a deterministic local language identifier, as a recorded processing output with its confidence; below 0.8 the tag is `und` (core §14.2). In a contained scope (§14.6) the identifier, a processor, does not run: new spans are tagged `und` with `language_processing: deferred` and analyzed under the fallback rule (§9.1). Detection runs, and re-analyzes those spans, once the scope's review approves the identifier's exact binding.
````

### 0.43.6 §12.6 mirror surfaces

Was:

````text
payload object on the primary and, while the online replica is enabled, **on the secondary's payload mirror**, and staging copies on each;
````

Now:

````text
payload object on the primary and, while the online replica is enabled, **on the secondary's payload mirror**, and staging copies on each (after a disable, the secondary's standby and mirror are listed copies, below);
````

### 0.43.7 §12.6 disabled secondary copies

Was:

````text
the open **unresolved-copy entries** of restores after which the unit existed;
````

Now:

````text
a **disabled or unreachable secondary's** standby and mirror, which leave by resynchronization's verified purge or by the owner's attestation that they are destroyed (F-D442-02); provider-held residual entries (§14.5); the open **unresolved-copy entries** of restores after which the unit existed;
````

### 0.43.8 §12.7 purge mode-aware

Was:

````text
deletes the payload object on the primary and on the mirror and waits for the mirror's acknowledgement, checks the standby's replay position,
````

Now:

````text
deletes the payload object on the primary and, while the online replica is enabled, on the mirror, waiting for the mirror's acknowledgement and checking the standby's replay position (otherwise it lists the secondary's copies, §12.6),
````

### 0.43.9 §14.4 proof rules

Was:

````text
   - The off-site head proves it only if the log's `backup_config` entries show the replica enabled without interruption up to that head.
   - A surviving local log proves it as the writer's own copy.
````

Now:

````text
   - **The replica's head** proves it only with two witnesses that replication was not disabled after that head: no **disable marker** (§14.5) newer than the head on any reachable archive target, **and** the owner's attestation, shown the head's time, that replication was not disabled after it (`upms restore attest-continuity`). Without both, a restore from the replica is unproven. The absence of a disable entry in the replica's own log is never a witness, since a disable after its head cannot reach the replica.
   - **A surviving local log** proves it only as the live writer's log in place, after a process failure or a logical corruption on this machine, when its head is at least every other head found (the replica's, the archive's, any marker's). A log restored from a copy of the volume is not a witness. This trusts the operator not to roll back the volume, as the trusted-operator boundary of core §14.3 does.
````

### 0.43.10 §14.4 identity agreement

Was:

````text
   - Verify the outer signature against the kit's signing public key (`archive_signature_invalid` otherwise).
````

Now:

````text
   - Verify the outer signature against the kit's signing public key (`archive_signature_invalid` otherwise). After decryption the manifest's archive identity must equal the outer identity, and its instance must equal the kit's (`archive_identity_mismatch` otherwise). The archive's cut and creation time are shown before the owner confirms.
````

### 0.43.11 §14.4 undecided entries

Was:

````text
If no row is present and its preconditions hold in the replay state, it is decided `commit`, applied and a `commit` decision appended; otherwise its outcome cannot be established safely and its **scope is contained** (closed, `restore_unresolved`, listed for the operator), never decided `void` against an earlier state.
````

Now:

````text
If no row is present, its outcome cannot be established from an earlier state, whether or not its preconditions hold there: its **scope is contained** (closed, `restore_unresolved`, listed for the operator), and the entry is never decided `commit` or `void` against an earlier state (SC-D442-01). The owner may resolve it with `upms restore resolve ⟨position⟩ --void | --apply`, after being shown the entry's kind and targets; the choice is a decision entry with basis `owner_resolution`. `--apply` runs §14.2 steps 3 and 4 against the current state as a new commit, never as a recovered historical success.
````

### 0.43.12 §14.5 administration

Was:

````text
Only the tenant owner changes it, by direct entry in administrator mode (§17, §20).
````

Now:

````text
Only the tenant owner changes it, by re-authenticated direct entry with a stated reason (§17, §20; reading R-25).
````

### 0.43.13 §14.5 disable marker and effective protection

Was:

````text
Disabling the replica is accepted during an outage. Its `backup_config` entry is appended to the local log first, ahead of the queued log-writing operations. Those operations then complete with local durability (§14.2), and the protection statement weakens at that position. Re-enabling starts resynchronization: the standby and the payload mirror catch up and the off-site log copy receives every entry it lacks. The statement returns to `replica` only when resynchronization completes.
````

Now:

````text
Disabling the replica is accepted during an outage. Its `backup_config` entry is appended to the local log first, ahead of the queued log-writing operations. Those operations then complete with local durability (§14.2), and the protection statement weakens at that position. Re-enabling starts resynchronization: the standby and the payload mirror catch up and the off-site log copy receives every entry it lacks. The statement returns to `replica` only when resynchronization completes. Disabling also writes a signed **disable marker** (instance identity, the disable's log position and time) to every reachable archive target, best effort; §14.4 step 2 uses it. A disabled secondary keeps the copies it held, which stay listed (§12.6) until resynchronization purges them or the owner attests that they are destroyed. The protection statement distinguishes the **configured** methods from the **effective** protection: the replica counts only while it is synchronized, and an archive target only after its first verified archive.
````

### 0.43.14 §14.5 payloads and pin

Was:

````text
2. **Payloads.** It copies every payload object referenced by a row in the snapshot. Objects are immutable (§8.2), so a later copy reads the same bytes.
````

Now:

````text
2. **Payloads.** It copies every payload object referenced by a row in the snapshot. While a build is open it holds an **archive pin**: the purge scheduler and key destruction defer removing any payload object or key version the snapshot references until the build ends or fails (at most 2 h, initial default). A referenced object or key version that is missing all the same fails the build with `archive_failed{incomplete}`, and an incomplete archive is never published. A deletion during the build therefore lists this archive among its copies (§12.6).
````

### 0.43.15 §14.5 keys

Was:

````text
3. **Keys.** It exports the key state: every scope key version that protects a unit in the snapshot, the log key, and the key inventory at `c`, all wrapped under the archive's content key.
````

Now:

````text
3. **Keys.** It exports the key state: every scope key version that protects a unit in the snapshot, the log key, the archive signing private key (§15) and the key inventory at `c`, all wrapped under the archive's content key. A restored instance therefore signs later archives with the same key, and the owner's kit stays valid.
````

### 0.43.16 §14.5 log decided

Was:

````text
4. **Log.** It copies the recovery log from its first entry up to its head, read after steps 1 to 3. Entries after `c` are decided at restore by §14.4 step 3, so a longer log is harmless.
````

Now:

````text
4. **Log.** It reads the recovery log's head after steps 1 to 3, waits until every operation entry up to that head is decided (bounded by 10 min, initial default; otherwise `archive_failed{undecided_log}`), and copies the log from its first entry up to that head. The decisions of entries after `c` therefore travel with the archive, and §14.4 step 3 applies a `commit` and skips a `void` instead of inferring either.
````

### 0.43.17 §14.5 signature

Was:

````text
- **Outer signature.** The archive signing key (§15) signs the ciphertext's SHA-256 and the archive identity, so a target or a provider cannot substitute or alter an archive undetected.
````

Now:

````text
- **Outer signature.** The archive signing key (§15) signs the ciphertext's SHA-256 and the archive identity, so a target or a provider cannot alter an archive or forge one undetected. The signature authenticates the archive's bytes and identity under the trusted signing key, and nothing more: an older genuine archive verifies too, so it proves no freshness, and it does not survive compromise of the signing key. Freshness comes only from §14.4 step 2's proof rules.
- **What an archive gives its holder.** The archive carries the log key, so a holder of an archive and its recovery key can forge authenticated log entries. Such holders are inside the trusted-operator boundary (core 6.29 §12.7).
````

### 0.43.18 §14.5 targets and publication

Was:

````text
- **`local`:** a directory. The archive is written as `⟨name⟩.partial-⟨archive_id⟩` and fsynced, then read back and checked for size and SHA-256. It is then renamed atomically over the final name, and the directory is fsynced.
- **`remote`:** a storage remote reached through rclone (§22), which the owner configures and signs in to. Its configuration file lives in `upms-backup`'s private directory (mode 0600), never in the data directory, an archive, an export, a log or the repository.
  - The archive is uploaded as `⟨name⟩.partial-⟨archive_id⟩`.
  - It is verified with the provider's hash when the provider offers the same algorithm, and otherwise by downloading and hashing it.
  - It is then moved server-side to the final name.
  - On a backend that cannot replace a file atomically, the verified temporary copy stays until the final name holds it. Restore discovery accepts either name once the signature verifies.
- **`declared_off_machine`:** a local directory that the owner declares a sync client uploads. It is written and verified as `local`, and it counts as **declared**, never as verified off-machine.

The final name is `upms-⟨instance⟩.upmsarc` under the single policy, and `upms-⟨instance⟩-⟨UTC yyyymmddThhmmssZ⟩.upmsarc` under the dated policy. A name carries nothing else.
````

Now:

````text
Every archive has its own name, under both policies: `upms-⟨instance⟩-⟨UTC yyyymmddThhmmssZ⟩-⟨first 8 hex digits of the archive identity⟩.upmsarc`. No archive is ever written over an existing name or renamed onto one (F-D442-04). The publication protocol for each target:
1. Write the archive as `⟨name⟩.partial`.
2. Verify it:
   - **`local`:** fsync, read it back and check its size and SHA-256.
   - **`remote`:** check the provider's hash when the provider offers the same algorithm, and otherwise download and hash.
3. Move it to `⟨name⟩`, a new name (for `local`, rename and fsync the directory; for `remote`, a server-side move). On a target that cannot move, the upload goes straight to `⟨name⟩`, and a copy that fails verification is deleted, never recorded as current.
4. Record it as `verified` and `current` in the inventory, durably, before any earlier copy is touched.

The target classes:
- **`local`:** a directory.
- **`remote`:** a storage remote reached through rclone (§22), which the owner configures and signs in to. Its configuration file lives in `upms-backup`'s private directory (mode 0600), never in the data directory, an archive, an export, a log or the repository.
- **`declared_off_machine`:** a local directory that the owner declares a sync client uploads. It is written and verified as `local`, and it counts as **declared**, never as verified off-machine.

**Discovery.** Restore discovery lists a target's archives and validates each candidate fully:
- the outer signature against the kit;
- the manifest's archive identity, which must equal the outer identity;
- the manifest's instance, which must equal the kit's.

It offers the newest valid candidate and shows its cut and creation time before confirmation. A crash at any point of publication leaves at least one complete, recorded archive.

A name carries only the instance identity, the time and an archive-identity prefix.
````

### 0.43.19 §14.5 copy policy

Was:

````text
- **Single:** the verified new archive replaces the previous one.
- **Dated:** after the new archive is verified, the oldest copies beyond `keep_latest` are deleted, and each deletion is verified by listing.
````

Now:

````text
- **Single:** after the new archive is recorded `current`, the previous one is deleted, so one copy remains; for a moment there are two.
- **Dated:** after the new archive is recorded `current`, the oldest copies beyond `keep_latest` are deleted.
- Each deletion is verified by listing.
````

### 0.43.20 §14.5 reconciliation

Was:

````text
- `reconciled`, through `upms backup reconcile ⟨restore_id⟩ --targets ⟨list⟩`, which names every target used since the archive. Their copies are then listed by `upms backup inventory --rescan`, which reads each named target's listing.
````

Now:

````text
- `reconciled`, through `upms backup reconcile ⟨restore_id⟩ --targets ⟨list⟩`, which records the named targets (every target used since the archive) and rescans each. The entry closes only when every named target's rescan has succeeded and is durably recorded with its listing time; a failed or interrupted scan keeps the entry open and is retried. An ordinary listing shows only current files, so for each named remote target whose retention statement is not a provider-stated bound, closing adds a **provider-held residual** copy entry ("earlier versions on ⟨target⟩ after ⟨archive time⟩ may be held by the provider"). That entry leaves only when the stated retention passes, or on the owner's attestation.
````

### 0.43.21 §14.6 who is served

Was:

````text
- **Who is served.** Only the tenant owner's direct entry is served on it. Any other caller gets `not_found_or_unauthorized`, as §7.2 requires. The owner's agent sessions get `scope_contained{restore_id}` until a session grant issued after the scope's review covers them. Every session that existed before the restore is ended.
````

Now:

````text
- **Who is served.** Only the tenant owner's direct entry is served on it. Ordinary visibility checks (§7.1) run first: a caller that could not read the target outside containment gets `not_found_or_unauthorized` (§7.2), and only a caller that could read it, such as the owner's agent session, gets `scope_contained{restore_id}`. That session keeps getting it until a session grant issued after the scope's review covers it. Every session that existed before the restore is ended.
````

### 0.43.22 §14.6 what keeps running

Was:

````text
- **What keeps running.** The committer, the recovery log, purge, payload cleanup and the backup writer keep running. The owner's direct-entry captures commit as usual.
````

Now:

````text
- **What keeps running.** The committer, the recovery log, purge, payload cleanup and the backup writer keep running. The owner's direct-entry captures commit, with new spans tagged `und` and language processing deferred (§8.3), and queries are analyzed as `und` (§9.1).
````

### 0.43.23 §14.6 review: re-authentication

Was:

````text
**Restore review.** `upms restore review ⟨scope⟩` shows
````

Now:

````text
**Restore review.** `upms restore review ⟨scope⟩`, by re-authenticated direct entry, shows
````

### 0.43.24 §15 kit

Was:

````text
  - an Ed25519 archive signing key, held by `upmsd` under the KMS, whose public half is in the kit.
````

Now:

````text
  - an Ed25519 archive signing key, held by `upmsd` under the KMS and carried in each archive wrapped under its content key (§14.5), whose public half is in the kit.
````

### 0.43.25 §17 configuration

Was:

````text
The backup configuration (§14.5) is changed only by the tenant owner, by direct entry in administrator mode.
````

Now:

````text
The backup configuration (§14.5) is changed only by the tenant owner, by re-authenticated direct entry with a stated reason (reading R-25).
````

### 0.43.26 §5.2 tables

Was:

````text
| `unresolved_copy` | `restore_id` | `archive_time`, `state` (`open`, `reconciled`, `attested_none`), `named_targets[]` | §14.5; payload-free |
````

Now:

````text
| `unresolved_copy` | `restore_id` | `archive_time`, `state` (`open`, `reconciled`, `attested_none`), `named_targets[]`, `scans[]` (`target`, `listed_at`, `outcome`), `residual_entries[]` | §14.5; payload-free; replayed from `attestation` and `archive_copy` entries |
````

### 0.43.27 §18 errors

Was:

````text
| `archive_failed{reason}` | An archive could not be built, written or verified (`disk_reserve`, `target_unavailable`, `verification_failed`); earlier copies are kept (§14.5) |
````

Now:

````text
| `archive_failed{reason}` | An archive could not be built, written or verified (`disk_reserve`, `incomplete`, `undecided_log`, `target_unavailable`, `verification_failed`); earlier copies are kept and nothing incomplete is published (§14.5) |
| `archive_identity_mismatch` | An archive whose manifest identity or instance does not agree with its outer identity or the kit (§14.4) |
````

### 0.43.28 §20 commands

Was:

````text
`restore` (with `--archive`, `test`, `acknowledge-unproven`, `review`)
````

Now:

````text
`restore` (with `--archive`, `test`, `acknowledge-unproven`, `attest-continuity`, `resolve`, `review`)
````

### 0.43.29 R-20

Was:

````text
| R-20 | The archive's cut is the exported snapshot's last visible commit; the log is copied up to its head read after the dump, so entries after the cut are decided at restore by §14.4 step 3 | Core 6.29 §12.7 requires one consistent cut with the log; a longer log is replayed idempotently | If the reviewer finds an entry after the cut that replay cannot decide safely |
````

Now:

````text
| R-20 | The archive's cut is the exported snapshot's last visible commit. The log is copied up to a head read after the dump, once every entry up to it is decided, so entries after the cut are applied or skipped by their own decisions; an undecided entry without a row contains its scope (§14.4 step 3) | Core 6.29 §12.7 requires one consistent cut with the log; SC-D442-01 showed that preconditions holding at an earlier state prove nothing | If an operation kind needs its decision applied in a way its replayable state cannot express |
````

### 0.43.30 R-22

Was:

````text
| R-22 | On a remote backend without atomic replace, a verified temporary copy stands in for the final name until it is replaced, and restore discovery accepts it when its signature verifies | Core 6.29 §12.7 requires that a failed or interrupted backup leaves earlier copies intact | A backend whose listing cannot distinguish the two names |
````

Now:

````text
| R-22 | Under the single policy, a target briefly holds two archives: the new one is published under its own name and recorded `current` before the old one is deleted. No archive is written over or renamed onto an existing name | Core 6.29 §12.7: a failed or interrupted backup leaves earlier copies intact (F-D442-04) | A target that cannot hold two archives within its quota |
| R-25 | Core 6.29 §12.7's "tenant owner, in administrator mode" is realized in this slice, which has no administrator mode (§4.4), by the owner's direct entry with re-authentication of the owner's credential and a stated reason, valid for the one command; agent sessions never qualify | Core §14.2's administrator-mode row requires re-authentication and a reason; Slice 1a-team introduces the mode itself | Slice 1a-team's administrator mode replaces it |
````
