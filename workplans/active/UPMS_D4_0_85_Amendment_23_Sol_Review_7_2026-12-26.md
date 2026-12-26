# Amendment 23 draft 7 · Review 7 · 26 December 2026

**NO-PASS for owner ratification under SSDP 7.2.1.**

1. **Doubt rule · partly meets the brief.** Entry order handles crossing looks, late delivery and a missing end. It needs a recoverable record for every affected copy, a firm rule for listings that overlap publication, and an age check that survives a clock step.
2. **Late bad result · acceptable with disclosure.** Recording it can withdraw a valid estimate until both checks run again. A later interruption must not disguise the recorded bad result.
3. **Regaining credit · incomplete.** A clock step can strand the read, and older proof may lack the values needed for both checks even with fast storage. An eligible copy with no standing bad result calls for the unchecked warning and a reason.
4. **Agreement and evidence · partly meets the brief.** The recovery row and the BK-2/C-14.5-23 replay edits agree with §14.5. T178 points to the right warning rules. BK-6 can reject a listing that clears doubt by itself. Its setup and several deciding observations still need repair.
5. **Shortened wording and owner page · needs repair.** The move rule is right. The test's schedule control must name the facts that stay usable. The page needs to explain which saved copies count, how two recent dates can still leave a warning, and what may have to run again.

## SERIOUS CHALLENGE · D3 and D4

**F-RP51-01 stands.** A19 requires evidence for each statement of current archive protection. The P51R report gives 1.25–1.31 s for the check on its local-backed remote fixture. D4 §11.3 and core §14.2 give a whole L0 assembly 200 ms. Background checks can resolve this conflict. The repairs below preserve that approach and the separate checks for retention, upgrade, restore and deletion.

## Musts

**F-A23-55 · must · Make the doubt recoverable before it can affect credit.** Closing a lost listing, then marking doubt for each of its archives, leaves a cut where the entry is closed and some archives keep their old credit. A start after a restore or removal can likewise miss an invalidation saved in a separate step. A durable open record solves a missing end only if startup accounts for it before using the old facts.

In §14.5 replace “Doubt” with:

> **Doubt.** Enter each look durably before sending it. Keep the entry order and the archives it concerns recoverable. Close each entry once, together with its result or the record that the look was given up. The closure records any doubt for all affected archives, or carries enough information to recover it as part of that same record. Before serving protection or entering new looks at startup, close all looks left open as given up. Discard any later delivery for a closed entry.
>
> A bad result or a given-up look puts each affected archive in doubt. An instance restore and a recorded target removal or move also put affected archives in doubt as part of the same change. Discard looks from before that restore, removal or move, including later deliveries and after a return to the old target. Other configuration changes leave looks usable.
>
> Doubt ends when a good read and a good listing entered after its latest record are both on record. A good look entered earlier gives no credit, whenever its result arrives. A bad result of a still-open look raises doubt when recorded, even after newer good looks. A recorded bad result still governs the warning through later abandoned looks until both new checks are on record, or until a restore, removal or move discards that result. Entry order governs doubt. Use elapsed time for age and clock dates for display.

**F-A23-56 · must · Bind both kinds of result to the same place and settle the listing boundary.** “At the archive's own place” qualifies only bad results. A matching name and size from the wrong place could renew listing credit. “May have had” also allows a good listing from an uncertain start to earn credit. Durable publication can occur while a listing runs in two different ways. If the final name was already in place at entry, the listing can count once publication is proved. If the final name came later, the listing tells nothing about that archive.

In §14.5 “Results”, add at the start “Use a result only if it is bound to the archive's recorded place of publication and final name. An unresolved binding is a failed look.” Replace its last sentence with:

> A completed listing gives a separate result for each archive that had already reached its final name at that target when the listing was entered, even if proof of publication comes later or the file has since vanished. If the archive first reached its final name after entry, the listing has no effect on it. If that order is unclear, report a failed look for that archive. A listing given up or found open also raises doubt for archives at that target that may already have reached their final names at entry.

