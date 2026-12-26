# D4 0.85, evidence 1.89, core 6.34 and profile 0.60 · Amendment 23, draft 6: what a protection statement rests on

26 December 2026 · Written by Claude (AI, Opus 5.6), after five reviews by Codex · **PROPOSED: not ratified.** Codex checks it, then you decide.

# For you

**One vote: may the backup status show when your backup was last checked, instead of proving it afresh each time?**

**The price.** The dates do not promise that a restore will work today. A backup can vanish or be damaged after a check, and a storage service can send an old file list. A full check reads the whole file, which can take long and cost money. A crash can call for another one.

**Yes (recommended).** The status shows the newest backup away from this computer with two good checks: its contents within 30 days, its entry in the storage place's file list within two minutes. For a new backup, the service's fingerprint may replace the reading. Both numbers are unmeasured proposals. The start page only shows warnings. Two change, unless a live copy on a second computer is switched on:
- **"Protection could not be checked":** a saved backup still lacks a check. Check the connection to the storage, or make a new backup.
- **"No verified off-machine archive":** no backup away from this computer is on record, or each was last found missing or wrong. Make a new backup.

The warnings about an old backup and a failed attempt stay. The program still makes its own checks before it removes an old backup, updates or restores.

**No or blank.** The present rule stays: fresh proof for every statement. It still needs a way to finish the start page on time.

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

**Why** (SERIOUS CHALLENGE to D3 and D4, F-RP51-01, decided by the vote). A19 requires evidence for each statement. A direct storage check can exceed the start-page budget (D4 §11.3 and BK-6). So the statement reports dated looks and derives little from them.

## The rule

Old (D4 §14.5, in A19, the whole bullet):
> - **Protects now.** A published archive protects now only while the same file's presence is verified. Base each statement of current protection on evidence that establishes the file's presence and identity for that statement. If either cannot be established, do not count the file. Keep the past success and the latest attempt separately. "Verified off-machine archive", here, in §14.3, in core §§12.7 and 14.2 and in Profile 0.60's Recovery row, means one on a `remote` target that protects now.

New:
> - **Protects now.** The protection statement reports what was last seen of an archive, and when. For this statement alone, these looks replace the demand of "Verified" to re-establish presence and identity. Publication, retention, upgrade, restore and deletion keep their own checks.
>   - **Which archives.** Those with proof under "Published" and no recorded exit, on a target still configured at the place of their publication. An **off-machine archive** is one on a `remote` target that was established at publication to be off this machine under the existing target rules. A sync folder stays declared.
>   - **Two dated facts.** *Read:* all bytes at the final name were read and had the published size and SHA-256. At publication the existing verification of the final name counts, also by an accepted provider digest; the status says which. *Listed:* a complete listing of the target showed the name with the published size and no different SHA-256. Publication supplies this fact only by such a listing. Each fact bears the time at which its look began, and claims nothing about any later time.
>   - **Bad looks.** A look is bad if it definitely finds, at the archive's own place, other bytes, another size or SHA-256, or no such file. A complete listing without the name counts as this, and so does a definite answer that the folder does not exist there. A bad look stands until a good read and a good listing have both begun after it ended, in the service's own recorded order, not the clock's. Where this cannot be established, it stands. A look that no longer runs and whose end is not on record (an unrecorded look) asks for the same two looks; until then the archive could not be checked.
>   - **Looks that change nothing.** Any other look without a good result has failed, such as one that was stopped or incomplete, or got no clear answer. Show it as failed, with its time. A listing begun before the archive had its final name says nothing about it. Use no look begun before an instance restore, or before the archive's target was removed or moved. Other changes of the configuration end no look.
>   - **Limits.** An archive protects now while *Read* is at most 30 days old, *Listed* is at most two minutes old (initial defaults, applied when the statement is made), and no bad or unrecorded look stands against it. A date later than the present clock meets no limit. A **verified off-machine archive**, here, in §14.3, in core §§12.7 and 14.2 and in Profile 0.60's Recovery row, is an off-machine archive that protects now. An off-machine archive that does not, though no bad look stands, **could not be checked**.
>   - **Work.** Look in the background, never for a question. Record the start of each look before it, and its result after. Aim at one listing per target per minute. Read an archive in full when it needs a new good read, or its last one nears its limit, and no newer archive on that target protects now. After a failed or bad read, wait before each new one, longer each time and longer than a listing interval, unless the listing changes; meanwhile other archives take their turn. No slow target or long read keeps a listing or another target from its turn. A read may take longer than a listing; if a file is too large for the supported bounds, say so.

