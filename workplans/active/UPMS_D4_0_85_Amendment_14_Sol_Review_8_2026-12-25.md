# Amendment 14, draft 8 · Sol review 8 · SSDP 7.2.1

1. **Review 7 repairs.** F-A14G-01 landed in §14.5 step 2 and Targets, W-66 Archive and C-14.5-19/-23. -02 landed in §§5.2, 12.6 and 14.1, C-12.6-27 and W-66. -03 landed in §§14.3 and 14.5, BK-2 and C-14.5-11/-25/-26. -04 landed in §§8.2 and 14.3, A9 and the P-3 note. -05 landed on the owner page. -06 landed in the named D4, A9 and evidence clauses, but the §13.1 replacement misses D-225 and narrows the fallback. -07 is recorded in Limits. The listed moves and omissions are accurate as a change map. The claim that the retained sentences all fit is too broad. No removed repeated send instruction is needed after F-A14H-01.
2. **Claude's additions.** Keep the staged-copy listing, and cover the staging file through its exit. BK-2's new phrase is right and needed at the two first-publication cuts. The deadline's §13.1 pointer is right and needed. The key service, archive and worker explanations fit the page. The extra sentence on recording each reply needs a scope and an exception.
3. **Copy states.** The new no-move and discovery clauses distinguish the states. The joined text still leaves an exit gap for staging and an ambiguity about what counts before publication. The history rule reaches cleanup and replay in words. Its witness exercises restart, and needs an older-cut replay branch.
4. **Changed and retained clauses.** The §13.1 conflict is exact. The other places that can collapse claim, success or exit are named below. The other scoped summaries can stay.
5. **Owner page.** The vote is understandable. The page overstates reply recording, omits the inventory record from successful publication, and leaves out when a possible archive keeps a deletion from being called complete.

**Owner ratification · NO-PASS.**

## SERIOUS CHALLENGE

**D4 §§13.1, 12.6 and 14.5.** The candidate can undo D-225's current-release condition and leave no refusal for an ordinary successful answer whose accounting fails. It can also let the last target claim leave while a staged archive still holds the deleted text. The accepted D4 retry rule and core 6.34 §12.7/B1 provide the baseline for repair. See F-A14H-01 and -02. F-B33-01 remains a separate code limit.

## Must

**F-A14H-01 · must · Bind the common send rule to the accepted paragraph.** D-225, Amendment 13 Text S, already replaced “so a retry returns the result (§6.2)”. The second new §13.1 row cannot apply to the accepted paragraph as written. Applying it to the raw base would also restore an unconditional retry claim. The shared fallback is grammatically tied to “A refusal named elsewhere”. A normal recall or write acknowledgement has no selected refusal, yet its release record or size-only entry can fail. C-13.1-5/-8, CM-8, X9, V-48, I-2 and RETRY-1(e) still require the fallback in those cases.

> Keep the first §13.1 deletion. Label the second row “Amendment 13, Text S, D4 §13.1”. Its Old text is “If that entry cannot commit, the caller gets `release_unavailable` and nothing else, and the operation's recorded outcome and result record are unchanged, and a retry follows §6.2 under current release rules.” Use this New text after the two accounting rules:
>
> “A refusal named elsewhere for a reply governed by this section selects the code for that reply. For every reply governed by this section, if the required release record or size-only accounting entry cannot commit, send only `release_unavailable` and the protocol reply identifier, with no further accounting entry (core §13, T63). Leave the operation's recorded outcome and result record unchanged. A retry follows §6.2 under current release rules.”
>
> After the new evidence rows add “For the accounting-failure checks in C-13.1-5, C-13.1-8, C-18-23, CM-8, X9, V-48, I-2, RETRY-1(e), RL-1, W-66 and W-67, apply §13.1 to the reply fields. Check that the refusal has only its code and protocol reply identifier. Keep the existing state, retry and send-owner checks.”

Keep the existing before-send rules, including the search rule, and §13.2's separate send-owner refusal. §8.2, §14.3, A9 and the evidence can keep their shorter references. W-39 still gives a healthy-accounting control. W-66 and W-67 still distinguish accounting failure from the operation-specific refusal. The P-3 compatibility note reaches the old live oracles in (a)–(c).

**F-A14H-02 · must · Keep the staging copy accounted for after the handoff.** §14.5 drops the per-target hold once the first claim is durable. §12.6 lists staging only “while its hold may cover the unit”. On a one-target run, commit the first claim, fail the write, prove the target empty and clear the claim, then leave staging cleanup blocked. The finished file in the allocation can still hold the text and wrapped key. The required target handoff works up to that first claim. The staging file needs its own exit. The code already keeps a staging record until staging is confirmed gone.

