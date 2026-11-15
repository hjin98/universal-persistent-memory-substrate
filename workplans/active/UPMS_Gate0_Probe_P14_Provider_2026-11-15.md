# UPMS Gate 0 Probe P-14: Provider Behaviour of Google Drive, 15 November 2026

15 November 2026 · run and written by Claude (AI, Opus 5.5) at the owner's request ("Continue", after the author proposed running P-14) · **evidence record, not authority**: it accepts nothing and passes no gate

P-14 is defined by profile 0.54 §6 (`UPMS_Pilot_Profile_Binding_Candidate_0_54.md`, SHA-256 `c3390717a0fb21889274b7d0b8d0512af0b4a251e8ffc5110b0b87602b7eae8c`). The target is Google Drive (D-166, `UPMS_Owner_Decision_Cloud_Target_2026-11-15.md`).

## 1. Setup

| Item | Value |
| --- | --- |
| Remote | `upms-gdrive:`, created and signed in to by the owner with `rclone config`. Type `drive`, scope `drive.file`, not a shared drive, with the owner's own OAuth client. The owner then signed in again with `rclone config reconnect`, which they were advised to do once the app was published. Whether the app is in production has not been confirmed to the author. The author read the remote's settings only through `rclone config redacted`, with the credential lines filtered out |
| rclone | v1.76.0, installed by the owner with rclone's install script |
| Data | Random bytes only, never UPMS content: four files of 32 MiB, above rclone's 8 MiB chunked-upload cutoff, and one of 512 MiB for the interrupted upload |
| Place | One folder, `upms-probe/`, empty at the start. With `drive.file`, rclone sees nothing else in the owner's Drive |
| Script and output | `probes/gate0/p14_provider.py` (`3e54296067bbe382435a76be926f8a2ed05fbff951c7cb8d7156774480bf8d69`) and `probes/gate0/results/p14.json` (`ebab4c1b145014250d1b19d2a57326bb7f3ce5e7e18c7908f3b87afbc1cd745e`). The account's absolute quota figures were removed from the retained output, and their differences kept |
| Run | 15 November 2026, 16:21:53 to 16:23:31 UTC, one run |

The probe follows D4 0.48 §14.5's single-copy publication:
1. Each copy is uploaded under a new unique name, `upms-probe-<UTC>-<id8>.upmsarc`.
2. The copy is verified by the provider's hash and by a full download.
3. Only then is the previous copy removed, with hard delete (`--drive-use-trash=false`).
4. The removal is verified by listing the folder and the trash.

Nothing is overwritten or renamed.

## 2. Observations

| Step | Observation |
| --- | --- |
| **Hashes** | Drive reports MD5, SHA-1 and SHA-256 for every uploaded file. The provider's SHA-256 matched the local digest for all four copies |
| **Download verification** | A full download matched the local SHA-256 for all four copies |
| **Times** (32 MiB) | Upload 7.15 to 7.44 s, about 4.4 MiB/s. Download verification 7.69 to 8.23 s. Hard delete 0.91 to 1.07 s |
| **Replacement** (three times) | After each replacement, the folder listed only the new copy, and the trash listing held none of the removed copies |
| **Quota** | Over the whole run, used storage grew by exactly 33,554,432 bytes, the one copy left in place. Trashed bytes did not change (difference 0) |
| **Interrupted publication** | rclone was killed with SIGKILL 10 s into the 512 MiB upload, before it finished. Five seconds later: no object under the interrupted name in the folder or the trash; the current copy still matched by provider hash and by download; no quota change from the interrupted upload |
| **Left in place** | `upms-probe/upms-probe-20261115T162247Z-34670251.upmsarc`, for the owner's look at the web view |

## 3. Verdict against profile 0.54 §6

- **Met:** "Hash verification is available or download verification works". Both are available.
- **Met:** "an interrupted upload leaves the earlier copy".
- **Observed visibility, through rclone only, immediately after each step:** a hard-deleted replaced copy is in neither the folder nor the trash, and it no longer counts in the account's used or trashed storage.
  - This is visibility only. It establishes no retention bound and no physical erasure.
  - The target's retention statement stays `unknown` (profile 0.54 §3.5), so deletion status keeps replaced copies `provider_held` until the owner attests.
- **Not yet observed: the owner's web view.** The profile asks the owner to look, since the author reads only rclone's listings. rclone cannot list Drive's revisions.
  - Under D4's unique-name publication, each copy is uploaded once, so it should have one revision.
  - It is the owner's look that would confirm this, together with what Drive's trash shows.

## 4. Limits

- One run, at one time, from one host and network.
- 32 MiB copies, not an archive at the corpus envelope. P-13 measures that.
- One interruption point only: a client killed at 10 s. Network loss, a host crash, and a kill near the end of an upload were not tried.
- Visibility was checked within seconds; nothing was observed later.
- Nothing about the provider's internal copies, backups or legal holds can be seen from here.

## 5. Findings

- **None against the profile or D4.** The behaviour matches what profile 0.54 assumed for Google Drive.
- **Note for the next profile revision:** Drive offers SHA-256 directly, so verification can use it without a download. D4 §14.5's verification rule is unchanged by this. Whether a download check is still also wanted is a profile choice for that revision.
## 6. The owner's web-view check and clean-up (15 November 2026)

- **The owner looked at the Drive web view** and answered "Yes, as expected" to: one file in `upms-probe/`, one version under Manage versions, and no probe files in Trash. This is the owner's observation; the author did not see the web view.
- **Clean-up.** The author then removed the folder with `rclone purge --drive-use-trash=false`. Afterwards, rclone listed nothing at the remote's top level and nothing in its trash.

With the web-view check done, P-14's observations are complete for this run. The limits of §4 still apply, and the retention statement stays `unknown`.
