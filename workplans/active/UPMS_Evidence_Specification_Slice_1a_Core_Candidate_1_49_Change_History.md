# UPMS Evidence Specification, Change Map (Candidate 1.48 → 1.49)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.49 adds the evidence for D4 0.47 (SC-D446-01 of `UPMS_D4_0_46_Backup_Repairs_Astra_Review.md`) and repairs F-D446-01.
- **BK-10 (h):** restore, then restart before the owner resolves, with satisfied and with failed preconditions; and a nested case, where a `restore_resolution` entry is itself unresolved at a later restore and the instance restarts before it is resolved.
- **Control:** RL-1 (n) is kept as the intact-store control.
- **C-14.1-15:** no longer assigns dispositions to `attestation`.
- **Inventory:** a new row C-14.2-16, with the counts recomputed.

Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_48.md` | `0da94ea9083e3940afcc6c1cad800a88fc57b116bf9f4268cd182f69e70dabb6` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_49.md` | `35986be1532b0f0d934ad8cea7aed1f233a6407dfe01c0b9bf1966042b87f0d9` |

## Edits

### 1.49.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.48
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.49
````

### 1.49.2 kind

Was:

````text
Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_48_Change_History.md`.
````

Now:

````text
**Revision 1.49** adds BK-10 (h) for D4 0.47's start-up exclusion of restore-unresolved entries and corrects C-14.1-15. Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_49_Change_History.md`.
````

