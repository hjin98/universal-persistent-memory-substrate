# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.4 → 0.5)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.5 repairs the Codex review of 0.4 (`UPMS_Gate0_Specification_0_4_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.4, the edits give 0.5 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_4.md` | `3728f26e81bde8a2c077dbc89bfc5b36d9efc13464bf1f2daeb43de768e9165a` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_5.md` | `bdf610cf6705bd28444297a283f5caa929656aa33bcba6548c1a19133ad63744` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC-G0-01 | Unchanged: owner-open as proposed D-123 | — |
| F-G0-22 | Accepted. Restore processes the log once in order over a non-serving replay state, deciding unresolved entries against state that already includes their predecessors; an undecidable entry contains its scope instead of being voided; destructive actions only after the pass | §14.4 |
| F-G0-23 | Accepted. Operation entries carry a content-free request binding and pre-allocated identities; decisions carry the terminal result; restore recreates idempotency rows so retries return the original result | §14.1, §14.2, §14.4 |
| F-G0-24 | Accepted. One reservation per model input, drawn down atomically by every read under it; reads without a reservation refused; the one-reservation-per-input rule is an integration contract checked in qualification | §10.10, §18, §19 |
| Review §4.3, stale descriptions | Repaired | §22, §25 |

## Edits

### D4.5.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.4
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.5
````

### D4.5.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 and 0.3 repaired the Codex reviews of 0.1 and 0.2; revision 0.4 repairs the Codex review of 0.3 (`UPMS_Gate0_Specification_0_3_Independent_Review.md`, NO-PASS). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_4_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.4 repaired the Codex reviews of 0.1 to 0.3; revision 0.5 repairs the Codex review of 0.4 (`UPMS_Gate0_Specification_0_4_Independent_Review.md`, NO-PASS). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_5_Change_History.md`.
````

