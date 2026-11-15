# UPMS Owner Decisions on Optional Backup and Its Targets, 15 November 2026 (D-163 and D-164)

15 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · owner decision record

**These are owner decisions.** They set the direction of a D3 revision, core 6.27. They ratify no text: core 6.26 stays accepted-current until 6.27 is reviewed outside the Claude family and ratified.

## 1. What the owner was shown and said

The author explained what the second machine of D-125 and D-152 is for: a synchronous database standby, the recovery log's synchronous off-site copy (D-65, D-84), the second member of the OpenBao key store, and the encrypted backups. The author also explained that the second machine cannot be the same machine.

The owner answered:

> "You're describing an automatic back-up system. That is safe but not always practical because not every user have an available second machine. I would suggest weakening the requirement so that the backup is highly recommended but optional, being able to turn on or off at any time. The system should support automatic (performed periodically or on events such as when the system is turned-off) and manual backup (on request by a command for example). The back up should at least support two modes: 1. A portable backup mode that generates an archiv (ideally compressed) that contains everything and can be re-loaded back into the system with one click. The archive can then be uploaded or transferred by the user to a second store manually. 2. An on-line second machine as you suggested, connected through ssh or other similar means."

The author replied with a protection table (none, portable archive, online second machine) and six refinements, and asked "Shall I record this as D-163 with my refinements and draft core 6.27?" The six refinements:
1. The archive is encrypted and carries its keys, under a recovery key the owner holds.
2. Deletion cannot reach archives copied elsewhere. Archives made before a deletion bring the deleted content back if this machine is lost and they are restored; the system lists them and never reports a deletion complete while one may exist.
3. A shutdown backup is a convenience, not a guarantee.
4. In online mode, saving waits while the second machine is unreachable; one recorded command switches to local-only.
5. OpenBao is needed only in online mode.
6. Automatic archives are on by default (daily and at shutdown), and the status warns when no archive has recently been copied off the machine.

The owner answered:

> "Yes, and look up how to interface with cloud storage services such as Google Drive, Mega, OneDrive etc. as well. Those should serve as another (and probably the most practical for my case) option. The automatic backup would work the same way, just that now the target "folder" is the folder in the cloud drive, being updated to the latest copy. (Also when doing the "backup", distinguish between keeping a single copy and updating it everytime, versus generating a new copy reflecting the time of the backup. I prefer the default to be a single updated copy, as it saves space. Generating a dated snapshot would require some policy, such as keeping the latest N copies)"

## 2. Decisions

| ID | Decision | Basis |
| --- | --- | --- |
| **D-163** | **Backup is optional and highly recommended.** <ul><li>**Enabled and disabled at any time** by the owner. Each change is recorded, and the instance always states what protection it has.</li><li>**Triggers:** automatic, both periodic and on events such as an orderly shutdown; and manual, on a command.</li><li>**Two methods**, usable together: a **portable archive** that is compressed, encrypted and complete, and restored in one step; and an **online second machine** reached over SSH or a similar authenticated channel.</li><li>**The six refinements of §1 are accepted as shown.**</li></ul> | The owner's two answers in §1 |
| **D-164** | **Archive targets include cloud drives, and the copy policy is chosen per target.** <ul><li>A **cloud drive** such as Google Drive, OneDrive or MEGA serves as an archive target. Automatic backup works the same as for a local folder.</li><li>**Copy policy.** A **single copy** is updated by each backup, and is the default because it saves space. **Dated copies** each reflect the time of their backup; they need a retention policy, such as keeping the latest N.</li></ul> | The owner's second answer in §1 |

## 3. What these decisions revise

