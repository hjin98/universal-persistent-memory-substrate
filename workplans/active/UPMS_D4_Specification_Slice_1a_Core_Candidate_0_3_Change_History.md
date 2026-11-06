# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.2 → 0.3)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.3 repairs the Codex review of 0.2 (`UPMS_Gate0_Specification_0_2_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.2, the edits give 0.3 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2.md` | `00324b0f1c6e2f886b64f5e36a97ffeea2850cf8e6b9f58b2ea83bd718fb1b9a` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_3.md` | `b0bfd4ce1f83b8d157107e97e9c58c4821395ce78398f1c62ade7cdfe5a24a73` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC-G0-01 | Unchanged: owner-open as proposed D-123; cases stay blocked | — |
| F-G0-05 | Accepted. No positive fallback: `get_context` needs the runtime's remaining input or returns `capacity_unknown`; the substitute tokenizer is the UTF-8 byte count, a proven upper bound for byte-level BPE | §10.8, §18, R-9 |
| F-G0-06 | Accepted. One rule for every model-derived session write | §8.1 |
| F-G0-07 | Accepted. The no-view exception is removed; a decision without UPMS views is `reported` | §12.1, §18 |
| F-G0-11 | Accepted. Control-connection loss makes a right `uncertain`, not `aborted`; only an observed process exit aborts; the send owner exits on connection loss | §13.2 |
| F-G0-12, F-G0-13 | Accepted. Log-first protocol: no canonical lock across the off-site wait; void entries; existence by authenticated presence in either copy; reconciliation of copies, torn tails and uncertain durability before resolution | §14.2, §18, R-11 |
| F-G0-14 | Accepted. KMS state and the log key are recovery state on the secondary; the mirror, staging copies and the standby are deletion surfaces with evidence | §12.6, §12.7, §14.3, §15 |
| F-G0-18 | Accepted. Session-specific grants are a replayable log kind | §14.1 |

## Edits

### D4.3.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.2
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.3
````

### D4.3.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revision 0.2 repairs the Codex review of 0.1 (`UPMS_Gate0_Specification_0_1_Independent_Review.md`, NO-PASS); the change map is `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revision 0.2 repaired the Codex review of 0.1 (`UPMS_Gate0_Specification_0_1_Independent_Review.md`); revision 0.3 repairs the Codex review of 0.2 (`UPMS_Gate0_Specification_0_2_Independent_Review.md`, NO-PASS). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md`, `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_3_Change_History.md`.
````

