# UPMS D4 Specification, Change Map (Candidate 0.53 → 0.54)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.54 repairs Astra's independent round four (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_4_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.53, the edits give 0.54 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53.md` | `db1e2829fe70044c13ed61ca3c5ebe72c009c3481d36a893091bdff562a50d90` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_54.md` | `5d96a60793650ffde6d78aa37b1d9a4580bbdc7bea6f7bf61e4c8d792e997a3f` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-I11AR4-01 | §10.3 step 9 states the oversized-group cut and its consequences (R-35) |
| F-I11AR4-01 | Next calls carry the caller's `task_ref`; the recovery judges the remaining allowance first |
| F-I11AR4-02 | The escalation takes §10.6's form, with an `approval_ref` the owner approves by `upms approve` (§20). The implementation's gap, a notice without `approval_ref` until increment 16 builds §20's command, is the implementation's to state |
| F-I11AR4-04 | `content_parts` follows the texts sent; refusals carry no structure fields |
| F-I11AR4-05 | A corrected map for 0.52 → 0.53 is published as a new file; this map quotes every passage exactly |

F-I11AR4-03 is the evidence's (evidence 1.56); P52-7's residual §14 summary is D2's (D2 1.14).

## Edits

### 0.54.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.53

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.54

````

### 0.54.2 kind: revision 0.54

Was:

````text
It is bound with core candidate 6.30, D2 candidate 1.13 and evidence candidate 1.55. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53_Change_History.md`.
````

Now:

````text
**Revision 0.54** repairs Astra's independent round four (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_4_Astra_Review.md`, NO-PASS):
- a window states its oversized-key-group cut (SC-I11AR4-01, reading R-35);
- every next call a `search` answer offers carries the caller's `task_ref`, and the recovery judges the remaining allowance first (F-I11AR4-01);
- the owner's escalation takes §10.6's form (F-I11AR4-02);
- `content_parts` follows the texts sent, and refusals carry no structure fields (F-I11AR4-04).

It is bound with core candidate 6.30, D2 candidate 1.14 and evidence candidate 1.56. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_54_Change_History.md`; for 0.53, read `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53_Change_History_Corrected.md`, which replays byte for byte (F-I11AR4-05).
````

### 0.54.3 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_56.md` (the acceptance evidence)
````

### 0.54.4 parents

Was:

````text
 **For revision 0.53:** core candidate 6.30 and D2 candidate 1.13, in place of D2 1.12; this revision is conditional on their ratification.
````

Now:

````text
 **For revision 0.53:** core candidate 6.30 and D2 candidate 1.13, in place of D2 1.12; this revision is conditional on their ratification. **For revision 0.54:** D2 candidate 1.14 in place of 1.13.
````

### 0.54.5 how to read

Was:

````text
"D2 §n" D2 1.11 (D2 candidate 1.13 for
````

Now:

````text
"D2 §n" D2 1.11 (D2 candidate 1.14 for
````

### 0.54.6 §10.3 step 9 oversized group

Was:

````text
it releases at most the candidate cap and is cut only at a key group's end.
````

Now:

````text
it releases at most the candidate cap and is cut only at a key group's end, except that a single key group with more candidates than the cap is cut inside it, after the cap's first candidates in key order. That window's continuation resumes inside the group, so the group's later renderings are decided without their source; one that matches only in copied text is then released labeled `rendering_insertion`, without ranges (reading R-35).
````

### 0.54.7 §10.3 step 9 next calls

Was:

````text
   - A **page of a window** is one response of that window's items, paged by its continuation tokens. Every page of a window runs the window again and must reproduce it.

````

Now:

````text
   - A **page of a window** is one response of that window's items, paged by its continuation tokens. Every page of a window runs the window again and must reproduce it.
   - **Next calls keep the task.** Every next call a `search` answer offers (a continuation, a re-issue or the recovery of §10.10) carries the request's `task_ref` when it has one, so following it draws on the same task allowance (F-I11AR4-01).

````

### 0.54.8 §10.10 envelope structure fields

Was:

````text
Every `search` envelope, an envelope-only one included, states `sizes.structure_ref` and `bounds.structure_limit`.
````

Now:

````text
Every `search` envelope but a refusal's, an envelope-only one included, states `sizes.structure_ref` and `bounds.structure_limit`. A refusal is decided before any answer is assembled, so it has no structure part. `content_parts` names the content texts whenever any are sent: a `search` answer with structure and no memory text sends both (F-I11AR4-04).
````

### 0.54.9 §10.10 recovery order

Was:

````text
  - It re-issues the plan by `plan_ref` with `page_size: 1`.
  - Where the one-item page's memory text or structure is over the class's limits, the call names the smallest class whose limits hold both. Where no class does, nothing is offered.
  - Where the class's limits hold the page but `max_content` does not, the call re-issues at the same class and carries no `max_content`, since `max_content` is delivery context. Where only the remaining task allowance keeps it out, the call is the owner's escalation (§10.6).

````

Now:

````text
  - The bounds are judged together, the remaining task allowance first. Where it cannot hold the one-item page's `C_ref + G_ref`, the call is the owner's escalation of §10.6, whatever else keeps the page out: `escalate` by `owner_direct_entry`, with the `approval_ref` the owner approves by direct entry (`upms approve`, §20).
  - Otherwise it re-issues the plan by `plan_ref` with `page_size: 1` and the request's `task_ref`. Where the one-item page's memory text or structure is over the class's limits, the call names the smallest class whose limits hold both; where no class does, nothing is offered.
  - Where the class's limits hold the page but `max_content` does not, the call re-issues at the same class and carries no `max_content`, since `max_content` is delivery context.

````

### 0.54.10 §16 terminal task

Was:

````text
its last page's one next call re-issues the plan by `plan_ref` from the first window,
````

Now:

````text
its last page's one next call re-issues the plan by `plan_ref`, with the request's `task_ref`, from the first window,
````

### 0.54.11 §24 R-35

Was:

````text

| R-34 |
````

Now:

````text

| R-35 | A key group with more candidates than the cap is cut inside it; its continuation resumes inside the group, and its later renderings are decided without their source | I-207's R5-5, accepted in direction by D-190: keeping the whole group would exceed the cap, and no smaller window can hold it. SC-I11AR4-01 found the exception missing from 0.53's window definition | A group-preserving rule for oversized groups, such as a window that may exceed the cap by one group |
| R-34 |
````
