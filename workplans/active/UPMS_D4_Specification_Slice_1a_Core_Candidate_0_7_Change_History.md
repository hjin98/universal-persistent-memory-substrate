# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.6 → 0.7)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.7 repairs the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.6, the edits give 0.7 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_6.md` | `4fc47969de9d161ddaebae2fc27b8b2d335fa787d40dc9789b8e3fdb5745f8f9` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_7.md` | `efae5aa1cd5873e23400ffdd9e023fcdc9badf0cfb0d47411c902c12dd30198b` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC-G0-01 | Unchanged: owner-open as proposed D-123 | — |
| F-G0-28 | Accepted. The digest covers logical arguments only; allocation, page and transport are delivery context; a retry under a new allocation returns the first result under current eligibility; delivery failures never change the recorded outcome | §6.2 |
| F-G0-29 | Accepted. Bulk deletions are scheduled one hour ahead, cancellable, re-validated at execution and durable across restarts; "bulk" is defined as reading R-12 | §5.2, §12.6, §18, §20, R-12 |
| Review §4.3, mutation responses | The release gate is stated for every content-bearing response, read or mutation | §13.1 |

## Edits

### D4.7.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.6
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.7
````

### D4.7.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.5 repaired the Codex reviews of 0.1 to 0.4; revision 0.6 repairs the Codex review of 0.5 (`UPMS_Gate0_Specification_0_5_Independent_Review.md`, NO-PASS). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_6_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.6 repaired the Codex reviews of 0.1 to 0.5; revision 0.7 repairs the Codex review of 0.6 (`UPMS_Gate0_Specification_0_6_Independent_Review.md`, NO-PASS). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_7_Change_History.md`.
````

