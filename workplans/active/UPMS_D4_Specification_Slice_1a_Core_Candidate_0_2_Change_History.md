# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.1 → 0.2)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.2 repairs the Codex review of 0.1 (`UPMS_Gate0_Specification_0_1_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.1, the edits give 0.2 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_1.md` | `b17c556e7e25a1360c74ea5f8c3e6a20779109dad2d31807a3828a93e3efb070` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2.md` | `00324b0f1c6e2f886b64f5e36a97ffeea2850cf8e6b9f58b2ea83bd718fb1b9a` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC-G0-01 | Accepted; routed to the owner as the proposed D-123. The three surfaces are built only once D-123 is decided, and the cases needing them are blocked on it, not passed | §21, §12.1, §14.4; proposed decision record |
| F-G0-01 | Accepted. Release rights now run to the send owner: `committed → sending` is atomic with barriers, fenced rights cannot begin sending, `sending` rights are bounded and the barrier waits for them | §2, §5.2, §13.2, §18 |
| F-G0-02 | Accepted. The log decides: a locally durable entry is never rolled back; an unacknowledged off-site append leaves the transaction in doubt until a resolver completes it; start-up reconciliation is specified | §14.2, §18 |
| F-G0-03 | Accepted. Each log kind carries replayable state and its needed references; restore applies entries without their canonical rows and renders missing records | §14.1, §14.4 |
| F-G0-04 | Accepted. Fault classes with their durability; a secondary node for node loss; payload mirror; recovery cuts across database, payloads and keys | §2, §8.2, §14.3, §14.4, R-10 |
| F-G0-05 | Accepted. The allowance uses the runtime's remaining input; without it a fixed conservative allowance is marked unverified; a substitute tokenizer must overestimate | §10.8, R-9 |
| F-G0-06 | Accepted. Agent notes carry M plus the union of their session group's released classes | §8.1, R-5 |
| F-G0-07 | Accepted. Checks 1, 2 and 4 for recorded decisions with the withdrawn-record label and exposure reference; decision kinds limited | §5.2, §12.1, R-8 |
| F-G0-09 | Accepted. Candidate cap, work budget and page limit are separate events | §16 |
| F-G0-10 item 2 | Accepted. Start-up rename recovery | §8.2 step 7 |
| R-1, R-7 assessments | R-1: allocation enforced and host free space monitored. R-7: membership history and immutable releases recorded | §16, §4.3, §5.2 |

## Edits

### D4.2.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.1
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.2
````

### D4.2.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revision 0.2 repairs the Codex review of 0.1 (`UPMS_Gate0_Specification_0_1_Independent_Review.md`, NO-PASS); the change map is `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md`.
````

