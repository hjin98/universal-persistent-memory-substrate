# UPMS D4 Specification, Change Map (Candidate 0.45 → 0.46)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.46 repairs Astra's NO-PASS of the D4 0.45 package (`UPMS_D4_0_45_Backup_Repairs_Astra_Review.md`). It remains conditional on the owner's ratification of core 6.29 and annex 6.28.

| Finding | Repair | Where |
| --- | --- | --- |
| **SC-D445-01** | The owner's resolution request R is an ordinary logged operation of a new kind, `restore_resolution`. It carries §14.1's request binding and allocated identities, and it is decided by its own `commit` (or `void`) entry carrying R's result record. R's canonical transaction writes both R's idempotency row and the old entry's `dispositioned` row. The `disposition` decision of the old entry follows and names R. R is acknowledged only once both decisions are durable. At start-up, a `commit(R)` without its `disposition` appends the disposition from R's replayable state. Replay of `commit(R)` recreates both rows, so a retry of R with the same arguments returns R's result, and one with other arguments is `idempotency_conflict`. | §14.1, §14.2, §14.4 step 3 |
| **F-D445-01** | `archive_copy` admits closure `unknown`, with the inventory's meaning. A lifecycle transition keeps the archive's closure until evidence establishes a stronger value. | §14.1, §14.5 |

Evidence 1.48 adds the stimuli; profile 0.52 only names this revision. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_45.md` | `7c0d18cad0c40e6a099f87965ab1a1ad3f95b8292dbc4e4080f2ba63ed380eb4` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_46.md` | `154529a726316fadb1e3e2258d0cf5f244701f2d2e2c58e57bb121a87d51785c` |

## Edits

### 0.46.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.45
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.46
````

### 0.46.2 kind

Was:

````text
Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_45_Change_History.md`.
````

Now:

````text
**Revision 0.46** repairs Astra's NO-PASS of 0.45 (`UPMS_D4_0_45_Backup_Repairs_Astra_Review.md`). The owner's resolution request becomes a logged operation of kind `restore_resolution`, with its own binding, result and acknowledgement (SC-D445-01), and `archive_copy` admits closure `unknown` (F-D445-01). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_46_Change_History.md`.
````

### 0.46.3 bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_51.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_47.md` (the acceptance evidence).
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_52.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_48.md` (the acceptance evidence).
````

### 0.46.4 §14.1 restore_resolution and disposition

Was:

````text
| `disposition` (decision) | The position of the operation entry it resolves, the restore, the owner's choice (`set_aside` or `reissue`), the identity of the reissued request if any, the receipt; no historical outcome |
````

Now:

````text
| `restore_resolution` | The restore, the old entry's position, the choice (`set_aside` or `reissue`), and for `reissue` the identity pre-allocated for the new request; its request binding is §14.1's, like any operation entry (SC-D445-01) |
| `disposition` (decision) | The position of the operation entry it resolves, the position of the `restore_resolution` entry R that caused it, the choice, the receipt; no historical outcome |
````

### 0.46.5 §14.1 archive_copy closure

Was:

````text
| `archive_copy` | Archive identity, target identity, name, cut, closure (`closed`, or `undecided` with the positions), state, time |
````

Now:

````text
| `archive_copy` | Archive identity, target identity, name, cut, closure (`closed`, `undecided` with the positions, or `unknown`, F-D445-01), state, time; a transition keeps the archive's closure until evidence establishes a stronger value |
````

### 0.46.6 §14.2 start-up

Was:

````text
(d) each unresolved operation entry is decided: if the canonical store has its idempotency row with a committed outcome, a `commit` decision is appended; if it has a void outcome, a `void` decision is appended; if it has a `dispositioned` outcome, a `disposition` decision is appended from the row's receipt and nothing runs; otherwise steps 3 and 4 run against the current canonical state. An entry that already has a `disposition` decision is resolved, and start-up runs nothing for it (SC-D444-01).
````

Now:

````text
(d) each unresolved operation entry is decided: if the canonical store has its idempotency row with a committed outcome, a `commit` decision is appended; if it has a void outcome, a `void` decision is appended; if it has a `dispositioned` outcome, a `disposition` decision is appended from the row's receipt and nothing runs; otherwise steps 3 and 4 run against the current canonical state. An entry that already has a `disposition` decision is resolved, and start-up runs nothing for it (SC-D444-01). A `commit` of a `restore_resolution` entry R without the `disposition` it implies gets that `disposition` appended from R's replayable state (SC-D445-01).
````

### 0.46.7 §14.4 replay of R

Was:

````text
   - an operation entry with a `disposition` decision is not applied, and its idempotency row is recreated with outcome `dispositioned` and the disposition receipt, so a retry of the old request returns that receipt;
````

Now:

````text
   - an operation entry with a `disposition` decision is not applied, and its idempotency row is recreated with outcome `dispositioned` and the disposition receipt, so a retry of the old request returns that receipt. The `restore_resolution` entry R that caused it is replayed like any committed operation: its own idempotency row and result record are recreated from its request binding and decision, or, if the result record is missing since restore, from its receipt (SC-D445-01);
````

### 0.46.8 §14.4 resolution request

Was:

````text
   - **Both choices** commit an attributable **disposition**: its own request identity, a `disposition` decision entry for the old entry (§14.2), and the old request's idempotency row with outcome `dispositioned` and the receipt `unresolved_historical, dispositioned by ⟨disposition⟩`. Neither choice records a historical `commit` or `void`. A retry of the old request returns that receipt, never success.
````

Now:

````text
   - **Both choices** are an ordinary logged request R of kind `restore_resolution` (§14.1), with its own request identity, binding and allocated identities (SC-D445-01):
     - R's canonical transaction writes R's idempotency row and result record, and the old request's idempotency row with outcome `dispositioned` and the receipt `unresolved_historical, dispositioned by ⟨R⟩`.
     - The log then receives `commit(R)` and the old entry's `disposition` decision, which names R.
     - R is acknowledged only once both are durable.
     - Neither choice records a historical `commit` or `void` for the old entry. A retry of the old request returns its receipt, never success. A retry of R with the same arguments returns R's result; with other arguments, it is `idempotency_conflict` (§6.2).
````
