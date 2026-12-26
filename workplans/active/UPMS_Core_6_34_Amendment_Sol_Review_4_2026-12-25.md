# Core 6.34 amendment draft 4 · Sol review · 25 December 2026

| Owner question | Verdict |
| --- | --- |
| 1. Hide removed words before the cleaned note opens | **PASS.** The detailed choice distinguishes saving, blocking, confirming and opening. It states the risk of an indefinite wait and qualifies recovery. |
| 2. A text and key without a record | **NO-PASS.** Keep the duty to list established loss and say who can see a finding of unverified text. F-D3-45. |
| 3. May a restore wait for you? | **NO-PASS.** The short ballot still confuses proof with an optional copy. The two restore votes can give the same text different labels. F-D3-46. |
| 4. What the 60 seconds promise | **NO-PASS.** The new worker rule can stand. The owner can still read the ballot as a promise that a removal acts at once. F-D3-47. |
| 5. What a hidden record changes | **NO-PASS.** The notice rule contradicts itself and the short ballot overstates what hidden changes cannot do. The write exception is sound. F-D3-48–49. |

## SERIOUS CHALLENGE

- **Must · D3, Q2/Q3 and Q5.** An unverified survivor with no optional answer can get two labels. At zero content allowance a bare recovery reply cannot also carry the mandatory page notice. Resolve both in the core before the affected votes. F-D3-45–46, -48.
- **Limit · Carry forward.** The sole safety donor, unreadable proof source, stopped worker and hidden-checkpoint cases still require the named changes and evidence before use. P17/P20 show misses for measured forms of redaction, and leave the proposed first commit unmeasured. F-D3-50–54.

## Must

**F-D3-45 · Q2 · Keep the established-loss report.** T04 now points to §12.4, which separates outcomes but never expressly requires the D-205 A3 missing entry for established loss. The first table also omits the access condition. Review 3 supplied the pointer assuming it preserved the old loss duty. Draft 4's explicit conflict check exposed that omission.
> After “A source that could not be checked establishes no loss” in §12.4, add “When the loss of a replacement is established, list it as missing for readers entitled to know of it. An unverified surviving payload does not establish loss.”
> For the first table's Q2 answer use “The text needs its verified record to be restored.” For its price use “An authorized restore operator can be told that unverified text was found. Details about the note need proof of access. Archive rotation can remove the only copy. Service stays closed until the original is purged from the restored live stores and the required checks pass. That wait counts toward any restore time target.”

**F-D3-46 · Q3 · Say which answer can wait and use the recovery labels in force.** The first table's “Only a restore” rules out waiting for proof on a timed restore. The full choice fixes that, but the rule inherited from F-D3-24 labels a found unverified text “not recovered” when the optional prompt closes unanswered. Q2 requires its own label. Review 3 checked timing and the general gap rule without tracing that paired case through prompt closure.
> For the first table's Q3 answer use “Any restore can stay closed while it lacks required proof or an allowed acceptance of a gap. Only an archive restore with no time target may hold up opening for an optional copy.” For its price use “After loss of a replica-protected site, the four-hour target runs from loss of service to verified basic service, including every wait, even when an archive is used. A timed restore can open without the optional copy once its other requirements are met. A copy found later needs a new restore.”
> In Q3’s “Today”, replace “This holds only with the replica” with “The target applies to loss of a replica-protected site, even if an archive is used for recovery.”
> Replace §12.4 from “Without a usable answer” through “leave the owner decision blank”, and use the same rule in the detailed choice and combined note. “Report the gap under the recovery rules in force. Use ‘not recovered’ for an unresolved copy gap, and keep any established loss, unverified surviving text or effective deletion under its own label. Leave the owner decision blank unless the owner expressly chose to continue without the optional copy on an untimed archive restore.”

**F-D3-47 · Q4 · Keep the price of pending removals and late effects visible.** The shorter table drops a late save's durability and the restored-cut limit on what a retry can tell. The inherited “acts at once” hides the wait to commit and the separate clearance waits. Review 3 checked the worker deadline without reading that sentence against a hung worker at the fence. T180 retains “recorded, not failed”, although the clock allowance cannot make a blocked act succeed.
> Replace the sentence that a removal acts at once with “When a removal’s barrier commits, the service blocks new affected releases and derivations. Confirmation waits until both checks show that the worker has cleared the material and that no affected send remains inside the service. If either check fails, the removal is unconfirmed and its restriction stays in force.”
> For the first table’s Q4 answer use “The check before each covered use refuses an expired attempt. Its deadline is at most 60 seconds after the attempt starts.” In both owner tables use the following for late saves, retries and finished answers. “A save that committed late stays saved. A stopped or hung process may give no reply. A later authorized retry of the same request reports the recorded effect if known at the restored point, or says the outcome is still unknown. An answer finished in time can leave after key withdrawal only if current rights, the session and the release checks still allow it.”
> Replace the T180 test description with “Hold the database, payload store and key store in turn while a read, save, redaction and worker step have material open. Stop a process and suspend the computer past the deadline. The next ordinary use check refuses. Observe late start and late finish of the single checked act separately, with all barrier and release checks still in force. Observe retained unused material separately. Test the completed-answer exception with and without current rights, session and cleared release fences. A stopped or hung process may give no reply. On a later authorized retry of the same request, report the recorded effect or that its outcome is still unknown. Keep the existing retry rules for a restored cut.”