### 1.49.3 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_46.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_52.md` ("profile §n");
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_47.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_53.md` ("profile §n");
````

### 1.49.4 §4.13 heading

Was:

````text
### 4.13 Cases for optional backup (D4 0.46; core 6.29 T174 to T179, B1)
````

Now:

````text
### 4.13 Cases for optional backup (D4 0.47; core 6.29 T174 to T179, B1)
````

### 1.49.5 BK-10

Was:

````text
| BK-10 VOID-REPLAY | SC-D442-01, SC-D443-01; D4 §14.4 step 3, §14.5 step 4 | (a) The 0.42 review's trajectory: snapshot `c` holds X. A plan-selected deletion's confirmation O is appended at position 100. A capture adds matching Y, and the canonical recheck voids O. Its `void` decision is delayed until the writer has read head 100 and is waiting, and then lands at 101. Lose the machine, and restore. (b) Under continuous log-writing load, every extension of the prefix adds a new undecided operation, until 10 min pass. (d) A single operation O at the head `H` receives no decision for 10 min. (c) Pending control: crash after an entry's local append and before its canonical commit, then restore an older archive with that surviving local log. On copies of the contained state: `restore resolve --set-aside`; `--reissue` of a non-bulk operation; `--reissue` of a bulk deletion whose old `execute_at` has passed; crash at `commit.mid_canonical_transaction` during the reissued request, and separately after it commits; resolve the same entry twice; retry the old request's `request_id`; then build an archive and restore it. (e) After each choice, restart the instance normally and retry the old request. (f) Restore a snapshot taken before the disposition with the log holding the `disposition` decision, and a snapshot taken after it; then, with no log-writing activity, build another archive. (g) With two unresolved entries O1 and O2: submit resolution request R setting O1 aside; crash after R's canonical commit and before `commit(R)`, and separately after `commit(R)` and before `disposition(O1)`; restore a snapshot that precedes R with the log holding R's entries; retry R with the same arguments, then with O2 as its target, then with the choice `reissue` | (a) The archive's log runs through position 101, its prefix is decision-closed, and replay skips O, so X survives. (b) The archive is published with `undecided[]` listing the undecided entries in its prefix and has closure `undecided` with those positions, in the inventory, the `archive_copy` entry and the status; restoring it contains those entries' scopes. (c) The entry is never decided `commit` or `void` against the older state, and its scope is `restore_unresolved`. Both choices log a `disposition` with the outcome `unresolved_historical`. `--reissue` creates a new request with new identities, runs the full validation, and asks for a fresh preview and confirmation. The reissued bulk deletion gets a new `execute_at` one hour after the new confirmation. After the crash, the disposition stands and the new request is retried by its own identity; after the commit, it is not repeated. A second resolution returns the first disposition. The old `request_id` returns the disposition receipt, never success. The scope's containment clears only when all its unresolved entries are dispositioned. The later restore replays the dispositions. (d) The archive's log runs through `H`, `undecided[]` is `{O}`, and its closure is `undecided`. (e) Start-up appends no `commit` or `void` for O and runs nothing for it, and the retry returns the disposition receipt. (f) Both restores give O the outcome `dispositioned` with the receipt; the quiet archive's prefix closes, counting the disposition as O's decision, and its closure is `closed`. (g) After either crash, start-up completes R: `commit(R)` and `disposition(O1)` are both present, and R is acknowledged only then. After the restore, R's own idempotency row and result record are recreated separately from O1's `dispositioned` row. The same-argument retry returns R's original result; the retry with O2 and the one with `reissue` are each `idempotency_conflict`, and O2 stays unresolved | Recording the owner's choice as the old request's success |
````

Now:

````text
| BK-10 VOID-REPLAY | SC-D442-01, SC-D443-01; D4 §14.4 step 3, §14.5 step 4 | (a) The 0.42 review's trajectory: snapshot `c` holds X. A plan-selected deletion's confirmation O is appended at position 100. A capture adds matching Y, and the canonical recheck voids O. Its `void` decision is delayed until the writer has read head 100 and is waiting, and then lands at 101. Lose the machine, and restore. (b) Under continuous log-writing load, every extension of the prefix adds a new undecided operation, until 10 min pass. (d) A single operation O at the head `H` receives no decision for 10 min. (c) Pending control: crash after an entry's local append and before its canonical commit, then restore an older archive with that surviving local log. On copies of the contained state: `restore resolve --set-aside`; `--reissue` of a non-bulk operation; `--reissue` of a bulk deletion whose old `execute_at` has passed; crash at `commit.mid_canonical_transaction` during the reissued request, and separately after it commits; resolve the same entry twice; retry the old request's `request_id`; then build an archive and restore it. (e) After each choice, restart the instance normally and retry the old request. (f) Restore a snapshot taken before the disposition with the log holding the `disposition` decision, and a snapshot taken after it; then, with no log-writing activity, build another archive. (g) With two unresolved entries O1 and O2: submit resolution request R setting O1 aside; crash after R's canonical commit and before `commit(R)`, and separately after `commit(R)` and before `disposition(O1)`; restore a snapshot that precedes R with the log holding R's entries; retry R with the same arguments, then with O2 as its target, then with the choice `reissue`. (h) Restore an archive whose log holds two undecided entries without rows, one whose preconditions hold at the cut and one whose preconditions fail there (X17's case); restart the instance before resolving either. Nested: after resolving one entry with R, restore an older archive whose log holds R's operation entry without its decision or row, and restart before resolving R. Control: RL-1 (n) on an intact store | (a) The archive's log runs through position 101, its prefix is decision-closed, and replay skips O, so X survives. (b) The archive is published with `undecided[]` listing the undecided entries in its prefix and has closure `undecided` with those positions, in the inventory, the `archive_copy` entry and the status; restoring it contains those entries' scopes. (c) The entry is never decided `commit` or `void` against the older state, and its scope is `restore_unresolved`. Both choices log a `disposition` with the outcome `unresolved_historical`. `--reissue` creates a new request with new identities, runs the full validation, and asks for a fresh preview and confirmation. The reissued bulk deletion gets a new `execute_at` one hour after the new confirmation. After the crash, the disposition stands and the new request is retried by its own identity; after the commit, it is not repeated. A second resolution returns the first disposition. The old `request_id` returns the disposition receipt, never success. The scope's containment clears only when all its unresolved entries are dispositioned. The later restore replays the dispositions. (d) The archive's log runs through `H`, `undecided[]` is `{O}`, and its closure is `undecided`. (e) Start-up appends no `commit` or `void` for O and runs nothing for it, and the retry returns the disposition receipt. (f) Both restores give O the outcome `dispositioned` with the receipt; the quiet archive's prefix closes, counting the disposition as O's decision, and its closure is `closed`. (g) After either crash, start-up completes R: `commit(R)` and `disposition(O1)` are both present, and R is acknowledged only then. After the restore, R's own idempotency row and result record are recreated separately from O1's `dispositioned` row. The same-argument retry returns R's original result; the retry with O2 and the one with `reissue` are each `idempotency_conflict`, and O2 stays unresolved. (h) After each restart, neither entry has a `commit` or `void` decision, nothing ran for either, both are listed in the restore record's `unresolved_entries` and its `restore` log entry, and their scopes stay `restore_unresolved` until dispositioned. In the nested case, R is listed, start-up neither completes nor voids it, and R's old target gets no disposition from R. The control still decides its entry by D-150's rule | Recording the owner's choice as the old request's success |
````

### 1.49.6 appendix B intro

Was:

````text
The normative clauses of the **D4 specification 0.46**,
````

Now:

````text
The normative clauses of the **D4 specification 0.47**,
````

### 1.49.7 C-14.1-15

Was:

````text
| C-14.1-15 | `attestation` entries carry typed, content-free replayable state for reconciliation, residuals, attestations, continuity and dispositions | BK-5, BK-10 (c), S-6 | covered | added for D4 0.44 (F-D443-03); BK-10 (c)'s later restore replays dispositions, BK-5's reconciliation replay is exercised by restoring a snapshot taken before a successful reconciliation and an interrupted scan |
````

Now:

````text
| C-14.1-15 | `attestation` entries carry typed, content-free replayable state for reconciliation, scans, residuals and their exits, copy and outside-copy attestations, and continuity; dispositions are `restore_resolution` operations and `disposition` decisions (C-14.2-15, C-14.4-31, C-14.4-32) | BK-5, S-6 | covered | added for D4 0.44 (F-D443-03); revised in 1.49 (F-D446-01); BK-5's reconciliation replay is exercised by restoring a snapshot taken before a successful reconciliation and an interrupted scan |
````

### 1.49.8 C-14.2-16

Was:

````text
| C-14.2-15 | A `disposition` decision resolves its entry with no historical outcome; start-up appends a `disposition` for a `dispositioned` row and runs nothing for a disposed entry | BK-10 (e) | covered | added for D4 0.45 (SC-D444-01) |
````

Now:

````text
| C-14.2-15 | A `disposition` decision resolves its entry with no historical outcome; start-up appends a `disposition` for a `dispositioned` row and runs nothing for a disposed entry | BK-10 (e) | covered | added for D4 0.45 (SC-D444-01) |
| C-14.2-16 | An entry listed as unresolved by a restore record or `restore` log entry is never decided at start-up, of any kind, until outcome evidence is recovered or it is dispositioned; D-150's intact-store rule is unchanged | BK-10 (h), RL-1 (n) | covered | added for D4 0.47 (SC-D446-01) |
````

### 1.49.9 appendix A: 1.49

Was:

````text
- **Read directly for revision 1.48:**
````

Now:

````text
- **Read directly for revision 1.49:** the Astra review of the D4 0.46 package; D4 0.47 §§5.2, 14.1, 14.2, 14.4.
- **Read directly for revision 1.48:**
````

### 1.49.10 appendix B counts

Was:

````text
Counts, computed from the rows below: covered 677, later-slice 3, not-testable 22, owner-blocked 3, structural 30, total 735.
````

Now:

````text
Counts, computed from the rows below: covered 678, later-slice 3, not-testable 22, owner-blocked 3, structural 30, total 736.
````
