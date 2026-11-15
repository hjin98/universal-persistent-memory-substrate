# UPMS D4 Specification, Change Map (Candidate 0.44 → 0.45)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.45 repairs Astra's NO-PASS of the D4 0.44 package (`UPMS_D4_0_44_Backup_Repairs_Astra_Review.md`). It remains conditional on the owner's ratification of core 6.29 and annex 6.28.

| Finding | Repair | Where |
| --- | --- | --- |
| **SC-D444-01** | A disposition is a third kind of **decision entry**, `disposition`. It resolves its operation entry without stating a historical outcome, and its idempotency row has the new outcome `dispositioned`, whose result is the disposition receipt. Start-up treats a disposed entry as resolved and runs nothing for it. Restore recognizes a `disposition` decision in the log and a `dispositioned` row in the snapshot, and recreates the row with the receipt. Archive closure counts dispositions as decisions without calling them historical outcomes. R-11 is reconciled, and the `disposition` attestation subject is withdrawn in favor of the decision entry. | §5.2, §14.1, §14.2, §14.4 step 3, R-11 |
| **F-D444-01** | `P` is set to `H` before any wait. The 10-min deadline covers every wait and extension; at expiry `P` is frozen, and `undecided[]` is every operation entry at or before `P` without a decision at or before `P`. | §14.5 step 4 |
| **F-D444-02** | An archive's **closure** (`closed`, `undecided` with its positions, or `unknown`) is an inventory field independent of its lifecycle state. It is carried in `archive_copy` entries and kept by every status, protection and deletion-copy projection. Discovery reads it from the manifest, and replay reads it from the log. When neither is available it is `unknown`. An archive with undecided entries remains a listed copy for deletion. | §5.2, §14.1, §14.5, §12.6 |

F-D444-03 and F-D444-04 are repaired in evidence 1.47; profile 0.51 only names this revision. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_44.md` | `4cd5ca6c816eab209d13a699fb481889e7edac03eeab3787eb246d4341a1b31b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_45.md` | `7c0d18cad0c40e6a099f87965ab1a1ad3f95b8292dbc4e4080f2ba63ed380eb4` |

## Edits

### 0.45.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.44
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.45
````

### 0.45.2 kind

Was:

````text
Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_44_Change_History.md`.
````

Now:

````text
**Revision 0.45** repairs Astra's NO-PASS of 0.44 (`UPMS_D4_0_44_Backup_Repairs_Astra_Review.md`). A disposition becomes a third decision kind, with the idempotency outcome `dispositioned`, recognized by start-up, restore and archive closure (SC-D444-01). The closure loop's boundary is defined on every timeout path (F-D444-01). An archive's closure is a durable inventory field carried in the log (F-D444-02). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_45_Change_History.md`.
````

