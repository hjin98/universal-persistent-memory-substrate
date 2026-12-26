# Amendment 23 draft 8 · Review 8 · 26 December 2026

1. **Review 7 repairs.** The restart record and place/name binding are in place (-55, -56). Elapsed age fixes rollback (-57), but the shortened clock sentence conflicts with the future-date guard. Missing publication values are handled (-58), with a retry wording gap. BK-6 and the owner page still need changes (-59, -60).
2. **The two additions under Work are right.** A good read entered before doubt is due even if it is a day old. A full read in the background should wait while a publication value cannot be established. Reading the file cannot supply its own expected value. Retention, upgrade and restore keep their own checks.
3. **Agreement.** There is an internal clock wording conflict. I found no further conflict with the ratified places reached by the changes. A22 draft 14 changes the deletion accounting in core §12.7. A23 changes the machine-loss estimate there. A removed target can drop out of the estimate while its copy remains listed for a deletion.
4. **BK-6.** A correct program that serializes checks can fail the stated runs. The mixed-copy run's warning-only assertion cannot tell whether the listing found the older copy bad.
5. **Owner page.** The choice is understandable. The wording still misstates when an old finding stops governing a warning, and can suggest the warning depends on whether the second computer is working.

**NO-PASS for owner ratification under SSDP 7.2.1.**

## SERIOUS CHALLENGE · D3 and D4

**F-RP51-01 stands under A19.** A19 requires evidence for each statement of current protection. P51R reports 1.25–1.31 seconds for the check on its local-backed remote fixture. D4 §§11.1, 11.3 and core §14.2 allow 200 ms for the whole L0 assembly. Dated background checks address the conflict. If approved, the amended rule would govern what the status can claim. It would still need code and evidence.

## Musts

**F-A23-63 · must · Resolve the two clock rules (-55, -57).** The last sentence of “Doubt” assigns dates to display only. “Limits” also uses them to reject credit. A wall-clock step can leave an otherwise young look dated in the future. The two passages give different answers on whether it counts.

In §14.5 “Doubt”, replace its last sentence:

> Use entry order for doubt and elapsed time for age. Show the clock dates at entry and apply the future-date rule under “Limits”.

**F-A23-64 · must · Keep the retry delay for repeated bad results (-58).** Draft 7 increased the delay after either kind of unsuccessful read. Draft 8 increases it for “repeated failures”, and “Results” gives *failed* a meaning that excludes *bad*. A file with damaged bytes and an unchanged listing can therefore be read in full at the same rate indefinitely. Also, each matching listing changes its date. That change must leave the delay in place.

In §14.5 “Work”, replace the three sentences from “After a failed or bad read” through “bring the read forward”:

> After a failed or bad read, wait a finite time longer than a listing interval before retrying. Increase that wait after each further failed or bad read while the file's listed presence, size and reported SHA-256 stay the same. A change in one of those file facts can bring the read forward.

**F-A23-65 · must · Give serial checks a runnable BK-6 (-59).** The opening overlap control permits serial checks. The later commands still ask an older listing or read to finish after a newer one of the same kind. In “Open looks”, the third copy cannot get a listing entered after it acquired its final name while a serial listing is held. Waiting to check it until after recovery can erase the erroneous doubt the run is meant to find. The common doubt assertion also fails to require credit at the last sample and reaches the moved copy, which is no longer eligible.

In BK-6, replace the common doubt instruction:

> In each doubt test with a copy still eligible, sample before retry, after only one new good check, and after both new good checks are recorded and usable. Enter the new checks after the latest doubt. Require no credit at the first two samples and credit at the last. For a move, require no credit for the old publication at the new place.

In “Late results”, qualify the three runs that overtake a look of the same kind:

> Run each same-kind overtake only where the program allows that overlap. Otherwise use the serialization control for that kind. In all programs run the crossing of a read and a listing, and deliver a late result for a given-up look.

In “Open looks”, replace the held-listing run and qualify the clean restart:

> Hold a listing entered for two previously checked copies. Give a third copy its final name and prove its publication after the listing entered. Give the third copy a check only if it can get one while the listing is held. Keep a checked copy on another target. Stop before the listing's result is recorded and interrupt startup again during settlement. Before any new look, inspect recovered doubt for each copy. Require doubt for both earlier copies and none for the third or the copy on the other target. Require the other target's credit to survive. For the clean service restart, keep the elapsed ages establishable and within their limits.

**F-A23-66 · must · Make the new BK-6 evidence distinguish the copies and their bindings (-56, -58, -59).** With the newest copy good, neither N nor C appears whether the older copy is correctly marked bad, ignored or even credited. Damage of the same size is also invisible to a list with no digest. Move/re-add tests fence an older entry, but an otherwise current look at the wrong place is a different case. The missing-digest run needs a still-proved publication and an observation while a read would otherwise be due. It can otherwise pass on publication refusal or while the scheduler was idle anyway.

