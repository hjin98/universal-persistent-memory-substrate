# D4 0.85, evidence 1.89, core 6.34 and profile 0.60 · Amendment 23, draft 7: what a protection statement rests on

26 December 2026 · Written by Claude (AI, Opus 5.6), partly in Codex's words · **PROPOSED: not ratified.** Codex checks it, then you decide.

# For you

**One vote: may the backup status show when your backup was last checked, instead of proving it afresh each time?**

**The price.** The dates do not promise that a restore will work today. A backup can vanish or be damaged after a check, and a storage service can send an old file list. A full check reads the whole file, which can take long and cost money. After a crash it may be needed again.

**Yes (recommended).** The status uses the newest backup away from this computer that passes two checks: its contents within 30 days, and its entry in the storage's file list within two minutes. It shows when each began. For a new backup, the storage service's fingerprint may stand for the contents check. Both limits are unmeasured proposals. With slow storage even a sound backup may never pass.

If no backup passes, the start page warns you, unless a live copy on a second computer is switched on:
- **"Protection could not be checked":** a backup at a place you still use needs a check.
- **"No verified off-machine archive":** there is none, or each was found missing or wrong and needs both checks again.

Then look at the storage connection and the backup status. Warnings about an old backup or a failed attempt stay. A synced folder counts only as your own statement. Removals, updates and restores keep their own checks.

**No or blank.** The present rule stays: fresh proof for every statement. It still needs a way to finish the start page on time.

After a yes the program must still be changed.

# The texts, for the reviewer

