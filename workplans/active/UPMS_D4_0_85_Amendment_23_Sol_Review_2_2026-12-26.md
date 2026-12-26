# Amendment 23 draft 2 · Sol review 2 · 26 December 2026

**NO-PASS for owner ratification** under SSDP 7.2.1.

1. **Review 1.** F-A23-01 is partly repaired (F-A23-10 to -12). -02 is repaired in the rule, with a wrong restart limit (-13). -03 and -04 are partly repaired (-12, -15). -05 is partly repaired (-16). -06 has the right background-work rule, but misses the large-file case and describes old code (-14, -18). -07 is partly repaired (-17). The -08 default choice and -09 inherited limits stand (-19, -20).
2. **Restart.** A service restart or replay needs a new list. A full read is necessary if the earlier check's age, binding or validity cannot be established, and after an instance restore. P51S loses its checks even on a service restart. That is safe but can leave a large copy unchecked indefinitely (-13, -14).
3. **Flicker and delay.** Valid evidence can stand until expiry. A failed refresh alone should cause no change. A usable contradiction changes the answer immediately. A name that returns needs a new full check. The last success, other counting copies and any declared copy stay visible (-12, -15).
4. **Eligibility.** The new definition is in the right place. It needs to bind the exact copy and scope, and the machine-loss uses need to distinguish a remote that is actually off this machine (-10, -15).
5. **Full-check age.** Keep 30 days as an unmeasured starting default, measured when the statement is made. P51S can serve a check almost 24 hours and two minutes old because it tests full age at listing time. Its 30-second worker window governs whether a read can finish. Replace its three proposed sentences with the repaired rule (-11 to -15, -19).
6. **Departures.** Keep the scoped rule, separate history, the right to reuse a proved check, the fallback in principle and the added fault cases. Change the text where specified below. Bring the code into line with that text, including its clocks, failed refreshes, long reads and public output (-10 to -18).
7. **Owner page.** It gives a fair warning about stale lists and cost. It promises an estimate on the wrong surface and leaves out repeated reads and indefinite uncertainty for a large file (-17).

## SERIOUS CHALLENGE · D3 and D4 protection contract

F-RP51-01 stands. A19 asks for evidence for each statement. A provider call cannot reliably finish inside the 200 ms L0 budget (D4 §11.3, P51R). A dated estimate can resolve that tension. Draft 2 still leaves it possible to erase valid evidence on a failed refresh, and to present a weaker archive observation through language that promises recovery. Approve the revised rule and its owner wording together.

## Musts

**F-A23-10 · must · One meaning for archive protection.** The draft keeps A19's last sentence, which says only “remote.” A remote adapter can resolve to this machine (Profile §3.5, D-172 and `backup.py:297`). Local and declared targets can have a checked file without closing a machine-loss question. Removing a target from the configuration also cannot remove its custody or change its eligibility for a different operation.

Replace the first four sentences of “Protects now” and incorporate A19's surviving last sentence in the same paragraph:

> **Protects now.** For this statement, a copy is eligible if it has proved publication under “Published,” has no recorded exit, and the current configuration still names that target under its publication binding. Apply the checks to that copy at its recorded final name. An eligible copy counts while it has a matching listing at most two minutes old and a successful full check at most 30 days old. Apply both initial limits at the time of the statement. For the machine-loss estimate and its archive warnings, an off-machine archive means a copy on a remote target established to be off this machine under the existing target rules. “Verified off-machine archive” in this statement and its cross-references means such a copy that counts. A sync folder stays declared. These checks supply evidence only for this statement. “Published,” “Verified,” and the checks for publication, retention, upgrade, restore and deletion keep their other uses.

Keep the sentence about separate evidence and history. In core §12.7 use “off-machine archive” wherever the new row, selector or warning now says “archive on a remote target.” The similarly named eligibility rules in A8/A19 for upgrade and in open drafts for restore or deletion keep their scope. In code, key evidence to the copy and its target binding. F95 keys it to the whole configuration revision, which discards valid evidence for untouched targets on an unrelated edit.

