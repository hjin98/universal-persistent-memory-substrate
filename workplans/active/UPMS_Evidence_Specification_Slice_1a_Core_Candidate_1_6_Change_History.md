# UPMS Evidence Specification, Slice 1a-core, Change History (Candidate 1.5 → 1.6)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.6 repairs the Codex review of 1.5 (`UPMS_Gate0_Specification_1_5_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 1.5, the edits give 1.6 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_5.md` | `371d0b1cc0f939f0b9bc94a9c05fdbdbdc6fce438ccdc23b1ae6ce0c76aa4abc` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_6.md` | `827271d79b9c637fb41e89756a2f446a2862bec10871a934c7fb01cf1023e0a5` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-55 | W-8 asserts only refusals D4 defines: a late fresh `cancel_deletion` (`deletion_too_late`) and a stale `expected_revision` (`revision_conflict`); an exact retry of a successful cancellation returns the first result; lifting a non-suppressed item, re-cancelling and correcting a retracted revision are not asserted, since D4 defines no refusal for them | W-8 |

## Edits

### E.16.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.5
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.6
````

### E.16.2 Kind

Was:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification 0.9. Revisions 0.2 to 1.2 repaired the Codex reviews of 0.1 to 1.1; revision 1.3 repaired the Codex review of 1.2 after an adversarial verification of every Appendix B row and of the whole D4 text: §4.9 extends the cases for 74 clauses whose duties were not all exercised, §4.10 covers 36 obligations the inventory lacked, and §7 states what the clause mutation run checks and what it does not; revision 1.4 corrected three oracles found by the Codex review of 1.3; revision 1.5 corrects W-7 after the Codex review of 1.4 (`UPMS_Gate0_Specification_1_4_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_5_Change_History.md`.
````

Now:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification 0.9. Revisions 0.2 to 1.2 repaired the Codex reviews of 0.1 to 1.1; revision 1.3 repaired the Codex review of 1.2 after an adversarial verification of every Appendix B row and of the whole D4 text: §4.9 extends the cases for 74 clauses whose duties were not all exercised, §4.10 covers 36 obligations the inventory lacked, and §7 states what the clause mutation run checks and what it does not; revision 1.4 corrected three oracles found by the Codex review of 1.3; revision 1.5 corrected W-7 after the Codex review of 1.4; revision 1.6 corrects W-8 after the Codex review of 1.5 (`UPMS_Gate0_Specification_1_5_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_6_Change_History.md`.
````

### E.16.3 W-8 (F-G0-55)

Was:

````text
| W-8 | §5.2 `control` | Control transitions validated by the core | Lift a non-suppressed item; cancel a completed or cancelled deletion; correct a retracted revision → typed refusal, nothing committed. Mutant: no validation |
````

Now:

````text
| W-8 | §5.2 `control` | Control transitions validated by the core, asserted only where D4 defines the refusal | (a) A scheduled bulk deletion: a fresh `cancel_deletion` (new `request_id`) by the requester's session at or after its `execute_at` → `deletion_too_late`, the deletion proceeds and its barrier commits (D4 §12.6, §18); (b) a second scheduled bulk deletion cancelled before `execute_at`, then an exact retry of that successful call (same `request_id` and arguments) → the first result, `cancelled`, with no second control and no other effect (D4 §6.2); (c) `correct` with a stale `expected_revision` and a fresh `request_id`, by a principal that may read and correct the target → `revision_conflict` with the current revision, nothing committed (D4 §6.2). D4 defines no refusal for lifting a non-suppressed item, for cancelling a cancelled deletion under a new request before `execute_at`, or for correcting a retracted event revision (D4 §12.3 appends a replacement with `prior_revision`), so none of these is asserted either way. Mutants, one per branch: late cancellation accepted; the retry treated as a new cancellation; the revision check skipped |
````
