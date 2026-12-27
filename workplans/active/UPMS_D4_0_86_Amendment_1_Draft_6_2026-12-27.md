# D4 0.86 and evidence 1.90 · Amendment 1, draft 6: eight proposed decisions

27 December 2026 · SSDP 7.2.1 · Points 1 to 5: D4 and evidence; point 6: D3, D4 and evidence; point 7: D3, evidence and the pilot profile (D4); point 8: D3 · Written by Claude (AI, Opus 5.6), most new words by Codex (GPT-6.2 Sol) in its reviews of drafts 1 to 5 · **PROPOSED: not ratified.** An author cannot accept its own text.

D-242 left C1 to C3 for separate decisions. This draft proposes their resolution, two updates to obsolete evidence instructions (W-64 and W-56), the answer to one conflict between the core and D4 (point 6), new words for old sentences of the core, the evidence and the pilot profile that later decisions overtook (point 7), and the reading of one record (point 8). The points can be decided separately. For a joint decision, apply the consolidation (core 6.35, annex 6.33, profile 0.61) first. Points 1–6 and 8 may be decided on their named bases without adopting the consolidation. A later consolidation must carry forward any earlier decision on point 6(a) or point 8. Point 7's core and profile edits are conditional on adoption of their named bases with those edits. Its evidence edits apply to evidence 1.90 on a yes to point 7. If the consolidation is revised, name its new hashes and recheck the anchors before the vote.

| File changed by reading, not edited | SHA-256 | Places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` | §18 (point 2); §14.4 step 4 (point 6) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` | §4.10: W-11, W-58, W-64, W-56 (points 1, 3, 4, 5); BK-3, T13, C-14.4-17 (point 6); T13, D2-status, C-12.6-22 (point 7) |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §12.4 (point 6), as long as core 6.35 is not adopted; Amendment 1, question 4 (point 8) |
| `UPMS_Architecture_Manual_Review_Candidate_6_35.md`, the proposed consolidation, round 5 | `f6679362a3c5eae397953bc1adc4e9994cedf8359f60155906d84dbbcdda3427` | §§10.4.2, 12.4, 12.7, 13, 14.2, invariant D2, T13 (point 7); once it is adopted, also §12.4 (point 6) and §1, question 4 (point 8) |
| `UPMS_Pilot_Profile_Binding_Candidate_0_61.md`, the proposed consolidation, round 5 | `4ed2141b49472176c5359c4f74a3e56de1b292a0aa8bc23beedb992d88a33c68` | §2, Recovery (point 7d) |

Each old text stands exactly once in its file (checked by script); the anchor of point 6 stands once in both cores. For points 1 to 5, ratify only the New words at their named places. In point 6, a vote for (a) adopts its core insertion, D4 replacement and evidence additions together. A vote for (b) commissions exact words and a later review and vote. Points 7 and 8 bind their New words only.

## 1. W-11: what a refusal may write (C1)

**Place.** Evidence §4.10, W-11, trajectory cell.

Old:
> omit it and require refusal without commit (D4 names no code).

New:
> omit it and require refusal before any operation effect, request binding or result commits (D4 names no code for the missing ID). Apply D4 §13.1 to the refusal, including the required size-only entry and the reply if accounting fails.

**Why.** D4 §13.1 asks for a size-only entry before most refusals to an agent or a captured turn are sent. D4 §6.2 keeps the two apart: "Staging and content-free attempt accounting may remain under their own rules." To drop the entry would reopen D-240.

**Prior source inspection.** Review 1 traces the ordinary agent and attributable captured-turn refusal paths through `daemon.py`, `delivery.py` and `release.py`. `test_p74.py` checks selected durable counts and the log position with release rows subtracted. Before claiming W-11 coverage, prove that the required size-only entry exists and commits before send, and exercise the exempt and accounting-failure branches.

## 2. §18: who must clear before a removal is confirmed (C2)

**Place.** D4 §18, row `barrier_deadline_failed`.

Old:
> Confirmation awaits proof that the affected earlier sends and index workers holding old keys have cleared (§13.2).

New:
> Confirmation awaits proof of send clearance and holder clearance for the affected barrier under §13.2.

**Why.** D4 §13.2: one deadline "covers both waits: for the send owners and for the holders, workers included". Core §9.4, as Amendment 21 changed it: "both holder clearance and send clearance are proved". Amendment 28 brought the row to explain and not to narrow. The two names avoid a second holder duty for fixed bytes, which §13.2 gives to the send fence.

