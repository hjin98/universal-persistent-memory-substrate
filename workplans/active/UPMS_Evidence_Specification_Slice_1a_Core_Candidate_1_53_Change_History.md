# UPMS Evidence Specification, Change Map (Candidate 1.52 → 1.53)

20 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.53 repairs Astra's NO-PASS of 1.52 (`UPMS_D4_0_50_Evidence_1_52_Astra_Review.md`). In BK-11: **F-D450-01**, the restore record, its log entry and the restore line move to a new checkpoint C3, after §14.4 step 4, and resolution and review become C4. **F-D450-02**, the connection and search checks apply to serving branches after they open, and the scratch branch (g) has its own oracle. **F-D450-03**, P is held at `log.after_local_append` during the build, so the archive holds its entry with no decision and no idempotency row, and C3 asserts its position in `unresolved_entries`. **F-D450-04**, `restore.hold_startup_rename` is placed after the owner's rename and before the first service rename, start-up records renames and authentication successes in the failpoint trace, and the named mutant start-up is run and must fail. Appendix B's C-14.7-4, 6, 8 and 9 follow. The bound texts are D4 0.51 and profile 0.60. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_52.md` | `33a0e2e24884800b7b6ae336379162943a23471da08de97469f3e593e87c7ff5` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |

## Edits

### 1.53.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.52
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.53
````

### 1.53.2 kind

Was:

````text
Appendix B's summary is current (F-D449-05). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_52_Change_History.md`.
````

Now:

````text
Appendix B's summary is current (F-D449-05). **Revision 1.53** repairs Astra's NO-PASS of 1.52 (`UPMS_D4_0_50_Evidence_1_52_Astra_Review.md`): the restore record is checked after §14.4 step 4 (F-D450-01), the scratch branch has its own oracle (F-D450-02), the unresolved entry is planted before its canonical commit (F-D450-03), and start-up order is checked by trace against the named mutant (F-D450-04). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53_Change_History.md`.
````

### 1.53.3 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_50.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_59.md` ("profile §n");
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` ("profile §n");
````

### 1.53.4 §2.3 hold failpoint

Was:

````text
`restore.hold_startup_rename` (holds a restored instance's start-up before it completes its own restore's renames, until released).
````

Now:

````text
`restore.hold_startup_rename` (holds a restored instance's start-up after the owner's file is in place and before the first service rename, until released; in test builds start-up records each completed rename and each authentication success, with a monotonic sequence number, in the failpoint trace).
````

### 1.53.5 §4.13 BK-11

Was:

````text
| BK-11 CRED-REPL | D-173; D4 §14.7, §4.2, §5.1, §14.4 steps 1 and 4, §14.5 step 3 and test restore, §15, §5.2, §14.1 | Enable archives and record the kit. Before archiving: record the owner credential O₁ and every service secret S₁; open an agent session; issue a snapshot token T₁ from a search and show that the same search presenting T₁ accepts it. Plant one undecided operation as BK-10 (d) does: a permission revision at the head that receives no decision for 10 min, so the archive lists it in `undecided[]`. Archive, and lose the machine: destroy the data directory and the KMS, keeping a copy of O₁ and S₁ outside the instance. Branches: (a) restore the archive alone; (b) restore with the local log surviving in place (proven); (c) stop the restore at `restore.mid_load`, then restore into a fresh instance; (d) stop it at `restore.mid_credential_rename`, start the restored instance held at `restore.hold_startup_rename`, connect with the new owner credential O₂, already renamed, while start-up is held, then release it; (e) restore over a live instance whose positions are later than the archive's, confirming once without re-authentication and once by re-authenticated direct entry with the live credential; (f) on the instance restored in (a), after C3, issue a token T₂ from the same search, build an archive, lose the machine again and restore it; (g) beside a live instance under the same operating-system account, run `upms restore test` on the archive once to completion, and once stopped at `restore.mid_load` and then run again. Checkpoints: **C1** as soon as the load completes, before any prompt; **C2** after replay, in (b); **C3** in (a), after acknowledgment, `restore resolve --set-aside` of the planted entry and review of the scope, each by O₂'s re-authenticated direct entry, and after the same acknowledgment attempted without re-authentication. In every branch, connect with O₁, each S₁, an absent credential, O₂ and each new service secret; after authenticating with O₂, repeat the search presenting T₁, and presenting a newly issued token. Scan every decrypted archive part, the key part included, every target, export and log, the database and the process environment for the server key's bytes, the new secrets and their encodings | **C1:** every `principal` row equals the archive's at the cut in every field but `credential_hmac`, which differs in every row; the permission, configuration and grant tables equal the archive's at the cut, D4 §14.6's restore columns excluded; the restore record's `credentials_replaced` and its `restore` log entry name the time and every principal, the owner and all seven services, with no secret or hash. **C2:** the replayed revisions equal the surviving log's, and the principal rows still equal C1's. **C3:** the review committed new `scope_config` and `permission_revision` revisions with `restore_ref`; the set-aside dispositioned the planted entry; the acknowledgment without re-authentication was refused. In every branch: O₁, each S₁ and the absent credential get `unauthenticated` and nothing else; O₂ and every new service secret authenticate; the search refuses T₁ without revealing its content and accepts the newly issued token; the restore line states the replacement. (a) the earlier session is ended; (b) it is kept and resumes only through a transmitter holding its new secret. (c) the interrupted attempt's pending files replace nothing, never authenticate, and are gone after the next restore; the failpoint fired. (d) while start-up is held, the O₂ connection is not authenticated: it waits or is refused, and no request of it commits; after release every service file is renamed and O₂ authenticates; both failpoints fired. (e) only the re-authenticated confirmation proceeds, and the live credentials stop authenticating at the renames. (f) the second restore replaces every credential again, and the search refuses T₂. (g) before, during (at the failpoint, and while the load runs) and after each test restore, every live credential file is byte-identical, every live principal authenticates, and nothing is created or renamed in a provisioned place; the scratch instance's secrets are gone after the completed run and after the rerun; the failpoint fired. The scan finds the server key nowhere outside the instance's KMS, and each new secret only in its own file of mode 0600 | Exporting the server key in an archive; keeping a principal's old hash; replacing the owner's credential but not the services'; renaming a pending file before the load completes; a start-up that authenticates before completing the renames; recording a new secret in the restore record; verifying tokens under the old server key; a test restore that renames its credentials into the provisioned places |
````

Now:

````text
| BK-11 CRED-REPL | D-173; D4 §14.7, §4.2, §5.1, §14.4 steps 1 to 4, §14.5 step 3 and test restore, §15, §5.2, §14.1 | Enable archives and record the kit. Before archiving: record the owner credential O₁ and every service secret S₁; open an agent session; issue a snapshot token T₁ from a search and show that the same search presenting T₁ accepts it. **Plant an unresolved entry P:** hold a permission revision at `log.after_local_append`, after its operation entry is appended and before its canonical commit, while the archive is built, and release it only after the build; assert that the archive holds P's operation entry with no decision and that its snapshot holds no idempotency row for P. Archive, and lose the machine: destroy the data directory and the KMS, keeping a copy of O₁ and S₁ outside the instance. **Serving branches**, each a restore that becomes the owner's instance: (a) restore the archive alone; (b) restore with the local log surviving in place (proven); (c) stop the restore at `restore.mid_load`, then restore into a fresh instance; (d) stop it at `restore.mid_credential_rename`, start the restored instance held at `restore.hold_startup_rename`, connect with the new owner credential O₂, already renamed, while start-up is held, then release it; once with the product start-up, and once with the mutant start-up that enables authentication as soon as it is released and only then completes the service renames; (e) restore over a live instance whose positions are later than the archive's, confirming once without re-authentication and once by re-authenticated direct entry with the live credential; (f) on the instance restored in (a), after C4, issue a token T₂ from the same search, build an archive, lose the machine again and restore it. Checkpoints in each serving branch: **C1** as soon as the load completes, before any prompt; **C2** after replay, in (b); **C3** once §14.4 step 4 has committed the restore record (in (a) after acknowledgment by O₂'s re-authenticated direct entry, and after the same acknowledgment attempted without re-authentication); **C4** in (a), after `restore resolve --set-aside` of P and review of the scope, each by O₂'s re-authenticated direct entry. After each serving branch's restore opens, connect with O₁, each S₁, an absent credential, O₂ and each new service secret; after authenticating with O₂, repeat the search presenting T₁, and presenting a newly issued token. **Scratch branch** (g): beside a live instance under the same operating-system account, run `upms restore test` on the archive once to completion, and once stopped at `restore.mid_load` and then run again; before, during (at the failpoint, and while the load runs) and after each run, read the live credential files and connect to the live instance with O₁ and each S₁, and inspect the scratch directory through the harness. Scan every decrypted archive part, the key part included, every target, export and log, the database and the process environment for the server key's bytes, the new secrets and their encodings | **C1:** every `principal` row equals the archive's at the cut in every field but `credential_hmac`, which differs in every row; the permission, configuration and grant tables equal the archive's at the cut, D4 §14.6's restore columns excluded. **C2:** the replayed revisions equal the surviving log's, and the principal rows still equal C1's. **C3:** the restore record's `credentials_replaced` and its `restore` log entry name the time and every principal, the owner and all seven services, with no secret or hash; the restore line states the replacement; in (a), `unresolved_entries` lists P's position, and the acknowledgment without re-authentication was refused. **C4:** the set-aside dispositioned P; the review committed new `scope_config` and `permission_revision` revisions with `restore_ref`. **In every serving branch, after it opens:** O₁, each S₁ and the absent credential get `unauthenticated` and nothing else; O₂ and every new service secret authenticate; the search refuses T₁ without revealing its content and accepts the newly issued token. (a) the earlier session is ended; (b) it is kept and resumes only through a transmitter holding its new secret. (c) the interrupted attempt's pending files replace nothing, never authenticate, and are gone after the next restore; the failpoint fired. (d) while start-up is held, the O₂ connection is not authenticated: it waits or is refused, and no request of it commits. With the product start-up, the trace shows every rename of the restore completed before the first authentication success, and O₂ then authenticates. With the mutant start-up, the trace shows an authentication success before the last service rename, and the case fails; both failpoints fired. (e) only the re-authenticated confirmation proceeds, and the live credentials stop authenticating at the renames. (f) the second restore replaces every credential again, and the search refuses T₂. **(g):** at every observation, every live credential file is byte-identical, O₁ and every S₁ authenticate the live instance, and nothing is created or renamed in a provisioned place; the scratch instance has no socket and serves nothing; its server key, secrets and pending files exist only inside the scratch directory, and none of them is left after the completed run or after the rerun; the failpoint fired. The scan finds the server key nowhere outside the instance's KMS, and each new secret only in its own file of mode 0600 | Exporting the server key in an archive; keeping a principal's old hash; replacing the owner's credential but not the services'; renaming a pending file before the load completes; a start-up that authenticates before completing the renames, whether before or after the hold is released; recording a new secret in the restore record; verifying tokens under the old server key; a test restore that renames its credentials into the provisioned places |
````

### 1.53.6 C-14.7-4

Was:

````text
| C-14.7-4 | An interrupted load's pending files replace nothing and are removed by the next restore; start-up completes the renames before authenticating | BK-11 (c), (d) with `restore.hold_startup_rename` | covered | added for D4 0.49; held start-up for D4 0.50 (F-D449-04) |
````

Now:

````text
| C-14.7-4 | An interrupted load's pending files replace nothing and are removed by the next restore; start-up completes the renames before authenticating | BK-11 (c), (d) with `restore.hold_startup_rename`, its trace and the mutant start-up | covered | added for D4 0.49; held start-up for D4 0.50 (F-D449-04); trace order for evidence 1.53 (F-D450-04) |
````

### 1.53.7 C-14.7-6

Was:

````text
| C-14.7-6 | `credentials_replaced` in the restore record and `restore` log entry names the time and every principal, never a secret or hash; the restore line states it | BK-11 | covered | added for D4 0.49 |
````

Now:

````text
| C-14.7-6 | `credentials_replaced` in the restore record and `restore` log entry names the time and every principal, never a secret or hash; the restore line states it | BK-11 C3 | covered | added for D4 0.49; checked after §14.4 step 4 for evidence 1.53 (F-D450-01) |
````

### 1.53.8 C-14.7-8

Was:

````text
| C-14.7-8 | The owner's re-authenticated direct entry of §§14.4 and 14.6 authenticates with the new owner credential | BK-11 C3 | covered | added for D4 0.49; planted entry for D4 0.50 (F-D449-03) |
````

Now:

````text
| C-14.7-8 | The owner's re-authenticated direct entry of §§14.4 and 14.6 authenticates with the new owner credential | BK-11 C3, C4 | covered | added for D4 0.49; planted entry for D4 0.50 (F-D449-03), planted before its canonical commit for evidence 1.53 (F-D450-03) |
````

### 1.53.9 C-14.7-9

Was:

````text
| C-14.7-9 | A test restore keeps its server key, secrets and pending files inside its scratch instance and changes no live credential file, also when interrupted | BK-11 (g) | covered | added for D4 0.50 (SC-D449-01) |
````

Now:

````text
| C-14.7-9 | A test restore keeps its server key, secrets and pending files inside its scratch instance and changes no live credential file, also when interrupted | BK-11 (g) | covered | added for D4 0.50 (SC-D449-01); own oracle for evidence 1.53 (F-D450-02) |
````
