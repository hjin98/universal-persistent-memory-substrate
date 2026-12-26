# Amendment 23 draft 6 · Sol review 6 · 26 December 2026

**NO-PASS for owner ratification under SSDP 7.2.1.**

1. **F-A23-36 to -43 · partly repaired.** The two-look rule handles ordered contrary results and is independent of clock steps. The recorded order still needs a recoverable boundary after a crash or a lost comparison. The display selection in -39 is repaired. The loss wording, test cases and owner page still need changes.
2. **Regaining credit · incomplete.** A sound file can stay without credit when an old check cannot be ordered, or when new checks never finish within the limits. The first case needs a way to start over. The second is a real limit and needs to be visible to the owner.
3. **Status, warnings and loss · partly sound.** The two archive warnings distinguish contrary evidence from missing usable checks. A later match can coexist with a standing bad result. The changed loss row still states loss that the observations do not establish.
4. **Texts and tests · partly aligned.** T178 correctly points to §12.7. BK-6 can reject several wrong programs, but the move branch requires an ineligible copy to count, and restart, ordering and retry still have gaps. BK-2 and C-14.5-23 need a deciding observation after replay.
5. **Owner page · needs repair.** It explains that dates do not promise a restore. It should explain which saved copies are considered, why a good list can leave a warning, and why checking may never finish.

## SERIOUS CHALLENGE · D3 and D4

**F-RP51-01 stands.** A19 ties current protection to evidence for the statement. The P51R report gives 1.25–1.31 s for the check on its local-backed remote fixture, against the 200 ms L0 assembly budget in D4 §11.3. Background observations can resolve that conflict. Under draft 6, D3 also needs a truthful account of what the dated estimate says about loss (F-A23-48).

## Musts

**F-A23-46 · must · Give a stopped look a boundary that later checks can pass.** D4 §14.5 asks for starts after the missing end, and says a bad look stands if that comparison cannot be made. After a crash with only the start on disk, neither a restart nor any later successful pair supplies the missing end. Recording an end marker before the outcome can also lose the bad result without leaving an “unrecorded look.” This leaves -36 and -38 open at the restart boundary.

In D4 §14.5, keep the first two sentences of “Bad looks” and replace the rest with:

> Record the start durably before issuing a look. Record its outcome with the order in which the observation ended. Order observations by their starts and ends, independently of the clock and of the order in which results are delivered. Keep enough of this record to make the same decision after an ordinary restart.
>
> A bad look stands until both a good read and a good listing have begun after its observed end. If its end cannot be ordered, durably record a later point after it has stopped and require both looks to begin after that point. Until then the bad look stands.
>
> Treat an abandoned look or one left by a stopped service as unrecorded if it has no durable outcome. A result still being handled by a running look is pending. Discard any later delivery of the abandoned outcome. Durably mark a point after abandonment or restart before any new look can clear the unrecorded look. An unrecorded read affects its archive. An unrecorded listing affects each archive at that binding whose final name was already in place when it began, including any for which that cannot be ruled out. Require a good read and a good listing begun after the marked point for each affected archive. A failed retry clears nothing. Withhold protection while a bad or unrecorded look stands.

Delete “Record the start of each look before it, and its result after” from “Work.” In “Looks that change nothing,” replace the last three sentences with:

> Ignore a listing begun before the archive had its final name. Discard looks begun before an instance restore or a recorded removal or move of the target binding, including results delivered later and after a return to the original binding. A changed schedule leaves existing looks usable.

**F-A23-47 · must · Keep the usable facts and ask for the check that is missing.** When a good read begun after an omission is already on record, an older crossing read can finish later. The older result cannot be the displayed read or decide credit. “Needs a new good read” also leaves -37 dependent on reading between bullets when yesterday's read is still dated but was too early.

In “Two dated facts,” replace its last sentence with:

> For each kind, keep the result of the good look that began latest in the recorded order among the looks this rule still uses. Each fact shows its start date and says nothing about any later time.

In “Work,” replace the read and retry sentences with:

> Give each archive a turn for a full read when it lacks a current good read begun after every bad or unrecorded look's applicable boundary, or when that read nears expiry, provided no newer archive on the target protects now. A bad or failed read delays the next read of that archive for a finite interval longer than a listing interval. Increase the delay for repeated bad or failed reads while its listed facts stay the same. A change in its listed facts may bring the read forward. Give other archives their turns during the wait.

**F-A23-48 · must · State possible loss in the rewritten loss cell.** “What was committed after that cut” still reads as the answer to “Lost if this machine is lost.” It is too definite for the newly dated estimate, even with an intact file. Under D4 §14.5 build step 4 and §14.4 step 3, the archive's own log may already carry a commit after the cut. Another surviving log may help too. Draft 6 rewrites this cell and claims to repair -40.

In the core §12.7 verified-archive row, replace the proposed loss cell with:

> Changes after the saved point may be lost, including deletions, restrictive controls and objections. More may be lost if the backup cannot be used.

**F-A23-49 · must · Test a move as a change of eligibility.** BK-6 expects “protection could not be checked” and then credit at the moved place. §14.5 requires the recorded place of publication. In F98, moving a target uses a new target identity (backup.py:514–523). The old copy at a removed location is outside the estimate and two good looks at the new place cannot publish it.

In BK-6 replace “Looks no longer used” with:

> After an instance restore that preserves eligible publication proof, require “protection could not be checked” until a new good read and a new good listing. Repeat after removing and re-adding the original binding. Deliver a look begun before removal after the re-addition and require it to have no effect. Separately move the target to another location and deliver an in-flight look of the former location. With no other eligible copy, require “no verified off-machine archive” without a check time for that conclusion. Two checks at the new place without publication there earn no credit. In a separate control change the schedule and require both dates and the existing credit to stay.

**F-A23-50 · must · Make the BK-6 timing and retry checks decide the result.** “Fault ended” can mean repair of the storage, completion of the look or recording its reply. “A good listing alone” in the bad-look case forbids a read at the next tick even after a listing-only fault with no failed read. The mutant “a listing ... lifts a bad look” also includes the legal last step when the new read has already completed. These defects are in the added evidence.

In BK-6 replace the definition of “Two new looks” and the crossing case with:

> “Two new looks” are a good read and good listing begun after the bad observation ended or after the recorded point for a stopped look without an outcome.
>
> **Crossing looks.** Hold delivery of an omission until after a later good listing was recorded. Keep the last good read from before the omission ended. Require the omission to stand until a good read begins after that end. Repeat with a read begun before that end but completed after it. Separately hold delivery of a bad read after its observation ends, then start and complete two new looks before releasing it. Require credit to stay. Deliver an older good read last and require the newer read's date and credit to stay.
>
In “Bad looks,” start the unchanged-list corruption case with “With the list current, make the full read due before its old date expires, corrupt the bytes and observe the read complete.” Replace “A good listing alone does not lift it and causes no new read at the next tick” with:

> A good listing alone leaves the bad result standing. After a bad read, return the same listing facts and require no new read at the next tick. Separately repair an omission while the old read is a day old and require the checker to start a new read.

In the BK-6 mutant cell replace “or lifts a bad look” with “or clears a bad result without both required new looks.” After “Unrecorded looks,” add the following control:

> With both dates current, restart without an unfinished look. Sample before any new storage request and require the same dates and credit. Repeat with a recorded bad result and an unchanged clock, requiring it to stand after restart until both new looks. Perform the clock-step order control with both displayed dates otherwise usable so that age alone cannot pass it.

In “Turns” replace the stalled-target sentence with “Stall one target before a healthy target's listing starts. Hold the stall past the healthy target's existing listing expiry and require that target to refresh its listing before expiry.”

**F-A23-51 · must · Keep publication credit and protection assertions separate in replay.** In both A19 cells “only while it protects now” gives a necessary condition without setting up a positive result. The BK-2 two-target wording puts A's checking instruction ahead of the publication it is about. Retention still needs the separate successor control.

In BK-2 and C-14.5-23 replace the amended “After restart” sentence with:

