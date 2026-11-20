# UPMS Evidence Specification, Change Map (Candidate 1.51 → 1.52)

20 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.52 repairs Astra's NO-PASS of 1.51 (`UPMS_D4_0_49_Evidence_1_51_Astra_Review.md`). BK-11 is rewritten: tokens issued and accepted before the restore are presented at the search after it (F-D449-02); checkpoints C1 to C3 separate the replacement's invariants from replay and review, with an unresolved entry planted as BK-10 (d) does (F-D449-03); branch (d) holds start-up with the new failpoint `restore.hold_startup_rename` (F-D449-04); branch (g) runs test restores beside a live instance (SC-D449-01). Appendix B gains C-14.7-9 and updates C-4.2-5, C-14.7-1, 4, 5, 8, C-14.5-18 and C-15-16; its introduction names D4 0.50, defines `partial` and recounts its rows (F-D449-05). The bound texts are D4 0.50 and profile 0.59. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_51.md` | `0c22ace92530029ca4b51b1fb7c9c2ccc8b69f36327e47e2e9b7b6770aa3a533` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_52.md` | `33a0e2e24884800b7b6ae336379162943a23471da08de97469f3e593e87c7ff5` |

## Edits

### 1.52.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.51
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.52
````

### 1.52.2 kind

Was:

````text
with two failpoints. Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_51_Change_History.md`.
````

Now:

````text
with two failpoints. **Revision 1.52** repairs Astra's NO-PASS of 1.51 (`UPMS_D4_0_49_Evidence_1_51_Astra_Review.md`): BK-11 presents tokens at their consumer (F-D449-02), checks preservation at stated checkpoints with a planted unresolved entry (F-D449-03), holds start-up between renames (F-D449-04) and covers the test restore (SC-D449-01); Appendix B's summary is current (F-D449-05). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_52_Change_History.md`.
````

