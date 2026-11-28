# UPMS Architecture Manual, Change History A.40 (Candidate 6.29 → 6.30)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 6.30 realizes owner decisions D-186 and D-188 (`UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md`) at D3. It answers SERIOUS CHALLENGE SC-P52-01 of the Claude review `UPMS_D4_0_52_D2_1_12_Evidence_1_54_Claude_Review.md` (not independent), which found that D4 0.52 and D2 1.12 added a third part to the response without the core. Annexes 6.28 and 6.7 are unchanged. Each replaced passage is quoted verbatim; applied in order to 6.29, the edits give 6.30 byte for byte.

## Dispositions

| Item | Disposition | Where |
| --- | --- | --- |
| **SC-P52-01** | A response may have a structure part beside its content: no memory text, bounded per class and per scope covered, charged with the content to the task budget's returned-context component, recorded in the release accounting. The envelope keeps status, sizes, summary counts, the cut statement, the cheapest next call and the scope statement | §10.4.2 items 2, 7; §14.2; T169 |
| **Charging the structure to the task budget** | Proposed by the author (Claude), not decided by D-186, which put the structure "in a bounded part of their own, outside the content limit". It keeps the per-task bound on what a task releases besides envelopes; the owner's ratification decides it | §10.4.2 item 2; §14.2 |
| **SC-D186R-A** (Claude review of 11a's realization) | The structure limit grows by 600 reference units per further scope, since each scope adds its watermarks, identity and coverage entries | §14.2 |
| **D1 F-46.2** | Every read of records states "results cover only records you may read" in its envelope, so an envelope-only answer states it too | §10.4.2 item 2; T169 |
| **D-188** | The work budget bounds each build of a response, the query embedding included | §14.2 |

**Predecessor tensions:** A.37's assessments, as A.38 corrected them, stand unchanged (assessed by Claude, AI, Opus 5.5; proposed until acceptance).

| Input | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_Architecture_Manual_Review_Candidate_6_30.md` | `2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7` |

## Edits

### A.40.1 title

Was:

````text
# UPMS Architecture Manual (Review Candidate 6.29)

````

Now:

````text
# UPMS Architecture Manual (Review Candidate 6.30)

````

### A.40.2 date

Was:

````text
Nov 15, 2026 · drafted by Claude (AI, Opus 5.5)
````

Now:

````text
Nov 28, 2026 · drafted by Claude (AI, Opus 5.5)
````

### A.40.3 status

Was:

````text
**Status: proposed D3 architecture, review candidate 6.29; not accepted-current and not implementation-qualified.** Core 6.26 with the retrieval-and-scale annex of 6.26 and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md`).
````

Now:

````text
**Status: proposed D3 architecture, review candidate 6.30; not accepted-current and not implementation-qualified.** Core 6.29 with retrieval-and-scale annex 6.28 and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md`).
````

### A.40.4 revision 6.30

Was:

````text
Its edits are in change history A.39 (`UPMS_Architecture_Manual_Candidate_6_29_Change_History.md`).
````

Now:

````text
Its edits are in change history A.39 (`UPMS_Architecture_Manual_Candidate_6_29_Change_History.md`). **Revision 6.30** realizes owner decisions D-186 and D-188 (`UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md`) at D3, answering SERIOUS CHALLENGE SC-P52-01 of the Claude review `UPMS_D4_0_52_D2_1_12_Evidence_1_54_Claude_Review.md`:
- a response whose identities, counts and coverage do not fit the control envelope sends them as a bounded **structure part** beside its content (§10.4.2 items 2 and 7, §14.2, T169);
- the envelope of every read of records states the scope statement of D1 F-46.2;
- the work budget applies to each build of a response, the query embedding included (§14.2).

Its edits are in change history A.40 (`UPMS_Architecture_Manual_Candidate_6_30_Change_History.md`).
````

### A.40.5 §10.4.2 item 2

Was:

````text
2. **Bounds.** Every response has two parts. Its **content** (memory text: excerpts, renderings, evidence, previews, key offers, result records) is at most the smallest of its consequence class's per-response limit (D2 §7.3), the limit the agent asks for in the call, and what remains of the task budget's returned-context component (annex R9), which therefore bounds the content released over a task. Its **control envelope** (status, error codes, identities, counts and coverage, the cut statement, a continuation and the cheapest call that would obtain the rest) carries no memory text, is at most a profile size (§14.2), is not charged to the task's content allowance, and is always sent, so that a limitation is stated even when no content fits (D1 F-46). Both parts are recorded in the release accounting; the envelopes' total grows with the number of calls and is measured, not capped (item 7). When the content allowance is zero, because the task budget is spent or the agent asked for less than any item needs, the response is the envelope alone, with status `budget_limited`, the counts and the cheapest way forward (a narrower request, a smaller layer, or escalation, annex R9 item 3);
````

Now:

````text
2. **Bounds.** Every response has a **control envelope** and, when it returns memory, **content**; a response whose identities, counts and coverage do not fit the envelope also has a **structure part** (D-186).
   - Its **content** (memory text: excerpts, renderings, evidence, previews, key offers, result records) is at most the smallest of its consequence class's per-response limit (D2 §7.3) and the limit the agent asks for in the call.
   - Its **structure part** is sent with the content and carries no memory text. It holds the identities, counts and coverage, the cut statement and the continuation. It is at most a profile size per consequence class, which grows with the number of scopes the response covers (§14.2).
   - Content and structure together are at most what remains of the task budget's returned-context component (annex R9), which therefore bounds the content and structure released over a task (D2 1.13 §7.3).
   - Its **control envelope** carries no memory text: status, error codes, sizes and bounds, summary counts, the cut statement, the cheapest call that would obtain the rest, and, for a read of records (every read but `explain_access`, which reports the reader's own rights), the scope statement "results cover only records you may read". It is at most a profile size (§14.2), is not charged to the task's allowance, and is always sent, so that a limitation is stated even when no content fits (D1 F-46).
   - All three parts are recorded in the release accounting; the envelopes' total grows with the number of calls and is measured, not capped (item 7).
   - When the allowance is zero, because the task budget is spent or the agent asked for less than any item needs, the response is the envelope alone, with status `budget_limited`, the counts, the scope statement for a read of records and the cheapest way forward (a narrower request, a smaller layer, a re-issue at a larger class, or escalation, annex R9 item 3);
````

### A.40.6 §10.4.2 item 7

Was:

````text
7. **What the guarantee does not cover.** The guarantee bounds **content**: per response, and per task through the task budget.
````

Now:

````text
7. **What the guarantee does not cover.** The guarantee bounds **content** per response, the **structure part** per response, and both together per task through the task budget.
````

### A.40.7 §14.2 query limits

Was:

````text
| Query and graph limits | 200 candidates, 30 returned items, 3 hops or 1,000 visited nodes, 2 s work budget; truncation explicit |
````

Now:

````text
| Query and graph limits | 200 candidates, 30 returned items, 3 hops or 1,000 visited nodes, 2 s work budget; truncation explicit. The work budget bounds each build of a response, the query embedding included, so a response assembled again after a failed release check spends one budget per build (D-188) |
````

### A.40.8 §14.2 context allocation

Was:

````text
**Tool-mediated mode:** each response's content within its class's per-response limit (D2 §7.3) in reference units, plus a control envelope ≤ 256 reference units (initial default); the task budget's returned-context component bounds the **content** released per task (annex R9);
````

Now:

````text
**Tool-mediated mode:** each response's content within its class's per-response limit (D2 §7.3) in reference units; its structure part within its class's structure limit (initial defaults: orientation 2,500, recall 6,000, explanation and decision basis 12,000 reference units, each plus 600 per further scope the response covers); plus a control envelope ≤ 256 reference units (initial default); the task budget's returned-context component bounds the **content and structure** released per task (annex R9);
````

### A.40.9 T169

Was:

````text
the content is within the smallest bound and the control envelope within its size, both counted in reference units; at a zero allowance the response is the envelope alone with `budget_limited`, counts and the cheapest way forward,
````

Now:

````text
the content is within the smallest bound, the structure part within its class's structure limit and the control envelope within its size, all counted in reference units; every read of records states the scope statement in its envelope; at a zero allowance the response is the envelope alone with `budget_limited`, counts, the scope statement for a read of records and the cheapest way forward,
````

### A.40.10 T169 over a task

Was:

````text
the content released never exceeds the task's allowance, no envelope carries memory text, and the release accounting equals the sum of every content part, envelope and push |
````

Now:

````text
the content and structure released never exceed the task's allowance, no envelope or structure part carries memory text, and the release accounting equals the sum of every content part, structure part, envelope and push |
````
