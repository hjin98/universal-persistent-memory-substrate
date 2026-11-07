# UPMS Architecture Manual, Change History A.36 (Candidate 6.25 → 6.26)

7 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 6.26 disposes of the residual findings left to D3 by the findings closure ledger of core 6.25 (`UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md`) and the item-level closure of R-19 and R-20 (`UPMS_R19_R20_Item_Closure_Astra.md`), under the owner's delegation of regular decisions (D-147). It changes no rule. Each replaced passage is quoted verbatim; applied in order to the accepted 6.25, the edits give 6.26 byte for byte. The moved chronology is kept verbatim in `UPMS_Architecture_Manual_Core_Chronology_6_18_to_6_25.md`.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` |
| `UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| R-20 item 9 (D-85) | The drafting chronology of §1 and §18.3 moved verbatim to its companion; bindings left | §1, §18.3 |
| R-20 item 8 | Checking and Slice 4 annexes bound by hash, not ratified; early-slice contracts kept in the core, further relocation declined | §1, §18.3 |
| R-20 item 7b | §4.4 cites TE-01 to TE-14, SE1 and D1 F-3 to F-8 instead of restating them | §4.4 |
| S8, S10 | Further compression of §9.3 and removal of §12.4 declined, with reasons | §18.3 |
| F621-01 | Retrieval annex 6.26: T148 carries T167's resource-outcome qualification | §1 (annex binding) |
| Ledger | §18.1 records the closure ledger and what remains open | §18.1 |
| Editorial | Title, date and status | Header, §1 |

## Edits

### A.36.1 title and date

Was:

````text
# UPMS Architecture Manual (Review Candidate 6.25)

Nov 6, 2026 ·
````

Now:

````text
# UPMS Architecture Manual (Review Candidate 6.26)

Nov 7, 2026 ·
````

### A.36.2 status

Was:

````text
**Status: proposed D3 architecture, review candidate 6.25; not accepted-current and not implementation-qualified.** Core 6.21 with its retrieval-and-scale annex and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`).
````

Now:

````text
**Status: proposed D3 architecture, review candidate 6.26; not accepted-current and not implementation-qualified.** Core 6.25 with the retrieval-and-scale annex of 6.21 and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`).
````

### A.36.3 §1 chronology moved (R-20 item 9, D-85)

Was:

````text
**Revision 6.18 and its files.** Revision 6.18, at the product owner's request "Start drafting" (5 November 2026), answers the SERIOUS CHALLENGE that core 6.17 has no governed design for memory beyond its pilot envelope (owner decision D-101). It adds the retrieval-and-scale annex, opens a D2 parent for retrieval (§1.4), and points §§4.3, 10, 12.4, 14, 15, 16 and 18 to the annex; every other rule of core 6.17 is kept (change history A.28). **Revision 6.19** repairs the Codex review of 6.18 (NO-PASS, `UPMS_Candidate_6_18_Independent_Review.md`), under the owner's delegation of the review cycle: the repairs are in the annex, D1 1.20 and D2 1.1, and the core changes only in its version references (change history A.29). **Revision 6.20** repairs the Codex review of 6.19 (`UPMS_Candidate_6_19_Independent_Review.md`: PASS for D1 1.18, NO-PASS for D2 1.1 and this core): the repairs are in D2 1.2 and the annex, D1 1.20 is editorial, and the core again changes only in its version references (change history A.30). **Revision 6.21** repairs the Codex review of 6.20 (`UPMS_Candidate_6_20_Independent_Review.md`: PASS for D1 1.19, NO-PASS for D2 1.2 and this core): the repairs are in D2 1.3 and annex T167, D1 1.20 is editorial, and the core changes only in its version references and review records (change history A.31). **Revision 6.22**, at the owner's decision D-133 (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`), answers SERIOUS CHALLENGE SC-P6-01 (`UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06_Revision_2.md`): the per-input context allocation of §10.4 and §14.2 cannot be realized through a runtime that does not expose its context assembly, as Gate 0 probe P-6 showed for Codex. It splits §10.4 into an **assembled mode**, which keeps 6.21's allocation, and a **tool-mediated mode**, with a weaker, stated guarantee and a procedure for exposing memory economically; it binds a mode per runtime (§14.1, §14.2), adds T169 to T173 and records D-121 to D-133 (§18.2). The annexes are unchanged; D2 1.8 carries the measurement (change history A.32, `UPMS_Architecture_Manual_Candidate_6_22_Change_History.md`). **Revision 6.23** repairs the Codex review of 6.22 (`UPMS_Candidate_6_22_Independent_Review.md`, NO-PASS): a control envelope and a defined response at budget exhaustion (SC622-01), availability rather than window identity for reuse (F622-01), and assembled-mode qualification that P-11 does not yet meet (F622-02); D2 1.9 carries the measurement repairs (change history A.33, `UPMS_Architecture_Manual_Candidate_6_23_Change_History.md`). **Revision 6.24** repairs the Codex review of 6.23 (`UPMS_Candidate_6_23_Independent_Review.md`, NO-PASS, SC623-01): the task budget bounds the **content** UPMS releases; control envelopes are additional, bounded per response and measured, and no hard bound on total release is claimed. This is the author's choice between the two coherent options that review named, within D-133 (b), for the owner to confirm at ratification; D2 1.10 reconciles its quantities (change history A.34, `UPMS_Architecture_Manual_Candidate_6_24_Change_History.md`). **Revision 6.25** corrects §14.2's summary of the task bound (F624-01 of `UPMS_Candidate_6_24_Independent_Review.md`) and cites D2 1.11, which states the unit of every size (change history A.35, `UPMS_Architecture_Manual_Candidate_6_25_Change_History.md`). The review package (D-56) is:
````

Now:

````text
**Revisions 6.18 to 6.25** are recounted in `UPMS_Architecture_Manual_Core_Chronology_6_18_to_6_25.md`, which keeps the paragraph that stood here in 6.25 verbatim (D-85: the core's drafting history is cut to bindings); their edits are in change histories A.28 to A.35, `UPMS_Architecture_Manual_Candidate_6_18_Change_History.md` to `UPMS_Architecture_Manual_Candidate_6_25_Change_History.md`. **Revision 6.26**, under the owner's delegation of regular decisions (D-147), disposes of the residual findings that the closure ledger of core 6.25 (`UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md`) and the item-level closure of R-19 and R-20 (`UPMS_R19_R20_Item_Closure_Astra.md`) left to D3: it moves the drafting chronology out of §1 and §18.3, binds the checking and Slice 4 annexes by hash, cites the back-end invariants in §4.4 instead of restating them, records the remaining simplification dispositions (§18.3), and takes retrieval annex 6.26, whose T148 carries T167's resource-outcome qualification (F621-01); it changes no rule (change history A.36, `UPMS_Architecture_Manual_Candidate_6_26_Change_History.md`). The review package (D-56) is:
````

### A.36.4 retrieval annex 6.26

Was:

````text
- the **retrieval-and-scale annex** (`UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md`):
````

Now:

````text
- the **retrieval-and-scale annex** (`UPMS_Architecture_Manual_Review_Candidate_6_26_Annex_Retrieval_Scale.md`, revision 6.26 of the annex of 6.21, changed only in T148):
````

### A.36.5 checking annex bound by hash (R-20 item 8)

Was:

````text
- the **checking annex** (`UPMS_Architecture_Manual_Review_Candidate_6_3_Annex_Checking.md`): §5.7, §5.8, the concept-level parts of §5.9, §9.7, §9.8, §9.12 and deferred channel assessment, reviewed before Gate 3;
````

Now:

````text
- the **checking annex** (`UPMS_Architecture_Manual_Review_Candidate_6_3_Annex_Checking.md`, SHA-256 `e507f9bb72f018e48fe0582ac8a4b22d8a5b8175d787c57a268db2a1de127e51`): §5.7, §5.8, the concept-level parts of §5.9, §9.7, §9.8, §9.12 and deferred channel assessment, a proposal reviewed before Gate 3; this binding identifies it and does not ratify it;
````

### A.36.6 Slice 4 annex bound by hash (R-20 item 8)

Was:

````text
- the **Slice 4 annex** (`UPMS_Architecture_Manual_Review_Candidate_6_3_Annex_Slice_4.md`): consolidation and maintenance cost, reviewed before Gate 4;
````

Now:

````text
- the **Slice 4 annex** (`UPMS_Architecture_Manual_Review_Candidate_6_3_Annex_Slice_4.md`, SHA-256 `f328d51e4e1422cf603b2059fcb9795e01720832ea858d32df34b2fe6bd5c5c7`): consolidation and maintenance cost, a proposal reviewed before Gate 4; this binding identifies it and does not ratify it;
````

### A.36.7 annex note

Was:

````text
The checking and Slice 4 annexes of 6.3, the mathematics annex of 6.4 and the anonymous-review annex of 6.7 are unchanged by this revision and remain part of it; the retrieval-and-scale annex is new in it.
````

Now:

````text
The checking and Slice 4 annexes of 6.3, the mathematics annex of 6.4 and the anonymous-review annex of 6.7 are unchanged by this revision and remain part of it; the retrieval-and-scale annex is revision 6.26, changed only in T148.
````

### A.36.8 §4.4 cites the invariants (R-20 item 7b)

Was:

````text
**Back-end invariants a front end relies on** are TE-01 to TE-15 (§15), realized as follows:
- modality and act state survive every rendering (§6.1, §10.3);
- every objection in the applicable set of a decision (D1 F-6) that D1 F-7 selects appears with every projection of that decision, whatever its handling, mode or archive state (§9.9);
- a front end may widen the applicable set for its views; no front end narrows it;
- anonymous objections are recorded with their mode at each time, so a front end can apply D-36 and an auditor can check that it did; the back end itself refuses no decision because of an objection, anonymous sessions submit no judgments, and an anonymous objection marks routes challenged like any objection while changing no assessment (§5.11, D1 F-8, D-37, D-64, D-98);
- history is append-only, and "as held then" is answerable (§9.9);
- discovery links, views, flags, recommendations and source assessments are never support.


````

Now:

````text
**Back-end invariants a front end relies on** are TE-01 to TE-14 and SE1 (§15). Objection semantics are owned by D1 F-3 to F-8; their back-end realization is specified in §§5.11, 6.9 and 9.9 (R-20 item 7b: the list that stood here restated those owners).


````

### A.36.9 §18.1 findings row

Was:

````text
| Codex review findings | Each finding of the Codex reviews of the proposal and of candidates 6.4 to 6.8 and 6.12 to 6.16, of the 6.11 cross-check and of the Gemini-family reviews of 6.9 to 6.11, checked against this body text; their identifiers and dispositions are in those reviews' ledgers, indexed in change history A.27. The author's change histories are the author's view only, and a finding closes only when the operative text resolves it |
````

Now:

````text
| Codex review findings | Each finding of the Codex reviews of the proposal and of candidates 6.4 to 6.8 and 6.12 to 6.16, of the 6.11 cross-check and of the Gemini-family reviews of 6.9 to 6.11, checked against this body text; their identifiers and dispositions are in those reviews' ledgers, indexed in change history A.27. The author's change histories are the author's view only, and a finding closes only when the operative text resolves it. **Ledgered** against core 6.25 by a reviewer outside the Claude family (`UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md`): of 246 identifiers, seven were open. R-19 is since closed item by item (`UPMS_R19_R20_Item_Closure_Astra.md`); revision 6.26 disposes of R-20's residue (§18.3) and of F621-01; TE-R11, TE-R17, V4-12 and V4-15 remain open as deferred scope awaiting the owner |
````

### A.36.10 §18.3 chronology moved and dispositions recorded (R-20 items 8, 9, S8, S10)

Was:

````text
Revision 6.18 answers the SERIOUS CHALLENGE recorded with D-101 to D-116 (their record §3, as corrected by the D-117 to D-120 record §3): core 6.17 had no governed design for memory beyond its pilot envelope. The answer is the retrieval-and-scale annex with D1 1.20 §16 and D2 candidate 1.3; change histories A.28 and A.29 map it; A.29 to A.31 also map the repairs of the Codex reviews of 6.18 to 6.20. The repairs of earlier revisions are mapped in their change histories, indexed in A.27. Each repair is the author's and needs an independent check.

Revision 6.22 answers SERIOUS CHALLENGE SC-P6-01, raised by the author from Gate 0 probe P-6 and sustained by the Codex reviews of the Gate 0 packages 1.7 and 1.8: the per-input allocation cannot be realized through a runtime whose context assembly is private. The answer is the mode split of §10.4, chosen by the owner (D-133); the option the challenge's revision 2 called D (hook-bounded release through Codex hooks) is not adopted, since tool-mediated mode needs no hooks and the hooks could not be shown authoritative (F-G0-65). Revision 6.23 repairs the Codex review of 6.22 (SC622-01, F622-01, F622-02; with SC-D218-01 and F-D218-01 in D2 1.9). Revision 6.24 repairs the review of 6.23 (SC623-01; SC-D219-01 in D2 1.10), and revision 6.25 the review of 6.24 (F624-01; SC-D2110-01 in D2 1.11).
````

Now:

````text
Revision 6.18 answered the SERIOUS CHALLENGE recorded with D-101 (the retrieval-and-scale annex with D1 1.20 §16 and the D2 retrieval method), and revision 6.22 answered SC-P6-01 (the mode split of §10.4, D-133); both accounts, and those of the repairs of revisions 6.19 to 6.25, are in `UPMS_Architecture_Manual_Core_Chronology_6_18_to_6_25.md` (D-85). Each repair is the author's and needs an independent check.

**Simplification dispositions (R-20 of the 6.1 review; the 6.2 review §3.7).** Decided as regular D3 matters in revision 6.26 (D-147), each from the item-level closure (`UPMS_R19_R20_Item_Closure_Astra.md`):
- **Item 7b:** §4.4 cites TE-01 to TE-14, SE1 and D1 F-3 to F-8 instead of restating them.
- **Item 8:** the checking and Slice 4 annexes are bound by hash (§1) and remain proposals reviewed before Gate 3 and Gate 4. The record-level language and retrieval contracts of §5.9 and the deterministic projection, assembly and routing contracts of §10.5 that earlier slices require stay in the core; concept-level language processing stays in the checking annex, and consolidation and model-maintenance economics in the Slice 4 annex. The further relocation of early-slice contracts proposed in the 6.2 review §3.7 items 1 and 2 is declined, since Slice 1a-core needs scoped lexical and hybrid recall across pilot languages and overview projections (§16).
- **Item 9:** the drafting chronology of §1 and §18.3 is moved to its companion (D-85).
- **6.2 review §3.7 item 8 (S8):** further compression of §9.3 solely to meet the historical word estimate is declined. Section 9.3 owns epoch advancement, assessment ancestry and commit and read freshness; §§6.2 and 7.6 are lifecycle and ruleset summaries. Only literal duplication may be removed.
- **6.2 review §3.7 item 10 (S10):** wholesale removal of §12.4's completion-reporting contract is declined. Its operational requirements stay with the lifecycle owner, and D2 and DL2 of §15 stay as acceptance summaries; any deduplication waits until every operational requirement has an explicit surviving owner.
````
