# D4 0.85, evidence 1.89, core 6.34 and profile 0.60 · Amendment 23, draft 9: what a protection statement rests on

26 December 2026 · Written by Claude (AI, Opus 5.6), partly in Codex's words · **PROPOSED: not ratified.** Codex checks it, then you decide.

# For you

**One vote: may the backup status show when your backup was last checked, instead of proving it afresh each time?**

**The price.** The dates do not promise that a restore will work today. A backup can be lost after a check, and a storage service can send an old file list. One check reads the whole file, which can take long and cost money. Both checks can be needed again after a check is cut off, a computer restart, a restore, a storage place removed and added again, or late news that a file was missing or wrong. Until both have run, the estimate can disappear and a warning can return.

**Yes (recommended).** The status estimates what you could recover if this computer were lost. A backup counts only if:
- the program can prove that it saved it away from this computer;
- it is at a place you still use;
- no record says that it was retired.

Of these, the status uses the newest that passed two checks, and shows when each check began:
- **Contents:** started at most 30 days before the status is shown. For a new backup, a matching fingerprint from the storage service can supply this check.
- **File list:** started at most two minutes before. It must show the expected name and size. Any fingerprint it supplies for comparison must agree.

Both age limits are proposals, not measured yet.

If none passes, the start page shows one of two warnings. Switching on the copy to a second computer turns both off, even while that copy is out of date.
- **"Protection could not be checked":** at least one backup that counts needs usable checks, and no finding of a missing or wrong file still applies to it. This can happen even to a sound backup, for example if checks finish too late or old records lack the details to compare.
- **"No verified off-machine archive":** no backup counts, or a finding of a missing or wrong file still applies to each one.

Then make sure that the storage can be reached. Warnings about an old backup or a failed attempt stay. A synced folder does not count; it is shown only as your own statement. Removals, updates and restores keep their own checks.

**No or blank.** The present rule stays: fresh proof for every statement. It still needs a way to finish the start page on time.

After a yes the program must still be changed.

# The texts, for the reviewer

