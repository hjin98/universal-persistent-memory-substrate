# D4 0.85, evidence 1.89, core 6.34 and profile 0.60 · Amendment 23, draft 5: what a protection statement rests on

26 December 2026 · Written by Claude (AI, Opus 5.6), after four reviews by Codex · **PROPOSED: not ratified.** Codex checks it, then you decide.

# For you

**One vote: may the backup status tell you when your backup was last checked, instead of proving it afresh at every look?** Your start page only shows a warning when needed.

**The price.** The status says what the program saw, and when. It does not promise that a restore will work today. A backup can vanish or be damaged after a check, and a storage service can send an old file list. A full check reads the whole file. That can take long and cost money.

**Yes (recommended).** For the newest backup away from this computer that passes, the status shows two dates: when the whole file was last read and found right, and when the file was last seen in the storage place's list. For a new backup, the storage service's fingerprint may replace the reading; the status says so. You are warned if no backup away from this computer was read within 30 days, seen within two minutes, and not since found missing or wrong. Both numbers are unmeasured proposals. The program still makes its own checks before it removes an old backup, updates or restores.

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
>   - **Two dated facts.** *Read:* all bytes at the final name were read and had the published size and SHA-256. At publication the existing verification of the final name counts, also by an accepted provider digest; the status says which. *Listed:* a complete listing of the target showed the name with the published size and no different SHA-256. Each fact bears the time at which its look began, and claims nothing about any later time.
>   - **Bad and failed looks.** A full read that finds other bytes is a bad look; so is a complete listing without the name, or with another size or SHA-256. A listing begun before the archive had its final name says nothing about it. A bad look is shown with its time and stands until a good look of the same kind that began after it ended. A look that fails, is incomplete, or cannot tell a missing folder from an unreachable one changes nothing. It is shown as failed, with its time.
>   - **Limits.** An archive protects now while *Read* is at most 30 days old, *Listed* is at most two minutes old (initial defaults, applied when the statement is made), no bad look stands, and *Read* began after the last bad listing ended. A date later than the present clock meets no limit. A **verified off-machine archive**, here, in §14.3, in core §§12.7 and 14.2 and in Profile 0.60's Recovery row, is an off-machine archive that protects now. An off-machine archive that does not, though no bad look stands, **could not be checked**.
>   - **Looks no longer used.** Use no look begun before an instance restore, or before the archive's target was removed or moved. Other changes of the configuration end none.
>   - **Work.** Look in the background, never for a question. Aim at one listing per target per minute. Read an archive in full only when its last good read nears or no longer meets its limit, and no newer archive on that target protects now. After a failed or bad read, wait longer before each new one. Repeat a read whose end is not on record. No slow target, long read or failing archive keeps a listing, another target or another archive from its turn. A read may take longer than a listing; if a file is too large for the supported bounds, say so.

## Places that refer to it

