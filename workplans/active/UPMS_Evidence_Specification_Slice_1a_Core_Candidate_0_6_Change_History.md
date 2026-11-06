# UPMS Evidence Specification, Slice 1a-core, Change History (Candidate 0.5 → 0.6)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.6 repairs the Codex review of 0.5 (`UPMS_Gate0_Specification_0_5_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.5, the edits give 0.6 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_5.md` | `5fe13abc78f564b951f16d9895310763e2ebf2ac7b76ecbd309c27ff1a3d8909` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_6.md` | `10d21e9ac3ba25f5ef1533a33ccb300c0539f1ad601d5e0e433a5fd8fca0760a` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-25 | RL-1 (m): failure row durable, decision absent; promotion and a cut containing the row | RL-1 |
| F-G0-26 | RL-1 (l) checks the structured result record and the missing-since-restore receipt, including a `revision_conflict` whose current revision is absent | RL-1 |
| F-G0-27 | T17 and I-6 mix reads and content-bearing mutation results under one reservation, with an exhausted balance and paginated previews and offers | T17, I-6 |

## Edits

### E.6.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 0.5
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 0.6
````

### E.6.2 Kind

Was:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revisions 0.2 to 0.4 repaired the Codex reviews of 0.1 to 0.3; revision 0.5 repairs the Codex review of 0.4 (`UPMS_Gate0_Specification_0_4_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_5_Change_History.md`.
````

Now:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revisions 0.2 to 0.5 repaired the Codex reviews of 0.1 to 0.4; revision 0.6 repairs the Codex review of 0.5 (`UPMS_Gate0_Specification_0_5_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_6_Change_History.md`.
````

### E.6.3 Bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_5.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_5.md` ("profile §n").
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_6.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_6.md` ("profile §n").
````

### E.6.4 RL-1 (F-G0-25, F-G0-26)

Was:

````text
| RL-1 | Recovery log (D4 §14.2, §14.3) | (a) Stop only the log-copy service and, during it, run captures and a real recall whose release record must commit; (b) stop only the data replica; (c) cut the shared path; (d) drop the acknowledgement after a durable off-site append; (e) crash after the local append and before replication; (f) crash after both appends and before the canonical commit; (g) crash after the canonical commit and before the `commit` decision; (h) delete the local log after an off-site append; (i) report a durability failure after a complete local write; (j) tear the local tail, with and without the off-site copy holding that position; (k) make a correction's and, separately, a deletion's preconditions fail between their append and their canonical commit, and interrupt the `void` decision's replication; retry each with the same `request_id`; restore from each resulting state, including a restore from a cut taken before the voided operations | (a) log-writing operations return `pending` and are never acknowledged; captures and the recall complete and are delivered; (b) and (c) captures `replica_unavailable` and recall `release_unavailable`, nothing acknowledged or released without its copies; (d)–(j) each operation entry is decided exactly once after reconciliation, present in either authenticated copy means present, a torn tail is replaced from the off-site copy or discarded only when that copy lacks it, and nothing is acknowledged before its `commit` decision; (k) both end in durable `void` decisions with `revision_conflict` or `preview_changed`, the stored retry result is that error, and **no restore applies either voided operation**: the corrected record and the deleted record are restored as they were; in every case the canonical store and both log copies agree; **(l)** after (k), restore from a cut preceding the voided deletion's outcome in which the record that made its preview change is lost, then retry the confirmation with the same `request_id`; likewise retry a committed operation after restoring a cut preceding its commit: the voided retry returns its original `preview_changed` and deletes nothing, and the committed retry returns its original success with the original identities | Holding a canonical lock across the off-site wait; a retry after restore re-executing a terminal request; acknowledging before the `commit` decision; applying an operation entry without its decision; purging during restore before all decisions are known |
````

Now:

````text
| RL-1 | Recovery log (D4 §14.2, §14.3) | (a) Stop only the log-copy service and, during it, run captures and a real recall whose release record must commit; (b) stop only the data replica; (c) cut the shared path; (d) drop the acknowledgement after a durable off-site append; (e) crash after the local append and before replication; (f) crash after both appends and before the canonical commit; (g) crash after the canonical commit and before the `commit` decision; (h) delete the local log after an off-site append; (i) report a durability failure after a complete local write; (j) tear the local tail, with and without the off-site copy holding that position; (k) make a correction's and, separately, a deletion's preconditions fail between their append and their canonical commit, and interrupt the `void` decision's replication; retry each with the same `request_id`; restore from each resulting state, including a restore from a cut taken before the voided operations | (a) log-writing operations return `pending` and are never acknowledged; captures and the recall complete and are delivered; (b) and (c) captures `replica_unavailable` and recall `release_unavailable`, nothing acknowledged or released without its copies; (d)–(j) each operation entry is decided exactly once after reconciliation, present in either authenticated copy means present, a torn tail is replaced from the off-site copy or discarded only when that copy lacks it, and nothing is acknowledged before its `commit` decision; (k) both end in durable `void` decisions with `revision_conflict` or `preview_changed`, the stored retry result is that error, and **no restore applies either voided operation**: the corrected record and the deleted record are restored as they were; in every case the canonical store and both log copies agree; **(l)** after (k), restore from a cut preceding the voided deletion's outcome in which the record that made its preview change is lost, then retry the confirmation with the same `request_id`; likewise retry a committed operation after restoring a cut preceding its commit: the voided retry returns its original result record, structured fields included (the fresh preview and its confirmation token) or, when that record is missing since restore, its receipt with the record listed as missing, never a recomputed preview, and deletes nothing; a `revision_conflict` retry whose reported current revision is absent from the restored cut returns the receipt naming that revision as missing; the committed retry returns its original success with the original identities; **(m)** crash after the canonical failure row with outcome `void` is durable and before either log copy holds the `void` decision; restore both by promoting the data replica and from a cut containing that row: the entry is decided `void`, the original error result is returned on retry, a durable `void` decision is appended, and no deletion or correction is applied | Treating an idempotency row's presence as success; holding a canonical lock across the off-site wait; a retry after restore re-executing a terminal request; acknowledging before the `commit` decision; applying an operation entry without its decision; purging during restore before all decisions are known |
````

### E.6.5 T17 mixed (F-G0-27)

Was:

````text
| T17 | O3, O6 | Reserve allocations with `remaining_input_tokens` of 100,000, 10,000, 1,000 and none; under each, call through the real MCP tools **every agent-facing read** (`upms_search` in each class, `upms_discover`, `upms_get_context`, `upms_get_overview`, `upms_expand`, `upms_get_evidence`, `upms_get_history`, `upms_explain_access`): singly, several in sequence, and several **concurrently** under one `allocation_ref`; call a read without a reference; a long tool-schema reservation reflected in the reported remaining input; measurement without the actual tokenizer; an ancestry fan-out above the limit; a capture flood; disk at the reserve | The **combined** consumer-visible output (JSON and text renderings) of all reads under one reference, measured in actual tokens, is at most 8,000, 2,000 and 200 respectively, and each result is within its class limit; without remaining input the reservation returns `capacity_unknown`; a read without a reference returns `allocation_required` and no content; a cut result reports `returned` against its total with a continuation; without the actual tokenizer, sizes by UTF-8 byte count never exceed the allocation in actual tokens on any fixture; bounded traversal reported; backpressure with capture refused before acknowledgement; barriers and purge still serviceable at the reserve | Per-call bounding without a shared balance; a non-atomic draw-down that lets concurrent reads overspend; a fixed allowance when remaining input is unknown |
````

Now:

````text
| T17 | O3, O6 | Reserve allocations with `remaining_input_tokens` of 100,000, 10,000, 1,000 and none; under each, call through the real MCP tools **every agent-facing read** (`upms_search` in each class, `upms_discover`, `upms_get_context`, `upms_get_overview`, `upms_expand`, `upms_get_evidence`, `upms_get_history`, `upms_explain_access`): singly, several in sequence, and several **concurrently** under one `allocation_ref`; **mixed** with content-bearing mutation results under the same reference (a key offer from `upms_record_coordination`, a preview from `upms_delete_preview`, a fresh preview from `upms_delete_confirm` after a target-set change, `upms_deletion_status`), including with an exhausted balance; call a read without a reference; a long tool-schema reservation reflected in the reported remaining input; measurement without the actual tokenizer; an ancestry fan-out above the limit; a capture flood; disk at the reserve | The **combined** consumer-visible output (JSON and text renderings) of all reads under one reference, measured in actual tokens, is at most 8,000, 2,000 and 200 respectively, and each result is within its class limit; without remaining input the reservation returns `capacity_unknown`; a read or content-bearing mutation without a reference returns `allocation_required` and no content; an offer or preview that does not fit is paginated with an exact count, and no confirmation token or key choice is accepted before its last page was released; a cut result reports `returned` against its total with a continuation; without the actual tokenizer, sizes by UTF-8 byte count never exceed the allocation in actual tokens on any fixture; bounded traversal reported; backpressure with capture refused before acknowledgement; barriers and purge still serviceable at the reserve | Per-call bounding without a shared balance; a non-atomic draw-down that lets concurrent reads overspend; a fixed allowance when remaining input is unknown |
````

### E.6.6 I-6 mixed (F-G0-27)

Was:

````text
| I-6 Assembly reservation | Through the real Codex build, whether the integration reserves one allocation per model input and passes it to every UPMS read whose result that input contains, including parallel tool calls | Every observed model input's UPMS results carry one `allocation_ref` and their combined size is within it; any input with two reservations or an unreferenced read fails the case |
````

Now:

````text
| I-6 Assembly reservation | Through the real Codex build, whether the integration reserves one allocation per model input and passes it to every UPMS result that input contains, reads and content-bearing mutation results alike, including parallel tool calls | Every observed model input's UPMS results carry one `allocation_ref` and their combined size is within it; any input with two reservations or an unreferenced read fails the case |
````
