# Outside review of D4 0.86 and evidence 1.90, Amendment 1, draft 1

27 December 2026 · SSDP 7.2.1 · Codex, independent of Claude’s draft · **Whole draft and owner page — NO-PASS.**

Reviewed at these SHA-256 values. D-242 binds both specifications. Its §2 preserves the core and annex overlays listed in change map §7.

| File in this directory | SHA-256 |
| --- | --- |
| `UPMS_D4_0_86_Amendment_1_Draft_1_2026-12-27.md` | `a8ac23f1374a3f7dd457d0b36922c2a6599d092f110bfb5f8d356fc4c5099640` |
| `owner-page.md` | `ecf1749adfcfe433246bfcd1751bdd64e0cc591e8e8d692a65e2d253152c9749` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |

All four quoted Old strings are byte-exact and occur once each across D4, evidence, core, core Amendment 1 and the annex, at evidence lines 472, 512 and 518 and D4 line 1180. The related formulations found by searching those texts and reading the applicable overlays are below. The twelve source and test hashes in the draft matched this copy.

### F-A1b-01 · Restore loss wording (F-SW26-03) — NO-PASS for a text-only settlement · SERIOUS CHALLENGE to D3

Core §12.4 says affected coverage and “as held then” reads say “records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing (restore ⟨id⟩)”. Core §12.7 says for the unproven interval that **those same surfaces** say “records committed after ⟨archive time⟩ may be missing, including deletions, restrictive controls and objections (restore ⟨id⟩)”. D4 §14.4 step 4 gives the latter to the restore line and the former to every affected coverage and history line. The general-gap rule and the specific unproven rule collide on a history read of an affected time after the archive. Annex T156 refers to core §12.7 for containment and adds no wording rule. The local W26 checklist’s F-W26-03 establishes that naming objections in a loss warning is distinct from serving objection coverage. The exact F-SW26-03 record was absent from the copy.

Keep this out of the current D4/evidence amendment and give the D3 owner a separate decision. The stronger reading gives specific §12.7 priority. The owner can instead expressly adopt the existing surface split. The split changes the promise of §12.7. The code implements that split: `src/upms/restore.py:1978–1994` labels the status fields separately, and `src/upms/restore_coverage.py:23–35` renders bounded or open-ended gaps without the categories, including for history (`src/upms/history.py:84,126`). The specific reading requires a code and evidence change.

Exact words for the recommended separate decision:

- In core §12.4, add after the quoted gap-line rule: “For an unproven interval, use the wording of §12.7 on both surfaces.”
- In D4 §14.4 step 4, replace the last sentence beginning “Every coverage line” with “Every coverage line and every history read that an unproven interval could affect uses the unproven restore line above (core §12.7). For any other gap that could affect either surface, use ‘records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing (restore ⟨id⟩)’ (core §12.4, D-123).”
- In evidence C-14.4-17, replace the requirement, case, status and note cells with “Affected coverage and history use the interval wording for other gaps and the §12.7 loss wording for an unproven interval | T13, BK-3 | specified pending exercise | Prior coverage applies to the unchanged interval wording.” In BK-3 add “In the first authorized coverage and affected history replies after the unproven restore, require the exact §14.4 step 4 loss wording, including its three categories and restore identity.” In T13 add “In the proven-restore case with an ordinary gap, require the §14.4 step 4 interval wording in affected coverage and history.”

### F-A1b-02 · C1, W-11 — PASS with named words

A literal ban on every commit conflicts with §13.1: “Every other reply needs a size-only entry with its `E_ref` before send, except as listed below.” Section 6.2 says “Staging and content-free attempt accounting may remain under their own rules.” The compatible reading is refusal before the requested operation commits. Waiving accounting would reopen D-240’s decision for agent sessions and captured turns. Core §4.3 as amended by A28 and evidence N-11 cover request binding and its exceptions. Neither repeats the all-commit ban. The annex adds no refusal oracle.

The draft names the permitted commit but leaves the positive requirement implicit and leaves accounting failure ambiguous. Use:

> omit it and require refusal before any operation effect, request binding or result commits (D4 names no code for the missing ID). Apply §13.1 to the refusal, including the required size-only entry and the reply if accounting fails.

Replace the draft’s Program and Tests notes with “The ordinary agent path refuses before the operation and accounts for the reply (daemon.py:1714–1721, 1606–1632, 2495–2499). An attributable captured turn does likewise through daemon.py:1453–1471, 1487–1499 and 956–964. Delivery accounts with zero content and the measured envelope size (delivery.py:639–659 and release.py:569–585). test_p74.py:280–321 checks selected durable counts and the log head with release rows subtracted from the commit position. That assertion alone cannot tell whether the required entry exists, is size-only or precedes send. Verify these properties and §13.1’s exempt and accounting-failure branches before claiming W-11 coverage.” The code’s sample refusal codes are implementation details.

### F-A1b-03 · C2, D4 §18 — PASS with named words