## Places that refer to it

| Place | Old | New (⏎: line break) |
| --- | --- | --- |
| D4, glossary | What the instance would lose if this machine were lost, computed from the configuration and the inventory (§14.5) | What the instance knows about loss of this machine, with the dates of its last looks at the archives (§14.5) |
| D4 §14.3, archives only | Recovery up to the newest verified off-machine archive (core 6.29 §12.7, §14.2) | What the protection statement reports (§14.5; core §12.7) |
| D4 §14.3, same | A restore from that archive (§14.4); | A restore from a file that passes §14.4; |
| D4 §14.5, "Protection statement" | from the backup configuration and the inventory, as | from the backup configuration, the inventory and the recorded looks, as |
| D4 §14.5, same | - the newest verified off-machine archive; | - the newest verified off-machine archive; without one, the newest that could not be checked; without that, the newest off-machine archive. With it, its dates, the kind of its full check, and any bad, unrecorded or last failed look with its time; |
| D4 §14.5, same | whether one of core §12.7's three warnings holds. | which of core §12.7's four warnings hold. |
| D4 §14.5, same | within the L0 budget (§11.1). | within the L0 budget (§11.1). Status and L0 use the same conditions; several warnings share that one line. Show no time of a look for a conclusion drawn from the configuration or the records alone. |
| D4 §24, R-10 | the archive or `none` row instead (core 6.29 §12.7) | the applicable non-replica row instead (core §12.7, D4 §14.5) |
| Core §12.7, "Triggers" | ; what bounds the loss is the newest verified off-machine archive, whatever the schedule. | . The protection statement below reports what is known about loss of this machine. |
| Core §12.7, "Protection statement" (in A19) | and currently verified protection, with the last successful publication shown separately: | and, for archives, from dated looks (D4 §14.5). These do not promise that a restore will work. The last successful publication is shown separately: |
| Core §12.7, the table, head | \| Enabled \| Survives \| | \| Enabled \| Protection shown \| |
| Core §12.7, first row | \| Nothing, or only targets on this machine \| Process failure and restart \| Everything \| | \| No off-machine archive that is verified or could not be checked, and no declaration \| Process failure and restart \| No off-machine recovery established \| |
| Core §12.7, second row | \| Archive with only owner-declared off-machine targets, such as a sync-client folder \| | \| An owner-declared off-machine copy, such as in a sync-client folder, and no off-machine archive that is verified or could not be checked \| |
| Core §12.7, third row | \| Loss of this machine, up to the newest verified off-machine archive \| Everything committed after that archive, including deletions, restrictive controls and objections \| | \| The newest verified off-machine archive: its cut, the date and kind of its full check, and the date of its listing. A basis for an estimate, not a promise that a restore will work \| What was committed after that cut, including deletions, restrictive controls and objections; more if the archive proves unusable \| |
| Core §12.7, before the last row | \| Online replica \| Loss of this machine or its site \| | \| No verified off-machine archive, but one that could not be checked (D4 §14.5) \| Process failure and restart \| Not known; its last looks are shown \|⏎\| Online replica \| Loss of this machine or its site \| |
| Core §12.7, below the table | The statement is shown on | Use the online replica row while the replica counts. Otherwise use the newest verified off-machine archive, even if others could not be checked; without one, the row for one that could not be checked; without that, the declared row if a declaration applies, else the first. Always show a declaration as such and past publication as history.⏎⏎The statement is shown on |
| Core §12.7, the warnings | carries one warning line, in three cases: | carries one warning line, in four cases: |
| Core §12.7, same | is enabled and no verified off-machine archive exists (an owner-declared copy does not count); | is enabled, there is no verified off-machine archive and one could not be checked: "protection could not be checked";⏎- no online replica is enabled and there is no off-machine archive that is verified or could not be checked: "no verified off-machine archive" (an owner-declared copy does not count); |
| Core §14.2, Recovery | the recovery point for loss of this machine is the newest verified off-machine archive. | for loss of this machine, what the protection statement reports (§12.7). |
| Core, T178 | It warns, without blocking work, in three cases: no online replica is enabled and no verified off-machine archive exists (including when the first upload fails verification); the newest verified off-machine archive is older than twice its period; or the latest attempt failed, shown with the last success. | It gives the four warnings of §12.7 under their stated conditions, without blocking work, also when the first upload fails verification. |
| Profile §2, Recovery | recovery from machine loss up to the newest verified off-machine archive. | for machine loss, what the protection statement reports (core §12.7). |
| Evidence, C-14.5-17 | and the three warnings, including the L0 line | under D4 §14.5, with both dates, the kind of full check, bad, unrecorded and failed looks, the four warnings and the single L0 line |
| Evidence, BK-2 and C-14.5-23 (in A19), once in each | with current protection only if the file verifies. | with current protection only while it protects now under §14.5. |
| Evidence, BK-2 (in A19), two remote targets | Publish to A, then cause a write failure on B. | Give A a good read and a good listing under §14.5 wherever current protection is asserted. Publish to A, then cause a write failure on B. |
| Evidence, BK-6, mutants | while resynchronization is incomplete | while resynchronization is incomplete; a listing renews the read date or lifts a bad look; a failed look changes a date or counts as absence; an unrecorded look is forgotten; a look from before a restore or a moved target is used |

