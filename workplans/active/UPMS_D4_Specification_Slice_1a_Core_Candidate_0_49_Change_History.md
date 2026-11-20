# UPMS D4 Specification, Change Map (Candidate 0.48 → 0.49)

20 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.49 specifies credential replacement on restore (new §14.7), authorized by the recovery kit under owner decision D-173, in answer to Astra's SERIOUS CHALLENGE SC-R6A-01. The server key is named in §4.2, kept out of archives (§14.5 step 3) and listed as KMS recovery state (§15); the restore record, its log entry, step 1 and the restore line follow. Reading R-26 states why the kit is the authorization. The parents name D1 1.22, the ratified core 6.29 and profile 0.58, and D-173; the bound texts are profile 0.58 and evidence 1.51. No other rule changes. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_49.md` | `03032d80936b74dff2cf67c13075e4927e1cd49327648ce5388b45b801a8f11b` |

## Edits

### 0.49.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.48
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.49
````

### 0.49.2 kind

Was:

````text
**Revision 0.48** changes no rule; it names evidence 1.50 and profile 0.54. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48_Change_History.md`.
````

Now:

````text
**Revision 0.48** changes no rule; it names evidence 1.50 and profile 0.54. **Revision 0.49** specifies how a restore replaces credentials, authorized by the recovery kit (§14.7; D-173), answering Astra's SERIOUS CHALLENGE SC-R6A-01 (`UPMS_Slice_1a_Core_Increment_6_Astra_Review.md`), and names D1 1.22, profile 0.58 and evidence 1.51. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_49_Change_History.md`.
````

### 0.49.3 date

Was:

````text
**Date:** 15 November 2026
````

Now:

````text
**Date:** 20 November 2026
````

### 0.49.4 author

Was:

````text
realizing D-163 and D-164. No subagents were used.
````

Now:

````text
realizing D-163 and D-164; revision 0.49 after the owner's answer "(b) Kit replaces credentials" (20 November 2026), recorded as D-173. No subagents were used.
````

### 0.49.5 parents, D1

Was:

````text
**Parents (accepted-current):** D1 1.20 (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`);
````

Now:

````text
**Parents (accepted-current):** D1 1.22 (`UPMS_Owner_Ratification_D1_1_22_2026-11-09.md`), which changed only F-39's retrieval clause of D1 1.20 (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`);
````

### 0.49.6 parents, revision 0.49

Was:

````text
and D-163 and D-164 (`UPMS_Owner_Decisions_Optional_Backup_2026-11-15.md`).
**Bound with:**
````

Now:

````text
and D-163 and D-164 (`UPMS_Owner_Decisions_Optional_Backup_2026-11-15.md`). Core 6.29 and annex 6.28 have since been ratified (`UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md`), and profile 0.58 too (`UPMS_Owner_Ratification_Pilot_Profile_0_58_2026-11-18.md`). **For revision 0.49:** D-173 (`UPMS_Owner_Decision_Credential_Recovery_2026-11-20.md`).
**Bound with:**
````

### 0.49.7 bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_54.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_58.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_51.md` (the acceptance evidence). The three surfaces D1 1.22 §11 marks
````

### 0.49.8 how to read

Was:

````text
"D2 §n" D2 1.11, "D1" D1 1.20.
````

Now:

````text
"D2 §n" D2 1.11, "D1" D1 1.22.
````

### 0.49.9 §4.2 server key

Was:

````text
- Service principals authenticate with their own secrets, provisioned by `upms init`.

````

Now:

````text
- Service principals authenticate with their own secrets, provisioned by `upms init`.
- The **server key** that keys these hashes and the opaque tokens (§5.1) is a 256-bit secret in the KMS. It never leaves the instance: no archive, export, log or record holds it, and a restore into an instance without it replaces every credential (§14.7; D-173).

````

### 0.49.10 §5.2 restore_record

Was:

````text
`missing_references[]`, `unresolved_entries[]` (the positions of the operation entries the restore left unresolved, SC-D446-01) | §14.4 |
````

Now:

````text
`missing_references[]`, `unresolved_entries[]` (the positions of the operation entries the restore left unresolved, SC-D446-01), `credentials_replaced?` (the time and the principal identities whose credentials were replaced, never a secret or a hash; D-173) | §14.4, §14.7 |
````

### 0.49.11 §14.1 restore entry

Was:

````text
| `restore` | Restore record identity, positions, `proof`, and the positions of the operation entries it left unresolved |
````

Now:

````text
| `restore` | Restore record identity, positions, `proof`, the positions of the operation entries it left unresolved, and `credentials_replaced` when §14.7 ran |
````

### 0.49.12 §14.4 step 1

Was:

````text
   - Load the database part, the payloads and the keys into a fresh instance. The recovery private key is used for this restore only and is never stored.

````

Now:

````text
   - Load the database part, the payloads and the keys into a fresh instance. The recovery private key is used for this restore only and is never stored.
   - Replace every credential, authorized by the kit (§14.7).

````

### 0.49.13 §14.4 step 4

Was:

````text
the restore line reads "records committed after ⟨archive time⟩ may be missing, including deletions, restrictive controls and objections (restore ⟨id⟩)".
````

Now:

````text
the restore line reads "records committed after ⟨archive time⟩ may be missing, including deletions, restrictive controls and objections (restore ⟨id⟩)". After a credential replacement it adds "credentials replaced at ⟨t⟩; earlier owner and service credentials no longer authenticate" (§14.7).
````

### 0.49.14 §14.5 step 3

Was:

````text
the archive signing private key (§15) and the key inventory at `c`, all wrapped under the archive's content key. A restored instance therefore signs later archives with the same key, and the owner's kit stays valid.
````

Now:

````text
the archive signing private key (§15) and the key inventory at `c`, all wrapped under the archive's content key. A restored instance therefore signs later archives with the same key, and the owner's kit stays valid. The server key (§4.2) is never exported, and the principals' keyed hashes in the database part verify nothing without it (§14.7).
````

### 0.49.15 §14.7 new

Was:

````text
- It does not resolve any `restore_unresolved` scope of §14.4, which stays contained by that rule (D-150).


## 15. Keys and encryption
````

Now:

````text
- It does not resolve any `restore_unresolved` scope of §14.4, which stays contained by that rule (D-150).

### 14.7 Credential replacement on restore (Contract; D-173)

The server key (§4.2) never leaves the instance, so an instance restored without it cannot verify any restored credential. Such a restore replaces every credential, authorized by the recovery kit.

- **Authorization.** Holding the kit is the authorization. By step 1 of §14.4 the restore has verified the archive against the kit's signing public key and decrypted it with the kit's recovery private key. Whoever holds these can read every record the archive holds and is inside the trusted-operator boundary (§14.5, "What an archive gives its holder"; core 6.29 §12.7), so issuing that holder the restored instance's owner credential discloses nothing the kit does not. Over a live instance, the live owner's confirmation of §14.4 step 1, by re-authenticated direct entry with the live credential, is needed as well.
- **When.** Every archive restore. A replica promotion or a corruption restore restores the KMS state, the server key included (§15), and keeps the credentials; one that cannot restore the server key replaces them as an archive restore does.
- **What is replaced.** While the load of §14.4 step 1 is in progress, before the instance leaves its loading state:
  - a new server key is generated in the restored instance's KMS;
  - a new 256-bit random secret is generated for the owner and for every service principal (§4.1), and each principal's stored keyed hash is replaced by its new secret's hash under the new key.

  Principal identities, attributions, permission revisions and session grants are unchanged.