| Earlier decision | Effect |
| --- | --- |
| **D-53**: the recovery log is applied before a restore serves | Kept. In archive-only mode, the log's latest off-machine copy is the archive's. |
| **D-65**: the recovery log has a synchronous off-site copy, with a recovery point of zero | Holds only when the online method is enabled. Otherwise the log's recovery point is the newest archive outside this machine, and a restore says so. |
| **D-84**: no commit that writes the log is acknowledged while the off-site copy is unreachable | Holds only while the online method is enabled. The owner may disable it, and that change is recorded (refinement 4). |
| **D-125**: a secondary node on another site | Becomes the optional online method. It is no longer required for Gate 0. |
| **D-126**: OpenBao with replicated storage | Required only with the online method. A single machine uses the local key store, with its keys carried in archives under the owner's recovery key (refinements 1 and 5). |
| **D-139**: unseal material and recovery credentials are kept offline by the owner | Extended to the archive recovery key. |
| **D-152**: name the second machine | No longer blocks Gate 0. It applies only if the owner enables the online method. |

## 4. Consequences and what this does not decide

- **The author drafts core 6.27** with only this change, for review by Astra (OpenAI family) and the owner's ratification. The D4 specification, the evidence specification and the pilot profile follow after it.
- **Gate 0:** once 6.27 is ratified, Gate 0 no longer waits for a second machine. It needs an archive round trip instead. Probes P-2, P-3, P-8 and P-10 move to qualifying the optional online method.
- **Products are left to D4.** Which tool reaches cloud drives (the author's candidate is rclone), the default N for dated copies, and the schedule are profile and D4 choices. Credentials and sign-ins for a cloud account are entered by the owner, never by the author, and are never stored in the repository.
- **Open owner questions:** which cloud drive the owner will use first, and whether the owner will create the OAuth client that Google Drive requires (§5).
- **Unchanged:** D1 1.22, D2 1.11, core 6.26 with its annexes, D4 0.41 with evidence 1.43 and bench 1.2, and owner decisions D-1 to D-162 except as §3 states. Gate 0 is not passed.

## 5. Research on cloud drives (author's notes; for the profile)

Checked on 15 November 2026 by web search. Facts that did not come from the providers' own documentation are marked as such.

- **One adapter.** rclone reaches Google Drive, OneDrive, MEGA, Dropbox, SFTP servers and S3-compatible stores through one command set. Its `copyto` and `check` commands, and its `.partial` temporary names on backends that support partial uploads, fit a replace-after-verify policy. Which backends support partial uploads differs: the documentation names local, FTP and SFTP. Elsewhere the safe order is to upload under a new name, verify it, and only then remove the old copy.
- **Google Drive.** rclone can use the `drive.file` scope, so it sees only the files it created. rclone's shared Google client ID is being retired during 2026, so the owner would create their own OAuth client in the Google API Console. Drive keeps earlier revisions of a file, typically for 30 days, and fewer once a file has 100 revisions. Trash keeps files for 30 days.
- **OneDrive.** rclone's OneDrive backend covers personal and business accounts and verifies with QuickXorHash. The recycle-bin retention reported for personal accounts is 30 days, and 93 days for business accounts; the sources conflict, so this is to be checked in the profile. Version history is kept.
- **MEGA.** rclone logs in with the account's email, password and an optional 2FA code, not OAuth, so the owner enters these. Third-party sources, not MEGA's own documentation, report that the rubbish bin keeps files for 30 days by default (configurable on paid plans) and that earlier versions are kept for about 30 days.
- **Consequence for deletion.** Each provider keeps earlier versions and trash beyond UPMS's control. Deletion status must list them as provider-held copies until the provider's stated retention passes. The archive is encrypted before it leaves the machine, so the provider holds only ciphertext.

Sources: [rclone Google Drive](https://rclone.org/drive/), [rclone forum: Google Drive action required](https://forum.rclone.org/t/google-drive-and-google-photos-users-action-required/54005/), [rclone MEGA](https://rclone.org/mega/), [rclone copyto](https://tip.rclone.org/commands/rclone_copyto), [rclone check](https://rclone.org/commands/rclone_check/), [Google Drive API: manage revisions](https://developers.google.com/drive/manage-revisions), [Liverpool IT: OneDrive recycle bin](https://liverpool.ac.uk/it/my-files/onedrive/recovering-files), [Cloudwards: versioning comparison](https://www.cloudwards.net/best-cloud-storage-for-versioning).