**F-A23-11 · must · The read and the facts compared must concern the same file.** “Used for comparison” leaves it easy to retain a stamp that was collected just before or after a different file was read. F95 matches a remote stamp collected before streaming, and the `listed` path in `backup.py:1113` does no binding check after the stream. The wording must also cover direct uploads and older proof with no expected bytes recorded.

Replace “Full check” with:

> **Full check.** At publication use the existing verification of the written bytes and their final name. For a direct upload the verification at the final name supplies both. Record whether the final verification used read-back or an accepted provider digest. A later full check reads the entire file and compares its size and digest with the expected published bytes. If those values cannot be established from publication evidence, the later read earns no credit. In either case record comparison facts only from a listing bound to the file that was verified at the final name. Agreement between listings on either side of a read is insufficient if the read cannot be tied to the file they describe. Date the successful full check at completion of verification, and date its listing separately. Neither a later listing nor a retry renews the full-check time.

An older proved publication can use surviving evidence that establishes the expected values. Reading a file now cannot supply its own expected values. Code must support the allowed publication check and credit it when bound. P51S's stricter final read at publication is permitted. It gives no reason to require every provider to do that in the text.

**F-A23-12 · must · Incomplete, absent and changed are different results.** A check can fail a minute after a valid list, or a missing name can reappear before the old absence ages out. Draft 2 allows an incomplete list to drop a fact and end the match even as it denies that list any power to prove absence. P51S replaces the prior target result on a timeout. It also treats a failed read and a completed mismatch alike.

Replace “Listing” and “Ruled out or undecided” with:

> **Listing.** Use the name, size, digest, change time and file identity that the target supplies without reading the whole file. A usable listing for a copy matches if it shows the name and every available comparable fact agrees with the full check. A usable listing that omits the name, confirms a changed fact, or confirms that a previously supplied fact is no longer supplied invalidates the match. Other conclusive evidence against the copy does so too. A new bound full check is then required. An older answer cannot displace newer evidence. A failed, expired or incomplete answer proves neither a match nor a difference. Keep any earlier evidence that still meets these rules. Record the unsuccessful attempt separately.
>
> **Ruled out or undecided.** An eligible copy is ruled out while a usable complete listing omits its name and no later usable listing shows it, or while a completed full read has found different bytes at its final name and no later usable observation shows that the file there changed. Otherwise an eligible copy that does not count is undecided. A name that returns after a usable omission is undecided until a fresh full check succeeds. A timeout or partial read cannot establish different bytes.

**F-A23-13 · must · Make the restart limit tell the truth.** An ordinary service restart need not break elapsed time on the same running machine. After a reboot, an unchecked saved wall-clock time can extend credit. A trustworthy time source or bound on elapsed time can establish age. A restore needs a fresh read even when it recovered publication proof. F95 starts from empty in-memory evidence, measures full checks with a clock that stops in suspend, and ages lists by wall-clock subtraction.

Replace the last three sentences of “Age” with:

> After a service restart or replay, obtain a new listing. Reuse an earlier full check only if its age, through any shutdown or suspension, its binding and its validity against intervening evidence can be established. A recorded target removal or rebind ends reuse unless continuity with the original storage and copy can be established. After an instance restore, each copy needs a new full read. Until the required evidence is available, the copy does not count.

Replace the machine-restart bullet in “Limits” with “After a machine reboot, a saved clock reading alone cannot establish elapsed age. If elapsed age cannot be established, the archive needs a full read.” A bounded elapsed clock within one boot is sufficient for age across a service restart if the record survives outside restored state. Change P51S's clocks and treatment of reusable evidence to follow this rule. A conservative reread remains valid where evidence is unavailable.

**F-A23-14 · must · Large reads must have a way to finish or be reported as unsupported.** The two-minute age is a limit on listings used in a statement. It is no help when every full read is killed after 30 seconds. For example, a 1 GB file at 10 MB/s needs about 100 seconds even with no overhead. Extending the full-check age cannot make the first reread finish.

In “Work,” replace the first sentence with:

