# Amendment 23 draft 5 · Sol review 5 · 26 December 2026

**NO-PASS for owner ratification under SSDP 7.2.1.**

1. **Dated facts · sound basis, repairs needed.** A completed read and a completed listing can each be reported on their own. The dates mark when checks started. A same-size replacement or damage after the read can escape a newer listing. The recovery row and the rules for contrary evidence still overstate what the facts support.
2. **Six cases · three closed outright.** A good list cannot lift a bad read. A comparable wrong SHA-256 defeats a matching size. A restore or a known target change invalidates old looks. The missing-and-returned file loses credit, but the scheduler can delay the new read for nearly 30 days. A retry leaves a gap before an interrupted check is resolved. Future dates cannot count, but a clock step can make a pre-damage read appear later than the damage. A seventh case is a delayed omission followed by reappearance. The later good list can clear the omission without making a pre-omission read sufficient.
3. **Review 4 · partly resolved.** The tie in -28 and the tie-dependent parts of -29, -31, -32 and -33 fall away. Final-name proof and an independent listing still matter (-28, -32). -29 fixes off-machine classification and the conflicting digest. The intended-location and definite-absence distinction still needs work. -30 survives in the use of start and end order. -31 still needs a route back to a full read and a retry longer than a listing tick. -32 and -33 still need the repairs below. -34 and -35 remain limits.
4. **Replacement text · partly complete.** The A19 definition and BK-6 suffix, the two A19 cells in BK-2 and C-14.5-23, and T178 have the intended replacement anchors. A14's disable splice is separate. The surviving declared-row label, the new status fallback and the new test expectations still disagree with the rule.
5. **BK-6 · some wrong programs fail, others can pass.** The controlled clock and bound off-machine target make the damage and expiry tests practical. The publication, crossing, interruption and progress cases need the inputs and outcomes below.
6. **Owner page · needs repair.** The cost and purpose are clear. The page omits warnings, does not explain the two different archive-check warnings, and makes the second date sound assured at publication.

## SERIOUS CHALLENGE · D3 and D4

**F-RP51-01 stands.** A19 requires evidence for each statement of current archive protection. A storage request can exceed the 200 ms L0 assembly budget in D4 §11.3. P51R reports 1.25–1.31 s on its local-backed remote fixture. Background checks and dated facts can resolve the conflict. The owner vote still needs a truthful recovery row, a way to regain credit after a bad check, and the matching evidence rules below.

## Musts

**F-A23-36 · must · Bind the result and order the checks.** At time 10 a file is read correctly. A list omits it at 20 and a list at 30 sees a same-size replacement. If the omission arrives after the good list, BK-6 says it changes nothing. §14.5 says the read at 10 is now too early. A clock step can reverse the start and end comparison. A wrong account or missing mount can also supply a complete list of the wrong place.

In §14.5 replace “Bad and failed looks” with:

> **Bad and failed looks.** Use only checks of the intended publication location and final name. A complete list with the wrong size, a different whole-file SHA-256, or no such name is bad. A completed read of different bytes or a definitive absence returned by a read is bad. Count a missing folder as an empty list only when the answer establishes its absence at the intended location. An incomplete check, an unresolved location or an access error that cannot establish absence is failed. Show failed checks with their times and leave the earlier facts in force. Ignore a list begun before the final name existed. Keep the date of the latest good check of each kind by check start. A bad check stands until a good check of the same kind begins after it ends. A good list can clear a bad list, but a read must still begin after that bad list ended to count. Use the service's established order of starts, ends, restores and binding changes for those comparisons, including after restart. Use clock dates for display and age. A check that cannot be shown to begin after a required boundary cannot clear it.

**F-A23-37 · must · Let a copy regain credit while its old read date is young.** A good list after an omission needs another read even if yesterday's read is within 30 days. The new “only when” bars the read BK-6 requires. It also gives no explicit route for a copy whose last good read was superseded by a bad one.

In “Work”, replace the full-read and backoff sentences with:

> When no newer archive on the target protects now, give each archive a turn for a full read if it lacks a usable read or its read nears expiry. A missing read date, an invalidated read, a standing bad read, or a read begun before the last bad listing ended all call for a new read. After a failed or bad read, use increasing retry delays longer than the listing interval while the listed facts stay the same. A change in those facts may bring the next read forward. Give other archives their turns during the wait.

**F-A23-38 · must · Cover a stopped check before its retry returns.** With a fresh old read and list, stop the service after a read finds damage and before it saves the result. A restart can still show protection. A failed retry can leave that view in force. A stopped listing can lose the only record of an omission in the same way.

In “Work”, replace “Repeat a read whose end is not on record.” with:

> Record a check's start before issuing it and save its outcome when it ends. After interruption, show a check whose outcome is missing as interrupted. For each affected archive, withhold protection until a check of that kind begun after the interruption supplies a good or bad result. A failed retry leaves the interruption unresolved. Use “could not be checked” if no bad check stands. Retry in the background.

**F-A23-39 · must · Show the copy that supports the machine-loss row.** With a newest copy known bad and an older copy whose check expired, core chooses the uncertainty row for the older one. D4 chooses the known-bad newest copy. The declared row's surviving label says “only” declared targets even when an unusable remote target is configured.

In D4 §14.5 replace the archive display bullet with:

> - the newest verified off-machine archive, or, if none, the newest off-machine archive that could not be checked. For the archive shown, give each available date, the kind of full check, and any standing bad check, unresolved interruption or last failure with its time. If neither archive exists, give the reason for the conclusion and show any bad check on which it rests.

In core §12.7 replace the declared row's first cell with:

> An owner-declared off-machine copy, with no off-machine archive that is verified or could not be checked.

**F-A23-40 · must · Make the loss row conditional on a usable backup.** “More if the file has changed since those dates” makes a change sound sufficient for greater loss, and leaves out damage between the two checks. The file may be missing, and another copy or a surviving log may help. The row also calls an accepted provider digest a read.

In core §12.7 replace the new third-row protection and loss cells with:

> Newest off-machine backup that meets the check rules. Show its saved point, the date and kind of the full-file check, and the date of the matching list.
>
> This backup is a basis for estimating recovery to its saved point. Later changes, including deletions, restrictions and objections, may be lost. More may be lost if the backup is unusable. The dates do not establish that a restore would work today.

**F-A23-41 · must · Credit only the observations publication made.** A19 final-name verification can give a read or digest without a complete listing. A valid list can also age out before publication is durable. BK-6 demands both dates immediately in either case. BK-2's two-target positive case still assumes the new listing.

In §14.5 “Two dated facts”, after the definition of “Listed”, insert:

> At publication, count a listing only if a complete check met the listing rule and began after the final name existed. Keep its own start date. Publication, a final-name read or a provider digest alone supplies no listing date.

In BK-6 replace the generic setup beginning “Start every other run” and the “New archive” case with:

> For the single-copy fault cases, begin with one proved off-machine publication, both dates current, the replica off and no other off-machine copy. The publication, multiple-copy and retention cases use their own setups. In the new-publication case, start empty. Supply a final-name verification and a complete matching list begun after the final name exists. Keep both dates within their windows at durable publication. Require immediate credit with the actual dates and kind, without a second read. Run this with a whole-file read and separately with an accepted provider digest. Separately withhold the list or let it age out before publication finishes. Require publication history and “protection could not be checked”. A listing begun before the final name existed supplies neither a date nor an omission.

In A19's BK-2 two-target branch, before “Publish to A”, insert:

> Give A a full check and a complete matching list that meet §14.5 when current protection is asserted, including after restart if it is asserted there.

**F-A23-42 · must · Give BK-6 a deciding observation for each amended duty.** Expiry of both dates can hide a failure to age the read independently. The crossing oracle discards a real omission. “Other listings go on” can pass even if a healthy list starts after its window. The clock-step and interruption claims have no deciding sample.

In BK-6 replace “Failed looks”, “Crossing looks” and “Turns”, and add the clock and interruption cases:

> **Failed looks.** Expire one date at a time while keeping the other current. Fail the attempted refresh. For a list, separately supply a missing-folder-shaped access error and an incomplete list. Verify the failure time and both unchanged good dates. Sample at the age limit and just after it, before another check completes. Require protection at the limit and “protection could not be checked” just after it. Separately confirm genuine absence at the intended location and require the no-verified warning.
>
> **Crossing looks.** A good check begun before a bad check ends cannot clear it. Deliver an earlier bad read after a good read that began after it ended. Keep the good read. Deliver an omission after a later good list was recorded, with the last full read preceding the omission. Keep the good list date and require “protection could not be checked” until a good full read starts after the omission ended and completes. Then require protection with a current list.
>
> **Clock and interruption.** In separate runs step the clock back so only the read date, then only the list date lies in the future. Require no credit in each run. Separately interrupt a read after it receives bad bytes and before its result is saved. Repeat with an observed omission. After ordinary restart, sample before retry and after a failed retry. Require no credit and retain publication history. Then supply a deciding check and require its stated outcome.
>
> **Turns.** Start a supported full read whose transfer takes longer than a listing interval. Require a list on the same target to finish and refresh within its own window while the read is still in flight, then require the read to finish and earn credit. Separately stall one target before a healthy target's listing starts. Hold the stall beyond the healthy listing's deadline and require that listing to refresh in time. Return an unchanged listing after a bad read of the newest copy. Require no repeat read on the next listing tick and let an older intact copy earn credit during the wait.