Old (evidence, BK-6, in A19):
> With one published off-machine archive and no replica, make that archive unreachable, and separately absent, without another publication. Require the last success to stay on record and current protection to stop counting that archive

New:
> Use a controlled clock and, for off-machine cases, a provider binding that the target rules classify as off-machine. **Nothing published off this machine,** with the replica disabled: start with a configured remote target; let its first backup fail; publish only to a place on this machine, once as a local target and once through a remote adapter; restore without surviving proof of publication, with a valid file on the target. Each time require "no verified off-machine archive" without the time of a look, beside any recorded failure. Start each run on one archive from a proved off-machine publication with both dates current, no replica and no other off-machine copy, and give it one fault. "Two new looks" are a good read and a good listing, both begun after the fault ended. **New archive.** Start empty. Publish with a good listing begun after the final name exists, once with read-back and once with an accepted provider digest: dates and kind shown, protection at once, no second read. Without that listing, or with one past its limit when publication ends: the past success, and "protection could not be checked". A listing begun before the final name gives neither a date nor a bad look. **Failed looks.** Let one date at a time reach its limit while the other stays current and the refresh fails; for the listing also with an incomplete answer and an access error shaped like a missing folder. The failure is shown with its time and the good dates stay. Protection holds at the limit and ends just after it, before any new look: "protection could not be checked". **Bad looks.** Corrupt the bytes behind an unchanged listing; omit the name; remove the folder, with a definite answer; show another size; show another SHA-256. Each gives "no verified off-machine archive" when found. A good listing alone does not lift it and causes no new read at the next tick. Two new looks lift it, also when the old read is one day old. **Crossing looks.** A good look begun before the bad one ended does not help to lift it. An omission delivered after a later good listing, with an older read, stands. A bad read delivered after two new looks does not. **Clock.** Step the clock back so that only the read date, then only the listing date, lies ahead: "protection could not be checked". A step does not let an earlier look lift a bad one. **Unrecorded looks.** Kill the service after a read met bad bytes, and separately after a listing omitted the name, before the result is on record. After the restart, before any look and after a failed one: "protection could not be checked", with the past success shown. Two new looks end it; a bad one gives "no verified off-machine archive". **Looks no longer used.** Restore the instance with surviving proof; remove the target and add it again; move it, with a look at the old place in flight until after the move. Each time "protection could not be checked" until two new looks. A change of the schedule changes nothing. **Turns.** During a read longer than the listing interval, a listing of the same target finishes within its own time; then the read counts. Beside a target that stalled first, a healthy target's listing finishes in its own time. While a bad newest archive waits, an older sound one is read and protects now. **Several archives.** A sound newest one beside a corrupt older one, and a checked one beside a stalled target, raise no warning about checking. With the newest bad and an older one past its read limit: the row and dates of the older one. One that could not be checked beside a declared folder: its row, and the declaration shown. **Warnings.** In every run both status commands and L0 agree, with one L0 line within budget where warned and none otherwise. With both dates current, an old archive and a failed attempt together give both conditions on that line. **Retention control.** On a target that requires reading the bytes, corrupt a required successor that protects now, behind an unchanged listing: removal is withheld. With the intact successor the predecessor leaves by its own recorded exit

