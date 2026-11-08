# UPMS implementation: Slice 1a-core

This package implements the accepted Slice 1a-core D4 specification 0.36 with its evidence specification 1.38 (`workplans/active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md`), under the proposed pilot profile 0.42. The specification governs; where this code and D4 0.36 differ, the code is wrong unless a reading below has been accepted.

The code was written by Claude (AI, Opus 5.5) under SSDP 7.2.1. It is not accepted: implementation acceptance needs independent review from outside the Claude family and the Gate 1a-core evidence. Gate 0 is not passed.

## Increment 1: canonical store foundation

| Part | D4 | Module |
| --- | --- | --- |
| Identifiers | §5.1 | `ids.py` |
| Typed errors | §18 | `errors.py` |
| Canonical serialization, argument digest | §6.2 | `canonical.py` |
| Canonical schema, roles and grants | §3.1, §3.2, §5.2 | `db/migrations/0001_canonical.sql` |
| Schema versions and migrations | §5.4 | `db/migrate.py` |
| Per-unit sealing, KMS boundary, key cache | §15 | `crypto.py` |
| Fenced committer, idempotency, result records, epochs, outbox | §6.1–§6.3 | `committer.py` |
| Tenant bootstrap | §4.1, §4.2, §4.4, core §7.3.8 | `bootstrap.py` |

Tests are in `tests/` and run against a real PostgreSQL 16 server (see `tests/README.md`).

## Readings this increment made (for review)

Each is a D4 concretization choice. If a reviewer finds that one changes the specification, it goes back to D4 (or further up), not into the code.

| ID | Reading | Basis |
| --- | --- | --- |
| I-1 | A row's protected fields (italic in §5.2) are serialized together as canonical JSON and sealed in one `sealed` column under the data key of the row's deletion unit. The unit is the row's own revision for `rendering`, `coordination`, `key_registry_entry`, `control`, `plan` and `result_record`, and the event revision for `context_frame` and `declaration`. The associated data binds tenant, unit and purpose. | §5.2 makes the fields, keys and constraints contract and leaves serialization and layout delegated; §15 |
| I-2 | Where a constraint needs a protected value (`key_registry_entry`'s unique identifier), the column holds a keyed hash (`identifier_hmac`) under the scope's index key. | §5.2 uniqueness with §9.6 keyed hashes |
| I-3 | The first result of a mutating call is stored, success or error, except for errors where storing is impossible or contradicts another rule: `unauthenticated`, `idempotency_conflict`, `fenced`, `recovery_log_unavailable` (§14.2: "pending until resolved"), `replica_unavailable` and `release_unavailable` (core §13: "retry with the same identity"), and `disk_reserve` (§16 refuses canonical writes at the reserve). | §6.2 "success or error" |
| I-4 | Result records live in their own table (`result_record`), each its own deletion unit. They are not rows of `record`, whose `kind` enumeration lists §5.3's kinds only. | §6.2, §5.3 |
| I-5 | The committer lease: a session advisory lock on the tenant plus the `committer` row's generation. A process may take over only after the holder's lease has expired; it then ends the holder's lock session. Safety rests on the generation check under `SELECT … FOR UPDATE` at the start of every canonical transaction, which also serializes commits per tenant; the lease and lock give mutual exclusion and liveness. Each commit renews the lease. | §6.1; evidence T10 (e) needs a second process to be able to start |
| I-6 | `scope.scope_key_ref` names the KMS scope key that wraps the scope's data, index and hub keys. | §15; a physical detail §5.2 does not list |
| I-7 | Principals (§4.1's built-in directory) and sessions (§4.3) are stored in `principal` and `session`; §5.2 does not list them but §4 needs them. `session_group_history` is append-only by grant. | §4.1, §4.3 |
| I-8 | `committed_at` is the database clock when the committing transaction passes its fence, not the instant of `COMMIT`. Positions, not times, order commits. | §5.1 |
| I-9 | Event channels are named `direct_entry`, `agent_note`, `captured_turn` and `task_checkpoint`; `archive_state` is `active` or `archived`. | §8.1, §5.2 name the channels' meanings, not their spellings |
| I-10 | The canonical serialization of logical arguments is JSON with sorted keys and no floating-point values. | §6.2 "a canonical serialization" |
| I-11 | `LocalKeyStore` (profile option c) is used until the owner's OpenBao deployment exists (D-126). It is **not a qualifying KMS**, and per-unit erasure is not claimed with it. | Profile 0.42 §3.6; §15 |

## Not yet implemented

Owed by later increments, so not claimed by the tests:
- the recovery log (log-first operations, decisions, reconciliation, §14.1–§14.2) and restore (§14.4);
- capture (§8): payload staging, the object store, limits, never-store checks, quota and the ingestion-identity conflict of T10 (c);
- outbox consumers (T10 d, f);
- authorization (§7), sessions and release records (§4.3, §13);
- the serving plane and retrieval (§9, §10);
- lifecycle operations (§12), key rotation and destruction (§15);
- `upms init` deployment: role credentials, `pg_hba` and the socket.

Checks the database cannot enforce alone are also owed by the operations that write the rows: span coverage of the payload, ancestry acyclicity, and `control` and `deletion` state transitions.
