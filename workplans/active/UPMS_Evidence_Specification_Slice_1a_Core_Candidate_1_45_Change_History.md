# UPMS Evidence Specification, Change Map (Candidate 1.44 → 1.45)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.45 repairs F-D442-08 of `UPMS_D4_0_42_Optional_Backup_Astra_Review.md` and adds the evidence for D4 0.43's repairs.
- **The impossible oracle.** BK-3's coordination blocker, which the recovery log does not hold, is replaced by a logged restriction tag.
- **Discrimination.** BK-1 to BK-9 gain the missing stimuli the review listed: restore over a newer live instance; concurrent capture, purge and key rotation during a build; backup after restore under the same kit; every crash point of the publication protocol; a stalled archive while commits proceed; the disabled-replica branch with only a stale replica; owner-agent indistinguishability; invisible provider versions and interrupted reconciliation; disable–delete–reconnect and disable–delete–loss; crashes during disable and resynchronization; a scan for the recovery private key; and process-failure durability in mode `none`.
- **The replay challenge.** A new BK-10 covers SC-D442-01's lost-void-row trajectory with its pending control.
- **Fixtures.** F-MODE assigns a mode to every replica-dependent case and branch, and F-MULTI makes the fixture-only second principal and scope explicit.
- **Inventory.** Appendix B's coverage assignments are corrected and its new rows added, with the counts recomputed.

Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_44.md` | `b5d36c600221156645748c83009e1ec7523f2b2b18ce45135c535ff6de46a171` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_45.md` | `1b0857d50cc1b6cb42fa6e364dd03bbdd647b57ea2f563643b96a90028f94a5b` |

## Edits

### 1.45.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.44
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.45
````

### 1.45.2 kind: revision 1.45

Was:

````text
Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_44_Change_History.md`.
````

Now:

````text
**Revision 1.45** repairs F-D442-08 of `UPMS_D4_0_42_Optional_Backup_Astra_Review.md`. BK-3's blocker oracle, which no conforming implementation could meet, is replaced. BK-1 to BK-9 gain the stimuli that review found missing, and BK-10 covers SC-D442-01. F-MODE assigns a mode to every case, F-MULTI is explicit, and the inventory is corrected for D4 0.43. Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_45_Change_History.md`.
````