## Change map

**Against draft 5.** One rule for every bad look replaces four: after it, a good read and a good listing must both begin. The cautious result covers what cannot be ordered or was not recorded.

**The cases, played through this text.** "Bad looks" is the rule of that name.

| Case that could reassure falsely | What the text gives |
| --- | --- |
| 1. A file goes missing; another of the same size takes its name | The omission stands until a new read |
| 2. Good listings follow a read of damaged bytes | The bad read stands until a new read |
| 3. Same size, but the listing shows another SHA-256 | A bad look |
| 4. A restore or a moved target brings old dates | Those looks are not used |
| 5. The service stops after it saw damage or a gap, before recording it | The end is not on record: could not be checked |
| 6. The clock goes back | The recorded order decides about bad looks; a date ahead meets no limit |
| 7. An omission arrives after a later good listing | It stands: no read began after it |

| Case that could warn needlessly | What the text gives |
| --- | --- |
| 1. A listing from before the new archive had its name | Says nothing about it |
| 2. A short outage, an orderly restart, a changed schedule | Dates stay; an unfinished look has failed |
| 3. A damaged or unreachable older archive beside a sound newer one | No warning about checking |
| 4. A file returns, and its last read is only a day old | Read again at once, not after 30 days |

**Review 5.**

| Finding | Answer |
| --- | --- |
| F-A23-36 | Taken in "Bad looks". Otherwise: a good listing alone never clears a bad listing, so the warning stays "no verified off-machine archive" until the new read. One rule instead of one for each kind |
| F-A23-37 | Taken in "Work" |
| F-A23-38 | Settled by the last sentence of "Bad looks". Otherwise: an unrecorded listing also asks for a new read |
| F-A23-39 | Taken |
| F-A23-40 | Taken, shorter |
| F-A23-41 | Taken; BK-2's sentence applies "wherever current protection is asserted" |
| F-A23-42 | Taken, shorter, by the one rule |
| F-A23-43 | Taken, shorter, with what the owner can do |
| F-A23-44, -45 | Limits |

## Limits

- Damage or loss after a look stays unseen until the next one, and longer if the service serves an old list or its digest describes the bytes received. A replacement of the same size between two listings stays unseen until the next read. The dates say how old the knowledge is.
- Dates follow this computer's clock. If it is set back, a good look can seem younger by that step.
- After a crash during a listing, every archive of that target needs a new full read before it counts.
- A provider may charge for a full read. A file too large to read within the supported bounds could not be checked once its first date passes the limit.
- The ages, sizes and costs are unmeasured (F-A23-19).
- Open as before: F-A19-63, F-B33-01, the archive manifest (F-A23-09), unseen repointing (D-172), and the missing warning while an enabled replica is ineffective (F-A23-20).
- **Code.** The F97 copy that Codex reviewed still uses P51S's provisional observer: 24 hours, tested when the listing is made, checks lost with every restart and settings change, one time for both checks, no dates from publication, and some unclear errors read as an empty folder. It must follow §14.5 and core §12.7 before it can claim them.