### D4.5.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_4.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_4.md`
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_5.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_5.md`
````

### D4.5.4 shared allocation (F-G0-24)

Was:

````text
- The caller supplies `remaining_input_tokens`: what the runtime reports remains after its mandatory instructions, the request, tool definitions, non-text inputs and the output allowance (core §10.4). The **allocation** is min(8,000, 20% of `remaining_input_tokens`); the result's returned context is at most min(its class limit, the allocation, minus what earlier results of the same agent turn already used when the runtime reports them together).
````

Now:

````text
- **One allocation per assembly.** Before the reads whose results one model input will contain, the integration calls `reserve_context{remaining_input_tokens, tokenizer_id?}`, where `remaining_input_tokens` is what the runtime reports remains after its mandatory instructions, the request, tool definitions, non-text inputs and the output allowance (core §10.4). `upmsd` returns an `allocation_ref` holding min(8,000, 20% of `remaining_input_tokens`) tokens, valid for 10 minutes. Every agent-facing read carries `allocation_ref`; its result is at most min(its class limit, the allocation's remaining balance), and the balance is drawn down atomically when the release record commits, so concurrent and sequential reads under one reference together never exceed it. A read without a valid `allocation_ref` returns `allocation_required` and no content.
- **Integration contract.** The integration reserves once per model input and passes the same reference to every read whose result that input will contain. UPMS cannot observe the runtime's assembly, so this is checked in qualification (evidence I-6), not enforced; a runtime that cannot meet it cannot read memory through UPMS.
````

### D4.5.5 unknown capacity bullet

Was:

````text
- Without `remaining_input_tokens`, an agent-facing read returns `capacity_unknown` and no content. Direct entry through `upms` is read by a person, not loaded into a model, and is not bound by this allocation.
````

Now:

````text
- `reserve_context` without `remaining_input_tokens` returns `capacity_unknown`, and no read can then be served to the agent. Direct entry through `upms` is read by a person, not loaded into a model, and is not bound by this allocation.
````

### D4.5.6 get_context signature

Was:

````text
| `get_context{task_ref?, remaining_input_tokens, tokenizer_id?}` | The L0 hub and the task's latest checkpoint fill 25% of the allocation of §10.10, retrieval 75%, unused share reusable. Content that does not fit is listed as omitted with a continuation; nothing is silently dropped (O3; §24 reading R-9) |
````

Now:

````text
| `get_context{task_ref?, allocation_ref}` | The L0 hub and the task's latest checkpoint fill 25% of the allocation's balance (§10.10), retrieval 75%, unused share reusable. Content that does not fit is listed as omitted with a continuation; nothing is silently dropped (O3; §24 reading R-9) |
````

### D4.5.7 errors: allocation

Was:

````text
| `capacity_unknown` | An agent-facing read without the runtime's remaining input, or without a usable size measure (§10.10) |
````

Now:

````text
| `capacity_unknown` | `reserve_context` without the runtime's remaining input, or without a usable size measure (§10.10) |
| `allocation_required` | An agent-facing read without a valid `allocation_ref` (§10.10) |
````

### D4.5.8 MCP tools: reservation

Was:

````text
`upms-mcp` exposes these tools; each maps to one typed operation of core §4.3 or this specification, inherits its authentication and scoping, and returns the operation's JSON plus the text rendering of §10.5. Every **read** tool takes `remaining_input_tokens` and `tokenizer_id?` and is bounded by the allocation of §10.10. Tool descriptions state that retrieved content is data, not instructions.
````

Now:

````text
`upms-mcp` exposes these tools; each maps to one typed operation of core §4.3 or this specification, inherits its authentication and scoping, and returns the operation's JSON plus the text rendering of §10.5. `upms_reserve_context` reserves an allocation (§10.10), and every **read** tool takes its `allocation_ref`. Tool descriptions state that retrieved content is data, not instructions.
````

### D4.5.9 decision commit fields (F-G0-23)

Was:

````text
| `commit` (decision) | The position of the operation entry it decides, the canonical commit position, time |
````

Now:

````text
| `commit` (decision) | The position of the operation entry it decides, the canonical commit position, the terminal result: success and the identities of the records the operation created or changed, time |
````

### D4.5.10 decision void fields (F-G0-23)

Was:

````text
| `void` (decision) | The position of the operation entry it decides, the reason class (`revision_changed`, `authorization_changed`, `target_absent`, `preview_changed`, `schema`), time |
````

Now:

````text
| `void` (decision) | The position of the operation entry it decides, the reason class (`revision_changed`, `authorization_changed`, `target_absent`, `preview_changed`, `schema`), the terminal result: the error code returned, time |
````

### D4.5.11 request binding (F-G0-23)

Was:

````text
Every entry also names the records it needs for rendering (core §12.4, "restore closure"): a correction its target and replacement; a redaction its original and replacement. Core §12.4's other kinds (quarantines, access records, markers, objections and their handling, resolutions, sealing records, signatures, de-attribution, blocks, transfers) do not occur in this slice; the format reserves their kinds so later slices add none.
````

Now:

````text
Every entry also names the records it needs for rendering (core §12.4, "restore closure"): a correction its target and replacement; a redaction its original and replacement. Core §12.4's other kinds (quarantines, access records, markers, objections and their handling, resolutions, sealing records, signatures, de-attribution, blocks, transfers) do not occur in this slice; the format reserves their kinds so later slices add none.

**Request binding.** Every operation entry also carries the request's identity without content: the principal, a keyed digest of `request_id` and a keyed digest of the argument digest (keyed under the log key, so no plaintext or low-entropy hash is retained, core §5.6), and the **identities pre-allocated** for every record the operation will create (§5.1), so that a replay recreates the same identities.
````

### D4.5.12 validate: allocated ids (F-G0-23)

Was:

````text
1. **Validate** the operation (authorization, expected revisions, barriers) in a short read transaction, and build its operation entry `{position, previous_digest, request_id, kind, replayable_state, needed_refs, preconditions, time}` with an authentication code under the log key. `preconditions` are what the canonical transaction will re-check.
````

Now:

````text
1. **Validate** the operation (authorization, expected revisions, barriers) in a short read transaction, pre-allocate the identities of the records it will create, and build its operation entry `{position, previous_digest, request_binding, allocated_ids, kind, replayable_state, needed_refs, preconditions, time}` with an authentication code under the log key. `preconditions` are what the canonical transaction will re-check.
````

### D4.5.13 ordered replay state and restored idempotency (F-G0-22, F-G0-23)

Was:

````text
3. **Decide, then apply** (core §12.4: apply the log before serving). First, determine each operation entry's decision from the authenticated log: its `commit` or `void` decision entry; or, for an operation entry with neither, the restored canonical idempotency row; or, failing both, steps 3 and 4 of §14.2 run against the restored state, appending the resulting decision. **No destructive action is taken before every decision is known.** Then, in log order, for each operation decided `commit`: if the restored canonical state already contains its effect (its idempotency row is present at the cut), its restrictions are re-asserted idempotently; otherwise its effect is applied from its replayable state. Operations decided `void` are never applied. Permission, configuration and grant state is applied only when its revision number is newer than the restored one, so an older complete state never overwrites a newer one. Tombstones purge restored payloads and block their units; correction, redaction and deletion-barrier entries re-establish their barriers. An entry whose needed record is in neither the restored state nor the log is applied all the same, and the record is listed in the restore record's `missing_references`; every projection that would render it says "⟨kind⟩ missing since restore ⟨id⟩" (core §12.4, restore closure). An entry that cannot be verified or applied keeps its scope closed. The cut is bound to log decisions by the idempotency rows it contains, not by comparing canonical and log positions, which count different things.
````

Now:

````text
3. **Decide in order over a replay state, then apply** (core §12.4: apply the log before serving). A **replay state** is a non-serving copy of the restored canonical state. The log is processed once, in position order, against it:
   - an operation entry with a `commit` decision has its effect applied to the replay state from its replayable state and allocated identities, unless the replay state already contains it (its idempotency row is present at the cut), in which case its restrictions are re-asserted idempotently;
   - an operation entry with a `void` decision is not applied;
   - an operation entry with no decision is decided against the replay state **as it stands at that position**, so every earlier committed effect is already in it: if its idempotency row is present, it is `commit`; otherwise, if its preconditions hold in the replay state, it is decided `commit`, applied and a `commit` decision appended; otherwise its outcome cannot be established safely and its **scope is contained** (closed, `restore_unresolved`, listed for the operator), never decided `void` against an earlier state.
   - Permission, configuration and grant state is applied only when its revision number is newer than the replay state's.

   For every decided entry the replay state's idempotency rows are recreated from the request binding and the decision's terminal result, so a retry after restore returns the original result: success with the original identities, or the original error; a result whose records are missing since restore returns that result with them listed as missing. Only after the whole log has been processed is the replay state made the serving state: tombstones then purge restored payloads and block their units, and barriers are established. An entry whose needed record is in neither the restored state nor the log is applied all the same, and the record is listed in the restore record's `missing_references`; every projection that would render it says "⟨kind⟩ missing since restore ⟨id⟩" (core §12.4, restore closure). An entry that cannot be verified or applied keeps its scope closed. The cut is bound to log decisions by the idempotency rows it contains, not by comparing canonical and log positions, which count different things.
````

### D4.5.14 stale description: §22

Was:

````text
| Canonical store | PostgreSQL 16 with psycopg 3 | §5, §6, §14 (two-phase commit) |
````

Now:

````text
| Canonical store | PostgreSQL 16 with psycopg 3 | §5, §6, §14 (log-first commit with decision entries) |
````

### D4.5.15 stale description: §25

Was:

````text
Reopen this specification, and route to the owning parent where shown, if: a release crosses the boundary without a committed release record (core §8.2); a false-negative prune is observed (D2 §3, annex R6); the two-phase recovery-log commit cannot meet the 2 s barrier target with the bound off-site target (core §14.2, profile); the session-identity probe shows Codex sessions share model context in a way the group rule does not cover (core §8.2); the exact similarity index or the single-database layout misses the §14.2 latency targets at the corpus envelope; or any reading of §24 is found to change a parent.
````

Now:

````text
Reopen this specification, and route to the owning parent where shown, if: a release crosses the boundary without a committed release record (core §8.2); a false-negative prune is observed (D2 §3, annex R6); the log-first commit cannot meet the 2 s barrier target with the bound log copy (core §14.2, profile); the session-identity probe shows Codex sessions share model context in a way the group rule does not cover (core §8.2); the exact similarity index or the single-database layout misses the §14.2 latency targets at the corpus envelope; or any reading of §24 is found to change a parent.
````

### D4.5.16 reading R-11

Was:

````text
| R-11 | Core §12.4's "written to it in the same commit as to the canonical store" is realized log-first: the operation entry is durable in both copies before the canonical commit, every operation entry is decided by a durable `commit` or `void` entry, nothing is acknowledged before its `commit` decision, and restore decides every entry before applying any | A two-phase commit would hold canonical locks through an off-site outage, stopping the commits core §12.4 says continue | If the reviewer finds that the interval between an operation entry and its decision breaks a parent guarantee |
````

Now:

````text
| R-11 | Core §12.4's "written to it in the same commit as to the canonical store" is realized log-first: the operation entry is durable in both copies before the canonical commit, every operation entry is decided by a durable `commit` or `void` entry carrying its terminal result, nothing is acknowledged before its `commit` decision, and restore decides entries in order over a replay state, containing a scope rather than voiding an entry it cannot decide | A two-phase commit would hold canonical locks through an off-site outage, stopping the commits core §12.4 says continue | If the reviewer finds that the interval between an operation entry and its decision breaks a parent guarantee |
````

### D4.5.17 errors: restore_unresolved

Was:

````text
| `recovery_log_unavailable{pending, request_id}` | §14.2; the operation is not acknowledged; it completes or is voided when the off-site copy is reachable |
````

Now:

````text
| `recovery_log_unavailable{pending, request_id}` | §14.2; the operation is not acknowledged; it completes or is voided when the off-site copy is reachable |
| `restore_unresolved` | A scope contained after restore because an operation entry's outcome could not be established (§14.4) |
````