**F-A23-57 · must · Keep expired evidence expired.** After a listing expires, move the wall clock back to one minute after its start. Neither date lies ahead. The expired listing can count again without any new storage response. This makes the two-minute promise false. A clock step can change displayed dates without changing entry order or the elapsed time used for credit.

In §14.5 “Limits”, replace the first two sentences with:

> An archive protects now while it is out of doubt and usable elapsed age from entry is at most 30 days for Read and two minutes for Listed. These are initial defaults, applied when the statement is made. Time asleep or stopped counts. A wall-clock step cannot make a look younger. A fact is unusable if its date is ahead of the clock or the service cannot establish that it is within its age limit.

**F-A23-58 · must · Retry an unusable read and tell the owner when bytes cannot be matched.** A read dated in the future can be unusable while far from its expiry. “Nears its limit” need not schedule a replacement. F98 can also represent a proved publication without a byte record (`backup.py:1213–1216,1283–1285`). Fast checks cannot earn credit if the expected size or digest cannot be established. Guessing either from the current file would make its read self-confirming.

In §14.5 “Two dated facts”, after “Publication alone does not supply it”, insert “Use the expected size and digest only if established from evidence tied to the publication. If either cannot be established, give neither date credit and show that reason. A comparison whose expected value is missing is failed.” In “Work” replace the read and retry sentences with:

> Give each archive a turn for a full read when its Read is missing, unusable or nearing expiry and no newer archive on that target protects now. After a failed or bad read, wait a finite time longer than a listing interval before retrying. Increase the wait for repeated failures while the listed facts stay the same. A change in those facts can bring the read forward. Give other archives their turns during the wait.

**F-A23-59 · must · Make BK-6 decide the changed claims.** The setup says one current archive and one fault even for tests that need none or several. A program can pass a crossing test yet ignore a late bad result if both newer goods are already recorded. An expiry test can miss falsified dates, and a test holding one name cannot prove the scope of a lost listing. The draft permits serial looks of each kind, but some BK-6 branches require two of the same kind in flight.

In BK-6 replace the common setup and the two sentences after it with:

> For single-archive fault runs, begin with one proved publication away from this machine, both dates current and no replica or other off-machine copy. Use the stated setups for publication, multiple-copy and retention runs. Keep past successes visible. Compare both status commands and the one L0 warning line within budget, with no line where no warning applies. In each doubt test sample before a retry, after just one required new good look, and after both required new good looks are on record and within their limits. Require no credit until the last sample.
>
> Where a same-kind overlap is prevented, hold the first look through result recording and verify that the second cannot enter early. Exercise the read/list crossing separately. For a lost listing, keep the later copy in the fixture even if it must wait for its first listing. Require the recovered doubt to cover the earlier copies and omit the later one.

In BK-6 add these deciding observations to the named cases:

- **New archive.** “Enter a listing before the final name exists and complete it after publication. Repeat with the final name already in place at entry but publication still unproved. In the first run verify that neither a match nor an omission changes the archive. In the second require the matching list to supply its own date once publication is proved.”
- **Failed looks and clock.** “Show the failed attempt and its time and check that both good dates are unchanged. Expire the listing while the read is current, then step the wall clock back so both dates would appear current. With no new result, require C. Separately step back until the read date lies ahead, then keep that clock steady. With the listing usable, require a new read to start and recover credit without waiting for the old date to arrive.”
- **Open looks.** “Hold a listing entered for two copies with current checks. Publish a third copy and give it both checks while the first listing is held. Keep a checked copy on another target. Stop before recording the first listing's result and interrupt startup again while it settles open looks. Before any retry, inspect the recovered records for all four copies. Require both earlier copies to be in doubt and the later copy and other target to keep both checks. In a separate run with a recorded bad result, give up a new look and require N for the sole eligible copy until both new checks succeed.”
- **Late results.** “Hold an observed bad result from a still-open look. Enter and finish a newer good read and a newer good listing, and verify credit. Deliver the held result. Require N for the sole eligible copy until another good read and good listing are entered after that result and recorded.”
- **Restore, removal, move.** “In the removal run, deliver the earlier result after re-adding the original target. Repeat after restore with surviving proof. Sample before new looks and require the old result to change neither date, doubt nor warning.” Replace the schedule control with “Change only the schedule. Require both good dates and existing archive credit to stay. Apply the new period to the old-backup warning.” In the “Several archives” warning control, add “Keep both check dates current for the old backup and require both the age and failed-attempt warnings.”

