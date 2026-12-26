# Amendment 16 draft 10 · Sol review 10 · 25 December 2026

1. **Question 1 — Yes.** F-A16-50 arrived in T17 and C-10.8-2, with `partial` in the inventory row. F-A16-51 arrived above the Appendix B inventory. F-A16-52 arrived in V-5, PG-1 and Q3-9(a). The evidence file table names all these places. The rest of the delta is review history, the change map, the read-through and lineage.
2. **Question 2 — One blocking fixture conflict.** V-5 now requires an ordinary first page at the surviving 200-token cap. That cap is too small for the established offer page described below. The other paging cases agree with the split between a served page and bounded recovery. PG-1 and the amended coverage count have the limits below.

**NO-PASS for owner ratification.** SSDP 7.2.1. Same authority as review 9, through D-225, with D-223 question 5 and Texts A to D in one vote.

## SERIOUS CHALLENGE

No new upstream Serious Challenge. F-A16-53 belongs to D4 evidence. F-B28-01 and -02 still need implementation evidence.

## Must

**F-A16-53 · Give V-5 a cap that can serve a continuing offer.** V-5 retains keys of more than 50 reference tokens and retries at 200 after R is removed. At least five rows remain, so a one-row first page needs a continuation. `offer_result` puts the full key in JSON and in the text rendering, and the JSON also carries the continuation, offer and row identities, and counts. D4 §10.10 charges both forms together, and the amendment adds the status sentence in each form. D4 readings R-32 and R-40 put an existing continuation at about 170 tokens. Even one copy of a 50-token key would use more than the room left at that size, before the other fields or the notice. Shortening the fixture keys within V-5's stated range does not resolve this for the established page format. The current V-5 test expressly accepts `budget_limited` at 200 and walks the offer at 850 after recovery. Draft 10 expressly requires the ordinary page at 200. A server that correctly returns recovery can fail the revised fixture for that reason alone. I did not retokenize a live offer or establish an exact minimum.

Replace V-5's stimulus and expected result from “the offer also lists” through “paginated with an exact count” with:

> The offer also lists at least five other open records. After R is excluded, choose one fixed `max_content` within the recall limit. Use the pinned tokenizer on the exact JSON and text rendering to establish that each remaining row can fit alone at that cap in its place in the walk, with the required notice, counts and any continuation. Leave room for variation in continuation size. The full remaining offer must exceed the cap. Give the task enough allowance for the full walk. Retry at that cap and follow the ordinary continuations at the same cap. Require R to be absent, the exact remaining counts to agree with the eligible rows, and each eligible row to be served once.

## Limits

**F-A16-54 · PG-1 pins the first page but expects the whole walk.** The first item can fit while a later excerpt exceeds the same cap. A fixture with bounded excerpts throughout can exercise the intended ordering and paging. In PG-1 use:

> Then use a content bound that cuts the first page and admits each permitted item alone at its place in the walk, with its required page material in both forms and any applicable notice. Give the task enough allowance for the walk and page through with continuations at that bound.

**F-A16-55 · Use the Appendix B status names for the amended count.** The new count instruction refers to the amended statuses. C-10.10-7, C-13.2-11, C-18-30, C-11.1-9 and C-11.3-1 and -2 put a description of earlier coverage and awaited checks in the Status cell. Each describes `partial` under Appendix B's definition. A reader can infer the category, but §7 selects rows by the named status. In each of those rows use `partial` in Status and prefix the Note with:

> The earlier rule is covered. The added obligations await the new or revised cases listed in this row.

## What I examined and what I did not

- **Surviving paging text.** Evidence T14 and core T14 check eligibility on reuse. RETRY-1 and C-6.2-6 use current bounds. OVL-1, X21 and C-11.1-11 and -12 specify ordinary served pages. C-10.3-9 keeps totals independent of paging, and C-10.3-11 describes ordering and continuation of the two groups. C-12.1-3 and C-12.6-6 and -10 apply to delivery and completion of offers and previews. The rest of Q3-9 checks recovery, controlled envelope-only cases or completion after recovery. Core T169 checks the cut and counts and has no unconditional ordinary-continuation assertion. The specific D4 §10.10 recovery rule governs the general paging sentences, including §10.8.
- **Material findings.** F-A16-53 through -55 contain the findings, including those from local file and source inspection. All six touched old-text anchors occur once. All 32 available file-table and lineage digests matched. Ten earlier lineage files were absent. I launched no agents. The draft reuses Sol wording, which limits independence on those passages.
- **Null envelope.** This review is evidence for the text vote. I checked the two drafts, the supplied diff, review 9, the affected cases and inventory rows, the named core tests and the adjoining delivery rules. I inspected the V-5 test and offer rendering source. I counted the 799 base inventory rows from the pinned text. I ran no product tests, reviewed no raw runs and prepared no implementation gate evidence. Live records, timing, deployment, unrelated clauses and joint use with other proposed amendments were outside this review.
- **Variants.** Two text versions compared. Draft 9 is the baseline, review 9 supplies the three repairs, and Claude's draft 10 is the sole ratification candidate. I judged faithful placement, consistency and testability. The wording above is proposed repair text. I selected no product, model or experiment variant and made no changes to the candidate.
- **D1 and D2 tensions.** The verdict rests on D4 evidence. For the limits on paging and disclosure I checked D1 1.22 F-46, D2 1.18 §§2 and 6, and both W22 registers for hidden counts, waiting spans, pre-pagination totals and the study rule. W22 attributes F-A4-14 and its successor F-A4-21 to Sol and records D-214's disposition. It records the waiting-spans reading under D-209, Astra's SC-D205-R3-01 as answered by D-207 and D-208, and Astra's F-D207-R3-01 as open wording debt. W22 revision 2 also records P14's D1 F-46.2 preview challenge as answered in code by P24. None changes the fixture judgment. The original D-206 and D-208 records, issue history and other branches were unavailable in this copy. Private records were outside scope.

Subject `UPMS_D4_0_85_Amendment_16_Draft_10_2026-12-25.md` · SHA-256 `a4868e1a570cf4f3413f02f45fdc1bf36da5e19121042aa164fb3548983d871e`.
