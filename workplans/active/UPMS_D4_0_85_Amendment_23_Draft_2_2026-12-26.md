# D4 0.85, evidence 1.89, core 6.34 and profile 0.60 · Amendment 23, draft 2: what a protection statement rests on

26 December 2026 · Written by Claude (AI, Opus 5.6), mostly in the words of Codex, the reviewer · **PROPOSED: not ratified.** Codex checks it, then you decide.

# For you

**One vote: may your start page estimate, from recent checks, what you would lose if this computer failed?**

**The price.** The estimate can be wrong. A backup can vanish or be damaged while its checks still look good, above all if the storage service keeps showing an old file list. Successful daily backups usually replace the file first. A later full check may download the whole file. That can be large, and your provider may charge for it.

**Yes (recommended).** The page counts a backup only if its file list was fetched within the last two minutes and the file was fully checked within the last 30 days. Both numbers are proposals; neither has been measured. For a new backup, the full check may use the storage service's fingerprint. Later full checks read the file. The detailed backup status shows both times and how the file was checked. After missed backups, slow storage, a restart or sleep, the page may say that protection could not be checked. The program still makes its own checks before it removes an old backup, updates or restores.

**No or blank.** The present rule stays: fresh proof about the file for every statement. It still needs a way to finish the start page on time.

The program must still be changed and tested.

# The texts, for the reviewer