| Place | Old | New (⏎: line break) |
| --- | --- | --- |
| D4, glossary | What the instance would lose if this machine were lost, computed from the configuration and the inventory (§14.5) | What the instance knows about loss of this machine, with the dates of its last looks at the archives (§14.5) |
| D4 §14.3, archives only | Recovery up to the newest verified off-machine archive (core 6.29 §12.7, §14.2) | What the protection statement reports (§14.5; core §12.7) |
| D4 §14.3, same | A restore from that archive (§14.4); | A restore from a file that passes §14.4; |
| D4 §14.5, "Protection statement" | from the backup configuration and the inventory, as | from the backup configuration, the inventory and the recorded looks, as |
| D4 §14.5, same | - the newest verified off-machine archive; | - the newest verified off-machine archive or, without one, the newest off-machine archive, with its two dates, how it was read, and any standing bad look and last failed look with their times; |
| D4 §14.5, same | whether one of core §12.7's three warnings holds. | which of core §12.7's four warnings hold. |
| D4 §14.5, same | within the L0 budget (§11.1). | within the L0 budget (§11.1). Status and L0 use the same conditions; several warnings share that one line. Show no time of a look for a conclusion drawn from the configuration or the records alone. |
| D4 §24, R-10 | the archive or `none` row instead (core 6.29 §12.7) | the applicable non-replica row instead (core §12.7, D4 §14.5) |
| Core §12.7, "Triggers" | ; what bounds the loss is the newest verified off-machine archive, whatever the schedule. | . The protection statement below reports what is known about loss of this machine. |
| Core §12.7, "Protection statement" (in A19) | and currently verified protection, with the last successful publication shown separately: | and, for archives, from dated looks (D4 §14.5). These do not promise that a restore will work. The last successful publication is shown separately: |
| Core §12.7, the table, head | \| Enabled \| Survives \| | \| Enabled \| Protection shown \| |
| Core §12.7, first row | \| Nothing, or only targets on this machine \| Process failure and restart \| Everything \| | \| No off-machine archive that is verified or could not be checked, and no declaration \| Process failure and restart \| No off-machine recovery established \| |
| Core §12.7, third row | \| Loss of this machine, up to the newest verified off-machine archive \| Everything committed after that archive, including deletions, restrictive controls and objections \| | \| The newest verified off-machine archive: its cut, when it was last read and found right, and when it was last listed \| Everything committed after that cut, including deletions, restrictive controls and objections; more if the file has changed since those dates \| |
| Core §12.7, before the last row | \| Online replica \| Loss of this machine or its site \| | \| No verified off-machine archive, but one that could not be checked (D4 §14.5) \| Process failure and restart \| Not known; its last looks are shown \|⏎\| Online replica \| Loss of this machine or its site \| |
| Core §12.7, below the table | The statement is shown on | Use the online replica row while the replica counts. Otherwise use the newest verified off-machine archive, even if others could not be checked; without one, the row for one that could not be checked; without that, the declared row if a declaration applies, else the first. Always show a declaration as such and past publication as history.⏎⏎The statement is shown on |
| Core §12.7, the warnings | carries one warning line, in three cases: | carries one warning line, in four cases: |
| Core §12.7, same | is enabled and no verified off-machine archive exists (an owner-declared copy does not count); | is enabled, there is no verified off-machine archive and one could not be checked: "protection could not be checked";⏎- no online replica is enabled and there is no off-machine archive that is verified or could not be checked: "no verified off-machine archive" (an owner-declared copy does not count); |
| Core §14.2, Recovery | the recovery point for loss of this machine is the newest verified off-machine archive. | for loss of this machine, what the protection statement reports (§12.7). |
| Core, T178 | It warns, without blocking work, in three cases: no online replica is enabled and no verified off-machine archive exists (including when the first upload fails verification); the newest verified off-machine archive is older than twice its period; or the latest attempt failed, shown with the last success. | It gives the four warnings of §12.7 under their stated conditions, without blocking work, also when the first upload fails verification. |
| Profile §2, Recovery | recovery from machine loss up to the newest verified off-machine archive. | for machine loss, what the protection statement reports (core §12.7). |
| Evidence, C-14.5-17 | and the three warnings, including the L0 line | under D4 §14.5, with both dates, the kind of read, bad and failed looks, the four warnings and the single L0 line |
| Evidence, BK-2 and C-14.5-23 (in A19), once in each | with current protection only if the file verifies. | with current protection only while it protects now under §14.5. |
| Evidence, BK-6, mutants | while resynchronization is incomplete | while resynchronization is incomplete; a listing renews the read date or lifts a bad read; a failed look changes a date or counts as absence; a look from before a restore or a moved target is used |

Old (evidence, BK-6, in A19):
> With one published off-machine archive and no replica, make that archive unreachable, and separately absent, without another publication. Require the last success to stay on record and current protection to stop counting that archive

