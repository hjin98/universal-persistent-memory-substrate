# UPMS Pilot Profile Binding, Change Map (Candidate 0.56 → 0.57)

18 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.57 follows Astra's review of 0.56 (`UPMS_Pilot_Profile_Binding_0_56_Astra_Review.md`, NO-PASS). **F-P056-01** (blocking): P-15 could pass after a rotated refresh token was lost, if the copy's write-back failed and the original's cached access token served the last listing; P-15 now uses two copies with expired access tokens, requires each refresh to be written back, forces an exchange with the original refresh token after the first refresh, and separates pass, inconclusive and fail. **F-P056-02**: the repoint limit keeps the on/off-machine distinction of reading I-37. **F-P056-03**: the header names the current parents and the revision's date, and says each **Decided** row carries the decision it cites. No binding changes. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_56.md` | `1c0d08bbe7af3b4e897ff7faed26e607b15090b085b00c2efc381f6c1ca01e60` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_57.md` | `2b715f4dfac8c34e4076afaffdb2d113ac1fc4d4349fb5130bc410d4df172a19` |

## Edits

### 0.57.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.56
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.57
````

### 0.57.2 kind

Was:

````text
revision 0.56 records D-168 to D-172 (`UPMS_Owner_Decisions_Increment_5_Limits_2026-11-18.md`): the exclusive folder, decided for the cloud and the local target, the pilot's backup claim limits, and probe P-15. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_56_Change_History.md`.
````

Now:

````text
revision 0.56 recorded D-168 to D-172 (`UPMS_Owner_Decisions_Increment_5_Limits_2026-11-18.md`): the exclusive folder, decided for the cloud and the local target, the pilot's backup claim limits, and probe P-15; revision 0.57 follows Astra's review of 0.56 (`UPMS_Pilot_Profile_Binding_0_56_Astra_Review.md`, NO-PASS): P-15's oracle (F-P056-01), the repoint limit (F-P056-02) and this header (F-P056-03). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_57_Change_History.md`.
````

### 0.57.3 date

Was:

````text
**Date:** 15 November 2026
````

Now:

````text
**Date:** 18 November 2026
````

### 0.57.4 status

Was:

````text
**Status:** PROPOSED. Not accepted, not ratified. It binds nothing until the product owner accepts it after independent review. Rows marked **OWNER** are choices only the owner can make; rows marked **Decided (D-n)** carry the owner's decision of 6 November 2026 ("I accept all. Proceed.") and say what it still leaves open; every other choice is the author's proposal under the owner's delegation, which authorizes proposal work, not acceptance.
````

Now:

````text
**Status:** PROPOSED. Not accepted, not ratified. It binds nothing until the product owner accepts it after independent review. Rows marked **OWNER** are choices only the owner can make; rows marked **Decided (D-n)** carry the owner decision they cite, each in its own record (D-125 to D-130 of 6 November 2026, "I accept all. Proceed."; later decisions on their own dates), and say what it still leaves open; every other choice is the author's proposal under the owner's delegation, which authorizes proposal work, not acceptance.
````

### 0.57.5 parents

Was:

````text
**Parents (accepted-current):** core 6.25 §§10.4, 14, 16, 18.1 with the retrieval-and-scale annex of 6.21, R15 and R17, and D2 1.11 (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`); D1 1.20 (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); owner decisions D-121 to D-137; for revision 0.48, core candidate 6.29 §§12.7, 14.2, 16 with annex 6.28 (technical PASS, not yet ratified) and D-163 and D-164 (`UPMS_Owner_Decisions_Optional_Backup_2026-11-15.md`).
````

Now:

````text
**Parents (accepted-current):** core 6.29 with the retrieval-and-scale annex of 6.28, the anonymous-review annex 6.7 and the other annexes core 6.29 names as unchanged parts of it, D4 0.48 and evidence 1.50 (`UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md`); D2 1.11 (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`); D1 1.22 (`UPMS_Owner_Ratification_D1_1_22_2026-11-09.md`); owner decisions D-121 to D-137 and D-163 to D-172. **Historical:** revisions up to 0.47 were bound to core 6.25 with the retrieval-and-scale annex of 6.21, R15 and R17, and to D1 1.20; section references in rows those revisions wrote cite core 6.25 or annex 6.21 and are not renumbered to core 6.29 here.
````

### 0.57.6 repoint limit

Was:

````text
a remote repointed between runs to another provider account, folder or local directory, which is not detected;
````

Now:

````text
a remote repointed between runs from one provider account or folder to another, or from one local directory to another, which is not detected (a repoint that changes whether the place is on this machine is refused, `target_rebound`, when a copy that may exist records the earlier classification);
````

### 0.57.7 P-15

Was:

````text
| P-15 Refresh token under the per-run copy (archive mode) | Whether the bound provider replaces a refresh token when rclone uses it; reading I-38's per-run copy of the rclone configuration assumes it does not (D-172) | Copy the owner's configuration as the archive writer does; force an access-token refresh through the copy (an rclone listing with the copy's access-token expiry set in the past); compare the copy's refresh token with the original's through a script that reports only *equal* or *different* and prints neither; then run an rclone listing with the original. The owner runs it, or the author runs the script without reading the configuration | The refresh token is unchanged and the original still works: I-38's assumption holds for the bound provider. If it changed, the refreshed token must be written back to the owner's configuration, a D4 repair, before deployment relies on archives |
````

Now:

````text
| P-15 Refresh token under the per-run copy (archive mode) | Whether the bound provider, through the bound rclone build, replaces or invalidates a refresh token when rclone uses it; reading I-38's per-run copy of the rclone configuration assumes the original's refresh token stays usable (D-172) | (1) Record a digest of the owner's configuration; make two private copies, **A** and **B**, as the archive writer does, and set the access-token expiry in both in the past. (2) With A, run an rclone listing of the bound remote with `--config` and the writer's environment (`PATH` only). (3) With B, which still holds the original refresh token, run the same listing. (4) Check that the original's digest is unchanged throughout. A script reads the token fields and reports only credential-free outcomes: for each copy, whether the listing succeeded, whether a new access token with a future expiry was **written back** to the copy (the refresh happened and was persisted), and whether A's refresh token is *equal* or *different* from the original's. It prints no token. The owner runs it, or the author runs it after its error handling, output and cleanup are reviewed. The result names the rclone version, the remote, the date and the time | **Pass:** both listings succeed, both copies show a refresh written back, A's refresh token equals the original's, and the original's digest is unchanged: the original refresh token stayed usable after a refresh, for this rclone build, provider account and date only. **Inconclusive:** a listing, refresh, write-back, parse or comparison fails, or the original changed; nothing is concluded, and the probe is run again. **Fail:** A's refresh token differs, or B's listing is refused after A's refresh; then A is kept private, unchanged, until the owner writes its token back to the configuration, and the refreshed token must be written back by UPMS (a D4 repair) before deployment relies on archives |
````

### 0.57.8 coverage

Was:

````text
- **Read directly for revision 0.56:** the record of D-168 to D-172 and readings I-20, I-21, I-31, I-33 and I-36 to I-38 of `src/upms/README.md` at commit `3d74ec5`.
````

Now:

````text
- **Read directly for revision 0.56:** the record of D-168 to D-172 and readings I-20, I-21, I-31, I-33 and I-36 to I-38 of `src/upms/README.md` at commit `3d74ec5`.
- **Read directly for revision 0.57:** Astra's review of 0.56; the ratification records of core 6.29, D2 1.11 and D1 1.22. Rclone's token handling is taken from that review (rclone v1.76.0 `lib/oauthutil` and `fs/config`), not read by the author.
````