> In §14.5 “Archive content and cut” step 2, after the per-target hold rule, add “Keep a durable staging record for any staged archive that may still hold the unit until its staging is verified gone. A target claim takes over accounting for that target only. Retire a hold or claim only after preventing further writes that use it.”
>
> In §12.6 Surfaces replace the staged-archive sentence with “List every staged archive whose hold or staging record may cover the unit. Keep it listed while it can still supply a write or its staged bytes may survive.” In C-12.6-25/-26 add “Account for staged archives under §12.6. While a covering hold or staged copy remains unresolved, require neither completion state.”
>
> In W-66 Archive add “On a one-target run, commit the first claim, then clear it on proof that the target was never written. Keep the finished staging file and restart with its cleanup blocked. Require it to stay listed and prevent `managed_complete` and `complete` until the staging exit is verified.”

**F-A14H-03 · must · Name which kind of counting and which exit.** §14.5 says “Never count a new copy” before the decision, although §12.6 must already count it for deletion. “Keep existing name claims and possible copies until verified exit” also leaves unclear whether an attestation or provider-policy expiry can close the relevant entry. Publication alone is never an exit, and verified unlink on a remote target can still leave a provider-held copy.

> In §14.5 “When a result cannot be sealed”, use “Count the new copy as a publication success only after the verified current transition, its sealed result and its required decision are durable. Start retention only after that point. Continue to account for possible copies under §12.6. Keep each claimed name and residual listed until its own exit basis is recorded. Distinguish verified removal from provider-policy expiry and owner attestation.”
>
> In §14.5 Targets, use “Keep each claimed name until it can receive no further writes under that claim and its exit is established under §§12.6 and 14.5.” In §12.6 Completion, after “A successful replacement publication alone establishes no exit”, add “Record `replaced` as a target exit only after verified removal of the predecessor. Keep any provider-held residual listed until its own exit basis applies.” For BK-5's single-copy oracle use “The predecessor gets target exit `replaced` after verified removal. A provider-held residual stays listed until its own exit basis applies.”
>
> For the unlink cut in BK-2, BK-6 and W-66 use “Require the new publication to remain the last verified success. Keep the old target copy listed until its verified removal is durably recorded. Keep any provider-held residual listed until its own exit basis applies.” In “Why no result needs an exception to sealing”, Archive copies, use “Retention starts after the new publication's decision is durable. A predecessor leaves deletion accounting only on its own exit basis.”

**F-A14H-04 · must · Keep a verified file out of publication-based choices until the decision.** A file can pass target verification before the publication is decided. Amendment 8 §5.4 point 3 still selects from “the verified archives”, and draft 8 leaves its intended reading in Limits. With a published A and a newer, verified but undecided B, that wording can choose B for upgrade, even though the published fallback is A. Ordinary restore discovery may still offer B if it validates. BK-2 covers crashes after partial and move, and its new first-publication phrase is right. Those cuts do not distinguish a recorded `current` row from its durable decision.

> In Amendment 8 §5.4 point 3 use “Of the successfully published archives (§14.5), take the one with the newest cut. For equal cuts take the one with the greater identity. Check that chosen archive at its target as follows.” Keep the existing refusal if the chosen archive fails its checks. In Amendment 8 U5 add “With an older successfully published archive and a newer verified file without a durable publication decision, require selection of the older archive and run its checks.”
>
> In §14.5 Protection statement add “For the archive-only recovery and protection statements implementing core §§12.7 and 14.2, including Profile 0.60's Recovery row, a verified off-machine archive counts only after successful publication and while its presence remains verified.” Apply the same reading in BK-6 and C-14.5-25. Keep Discovery's newest-valid-file rule.
>
> In BK-2 and W-66 Archive add “Separately stop after the canonical `current` transition and before its required decision. Before reconciliation, require no new publication success or protection credit and require that no attempt to remove the predecessor has started. On a seeded target require the predecessor still present and accounted for. Then reconcile and check success only when the decision is durable.” In the read-through replace the summary of the three states with “A claim accounts for possible bytes. Verification alone establishes neither publication nor removal. Publication requires the durable current transition, sealed result and decision. A copy's exit needs separate evidence.”

