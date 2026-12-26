# Amendment 20 draft 3 · Sol review · 25 December 2026

**Vote 1 (work status, comparison refusal and Chinese hint) — NO-PASS for owner ratification.**
**Vote 2 (repair list and unfinished reads) — NO-PASS for owner ratification.**

## SERIOUS CHALLENGE

**SC-A20-01 · must · Vote 1 · D4 §20 and W-53.** The draft replaces D-221's demand for exact values from missing history with bounds, unknowns and report coverage. That settles the count rule. The age rule still leaves cancelled work outstanding, and W-53 can reject a supported silence bound. F-A20-17 and -18 give the D4 repairs.

## Must

**F-A20-17 · Vote 1 · §20, Times of the work lines and Last asking, and W-53.** A purge can remove the only input to a paused job. The job will never finish, so “until it is done” would keep it on status after the work ceased to be needed. If nobody ever asked, a later, unrelated job can also inherit the silence before an idle spell.

> In Times of the work lines replace its first sentence with “Work is *outstanding* from when something makes it necessary until it is done or no longer needed. It stays outstanding while a pause holds it back, after a failed or lost attempt and before a merge, for as long as it is still needed.”
>
> In Last asking replace the no-worker sentence with “If no worker has ever asked, apply the age rules to the start of the current uninterrupted period with outstanding work of that kind.”
>
> In W-53 Basic add “With no worker having asked, remove the only input to a paused job so the job is no longer needed. Require no age or silence for that kind while it is idle. Start new work of that kind after more than 60 s idle. Measure the silence from the new work.”

**F-A20-18 · Vote 1 · W-53 Restart.** A service can retain proof that no request arrived after 30 s without retaining the last request at 0 s. It then owes “at least 70 s” at 100 s and “at least 170 s” at 200 s. Both fail the row, which allows only unknown and 150 s when the exact time is missing.

> In Restart replace the assertions at 100 s and 200 s with “With no request after the one at 0 s, read at 100 s and 200 s. Require the exact age of that request if its time is established. Otherwise require the greatest established uninterrupted silence as a lower bound once it reaches 60 s, or unknown below 60 s. Observation from 50 s alone gives unknown at 100 s and at least 150 s at 200 s. Use a greater bound if the service retained evidence of uninterrupted silence before restart.”

**F-A20-19 · Vote 1 · §18 and W-80.** An allowed comparison can be unevaluated because the new label's source inference timed out. The readable candidates' existing vectors are then all versions the attempt did not compare. The new rule can turn an ordinary offer with a stated limitation into `comparison_changed` on an unchanged store. `coordination.py::_prepare_offer` already distinguishes a request-local failure from an invalidated comparison.

> In §18 replace the three sentences beginning “For a new key offer” with “For a new key offer (§12.1 item 1), if preparation reached stored label-vector comparison, prepare it again when the commit check finds a usable stored vector version of the readable named key or of an open, same-kind candidate the caller may read, and that version was unavailable to the preparation or has changed since then. This includes a missing named-key vector that becomes usable before commit. A vector is usable here only if its use is allowed for this comparison. When a request-local failure prevents preparation of a new label's source vector, report the unevaluated criterion under the ordinary offer rules.”
>
> In W-80 Once, after the identifier-only control, add “With a stable readable candidate vector, make only the new label's source inference time out. Require the ordinary offer with the unevaluated comparison indicated and no comparison-change retry.”
>
> In the owner page replace “If their comparison keeps changing, it gets a refusal and can try again.” with “If usable label vectors keep changing before the offer can be saved, the service can refuse the attempt and the agent can try again.”

**F-A20-20 · Vote 1 · W-80 Once, Every time and Hidden.** §18 makes the retry conditional. A service can compute the source vector first, then serialize its stored-vector comparison and offer commit against vector publication. Such a service has no point where W-80 can publish a vector between the two operations. This also applies to the hidden-vector control.

> In W-80, before Once, add “Use the forced between-preparation-and-commit changes where the design admits that interleaving. Where it serializes comparison and commit against publication, show that a publication started during the comparison cannot change the compared versions before commit. Run the positive and hidden controls on each side of the serialized boundary. Require the offer to reflect the readable versions in its serialized order, with one stored offer and result per successful request. Require the retry and exhaustion outcomes wherever a change can invalidate preparation.”

**F-A20-21 · Vote 2 · §8.2 and Limits.** Status can open no payload and still wait behind a recheck or kit repair holding the list lock. That meets the narrow §8.2 wording while defeating the owner's promise and W-79. The source also shows a required code fix. `restore_command.py::repair_payloads` copies the list. `daemon.py::recheck_repairs` can then remove a different entry. Assigning the old copy at the end of repair restores that entry.

> In §8.2 replace the status sentence with “For the owner, status shows the cached repair list labeled as last checked. To obtain the list, status opens no listed payload and waits for no recheck or repair I/O.”
>
> In Limits replace the sentence beginning “The kit repair and recheck paths” with “The kit repair and recheck paths need a code change and a witness so concurrent updates preserve completed removals.”

