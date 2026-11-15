# UPMS Evidence Specification, Change Map (Candidate 1.46 → 1.47)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.47 repairs F-D444-03 and F-D444-04 of `UPMS_D4_0_44_Backup_Repairs_Astra_Review.md` and adds the evidence for D4 0.45:
- **BK-3 (viii):** an authentic copied-volume log whose head is greatest, with no replica witness;
- **BK-2:** a seeded prior archive, with first publication asserted separately;
- **BK-5 (f):** closure reconstructed while the target is unreachable;
- **BK-10 (d) to (f):** the single-operation timeout, ordinary restart after each disposition choice, and restores from snapshots before and after a disposition, followed by a quiet archive;
- **inventory and open item 8:** wording reconciled with D4 and the profile, and rows added for D4 0.45, with the counts recomputed.

Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_46.md` | `546b45af317587e1a0c30c5fecb8e352ae7e53345fa55b83f38f35dc89d6c6af` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_47.md` | `c8933ffdccc5a3bf3d06cd573156c16e38feb535106831197a815a7072198124` |

## Edits

### 1.47.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.46
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.47
````

### 1.47.2 kind

Was:

````text
Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_46_Change_History.md`.
````

Now:

````text
**Revision 1.47** repairs F-D444-03 and F-D444-04 of `UPMS_D4_0_44_Backup_Repairs_Astra_Review.md` and covers D4 0.45's dispositions and archive closure. Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_47_Change_History.md`.
````

