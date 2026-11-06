# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.7 → 0.8)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.8 resolves fifteen ambiguities (Q1 to Q15) that the author's clause-level reconciliation of the D4 specification against the evidence specification found; it changes no mechanism the Codex review of 0.7 passed. Each replaced passage is quoted verbatim; applied in order to 0.7, the edits give 0.8 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_7.md` | `efae5aa1cd5873e23400ffdd9e023fcdc9badf0cfb0d47411c902c12dd30198b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_8.md` | `9dc56c71da07d982c0cf1a2b83b4cc146ab694c187d9af98af4f8d0df5b87d15` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| Q1 §3.1 vs §3.2 worker grants | §3.1 now matches §3.2: no write grant, column-limited read | §3.1 |
| Q2 §4.4 suppression of others' records | Listed with correction, redaction and deletion | §4.4 |
| Q3 §7.3 vs §19 `manage` sessions | Direct entry only | §7.3 |
| Q4 §8.4 explicit empty declaration | One entry of kind `none` | §8.4 |
| Q5 §12.1 checks 1 and 2 without codes | `basis_invalid{reason}`; `external` recorded refused | §12.1, §18 |
| Q6 non-author supersession | Recorded as a conflict, as core §6.9 says | §12.1 |
| Q7, Q15 `deletion_cancelled` unused; late cancellation unspecified | Replaced by `deletion_too_late`; late cancellation refused | §12.6, §18 |
| Q8 undefined surfaces (`get_record`, `explain-capture`, lift and cancel tools) | Defined or replaced | §6.4, §19, §20 |
| Q9 suppression without `request_id` | Added | §12.4 |
| Q10 T163 fixture | Evidence specification only | — |
| Q11 `close_coordination` without `declarations` | Added | §12.1 |
| Q12 §10.3 vs annex T166 | An over-budget plan runs under the hard caps and returns a budget-limited answer with the estimate (D2 §7.2 item 4, annex T166); decision-basis escalation as §10.6 | §10.3 |
| Q13 T63 session binding | Evidence specification only | — |
| Q14 suppression projection | Synchronous like barrier commits | §11.2 |

## Edits

### D4.8.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.7
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.8
````

### D4.8.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.6 repaired the Codex reviews of 0.1 to 0.5; revision 0.7 repairs the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_7_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 conditional on D-123. Revision 0.8 resolves fifteen ambiguities found by the author's clause-level reconciliation against the evidence specification (Q1 to Q15 in `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_8_Change_History.md`). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_8_Change_History.md`.
````