New:
> Use a controlled clock and, for off-machine cases, a provider binding that the target rules classify as off-machine. **Nothing published off this machine,** with the replica disabled: start with a configured remote target; let its first backup fail; publish only to a place on this machine, once as a local target and once through a remote adapter; restore without surviving proof of publication, with a valid file on the target. Each time require "no verified off-machine archive" without the time of a look, beside any recorded failure. Start every other run from a published archive with both dates current, no replica and no other off-machine copy; give it one fault. Require the last success on record throughout, both dates where it protects now and, where warned, one matching L0 warning within budget. **New archive.** Right after publication both dates stand, without a second read; a listing begun before does not count against it. **Failed looks.** Fail the listings, once with an error that also fits a missing folder, and separately the reads: the dates stay, the failure is shown with its time, and "protection could not be checked" begins when the date passes its limit, before any new look. **Bad read.** Corrupt the bytes behind an unchanged listing: the read date does not move until the next read, which gives "no verified off-machine archive". Later good listings do not lift it and cause no new read each minute. Restore the bytes: a later good read lifts it. **Bad listing.** Omit the name, and separately show another size or SHA-256: "no verified off-machine archive". Show the right entry again: "protection could not be checked" until a new good read. **Crossing looks.** End a good look that began before a bad one of its kind ended: the bad one stands. Deliver a bad one after a good one that began later: it changes nothing. **Looks no longer used.** After an instance restore with surviving proof, and separately after the target is removed and added again: "protection could not be checked" until new looks of both kinds. A change of the schedule changes nothing. **Turns.** During a long read, and beside a stalled target, other listings go on. **Several archives.** An older corrupt one beside a sound newer one, and a checked one beside a stalled target, raise no warning about checking. One that could not be checked beside a declared folder: its row, and the declaration shown. **Retention control.** On a target that requires reading the bytes, corrupt a required successor that protects now, behind an unchanged listing: removal is withheld. With the intact successor the predecessor leaves by its own recorded exit

## Change map

**Against draft 4.** Gone: the tie between a listing and the bytes, the order of crossing observations, the states "eligible", "ruled out" and "undecided", the comparison of change times and file identities, the rules for elapsed time, and the new full read after a restart. For each fact there remain its date and whether a bad look stands.

**Cases that the simple reading let through, and the words that close them:**

| Case | Closed by |
| --- | --- |
| A file goes missing, and another of the same size appears under its name. The old read date would still count | "*Read* began after the last bad listing ended" |
| Good listings follow a read of damaged bytes | "of the same kind" |
| The service lists another SHA-256 for the same size | "no different SHA-256" |
| A restore brings back a good date from before a bad look; a moved target keeps the dates of the old place | "Looks no longer used" |
| A read finds damage, and the program stops before recording it | "Repeat a read whose end is not on record" |
| The clock goes back, and an old date lies ahead | "A date later than the present clock" |

**Review 4.**

| Finding | Answer |
| --- | --- |
| F-A23-28 | Not applicable: no tie. Each fact is true on its own, whatever the provider supplies |
| F-A23-29 | Taken: ambiguous missing folder, class fixed at publication, a differing listed digest. The rest is not applicable |
| F-A23-30 | Replaced by one sentence on bad looks |
| F-A23-31 | Taken, shorter |
| F-A23-32 | Taken where the case remains; BK-2's insertion is not needed |
| F-A23-33 | "For you" is new. No service is shut out any more |
| F-A23-34, -35 | Limits |

## Limits

- Damage or loss after a look stays unseen until the next one, and longer if the service serves an old list or its digest describes the bytes received. A replacement of the same size between two listings stays unseen until the next read. The dates say how old the knowledge is.
- Dates follow this computer's clock. If it is set back, a look can seem younger by that step.
- A provider may charge for a full read. A file too large to read within the supported bounds could not be checked once its first date passes the limit.
- The ages, sizes and costs are unmeasured (F-A23-19).
- Open as before: F-A19-63, F-B33-01, the archive manifest (F-A23-09), unseen repointing (D-172), and the missing warning while an enabled replica is ineffective (F-A23-20).
- **Code.** The F96 copy that Codex reviewed still uses P51S's provisional observer: 24 hours, tested when the listing is made, checks lost with every restart and settings change, one time for both checks, and "not checked yet". It must follow §14.5 and core §12.7 before it can claim them.