**Prior source inspection.** Review 1 found waits for registered sends, workers and local readers, with the same deadline code for those waits. W-90 R4 and T02 R remain due for separate recipients, every applicable holder and restart path. Complete registration and clearance were not established by that inspection.

## 3. W-58: the program it runs on (C3)

**Place.** Evidence §4.10, W-58, part "Search".

Old:
> **Search.** Run on the D-224 base with S and 4 only. Run W-56's mixed

New:
> **Search.** Run against the build under review for D4 0.86, read with its applicable ratified amendments. Run W-56's mixed

**Why.** The sentence comes from Amendment 13. Since then Amendment 20 (D-231) asks in the same part for "the exact hint sentence of §9.1, in data and text", which the old build does not have. Every check of the row stays.

**Prior source inspection.** Review 1 found the hint and its data and text paths in `search.py`. The test helper supplies a filtered population, so those assertions alone do not qualify the unchanged population. The injected lease failure shows propagation, with the actual clock boundary still to witness. These inspections do not establish that the full row ran or passed.

## 4. W-64: a case that can no longer happen (K14)

**Place.** Evidence §4.10, W-64.

Old:
> With 8c alone require one checkpoint sentence in each form on each content page and no warning in a bare recovery reply. With the rule of core Amendment 1 question 5 in force, alone and with 8c, require the two sentences once per form

New:
> Under core Amendment 1 question 5, require the two sentences once per form

**Why.** D-224: "Vote 8c holds until core question 5 (D-223) takes effect with its texts; then that longer notice replaces it." D-228 supplied the texts. All other controls of the row stay.

## 5. W-56: a vote that has been taken

**Place.** Evidence §4.10, W-56.

Old:
> Run with Amendment 12 vote 2 declined and with it adopted.

New:
> Run with all pilot-language rules and the fallback unioned as required by D4 §9.1.

**Why.** D-224 adopted vote 2 of Amendment 12. D4 §9.1 asks for "every pilot language's rule and the fallback, whatever language they are tagged with, and the routes are unioned". The checks of the row on pruning and coverage stay.

## 6. After an unproven restore: what a gap line says (F-SW26-03, D3)

**The conflict.** Core §12.4 gives the general interval sentence for affected coverage and "as held then" reads. Core §12.7 requires the longer loss sentence on those same surfaces for the unproven interval. D4 §14.4 step 4 gives the longer sentence to the restore line and the general interval sentence to affected coverage and history. D4's reading rule gives the core precedence. The owner can state how the specific §12.7 rule qualifies the general one or change the architecture to adopt the D4 division.

**Choice (a), recommended: follow the core.**

Core §12.4. After the sentence
> Every restore commits a **restore record** naming the canonical backup position and the log position it applied; every coverage line and every "as held then" read that the gap could affect says "records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing (restore ⟨id⟩)".

add
> For an unproven interval, use the wording of §12.7 on both surfaces.

D4 §14.4, step 4. Old:
> Every coverage line and every history read the gap could affect says "records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing (restore ⟨id⟩)" (core §12.4; this restore coverage line is built once D-123 is decided).

New:
> Every coverage line and every history read that the unproven interval could affect says "records committed after ⟨archive time⟩ may be missing, including deletions, restrictive controls and objections (restore ⟨id⟩)" (core §12.7). For any other gap that could affect either surface, use "records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing (restore ⟨id⟩)" (core §12.4, D-123).

Evidence, Appendix B. Old:
> | C-14.4-17 | Gap coverage line "records committed between … may be missing" | T13 | covered | D-123 decided |

New:
> | C-14.4-17 | Affected coverage and history use the §14.4 step 4 interval wording for ordinary gaps and its §12.7 loss wording for the unproven interval | T13, BK-3 | specified pending exercise | Evidence 1.90 records T13 coverage under the prior interval oracle. Exercise both exact wordings and both surfaces under this oracle before claiming coverage. |

Evidence §4.13, BK-3 UNPROVEN, end of the trajectory, add
> In each acknowledged unproven branch, once a scope may lawfully serve, make a coverage-producing read through that scope and a separate "as held then" read in that scope. Choose the scope and time so that both replies could be affected by the interval after the archive. Make the two reads again after another lawful request, and include a separate read outside the interval as a control.

BK-3 UNPROVEN, end of the oracle, add
> On each affected coverage reply and each separate affected "as held then" reply, first and repeated, require the exact §14.4 step 4 unproven-interval sentence for this gap, including the archive time, all three categories and the restore identity. For that same gap reject the ordinary-interval sentence. The read outside the affected interval carries neither sentence for that gap. Continue to enforce authorization and containment.

