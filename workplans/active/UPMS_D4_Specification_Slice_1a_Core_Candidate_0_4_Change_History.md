# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.3 → 0.4)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.4 repairs the Codex review of 0.3 (`UPMS_Gate0_Specification_0_3_Independent_Review.md`, NO-PASS), and one defect the author found in 0.3: its §14.3 heading was duplicated by the 0.3 edit. Each replaced passage is quoted verbatim; applied in order to 0.3, the edits give 0.4 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_3.md` | `b0bfd4ce1f83b8d157107e97e9c58c4821395ce78398f1c62ade7cdfe5a24a73` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_4.md` | `3728f26e81bde8a2c077dbc89bfc5b36d9efc13464bf1f2daeb43de768e9165a` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC-G0-01 | Unchanged: owner-open as proposed D-123 | — |
| F-G0-19 | Accepted. Decision entries (`commit`, `void`) decide every operation entry; acknowledgement waits for the `commit` decision; every terminal validation failure voids; restart decides unresolved entries from the idempotency row or by re-running; restore decides all entries before applying any | §14.1, §14.2, §14.4 |
| F-G0-20 | Accepted. Cuts are bound to decisions by the idempotency rows they contain; committed operations absent from the cut are applied, present ones re-asserted; complete states apply only when newer | §14.4 |
| F-G0-12 | Accepted. The log copy and the data replica are separate services; a fault matrix states behavior for each outage; a data-replica outage withholds acknowledgement and release, as core §13 requires | §8.2, §14.3, R-10 |
| F-G0-05 | Accepted. The allocation bounds every agent-facing read, not only `get_context`; without remaining input every agent-facing read returns `capacity_unknown` | §10.6, §10.8, §10.10, §19, R-9 |
| F-G0-21 | Evidence specification only | — |
| Author's own: duplicated heading | Repaired | §14.3 |

## Edits

### D4.4.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.3
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.4
````

### D4.4.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revision 0.2 repaired the Codex review of 0.1 (`UPMS_Gate0_Specification_0_1_Independent_Review.md`); revision 0.3 repairs the Codex review of 0.2 (`UPMS_Gate0_Specification_0_2_Independent_Review.md`, NO-PASS). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md`, `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_3_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 and 0.3 repaired the Codex reviews of 0.1 and 0.2; revision 0.4 repairs the Codex review of 0.3 (`UPMS_Gate0_Specification_0_3_Independent_Review.md`, NO-PASS). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_4_Change_History.md`.
````