In “Several archives”, replace its first run:

> On one target keep two eligible copies. Return a complete listing that matches the newest and reports a different size for the older copy. Inspect both copy results. Require a new listing date and continued credit for the newest, doubt and no credit for the older, and neither N nor C.

In “Failed looks”, add:

> Keep the recorded target configured. In separate runs supply a matching listing and an omission from a different place for an otherwise current look. Require a failed look with its time, unchanged good dates, and no new doubt.

In “New archive”, replace the missing-digest run:

> Seed a proved publication for which the expected digest cannot be recovered from evidence tied to that publication. Keep its file and place usable, with no newer protecting copy. Observe a due read turn. Require the past success to remain, C with the missing-digest reason, neither date credited and no full read started.

**F-A23-67 · must · Tell the owner what evidence and warnings mean (-60).** A copy found missing before target removal and re-addition can now be unchecked, since that change discards the earlier bad result. “Was not found” reads as a claim about its whole history. An enabled second computer can suppress these two warnings even when its copy has stopped keeping up. The 30-day rule also dates the start of the check, as the two-minute rule does.

In “For you”, replace the text from “Yes (recommended)” through the two warning bullets:

> **Yes (recommended).** To estimate what you could recover if this computer were lost, the status uses the newest backup it can prove it saved away from this computer at a place you still use, with no record that the copy was retired. It shows when each of two successful checks began. The contents check can start up to 30 days before the status is shown. For a new backup a matching fingerprint from the storage service can supply that check. The file-list check can start up to two minutes before the status is shown. It must show the expected name and size, and any fingerprint it supplies for comparison must agree. Both age limits are proposals and have yet to be measured.
>
> If none passes, the start page shows one of these two warnings. Switching on the copy to a second computer suppresses these two warnings even while that copy is out of date.
>
> - **“Protection could not be checked”** means at least one saved copy still under consideration needs usable checks and has no finding of a missing or wrong file that still applies. This can happen even to a sound backup, for example if checks finish too late or old records lack the details needed for comparison.
> - **“No verified off-machine archive”** means there is no saved copy under consideration, or a finding of a missing or wrong file still applies to each one.

## Limits

**F-A23-68 · limit · A sound archive can stay unchecked.** Stale lists and same-size damage without a conflicting digest can escape detection. The proposed ages, supported sizes and costs remain unmeasured. The choice of retry intervals and record format belongs to implementation. Under “Limits”, replace the restart bullet with “After a computer restart, the service may be unable to establish the age of an earlier check. Each check whose age cannot be established needs to run again.”

**F-A23-69 · limit · Inherited gaps and provisional code.** F-A19-63 (core §13 and D4 R-22), F-B33-01 (sealed results), F-A23-09 (manifest), D-172 (unseen target repointing) and F-A23-20 (warning suppression when the enabled replica is ineffective) remain open. F98's observer shares a target observation and can take a missing-folder-shaped error for an empty target (`src/upms/backup.py`, listing and status paths). Draft 8's code and open-gaps bullets can stand.

## What I examined and what I did not

I read the draft 7-to-8 diff first, then review 7 and the affected places in D4, evidence, core and profile. All five base hashes match the draft's table. I checked the D-230 binding, A14's separate BK-6 disable edit, A15's protected-use clock scope, A17's restore boundary and the relevant passages of open A11, A21 and A22. I opened the F98 publication and observer paths because the new work rule and BK-6 depend on separating publication proof from byte evidence. The material findings from these reads are above. No agents ran. Codex performed the review. The exact runtime model variant was unavailable for verification.

This report is owner gate evidence. I reviewed the reported P51R/P51S synthetic observation results for the timing conflict and the provisional observer's scope. I ran no product tests and produced no realized product results. I did not inspect raw run records or verify production storage, timing, costs, restore execution, real replicas, power loss, or the rest of F98.

I compared two A23 text variants: draft 7 and its successor draft 8 after review 7. I judged draft 8 for safe protection credit, truthful warnings and deciding tests against the accepted baseline. I inspected one source snapshot. I selected no variant or setting from measured results and changed no subject.

No consequential judgment relies on D1 or D2. I screened D1 1.22 F-31 to F-35, the D-65 restore lineage in `history/SEMANTIC_EVOLUTION.md`, and D2 1.18 §§11–13 for restore disclosure and timing tensions. I found no applicable D1/D2 conflict. Live pilot records and any external issues were outside reach.

**Subject SHA-256** `d2b5e1ff3e90adfeae49c231f20b86b7136b71103d66be4cc022dccf6698b684`