SSDP 7.2.1 · D3 (core §§12.7, 14.2, T178), D4, evidence, profile §2. Base: everything ratified up to D-231, with Amendment 19 (A19). **Scientific record: none material:** backup rules only. Each old text stands once in its file, that of BK-2 and C-14.5-23 once in each cell. No other accepted amendment or open draft (11, 21, 22, 24) changes one.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_19_Draft_8_2026-12-25.md` (A19) | `b546ebc33dce34c1922243204e1e8757cc515c7fe0e92efa0906a47a2f738f6e` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` (core) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` (profile) | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |

**Why** (SERIOUS CHALLENGE to D3 and D4, F-RP51-01, decided by the vote). A19 requires evidence for each statement. A direct storage check can exceed the start-page budget (D4 §11.3 and BK-6).

## The rule

Old (D4 §14.5, in A19; the bullet's last sentence stays):
> - **Protects now.** A published archive protects now only while the same file's presence is verified. Base each statement of current protection on evidence that establishes the file's presence and identity for that statement. If either cannot be established, do not count the file. Keep the past success and the latest attempt separately.

New:
> - **Protects now.** For the protection statement alone, a published archive is **eligible** while it has no recorded exit and its target is configured with the binding under which it was published. It protects now, or **counts**, while it is eligible and has at its recorded final name a matching listing at most two minutes old and a successful full check at most 30 days old (initial defaults). For this use the two checks replace "Verified". Publication, retention, upgrade, restore and deletion keep their own checks. Keep the evidence for each target binding and published copy separately, apart from past publication and the latest backup attempt.
>   - **Full check.** At publication: step 2 and verification at the final name. Record whether it used read-back or an accepted provider digest. Later, read all bytes at the final name and compare size and digest with the published bytes. Either way, it earns credit only if the listing used for comparison is bound to that verified copy at the final name.
>   - **Listing.** It uses the name, size, digest, change time and file identity, as far as the target supplies them without a full file read. It matches only if the name is present and every available fact agrees with the full check. A missing name, a fact changed or no longer supplied, or other later evidence against the copy ends the match until a new full check succeeds. An incomplete listing or a failed attempt establishes no absence and renews no time.
>   - **Age.** Count elapsed time, time suspended included. A clock step, delayed answer or retry makes no observation younger. If the observation time is unknown, date a listing no later than the start of its request. An answer received after its usable interval earns no credit. After a restart or replay, make a new listing, and reuse a full check only if its age and binding can still be established. After an instance restore, each copy needs a new full read before it counts. Evidence of unknown age is unavailable.
>   - **Ruled out or undecided.** An eligible archive that does not count is ruled out while the latest complete listing, at most two minutes old, lacks its name, or once a completed full read finds other bytes there, until a full check succeeds. Otherwise it is undecided.
>   - **Work.** Check in the background, aiming at one listing per target per minute, with bounded work and waiting. On each target work from the newest eligible archive toward older ones as needed; each counts only on its own checks. A slow target or a failed copy discards no valid evidence for others and keeps no other target unchecked. The statement waits for no target operation. If checks fall behind, the ages decide.

## Places that refer to it

| Place | Old | New (⏎: line break) |
| --- | --- | --- |
| D4, glossary | What the instance would lose if this machine were lost, computed from the configuration and the inventory (§14.5) | What the instance knows about loss of this machine, including the dated archive estimate (§14.5) |
| D4 §14.3, archives only | Recovery up to the newest verified off-machine archive (core 6.29 §12.7, §14.2) | Machine-loss estimate, no verified off-machine archive, or uncertainty (§14.5) |
| D4 §14.3, same | A restore from that archive (§14.4); | A restore from a file that passes §14.4; |
| D4 §14.5, "Protection statement" | from the backup configuration and the inventory, as | from the backup configuration, the inventory and the check evidence, as |
| D4 §14.5, same | - the newest verified off-machine archive; | - the newest verified off-machine archive, with the time and age of its matching listing and, separately, of its last successful full check, and how that check was made; |
| D4 §14.5, same | whether one of core §12.7's three warnings holds. | which of core §12.7's four warnings hold. |
| D4 §14.5, same | within the L0 budget (§11.1). | within the L0 budget (§11.1). Status and L0 use the same conditions; several warnings share that one line. Label the time of an unsuccessful check "last tried". Show no check time for a conclusion drawn from configuration alone. |
| D4 §24, R-10 | the archive or `none` row instead (core 6.29 §12.7) | the applicable non-replica row instead (core §12.7, D4 §14.5) |
| Core §12.7, "Triggers" | ; what bounds the loss is the newest verified off-machine archive, whatever the schedule. | . The protection statement below gives the estimate for loss of this machine. |
| Core §12.7, "Protection statement" (in A19) | and currently verified protection, with the last successful publication shown separately: | and, for archives, an estimate under D4 §14.5. If an off-machine archive counts, the estimate gives its cut. Restore still verifies the chosen file. The last successful publication is shown separately: |
| Core §12.7, the table | \| Online replica \| Loss of this machine or its site \| | \| No archive on a remote target counts, and at least one is undecided (D4 §14.5) \| Process failure and restart \| Could not be checked. Any last successful publication is shown as history, any sync folder as declared \|⏎\| Online replica \| Loss of this machine or its site \| |
| Core §12.7, below the table | The statement is shown on | Use the online replica row while the replica counts. Otherwise use the newest archive on a remote target that counts, even if others could not be checked. If none counts, use the undecided row while one is undecided, else the first or second row. A declaration stays visible as a declaration.⏎⏎The statement is shown on |
| Core §12.7, the warnings | carries one warning line, in three cases: | carries one warning line, in four cases: |
| Core §12.7, same | is enabled and no verified off-machine archive exists (an owner-declared copy does not count); | is enabled, no archive on a remote target counts and at least one is undecided: "protection could not be checked";⏎- no online replica is enabled and none counts or is undecided: "no verified off-machine archive" (an owner-declared copy does not count); |
| Core §14.2, Recovery | the recovery point for loss of this machine is the newest verified off-machine archive. | the machine-loss estimate, no verified off-machine archive, or uncertainty, under §12.7. |
| Core, T178 | It warns, without blocking work, in three cases: no online replica is enabled and no verified off-machine archive exists (including when the first upload fails verification); the newest verified off-machine archive is older than twice its period; or the latest attempt failed, shown with the last success. | It gives the four warnings of §12.7 under their stated conditions, without blocking work, also when the first upload fails verification. |
| Profile §2, Recovery | recovery from machine loss up to the newest verified off-machine archive. | the machine-loss estimate, no verified off-machine archive, or uncertainty, under core §12.7. |
| Evidence, C-14.5-17 | and the three warnings, including the L0 line | under D4 §14.5, with both check times and ages, the kind of full check, the four warnings and the single L0 line |
| Evidence, BK-2 and C-14.5-23 (in A19), once in each | with current protection only if the file verifies. | with current protection only while the copy counts under §14.5. |
| Evidence, BK-6, mutants | while resynchronization is incomplete | while resynchronization is incomplete; a listing renews the full check; an expired or failed answer counts as absence; a full read of different bytes renews protection |

Old (evidence, BK-6, in A19):
> With one published off-machine archive and no replica, make that archive unreachable, and separately absent, without another publication. Require the last success to stay on record and current protection to stop counting that archive

New:
> Use a controlled clock. Start each branch from a proved publication with both checks current, no replica and no other off-machine copy; give it one fault. Require both check times on a positive result, the last success on record, and one matching L0 warning within budget where warned. **"No verified off-machine archive":** remove the name and complete a listing that omits it. **"Protection could not be checked":** withhold the listing answer past two minutes; let the full check expire while listings stay recent; restart, and look before the first usable listing; suspend past expiry; set the clock back and let the listing expire; restore with publication proof but only pre-restore checks; change a listed fact. **Damage behind an unchanged listing:** only the listing time advances, the copy stops counting when its full check expires, and a completed full read rejects it. **Binding:** replace the name between verification and its binding listing: no new full-check credit. **Several copies, added for this:** an older corrupt copy beside a sound newer one, and a checked copy beside a stalled target: the sound, checked copy counts. **Retention control:** on a target that requires reading the bytes, make the corrupt copy a required successor; its predecessor stays

## Review 1

F-A23-01 to -07 are taken over, shortened. **Changes of meaning against its words:**
- "Eligible" is now defined: a copy on a removed or rebound target is not.
- "Protects now" keeps its name and last sentence, which A19 uses elsewhere.
- A full read that finds other bytes rules a copy out.
- With nothing undecided, core §12.7's first or second row applies.
- BK-6 also sets the clock back; T178 keeps the failed first upload.

## Limits

- A provider may charge for a full read. A listed digest may describe the bytes received, not those it would serve now.
- After a machine restart only the wall clock can date a full check. Unless the code can show it was not set back, the file must be read again.
- A remote repointed to another account or folder is still not detected (D-172).
- F-A19-63 and F-B33-01 stay open.
- **Code.** In F90 (read by the reviewer) one worker shares a six-second transfer window across targets, and the statement ages out at two minutes. Separate evidence for both checks must be built.