The old summary can be read as an incomplete list of necessary conditions. Read as exhaustive, it permits confirmation with an uncleared nonworker holder. D4 §13.2 covers “both waits: for the send owners and for the holders, workers included” and says “This applies even without a lease.” Core §9.4 as amended by A21 says “Confirm only when the applicable decision is durable and both holder clearance and send clearance are proved.” A28 point 7 says “The code and fields stay as they are”. A21 also updated core Amendment 1’s fences and annex R5’s witness. Evidence T02, W-66 and W-90 carry both fences. No other operative worker-only summary needs this replacement. Worker-only confirmation would require a new D3 decision.

Use the names of the two proofs. This avoids making fixed send-only bytes, which §13.2 assigns to the send fence, a second holder obligation:

> Confirmation awaits proof of send clearance and holder clearance for the affected barrier under §13.2.

Replace the draft’s Program and Tests notes with “The code waits for registered send and worker rights and registered local readers (release.py:701–750, 753–763, 827–836, committer.py:462–481, 550–552). The deadline reply uses the same code for these waits (logged.py:422–453, daemon.py:1615–1629). test_lifecycle.py:767–801 isolates a local reader and test_worker_leases_db.py:408–447 isolates a worker. W-90 R4 and T02 R remain due for separate recipients and every applicable holder and restart path. This review did not establish complete holder registration or clearance.” The change needs no new error field.

### F-A1b-04 · C3, W-58 — PASS with named words

The old restriction sits in **Search**, so Amendment 15’s clock case in **Read faults** could already run on its own fixture. The contradiction is inside **Search**: the original D-225 row says “Run on the D-224 base with S and 4 only.” D-231 adds “the exact hint sentence of §9.1, in data and text” and requires following it to a hit without a hint. The original build lacks that amended hint. D-242 says the consolidated texts “replace, as the D4 and evidence text in force” the prior package. No corresponding old-build direction appears in D4, core, the annex or another evidence row. A split with an extra historical regression is coherent if expressly required and separately identified. The operative W-58 cannot require that old build to meet D-231.

Deleting the restriction is sufficient under the binding of evidence 1.90. Make the intended baseline explicit by replacing the draft’s New text with:

> **Search.** Run against the build under review for D4 0.86, read with its applicable ratified amendments. Run W-56's mixed

Replace the Program and Tests notes with “search.py:3330, 3353–3354 and 3436 contains the exact hint and its data and text paths. test_increment16c8a_db.py:602–634 and 765–819 specifies the principal Search assertions. Its served helper replaces the population with a filtered one, so these assertions alone cannot qualify the unchanged population boundary. lifecycle.py:251–263, 308–312 propagates the classification deadline failure. test_increment16c6b_db.py:171–225 injects `LeaseEnded` at the opening call and checks refusal and retry. That case alone cannot witness the actual clock check. This edit changes the required build. The cited source checks do not establish that the full row ran or passed.”

### F-A1b-05 · K14, W-64 — PASS

This is a superseded activation branch. A historical test could exercise 8c by itself. D-224 expressly says “Vote 8c holds until core question 5 (D-223) takes effect with its texts; then that longer notice replaces it.” D-228 supplied those texts. D4 §11.1 says “Every agent overview or context page, including a genuinely empty page, takes both sentences.” The draft deletes only the obsolete branch and retains bare-envelope, owner, empty-page, direct-answer and equal-work controls. W-47 defers placement to §11.1, W-77 tests the separate status-only path, and neither the core as amended nor the annex requires the old run. There is no second live reading to offer. Code anchors are `src/upms/overview.py:46, 804–810, 1224–1225, 1518–1520`. Cite the test bodies as “test_hidden_changes.py:1637–1690 and 1692–1708 contain the page-kind and bare-envelope assertions.” A string constant alone would only establish the wording.

### F-A1b-06 · W-56 — NO-PASS for omission

Include it as its own evidence decision. The instruction occurs once (1.90 line 510). D-224 “ratified at exactly this hash, with all ten votes as recommended”, expressly including vote 2. D4 §9.1 requires that served terms use “every pilot language's rule and the fallback, whatever language they are tagged with, and the routes are unioned.” An earlier vote-declined build can be a separately named historical control. W-56 already has mutants for the wrong rules, and W-57 checks the adopted union. No other live vote-2-declined instruction was found. Replace the complete sentence with:

> Run with all pilot-language rules and the fallback unioned as required by D4 §9.1.

The served path compiles as `und` and unions all rules (`src/upms/search.py:1365`, `src/upms/lexical.py:103–112`, `src/upms/analyzer.py:81–88`), and `tests/test_increment16c8a_db.py:577–589, 681–728` contains W-57 and current W-56 assertions. Retain W-56’s following D2 §3.3 prune and coverage checks.

### F-A1b-07 · K13 and text-gaps row 3 — PASS with named words in the rationale

**K13 — PASS.** Keep both sentences. A15 places one under T180; A21 places one under W-90. Both keep mappings and executions due before qualification. Their subjects and context differ, so there is no competing reading or text correction.