> Check in the background, aiming at one listing per target per minute. Give supported full reads enough time to finish even if they take longer than a listing attempt. Bound that work independently so it cannot hold up listings or other targets. A resumed read may earn credit only when all its bytes can be tied to the same file. A partial read earns no credit. If a target or file cannot be fully checked under the supported bounds, show that reason and let any earlier evidence expire at its own limits.

Keep newest first for the estimate. The code may give older copies a fair turn after an unsuccessful attempt at the newest. Keep nonblocking serving, good partial results from completed copies, independent scheduler failures and separate retention checks. Change F95's serial target loop and total read window where they prevent healthy targets or supported long reads from making progress.

**F-A23-15 · must · The rows must tell what was established.** The newly explicit fallback can select “Everything” for a configured remote with no usable result and “Survives” can still promise recovery from a counted archive. The warning phrases can be read against local copies. P51S can suppress uncertainty because a declared folder was found, or show it because a local target failed even when a remote copy counts. It attaches the most recent target's timestamp to the warning line.

In core §12.7 use this text in place of the new row selector and the first two warning bullets:

> Use the online replica row while the replica counts. Otherwise estimate from the newest counting off-machine archive, even if other copies could not be checked. If none counts and an eligible off-machine copy is undecided, show that protection could not be checked. Otherwise use the row for no established off-machine archive, or the declared-only row if a declaration applies. Always show a declaration as such and past publication as history.
>
> - No online replica is enabled, no off-machine archive counts, and an eligible off-machine copy is undecided. Warn “protection could not be checked.”
> - No online replica is enabled, no off-machine archive counts, and no eligible off-machine copy is undecided. Warn “no verified off-machine archive.”

In the table change “Survives” to “Protection shown.” In the counting-archive row use “Estimated recovery through the cut of the newest counting off-machine archive” and “Changes after that cut may be lost, including deletions, restrictive controls and objections.” In the first row use “No off-machine archive established and no declaration applies” and “No off-machine recovery established.” In the undecided row use “Loss if this machine is lost could not be checked.” Preserve process-failure and replica wording. In the two Recovery edits insert “the statement gives” before “the machine-loss estimate” to complete both sentences.

Apply the same rules in serving code. In D4 §14.5 replace the added timestamp instructions with “Show the selected copy's own check times and ages in the detailed statement. Label an unsuccessful attempt's time ‘last tried’ next to that attempt. Show no check time for a conclusion drawn from configuration alone.” Keep the single L0 warning line and the two other warning conditions.

**F-A23-16 · must · Make BK-6 distinguish the new cases.** The draft starts the several-copy branches with no other copy, and a stalled provider can pass the existing branch even if it wipes out a still-fresh positive at once. It tests restart only before a usable listing and lets a code path that checks full age only at listing time pass.

In BK-6 use “For each single-copy branch, start from a proved publication with both checks current, no replica and no other off-machine copy.” Add after the existing timing cases:

> Withhold a refresh while the last match is still usable, then read the statement on both sides of its expiry. Require the copy to count until expiry and then be undecided. On a separate run observe a complete omission and then a usable reappearance before any new full check. Require absence, then uncertainty, then credit only after the bound full check. Check full-age expiry with a matching list obtained just before it. For a supported full read longer than one listing window, require listings and another target's checks to continue, and credit only the complete bound result. After an ordinary restart with reusable full evidence, a new matching listing suffices. After an instance restore the same listing alone is insufficient.

> In the unchanged-listing damage branch, defer the full read until after expiry. After expiry, a backwards clock step cannot restore credit. On separate runs remove or rebind a target while its checks are still fresh and require its copy to stop counting straight away while checks for untouched copies stand. With an undecided off-machine copy and a declared folder, require the undecided row and show the declaration. With a counting off-machine copy and a stalled target, require the estimate without an unchecked-protection warning.

Keep the A14 disable branch and the draft's new BK-6 mutants. Keep the BK-2 and C-14.5-23 substitutions and T178's first-upload case. D4 §14.3 and R-10, the glossary and C-14.5-17 refer to the right rule.

