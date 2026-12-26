# Amendment 22 draft 11 · Sol review 11 · 26 December 2026

1. **Review 10 repairs · partly closed.** F-A22-65's earlier-answer proof, F-A22-59's adoption rule and F-A22-62's work-folder tests are repaired. F-A22-61 now names the key, the unknown folders and the veto. The page still suggests that the program checks every copy it can check.
2. **Agreement with ratified text · needs repair.** The two amendments' copy and adoption rules fit in either order. The new command can count a yes given before the deletion was ready, although reuse requires proof that the owner gave the yes when it was ready.
3. **Owner page · needs repair.** The price, scope and possible partial result are clear. Say who bears responsibility for a copy the program could check but has yet to check.

**NO-PASS for owner ratification.** Governing protocol SSDP 7.2.1. This verdict binds Amendment 22 draft 11 alone.

## SERIOUS CHALLENGE

**F-A22-66 · must · D4 §12.6 and W-91. Check readiness when the owner answers.** The explicit gates are before append and at canonical commit. Neither establishes the state when the owner gave the yes. The single-deletion form can take a yes while a listed copy still holds the deletion at `purged_live`. If the copy leaves before pre-append validation, both checks pass and the answer finishes the deletion. The same gap exists if an item shown by `--waiting` gains a hold before the yes and loses it before append. The rule then accepts a fresh answer under conditions that F-A22-65 would reject for reuse. W-91(b) leaves the hold in place through refusal, so it cannot tell those implementations apart.

> In Text 2's new completion bullet, replace “Bind a yes only to the shown deletions and their shown claims.” with “When the service receives the owner's yes, check that each shown deletion is still at `managed_complete`, meets all the conditions of that state and still needs the answer. Refuse the yes for any deletion that fails this check and append no entry for it. With `--waiting`, report that deletion as skipped and continue. For each accepted yes, bind the deletion, its shown claim and coverage, and evidence of its state at confirmation.” Keep the before-append and canonical-commit checks.

> In the reuse sentence, replace its final clause with “and only if the deletion passes the checks required at canonical commit when the answer is used.” The earlier durable record supplies the evidence about its confirmation.

> In W-91(b), after the successful confirmation, add “On a separate run, show the question while the deletion is ready. Add a listed hold before the service receives the yes. Keep the hold through receipt of the yes and clear it before pre-append validation. Require refusal, no operation entry and a fresh confirmation.”

## Musts

**F-A22-61 · must · owner page. Say what the program checks.** “For copies it cannot check, it relies on you” implies that it checks the rest. The new rule refuses on evidence the program has. It requires no fresh search of reachable work folders. W-91(f) itself lets the owner answer while the program knows the folder and has yet to find the fragment. The owner needs to know the yes covers that folder too.

> Under “One answer can cover several deletions,” replace “For copies it cannot check, it relies on you.” with “Your answer also covers copies the program has not checked, including copies it cannot reach.”

## Limits

- **F-A22-63 · limit.** Core §12.7 and D4 §§12.6, 14.5 and 15 still leave the return of material after a valid exit, reopening after recorded completion and reconciliation for a lost used target open. F97 can show a hold over a recorded `complete`. D4 §15 and C-15-17 already use “complete” where Q4-2 observes `managed_complete` and key retirement. This vote changes the last answer and leaves those key rules in place.
- **F-A22-64 · limit.** The archive pin can still delay live purge. See R11, T168 and D-217. F-B33-01, F-B11-05 and D-172 remain outside this vote. No wishes.

## What I examined and what I did not

I prepared static evidence for the owner's vote. The material findings from the review and tools are above. I matched the subject, three base hashes, 22 table anchors, Draft 10 and Review 10. I used hash-matching core and annex texts from the local project repository and checked the affected ratified overlays through D-231, D-163 refinement 2, R11, the live and replay rules, and the neighboring evidence. Amendment 19's retention edits to T177 and BK-5 survive. In both adoption orders, Amendment 24 can leave a recorded completion with a visible hold, and the outside question still covers work outside the accounting. Selected F97 source shows the unasked completion path, acceptance at `purged_live` and the separate recorded and reported states.

I compared two revisions of the subject, Claude's Drafts 10 and 11, linked by Review 10. I traced five text cases for the split: the ratified base, each amendment alone and both adoption orders with Amendment 24 draft 5 (`024586913fb1489c2d9703d7c3cad08ab80a468c05d46020b9482b0468ab63cb`). I judged them by safe completion, truthful owner wording and tests that can tell a wrong result from a right one. No agents took part. I changed no variant and produced, ran or reviewed no realized product results. I did not run product tests or inspect live storage, provider behavior, actual crashes, upgrades, key retirement or purge capacity. Amendment 24's own verdict belongs to its separate review. Reuse of earlier Sol wording limits independence on those passages.

No verdict finding depends on a D1 or D2 judgment. For the live-purge limit I checked local D1 1.22, the reference to D2 1.18 §13, the D-207 reviews, semantic history, T168, and Amendment 19 review 4. Sol's F-A19-44 concerns an archive lock under the T168 workload in a superseded draft. D-217 leaves the full-size case to increment 20. I found no new D1 or D2 tension from the last question. Remote issues and unpublished records were outside the search.

**Subject SHA-256** `11d6aef9b3d660ef5fcba53b79037602e0d3e96004dc63e7e5ab1ffc861a6a00`
