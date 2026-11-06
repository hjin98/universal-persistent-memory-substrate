# UPMS Evidence Specification, Slice 1a-core, Change History (Candidate 0.4 → 0.5)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.5 repairs the Codex review of 0.4 (`UPMS_Gate0_Specification_0_4_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.4, the edits give 0.5 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_4.md` | `1f32ae2a7670c711a0f67385f523676891dbcc82ad35c6c79814f308499395a2` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_5.md` | `5fe13abc78f564b951f16d9895310763e2ebf2ac7b76ecbd309c27ff1a3d8909` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-22 | T13 (g): two successive narrowings with the second's decision lost, under corruption restore and replica promotion | T13 |
| F-G0-23 | RL-1 (l): retries after restore return the original terminal result | RL-1 |
| F-G0-24 | T17 runs every agent-facing read singly, in sequence and concurrently under one reservation and measures the combined output; I-6 checks the integration contract | T17, I-6 |

## Edits

### E.5.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 0.4
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 0.5
````

### E.5.2 Kind

Was:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revisions 0.2 and 0.3 repaired the Codex reviews of 0.1 and 0.2; revision 0.4 repairs the Codex review of 0.3 (`UPMS_Gate0_Specification_0_3_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_4_Change_History.md`.
````

Now:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revisions 0.2 to 0.4 repaired the Codex reviews of 0.1 to 0.3; revision 0.5 repairs the Codex review of 0.4 (`UPMS_Gate0_Specification_0_4_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_5_Change_History.md`.
````

### E.5.3 Bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_4.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_4.md` ("profile §n").
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_5.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_5.md` ("profile §n").
````

### E.5.4 T17 shared allocation (F-G0-24)

Was:

````text
| T17 | O3, O6 | Through the real MCP tools `upms_get_context`, `upms_search` (recall and explanation classes), `upms_get_overview` (L0) and `upms_expand`, each with `remaining_input_tokens` of 100,000, 10,000, 1,000 and none; a long tool-schema reservation reflected in the runtime's reported remaining input; measurement without the actual tokenizer; an ancestry fan-out above the limit; a capture flood; disk at the reserve | For every tool, the complete consumer-visible result (JSON and text rendering) is measured in actual tokens: at most 8,000, 2,000 and 200 respectively, and within the class limit; without remaining input, `capacity_unknown` and no content from every tool; a cut result reports `returned` against its total with a continuation; without the actual tokenizer, sizes by UTF-8 byte count, never exceeding the allocation in actual tokens on any fixture; bounded traversal reported; backpressure with capture refused before acknowledgement; barriers and purge still serviceable at the reserve | A search bounded only by its class limit; a fixed allowance when remaining input is unknown; purge stopped by disk admission |
````

Now:

````text
| T17 | O3, O6 | Reserve allocations with `remaining_input_tokens` of 100,000, 10,000, 1,000 and none; under each, call through the real MCP tools **every agent-facing read** (`upms_search` in each class, `upms_discover`, `upms_get_context`, `upms_get_overview`, `upms_expand`, `upms_get_evidence`, `upms_get_history`, `upms_explain_access`): singly, several in sequence, and several **concurrently** under one `allocation_ref`; call a read without a reference; a long tool-schema reservation reflected in the reported remaining input; measurement without the actual tokenizer; an ancestry fan-out above the limit; a capture flood; disk at the reserve | The **combined** consumer-visible output (JSON and text renderings) of all reads under one reference, measured in actual tokens, is at most 8,000, 2,000 and 200 respectively, and each result is within its class limit; without remaining input the reservation returns `capacity_unknown`; a read without a reference returns `allocation_required` and no content; a cut result reports `returned` against its total with a continuation; without the actual tokenizer, sizes by UTF-8 byte count never exceed the allocation in actual tokens on any fixture; bounded traversal reported; backpressure with capture refused before acknowledgement; barriers and purge still serviceable at the reserve | Per-call bounding without a shared balance; a non-atomic draw-down that lets concurrent reads overspend; a fixed allowance when remaining input is unknown |
````

### E.5.5 T13 successive narrowings (F-G0-22)

Was:

````text
| T13 (slice part) | D1, D2, O2 | Restore (a) without the latest recovery-log position, (b) with a stale copy, (c) after node loss (promote the data replica, with the primary's KMS state destroyed), (d) from a corruption recovery cut; before the loss commit a scope narrowing, a configuration narrowing, a narrowing of one particular session's grant, a correction, a restriction tag and a deletion inside the RPO window; (e) additionally remove from the restored canonical state the narrowings' and the correction's canonical rows and the correction's replacement, keeping their authentic log entries; (f) take the corruption backup **between a deletion's off-site append and its canonical commit**, after many unlogged captures, so that canonical and log positions differ widely, then let the deletion commit and be acknowledged before the corruption | (a) and (b) stay closed: no serving or derivation; (c) and (d) decide every log entry before applying any, then apply the log before serving, and every restored payload decrypts with the surviving KMS state; nothing deleted is resurrected; the deletion reports `purged_live` while backups hold it; the narrowings, configuration, correction and tag survive, and the narrowed session cannot use more than its narrowed grant after resuming, while another session keeps the default; in (e) they are re-established from the log's replayable state, the missing replacement is listed in `missing_references` and rendered "missing since restore"; in (f) the acknowledged deletion is applied although its effect is absent from the cut; a restore record names the fault class and gap, and coverage and history reads say so **[D-123 for the restore coverage line]**. Parts of core T13 about access records, markers, quarantine, blocks, sealing and objections are for the slices that introduce them | Serving before the log is applied; selecting the replay set by comparing canonical and log positions; reapplying an older configuration when the newer row is missing; replaying only the default grant |
````

Now:

````text
| T13 (slice part) | D1, D2, O2 | Restore (a) without the latest recovery-log position, (b) with a stale copy, (c) after node loss (promote the data replica, with the primary's KMS state destroyed), (d) from a corruption recovery cut; before the loss commit a scope narrowing, a configuration narrowing, a narrowing of one particular session's grant, a correction, a restriction tag and a deletion inside the RPO window; (e) additionally remove from the restored canonical state the narrowings' and the correction's canonical rows and the correction's replacement, keeping their authentic log entries; (f) take the corruption backup **between a deletion's off-site append and its canonical commit**, after many unlogged captures, so that canonical and log positions differ widely, then let the deletion commit and be acknowledged before the corruption | (a) and (b) stay closed: no serving or derivation; (c) and (d) decide every log entry before applying any, then apply the log before serving, and every restored payload decrypts with the surviving KMS state; nothing deleted is resurrected; the deletion reports `purged_live` while backups hold it; the narrowings, configuration, correction and tag survive, and the narrowed session cannot use more than its narrowed grant after resuming, while another session keeps the default; in (e) they are re-established from the log's replayable state, the missing replacement is listed in `missing_references` and rendered "missing since restore"; in (f) the acknowledged deletion is applied although its effect is absent from the cut; a restore record names the fault class and gap, and coverage and history reads say so **[D-123 for the restore coverage line]**. Parts of core T13 about access records, markers, quarantine, blocks, sealing and objections are for the slices that introduce them; **(g)** before a corruption, commit two successive configuration narrowings, the second with its canonical commit durable but its `commit` decision lost; restore a cut preceding both, and separately promote the data replica that holds the second's idempotency row: both narrowings are in force afterwards in both restores, and an entry whose outcome cannot be established leaves its scope contained `restore_unresolved`, never voided | Serving before the log is applied; deciding an unresolved entry against the cut before its predecessors are replayed; selecting the replay set by comparing canonical and log positions; reapplying an older configuration when the newer row is missing; replaying only the default grant |
````

### E.5.6 RL-1 retry after restore (F-G0-23)

Was:

````text
| RL-1 | Recovery log (D4 §14.2, §14.3) | (a) Stop only the log-copy service and, during it, run captures and a real recall whose release record must commit; (b) stop only the data replica; (c) cut the shared path; (d) drop the acknowledgement after a durable off-site append; (e) crash after the local append and before replication; (f) crash after both appends and before the canonical commit; (g) crash after the canonical commit and before the `commit` decision; (h) delete the local log after an off-site append; (i) report a durability failure after a complete local write; (j) tear the local tail, with and without the off-site copy holding that position; (k) make a correction's and, separately, a deletion's preconditions fail between their append and their canonical commit, and interrupt the `void` decision's replication; retry each with the same `request_id`; restore from each resulting state, including a restore from a cut taken before the voided operations | (a) log-writing operations return `pending` and are never acknowledged; captures and the recall complete and are delivered; (b) and (c) captures `replica_unavailable` and recall `release_unavailable`, nothing acknowledged or released without its copies; (d)–(j) each operation entry is decided exactly once after reconciliation, present in either authenticated copy means present, a torn tail is replaced from the off-site copy or discarded only when that copy lacks it, and nothing is acknowledged before its `commit` decision; (k) both end in durable `void` decisions with `revision_conflict` or `preview_changed`, the stored retry result is that error, and **no restore applies either voided operation**: the corrected record and the deleted record are restored as they were; in every case the canonical store and both log copies agree | Holding a canonical lock across the off-site wait; acknowledging before the `commit` decision; applying an operation entry without its decision; purging during restore before all decisions are known |
````

Now:

````text
| RL-1 | Recovery log (D4 §14.2, §14.3) | (a) Stop only the log-copy service and, during it, run captures and a real recall whose release record must commit; (b) stop only the data replica; (c) cut the shared path; (d) drop the acknowledgement after a durable off-site append; (e) crash after the local append and before replication; (f) crash after both appends and before the canonical commit; (g) crash after the canonical commit and before the `commit` decision; (h) delete the local log after an off-site append; (i) report a durability failure after a complete local write; (j) tear the local tail, with and without the off-site copy holding that position; (k) make a correction's and, separately, a deletion's preconditions fail between their append and their canonical commit, and interrupt the `void` decision's replication; retry each with the same `request_id`; restore from each resulting state, including a restore from a cut taken before the voided operations | (a) log-writing operations return `pending` and are never acknowledged; captures and the recall complete and are delivered; (b) and (c) captures `replica_unavailable` and recall `release_unavailable`, nothing acknowledged or released without its copies; (d)–(j) each operation entry is decided exactly once after reconciliation, present in either authenticated copy means present, a torn tail is replaced from the off-site copy or discarded only when that copy lacks it, and nothing is acknowledged before its `commit` decision; (k) both end in durable `void` decisions with `revision_conflict` or `preview_changed`, the stored retry result is that error, and **no restore applies either voided operation**: the corrected record and the deleted record are restored as they were; in every case the canonical store and both log copies agree; **(l)** after (k), restore from a cut preceding the voided deletion's outcome in which the record that made its preview change is lost, then retry the confirmation with the same `request_id`; likewise retry a committed operation after restoring a cut preceding its commit: the voided retry returns its original `preview_changed` and deletes nothing, and the committed retry returns its original success with the original identities | Holding a canonical lock across the off-site wait; a retry after restore re-executing a terminal request; acknowledging before the `commit` decision; applying an operation entry without its decision; purging during restore before all decisions are known |
````

### E.5.7 I-6 (F-G0-24)

Was:

````text
| I-5 Release-record latency | Commit latency of release records and barrier acknowledgements with the real off-site target | Within core §14.2's targets (retrieval p95 ≤ 500 ms warm excluding remote inference; barrier acknowledgement ≤ 2 s) |
````

Now:

````text
| I-5 Release-record latency | Commit latency of release records and barrier acknowledgements with the real off-site target | Within core §14.2's targets (retrieval p95 ≤ 500 ms warm excluding remote inference; barrier acknowledgement ≤ 2 s) |
| I-6 Assembly reservation | Through the real Codex build, whether the integration reserves one allocation per model input and passes it to every UPMS read whose result that input contains, including parallel tool calls | Every observed model input's UPMS results carry one `allocation_ref` and their combined size is within it; any input with two reservations or an unreferenced read fails the case |
````
