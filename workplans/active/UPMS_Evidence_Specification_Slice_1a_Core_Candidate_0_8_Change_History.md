# UPMS Evidence Specification, Slice 1a-core, Change History (Candidate 0.7 → 0.8)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.8 repairs the Codex review of 0.7 (`UPMS_Gate0_Specification_0_7_Independent_Review.md`, NO-PASS for this text). The D4 specification and the profile stay at revision 0.7. Each replaced passage is quoted verbatim; applied in order to 0.7, the edits give 0.8 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_7.md` | `8ea9a02a038644af6dc402701ddc24b79a8436633f3a3493489f0587d4c48c24` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_8.md` | `f189ef909a2846e2c8132d9e493889186253917778758e61af7e1f81a877f658` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-30 | RETRY-1 (e) injects the release failure and missing or expired allocations while returning an established void and committed result, and checks that the stored outcome and structured result survive | RETRY-1 |
| F-G0-31 | BULK-1 adds independent fixtures for each condition and both sides of the 100-unit boundary, with classifier mutants | BULK-1 |

## Edits

### E.8.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 0.7
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 0.8
````

### E.8.2 Kind

Was:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revisions 0.2 to 0.6 repaired the Codex reviews of 0.1 to 0.5; revision 0.7 repairs the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_7_Change_History.md`.
````

Now:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; revision 0.8 repairs the Codex review of 0.7 (`UPMS_Gate0_Specification_0_7_Independent_Review.md`, NO-PASS for this text), whose findings concern only this text. Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_8_Change_History.md`.
````

### E.8.3 BULK-1 boundaries (F-G0-31)

Was:

````text
| BULK-1 | Core §14.2 bulk delay, core §7.3.6 | With the controllable clock: confirm a plan-selected deletion of 1,000 event revisions; retry the confirmation and restart `upmsd` before one hour; cancel a second such deletion at 30 minutes; let a third reach `execute_at` after a new record matching its plan was committed; let a fourth reach `execute_at` unchanged; confirm an explicit deletion of 3 revisions | The first stays `scheduled` and serves its targets until `execute_at`, with no barrier or purge before it, whatever the retries and restart; the second ends `cancelled` and deletes nothing; the third ends `cancelled` with `preview_changed` and a fresh preview, deleting nothing; the fourth commits its barrier at `execute_at` and proceeds; the explicit three-revision deletion proceeds at confirmation | Committing the barrier at confirmation for a bulk deletion; executing early after a restart |
````

Now:

````text
| BULK-1 | Core §14.2 bulk delay, core §7.3.6 | With the controllable clock: confirm a plan-selected deletion of 1,000 event revisions; retry the confirmation and restart `upmsd` before one hour; cancel a second such deletion at 30 minutes; let a third reach `execute_at` after a new record matching its plan was committed; let a fourth reach `execute_at` unchanged; confirm an explicit deletion of 3 revisions. **Classification boundaries**, each confirmed separately: a plan-selected deletion matching only 3 revisions of a larger scope; explicit partial-scope deletions of exactly 100 and of 101 units; an explicit deletion of every unit of a scope holding 5 units (whole scope, below the size threshold); an explicit partial-scope deletion of 5 units | The first stays `scheduled` and serves its targets until `execute_at`, with no barrier or purge before it, whatever the retries and restart; the second ends `cancelled` and deletes nothing; the third ends `cancelled` with `preview_changed` and a fresh preview, deleting nothing; the fourth commits its barrier at `execute_at` and proceeds; the explicit three-revision deletion proceeds at confirmation. Of the boundary fixtures, the 3-revision plan-selected deletion, the 101-unit deletion and the whole-scope deletion are each `scheduled`, cancellable and not executed before `execute_at`; the 100-unit and 5-unit explicit partial-scope deletions proceed at confirmation | Committing the barrier at confirmation for a bulk deletion; executing early after a restart; a classifier that omits any one of the three conditions (plan selection, size, whole scope); a size threshold of `≥ 100` instead of `> 100` |
````

### E.8.4 RETRY-1 delivery failure (F-G0-30)

Was:

````text
| RETRY-1 | Core §4.3, D4 §6.2 | Retry, with the same `request_id` and logical arguments, (a) a decided `delete_confirm` (voided with a fresh preview) and a decided `record_coordination` after their allocation expired and under a new assembly's allocation; (b) a logged operation still `pending`, likewise; (c) both decided requests after a restore, with the result record surviving and with it missing; (d) the same request with a changed logical argument | (a) and (c) return the original outcome and result identities, delivered under the new allocation with current eligibility and pagination, or the receipt with the record listed as missing since restore; no duplicate effect; no `idempotency_conflict`; the delivered size is drawn from the new allocation; (b) returns `pending` under the new allocation; (d) returns `idempotency_conflict` | Including `allocation_ref` in the logical-argument digest; a delivery failure that changes the recorded outcome |
````

Now:

````text
| RETRY-1 | Core §4.3, D4 §6.2 | Retry, with the same `request_id` and logical arguments, (a) a decided `delete_confirm` (voided with a fresh preview) and a decided `record_coordination` after their allocation expired and under a new assembly's allocation; (b) a logged operation still `pending`, likewise; (c) both decided requests after a restore, with the result record surviving and with it missing; (d) the same request with a changed logical argument; **(e) delivery failure of an established result**: for a decided `delete_confirm` voided with a fresh preview and for a committed `record_coordination`, retry under a valid new allocation with `release.before_commit` making the release-record commit fail, then retry with a missing `allocation_ref` and with an expired one, then retry normally | (a) and (c) return the original outcome and result identities, delivered under the new allocation with current eligibility and pagination, or the receipt with the record listed as missing since restore; no duplicate effect; no `idempotency_conflict`; the delivered size is drawn from the new allocation; (b) returns `pending` under the new allocation; (d) returns `idempotency_conflict`; (e) the failed delivery returns `release_unavailable` with the failpoint shown to have fired and no content written by the send owner, the missing and expired references return `allocation_required`, and after each of them the stored outcome, the result record's identity and its structured fields (the fresh preview and its confirmation-token identity; the committed record identities) are unchanged; the final normal retry returns that original result under current eligibility, drawn from its allocation, with no duplicate effect | Including `allocation_ref` in the logical-argument digest; a delivery failure that changes the recorded outcome |
````
