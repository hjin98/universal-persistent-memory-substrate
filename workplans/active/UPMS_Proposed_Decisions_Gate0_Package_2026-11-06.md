# UPMS Proposed Owner Decision on Inspection Surfaces Needed by Slice 1a-core, 6 November 2026 (D-123, proposed)

6 November 2026 · proposed by Claude (AI, Opus 5.5) · **not decided**: awaiting the product owner

**This is a proposal, not a decision.** The Codex review of the Gate 0 specification package 0.1 (`UPMS_Gate0_Specification_0_1_Independent_Review.md`, SHA-256 `37a556a1c69315058f8087031474aab660af4a366ca091982c48e23aaa3b7aee`) raised SC-G0-01: D1 1.20 §11 marks some product inspectability surfaces as beyond the requested deliverable, the ratification of D1 1.20 and core 6.21 (its §3) says such surfaces "are not accepted by this record", yet core 6.21 requires three of them in behavior that Slice 1a-core must pass. The author cannot accept product scope on the owner's behalf (core §17.2: "Technical review cannot accept any of these on the owner's behalf").

## 1. The conflict

| Marked surface (D1 1.20 §11) | Where Slice 1a-core needs it |
| --- | --- |
| "the restore coverage line (D-65)" | Core §12.4: "every coverage line and every 'as held then' read that the gap could affect says 'records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing (restore ⟨id⟩)'"; T13 (Slice 1a-core) |
| "decision status (`reported`, `recorded`, `validated` awaiting signatures or complete) with its labels and late-objection delta" | Core §6.9 renders every decision "with its status"; CO1 and T55 (Slice 1a-core) show decisions as coordination records "with status and author rather than as in force" |
| "the 'cites a withdrawn record' label (D-83)" | Core §6.9 check 1, which applies to every decision |

## 2. Proposed decision

| ID | Proposed decision |
| --- | --- |
| **D-123** | **Accept, for Slice 1a-core and later slices, the three marked surfaces this slice's required behavior uses:** the restore coverage line (D-65); decision status limited to `reported` and `recorded` with their labels (the `validated` states, signatures and the late-objection delta stay unaccepted until the slice that introduces them); and the "cites a withdrawn record" label (D-83). Every other surface D1 1.20 §11 marks beyond the requested deliverable stays unaccepted. |

**Why the author recommends it.** Without it, Slice 1a-core cannot both pass T13, CO1 and T55 and stay within the accepted deliverable. The three surfaces are small, deterministic and already specified by the ratified core; accepting them adds no new mechanism. The alternative, a D3 revision removing them from Slice 1a-core's required behavior, would weaken restore honesty and decision presentation that the owner asked for elsewhere (D-65, D-83).

## 3. What this record does not do

It decides nothing and changes no ratified text. If the owner accepts D-123, a decision record binds it; the D4 specification already marks the three surfaces as built only once D-123 is decided.