**F-A14H-05 · must · Make replay distinguish the historical write from current absence.** §§5.2 and 14.1 require preservation, and §12.6 gives the right result. The added W-66 and C-12.6-27 language can pass with a surviving canonical row and fail after log replay from an earlier cut. Restart after cleanup alone cannot test the new replay promise. Verified removal can clear the last name without proving that nobody took a copy.

> In §14.1's `archive_copy` row add “The replayable state retains whether this archive and target may have received the cut, even after the last name leaves. A committed claim authorizing a write stays possible unless affirmative evidence establishes that the write could not have occurred. An absent name after cleanup establishes no such proof.” In W-66 Archive and C-12.6-27 add “On a separate branch restore a cut from before the claim with the surviving log through verified exit. Require the same `managed_complete` until outside-copy attestation. For the never-written control, use a committed claim whose write is proved never to have started. Clear the claim, replay it from an earlier cut, and require `complete` once all managed surfaces are cleared and no other archive was written.”

**F-A14H-06 · must · State the prices of yes in plain words.** The archive and worker definitions help. “Records each reply” wrongly includes the fallback, and the backup success sentence omits the durable current-backup record. The page should separate deletion from provable removal of all copies.

> In “One vote” replace the backup success sentence with “The program counts a backup as successful after it checks the saved copy and saves three things so they survive a restart: the record that makes this the current backup, the encrypted record of the result, and the final decision.”
>
> In “Yes” replace the two reply-record sentences with “The program saves the required record before it sends an answer about your request. If it cannot save that record, you get only a message that the reply is unavailable and a number identifying that message.”
>
> In the status paragraph, after “Erasing the copies can take longer”, add “A backup that might still hold the old text can keep the deletion unfinished, even if the backup never counted as a success. After the program has recorded how every copy it manages left, if a backup might have been written it still needs you to confirm that no copy taken outside its backup locations remains before it calls the deletion complete.”

## Limits

**F-A14H-07 · limit · Retained summaries and code.** R-22, core T175's dated result and T177's single-copy example can be read as healthy retention cases. §§6.2 and 10.10 and C-10.10-6 describe the envelope allowance, subject to release checks. F-B33-01, the capture refusal bypass in `daemon.py` and loss of history in `deletion.py::_archives_written` remain code work. The initial/terminal attempt record failure is distinguishable from claim sealing even though W-66 says “first record of a run”.

> If those summaries are opened, use “sent subject to §§13.1 and 13.2” for the envelope in §§6.2 and 10.10 and C-10.10-6. In R-22 and T177 use “After successful publication and verified exit the predecessor leaves.” In T175 use “With retention usable, exactly the latest three remain after five successful publications.” In W-66 Archive use “Fail the seal of the first copy claim” for the sealing cut. For an independent control use “Fail the initial attempt record and require no target work or claim.”

## What I did and did not examine

I prepared static evidence for owner ratification. I read the 38-hunk diff, review 7, the touched draft and joined clauses, the relevant core and profile passages, and selected archive and deletion code. I checked 118 raw small-place anchors against their named files and checked the changed §13.1 anchor against D-225. I matched the subject's listed D4, evidence and cited amendment file hashes. The findings above include the tool findings. No agents were used.

I produced, ran and reviewed no realized product results. The evidence here covers wording and specified checks. I did not observe wire traffic, storage failures, publication, removal, replay, deadlines or a restart. I did not run W-66, W-67, P-3 or product tests, assess whole-tree implementation conformance, reopen the parked proposals 11, 15, 16 or 17, or apply D-223's gated rules.

I compared three text states: the accepted baseline through D-225, draft 7 and its successor draft 8. I checked review 7's proposed repairs against draft 8 and chose no executable variant. The criterion was preservation of the accepted obligations and unambiguous tests at the changed cuts. The repair wording follows the counterexamples. Confirmation of review 7 wording has a common authorship limit.

No verdict finding depends on D1 or D2. For the preserved exact-target and restore distinctions I checked D1 1.22 F-53 and F-31, its ratification, review request and Astra review, the local history entries D-65, D-84 and D-150, and reviews 6 and 7. I found no recorded tension there against those rules. D-150 records and resolves the earlier D4 startup-versus-restore conflict. Branch history, external issues and private decisions were out of reach.

Subject `UPMS_D4_0_85_Amendment_14_Draft_8_2026-12-25.md` · SHA-256 `d5787e5f2bb9c61e9098563ecab796dbc4e0e35f4b7d0eb0c1474a9b2dc779b5`
