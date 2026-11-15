# UPMS D4 Specification, Change Map (Candidate 0.43 → 0.44)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.44 repairs Astra's NO-PASS of the D4 0.43 package (`UPMS_D4_0_43_Backup_Repairs_Astra_Review.md`). It remains conditional on the owner's ratification of core 6.29 and annex 6.28.

| Finding | Repair | Where |
| --- | --- | --- |
| **SC-D443-01** | The writer copies a **decision-closed prefix**: it extends the copied boundary to the decisions of every operation inside it and repeats for operations the extension adds, within 10 min. If the prefix does not close, the archive lists its undecided entries in the manifest (`undecided[]`), restore contains their scopes, and the status says so. `archive_failed{undecided_log}` is withdrawn. | §14.5 step 4, §18, R-20 |
| **F-D443-01** | Every named remote target gets a provider-held residual on reconciliation, whether or not retention is known. A known bound gives an exit only at reconciliation time plus the bound, which is conservative because the removal happened before the loss. | §14.5 reconciliation |
| **F-D443-02** | Owner resolution becomes `restore resolve ⟨position⟩ --set-aside \| --reissue`. Both commit an attributable **disposition** of the old entry, outcome `unresolved_historical`, never a historical `commit` or `void`. `--reissue` then constructs a fresh request through the ordinary path: a new request identity and allocated identities, a fresh preview and confirmation where the operation needs one, and a new `execute_at` for a bulk deletion. It is linked to the old entry. Retrying the old request returns the disposition receipt, never success. A scope's containment clears only when every unresolved entry in it is dispositioned. | §14.4 step 3, §14.1, §20 |
| **F-D443-03** | The `attestation` log kind carries typed, content-free replayable state: reconciliation with its named targets, scans and residuals; `--none`; copy and outside-copy attestations; continuity attestations with the candidate head and the observed markers; residual exits; and dispositions. | §14.1, §5.2 |
| **F-D443-05** | Discovery applies the complete validation of §14.4 step 1, part digests and required parts included. The crash guarantee holds once a first archive has been recorded on the target. | §14.5 discovery |
| Astra §4: continuity disclosure | The continuity prompt states that a mistaken attestation lets an incomplete log open as proven without containment. It offers "unknown", which takes the unproven branch, and the attestation is bound to the restore, the candidate head and the observed markers. | §14.4 step 2 |

F-D443-04 is repaired in evidence 1.46; profile 0.50 only names this revision. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_43.md` | `475c30b12ea86eac99d45eed08a97aeb1f69095400ac672bd66d5d00f62804bf` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_44.md` | `4cd5ca6c816eab209d13a699fb481889e7edac03eeab3787eb246d4341a1b31b` |

## Edits

### 0.44.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.43
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.44
````

### 0.44.2 kind: revision 0.44

Was:

````text
Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_43_Change_History.md`.
````

Now:

````text
**Revision 0.44** repairs Astra's NO-PASS of 0.43 (`UPMS_D4_0_43_Backup_Repairs_Astra_Review.md`):
- archives copy a decision-closed log prefix, or list their undecided entries (SC-D443-01);
- every named remote target gets a provider-held residual (F-D443-01);
- owner resolution is a disposition plus an optional fresh request (F-D443-02);
- the `attestation` log kind carries replayable reconciliation and disposition state (F-D443-03);
- discovery validates completely (F-D443-05);
- the continuity prompt discloses its dependency.

Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_44_Change_History.md`.
````