Evidence §4.5, T13 (slice part), end of the trajectory, add
> In a separate proved recovery, use a selected cut preceding a known acknowledged capture within the permitted canonical loss window that the applied log cannot supply. Retain a permitted witness of the latest log position. Establish independently the ordinary gap's endpoints and choose a scope and historical time that it can affect. After admission, make a coverage-producing read and a separate "as held then" read that the gap could affect.

T13 (slice part), end of the oracle, add
> On the separate proved recovery's affected coverage reply and affected "as held then" reply, require the exact §14.4 step 4 ordinary-interval sentence for this gap with both independently established endpoints and the restore identity. Reject the unproven-interval sentence for that gap.

This choice requires changes to coverage and history rendering and their evidence. Each affected reply carries the longer line while the interval applies. The size of the code change has not been established.

**Choice (b): keep the current D4 division of the wording.** The restore line uses the longer warning. Affected coverage and "as held then" reads use the general interval sentence. Those replies would give up the core's express warning that deletions, restrictive controls and objections may be missing. If the owner chooses this direction, exact core, D4 and evidence words come back for independent review and a later ratification. The present vote would choose a direction only.

## 7. Old sentences that later decisions overtook (D3, evidence, profile)

Point 7 reconciles older summaries with the listed owner decisions. Its core and profile replacements target the identified round 5 files of core 6.35 and profile 0.61 and take effect only with an owner decision adopting those files with these edits. To apply them to core 6.34 with overlays, first give exact anchors for that base and return the resulting text for review and ratification. The evidence edits target evidence 1.90. Implementation and evidence disposition require separate checks.

The decisions are Amendments 14 (D-226), 19 (D-230), 22 (D-233) and 23 (D-234). They changed the rules at their main places; these sentences elsewhere still say the older rule.

**a. Core §12.7, the standing line**

Old:
> Until then, deletion status carries the standing line

New:
> Until the deletion reaches `complete` under D4 §12.6, deletion status carries the standing line

Why: Amendment 22 put a new sentence before it, so "then" names no event. T177 keeps the line at `managed_complete`. An answer can be recorded and then decided void, so the line ends with the state and not with the answer. The sentence before it, on completion already recorded, stays and needs no new answer.

**b1. Core §14.2, Backups**

Old:
> Deletion reports `purged_live` while any listed copy holds the content (§12.7)

New:
> For a deletion subject to the current completion conditions, after live purge report `purged_live` while any listed copy lacks its required exit or any dependent unresolved-copy entry is open (§12.4; D4 §12.6). Preserve previously recorded completion and any existing copy holds under D4 §12.6

Why: Amendment 22 applies the exit and unresolved-entry checks to deletions governed by the current completion rule. It preserves completion already recorded on adoption and keeps any existing hold visible.

**b2. Core §15, T13**

Old:
> a deletion is reported `purged_live` while backups that hold it await rotation

New:
> for the deletion made under the current completion conditions, require `purged_live` after live purge while any listed copy lacks its required exit or any dependent unresolved-copy entry is open (§12.4)

At the end of the row, add
> In the existing deletion branch, make the deletion with the current completion conditions in use and keep a listed copy without its required exit through the post-live-purge status read.

Why: The same.

**b3. Evidence §4.5, T13 (slice part)**

Old:
> the deletion reports `purged_live` while backups hold it

New:
> for the deletion made under the current completion conditions, require `purged_live` after live purge while any listed copy lacks its required exit or any dependent unresolved-copy entry is open (D4 §12.6)

End of the trajectory, add
> In the existing deletion branch, make the deletion with the current completion conditions in use and keep a listed copy without its required exit through the post-live-purge status read.

Why: The same.

**b4. Core §15, invariant D2**

Old:
> lists backups awaiting rotation, and discloses

New:
> lists the copies with their states, applicable exit bases and any known rotation dates, lists open dependent unresolved-copy entries (§12.4; D4 §12.6), and discloses

Why: The status also shows a copy that has left, with the basis of its exit (D4 §12.6, "Status").

**b5. Core §12.4, "Honest claims"**

Old:
> Completion reports distinguish live surfaces, backups awaiting rotation, managed

New:
> Completion reports distinguish live surfaces, listed copies with their states and exit bases, open dependent unresolved-copy entries, managed

Why: A report at completion must still say what became of each listed copy.

**b6. Evidence §4.5, D2-status, the whole row**

Old:
> | D2-status | D2 | For a completed deletion, call `deletion_status` | Evidence for every live surface on both nodes; backups awaiting rotation with dates; retained exceptions; releases outside UPMS by session | Status omitting releases |