### 0.45.3 bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_50.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_46.md` (the acceptance evidence).
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_51.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_47.md` (the acceptance evidence).
````

### 0.45.4 §5.2 idempotency

Was:

````text
| `idempotency` | `(tenant, principal, request_id)` | `argument_digest`, `outcome` (`committed`, `void`), `result_ref` | Same identity and digest returns the stored result; a different digest is `idempotency_conflict` (core §4.3). `result_ref` names a **result record** (§6.2) |
````

Now:

````text
| `idempotency` | `(tenant, principal, request_id)` | `argument_digest`, `outcome` (`committed`, `void`, `dispositioned`), `result_ref` | Same identity and digest returns the stored result; a different digest is `idempotency_conflict` (core §4.3). `result_ref` names a **result record** (§6.2) |
````

### 0.45.5 §5.2 backup_inventory closure

Was:

````text
| `backup_inventory` | `backup_id` | `kind` (`base`, `wal_segment`, `payload_snapshot`, `key_inventory_snapshot`, `archive`), `covered_positions` (for an archive, its cut), `target?`, `name?`, `location`, `state` (§14.5 for archives), `exit_basis?` (`verified_removal`, `replaced`, `expired_by_provider_policy`, `attested`), `rotation_due` | Read by deletion status (§12.6) |
````

Now:

````text
| `backup_inventory` | `backup_id` | `kind` (`base`, `wal_segment`, `payload_snapshot`, `key_inventory_snapshot`, `archive`), `covered_positions` (for an archive, its cut), `target?`, `name?`, `location`, `state` (§14.5 for archives), `closure?` (for an archive: `closed`, `undecided` with the positions, or `unknown`; independent of `state`), `exit_basis?` (`verified_removal`, `replaced`, `expired_by_provider_policy`, `attested`), `rotation_due` | Read by deletion status (§12.6) |
````

### 0.45.6 §14.1 disposition decision

Was:

````text
| `void` (decision) | The position of the operation entry it decides, the reason class (`revision_changed`, `authorization_changed`, `target_absent`, `preview_changed`, `schema`), the **terminal receipt**: the error code, the identity of the result record holding the complete structured result, and its content-free fields (identities of the current revisions reported, the identity of a fresh confirmation token), time |
````

Now:

````text
| `void` (decision) | The position of the operation entry it decides, the reason class (`revision_changed`, `authorization_changed`, `target_absent`, `preview_changed`, `schema`), the **terminal receipt**: the error code, the identity of the result record holding the complete structured result, and its content-free fields (identities of the current revisions reported, the identity of a fresh confirmation token), time |
| `disposition` (decision) | The position of the operation entry it resolves, the restore, the owner's choice (`set_aside` or `reissue`), the identity of the reissued request if any, the receipt; no historical outcome |
````

### 0.45.7 §14.1 archive_copy closure

Was:

````text
| `archive_copy` | Archive identity, target identity, name, cut, state, time |
````

Now:

````text
| `archive_copy` | Archive identity, target identity, name, cut, closure (`closed`, or `undecided` with the positions), state, time |
````

### 0.45.8 §14.1 attestation

Was:

````text
| `attestation` | Typed, content-free subject, with time and attesting principal (F-D443-03): `reconcile` (restore, named targets, and per target the scan's listing time and outcome); `reconcile_none` (restore); `residual` (identity, target, and expiry time or `unknown`); `residual_exit` (identity, basis); `attest_copy` (deletion, copy); `attest_no_outside_copies` (deletion); `attest_continuity` (restore, candidate head, markers observed, and `yes` or `unknown`); `disposition` (restore, old entry's position, `set_aside` or `reissue`, and the new request's identity) |
````

Now:

````text
| `attestation` | Typed, content-free subject, with time and attesting principal (F-D443-03): `reconcile` (restore, named targets, and per target the scan's listing time and outcome); `reconcile_none` (restore); `residual` (identity, target, and expiry time or `unknown`); `residual_exit` (identity, basis); `attest_copy` (deletion, copy); `attest_no_outside_copies` (deletion); `attest_continuity` (restore, candidate head, markers observed, and `yes` or `unknown`) |
````

### 0.45.9 §14.2 decision kinds

Was:

````text
The recovery log holds two sorts of entries: **operation entries** (the kinds of §14.1 other than decisions), each carrying the operation's replayable state, and **decision entries** (`commit` or `void`), each deciding exactly one operation entry.
````

Now:

````text
The recovery log holds two sorts of entries: **operation entries** (the kinds of §14.1 other than decisions), each carrying the operation's replayable state, and **decision entries** (`commit`, `void`, or `disposition` after an owner's resolution, §14.4 step 3), each deciding exactly one operation entry. A `disposition` resolves its entry without stating whether the operation historically committed.
````

### 0.45.10 §14.2 start-up (d)

Was:

````text
(d) each unresolved operation entry is decided: if the canonical store has its idempotency row with a committed outcome, a `commit` decision is appended; if it has a void outcome, a `void` decision is appended; otherwise steps 3 and 4 run against the current canonical state.
````

Now:

````text
(d) each unresolved operation entry is decided: if the canonical store has its idempotency row with a committed outcome, a `commit` decision is appended; if it has a void outcome, a `void` decision is appended; if it has a `dispositioned` outcome, a `disposition` decision is appended from the row's receipt and nothing runs; otherwise steps 3 and 4 run against the current canonical state. An entry that already has a `disposition` decision is resolved, and start-up runs nothing for it (SC-D444-01).
````

### 0.45.11 §14.4 disposition applied

Was:

````text
   - an operation entry with a `void` decision is not applied;
````

Now:

````text
   - an operation entry with a `void` decision is not applied;
   - an operation entry with a `disposition` decision is not applied, and its idempotency row is recreated with outcome `dispositioned` and the disposition receipt, so a retry of the old request returns that receipt;
````

### 0.45.12 §14.4 recorded outcome

Was:

````text
If its idempotency row is present, its **recorded outcome** decides it: `committed` gives `commit`; `void` gives `void`, with no effect applied, and a `void` decision with the terminal receipt is appended;
````

Now:

````text
If its idempotency row is present, its **recorded outcome** decides it: `committed` gives `commit`; `void` gives `void`, with no effect applied, and a `void` decision with the terminal receipt is appended; `dispositioned` gives `disposition`, with no effect applied, and a `disposition` decision with the receipt is appended;
````

### 0.45.13 §14.4 disposition representation

Was:

````text
   - **Both choices** commit an attributable **disposition** (its own request identity; logged as an `attestation` of subject `disposition`). The old entry's outcome becomes `unresolved_historical, dispositioned by ⟨disposition⟩`, never a historical `commit` or `void`. A retry of the old request returns that receipt, never success.
````

Now:

````text
   - **Both choices** commit an attributable **disposition**: its own request identity, a `disposition` decision entry for the old entry (§14.2), and the old request's idempotency row with outcome `dispositioned` and the receipt `unresolved_historical, dispositioned by ⟨disposition⟩`. Neither choice records a historical `commit` or `void`. A retry of the old request returns that receipt, never success.
````

### 0.45.14 §14.5 closure loop

Was:

````text
4. **Log.** It copies a **decision-closed prefix**: a log position `P` such that every operation entry at or before `P` has its decision at or before `P` (SC-D443-01). The writer:
   - reads the head `H` after steps 1 to 3;
   - waits until every operation entry at or before `H` is decided;
   - sets `P` to the highest position among `H` and those decisions;
   - repeats for the operation entries that this extension added, until the prefix closes or 10 min (initial default) have passed.

   It then copies the log from its first entry through `P`. If the prefix did not close, every operation entry in it without a decision is listed in the manifest as `undecided[]`. Restore contains those entries' scopes (§14.4 step 3), and the inventory and the protection statement mark the archive `verified, with undecided entries`. The decisions of entries after `c` therefore travel with the archive whenever the prefix closes, and §14.4 step 3 applies a `commit` and skips a `void` instead of inferring either.
````

Now:

````text
4. **Log.** It copies a **decision-closed prefix**: a log position `P` such that every operation entry at or before `P` has its decision at or before `P` (SC-D443-01). The writer:
   - reads the head `H` after steps 1 to 3 and sets `P = H` before any wait;
   - waits for the decisions of the operation entries at or before `P`;
   - raises `P` to the highest position of a decision received;
   - repeats for the operation entries that this extension added, until the prefix closes or 10 min (initial default) have passed. A `disposition` counts as a decision here (§14.2), though it states no historical outcome.

   The deadline covers every wait and extension. At expiry `P` is frozen at its current value, and `undecided[]` is every operation entry at or before `P` without a decision at or before `P` (F-D444-01). The writer then copies the log from its first entry through `P`, and lists `undecided[]` in the manifest when it is not empty. Restore contains those entries' scopes (§14.4 step 3), and the archive's **closure** is recorded as `undecided` with those positions, otherwise as `closed` (§5.2). The decisions of entries after `c` therefore travel with the archive whenever the prefix closes, and §14.4 step 3 applies a `commit` and skips a `void` instead of inferring either.
````

### 0.45.15 §14.5 closure projections

Was:

````text
**Unresolved-copy entry.**
````

Now:

````text
**Closure in projections** (F-D444-02). Every status, protection and deletion-copy projection of an archive shows its closure next to its lifecycle state. Discovery reads the closure from the manifest; replay of the inventory reads it from the `archive_copy` entries. When neither is available, for example when the target is unreachable and the entry predates closure recording, the closure is `unknown`. An archive whose closure is `undecided` or `unknown` is still a listed copy for deletion (§12.6).

**Unresolved-copy entry.**
````

### 0.45.16 R-11

Was:

````text
| R-11 | Core §12.4's "written to it in the same commit as to the canonical store" is realized log-first: the operation entry is durable in both copies before the canonical commit, every operation entry is decided by a durable `commit` or `void` entry carrying its terminal result, nothing is acknowledged before its `commit` decision, and restore decides entries in order over a replay state, containing a scope rather than voiding an entry it cannot decide | A two-phase commit would hold canonical locks through an off-site outage, stopping the commits core §12.4 says continue | If the reviewer finds that the interval between an operation entry and its decision breaks a parent guarantee |
````

Now:

````text
| R-11 | Core §12.4's "written to it in the same commit as to the canonical store" is realized log-first: the operation entry is durable in both copies before the canonical commit, every operation entry is decided by a durable `commit` or `void` entry carrying its terminal result, or, after an owner's resolution on restore, by a `disposition` entry that states no historical outcome, nothing is acknowledged before its `commit` decision, and restore decides entries in order over a replay state, containing a scope rather than voiding an entry it cannot decide | A two-phase commit would hold canonical locks through an off-site outage, stopping the commits core §12.4 says continue | If the reviewer finds that the interval between an operation entry and its decision breaks a parent guarantee |
````
