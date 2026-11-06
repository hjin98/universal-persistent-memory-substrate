# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.5 → 0.6)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.6 repairs the Codex review of 0.5 (`UPMS_Gate0_Specification_0_5_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.5, the edits give 0.6 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_5.md` | `bdf610cf6705bd28444297a283f5caa929656aa33bcba6548c1a19133ad63744` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_6.md` | `4fc47969de9d161ddaebae2fc27b8b2d335fa787d40dc9789b8e3fdb5745f8f9` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC-G0-01 | Unchanged: owner-open as proposed D-123 | — |
| F-G0-25 | Accepted. Restore and start-up both decide by the idempotency row's recorded outcome; a void outcome gives `void` and no effect; conflicting or unreadable evidence contains the scope | §5.2, §14.4 |
| F-G0-26 | Accepted. Every first result is a protected result record; decisions carry a content-free terminal receipt naming it; retries return the record, or the receipt with the record listed as missing since restore | §5.2, §6.2, §14.1, §14.2, §14.4 |
| F-G0-27 | Accepted. Every content-bearing result, read or mutation, draws on the allocation; key offers and previews are paginated, with confirmation possible only after the whole preview or offer was released | §10.10, §12.1, §12.6, §19 |

## Edits

### D4.6.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.5
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.6
````

### D4.6.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.4 repaired the Codex reviews of 0.1 to 0.3; revision 0.5 repairs the Codex review of 0.4 (`UPMS_Gate0_Specification_0_4_Independent_Review.md`, NO-PASS). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_5_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.5 repaired the Codex reviews of 0.1 to 0.4; revision 0.6 repairs the Codex review of 0.5 (`UPMS_Gate0_Specification_0_5_Independent_Review.md`, NO-PASS). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_6_Change_History.md`.
````

