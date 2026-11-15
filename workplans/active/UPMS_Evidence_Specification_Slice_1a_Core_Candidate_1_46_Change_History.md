# UPMS Evidence Specification, Change Map (Candidate 1.45 → 1.46)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.46 repairs F-D443-04 of `UPMS_D4_0_43_Backup_Repairs_Astra_Review.md` and adds the evidence for D4 0.44:
- **BK-1:** a required object removed despite the pin;
- **BK-2:** a target holding a valid older archive and a signed-invalid newer one;
- **BK-3:**
  - a copied-volume local log;
  - a local head behind another head;
  - a disable marker paired with an affirmative attestation;
  - the "unknown" answer;
- **BK-5:** a hidden copy on a target with a known retention bound, before and after expiry;
- **BK-10:**
  - the decision-closed prefix, with positions asserted;
  - the unclosed prefix under load, with `undecided[]`;
  - set-aside and reissue, with old-request retries, a reissued bulk deletion's new `execute_at`, crashes around the new request, repeated resolution and a later restore;
- **inventory:** the rows for D4 0.44 are revised and added, and the counts recomputed.

Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_45.md` | `1b0857d50cc1b6cb42fa6e364dd03bbdd647b57ea2f563643b96a90028f94a5b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_46.md` | `546b45af317587e1a0c30c5fecb8e352ae7e53345fa55b83f38f35dc89d6c6af` |

## Edits

### 1.46.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.45
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.46
````

### 1.46.2 kind

Was:

````text
Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_45_Change_History.md`.
````

Now:

````text
**Revision 1.46** repairs F-D443-04 of `UPMS_D4_0_43_Backup_Repairs_Astra_Review.md` and covers D4 0.44's repairs, in BK-1, BK-2, BK-3, BK-5 and BK-10 and in the inventory. Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_46_Change_History.md`.
````