**F-D3-48 · Q5 · Define what counts as a page in §10.5.5 and both owner tables.** F-D3-40's packing fixes landed. Its notice wording left the no-page case implicit.
> Keep the two notice sentences and the final coverage safeguards in §10.5.5. Replace the page and packing rules with “Each agent overview or context page carries the fixed notice once in each form, including an empty page. A direct answer carrying readable coordination content carries only the status sentence of that notice. Reserve room for the required notice before packing. If the notice fits but no permitted item fits on a page that would have content, return the notice with bounded recovery and no content. If the notice cannot fit, return only the bounded recovery envelope. An envelope alone serves no page or readable status and carries no notice.”
> For both ballots use “Every overview or context page, even an empty one, gives the two warnings once. A direct answer about a readable coordination record gives only the status warning. The warning takes room. If the warning itself cannot fit, the agent gets only a short recovery reply, without a page or warning.”

**F-D3-49 · Q5 · Name the effects of hidden controls in the ballot.** The first table's “Nothing but this” and the detailed row's “nothing about a hidden change” cover more than ordinary updates. A hidden correction can still remove an old readable line. Review 3 checked the core's preserved controls and the ballot's work limit separately. They need the same scope.
> Replace the reading summary in both tables with “Ordinary changes your agent cannot read leave its view the same if the read gets equally far. Work on them can use up time or the internal work allowance and leave an incomplete answer. Deletions, corrections and restrictions still take effect, including when your agent cannot see their source. It may lose access to affected material. A private ordinary close can leave an obligation looking open.”

## Limits and wish

**F-D3-50 · Limit · Q2.** With F-D3-45, D-205 A3 and its historical summary in core §1 can stand. D4 §14.4, its §14.1 redaction entry, Amendment 6 T04 and X12/U4 must use the new outcomes and prove sole-safety-donor recovery and purge before serving. D4/evidence can follow the vote and must be aligned before use.

**F-D3-51 · Limit · Q4.** Amendment 4's punctual exit and R11's literal custody bound must be replaced before use. The draft names both. R11 is itself accepted D3, so bind its conforming edit with Q4 before activation, alongside Amendment 4's D4/evidence changes. Keep both fences and the post-commit deadline.

**F-D3-52 · Limit · Q5.** Amendment 10 §12.2 needs the elapsed/internal-work exception for generic incompleteness. Keep the same authorized status, counts, dates and continuation at equal coverage and resource outcomes. No further core edit is needed for this clash.

**F-D3-53 · Limit · Q5.** Amendment 10 §11.1 and W-47 must count one notice per served page and test continuation, empty pages, direct answers and the bare envelope. “Once” in force never settles those cases. Approve that paired D4/evidence change before use. The core's envelope clash still needs F-D3-48.

**F-D3-54 · Limit · F-D3-42.** The limits paragraph carries it verbatim. Keep the queue, commit, fence and opening clocks distinct, the idle-save rule, Amendment 11 F-A11-14–17 and -20, W-42, and the stated restore, page and expiry evidence open.

**F-D3-55 · Wish · F-D3-43 and F-D3-44.** Keep the two read rules. Replace the order claim with “For any set of yes votes, their order makes no difference to the resulting text.” Q1 with Q2 keeps a proved pending revision pending. Q4 covers opening and donor work. Q5 keeps authorized waiting coverage. The label repair preserves separate votes.

## Checks and reach

F-D3-35 lands in Q1's choice, safety qualifications, waiting row and combined note. F-D3-36 lands in the right places. Taking the whole final paragraph and splitting replay from purge preserve both duties. F-D3-37 lands in §12.4 and the detailed choice. F-D3-38 replaces the old worker sentences and T180's unconditional retry. Its shorter ballot need not include test instructions. F-D3-39's three replacements and detailed price land. F-D3-40's packing edits and F-D3-41's scoped write wording land. The old conflicting language is gone at those sites except for the retained T180 qualification and the owner/core issues above. F-D3-42/43 land in Limits and the combined note.

SSDP 7.2.1. All 26 draft hash bindings match. I checked the relevant owner bindings against Review 3's authority. The draft inherits Sol wording, which has no fresh independent corroboration here. Material tool findings are above. No agents.

I reviewed reported synthetic P17/P20 timings and P32R/P37/P37R disclosure and custody observations. I ran no product tests, generated no product results and prepared no gate evidence. The review excludes raw traces, real owner data, full code and test paths, live restore and replica behavior, suspend/stop trials, larger profiles and all-page wire behavior.

One current text, Claude's Draft 4 after Draft 3 and Review 3. I compared its 19 written choices for preservation, enforceability and owner cost. A text-only check tried 16 uniquely located edits over 31 nonempty vote sets and 325 orders. Each set had one result. The replacements above follow those checks. No new executable variants or selection by performance. P17's old, new and chunked paths and P20's three finalization forms are inherited trials. None establishes the proposed cutoff.

For D1 F-45/F-46 and D2's coverage and §13 profile rules, I searched local workplans, prior reviews, W22/W26, the Astra ledger, ratifications and semantic history. D-209 settles SC-16C8C-01/F-080-01 for waiting-span counts. D-214 answers F-A4-14/21 for covered disclosure. F-B28-01/02 remain open for overview. W26's deletion-marker issue does not decide recovery labels. D2 §13 leaves larger-profile times to their binding. D-208 leaves F-D207-R3-01 open in §10.8, which does not set recovery time. The original D-205 ruling, other refs, hosted issues and private records were outside reach.

Subject SHA-256 `dde2867c1a5b1271c67923c8d3fd2ba60602d489f2b1d7aecf0e066745e5ba90`