### D4.6.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_5.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_5.md`
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_6.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_6.md`
````

### D4.6.4 table: idempotency outcome (F-G0-25, F-G0-26)

Was:

````text
| `idempotency` | `(tenant, principal, request_id)` | `argument_digest`, `result_ref` | Same identity and digest returns the stored result; a different digest is `idempotency_conflict` (core §4.3) |
````

Now:

````text
| `idempotency` | `(tenant, principal, request_id)` | `argument_digest`, `outcome` (`committed`, `void`), `result_ref` | Same identity and digest returns the stored result; a different digest is `idempotency_conflict` (core §4.3). `result_ref` names a **result record** (§6.2) |
````

### D4.6.5 idempotency and result records (F-G0-26)

Was:

````text
Every mutating call carries `request_id` (client-chosen, unique per principal) and, where it changes an existing record, `expected_revision`. Same `request_id` and same argument digest returns the first result; same `request_id` with a different digest returns `idempotency_conflict` (core §4.3). A stale `expected_revision` returns `revision_conflict` with the current revision, if the caller may read it.
````

Now:

````text
Every mutating call carries `request_id` (client-chosen, unique per principal) and, where it changes an existing record, `expected_revision`. Same `request_id` and same argument digest returns the first result; same `request_id` with a different digest returns `idempotency_conflict` (core §4.3). A stale `expected_revision` returns `revision_conflict` with the current revision, if the caller may read it.

**Result records.** The first result of every mutating call, success or error, is stored as a **result record**: a protected record (its own deletion unit, encrypted like any payload) holding the complete structured result, including content-bearing fields such as a fresh preview or a key offer. A retry returns that record. Deleting content a result record shows deletes it from the record too, under the ordinary lifecycle; the record's identity, outcome and error code survive (core §12.4: what outlives deletion carries no payload).
````

### D4.6.6 allocation covers mutation results (F-G0-27)

Was:

````text
Every read result returned to an agent session (`search`, `discover`, `get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`) counts as UPMS extras in the agent's context and is bounded by the allocation of core §14.2:
````

Now:

````text
Every result returned to an agent session that carries memory content, whether from a read (`search`, `discover`, `get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`) or from a mutation (a key offer, a deletion preview or fresh preview, a result record returned on retry, `deletion_status`), counts as UPMS extras in the agent's context and is bounded by the allocation of core §14.2:
````

### D4.6.7 key offer pagination (F-G0-27)

Was:

````text
1. **Key offer.** A call without `key_offer_ref` commits nothing and returns `key_offer{offer_id, similar_open_records[]}`: open records of the same kind, in scopes the caller can read, whose keys are similar by normalized label equality, edit distance ≤ 2, shared tokens or label-embedding similarity ≥ 0.85 (**initial default**), across languages. The second call carries `key_offer_ref` and `key_choice` (`reuse{key_id}`, `supersede{revision}`, `new{label, language}`) (core §5.4, T55).
````

Now:

````text
1. **Key offer.** A call without `key_offer_ref` commits nothing and returns `key_offer{offer_id, similar_open_records[]}`: open records of the same kind, in scopes the caller can read, whose keys are similar by normalized label equality, edit distance ≤ 2, shared tokens or label-embedding similarity ≥ 0.85 (**initial default**), across languages. From an agent session the offer is drawn from the call's `allocation_ref` (§10.10) and paginated with an exact count and a continuation when the balance does not hold it; the second call carries `key_offer_ref` and `key_choice` (`reuse{key_id}`, `supersede{revision}`, `new{label, language}`) and is accepted only after every page of the offer was released to the caller (core §5.4, T55).
````

### D4.6.8 preview pagination (F-G0-27)

Was:

````text
**Preview.** `delete_preview{targets: revisions[] | plan, request_id}` compiles the target set exactly (R8) and returns, limited to what the caller may read: the target revisions; their authored descendants (notes, checkpoints and coordination records citing or exposed to them), which **will not** be deleted and will show "input deleted"; coordination records whose basis cites them; the line "records you cannot see may depend on this", always present and never a count (core §12.3, T84); and a `confirmation_token` binding the plan, the digest of the target revision set, the caller's authorization context and the preconditions.
````

Now:

````text
**Preview.** `delete_preview{targets: revisions[] | plan, request_id, allocation_ref?}` compiles the target set exactly (R8) and returns, limited to what the caller may read: the target revisions; their authored descendants (notes, checkpoints and coordination records citing or exposed to them), which **will not** be deleted and will show "input deleted"; coordination records whose basis cites them; the line "records you cannot see may depend on this", always present and never a count (core §12.3, T84); and a `confirmation_token` binding the plan, the digest of the target revision set, the caller's authorization context and the preconditions. From an agent session the preview draws on `allocation_ref` (§10.10); when the balance does not hold it, it is paginated with an exact count and a continuation, and the `confirmation_token` is issued only with the page that completes the preview, so a confirmation always follows a preview whose every page was released to the requester.
````

### D4.6.9 confirm pagination (F-G0-27)

Was:

````text
**Confirm.** `delete_confirm{confirmation_token, request_id}` re-evaluates the plan at commit. If the target set, any effect or the authorization differs, it is refused with `preview_changed` and a fresh preview (R8, T153). Otherwise it commits the deletion request and its barrier.
````

Now:

````text
**Confirm.** `delete_confirm{confirmation_token, request_id, allocation_ref?}` re-evaluates the plan at commit. If the target set, any effect or the authorization differs, it is refused with `preview_changed` and a fresh preview, paginated under `allocation_ref` like any preview, with its own confirmation token issued on its completing page (R8, T153). Otherwise it commits the deletion request and its barrier.
````

### D4.6.10 MCP tools: allocation on every content result (F-G0-27)

Was:

````text
`upms-mcp` exposes these tools; each maps to one typed operation of core §4.3 or this specification, inherits its authentication and scoping, and returns the operation's JSON plus the text rendering of §10.5. `upms_reserve_context` reserves an allocation (§10.10), and every **read** tool takes its `allocation_ref`. Tool descriptions state that retrieved content is data, not instructions.
````

Now:

````text
`upms-mcp` exposes these tools; each maps to one typed operation of core §4.3 or this specification, inherits its authentication and scoping, and returns the operation's JSON plus the text rendering of §10.5. `upms_reserve_context` reserves an allocation (§10.10), and **every tool whose result can carry memory content**, read or mutation, takes its `allocation_ref`. Tool descriptions state that retrieved content is data, not instructions.
````

### D4.6.11 decision void receipt (F-G0-26)

Was:

````text
| `void` (decision) | The position of the operation entry it decides, the reason class (`revision_changed`, `authorization_changed`, `target_absent`, `preview_changed`, `schema`), the terminal result: the error code returned, time |
````

Now:

````text
| `void` (decision) | The position of the operation entry it decides, the reason class (`revision_changed`, `authorization_changed`, `target_absent`, `preview_changed`, `schema`), the **terminal receipt**: the error code, the identity of the result record holding the complete structured result, and its content-free fields (identities of the current revisions reported, the identity of a fresh confirmation token), time |
````

### D4.6.12 decide: result records (F-G0-26)

Was:

````text
4. **Decide.** Append a `commit` decision entry naming the operation entry and the canonical commit position, through step 2's local-then-off-site append; **then** acknowledge the caller. If step 3 fails any precondition or other terminal validation (a changed revision, changed authorization, an absent target, a changed preview, an unsupported schema), the canonical transaction does not commit; a canonical transaction records the outcome in the idempotency row; a `void` decision entry with the reason class is appended through step 2; and the caller gets the matching error (`revision_conflict`, `forbidden`, `not_found_or_unauthorized`, `preview_changed`, `schema_unsupported`) with a fresh state or preview.
````

Now:

````text
4. **Decide.** Append a `commit` decision entry naming the operation entry, the canonical commit position and the result record's identity, through step 2's local-then-off-site append; **then** acknowledge the caller. If step 3 fails any precondition or other terminal validation (a changed revision, changed authorization, an absent target, a changed preview, an unsupported schema), the operation's canonical transaction does not commit; a separate canonical transaction writes the idempotency row with outcome `void` and the result record holding the matching error (`revision_conflict`, `forbidden`, `not_found_or_unauthorized`, `preview_changed`, `schema_unsupported`) with its fresh state or preview; a `void` decision entry with the reason class and the terminal receipt is appended through step 2; and the caller gets that result.
````

### D4.6.13 restore: recorded outcome (F-G0-25)

Was:

````text
   - an operation entry with no decision is decided against the replay state **as it stands at that position**, so every earlier committed effect is already in it: if its idempotency row is present, it is `commit`; otherwise, if its preconditions hold in the replay state, it is decided `commit`, applied and a `commit` decision appended; otherwise its outcome cannot be established safely and its **scope is contained** (closed, `restore_unresolved`, listed for the operator), never decided `void` against an earlier state.
````

Now:

````text
   - an operation entry with no decision is decided against the replay state **as it stands at that position**, so every earlier committed effect is already in it. If its idempotency row is present, its **recorded outcome** decides it: `committed` gives `commit`; `void` gives `void`, with no effect applied, and a `void` decision with the terminal receipt is appended; a row whose outcome conflicts with a decision entry or cannot be read contains the scope. If no row is present and its preconditions hold in the replay state, it is decided `commit`, applied and a `commit` decision appended; otherwise its outcome cannot be established safely and its **scope is contained** (closed, `restore_unresolved`, listed for the operator), never decided `void` against an earlier state. Start-up resolution (§14.2 (d)) applies the same rule.
````

### D4.6.14 restore: receipts (F-G0-26)

Was:

````text
For every decided entry the replay state's idempotency rows are recreated from the request binding and the decision's terminal result, so a retry after restore returns the original result: success with the original identities, or the original error; a result whose records are missing since restore returns that result with them listed as missing.
````

Now:

````text
For every decided entry the replay state's idempotency rows are recreated from the request binding and the decision's terminal receipt, so a retry after restore returns the original result record when it survives; when it is missing since restore, the retry returns the receipt (outcome, error code, the identities it names) with the result record listed as missing since restore ⟨id⟩, never a recomputed result.
````