### D4.7.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_6.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_6.md`
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_7.md`
````

### D4.7.4 logical arguments and delivery context (F-G0-28)

Was:

````text
Every mutating call carries `request_id` (client-chosen, unique per principal) and, where it changes an existing record, `expected_revision`. Same `request_id` and same argument digest returns the first result; same `request_id` with a different digest returns `idempotency_conflict` (core §4.3). A stale `expected_revision` returns `revision_conflict` with the current revision, if the caller may read it.
````

Now:

````text
Every mutating call carries `request_id` (client-chosen, unique per principal) and, where it changes an existing record, `expected_revision`. Same `request_id` and same argument digest returns the first result; same `request_id` with a different digest returns `idempotency_conflict` (core §4.3). A stale `expected_revision` returns `revision_conflict` with the current revision, if the caller may read it.

**Logical arguments and delivery context.** The argument digest covers only a call's **logical arguments**: the fields that define the operation, its targets and its preconditions (for `delete_confirm`, the confirmation token; for `record_coordination`, kind, key choice, value, due date, supersession, decision fields and declarations; and so on for each operation), in a canonical serialization. It never covers **delivery context**: `allocation_ref`, the page or continuation token of a result, and the transport. A retry with the same `request_id` and logical arguments but a new allocation or page is the same request: it returns the first result, delivered under the current allocation, with current eligibility checked at release (§13.1), paginated if the balance does not hold it. A delivery failure (`allocation_required`, `capacity_unknown`, `release_unavailable`) is returned without changing the operation's recorded outcome or result record, and a later retry can still receive that result.
````

### D4.7.5 release records for mutation responses (review §4.3)

Was:

````text
For every read operation, `upmsd` assembles the response, computes the exact set of released revisions, spans and hub lines, and commits a release record before handing the response to its send owner. At that commit it checks the caller's current `read` on each released item; an item that fails is removed and the response reassembled (core §8.2). If the release record cannot commit, the caller gets `release_unavailable` and nothing else (core §13, T63). A committed release record proves that UPMS released the content, not that anyone received or read it.
````

Now:

````text
For every response that carries memory content, from a read or from a mutation (previews, key offers, result records returned on retry, deletion status), `upmsd` assembles the response, computes the exact set of released revisions, spans and hub lines, and commits a release record before handing the response to its send owner. At that commit it checks the caller's current `read` on each released item; an item that fails is removed and the response reassembled (core §8.2). If the release record cannot commit, the caller gets `release_unavailable` and nothing else (core §13, T63). A committed release record proves that UPMS released the content, not that anyone received or read it.
````

### D4.7.6 table: deletion schedule (F-G0-29)

Was:

````text
| `deletion` | `deletion_id` | `request_ref`, `plan_ref`, `target_set_digest`, `target_revisions[]`, `state` (core §12.4 states), `surfaces[]` with per-surface state, `backup_listing[]`, `retained_exceptions[]` | §12.6 |
````

Now:

````text
| `deletion` | `deletion_id` | `request_ref`, `plan_ref`, `target_set_digest`, `target_revisions[]`, `bulk` (boolean), `execute_at?`, `state` (`scheduled`, `cancelled`, and the core §12.4 states), `surfaces[]` with per-surface state, `backup_listing[]`, `retained_exceptions[]` | §12.6 |
````

### D4.7.7 bulk delay (F-G0-29)

Was:

````text
**Lifecycle** (core §12.4): `requested → serving_blocked → purging → purged_live → complete`, with `purge_failed` on any failed surface or missed target. `serving_blocked` is acknowledged only after the tombstone is durable in the recovery log (§14) and the barrier fence completes (§13.2). The purge scheduler (§12.7) then cleans every surface.
````

Now:

````text
**Bulk deletions are delayed and cancellable** (core §14.2: "Bulk destructive delay: 1 h, cancellable"; core §7.3.6: "Bulk destructive operations (whole-scope deletion) require confirmation and a cancellable delay"). A deletion is **bulk** when its targets are selected by a plan rather than by explicit revision identities, when it names more than 100 units (**initial default**), or when it deletes a whole scope (§24 reading R-12). A confirmed bulk deletion commits as `scheduled` with `execute_at` = confirmation time + 1 h; nothing is blocked or purged yet, and its targets are served as before. `cancel_deletion{deletion_id, request_id}` by the requester or by direct entry moves it to `cancelled` before `execute_at`; a cancelled deletion never executes. At `execute_at`, the purge controller re-evaluates the plan, the target-set digest, the effects and the authorization: if any differs, the deletion moves to `cancelled` with reason `preview_changed`, its fresh preview is stored as its result record, and nothing is deleted; otherwise its barrier commits as below. The schedule is durable (a canonical control and a recovery-log operation entry), so a restart or a retry cannot execute it early: only the controller executes it, and only after `execute_at`. A deletion that is not bulk proceeds at confirmation.

**Lifecycle** (core §12.4): `requested → serving_blocked → purging → purged_live → complete` (preceded by `scheduled` for bulk deletions), with `purge_failed` on any failed surface or missed target. `serving_blocked` is acknowledged only after the tombstone is durable in the recovery log (§14) and the barrier fence completes (§13.2). The purge scheduler (§12.7) then cleans every surface.
````

### D4.7.8 CLI cancel-deletion (F-G0-29)

Was:

````text
`upms` is the owner's direct-entry front end: `init`, `add` (direct entry; `--file` is R), `search`, `discover`, `overview`, `context`, `history`, `correct`, `suppress`, `redact`, `delete` (preview, then an explicit confirmation prompt), `deletion-status`, `explain-access`, `approve` (escalations, §10.6), `set-permissions`, `set-session-grant`, `config`, `backup`, `restore`, `rebuild`, `status` (purge debt, storage growth by month, queue depth, coverage statistics, integration defects such as missing declarations).
````

Now:

````text
`upms` is the owner's direct-entry front end: `init`, `add` (direct entry; `--file` is R), `search`, `discover`, `overview`, `context`, `history`, `correct`, `suppress`, `redact`, `delete` (preview, then an explicit confirmation prompt; bulk deletions show their `execute_at`), `cancel-deletion`, `deletion-status`, `explain-access`, `approve` (escalations, §10.6), `set-permissions`, `set-session-grant`, `config`, `backup`, `restore`, `rebuild`, `status` (purge debt, scheduled deletions, storage growth by month, queue depth, coverage statistics, integration defects such as missing declarations).
````

### D4.7.9 log kinds: schedule and cancel (F-G0-29)

Was:

````text
| `deletion_barrier` | Deletion identity, target unit identities |
````

Now:

````text
| `deletion_barrier` | Deletion identity, target unit identities |
| `deletion_schedule` | Deletion identity, target-set digest, `execute_at` |
| `deletion_cancel` | Deletion identity, reason class (`requested`, `preview_changed`) |
````

### D4.7.10 reading R-12

Was:

````text
| R-11 | Core §12.4's "written to it in the same commit as to the canonical store" is realized log-first: the operation entry is durable in both copies before the canonical commit, every operation entry is decided by a durable `commit` or `void` entry carrying its terminal result, nothing is acknowledged before its `commit` decision, and restore decides entries in order over a replay state, containing a scope rather than voiding an entry it cannot decide | A two-phase commit would hold canonical locks through an off-site outage, stopping the commits core §12.4 says continue | If the reviewer finds that the interval between an operation entry and its decision breaks a parent guarantee |
````

Now:

````text
| R-11 | Core §12.4's "written to it in the same commit as to the canonical store" is realized log-first: the operation entry is durable in both copies before the canonical commit, every operation entry is decided by a durable `commit` or `void` entry carrying its terminal result, nothing is acknowledged before its `commit` decision, and restore decides entries in order over a replay state, containing a scope rather than voiding an entry it cannot decide | A two-phase commit would hold canonical locks through an off-site outage, stopping the commits core §12.4 says continue | If the reviewer finds that the interval between an operation entry and its decision breaks a parent guarantee |
| R-12 | "Bulk" means plan-selected targets, more than 100 units, or a whole scope | Core §7.3.6 names whole-scope deletion as its example and §14.2 gives the delay without a definition; plan-selected deletions are the case where the requester cannot see every target by identity | A D3 definition of "bulk" |
````

### D4.7.11 errors: cancelled

Was:

````text
| `preview_changed{fresh_preview}` | §12.6 |
````

Now:

````text
| `preview_changed{fresh_preview}` | §12.6 |
| `deletion_cancelled` | A scheduled bulk deletion was cancelled, by request or because its preview changed by `execute_at` (§12.6) |
````