SSDP 7.2.1 · D3 (core §§12.7, 14.2, T178), D4, evidence, profile §2. Base: everything ratified up to D-231, with Amendment 19 (A19). **Scientific record: none material:** backup rules only. Each old text stands once in its file, that of BK-2 and C-14.5-23 once in each cell. No other accepted amendment or open draft changes one.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_19_Draft_8_2026-12-25.md` (A19) | `b546ebc33dce34c1922243204e1e8757cc515c7fe0e92efa0906a47a2f738f6e` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` (core) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` (profile) | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |

**Why** (SERIOUS CHALLENGE to D3 and D4, F-RP51-01, decided by the vote). A19 requires evidence for each statement; a storage check can exceed the start-page budget (D4 §11.3).

## The rule

Old (D4 §14.5, in A19, the whole bullet):
> - **Protects now.** A published archive protects now only while the same file's presence is verified. Base each statement of current protection on evidence that establishes the file's presence and identity for that statement. If either cannot be established, do not count the file. Keep the past success and the latest attempt separately. "Verified off-machine archive", here, in §14.3, in core §§12.7 and 14.2 and in Profile 0.60's Recovery row, means one on a `remote` target that protects now.

New:
> - **Protects now.** The protection statement reports what was last seen of an archive, and when. For it alone, these looks replace the demand of "Verified" to re-establish presence and identity. Publication, retention, upgrade, restore and deletion keep their own checks.
>   - **Which archives.** Those with proof under "Published" and no recorded exit, on a target still configured at the place of their publication. An **off-machine archive** is one on a `remote` target that was established at publication to be off this machine under the existing target rules. A sync folder stays declared.
>   - **Two dated facts.** *Read:* all bytes at the final name were read and had the published size and SHA-256. The verification of the final name at publication counts, also by an accepted provider digest; the status says which. *Listed:* a complete listing of the target showed the name with the published size and no different SHA-256. Publication alone does not supply it. Each fact shows the start date of the good look that was entered last, among those that still count, and says nothing about any later time.
>   - **Results.** A look is *bad* if it definitely finds, at the archive's own place, other bytes, another size or SHA-256, or no such file. A complete listing without the name finds no such file; so does a definite answer that the folder does not exist there. A look that ends without a good or bad result, as after an unclear answer, has *failed*: show it with its time; it changes nothing else. A listing gives its own result for each archive that had its final name, or may have had it, when the listing was entered; it concerns no other.
>   - **Doubt.** Enter each look durably before it is sent, and close its entry together with its result. An archive falls into doubt when one of these is recorded: a bad result; a look given up, or found open when the service starts; an instance restore; the removal or move of its target. A lost listing: every archive that it concerns. Doubt ends only when a good read and a good listing, both entered after the latest doubt, are on record. The order of entry decides, never a clock, the end of a look or the arrival of its result. A look entered before a doubt gives no credit after it, but a bad result always raises a new doubt. Looks given up, or entered before a restore, removal or move, are discarded, whatever arrives later. Other changes of the configuration raise no doubt.
>   - **Limits.** An archive protects now while it is not in doubt, *Read* is at most 30 days old and *Listed* at most two minutes (initial defaults, applied when the statement is made). A date ahead of the clock meets no limit. A **verified off-machine archive**, here, in §14.3, in core §§12.7 and 14.2 and in Profile 0.60's Recovery row, is an off-machine archive that protects now. One that does not is **found bad** while a doubt that a bad result raised has not ended; otherwise it **could not be checked**.
>   - **Work.** Look in the background, never for a question. Aim at one listing per target each minute. Give an archive a turn for a full read when it has no good read entered after its latest doubt, or that read nears its limit, and no newer archive on that target protects now. After a failed or bad read, wait before the next one, longer than a listing interval and longer each time, unless its listed facts change; meanwhile other archives take their turn. No slow target or long read holds up a listing or another target. If a file is too large for the supported bounds, say so.

## Places that refer to it

| Place | Old | New (⏎: line break) |
| --- | --- | --- |
| D4, glossary | What the instance would lose if this machine were lost, computed from the configuration and the inventory (§14.5) | What the instance knows about loss of this machine, with the dates of its last looks at the archives (§14.5) |
| D4 §14.3, archives only | Recovery up to the newest verified off-machine archive (core 6.29 §12.7, §14.2) | What the protection statement reports (§14.5; core §12.7) |
| D4 §14.3, same | A restore from that archive (§14.4); | A restore from a file that passes §14.4; |
| D4 §14.5, "Protection statement" | from the backup configuration and the inventory, as | from the backup configuration, the inventory and the recorded looks, as |
| D4 §14.5, same | - the newest verified off-machine archive; | - the newest verified off-machine archive; without one, the newest that could not be checked; without that, the newest off-machine archive. With it, its dates, the kind of its full check, and any doubt or last failed look, with cause and time; |
| D4 §14.5, same | whether one of core §12.7's three warnings holds. | which of core §12.7's four warnings hold. |
| D4 §14.5, same | L0 budget (§11.1). | L0 budget (§11.1). Status and L0 use the same conditions; several warnings share that one line. Show no time of a look for a conclusion drawn from the configuration or the records alone. |
| D4 §24, R-10 | the archive or `none` row instead (core 6.29 §12.7) | the applicable non-replica row instead (core §12.7, D4 §14.5) |
| Core §12.7, "Triggers" | ; what bounds the loss is the newest verified off-machine archive, whatever the schedule. | . The protection statement below reports what is known about loss of this machine. |
| Core §12.7, "Protection statement" (in A19) | and currently verified protection, with the last successful publication shown separately: | and, for archives, from dated looks (D4 §14.5). The last successful publication is shown separately: |
| Core §12.7, the table, head | \| Enabled \| Survives \| | \| Enabled \| Protection shown \| |
| Core §12.7, first row | \| Nothing, or only targets on this machine \| Process failure and restart \| Everything \| | \| No off-machine archive that is verified or could not be checked, and no declaration \| Process failure and restart \| No off-machine recovery established \| |
| Core §12.7, second row | \| Archive with only owner-declared off-machine targets, such as a sync-client folder \| | \| An owner-declared off-machine copy, such as in a sync-client folder, and no off-machine archive that is verified or could not be checked \| |
| Core §12.7, third row | \| Loss of this machine, up to the newest verified off-machine archive \| Everything committed after that archive, including deletions, restrictive controls and objections \| | \| The newest verified off-machine archive: its cut, the date and kind of its full check, and the date of its listing. A basis for an estimate, not a promise that a restore will work \| Changes after the saved point may be lost, including deletions, restrictive controls and objections. More may be lost if the backup cannot be used \| |
| Core §12.7, before the last row | \| Online replica \| Loss of this machine or its site \| | \| No verified off-machine archive, but one that could not be checked (D4 §14.5) \| Process failure and restart \| Not known; its last looks are shown \|⏎\| Online replica \| Loss of this machine or its site \| |
| Core §12.7, below the table | The statement is shown on | Use the online replica row while the replica counts. Otherwise use the newest verified off-machine archive, even if others could not be checked; without one, the row for one that could not be checked; without that, the declared row if it applies, else the first. Always show a declaration as such.⏎⏎The statement is shown on |
| Core §12.7, the warnings | carries one warning line, in three cases: | carries one warning line, in four cases: |
| Core §12.7, same | is enabled and no verified off-machine archive exists (an owner-declared copy does not count); | is enabled, there is no verified off-machine archive and one could not be checked: "protection could not be checked";⏎- no online replica is enabled and there is no off-machine archive that is verified or could not be checked: "no verified off-machine archive" (an owner-declared copy does not count); |
| Core §14.2, Recovery | the recovery point for loss of this machine is the newest verified off-machine archive. | for loss of this machine, what the protection statement reports (§12.7). |
| Core, T178 | in three cases: no online replica is enabled and no verified off-machine archive exists (including when the first upload fails verification); the newest verified off-machine archive is older than twice its period; or the latest attempt failed, shown with the last success. | in the four cases of §12.7, also when the first upload fails verification. |
| Profile §2, Recovery | recovery from machine loss up to the newest verified off-machine archive. | for machine loss, what the protection statement reports (core §12.7). |
| Evidence, C-14.5-17 | and the three warnings, including the L0 line | under D4 §14.5, with both dates, the kind of full check, doubts and failed looks, the four warnings and the single L0 line |
| Evidence, BK-2 and C-14.5-23 (in A19), once in each | After restart accept completion once all required evidence is durable, with current protection only if the file verifies. | After restart, allow completion once all required publication evidence is durable. Withhold a usable listing in one run and require publication history without current protection for the new copy. Then supply the checks required by §14.5 and require current protection. |
| Evidence, BK-2 (in A19), two remote targets | Publish to A, then cause | Publish to A. Before asserting current protection, give A both usable checks under §14.5, and keep them usable through any assertion after restart. Then cause |
| Evidence, BK-6, mutants | while resynchronization is incomplete | while resynchronization is incomplete; a listing renews the read date; a good listing alone ends a doubt; a failed look changes a date or counts as absence; an open look is forgotten; a look entered before a doubt gives credit |

Old (evidence, BK-6, in A19):
> With one published off-machine archive and no replica, make that archive unreachable, and separately absent, without another publication. Require the last success to stay on record and current protection to stop counting that archive

New:
> Use a controlled clock and, for off-machine cases, a provider binding classified as off-machine. **N** is "no verified off-machine archive", **C** "protection could not be checked". **Nothing published off this machine,** replica disabled: start with a configured remote target; let its first backup fail; publish only to a place on this machine, as a local target and through a remote adapter; restore without surviving proof of publication, with a valid file on the target. Each gives N without the time of a look, beside any recorded failure. Start each run below from one proved off-machine publication with both dates current, no replica and no other off-machine copy; give it one fault. Throughout, the past success stays shown, and both status commands and L0 agree: one L0 line within budget where warned, else none. "Doubt" requires no credit after a new good listing alone, and credit after a good read and a good listing, both entered after it. **New archive.** From empty, publish with a good listing entered after the final name exists, once with read-back and once with an accepted provider digest: dates and kind shown, protection at once, no second read. Without that listing, or with one past its limit at the end: C. A listing entered earlier gives neither date nor doubt. **Failed looks.** Let one date at a time reach its limit while the refresh fails, for the listing also by an incomplete answer and an access error shaped like a missing folder. Protection holds at the limit; just after it, before any new look: C. **Bad results.** Make the read due before its date expires, corrupt the bytes and see the read complete. Separately omit the name; remove the folder, with a definite answer; show another size; show another SHA-256. Each gives doubt and N; a sound archive in the same listing keeps its credit. After a bad read the same listed facts bring no new read at the next tick; after a repaired omission a new read starts, though the old one is a day old. **Open looks.** Kill the service after a read met bad bytes, and separately after a listing omitted a name, before the result is on record. At the restart, and after a failed look: doubt and C; for the listing, on every archive named before its entry and no other. With no look open, a restart keeps dates and credit before any request; a recorded bad result stands. **Late results.** A good look entered before a doubt and ended after it does not help to end it. An omission delivered after a later good listing gives doubt. An older good read delivered last leaves the newer date. A given-up look gives doubt, and its later result nothing. **Clock.** Step it back so that one date at a time lies ahead: C. With both dates usable, a step between a doubt and the looks around it changes nothing. **Restore, removal, move.** After an instance restore with surviving proof, or a target removed and added again: doubt and C; a look entered before the removal has no effect. Move the target with a look in flight: N without the time of a look; good looks there earn nothing without a publication. A changed schedule changes nothing. **Turns.** During a read longer than the listing interval, a listing of the same target finishes in time; then the read counts. Beside a target that stalled first, a healthy one refreshes its listing before expiry. While a bad newest archive waits, an older sound one is read and protects now. **Several archives.** A sound newest one beside a corrupt older one, or a checked one beside a stalled target: neither N nor C. The newest bad and an older one past its read limit, also beside a declared folder: C, the older one's row and dates, and the declaration. An old archive and a failed attempt: both conditions on one line. **Retention control.** Where retention must read the bytes, corrupt a required successor that protects now, behind an unchanged listing: removal is withheld. With it intact, the predecessor leaves by its own recorded exit

## Change map

**Against draft 6.** "Doubt" replaces the comparison of ends. Its boundary is the moment of its own record.

**Doubt:** a file returns with the same size after an omission; good listings follow a bad read; another SHA-256 is listed; an omission arrives late; the service stops with a look open; a restore; a target removed and added again. **No credit:** a good look entered before the doubt. **No doubt:** an outage, a clock step, a restart with nothing open, a changed schedule, another archive's bad result, a listing that runs while the archive is published. **Needless doubt:** a bad look arrives after two newer good ones. The rule cannot tell which observation is older, so one more read follows. A program that runs one look of a kind at a time avoids it.

**Review 6.** F-A23-46: settled by "Doubt". -47: taken in its words. -48, -51: as worded. -49, -52: shortened. -50: taken, except the last case above. -53, -54: Limits. "Doubt" also settles -36, -38 and -42 of review 5.

## Limits

- A list can be stale or miss a same-size replacement, and a listed digest may describe the bytes received. A check can always finish too late or exceed the supported size, even for a sound archive.
- A clock step can distort the ages shown. Ages, sizes and costs are unmeasured.
- A crash during a listing asks for a new full read of each archive that it concerned.
- Open: F-A19-63, F-B33-01, the archive manifest (F-A23-09), unseen repointing (D-172), and the missing archive warnings while an enabled replica is ineffective (F-A23-20).
- **Code.** F98's provisional observer works in memory and can take an unclear error for an empty folder. It must change.
