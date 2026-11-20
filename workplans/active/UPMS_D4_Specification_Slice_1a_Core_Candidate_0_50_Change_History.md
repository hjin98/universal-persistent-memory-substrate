# UPMS D4 Specification, Change Map (Candidate 0.49 → 0.50)

20 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.50 repairs Astra's NO-PASS of 0.49 (`UPMS_D4_0_49_Evidence_1_51_Astra_Review.md`). **SC-D449-01:** a test restore generates and keeps its server key, secrets and pending files inside its scratch instance and changes no live credential file (§14.7, §14.5); §14.7's scope names corruption restores from an archive. Reading R-26 is bounded to the single-owner built-in directory. The text is bound with profile candidate 0.59 (F-D449-01) and evidence 1.52 (F-D449-02 to 05). No other rule changes. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_49.md` | `03032d80936b74dff2cf67c13075e4927e1cd49327648ce5388b45b801a8f11b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_50.md` | `2179e646ceb45f5a028a585aeb31d393f3075609e22b67b4a33c893890c00b7c` |

## Edits

### 0.50.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.49
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.50
````

### 0.50.2 kind

Was:

````text
and names D1 1.22, profile 0.58 and evidence 1.51. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_49_Change_History.md`.
````

Now:

````text
and names D1 1.22, profile 0.58 and evidence 1.51. **Revision 0.50** repairs Astra's NO-PASS of 0.49 (`UPMS_D4_0_49_Evidence_1_51_Astra_Review.md`): a test restore keeps its credentials inside its scratch instance (SC-D449-01), reading R-26 is bounded to the single-owner directory, and the text names profile 0.59 and evidence 1.52. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_50_Change_History.md`.
````

### 0.50.3 parents, revision 0.50

Was:

````text
**For revision 0.49:** D-173 (`UPMS_Owner_Decision_Credential_Recovery_2026-11-20.md`).
````

Now:

````text
**For revision 0.49:** D-173 (`UPMS_Owner_Decision_Credential_Recovery_2026-11-20.md`). **For revision 0.50:** profile candidate 0.59, which reconciles P-13's comparison with D-173 (F-D449-01); this revision is conditional on its ratification.
````

### 0.50.4 bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_58.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_51.md`
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_59.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_52.md`
````

### 0.50.5 §14.5 test restore

Was:

````text
then deletes the scratch instance. It changes nothing in the live instance and writes no unresolved-copy entry.
````

Now:

````text
then deletes the scratch instance. It changes nothing in the live instance, its credential files included (§14.7), and writes no unresolved-copy entry.
````

### 0.50.6 §14.7 when

Was:

````text
- **When.** Every archive restore. A replica promotion or a corruption restore restores the KMS state, the server key included (§15), and keeps the credentials; one that cannot restore the server key replaces them as an archive restore does.

````

Now:

````text
- **When.** Every archive restore, including a corruption restore made from an archive (§14.3) and a test restore (§14.5), which publishes nothing (below). A replica promotion, or a corruption restore from the base backup and write-ahead logs with the KMS state of its cut, restores the server key (§15) and keeps the credentials; one that cannot restore the server key replaces them as an archive restore does.

````

### 0.50.7 §14.7 where

Was:

````text
- **Where the secrets go.** Each new secret goes where `upms init` puts it (§4.2):
````

Now:

````text
- **Where the secrets go.** For a restore that becomes the owner's instance, each new secret goes where `upms init` puts it (§4.2):
````

### 0.50.8 §14.7 test restore

Was:

````text
the restored instance's start-up completes the renames of its own restore before it authenticates any connection.

````

Now:

````text
the restored instance's start-up completes the renames of its own restore before it authenticates any connection.
- **Test restore.** A test restore (§14.5) generates its server key, its secrets and its pending files only inside its scratch instance's directory. It renames nothing into a provisioned place, changes no live credential file and leaves every live principal authenticating as before. Its secrets are deleted with the scratch instance; those of an interrupted test restore are deleted with its scratch instance by the next test restore.

````

### 0.50.9 §24 R-26 bound

Was:

````text
| An identity provider outside the instance (core §7.3), which would authenticate the owner after a restore without a new secret; a deployment in which the kit holder is not to become the owner |
````

Now:

````text
| An identity provider outside the instance (core §7.3), which would authenticate the owner after a restore without a new secret; more than one human principal, since the reading holds only for this slice's single-owner built-in directory and is no multi-user recovery policy; a deployment in which the kit holder is not to become the owner |
````
