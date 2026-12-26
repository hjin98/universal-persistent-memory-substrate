# Amendment 15 of D4 0.85 and evidence 1.89 · review 3

**NO-PASS for owner ratification.** SSDP 7.2.1. Read through D-225, with D-223 question 4 awaiting its implementing texts.

## Verdicts by question

1. **Review 2 carried over incompletely.** All 31 table excerpts resolve once in their named sources, as do the §15 insertion, R-14 and the §8 map anchor. Text and proof gaps remain.
2. **The two fences do not permit a new local derivation after the cut.** No mechanism was shown for the actual-start rule across all covered paths without making the removal wait.
3. **Shorten it.** Keep the source bindings, operative edits and proof oracles. Cut repeated rules and fold the two change tables together.
4. **One vote is possible after repair.** Amendments 4 and 9 keep separate lease, clearance and restart duties. Amendment 12 keeps removal priority. Amendment 13 keeps the original result and its delivery rules. Draft 14 can join by an explicit precedence rule and is still a proposal.
5. **The owner page is readable but omits the unresolved choice.** Recommend holding this draft. Keep the timings in Limits and state the consequences in the owner's language.

## SERIOUS CHALLENGE · D3, the moment a removal takes effect

**F-A15-24 · must.** D-223 binds core Amendment 1 draft 6, §4. Its reason says, “When a removal’s barrier commits, the service blocks new affected releases and derivations.” Its new §14.2 text says, “The clock exception cannot clear a barrier. Before confirming a barrier, prove worker clearance and send clearance separately.” Amendment 4 point 1 adds both waits to D4 §13.2 and starts their single two-second clock at commit. These waits establish clearance for confirmation. They supply no permission to start opening or deriving from withdrawn material, even if the private result is discarded. Disposal itself may proceed.

Pause a helper just after its check, commit the removal, then resume it before it learns of the removal. If the helper starts the opening now, discarding its output and withholding confirmation leave the forbidden start intact. A lease, socket reply, epoch read or reservation can precede the pause. Holding its admission lock through the actual start can instead make commit wait for the paused helper. The code orders lease registration and send rights (release.py) and has local clock checks (lexical.py, worker.py). I found no corresponding all-path mechanism for the actual start in the worker, its children or daemon threads. An execution boundary that itself owns both admission and the cut could work if demonstrated. Process exit proves clearance only once observed.

Put this in **For you** before any vote. Send the choice to D3 first.

> When a removal takes effect, may a helper that already passed its check start that one step before it learns about the removal? **Keep the strict rule.** Show how to prevent that start without waiting for a stopped helper. This may require moving where work runs or withdrawing an affected feature. Making the removal wait before it takes effect would need your separate approval and could leave the old words readable longer. **Allow one limited step.** A helper that already passed its check may start that one step before it learns about the removal. Its result must be thrown away before it is stored, used again, passed on, published or sent. Keep the restriction in force and confirm only after the service proves the helper has let go and the affected sends have ended. This lets the removal take effect without waiting for the helper, but old words may still be worked on inside the service after that moment.

Replace the order-challenge disposition and the claim in Limits that F-D3-51 is met with “Question 4 remains awaiting its implementing texts. Before resubmission, demonstrate the actual-start rule on stopped workers, children and daemon threads, or obtain a D3 decision and revise §15 and T180 K4–K5 to match it. Lease registration and clearance after commit do not witness actual start.”

## Must

**F-A15-25 · must · Withdrawal, finishing and waiting.** F-A15-12 and -13 reached Check, Withdrawal, Admission, Limits, §13.2 and K4–K5. Moving the returned-value check and adding source binding were right. “Finished” is still prohibited even though the next paragraph lets a started local act finish. Keeping clearance in §15 works with Amendment 4's bound acknowledgement or exit. Replace the affected prohibition in Withdrawal and the wait sentence in Admission.

> An affected act already started or submitted may finish that act. Discard its withdrawn output before acceptance, installation, caching, handoff, publication or release. Order any durable effect itself against the cut. A checked act that has yet to start is governed by the actual-start rule. While waiting for a cut or retrying after it, first release any old snapshot, open material and lock held by that attempt. Keep the operation's other wait and recheck rules.

**F-A15-26 · must · Preserve the operation's reply and budget.** F-A15-17 reached §15 and §18, but inserting `key_deadline` after “Also a capture” makes it capture-only. The pointer is sufficient outside that list. The condensed read-through inherited my earlier overbroad budget sentence. Core §14.2 (D-188) expressly gives a rebuilt answer its own engine budget. Append to the joined §18 row after Amendment 13's addition, and replace “No retry resets an earlier budget” in the read-through, respectively.

