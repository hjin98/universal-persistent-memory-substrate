# UPMS Pilot Profile Binding, Change Map (Candidate 0.55 → 0.56)

18 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.56 records the owner's decisions D-168 to D-172 (`UPMS_Owner_Decisions_Increment_5_Limits_2026-11-18.md`), taken after Astra's PASS for increment 5 within its stated scope. D-171 decides §3.5's exclusive folder for the cloud and the local target alike; the implementation already applied it to local folders (reading I-21, F-I5T-01), beyond revision 0.55's text. D-168 to D-170 and D-172 accept the pilot's backup claim limits; D-172's later test of the provider's refresh-token behaviour becomes probe P-15. One stale status (the cloud provider still marked **OWNER** after D-166) is corrected. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_55.md` | `12c63d0552414f9696de402f61573b26fc67fd25effc2b544f36c9032301d30f` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_56.md` | `1c0d08bbe7af3b4e897ff7faed26e607b15090b085b00c2efc381f6c1ca01e60` |

## Edits

### 0.56.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.55
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.56
````

### 0.56.2 kind

Was:

````text
revision 0.55 records D-166 and D-167 and probe P-14, and proposes the exclusive remote folder (§3.5; SC-I5R-01). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_55_Change_History.md`.
````

Now:

````text
revision 0.55 recorded D-166 and D-167 and probe P-14, and proposed the exclusive remote folder (§3.5; SC-I5R-01); revision 0.56 records D-168 to D-172 (`UPMS_Owner_Decisions_Increment_5_Limits_2026-11-18.md`): the exclusive folder, decided for the cloud and the local target, the pilot's backup claim limits, and probe P-15. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_56_Change_History.md`.
````

### 0.56.3 pilot method status

Was:

````text
Proposed; the cloud provider is **OWNER** |
````

Now:

````text
Proposed; the cloud provider is decided (D-166) |
````

### 0.56.4 target folders

Was:

````text
| Remote folder | **Exclusive to this instance.** The remote folder holds only this instance's archives, named `upms-⟨instance⟩-⟨time⟩-⟨id⟩.upmsarc`, and their `.partial` names, and no other writer uses it. The archive writer lists the folder before every run and refuses the target (`target_not_exclusive`) if any other name is there. The guarantee that no name is ever written over (D4 §14.5) holds for remote targets under this binding: rclone offers no conditional create, so a foreign writer that creates one of this instance's own names between the writer's listing and its upload is outside it. Within UPMS, the tenant's archive lock makes the writer the folder's only writer | **Proposed** (SC-I5R-01); the owner keeps the folder for UPMS only |
````

Now:

````text
| Target folders | **Exclusive to this instance**, the cloud folder and the local directory alike (D-171). Each holds only this instance's archives, named `upms-⟨instance⟩-⟨time⟩-⟨id⟩.upmsarc`, and their `.partial` names, and no other writer uses it. The archive writer lists the folder before every run and refuses the target (`target_not_exclusive`) if any other name is there; the check detects a visible violation and does not prove exclusivity. The guarantee that no name is ever written over (D4 §14.5) holds for remote targets under this binding: rclone offers no conditional create, so a foreign writer that creates one of this instance's own names between the writer's listing and its upload is outside it. A local put is an exclusive create and a local move a hard link, so a local name is never written over; the local directory is exclusive because cleanup checks a copy's ownership and then deletes it by path, and only an exclusive directory keeps another writer from replacing the name between the two. Within UPMS, the tenant's archive lock makes the writer the folder's only writer | **Decided (D-171)**; the owner keeps both for UPMS only |
````

### 0.56.5 backup claim limits

Was:

````text
| Provider retention statement (D4 §24 R-23) | `unknown`, unless the provider's own documentation states a retention bound that applies to the owner's account, and the owner confirms it applies. Probe P-14 records what remains visible after a hard-deleted replacement; it does not establish a bound. With `unknown`, deletion status keeps provider-held copies listed until the owner attests (core 6.29 §12.7). Published figures (about 30 days for Google Drive revisions and trash, and for MEGA's rubbish bin and versions; 30 or 93 days for OneDrive's recycle bin; see `UPMS_Owner_Decisions_Optional_Backup_2026-11-15.md` §5) are not relied on | Proposed |
````

Now:

````text
| Provider retention statement (D4 §24 R-23) | `unknown`, unless the provider's own documentation states a retention bound that applies to the owner's account, and the owner confirms it applies. Probe P-14 records what remains visible after a hard-deleted replacement; it does not establish a bound. With `unknown`, deletion status keeps provider-held copies listed until the owner attests (core 6.29 §12.7). Published figures (about 30 days for Google Drive revisions and trash, and for MEGA's rubbish bin and versions; 30 or 93 days for OneDrive's recycle bin; see `UPMS_Owner_Decisions_Optional_Backup_2026-11-15.md` §5) are not relied on | Proposed |
| Backup claim limits | Decided for the pilot as the implementation record states them (`src/upms/README.md`, readings I-20, I-31, I-33 and I-36 to I-38). Disk admission for an archive **observes** the reserve and does not hold it (D-168). The build's 2 h bound is checked at the build's boundaries, not inside a blocking step (D-169). One remote target per provider type while the other may hold copies (D-170). As claim limits (D-172): writers of one tenant on one host; transfers that outlive a killed writer; a provider backend taken to be off this machine; a remote repointed between runs to another provider account, folder or local directory, which is not detected; credentials rclone refreshes during a run kept only in the run's copy of the rclone configuration, on the assumption, not yet probed (P-15), that the provider does not replace a refresh token on use; the configuration's directory private to the owner's account and outside the data directory, a deployment precondition that is not checked; and a run's copy of the configuration left behind if its removal keeps failing | **Decided** (D-168 to D-170, D-172) |
````

### 0.56.6 probe status

Was:

````text
**P-14 ran on 15 November 2026** on Google Drive and met its pass conditions (`UPMS_Gate0_Probe_P14_Provider_2026-11-15.md`).
````

Now:

````text
**P-14 ran on 15 November 2026** on Google Drive and met its pass conditions (`UPMS_Gate0_Probe_P14_Provider_2026-11-15.md`). **P-15** (D-172) is not run; it must pass before deployment qualification relies on reading I-38.
````

### 0.56.7 P-15

Was:

````text
| P-14 Provider behavior (Gate 0, archive mode) | What the chosen provider does with uploads, verification, replacement and deletion | Upload, verify by hash and by download, and replace a single-copy archive several times with hard delete; interrupt an upload; list the provider's versions, trash and recycle bin through rclone and the provider's web view (the owner looks; the author reads only rclone listings) | Hash verification is available or download verification works; an interrupted upload leaves the earlier copy. What remains after a hard-deleted replacement (versions, trash) and for how long is recorded as **observed visibility** only. It does not establish a retention bound or physical erasure; the target's statement stays `unknown` unless the provider states an account-applicable bound (§3.5). **Run on 15 November 2026 on Google Drive** (`UPMS_Gate0_Probe_P14_Provider_2026-11-15.md`): both pass conditions met, with direct uploads; the partial-name and server-side-move sequence of the archive writer is not yet exercised on Drive |
````

Now:

````text
| P-14 Provider behavior (Gate 0, archive mode) | What the chosen provider does with uploads, verification, replacement and deletion | Upload, verify by hash and by download, and replace a single-copy archive several times with hard delete; interrupt an upload; list the provider's versions, trash and recycle bin through rclone and the provider's web view (the owner looks; the author reads only rclone listings) | Hash verification is available or download verification works; an interrupted upload leaves the earlier copy. What remains after a hard-deleted replacement (versions, trash) and for how long is recorded as **observed visibility** only. It does not establish a retention bound or physical erasure; the target's statement stays `unknown` unless the provider states an account-applicable bound (§3.5). **Run on 15 November 2026 on Google Drive** (`UPMS_Gate0_Probe_P14_Provider_2026-11-15.md`): both pass conditions met, with direct uploads; the partial-name and server-side-move sequence of the archive writer is not yet exercised on Drive |
| P-15 Refresh token under the per-run copy (archive mode) | Whether the bound provider replaces a refresh token when rclone uses it; reading I-38's per-run copy of the rclone configuration assumes it does not (D-172) | Copy the owner's configuration as the archive writer does; force an access-token refresh through the copy (an rclone listing with the copy's access-token expiry set in the past); compare the copy's refresh token with the original's through a script that reports only *equal* or *different* and prints neither; then run an rclone listing with the original. The owner runs it, or the author runs the script without reading the configuration | The refresh token is unchanged and the original still works: I-38's assumption holds for the bound provider. If it changed, the refreshed token must be written back to the owner's configuration, a D4 repair, before deployment relies on archives |
````

### 0.56.8 owner actions

Was:

````text
   - keep the archive folder on Google Drive for UPMS only (§3.5);
````

Now:

````text
   - keep the archive folder on Google Drive and the local archive directory for UPMS only (§3.5, D-171);
   - keep the rclone configuration in a directory private to your account and outside the UPMS data directory (§3.5, D-172);
````

### 0.56.9 coverage

Was:

````text
- **Read directly for revision 0.48:** core 6.29 §§12.7, 14.2, 16; D4 0.42 §§14.5, 14.6, 15, 22; the research notes of the D-163 record.
````

Now:

````text
- **Read directly for revision 0.48:** core 6.29 §§12.7, 14.2, 16; D4 0.42 §§14.5, 14.6, 15, 22; the research notes of the D-163 record.
- **Read directly for revision 0.56:** the record of D-168 to D-172 and readings I-20, I-21, I-31, I-33 and I-36 to I-38 of `src/upms/README.md` at commit `3d74ec5`.
````