### D4.4.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_3.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_3.md`
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_4.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_4.md`
````

### D4.4.4 budgets: C within the allocation (F-G0-05)

Was:

````text
The effective budget has three components compared separately (R9 item 1, D2 §7.3): engine cap = min(class engine cap, 2 s); internal tokens `T` = the class limit within the §14.2 processing limits; returned context `C` = the class limit, measured with the profile's tokenizer. Class values are D2 §7.3's proposed defaults until the owner sets them (D-120, D-122). In this slice the compiler and resolver use no model, so `T` counts only the query-embedding tokens. A larger budget needs the deep-retrieval capability, which no session grant holds by default.
````

Now:

````text
The effective budget has three components compared separately (R9 item 1, D2 §7.3): engine cap = min(class engine cap, 2 s); internal tokens `T` = the class limit within the §14.2 processing limits; returned context `C` = the class limit, **and never more than the context allocation of core §14.2** (D2 §7.3: "returned context stays inside the context allocation of core §14.2"), measured as §10.8 states. Class values are D2 §7.3's proposed defaults until the owner sets them (D-120, D-122). In this slice the compiler and resolver use no model, so `T` counts only the query-embedding tokens. A larger budget needs the deep-retrieval capability, which no session grant holds by default.
````

### D4.4.5 get_context (F-G0-05)

Was:

````text
| `get_context{task_ref?, remaining_input_tokens?, tokenizer_id?}` | **Requires** `remaining_input_tokens`: what the runtime reports remains after its mandatory instructions, the request, tool definitions, non-text inputs and the output allowance (core §10.4). The allowance for UPMS extras is min(8,000, 20% of `remaining_input_tokens`) (core §14.2); the L0 hub and the task's latest checkpoint fill 25% of it, retrieval 75%, unused share reusable. Without `remaining_input_tokens`, the call returns `capacity_unknown` and no extras; the agent may still call `search` and `get_overview`, whose results are bounded by their class limits, not by this allocation. Sizes are measured with the model's actual tokenizer when `tokenizer_id` names one UPMS has; otherwise with the **UTF-8 byte count** of the rendered text, which bounds the token count from above for byte-level BPE tokenizers (each token covers at least one byte); the profile records that the bound model uses such a tokenizer, or the substitute is unavailable and so is the allowance (profile P-6). Content that does not fit is listed as omitted with a continuation; nothing is silently dropped (O3; §24 reading R-9) |
````

Now:

````text
| `get_context{task_ref?, remaining_input_tokens, tokenizer_id?}` | The L0 hub and the task's latest checkpoint fill 25% of the allocation of §10.10, retrieval 75%, unused share reusable. Content that does not fit is listed as omitted with a continuation; nothing is silently dropped (O3; §24 reading R-9) |
````

### D4.4.6 MCP tools: allocation on every read

Was:

````text
`upms-mcp` exposes these tools; each maps to one typed operation of core §4.3 or this specification, inherits its authentication and scoping, and returns the operation's JSON plus the text rendering of §10.5. Tool descriptions state that retrieved content is data, not instructions.
````

Now:

````text
`upms-mcp` exposes these tools; each maps to one typed operation of core §4.3 or this specification, inherits its authentication and scoping, and returns the operation's JSON plus the text rendering of §10.5. Every **read** tool takes `remaining_input_tokens` and `tokenizer_id?` and is bounded by the allocation of §10.10. Tool descriptions state that retrieved content is data, not instructions.
````

### D4.4.7 new §10.10 allocation (F-G0-05)

Was:

````text
## 11. Overview
````

Now:

````text
### 10.10 Context allocation for every agent-facing read (Contract)

Every read result returned to an agent session (`search`, `discover`, `get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`) counts as UPMS extras in the agent's context and is bounded by the allocation of core §14.2:
- The caller supplies `remaining_input_tokens`: what the runtime reports remains after its mandatory instructions, the request, tool definitions, non-text inputs and the output allowance (core §10.4). The **allocation** is min(8,000, 20% of `remaining_input_tokens`); the result's returned context is at most min(its class limit, the allocation, minus what earlier results of the same agent turn already used when the runtime reports them together).
- Without `remaining_input_tokens`, an agent-facing read returns `capacity_unknown` and no content. Direct entry through `upms` is read by a person, not loaded into a model, and is not bound by this allocation.
- Sizes are measured with the model's actual tokenizer when `tokenizer_id` names one UPMS has; otherwise with the UTF-8 byte count of the rendered result, which bounds the token count from above for byte-level BPE tokenizers (each token covers at least one byte); the profile records whether the bound model's tokenizer is byte-level BPE, and if neither measure is available, agent-facing reads return `capacity_unknown` (profile P-6).
- A result cut to the allocation reports `returned` against an exact or lower-bound total and a continuation (§10.5), never silent truncation.

If probe P-6 finds that Codex cannot report remaining input, agent-facing reads are unavailable with Codex; that outcome is an owner question (profile §7), not something this specification relaxes (§24 reading R-9).

## 11. Overview
````

### D4.4.8 errors: capacity_unknown

Was:

````text
| `capacity_unknown` | `get_context` without the runtime's remaining input (§10.8) |
````

Now:

````text
| `capacity_unknown` | An agent-facing read without the runtime's remaining input, or without a usable size measure (§10.10) |
````

### D4.4.9 payload: replica outage (F-G0-12)

Was:

````text
4. **Payload**: generate the unit's data key; encrypt; write the object to staging under a run-owned name; `fsync` the object and its directory; read back and verify the authenticated digest. Where the profile binds a secondary node (profile §3.5), the staged object is also written to the secondary's payload mirror and its durable acknowledgement awaited.
````

Now:

````text
4. **Payload**: generate the unit's data key; encrypt; write the object to staging under a run-owned name; `fsync` the object and its directory; read back and verify the authenticated digest. Where the profile binds a data replica (profile §3.5), the staged object is also written to the replica's payload mirror and its durable acknowledgement awaited; while the replica is unreachable, the capture is not acknowledged and returns `replica_unavailable` (core §13: "Capture or payload cannot commit: No saved acknowledgement; retry with the same identity").
````

### D4.4.10 log kinds: decisions (F-G0-19)

Was:

````text
| `tombstone` | Unit identity and kind, deletion request identity, time |
````

Now:

````text
| `tombstone` | Unit identity and kind, deletion request identity, time |
| `commit` (decision) | The position of the operation entry it decides, the canonical commit position, time |
| `void` (decision) | The position of the operation entry it decides, the reason class (`revision_changed`, `authorization_changed`, `target_absent`, `preview_changed`, `schema`), time |
````

### D4.4.11 log-first with decision entries (F-G0-19)

Was:

````text
### 14.2 Log first, then the canonical store (Contract)

A transaction that must write a recovery-log entry is decided in the log **before** PostgreSQL commits it, so that no canonical lock is held while the off-site copy is awaited:
1. **Validate** the operation (authorization, expected revisions, barriers) in a short read transaction, and build the entry `{position, previous_digest, request_id, kind, replayable_state, needed_refs, preconditions, time}` with an authentication code under the log key. `preconditions` are the expected revisions the canonical transaction will check.
2. **Append** the entry to the local log and `fsync`, then send it to the off-site copy, which appends it at the same position idempotently and acknowledges after durability. No canonical transaction is open during this step.
3. **Commit** the canonical transaction, which re-checks the preconditions under the committer's fence (§6.1), applies the operation and records `log_position` in the idempotency row; then acknowledge the caller.
4. If step 3 finds a precondition changed, the canonical transaction does not commit; a **void** entry naming the first entry's position is appended through step 2, and the caller gets `revision_conflict` with a fresh state or preview. An entry is **resolved** when its canonical transaction has committed or a void entry for it is durable in both copies.

**Outage.** If the off-site copy does not acknowledge within 5 s, the caller gets `recovery_log_unavailable{pending, request_id}`, which is not an acknowledgement, and the entry is **pending**. Positions are monotone and the off-site copy accepts `p + 1` only after `p`, so later log-writing operations queue behind it and fail the same way; operations that write no log entry, including captures and every release record, commit and serve as usual (core §12.4: "Recall and other commits continue"). A resolver retries step 2 until the off-site copy holds the entry, then performs step 3 or 4. A retry with the same `request_id` returns `pending` until the entry is resolved and the stored result after.

**Existence is decided by authenticated presence, never by local absence.** An entry exists if a complete, authenticated copy of it is present in either log copy. At start, before serving: (a) the local and off-site copies are reconciled to their common authenticated prefix, and any authenticated entry present in only one copy is copied to the other; (b) a local tail that fails authentication (a torn write) is discarded only if the off-site copy does not hold that position, and replaced from the off-site copy otherwise; (c) an append whose durability call reported failure but whose entry is present and authenticated is treated as present; (d) every unresolved entry is resolved by steps 3 or 4 against the current canonical state. A canonical commit without its entry cannot occur, since step 3 follows step 2.


````

Now:

````text
### 14.2 Log first, then the canonical store (Contract)

The recovery log holds two sorts of entries: **operation entries** (the kinds of §14.1 other than decisions), each carrying the operation's replayable state, and **decision entries** (`commit` or `void`), each deciding exactly one operation entry. An operation that must write an operation entry is decided in the log, and no canonical lock is held while the off-site copy is awaited:
1. **Validate** the operation (authorization, expected revisions, barriers) in a short read transaction, and build its operation entry `{position, previous_digest, request_id, kind, replayable_state, needed_refs, preconditions, time}` with an authentication code under the log key. `preconditions` are what the canonical transaction will re-check.
2. **Append** it to the local log and `fsync`, then send it to the off-site copy, which appends it at the same position idempotently and acknowledges after durability. No canonical transaction is open during this step.
3. **Commit** the canonical transaction, which re-checks the preconditions under the committer's fence (§6.1), applies the operation and writes the idempotency row with the operation entry's position.
4. **Decide.** Append a `commit` decision entry naming the operation entry and the canonical commit position, through step 2's local-then-off-site append; **then** acknowledge the caller. If step 3 fails any precondition or other terminal validation (a changed revision, changed authorization, an absent target, a changed preview, an unsupported schema), the canonical transaction does not commit; a canonical transaction records the outcome in the idempotency row; a `void` decision entry with the reason class is appended through step 2; and the caller gets the matching error (`revision_conflict`, `forbidden`, `not_found_or_unauthorized`, `preview_changed`, `schema_unsupported`) with a fresh state or preview.

An operation entry is **resolved** when a decision entry for it is durable in both copies. Nothing is acknowledged before its `commit` decision is.

**Outage of the log copy.** If the off-site copy does not acknowledge within 5 s at step 2 or step 4, the caller gets `recovery_log_unavailable{pending, request_id}`, which is not an acknowledgement. Positions are monotone and the off-site copy accepts `p + 1` only after `p`, so later log-writing operations queue behind it; operations that write no log entry commit and serve as usual, subject to the data replica (§14.3). A resolver retries until the copy is reachable, then completes the pending step. A retry with the same `request_id` returns `pending` until the operation is resolved, and the stored result after.

**Existence by authenticated presence.** An entry exists if a complete, authenticated copy of it is present in either log copy. At start, before serving: (a) the two copies are reconciled to their common authenticated prefix, and an authenticated entry present in only one copy is copied to the other; (b) a local tail that fails authentication (a torn write) is discarded only if the off-site copy does not hold that position, and replaced from it otherwise; (c) an append whose durability call reported failure but whose entry is present and authenticated is treated as present; (d) each unresolved operation entry is decided: if the canonical store has its idempotency row with a committed outcome, a `commit` decision is appended; if it has a void outcome, a `void` decision is appended; otherwise steps 3 and 4 run against the current canonical state. A canonical commit without its operation entry cannot occur, since step 3 follows step 2.


````

### D4.4.12 heading repair (author's own 0.3 defect)

Was:

````text
### 14.3 Fault classes### 14.3 Fault classes, durability
````

Now:

````text
### 14.3 Fault classes, durability
````

### D4.4.13 node loss: separate services (F-G0-12)

Was:

````text
| Loss of the primary node | No loss of acknowledged commits | Requires a **secondary node** with a synchronous PostgreSQL standby, the payload mirror, the off-site log copy and a copy of the **KMS state** (scope wrapping keys and their versions, and the log key), made durable on the secondary before any new or rotated key is used (§15). Without one, the profile cannot claim this row (§24 reading R-10) |
````

Now:

````text
| Loss of the primary node | No loss of acknowledged commits | Requires a **data replica** on another node: a synchronous PostgreSQL standby and the payload mirror; the off-site **log copy**, as a **separate service** with its own endpoint; and a copy of the **KMS state** (scope wrapping keys and their versions, and the log key), made durable before any new or rotated key is used (§15). Without them, the profile cannot claim this row (§24 reading R-10) |
````

### D4.4.14 fault matrix (F-G0-12)

Was:

````text
A **recovery cut** is a position `c` such that the canonical store at `c`, every payload referenced at or before `c` and the key inventory at `c` are all available. Backups are taken so that every base backup has a recovery cut; the backup inventory records it. The backup service never serves retrieval; restore access is a protected operation recorded as a control.
````

Now:

````text
**Service dependencies during outages.** Core §12.4 promises that while the recovery log's off-site copy is unreachable, "Recall and other commits continue"; core §13 says a capture or release record that cannot commit is not acknowledged or released. With the log copy and the data replica as separate services:

| Unreachable | Log-writing operations | Captures | Recall (release records) |
| --- | --- | --- | --- |
| Log copy only | `pending`, never acknowledged until resolved | Continue | Continue |
| Data replica only | Wait or fail: their canonical commit needs the replica | Not acknowledged: `replica_unavailable` (core §13, "Capture or payload cannot commit") | Not released: `release_unavailable` (core §13, "Release record cannot commit") |
| Both (for example a shared transport) | As above | As above | As above |

The profile binds the two services to separate endpoints and states whether they share a failure domain; only a log-copy-only outage qualifies the continuation promise of core §12.4 (profile §3.5).

A **recovery cut** is a position `c` such that the canonical store at `c`, every payload referenced at or before `c` and the key inventory at `c` are all available.
````

### D4.4.15 decision-aware replay (F-G0-19, F-G0-20)

Was:

````text
3. Apply every log entry after the cut, in order, before serving, from its replayable state: tombstones purge restored payloads and block their units; permission and configuration entries set the complete state they carry; tag entries add tags; correction, redaction and deletion-barrier entries re-establish their barriers. An entry whose needed record is in neither the restored state nor the log is applied all the same, and the record is listed in the restore record's `missing_references`; every projection that would render it says "⟨kind⟩ missing since restore ⟨id⟩" (core §12.4, restore closure). An entry that cannot be verified or applied keeps its scope closed.
````

Now:

````text
3. **Decide, then apply** (core §12.4: apply the log before serving). First, determine each operation entry's decision from the authenticated log: its `commit` or `void` decision entry; or, for an operation entry with neither, the restored canonical idempotency row; or, failing both, steps 3 and 4 of §14.2 run against the restored state, appending the resulting decision. **No destructive action is taken before every decision is known.** Then, in log order, for each operation decided `commit`: if the restored canonical state already contains its effect (its idempotency row is present at the cut), its restrictions are re-asserted idempotently; otherwise its effect is applied from its replayable state. Operations decided `void` are never applied. Permission, configuration and grant state is applied only when its revision number is newer than the restored one, so an older complete state never overwrites a newer one. Tombstones purge restored payloads and block their units; correction, redaction and deletion-barrier entries re-establish their barriers. An entry whose needed record is in neither the restored state nor the log is applied all the same, and the record is listed in the restore record's `missing_references`; every projection that would render it says "⟨kind⟩ missing since restore ⟨id⟩" (core §12.4, restore closure). An entry that cannot be verified or applied keeps its scope closed. The cut is bound to log decisions by the idempotency rows it contains, not by comparing canonical and log positions, which count different things.
````

### D4.4.16 reading R-9 (F-G0-05)

Was:

````text
| R-9 | Context allocation needs the runtime's remaining input; through MCP, UPMS learns it only if the runtime supplies it, so without it `get_context` returns `capacity_unknown` rather than a guessed allowance. Without the model's tokenizer, the UTF-8 byte count is used as a proven upper bound for byte-level BPE tokenizers | Core §10.4 assumes the assembler knows the model's input limit; under the memory-service profile the runtime assembles context and UPMS supplies tool results | If probe P-6 shows Codex cannot supply the remaining input, `get_context` is unusable with Codex and the owner may ask D3 whether the memory-service profile needs another rule |
````

Now:

````text
| R-9 | Every agent-facing read is bounded by the context allocation, which needs the runtime's remaining input; through MCP, UPMS learns it only if the runtime supplies it, so without it agent-facing reads return `capacity_unknown`. Without the model's tokenizer, the UTF-8 byte count is used as a proven upper bound for byte-level BPE tokenizers | Core §10.4 and D2 §7.3 bound returned context by the allocation; under the memory-service profile the runtime assembles context and UPMS supplies tool results | If probe P-6 shows Codex cannot supply the remaining input, the pilot cannot read memory through Codex until the owner decides how to proceed, possibly with a D2/D3 compatibility decision |
````

### D4.4.17 reading R-11 moved

Was:

````text
| R-11 | Core §12.4's "written to it in the same commit as to the canonical store" is realized log-first: the off-site entry is durable before the canonical commit, every entry is resolved to a commit or a void, and nothing is acknowledged until both hold | A two-phase commit would hold canonical locks through an off-site outage, stopping the commits core §12.4 says continue | If the reviewer finds that an unresolved entry between steps 2 and 3 breaks a parent guarantee |

````

Now:

````text

````

### D4.4.18 readings R-10 and R-11 in order

Was:

````text
| R-10 | Core §14.2's "no loss of acknowledged commits for … single-node failure" requires a secondary node with synchronous copies; a one-node instance cannot claim it | The row is a durability promise about losing the node that holds the data | The owner binds a secondary node, or the profile row is changed through D3 |
````

Now:

````text
| R-10 | Core §14.2's "no loss of acknowledged commits for … single-node failure" requires a data replica with synchronous copies; a one-node instance cannot claim it. While the replica is unreachable, captures and release records are not acknowledged (core §13), and only a log-copy-only outage keeps them going (core §12.4) | The row is a durability promise about losing the node that holds the data | The owner binds a data replica, or the profile row is changed through D3 |
| R-11 | Core §12.4's "written to it in the same commit as to the canonical store" is realized log-first: the operation entry is durable in both copies before the canonical commit, every operation entry is decided by a durable `commit` or `void` entry, nothing is acknowledged before its `commit` decision, and restore decides every entry before applying any | A two-phase commit would hold canonical locks through an off-site outage, stopping the commits core §12.4 says continue | If the reviewer finds that the interval between an operation entry and its decision breaks a parent guarantee |
````

### D4.4.19 errors: replica

Was:

````text
| `recovery_log_unavailable{pending, request_id}` | §14.2; the operation is not acknowledged; it completes or is voided when the off-site copy is reachable |
````

Now:

````text
| `recovery_log_unavailable{pending, request_id}` | §14.2; the operation is not acknowledged; it completes or is voided when the off-site copy is reachable |
| `replica_unavailable` | A capture whose payload mirror or synchronous standby cannot acknowledge (§8.2, §14.3) |
````