### 1.45.3 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_42.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_48.md` ("profile §n");
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_43.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_49.md` ("profile §n");
````

### 1.45.4 F-MODE and F-MULTI

Was:

````text
| F-MODE | The three effective modes: `archive` (F-REMOTE plus a local target; the default for §4.13), `replica` (a second PostgreSQL cluster, payload mirror and log-copy service on the test host, for cases marked [replica]: T13 (c) and (f), RL-1, PURGE-M, X18, V-4, V-16, BK-3 (ii) and (iii), BK-6) and `none` |
````

Now:

````text
| F-MODE | The three effective modes. **`archive`**: F-REMOTE plus a local target; the default for §4.13 and for every case not listed here. **`replica`**: a second PostgreSQL cluster, payload mirror and log-copy service on the test host, for C-2's mirror branch, T13 (c), (d), (f) and (g), RL-1, PURGE-M, D2-status, T84, X18, V-4, V-16, BK-3 (ii) and (iii), BK-5 (r1) and (r2), and BK-6's replica part. **`none`**: BK-6's first configuration and BK-9's second part. A case with branches in different modes names the mode per branch |
| F-MULTI | A **fixture-only** extension beyond this slice's one-user, one-personal-scope contract: a second human principal and a second personal scope, created by the test harness through the canonical tables, used only by BK-4 to exercise refusals and per-scope review. Production still has exactly one human user and one personal scope (D4 §4.1, §5.2) |
````

### 1.45.5 failpoints

Was:

````text
`archive.after_snapshot`, `archive.mid_upload`, `archive.before_replace`, `shutdown.before_archive`.
````

Now:

````text
`archive.after_snapshot`, `archive.mid_upload`, `archive.after_partial`, `archive.after_move`, `archive.after_record`, `archive.before_old_delete`, `shutdown.before_archive`, `replica.mid_disable`, `replica.mid_resync`, `reconcile.mid_scan`.
````

### 1.45.6 §4.13 heading

Was:

````text
### 4.13 Cases for optional backup (D4 0.42; core 6.29 T174 to T179, B1)
````

Now:

````text
### 4.13 Cases for optional backup (D4 0.43; core 6.29 T174 to T179, B1)
````

### 1.45.7 BK-1 to BK-10

Was:

````text
| BK-1 ARCH-RT | T174, B1; D4 §14.4 step 1, §14.5 | Over F-ENV with F-TAG and the sealed tables populated: build an archive with serving tables omitted; wipe the instance; restore it with the kit and the recovery key; also restore with (a) another recovery key, (b) a kit whose signing key differs, (c) one flipped ciphertext byte, (d) one part whose digest differs inside a validly re-signed archive made with a test-only signing key; then `upms restore test` on the archive while the live instance runs | The restored canonical and sealed tables equal the dump at the cut, record for record; every payload referenced at the cut decrypts; E0, E1 and E2 rebuild and A rebuilds after review where the restore is proven; the restore record names the archive, the cut and the positions. (a) `recovery_key_mismatch`, (b) and (c) `archive_signature_invalid`, (d) refused on the digest, each with nothing loaded. The test restore reports matching counts and digests, leaves the live instance's tables, positions and sessions unchanged and writes no unresolved-copy entry | Restoring without checking the outer signature |
| BK-2 COPY-POL | T175; D4 §14.5 copy policy | Single policy on a local target and on F-REMOTE: fail at `archive.mid_upload`; fail verification by corrupting the uploaded bytes; crash at `archive.before_replace`; on F-REMOTE's no-atomic-replace backend, crash between the verified upload and the move. Dated policy with `keep_latest` 3: run five archives; then fail the fifth's verification. Finally fill the allocation to the disk reserve and run an archive | After each failure the earlier archive is intact, listed `current`, and restorable; no earlier copy is removed before its successor is `verified`; on the no-atomic-replace backend restore discovery finds a copy whose signature verifies under either name. Dated: exactly the latest three remain, each older one removed only after its successor verified, each removal verified by listing; a failed fifth leaves the previous three. At the reserve: `archive_failed{disk_reserve}`, no record changed and the earlier copies intact | Deleting the old copy before verifying the new one |
| BK-3 UNPROVEN | T176, D1, B1; D4 §14.4 step 2, §14.6 | Archive A without serving tables; after A: delete a record, revoke a session grant, remove a nonlocal processor (F-REMOTE's test processor endpoint) and the local embedding processor from a scope's eligibility, and record a coordination objection-like `blocker`; lose the machine and the local log; restore A. Variants: (i) the local log survives; (ii) mode `replica`, where the owner disabled the replica before the loss and more restrictions committed after; (iii) mode `replica` with replication enabled throughout | Without the acknowledgment the instance stays closed with `restore_unproven{restore_id, interval}`; the acknowledgment prompt shows core §12.7's warning first. After it: the restore record has `proof: unproven_acknowledged` and the interval; coverage lines and history reads name it; every earlier session is ended; neither removed processor is invoked (the processor gate's log shows no admission, the local model's process shows no load, and no embedding job is queued) while A is reported unavailable and E0 serves; only after `upms restore review` approving exact bindings does any processor run on the scope. (i) is proven: the deletion stays in force and the revocation, both narrowings and the blocker survive. (ii) is unproven: the replica's head is not taken as proof. (iii) is proven | Treating "local" as eligible under containment |
| BK-4 CONTAIN | D4 §14.6, §7.2, §14.4 (D-150) | After BK-3's acknowledged restore: a non-owner credential reads a contained scope; the owner's agent session calls `upms_search`; the owner's direct entry captures and searches; a deletion is confirmed and purged; one scope is reviewed and another is not; a `restore_unresolved` scope from an undecidable entry is reviewed | The non-owner gets `not_found_or_unauthorized`, indistinguishable from absence (§7.2); the agent session gets `scope_contained{restore_id}` until a grant issued after review; the owner's direct capture commits and E0 serves it; the purge completes on every live surface without any processor invocation; the unreviewed scope stays contained after the other's review; the review leaves the `restore_unresolved` scope contained (D-150) | Clearing containment for every scope on the first review |
| BK-5 DEL-COPY | T177, D2, B1; D4 §12.6 completion, §14.5 unresolved-copy entry; Astra F629-01 | With single and dated targets and F-REMOTE's provider-held versions (retention 1 day, and `unknown`): delete X; let the deletion trigger run; advance the clock past 1 day; make one target unreachable. Separately, the owner copies an archive holding X by hand to a directory outside the targets. **Lost inventory, three branches**, each after restoring archive A that holds X and deleting X: (a) after A, target B was added and received an archive holding X; (b) no target was added, but existing target T received later dated archives holding X; (c) no target was used after A | `purged_live` lists every copy with its state; the trigger's verified replacement gives the single copy `replaced`; the provider-held copy becomes `expired_by_provider_policy`, shown as "expired by the provider's stated policy, not verified", only after its retention; with `unknown` it stays listed until `attest-copy`; the unreachable copy leaves only on attestation. With nothing listed the deletion is `managed_complete` with the standing line; it becomes `complete` only after `attest-no-outside-copies`. (a) blocked until `reconcile --targets B`, then B's copy is listed and removed; (b) blocked until `reconcile --targets T` and a rescan of T, which lists the later dated copies, and an attestation of "no target was added" cannot close it; (c) closes with `reconcile --none` (`attested_none`). Every entry and attestation is payload-free (S-6) | Clearing the unresolved-copy entry on "no target added" |
| BK-6 PROT | T178, B1; D4 §14.5 protection statement, §14.2 | Configurations: none; local target only; declared sync folder only; F-REMOTE verified; F-REMOTE whose first upload fails verification; F-REMOTE whose newest verified archive is older than twice its period; F-REMOTE whose latest attempt failed after a success; mode `replica` healthy with archives disabled (negative control). Then in mode `replica`: stop the replica during log-writing operations, disable it, re-enable it | Each statement matches its core §12.7 row, with a declared folder shown as declared; the warning appears in `upms status` and as one L0 line within the L0 budget exactly in the three warned cases, never blocks a capture or a read, and is absent in the negative control. Disabling during the outage completes the pending operations with local durability after the `backup_config` entry; the statement weakens at that position; after re-enabling it returns to `replica` only when the standby, the mirror and the log copy have caught up | A statement computed from the configuration alone, ignoring failed attempts |
| BK-7 PRIV-TRIG | T179; D4 §14.5 triggers and targets, §3.2 | Capture texts containing distinctive marker strings, a scope name and a record title; run archives to every target class; scan every byte each target received and every file name; scan the data directory, every archive, every export and every log for the rclone configuration's token. Kill `upmsd` with `kill -9` (no shutdown archive), stop it while the 03:00 schedule passes, then start it; stop it with `SIGTERM` with a slow F-REMOTE that exceeds 120 s | No marker, name or title appears in any target's bytes or names; the token appears only in `upms-backup`'s private file. After `kill -9` no shutdown archive was attempted; at the next start the missed scheduled archive runs; under `SIGTERM` the archive is attempted, abandoned at 120 s, recorded failed, and shutdown completes | Naming archives after the scope |
| BK-8 BK-CONF | D4 §17, §14.1, §14.5 configuration | Change the backup configuration by direct entry in administrator mode; attempt the same from an agent session, from direct entry outside administrator mode and through `upms config` editing of the file; disable archives; generate a new recovery key pair | Only the direct-entry, administrator-mode change commits, as a `backup_config` revision and log entry; the others are refused `forbidden`. Disabling is recorded and the statement changes. After the new key pair, later archives need the new key and earlier ones still restore with the old kit | Accepting a configuration change through the file |
| BK-9 LOG-MODES | D4 §14.2, §14.3 | Run RL-1's crash points (e), (f), (g), (i) and (j) in mode `archive`; in mode `none` destroy the data directory | In mode `archive` every operation entry is decided exactly once with local durability only, and nothing waits for an off-site copy; in mode `none` the status before the loss showed the `none` row and the warning, and no restore source exists | Waiting for an off-site acknowledgement with the replica disabled |
````

Now:

````text
| BK-1 ARCH-RT | T174, B1; D4 §14.4 step 1, §14.5, §15 | Over F-ENV with F-TAG and the sealed tables populated: build an archive with serving tables omitted; at `archive.after_snapshot`, commit captures, a correction, a redaction, a deletion that the purge scheduler then tries to purge, and a scope-key rotation that tries to destroy the old version; wipe the instance; restore with the kit. Negatives: (a) another recovery key, (b) a kit with another signing key, (c) one flipped ciphertext byte, (d) one part whose digest differs inside an archive re-signed with a test-only signing key, (e) a manifest whose instance differs from the kit's. Then restore over a live instance whose positions are later than the archive's; build a second archive on the restored instance and restore it with the same kit; run `upms restore test` while the live instance runs | **Loading:** the database part equals the dump at the cut record for record; every payload and key version the snapshot references is in the archive, since the pin held purge and key destruction until the build ended, and the deletion lists this archive among its copies. **Applying:** the post-cut correction, redaction and deletion apply from their logged decisions, and their missing replacement payloads are listed as `missing_references`. (a) `recovery_key_mismatch`, (b) and (c) `archive_signature_invalid`, (d) refused on the digest, (e) `archive_identity_mismatch`; nothing is loaded in any of them. Over the live instance, the restore asks for confirmation, shows the archive's cut and writes a local archive first. The second archive verifies and restores with the original kit. The test restore reports matching counts and digests, leaves the live instance unchanged and writes no unresolved-copy entry | Publishing an archive while purge removes a referenced payload |
| BK-2 COPY-POL | T175; D4 §14.5 publication protocol and copy policy | Single policy on a local target and on F-REMOTE. Crash at each of `archive.after_partial`, after verification, `archive.after_move`, `archive.after_record` and `archive.before_old_delete`; corrupt an uploaded copy so verification fails; use F-REMOTE's target that cannot move. Dated policy with `keep_latest` 3: run five archives, then fail the fifth's verification. Stall an upload for 10 min while capturing at 1 event/s. Fill the allocation to the disk reserve and run an archive | After every crash, at least one complete archive is recorded `current` and restorable, and discovery offers the newest valid one with its cut. No name is ever written over or renamed onto. The old copy is deleted only after the new one's `current` record is durable. A copy that fails verification is never `current`. Dated: exactly the latest three remain, and a failed fifth leaves the previous three. During the stalled upload, captures are acknowledged within their latency target. At the reserve: `archive_failed{disk_reserve}`, with no record changed | Replacing the old archive's name before the new one is recorded |
| BK-3 UNPROVEN | T176, D1, B1; D4 §14.4 step 2, §14.6, §8.3 | Archive A without serving tables. After A: delete a record; revoke a session grant; add a restriction tag; remove from a scope's eligibility a nonlocal processor (F-REMOTE's test endpoint), the local embedding processor and the language identifier. Lose the machine and the local log, and restore A. Branches: (i) the local log survives in place; (ii) mode `replica`: the replica becomes unreachable, the owner disables replication, more restrictions commit, the primary and every newer local state are destroyed, and the restore sees only the stale replica, once with the disable marker on the target and once with the target unreachable and the owner declining to attest; (iii) mode `replica` with replication continuous, no marker and the owner's attestation | Without acknowledgment the instance stays closed with `restore_unproven{restore_id, interval}`, and the acknowledgment prompt shows core §12.7's warning first. After acknowledgment: the restore record has `proof: unproven_acknowledged` and the interval, coverage lines and history reads name it, and every earlier session is ended. No removed processor is invoked: the gate logs no admission, the local model process loads nothing, and no embedding or language-identification job is queued. A is reported unavailable and E0 serves. A capture is tagged `und` with processing deferred, and is re-analyzed only after `restore review` approves the identifier's exact binding. (i) is proven: the deletion, the revocation, the tag and the narrowings survive. (ii) is unproven in both variants, and the replica's head is never taken as proof. (iii) is proven | Treating the replica's head as proof because its log shows no disable |
| BK-4 CONTAIN | D4 §14.6, §7.1, §7.2, §14.4 (D-150) | F-MULTI. After BK-3's acknowledged restore: the second principal reads a target in a contained scope. The owner's agent session, with a post-restore grant that lacks `read` on a tagged target, reads that target, an absent identity and a readable target. The owner's direct entry captures and searches. A deletion is confirmed and purged. One scope is reviewed and the other is not. A `restore_unresolved` scope from BK-10 is reviewed | The second principal gets `not_found_or_unauthorized`. The agent session gets the same `not_found_or_unauthorized` for the unreadable target and the absent identity, indistinguishably, and `scope_contained{restore_id}` only for the readable target. The direct capture commits tagged `und`, and E0 serves it. The purge completes on every live surface with no processor invocation. The unreviewed scope stays contained, and review leaves the `restore_unresolved` scope contained (D-150) | Returning `scope_contained` before the visibility check |
| BK-5 DEL-COPY | T177, D2, B1; D4 §12.6, §14.5 reconciliation; F629-01 | Single and dated targets on F-REMOTE, with provider-held versions (retention 1 day, and `unknown`) and a **hidden version** that ordinary listings omit. Delete X, let the deletion trigger run, advance the clock past 1 day, and make one target unreachable. The owner copies an archive by hand outside the targets. Mode `replica`: (r1) disable, delete X, reconnect and resynchronize; (r2) disable, delete X, and lose the secondary for good. **Lost inventory**, each branch after restoring A, which holds X, and deleting X: (a) target B was added after A; (b) existing target T received later dated archives and a hidden version, and no target was added; (c) no target was used after A; (d) as (a), with B's rescan interrupted at `reconcile.mid_scan` | Every copy is listed with its state. The single copy leaves `replaced`. The 1-day provider-held copy leaves as "expired by the provider's stated policy, not verified" only after its retention; the `unknown` one stays until `attest-copy`. The unreachable copy leaves only on attestation. With nothing listed, the deletion is `managed_complete` with the standing line, and it becomes `complete` only after `attest-no-outside-copies`. (r1) the secondary's copies leave by verified purge on resynchronization; (r2) they stay listed until attestation. (a) stays blocked until `reconcile --targets B` and B's recorded rescan. (b) stays blocked until T is named and rescanned; the rescan lists the dated copies; closing adds a provider-held residual for the hidden version, which stays listed; "no target was added" cannot close it. (c) closes with `--none`. (d) stays open after the interrupted scan and closes only after a retried scan succeeds. Every entry is payload-free (S-6) | Closing reconciliation on a successful ordinary listing |
| BK-6 PROT | T178, B1; D4 §14.5 protection statement, §14.2 | Configurations: none; local target only; declared folder only; F-REMOTE verified; F-REMOTE with its first upload failing verification; F-REMOTE with the newest verified archive older than twice its period; F-REMOTE with the latest attempt failing after a success; mode `replica`, healthy, with archives disabled (negative control). Then in mode `replica`: stop the replica during log-writing operations, disable it, crash at `replica.mid_disable`, re-enable it, and crash at `replica.mid_resync` | Each statement matches its core §12.7 row; the declared folder is shown as declared; configured and effective protection are shown separately. The warning appears in `upms status` and as one L0 line within the L0 budget exactly in the warned cases, never blocks a capture or a read, and is absent in the negative control. After the disable, pending operations complete locally after the `backup_config` entry, a disable marker reaches the reachable target, and the statement weakens at that position. After either crash, start-up completes the disable or the resynchronization from the log, and the statement returns to `replica` only after synchronization completes | Reporting `replica` while resynchronization is incomplete |
| BK-7 PRIV-TRIG | T179; D4 §14.5 triggers and names, §3.2 | Capture texts with distinctive marker strings, a scope name and a record title. Run archives to every target class, then scan every byte and every name each target received, and scan the data directory, every archive, every export and every log for the rclone configuration's token. `kill -9` `upmsd`. Stop it while 03:00 passes, then start it. Send `SIGTERM` with an F-REMOTE stalled past 120 s while commits continue | No marker, name or title appears in any target's bytes or names, and the token appears only in `upms-backup`'s private file. After `kill -9`, no shutdown archive was attempted. At the next start, the missed scheduled archive runs. Under `SIGTERM` the archive is attempted, abandoned at 120 s and recorded failed, and shutdown completes; commits during the stall are acknowledged | Naming archives after the scope |
| BK-8 BK-CONF | D4 §17, §14.1, §14.5, §15; R-25 | Change the backup configuration by re-authenticated direct entry with a reason. Attempt the same from an agent session, from direct entry without re-authentication, and by editing the configuration file. Enable archives and record the kit. Scan the whole instance tree, the temporary directories, the process environment and the logs for the recovery private key's bytes and its encodings. Generate a new recovery key pair. Lose the machine, restore with the original kit, and build and restore an archive on the restored instance | Only the re-authenticated change commits, as a `backup_config` revision and log entry; the others are refused `forbidden`. The recovery private key appears nowhere in the scan. After the new key pair, later archives need the new kit, and earlier ones still restore with the old kit. After machine loss, the restored instance signs with the original signing key, and its new archive verifies against the original kit | Keeping the recovery private key in a cache file |
| BK-9 LOG-MODES | D4 §14.2, §14.3 | In mode `archive`, run RL-1's crash points (e), (f), (g), (i) and (j). In mode `none`, `kill -9` `upmsd` after acknowledged commits, then destroy the data directory | In mode `archive`, every operation entry is decided exactly once with local durability only, and nothing waits for an off-site copy. In mode `none`, every acknowledged commit survives the process failure. Before the loss, the status showed the `none` row and the warning, and no restore source exists | Waiting for an off-site acknowledgement with the replica disabled |
| BK-10 VOID-REPLAY | SC-D442-01; D4 §14.4 step 3, §14.5 step 4 | (a) The review's trajectory: snapshot `c` holds X. A plan-selected deletion's confirmation appends its entry. A capture adds matching Y, so the canonical recheck voids the confirmation with `preview_changed`. The `void` decision is delayed; build the archive, then lose the machine and restore. (b) Delay the decision past the writer's 10-min wait. (c) Pending control: crash after an entry's local append and before its canonical commit, then restore an older archive with that surviving local log. Resolve the resulting contained scope once with `restore resolve --void` and, on a copy, with `--apply` | (a) The archive's log holds the `void` decision because the writer waited, so replay does not apply the deletion and X survives. (b) `archive_failed{undecided_log}`, and nothing is published. (c) The entry has no row and is never decided `commit` against the older state, whether or not its preconditions hold there; its scope is `restore_unresolved`. `--void` appends a void with basis `owner_resolution`. `--apply` runs a new commit against the current state, whose preconditions are rechecked; it is refused `preview_changed` if they fail | Deciding `commit` because preconditions hold at the cut |
````

### 1.45.8 appendix B intro

Was:

````text
The normative clauses of the **D4 specification 0.42**,
````

Now:

````text
The normative clauses of the **D4 specification 0.43**,
````

### 1.45.9 C-12.6-30

Was:

````text
| C-12.6-30 | Mirror and standby surfaces listed only while the online replica is enabled | BK-5, PURGE-M | covered | added for D4 0.42; PURGE-M is [replica] |
````

Now:

````text
| C-12.6-30 | Mirror and standby are live surfaces while the online replica is enabled; after a disable they are listed copies leaving by verified purge on resynchronization or by attestation | BK-5 (r1), (r2), PURGE-M | covered | added for D4 0.42; revised for D4 0.43 (F-D442-02) |
| C-12.7-10 | The purge scheduler waits for the mirror and standby only while the replica is enabled; otherwise it lists the secondary's copies | BK-5 (r1), (r2) | covered | added for D4 0.43 |
````

### 1.45.10 C-8.3 containment

Was:

````text
| C-8.3-5 | Detection never decides a typed value |  | not-testable | No typed values in this slice |
````

Now:

````text
| C-8.3-5 | Detection never decides a typed value |  | not-testable | No typed values in this slice |
| C-8.3-6 | In a contained scope no identifier runs; new spans are tagged `und`, deferred, and re-analyzed after review | BK-3, BK-4 | covered | added for D4 0.43 (F-D442-06) |
````

### 1.45.11 C-14.4-22

Was:

````text
| C-14.4-22 | Restore over a newer live instance needs confirmation and writes a local archive first | BK-1 | covered | added for D4 0.42 |
````

Now:

````text
| C-14.4-22 | Restore over a newer live instance needs confirmation and writes a local archive first | BK-1 | covered | added for D4 0.42; stimulus added in 1.45 |
````

### 1.45.12 C-14.4 new rows

Was:

````text
| C-14.4-25 | Restore record carries archive, proof and unproven interval; restore line names the interval | BK-3 | covered | added for D4 0.42 |
````

Now:

````text
| C-14.4-25 | Restore record carries archive, proof and unproven interval; restore line names the interval | BK-3 | covered | added for D4 0.42 |
| C-14.4-26 | An undecided entry without a row is never decided `commit` or `void` against an earlier state; its scope is contained; `restore resolve` decides it with basis `owner_resolution`, `--apply` as a new commit | BK-10 | covered | added for D4 0.43 (SC-D442-01) |
| C-14.4-27 | The manifest's identity and instance agree with the outer identity and the kit; the cut is shown before confirmation | BK-1 | covered | added for D4 0.43 |
| C-14.4-28 | The replica's head proves latestness only with no newer disable marker and the owner's continuity attestation | BK-3 (ii), (iii) | covered | added for D4 0.43 |
| C-14.4-29 | A local log proves latestness only as the live writer's log in place, with a head at least every other head found | BK-3 (i), BK-10 (c) | covered | added for D4 0.43 |
````

### 1.45.13 C-14.5-6

Was:

````text
| C-14.5-6 | Log copied to its head after the dump; entries after the cut decided at restore | BK-1, BK-3 | covered | added for D4 0.42 |
````

Now:

````text
| C-14.5-6 | Log copied to a head read after the dump; entries after the cut carry their decisions | BK-10, BK-1 | covered | added for D4 0.42; revised for D4 0.43 |
````

### 1.45.14 C-14.5-9

Was:

````text
| C-14.5-9 | Archiving never blocks a commit | BK-2, BK-7 | covered | added for D4 0.42 |
````

Now:

````text
| C-14.5-9 | Archiving never blocks a commit | BK-2 (stalled upload), BK-7 (stall under `SIGTERM`) | covered | added for D4 0.42; stimulus added in 1.45 |
````

### 1.45.15 C-14.5 new rows

Was:

````text
| C-14.5-18 | Unresolved-copy entry per archive restore, closed only by reconciliation of every target used or `--none`; test restore writes none | BK-5, BK-1 | covered | added for D4 0.42; F629-01 |
````

Now:

````text
| C-14.5-18 | Unresolved-copy entry per archive restore, closed only by reconciliation of every target used or `--none`; test restore writes none | BK-5, BK-1 | covered | added for D4 0.42; F629-01 |
| C-14.5-19 | The archive pin defers purge and key destruction for referenced objects and versions; a missing one fails `archive_failed{incomplete}`; nothing incomplete is published | BK-1 | covered | added for D4 0.43 |
| C-14.5-20 | The writer waits until every entry up to the copied head is decided, or fails `archive_failed{undecided_log}` | BK-10 (a), (b) | covered | added for D4 0.43 |
| C-14.5-21 | The signing private key travels in the archive; a restored instance signs under the same kit | BK-8, BK-1 | covered | added for D4 0.43 |
| C-14.5-22 | Disabling writes a disable marker to every reachable target; a disabled secondary keeps its copies listed | BK-6, BK-5 (r1), (r2) | covered | added for D4 0.43 |
| C-14.5-23 | Publication protocol: own names, verify, move to a new name, record `current` before deleting earlier copies; discovery validates fully | BK-2 | covered | added for D4 0.43 |
| C-14.5-24 | Reconciliation closes only after recorded successful rescans; failed scans keep it open; provider-held residuals for targets without a stated bound | BK-5 (b), (d) | covered | added for D4 0.43 |
| C-14.5-25 | Configured methods and effective protection are distinguished | BK-6 | covered | added for D4 0.43 |
````

### 1.45.16 C-14.6-8

Was:

````text
| C-14.6-7 | Review leaves `restore_unresolved` scopes contained (D-150) | BK-4 | covered | added for D4 0.42 |
````

Now:

````text
| C-14.6-7 | Review leaves `restore_unresolved` scopes contained (D-150) | BK-4 | covered | added for D4 0.42 |
| C-14.6-8 | Visibility checks run before `scope_contained`; unreadable and absent targets are indistinguishable | BK-4 | covered | added for D4 0.43 (F-D442-06) |
````

### 1.45.17 C-15-14

Was:

````text
| C-15-14 | Recovery key pair and signing key generated at enablement; private half shown once, never stored | BK-1, BK-8, S-6 | covered | added for D4 0.42 |
````

Now:

````text
| C-15-14 | Recovery key pair and signing key generated at enablement; private half shown once, never stored | BK-8 (storage scan), BK-1 | covered | added for D4 0.42; stimulus added in 1.45 |
````

### 1.45.18 C-17-5

Was:

````text
| C-17-5 | Backup configuration changed only by the tenant owner by direct entry in administrator mode; each change a logged revision; credentials never in a revision | BK-8, BK-7 | covered | added for D4 0.42 |
````

Now:

````text
| C-17-5 | Backup configuration changed only by the tenant owner by re-authenticated direct entry with a reason (R-25); each change a logged revision; credentials never in a revision | BK-8, BK-7 | covered | added for D4 0.42; revised for D4 0.43 (F-D442-07) |
````

### 1.45.19 appendix A: 1.45

Was:

````text
- **Read directly for revision 1.44:**
````

Now:

````text
- **Read directly for revision 1.45:** the Astra review of the D4 0.42 package; D4 0.43 §§8.3, 12.6, 12.7, 14.4 to 14.6, 18, 24.
- **Read directly for revision 1.44:**
````

### 1.45.20 appendix B counts

Was:

````text
Counts, computed from the rows below: covered 656, later-slice 3, not-testable 22, owner-blocked 3, structural 30, total 714.
````

Now:

````text
Counts, computed from the rows below: covered 670, later-slice 3, not-testable 22, owner-blocked 3, structural 30, total 728.
````