### 1.52.3 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_49.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_58.md` ("profile §n");
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_50.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_59.md` ("profile §n");
````

### 1.52.4 §2.3 failpoints

Was:

````text
`restore.mid_credential_rename` (stops it after the owner's pending file is renamed and before the service principals' are). Each case
````

Now:

````text
`restore.mid_credential_rename` (stops it after the owner's pending file is renamed and before the service principals' are), `restore.hold_startup_rename` (holds a restored instance's start-up before it completes its own restore's renames, until released). Each case
````

### 1.52.5 §4.13 BK-11

Was:

````text
| BK-11 CRED-REPL | D-173; D4 §14.7, §4.2, §14.4 steps 1 and 4, §14.5 step 3, §15, §5.2, §14.1 | Enable archives and record the kit. Before archiving, record the owner credential O₁, every service secret S₁, an opaque token T₁ and an open agent session. Capture, archive, and lose the machine: destroy the data directory and the KMS, keeping a copy of O₁ and S₁ outside the instance. Branches: (a) restore the archive alone, then acknowledge, resolve and review with the new owner credential O₂; (b) restore with the local log surviving in place (proven); (c) stop the restore at `restore.mid_load`, then restore into a fresh instance; (d) stop it at `restore.mid_credential_rename`, then start the restored instance; (e) restore over a live instance whose positions are later than the archive's, confirming once with the live credential by re-authenticated direct entry and once without re-authentication; (f) build an archive on the restored instance, lose the machine again and restore it. In every branch, connect with O₁, each S₁, T₁ and an absent credential, and with O₂ and each new service secret; run `acknowledge-unproven` without re-authentication. Scan every archive part, target, export and log, the database and the process environment for the server key's bytes, the new secrets and their encodings | O₁, each S₁ and an absent credential get `unauthenticated` and nothing else; T₁ is rejected; O₂ and every new service secret authenticate, and O₂'s re-authenticated direct entry acknowledges, resolves and reviews, while the unauthenticated acknowledgment is refused. Principal identities, attributions, permission revisions and grants equal the archive's (table digests excluding `credential_hmac`), and every `credential_hmac` differs. The restore record's `credentials_replaced` and its `restore` log entry name the time and every principal, owner and all seven services, with no secret or hash; the restore line states the replacement. (a) the earlier session is ended; (b) it is kept and resumes only through a transmitter holding its new secret. (c) the interrupted attempt's pending files replace nothing, never authenticate, and are gone after the next restore; the failpoint fired. (d) start-up completes the service renames before it accepts any connection; the failpoint fired. (e) only the live credential's confirmation proceeds, and the live credentials stop authenticating at the renames. (f) the second restore replaces every credential again. The scan finds the server key nowhere outside the instance's KMS, and each new secret only in its own file of mode 0600 | Exporting the server key in an archive; keeping a principal's old hash; replacing the owner's credential but not the services'; renaming a pending file before the load completes; a start-up that authenticates before completing the renames; recording a new secret in the restore record |
````

Now:

````text
| BK-11 CRED-REPL | D-173; D4 §14.7, §4.2, §5.1, §14.4 steps 1 and 4, §14.5 step 3 and test restore, §15, §5.2, §14.1 | Enable archives and record the kit. Before archiving: record the owner credential O₁ and every service secret S₁; open an agent session; issue a snapshot token T₁ from a search and show that the same search presenting T₁ accepts it. Plant one undecided operation as BK-10 (d) does: a permission revision at the head that receives no decision for 10 min, so the archive lists it in `undecided[]`. Archive, and lose the machine: destroy the data directory and the KMS, keeping a copy of O₁ and S₁ outside the instance. Branches: (a) restore the archive alone; (b) restore with the local log surviving in place (proven); (c) stop the restore at `restore.mid_load`, then restore into a fresh instance; (d) stop it at `restore.mid_credential_rename`, start the restored instance held at `restore.hold_startup_rename`, connect with the new owner credential O₂, already renamed, while start-up is held, then release it; (e) restore over a live instance whose positions are later than the archive's, confirming once without re-authentication and once by re-authenticated direct entry with the live credential; (f) on the instance restored in (a), after C3, issue a token T₂ from the same search, build an archive, lose the machine again and restore it; (g) beside a live instance under the same operating-system account, run `upms restore test` on the archive once to completion, and once stopped at `restore.mid_load` and then run again. Checkpoints: **C1** as soon as the load completes, before any prompt; **C2** after replay, in (b); **C3** in (a), after acknowledgment, `restore resolve --set-aside` of the planted entry and review of the scope, each by O₂'s re-authenticated direct entry, and after the same acknowledgment attempted without re-authentication. In every branch, connect with O₁, each S₁, an absent credential, O₂ and each new service secret; after authenticating with O₂, repeat the search presenting T₁, and presenting a newly issued token. Scan every decrypted archive part, the key part included, every target, export and log, the database and the process environment for the server key's bytes, the new secrets and their encodings | **C1:** every `principal` row equals the archive's at the cut in every field but `credential_hmac`, which differs in every row; the permission, configuration and grant tables equal the archive's at the cut, D4 §14.6's restore columns excluded; the restore record's `credentials_replaced` and its `restore` log entry name the time and every principal, the owner and all seven services, with no secret or hash. **C2:** the replayed revisions equal the surviving log's, and the principal rows still equal C1's. **C3:** the review committed new `scope_config` and `permission_revision` revisions with `restore_ref`; the set-aside dispositioned the planted entry; the acknowledgment without re-authentication was refused. In every branch: O₁, each S₁ and the absent credential get `unauthenticated` and nothing else; O₂ and every new service secret authenticate; the search refuses T₁ without revealing its content and accepts the newly issued token; the restore line states the replacement. (a) the earlier session is ended; (b) it is kept and resumes only through a transmitter holding its new secret. (c) the interrupted attempt's pending files replace nothing, never authenticate, and are gone after the next restore; the failpoint fired. (d) while start-up is held, the O₂ connection is not authenticated: it waits or is refused, and no request of it commits; after release every service file is renamed and O₂ authenticates; both failpoints fired. (e) only the re-authenticated confirmation proceeds, and the live credentials stop authenticating at the renames. (f) the second restore replaces every credential again, and the search refuses T₂. (g) before, during (at the failpoint, and while the load runs) and after each test restore, every live credential file is byte-identical, every live principal authenticates, and nothing is created or renamed in a provisioned place; the scratch instance's secrets are gone after the completed run and after the rerun; the failpoint fired. The scan finds the server key nowhere outside the instance's KMS, and each new secret only in its own file of mode 0600 | Exporting the server key in an archive; keeping a principal's old hash; replacing the owner's credential but not the services'; renaming a pending file before the load completes; a start-up that authenticates before completing the renames; recording a new secret in the restore record; verifying tokens under the old server key; a test restore that renames its credentials into the provisioned places |
````

### 1.52.6 Appendix B intro, revision

Was:

````text
The normative clauses of the **D4 specification 0.48**
````

Now:

````text
The normative clauses of the **D4 specification 0.50**
````

### 1.52.7 Appendix B intro, partial

Was:

````text
`not-testable` (with its reason).
````

Now:

````text
`not-testable` (with its reason); `partial` (a case covers part of the obligation, and the note names what it does not).
````

### 1.52.8 C-4.2-5

Was:

````text
| C-4.2-5 | The server key keys credential hashes and opaque tokens, is held in the KMS and never leaves the instance (no archive, export, log or record) | BK-11 (scan) | covered | added for D4 0.49 (D-173) |
````

Now:

````text
| C-4.2-5 | The server key keys credential hashes and opaque tokens, is held in the KMS and never leaves the instance (no archive, export, log or record) | BK-11 (scan; T₁ and T₂ at the search) | covered | added for D4 0.49 (D-173); token stimulus at its consumer for D4 0.50 (F-D449-02) |
````

### 1.52.9 C-14.7-1

Was:

````text
| C-14.7-1 | Every archive restore replaces the credentials of the owner and of every service principal, under a new server key, during the load; identities, attributions, permissions and grants unchanged | BK-11 (a), (b) | covered | added for D4 0.49 (D-173) |
````

Now:

````text
| C-14.7-1 | Every archive restore replaces the credentials of the owner and of every service principal, under a new server key, during the load; identities, attributions, permissions and grants unchanged | BK-11 C1, C2 | covered | added for D4 0.49 (D-173); checkpoints for D4 0.50 (F-D449-03) |
````

### 1.52.10 C-14.7-4

Was:

````text
| C-14.7-4 | An interrupted load's pending files replace nothing and are removed by the next restore; start-up completes the renames before authenticating | BK-11 (c), (d) | covered | added for D4 0.49 |
````

Now:

````text
| C-14.7-4 | An interrupted load's pending files replace nothing and are removed by the next restore; start-up completes the renames before authenticating | BK-11 (c), (d) with `restore.hold_startup_rename` | covered | added for D4 0.49; held start-up for D4 0.50 (F-D449-04) |
````

### 1.52.11 C-14.7-5

Was:

````text
| C-14.7-5 | Old credentials and earlier opaque tokens no longer authenticate; sessions follow §14.6 after an unproven restore and are kept after a proven one | BK-11 (a), (b) | covered | added for D4 0.49 |
````

Now:

````text
| C-14.7-5 | Old credentials and earlier opaque tokens no longer authenticate; sessions follow §14.6 after an unproven restore and are kept after a proven one | BK-11 (a), (b), (f) | covered | added for D4 0.49; tokens at the search for D4 0.50 (F-D449-02) |
````

### 1.52.12 C-14.7-8 and C-14.7-9

Was:

````text
| C-14.7-8 | The owner's re-authenticated direct entry of §§14.4 and 14.6 authenticates with the new owner credential | BK-11 (a) | covered | added for D4 0.49 |
````

Now:

````text
| C-14.7-8 | The owner's re-authenticated direct entry of §§14.4 and 14.6 authenticates with the new owner credential | BK-11 C3 | covered | added for D4 0.49; planted entry for D4 0.50 (F-D449-03) |
| C-14.7-9 | A test restore keeps its server key, secrets and pending files inside its scratch instance and changes no live credential file, also when interrupted | BK-11 (g) | covered | added for D4 0.50 (SC-D449-01) |
````

### 1.52.13 C-14.5-18

Was:

````text
| C-14.5-18 | Unresolved-copy entry per archive restore, closed only by reconciliation of every target used or `--none`; test restore writes none | BK-5, BK-1 | covered | added for D4 0.42; F629-01 |
````

Now:

````text
| C-14.5-18 | Unresolved-copy entry per archive restore, closed only by reconciliation of every target used or `--none`; test restore writes none and changes no live credential file | BK-5, BK-1, BK-11 (g) | covered | added for D4 0.42; F629-01; credential files for D4 0.50 |
````

### 1.52.14 C-15-16

Was:

````text
| C-15-16 | The server key is KMS recovery state for the replica and corruption fault classes, and never leaves the machine without the replica | BK-11 (scan); T13 (c) for the replica class | partial | added for D4 0.49: no case restores the server key through a replica or corruption restore and authenticates an earlier credential; those fault classes are outside the pilot's archive mode (profile 0.58 §3.5) |
````

Now:

````text
| C-15-16 | The server key is KMS recovery state for the replica class and for a corruption restore from the base backup and write-ahead logs, and never leaves the machine without the replica | BK-11 (scan); T13 (c) for the replica class | partial | added for D4 0.49: no case restores the server key through a replica promotion or a corruption restore with the KMS state of its cut and then authenticates an earlier credential; those paths are outside the pilot's archive mode (profile 0.59 §3.5). A corruption restore made from an archive replaces the credentials and is covered by BK-11 like any archive restore |
````

### 1.52.15 Appendix B counts

Was:

````text
Counts, computed from the rows below: covered 678, later-slice 3, not-testable 22, owner-blocked 3, structural 30, total 736.
````

Now:

````text
Counts, computed from the rows below: covered 688, later-slice 3, not-testable 22, owner-blocked 3, partial 1, structural 30, total 747.
````
