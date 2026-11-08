# UPMS implementation: Slice 1a-core

This package implements the accepted Slice 1a-core D4 specification 0.36 with its evidence specification 1.38 (`workplans/active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md`), under the proposed pilot profile 0.42. The specification governs; where this code and D4 0.36 differ, the code is wrong unless a reading below has been accepted.

The code was written by Claude (AI, Opus 5.5) under SSDP 7.2.1. It is not accepted: implementation acceptance needs independent review from outside the Claude family and the Gate 1a-core evidence. Gate 0 is not passed.

## Increments

**Increment 1, canonical store foundation** (reviewed NO-PASS by Astra in `workplans/active/UPMS_Slice_1a_Core_Increment_1_Astra_Review.md`, findings F-I1-01 to F-I1-11, all repaired; see "Review repairs" below):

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
| BCP 47 well-formedness | §5.2 (`span.language`) | `bcp47.py` |

**Increment 2, recovery log and capture parts** (not yet reviewed):

| Part | D4 | Module |
| --- | --- | --- |
| Recovery-log entries, local and off-site copies, start-up reconciliation (a)–(c) | §14.1, §14.2 | `recovery_log.py` |
| Log-first operations, steps 1–4 and start-up (d); `permission_revision` as the first kind | §14.2, §7.3 | `logged.py` |
| Payload object store | §8.2 steps 4–7, §3.2, §22 | `objectstore.py` |
| Language tags | §8.3 | `lang.py` |

Tests are in `tests/` and run against a real PostgreSQL 16 server (see `tests/README.md`).

## Readings this increment made (for review)

Each is a D4 concretization choice. If a reviewer finds that one changes the specification, it goes back to D4 (or further up), not into the code.

