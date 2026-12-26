# D4 0.85, evidence 1.89, core 6.34 and profile 0.60 · Amendment 23, draft 3: what a protection statement rests on

26 December 2026 · Written by Claude (AI, Opus 5.6), mostly in the words of Codex, the reviewer · **PROPOSED: not ratified.** Codex checks it, then you decide.

# For you

**One vote: may the backup status estimate, from earlier checks, what you would lose if this computer failed?** Your start page only shows a warning when needed.

**The price.** The estimate can be wrong. A backup can vanish or be damaged while its checks still look good, especially if the storage service sends an old file list. Later full checks read the whole file. That can take long, cost money and need repeating, as after a restart or a restore. If a check runs out, or a file is too large to check, the status says that protection could not be checked, even if the backup is fine.

**Yes (recommended).** The status counts a backup kept away from this computer only while a matching file list is at most two minutes old and a full check at most 30 days old. Both numbers are unmeasured proposals. For a new backup, the full check may use the storage service's fingerprint of the file. The status shows when each check was made, and how the full one was done. The program still makes its own checks before it removes an old backup, updates or restores.

**No or blank.** The present rule stays: fresh proof about the file for every statement. It still needs a way to finish the start page on time.

After a yes the program must be changed and tested.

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

Old (D4 §14.5, in A19, the whole bullet):
> - **Protects now.** A published archive protects now only while the same file's presence is verified. Base each statement of current protection on evidence that establishes the file's presence and identity for that statement. If either cannot be established, do not count the file. Keep the past success and the latest attempt separately. "Verified off-machine archive", here, in §14.3, in core §§12.7 and 14.2 and in Profile 0.60's Recovery row, means one on a `remote` target that protects now.

New:
> - **Protects now.** These rules serve the protection statement alone. "Verified", "Published" and the checks for publication, retention, upgrade, restore and deletion keep their other uses.
>   - **Eligible.** A copy is eligible if it is published, has no recorded exit, and the current configuration still names its target under the binding of its publication. The records decide this, without a check of the target.
>   - **Counts.** An eligible copy counts, or protects now, while it has at its recorded final name a matching listing at most two minutes old and a successful full check at most 30 days old (initial defaults), both measured when the statement is made. An **off-machine archive** is a copy on a `remote` target established to be off this machine under the existing target rules. A **verified off-machine archive**, here, in §14.3, in core §§12.7 and 14.2 and in Profile 0.60's Recovery row, is one that counts. A sync folder stays declared. Keep the evidence for each target binding and copy separately, apart from past publication and the latest backup attempt.
>   - **Full check.** At publication: the existing verification of the written bytes and of the final name, one act for a direct upload. Record whether the final one used read-back or an accepted provider digest. Later: a read of the whole file at the final name that finds the published size and digest. If publication evidence does not establish these two values, a later read earns no credit. Either way, take the facts for later comparison only from a listing tied to the very file that was verified. Equal listings before and after a read tie it only if they show a digest, file identity or change time. The check is dated at its completion, and only a new full check renews it.
>   - **Listing.** It gives the name, and the size, digest, change time and file identity as far as the target supplies them without a full read. It is usable if it is complete and at most two minutes old. It matches a copy if it shows the name and every available fact agrees with the full check. A usable listing without the name, or with a fact changed or no longer supplied, ends the match; so does other conclusive evidence against the copy. Then only a new full check helps. A failed, late or incomplete answer proves nothing and leaves earlier evidence as it was. An older answer never displaces a newer one.
>   - **Age.** Count elapsed time, time suspended included. A clock step, delayed answer or retry makes nothing younger. If its observation time is unknown, a listing dates from the start of its request. A service restart or replay needs a new listing; an earlier full check stands only if its age through any shutdown, its binding and the absence of later evidence against it can be established. After an instance restore, each copy needs a new full read. Removing or rebinding a target ends the evidence for its copies; other changes of the configuration end none.
>   - **Ruled out or undecided.** An eligible copy that does not count is ruled out while the latest usable listing lacks its name, or after a completed full read found other bytes there, until later usable evidence shows that the file changed. Otherwise it is undecided. With nothing published, as after a first start or a failed first backup, no copy is eligible, so nothing is undecided.
>   - **Work.** Check in the background, aiming at one listing per target per minute. Work from the newest eligible copy toward older ones as needed, each on its own checks. Bound the work so that no slow target, long read or failed copy holds up the statement, a listing or another target, or discards valid evidence for another copy. A supported full read must have the time to finish, even if it takes longer than a listing. A partial read earns no credit; a resumed one only if all its bytes are tied to the same file. If a file cannot be fully checked within the supported bounds, show that reason.