- **Where the secrets go.** Each new secret goes where `upms init` puts it (§4.2): the owner's to the credential file of mode 0600 in the owner's UPMS configuration directory, each service principal's to its provisioned place. Each is first written, durably and with the same mode, under a pending name that carries the restore identity. The pending files replace the current ones, each by one atomic rename, when the load completes and before any prompt of §14.4 step 2. A restore interrupted before its load completes is never served (§14.4) and is run again into a fresh instance; its pending files never replace anything and are removed by the next restore. If the process stops after the load completes and before every rename, the restored instance's start-up completes the renames of its own restore before it authenticates any connection.
- **Invalidation.** The old hashes are overwritten and the old server key is absent. No earlier owner or service credential authenticates the restored instance (`unauthenticated`, §4.2), and every opaque token issued before the restore fails authentication and is rejected (§5.1). Sessions follow §14.6 after an unproven restore. After a proven restore they are kept, and a transmitter resumes one only after it authenticates with its new secret. Over a live instance, the live instance's credentials stop authenticating at the renames, since the restored instance replaces it.
- **Record.** The restore record's `credentials_replaced` and its `restore` log entry name the time and every principal identity replaced. No secret and no hash is recorded, logged or shown. The restore line states the replacement (§14.4 step 4).
- **Later archives** carry the new hashes and still no server key, and a restore of one replaces the credentials again.
- **What it establishes.** The owner's re-authenticated direct entry that §§14.4 and 14.6 require (acknowledgment, attestation, resolution, review) authenticates with the new owner credential. The new secrets go to the operating-system account that runs the restore; an owner without that account's access gets none.


## 15. Keys and encryption
````

### 0.49.16 §15 KMS state

Was:

````text
The KMS state that unwrapping depends on (scope keys and their versions) and the recovery-log key are themselves recovery state:
````

Now:

````text
The KMS state that unwrapping depends on (scope keys and their versions), the recovery-log key and the server key (§4.2) are themselves recovery state:
````

### 0.49.17 §15 local key store

Was:

````text
Without the replica, the KMS is the local key store (profile §3.6), and its keys leave this machine only inside archives (§14.5).
````

Now:

````text
Without the replica, the KMS is the local key store (profile §3.6), and its keys leave this machine only inside archives (§14.5), except the server key, which never leaves it (§14.7).
````

### 0.49.18 §21 D1 1.22

Was:

````text
marked beyond the requested deliverable by D1 1.20 §11:
````

Now:

````text
marked beyond the requested deliverable by D1 1.22 §11:
````

### 0.49.19 §24 R-26

Was:

````text
| R-11 | Core §12.4's
````

Now:

````text
| R-26 | The recovery kit authorizes replacing every credential on an archive restore; the server key is never archived (§14.7) | D-173. The kit already lets its holder read and forge everything the archive holds (§14.5), so it is the strongest authorization a restored instance can check; archiving the server key would add a secret to every target without authorizing anyone the kit does not | An identity provider outside the instance (core §7.3), which would authenticate the owner after a restore without a new secret; a deployment in which the kit holder is not to become the owner |
| R-11 | Core §12.4's
````

### 0.49.20 Appendix A, revision 0.49

Was:

````text
annex 6.28 R11 and R12; the three Astra reviews of core 6.27 to 6.29; the research notes of the D-163 record (rclone, provider retention).

````

Now:

````text
annex 6.28 R11 and R12; the three Astra reviews of core 6.27 to 6.29; the research notes of the D-163 record (rclone, provider retention).
- **Read directly for revision 0.49:** D-173; core 6.29 §§12.4 and 12.7, and its identity and trust-boundary passages (§§7.3, 7.8) as found by a search for credentials and authentication; profile 0.58 §§3.6, 6; Astra's six increment-6 reviews (SC-R6A-01); the increment-6 implementation (`src/upms/bootstrap.py`, `authz.py`, `restore.py`); the full P-13 evidence record (`UPMS_Gate0_Probe_P13_Full_2026-11-20.md`), as documentary evidence that the restore runs at the envelope with trusted-caller inputs, not as evidence for §14.7.

````