> After restart, allow completion once all required publication evidence is durable. Withhold a usable listing in one run and require publication history without current protection for the new copy. Then supply the checks required by §14.5 and require current protection.

In BK-2's two-target branch replace the changed splice with:

> Publish to A. Before asserting current protection, give A both usable checks under §14.5, and keep them usable through any assertion after restart. Then cause a write failure on B.

**F-A23-52 · must · Explain what a warning does and does not know.** A removed destination can leave a previously saved off-machine backup in the records. Fresh checks can exist while an earlier bad result still stands. The two warning descriptions on the owner page exclude those cases, and do not explain what happens if the storage always takes too long.

Replace “Yes (recommended)” through “No or blank” with:

> **Yes (recommended).** Backup status uses the newest saved backup away from this computer that meets both checks. It shows when the contents check started and when the program began getting the list that showed the expected file and size. When first saving a backup, the program may use the storage service's fingerprint for the contents check. It still needs a file list. The proposed limits are 30 days for the contents check and two minutes for the list. They have yet to be measured. If storage always takes too long, even a sound backup may never meet both checks.
>
> When the live copy on a second machine is turned off and no backup meets both checks, the start page can say “Protection could not be checked.” This means a backup the program recorded as saved away from this computer, at a location you still use, needs a usable check. “No verified off-machine archive” means there is no such saved backup, or each was found missing or wrong and still needs both checks repeated. A folder you say is synced is shown as your declaration. Check the storage connection and the details in backup status. The old-backup and failed-attempt warnings still apply under their existing conditions. Removing an older backup, updating and restoring still have their own checks.
>
> **No or blank.** Statements of current archive protection still need fresh proof. The program still needs a way to do that within the start-page time limit.

## Limits

**F-A23-53 · limit · What dates cannot settle.** A list can be stale or miss a same-size replacement. A check can always finish too late or exceed the supported size, even for a sound archive. Once the order is recoverable, the draft need not guarantee credit in those cases. For an otherwise eligible archive with no standing bad result, the truthful outcome is “protection could not be checked.” Exact retry ceilings, the clock used for retry intervals and how to store the recorded order are implementation choices. A wall-clock step can still distort displayed ages.

**F-A23-54 · limit · Existing gaps and provisional code.** F-A19-63 (core §13 and R-22), F-B33-01 (sealed publication results), F-A23-09 (archive manifest), D-172 (unseen repointing) and F-A23-20 (an enabled but ineffective replica suppresses the archive warnings) remain open. F98 still has the provisional, in-memory 24-hour observer and a shared target timestamp. The remote listing can treat a missing-folder-shaped error as empty (archive_ops.py:150–189 and backup.py:1078–1098, 1497–1540, 2234–2366). These are source observations, not qualification.

## What I examined and what I did not

All material findings from the text, source reads and hash and anchor checks are above. No agents ran. I matched the five named inputs and D-230, verified the companion hashes for D-226 to D-231 and checked the applicable splices, including A14's separate BK-6 disable edit and the touching parts of open drafts 11, 21 and 22.

This report is owner gate evidence. I read the reported P51R/P51S synthetic findings and inspected the relevant F98 publication, observer and status paths. I ran no product tests and produced no realized product results. I did not inspect raw runs or verify provider behavior, real restore or replica operation, power loss, production archive sizes, cost or latency, or the rest of F98.

I compared two A23 text variants. Claude's draft 6 follows draft 5 and answers Review 5. Draft 6 alone is the ratification candidate, judged against ratified A19 by truthful claims, recoverable rules and tests that can reject wrong behavior. I inspected one code snapshot. I selected no setting or code variant from measured results.

No consequential judgment depends on D1 or D2. I screened local D1 1.22 F-34, D2 1.18 §§11–13 and the D-65 lineage in semantic history for tension with objections, restore coverage and timing. I found the D3/D4 timing conflict above and no relevant D1/D2 conflict in those places. Live pilot and external issue records were outside scope.

**Subject SHA-256** `8e1a19e744ed58c71cff86b0bb930672b260aa573c257c974c88f35b0eb54a90`