| ID | Reading | Basis |
| --- | --- | --- |
| I-1 | A row's protected fields (italic in §5.2) are serialized together as canonical JSON and sealed in one `sealed` column under the data key of the row's deletion unit. The unit is the row's own revision for `rendering`, `coordination`, `key_registry_entry`, `control`, `plan` and `result_record`; the event revision for `context_frame`; and, for `declaration`, the enclosing record revision it belongs to (an event revision for an event's declarations, the coordination record's own revision for a coordination record's, F-I1-10). The associated data binds tenant, unit and purpose. | §5.2 makes the fields, keys and constraints contract and leaves serialization and layout delegated; §15 |
| I-2 | Where a constraint needs a protected value (`key_registry_entry`'s unique identifier), the column holds a keyed hash (`identifier_hmac`) under the scope's index key. | §5.2 uniqueness with §9.6 keyed hashes |
| I-3 | The first **result** of a mutating call is stored: a success, or a **terminal refusal** from the allow-list `committer.TERMINAL` (validation and precondition outcomes such as `revision_conflict`, `forbidden`, `not_found_or_unauthorized`, `preview_changed`, `schema_unsupported`, `capture_rejected`, `quota_exceeded`, `declarations_required`). Outcomes that are not the call's result are never stored, so a retry with the same identity can complete: pending completion (`recovery_log_unavailable`), delivery and availability failures (`replica_unavailable`, `release_unavailable`, `payload_unavailable`), authentication, fencing, admission (`disk_reserve`) and any code not on the list. `barrier_deadline_failed` is not an outcome of the operation's commit: a barrier operation commits its restriction and reports the acknowledgement fence separately (§13.2), to be realized with §13 (F-I1-06). A refusal of a retry whose result is already stored never replaces that result. | §6.2 "success or error", read with §13.2 and §14.2 |
| I-4 | Result records live in their own table (`result_record`), each its own deletion unit. They are not rows of `record`, whose `kind` enumeration lists §5.3's kinds only. | §6.2, §5.3 |
| I-5 | The committer lease: a session advisory lock on the tenant plus the `committer` row's generation. A process may take over only after the holder's lease has expired; it then ends the holder's lock session. Safety rests on the generation check under `SELECT … FOR UPDATE` at the start of every canonical transaction, which also serializes commits per tenant; the lease and lock give mutual exclusion and liveness. Each commit renews the lease. Liveness limit: a stalled transaction of the old holder that holds the committer row lock delays the successor's first commit until it ends; the successor's acquire does not wait for it. | §6.1; evidence T10 (e) needs a second process to be able to start |
| I-6 | `scope.scope_key_ref` names the KMS scope key that wraps the scope's data, index and hub keys. | §15; a physical detail §5.2 does not list |
| I-7 | Principals (§4.1's built-in directory) and sessions (§4.3) are stored in `principal` and `session`; §5.2 does not list them but §4 needs them. `session_group_history` is append-only by grant. | §4.1, §4.3 |
| I-8 | `committed_at` is the database clock when the committing transaction passes its fence, not the instant of `COMMIT`. Positions, not times, order commits. | §5.1 |
| I-9 | Event channels are named `direct_entry`, `agent_note`, `captured_turn` and `task_checkpoint`; `archive_state` is `active` or `archived`. | §8.1, §5.2 name the channels' meanings, not their spellings |
| I-10 | The canonical serialization of logical arguments is JSON with sorted keys and no floating-point values. | §6.2 "a canonical serialization" |
| I-11 | `LocalKeyStore` (profile option c) is used until the owner's OpenBao deployment exists (D-126). It is **not a qualifying KMS**, and per-unit erasure is not claimed with it. | Profile 0.42 §3.6; §15 |
| I-12 | Language tags: the all-language detector picks the candidate language of a script run; a pilot candidate (English, Chinese) takes its confidence from a detector over the pilot languages only, any other candidate keeps its all-language confidence, and below 0.8 the tag is `und`. Runs of one script are not split by language, and Traditional and Simplified Chinese are both tagged `zh` (script `Hani`). | §8.3 and core §14.2's 0.8 threshold; over all languages plain English scores about 0.6, and over the pilot languages alone French is called English |
| I-13 | The idempotency row stores an HMAC-SHA-256, under the tenant's **request key**, of the tenant, principal, `request_id` and argument digest; never the unkeyed argument digest, which would let a copy of the database confirm guessed content (F-I1-01). The request key is held by `upmsd` like the recovery-log key: KMS state that `upms init` creates and the secondary node must hold (§15), until which it is supplied by the caller. | Core §5.6; §6.2 |

## Review repairs (increment 1)

| Finding | Repair | Test |
| --- | --- | --- |
| F-I1-01 unkeyed argument digest | Keyed `request_digest` (I-13) | `ReviewRepairs.test_f01_no_unkeyed_argument_digest` |
| F-I1-02 key-cache race, transaction-local lifetime | Per-subject invalidation count: an unwrap overlapping a barrier is redone; a transaction's copy expires 60 s after its unwrap | `test_f02_unwrap_overlapping_a_barrier_is_redone`, `test_f02_transaction_copy_expires` |
| F-I1-03 runtime schema check | `upms_core` may read the migration record; `acquire` runs `require_current` first | `test_f03_runtime_role_checks_schema`, `Roles.test_migration_record_readable_only_by_core` |
| F-I1-04 replay before authorization | Mandatory `authorize` phase before any stored result is returned | `test_f04_replay_is_authorized_first`, `test_f04_new_request_refused_by_authorization_is_void` |
| F-I1-05 pre-allocated result identity | `commit(result_id=…)`, used on both terminal paths; log-first entries carry `result_id` | `test_f05_preallocated_result_identity` |
| F-I1-06 pending barrier stored as void | Allow-list of terminal refusals (I-3) | `test_f06_pending_and_unknown_outcomes_are_not_stored` |
| F-I1-07 release records | `record.kind` includes `release`; `release.release_id` references `record` | `RecordKinds` |
| F-I1-08 BCP 47 | `bcp47.is_well_formed` (RFC 5646 grammar, no repeated variant or singleton); the SQL constraint is a superset | `test_bcp47` |
| F-I1-09 deleted result content | `open_result` returns the surviving receipt with `result_content_deleted` | `test_f09_deleted_result_content_keeps_its_receipt` |
| F-I1-10 declaration unit | I-1 corrected | — |
| F-I1-11 probe result comparison | `p1_migrations.py` compares each recovered result, result identity and position with the acknowledged ones and checks position order | `probes/gate0/results/p1_migrations.json` |

Schema version 1 was corrected in place rather than by later migrations, since no deployed database exists; its digest changed accordingly.

## Not yet implemented

Owed by later increments, so not claimed by the tests:
- restore (§14.4) and the networked off-site log copy with its 5 s deadline (§14.2; P-3 needs the secondary node);
- the capture operations (§8.1–§8.2, §8.4): limits, never-store checks, quota, context frames, declarations, the processing record of language tags, and the ingestion-identity conflict of T10 (c);
- outbox consumers (T10 d, f);
- authorization (§7), sessions and release records (§4.3, §13);
- the serving plane and retrieval (§9, §10);
- lifecycle operations (§12), key rotation and destruction (§15);
- `upms init` deployment: role credentials, `pg_hba` and the socket.

Checks the database cannot enforce alone are also owed by the operations that write the rows: span coverage of the payload, ancestry acyclicity, and `control` and `deletion` state transitions.