New:
> | D2-status | D2 | Keep the completed-deletion status read in the F-MODE replica run. In the applicable BK-5 branches keep each branch's named mode. Read status after live purge with the dependent entry open in the lost-inventory branches that create one. Read before and after the copy exits exercised by BK-5, including the replica exit branches. Check completion in the branches that reach it and continued accounting in the branches that leave a copy or entry open. See the deletion at `managed_complete` with the standing line before a valid outside-copy answer, then at `complete` after it. Seed authorized releases of the target to two distinct sessions before deletion. Also read status in W-91(c) after adoption over a recorded completion with a visible hold. | At each cut require the exact lifecycle state and evidence for every live surface on each enabled node. In replica mode include both enabled nodes. When the secondary is disabled, check its retained copies under the listed-copy rules. Require each listed copy with its state, applicable exit basis and known rotation date, each open dependent entry, applicable attestations, retained exceptions and both seeded outside releases under their respective sessions. Require the standing line at `managed_complete` before the outside-copy answer and its absence at `complete`. In the adoption case require `complete` and the existing hold without a new outside-copy answer. | Wrong lifecycle state, lost evidence for an enabled node, omitted copy, exit basis, unresolved-copy entry, attestation or outside release, or an earlier completion reopened on adoption. |

Why: With the old row a status could hide how a copy left, or an open entry, and still pass. An archive run has one node, so evidence for both nodes is asked in the replica run only.

**b7. Evidence, Appendix B, C-12.6-22, the whole row**

Old:
> | C-12.6-22 | `deletion_status` returns state, surfaces, backups, retained exceptions, outside releases | D2-status | covered |  |

New:
> | C-12.6-22 | Deletion status shows lifecycle state, preserved completion on adoption where applicable, evidence for every live surface on each enabled node, listed-copy states, exit bases and known rotation dates, open dependent entries, attestations, retained exceptions and outside releases by session | D2-status, BK-5, W-91 | specified pending exercise for the revised oracle | Prior coverage applies only to unchanged checks. Exercise the revised mode, lifecycle, adoption and status checks in D2-status and its referenced cases. |

Why: The same.

**c1. Core §13, archive target unreachable, the whole answer cell**

Old:
> Earlier copies kept; retried; the protection statement shows the last verified archive; commits continue (§12.7). Show past success separately from current protection under D4 §14.5. Read the rest of this row with that section too.

New:
> Keep earlier copies and retry under D4 §14.5. Show current protection under §12.7 and D4 §14.5 and show the last successful publication separately, if any. Commits continue.

Why: Amendments 19 and 23: protection rests on dated looks. An old success is not present protection.

**c2. Core §12.7, the fourth warning**

Old:
> the status shows both the failure and the last verified success

New:
> the status shows the failure and, if any, that target's last successful publication, separately from current protection

Why: The same. The first attempt on a target can fail before any success.

**d. Core §14.2, Recovery, and pilot profile §2, Recovery**

In the core.

Old:
> With neither: no recovery from loss of this machine.

New:
> With neither: use the applicable row of the protection statement (§12.7).

In the profile (0.61, the row "Recovery").

Old:
> **With neither**: no recovery from machine loss.

New:
> **With neither**: for machine loss, use the applicable row of the protection statement under core 6.34 §12.7 as amended by Amendment 23 (D-234, D4 §14.5).

Why: The protection statement reports what is established for this instance. It can show no established off-machine recovery, uncertainty about an archive, or a declared copy, as applicable.

**e. Core §12.7, copy policy**

Old:
> before it replaces or rotates out any earlier copy.

New:
> first. Removal of an earlier copy under this retention policy requires the successful publication and newer-copy verification specified below.

Why: Amendment 19 asks for more than a verified new archive: a successful publication and the full number of newer names verified present. An exit under another rule stays independent of it.

**f. Core §10.4.2, item 2**

Old:
> and is always sent, so that

New:
> and is always sent once any required reply accounting succeeds, so that

Why: Amendment 14: if the accounting fails, only `release_unavailable` and the reply identifier are sent. Some replies need no accounting entry (D4 §13.1). The two sentences after this one stay.

## 8. Question 4 of the core's Amendment 1: which texts it still waits for (D3)

**Two records differ.** Question 4 makes the 60 seconds a check before each use of a stored-content key, or of anything opened with one, and no longer a limit on how long it stays in memory. Its condition: it comes into use only after its named annex, worker-end, D4 and evidence companions are ratified and its required checks pass, and each approved text needs its own implementation and acceptance. D-227 (Amendment 15) ratified those four companions. D-236 (Amendment 11), in the later record dated the same day, says: "Questions 1, 3 and 4 still wait for their own texts."