## Places that refer to it

| Place | Old | New (⏎: line break) |
| --- | --- | --- |
| D4, glossary | What the instance would lose if this machine were lost, computed from the configuration and the inventory (§14.5) | What the instance knows about loss of this machine, including the dated archive estimate (§14.5) |
| D4 §14.3, archives only | Recovery up to the newest verified off-machine archive (core 6.29 §12.7, §14.2) | Machine-loss estimate, no verified off-machine archive, or uncertainty (§14.5) |
| D4 §14.3, same | A restore from that archive (§14.4); | A restore from a file that passes §14.4; |
| D4 §14.5, "Protection statement" | from the backup configuration and the inventory, as | from the backup configuration, the inventory and the check evidence, as |
| D4 §14.5, same | - the newest verified off-machine archive; | - the newest verified off-machine archive, with the time and age of its own matching listing and, separately, of its own last full check, and how that check was made; |
| D4 §14.5, same | whether one of core §12.7's three warnings holds. | which of core §12.7's four warnings hold. |
| D4 §14.5, same | within the L0 budget (§11.1). | within the L0 budget (§11.1). Status and L0 use the same conditions; several warnings share that one line. In the detailed statement, label the time of an unsuccessful check "last tried", next to that attempt. Show no check time for a conclusion drawn from the configuration or the records alone. |
| D4 §24, R-10 | the archive or `none` row instead (core 6.29 §12.7) | the applicable non-replica row instead (core §12.7, D4 §14.5) |
| Core §12.7, "Triggers" | ; what bounds the loss is the newest verified off-machine archive, whatever the schedule. | . The protection statement below gives the estimate for loss of this machine. |
| Core §12.7, "Protection statement" (in A19) | and currently verified protection, with the last successful publication shown separately: | and, for archives, an estimate under D4 §14.5. If an off-machine archive counts, the estimate gives its cut. Restore still verifies the chosen file. The last successful publication is shown separately: |
| Core §12.7, the table, head | \| Enabled \| Survives \| | \| Enabled \| Protection shown \| |
| Core §12.7, first row | \| Nothing, or only targets on this machine \| Process failure and restart \| Everything \| | \| No off-machine archive established, and no declaration applies \| Process failure and restart \| Everything, as far as UPMS can establish \| |
| Core §12.7, third row | \| Loss of this machine, up to the newest verified off-machine archive \| Everything committed after that archive, including | \| Estimated recovery through the cut of the newest verified off-machine archive \| Changes after that cut may be lost, including |
| Core §12.7, before the last row | \| Online replica \| Loss of this machine or its site \| | \| No off-machine archive counts, and an eligible one is undecided (D4 §14.5) \| Process failure and restart \| Could not be checked \|⏎\| Online replica \| Loss of this machine or its site \| |
| Core §12.7, below the table | The statement is shown on | Use the online replica row while the replica counts. Otherwise use the newest off-machine archive that counts, even if other copies could not be checked. If none counts but an eligible one is undecided, use the undecided row. Otherwise use the declared row if a declaration applies, else the first. Always show a declaration as such and past publication as history.⏎⏎The statement is shown on |
| Core §12.7, the warnings | carries one warning line, in three cases: | carries one warning line, in four cases: |
| Core §12.7, same | is enabled and no verified off-machine archive exists (an owner-declared copy does not count); | is enabled, no off-machine archive counts and an eligible one is undecided: "protection could not be checked";⏎- no online replica is enabled, no off-machine archive counts and no eligible one is undecided: "no verified off-machine archive" (an owner-declared copy does not count); |
| Core §14.2, Recovery | the recovery point for loss of this machine is the newest verified off-machine archive. | the statement gives the machine-loss estimate, no verified off-machine archive, or uncertainty, under §12.7. |
| Core, T178 | It warns, without blocking work, in three cases: no online replica is enabled and no verified off-machine archive exists (including when the first upload fails verification); the newest verified off-machine archive is older than twice its period; or the latest attempt failed, shown with the last success. | It gives the four warnings of §12.7 under their stated conditions, without blocking work, also when the first upload fails verification. |
| Profile §2, Recovery | recovery from machine loss up to the newest verified off-machine archive. | the statement gives the machine-loss estimate, no verified off-machine archive, or uncertainty, under core §12.7. |
| Evidence, C-14.5-17 | and the three warnings, including the L0 line | under D4 §14.5, with both check times and ages, the kind of full check, the four warnings and the single L0 line |
| Evidence, BK-2 and C-14.5-23 (in A19), once in each | with current protection only if the file verifies. | with current protection only while the copy counts under §14.5. |
| Evidence, BK-6, mutants | while resynchronization is incomplete | while resynchronization is incomplete; a listing renews the full check; an expired or failed answer counts as absence; a full read of different bytes renews protection |

