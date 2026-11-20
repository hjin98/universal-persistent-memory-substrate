# UPMS implementation: Slice 1a-core

This package implements the Slice 1a-core D4 specification. Increments 1 to 4 were written against D4 0.38 with evidence 1.40 (`workplans/active/UPMS_Owner_Ratification_D4_0_38_Evidence_1_40_2026-11-08.md`). Increment 5 is written against the accepted-current **D4 0.48 with evidence 1.50** (`workplans/active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md`), under the proposed pilot profile 0.54, and that is the specification that now governs. Where this code and D4 0.48 differ, the code is wrong unless a reading below has been accepted. D4 0.38 replaced 0.36 on 8 November 2026 with one rule change (D-150): at ordinary start-up a stale entry without a canonical row is decided `void`, and containment is restore's rule. D4 0.41's retrieval design is not yet realized. Increment 6 realizes the archive restore of D4 0.48 §14.4 and §14.6; what remains is under "Not yet implemented". **Since 20 November 2026 D4 0.51 with evidence 1.53 and profile 0.60 govern** (`workplans/active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md`). They add §14.7, credential replacement on restore (D-173), which **increment 6a** implements at library level (below); whether that closes SC-R6A-01 is for its review. D4 0.51 otherwise keeps D4 0.48's rules, so the readings below still apply.

Implementation continues before Gate 0 passes by owner decision D-151 (`workplans/active/UPMS_Owner_Decisions_Implementation_Startup_2026-11-08.md`).

The code was written by Claude (AI, Opus 5.5) under SSDP 7.2.1. It is not accepted: implementation acceptance needs independent review from outside the Claude family and the Gate 1a-core evidence. Gate 0 is not passed.

## Increments

**Increment 1, canonical store foundation** (reviewed NO-PASS by Astra in `workplans/active/UPMS_Slice_1a_Core_Increment_1_Astra_Review.md`; ten findings closed in the second review, F-I1-08 repaired again with F-I2-01; see "Review repairs" below):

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
| BCP 47 well-formedness, in Python and in the database's `span.language` constraint | §5.2 | `bcp47.py`, `canonical.bcp47_well_formed` |

**Increment 2, recovery log and capture parts** (reviewed NO-PASS by Astra in `workplans/active/UPMS_Slice_1a_Core_Increment_2_Astra_Review.md`; SERIOUS CHALLENGE SC-I2-01 and findings F-I2-01 to F-I2-12, all repaired; see "Review repairs (increment 2)" below):

| Part | D4 | Module |
| --- | --- | --- |
| Recovery-log entries, local and off-site copies, start-up reconciliation (a)–(c) | §14.1, §14.2 | `recovery_log.py` |
| Log-first operations, steps 1–4 and start-up (d); `permission_revision` as the first kind | §14.2, §7.3 | `logged.py` |
| Payload object store | §8.2 steps 4–7, §3.2, §22 | `objectstore.py` |
| Language tags | §8.3 | `lang.py` |

**Increment 3, operations** (reviewed NO-PASS by Astra in `workplans/active/UPMS_Slice_1a_Core_Increment_3_D4_0_37_Astra_Review.md`; findings F-I3-01 to F-I3-14 repaired, see "Review repairs (third review)" below):

| Part | D4 | Module |
| --- | --- | --- |
| Capture by direct entry: limits, never-store patterns, quota, staging, one canonical commit, publish | §8.1, §8.2, §8.4 | `capture.py` |
| Outbox consumers: watermark, deduplication, in-order blocking | §6.3 | `outbox.py` |
| Authentication and authorization: permissions, own-record entitlement, session grant, tags, tombstones, archive | §4.2, §4.4, §7.1, §7.2 | `authz.py` |
| Sessions and context-sharing groups | §4.3 | `sessions.py` |

**Increment 4, release** (reviewed NO-PASS by Astra in `workplans/active/UPMS_Slice_1a_Core_Increment_4_D4_0_38_Astra_Review.md`; findings F-I4-01 to F-I4-10 repaired, see "Review repairs (fourth review)" below):

| Part | D4 | Module |
| --- | --- | --- |
| Release rights, release records at the read re-check, barrier fencing and the bounded wait, exposure edges | §13 | `release.py` |

**Increment 5, optional backup: archives, targets and the protection statement** (D4 0.48 §14.5, §14.4 step 1, §15; core 6.29 §12.7; reviewed NO-PASS by Astra, findings F-I5B-01 to F-I5B-12 repaired, see "Review repairs (increment 5)" below):

| Part | D4 | Module |
| --- | --- | --- |
| Schema version 2: `backup_config`, archive rows in `backup_inventory` (state, closure, exit basis), the backup control kinds, the archive pin | §5.2, §14.5 | `db/migrations/0002_backup.sql` |
| The log's off-site copy is optional: with the replica disabled every entry is complete once local (modes `archive` and `none`); kinds `backup_config` and `archive_copy` | §14.1, §14.2 | `recovery_log.py` |
| The recovery kit; the signing key in the key store; the archive build (snapshot and cut, payloads under the pin, keys, the decision-closed log prefix with its deadline and closure, configuration); tar, zstd, `age` and the Ed25519 outer signature; validation in §14.4 step 1's order; test restore into a scratch database | §14.5, §14.4 step 1, §15, §22 | `archive.py` |
| Configuration and inventory as log-first operations; local, declared and rclone targets; the publication protocol, recovery after a crash and the copy policies; discovery; the protection statement and its L0 line | §14.5 | `backup.py` |
| Scope-key export and named secrets in the local key store | §15 | `crypto.py` |

Tests: `tests/test_backup.py` (108 tests; see `tests/README.md` for the evidence cases they realize in part).

**Increment 6, restore from an archive** (D4 0.48 §14.4 steps 1 to 4, §14.2 (d), §14.5 unresolved-copy entry, §14.6; core 6.29 §12.7; reviewed by Astra in six rounds, the sixth a **PASS within its stated scope** (`workplans/active/UPMS_Slice_1a_Core_Increment_6_Fifth_Repairs_Astra_Review.md`); SERIOUS CHALLENGE SC-R6A-01 open at D4; see "Review repairs (increment 6)" below). **Claim:** a restore library for the archive branch. Authenticated recovery after a machine loss is not claimed (SC-R6A-01):

| Part | D4 | Module |
| --- | --- | --- |
| Schema version 3: the restore record's proof, interval and unresolved entries; `unresolved_copy`; scope containment; the `dispositioned` outcome; receipt result records; `restore_ref`; ended sessions; the restore state | §5.2 | `db/migrations/0003_restore.sql` |
| Log kinds `restore_resolution`, `restore_review` and the `disposition` decision | §14.1, §14.2 | `recovery_log.py` |
| Start-up never decides a restore-unresolved entry; a dispositioned row decides by its receipt; after-commit implications | §14.2 (d), SC-D445-01 | `logged.py` |
| Load into a fresh instance; the proof from a surviving local log in place; `acknowledge-unproven`; replay in position order; the restore record; `resolve --set-aside | --reissue`; the restore review; status | §14.4, §14.6 | `restore.py` |
| The restore guard and receipt results | §14.4 | `committer.py` |
| Containment: who is served, ended sessions, deferred language processing | §14.6 | `authz.py`, `sessions.py`, `capture.py` |

Tests: `tests/test_restore.py` (33 tests).

**Increment 6a, credential replacement on restore** (D4 0.51 §14.7, §4.2, §14.4 steps 1 and 4; D-173; evidence 1.53 BK-11; written 20 November 2026, not yet reviewed). **Claim:** at library level, every archive restore replaces the owner's and the seven services' credentials under a new server key while it loads; the new secrets reach `upms init`'s places only by atomic renames after the load completes; start-up completes those renames before it authenticates anything; and the restore's owner commands (acknowledge, resolve, review) authenticate the replacement owner credential instead of trusting an `owner` argument. There is still no daemon, socket or front end: `credentials.Authenticator` is the gate `upmsd` will put in front of every connection.

| Part | D4 | Module |
| --- | --- | --- |
| Schema version 4: `credentials_replaced` on the restore record and the restore state | §5.2, §14.7 "Record" | `db/migrations/0004_credentials.sql` |
| The server key in the key store; provisioning (the credential part of `upms init`); replacement during the load; pending files and their renames; the start-up gate and its trace | §4.2, §14.7 | `credentials.py` |
| Replacement inside the load, renames before step 2's prompt, `credentials_replaced` in the record and the `restore` entry, the restore line; owner commands by re-authenticated direct entry | §14.4 steps 1, 2 and 4, §14.6, §14.7 | `restore.py` |

Tests: `tests/test_credentials.py` (9 tests: BK-11 in the checkpoints of I-56, the gate's binding to its instance, and a failing target store); `tests/test_restore.py` and the fixtures now provision through `credentials.provision` and restore with credential places. Hand mutants `c6a_*` in `tests/review_mutants.py` (evidence 1.53 BK-11's mutant column, in the parts built).

Tests are in `tests/` and run against a real PostgreSQL 16 server (see `tests/README.md`).

## Readings this increment made (for review)

Each is a D4 concretization choice. If a reviewer finds that one changes the specification, it goes back to D4 (or further up), not into the code.

