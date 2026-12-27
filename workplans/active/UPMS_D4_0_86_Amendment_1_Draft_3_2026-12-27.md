# D4 0.86 and evidence 1.90 · Amendment 1, draft 3: eight proposed decisions

27 December 2026 · SSDP 7.2.1 · Points 1 to 5: D4 and evidence; point 6: D3, D4 and evidence; points 7 and 8: D3 · Written by Claude (AI, Opus 5.6), most new words by Codex (GPT-6.2 Sol) in its reviews of drafts 1 and 2 · **PROPOSED: not ratified.** An author cannot accept its own text.

D-242 left C1 to C3 for separate decisions. This draft proposes their resolution, two updates to obsolete evidence instructions (W-64 and W-56), the answer to one conflict between the core and D4 (point 6), new words for old sentences of the core that later decisions overtook (point 7), and the reading of one record (point 8). The points can be decided separately.

| File changed by reading, not edited | SHA-256 | Places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` | §18 (point 2); §14.4 step 4 (point 6) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` | §4.10: W-11, W-58, W-64, W-56 (points 1, 3, 4, 5); BK-3, T13, C-14.4-17 (point 6); T13 (point 7) |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §12.4 (point 6); §§10.4.2, 12.4, 12.7, 13, 14.2, invariant D2, T13 (point 7); Amendment 1, question 4 (point 8) |

Each old text stands exactly once in its file (checked by script). For points 1 to 5, ratify only the New words at their named places. In point 6, a vote for (a) adopts its core insertion, D4 replacement and evidence additions together. A vote for (b) commissions exact words and a later review and vote. Points 7 and 8 bind their New words only.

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
> | C-14.4-17 | Affected coverage and history use the §14.4 step 4 interval wording for ordinary gaps and its §12.7 loss wording for the unproven interval | T13, BK-3 | specified pending exercise | Earlier T13 coverage established interval disclosure under its prior oracle. Exercise both exact wordings and both surfaces under this oracle before claiming coverage. |

Evidence §4.13, BK-3 UNPROVEN, end of the trajectory, add
> In each acknowledged unproven branch, once a scope may lawfully serve, make a coverage-producing read through that scope and a separate "as held then" read in that scope. Choose the scope and time so that both replies could be affected by the interval after the archive. Make the two reads again after another lawful request, and include a separate read outside the interval as a control.

BK-3 UNPROVEN, end of the oracle, add
> Both affected surfaces show the exact §14.4 step 4 unproven-interval sentence on first and repeated reads, with the archive time, the three categories and the restore identity. The control outside the interval does not carry that interval's line. Apply existing authorization and containment throughout.

Evidence §4.5, T13 (slice part), end of the trajectory, add
> In a separate proved recovery, use a selected cut preceding a known acknowledged capture within the permitted canonical loss window that the applied log cannot supply. Retain a permitted witness of the latest log position. Establish independently the ordinary gap's endpoints and choose a scope and historical time that it can affect. After admission, make a coverage-producing read and a separate "as held then" read that the gap could affect.

T13 (slice part), end of the oracle, add
> The separate proved recovery shows the exact §14.4 step 4 ordinary-interval sentence on both affected surfaces, with both endpoints and the restore identity.

This choice requires changes to coverage and history rendering and their evidence. Each affected reply carries the longer line while the interval applies. The size of the code change has not been established.

**Choice (b): keep the current D4 division of the wording.** The restore line uses the longer warning. Affected coverage and "as held then" reads use the general interval sentence. Those replies would give up the core's express warning that deletions, restrictive controls and objections may be missing. If the owner chooses this direction, exact core, D4 and evidence words come back for independent review and a later ratification. The present vote would choose a direction only.

## 7. Old sentences of the core that later decisions overtook (D3)

Amendments 14, 19, 22 and 23 changed the rules at their main places. These sentences elsewhere still say the older rule. Each new text says what the amendment already decided. No program change is claimed or needed as far as known; the deletion states and the protection statement were built to the amendments. The old texts are quoted from the core as read with the amendments (proposed core 6.35).

**a. Core §12.7, the standing line**

Old:
> Until then, deletion status carries the standing line

New:
> Until the applicable outside-copy answer is recorded, deletion status carries the standing line

Why: Amendment 22 put a new sentence before it, so "then" names no event. T177 keeps the line at managed completion. D4 §12.6 says which older deletions need no answer.

**b1. Core §14.2, Backups**

Old:
> Deletion reports `purged_live` while any listed copy holds the content (§12.7)

New:
> After live purge, report `purged_live` while any listed copy lacks its required exit or any dependent unresolved-copy entry is open (§12.4; D4 §12.6)