**F-A20-22 · Vote 2 · §21 and W-79 Reads.** The contract counts abandoned reads that are still unfinished. A service that completes cancellation before it gives up waiting has no count to raise to the limit. The row also needs to require that the limit disappears with the count, as C-21-3b says. §21 should say what the limit bounds.

> In §21 after the definition of hanging reads add “The limit is the most such unfinished reads that this run permits. A read whose cancellation has completed has ended.”
>
> In W-79 replace the Reads steps through “end all → no number” with “Hold a deferred payload read while the service is still waiting. Require that it not be counted. If the design permits reads to remain unfinished after it stops waiting, hold them up to its supported limit and hold one other kind of read alongside. Require only the abandoned, unfinished deferred reads to count and require the reported limit to equal the limit in force. End one, leaving others if possible, and require the count to fall. End the last and require both count and limit to be absent. If the design ends the read before it stops waiting, show that the read has ended and require both fields to be absent.” Keep the authority check.

## Limits and review-2 disposition

**F-A20-23 · limit · §12.1 repeated offers.** The release-time diagnostic in `src/upms/README.md` I-199 can lose an earlier material gap. D1 F-46 and F-49 still apply. “Not part of these votes” and “Needs its own text” now ask how to retain the warning safely. W-80 concerns a fresh offer and does not close the repeat issue.

**F-A20-24 · limit · clocks, mirrors and restore.** §20 states the stable-clock assumption. Vote 2 leaves the separate online mirror wait visible. The missing `restore_incomplete` row in accepted §18 remains for Amendment 17. These limits do not block either vote.

| Review 2 | Checked in draft 3 |
| --- | --- |
| F-A20-09 | Both §20 passages and all named W-53 edits are in. The retained bounds, pauses, cause order and purge cases agree with the text. F-A20-17 and -18 address the remaining status and restart cases. |
| F-A20-10 | Ends and W-54 carry the wording, including worker-only replacement. Null, partial zero and full coverage have different setups. Retained reports and different worker kinds can pass. |
| F-A20-11 | §§18 and 12.1, C-12.1-1 and W-80 take the wording and controls. Same-request retry and ordinary size-only accounting agree with D-225 and C-13.1-7/-8, including with Amendment 16 draft 11. F-A20-19 and -20 address the remaining comparison cases. |
| F-A20-12 and -13 | §8.2, W-79, Limits and the owner page take the edits. Keeping the first text's return and the second text's wrong bytes makes the ordinary recheck and integrity cases reachable. One replica exclusion suffices. The test permits serialized list updates and an authority refusal. F-A20-21 and -22 address the remaining gaps. |
| F-A20-14 to -16 | Both repeat-warning passages, all three inventory clauses and the exact two-sentence W-56 check are in. The new row numbers preserve the old entries and the printed base totals. W-56 and W-58 use reachable separate script fixtures. W-58's three-Han positive control can pass without the short-fragment hint. |

The retained §20 suffix agrees with the count rules. I checked all 15 literal anchors and five input hashes. The votes have disjoint edits and either can be applied alone. Both orders of the shared §20 change with Amendment 16 draft 11 give the same result.

## What I examined and what was outside reach

- This is textual gate evidence under SSDP 7.2.1, using authority through D-225. All material tool and source findings are above. I used no agents. I read both votes, the changed clauses and rows, the cited accepted rules and the affected status, repair and offer source. The prior Sol review supplied much of the text, limiting independence for those passages. I produced and ran no product results. Raw runs, real storage faults, live mirrors, full restore, load, model quality and code qualification were outside this review.
- Two text variants were compared, Claude's draft 2 → Sol review 2 → Claude's draft 3. Draft 3 was the fixed subject. I checked two single-vote splices, both orders of applying the votes, and both orders of the adjacent §20 splice with Amendment 16 draft 11. The criteria were faithful replacement, compatible duties and reachable witnesses. I selected no product or test variant and changed no subject after seeing results.
- For D1 I hash-checked 1.22 and searched F-46/F-49, D-209's waiting-span reading, the D-214 coverage disposition, W22 r2, W26 and semantic history for hidden coverage and missed criteria. D-209 settles SC-16C8C-01 for search coverage, distinct from owner work status. W22 r2 records F-A4-14 settled. Draft 2's review records the P42 repeat gap as still open. W26's deletion-marker issue lies outside these votes. W-56 retains the D2 §3.3 independent prune check. I found the D2 references and recorded tensions in the local evidence and reviews. D2 1.18, its D-208 record, P42/P43 originals, other checkouts, external issues and private deliberations were outside reach here. No new D2 judgment is needed for either verdict.

Subject SHA-256 (`UPMS_D4_0_85_Amendment_20_Draft_3_2026-12-25.md`)
`c371932aca274a54841468a2981cb55d331f12fa297cbf6f85603dbf68a9be66`
