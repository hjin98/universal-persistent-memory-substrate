# UPMS Evidence Specification, Change Map (Candidate 1.47 → 1.48)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.48 adds the stimuli for D4 0.46 (`UPMS_D4_0_45_Backup_Repairs_Astra_Review.md`):
- **BK-10 (g):** the resolution request R with two unresolved entries; a snapshot preceding R; retries of R with the same and with other arguments; interruption between R's canonical commit and its decisions;
- **BK-5 (f):** a failed removal of an archive whose closure is `unknown`, and a second restoration;
- **inventory:** new and revised rows, with the counts recomputed.

Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_47.md` | `c8933ffdccc5a3bf3d06cd573156c16e38feb535106831197a815a7072198124` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_48.md` | `0da94ea9083e3940afcc6c1cad800a88fc57b116bf9f4268cd182f69e70dabb6` |

## Edits

### 1.48.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.47
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.48
````

### 1.48.2 kind

Was:

````text
Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_47_Change_History.md`.
````

Now:

````text
**Revision 1.48** adds the stimuli for D4 0.46's resolution request and `unknown` closure in `archive_copy` (BK-10 (g), BK-5 (f)). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_48_Change_History.md`.
````

### 1.48.3 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_45.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_51.md` ("profile §n");
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_46.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_52.md` ("profile §n");
````

### 1.48.4 §4.13 heading

Was:

````text
### 4.13 Cases for optional backup (D4 0.45; core 6.29 T174 to T179, B1)
````

Now:

````text
### 4.13 Cases for optional backup (D4 0.46; core 6.29 T174 to T179, B1)
````

### 1.48.5 BK-5

Was:

````text
| BK-5 DEL-COPY | T177, D2, B1; D4 §12.6, §14.5 reconciliation; F629-01 | Single and dated targets on F-REMOTE, with provider-held versions (retention 1 day, and `unknown`) and a **hidden version** that ordinary listings omit. Delete X, let the deletion trigger run, advance the clock past 1 day, and make one target unreachable. The owner copies an archive by hand outside the targets. Mode `replica`: (r1) disable, delete X, reconnect and resynchronize; (r2) disable, delete X, and lose the secondary for good. **Lost inventory**, each branch after restoring A, which holds X, and deleting X: (a) target B was added after A; (b) existing target T received later dated archives and a hidden version, and no target was added; (c) no target was used after A; (d) as (a), with B's rescan interrupted at `reconcile.mid_scan`; (e) target T with a provider-stated bound of 1 day received, after A, an archive holding X that was then removed and kept as a hidden version; restore A one hour after that removal, and reconcile naming T; (f) archive B is published with closure `undecided`; then the canonical inventory is lost, an older snapshot is restored with the surviving log, and B's target is unreachable; repeat with B's `archive_copy` entries written by a build that predates closure recording | Every copy is listed with its state. The single copy leaves `replaced`. The 1-day provider-held copy leaves as "expired by the provider's stated policy, not verified" only after its retention; the `unknown` one stays until `attest-copy`. The unreachable copy leaves only on attestation. With nothing listed, the deletion is `managed_complete` with the standing line, and it becomes `complete` only after `attest-no-outside-copies`. (r1) the secondary's copies leave by verified purge on resynchronization; (r2) they stay listed until attestation. (a) stays blocked until `reconcile --targets B` and B's recorded rescan. (b) stays blocked until T is named and rescanned; the rescan lists the dated copies; closing adds a provider-held residual for the hidden version, which stays listed; "no target was added" cannot close it. (c) closes with `--none`. (d) stays open after the interrupted scan and closes only after a retried scan succeeds. (e) closing adds a residual for T even though its retention is known; the residual blocks `managed_complete` until the reconciliation time plus 1 day, and then leaves as "expired by the provider's stated policy, not verified". (f) The replayed inventory shows B's closure `undecided` with its positions, taken from `archive_copy`, in status, protection and deletion-copy listings. Where the entry lacks closure, it shows `unknown`. In both cases B stays a listed copy for any deletion of content it holds. Every entry is payload-free (S-6) | Closing reconciliation on a successful ordinary listing |
````

Now:

````text
| BK-5 DEL-COPY | T177, D2, B1; D4 §12.6, §14.5 reconciliation; F629-01 | Single and dated targets on F-REMOTE, with provider-held versions (retention 1 day, and `unknown`) and a **hidden version** that ordinary listings omit. Delete X, let the deletion trigger run, advance the clock past 1 day, and make one target unreachable. The owner copies an archive by hand outside the targets. Mode `replica`: (r1) disable, delete X, reconnect and resynchronize; (r2) disable, delete X, and lose the secondary for good. **Lost inventory**, each branch after restoring A, which holds X, and deleting X: (a) target B was added after A; (b) existing target T received later dated archives and a hidden version, and no target was added; (c) no target was used after A; (d) as (a), with B's rescan interrupted at `reconcile.mid_scan`; (e) target T with a provider-stated bound of 1 day received, after A, an archive holding X that was then removed and kept as a hidden version; restore A one hour after that removal, and reconcile naming T; (f) archive B is published with closure `undecided`; then the canonical inventory is lost, an older snapshot is restored with the surviving log, and B's target is unreachable; repeat with B's `archive_copy` entries written by a build that predates closure recording; in that branch, attempt a managed removal of B while its target is unreachable, then restore again from the resulting log | Every copy is listed with its state. The single copy leaves `replaced`. The 1-day provider-held copy leaves as "expired by the provider's stated policy, not verified" only after its retention; the `unknown` one stays until `attest-copy`. The unreachable copy leaves only on attestation. With nothing listed, the deletion is `managed_complete` with the standing line, and it becomes `complete` only after `attest-no-outside-copies`. (r1) the secondary's copies leave by verified purge on resynchronization; (r2) they stay listed until attestation. (a) stays blocked until `reconcile --targets B` and B's recorded rescan. (b) stays blocked until T is named and rescanned; the rescan lists the dated copies; closing adds a provider-held residual for the hidden version, which stays listed; "no target was added" cannot close it. (c) closes with `--none`. (d) stays open after the interrupted scan and closes only after a retried scan succeeds. (e) closing adds a residual for T even though its retention is known; the residual blocks `managed_complete` until the reconciliation time plus 1 day, and then leaves as "expired by the provider's stated policy, not verified". (f) The replayed inventory shows B's closure `undecided` with its positions, taken from `archive_copy`, in status, protection and deletion-copy listings. Where the entry lacks closure, it shows `unknown`. In both cases B stays a listed copy for any deletion of content it holds. The failed removal writes an `archive_copy` entry with closure `unknown`, and after the second restoration B's closure is still `unknown` and B is still listed. Every entry is payload-free (S-6) | Closing reconciliation on a successful ordinary listing |
````

### 1.48.6 BK-10

Was:

````text
| BK-10 VOID-REPLAY | SC-D442-01, SC-D443-01; D4 §14.4 step 3, §14.5 step 4 | (a) The 0.42 review's trajectory: snapshot `c` holds X. A plan-selected deletion's confirmation O is appended at position 100. A capture adds matching Y, and the canonical recheck voids O. Its `void` decision is delayed until the writer has read head 100 and is waiting, and then lands at 101. Lose the machine, and restore. (b) Under continuous log-writing load, every extension of the prefix adds a new undecided operation, until 10 min pass. (d) A single operation O at the head `H` receives no decision for 10 min. (c) Pending control: crash after an entry's local append and before its canonical commit, then restore an older archive with that surviving local log. On copies of the contained state: `restore resolve --set-aside`; `--reissue` of a non-bulk operation; `--reissue` of a bulk deletion whose old `execute_at` has passed; crash at `commit.mid_canonical_transaction` during the reissued request, and separately after it commits; resolve the same entry twice; retry the old request's `request_id`; then build an archive and restore it. (e) After each choice, restart the instance normally and retry the old request. (f) Restore a snapshot taken before the disposition with the log holding the `disposition` decision, and a snapshot taken after it; then, with no log-writing activity, build another archive | (a) The archive's log runs through position 101, its prefix is decision-closed, and replay skips O, so X survives. (b) The archive is published with `undecided[]` listing the undecided entries in its prefix and has closure `undecided` with those positions, in the inventory, the `archive_copy` entry and the status; restoring it contains those entries' scopes. (c) The entry is never decided `commit` or `void` against the older state, and its scope is `restore_unresolved`. Both choices log a `disposition` with the outcome `unresolved_historical`. `--reissue` creates a new request with new identities, runs the full validation, and asks for a fresh preview and confirmation. The reissued bulk deletion gets a new `execute_at` one hour after the new confirmation. After the crash, the disposition stands and the new request is retried by its own identity; after the commit, it is not repeated. A second resolution returns the first disposition. The old `request_id` returns the disposition receipt, never success. The scope's containment clears only when all its unresolved entries are dispositioned. The later restore replays the dispositions. (d) The archive's log runs through `H`, `undecided[]` is `{O}`, and its closure is `undecided`. (e) Start-up appends no `commit` or `void` for O and runs nothing for it, and the retry returns the disposition receipt. (f) Both restores give O the outcome `dispositioned` with the receipt; the quiet archive's prefix closes, counting the disposition as O's decision, and its closure is `closed` | Recording the owner's choice as the old request's success |
````

Now:

````text
| BK-10 VOID-REPLAY | SC-D442-01, SC-D443-01; D4 §14.4 step 3, §14.5 step 4 | (a) The 0.42 review's trajectory: snapshot `c` holds X. A plan-selected deletion's confirmation O is appended at position 100. A capture adds matching Y, and the canonical recheck voids O. Its `void` decision is delayed until the writer has read head 100 and is waiting, and then lands at 101. Lose the machine, and restore. (b) Under continuous log-writing load, every extension of the prefix adds a new undecided operation, until 10 min pass. (d) A single operation O at the head `H` receives no decision for 10 min. (c) Pending control: crash after an entry's local append and before its canonical commit, then restore an older archive with that surviving local log. On copies of the contained state: `restore resolve --set-aside`; `--reissue` of a non-bulk operation; `--reissue` of a bulk deletion whose old `execute_at` has passed; crash at `commit.mid_canonical_transaction` during the reissued request, and separately after it commits; resolve the same entry twice; retry the old request's `request_id`; then build an archive and restore it. (e) After each choice, restart the instance normally and retry the old request. (f) Restore a snapshot taken before the disposition with the log holding the `disposition` decision, and a snapshot taken after it; then, with no log-writing activity, build another archive. (g) With two unresolved entries O1 and O2: submit resolution request R setting O1 aside; crash after R's canonical commit and before `commit(R)`, and separately after `commit(R)` and before `disposition(O1)`; restore a snapshot that precedes R with the log holding R's entries; retry R with the same arguments, then with O2 as its target, then with the choice `reissue` | (a) The archive's log runs through position 101, its prefix is decision-closed, and replay skips O, so X survives. (b) The archive is published with `undecided[]` listing the undecided entries in its prefix and has closure `undecided` with those positions, in the inventory, the `archive_copy` entry and the status; restoring it contains those entries' scopes. (c) The entry is never decided `commit` or `void` against the older state, and its scope is `restore_unresolved`. Both choices log a `disposition` with the outcome `unresolved_historical`. `--reissue` creates a new request with new identities, runs the full validation, and asks for a fresh preview and confirmation. The reissued bulk deletion gets a new `execute_at` one hour after the new confirmation. After the crash, the disposition stands and the new request is retried by its own identity; after the commit, it is not repeated. A second resolution returns the first disposition. The old `request_id` returns the disposition receipt, never success. The scope's containment clears only when all its unresolved entries are dispositioned. The later restore replays the dispositions. (d) The archive's log runs through `H`, `undecided[]` is `{O}`, and its closure is `undecided`. (e) Start-up appends no `commit` or `void` for O and runs nothing for it, and the retry returns the disposition receipt. (f) Both restores give O the outcome `dispositioned` with the receipt; the quiet archive's prefix closes, counting the disposition as O's decision, and its closure is `closed`. (g) After either crash, start-up completes R: `commit(R)` and `disposition(O1)` are both present, and R is acknowledged only then. After the restore, R's own idempotency row and result record are recreated separately from O1's `dispositioned` row. The same-argument retry returns R's original result; the retry with O2 and the one with `reissue` are each `idempotency_conflict`, and O2 stays unresolved | Recording the owner's choice as the old request's success |
````

### 1.48.7 appendix B intro

Was:

````text
The normative clauses of the **D4 specification 0.45**,
````

Now:

````text
The normative clauses of the **D4 specification 0.46**,
````

### 1.48.8 C-14.4-32

Was:

````text
| C-14.4-31 | Restore recognizes a `disposition` decision in the log and a `dispositioned` row in the snapshot, applies nothing, and recreates the row with the receipt | BK-10 (f) | covered | added for D4 0.45 (SC-D444-01) |
````

Now:

````text
| C-14.4-31 | Restore recognizes a `disposition` decision in the log and a `dispositioned` row in the snapshot, applies nothing, and recreates the row with the receipt | BK-10 (f) | covered | added for D4 0.45 (SC-D444-01) |
| C-14.4-32 | The resolution request is a `restore_resolution` operation with its own binding, result and acknowledgement after both its `commit` and the `disposition`; start-up completes a missing `disposition`; replay recreates its row separately; other arguments are `idempotency_conflict` | BK-10 (g) | covered | added for D4 0.46 (SC-D445-01) |
````

### 1.48.9 C-14.5-27

Was:

````text
| C-14.5-27 | An archive's closure (`closed`, `undecided`, `unknown`) is durable in the inventory and in `archive_copy`, shown in every projection, and does not remove the archive from deletion accounting | BK-5 (f), BK-10 (b), (d) | covered | added for D4 0.45 (F-D444-02) |
````

Now:

````text
| C-14.5-27 | An archive's closure (`closed`, `undecided`, `unknown`) is durable in the inventory and in `archive_copy` (which admits `unknown`), kept across lifecycle transitions, shown in every projection, and does not remove the archive from deletion accounting | BK-5 (f), BK-10 (b), (d) | covered | added for D4 0.45; revised for D4 0.46 (F-D445-01) |
````

### 1.48.10 appendix A: 1.48

Was:

````text
- **Read directly for revision 1.47:**
````

Now:

````text
- **Read directly for revision 1.48:** the Astra review of the D4 0.45 package; D4 0.46 §§14.1, 14.2, 14.4.
- **Read directly for revision 1.47:**
````

### 1.48.11 appendix B counts

Was:

````text
Counts, computed from the rows below: covered 676, later-slice 3, not-testable 22, owner-blocked 3, structural 30, total 734.
````

Now:

````text
Counts, computed from the rows below: covered 677, later-slice 3, not-testable 22, owner-blocked 3, structural 30, total 735.
````
