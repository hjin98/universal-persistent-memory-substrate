# UPMS Evidence Specification, Change Map (Candidate 1.50 → 1.51)

20 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.51 follows D4 0.49: case BK-11 exercises credential replacement on restore (D4 §14.7; D-173), with failpoints `restore.mid_load` and `restore.mid_credential_rename`; Appendix B gains C-4.2-5, C-14.7-1 to C-14.7-8 and C-15-16 (partial, stated); §8.1 lists BK-11. The bound texts are D4 0.49 and profile 0.58. No other case changes. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_51.md` | `0c22ace92530029ca4b51b1fb7c9c2ccc8b69f36327e47e2e9b7b6770aa3a533` |

## Edits

### 1.51.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.50
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.51
````

### 1.51.2 kind

Was:

````text
**Revision 1.50** replaces the inherited C-14.4-8 obligation and splits T13 (g)'s oracle (F-D447-01). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50_Change_History.md`.
````

Now:

````text
**Revision 1.50** replaces the inherited C-14.4-8 obligation and splits T13 (g)'s oracle (F-D447-01). **Revision 1.51** adds BK-11 and its clauses for D4 0.49's credential replacement on restore (D4 §14.7; D-173), with two failpoints. Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_51_Change_History.md`.
````

### 1.51.3 date

Was:

````text
**Date:** 15 November 2026
````

Now:

````text
**Date:** 20 November 2026
````

### 1.51.4 author

Was:

````text
Revision 1.41 was written after the owner's answer "Yes, draft them" (9 November 2026), recorded as D-154, without subagents.
````

Now:

````text
Revision 1.41 was written after the owner's answer "Yes, draft them" (9 November 2026), recorded as D-154, without subagents. Revision 1.51 was written after the owner's answer "(b) Kit replaces credentials" (20 November 2026), recorded as D-173, without subagents.
````

### 1.51.5 parents

Was:

````text
and D-163 and D-164 (`UPMS_Owner_Decisions_Optional_Backup_2026-11-15.md`).
**Bound with:**
````

Now:

````text
and D-163 and D-164 (`UPMS_Owner_Decisions_Optional_Backup_2026-11-15.md`), since ratified (`UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md`); for revision 1.51, D-173 (`UPMS_Owner_Decision_Credential_Recovery_2026-11-20.md`).
**Bound with:**
````

### 1.51.6 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_54.md` ("profile §n");
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_49.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_58.md` ("profile §n");
````

### 1.51.7 §2.3 failpoints

Was:

````text
`replica.mid_disable`, `replica.mid_resync`, `reconcile.mid_scan`. Each case
````

Now:

````text
`replica.mid_disable`, `replica.mid_resync`, `reconcile.mid_scan`, `restore.mid_load` (stops a restore after its new secrets are written under their pending names and before its load completes), `restore.mid_credential_rename` (stops it after the owner's pending file is renamed and before the service principals' are). Each case
````

### 1.51.8 §4.13 BK-11

Was:

````text


## 5. Integration cases with the bound Codex build
````

Now:

````text

| BK-11 CRED-REPL | D-173; D4 §14.7, §4.2, §14.4 steps 1 and 4, §14.5 step 3, §15, §5.2, §14.1 | Enable archives and record the kit. Before archiving, record the owner credential O₁, every service secret S₁, an opaque token T₁ and an open agent session. Capture, archive, and lose the machine: destroy the data directory and the KMS, keeping a copy of O₁ and S₁ outside the instance. Branches: (a) restore the archive alone, then acknowledge, resolve and review with the new owner credential O₂; (b) restore with the local log surviving in place (proven); (c) stop the restore at `restore.mid_load`, then restore into a fresh instance; (d) stop it at `restore.mid_credential_rename`, then start the restored instance; (e) restore over a live instance whose positions are later than the archive's, confirming once with the live credential by re-authenticated direct entry and once without re-authentication; (f) build an archive on the restored instance, lose the machine again and restore it. In every branch, connect with O₁, each S₁, T₁ and an absent credential, and with O₂ and each new service secret; run `acknowledge-unproven` without re-authentication. Scan every archive part, target, export and log, the database and the process environment for the server key's bytes, the new secrets and their encodings | O₁, each S₁ and an absent credential get `unauthenticated` and nothing else; T₁ is rejected; O₂ and every new service secret authenticate, and O₂'s re-authenticated direct entry acknowledges, resolves and reviews, while the unauthenticated acknowledgment is refused. Principal identities, attributions, permission revisions and grants equal the archive's (table digests excluding `credential_hmac`), and every `credential_hmac` differs. The restore record's `credentials_replaced` and its `restore` log entry name the time and every principal, owner and all seven services, with no secret or hash; the restore line states the replacement. (a) the earlier session is ended; (b) it is kept and resumes only through a transmitter holding its new secret. (c) the interrupted attempt's pending files replace nothing, never authenticate, and are gone after the next restore; the failpoint fired. (d) start-up completes the service renames before it accepts any connection; the failpoint fired. (e) only the live credential's confirmation proceeds, and the live credentials stop authenticating at the renames. (f) the second restore replaces every credential again. The scan finds the server key nowhere outside the instance's KMS, and each new secret only in its own file of mode 0600 | Exporting the server key in an archive; keeping a principal's old hash; replacing the owner's credential but not the services'; renaming a pending file before the load completes; a start-up that authenticates before completing the renames; recording a new secret in the restore record |

## 5. Integration cases with the bound Codex build
````

### 1.51.9 §8.1 §4.2

Was:

````text
| §4.2 authentication | AUTH-1 |
````

Now:

````text
| §4.2 authentication | AUTH-1, BK-11 |
````

### 1.51.10 §8.1 §14

Was:

````text
| §14 recovery log, faults, restore | RL-1, T13, T156, BK-1 to BK-9 |
````

Now:

````text
| §14 recovery log, faults, restore | RL-1, T13, T156, BK-1 to BK-11 |
````

### 1.51.11 §8.1 §15

Was:

````text
| §15 keys | S-7, KMS-1, T13 (c), BK-1, BK-8 |
````

Now:

````text
| §15 keys | S-7, KMS-1, T13 (c), BK-1, BK-8, BK-11 |
````

### 1.51.12 Appendix B C-4.2-5

Was:

````text
| C-4.2-4 | Unauthenticated or wrongly authenticated connection gets `unauthenticated` and nothing else | AUTH-1 | covered |  |

````

Now:

````text
| C-4.2-4 | Unauthenticated or wrongly authenticated connection gets `unauthenticated` and nothing else | AUTH-1 | covered |  |
| C-4.2-5 | The server key keys credential hashes and opaque tokens, is held in the KMS and never leaves the instance (no archive, export, log or record) | BK-11 (scan) | covered | added for D4 0.49 (D-173) |

````

### 1.51.13 Appendix B C-14.7

Was:

````text
| C-14.6-8 | Visibility checks run before `scope_contained`; unreadable and absent targets are indistinguishable | BK-4 | covered | added for D4 0.43 (F-D442-06) |

````

Now:

````text
| C-14.6-8 | Visibility checks run before `scope_contained`; unreadable and absent targets are indistinguishable | BK-4 | covered | added for D4 0.43 (F-D442-06) |
| C-14.7-1 | Every archive restore replaces the credentials of the owner and of every service principal, under a new server key, during the load; identities, attributions, permissions and grants unchanged | BK-11 (a), (b) | covered | added for D4 0.49 (D-173) |
| C-14.7-2 | Over a live instance, the live owner's re-authenticated confirmation is also needed | BK-11 (e) | covered | added for D4 0.49 |
| C-14.7-3 | New secrets go where `upms init` puts them, mode 0600, first under pending names; renamed only when the load completes, before step 2's prompts | BK-11 (a), (c), scan | covered | added for D4 0.49 |
| C-14.7-4 | An interrupted load's pending files replace nothing and are removed by the next restore; start-up completes the renames before authenticating | BK-11 (c), (d) | covered | added for D4 0.49 |
| C-14.7-5 | Old credentials and earlier opaque tokens no longer authenticate; sessions follow §14.6 after an unproven restore and are kept after a proven one | BK-11 (a), (b) | covered | added for D4 0.49 |
| C-14.7-6 | `credentials_replaced` in the restore record and `restore` log entry names the time and every principal, never a secret or hash; the restore line states it | BK-11 | covered | added for D4 0.49 |
| C-14.7-7 | A restore of a later archive replaces the credentials again | BK-11 (f) | covered | added for D4 0.49 |
| C-14.7-8 | The owner's re-authenticated direct entry of §§14.4 and 14.6 authenticates with the new owner credential | BK-11 (a) | covered | added for D4 0.49 |

````

### 1.51.14 Appendix B C-15-16

Was:

````text
| C-15-15 | New recovery key pair applies to later archives only | BK-8 | covered | added for D4 0.42 |

````

Now:

````text
| C-15-15 | New recovery key pair applies to later archives only | BK-8 | covered | added for D4 0.42 |
| C-15-16 | The server key is KMS recovery state for the replica and corruption fault classes, and never leaves the machine without the replica | BK-11 (scan); T13 (c) for the replica class | partial | added for D4 0.49: no case restores the server key through a replica or corruption restore and authenticates an earlier credential; those fault classes are outside the pilot's archive mode (profile 0.58 §3.5) |

````