SSDP 7.2.1 · D3 (core §§12.7, 14.2, T178), D4, evidence, profile §2. Base: everything ratified up to D-231, with Amendment 19 (A19). **Scientific record: none material:** backup rules only. Each old text stands once in its file, that of BK-2 and C-14.5-23 once in each cell. No other accepted amendment or open draft (11, 21, 22) changes one.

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
>   - **Two dated facts.** *Read:* all bytes at the final name were read and had the published size and SHA-256. The verification of the final name at publication counts, also by an accepted provider digest; the status says which. *Listed:* a complete listing of the target showed the name with the published size and no different SHA-256. Publication alone does not supply it. Use the expected size and digest only if established from evidence tied to the publication. If either cannot be established, give neither date credit and show that reason. A comparison whose expected value is missing is failed. Each fact shows the start date of the good look that was entered last, among those that still count, and says nothing about any later time.
>   - **Results.** Use a result only if it is bound to the archive's recorded place of publication and final name. An unresolved binding is a failed look. A look is *bad* if it definitely finds other bytes, another size or SHA-256, or no such file. A complete listing without the name finds no such file; so does a definite answer that the folder does not exist there. A look that ends without a good or bad result, as after an unclear answer, has *failed*: show it with its time; it changes nothing else.
>   - **Listings and several archives.** A completed listing gives a separate result for each archive that had already reached its final name at that target when the listing was entered, even if proof of publication comes later or the file has since vanished. If the archive first reached its final name after entry, the listing has no effect on it. If that order is unclear, report a failed look for that archive. A listing given up or found open raises doubt for every archive at that target that may already have reached its final name at entry.
>   - **Doubt.** Enter each look durably before sending it. Keep the entry order and the archives it concerns recoverable. Close each entry once, together with its result or the record that the look was given up. The closure records any doubt for all affected archives, or carries enough information to recover it as part of that same record. Before serving protection or entering new looks at startup, close all looks left open as given up. Discard any later delivery for a closed entry.
>
>     A bad result or a given-up look puts each affected archive in doubt. An instance restore and a recorded target removal or move also put affected archives in doubt, as part of the same change. Discard looks from before that restore, removal or move, including later deliveries and after a return to the old target. Other configuration changes leave looks usable.
>
>     Doubt ends when a good read and a good listing entered after its latest record are both on record. A good look entered earlier gives no credit, whenever its result arrives. A bad result of a still-open look raises doubt when recorded, even after newer good looks. A recorded bad result stands through later given-up looks until doubt ends, or until a restore, removal or move discards it. Use entry order for doubt and elapsed time for age. Show the clock dates at entry and apply the future-date rule under "Limits".
>   - **Limits.** An archive protects now while it is out of doubt and usable elapsed age from entry is at most 30 days for *Read* and two minutes for *Listed*. These are initial defaults, applied when the statement is made. Time asleep or stopped counts. A wall-clock step cannot make a look younger. A fact is unusable if its date is ahead of the clock, or if the service cannot establish that it is within its age limit. A **verified off-machine archive**, here, in §14.3, in core §§12.7 and 14.2 and in Profile 0.60's Recovery row, is an off-machine archive that protects now. One that does not is **found bad** while a recorded bad result stands; otherwise it **could not be checked**.
>   - **Work.** Look in the background, never for a question. Aim at one listing per target each minute. Give each archive a turn for a full read when its *Read* is missing, unusable, older than its latest doubt or nearing expiry, and no newer archive on that target protects now; but not while its expected size or digest cannot be established. After a failed or bad read, wait a finite time longer than a listing interval before retrying. Increase that wait after each further failed or bad read while the file's listed presence, size and reported SHA-256 stay the same. A change in one of those file facts can bring the read forward. Give other archives their turns during the wait. No slow target or long read holds up a listing or another target. If a file is too large for the supported bounds, say so.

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
> Use a controlled clock and, for off-machine cases, a provider binding classified as off-machine. **N** is "no verified off-machine archive", **C** "protection could not be checked". Keep past successes visible. In every run compare both status commands and the one L0 warning line within budget, with no line where no warning applies. For single-archive fault runs, begin with one proved publication away from this machine, both dates current and no replica or other off-machine copy. The runs on publication, several copies and retention state their own setups. In each doubt test with a copy still eligible, sample before retry, after only one new good check, and after both new good checks are recorded and usable. Enter the new checks after the latest doubt. Require no credit at the first two samples and credit at the last. For a move, require no credit for the old publication at the new place. Where the program prevents an overlap of the same kind, hold the first look until its result is recorded and verify that the second cannot enter early; test the crossing of a read and a listing separately. **Nothing published off this machine,** replica disabled: start with a configured remote target; let its first backup fail; publish only to a place on this machine, as a local target and through a remote adapter; restore without surviving proof of publication, with a valid file on the target. Each gives N without the time of a look, beside any recorded failure. **New archive.** From empty, publish with a good listing entered after the final name exists, once with read-back and once with an accepted provider digest: dates and kind shown, protection at once, no second read. Without that listing, or with one past its limit at the end: C. Enter a listing before the final name exists and complete it after publication, once with and once without the name: neither changes the archive. Enter one with the final name in place but publication still unproved: once publication is proved, it supplies its own date. Seed a proved publication for which the expected digest cannot be recovered from evidence tied to that publication. Keep its file and place usable, with no newer protecting copy. Observe a due read turn. Require the past success to remain, C with the missing-digest reason, neither date credited and no full read started. **Failed looks.** Let one date at a time reach its limit while the refresh fails, for the listing also by an incomplete answer and an access error shaped like a missing folder. The failed attempt is shown with its time, and both good dates are unchanged. Protection holds at the limit; just after it, before any new look: C. Keep the recorded target configured. In separate runs supply a matching listing and an omission from a different place for an otherwise current look. Require a failed look with its time, unchanged good dates, and no new doubt. **Clock.** Expire the listing while the read is current, then step the clock back so that both dates would appear current: C without a new result. Separately step back until the read date lies ahead, and keep the clock steady with the listing usable: a new read starts and recovers credit before the old date arrives. **Bad results.** Make the read due before its date expires, corrupt the bytes and see the read complete. Separately omit the name; remove the folder, with a definite answer; show another size; show another SHA-256. Each gives doubt and N. After a bad read the same listed facts bring no new read at the next tick; after a repaired omission a new read starts, though the old one is a day old. With a bad result on record, give up a new look: N until doubt ends. **Open looks.** Kill the service after a read met bad bytes, before the result is on record: doubt and C after the restart. Hold a listing entered for two previously checked copies. Give a third copy its final name and prove its publication after the listing entered. Give the third copy a check only if it can get one while the listing is held. Keep a checked copy on another target. Stop before the listing's result is recorded and interrupt startup again during settlement. Before any new look, inspect recovered doubt for each copy. Require doubt for both earlier copies and none for the third or the copy on the other target. Require the other target's credit to survive. With no look open, a restart keeps dates and credit before any request; a recorded bad result stands. For the clean service restart, keep the elapsed ages establishable and within their limits. **Late results.** Run each same-kind overtake only where the program allows that overlap. Otherwise use the serialization control for that kind. In all programs run the crossing of a read and a listing, and deliver a late result for a given-up look. A good look entered before a doubt and ended after it does not help to end it. An omission delivered after a later good listing gives doubt. An older good read delivered last leaves the newer date. Hold an observed bad result of a still-open look, let a newer good read and a newer good listing give credit, then deliver it: doubt and N. A given-up look gives doubt, and its later result nothing. **Restore, removal, move.** After an instance restore with surviving proof, and after the target is removed and added again: doubt and C. Deliver an earlier result, good and bad: it changes neither date, doubt nor warning. Move the target with a look in flight: N without the time of a look; good looks there earn nothing without a publication. Change only the schedule: both dates and the credit stay, and the old-backup warning follows the new period. **Turns.** During a read longer than the listing interval, a listing of the same target finishes in time; then the read counts. Beside a target that stalled first, a healthy one refreshes its listing before expiry, and neither N nor C appears. While a bad newest archive waits, an older sound one is read and protects now. **Several archives.** On one target keep two eligible copies. Return a complete listing that matches the newest and reports a different size for the older copy. Inspect both copy results. Require a new listing date and continued credit for the newest, doubt and no credit for the older, and neither N nor C. The newest bad and an older one past its read limit, also beside a declared folder: C, the older one's row and dates, and the declaration. An old archive with both dates current and a failed attempt: both conditions on one line. **Retention control.** Where retention must read the bytes, corrupt a required successor that protects now, behind an unchanged listing: removal is withheld. With it intact, the predecessor leaves by its own recorded exit

