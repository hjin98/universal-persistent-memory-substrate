# UPMS Evidence Specification, Slice 1a-core, Change History (Candidate 0.3 → 0.4)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.4 repairs the Codex review of 0.3 (`UPMS_Gate0_Specification_0_3_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.3, the edits give 0.4 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_3.md` | `9f48f96aeeedf1a032555de889dd076e3496b68d68a60a67b816bc97878f6646` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_4.md` | `1f32ae2a7670c711a0f67385f523676891dbcc82ad35c6c79814f308499395a2` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-05 | T17 runs every agent-facing read tool and measures the complete consumer-visible result | T17 |
| F-G0-12 | RL-1 separates log-copy, data-replica and shared-path outages | RL-1 |
| F-G0-19 | RL-1 adds voided correction and deletion, interrupted void replication, the commit-before-decision crash, and restore from cuts before the voided operations | RL-1 |
| F-G0-20 | T13 (f): backup between append and commit with widely differing positions | T13 |
| F-G0-21 | New §6.8 (plan fidelity, passage recall, supported-answer error) and §6.9 (coordination-record capture) | §6.8, §6.9 |

## Edits

### E.4.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 0.3
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 0.4
````

### E.4.2 Kind

Was:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revision 0.2 repaired the Codex review of 0.1; revision 0.3 repairs the Codex review of 0.2 (`UPMS_Gate0_Specification_0_2_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md`, `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_3_Change_History.md`.
````

Now:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revisions 0.2 and 0.3 repaired the Codex reviews of 0.1 and 0.2; revision 0.4 repairs the Codex review of 0.3 (`UPMS_Gate0_Specification_0_3_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_4_Change_History.md`.
````

### E.4.3 Bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_3.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_3.md` ("profile §n").
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_4.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_4.md` ("profile §n").
````

### E.4.4 T17 through every read path (F-G0-05)

Was:

````text
| T17 | O3, O6 | `get_context` with `remaining_input_tokens` of 100,000 (allowance 8,000), 10,000 (2,000), 1,000 (200) and none; a long tool-schema reservation reflected in the runtime's reported remaining input; measurement without the actual tokenizer; an ancestry fan-out above the limit; a capture flood; disk at the reserve | Allowances 8,000, 2,000 and 200; without remaining input, `capacity_unknown` and no extras; without the actual tokenizer, sizes by UTF-8 byte count, never exceeding the allowance in actual tokens on any fixture; bounded traversal reported; backpressure with capture refused before acknowledgement; barriers and purge still serviceable at the reserve | A fixed allowance when remaining input is unknown; a token estimate below the byte bound; purge stopped by disk admission |
````

Now:

````text
| T17 | O3, O6 | Through the real MCP tools `upms_get_context`, `upms_search` (recall and explanation classes), `upms_get_overview` (L0) and `upms_expand`, each with `remaining_input_tokens` of 100,000, 10,000, 1,000 and none; a long tool-schema reservation reflected in the runtime's reported remaining input; measurement without the actual tokenizer; an ancestry fan-out above the limit; a capture flood; disk at the reserve | For every tool, the complete consumer-visible result (JSON and text rendering) is measured in actual tokens: at most 8,000, 2,000 and 200 respectively, and within the class limit; without remaining input, `capacity_unknown` and no content from every tool; a cut result reports `returned` against its total with a continuation; without the actual tokenizer, sizes by UTF-8 byte count, never exceeding the allocation in actual tokens on any fixture; bounded traversal reported; backpressure with capture refused before acknowledgement; barriers and purge still serviceable at the reserve | A search bounded only by its class limit; a fixed allowance when remaining input is unknown; purge stopped by disk admission |
````

### E.4.5 T13 cut binding (F-G0-20)

Was:

````text
| T13 (slice part) | D1, D2, O2 | Restore (a) without the latest recovery-log position, (b) with a stale copy, (c) after node loss (promote the secondary, with the primary's KMS state destroyed), (d) from a corruption recovery cut; before the loss commit a scope narrowing, a configuration narrowing, **a narrowing of one particular session's grant**, a correction, a restriction tag and a deletion inside the RPO window; (e) additionally remove from the restored canonical state the narrowings' and the correction's canonical rows and the correction's replacement, keeping their authentic log entries | (a) and (b) stay closed: no serving or derivation; (c) and (d) apply the log before serving, and every restored payload decrypts with the surviving KMS state; nothing deleted is resurrected; the deletion reports `purged_live` while backups hold it; the narrowings, configuration, correction and tag survive, and the narrowed session cannot use more than its narrowed grant after resuming, while another session keeps the default; in (e) they are re-established from the log's replayable state, the missing replacement is listed in `missing_references` and rendered "missing since restore"; a restore record names the fault class and gap, and coverage and history reads say so **[D-123 for the restore coverage line]**. Parts of core T13 about access records, markers, quarantine, blocks, sealing and objections are for the slices that introduce them | Serving before the log is applied; reapplying an older configuration when the newer row is missing; replaying only the default grant |
````

Now:

````text
| T13 (slice part) | D1, D2, O2 | Restore (a) without the latest recovery-log position, (b) with a stale copy, (c) after node loss (promote the data replica, with the primary's KMS state destroyed), (d) from a corruption recovery cut; before the loss commit a scope narrowing, a configuration narrowing, a narrowing of one particular session's grant, a correction, a restriction tag and a deletion inside the RPO window; (e) additionally remove from the restored canonical state the narrowings' and the correction's canonical rows and the correction's replacement, keeping their authentic log entries; (f) take the corruption backup **between a deletion's off-site append and its canonical commit**, after many unlogged captures, so that canonical and log positions differ widely, then let the deletion commit and be acknowledged before the corruption | (a) and (b) stay closed: no serving or derivation; (c) and (d) decide every log entry before applying any, then apply the log before serving, and every restored payload decrypts with the surviving KMS state; nothing deleted is resurrected; the deletion reports `purged_live` while backups hold it; the narrowings, configuration, correction and tag survive, and the narrowed session cannot use more than its narrowed grant after resuming, while another session keeps the default; in (e) they are re-established from the log's replayable state, the missing replacement is listed in `missing_references` and rendered "missing since restore"; in (f) the acknowledged deletion is applied although its effect is absent from the cut; a restore record names the fault class and gap, and coverage and history reads say so **[D-123 for the restore coverage line]**. Parts of core T13 about access records, markers, quarantine, blocks, sealing and objections are for the slices that introduce them | Serving before the log is applied; selecting the replay set by comparing canonical and log positions; reapplying an older configuration when the newer row is missing; replaying only the default grant |
````

### E.4.6 RL-1 with decisions (F-G0-12, F-G0-19)

Was:

````text
| RL-1 | Recovery log (D4 §14.2) | (a) Cut the secondary before an append and, during the cut, run captures and a real recall whose release record must commit; (b) drop the acknowledgement after a durable off-site append; (c) crash after the local append and before replication; (d) crash after both appends and before the canonical commit; (e) delete the local log after an off-site append, then restart; (f) report a durability failure after a complete local write; (g) tear the local tail, with and without the off-site copy holding that position; (h) change a precondition between the append and the canonical commit; retry each with the same `request_id`; restore from each resulting state | (a) log-writing operations return `pending` and are never acknowledged; captures and the recall complete and are delivered during the cut; (b)–(g) each entry is resolved exactly once after reconciliation: present in either authenticated copy means present; a torn tail is replaced from the off-site copy or discarded only when that copy lacks it; (h) ends in a void entry and `revision_conflict`; the retry returns `pending`, then the stored result; in every case the canonical store and both log copies agree, and restore applies the same entries | Holding a canonical lock across the off-site wait; deciding by local absence before reconciliation; rolling back after an uncertain durable append |
````

Now:

````text
| RL-1 | Recovery log (D4 §14.2, §14.3) | (a) Stop only the log-copy service and, during it, run captures and a real recall whose release record must commit; (b) stop only the data replica; (c) cut the shared path; (d) drop the acknowledgement after a durable off-site append; (e) crash after the local append and before replication; (f) crash after both appends and before the canonical commit; (g) crash after the canonical commit and before the `commit` decision; (h) delete the local log after an off-site append; (i) report a durability failure after a complete local write; (j) tear the local tail, with and without the off-site copy holding that position; (k) make a correction's and, separately, a deletion's preconditions fail between their append and their canonical commit, and interrupt the `void` decision's replication; retry each with the same `request_id`; restore from each resulting state, including a restore from a cut taken before the voided operations | (a) log-writing operations return `pending` and are never acknowledged; captures and the recall complete and are delivered; (b) and (c) captures `replica_unavailable` and recall `release_unavailable`, nothing acknowledged or released without its copies; (d)–(j) each operation entry is decided exactly once after reconciliation, present in either authenticated copy means present, a torn tail is replaced from the off-site copy or discarded only when that copy lacks it, and nothing is acknowledged before its `commit` decision; (k) both end in durable `void` decisions with `revision_conflict` or `preview_changed`, the stored retry result is that error, and **no restore applies either voided operation**: the corrected record and the deleted record are restored as they were; in every case the canonical store and both log copies agree | Holding a canonical lock across the off-site wait; acknowledging before the `commit` decision; applying an operation entry without its decision; purging during restore before all decisions are known |
````

### E.4.7 §6.8 and §6.9 (F-G0-21)

Was:

````text
## 7. Evidence records
````

Now:

````text
### 6.8 Retrieval measurements (D2 §§9.3, 14)

D2 §9.3 requires, "for held-out questions with exhaustive relevance judgments over a bounded corpus", plan fidelity, passage recall `R_pass` of exact routes alone and with similarity proposals, and supported-answer error; D2 §14 requires their measurement hooks. They are measured as follows, separately from task completion (§6.6):
- **Corpus and questions.** A held-out subset of the planted-fact episodes, each bounded to at most 2,000 spans, with its questions (§6.6); subset size and seed *at freeze*.
- **Relevance reference.** For each question, every span of the episode is judged relevant or not by two adjudicators, independently and without seeing any system's output, starting from the planted-fact key; disagreements are resolved visibly, and the disagreement rate is reported. The reference is oracle-only material (§6.3).
- **Plan fidelity:** the share of relevant spans that the compiled plan's exact routes match, by executing the recorded plan with the reference matcher (§2.2), so that compiler misses are separated from execution defects (T145 covers execution).
- **Passage recall:** `R_pass` of the exact group alone, and of the exact and similarity-only groups together, against the relevance reference, before pagination and within the plan's budget; both reported with their counting unit (spans) and versions.
- **Supported-answer error:** every statement of every answer is checked by an adjudicator against the spans it cites; the share of statements whose cited spans do not support them is reported per class. Deterministic grounding failures (a statement without a citation) remain per-case failures of T160 and are not averaged into this rate.
- **Report** counts, denominators, versions and per-language breakdowns; no acceptance threshold is set here (D-120, D-122).

### 6.9 Coordination-record capture (core §16)

Core §16 requires the matched evaluation "with coordination-record capture measured, not assumed". Turn capture (I-4) is a different quantity. It is measured as follows:
- **Reference acts.** The episode generator plants **coordination acts** in the conversation it plays through the bound integration: a decision, commitment, blocker, ownership claim or interface agreement stated by the simulated user or arising in the task, each with its kind, key and value in the oracle-only key.
- **Observed records.** After each episode, the explicit coordination records the integration actually entered (`record_coordination` through the real agent and MCP tools) are read from the canonical store.
- **Matching.** An adjudicator matches each reference act to at most one record by kind and meaning, recording: captured with the right key; captured under a different or new key; captured with a wrong value or kind; not captured; and records with no reference act (spurious).
- **Report** the share of reference acts captured, by kind and language, with denominators and the confusion counts above; no threshold is set here.

## 7. Evidence records
````

### E.4.8 map RT6

Was:

````text
| RT6 | T160 |
````

Now:

````text
| RT6 | T160, §6.8 (supported-answer error) |
````

### E.4.9 map: core §16 measurements

Was:

````text
Recoverable payload and tombstone state, and purge and restore evidence (core §16), are covered by C-2, T13, T155, T168 and RL-1.
````

Now:

````text
Recoverable payload and tombstone state, and purge and restore evidence (core §16), are covered by C-2, T13, T155, T168, PURGE-M and RL-1. The matched recall and continuity evaluation, "with coordination-record capture measured, not assumed" (core §16), is §6.6 with §6.8 and §6.9.
````
