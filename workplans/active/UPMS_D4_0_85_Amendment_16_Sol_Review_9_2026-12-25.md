# Amendment 16 draft 9 · Sol review 9 · 25 December 2026

1. **Question 1 — Yes.** F-A16-48 arrived word for word in T17 and the last three cells of C-10.10-10. F-A16-49 arrived in the evidence file's Where cell with T17, CM-6 and C-10.10-10. The other changes are to the heading, review history, read-through, change map and lineage.
2. **Question 2 — Two conflicts remain.** Appendix B still promises a continuation for context overflow in C-10.8-2, including a case in which revised T17 requires recovery with no cursor advance. Its aggregate coverage count also still treats C-10.10-10 as covered. F-A16-50 and -51 give the repairs.

**NO-PASS for owner ratification.** SSDP 7.2.1. Same authority as review 8, through D-225, with D-223 question 5 and Texts A to D as one vote.

## SERIOUS CHALLENGE

No new upstream Serious Challenge. F-A16-50 belongs to D4 evidence. The inherited hidden-change defects F-B28-01 and -02 still need implementation evidence.

## Must

**F-A16-50 · Qualify the context overflow obligation in C-10.8-2.** The row says “`get_context` overflow listed as omitted with continuation” and marks it covered by T17. T17 explicitly runs `get_context` with `max_content` smaller than any item. Take an agent context with a readable pending item, a requested cap that holds both forms of the notice and required page material but no item, and enough task room for recovery after the charge. The new §§10.10 and 11.1 and revised T17 require a notice-and-recovery page with the cursor unadvanced. The ordinary item continuation required by the inventory row is absent. Appendix B uses its clause statements to drive the gate's mutation checks. The explicit override in §10.10 resolves the product rule, including the surviving general sentence in §10.8. The evidence inventory needs to state the same condition.

- Replace the Clause cell of C-10.8-2 with “On a `get_context` page that serves items, list overflow as omitted and give its applicable continuation. If no permitted item fits on a page that would carry an item, apply the recovery of D4 §§10.10 and 11.1 and leave the cursor unadvanced.”
- Add to T17 after the no-item recovery check “For `get_context`, also force a cut page that serves items and check that overflow is listed as omitted and that its applicable continuation is given;”. Keep T17 in the Cases cell of C-10.8-2, set Status to `partial` and set Note to “The ordinary overflow assertion and the revised T17 recovery check are awaited.” Add C-10.8-2 to the evidence file's Where cell.

**F-A16-51 · Date the Appendix B coverage totals.** The line immediately above the inventory claims that the printed counts are computed from the rows below. Draft 9 moves C-10.10-10 from `covered` to `partial`, with no offsetting row change in the delta. That is one fewer covered row and one more partial row than draft 8. The old line would misstate the amended coverage that the owner is voting on.

- In Appendix B replace the line beginning “Counts, computed from the rows below” with “The evidence 1.89 base inventory had 737 covered, 3 later-slice, 21 not-testable, 3 owner-blocked, 3 partial and 32 structural rows, 799 in all. For the amended inventory, use the coverage status of each row as amended.” Add the Appendix B coverage counts to the evidence file's Where cell.

## Limit

**F-A16-52 · Pin the ordinary-fit fixtures where the intended branch matters.** V-5's lower bound on key size makes the offer overflow but does not ensure that its first remaining row fits at 200 after the notice. PG-1's content-cut run expects at least one served item. Q3-9(a) expects a bare envelope for the initial preview. Ordinary event targets with no readable coordination content make that fixture sound. These choices can be made within the stated fixtures.

- In V-5 add “Size the remaining rows so the first row and its required notice and page material fit in both forms at `max_content: 200`, with ample task allowance, and the full remaining offer does not fit.”
- In PG-1 replace “then a content bound that cuts the first page” with “then a content bound that admits at least the first permitted item and its required page material in both forms, including any applicable notice, but cuts the first page”.
- In the Q3-9(a) trajectory add “Choose targets and effects whose preview carries no readable coordination content.”

## What I examined and what I did not

- **Paging check.** T14 and core T14 check reuse and disclosure. RETRY-1 and C-6.2-6 as amended use current eligibility and bounds. OVL-1, X21, C-11.1-11 and -12 check ordinary overflow. C-10.3-9 and -11 preserve ordering and counts on served pages. C-12.1-3 and C-12.6-6 and -10 describe offer or preview paging and completion under the delivery bounds. Q3-9(l) already constrains the notice fit. In Q3-9(m) the search fixture excludes the notice, and the other operations have `max_content: 0`, which leaves no room for a notice charged to content. Q3-9(g) and (n) to (p) check the recovery or its reason. Core T169 requires cut and count reporting and has no unconditional continuation assertion.
- **Material findings.** F-A16-50 through -52 are the material findings. Local comparison and hash checks confirmed the two edits and 30 available file pins, with no mismatch. Ten earlier lineage files were absent. The two new replacement anchors each occur once. No agents were launched. Draft 9 uses prior Sol wording, which limits independence on those passages.
- **Null envelope.** This report is evidence for the text vote. I compared the two drafts, the supplied diff and review 8, and read the affected evidence, D4 and core clauses with their applicable amendments. I consulted the earlier records on hidden-change defects. I produced and ran no product result and reviewed no raw runs. I prepared no implementation gate evidence. Unrelated clauses, code, live records, performance, deployment and joint use with other proposed amendments were outside this review.
- **Variants.** Two text versions compared. Draft 8 was the baseline, review 8 specified the changes, and Claude's draft 9 was the sole ratification candidate. I judged it on faithful repair, agreement with the surviving text and testability. The proposed wording is repair text. I selected no implementation or experiment variant.
- **D1 and D2 tensions.** The new judgment rests on D4 evidence. For the inherited issue I checked D1 1.22 F-46 and D2 1.18 on reference units and pre-pagination totals. I searched the local W22 registers, the R3 critique, semantic history and owner records for hidden counts, waiting spans and the D2 study rule. SC-R2-01 is recorded closed in the design, F-A4-14 and -21 are settled by D-214, and the waiting-span reading by D-209. P32R records the two implementation defects above. W22 records SC-D205-R3-01 as answered and F-D207-R3-01 as open. Neither bears on the new finding. The original D-206 and D-208 records, other branch history, issue history and private records were unavailable in this copy.

Subject `UPMS_D4_0_85_Amendment_16_Draft_9_2026-12-25.md` · SHA-256 `73622974263bbbc5e042b7db448981c85a3168ecd6d14f9e88335624a98a162a`.
