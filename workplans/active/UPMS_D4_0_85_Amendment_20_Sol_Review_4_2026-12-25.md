# Amendment 20 draft 4 · Sol review · 25 December 2026

**Vote 1 (work status, comparison refusal and Chinese hint) — NO-PASS for owner ratification.** W-53 can demand an exact silence across an observation gap.

**Vote 2 (repair list and unfinished reads) — NO-PASS for owner ratification.** The rules and W-79 are ready as text. The Limits section overstates the repair work still owed in the supplied copy.

## SERIOUS CHALLENGE

**SC-A20-01 · D4 §20 and W-53/W-54.** The challenge remains open against the accepted rules. Draft 4's §20 answers it with observable ages, bounds and report coverage. W-53 needs F-A20-25 so its restart check enforces that answer. No new Serious Challenge.

## Must

**F-A20-25 · Vote 1 · W-53, Restart.** At restart the service can retain the time of the request at 0 s but lack a complete record of requests between then and 50 s. The fixture really sends no further request. At 100 s the service still owes unknown and at 200 s it owes at least 150 s if its only continuous observation starts at 50 s. W-53 calls for exact ages because the time of “that request” is established. §20 requires knowing it was the last request, with no gap after it.

> In W-53, Restart, replace “Require the exact age of that request if its time is established.” with “Require the exact age if the service has established the request time and has gap-free evidence of no later request up to the read.”

**F-A20-26 · Vote 2 · Limits, “Not built”.** The new sentence says the kit repair and recheck paths need a code change to preserve each other's removals. The supplied `src/upms/restore_command.py:387,413` and `src/upms/daemon.py:416–422` already remove only the entry each path verifies. The kit path no longer writes back a copy of the list as in Review 3. The owner should see the witness as pending and the specific lost-removal fix as present in source.

> In Limits, replace the sentence beginning “The kit repair and recheck paths” with “The merged kit repair and recheck paths now remove entries individually. W-79 still needs to show that overlapping kit repair and recheck preserve both completed removals.”

## Limits

**F-A20-27 · Vote 2 · online replica.** `src/upms/daemon.py:444` can replace the whole list during a replica refresh. The per-entry source check covers the kit and recheck pair. It gives no witness for concurrent replica refresh or for status waiting on mirror I/O. The §8.2 requirement to preserve completed removals applies to refresh as well. The owner page already states the separate mirror wait.

**Carried limits (F-A20-23 and -24).** The repeat-offer gap remains at D4 §12.1 and `src/upms/README.md` I-199. Draft 4 identifies it in “Not part of these votes” and Limits. The stable-clock condition is explicit in §20. The missing `restore_incomplete` row remains with Amendment 17. No wishes.

## Confirmation of Review 3

All six requested repairs are word for word at the specified places. The W-79 authority check remains. Both fits are right. “If preparation must be repeated” ties the refusal to repeated comparison invalidation. A source timeout gets the ordinary offer. “Needed work that pauses” matches the new end of outstanding work.

| Finding | Checked |
| --- | --- |
| F-A20-17 | §20 and W-53 Basic age paused work while it is needed, stop aging a cancelled job, and start a new silence after idle when no worker has asked. |
| F-A20-18 | W-53 allows the greatest supported restart bound and retains the 60 s threshold. F-A20-25 corrects the exact-age condition. |
| F-A20-19 and -20 | §18, §12.1 item 1, the owner page and W-80 agree on ordinary timeout fallback and finite refusal for changes to usable comparisons. W-80 permits serialization and retains the readable and hidden controls and ordinary refusal accounting. |
| F-A20-21 | §8.2 protects the cached list from waiting on repair or recheck I/O. W-79 checks a stalled recheck and concurrent removals. The Limits sentence was taken verbatim and now needs F-A20-26. |
| F-A20-22 | §21, C-21-3b and W-79 count only abandoned, unfinished deferred-language reads. Completed cancellation ends a read. Both fields disappear when the last one ends. |

The five base hashes and Draft 3 and Review 3 lineage hashes match. The votes have separate edits. Applying the adjacent §20 edit from pending Amendment 16 draft 11 in either order gives the same sentence.

## What I examined and what was outside reach

- This is textual gate evidence under SSDP 7.2.1, with authority through D-225. I compared the drafts and Review 3, read the affected accepted clauses and evidence rows, and inspected the related offer, repair and status source. All material findings from these checks are above. I used no agents. Review 3 supplied wording for this draft, so the confirmation shares the prior review's assumptions.
- I ran no product tests and produced or reviewed no new realized product results. I did not reopen unchanged clauses, inspect raw earlier runs, test clock changes, or qualify live mirrors, restore, load, retrieval quality or code. The report is evidence for the two text votes.
- I compared two text variants, Claude's draft 3 → Sol Review 3 → Claude's draft 4. Draft 4 was the fixed subject. I checked exact uptake, agreement with the affected rules and whether the witnesses could pass for a conforming service. I checked the two orders of the adjacent Amendment 16 splice in memory. I selected no product or test variant and changed no subject after the checks.
- For upstream tensions I checked the ratified D1 1.22 hash, F-46/F-49, D-209, W22 r2, W26, semantic history and the local repeat-offer diagnostic. D-209's waiting-span ruling concerns search coverage. The repeat-offer gap remains open. The unchanged W-56 references D2's prune check. D2 1.18 and D-208, the P42/P43 originals, external records and private deliberations were outside reach. Neither verdict requires a new D1 or D2 judgment.

Subject SHA-256 (`UPMS_D4_0_85_Amendment_20_Draft_4_2026-12-25.md`)
`c52d3afd65a0b09151eb177188dfc109720ead477d7070cf549ea20ec1964fb9`