### 1.47.3 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_44.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_50.md` ("profile §n");
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_45.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_51.md` ("profile §n");
````

### 1.47.4 §4.13 heading

Was:

````text
### 4.13 Cases for optional backup (D4 0.44; core 6.29 T174 to T179, B1)
````

Now:

````text
### 4.13 Cases for optional backup (D4 0.45; core 6.29 T174 to T179, B1)
````

### 1.47.5 BK-2

Was:

````text
| BK-2 COPY-POL | T175; D4 §14.5 publication protocol and copy policy | Single policy on a local target and on F-REMOTE. Crash at each of `archive.after_partial`, after verification, `archive.after_move`, `archive.after_record` and `archive.before_old_delete`; corrupt an uploaded copy so verification fails; use F-REMOTE's target that cannot move. Dated policy with `keep_latest` 3: run five archives, then fail the fifth's verification. Stall an upload for 10 min while capturing at 1 event/s. Fill the allocation to the disk reserve and run an archive. Finally, place on one target an older valid archive O and a newer archive N whose signature and identities are valid but whose manifest has a wrong part digest, and run discovery | After every crash, at least one complete archive is recorded `current` and restorable, and discovery offers the newest valid one with its cut. No name is ever written over or renamed onto. The old copy is deleted only after the new one's `current` record is durable. A copy that fails verification is never `current`. Dated: exactly the latest three remain, and a failed fifth leaves the previous three. During the stalled upload, captures are acknowledged within their latency target. At the reserve: `archive_failed{disk_reserve}`, with no record changed. Discovery rejects N on its digest and offers O | Replacing the old archive's name before the new one is recorded |
````

Now:

````text
| BK-2 COPY-POL | T175; D4 §14.5 publication protocol and copy policy | First publication on an empty target, crashing at `archive.after_partial` and at `archive.after_move`. Then, on targets seeded with one prior recorded archive: single policy on a local target and on F-REMOTE. Crash at each of `archive.after_partial`, after verification, `archive.after_move`, `archive.after_record` and `archive.before_old_delete`; corrupt an uploaded copy so verification fails; use F-REMOTE's target that cannot move. Dated policy with `keep_latest` 3: run five archives, then fail the fifth's verification. Stall an upload for 10 min while capturing at 1 event/s. Fill the allocation to the disk reserve and run an archive. Finally, place on one target an older valid archive O and a newer archive N whose signature and identities are valid but whose manifest has a wrong part digest, and run discovery | First publication: after either crash, no archive is `current`, the status shows no verified archive, and a retry publishes one. On the seeded targets: after every crash, at least one complete archive is recorded `current` and restorable, and discovery offers the newest valid one with its cut. No name is ever written over or renamed onto. The old copy is deleted only after the new one's `current` record is durable. A copy that fails verification is never `current`. Dated: exactly the latest three remain, and a failed fifth leaves the previous three. During the stalled upload, captures are acknowledged within their latency target. At the reserve: `archive_failed{disk_reserve}`, with no record changed. Discovery rejects N on its digest and offers O | Replacing the old archive's name before the new one is recorded |
````

### 1.47.6 BK-3

Was:

````text
| BK-3 UNPROVEN | T176, D1, B1; D4 §14.4 step 2, §14.6, §8.3 | Archive A without serving tables. After A: delete a record; revoke a session grant; add a restriction tag; remove from a scope's eligibility a nonlocal processor (F-REMOTE's test endpoint), the local embedding processor and the language identifier. Lose the machine and the local log, and restore A. Branches: (i) the local log survives in place; (ii) mode `replica`: the replica becomes unreachable, the owner disables replication, more restrictions commit, the primary and every newer local state are destroyed, and the restore sees only the stale replica, once with the disable marker on the target and once with the target unreachable and the owner declining to attest; (iii) mode `replica` with replication continuous, no marker and the owner's attestation. Further negatives: (iv) the local-log path holds an authentic log copied from a volume backup, whose head is behind the archive's log head; (v) a surviving local log whose head is behind the replica's head; (vi) a disable marker on the target, paired with the owner's affirmative attestation; (vii) as (iii), but the owner answers "unknown" | Without acknowledgment the instance stays closed with `restore_unproven{restore_id, interval}`, and the acknowledgment prompt shows core §12.7's warning first. After acknowledgment: the restore record has `proof: unproven_acknowledged` and the interval, coverage lines and history reads name it, and every earlier session is ended. No removed processor is invoked: the gate logs no admission, the local model process loads nothing, and no embedding or language-identification job is queued. A is reported unavailable and E0 serves. A capture is tagged `und` with processing deferred, and is re-analyzed only after `restore review` approves the identifier's exact binding. (i) is proven: the deletion, the revocation, the tag and the narrowings survive. (ii) is unproven in both variants, and the replica's head is never taken as proof. (iii) is proven. (iv), (v), (vi) and (vii) are unproven: a copied or lagging local log, a marker that contradicts the attestation, and an "unknown" answer each take the unproven branch. Every continuity attestation is logged with the restore, the candidate head and the markers observed | Treating the replica's head as proof because its log shows no disable |
````

Now:

````text
| BK-3 UNPROVEN | T176, D1, B1; D4 §14.4 step 2, §14.6, §8.3 | Archive A without serving tables. After A: delete a record; revoke a session grant; add a restriction tag; remove from a scope's eligibility a nonlocal processor (F-REMOTE's test endpoint), the local embedding processor and the language identifier. Lose the machine and the local log, and restore A. Branches: (i) the local log survives in place; (ii) mode `replica`: the replica becomes unreachable, the owner disables replication, more restrictions commit, the primary and every newer local state are destroyed, and the restore sees only the stale replica, once with the disable marker on the target and once with the target unreachable and the owner declining to attest; (iii) mode `replica` with replication continuous, no marker and the owner's attestation. Further negatives: (iv) the local-log path holds an authentic log copied from a volume backup, whose head is behind the archive's log head; (v) a surviving local log whose head is behind the replica's head; (vi) a disable marker on the target, paired with the owner's affirmative attestation; (vii) as (iii), but the owner answers "unknown"; (viii) the local-log path holds an authentic log copied from a volume backup whose head equals or exceeds every other discovered head, with no replica and no other witness | Without acknowledgment the instance stays closed with `restore_unproven{restore_id, interval}`, and the acknowledgment prompt shows core §12.7's warning first. After acknowledgment: the restore record has `proof: unproven_acknowledged` and the interval, coverage lines and history reads name it, and every earlier session is ended. No removed processor is invoked: the gate logs no admission, the local model process loads nothing, and no embedding or language-identification job is queued. A is reported unavailable and E0 serves. A capture is tagged `und` with processing deferred, and is re-analyzed only after `restore review` approves the identifier's exact binding. (i) is proven: the deletion, the revocation, the tag and the narrowings survive. (ii) is unproven in both variants, and the replica's head is never taken as proof. (iii) is proven. (iv), (v), (vi), (vii) and (viii) are unproven; (viii) is rejected on provenance alone, since its head passes the numerical check: a copied or lagging local log, a marker that contradicts the attestation, and an "unknown" answer each take the unproven branch. Every continuity attestation is logged with the restore, the candidate head and the markers observed | Treating the replica's head as proof because its log shows no disable |
````

### 1.47.7 BK-5

Was:

````text
| BK-5 DEL-COPY | T177, D2, B1; D4 §12.6, §14.5 reconciliation; F629-01 | Single and dated targets on F-REMOTE, with provider-held versions (retention 1 day, and `unknown`) and a **hidden version** that ordinary listings omit. Delete X, let the deletion trigger run, advance the clock past 1 day, and make one target unreachable. The owner copies an archive by hand outside the targets. Mode `replica`: (r1) disable, delete X, reconnect and resynchronize; (r2) disable, delete X, and lose the secondary for good. **Lost inventory**, each branch after restoring A, which holds X, and deleting X: (a) target B was added after A; (b) existing target T received later dated archives and a hidden version, and no target was added; (c) no target was used after A; (d) as (a), with B's rescan interrupted at `reconcile.mid_scan`; (e) target T with a provider-stated bound of 1 day received, after A, an archive holding X that was then removed and kept as a hidden version; restore A one hour after that removal, and reconcile naming T | Every copy is listed with its state. The single copy leaves `replaced`. The 1-day provider-held copy leaves as "expired by the provider's stated policy, not verified" only after its retention; the `unknown` one stays until `attest-copy`. The unreachable copy leaves only on attestation. With nothing listed, the deletion is `managed_complete` with the standing line, and it becomes `complete` only after `attest-no-outside-copies`. (r1) the secondary's copies leave by verified purge on resynchronization; (r2) they stay listed until attestation. (a) stays blocked until `reconcile --targets B` and B's recorded rescan. (b) stays blocked until T is named and rescanned; the rescan lists the dated copies; closing adds a provider-held residual for the hidden version, which stays listed; "no target was added" cannot close it. (c) closes with `--none`. (d) stays open after the interrupted scan and closes only after a retried scan succeeds. (e) closing adds a residual for T even though its retention is known; the residual blocks `managed_complete` until the reconciliation time plus 1 day, and then leaves as "expired by the provider's stated policy, not verified". Every entry is payload-free (S-6) | Closing reconciliation on a successful ordinary listing |
````

Now:

````text
| BK-5 DEL-COPY | T177, D2, B1; D4 §12.6, §14.5 reconciliation; F629-01 | Single and dated targets on F-REMOTE, with provider-held versions (retention 1 day, and `unknown`) and a **hidden version** that ordinary listings omit. Delete X, let the deletion trigger run, advance the clock past 1 day, and make one target unreachable. The owner copies an archive by hand outside the targets. Mode `replica`: (r1) disable, delete X, reconnect and resynchronize; (r2) disable, delete X, and lose the secondary for good. **Lost inventory**, each branch after restoring A, which holds X, and deleting X: (a) target B was added after A; (b) existing target T received later dated archives and a hidden version, and no target was added; (c) no target was used after A; (d) as (a), with B's rescan interrupted at `reconcile.mid_scan`; (e) target T with a provider-stated bound of 1 day received, after A, an archive holding X that was then removed and kept as a hidden version; restore A one hour after that removal, and reconcile naming T; (f) archive B is published with closure `undecided`; then the canonical inventory is lost, an older snapshot is restored with the surviving log, and B's target is unreachable; repeat with B's `archive_copy` entries written by a build that predates closure recording | Every copy is listed with its state. The single copy leaves `replaced`. The 1-day provider-held copy leaves as "expired by the provider's stated policy, not verified" only after its retention; the `unknown` one stays until `attest-copy`. The unreachable copy leaves only on attestation. With nothing listed, the deletion is `managed_complete` with the standing line, and it becomes `complete` only after `attest-no-outside-copies`. (r1) the secondary's copies leave by verified purge on resynchronization; (r2) they stay listed until attestation. (a) stays blocked until `reconcile --targets B` and B's recorded rescan. (b) stays blocked until T is named and rescanned; the rescan lists the dated copies; closing adds a provider-held residual for the hidden version, which stays listed; "no target was added" cannot close it. (c) closes with `--none`. (d) stays open after the interrupted scan and closes only after a retried scan succeeds. (e) closing adds a residual for T even though its retention is known; the residual blocks `managed_complete` until the reconciliation time plus 1 day, and then leaves as "expired by the provider's stated policy, not verified". (f) The replayed inventory shows B's closure `undecided` with its positions, taken from `archive_copy`, in status, protection and deletion-copy listings. Where the entry lacks closure, it shows `unknown`. In both cases B stays a listed copy for any deletion of content it holds. Every entry is payload-free (S-6) | Closing reconciliation on a successful ordinary listing |
````

### 1.47.8 BK-10

Was:

````text
| BK-10 VOID-REPLAY | SC-D442-01, SC-D443-01; D4 §14.4 step 3, §14.5 step 4 | (a) The 0.42 review's trajectory: snapshot `c` holds X. A plan-selected deletion's confirmation O is appended at position 100. A capture adds matching Y, and the canonical recheck voids O. Its `void` decision is delayed until the writer has read head 100 and is waiting, and then lands at 101. Lose the machine, and restore. (b) Under continuous log-writing load, every extension of the prefix adds a new undecided operation, until 10 min pass. (c) Pending control: crash after an entry's local append and before its canonical commit, then restore an older archive with that surviving local log. On copies of the contained state: `restore resolve --set-aside`; `--reissue` of a non-bulk operation; `--reissue` of a bulk deletion whose old `execute_at` has passed; crash at `commit.mid_canonical_transaction` during the reissued request, and separately after it commits; resolve the same entry twice; retry the old request's `request_id`; then build an archive and restore it | (a) The archive's log runs through position 101, its prefix is decision-closed, and replay skips O, so X survives. (b) The archive is published with `undecided[]` listing the undecided entries in its prefix and is marked `verified, with undecided entries`; restoring it contains those entries' scopes. (c) The entry is never decided `commit` or `void` against the older state, and its scope is `restore_unresolved`. Both choices log a `disposition` with the outcome `unresolved_historical`. `--reissue` creates a new request with new identities, runs the full validation, and asks for a fresh preview and confirmation. The reissued bulk deletion gets a new `execute_at` one hour after the new confirmation. After the crash, the disposition stands and the new request is retried by its own identity; after the commit, it is not repeated. A second resolution returns the first disposition. The old `request_id` returns the disposition receipt, never success. The scope's containment clears only when all its unresolved entries are dispositioned. The later restore replays the dispositions | Recording the owner's choice as the old request's success |
````

Now:

````text
| BK-10 VOID-REPLAY | SC-D442-01, SC-D443-01; D4 §14.4 step 3, §14.5 step 4 | (a) The 0.42 review's trajectory: snapshot `c` holds X. A plan-selected deletion's confirmation O is appended at position 100. A capture adds matching Y, and the canonical recheck voids O. Its `void` decision is delayed until the writer has read head 100 and is waiting, and then lands at 101. Lose the machine, and restore. (b) Under continuous log-writing load, every extension of the prefix adds a new undecided operation, until 10 min pass. (d) A single operation O at the head `H` receives no decision for 10 min. (c) Pending control: crash after an entry's local append and before its canonical commit, then restore an older archive with that surviving local log. On copies of the contained state: `restore resolve --set-aside`; `--reissue` of a non-bulk operation; `--reissue` of a bulk deletion whose old `execute_at` has passed; crash at `commit.mid_canonical_transaction` during the reissued request, and separately after it commits; resolve the same entry twice; retry the old request's `request_id`; then build an archive and restore it. (e) After each choice, restart the instance normally and retry the old request. (f) Restore a snapshot taken before the disposition with the log holding the `disposition` decision, and a snapshot taken after it; then, with no log-writing activity, build another archive | (a) The archive's log runs through position 101, its prefix is decision-closed, and replay skips O, so X survives. (b) The archive is published with `undecided[]` listing the undecided entries in its prefix and has closure `undecided` with those positions, in the inventory, the `archive_copy` entry and the status; restoring it contains those entries' scopes. (c) The entry is never decided `commit` or `void` against the older state, and its scope is `restore_unresolved`. Both choices log a `disposition` with the outcome `unresolved_historical`. `--reissue` creates a new request with new identities, runs the full validation, and asks for a fresh preview and confirmation. The reissued bulk deletion gets a new `execute_at` one hour after the new confirmation. After the crash, the disposition stands and the new request is retried by its own identity; after the commit, it is not repeated. A second resolution returns the first disposition. The old `request_id` returns the disposition receipt, never success. The scope's containment clears only when all its unresolved entries are dispositioned. The later restore replays the dispositions. (d) The archive's log runs through `H`, `undecided[]` is `{O}`, and its closure is `undecided`. (e) Start-up appends no `commit` or `void` for O and runs nothing for it, and the retry returns the disposition receipt. (f) Both restores give O the outcome `dispositioned` with the receipt; the quiet archive's prefix closes, counting the disposition as O's decision, and its closure is `closed` | Recording the owner's choice as the old request's success |
````

### 1.47.9 open item 8

Was:

````text
8. Real providers' hash support, atomic replace and retention after hard deletion are measured by profile probe P-14, not by these cases; the retention statements they produce are profile bindings (D4 §24 R-23).
````

Now:

````text
8. Real providers' hash support, move behavior and what stays visible after a hard deletion are observed by profile probe P-14, not by these cases. An observation is not a retention bound; a target's retention statement is a profile binding only when the provider's own account-applicable statement supports it, and otherwise it stays `unknown` (D4 §24 R-23; profile §3.5).
````

### 1.47.10 appendix B intro

Was:

````text
The normative clauses of the **D4 specification 0.44**,
````

Now:

````text
The normative clauses of the **D4 specification 0.45**,
````

### 1.47.11 C-14.2-15

Was:

````text
| C-14.2-14 | The off-site step and two-copy resolution apply only while the online replica is enabled; otherwise local durability decides | BK-9, BK-6 | covered | added for D4 0.42 |
````

Now:

````text
| C-14.2-14 | The off-site step and two-copy resolution apply only while the online replica is enabled; otherwise local durability decides | BK-9, BK-6 | covered | added for D4 0.42 |
| C-14.2-15 | A `disposition` decision resolves its entry with no historical outcome; start-up appends a `disposition` for a `dispositioned` row and runs nothing for a disposed entry | BK-10 (e) | covered | added for D4 0.45 (SC-D444-01) |
````

### 1.47.12 C-14.4-29

Was:

````text
| C-14.4-29 | A local log proves latestness only as the live writer's log in place, with a head at least every other head found | BK-3 (i), BK-10 (c) | covered | added for D4 0.43 |
````

Now:

````text
| C-14.4-29 | A local log proves latestness only as the live writer's log in place, with a head at least every other head found | BK-3 (i), (iv), (v), (viii), BK-10 (c) | covered | added for D4 0.43 |
````

### 1.47.13 C-14.4-31

Was:

````text
| C-14.4-30 | The continuity prompt discloses its dependency, offers "unknown", and logs the attestation with restore, head and markers | BK-3 (vi), (vii) | covered | added for D4 0.44 |
````

Now:

````text
| C-14.4-30 | The continuity prompt discloses its dependency, offers "unknown", and logs the attestation with restore, head and markers | BK-3 (vi), (vii) | covered | added for D4 0.44 |
| C-14.4-31 | Restore recognizes a `disposition` decision in the log and a `dispositioned` row in the snapshot, applies nothing, and recreates the row with the receipt | BK-10 (f) | covered | added for D4 0.45 (SC-D444-01) |
````

### 1.47.14 C-14.5-11

Was:

````text
| C-14.5-11 | Remote target: temporary upload, hash or download verification, server-side move; temporary copy kept where replace is not atomic | BK-2 | covered | added for D4 0.42 |
````

Now:

````text
| C-14.5-11 | Remote target: upload as `.partial`, hash or download verification, server-side move to a new name; on a target that cannot move, direct upload with a failed copy deleted | BK-2 | covered | added for D4 0.42; revised for D4 0.43 |
````

### 1.47.15 C-14.5-13

Was:

````text
| C-14.5-13 | Names carry only instance identity and time | BK-7 | covered | added for D4 0.42 |
````

Now:

````text
| C-14.5-13 | Names carry only the instance identity, the time and an archive-identity prefix | BK-7 | covered | added for D4 0.42; revised for D4 0.43 |
````

### 1.47.16 C-14.5-20

Was:

````text
| C-14.5-20 | The writer copies a decision-closed prefix, or lists the prefix's undecided entries in `undecided[]` after 10 min; restore contains their scopes | BK-10 (a), (b) | covered | added for D4 0.43; revised for D4 0.44 (SC-D443-01) |
````

Now:

````text
| C-14.5-20 | The writer sets `P = H` before waiting, extends `P` to received decisions (dispositions included) within one 10-min deadline over every wait, and at expiry freezes `P` and lists `undecided[]`; restore contains their scopes | BK-10 (a), (b), (d), (f) | covered | added for D4 0.43; revised for D4 0.44 and 0.45 (F-D444-01) |
````

### 1.47.17 C-14.5-27

Was:

````text
| C-14.5-26 | Discovery applies the complete validation (signature, identities, part digests, required parts); the crash guarantee holds once a first archive is recorded | BK-2 | covered | added for D4 0.44 (F-D443-05) |
````

Now:

````text
| C-14.5-26 | Discovery applies the complete validation (signature, identities, part digests, required parts); the crash guarantee holds once a first archive is recorded | BK-2 | covered | added for D4 0.44 (F-D443-05) |
| C-14.5-27 | An archive's closure (`closed`, `undecided`, `unknown`) is durable in the inventory and in `archive_copy`, shown in every projection, and does not remove the archive from deletion accounting | BK-5 (f), BK-10 (b), (d) | covered | added for D4 0.45 (F-D444-02) |
````

### 1.47.18 appendix A: 1.47

Was:

````text
- **Read directly for revision 1.46:**
````

Now:

````text
- **Read directly for revision 1.47:** the Astra review of the D4 0.44 package; D4 0.45 §§5.2, 14.1, 14.2, 14.4, 14.5.
- **Read directly for revision 1.46:**
````

### 1.47.19 appendix B counts

Was:

````text
Counts, computed from the rows below: covered 673, later-slice 3, not-testable 22, owner-blocked 3, structural 30, total 731.
````

Now:

````text
Counts, computed from the rows below: covered 676, later-slice 3, not-testable 22, owner-blocked 3, structural 30, total 734.
````
