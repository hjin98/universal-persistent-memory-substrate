# UPMS Pilot Profile Binding, Change Map (Candidate 0.54 → 0.55)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.55 records the owner's decisions D-166 (Google Drive) and D-167 (custody of the recovery kit) and the run of probe P-14. It also proposes one new binding, the **exclusive remote folder**. Astra's review of the increment 5 repairs (`UPMS_Slice_1a_Core_Increment_5_Repairs_Astra_Review.md`, SC-I5R-01) found that the implementation relied on that requirement while citing revision 0.54 §3.5, which does not contain it. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_54.md` | `c3390717a0fb21889274b7d0b8d0512af0b4a251e8ffc5110b0b87602b7eae8c` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_55.md` | `12c63d0552414f9696de402f61573b26fc67fd25effc2b544f36c9032301d30f` |

## Edits

### 0.55.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.54
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.55
````

### 0.55.2 kind

Was:

````text
revision 0.54 names D4 0.48 and evidence 1.50, with no change of binding. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_54_Change_History.md`.
````

Now:

````text
revision 0.54 named D4 0.48 and evidence 1.50, with no change of binding; revision 0.55 records D-166 and D-167 and probe P-14, and proposes the exclusive remote folder (§3.5; SC-I5R-01). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_55_Change_History.md`.
````

### 0.55.3 cloud provider and exclusive folder

Was:

````text
| Cloud provider | One of Google Drive, OneDrive or MEGA (D-164), reached through rclone with a remote the owner creates and signs in to with `rclone config`. Google Drive requires the owner's own OAuth client, since rclone's shared client ID is being retired during 2026, and uses the `drive.file` scope. OneDrive uses an app folder where available. MEGA signs in with email, password and an optional 2FA code. The owner enters every credential; the author never does, and none enters the repository or any UPMS record | **OWNER** chooses the provider and signs in |
````

Now:

````text
| Cloud provider | **Google Drive** (D-166, `UPMS_Owner_Decision_Cloud_Target_2026-11-15.md`), reached through rclone with the remote `upms-gdrive`, which the owner created and signed in to with `rclone config` using the owner's own OAuth client and the `drive.file` scope, so rclone sees only the files it creates. The owner enters every credential; the author never does, and none enters the repository or any UPMS record | **Decided (D-166)**; signed in by the owner |
| Remote folder | **Exclusive to this instance.** The remote folder holds only this instance's archives, named `upms-⟨instance⟩-⟨time⟩-⟨id⟩.upmsarc`, and their `.partial` names, and no other writer uses it. The archive writer lists the folder before every run and refuses the target (`target_not_exclusive`) if any other name is there. The guarantee that no name is ever written over (D4 §14.5) holds for remote targets under this binding: rclone offers no conditional create, so a foreign writer that creates one of this instance's own names between the writer's listing and its upload is outside it. Within UPMS, the tenant's archive lock makes the writer the folder's only writer | **Proposed** (SC-I5R-01); the owner keeps the folder for UPMS only |
````

### 0.55.4 recovery kit

Was:

````text
| Recovery kit | When archives are enabled, UPMS shows the owner a kit once: the recovery private key, the archive signing public key and the instance identity (D4 §15). The owner keeps it as D-139 keeps unseal material: in the owner's password manager, with a printed copy kept apart from this machine. Without the kit no archive can be restored; with it, every archive under that key can be read | **OWNER** stores the kit (D-139 extended by D-163) |
````

Now:

````text
| Recovery kit | When archives are enabled, UPMS shows the owner a kit once: the recovery private key, the archive signing public key and the instance identity (D4 §15), with a confirmation code the owner types back before the new key is put in force. **Decided (D-167):** the owner keeps it as a GPG passphrase-encrypted file, one copy on this machine and one on a cloud drive under an account separate from the archive target's, with the passphrase also on paper in a secure place. Without the kit no archive can be restored; with it, every archive under that key can be read | **Decided (D-167)** |
````

### 0.55.5 P-14 result

Was:

````text
| P-14 Provider behavior (Gate 0, archive mode) | What the chosen provider does with uploads, verification, replacement and deletion | Upload, verify by hash and by download, and replace a single-copy archive several times with hard delete; interrupt an upload; list the provider's versions, trash and recycle bin through rclone and the provider's web view (the owner looks; the author reads only rclone listings) | Hash verification is available or download verification works; an interrupted upload leaves the earlier copy. What remains after a hard-deleted replacement (versions, trash) and for how long is recorded as **observed visibility** only. It does not establish a retention bound or physical erasure; the target's statement stays `unknown` unless the provider states an account-applicable bound (§3.5) |
````

Now:

````text
| P-14 Provider behavior (Gate 0, archive mode) | What the chosen provider does with uploads, verification, replacement and deletion | Upload, verify by hash and by download, and replace a single-copy archive several times with hard delete; interrupt an upload; list the provider's versions, trash and recycle bin through rclone and the provider's web view (the owner looks; the author reads only rclone listings) | Hash verification is available or download verification works; an interrupted upload leaves the earlier copy. What remains after a hard-deleted replacement (versions, trash) and for how long is recorded as **observed visibility** only. It does not establish a retention bound or physical erasure; the target's statement stays `unknown` unless the provider states an account-applicable bound (§3.5). **Run on 15 November 2026 on Google Drive** (`UPMS_Gate0_Probe_P14_Provider_2026-11-15.md`): both pass conditions met, with direct uploads; the partial-name and server-side-move sequence of the archive writer is not yet exercised on Drive |
````

### 0.55.6 owner actions

Was:

````text
   - choose the cloud provider and sign in to it with `rclone config`, which for Google Drive means first creating your own OAuth client;
   - store the recovery kit when archives are first enabled;
````

Now:

````text
   - keep the archive folder on Google Drive for UPMS only (§3.5);
   - store the recovery kit when archives are first enabled, as D-167 says;
````

### 0.55.7 probe status

Was:

````text
and P-13 and P-14, which wait for the owner's provider choice and sign-in
````

Now:

````text
and P-13, which needs the archive writer to run against the bound cloud target. **P-14 ran on 15 November 2026** on Google Drive and met its pass conditions (`UPMS_Gate0_Probe_P14_Provider_2026-11-15.md`)
````