**F-A23-60 · must · Tell the owner what can withdraw the estimate.** The shortening in -52 lost what makes a list usable and why a valid-looking pair can stop counting. “One more read” in the change map misses the new listing, the lost estimate and the possible warning. A single late bad result can have those effects even with fast storage. Serial checks avoid this particular race only if serial through the recording of the result.

In “For you” replace the first sentence under “Yes” and the two warning bullets with:

> Backup status uses the newest backup the program can prove it saved away from this computer, at a place you still use, that passes two checks. Its contents check must be at most 30 days old. A file list started in the past two minutes must have shown the expected name and size, with no conflicting fingerprint.
>
> - **“Protection could not be checked”** means a saved backup at a place you still use lacks a usable pair of checks, and there is no unresolved finding that it was missing or wrong. Even a sound backup can stay here if the program cannot finish the checks in time or lacks older records needed to match the bytes.
> - **“No verified off-machine archive”** means there is no confirmed saved backup at the off-machine places you still use, or each such backup was found missing or wrong and still needs both checks repeated.

After “After a crash it may be needed again”, add “An unfinished check, a restore or a destination you remove and later add again can make both checks necessary. Even an earlier finding of missing or different bytes can do that if it arrives late. The estimate can disappear and a warning can return while the program checks again.” In the change map replace the last two sentences on needless doubt with “Credit can disappear until both checks run again. Allowing only one read per archive and one listing per target at a time, through recording each result, avoids this particular race.”

## Limits

**F-A23-61 · limit · A sound archive need not earn credit continuously.** A newer protected archive can spare an older one a read. Repeated interruptions, stale provider answers, unsupported files and checks that never finish together within their usable windows can leave no estimate. With the replica off, §12.7 gives C for an eligible copy with no standing bad result and N when every eligible copy has a standing bad result or none is eligible. A later match in a file list does not prove the bad bytes were replaced. A stale list can also miss a same-size replacement.

**F-A23-62 · limit · Existing gaps and implementation.** F-A19-63 (core §13 and R-22), F-B33-01 (sealed results), F-A23-09 (manifest), profile §3.5/D-172 (unseen repointing) and F-A23-20 (an enabled but ineffective replica suppresses the archive warnings) remain open. F98 still shares a target observation and can treat a missing-folder-shaped error as empty (`backup.py:1078–1096,1497–1540,2234–2366`). This code is provisional.

## What I examined and what I did not

The findings above include the source, hash and anchor checks. No agents ran. I matched the five input hashes, the D-226 to D-231 texts and the edited anchors, including A14's separate BK-6 disable rule. I checked relevant overlaps in open A11, A21 and A22. Codex performed the review. The exact runtime model variant was not available for verification.

This report is owner gate evidence. I reviewed reported P51R/P51S synthetic results and read F98's relevant binding, publication, observer and status paths. I ran no product tests and produced no realized product results. I did not inspect raw trial records or verify real storage, restore, replicas, power loss, production sizes, timing, costs or the rest of F98.

I compared two A23 variants, draft 6 and Claude's draft 7, its successor after Review 6. I judged draft 7 alone against A19 on safe credit, truthful warnings and tests that reject wrong behavior. Earlier reviews were used for finding history. I inspected one code snapshot and selected no variant or setting from measured results.

No consequential judgment relies on D1 or D2. I screened D1 1.22 F-31 to F-35, the D-65 lineage in semantic history, and D2 1.18 §§11–13 for restore coverage, objections and latency. I found the D3/D4 timing conflict above and no applicable D1/D2 conflict in those records. Live pilot and external issue records were outside the review.

**Subject SHA-256** `dd7d28cf553d96bc24dab596d18178f4982ba9ada26e321fb51f640a3e5ef233`
