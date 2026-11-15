# UPMS Owner Decision on the Pilot's Cloud Target, 15 November 2026 (D-166)

15 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · owner decision record

**This is an owner decision.** It answers question 4 of `UPMS_Owner_Questions_9_2026-11-15.md` (SHA-256 `829ab108fcf8d768de916ca53ea9eae871c09de1d20bc736fa57ae18119fd922`) in part. The author asked: "Which cloud drive will you use for the archives?" The owner answered **"Google Drive"**.

## Decision

| ID | Decision | Basis |
| --- | --- | --- |
| **D-166** | **The pilot's off-machine archive target is Google Drive**, reached through rclone with the `drive.file` scope and an OAuth client the owner creates in their own Google Cloud project, as profile 0.54 specifies for this provider. | The owner's answer. It fills the provider that profile 0.54 marks **OWNER**. |

## What it does not decide

- **Sign-in is still the owner's.** The owner installs rclone, creates the OAuth client and runs `rclone config`. The author enters no credential. The client secret and token live in the owner's rclone configuration, never in the repository or in any UPMS record.
- **The profile is unchanged.** Profile 0.54 stays a proposal. The revision that names Google Drive as the provider will also carry probe P-14's observations, so it waits for the probes.
- **Retention stays `unknown`.** Google's published figures (about 30 days for revisions and trash) are not relied on (profile 0.54 §3.5), and probe P-14 records only observed visibility.
- **Question 5** (custody of the recovery kit) is still open.
- **Unchanged:** every accepted text, and owner decisions D-1 to D-165.

## Source

rclone's Google Drive documentation (<https://rclone.org/drive/>, section "Making your own client_id"), read on 15 November 2026. It says the shared client ID "is being retired and will stop working during 2026", and it describes leaving the app in Testing mode as working, except that "any grants will expire after a week".