### D4.3.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_2.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2.md`
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_3.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_3.md`
````

### D4.3.4 table: release_right states

Was:

````text
| `release_right` | `right_id` | `release_id?`, `send_owner_connection`, `release_scope_set`, `barrier_epochs_at_check`, `state` (`held`, `committed`, `sending`, `sent`, `cancelled`, `fenced`, `aborted`), `deadline` | Transitions only as §13.2 states |
````

Now:

````text
| `release_right` | `right_id` | `release_id?`, `send_owner_connection`, `send_owner_process`, `release_scope_set`, `barrier_epochs_at_check`, `state` (`held`, `committed`, `sending`, `uncertain`, `sent`, `cancelled`, `fenced`, `aborted`), `deadline` | Transitions only as §13.2 states |
````

### D4.3.5 commit steps (log first)

Was:

````text
- One canonical transaction does, in order: authenticate and authorize (§7); check the idempotency row; check expected revisions and dependencies; check barriers (§13.2); append records; advance the affected scope epochs (core §9.3: every addition or revision of a source, every relevant lifecycle change); write outbox rows; write recovery-log entries when the transaction carries a recorded kind (§14.1); commit.
````

Now:

````text
- One canonical transaction does, in order: authenticate and authorize (§7); check the idempotency row; check expected revisions and dependencies; check barriers (§13.2); append records; advance the affected scope epochs (core §9.3: every addition or revision of a source, every relevant lifecycle change); write outbox rows; commit. An operation whose kind the recovery log records (§14.1) first makes its log entry durable in both copies and then runs this transaction with the entry's preconditions (§14.2).
````

### D4.3.6 capture_turn classes

Was:

````text
| `capture_turn` | The session-log capture adapter, if the profile binds it (profile §3.2) | R for user turns (input mode not observable), M for agent turns, X for tool output | Never refused for missing declarations; marked `declarations_state = missing` and counted as an integration defect (R7.2 case 2) |
````

Now:

````text
| `capture_turn` | The session-log capture adapter, if the profile binds it (profile §3.2) | R for user turns (input mode not observable); for agent turns, the model-derived rule below; X for tool output | Never refused for missing declarations; marked `declarations_state = missing` and counted as an integration defect (R7.2 case 2) |
````

### D4.3.7 save_checkpoint and the one rule (F-G0-06)

Was:

````text
| `save_checkpoint` | `upms-mcp` or `upms` | M (agent) or A (direct entry) per span | Writes a `task_checkpoint` event (§12.2) |
````

Now:

````text
| `save_checkpoint` | `upms-mcp` or `upms` | From an agent session, the model-derived rule below; by direct entry, A per typed span | Writes a `task_checkpoint` event (§12.2) |

**Model-derived session writes: one rule** (core §7.1, "Model-derived objects carry M plus the union of input classes"). Every record an agent session writes, whatever its operation (`save_note`, `save_checkpoint`, `record_coordination` and `close_coordination` content, `add_rendering` text, and captured agent turns), carries **M plus the union of the source classes of everything released to the session's context-sharing group up to the write's position** (the inputs UPMS knows the session had), plus R or X for spans the agent marks as relayed or external. Observed capture classes are kept: a span captured as R stays R. No marking and no content yields A or C. Source classes are distinct from restriction tags, which authored records carry only as their writer sets them (core §7.4).
````

### D4.3.8 get_context (F-G0-05)

Was:

````text
| `get_context{task_ref?, remaining_input_tokens?, tokenizer_id?}` | The allowance for UPMS extras is min(8,000, 20% of `remaining_input_tokens`) (core §14.2), where `remaining_input_tokens` is what the runtime reports after its mandatory instructions, the request, tool definitions, non-text inputs and the output allowance (core §10.4). The L0 hub and the task's latest checkpoint fill 25% of the allowance, retrieval 75%, unused share reusable. Sizes are measured with the model's actual tokenizer when `tokenizer_id` names one UPMS has; otherwise with the profile's conservative substitute, which must overestimate (profile §6, P-6), and the result is marked `capacity_measured_by: substitute`. When the runtime supplies no `remaining_input_tokens`, the allowance is the profile's fixed conservative allowance (2,000 tokens, proposed) and the result is marked `capacity_unverified: true`. Content that does not fit is listed as omitted with a continuation; nothing is silently dropped (O3; §24 reading R-9) |
````

Now:

````text
| `get_context{task_ref?, remaining_input_tokens?, tokenizer_id?}` | **Requires** `remaining_input_tokens`: what the runtime reports remains after its mandatory instructions, the request, tool definitions, non-text inputs and the output allowance (core §10.4). The allowance for UPMS extras is min(8,000, 20% of `remaining_input_tokens`) (core §14.2); the L0 hub and the task's latest checkpoint fill 25% of it, retrieval 75%, unused share reusable. Without `remaining_input_tokens`, the call returns `capacity_unknown` and no extras; the agent may still call `search` and `get_overview`, whose results are bounded by their class limits, not by this allocation. Sizes are measured with the model's actual tokenizer when `tokenizer_id` names one UPMS has; otherwise with the **UTF-8 byte count** of the rendered text, which bounds the token count from above for byte-level BPE tokenizers (each token covers at least one byte); the profile records that the bound model uses such a tokenizer, or the substitute is unavailable and so is the allowance (profile P-6). Content that does not fit is listed as omitted with a continuation; nothing is silently dropped (O3; §24 reading R-9) |
````

### D4.3.9 check 4 (F-G0-07)

Was:

````text
   - **Check 4** (`recorded`): `exposure_ref` resolves to committed release records whose positions precede the decision. From an agent session it is set by the core to the session's exposure (§13.3); by direct entry the decider selects release records of their own command-line views, or declares that no UPMS view was used, which is rendered "decided without cited UPMS views". A `reported` decision may have none.
````

Now:

````text
   - **Check 4** (`recorded`): `exposure_ref` is required and resolves to one or more committed release records whose positions precede the decision; otherwise the commit is refused with `exposure_required`. From an agent session the core sets it to the session's exposure (§13.3); by direct entry the decider cites release records of their own command-line views. A decision taken without any UPMS view is recorded as `reported`, which may have no exposure (core §6.9).
````

### D4.3.10 release states (F-G0-11)

Was:

````text
| `sending` | `aborted` | `upmsd`, when the send owner's connection closes before `end_send` | The bytes may have partly crossed; the release record keeps them as prior exposure |
````

Now:

````text
| `sending` | `uncertain` | `upmsd`, when the send owner's control connection closes before `end_send` | Connection loss does not show that output stopped; the right stays blocking |
| `sending`, `uncertain` | `aborted` | `upmsd`, when it observes the send owner's process exit (a process handle on the peer's process identity, taken from the socket's peer credentials at connection) | The process can write nothing more; bytes it wrote are prior exposure in the release record |
````

### D4.3.11 barrier wait (F-G0-11)

Was:

````text
A **barrier commit** (deletion, correction, redaction; quarantine is not in this slice) publishes its restriction and advances the scope's barrier epoch synchronously, invalidates cached eligibility, regenerates affected hub lines synchronously (§11.2), fences every right in `held` or `committed` with an older epoch over an affected scope, then waits until no such right is `sending`. A send owner's write is bounded (a tool result is at most the returned-context limit, written with a 1 s timeout; on timeout it closes its stream), so a `sending` right ends `sent` or `aborted`. The acknowledgement target is 2 s (core §14.2). If a right is still `sending` at the deadline, the barrier fails with `barrier_deadline_failed`: the request stays pending and nothing is falsely acknowledged (core §9.4, T02). The guarantee concerns future releases from UPMS; bytes already sent, including from `aborted` rights, are reported as prior exposure by their release records.
````

Now:

````text
A **barrier commit** (deletion, correction, redaction; quarantine is not in this slice) publishes its restriction and advances the scope's barrier epoch synchronously, invalidates cached eligibility, regenerates affected hub lines synchronously (§11.2), fences every right in `held` or `committed` with an older epoch over an affected scope, then waits until no such right is `sending` or `uncertain`. A send owner exits at once when it loses its control connection, so `uncertain` normally ends in `aborted`; a send owner's write is bounded (a tool result is at most the returned-context limit, written with a 1 s timeout, after which it exits). The acknowledgement target is 2 s (core §14.2). If a right is still `sending` or `uncertain` at the deadline, the barrier fails with `barrier_deadline_failed`: the request stays pending and nothing is falsely acknowledged (core §9.4, T02). The guarantee concerns future releases from UPMS; bytes already sent, including from `aborted` rights, are reported as prior exposure by their release records.
````

### D4.3.12 log kind session_grant (F-G0-18)

Was:

````text
| `restore` | Restore record identity, positions |
````

Now:

````text
| `session_grant` | Session identity, revision number, the complete grant |
| `restore` | Restore record identity, positions |
````

### D4.3.13 log-first protocol (F-G0-12, F-G0-13)

Was:

````text
### 14.2 One outcome for the canonical store and the log (Contract)

A transaction that writes a log entry is decided by the log:
1. `PREPARE TRANSACTION` on PostgreSQL under identity `x`. If preparation fails, nothing is written and the caller gets the error.
2. Append the entry `{position, previous_digest, x, kind, replayable_state, needed_refs, time}`, with an authentication code under the log key, to the local log and `fsync`. If the local append fails, roll back `x`; the caller gets `recovery_log_unavailable`.
3. Send the entry to the off-site copy, which appends it at the same position idempotently (an entry already present at that position with the same digest is acknowledged again) and acknowledges after durability.
4. On acknowledgement, `COMMIT PREPARED x`, record the result under the request's idempotency row, and acknowledge the caller.
5. Without acknowledgement within 5 s, `x` stays **prepared (in doubt)**: it is never rolled back once its entry is durable locally, because the off-site copy may hold it. The caller gets `recovery_log_unavailable{in_doubt, request_id}`, which is not an acknowledgement. A resolver retries step 3 until the off-site copy holds the entry, then performs step 4. A retry with the same `request_id` returns `in_doubt` until then and the stored result after (core §12.4, D-84).

Positions are monotone; the off-site copy accepts position `p + 1` only after `p`, so while an entry is in doubt every later log-writing commit waits or fails `recovery_log_unavailable`. Reads and commits that write no log entry continue.

**Start and reconciliation.** At start, before serving: every prepared transaction whose entry is in the local log is resolved by steps 3 and 4; every prepared transaction with no local entry is rolled back (it never reached step 2); every local entry with no prepared or committed transaction is an inconsistency that closes the instance until an operator resolves it. The off-site head is compared with the local head; an off-site position beyond the local one (local log lost) is copied back before serving.


````

Now:

````text
### 14.2 Log first, then the canonical store (Contract)

A transaction that must write a recovery-log entry is decided in the log **before** PostgreSQL commits it, so that no canonical lock is held while the off-site copy is awaited:
1. **Validate** the operation (authorization, expected revisions, barriers) in a short read transaction, and build the entry `{position, previous_digest, request_id, kind, replayable_state, needed_refs, preconditions, time}` with an authentication code under the log key. `preconditions` are the expected revisions the canonical transaction will check.
2. **Append** the entry to the local log and `fsync`, then send it to the off-site copy, which appends it at the same position idempotently and acknowledges after durability. No canonical transaction is open during this step.
3. **Commit** the canonical transaction, which re-checks the preconditions under the committer's fence (§6.1), applies the operation and records `log_position` in the idempotency row; then acknowledge the caller.
4. If step 3 finds a precondition changed, the canonical transaction does not commit; a **void** entry naming the first entry's position is appended through step 2, and the caller gets `revision_conflict` with a fresh state or preview. An entry is **resolved** when its canonical transaction has committed or a void entry for it is durable in both copies.

**Outage.** If the off-site copy does not acknowledge within 5 s, the caller gets `recovery_log_unavailable{pending, request_id}`, which is not an acknowledgement, and the entry is **pending**. Positions are monotone and the off-site copy accepts `p + 1` only after `p`, so later log-writing operations queue behind it and fail the same way; operations that write no log entry, including captures and every release record, commit and serve as usual (core §12.4: "Recall and other commits continue"). A resolver retries step 2 until the off-site copy holds the entry, then performs step 3 or 4. A retry with the same `request_id` returns `pending` until the entry is resolved and the stored result after.

**Existence is decided by authenticated presence, never by local absence.** An entry exists if a complete, authenticated copy of it is present in either log copy. At start, before serving: (a) the local and off-site copies are reconciled to their common authenticated prefix, and any authenticated entry present in only one copy is copied to the other; (b) a local tail that fails authentication (a torn write) is discarded only if the off-site copy does not hold that position, and replaced from the off-site copy otherwise; (c) an append whose durability call reported failure but whose entry is present and authenticated is treated as present; (d) every unresolved entry is resolved by steps 3 or 4 against the current canonical state. A canonical commit without its entry cannot occur, since step 3 follows step 2.

### 14.3 Fault classes
````

### D4.3.14 node loss with KMS state (F-G0-14 A)

Was:

````text
| Loss of the primary node | No loss of acknowledged commits | Requires a **secondary node** with a synchronous PostgreSQL standby, the payload mirror and the off-site log copy (profile §3.5). Without one, the profile cannot claim this row (§24 reading R-10) |
````

Now:

````text
| Loss of the primary node | No loss of acknowledged commits | Requires a **secondary node** with a synchronous PostgreSQL standby, the payload mirror, the off-site log copy and a copy of the **KMS state** (scope wrapping keys and their versions, and the log key), made durable on the secondary before any new or rotated key is used (§15). Without one, the profile cannot claim this row (§24 reading R-10) |
````

### D4.3.15 deletion surfaces (F-G0-14 B)

Was:

````text
**Surfaces** recorded per deletion, each with its state and evidence: payload object; data key (state `destroy_pending`; per-unit erasure not claimed, §15); E1 segments holding the target; A segments; E2 rows; hub lines; caches; staging objects; content-free logs (none hold payload by configuration); backups (listed with their rotation dates); content released outside UPMS (the release records that sent it, by session).
````

Now:

````text
**Surfaces** recorded per deletion, each with its state and evidence: payload object on the primary **and on the secondary's payload mirror**, and staging copies on both; data key (state `destroy_pending`; per-unit erasure not claimed, §15); E1 segments holding the target; A segments; E2 rows; hub lines; caches; the standby database (purged once its replay position passes the purge commits); content-free logs (none hold payload by configuration); backups (listed with their rotation dates); content released outside UPMS (the release records that sent it, by session). `purged_live` requires evidence for every live surface on both nodes (core §12.3, "replicas").
````

### D4.3.16 purge scheduler (F-G0-14 B)

Was:

````text
A worker independent of ordinary segment merging (R11 item 2): it rewrites every segment holding a target into a new segment without it and publishes it atomically, removes temporary merge outputs, deletes the payload object, purges E2 rows and cache entries, and regenerates hub lines. It has reserved I/O and priority over merges, indexing and embedding; nonessential ingestion is throttled before purge would miss its 24 h live-surface target (core §14.2). Segment size is bounded so that one rewrite fits the target with margin, as measured by profile probe P-9. Purge debt (bytes and segments awaiting rewrite) is reported by `upms status`. A missed target is `purge_failed`, never hidden (T155, T168).
````

Now:

````text
A worker independent of ordinary segment merging (R11 item 2): it rewrites every segment holding a target into a new segment without it and publishes it atomically, removes temporary merge outputs, deletes the payload object on the primary and on the mirror and waits for the mirror's acknowledgement, checks the standby's replay position, purges E2 rows and cache entries, and regenerates hub lines. It has reserved I/O and priority over merges, indexing and embedding; nonessential ingestion is throttled before purge would miss its 24 h live-surface target (core §14.2). Segment size is bounded so that one rewrite fits the target with margin, as measured by profile probe P-9. Purge debt (bytes and segments awaiting rewrite, and mirror objects awaiting deletion) is reported by `upms status`. A missed target is `purge_failed`, never hidden (T155, T168).
````

### D4.3.17 KMS state (F-G0-14 A)

Was:

````text
- Data keys are wrapped by the scope key in the KMS. `upmsd` caches unwrapped keys for at most 60 s and drops them at any barrier on their unit (core §14.2).
````

Now:

````text
- Data keys are wrapped by the scope key in the KMS. `upmsd` caches unwrapped keys for at most 60 s and drops them at any barrier on their unit (core §14.2). The KMS state that unwrapping depends on (scope keys and their versions) and the recovery-log key are themselves recovery state: each new or rotated key is made durable on the secondary node before it is used, and every fault class of §14.3 restores them before payloads are read (profile §3.6).
````

### D4.3.18 errors

Was:

````text
| `recovery_log_unavailable{in_doubt?, request_id}` | §14.2; `in_doubt` means the commit is not acknowledged and will complete when the off-site copy is reachable |
````

Now:

````text
| `recovery_log_unavailable{pending, request_id}` | §14.2; the operation is not acknowledged; it completes or is voided when the off-site copy is reachable |
| `capacity_unknown` | `get_context` without the runtime's remaining input (§10.8) |
| `exposure_required` | A `recorded` decision without a resolvable preceding exposure (§12.1) |
````

### D4.3.19 readings R-9 and R-11

Was:

````text
| R-9 | Context allocation needs the runtime's remaining input; through MCP, UPMS learns it only if the runtime supplies it, so without it UPMS returns a fixed conservative allowance marked unverified | Core §10.4 assumes the assembler knows the model's input limit; under the memory-service profile the runtime assembles context and UPMS supplies tool results | If probe P-6 shows Codex supplies the remaining input, the conservative path is unused; if a parent requires UPMS to guarantee fit without that input, it is a question for D3 |
````

Now:

````text
| R-9 | Context allocation needs the runtime's remaining input; through MCP, UPMS learns it only if the runtime supplies it, so without it `get_context` returns `capacity_unknown` rather than a guessed allowance. Without the model's tokenizer, the UTF-8 byte count is used as a proven upper bound for byte-level BPE tokenizers | Core §10.4 assumes the assembler knows the model's input limit; under the memory-service profile the runtime assembles context and UPMS supplies tool results | If probe P-6 shows Codex cannot supply the remaining input, `get_context` is unusable with Codex and the owner may ask D3 whether the memory-service profile needs another rule |
| R-11 | Core §12.4's "written to it in the same commit as to the canonical store" is realized log-first: the off-site entry is durable before the canonical commit, every entry is resolved to a commit or a void, and nothing is acknowledged until both hold | A two-phase commit would hold canonical locks through an off-site outage, stopping the commits core §12.4 says continue | If the reviewer finds that an unresolved entry between steps 2 and 3 breaks a parent guarantee |
````

### D4.3.20 appendix

Was:

````text
- **Read directly for this text:** core 6.21 §§1.2–1.4, 3–5.9, 6, 7.1–7.4, 8, 9.1–9.6, 10.1–10.5, 11–14, 15 (the Slice 1a-core rows), 16–18; the retrieval-and-scale annex in full; D2 1.7 §§3, 6, 7, 10.6; D1 1.20 §11; the profile proposal; for revision 0.2, the Codex review of 0.1.
````

Now:

````text
- **Read directly for this text:** core 6.21 §§1.2–1.4, 3–5.9, 6, 7.1–7.4, 8, 9.1–9.6, 10.1–10.5, 11–14, 15 (the Slice 1a-core rows), 16–18; the retrieval-and-scale annex in full; D2 1.7 §§3, 6, 7, 10.6; D1 1.20 §11; the profile proposal; the Codex reviews of 0.1 and 0.2.
````