**F-A23-17 · must · Put the vote on the surface that exists.** L0 has one warning line where needed. Detailed status gives the estimate. The vote also needs to say why a check can take repeated downloads or never complete, and that a successful daily backup can leave older files in place.

Replace “For you” through “The program must still be changed and tested” with:

> **May backup status estimate what you could lose if this computer fails, using earlier checks?** Your start page shows a warning when one is needed. If you say yes, backup status counts a copy away from this computer only while a matching file-list check is at most two minutes old and a full check is at most 30 days old. These are proposed starting times. We have not measured them. A new backup may be checked using a fingerprint the storage service supplies for the file. A later full check reads the whole file. Status shows when each check was made and how the full check was done.
>
> A backup can vanish or be damaged while the checks still look good, especially if the storage service sends back an old list. After a restart the program needs a new list and may have to read the file again. A restored installation needs a fresh full read. Reads can take time or cost money, and may have to be retried. If a check expires or a large file cannot be checked, status may say it could not establish protection even while the file still exists. A successful new backup can provide a newer estimate. The checks before removing an old backup, updating or restoring still apply.
>
> **No or blank** keeps the rule requiring fresh evidence for each statement. The program still needs a way to finish the start page on time. A yes approves these rules. The program still needs changes and tests before it can claim to follow them.

**F-A23-18 · must · Replace the obsolete code note.** In “Limits” replace “Code” with “F95 includes P51S's provisional observer. It uses a two-minute listing age and a 24-hour full-check limit at listing time, has no durable check records and does not report the two checks separately. Bring it into line with §14.5 and core §12.7 before claiming the amended behavior.” Replace P51S's three provisional sentences by a reference to those amended clauses. Keep its per-copy checks, recorded exits and separate destructive checks. Its single timestamp and three-row assertions do not establish the new status rules.

## Limits

**F-A23-19 · limit · Default and capacity.** Thirty days buys fewer reads and can credit unchanged metadata for longer than 24 hours. Neither number measures time to notice corruption or establishes a workable archive size or bill. The one-minute listing aim, retry details and storage of check records can remain implementation choices. P51S's one listing per target and retention retry are sound directions. The reported control and mutant runs do not settle capacity or the age choice.

**F-A23-20 · limit · Prior gaps.** F-A19-63 (core §13 and R-22), F-B33-01 (sealed publication results), D-172 (unseen repointing), and the existing warning gate when a replica is enabled but ineffective stay open. F-A23-09's archive-manifest limit remains at `archive.py:684,974`. The amendment changes how the statement is earned, without claiming to make every proved or older backup restorable or to account for every copy for deletion.

## What I examined and what I did not

I checked the subject and its five input hashes, the D-226 to D-231 ratification and affected splices, and open A11, A21, A22 and A24 for overlap. The old anchors match in their named cells. I read F95's publication, observation and serving paths and the P51R/P51S reports. The material tool findings are above. F95's backup, archive operations and worker files match P51S's hashes. Its daemon, README and mutant driver differ. No agents ran. Reused review-1 wording limits independence on those passages.

This is owner gate evidence. I read reported synthetic timings, controls and mutant outcomes and checked their relevance by reading code. I produced no realized product results and ran no product tests. I did not inspect raw runs, real providers, production-sized reads, egress, actual restart/suspend behavior, retention/restore execution or the full F95 tree. I compared two A23 text drafts against ratified A19 and compared two age policies on paper (draft 2's 30 days at statement time, P51S's 24 hours at listing time). One product tree was inspected. The proposed choice rests on bounded evidence, availability and read cost. No policy was fitted, run or selected from new measurements.

No consequential judgment relies on D1 or D2. I checked D1 1.22 P2, P11 and F-34, the recorded D-65 history, and D2 1.18's orientation budget for overlap. The recorded tension I found is F-RP51-01 at D3/D4. I did not search live issue records or claim a D1/D2 tension audit.

Subject SHA-256 `3bd1cded3f40d207b6ab7e02270f1ff9dc27da3a8cda410780cc622bba6795c5`