## Change map

**Against draft 8,** for review 8. No rule changes.

| Finding | Place | Taken otherwise |
| --- | --- | --- |
| F-A23-63 | "Doubt", last sentence | As worded |
| F-A23-64 | "Work", the retry | As worded |
| F-A23-65 | BK-6: common part, "Open looks", "Late results" | As worded |
| F-A23-66 | BK-6: "New archive", "Failed looks", "Several archives" | As worded |
| F-A23-67 | "For you" | Same facts, in shorter sentences. The synced-folder sentence now fits "counts" |
| F-A23-68, -69 | Limits | As worded; code and open gaps stand |

**Needless doubt.** A bad look that arrives after two newer good ones raises doubt, since the rule cannot tell which observation is older. Credit can disappear until both checks run again. Allowing only one read per archive and one listing per target at a time, through recording each result, avoids this particular race.

**Beside Amendment 22, draft 14.** Both change core §12.7, at different sentences. "Which archives" serves the protection statement alone. It changes no listed copy, exit or answer for a deletion.

## Limits

- A sound archive need not earn credit all the time. Interruptions, old provider answers, unsupported files and checks that never finish together within their limits can leave no estimate.
- After a computer restart, the service may be unable to establish the age of an earlier check. Each check whose age cannot be established needs to run again.
- A later match in a file list does not prove that bad bytes were replaced. An old list can also miss a replacement of the same size, and a listed digest may describe the bytes received.
- Ages, sizes and costs are unmeasured.
- Open: F-A19-63 (core §13, R-22), F-B33-01 (sealed results), F-A23-09 (manifest), D-172 (unseen repointing), and F-A23-20 (an enabled but ineffective replica suppresses the archive warnings).
- **Code.** F98 is provisional: it shares one observation for a target, and can take an error shaped like a missing folder for an empty one.