| ID | Reading | Basis |
| --- | --- | --- |
| I-1 | A row's protected fields (italic in §5.2) are serialized together as canonical JSON and sealed in one `sealed` column under the data key of the row's deletion unit. The unit is the row's own revision for `rendering`, `coordination`, `key_registry_entry`, `control`, `plan` and `result_record`; the event revision for `context_frame`; and, for `declaration`, the enclosing record revision it belongs to (an event revision for an event's declarations, the coordination record's own revision for a coordination record's, F-I1-10). The associated data binds tenant, unit and purpose. | §5.2 makes the fields, keys and constraints contract and leaves serialization and layout delegated; §15 |
| I-2 | Where a constraint needs a protected value (`key_registry_entry`'s unique identifier), the column holds a keyed hash (`identifier_hmac`) under the scope's index key. | §5.2 uniqueness with §9.6 keyed hashes |
| I-3 | The first **result** of a mutating call is stored: a success, or a **terminal refusal** from the allow-list `committer.TERMINAL` (validation and precondition outcomes such as `revision_conflict`, `forbidden`, `not_found_or_unauthorized`, `preview_changed`, `schema_unsupported`, `capture_rejected`, `quota_exceeded`, `declarations_required`). Outcomes that are not the call's result are never stored, so a retry with the same identity can complete: pending completion (`recovery_log_unavailable`), delivery and availability failures (`replica_unavailable`, `release_unavailable`, `payload_unavailable`), authentication, fencing, admission (`disk_reserve`) and any code not on the list. `barrier_deadline_failed` is not an outcome of the operation's commit: a barrier operation commits its restriction and reports the acknowledgement fence separately (§13.2), to be realized with §13 (F-I1-06). A refusal of a retry whose result is already stored never replaces that result. | §6.2 "success or error", read with §13.2 and §14.2 |
| I-4 | Result records live in their own table (`result_record`), each its own deletion unit. They are not rows of `record`, whose `kind` enumeration lists §5.3's kinds only. | §6.2, §5.3 |
| I-5 | The committer lease: a session advisory lock on the tenant plus the `committer` row's generation. A process may take over only after the holder's lease has expired; it then ends the holder's lock session. Safety rests on the generation check under `SELECT … FOR UPDATE` at the start of every canonical transaction, which also serializes commits per tenant; the lease and lock give mutual exclusion and liveness. Each commit renews the lease. Liveness limit: a stalled transaction of the old holder that holds the committer row lock delays the successor's `acquire` itself, which waits on that row to increment the generation, until the stalled transaction ends (F-I2-12); fencing safety is unaffected. | §6.1; evidence T10 (e) needs a second process to be able to start |
| I-6 | `scope.scope_key_ref` names the KMS scope key that wraps the scope's data, index and hub keys. | §15; a physical detail §5.2 does not list |
| I-7 | Principals (§4.1's built-in directory) and sessions (§4.3) are stored in `principal` and `session`; §5.2 does not list them but §4 needs them. `session_group_history` is append-only by grant. | §4.1, §4.3 |
| I-8 | `committed_at` is the database clock when the committing transaction passes its fence, not the instant of `COMMIT`. Positions, not times, order commits. | §5.1 |
| I-9 | Event channels are named `direct_entry`, `agent_note`, `captured_turn` and `task_checkpoint`; `archive_state` is `active` or `archived`. | §8.1, §5.2 name the channels' meanings, not their spellings |
| I-10 | The canonical serialization of logical arguments is JSON with sorted keys and no floating-point values. | §6.2 "a canonical serialization" |
| I-11 | `LocalKeyStore` (profile option c) is used until the owner's OpenBao deployment exists (D-126). It is **not a qualifying KMS**, and per-unit erasure is not claimed with it. | Profile 0.42 §3.6; §15 |
| I-12 | Language tags (revised after F-I2-11, F-I3-03, F-I4-07): spans split at script boundaries and at language-run boundaries. Characters are classified by their Unicode Script property, as the pinned `regex` package's Unicode data gives it, recorded as ISO 15924 codes (F-I5-04, F-I6-01); common characters join the run they follow and inherited ones (combining marks) the character they follow. Runs of every alphabetic script are split into sentences; inside every sentence of two or more words, lingua's proposed run boundaries (snapped to clause punctuation within 25 characters, else to a word boundary) are kept when each side has at least three words, the two sides' top candidate languages differ and at least one side reaches 0.8, and a clause boundary is kept when the two sides' top candidates differ and both reach 0.8. Han next to kana is detected as one Japanese candidate. The all-language detector picks a candidate; a pilot candidate (English, Chinese) takes its confidence from a detector over the pilot languages only; below 0.8 the tag is `und`. Chinese runs get script `Hans` or `Hant` by GB 2312 / Big5 encodability, or `Hani` when ambiguous; only `Hans` routes to §9.1's dictionary analyzer. Confidences are quantized to 6 decimals because lingua's all-language values vary in the 16th digit between calls. A switch neither rule finds (one side too short to be confident) stays in one span; the fixed evaluation set in `tests/test_lang.py` records such outcomes. | §8.3; §9.1's `zh-Hans` route; core §14.2's 0.8 threshold; over all languages plain English scores about 0.6, and over the pilot languages alone French is called English |
| I-14 | Ingestion identity (§5.2 event; core §9.1): an event already captured under the same `(source_namespace, source_message_id, source_revision)` is found before quota is charged. Equal bytes, compared by a keyed digest bound to the identity (`event.content_hmac`), are the same event and return it; different bytes are refused with `capture_rejected{reason: ingestion_identity_conflict}` and nothing is overwritten. | T10 (c); D4 §18 names no code of its own for this refusal, so `capture_rejected` with a reason is used |
| I-15 | When the scope's current configuration does not bind the language identifier (`upms.lang`), capture gives it no content: every span is tagged `und` (reported as degraded), no processing record is written, and the result says `language_tags: processor_ineligible`. The capture itself is kept rather than refused, since refusing would drop the owner's content for want of a derived tag. `upms init` binds `upms.lang` by default, the profile binding local processors only. | Core §7.4 (only bound processors receive content), §5.9 (unanalyzed text is stored, cited and retrieved by n-grams); D4 §8.3; F-I5-06 |
| I-13 | A request is identified only by keyed digests under the **request key**, derived from the recovery-log key (HKDF-SHA-256): the **request reference**, an HMAC of (tenant, principal, `request_id`), keys the idempotency row; the **request digest**, an HMAC of (reference, argument digest), detects changed arguments. Neither the plaintext `request_id` nor an unkeyed digest of the arguments is stored (F-I1-01). A log entry's request binding carries the same two values, so start-up decides and applies an entry from the log alone (F-I2-02); this is how D4 §14.1's "keyed digest of `request_id` … under the log key" is realized. The log key is KMS state that `upms init` creates and the secondary node must hold (§15); until then the caller supplies the request key. | Core §5.6; D4 §6.2, §14.1 |
| I-16 | **Instance identity.** The archive writer takes the instance identity from its caller and carries it in the kit, the manifest and every name; `upms init` will generate it, as a value that names no scope, title or person. | §14.5 names, §15 kit |
| I-17 | **A part whose digest differs, a missing required part or an unlisted file** in a validly signed and decrypted archive is refused `archive_failed{verification_failed, part}`. §18 names no code of its own for this refusal, and `archive_failed` covers an archive that "could not be … verified". | §14.4 step 1, §14.5 discovery, §18; BK-1 (d) |
| I-18 | **"Wrapped under the archive's content key"** is realized twice over: the key part is encrypted to the recovery public key on its own, in memory, before it is written (`keys/keys.json.age`), and the whole archive is then encrypted to the same key. No unwrapped scope key, log key or signing key is ever in staging, so a process killed mid-build leaves only encrypted keys (F-I5B-03). The other staged parts hold what the live data directory holds: sealed protected fields, ciphertext payloads, a content-free log and public configuration. | §14.5 step 3, §15 |
| I-19 | **The database part** is two data-only `pg_dump`s at the exported snapshot: the `canonical` schema and `upms_meta.tenant` (whose `last_position` is the cut). The schema is recreated on restore by the migrations of the manifest's schema versions, whose digests must equal the restoring code's. The committer lease, the consumer watermarks and outbox deduplication are left out: the lease is acquired anew, and the consumers rebuild the serving plane, which is left out too. | §14.5 step 1, §5.4 |
| I-20 | **The archive pin** is a row of `upms_meta.archive_pin` and a session advisory lock that the build's own connection holds. `archive.pinned` holds exactly while that session holds the lock, so a pin cannot lapse by time under a live build nor outlive a crashed one (F-I5R-07). If the session is lost, the pin lapses while the build may still be running. At each of these boundaries, and only there, the build checks that its deadline has not passed **and that its session still holds the lock**, so nothing past a boundary starts after either: before each `pg_dump`, each payload read, the key export, the configuration read, the key part's write, the prefix wait, the log part's write, step 5, compression, encryption and the final file, and when the build ends. It stops `incomplete{pin_lost}` (F-I5S-05, F-I5T-06, F-I5U-05). The module docstring lists the same boundaries. The pin is **tenant-wide**: purge and key destruction, when built, defer every removal while it holds. The row records the exact snapshot cut, for diagnosis only. **Claim limit:** the 2 h maximum is enforced between steps, not inside one. `pg_dump` has its own timeout; a single local payload read or key-store call that blocks past the deadline is not interrupted, and while it blocks the pin stays held, so purge stays deferred and purge debt reports it. A loss of the session in the middle of one such call is noticed at the next check. A referenced object missing all the same fails the build `incomplete`. | §14.5 step 2 |
| I-21 | **Never over a name.** A local put is an exclusive create, and a local move is a hard link, which fails if the name exists. rclone has no conditional create, so a remote put or move checks the listing first and passes `--ignore-existing`. For remote targets the guarantee therefore rests on **profile 0.55 §3.5's exclusive remote folder**, a proposed binding: the folder holds only this instance's archive names, and the writer refuses it (`target_not_exclusive`) when a listing shows any other name. **The writer applies the same rule to local target folders** (F-I5T-01), an implementation restriction beyond §3.5's text that is put to the owner with it: cleanup's ownership check reads a name and then deletes it by path, so only an exclusive folder keeps another writer from replacing the name between the two. The check detects a visible violation; it does not prove exclusivity. A foreign writer that creates or replaces one of this instance's own names in such a window is outside the guarantee. Within UPMS, the tenant's archive lock makes the writer the only writer. Revision 0.54, cited earlier, did not contain this requirement (SC-I5R-01). | §14.5 steps 1 to 3; F-D442-04; profile 0.55 §3.5 |
| I-22 | **A claim is an intention; deletion needs ownership** (F-I5R-01, F-I5R-03, F-I5S-01). Each `archive_copy` row lists its **claimed names**. A name is claimed only after it was seen absent under the archive lock, and before anything is written under it: the partial (or, for a target that cannot move, the final name) before the put, and the final name before the move. A claim is withdrawn when the name turns out to be taken. Because another writer may take a claimed name before this copy's bytes reach it, and a crash can leave the claim behind, cleanup deletes a claimed name only if its first bytes are **this archive's header**, which names the archive's random identity (`archive.ownership`). A claimed name that still exists and holds anything else is **kept**: it may be another writer's file, or this copy with a damaged header, so not recognizing it is no evidence that this copy is gone (F-I5T-02). The copy is recorded `failed` with *may exist*, failure `ownership_unproven` and the kept names still claimed; it is never deleted automatically, and the protection statement lists it, per configured target (`unproven_remnants`) and, for a target no longer configured, in `unconfigured_unproven_remnants`. Cleanup verifies each deletion by listing and records `failed`, or `provider_held` on a remote target if the copy claimed any name, since an upload may have reached the provider whatever a listing shows now. A deletion that cannot be verified keeps it *may exist*, to be retried. **Claim limit:** any file whose first bytes are this archive's header is taken as this archive's, whatever follows; only a copy of this archive's bytes can begin so. A writer that copies them under a claimed name in a target folder, or replaces a name between the header check and the deletion, violates the exclusive folder (I-21) and is outside the guarantee. | §14.5; §12.6; BK-2 |
| I-23 | **Inventory transitions** are `archive_copy` log-first operations of the `recovery` service principal. A copy's archive identity, target, name, cut, cut time and closure are fixed when it is first recorded; a transition must repeat them exactly or is refused before it is logged, and it names the prior state as its precondition, so a stale transition is voided rather than applied twice. A closure is exactly `{closure: closed}`, `{closure: unknown}` or `{closure: undecided, positions: [...]}` with positive, sorted, distinct positions (F-I5B-09). | §14.1, §14.5; F-D445-01 |
| I-24 | **A run has four steps, in this order** (F-I5R-06, SC-I5S-01): a **preflight** that changes nothing (bindings, aliases, exclusive target folders); the **build**, admitted against the reserve before it starts and checked before each write; then, per target, **cleanup** (recovery of interrupted copies and the copy policy) and **publication**. A build refused at the reserve, before or during staging, has therefore changed no record and no target, as D4 §14.5 "Staging" states; cleanup waits for a build that succeeds. A failed build other than at the reserve, including a key-store or file-system error, is recorded as an attempt that failed on every due target, including those the preflight refused, since none received the archive. | §14.5 "Staging", protection statement |
| I-25 | **The online replica switch is refused** (`plan_invalid{replica_not_built}`), since the data replica, the off-site log copy service and the KMS member do not exist yet; accepting it would state a protection nothing provides. | §14.3, §14.5 |
| I-26 | **Remote transfer runs in the writer's process** through rclone. The configuration file must be a regular file of this user with no group or other permission; each run copies it once (I-38) and passes the copy's path by `--config`, and rclone gets an environment holding only `PATH`. The separate `upms-backup` process of §3.2, which alone should hold the target credentials, is not built yet. | §3.2, §14.5 "remote" |
| I-27 | **Re-authentication and the stated reason** for a backup-configuration change (reading R-25) belong to the command line, which is not built; `BackupConfig` checks only that the principal is the tenant's human owner. BK-8's configuration-authorization oracle is therefore not claimed. | §14.5, §17, §20 |
| I-28 | **A replaced or removed copy on a remote target** becomes `provider_held`, with `exit_basis` recording how it left the managed set (`replaced` for the single policy, `verified_removal` for dated); on a local target it becomes `replaced` or `removed`. Retention and attestation transitions are not built yet. | §14.5 copy policy, §12.6 |
| I-29 | **The protection statement** counts only **surviving** copies, those now `current`: a target is `effective` only while it has one, and a past success stays visible as history. The loss boundary and age are the **cut time**, read before the snapshot is exported, so every commit acknowledged before it is in the archive (F-I5R-05). The last attempt comes from the attempt outcome recorded when the attempt concluded, kept through the copy's later lifecycle, so a failed remote attempt whose bytes became provider-held still warns (F-I5R-04). Core §12.7's rows are realized as `none`, `declared_only`, `verified_off_machine` (with the closure) and `replica`; every archive projection carries its closure. The warnings are `no_verified_off_machine_copy`, `newest_off_machine_copy_too_old` and `last_attempt_failed`. | Core 6.29 §12.7; D4 §14.5 |
| I-30 | **Kit activation is two-phase.** `offer_kit` generates a recovery key pair and returns the kit with a confirmation code derived from the recovery private key, held in memory only. Nothing is committed until `KitOffer.activate` receives that code back from the owner, which shows the kit is in the owner's hands; only then does the new public key become the configured one. A crash before activation leaves the earlier key in force, and activation is retryable. The signing key is created once and reused (F-I5B-04). | §15; core 6.29 §12.7 |
| I-31 | **Disk admission** checks both the instance's allocation (its size less the measured size of the data directory) and the host volume's free space against the reserve, max(2 GiB, 20% of the allocation). The archive attempt is admitted for an **estimate** of its staging (database, payloads, log copy, both stream stages), which is not a proven bound. The build then checks before each write whose size it knows (each payload, the key, log, configuration and manifest parts, the compressed stream's bound, the encrypted stream, the final file), and before each `pg_dump` against the database's size. Publication is checked too, before the copy is claimed (`disk_reserve`, recorded as a failed attempt), wherever it writes to local storage: against the allocation and the volume when the target directory lies inside the data directory, and against the host volume's free space when it lies outside it on the same device. This covers local targets and rclone remotes that resolve to a local directory, and each copy is checked after the earlier copies of the run (F-I5S-04, F-I5T-05). Verifying a remote copy writes nothing locally: with no provider hash, the copy is hashed as `rclone cat` streams it back, and a stream that stalls past the transfer timeout is killed and leaves the copy unverified (F-I5U-04). **Reading of "would breach":** the checks observe space at the moment before each write; they reserve nothing, so space that another writer of the host (the recovery log, captures) consumes between a check and its write can take the volume below the reserve. Making that a guarantee needs an enforced budget (a quota or a separate file system for staging), which this increment does not build; it is put to the owner. Archives are staged inside the data directory. | §14.5 "Staging", §16 |
| I-32 | **Schema version 2 was corrected in place** after Astra's review, as version 1 was, since no deployed database exists. | §5.4 |
| I-33 | **Aliases** are checked in the preflight, before the build and any cleanup, with **one place model** (`physical_place`) over every target identity that is configured or has or may have copies, in any configuration revision, and over the due targets (F-I5R-02, F-I5S-03, F-I5T-03). A remote is first **resolved**: `alias` remotes are followed to what they name, joining paths as rclone does (an empty root keeps the suffix as given, F-I5U-01); a path with a `.` or `..` part anywhere in the chain (rclone cleans it lexically, while the real path follows a symbolic link first, so the two can name different directories, F-I5V-01), a wrapper backend (union, combine, crypt, chunker, hasher, compress, cache), an on-the-fly or connection-string remote, an unknown remote, a missing configuration, or a local directory reached by a **relative** path (which depends on the working directory of whichever rclone process runs) leaves it **unresolved**. Anything on a local file system, a local target or a remote that resolves to a local directory, is the device and inode of its directory, so bind mounts, symbolic links and aliases compare equal; a directory that does not exist now is its real path. Any other remote is its resolved backend type, remote name and path. Every member of an alias is refused (`target_alias`). An unresolved identity could be anywhere, so while one is configured or may hold copies **every** due target is refused `target_alias`, local ones too; a due remote that is itself unresolved is refused `target_unavailable`. Two rclone remotes of one provider account cannot be told apart, so the preflight **enforces a restriction**: a remote target is refused while another remote identity of the same backend type is configured or may hold copies. The restriction refuses some safe set-ups (separate folders or accounts of one provider), and a historical `provider_held` copy keeps it in force after its target is removed. The exclusive-folder check refuses foreign names; it does not detect aliases. | §14.5; profile 0.55 §3.5 |
| I-34 | **Complete validation** also checks the manifest's schema (every field restore and discovery read), and that the archive holds exactly the payload objects the database part references, read from the dump with `pg_restore` (F-I5R-08, F-I5R-09). Discovery orders candidates only by validated fields, inside each candidate's failure boundary. The test restore decrypts every payload and every sealed result record with the archived keys (F-I5R-10). | §14.4 step 1, §14.5 discovery and test restore |
| I-35 | **A target identity is bound to its class and locator for good** (F-I5S-02). Copies are found by target identity, so rebinding one would move its copies' records without their bytes. A configuration revision that gives an existing identity another class or locator (`can_move` aside) is refused `plan_invalid{target_rebound}`; moving a target is a new target. A rebinding written past that check is refused by the preflight, by the same rule (`_binding`, F-I5T-04) (`target_rebound`), and the protection statement counts none of that identity's copies (`rebound`, not effective). | §14.5; §5.2 `backup_config` |
| I-36 | **The archive lock lasts as long as the run** (F-I5B-02, F-I5U-02). `Writer.run` takes an exclusive `flock` on `.upms-backup-⟨tenant⟩.lock` in the data directory and holds it until the run returns or its process dies, then the tenant's PostgreSQL advisory lock. The advisory lock alone ends with its session, which can be lost while the run's transfers go on; the file lock cannot be lost while the process lives, so while the first writer's process lives a second writer waits. A lost advisory session is not an error at unlock. No claim rests on the advisory lock alone. **Claim limits:** the file lock excludes writers that share this data directory, which is every writer of a single-host instance; a writer of the same tenant run from another host is outside the guarantee. The lock does not outlive the writer's process: if the writer is killed, an rclone child it started can still complete an upload after a successor has recovered that copy, leaving a name the inventory records as `provider_held` with `may_exist` true or as removed (F-I5V-03). Process kills are not claimed; extending the exclusion through the children, or supervising them, belongs with the separate `upms-backup` process. | §14.5 crash safety |
| I-37 | **Off-machine is where the bytes are** (core 6.29 §12.7, F-I5U-03). Where a copy's bytes go is resolved by the preflight and **recorded with the copy** when it is staged (`off_machine`, immutable): true only for a remote that resolves to a provider backend; a remote that resolves to a local directory (an rclone `local` remote, or an alias to one) is on this machine. A copy counts as verified off-machine only if it was recorded so, and with no such copy the statement's row is `none`, everything. What a remote name means now never moves an existing copy (F-I5V-02): `protection` reads the record, not the rclone configuration, and the preflight refuses a target `target_rebound` when it now resolves on or off this machine where a copy that may still exist was recorded the other way. Only a copy recorded *may exist* is evidence of a place: an attempt recorded without it wrote nothing, so its recorded value is a placeholder, and recovery closes such an attempt left `staged` without touching the target (F-I5W-02). **Claim limit:** the rebind check compares only on versus off this machine; a remote repointed from one provider folder or account to another, or from one local directory to another, between runs is not detected. **Claim limit:** a provider backend is taken to be off this machine; a provider served from this machine itself (a WebDAV or S3 server on localhost, say) cannot be told apart and is outside the guarantee. The tests stand an rclone `local` remote in for off-machine storage only where a test says so (`off_machine_stand_in`). | §12.7, §14.5 |
| I-38 | **One configuration per run** (F-I5W-01, F-I5X-01 to F-I5X-04). A run copies the rclone configuration once, before its preflight, and every target operation of the run (resolution, the alias and exclusivity checks, local-space admission, recovery, the copy policy, publication and verification) reads that copy, so a change to the owner's file during the run cannot move the destination away from the place the preflight resolved and recorded. The original is opened without following a final symbolic link and without waiting (a FIFO cannot hold the run); the descriptor must be a regular file of this user with no group or other permission, and its bytes are read from it to the size it reported. The copy is written in full, partial writes resumed, mode 0600 in a new mode-0700 directory beside the configuration (never the data directory, an archive or a log), and synchronized. **Any failure, a failed close of the original included, leaves the run with no configuration**: every remote is unresolved and refused, and the original path is never used in its place, whatever it becomes later in the run. From the moment its directory exists, removal of the copy is attempted on every failure before handover, and by the run when it ends; a failed removal is not reported. What a failed removal or a killed run left is attempted again by the tenant's next run before it copies (only the tenant's own `.upms-run-⟨tenant⟩-…` directories, beside the configuration's present path, under the archive lock). **Claim limits:** removal is attempted, not assured: a persistent filesystem failure leaves a private copy holding credentials, retried by each later run and not reported; leftovers beside a former path of the configuration are not swept; the sweep trusts the reserved name inside the private directory and does not check who created it. Credentials rclone refreshes during the run go to the copy and are dropped, so the owner's file keeps its refresh token; this assumes the provider does not replace a refresh token when it is used. Probe P-15 observed no replacement in two exchanges for rclone v1.76.0, the pilot's Google Drive account and 19 November 2026 (`workplans/active/UPMS_Gate0_Probe_P15_Refresh_Token_2026-11-19.md`); that does not establish it in general or later (L-P058-01). The parent of the configuration being private to `upms-backup` and outside the data directory is a deployment precondition, not checked. Environment overrides cannot change during a run: each rclone process is started with `PATH` only. | §14.5 |

### Readings increment 6 made (for review)

| ID | Reading | Basis |
| --- | --- | --- |
| I-39 | **Scope.** Only the archive branch of §14.4 is built, into a fresh instance and without the online replica: the replica's head and `attest-continuity`, disable markers, node and site loss, and the corruption branch's recovery cut are not. | §14.4 step 1 to 2; I-25 |
| I-40 | **A restore that has not completed is never served.** `restore.begin` migrates the empty database and writes a `upms_meta.restore_state` row before any archived row is loaded; the committer refuses to acquire the tenant while that row is not `open` (`restore_unproven{restore_id, interval}` while closed unproven, otherwise `restore_incomplete`, a code §18 does not name). Only restore itself (`restoring=True`) commits meanwhile. A restore interrupted before it opens is not resumed: it is run again into another fresh instance; only `acknowledge-unproven` continues a closed restore. | §14.4 step 2 "the instance stays closed" |
| I-41 | **An older archive loads into this code's schema.** Its schema versions must be this code's (digests equal), and every later migration must be DDL that accepts their rows (true of version 3); the data-only dump is loaded after migrating to the current version, so the guard of I-40 exists first. An intervening batched migration is refused `schema_unsupported`. | §5.4, §14.4 step 1 |
| I-42 | **Fault class** `machine_loss` is an archive restore (§14.3's row "loss of this machine, archives only"); §5.2 lists the field, not its values. | §5.2, §14.3 |
| I-43 | **The replay state is the restored database while it is closed.** §14.4 step 3 asks for a non-serving copy of the restored state; the restored database is not served until the restore completes (I-40), so step 3 runs on it in place and "made the serving state" is the restore state becoming `open`. | §14.4 step 3 |
| I-44 | **Fresh instances only.** A restore over a live instance, which needs the owner's confirmation and an archive of the live instance first, is refused `unsupported_in_slice{restore_over_live_instance}`, and so is an existing data directory. | §14.4 step 1 |
| I-45 | **"In place" is the caller's statement.** A surviving log proves the latest position only when the caller says it is this instance's live writer's log on this machine (`surviving_log_in_place`), its chain agrees with the archive's at every common position, and its head is at least the archive's. The code cannot tell a log in place from a copy; the command line will pass the flag only for the configured log path. A log that disagrees with the archive's at a common position is refused (`PositionConflict`). The latest available log, proven or not, is the longest agreeing chain. Every complete frame of either log must authenticate, and the archive's log must end exactly at its manifest's last position; only a surviving log may end in a torn tail (an incomplete length header, or an admissible length whose frame is incomplete), which is dropped. Any other damage, an impossible length header included (F-R6R-01), is refused (`DamagedLog`) before anything is written, never read as a shorter proof (F-R6A-06). | §14.4 step 2; core §14.3's trusted-operator boundary |
| I-46 | **A restore review is one log-first operation** of kind `restore_review`, whose log entry carries the complete new `scope_config` and `permission_revision` revisions; both rows carry `restore_ref`. It needs the scope's containment to be this restore's and does not touch `restore_unresolved`. Re-authentication is the command line's (I-27). | §14.6 |
| I-47 | **Containment is checked after visibility.** `authz.require` and `require_scope` refuse an unreadable target `not_found_or_unauthorized` first, then `scope_contained{restore_id}` unless the caller is the scope's owner by direct entry (no session). After the review, a session opened before it keeps `scope_contained`: "a session grant issued after the review" is read as a session opened after it, since per-session grant revisions are not built. Sessions that existed before an unproven restore are ended (`ended_by_restore`) and have no grant, so they get `not_found_or_unauthorized`; an ended session never resumes. Captures by the owner's direct entry commit with every span `und` and `language_tags: deferred_contained`. Processor-gate scope: the only processor built is the language identifier. | §14.6, §7.1, §7.2 |
| I-48 | **An undecided entry whose row the archive holds is decided by its row.** §14.5 step 4 says restore contains the scopes of the manifest's `undecided[]` "(§14.4 step 3)"; step 3 contains only an entry with no idempotency row, and decides one with a row by its recorded outcome. The code follows step 3. | §14.4 step 3, §14.5 step 4 |
| I-49 | **A `restore_unresolved` scope refuses everything** through the existing check (`Committer.contained`): new log-first requests, retries of decided requests in it, captures and releases, until every unresolved entry in it is dispositioned. A kind that names no scope (`backup_config`, `archive_copy`) is admitted by its result scope. A retry of the unresolved entry itself is refused by its position, in `run` and again in `_resolve`, whatever its kind (F-R6A-01). Restore's own operations (`restore`, `restore_resolution`, `restore_review`) and the backup writer's `archive_copy`, which keeps running (§14.6) and names no scope of its own, are exempt from the scope check, never from the position rule. **But no backup run starts while an `archive_copy` transition is itself restore-unresolved** (`restore_unresolved{positions}`, before any target or copy is touched): its outcome is unknown, so cleanup could not tell an interrupted publication from a finished one (F-R6S-02). **Limit:** an archive of an instance holding a restore-unresolved entry waits the whole prefix deadline (10 min) for a decision that only the owner can supply, then records the entry undecided, so a restore of that archive contains its scope again. The restore review does not clear a `restore_unresolved` scope. | §14.4 step 3, §14.2 (d) |
| I-50 | **`--reissue` exists only for `permission_revision`**, the one reissuable kind built; other kinds are refused `unsupported_in_slice` before anything is logged. A reissue in a scope still contained by another unresolved entry is refused `restore_unresolved` until that entry is dispositioned. **Replaying R is separate from delivering N** (F-R6R-02, F-R6R-03): N's identity is read from R's logged state, never from R's result (which may survive a restore only as a receipt); if N's operation entry exists, N completes through the ordinary log-first path by that entry alone (earlier entries resolved first; an undecided N decided from its row or by steps 3 and 4), so its result returns only once its decision is durable, and a restore-unresolved N is refused (F-R6S-01, F-R6S-03); an N refused before it was logged (a row with no log position) returns its stored terminal result (F-R6T-01); only if N was never submitted is it built, once, from the state at that moment. **Whole `resolve` calls are serialized** by the operations' `resolution_lock`, held from the first lookup through N's delivery, so no call classifies N while another submits it (F-R6U-01). The lock is the instance's own: one `upmsd` holds the tenant's committer, so every resolution of the instance goes through it; calls through two separate operation objects of one instance are outside the guarantee. | §14.4 step 3 |
| I-51 | **An entry this slice cannot apply** (narrowed after F-R6A-08). An entry with no decision, no canonical row and no handler is unresolved like any entry whose outcome is unknown. A **known committed outcome** this slice cannot re-establish (a `commit` decision or a committed canonical row, looked up before an outcome is called unknown, F-R6R-04; with no handler, or an application that fails) refuses the restore `unsupported_in_slice{replay_cannot_apply, position, kind}`: the instance stays closed (I-40), and a known outcome is never dispositioned as though it were unknown. | §14.4 step 3 "an entry that cannot be verified or applied keeps its scope closed" |
| I-52 | **Keys after restore.** The restored key store holds the archived scope keys, the signing key and the log key (as named secrets); the request key is derived from the log key (I-13), so retries match their rows. The server key that verifies principals' credentials (`bootstrap.credential_hmac`) is not in the archive's key part, so a restored instance cannot authenticate credentials issued before the loss: finding F-R6-01, routed to D4 §14.5 step 3 and §15. | §14.5 step 3, §15 |
| I-53 | **The restore record** is a log-first operation of kind `restore` by the tenant's owner, request `restore:⟨id⟩`. Its replayable state is the record itself; its transaction writes the restore record, its control record, the `open` unresolved-copy row and, for an acknowledged unproven restore, every scope's containment and the end of every earlier session. A later restore that replays this entry recreates them. | §14.4 step 4, §14.5 |

**Findings increment 6 raised:**
### Readings increment 6a made (for review)

| ID | Reading | D4 |
| --- | --- | --- |
| I-54 | **Provisioning.** `credentials.provision` is the credential part of `upms init` as a library call: a new server key stored in the key store as the named secret `upms/server_key`, and a 256-bit secret for the owner and for each service principal, each written as hex text to a new file of mode 0600 (`CredentialPlaces`: the owner's at `⟨owner dir⟩/credential`, each service's at `⟨service dir⟩/⟨name⟩.credential`), then the tenant bootstrap with their keyed hashes. The command line and its default directories are not built. The archive writer already exports keys by name (scope keys, log key, signing key), so the server key never enters an archive; nothing in this increment changes the writer. | §4.2, §14.5 step 3 |
| I-55 | **Order of the replacement.** Inside `_load`, after the database part and the archived keys are loaded and before the payloads: the pending files of any other restore are removed; a new server key is put in the fresh key store (one already there refuses the restore); every principal's `credential_hmac`, and nothing else, is overwritten in one transaction; each new secret is written durably under `⟨file⟩.pending-⟨restore_id⟩`; the record value `{at, principals}` is kept in `upms_meta.restore_state` (failpoint `restore.mid_load` follows). The archive must hold exactly the owner and the seven services (`archive_failed{verification_failed, part: db/principal}` otherwise). The load has completed when the restore state leaves `loading`; the renames follow at once, owner first (failpoint `restore.mid_credential_rename` after the owner's), before `begin` returns step 2's prompt or runs step 3. | §14.7 "What is replaced", "Where the secrets go" |
| I-56 | **BK-11 at library level, checkpoint by checkpoint** (narrowed after F-R6A6A-02). (a): C1 at the `restore.after_load` hook, the serving checks, C3 after the acknowledgment, C4 after the set-aside and the review, and the scan. (b): C1, C2 after replay, the serving checks and C3. (c): the interrupted load and the next restore's serving checks, which run while that restore is still unacknowledged; its C3 is not checked. (d): the held start-up, its refusals and the trace oracle; the restore is not then completed, so its C3 is not checked. (f): the second restore's serving checks, then its acknowledgment by the third owner credential and its C3 (a new record naming every principal beside the first). The source instance stays available to the tests for comparison: the restores are into fresh targets, not after destroying every source resource. **Not exercised:** (e), since a restore over a live instance is still refused (I-44), so the live owner's confirmation is not built; (g) in part: this slice's test restore (`archive.test_restore`, increment 5) loads only the database part into a scratch database and generates no key and no secret, so it publishes nothing; the test checks the live files, the places' listing and live authentication before and after a completed run, not during it, and an interrupted test restore is not exercised (it has no failpoint). **Opaque tokens** (§5.1) are not built and nothing issues one, so T₁ and T₂ are not presented; when built they are keyed from `credentials.server_key`. **P** is planted by stopping its request at the canonical commit, after its operation entry is appended; the archive then holds P undecided with no idempotency row, as the held failpoint would leave it, and the writer's next log-first operation resolves P in the source, which stands in for the release (no `log.after_local_append` hook exists). "Waits or is refused" while start-up is held is realized as refused, `unauthenticated`. | evidence 1.53 BK-11 |
| I-57 | **The start-up gate.** `Authenticator.start` reads the instance's newest restore state: `loading` (a load that never completed) leaves the gate closed for good, so an interrupted restore's secrets never authenticate it; otherwise it completes the renames of that restore (failpoint `restore.hold_startup_rename` after the owner's) and only then opens. Until it opens, every connection gets `unauthenticated` and nothing else. A KMS that cannot give the server key also gives `unauthenticated` (its unavailability denies, core §13). In tests a `Trace` records each completed rename and each authentication success with a sequence number, and `renames_precede_authentication` is BK-11 (d)'s oracle. | §14.7 "Where the secrets go"; §4.2 |
| I-58 | **Re-authenticated direct entry** (reading R-25) for restore's owner commands: `acknowledge_unproven`, `resolve` and `review` take the instance's `Authenticator` and the owner credential the command line read, and `restore.owner_entry` requires that it authenticates, through the gate, as the tenant's human owner (`unauthenticated` or `forbidden` otherwise); the `owner` argument is gone. **The gate is bound to the command's target** (F-R6A6A-01): instances restored from one archive share every tenant and principal identity, so the target's own server key decides: the gate must hold it (`Authenticator.holds`), and the credential must verify against the target's stored hashes under it as the principal the gate found. Either check alone refuses a mispaired gate; both are kept, and the mutant removes both. **The target's key store is only read** (F-R6AR-01): the acknowledgment opens it with `LocalKeyStore(..., create=False)`, and so does `restore.instance`, so a lookup never creates or rewrites a store; a store that is absent, inaccessible or unreadable, is nested past the JSON parser's limit, or is not a JSON object, and a selected secret that is neither absent nor null and is not a hex string, reads as unavailable (`KmsUnavailable` from `get_secret`, F-R6AS-01, F-R6AT-01); an absent or JSON-null secret reads as `None`, which the binding also refuses `unauthenticated`. `get_secret` validates the selected secret only, not every entry of the store. **Limit:** the normalization covers the failures reading, parsing and decoding raise as `OSError`, `ValueError` or `RecursionError`; interpreter-level failures (`MemoryError`, a signal) are not normalized, which the binding turns into `unauthenticated` before the warning is shown or anything is logged or changed. The other key-store calls keep their behavior. The prompts' answers (the confirmation callbacks) are still the caller's. `attest-continuity` is not built. Backup configuration changes (I-27) still take the owner's identity: they are not among §14.7's commands. | §14.7 "What it establishes"; R-25 |
| I-59 | **Sessions and transmitters.** After a proven restore sessions are kept (unchanged). `session_open` takes the transmitter's principal identity, which a caller obtains only by authenticating the transmitter's secret through the gate; an earlier secret obtains none. The front end that binds the two is not built. | §14.7 "Invalidation" |
| I-60 | **The restore line.** `status` gives one line per restore record that has either part: the unproven-interval sentence, the credential sentence `credentials replaced at ⟨t⟩; earlier owner and service credentials no longer authenticate`, or both joined by "; ", ending `(restore ⟨id⟩)`. A restore entry written before schema version 4 has no `credentials_replaced` and replays with none. | §14.4 step 4 |

- **F-R6-01 (open, routed to D4 §14.5 step 3 and §15): a restored instance cannot verify credentials.** Principals' credentials are stored as keyed hashes under the server key, which the archive does not carry; §14.5 step 3 lists the scope keys, the log key, the signing key and the key inventory. After a machine loss the owner's and the services' credentials must be re-enrolled, or the server key archived. Asserted by Claude (Opus 5.5), 19 November 2026; revisit when the front ends and `upms init` are built. **Sustained by Astra as SERIOUS CHALLENGE SC-R6A-01** (D4): D4 must specify either recovery of the credential-verification key or a credential replacement authorized by the recovery kit, covering service credentials and invalidation. Until then increment 6 claims a restore library, not authenticated recovery; the library's `owner` arguments and confirmation callbacks stand in for the owner's re-authenticated direct entry. **D4 answered it with §14.7 (D-173, ratified 20 November 2026), which increment 6a implements**: the `owner` arguments are replaced by re-authentication with the replacement owner credential (I-58).

## Review repairs (increment 6a)

Astra's review of increment 6a (`workplans/active/UPMS_Slice_1a_Core_Increment_6a_Astra_Review.md`) was **NO-PASS** on one blocking finding, with the revised P-13 probe **fit for one envelope run**; SC-R6A-01's specification question answered, its implementation closure left open:

| Finding | Repair | Test |
| --- | --- | --- |
| F-R6A6A-01 (high) an owner command accepted another instance's gate and credential, since restored instances share every identity | `owner_entry` binds the gate to the target by its server key and verifies the credential against the target's own hashes (I-58) | `Replacement.test_owner_commands_refuse_another_instances_gate_and_credential`; mutant `c6a_gate_not_bound` |
| F-R6A6A-02 (medium, nonblocking) BK-11's coverage wording broader than its checks | I-56 states each branch's checkpoints; (f) now acknowledges the second restore and checks its C3 | `Replacement.test_a_...` (its (f) part) |

**Second review.** Astra's review of these repairs (`workplans/active/UPMS_Slice_1a_Core_Increment_6a_Repairs_Astra_Review.md`) was **NO-PASS**: F-R6A6A-01's cross-instance bypass and F-R6A6A-02 closed; one new blocking finding:

| Finding | Repair | Test |
| --- | --- | --- |
| F-R6AR-01 (medium) the acknowledgment's key lookup created a missing store before authenticating, and store read failures escaped as raw exceptions | Target stores opened without creation; missing or unreadable stores read as unavailable, hence `unauthenticated` (I-58) | `Replacement.test_owner_commands_refuse_a_failing_target_store_and_change_nothing` (absent, unreadable, malformed; all three commands); mutants `c6a_lookup_creates_the_store`, `c6a_store_failure_escapes` |

**Third review.** Astra's review of that repair (`workplans/active/UPMS_Slice_1a_Core_Increment_6a_Second_Repairs_Astra_Review.md`) was **NO-PASS**: the creation path and the original failures closed; one residual:

| Finding | Repair | Test |
| --- | --- | --- |
| F-R6AS-01 (medium) a store of valid JSON whose server key does not decode, or whose root is not an object, escaped as a raw exception | `get_secret` checks the shape and decodes inside its normalization (I-58) | the same test, with `not_an_object` and `undecodable_key`; mutant `c6a_key_decode_escapes` |

**Fourth review.** Astra's review of that repair (`workplans/active/UPMS_Slice_1a_Core_Increment_6a_Third_Repairs_Astra_Review.md`) was **NO-PASS**: F-R6AS-01's counterexamples closed; F-R6AT-01 blocking, F-R6AT-02 low:

| Finding | Repair | Test |
| --- | --- | --- |
| F-R6AT-01 (medium) JSON nested past the parser's limit raised `RecursionError` through the refusal | `RecursionError` is normalized with the other read failures; interpreter-level failures stated as a limit (I-58) | the same test, with `deeply_nested`; mutant `c6a_nesting_escapes` |
| F-R6AT-02 (low) a present JSON `null` reads as absent | Behavior kept and stated: absent or null gives `None`, which the binding refuses; only the selected secret is validated (I-58) | — |

## Review repairs (increment 6)

Astra's review of increment 6 (`workplans/active/UPMS_Slice_1a_Core_Increment_6_Astra_Review.md`) was **NO-PASS**: SERIOUS CHALLENGE SC-R6A-01 (credential recovery unspecified, D4; see F-R6-01) and F-R6A-01 to F-R6A-08 blocking. Each finding is repaired with a test in `tests/test_restore.py` and checked with a hand mutant that undoes it (all killed; the two retry guards of F-R6A-01 are redundant, so only removing both is caught):

| Finding | Repair | Test |
| --- | --- | --- |
| F-R6A-01 a direct retry executed a restore-unresolved entry of a kind without `scope_id` | The position rule in `run` and `_resolve`; scope-less kinds admitted by their result scope (I-49) | `SurvivingLog.test_r01_...` (a `backup_config` entry) |
| F-R6A-02 a resolution interrupted before its disposition stayed incomplete | `complete_implied` at start-up; a stored result's implications completed before it returns | `SurvivingLog.test_r02_...` (retry and restart) |
| F-R6A-03 a repeated resolution skipped authorization and request identity | A known request identity is replayed or conflicts; a new one is authorized before the repeated-target shortcut | `SurvivingLog.test_r03_...` |
| F-R6A-04 a review accepted content-bearing and mistyped grants | The grant must have exactly the default grant's fields, each a Boolean, rebuilt before logging; processors limited to the bindings this slice builds; `_grant_letters` grants only on `True` | `Containment.test_r04_...` |
| F-R6A-05 an ended per-session key blocked a new session | The key's uniqueness covers sessions not ended; a fork prefers the open session | `Containment.test_r05_...` |
| F-R6A-06 a damaged frame after the archive head was read as a proof | Complete frames must all authenticate; the archive's log ends at its manifest; only a torn tail is dropped; checked before anything is written (I-45) | `ArchiveOnly.test_r06_...` |
| F-R6A-07 `require_scope` disclosed containment to a write-only session | Containment is disclosed only with `read` | `Containment.test_r07_...` |
| F-R6A-08 an unappliable decided entry lost its containment on reopening | Such an entry refuses the restore; I-51 narrowed | `ArchiveOnly.test_r08_...` |

Schema version 3 was corrected in place for F-R6A-05, as versions 1 and 2 were (I-32), since no deployed database exists.

**Second review.** Astra's review of these repairs (`workplans/active/UPMS_Slice_1a_Core_Increment_6_Repairs_Astra_Review.md`) was **NO-PASS**: SC-R6A-01 open at D4 with the library scoping accepted; F-R6A-01, 02, 04, 05, 07 closed, 03, 06 and 08 closed for their original counterexamples; F-R6R-01 to 03 blocking, F-R6R-04 bounded. Repaired since, each with a test and a killed mutant:

| Finding | Repair | Test |
| --- | --- | --- |
| F-R6R-01 an impossible length header passed as a torn tail | Only an incomplete header or an admissible length with an incomplete frame is torn (I-45) | `ArchiveOnly.test_r06_...` (header case added) |
| F-R6R-02 an identical retry after a reissue rebuilt N's arguments | N delivered by its own identity: its stored result returned, never rebuilt (I-50) | `SurvivingLog.test_reissue_...` (identical retry, and after an intervening change) |
| F-R6R-03 a restored receipt lacked `reissue_request` | N's identity read from R's logged state | `SurvivingLog.test_r6r03_...` (archive before R, log after it) |
| F-R6R-04 a committed row without a handler was called unknown | The row is consulted first; a known commit that cannot be applied refuses the restore (I-51) | `SurvivingLog.test_r6r04_...` |

The `archive_copy` exemption (I-49) came from the F-R6R-03 trajectory's need for a backup while a scope is restore-unresolved: `SurvivingLog.test_the_backup_writer_keeps_running_while_a_scope_is_restore_unresolved`.

**Third review.** Astra's review of the second repairs (`workplans/active/UPMS_Slice_1a_Core_Increment_6_Second_Repairs_Astra_Review.md`) was **NO-PASS**: every earlier finding closed for its counterexample; F-R6S-01 and 02 blocking, F-R6S-03 low. Repaired since, each with a test and a killed mutant:

| Finding | Repair | Test |
| --- | --- | --- |
| F-R6S-01 a retry of R returned N's success before N's decision was durable | N delivered through the ordinary log-first completion by its own entry (I-50) | `SurvivingLog.test_r6s01_...` (interrupted after N's commit, and before it) |
| F-R6S-02 backup cleanup could rewrite an inventory item whose transition was unresolved | No backup run while an `archive_copy` transition is restore-unresolved (I-49) | `InventoryUnresolved` |
| F-R6S-03 a pending N was reported, not completed | Covered by F-R6S-01's repair: a pending N completes by its entry | `SurvivingLog.test_r6s01_...` (before its commit) |

**Fourth review.** Astra's review of the third repairs (`workplans/active/UPMS_Slice_1a_Core_Increment_6_Third_Repairs_Astra_Review.md`) was **NO-PASS**: F-R6S-01 to 03 closed; F-R6T-01 blocking. Repaired since, with a test and a killed mutant:

| Finding | Repair | Test |
| --- | --- | --- |
| F-R6T-01 an N refused before logging was rebuilt on R's retry | N's stored terminal result is found by its reference before N is built (I-50) | `SurvivingLog.test_r6t01_...` |

**Fifth review.** Astra's review of the fourth repairs (`workplans/active/UPMS_Slice_1a_Core_Increment_6_Fourth_Repairs_Astra_Review.md`) was **NO-PASS**: F-R6T-01's sequential counterexample closed; F-R6U-01 blocking. Repaired by the narrower scope that review offered under D-147, enforced rather than only stated:

| Finding | Repair | Test |
| --- | --- | --- |
| F-R6U-01 overlapping resolutions could return N's result before its decision, or rebuild N | Whole `resolve` calls serialized by `resolution_lock`; the unlogged-row lookup requires no log position (I-50) | `SurvivingLog.test_r6u01_...` (B started while A has classified N absent) |

The lock's mutant is killed. The log-position filter's mutant survives and is equivalent under the lock: while calls are serialized, a logged N's row cannot appear after its entry was seen absent; the filter makes the classification correct on its own.

**Sixth review: PASS.** Astra's review of the fifth repair (`workplans/active/UPMS_Slice_1a_Core_Increment_6_Fifth_Repairs_Astra_Review.md`) gave **PASS for increment 6 within its stated scope**, fit to support a library-level full P-13 probe with SC-R6A-01's trusted-caller assumptions declared and one shared operations object for resolution calls. Its nonblocking F-R6V-01 (the overlap test did not establish that B reached the lock) is repaired since: the test observes B arriving at the real resolution lock and asserts B is held there while A delivers N. The PASS is a technical review outside the author family, not implementation acceptance, Gate 0 or a P-13 result; SC-R6A-01 stays open at D4.

## Review repairs (increment 5)

Astra's review of increment 5 (`workplans/active/UPMS_Slice_1a_Core_Increment_5_Astra_Review.md`) was **NO-PASS**, with F-I5B-01 to F-I5B-11 blocking and F-I5B-12 an evidence limitation. Each is repaired, and each repair has a test and a mutant that undoes it (`tests/review_mutants.py`, labels `r5_`; result in `tests/review_mutants_result_increment_5.md`):

| Finding | Repair | Test (`tests/test_backup.Repairs`) |
| --- | --- | --- |
| F-I5B-01 aliased targets let recovery delete another target's current copy | Configuration refuses two targets naming one place; a run refuses a second target on the same device and inode; a name found taken is `name_exists` and is never deleted | `test_01_aliased_targets_are_refused_by_configuration`, `test_01_an_alias_that_reached_the_configuration_never_deletes_the_other_copy` |
| F-I5B-02 publication and recovery lack lifecycle exclusion | One advisory lock per tenant over recovery, build, publication and policy deletion; remote puts and moves use `--ignore-existing`, and the remote folder is required to be exclusive (I-21) | `test_02_two_runs_are_serialized_by_the_archive_lock` |
| F-I5B-03 staging holds an unwrapped key bundle | The key part is encrypted to the recovery key in memory before it is written | `test_03_staging_never_holds_an_unwrapped_key` |
| F-I5B-04 a recovery key is in force before its private half reaches the owner | Two-phase offer and activation with a confirmation code from the kit (I-30) | `test_04_an_offered_kit_is_not_in_force_until_confirmed` |
| F-I5B-05 failed publications leave copies outside cleanup and retention | Rows say whether bytes *may exist*; cleanup deletes only owned names, verifies by listing, retries, and records `provider_held` for remote bytes | `test_05_a_failed_direct_upload_is_cleaned_up_or_kept_listed`, `test_05_an_interrupted_remote_copy_becomes_provider_held` |
| F-I5B-06 the protection statement overstates recoverability | Cut time as the loss boundary; surviving copies only; the declared-only row; closure in every projection (I-29) | `test_06_loss_is_measured_from_the_cut_and_only_surviving_copies_count`, `test_06_declared_only_is_unknown_to_upms` |
| F-I5B-07 admission ignores the allocation and runs after recovery | Allocation-aware admission before any record, and before each staged part (I-31) | `test_07_reserve_after_an_interrupted_run_changes_no_record` |
| F-I5B-08 the pin can lapse during a build; its cut is early | The build aborts before the pin lapses, `pg_dump` included; the pin records the exact cut and is tenant-wide (I-20) | `test_08_a_build_stops_before_its_pin_lapses`, `test_08_the_pin_records_the_snapshot_cut` |
| F-I5B-09 `archive_copy` accepts extra and contradictory closure metadata | Closed closure shapes; immutable copy fields checked before logging (I-23) | `test_09_closure_shapes_and_immutable_copy_fields` |
| F-I5B-10 an impossible date in a name aborts discovery | Names are hints: an impossible date sorts last, and every candidate's failure is isolated | `test_10_an_impossible_date_does_not_stop_discovery` |
| F-I5B-11 discovery accepts an archive missing a payload | The manifest binds the payload set (`payload_units`); validation refuses a missing member | `test_11_a_missing_payload_member_is_refused` |
| F-I5B-12 the key test does not decrypt | The test restore unwraps every data key with the archived scope key and decrypts every payload; a wrong-key archive fails it | `test_12_a_wrong_scope_key_fails_the_test_restore` |

**Second review.** Astra's review of these repairs (`workplans/active/UPMS_Slice_1a_Core_Increment_5_Repairs_Astra_Review.md`) was **NO-PASS**: SERIOUS CHALLENGE SC-I5R-01 and F-I5R-01 to F-I5R-09 blocking, F-I5R-10 an evidence limitation. Repaired since, each with a test in `tests/test_backup.SecondRepairs` and a mutant (labels `s5_`):

| Finding | Repair |
| --- | --- |
| SC-I5R-01 the exclusive remote folder was cited from a profile that does not contain it | Proposed as a binding in profile 0.55 §3.5, checked before every run (`target_not_exclusive`), its residual stated (I-21) |
| F-I5R-01 collision ownership lost on failed cleanup or a crash | Claimed names, recorded before writing and withdrawn when taken; only claimed names are deleted (I-22) |
| F-I5R-02 alias detection after cleanup, and only over due targets | A preflight before any cleanup, over every configured and historical target; rclone `local` remotes resolved to their path (I-33) |
| F-I5R-03 an interrupted direct upload falsely absent | The final name is claimed before a direct upload; a remote copy that claimed a name becomes `provider_held` (I-22) |
| F-I5R-04 effective protection and the last attempt from lifecycle state | `effective` from current copies; the attempt outcome kept apart from the lifecycle (I-29) |
| F-I5R-05 cut time measured after the snapshot | Read before the snapshot is exported (I-29) |
| F-I5R-06 records changed before a reserve failure; writes unbounded | Preflight, cleanup and attempt as separate steps; checks before each write (I-24, I-31) |
| F-I5R-07 the pin could lapse under a running build | The pin is a session lock held for the build's life (I-20) |
| F-I5R-08 a malformed manifest aborts discovery | Manifest schema validation; ordering inside the failure boundary (I-34) |
| F-I5R-09 payload completeness against another summary | Checked against the database dump itself (I-34) |
| F-I5R-10 protected records not decrypted | Sealed result records decrypted in the test restore (I-34) |

**Third review.** Astra's review of the second repairs (`workplans/active/UPMS_Slice_1a_Core_Increment_5_Second_Repairs_Astra_Review.md`) was **NO-PASS**: SERIOUS CHALLENGE SC-I5S-01 and F-I5S-01 to F-I5S-05 blocking, F-I5S-06 documentation. Repaired since, each with a test in `tests/test_backup.ThirdRepairs` and a mutant (labels `t5_`):

| Finding | Repair |
| --- | --- |
| SC-I5S-01 cleanup changed records before a reserve refusal | The build runs before cleanup; a reserve refusal changes no record and no target, as D4 states (I-24) |
| F-I5S-01 a claim became destructive ownership across a crash | Deletion needs the archive's own header in the name's first bytes; unprovable names are kept and listed (I-22) |
| F-I5S-02 a target identity could be rebound | Refused by configuration and by the preflight; a rebound identity counts no copy (I-35) |
| F-I5S-03 physical aliases among historical holders and remotes | One place model by device and inode over every relevant identity; one remote per provider type, enforced; unresolved remotes refused (I-33) |
| F-I5S-04 reserve checks observe but do not reserve; local publication unadmitted | Local publication inside the allocation is checked; the observe-only reading is stated and put to the owner (I-31) |
| F-I5S-05 the 2 h bound and session loss | The build stops when its session no longer holds the pin; the between-steps enforcement of the bound is a stated claim limit (I-20) |
| F-I5S-06 summaries described predecessors | Module docstrings and I-20, I-24, I-31, I-33 reconciled |

**Fourth review.** Astra's review of the third repairs (`workplans/active/UPMS_Slice_1a_Core_Increment_5_Third_Repairs_Astra_Review.md`) was **NO-PASS**: no new SERIOUS CHALLENGE, SC-I5S-01 closed; F-I5T-01, 02, 03, 05 and 06 blocking, F-I5T-04 and 07 nonblocking. Repaired since, each with a test in `tests/test_backup.FourthRepairs` and a mutant (labels `u5_`):

| Finding | Repair | Test |
| --- | --- | --- |
| F-I5T-01 a header check does not bind the name then deleted | Local target folders are exclusive too, checked before every run; the header-imitation and replacement windows stated as claim limits (I-21, I-22) | `test_t01_a_local_folder_holding_a_foreign_name_is_refused` |
| F-I5T-02 a damaged header made a remaining copy count as gone | Any claimed name not proven ours is kept, *may exist*, `ownership_unproven` (I-22) | `test_t02_a_copy_with_a_damaged_header_is_kept_and_reported` |
| F-I5T-03 unresolved and wrapped remotes bypassed the place check | Aliases followed, wrappers unresolved; an unresolved holder refuses every due target (I-33) | `test_t03_an_unresolved_historical_remote_refuses_a_local_target`, `test_t03_an_alias_remote_and_a_local_target_on_one_directory_are_refused`, `test_t03_a_wrapper_remote_is_refused` |
| F-I5T-04 the preflight's rebinding rule differed from configuration's | The preflight uses `_binding` (I-35) | `test_t04_a_class_change_past_validation_is_refused` |
| F-I5T-05 some local writes were not admitted | Every copy to local storage is admitted: allocation inside it, host volume beside it, rclone local remotes included (I-31) | `test_t05_a_local_target_on_the_host_volume_is_admitted`, `test_t05_an_rclone_local_target_inside_the_allocation_is_admitted` |
| F-I5T-06 no check before key export | Checks before key export and before the prefix wait (I-20) | `test_t06_a_pin_lost_during_the_last_payload_stops_before_key_export` |
| F-I5T-07 summaries overstated | `pinned`, the dump estimate, I-24's failed-attempt scope reconciled; remnants of unconfigured targets listed (I-22) | in `test_t02_...` |

**Fifth review.** Astra's review of the fourth repairs (`workplans/active/UPMS_Slice_1a_Core_Increment_5_Fourth_Repairs_Astra_Review.md`) was **NO-PASS**: no new SERIOUS CHALLENGE; F-I5U-01 to 04 blocking, F-I5U-05 nonblocking. Repaired since, each with a test in `tests/test_backup.FifthRepairs` and a mutant (labels `v5_`):

| Finding | Repair | Test |
| --- | --- | --- |
| F-I5U-01 an alias over a bare local remote was made absolute | rclone's join kept; a relative local path is unresolved (I-33) | `test_u01_a_relative_path_through_an_alias_is_unresolved`, `test_u01_a_relative_alias_target_is_refused_and_writes_nothing` |
| F-I5U-02 a lost lock session let a second writer in | A process-lifetime file lock as well as the advisory lock (I-36) | `test_u02_a_lost_lock_session_does_not_let_a_second_writer_in` |
| F-I5U-03 a local-backed remote counted as off-machine | Off-machine by resolved storage; the tests' stand-in made explicit (I-37) | `test_u03_a_local_backed_remote_is_not_off_machine` |
| F-I5U-04 download verification wrote an unadmitted copy | The copy is hashed as it streams; nothing is written locally; a stalled stream is killed at the transfer timeout and leaves the copy unverified (I-31) | `test_u04_verification_without_a_provider_hash_writes_nothing_locally`, `test_u04_a_stalled_verification_stream_is_killed_and_unverified` |
| F-I5U-05 "before every step" overstated the checks | Checks added before the configuration read, the key part and step 5; the boundaries listed exactly (I-20) | `test_u05_a_pin_lost_during_the_log_write_stops_before_step_5`, `test_u05_a_pin_lost_during_key_export_stops_before_the_key_part` |

**Sixth review.** Astra's review of the fifth repairs (`workplans/active/UPMS_Slice_1a_Core_Increment_5_Fifth_Repairs_Astra_Review.md`) was **NO-PASS**: no new SERIOUS CHALLENGE; F-I5V-01 and 02 blocking, F-I5V-03 and 04 nonblocking. Repaired since, each blocking one with tests in `tests/test_backup.SixthRepairs` and mutants (labels `v6_`):

| Finding | Repair | Test |
| --- | --- | --- |
| F-I5V-01 an alias root with `..` was resolved through a symbolic link | A `.` or `..` part anywhere in the chain leaves the remote unresolved (I-33) | `test_v01_a_dotted_alias_root_is_unresolved_and_refused` |
| F-I5V-02 a changed configuration promoted a local copy off-machine | The place recorded with the copy; protection reads the record; a target whose meaning changed under a live copy is refused (I-37) | `test_v02_a_copy_written_here_is_not_promoted_by_a_changed_configuration`, `test_v02_a_copy_recorded_off_machine_keeps_its_place` |
| F-I5V-03 a killed writer's rclone child can outlive the lock | Claim corrected; process kills not claimed (I-36) | none (not claimed) |
| F-I5V-04 the combined key-export mutant was described too broadly | Its description narrowed to what the test observes | none (evidence wording) |

**Seventh review.** Astra's review of the sixth repairs (`workplans/active/UPMS_Slice_1a_Core_Increment_5_Sixth_Repairs_Astra_Review.md`) was **NO-PASS**: no new SERIOUS CHALLENGE; F-I5V-01, 03 and 04 closed, F-I5V-02's counterexample closed; F-I5W-01 and 02 blocking. Repaired since, with tests in `tests/test_backup.SeventhRepairs` and mutants (labels `w7_`):

| Finding | Repair | Test |
| --- | --- | --- |
| F-I5W-01 a configuration changed during the build moved the destination after its place was recorded | One copy of the configuration for the whole run (I-38) | `test_w01_a_configuration_changed_during_the_build_does_not_move_the_destination`, `test_w01_a_configuration_that_fails_its_check_is_not_copied` |
| F-I5W-02 an interrupted empty attempt refused an unchanged target for good | Only copies recorded *may exist* are evidence of a place; recovery closes an empty attempt without the target (I-37) | `test_w02_an_interrupted_empty_attempt_does_not_block_an_unchanged_target` |

The F-I5W-01 test cannot reach a provider, so it repoints an alias from one local directory to another during the build and checks that the archive stays where the preflight resolved; the provider-to-local trajectory Astra gave rests on the same copy.

**Eighth review.** Astra's review of the seventh repairs (`workplans/active/UPMS_Slice_1a_Core_Increment_5_Seventh_Repairs_Astra_Review.md`) was **NO-PASS**: no new SERIOUS CHALLENGE; F-I5W-02 closed, F-I5W-01 closed on a complete copy only; F-I5X-01 to 04 blocking, all in making the copy. Repaired since, with tests in `tests/test_backup.EighthRepairs` and mutants (labels `x8_`):

| Finding | Repair | Test |
| --- | --- | --- |
| F-I5X-01 a configuration rejected at the copy fell back to its original path, usable once it became valid | Any failure gives the run no configuration (I-38) | `test_x01_a_configuration_rejected_at_the_copy_stays_rejected` |
| F-I5X-02 a short write could leave a truncated copy | Every byte written, partial writes resumed; a failed write gives no copy (I-38) | `test_x02_a_short_write_is_resumed_and_a_failed_write_gives_no_copy` |
| F-I5X-03 a failure while making the copy left credentials behind | The helper attempts removal of the copy on every failure before handover; the next run sweeps the tenant's leftovers (I-38) | `test_x03_a_failed_copy_leaves_nothing_and_the_next_run_sweeps` |
| F-I5X-04 a FIFO in the configuration's place blocked the open | Opened without waiting, then checked on the descriptor (I-38) | `test_x04_a_fifo_configuration_does_not_hold_the_run` |

**Ninth review.** Astra's review of the eighth repairs (`workplans/active/UPMS_Slice_1a_Core_Increment_5_Eighth_Repairs_Astra_Review.md`) was **PASS** for increment 5 within its stated scope: no new SERIOUS CHALLENGE; F-I5X-01 to 04 and F-I5W-01 closed, F-I5W-02 still closed. Its two nonblocking findings are repaired since, with tests in `tests/test_backup.NinthRepairs` and a mutant (label `y9_`):

| Finding | Repair | Test |
| --- | --- | --- |
| F-I5Y-01 a failed close of the original's descriptor raised instead of giving no configuration | The close is inside the failure boundary, not retried; a failed close gives no configuration (I-38) | `test_y01_a_failed_close_of_the_original_gives_no_configuration` |
| F-I5Y-02 the configuration-lifecycle wording overstated the implementation | I-26, I-38 and the docstrings describe the per-run copy and removal as attempted: a persistent failure leaves a private copy, retried by later runs beside the configuration's present path, not reported | `test_y02_a_failed_removal_leaves_the_copy_and_the_next_run_retries` |

Still not claimed, as Astra noted: process-kill and power-loss behaviour (the crash points are exceptions at hooks), a real provider's partial-upload and server-side-move sequence (P-14 used direct uploads), record-for-record equality after restore, BK-8's whole-instance scan and its configuration authorization (I-27), P-1's migration result for schema version 2, and completeness to the live cut: validation shows the archive agrees with its own database dump, not that a defective producer left nothing out of both. Also stated as limits above: the reserve is observed, not reserved (I-31); the 2 h bound holds between steps (I-20); a byte-for-byte copy of one of this instance's archives under a claimed name (I-22); one remote target per provider type while the other may hold copies (I-33); every target folder, local ones included, UPMS's alone (I-21); writers of one tenant on one host, and transfers that outlive a killed writer (I-36); a provider backend taken to be off the machine, and a remote repointed between runs from one provider folder, account or local directory to another (I-37); a provider that replaces its refresh token on use, the configuration's directory being private, and a copy whose removal keeps failing (I-38).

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
| F-I1-08 BCP 47 | `bcp47.is_well_formed` (RFC 5646 grammar, no repeated variant or singleton), and the same rules in the database function behind the `span.language` constraint (F-I2-01) | `test_bcp47`, including `DatabaseAgrees` |
| F-I1-09 deleted result content | `open_result` returns the surviving receipt with `result_content_deleted` | `test_f09_deleted_result_content_keeps_its_receipt` |
| F-I1-10 declaration unit | I-1 corrected | — |
| F-I1-11 probe result comparison | `p1_migrations.py` compares each recovered result, result identity and position with the acknowledged ones and checks position order | `probes/gate0/results/p1_migrations.json` |

## Review repairs (increment 2)

| Finding | Repair | Test |
| --- | --- | --- |
| SC-I2-01 start-up rule | Owner decision D-150; candidate D4 0.37. Until ratification the code contains a scope at start-up (0.36's §14.4 sentence) | `StartupContainment` |
| F-I2-01 BCP 47 not on the write path | `canonical.bcp47_well_formed` in the constraint | `DatabaseAgrees` |
| F-I2-02 start-up needs lost request material | Requests keyed by keyed reference; `commit_bound` runs from the entry's binding (I-13) | `test_f02_startup_completes_an_entry_from_the_log_alone`, `test_f02_startup_decides_from_the_canonical_row` |
| F-I2-03 changed arguments while pending | Pending entries matched by principal and reference; different digest is `idempotency_conflict` | `test_f03_changed_arguments_while_pending` |
| F-I2-04 out-of-order resolution | Earlier unresolved entries resolve first, in position order | `test_f04_pending_entries_resolve_in_position_order` |
| F-I2-05 short writes, fsync | Complete writes; matching retries synchronize; replacements verified | `WriteFailures` |
| F-I2-06 payload in log entries | Closed permission representation; typed receipt identities; binding fields checked by the log format | `test_f06_only_closed_content_free_state_is_logged`, `test_binding_holds_keyed_digests_only` |
| F-I2-07 checks after logging | Authorization, request shape and the caller's expected revision before the entry is appended | `test_f07_refusals_before_logging` |
| F-I2-08 replay | `apply_decided`, separate from `apply_live`, idempotent and honouring newer revisions | `test_f08_decided_effect_reapplies_from_the_entry`, `ReplayWithoutAnyRevision` |
| F-I2-09 publish of changed bytes | Publish verifies and writes the verified bytes | `test_staged_bytes_changed_before_publish_are_refused` |
| F-I2-10 handle confinement | Handles named by run and unit; directory descriptors; no links; only the store's own handle type | `test_staged_file_replaced_by_a_link_is_refused`, `test_handles_cannot_name_paths`, `test_only_the_stores_own_handles_are_published` |
| F-I2-11 language boundaries, Chinese script | I-12 revised | `test_lang` |
| F-I2-12 I-5 liveness | I-5 corrected | — |

**Mutants.** For each repair of both reviews the author ran a hand mutant that undoes it; every one makes the suite fail except one equivalent mutant: copying the permission entry instead of rebuilding it changes nothing once `validate` has required exactly the keys `who` and `rights` (F-I2-06's rebuild is defensive).

## Review repairs (third review)

| Finding | Repair | Test |
| --- | --- | --- |
| SC-I3-01 evidence case identity | Evidence 1.40: RL-1(n), oracle and mutants in their columns, independent fixtures; D4 0.38 and profile 0.44 name it | — |
| F-I3-01 malformed retry takes a pending identity | Pending entry and stored row looked up before validation | `test_i3_01_malformed_retry_cannot_take_a_pending_identity` |
| F-I3-02 publish durability, poisoned name | Durable temporary file and atomic link; matching retries synchronize | `test_interrupted_write_does_not_poison_the_name`, `test_retry_after_fsync_failure_synchronizes_the_object` |
| F-I3-03 runs inside a sentence | I-12 revised | `test_language_run_inside_one_sentence`, evaluation set |
| F-I3-04 acknowledged without publication | `ensure_published` before every acknowledgement | `test_f04_replay_completes_an_unpublished_payload`, `test_f04_unrecoverable_payload_is_not_acknowledged` |
| F-I3-05 plaintext digest in `payload_ref` | Ciphertext digest and run in `payload_ref`; keyed `content_hmac` | `test_f05_no_plaintext_digest_is_stored`, the payload read through `ObjectStore.get` |
| F-I3-06 ownership for the right | Capture needs `write`, permission revisions `manage` | `test_f06_revoked_write_refuses_direct_entry`, `test_i3_06_revoked_manage_refuses_a_permission_revision`, `test_write_without_read_and_revoked_write` |
| F-I3-07 unreadable referents | `authz.rights_on` at commit | `test_f07_unreadable_referents_are_refused` |
| F-I3-08 unknown state, `other` | Unknown state denies first; `other` is the tenant's human users | `test_unknown_permission_state_denies_before_entitlement`, `test_other_means_tenant_humans_not_services` |
| F-I3-09 refusal for an absent scope | `Committer.result_scope_for` | `test_f09_refusal_for_an_absent_scope_is_stored` |
| F-I3-10 quota before deduplication | Identity resolved first | `test_f10_duplicate_delivery_at_full_quota` |
| F-I3-11 unknown fork parent | Refused | `test_per_session_resume_and_fork` |
| F-I3-12 mixed tenants | Every identity bound to the committer's tenant | `TenantBinding` |
| F-I3-13 manifest after input | Manifest and attempt commit before tagging | `test_f13_manifest_commits_before_the_processor_runs` |
| F-I3-14 stale mapping, I-14 | `tests/README.md` mapping; I-14 defined | — |

## Review repairs (fourth review)

| Finding | Repair | Test |
| --- | --- | --- |
| F-I4-01 another operation takes a pending identity | `Committer.pending_request`, set by the log-first operations: a non-logged call cannot claim a reference a pending entry holds | `test_i4_01_other_operation_cannot_take_a_pending_identity` |
| F-I4-02 writer head after an uncertain local append | `RecoveryLog._reload` synchronizes the local copy and re-reads its authenticated head, on failure and before replication | `test_i4_02_uncertain_local_append_then_retry` |
| F-I4-03 a refusal branch skips publication | Every capture return passes `finish` | `test_i4_03_full_quota_replay_still_publishes` |
| F-I4-04 readable is not durable | `ObjectStore.make_durable` (object, shard, objects directory); a found shard re-syncs its parent | `test_i4_04_retry_establishes_durability_not_just_readability` |
| F-I4-05 another principal's session | The grant applies only to the caller's own session in the scope's tenant; release checks the session too | `test_another_principals_session_grants_nothing` |
| F-I4-06 rights escape the tenant | Release scopes, items, rights and transitions bound to the committer's tenant | `test_rights_cannot_name_another_tenants_scope` |
| F-I4-07 short and non-Latin runs | I-12 revised: every sentence of two or more words in every alphabetic script; proposed and clause cuts with their checks | `test_evaluation_set` |
| F-I4-08 deleted-result receipt | `finish` passes a receipt through | `test_i4_08_replay_with_deleted_result_content_returns_the_receipt` |
| F-I4-09 mutant evidence | `tests/review_mutants.py` names each mutant's intended test and records failing tests, the source tree hash, the environment and the control count; a failure without the intended test is "incidental" | `tests/review_mutants_result.md` |
| F-I4-10 mapping and account | RL-1(n) marked unrealized; release limits stated; I-12 one statement; test count from the control run | — |

## Review repairs (fifth review)

| Finding | Repair | Test |
| --- | --- | --- |
| F-I5-01 reservation bypassed by a refusal or a race | The reservation is checked before authorization; log-first admission re-checks the stored row and appends locally under the commit lock | `test_i5_01_refused_call_cannot_take_a_pending_identity`, `test_i5_01_admission_and_a_racing_claim` |
| F-I5-02 readable treated as durable after restart | The writer synchronizes both copies before trusting their heads; an unsynchronizable off-site copy leaves every entry pending; reconciliation ends with both synchronized | `RestartDurability` |
| F-I5-03 store directories | The constructor synchronizes the root's parent and the root | `test_initialization_makes_its_directories_durable` |
| F-I5-04 unlisted scripts merge | Script keys from Unicode names; `Zzzz` recorded only on the span | `test_scripts_outside_the_table_stay_apart`, `test_combining_marks_stay_with_their_base` |
| F-I5-05 foreign-tenant exposure | `group_of`, `exposure_edge` and `releases_covered` bound to the tenant | `test_exposure_cannot_name_another_tenants_session` |
| F-I5-06 processor eligibility | Capture checks the scope's binding of `upms.lang` before tagging (I-15); the manifest records the configuration revision | `test_i5_06_ineligible_language_processor_receives_nothing` |
| F-I5-07 M class | Processing records carry M plus the inputs' classes; the event keeps its own | `test_i5_07_processing_output_carries_m` |

## Review repairs (sixth review)

| Finding | Repair | Test |
| --- | --- | --- |
| F-I6-01 name-prefix scripts | Unicode Script property from the pinned `regex` data | `test_scripts_are_unicode_scripts` |
| F-I6-02 recursive store ancestors | Only the root is created, inside an existing parent; parent and root synchronized on every start | `test_store_root_needs_an_existing_parent`, `test_initialization_makes_its_directories_durable` |
| F-I6-03 log directory durability | `FileLogCopy` synchronizes its directory on every open, and `sync` covers file and directory | `test_reopen_after_failed_directory_sync` |
| F-I6-04 containment elsewhere | `Committer.contained` and `check_open`, checked by log-first operations, capture and release | `test_failed_precondition_at_startup_is_contained` |
| F-I6-05 stale eligibility | Eligibility read and bound in the fenced attempt admission with its manifest | `test_i6_05_exclusion_after_preflight_is_honoured` |

## Review repairs (seventh review)

| Finding | Repair | Test |
| --- | --- | --- |
| F-I7-01 a committed right sends after containment | `begin_send` checks the right's scopes against the containment in its fenced transaction | `test_failed_precondition_at_startup_is_contained` |
| F-I7-02 cross-tenant capture | Owner and scope bound to the committer's tenant before processing admission and again under the fence | `test_i7_02_another_tenants_owner_and_scope_are_refused` |
| F-I7-03 a barrier waits for newer rights | `fence` returns the barrier's cutoff epochs; `wait_for_senders` counts only rights recorded below them | `test_barrier_does_not_wait_for_newer_rights` |

## Review repairs (eighth review)

Tenant binding recurred across five reviews (F-I3-12, F-I4-05, F-I4-06, F-I5-05, F-I7-02, F-I8-01, F-I8-02), so it now rests on one mechanism in three layers rather than on per-path checks alone:

| Layer | Mechanism | Test |
| --- | --- | --- |
| Database | Every foreign key between canonical tables has a tenant-bound twin (F-I9-03); references kept in JSON or text without a foreign key (outbox refs, ancestry parents, key subjects, idempotency principals) are bound by the code that writes them, and idempotency principals deliberately are not, so a refusal naming a foreign principal can be stored | `test_every_canonical_reference_is_tenant_bound`, `test_mixed_tenant_rows_are_refused_by_the_database` |
| Admission | `Committer.require_local` binds the principal, scope and session to the committer's tenant before anything is written: log-first admission and step 3 (F-I8-01), release commit with or without a session (F-I8-02); capture and sessions already bind them | `test_i8_01_foreign_tenant_request_is_refused_before_logging`, `test_foreign_principal_without_session_is_refused` |
| Authorization | A principal of another tenant has no rights on a record, before any entitlement | `test_foreign_owner_field_grants_no_entitlement` |

Unlogged refusals take their result scope from `Committer.result_scope_for`, which is tenant-bound.

## Review repairs (ninth review)

| Finding | Repair | Test |
| --- | --- | --- |
| F-I9-01 concurrent publishers share a temporary | Each attempt owns a uniquely named temporary and links only its own; the staged copy is removed idempotently after a matching object is durable; expired temporaries are swept with staged objects | `test_two_publishers_of_one_staged_object` |
| F-I9-02 P-1 bound the previous schema | P-1 rerun on the current schema; `probes/gate0/results/p1_migrations.json` names its digest | — |
| F-I9-03 database tenant claim | The remaining ten references made tenant-bound; the claim narrowed to what the schema enforces | `test_every_canonical_reference_is_tenant_bound` |

## Tenth review: PASS

Astra's tenth review (`workplans/active/UPMS_Slice_1a_Core_Ninth_Review_Repairs_Astra_Review.md`) gave **PASS for increments 1 to 4 as repaired, within their stated scope**, with nonblocking F-I10-01 open. It is repaired since:

| Finding | Repair | Test |
| --- | --- | --- |
| F-I10-01 start-up reauthorizes a committed operation | Internal resolution returns the recorded outcome without executing the operation again; a caller's retry is still authorized | `test_i10_01_startup_decides_a_self_revocation_without_reauthorizing` |

The PASS is a technical review outside the author family; it is not implementation acceptance, which needs the Gate 1a-core evidence, nor Gate 0.

Schema version 1 was corrected in place rather than by later migrations, since no deployed database exists; its digest changed accordingly.

## Not yet implemented

Owed by later increments, so not claimed by the tests:
- the restore branches beyond an archive into a fresh instance (I-39, I-44): the replica's head and `attest-continuity`, node and site loss, the corruption branch, and a restore over a live instance with its archive first; step 5's tiers, which need the serving plane; the coverage lines of §14.4 step 4 in projections (D-123);
- `upms backup reconcile` and its scans, provider-held residuals, and the deletion states `managed_complete` and `complete` (§12.6);
- the archive triggers (schedule, orderly shutdown, after a deletion) and the separate `upms-backup` process, which need `upmsd`;
- the online replica: the networked off-site log copy with its 5 s deadline (§14.2; P-3 needs the secondary node), the data replica, disable markers and resynchronization;
- the session-bound capture operations (`save_note`, `capture_turn`, `save_checkpoint`), start-up recovery of interrupted publishes and the data replica's payload mirror (§8.1, §8.2);
- correction state and barriers in authorization, and per-session grant revisions (§7.1, §4.4);
- release accounting: the result's `C_ref` and `E_ref`, size-only accounting entries and the `revoked` control on a fenced release (§13.1, §10.10), and the send owner's process (§13.2);
- the worker role's grants on the outbox consumer tables;
- the serving plane and retrieval (§9, §10), and the opaque tokens of §5.1, which must be keyed from `credentials.server_key` so that a restore invalidates them (§14.7; I-56);
- lifecycle operations (§12), key rotation and destruction (§15);
- `upms init` deployment: role credentials, `pg_hba` and the socket; the command line around `credentials.provision` and its default directories (I-54);
- the daemon's connection handling around `credentials.Authenticator`, and the front ends that read the credential files (I-57, I-59);
- §14.7 over a live instance (BK-11 (e)), and §14.7's scratch-only credentials for a test restore that also loads keys and replays (BK-11 (g) beyond I-56).

Checks the database cannot enforce alone are also owed by the operations that write the rows: span coverage of the payload, ancestry acyclicity, and `control` and `deletion` state transitions.