### 0.44.3 bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_49.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_45.md` (the acceptance evidence).
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_50.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_46.md` (the acceptance evidence).
````

### 0.44.4 §14.1 attestation

Was:

````text
| `attestation` | Subject (`deletion` and copy, deletion and outside copies, or `unresolved_copy`), restore or deletion identity, time |
````

Now:

````text
| `attestation` | Typed, content-free subject, with time and attesting principal (F-D443-03): `reconcile` (restore, named targets, and per target the scan's listing time and outcome); `reconcile_none` (restore); `residual` (identity, target, and expiry time or `unknown`); `residual_exit` (identity, basis); `attest_copy` (deletion, copy); `attest_no_outside_copies` (deletion); `attest_continuity` (restore, candidate head, markers observed, and `yes` or `unknown`); `disposition` (restore, old entry's position, `set_aside` or `reissue`, and the new request's identity) |
````

### 0.44.5 §14.4 continuity disclosure

Was:

````text
   - **The replica's head** proves it only with two witnesses that replication was not disabled after that head: no **disable marker** (§14.5) newer than the head on any reachable archive target, **and** the owner's attestation, shown the head's time, that replication was not disabled after it (`upms restore attest-continuity`). Without both, a restore from the replica is unproven. The absence of a disable entry in the replica's own log is never a witness, since a disable after its head cannot reach the replica.
````

Now:

````text
   - **The replica's head** proves it only with two witnesses that replication was not disabled after that head: no **disable marker** (§14.5) newer than the head on any reachable archive target, **and** the owner's attestation, shown the head's time, that replication was not disabled after it (`upms restore attest-continuity`). The prompt states that a mistaken attestation lets an incomplete log open as proven, without containment, and it offers "unknown", which takes the unproven branch. The attestation is logged with the restore, the candidate head and the markers observed. Without both, a restore from the replica is unproven. The absence of a disable entry in the replica's own log is never a witness, since a disable after its head cannot reach the replica.
````

### 0.44.6 §14.4 disposition

Was:

````text
If no row is present, its outcome cannot be established from an earlier state, whether or not its preconditions hold there: its **scope is contained** (closed, `restore_unresolved`, listed for the operator), and the entry is never decided `commit` or `void` against an earlier state (SC-D442-01). The owner may resolve it with `upms restore resolve ⟨position⟩ --void | --apply`, after being shown the entry's kind and targets; the choice is a decision entry with basis `owner_resolution`. `--apply` runs §14.2 steps 3 and 4 against the current state as a new commit, never as a recovered historical success.
````

Now:

````text
If no row is present, its outcome cannot be established from an earlier state, whether or not its preconditions hold there: its **scope is contained** (closed, `restore_unresolved`, listed for the operator), and the entry is never decided `commit` or `void` against an earlier state (SC-D442-01). The owner may disposition it with `upms restore resolve ⟨position⟩ --set-aside | --reissue`, by re-authenticated direct entry, after being shown the entry's kind and targets (F-D443-02):
   - **Both choices** commit an attributable **disposition** (its own request identity; logged as an `attestation` of subject `disposition`). The old entry's outcome becomes `unresolved_historical, dispositioned by ⟨disposition⟩`, never a historical `commit` or `void`. A retry of the old request returns that receipt, never success.
   - **`--reissue`** then constructs a **new request** of the same kind over the same targets through the ordinary path: a new request identity and allocated identities, the operation's full validation, a fresh preview and confirmation where the operation needs them (§12.6), and a new `execute_at` for a bulk deletion. The new request is linked to the old entry and commits log-first (§14.2) like any other. A crash before or after it leaves the disposition in force, and the new request is retried by its own identity.
   - **Containment.** A repeated resolution of the same entry returns the first disposition. A scope stays contained until every unresolved entry in it is dispositioned.
````

### 0.44.7 §14.5 decision-closed prefix

Was:

````text
4. **Log.** It reads the recovery log's head after steps 1 to 3, waits until every operation entry up to that head is decided (bounded by 10 min, initial default; otherwise `archive_failed{undecided_log}`), and copies the log from its first entry up to that head. The decisions of entries after `c` therefore travel with the archive, and §14.4 step 3 applies a `commit` and skips a `void` instead of inferring either.
````

Now:

````text
4. **Log.** It copies a **decision-closed prefix**: a log position `P` such that every operation entry at or before `P` has its decision at or before `P` (SC-D443-01). The writer:
   - reads the head `H` after steps 1 to 3;
   - waits until every operation entry at or before `H` is decided;
   - sets `P` to the highest position among `H` and those decisions;
   - repeats for the operation entries that this extension added, until the prefix closes or 10 min (initial default) have passed.

   It then copies the log from its first entry through `P`. If the prefix did not close, every operation entry in it without a decision is listed in the manifest as `undecided[]`. Restore contains those entries' scopes (§14.4 step 3), and the inventory and the protection statement mark the archive `verified, with undecided entries`. The decisions of entries after `c` therefore travel with the archive whenever the prefix closes, and §14.4 step 3 applies a `commit` and skips a `void` instead of inferring either.
````

### 0.44.8 §14.5 discovery

Was:

````text
**Discovery.** Restore discovery lists a target's archives and validates each candidate fully:
- the outer signature against the kit;
- the manifest's archive identity, which must equal the outer identity;
- the manifest's instance, which must equal the kit's.

It offers the newest valid candidate and shows its cut and creation time before confirmation. A crash at any point of publication leaves at least one complete, recorded archive.
````

Now:

````text
**Discovery.** Restore discovery lists a target's archives and applies the complete validation of §14.4 step 1 to each candidate, decrypting it with the restore's recovery key (F-D443-05):
- the outer signature against the kit;
- the manifest's archive identity, which must equal the outer identity;
- the manifest's instance, which must equal the kit's;
- every part's digest;
- the presence of every required part.

It offers the newest valid candidate and shows its cut and creation time before confirmation. Once a first archive has been recorded on a target, a crash at any point of publication leaves at least one complete, recorded archive there.
````

### 0.44.9 §14.5 residuals

Was:

````text
An ordinary listing shows only current files, so for each named remote target whose retention statement is not a provider-stated bound, closing adds a **provider-held residual** copy entry ("earlier versions on ⟨target⟩ after ⟨archive time⟩ may be held by the provider"). That entry leaves only when the stated retention passes, or on the owner's attestation.
````

Now:

````text
An ordinary listing shows only current files, so closing adds a **provider-held residual** copy entry for **every** named remote target ("earlier versions on ⟨target⟩ after ⟨archive time⟩ may be held by the provider"), whether or not its retention is known (F-D443-01). With a provider-stated bound `b`, the residual leaves as `expired_by_provider_policy` ("not verified") at the reconciliation time plus `b`. That is conservative, since any removal happened before the loss, which preceded the reconciliation. With `unknown` retention, it leaves only on the owner's attestation.
````

### 0.44.10 §5.2 unresolved_copy

Was:

````text
| §14.5; payload-free; replayed from `attestation` and `archive_copy` entries |
````

Now:

````text
| §14.5; payload-free; replayed from the typed `attestation` entries of §14.1 (`reconcile`, `reconcile_none`, `residual`, `residual_exit`) and from `archive_copy` entries |
````

### 0.44.11 §18 archive_failed

Was:

````text
(`disk_reserve`, `incomplete`, `undecided_log`, `target_unavailable`, `verification_failed`)
````

Now:

````text
(`disk_reserve`, `incomplete`, `target_unavailable`, `verification_failed`)
````

### 0.44.12 §20 restore commands

Was:

````text
`restore` (with `--archive`, `test`, `acknowledge-unproven`, `attest-continuity`, `resolve`, `review`)
````

Now:

````text
`restore` (with `--archive`, `test`, `acknowledge-unproven`, `attest-continuity`, `resolve --set-aside | --reissue`, `review`)
````

### 0.44.13 R-20

Was:

````text
| R-20 | The archive's cut is the exported snapshot's last visible commit. The log is copied up to a head read after the dump, once every entry up to it is decided, so entries after the cut are applied or skipped by their own decisions; an undecided entry without a row contains its scope (§14.4 step 3) | Core 6.29 §12.7 requires one consistent cut with the log; SC-D442-01 showed that preconditions holding at an earlier state prove nothing | If an operation kind needs its decision applied in a way its replayable state cannot express |
````

Now:

````text
| R-20 | The archive's cut is the exported snapshot's last visible commit. The log is copied through a decision-closed prefix, so entries after the cut are applied or skipped by their own decisions. An archive whose prefix did not close within the bound lists its undecided entries, and restore contains their scopes (§14.4 step 3) | Core 6.29 §12.7 requires one consistent cut with the log; SC-D442-01 and SC-D443-01 showed that neither preconditions at an earlier state nor waiting outside the copied prefix give an outcome | If an operation kind needs its decision applied in a way its replayable state cannot express |
````