### D4.2.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_1.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_1.md` (the acceptance evidence).
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_2.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2.md` (the acceptance evidence). Three surfaces this slice uses are marked beyond the requested deliverable by D1 1.20 §11 and are built only once the owner decides the proposed D-123 (`UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md`); each place that uses one says so.
````

### D4.2.4 terms

Was:

````text
| **Direct entry** | Input the owner types into the UPMS command line, observed with trustworthy span marking (source class A, core §7.1) |
````

Now:

````text
| **Direct entry** | Input the owner types into the UPMS command line, observed with trustworthy span marking (source class A, core §7.1) |
| **Send owner** | The process whose write crosses the controlled boundary: `upms-mcp` writing a tool result to Codex, or `upms` writing to the owner's terminal. A release has crossed the boundary only when its send owner has written it (§13) |
| **Fault class** | One of: process failure; loss of the primary node; loss of the primary site; logical corruption or operator error. Each has its own recovery contract (§14.3) |
````

### D4.2.5 sessions: membership history

Was:

````text
- Every release and every write from the session names its `session_id`. Direct entry through `upms` has no session and carries no release ancestry (T63).
````

Now:

````text
- Every release and every write from the session names its `session_id`.
- Group membership is an append-only history `(session_id, group_id, from_position)`, so an exposure edge (§13.3) expands to exactly the releases it covers, and release contents are immutable once committed.
- Direct entry through `upms` has no session and carries no release ancestry (T63).
````

### D4.2.6 table: coordination

Was:

````text
| `coordination` | `revision_id` | `coord_kind` (`decision`, `commitment`, `blocker`, `ownership_claim`, `interface_agreement`), `key_ref`, *`value`*, `author`, `scope`, `due?`, `supersedes?`, `status` (`open`, `superseded`, `fulfilled`, `released`, `withdrawn`), `decision?` | `decision.status` is `reported` or `recorded` only in this slice (§12.1) |
````

Now:

````text
| `coordination` | `revision_id` | `coord_kind` (`decision`, `commitment`, `blocker`, `ownership_claim`, `interface_agreement`), `key_ref`, *`value`*, `author`, `scope`, `due?`, `supersedes?`, `status` (`open`, `superseded`, `fulfilled`, `released`, `withdrawn`), `decision?` (`decision_kind`, `decider`, `authority_basis_ref`, *`purpose`*, `effective_interval`, `basis_records[]` by exact revision, `exposure_ref`, `status`) | `decision.status` is `reported` or `recorded` only in this slice; `decision_kind` limited as §12.1 states |
````

### D4.2.7 table: release_right

Was:

````text
| `release_right` | `right_id` | `release_scope_set`, `barrier_epochs_at_check`, `state` (`held`, `sent`, `cancelled`, `fenced`), `deadline` | §13.2 |
````

Now:

````text
| `release_right` | `right_id` | `release_id?`, `send_owner_connection`, `release_scope_set`, `barrier_epochs_at_check`, `state` (`held`, `committed`, `sending`, `sent`, `cancelled`, `fenced`, `aborted`), `deadline` | Transitions only as §13.2 states |
````

### D4.2.8 table: restore, backup inventory, group history

Was:

````text
| `restore_record` | `restore_id` | `backup_position`, `log_position_applied`, `gap_interval` | §14.4 |
````

Now:

````text
| `restore_record` | `restore_id` | `fault_class`, `backup_position`, `log_position_applied`, `gap_interval`, `missing_references[]` | §14.4 |
| `backup_inventory` | `backup_id` | `kind` (`base`, `wal_segment`, `payload_snapshot`, `key_inventory_snapshot`), `covered_positions`, `location`, `rotation_due` | Read by deletion status (§12.6) |
| `session_group_history` | `(session_id, from_position)` | `group_id` | Append-only (§4.3) |
````

### D4.2.9 capture: save_note classes (F-G0-06)

Was:

````text
| `save_note` | `upms-mcp`, on the agent's tool call | **M** for text the agent wrote; **R** for text the agent marks as quoting the user or a pasted document; **X** for text the agent marks as from a web page, tool output or connector field not declared authoritative | The agent's marking can only add restriction: a span the agent leaves unmarked is M; no marking yields A or C (T64) |
````

Now:

````text
| `save_note` | `upms-mcp`, on the agent's tool call | **M plus the union of the source classes of everything released to the session's context-sharing group up to the write** (core §7.1: "Model-derived objects carry M plus the union of input classes"); in addition, a span the agent marks as quoting the user or a pasted document is **R**, and one it marks as from a web page, tool output or undeclared connector field is **X** | Marks can only add classes: no marking, and no content, yields A or C (T64). Restriction tags are not propagated this way: authored notes carry only the tags their writer sets (core §7.4) |
````

### D4.2.10 capture: payload step 4 (F-G0-04)

Was:

````text
4. **Payload**: generate the unit's data key; encrypt; write the object to staging under a run-owned name; `fsync` the object and its directory; read back and verify the authenticated digest.
````

Now:

````text
4. **Payload**: generate the unit's data key; encrypt; write the object to staging under a run-owned name; `fsync` the object and its directory; read back and verify the authenticated digest. Where the profile binds a secondary node (profile §3.5), the staged object is also written to the secondary's payload mirror and its durable acknowledgement awaited.
````

### D4.2.11 capture: acknowledge and startup recovery (F-G0-10)

Was:

````text
6. **Acknowledge** only after step 5's commit and the rename are durable. A crash before the commit leaves a staged object that the cleanup job removes after its run-owned expiry (1 h); a committed reference whose object is missing is reported `payload_unavailable` and repaired from backup, never invented (core §9.2).
````

Now:

````text
6. **Acknowledge** only after step 5's commit, the rename and, where bound, the mirror copy are durable. A crash before the commit leaves a staged object that the cleanup job removes after its run-owned expiry (1 h).
7. **Startup recovery.** At start, for every committed event whose committed object is missing: if a staged object with the event's run identity and digest exists, the rename is completed; otherwise the payload is fetched from the mirror or the newest backup that holds it; otherwise the event reads `payload_unavailable` and is listed for repair, never invented (core §9.2).
````

### D4.2.12 get_context (F-G0-05)

Was:

````text
| `get_context{task_ref?, budget_tokens}` | L0 hub and the task's latest checkpoint within 25% of `budget_tokens`, retrieval results within 75%; `budget_tokens` defaults to 8,000 and is capped at 8,000 (core §14.2). Content that does not fit is listed as omitted with a continuation; nothing mandatory is silently dropped (core §10.4, O3) |
````

Now:

````text
| `get_context{task_ref?, remaining_input_tokens?, tokenizer_id?}` | The allowance for UPMS extras is min(8,000, 20% of `remaining_input_tokens`) (core §14.2), where `remaining_input_tokens` is what the runtime reports after its mandatory instructions, the request, tool definitions, non-text inputs and the output allowance (core §10.4). The L0 hub and the task's latest checkpoint fill 25% of the allowance, retrieval 75%, unused share reusable. Sizes are measured with the model's actual tokenizer when `tokenizer_id` names one UPMS has; otherwise with the profile's conservative substitute, which must overestimate (profile §6, P-6), and the result is marked `capacity_measured_by: substitute`. When the runtime supplies no `remaining_input_tokens`, the allowance is the profile's fixed conservative allowance (2,000 tokens, proposed) and the result is marked `capacity_unverified: true`. Content that does not fit is listed as omitted with a continuation; nothing is silently dropped (O3; §24 reading R-9) |
````

### D4.2.13 decisions (F-G0-07, SC-G0-01)

Was:

````text
3. **Decisions** in this slice carry `decision_kind`, `decider`, `authority_basis_ref`, `purpose`, `effective_interval` and `basis_records[]`, with status `reported` or `recorded`. Integrity check 1 of core §6.9 applies (every basis record exists, is readable by the decider and is cited by exact revision); a basis that is a rendering (an unconfirmed interpretation) is refused for `recorded` and labeled for `reported` (check 2). `validated` is refused with `validated_not_accepted`: the personal scope names no decision-policy owner (core §6.9: "a scope that names none accepts no `validated` decision").
````

Now:

````text
3. **Decisions** in this slice carry the fields of §5.2 with status `reported` or `recorded`. Accepted `decision_kind`s are `outcome`, `inquiry` and, for `reported` only, `external`; `finalization`, `override` and `resolution` need a decision-policy owner, objections or signatures that this slice does not have and are refused with `decision_kind_unsupported`. `validated` is refused with `validated_not_accepted`: the personal scope names no decision-policy owner (core §6.9: "a scope that names none accepts no `validated` decision"). The integrity checks of core §6.9 that apply:
   - **Check 1** (every decision): every basis record exists, is readable by the decider and is cited by exact revision. A basis record its author has withdrawn or retracted is not refused; every projection labels the decision "cites a withdrawn record", and the label appears as soon as a later retraction applies (D-83; built once D-123 is decided).
   - **Check 2** (`recorded`): no basis record is an unconfirmed interpretation; a rendering as basis is refused. For `reported` the same finding is a label instead.
   - **Check 3** (every decision, label only): evaluated over the evidential routes that exist; this slice records none (no evidence relations), so every projection of an `outcome` decision says "evidential routes: none recorded in Slice 1", never "sound".
   - **Check 4** (`recorded`): `exposure_ref` resolves to committed release records whose positions precede the decision. From an agent session it is set by the core to the session's exposure (§13.3); by direct entry the decider selects release records of their own command-line views, or declares that no UPMS view was used, which is rendered "decided without cited UPMS views". A `reported` decision may have none.
   - **Check 5** (every decision): signatures bind the exact revision; this slice has no signing operation, so no decision carries signatures and none is rendered as signed.
   - **Check 6**: applies only to `resolution`, which is refused.
   Decisions render with their status (`reported`, `recorded`) as "decided by ⟨decider⟩ under ⟨authority basis⟩ for ⟨purpose⟩, effective ⟨interval⟩", never as in force (core §6.9); this decision-status surface is built once D-123 is decided.
````

### D4.2.14 release rights and send owner (F-G0-01)

Was:

````text
### 13.1 Every release is recorded first (Contract)

For every read operation, `upmsd` assembles the response, computes the exact set of released revisions, spans and hub lines, and commits a release record **before** writing the response to the socket. At that commit it checks the caller's current `read` on each released item; an item that fails is removed and the response reassembled (core §8.2). If the release record cannot commit, the caller gets `release_unavailable` and nothing else (core §13, T63).

### 13.2 Barriers and release rights (Contract)

- A read acquires a **release right** when it checks eligibility, recording the barrier epochs of the scopes it reads. The release-record commit verifies those epochs are unchanged for the released items; if a barrier intervened, affected items are revalidated or the release is rejected.
- A **barrier commit** (deletion, correction, redaction; quarantine is not in this slice) publishes its restriction and advances the scope's barrier epoch synchronously, invalidates cached eligibility, then waits until every release right with an older epoch over an affected scope is `sent`, `cancelled` or `fenced`. Fencing marks the right so its release-record commit fails. The acknowledgement target is 2 s (core §14.2). A right that cannot be resolved by the deadline causes `barrier_deadline_failed`: the request stays pending, nothing is falsely acknowledged (core §9.4, T02).
- The guarantee concerns future releases from UPMS; bytes already sent are reported as prior exposure by their release records.


````

Now:

````text
### 13.1 Every release is recorded first (Contract)

For every read operation, `upmsd` assembles the response, computes the exact set of released revisions, spans and hub lines, and commits a release record before handing the response to its send owner. At that commit it checks the caller's current `read` on each released item; an item that fails is removed and the response reassembled (core §8.2). If the release record cannot commit, the caller gets `release_unavailable` and nothing else (core §13, T63). A committed release record proves that UPMS released the content, not that anyone received or read it.

### 13.2 Barriers, release rights and the send owner (Contract)

A release crosses the controlled boundary only when its **send owner** writes it (§2). Release rights track it until then:

| From | To | By | Condition |
| --- | --- | --- | --- |
| — | `held` | `upmsd`, at the eligibility check | Records the barrier epochs of the scopes read |
| `held` | `committed` | The release-record commit | The recorded epochs are unchanged for every released item; otherwise affected items are revalidated or the release is rejected |
| `committed` | `sending` | The send owner's `begin_send{right_id}` call, answered by `upmsd` | Atomic with barriers: refused if the right is `fenced`. Only a `sending` right may be written by its send owner |
| `sending` | `sent` | The send owner's `end_send{right_id}` after its write completes | — |
| `held`, `committed` | `fenced` | A barrier commit | The send owner, on its next `begin_send`, gets `release_revoked` and writes nothing; the release record gets an attributed `revoked` control |
| `sending` | `aborted` | `upmsd`, when the send owner's connection closes before `end_send` | The bytes may have partly crossed; the release record keeps them as prior exposure |
| `held`, `committed` | `cancelled` | The reader, before sending | — |

A **barrier commit** (deletion, correction, redaction; quarantine is not in this slice) publishes its restriction and advances the scope's barrier epoch synchronously, invalidates cached eligibility, regenerates affected hub lines synchronously (§11.2), fences every right in `held` or `committed` with an older epoch over an affected scope, then waits until no such right is `sending`. A send owner's write is bounded (a tool result is at most the returned-context limit, written with a 1 s timeout; on timeout it closes its stream), so a `sending` right ends `sent` or `aborted`. The acknowledgement target is 2 s (core §14.2). If a right is still `sending` at the deadline, the barrier fails with `barrier_deadline_failed`: the request stays pending and nothing is falsely acknowledged (core §9.4, T02). The guarantee concerns future releases from UPMS; bytes already sent, including from `aborted` rights, are reported as prior exposure by their release records.


````

### D4.2.15 recovery log, faults and restore (F-G0-02 to F-G0-04)

Was:

````text
### 14.1 What the recovery log holds in this slice (Contract)

Deletion tombstones (opaque identity, unit, time, request identity); permission revisions; scope-configuration revisions that narrow (processor eligibility, quota); restriction-tag additions; corrections and redactions (as controls, by identity); deletion requests and their barriers; restore records. Core §12.4's other kinds (quarantines, access records, markers, objections and their handling, resolutions, sealing records, signatures, de-attribution, blocks, transfers) do not occur in this slice; the log format reserves their kinds so that later slices add none. Entries hold identities, kinds, times and reason classes only, never payload (core §12.4).

### 14.2 Atomic write with the canonical store (Contract)

A transaction that writes a log entry commits by two-phase commit:
1. `PREPARE TRANSACTION` on PostgreSQL with transaction identity `x`;
2. append the entry `{position, previous_digest, x, kind, refs, time}` with an authentication code under the log key (held in the KMS) to the local log file, `fsync`; send it to the off-site copy and wait for its durable acknowledgement;
3. `COMMIT PREPARED x`.

At start, `upmsd` reconciles: a prepared transaction whose `x` is in the log is committed; one whose `x` is not is rolled back. Positions are monotone and the chain is verified on read. If the off-site copy does not acknowledge within 5 s, the prepared transaction is rolled back and the caller gets `recovery_log_unavailable`; a retry with the same `request_id` commits at most once (core §12.4, §13, D-84). Reads and commits that write no log entry continue.

### 14.3 Backups (Contract; tools an initial default)

- Base backups daily and continuous write-ahead-log archiving (`archive_timeout = 60 s`), encrypted on the host before they leave it, copied to the off-site target; payload objects (already ciphertext) and the key inventory copied with them.
- A **backup inventory** records each backup's identity, covered commit-position range, location and rotation date; rotation within 7 days (core §14.2). Deletion status reads it to list backups awaiting rotation.
- The backup service never serves retrieval; restore access is a protected operation recorded as a control.

### 14.4 Restore (Contract)

`upms restore --from <backup>`:
1. restore the canonical base backup and replay archived write-ahead logs to the latest available position;
2. restore payload objects and the key inventory to the same point;
3. fetch the off-site recovery log, verify its chain, and **prove that it holds the latest position** (the off-site head's authenticated position). If it cannot, the instance stays closed: no serving and no derivation (core §12.4, §13, T13);
4. apply every log entry after the backup's position before serving: tombstones delete restored payloads and block their units; permission, configuration and tag entries are reapplied; corrections and redactions re-establish their barriers;
5. commit a **restore record** naming the canonical backup position and the log position applied; every coverage line and every history read the gap could affect says "records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing (restore ⟨id⟩)";
6. serve in R12's order: the fidelity plane with the log proven, then E0; E1 and summaries restored from a compatible backup or rebuilt; A rebuilt last. Until a tier is back, execution coverage names it unavailable, and no answer states absence through it (T156).

Deleted content is never resurrected: a restored payload whose unit has a tombstone is purged before serving, and identity reuse is impossible (§5.1).


````

Now:

````text
### 14.1 What the recovery log holds in this slice (Contract)

Each entry carries the **replayable state** needed to re-establish its restriction without the canonical row it came from, and only identities, kinds, times, reason classes and access metadata, never payload (core §12.4):

| Kind | Replayable state |
| --- | --- |
| `tombstone` | Unit identity and kind, deletion request identity, time |
| `permission_revision` | Scope identity, revision number, the complete entry list (principals and rights) |
| `scope_config` | Scope identity, revision number, the complete eligible-processor list, quota, default session grant |
| `restriction_tag` | Target identity, tag |
| `correction` | Target revision identity, `replacement` or `retraction`, replacement revision identity if any |
| `redaction` | Original revision identity, replacement revision identity, removed byte ranges as offsets only |
| `deletion_barrier` | Deletion identity, target unit identities |
| `restore` | Restore record identity, positions |

Every entry also names the records it needs for rendering (core §12.4, "restore closure"): a correction its target and replacement; a redaction its original and replacement. Core §12.4's other kinds (quarantines, access records, markers, objections and their handling, resolutions, sealing records, signatures, de-attribution, blocks, transfers) do not occur in this slice; the format reserves their kinds so later slices add none.

### 14.2 One outcome for the canonical store and the log (Contract)

A transaction that writes a log entry is decided by the log:
1. `PREPARE TRANSACTION` on PostgreSQL under identity `x`. If preparation fails, nothing is written and the caller gets the error.
2. Append the entry `{position, previous_digest, x, kind, replayable_state, needed_refs, time}`, with an authentication code under the log key, to the local log and `fsync`. If the local append fails, roll back `x`; the caller gets `recovery_log_unavailable`.
3. Send the entry to the off-site copy, which appends it at the same position idempotently (an entry already present at that position with the same digest is acknowledged again) and acknowledges after durability.
4. On acknowledgement, `COMMIT PREPARED x`, record the result under the request's idempotency row, and acknowledge the caller.
5. Without acknowledgement within 5 s, `x` stays **prepared (in doubt)**: it is never rolled back once its entry is durable locally, because the off-site copy may hold it. The caller gets `recovery_log_unavailable{in_doubt, request_id}`, which is not an acknowledgement. A resolver retries step 3 until the off-site copy holds the entry, then performs step 4. A retry with the same `request_id` returns `in_doubt` until then and the stored result after (core §12.4, D-84).

Positions are monotone; the off-site copy accepts position `p + 1` only after `p`, so while an entry is in doubt every later log-writing commit waits or fails `recovery_log_unavailable`. Reads and commits that write no log entry continue.

**Start and reconciliation.** At start, before serving: every prepared transaction whose entry is in the local log is resolved by steps 3 and 4; every prepared transaction with no local entry is rolled back (it never reached step 2); every local entry with no prepared or committed transaction is an inconsistency that closes the instance until an operator resolves it. The off-site head is compared with the local head; an off-site position beyond the local one (local log lost) is copied back before serving.

### 14.3 Fault classes, durability and backups (Contract; tools an initial default)

| Fault class | Durability required by core §14.2 | How this instance meets it |
| --- | --- | --- |
| Process failure | No loss of acknowledged commits | PostgreSQL synchronous commit; payloads durable before acknowledgement (§8.2); the log local and off-site (§14.2) |
| Loss of the primary node | No loss of acknowledged commits | Requires a **secondary node** with a synchronous PostgreSQL standby, the payload mirror and the off-site log copy (profile §3.5). Without one, the profile cannot claim this row (§24 reading R-10) |
| Loss of the primary site | Canonical RPO ≤ 15 min, log RPO 0, RTO ≤ 4 h | The secondary node off site; base backups and write-ahead-log archive copied to it |
| Logical corruption or operator error | Restore to a point, then the log | Base backups daily and write-ahead-log archiving (`archive_timeout = 60 s`), encrypted before leaving the host; payload snapshots and key-inventory snapshots with matching positions; rotation within 7 days (core §14.2) |

A **recovery cut** is a position `c` such that the canonical store at `c`, every payload referenced at or before `c` and the key inventory at `c` are all available. Backups are taken so that every base backup has a recovery cut; the backup inventory records it. The backup service never serves retrieval; restore access is a protected operation recorded as a control.

### 14.4 Restore (Contract)

`upms restore --fault-class <class> [--from <backup>]`:
1. **Node or site loss:** promote the secondary's standby; its payload mirror and log copy are the recovery state. **Corruption:** restore the base backup and write-ahead logs to a chosen recovery cut, with the payload and key-inventory snapshots of that cut.
2. Fetch the off-site recovery log, verify its chain and **prove that it holds the latest position** (the off-site head's authenticated position). If it cannot, the instance stays closed: no serving and no derivation (core §12.4, §13, T13).
3. Apply every log entry after the cut, in order, before serving, from its replayable state: tombstones purge restored payloads and block their units; permission and configuration entries set the complete state they carry; tag entries add tags; correction, redaction and deletion-barrier entries re-establish their barriers. An entry whose needed record is in neither the restored state nor the log is applied all the same, and the record is listed in the restore record's `missing_references`; every projection that would render it says "⟨kind⟩ missing since restore ⟨id⟩" (core §12.4, restore closure). An entry that cannot be verified or applied keeps its scope closed.
4. Commit a **restore record** naming the fault class, the cut and the log position applied. Every coverage line and every history read the gap could affect says "records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing (restore ⟨id⟩)" (core §12.4; this restore coverage line is built once D-123 is decided).
5. Serve in R12's order: the fidelity plane with the log proven, then E0; E1 and summaries restored from a compatible snapshot or rebuilt; A rebuilt last. Until a tier is back, execution coverage names it unavailable, and no answer states absence through it (T156).

Deleted content is never resurrected: a restored payload whose unit has a tombstone is purged before serving, and identity reuse is impossible (§5.1).


````

### D4.2.16 resources: disk admission (R-1)

Was:

````text
| Disk admission: reserve max(2 GiB, 20% of allocated capacity) | Nonessential ingestion (captures, indexing, embedding) stops before the reserve; barriers, deletion, purge, recovery-log writes and restrictive controls continue; `disk_reserve` reported; records are never deleted to make room (O6) |
````

Now:

````text
| Disk admission: reserve max(2 GiB, 20% of allocated capacity) | The allocation is enforced as a filesystem quota or a dedicated volume (profile §3.4), and both the allocation's free space and the host volume's free space are monitored continuously; nonessential ingestion (captures, indexing, embedding) stops when either falls below the reserve; barriers, deletion, purge, recovery-log writes and restrictive controls continue; `disk_reserve` reported; records are never deleted to make room (O6) |
````

### D4.2.17 resources: caps separated (F-G0-09)

Was:

````text
| Query limits: 200 candidates, 30 returned items, 2 s work budget | The plan stops with a lower-bound total and continuation (T165, T166) |
````

Now:

````text
| Candidate cap: 200 candidates | Candidate generation stops; the total is a lower bound; coverage records the event `candidate_cap` with a continuation |
| Work budget: 2 s of engine time | Execution stops; the total is a lower bound; coverage records `work_budget` with the unevaluated part (T166) |
| Page limit: 30 returned items | After complete execution the total is **exact**, `returned = 30`, and coverage records `page_limit` with a continuation (T165). A page limit is never reported as incomplete execution (D2 §6 item 3) |
````

### D4.2.18 errors

Was:

````text
| `release_unavailable` | §13.1 |
````

Now:

````text
| `release_unavailable` | §13.1 |
| `release_revoked` | A barrier fenced the release before its send owner began sending (§13.2) |
| `decision_kind_unsupported` | §12.1 |
````

### D4.2.19 errors: in doubt

Was:

````text
| `recovery_log_unavailable` | §14.2 |
````

Now:

````text
| `recovery_log_unavailable{in_doubt?, request_id}` | §14.2; `in_doubt` means the commit is not acknowledged and will complete when the off-site copy is reachable |
````

### D4.2.20 inspection surfaces (SC-G0-01)

Was:

````text
The surfaces that D1 §11 marks as beyond the requested deliverable are not built.
````

Now:

````text
Three surfaces this slice uses are marked beyond the requested deliverable by D1 1.20 §11: the restore coverage line (§14.4), decision status for `reported` and `recorded` decisions with its labels (§12.1), and the "cites a withdrawn record" label (§12.1). They are built only once the owner decides the proposed D-123; until then the cases that need them (T13's restore line, the decision parts of CO1 and T55) are blocked on that decision, not passed. Every other surface D1 §11 marks beyond the deliverable is not built.
````

### D4.2.21 reading R-1

Was:

````text
| R-1 | "Capacity" in the disk-admission row means the instance's allocated capacity (profile §2) | The host volume cannot satisfy the row as written | A D3 clarification of core §14.2 |
````

Now:

````text
| R-1 | "Capacity" in the disk-admission row means the instance's allocated capacity, enforced as a quota or dedicated volume, with the host volume's free space also monitored (profile §2, §16) | The host volume cannot satisfy the row as written | A D3 clarification of core §14.2 |
````

### D4.2.22 reading R-5 (F-G0-06)

Was:

````text
| R-5 | Agent-saved notes are class M unless the agent marks spans as relayed (R) or external (X); no marking yields A or C | Core §7.1: "Model-derived objects carry M plus the union of input classes"; T64 | — |
````

Now:

````text
| R-5 | An agent-saved note carries M plus the union of the source classes of everything released to its session's group before it, plus R or X for spans the agent marks; no marking yields A or C | Core §7.1: "Model-derived objects carry M plus the union of input classes"; release records are the only record of a session's inputs UPMS has, so their union is the conservative input set | — |
````

### D4.2.23 readings R-8 to R-10 (F-G0-07, F-G0-05, F-G0-04)

Was:

````text
| R-8 | Decisions in this slice are `reported` or `recorded` only, with integrity checks 1 and 2 of core §6.9 | The validated path, signatures and the remaining checks belong to Slice 2 | — |
````

Now:

````text
| R-8 | Decisions in this slice are `reported` or `recorded`, of kinds `outcome`, `inquiry` and (reported) `external`; core §6.9's checks 1, 2 and 4 apply as stated there, check 3 applies over the routes that exist (none in this slice), check 5 is vacuous without signing, and check 6's kind is refused | Kinds needing a policy owner, objections or signatures belong to later slices | — |
| R-9 | Context allocation needs the runtime's remaining input; through MCP, UPMS learns it only if the runtime supplies it, so without it UPMS returns a fixed conservative allowance marked unverified | Core §10.4 assumes the assembler knows the model's input limit; under the memory-service profile the runtime assembles context and UPMS supplies tool results | If probe P-6 shows Codex supplies the remaining input, the conservative path is unused; if a parent requires UPMS to guarantee fit without that input, it is a question for D3 |
| R-10 | Core §14.2's "no loss of acknowledged commits for … single-node failure" requires a secondary node with synchronous copies; a one-node instance cannot claim it | The row is a durability promise about losing the node that holds the data | The owner binds a secondary node, or the profile row is changed through D3 |
````

### D4.2.24 appendix

Was:

````text
- **Read directly for this text:** core 6.21 §§1.2–1.4, 3–5.9, 6, 7.1–7.4, 8, 9.1–9.6, 10.1–10.5, 11–14, 15 (the Slice 1a-core rows), 16–18; the retrieval-and-scale annex in full; D2 1.7 §§3, 6, 7, 10.6; the profile proposal.
````

Now:

````text
- **Read directly for this text:** core 6.21 §§1.2–1.4, 3–5.9, 6, 7.1–7.4, 8, 9.1–9.6, 10.1–10.5, 11–14, 15 (the Slice 1a-core rows), 16–18; the retrieval-and-scale annex in full; D2 1.7 §§3, 6, 7, 10.6; D1 1.20 §11; the profile proposal; for revision 0.2, the Codex review of 0.1.
````