### D4.8.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_7.md`
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_0.md`
````

### D4.8.4 Q1 worker grants

Was:

````text
workers write serving-plane tables and payload staging under a separate database role with no grant on canonical tables;
````

Now:

````text
workers write serving-plane tables and payload staging under a separate database role with no write grant on canonical tables and read access only to the canonical columns indexing needs (§3.2);
````

### D4.8.5 Q2 foreign suppression

Was:

````text
| no: correction, redaction and deletion of those need direct entry |
````

Now:

````text
| no: correction, suppression, redaction and deletion of those need direct entry |
````

### D4.8.6 Q3 manage via direct entry only

Was:

````text
from the owner by direct entry or from a session whose grant holds `manage` (none by default).
````

Now:

````text
from the owner by direct entry only; no session can hold `manage` in this slice, and no MCP tool performs them (§19).
````

### D4.8.7 Q4 explicit empty declaration

Was:

````text
an explicit empty list `[]` with `none: true` satisfies it
````

Now:

````text
an explicit empty declaration, a `declarations` list holding exactly one entry of kind `none` (§5.2), satisfies it
````

### D4.8.8 Q5 check 1 code

Was:

````text
   - **Check 1** (every decision): every basis record exists, is readable by the decider and is cited by exact revision.
````

Now:

````text
   - **Check 1** (every decision): every basis record exists, is readable by the decider and is cited by exact revision; otherwise the commit is refused with `basis_invalid{reason}`, where `reason` is `absent_or_unreadable` (one reason for both, so the refusal discloses nothing, §7.2) or `not_exact_revision`.
````

### D4.8.9 Q5 check 2 code

Was:

````text
a rendering as basis is refused. For `reported` the same finding is a label instead.
````

Now:

````text
a rendering as basis is refused with `basis_invalid{reason: interpretation}`. For `reported` the same finding is a label instead. A `recorded` decision of kind `external` is refused with `decision_kind_unsupported`.
````

### D4.8.10 Q11 close declarations

Was:

````text
`close_coordination{revision, to_status, receipt_ref?, request_id}`:
````

Now:

````text
`close_coordination{revision, to_status, receipt_ref?, declarations, request_id}`:
````

### D4.8.11 Q6 non-author supersession

Was:

````text
4. **Same-key conflicts** are computed deterministically (core §6.9) and shown wherever either record appears.
````

Now:

````text
4. **Same-key conflicts** are computed deterministically (core §6.9) and shown wherever either record appears. A `supersedes` by anyone other than the superseded record's author or a holder of `curate` is recorded as a conflict and does not supersede (core §6.9: "Only the author, or a holder of `curate` on the scope, closes or supersedes a record; any other attempt is recorded as a conflict").
````

### D4.8.12 Q7, Q15 cancellation codes

Was:

````text
| `deletion_cancelled` | A scheduled bulk deletion was cancelled, by request or because its preview changed by `execute_at` (§12.6) |
````

Now:

````text
| `deletion_too_late` | `cancel_deletion` at or after a scheduled deletion's `execute_at`; the deletion proceeds (§12.6) |
````

### D4.8.13 Q8 get_record

Was:

````text
Targeted reads (`get_record`, `expand`) read canonical state
````

Now:

````text
Targeted reads (`expand`, `get_history`) read canonical state
````

### D4.8.14 Q9 suppression request ids

Was:

````text
`suppress{target_revision}` and `lift_suppression{…}`:
````

Now:

````text
`suppress{target_revision, request_id}` and `lift_suppression{target_revision, request_id}`:
````

### D4.8.15 Q14 suppression synchronous

Was:

````text
A line whose source is corrected, deleted, redacted or suppressed is removed or regenerated before the next release (OV2, T36): the projection runs synchronously for barrier commits (§13.2), not only through the outbox.
````

Now:

````text
A line whose source is corrected, deleted, redacted or suppressed is removed or regenerated before the next release (OV2, T36): the projection runs synchronously for barrier commits (§13.2) and for suppression and its lifting, not only through the outbox.
````

### D4.8.16 Q12 over-budget plans

Was:

````text
admit if every component is within the effective budget (§10.6). Otherwise return `budget_limited` with the estimate, or, for `decision_basis`, the escalation of R9 item 3.
````

Now:

````text
admit if every component is within the effective budget (§10.6). Otherwise the plan is run under the hard caps of step 7 and returns a **budget-limited answer**: what it checked, the estimate and the unevaluated part (D2 §7.2 item 4: "returns a budget-limited answer with the estimates"; annex T166). For `decision_basis` the answer also carries the escalation of §10.6: re-issue with `escalate: true` when the estimate fits the remaining task budget, or `escalation_required{estimate, approval_ref}` when it does not, in which case the plan is not run.
````

### D4.8.17 Q15 late cancellation

Was:

````text
`cancel_deletion{deletion_id, request_id}` by the requester or by direct entry moves it to `cancelled` before `execute_at`; a cancelled deletion never executes.
````

Now:

````text
`cancel_deletion{deletion_id, request_id}` by the requester's session or by direct entry moves it to `cancelled` before `execute_at`; a cancelled deletion never executes. At or after `execute_at` the call is refused with `deletion_too_late` and the deletion proceeds, since an established barrier is never lifted (core §12.4).
````

### D4.8.18 Q8 MCP lift tool

Was:

````text
| `upms_correct`, `upms_suppress`, `upms_redact` | `correct`, `suppress`, `redact` | Within the session grant (§4.4) |
````

Now:

````text
| `upms_correct`, `upms_suppress`, `upms_lift_suppression`, `upms_redact` | `correct`, `suppress`, `lift_suppression`, `redact` | Within the session grant (§4.4) |
````

### D4.8.19 Q8 MCP cancel tool

Was:

````text
| `upms_delete_preview`, `upms_delete_confirm`, `upms_deletion_status` | `delete`, `deletion_status` | Within the session grant |
````

Now:

````text
| `upms_delete_preview`, `upms_delete_confirm`, `upms_cancel_deletion`, `upms_deletion_status` | `delete`, `cancel_deletion`, `deletion_status` | Within the session grant |
````

### D4.8.20 Q8 explain-capture

Was:

````text
`cancel-deletion`, `deletion-status`, `explain-access`,
````

Now:

````text
`cancel-deletion`, `deletion-status`, `explain-access`, `explain-capture` (the declared scope of the never-store check, §8.2),
````

### D4.8.21 errors: basis_invalid

Was:

````text
| `decision_kind_unsupported` | §12.1 |
````

Now:

````text
| `decision_kind_unsupported` | §12.1 |
| `basis_invalid{reason}` | §12.1 checks 1 and 2 |
````
