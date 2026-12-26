# Amendment 16 draft 8 · Sol review 8 · 25 December 2026

1. **All four repairs arrived.** F-A16-44 is in the opening and warnings bullet, F-A16-45 in the closing-or-replacing bullet, F-A16-46 in T169 and CM-6, and F-A16-47 in D4 §10.10 and C-10.10-10. Both deviations are harmless. The write bullet still confines the exception to the sole owner's authorized sessions in the single-owner version. T169's sentence join leaves the separate check of the whole task in force.
2. **One evidence check conflicts with the new wording.** T17 still calls for pagination in a case where revised C-10.10-10 calls for bounded recovery with the cursor unadvanced. The specific recovery rule in §10.10 governs the general paging language in D4. F-A16-48 gives the evidence repair.

**NO-PASS for owner ratification.** SSDP 7.2.1. Same authority as review 7, through D-225, including D-223 question 5 and the joined Texts A to D.

## SERIOUS CHALLENGE

No new upstream Serious Challenge. F-A16-48 belongs to D4 evidence. The existing hidden-change defects F-B28-01 and -02 still need implementation evidence.

## Must

**F-A16-48 · Make T17 agree with the no-item recovery it is cited for.** T17 explicitly covers a key offer with `max_content` smaller than any item. It still says that an offer or preview that does not fit is paginated with an exact count, and that a cut result gives a continuation. Take an offer whose requested cap admits the status notice and required page material but no item. Give the task enough room for the recovery after the notice page is charged. Under §§10.10 and 11.1 the reply carries the notice and bounded recovery by `offer_ref`, with no row released and no cursor advance. A pagination assertion can reject this lawful result. Even if “cut result” is read as only the `cut` status, the separate offer assertion still applies. The amended C-10.10-10 also keeps `T17 | covered` as its only coverage entry, although T17 as written asserts neither the no-item recovery nor the unchanged cursor.

- In T17 replace from “an offer or preview that does not fit” through “with a continuation;” with “an offer or preview that exceeds the bound is paginated with an exact count when at least one item fits on the page. No confirmation token or key choice is accepted before its last page is released. A cut page that serves items reports `returned` against the total and gives its applicable continuation. When no permitted item fits on a page that would carry an item, check the applicable recovery under D4 §§10.10 and 11.1 and verify that no item is released and the cursor does not advance;”.
- Keep the new C-10.10-10 clause and replace its last three cells with `T17, Q3-9, W-77 | partial | D4 0.10 covered ordinary pagination. The revised T17 recovery check and W-77 are awaited.`

## Limit

**F-A16-49 · List both new evidence locations in the file table.** The table omits CM-6 and C-10.10-10. Both replacements are present, uniquely anchored and visible in Small places. In the evidence file's Where cell, replace `CM-1, Q3-2` with `CM-1, CM-6, Q3-2` and `C-10.10-7, C-10.10-15` with `C-10.10-7, C-10.10-10, C-10.10-15`. Add `T17` to that cell when applying F-A16-48.

## What I examined and what I did not

- **Material findings.** F-A16-48 and -49 are all findings from the review and tool checks. The four touched replacement anchors each occur once. All 29 available file-table and lineage digests matched. Ten earlier lineage files were absent. I launched no agents. Reuse of Sol wording limits independence on those passages.
- **Null envelope.** This report is evidence for the owner's text vote. I checked the draft 7-to-8 changes, named parent clauses, the linked evidence checks and the recorded scope of F-B28-01 and -02. I did not reopen unrelated clauses, review raw runs, run product tests, or prepare implementation gate evidence. Live records, performance, deployment and combined use with other proposed amendments remain outside this review.
- **Variants.** Two text versions compared. Draft 7 was the baseline, followed by Sol review 7 and Claude's draft 8. Only draft 8 was judged, on accuracy for the owner, consistency with surviving rules and testability. The wording above is proposed repair text. I selected no implementation or experiment variant.
- **D1 and D2 tensions.** I matched D1 1.22 to its owner pin and D2 1.18 to the D-208 digest in W22. I searched local workplans and semantic history for F-46.2/.3, hidden counts and the earlier availability wording, waiting spans, and D2 structure costs and reference units. The R3 Codex critique records SC-R2-01 as closed in the design. W22 records Sol's F-A4-14/21 as settled by D-214 and Claude's and Sol's waiting-span findings as settled by D-209. Sol's P32R records the two implementation defects above. D-220 leaves Claude's separate deletion-marker reading F-W26-01 with the D1 owner. Astra's closure ledger records the cost and unit questions SC-D219-01 and SC-D2110-01 as closed. W22 records Astra's D2 study-rule challenge SC-D205-R3-01 as answered and F-D207-R3-01 in D2 §10.8 as open. I found no new tension affecting this delta. The original D-206 and D-208 decisions, branch history, native issues and private records were unavailable.

Subject `UPMS_D4_0_85_Amendment_16_Draft_8_2026-12-25.md` · SHA-256 `a99aa4be774f36b3775c0944af650406d4bc3af4c3c04154dd1d50df6df17a13`.