Old (evidence, BK-6, in A19):
> With one published off-machine archive and no replica, make that archive unreachable, and separately absent, without another publication. Require the last success to stay on record and current protection to stop counting that archive

New:
> Use a controlled clock. **Nothing published:** start with a configured remote target, and separately let its first backup fail. Before any check, require "no verified off-machine archive" without a check time, in the second run beside the failed attempt. For each single-copy branch, start from a proved publication with both checks current, no replica and no other off-machine copy; give it one fault. Require both check times on a positive result, the last success on record and, where warned, one matching L0 warning within budget. **Absent.** Complete a listing that omits the name: "no verified off-machine archive". Show the name again: "protection could not be checked", and credit only after a bound full check. **Undecided.** Fail a refresh while the last match is usable: the copy counts until that match expires, then "protection could not be checked". Require the same after the full check expires under a match obtained just before, also after a later backward clock step; after suspension past expiry; and after a changed fact. **Restart.** After a service restart the copy is undecided until a new listing; with a reusable full check that listing suffices. After an instance restore it does not. **Damage behind an unchanged listing.** Defer the full read past expiry: only the listing time advances, the copy stops counting at expiry, and the completed read rules it out. **Binding.** Replace the name between verification and its binding listing: no new full-check credit. **Configuration.** Remove, and separately rebind, the target while its checks are fresh: its copy stops counting at once. Copies on untouched targets keep their checks. **Long read.** During a supported full read longer than one listing window, listings and another target's checks go on. Only the complete bound read earns credit. **Several copies.** Set an older corrupt copy beside a sound newer one, and a checked copy beside a stalled target: the sound, checked copy counts, without an unchecked-protection warning. Set an undecided copy beside a declared folder: require the undecided row, and the declaration shown. **Retention control.** On a target that requires reading the bytes, make the corrupt copy a required successor: its predecessor stays

## Review 2, finding by finding

| Finding | Place | Taken |
| --- | --- | --- |
| F-A23-10 | "Eligible", "Counts"; core §12.7 | Yes |
| F-A23-11 | "Full check" | Yes, with one test for "tied" (below) |
| F-A23-12 | "Listing", "Ruled out or undecided" | Yes, "usable" defined |
| F-A23-13 | "Age"; Limits | Yes; a removed or rebound target always needs a new full check |
| F-A23-14 | "Work" | Yes |
| F-A23-15 | Core §12.7, §14.2; profile; D4 "Protection statement" | Yes, except one cell (below) |
| F-A23-16 | BK-6 | Yes |
| F-A23-17 | "For you" | Yes, shortened |
| F-A23-18 to -20 | Limits | Yes |

**Answered otherwise:**
- **"Tied".** The review leaves open when equal listings around a read suffice. Here they do if they show a digest, file identity or change time. A replacement that keeps all of these also passes every later listing, so a stricter test here would shut out targets without protecting more.
- **First row, last cell.** The review has "No off-machine recovery established". "Everything, as far as UPMS can establish" says the same and keeps the plain warning.

**Added:** the case with nothing published, in the rule and in BK-6. Draft 2's changes against review 1 stay where the review leaves them.

## Limits

- A provider may charge for a full read. A listed digest may describe the bytes received, not those it would serve now.
- After a machine reboot, a saved clock reading alone cannot establish elapsed age. Without an established age the archive needs a full read.
- A file too large or a target too slow for the supported bounds never gets a later full check. Its protection stays undecided once the first check expires.
- A remote repointed to another account or folder is still not detected (D-172).
- Open as before: F-A19-63, F-B33-01, the archive manifest (F-A23-09), and the missing warning while an enabled replica is ineffective (F-A23-20).
- **Code.** F95 holds P51S's provisional observer. It has a 24-hour full-check limit, tested when the listing is made, no durable check records, one time for both checks, and a warning "not checked yet" that this text does not know. It must follow §14.5 and core §12.7 before it can claim them. P51S's three provisional sentences then fall away.