> For any operation with a payload refusal, `key_deadline` reports a proved refusal before operation entry under §15. Follow §6.2 for uncertain admission, decided results and blocked delivery.
>
> A fresh key attempt does not reset an operation limit. A permitted rebuild of an answer has the per-build engine budget of §10.3 step 7 and core §14.2. Task and release limits still apply.

**F-A15-27 · must · Join sealing and outage duties explicitly.** F-A15-14 reached §15, the read-through and K6. Separating preparation from confirmation is right. “This section's outage rule” points correctly in Draft 3 alone. Draft 14 §14.2 instead allows an atomic unsealed marker only for a committed deletion barrier and a typed key-store sealing outage. A denied unwrap for a read cannot prove the existing full-outage barrier promise of KMS-1. In §15 replace the outage reference and last sentence of “Result of a restriction,” and add the second paragraph to the read-through and KMS-1 notes.

> Apply §§6.2 and 14.2, the outage rule below and both fences. Expiry and unreadable time never authorize deferred sealing. Apply any specifically authorized §14.2 result-sealing exception under that section's own conditions.
>
> Amendment 14 draft 4 is a separate proposal. If adopted, its §14.2 deletion-barrier exception and reply precedence govern K6 and the full-outage branch of KMS-1. Keep the original result identity, both fences and their original deadline. Test denial of a fresh unwrap and the barrier separately. Until the sealing conflict is settled, record the full-outage barrier witness as open under F-B33-01.

**F-A15-28 · must · Make the row edits executable.** F-A15-18 reached Amendment 4, A15, W-41, the maps, the KMS insertion and the shared evidence note. The forced exits and retained backoff and late-result cases are right. Keep the lease's own earlier limit as D-223 §4 requires. The shared instruction leaves C-3.2-9 claiming only data keys and leaves old Appendix B coverage labels in the rows. Replace Amendment 4's new lease-ending sentence and give the evidence changes as row edits.

> A worker lease ends at the earliest of the end of its use, its own earlier limit and the §15 deadline.
>
> W-41 cites §§3.1, 13.2 and 15. C-3.2-9 covers data and derived keys only for an attempt's named inputs, with the Amendment 4 S-7 and ENC-1 cases. Add T180 to the Cases cells of C-3.2-10, C-9.6-1a, C-9.6-5a, C-15-4, C-15-11 and C-15-13. Mark the changed duties specified until exercised, retaining earlier proof only for unchanged duties. C-15-13 covers the named test-only metadata and excludes fixture keys and protected fixture bytes. C-15-13a keeps the production exclusion and its S-7 witness.

**F-A15-29 · must · Put deadlines and effects into the witnesses.** F-A15-15 is right in §15, R-14 and §9.6 A, but K7 lost the explicit expiry before the send. F-A15-19 to -21 reached the hooks and K1–K11. Splitting instructions into columns is fine. Several oracles can pass without the required transition. Add or replace the following in T180.

> **K1–K2.** Show the reachable held waits in an actual read, save, redaction and worker step with covered material open. In K2 hold past expiry once after the last check but before actual start, and once after actual start. Observe one late start and one late finish in separate runs. Attempt the next use and handoff and prove refusal before either takes effect. Observe retained unused material separately from use.
>
> **K4–K5.** Show the stored-result refusal with its own key live and again after that key is purged. At the pre-start hold show that the final check has passed and the local act has yet to start. Observe actual starts as well as outputs, in a worker, a child and a daemon thread. For each fence alone and both together, witness the deadline refusal while held and authorized confirmation after proved clearance. After proved rollback require a fresh-snapshot success. After a lost reply keep the cut until the exact commit is proved.
>
> **K7–K8.** In K7 advance past expiry after the positive answer is fixed and proved in time. Deny fresh unwrap and require exactly those bytes under current rights, session and cleared fences. Run each negative at the corresponding boundary. In K8 advance past expiry separately at both post-submission gates. Check effects, bindings and decisions independently. A proved commit stands once. Only proved rollback and absence permit a new effect after uncertainty. Retry during uncertainty and after proof, including the restored result, receipt and unknown branches.
>
> **K11.** Pass the original deadline during each suspension or stop with an opened fixture still held. Show elapsed time and refusal of the next actual use, with the matching in-time control.