In BK-6 “Looks no longer used”, after the remove-and-add case, insert:

> Repeat with a recorded move to another location. Keep the already-started check of the former location in flight until after the move and require it to supply no usable date or bad result.

At the end of BK-6 “Several archives”, insert:

> With the newest copy known bad and the older copy's read expired, require the uncertainty row and the older copy's dates. Sample both status commands and L0 in each case. Require matching conditions, one L0 line when warned and no line when none applies. For BK-6's old-archive and failed-attempt controls, keep both good check dates current. Trigger those warnings together in a separate run and require both conditions on one line. Keep the replica controls.

**F-A23-43 · must · State the actual choice and warnings in plain words.** The page omits the age-of-backup and failed-attempt warnings, conflates an expired check with known contrary evidence, and omits the replica condition on the two new archive warnings.

Replace “Yes (recommended)” and “No or blank” on the owner page with:

> **Yes (recommended).** Backup status uses the newest backup stored away from this computer that meets both checks. It shows when the file's contents were checked and when the storage service listed the expected file and size. At the time of saving, an accepted fingerprint of the saved file can serve as the contents check. A new backup might still be waiting for a usable list. A file with the same name and size can change after the contents check. Both dates can look recent even when a restore would fail.
>
> With the live copy on a second machine turned off, you get a warning if no backup meets both checks. “Protection could not be checked” means at least one saved backup still needs a usable check. “No verified off-machine archive” means the program has no confirmed backup away from this computer in the places you still use, or the last conclusive checks found a problem with each one. A folder you say is synced is shown as your declaration. A usable contents check is at most 30 days old and a usable list check at most two minutes old. These starting values have yet to be measured. A backup whose saved point is more than twice its schedule interval old, or a failed latest backup attempt, can also raise a warning. Removal of older backups, updates and restores still have their own checks.
>
> **No or blank.** Statements about current backup protection still need fresh proof. The program still needs a way to give that proof within the start-page time limit.

## Limits

**F-A23-44 · limit · Existing and unmeasured boundaries.** A19 review F-A19-63 still governs core §13 and the source column of R-22. F-B33-01, the manifest gap (F-A23-09), unseen repointing (D-172) and the missing warning while an enabled replica is ineffective (F-A23-20) stay open. A stale provider list or an unchanged name and size can hide loss, damage or substitution until a usable check exposes it. Clock steps can shift displayed ages. Proposed ages, sizes, costs and provider behavior are unmeasured here.

**F-A23-45 · limit · Provisional code.** In “Limits”, start the last bullet with “The supplied F97 copy still uses P51S's provisional observer.” It uses a 24-hour full check at listing time and shares one target time across facts. It keys the cache by configuration revision, drops it on restart, and does not seed both dates at publication (backup.py:1497–1559,2231–2355 and archive_ops.py:150–189). The current list omits hashes and treats some ambiguous errors as empty (backup.py:1077–1098). These source reads do not qualify the code.

## What I examined and what I did not

All material findings from the text, source reads and hash checks are above. No agents ran. I matched all five named inputs and D-230, using local accepted refs for the core and owner record. I checked the replacement places, the A14 BK-6 splice, relevant accepted patches, and adjoining open drafts 11, 21, 22 and 24 for overlap.

This report is owner gate evidence. I read reported P51R/P51S timing, damage, stale-status and test outcomes, and inspected F97's target classification, publication, observer and status paths. I ran no product tests, produced no realized product results, and did not inspect raw runs, contact providers, or verify real mounts, restores, replicas, power loss, production archive sizes, costs or the rest of F97.

Two A23 text variants informed this review. Claude's draft 5 follows draft 4 and answers Review 4. Draft 5 alone is the candidate, judged against A19 by faithful dated facts, a truthful owner-facing result and a test that can fail. I inspected one code snapshot. No variant or setting was selected from measured results, and no candidate was edited.

No consequential judgment depends on D1 or D2. I screened D1 1.22's historical restore-interval rule and F-34, the D-65 lineage in semantic history, and D2 1.18 §§11–13 for a conflict with loss and latency duties. I found the D3/D4 timing conflict above and no material D1/D2 tension there. Live pilot and owner records outside the supplied texts and local refs were outside scope.

**Subject SHA-256** 12abf96ed2234ea276d3a75a05238e5e4660533168c7346c1c49fc0830cbb420