Why: Core §12.4 as Amendment 22 has it: the state lasts until each listed copy has its exit and no entry it depends on is open.

**b2. Core §15, T13**

Old:
> a deletion is reported `purged_live` while backups that hold it await rotation

New:
> after live purge, a deletion is reported `purged_live` while any listed copy lacks its required exit or any dependent unresolved-copy entry is open (§12.4)

Why: The same.

**b3. Evidence §4.5, T13 (slice part)**

Old:
> the deletion reports `purged_live` while backups hold it

New:
> after live purge, the deletion reports `purged_live` while any listed copy lacks its required exit or any dependent unresolved-copy entry is open (D4 §12.6)

Why: The same.

**b4. Core §15, invariant D2**

Old:
> lists backups awaiting rotation, and discloses

New:
> lists every copy without its required exit and every open dependent unresolved-copy entry (§12.4), and discloses

Why: The same.

**b5. Core §12.4, "Honest claims"**

Old:
> Completion reports distinguish live surfaces, backups awaiting rotation, managed

New:
> Completion reports distinguish live surfaces, listed copies without their required exit, managed

Why: The same.

**c1. Core §13, archive target unreachable**

Old:
> the protection statement shows the last verified archive; commits continue (§12.7). Show past success separately from current protection under D4 §14.5.

New:
> show current protection from §12.7 and D4 §14.5, and the last successful publication separately; commits continue.

Why: Amendments 19 and 23: protection rests on dated looks. An old success is not present protection.

**c2. Core §12.7, the fourth warning**

Old:
> the status shows both the failure and the last verified success

New:
> the status shows both the failure and the last successful publication, shown separately from current protection

Why: The same.

**d. Core §14.2, Recovery**

Old:
> With neither: no recovery from loss of this machine.

New:
> With neither: use the applicable row of the protection statement (§12.7).

Why: The statement says "No off-machine recovery established". It does not say that recovery is impossible.

**e. Core §12.7, copy policy**

Old:
> before it replaces or rotates out any earlier copy.

New:
> first. An earlier copy may leave only under the publication and retention rules below.

Why: Amendment 19 asks for more than a verified new archive: a successful publication and the full number of newer names verified present.

**f. Core §10.4.2, item 2**

Old:
> and is always sent, so that

New:
> and, after successful accounting, is always sent, so that

Why: Amendment 14: if the accounting fails, only `release_unavailable` and the reply identifier are sent.

## 8. Question 4 of the core's Amendment 1: which texts it still waits for (D3)

**Two records differ.** Question 4 makes the 60 seconds a check before each use of a stored-content key, or of anything opened with one, and no longer a limit on how long it stays in memory. Its condition: it comes into use only after its named annex, worker-end, D4 and evidence companions are ratified and its required checks pass, and each approved text needs its own implementation and acceptance. D-227 (Amendment 15) ratified those four companions. D-236 (Amendment 11), one day later, says in passing: "Questions 1, 3 and 4 still wait for their own texts." It names no text that is missing.

New (a reading rule for the core's Amendment 1):
> The annex, worker-end, D4 and evidence texts that question 4 names are complete with Amendment 15 (D-227). No further text is due. The sentence in the record of D-236 is corrected for question 4. Question 4 comes into use when its required checks have passed and the owner has accepted their implementation. Until then the previous limit of 60 seconds applies.

Why: the records of Claude, not a decision of the owner, made the difference. The reading brings nothing into use.

## Looked at and left as it is

- **K13, a sentence that stands twice** (evidence, below T180 and below W-90). Their subjects differ, and both keep cases open. No conflict.
- **Row 3 of the list of gaps in the ratified texts** (an unfinished fence against a failed read of the log). Keep the §14.2 deadline, authorization, admission and accounting rules. On a reissue the program can find the fence through the canonical state, but the right to the answer is still checked against the original log entry. If that read fails, the log refusal can replace a deadline answer (`logged.py`, `restore.py`). Leave row 3 open pending its original cut and proof of whether authorization and post-restore admission can be established independently on that cut.

## Limits

- By reading only. The statements about program and tests are not evidence.
- Codex reviewed drafts 1 and 2 and their owner pages: `UPMS_D4_0_86_Amendment_1_Sol_Review_1_2026-12-27.md` and `..._Sol_Review_2_...`. It found draft 2 NO-PASS because of the tests in point 6; its exact words are used here. It proposed most words of point 7 in `UPMS_Core_6_35_Annex_6_33_Profile_0_61_Sol_Review_1_2026-12-27.md`. Codex cannot review its own words independently.
- A yes accepts no code and no test, and closes no evidence row.
- **Scientific record:** none material. No meaning of D1 and no method of D2 changes. No realized results were produced, run or reviewed.
