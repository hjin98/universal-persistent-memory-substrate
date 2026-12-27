# Outside review of D4 0.86 and evidence 1.90, Amendment 1 draft 2

27 December 2026 · SSDP 7.2.1 · Codex reviewing Claude’s draft · **Whole draft and owner page — NO-PASS.**

| Point | Verdict |
| --- | --- |
| 1. W-11, accounting | **PASS with named words** |
| 2. D4 §18, clearance | **PASS with named words** |
| 3. W-58, build under review | **PASS with named words** |
| 4. W-64, current warning | **PASS** |
| 5. W-56, vote 2 | **PASS** |
| 6. Restore gap wording | **NO-PASS** as submitted. Choice (a) is acceptable with the evidence and scope edits below. Choice (b) is a direction for drafting. |
| Owner page and the two retained items | **PASS with named words** |

The draft’s three parent hashes matched the copy and D-242’s reading of the core. Each of the seven Old strings and the core §12.4 insertion anchor occurs once in the named parent. I compared the five operative replacements with review 1 and checked their places and remaining controls. As the author of much of the reused wording, including the original point 6 proposal, I can review its adoption and challenge its effects. This is not independent falsification of my own words.

| File in this directory | SHA-256 |
| --- | --- |
| `UPMS_D4_0_86_Amendment_1_Draft_2_2026-12-27.md` | `0acb7b5e1b4e6dcec3cc4a381db48d1b861f3925f1b14b29bde9bc6f39b7874e` |
| `owner-page-2.md` | `9e2b5470c740bf2b68e058790e7f041aedef75396364037e380a29522e8bd228` |
| `UPMS_D4_0_86_Amendment_1_Sol_Review_1_2026-12-27.md` | `bf44cb5c71e15bcd2cb38fd520c3097974dba353d2f90cc41082d9dc1ea33687` |

## F-A1c-01 · SERIOUS CHALLENGE to D3 · Point 6 assigns two wordings to the same reply

The conflict is real. In a contained, acknowledged unproven restore, consider an authorized “as held then” read whose time lies after the archive. The same surface is governed by core §§12.4 and 12.7. D4 §14.4 step 4 gives it the general interval line, while the specific core clause requires the loss line with deletions, restrictive controls and objections. The D4 reading rule gives the core precedence. Section 12.7 is the stronger, specific rule, but the core needs to state how it qualifies §12.4. D-123 accepts the restore coverage surface. The loss wording is a warning about uncertainty and confers no authority for objection coverage under D1 §11. Annex R12 and T156 address containment and unavailable paths, without adding a gap-line oracle.

Replace point 6’s conflict paragraph with:

> **The conflict.** Core §12.4 gives the general interval sentence for affected coverage and ‘as held then’ reads. Core §12.7 requires the longer loss sentence on those same surfaces for the unproven interval. D4 §14.4 step 4 gives the longer sentence to the restore line and the general interval sentence to affected coverage and history. D4’s reading rule gives the core precedence. The owner can state how the specific §12.7 rule qualifies the general one or change the architecture to adopt the D4 division.

**Choice (a).** The core §12.4 insertion is exact and correctly located after the restore-record sentence. Keep it. The D4 replacement should name the actual loss sentence: “the unproven restore line above” can be read to include the intervening credential-replacement suffix. Replace the draft’s New text for the final sentence of §14.4 step 4 with:

> Every coverage line and every history read that the unproven interval could affect says "records committed after ⟨archive time⟩ may be missing, including deletions, restrictive controls and objections (restore ⟨id⟩)" (core §12.7). For any other gap that could affect either surface, use "records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing (restore ⟨id⟩)" (core §12.4, D-123).

The new BK-3 oracle can pass vacuously: an authorized request after restore can be outside the affected interval, and reading the status alone could satisfy a loose interpretation of coverage. T13 (slice part) has no named “proven-restore case with an ordinary gap”. The existing oracle names a gap without supplying endpoints or requiring an affected read on each surface. Add a trajectory as well as an oracle. Use these exact edits:

- **Evidence §4.13, BK-3 UNPROVEN, end of Trajectory:** “In each acknowledged unproven branch, once a scope may lawfully serve, make a coverage-producing read through that scope and a separate ‘as held then’ read in that scope. Choose the scope and time so that both replies could be affected by the interval after the archive. Make the two reads again after another lawful request, and include a separate read outside the interval as a control.”
- **BK-3, end of Oracle:** “Both affected surfaces show the exact §14.4 step 4 unproven-interval sentence on first and repeated reads, with the archive time, the three categories and the restore identity. The control outside the interval does not carry that interval’s line. Apply existing authorization and containment throughout.”
- **Evidence §4.5, T13 (slice part), end of Trajectory:** “In a separate proved recovery, use a selected cut preceding a known acknowledged capture within the permitted canonical loss window that the applied log cannot supply. Retain a permitted witness of the latest log position. Establish independently the ordinary gap’s endpoints and choose a scope and historical time that it can affect. After admission, make a coverage-producing read and a separate ‘as held then’ read that the gap could affect.”
- **T13, end of Oracle:** “The separate proved recovery shows the exact §14.4 step 4 ordinary-interval sentence on both affected surfaces, with both endpoints and the restore identity.”
- **Appendix B, replace C-14.4-17:** `| C-14.4-17 | Affected coverage and history use the §14.4 step 4 interval wording for ordinary gaps and its §12.7 loss wording for the unproven interval | T13, BK-3 | specified pending exercise | Earlier T13 coverage established interval disclosure under its prior oracle. Exercise both exact wordings and both surfaces under this oracle before claiming coverage. |`

Replace the price sentence with “This choice requires changes to coverage and history rendering and their evidence. Each affected reply carries the longer line while the interval applies. The size of the code change has not been established.” Review 1 inspected source that implemented the split. That reading is historical evidence of the code arrangement, with no implementation qualification for this draft.

**Choice (b).** The text calls this “keep what the program does”, loses “objections” from the cost sentence and implies a definitive surface inventory. Guidance to draft is the only decision this alternative can support today. Replace its full paragraph with:

> **Choice (b): keep the current D4 division of the wording.** The restore line uses the longer warning. Affected coverage and ‘as held then’ reads use the general interval sentence. Those replies would give up the core’s express warning that deletions, restrictive controls and objections may be missing. If you choose this direction, bring back exact core, D4 and evidence words for independent review and a later ratification. The present vote would choose a direction only.

## F-A1c-02 · Point 1, C1/W-11

The replacement from review 1 is complete. The operation, binding and result must remain uncommitted. D4 §13.1 still selects the accounting or exempt branch, and its accounting-failure response still applies. Specify “Apply **D4** §13.1” in the New sentence to make the cross-document reference explicit. Replace “Program and tests, by reading” here with:

> **Prior source inspection.** Review 1 traces the ordinary agent and attributable captured-turn refusal paths through daemon.py, delivery.py and release.py. test_p74.py checks selected durable counts and the log position with release rows subtracted. Before claiming W-11 coverage, prove that the required size-only entry exists and commits before send, and exercise the exempt and accounting-failure branches.

## F-A1c-03 · Point 2, C2/D4 §18

The replacement is exact. The two proof names preserve the no-lease holder and avoid assigning fixed send-only bytes to the holder test a second time. Draft 2’s source note drops the distinct recipients, restart paths and registration gap from review 1. Replace it with:

> **Prior source inspection.** Review 1 found waits for registered sends, workers and local readers, with the same deadline code for those waits. W-90 R4 and T02 R remain due for separate recipients, every applicable holder and restart path. Complete registration and clearance were not established by that inspection.

## F-A1c-04 · Point 3, C3/W-58

The replacement is exact and in **Search**. The D-224 S-and-4 baseline lacks D-231’s required in-data and text hint. The clock fault in **Read faults** was already separate. Replace the program paragraph with:

> **Prior source inspection.** Review 1 found the hint and its data and text paths in search.py. The test helper supplies a filtered population, so those assertions alone do not qualify the unchanged population. The injected lease failure shows propagation, with the actual clock boundary still to witness. These inspections do not establish that the full row ran or passed.

## F-A1c-05 · Points 4 and 5, W-64 and W-56

**PASS** for each. W-64 deletes the spent 8c-only branch under D-224 and D-228 while preserving owner, empty-page, direct-answer, bare-envelope and equal-work controls. W-56’s sentence matches review 1 and D-224 vote 2. It preserves the D2 §3.3 prune and coverage checks. No narrower replacement is needed.

## F-A1c-06 · Deferred items, scope and owner decision

K13 is correctly left as two contexts, T180 and W-90. Row 3 is correctly open. The original cut was unavailable. In that paragraph replace the last sentence with “Leave row 3 open pending its original cut and proof of whether authorization and post-restore admission can be established independently on that cut.” The textual requirements remain those of D4 §14.2.

Replace the draft’s binding instruction with “For points 1–5, ratify only the New words at their named places. In point 6, a vote for (a) adopts its core insertion, D4 replacement and evidence additions together. A vote for (b) commissions exact words and a later review and vote.” Replace the price and owner’s point 6 with:

> **Answers after a restore that cannot prove its log is complete.** The core says that affected coverage and history answers name deletions, restrictive controls and objections among the records that may be missing. The specification gives that warning in the restore line and uses a general gap line in those answers. (a) Adopt the core’s warning for both affected surfaces. This needs a code change and new checks. Recommended. (b) Keep the specification’s division. The gap lines in affected coverage and history would lose the three examples promised by the core. A vote for this direction asks for exact words to review before deciding whether to ratify them.

Replace the owner page’s closing paragraph with “Points 1–5 revise text and evidence instructions. Reading identified paths that address several checks, and the full cases remain to be verified. A yes ratifies the words for that point, except that 6(b) asks for a draft. Accepting code and closing evidence cases require separate decisions.”

## Review record

**Material findings:** F-A1c-01 through -04 and -06. No separate scientific-result finding. I produced, ran and reviewed no realized product or scientific results. The null envelope covers the written decision, the two gap branches, old-string and hash checks and prior source-reading claims. The product source and tests, the original F-SW26-03 record, the original row 3 fault cut, fixture execution and runtime evidence were outside this copy’s review envelope. I did not affirm the size of a future code change. A difference mattered if it could change authority, an affected reply or what a test proves. I compared two document drafts and two paper restore choices, with no executable, data, model or parameter variants run or selected. No delegation.

**Recorded D1/D2 tensions:** Searched local D1 1.22 F-44–46 and §11, the D-209 reading, D2 1.18 §3.3, D-208/D-206, W22/W26, the A13 reviews and review 1 by clause and predecessor, hidden/absence/prune, objections and restore-gap IDs. Sol’s F-B21-02 and Claude’s F-P34R-1 record distinct losses under D1 F-46. A13 review 5 records the text repair under D-224 and leaves implementation evidence bounded. Sol’s F-A4-14 and successor F-A4-21 concern hidden coverage under F-46.2, with text disposition D-214. D-209 resolves SC-16C8C-01/F-080-01 for waiting spans. Sol’s F-B28-01/-02 have the D-228 text disposition and separate code and witness obligations. Claude’s F-W26-03 distinguishes a loss warning from the D1 §11 objection-coverage surface. W26 records Codex’s predecessor SC-G0-01 against D1 1.20 §11 as answered by D-123 for three named surfaces, and Claude’s F-W26-01 as unreviewed there. Astra’s D2 §10.8 F-D207-R3-01 remains open and low under D-208; the SC-D205-R3-01 suspension was answered by D-207/D-208 with study conditions retained. No distinct recorded tension against D2 §3.3 or the two revised search-build instructions was found. Hosted issues, discussions and other checkouts were outside reach. No point changes D1 or D2.
