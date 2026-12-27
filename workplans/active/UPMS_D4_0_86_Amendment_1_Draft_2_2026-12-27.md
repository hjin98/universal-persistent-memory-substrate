# D4 0.86 and evidence 1.90 · Amendment 1, draft 2: six proposed decisions

27 December 2026 · SSDP 7.2.1 · Points 1 to 5: D4 and evidence; point 6: D3, D4 and evidence · Written by Claude (AI, Opus 5.6), most new words by Codex (GPT-6.2 Sol) in its review of draft 1 · **PROPOSED: not ratified.** An author cannot accept its own text.

D-242 left C1 to C3 for separate decisions. This draft proposes their resolution, two updates to obsolete evidence instructions (W-64 and W-56), and one conflict between the core and D4 (point 6). The points can be decided separately.

| File changed by reading, not edited | SHA-256 | Places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` | §18 (point 2); §14.4 step 4 (point 6) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` | §4.10: W-11, W-58, W-64, W-56 (points 1, 3, 4, 5); BK-3, T13, C-14.4-17 (point 6) |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §12.4 (point 6) |

Each old text stands exactly once in its file (checked by script). Only the texts under "Old", "New" and "add" would bind.

## 1. W-11: what a refusal may write (C1)

**Place.** Evidence §4.10, W-11, trajectory cell.

Old:
> omit it and require refusal without commit (D4 names no code).

New:
> omit it and require refusal before any operation effect, request binding or result commits (D4 names no code for the missing ID). Apply §13.1 to the refusal, including the required size-only entry and the reply if accounting fails.

**Why.** D4 §13.1 asks for a size-only entry before most refusals to an agent or a captured turn are sent. D4 §6.2 keeps the two apart: "Staging and content-free attempt accounting may remain under their own rules." To drop the entry would reopen D-240.

**Program and tests, by reading.** The refusal comes before the operation, and the reply is accounted for (`daemon.py`, `delivery.py`, `release.py`). `test_p74.py` compares the durable rows with the release rows taken off. That alone does not show that the entry exists, holds a size only and comes before the send. This must be checked, with the exempt replies and a failed accounting, before W-11 counts as covered.

## 2. §18: who must clear before a removal is confirmed (C2)

**Place.** D4 §18, row `barrier_deadline_failed`.

Old:
> Confirmation awaits proof that the affected earlier sends and index workers holding old keys have cleared (§13.2).

New:
> Confirmation awaits proof of send clearance and holder clearance for the affected barrier under §13.2.

**Why.** D4 §13.2: one deadline "covers both waits: for the send owners and for the holders, workers included". Core §9.4, as Amendment 21 changed it: "both holder clearance and send clearance are proved". Amendment 28 brought the row to explain and not to narrow. The two names avoid a second holder duty for fixed bytes, which §13.2 gives to the send fence.

**Program and tests, by reading.** The service waits for the registered sends, workers and local readers and gives one code for all. W-90 R4 and T02 R stay open for each kind of holder.

## 3. W-58: the program it runs on (C3)

**Place.** Evidence §4.10, W-58, part "Search".

Old:
> **Search.** Run on the D-224 base with S and 4 only. Run W-56's mixed

New:
> **Search.** Run against the build under review for D4 0.86, read with its applicable ratified amendments. Run W-56's mixed

**Why.** The sentence comes from Amendment 13. Since then Amendment 20 (D-231) asks in the same part for "the exact hint sentence of §9.1, in data and text", which the old build does not have. Every check of the row stays.

**Program and tests, by reading.** The hint is there (`search.py`). The present test replaces the population by a filtered one, so it alone does not qualify the unchanged population. The case of the clock is tested with an injected end of the lease, not with the clock.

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

**The conflict.** Core §12.7 says for the unproven interval: "Every coverage line and "as held then" read that the interval could affect says "records committed after ⟨archive time⟩ may be missing, including deletions, restrictive controls and objections (restore ⟨id⟩)"." D4 §14.4, step 4, gives that sentence to the restore line in the status only, and to every coverage and history line the general one of core §12.4, without the three kinds. The program follows D4. By the reading rule of D4 the core governs and the difference is a defect of D4. The owner can also change the core instead.

**Choice (a), recommended: follow the core.**

Core §12.4. After the sentence
> Every restore commits a **restore record** naming the canonical backup position and the log position it applied; every coverage line and every "as held then" read that the gap could affect says "records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing (restore ⟨id⟩)".

add
> For an unproven interval, use the wording of §12.7 on both surfaces.

D4 §14.4, step 4. Old:
> Every coverage line and every history read the gap could affect says "records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing (restore ⟨id⟩)" (core §12.4; this restore coverage line is built once D-123 is decided).

New:
> Every coverage line and every history read that an unproven interval could affect uses the unproven restore line above (core §12.7). For any other gap that could affect either surface, use "records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing (restore ⟨id⟩)" (core §12.4, D-123).

Evidence, Appendix B. Old:
> | C-14.4-17 | Gap coverage line "records committed between … may be missing" | T13 | covered | D-123 decided |

New:
> | C-14.4-17 | Affected coverage and history use the interval wording for other gaps and the §12.7 loss wording for an unproven interval | T13, BK-3 | specified pending exercise | Prior coverage applies to the unchanged interval wording |

Evidence BK-3, at the end of its expected result, add
> In the first authorized coverage and affected history replies after the unproven restore, require the exact §14.4 step 4 loss wording, including its three categories and restore identity.

Evidence T13, at the end of its expected result, add
> In the proven-restore case with an ordinary gap, require the §14.4 step 4 interval wording in affected coverage and history.

Price: a small change of the program (`restore_coverage.py`), and a longer line in each affected answer for as long as the gap is named.

**Choice (b): keep what the program does.** Core §12.7 then keeps the longer sentence for the status and the restore's own report only. It gives up the promise that every affected answer names lost deletions and controls. If the owner wants (b), its words are drafted and reviewed first.

## Looked at and left as it is

- **K13, a sentence that stands twice** (evidence, below T180 and below W-90). Their subjects differ, and both keep cases open. No conflict.
- **Row 3 of the list of gaps in the ratified texts** (an unfinished fence against a failed read of the log). Keep the §14.2 deadline, authorization, admission and accounting rules. On a reissue the program can find the fence through the canonical state, but the right to the answer is still checked against the original log entry. If that read fails, the log refusal can replace a deadline answer (`logged.py`, `restore.py`). Leave the row open until its original cut is shown, with proof whether the right and the admission after a restore can be established without the log.

## Limits

- By reading only. The statements about program and tests are not evidence.
- Codex reviewed draft 1 and its owner page (NO-PASS, with the words used here): `UPMS_D4_0_86_Amendment_1_Sol_Review_1_2026-12-27.md`.
- A yes accepts no code and no test, and closes no evidence row.
- **Scientific record:** none material. No meaning of D1 and no method of D2 changes. No realized results were produced, run or reviewed.