**F-A15-30 · must · Match the cache and archive tests to the rule.** The F-A15-16 moves, joined clock sentence and role exclusions are sound. Make K9's unreadable-clock expectation explicit in “What is covered.” In ENC-1(e), ENC-1(i) and C-9.6-5a, the surviving fresh-unwrap wording can require an unwrap for a live hit, and the late-use oracle can reject the single permitted late act. Replace the affected deadline and refresh wording.

> The archive content key and recovery private key, used solely for their own archive operation, may be used after expiry or when the clock is unreadable. Neither exception permits a covered use of ordinary content.
>
> A live cache hit uses its inherited deadline. At expiry refuse a newly checked use, discard late output before the next use or handoff and evict at the first safe opportunity. Rebuild only from independently reopened, authorized inputs under §15. Separate the live-hit control, successful rebuild and denied fresh-unwrap cases. Keep the cache size, barrier-drop, inventory and shutdown checks.

**F-A15-31 · must · Show the real choice and its price.** F-A15-22 reached For you. The deleted whole-pass timings belong in Limits and the revised two-second sentence is clearer. “Work that runs out of time is thrown away” still reads as applying to saved work. The page presents the unresolved order rule as a promise. Put F-A15-24's question there, retain the long-note, upkeep and yes/no consequences, and replace the time and confirmation caveats with the following.

> Unfinished work can be thrown away and tried again. Searches can return less, and saves or removals can take longer or need another try. A pause can let one step that passed its time check start or finish late. A save already sent to storage may finish, and a change that was saved still counts even if no reply arrives. Ask again with the same request to learn what can be proved. It may still be pending, or the outcome may still be unknown after recovery. A finished answer can go out later only if the service still permits delivery. A send already allowed to go ahead can finish under the existing rules. A removal can stay unconfirmed indefinitely if the service cannot prove clearance. Once the removal takes effect, the restriction stays in force. A stuck program may keep old text indefinitely, and the computer can copy it to disk. This deadline cannot retrieve copies already sent to someone else.
>
> My recommendation is to leave this draft unsigned until the choice about stopped helpers is settled and the written rules and checks match it.

## Limits

**F-A15-32 · limit · Long work.** The open progress challenge is a qualification limit while R6 and §9.3 stay in force. P2's 71 and 232 seconds are whole passes under an earlier rule. They give no time from first covered use to publication. Put in Limits “Smaller complete segments can be published and reopened under current authority. If one span still cannot finish in time, search must evaluate it in the delta or report the gap. No expiry permits a partial checkpoint. A durable fragment design needs a D3 decision. The bound-workload target still applies.”

**F-A15-33 · limit · Shorten without losing the decision trail.** In Admission delete “Keep queued removals ahead of saves under §16 and keep the admitted removal's changed-preview rule.” §16, Amendment 12 Text 7 and §12.6 already supply those rules. In the read-through delete the separate Amendment 4 bullet, repeated by Admission and the §13.2 cross-reference. Fold the deviation and change-map tables into one, keeping the reason only where a change affects behavior. The earlier coverage rule for missing inputs stays by pointer. The earlier authority and precondition check remains in §6.2, with F-A15-26 preserving the budget distinction. Keep the fixed-byte rule and source bindings in the operative text.

## What I examined and what I did not

- The material findings from the document comparison, hash and anchor checks, and selected code reads are above. No agents were launched. The draft inherits Review 2's wording, which limits independence on those passages.
- Null envelope. I reviewed the fixed drafts, applicable owner bindings and joined clauses, selected lease, opening, barrier and send code, and reported realized local results in P2, its Sol review and P17. I produced this text review. I ran no product tests or mutants and prepared no product gate evidence. I did not examine an exhaustive caller inventory, live races, real suspension, production or replica qualification, full restore or upgrade, or Gate B code.
- Variants. Two documentary revisions were compared. The brief fixed Draft 3 as the sole ratification candidate and Draft 2 as its baseline. Both descend from Draft 1, with Draft 3 incorporating Review 2. Amendment 14 draft 4 was only a compatibility input. No repair variant was built, run or selected from results.
- D1/D2. I searched D1 1.22, its owner record, D-209, the F-46.3 reading, semantic history and annex R6/R11 for coverage, target and publication tensions. SC-16C8C-01 and D-209 permit authorized waiting-span totals by scope and kind and retain disclosure of gaps. F-53 preserves the exact confirmed target. Full D2 1.18 and its separate D-206/D-208 package records were absent from this copy. Other branches and external records were outside scope. No finding depends on changing a D2 method.

**Subject SHA-256** for `UPMS_D4_0_85_Amendment_15_Draft_3_2026-12-25.md`

`ab224609db0913574a1bd84cc542d57ab53dd4e82033b0aa69c735bbd8b27da7`