New (a reading rule for the core's Amendment 1):
> For question 4, D-227 ratified the named annex, worker-end, D4 and evidence companions in Amendment 15. This decision resolves the sentence in D-236 for question 4 only. The companion texts are complete. Question 4 comes into use only after its required checks pass and every text approved by Amendment 15 has its own implementation and acceptance. Until then the prior 60-second presence limit and the applicable barrier invalidation rule govern. Keep both fences, the post-commit deadline and the separate Amendment 21 condition. The F-A12-04 and F-D3-14 mappings and executions remain due before qualification.

Once core 6.35 is adopted, its §1 says that the owner still has to settle this. With a yes to this point, change there:

Old:
> D-236 says later that question 4 still waits for its texts, and names none. The owner has to reconcile the two records.

New:
> D-236 still says that question 4 waits for its texts. Under Amendment 1 of D4 0.86, point 8, D-227 supplied all companion texts for question 4.

Why: D-236 names no missing companion and preserves the separate gate. This decision settles the text question only.

## Looked at and left as it is

- **K13, a sentence that stands twice** (evidence, below T180 and below W-90). Their subjects differ, and both keep cases open. No conflict.
- **Row 3 of the list of gaps in the ratified texts** (an unfinished fence against a failed read of the log). Keep the §14.2 deadline, authorization, admission and accounting rules. On a reissue the program can find the fence through the canonical state, but the right to the answer is still checked against the original log entry. If that read fails, the log refusal can replace a deadline answer (`logged.py`, `restore.py`). Leave row 3 open pending its original cut and proof of whether authorization and post-restore admission can be established independently on that cut.

## Limits

- By reading only. The statements about program and tests are not evidence.
- Codex (GPT-6.2 Sol) reviewed drafts 1 to 4 with their owner pages, each with the verdict NO-PASS. See the separate draft 5 outside review.

| Review | SHA-256 | What it found |
| --- | --- | --- |
| `UPMS_D4_0_86_Amendment_1_Sol_Review_1_2026-12-27.md` | `bf44cb5c71e15bcd2cb38fd520c3097974dba353d2f90cc41082d9dc1ea33687` | draft 1: points 1 to 3 needed other words, and the change to W-56 was missing; the conflict of point 6 needs a D3 decision of its own |
| `UPMS_D4_0_86_Amendment_1_Sol_Review_2_2026-12-27.md` | `fcce35f919185b6ca25e75d3f735d4e43a329d8fbd8ec43109d8b87e5a8b8723` | draft 2: points 1 to 5 pass, 1 to 3 with named words; the tests of point 6 could pass without an affected read on both surfaces |
| `UPMS_D4_0_86_Amendment_1_Sol_Review_3_2026-12-27.md` | `08be94cacd85cb3de274564c4175956dd90d49f5a819414a041713723af00eac` | draft 3: points 1 to 5 and 6 (b) pass; the test of 6 (a) let two lines for one gap through; point 7 named no fixed core, some of its words said too much or too little, and two evidence rows were missing; point 8 and the owner page pass with named words |
| `UPMS_D4_0_86_Amendment_1_Sol_Review_4_2026-12-27.md` | `e7575ce10fc9c323a3591f7f5d5bbc17003e9142ebd78b954f0c85a638ef2439` | draft 4: points 1 to 5, 6 as a choice, 7a, 7b4, 7b5, 7c, 7e and 7f pass; 7b1 to 7b3 could reopen a completion already recorded; the test in 7b6 asked an archive run for two nodes; the profile had the same old claim as 7d; the order of the votes was not clear for a separate vote |
| `UPMS_D4_0_86_Amendment_1_Sol_Review_5_2026-12-27.md` | `0e8cfc39d07db91184161e79bd9cdb901f95324ec20c9730fc708ed52d8e51f2` | draft 5: PASS with named words for 7b2, 7b3, 7b6, 7b7 and the owner page |

- Draft 5 takes the findings F-A1d-07 to -09 of review 4 in Codex's words. F-A1d-06 asks for no new words: 6 (a) or 6 (b) is the owner's choice. Draft 6 takes F-A1d-10 to -12 of review 5 in Codex's words. Some lines "Why" are Claude's. Most words of point 7 began in Codex's review of the consolidation, `UPMS_Core_6_35_Annex_6_33_Profile_0_61_Sol_Review_1_2026-12-27.md`. Codex cannot review its own words independently.
- A yes accepts no code and no test, and closes no evidence row.
- **Scientific record:** none material. No meaning of D1 and no method of D2 changes. No realized results were produced, run or reviewed.