**Row 3 — PASS for deferral.** The original gap file was absent. Change map §8 identifies the cut. D4 §14.2 says “select `barrier_deadline_failed` without waiting for a recovery-log append or result read” and “Authorization and post-restore admission still come first.” Replace the draft’s row 3 paragraph with:

> Keep the §14.2 deadline, authorization, admission and accounting rules. On a reissue, restore.py:1538–1541 and 1613–1647 can find the child fence through canonical state, but the authorization callback still reads the original log entry. If that read fails, the authorization callback can replace a deadline answer after canonical lookup (logged.py:422–453). test_increment16c5_round1.py:410–443, 447–473 expects a fence refusal when only the scan or child entry fails and a log refusal when the original entry needed for authorization fails. That checks the distinction the code makes. Leave row 3 open pending its original cut and proof of whether authorization and post-restore admission can be established independently on that cut.

### F-A1b-08 · Owner page and draft framing — NO-PASS

The page reads plainly in parts. “Nothing of it is saved” conflicts with the accounting entry in the next sentence. The holder wording needs the scope of the two fences. The search wording obscures the current-build requirement and omits W-56. “I found nothing in the program or tests that must change” overstates the source checks. D-242 reserves separate decisions for C1 to C3. Replace the owner page in full with:

> # Decisions on Amendment 1 of D4 0.86 and evidence 1.90
>
> 27 December 2026 · Proposed. Please decide each point separately.
>
> 1. **Request number.** Refuse a change that needs a request number when the number is missing. The change has no effect. Some replies still require a short record of the reply’s size.
> 2. **Removal confirmation.** The error table should name both checks already required. The service must prove that affected sends have finished or can no longer send, and that affected holders inside the service have cleared the keys or material covered by the removal. This includes holders other than index workers.
> 3. **Search after a correction to Chinese.** Run the test on the build being reviewed under the current rules. Keep its search and fault checks.
> 4. **Hidden-checkpoint warning.** Test the current two-sentence warning and keep the checks for when only one sentence belongs or no notice fits.
> 5. **Chinese-fragment test.** Run under the search rules you adopted in vote 2. Keep the checks that distinguish an incomplete search from true absence.
>
> Source inspection found code for several checks. The full cases remain to be verified. The restore gap warning needs a separate architecture decision. The failed recovery-log read remains an implementation and evidence issue.
>
> A yes ratifies the words of that point. Code acceptance and closing evidence cases require separate decisions.

Replace draft line 5 with “D-242 left C1 to C3 for separate decisions. This draft proposes their resolution and two updates to obsolete evidence instructions, W-64 and W-56. The points can be decided separately. The restore loss wording requires its own D3 decision.” Rename “three contradictions” in the title to “five proposed decisions”, add W-56 to the evidence Places cell, put F-A1b-06 among the proposed points, and replace “Codex has not reviewed this draft.” with “Codex reviewed draft 1 and its owner page. See UPMS_D4_0_86_Amendment_1_Sol_Review_1_2026-12-27.md.”

### Review record

- **Material findings.** F-A1b-01 to -04 and -06 to -08. No separate scientific result finding. No delegated work.
- **Null envelope.** I produced, ran and reviewed no realized product or scientific results. I reviewed specification and evidence wording, prior finding records, and the cited source paths and test assertions by reading. I ran text searches and hash checks. Live behavior, fixture execution, full holder coverage, real-clock qualification, restore fault runs and all three excluded reference files were outside the envelope. A difference was material when it could change ratification, observable behavior or what would count as evidence.
- **Variants.** One submitted draft and one code snapshot. I compared alternative readings on paper. No product, dataset, analysis, model or parameter variant was run or selected.
- **D1/D2 tensions.** Searched this copy’s ratified D1 1.22 F-46 and §11, its F-46.3 reading, W22/W26, change map, and A12/A13/A21 and consolidation reviews by clause, predecessor citation, and finding IDs for hidden coverage, absence, pruning and restore disclosure. Sol’s F-B21-02 and Claude’s F-P34R-1 record distinct fragment-loss or false-absence failures against F-46; the A13 review records D-224’s text repair and open code status at that review. Sol’s F-A4-14 and successor F-A4-21 concern hidden coverage under F-46.2, with the latter dispositioned in D-214. D-209 resolves SC-16C8C-01/F-080-01 for waiting spans. Sol’s F-B28-01/-02 on hidden work were routed to core Q5. D-228 supplies the repair text and leaves program closure to code and W-75 through W-77. W26, by Claude, records the §11 objection-category finding F-W26-03 and the limited D-123 surface decision. W22 records Astra’s D2 §10.8 editorial F-D207-R3-01 as open and carried by D-208, and SC-D205-R3-01 as answered by D-207/D-208. I found no recorded tension specific to the proposed W-56 build change or to D2 §3.3 in the records reached. D2 1.18 itself, its D-208/D-206 source records, semantic history, hosted issues and discussions beyond the copy were outside reach. No judgment here reinterprets D1 or D2.