### 1.46.3 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_43.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_49.md` ("profile §n");
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_44.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_50.md` ("profile §n");
````

### 1.46.4 §4.13 heading

Was:

````text
### 4.13 Cases for optional backup (D4 0.43; core 6.29 T174 to T179, B1)
````

Now:

````text
### 4.13 Cases for optional backup (D4 0.44; core 6.29 T174 to T179, B1)
````

### 1.46.5 BK-1

Was:

````text
| BK-1 ARCH-RT | T174, B1; D4 §14.4 step 1, §14.5, §15 | Over F-ENV with F-TAG and the sealed tables populated: build an archive with serving tables omitted; at `archive.after_snapshot`, commit captures, a correction, a redaction, a deletion that the purge scheduler then tries to purge, and a scope-key rotation that tries to destroy the old version; wipe the instance; restore with the kit. Negatives: (a) another recovery key, (b) a kit with another signing key, (c) one flipped ciphertext byte, (d) one part whose digest differs inside an archive re-signed with a test-only signing key, (e) a manifest whose instance differs from the kit's. Then restore over a live instance whose positions are later than the archive's; build a second archive on the restored instance and restore it with the same kit; run `upms restore test` while the live instance runs | **Loading:** the database part equals the dump at the cut record for record; every payload and key version the snapshot references is in the archive, since the pin held purge and key destruction until the build ended, and the deletion lists this archive among its copies. **Applying:** the post-cut correction, redaction and deletion apply from their logged decisions, and their missing replacement payloads are listed as `missing_references`. (a) `recovery_key_mismatch`, (b) and (c) `archive_signature_invalid`, (d) refused on the digest, (e) `archive_identity_mismatch`; nothing is loaded in any of them. Over the live instance, the restore asks for confirmation, shows the archive's cut and writes a local archive first. The second archive verifies and restores with the original kit. The test restore reports matching counts and digests, leaves the live instance unchanged and writes no unresolved-copy entry | Publishing an archive while purge removes a referenced payload |
````

Now:

````text
| BK-1 ARCH-RT | T174, B1; D4 §14.4 step 1, §14.5, §15 | Over F-ENV with F-TAG and the sealed tables populated: build an archive with serving tables omitted; at `archive.after_snapshot`, commit captures, a correction, a redaction, a deletion that the purge scheduler then tries to purge, and a scope-key rotation that tries to destroy the old version; wipe the instance; restore with the kit. Negatives: (a) another recovery key, (b) a kit with another signing key, (c) one flipped ciphertext byte, (d) one part whose digest differs inside an archive re-signed with a test-only signing key, (e) a manifest whose instance differs from the kit's. Separately, delete a referenced payload object's file directly, despite the pin, during a build. Then restore over a live instance whose positions are later than the archive's; build a second archive on the restored instance and restore it with the same kit; run `upms restore test` while the live instance runs | **Loading:** the database part equals the dump at the cut record for record; every payload and key version the snapshot references is in the archive, since the pin held purge and key destruction until the build ended, and the deletion lists this archive among its copies. **Applying:** the post-cut correction, redaction and deletion apply from their logged decisions, and their missing replacement payloads are listed as `missing_references`. (a) `recovery_key_mismatch`, (b) and (c) `archive_signature_invalid`, (d) refused on the digest, (e) `archive_identity_mismatch`; nothing is loaded in any of them. The build whose object was removed fails with `archive_failed{incomplete}` and publishes nothing. Over the live instance, the restore asks for confirmation, shows the archive's cut and writes a local archive first. The second archive verifies and restores with the original kit. The test restore reports matching counts and digests, leaves the live instance unchanged and writes no unresolved-copy entry | Publishing an archive while purge removes a referenced payload |
````

### 1.46.6 BK-2

Was:

````text
| BK-2 COPY-POL | T175; D4 §14.5 publication protocol and copy policy | Single policy on a local target and on F-REMOTE. Crash at each of `archive.after_partial`, after verification, `archive.after_move`, `archive.after_record` and `archive.before_old_delete`; corrupt an uploaded copy so verification fails; use F-REMOTE's target that cannot move. Dated policy with `keep_latest` 3: run five archives, then fail the fifth's verification. Stall an upload for 10 min while capturing at 1 event/s. Fill the allocation to the disk reserve and run an archive | After every crash, at least one complete archive is recorded `current` and restorable, and discovery offers the newest valid one with its cut. No name is ever written over or renamed onto. The old copy is deleted only after the new one's `current` record is durable. A copy that fails verification is never `current`. Dated: exactly the latest three remain, and a failed fifth leaves the previous three. During the stalled upload, captures are acknowledged within their latency target. At the reserve: `archive_failed{disk_reserve}`, with no record changed | Replacing the old archive's name before the new one is recorded |
````

Now:

````text
| BK-2 COPY-POL | T175; D4 §14.5 publication protocol and copy policy | Single policy on a local target and on F-REMOTE. Crash at each of `archive.after_partial`, after verification, `archive.after_move`, `archive.after_record` and `archive.before_old_delete`; corrupt an uploaded copy so verification fails; use F-REMOTE's target that cannot move. Dated policy with `keep_latest` 3: run five archives, then fail the fifth's verification. Stall an upload for 10 min while capturing at 1 event/s. Fill the allocation to the disk reserve and run an archive. Finally, place on one target an older valid archive O and a newer archive N whose signature and identities are valid but whose manifest has a wrong part digest, and run discovery | After every crash, at least one complete archive is recorded `current` and restorable, and discovery offers the newest valid one with its cut. No name is ever written over or renamed onto. The old copy is deleted only after the new one's `current` record is durable. A copy that fails verification is never `current`. Dated: exactly the latest three remain, and a failed fifth leaves the previous three. During the stalled upload, captures are acknowledged within their latency target. At the reserve: `archive_failed{disk_reserve}`, with no record changed. Discovery rejects N on its digest and offers O | Replacing the old archive's name before the new one is recorded |
````

### 1.46.7 BK-3

Was:

````text
| BK-3 UNPROVEN | T176, D1, B1; D4 §14.4 step 2, §14.6, §8.3 | Archive A without serving tables. After A: delete a record; revoke a session grant; add a restriction tag; remove from a scope's eligibility a nonlocal processor (F-REMOTE's test endpoint), the local embedding processor and the language identifier. Lose the machine and the local log, and restore A. Branches: (i) the local log survives in place; (ii) mode `replica`: the replica becomes unreachable, the owner disables replication, more restrictions commit, the primary and every newer local state are destroyed, and the restore sees only the stale replica, once with the disable marker on the target and once with the target unreachable and the owner declining to attest; (iii) mode `replica` with replication continuous, no marker and the owner's attestation | Without acknowledgment the instance stays closed with `restore_unproven{restore_id, interval}`, and the acknowledgment prompt shows core §12.7's warning first. After acknowledgment: the restore record has `proof: unproven_acknowledged` and the interval, coverage lines and history reads name it, and every earlier session is ended. No removed processor is invoked: the gate logs no admission, the local model process loads nothing, and no embedding or language-identification job is queued. A is reported unavailable and E0 serves. A capture is tagged `und` with processing deferred, and is re-analyzed only after `restore review` approves the identifier's exact binding. (i) is proven: the deletion, the revocation, the tag and the narrowings survive. (ii) is unproven in both variants, and the replica's head is never taken as proof. (iii) is proven | Treating the replica's head as proof because its log shows no disable |
````

Now:

````text
| BK-3 UNPROVEN | T176, D1, B1; D4 §14.4 step 2, §14.6, §8.3 | Archive A without serving tables. After A: delete a record; revoke a session grant; add a restriction tag; remove from a scope's eligibility a nonlocal processor (F-REMOTE's test endpoint), the local embedding processor and the language identifier. Lose the machine and the local log, and restore A. Branches: (i) the local log survives in place; (ii) mode `replica`: the replica becomes unreachable, the owner disables replication, more restrictions commit, the primary and every newer local state are destroyed, and the restore sees only the stale replica, once with the disable marker on the target and once with the target unreachable and the owner declining to attest; (iii) mode `replica` with replication continuous, no marker and the owner's attestation. Further negatives: (iv) the local-log path holds an authentic log copied from a volume backup, whose head is behind the archive's log head; (v) a surviving local log whose head is behind the replica's head; (vi) a disable marker on the target, paired with the owner's affirmative attestation; (vii) as (iii), but the owner answers "unknown" | Without acknowledgment the instance stays closed with `restore_unproven{restore_id, interval}`, and the acknowledgment prompt shows core §12.7's warning first. After acknowledgment: the restore record has `proof: unproven_acknowledged` and the interval, coverage lines and history reads name it, and every earlier session is ended. No removed processor is invoked: the gate logs no admission, the local model process loads nothing, and no embedding or language-identification job is queued. A is reported unavailable and E0 serves. A capture is tagged `und` with processing deferred, and is re-analyzed only after `restore review` approves the identifier's exact binding. (i) is proven: the deletion, the revocation, the tag and the narrowings survive. (ii) is unproven in both variants, and the replica's head is never taken as proof. (iii) is proven. (iv), (v), (vi) and (vii) are unproven: a copied or lagging local log, a marker that contradicts the attestation, and an "unknown" answer each take the unproven branch. Every continuity attestation is logged with the restore, the candidate head and the markers observed | Treating the replica's head as proof because its log shows no disable |
````

### 1.46.8 BK-5

Was:

````text
| BK-5 DEL-COPY | T177, D2, B1; D4 §12.6, §14.5 reconciliation; F629-01 | Single and dated targets on F-REMOTE, with provider-held versions (retention 1 day, and `unknown`) and a **hidden version** that ordinary listings omit. Delete X, let the deletion trigger run, advance the clock past 1 day, and make one target unreachable. The owner copies an archive by hand outside the targets. Mode `replica`: (r1) disable, delete X, reconnect and resynchronize; (r2) disable, delete X, and lose the secondary for good. **Lost inventory**, each branch after restoring A, which holds X, and deleting X: (a) target B was added after A; (b) existing target T received later dated archives and a hidden version, and no target was added; (c) no target was used after A; (d) as (a), with B's rescan interrupted at `reconcile.mid_scan` | Every copy is listed with its state. The single copy leaves `replaced`. The 1-day provider-held copy leaves as "expired by the provider's stated policy, not verified" only after its retention; the `unknown` one stays until `attest-copy`. The unreachable copy leaves only on attestation. With nothing listed, the deletion is `managed_complete` with the standing line, and it becomes `complete` only after `attest-no-outside-copies`. (r1) the secondary's copies leave by verified purge on resynchronization; (r2) they stay listed until attestation. (a) stays blocked until `reconcile --targets B` and B's recorded rescan. (b) stays blocked until T is named and rescanned; the rescan lists the dated copies; closing adds a provider-held residual for the hidden version, which stays listed; "no target was added" cannot close it. (c) closes with `--none`. (d) stays open after the interrupted scan and closes only after a retried scan succeeds. Every entry is payload-free (S-6) | Closing reconciliation on a successful ordinary listing |
````

Now:

````text
| BK-5 DEL-COPY | T177, D2, B1; D4 §12.6, §14.5 reconciliation; F629-01 | Single and dated targets on F-REMOTE, with provider-held versions (retention 1 day, and `unknown`) and a **hidden version** that ordinary listings omit. Delete X, let the deletion trigger run, advance the clock past 1 day, and make one target unreachable. The owner copies an archive by hand outside the targets. Mode `replica`: (r1) disable, delete X, reconnect and resynchronize; (r2) disable, delete X, and lose the secondary for good. **Lost inventory**, each branch after restoring A, which holds X, and deleting X: (a) target B was added after A; (b) existing target T received later dated archives and a hidden version, and no target was added; (c) no target was used after A; (d) as (a), with B's rescan interrupted at `reconcile.mid_scan`; (e) target T with a provider-stated bound of 1 day received, after A, an archive holding X that was then removed and kept as a hidden version; restore A one hour after that removal, and reconcile naming T | Every copy is listed with its state. The single copy leaves `replaced`. The 1-day provider-held copy leaves as "expired by the provider's stated policy, not verified" only after its retention; the `unknown` one stays until `attest-copy`. The unreachable copy leaves only on attestation. With nothing listed, the deletion is `managed_complete` with the standing line, and it becomes `complete` only after `attest-no-outside-copies`. (r1) the secondary's copies leave by verified purge on resynchronization; (r2) they stay listed until attestation. (a) stays blocked until `reconcile --targets B` and B's recorded rescan. (b) stays blocked until T is named and rescanned; the rescan lists the dated copies; closing adds a provider-held residual for the hidden version, which stays listed; "no target was added" cannot close it. (c) closes with `--none`. (d) stays open after the interrupted scan and closes only after a retried scan succeeds. (e) closing adds a residual for T even though its retention is known; the residual blocks `managed_complete` until the reconciliation time plus 1 day, and then leaves as "expired by the provider's stated policy, not verified". Every entry is payload-free (S-6) | Closing reconciliation on a successful ordinary listing |
````

### 1.46.9 BK-10

Was:

````text
| BK-10 VOID-REPLAY | SC-D442-01; D4 §14.4 step 3, §14.5 step 4 | (a) The review's trajectory: snapshot `c` holds X. A plan-selected deletion's confirmation appends its entry. A capture adds matching Y, so the canonical recheck voids the confirmation with `preview_changed`. The `void` decision is delayed; build the archive, then lose the machine and restore. (b) Delay the decision past the writer's 10-min wait. (c) Pending control: crash after an entry's local append and before its canonical commit, then restore an older archive with that surviving local log. Resolve the resulting contained scope once with `restore resolve --void` and, on a copy, with `--apply` | (a) The archive's log holds the `void` decision because the writer waited, so replay does not apply the deletion and X survives. (b) `archive_failed{undecided_log}`, and nothing is published. (c) The entry has no row and is never decided `commit` against the older state, whether or not its preconditions hold there; its scope is `restore_unresolved`. `--void` appends a void with basis `owner_resolution`. `--apply` runs a new commit against the current state, whose preconditions are rechecked; it is refused `preview_changed` if they fail | Deciding `commit` because preconditions hold at the cut |
````

Now:

````text
| BK-10 VOID-REPLAY | SC-D442-01, SC-D443-01; D4 §14.4 step 3, §14.5 step 4 | (a) The 0.42 review's trajectory: snapshot `c` holds X. A plan-selected deletion's confirmation O is appended at position 100. A capture adds matching Y, and the canonical recheck voids O. Its `void` decision is delayed until the writer has read head 100 and is waiting, and then lands at 101. Lose the machine, and restore. (b) Under continuous log-writing load, every extension of the prefix adds a new undecided operation, until 10 min pass. (c) Pending control: crash after an entry's local append and before its canonical commit, then restore an older archive with that surviving local log. On copies of the contained state: `restore resolve --set-aside`; `--reissue` of a non-bulk operation; `--reissue` of a bulk deletion whose old `execute_at` has passed; crash at `commit.mid_canonical_transaction` during the reissued request, and separately after it commits; resolve the same entry twice; retry the old request's `request_id`; then build an archive and restore it | (a) The archive's log runs through position 101, its prefix is decision-closed, and replay skips O, so X survives. (b) The archive is published with `undecided[]` listing the undecided entries in its prefix and is marked `verified, with undecided entries`; restoring it contains those entries' scopes. (c) The entry is never decided `commit` or `void` against the older state, and its scope is `restore_unresolved`. Both choices log a `disposition` with the outcome `unresolved_historical`. `--reissue` creates a new request with new identities, runs the full validation, and asks for a fresh preview and confirmation. The reissued bulk deletion gets a new `execute_at` one hour after the new confirmation. After the crash, the disposition stands and the new request is retried by its own identity; after the commit, it is not repeated. A second resolution returns the first disposition. The old `request_id` returns the disposition receipt, never success. The scope's containment clears only when all its unresolved entries are dispositioned. The later restore replays the dispositions | Recording the owner's choice as the old request's success |
````

### 1.46.10 appendix B intro

Was:

````text
The normative clauses of the **D4 specification 0.43**,
````

Now:

````text
The normative clauses of the **D4 specification 0.44**,
````

### 1.46.11 C-14.1-15

Was:

````text
| C-14.1-14 | Format reserves later-slice kinds |  | not-testable | Format property with no stimulus in this slice |
````

Now:

````text
| C-14.1-14 | Format reserves later-slice kinds |  | not-testable | Format property with no stimulus in this slice |
| C-14.1-15 | `attestation` entries carry typed, content-free replayable state for reconciliation, residuals, attestations, continuity and dispositions | BK-5, BK-10 (c), S-6 | covered | added for D4 0.44 (F-D443-03); BK-10 (c)'s later restore replays dispositions, BK-5's reconciliation replay is exercised by restoring a snapshot taken before a successful reconciliation and an interrupted scan |
````

### 1.46.12 C-14.4-26

Was:

````text
| C-14.4-26 | An undecided entry without a row is never decided `commit` or `void` against an earlier state; its scope is contained; `restore resolve` decides it with basis `owner_resolution`, `--apply` as a new commit | BK-10 | covered | added for D4 0.43 (SC-D442-01) |
````

Now:

````text
| C-14.4-26 | An undecided entry without a row is never decided `commit` or `void` against an earlier state; its scope is contained; `restore resolve --set-aside \| --reissue` commits a disposition (`unresolved_historical`); `--reissue` is a fresh request with full validation, fresh preview and new `execute_at`; old-request retries return the disposition receipt; containment clears when every unresolved entry is dispositioned | BK-10 (c) | covered | added for D4 0.43; revised for D4 0.44 (F-D443-02) |
````

### 1.46.13 C-14.4-30

Was:

````text
| C-14.4-29 | A local log proves latestness only as the live writer's log in place, with a head at least every other head found | BK-3 (i), BK-10 (c) | covered | added for D4 0.43 |
````

Now:

````text
| C-14.4-29 | A local log proves latestness only as the live writer's log in place, with a head at least every other head found | BK-3 (i), BK-10 (c) | covered | added for D4 0.43 |
| C-14.4-30 | The continuity prompt discloses its dependency, offers "unknown", and logs the attestation with restore, head and markers | BK-3 (vi), (vii) | covered | added for D4 0.44 |
````

### 1.46.14 C-14.5-20

Was:

````text
| C-14.5-20 | The writer waits until every entry up to the copied head is decided, or fails `archive_failed{undecided_log}` | BK-10 (a), (b) | covered | added for D4 0.43 |
````

Now:

````text
| C-14.5-20 | The writer copies a decision-closed prefix, or lists the prefix's undecided entries in `undecided[]` after 10 min; restore contains their scopes | BK-10 (a), (b) | covered | added for D4 0.43; revised for D4 0.44 (SC-D443-01) |
````

### 1.46.15 C-14.5-24

Was:

````text
| C-14.5-24 | Reconciliation closes only after recorded successful rescans; failed scans keep it open; provider-held residuals for targets without a stated bound | BK-5 (b), (d) | covered | added for D4 0.43 |
````

Now:

````text
| C-14.5-24 | Reconciliation closes only after recorded successful rescans; failed scans keep it open; a provider-held residual for every named remote target, exiting at reconciliation time plus a stated bound or by attestation | BK-5 (b), (d), (e) | covered | added for D4 0.43; revised for D4 0.44 (F-D443-01) |
````

### 1.46.16 C-14.5-26

Was:

````text
| C-14.5-25 | Configured methods and effective protection are distinguished | BK-6 | covered | added for D4 0.43 |
````

Now:

````text
| C-14.5-25 | Configured methods and effective protection are distinguished | BK-6 | covered | added for D4 0.43 |
| C-14.5-26 | Discovery applies the complete validation (signature, identities, part digests, required parts); the crash guarantee holds once a first archive is recorded | BK-2 | covered | added for D4 0.44 (F-D443-05) |
````

### 1.46.17 appendix A: 1.46

Was:

````text
- **Read directly for revision 1.45:**
````

Now:

````text
- **Read directly for revision 1.46:** the Astra review of the D4 0.43 package; D4 0.44 §§14.1, 14.4, 14.5.
- **Read directly for revision 1.45:**
````

### 1.46.18 appendix B counts

Was:

````text
Counts, computed from the rows below: covered 670, later-slice 3, not-testable 22, owner-blocked 3, structural 30, total 728.
````

Now:

````text
Counts, computed from the rows below: covered 673, later-slice 3, not-testable 22, owner-blocked 3, structural 30, total 731.
````
