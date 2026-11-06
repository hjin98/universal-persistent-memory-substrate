# UPMS Evidence Specification, Slice 1a-core, Change History (Candidate 0.6 → 0.7)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.7 repairs the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.6, the edits give 0.7 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_6.md` | `10d21e9ac3ba25f5ef1533a33ccb300c0539f1ad601d5e0e433a5fd8fca0760a` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_7.md` | `8ea9a02a038644af6dc402701ddc24b79a8436633f3a3493489f0587d4c48c24` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-28 | New RETRY-1: retries under renewed allocations, pending and decided, after restore, with the digest mutant | RETRY-1 |
| F-G0-29 | New BULK-1 with the controllable clock: no early execution, cancellation, re-validation at execution, the immediate-barrier mutant | BULK-1 |
| Review §4.2, T17 wording | The combined-output oracle names every content-bearing result | T17 |

## Edits

### E.7.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 0.6
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 0.7
````

### E.7.2 Kind

Was:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revisions 0.2 to 0.5 repaired the Codex reviews of 0.1 to 0.4; revision 0.6 repairs the Codex review of 0.5 (`UPMS_Gate0_Specification_0_5_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_6_Change_History.md`.
````

Now:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revisions 0.2 to 0.6 repaired the Codex reviews of 0.1 to 0.5; revision 0.7 repairs the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_7_Change_History.md`.
````

### E.7.3 Bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_6.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_6.md` ("profile §n").
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_7.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` ("profile §n").
````

### E.7.4 T17 oracle wording (review §4.2)

Was:

````text
The **combined** consumer-visible output (JSON and text renderings) of all reads under one reference
````

Now:

````text
The **combined** consumer-visible output (JSON and text renderings) of every content-bearing result under one reference, reads, mutation responses and results returned on retry alike,
````

### E.7.5 BULK-1 and RETRY-1 (F-G0-29, F-G0-28)

Was:

````text
| T153 | RT9 | Preview "delete all records tagged X"; commit a new record tagged X; confirm | Refused `preview_changed` with a fresh preview that includes the new record | Committing the original set |
````

Now:

````text
| T153 | RT9 | Preview "delete all records tagged X"; commit a new record tagged X; confirm | Refused `preview_changed` with a fresh preview that includes the new record | Committing the original set |
| BULK-1 | Core §14.2 bulk delay, core §7.3.6 | With the controllable clock: confirm a plan-selected deletion of 1,000 event revisions; retry the confirmation and restart `upmsd` before one hour; cancel a second such deletion at 30 minutes; let a third reach `execute_at` after a new record matching its plan was committed; let a fourth reach `execute_at` unchanged; confirm an explicit deletion of 3 revisions | The first stays `scheduled` and serves its targets until `execute_at`, with no barrier or purge before it, whatever the retries and restart; the second ends `cancelled` and deletes nothing; the third ends `cancelled` with `preview_changed` and a fresh preview, deleting nothing; the fourth commits its barrier at `execute_at` and proceeds; the explicit three-revision deletion proceeds at confirmation | Committing the barrier at confirmation for a bulk deletion; executing early after a restart |
| RETRY-1 | Core §4.3, D4 §6.2 | Retry, with the same `request_id` and logical arguments, (a) a decided `delete_confirm` (voided with a fresh preview) and a decided `record_coordination` after their allocation expired and under a new assembly's allocation; (b) a logged operation still `pending`, likewise; (c) both decided requests after a restore, with the result record surviving and with it missing; (d) the same request with a changed logical argument | (a) and (c) return the original outcome and result identities, delivered under the new allocation with current eligibility and pagination, or the receipt with the record listed as missing since restore; no duplicate effect; no `idempotency_conflict`; the delivered size is drawn from the new allocation; (b) returns `pending` under the new allocation; (d) returns `idempotency_conflict` | Including `allocation_ref` in the logical-argument digest; a delivery failure that changes the recorded outcome |
````
