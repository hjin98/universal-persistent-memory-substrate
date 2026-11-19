# UPMS Pilot Profile Binding, Change Map (Candidate 0.57 → 0.58)

18 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.58 follows Astra's review of 0.57 (`UPMS_Pilot_Profile_Binding_0_57_Astra_Review.md`, NO-PASS). **F-P057-01:** P-15 now compares the refresh token of **both** copies with the starting value, so a replacement in either exchange is a Fail. **F-P057-02:** the outcomes are mutually exclusive by precedence (Fail, then Inconclusive, then Pass), and recovery is separated from the verdict: after a Fail or Inconclusive outcome both copies are kept until the owner restores access, by a configuration that still lists or by signing in again, with no rerun before that; no copy is prescribed as the recovery source. **F-P057-03:** the historical parents distinguish core 6.21 (to 0.10) from core 6.25 (0.11 to 0.47). No binding changes. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_57.md` | `2b715f4dfac8c34e4076afaffdb2d113ac1fc4d4349fb5130bc410d4df172a19` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` |

## Edits

### 0.58.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.57
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.58
````

### 0.58.2 kind

Was:

````text
revision 0.57 follows Astra's review of 0.56 (`UPMS_Pilot_Profile_Binding_0_56_Astra_Review.md`, NO-PASS): P-15's oracle (F-P056-01), the repoint limit (F-P056-02) and this header (F-P056-03). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_57_Change_History.md`.
````

Now:

````text
revision 0.57 followed Astra's review of 0.56 (`UPMS_Pilot_Profile_Binding_0_56_Astra_Review.md`, NO-PASS): P-15's oracle (F-P056-01), the repoint limit (F-P056-02) and this header (F-P056-03); revision 0.58 follows Astra's review of 0.57 (`UPMS_Pilot_Profile_Binding_0_57_Astra_Review.md`, NO-PASS): P-15's oracle and recovery (F-P057-01, F-P057-02) and the historical parents (F-P057-03). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_58_Change_History.md`.
````

### 0.58.3 historical parents

Was:

````text
**Historical:** revisions up to 0.47 were bound to core 6.25 with the retrieval-and-scale annex of 6.21, R15 and R17, and to D1 1.20; section references in rows those revisions wrote cite core 6.25 or annex 6.21 and are not renumbered to core 6.29 here.
````

Now:

````text
**Historical:** earlier revisions named earlier parents, each in its own header: core 6.21 up to revision 0.10, and core 6.25 with the retrieval-and-scale annex of 6.21, R15 and R17 from revision 0.11 to 0.47. Section references in rows those revisions wrote cite those texts and are not renumbered to core 6.29 here.
````

### 0.58.4 P-15

Was:

````text
| P-15 Refresh token under the per-run copy (archive mode) | Whether the bound provider, through the bound rclone build, replaces or invalidates a refresh token when rclone uses it; reading I-38's per-run copy of the rclone configuration assumes the original's refresh token stays usable (D-172) | (1) Record a digest of the owner's configuration; make two private copies, **A** and **B**, as the archive writer does, and set the access-token expiry in both in the past. (2) With A, run an rclone listing of the bound remote with `--config` and the writer's environment (`PATH` only). (3) With B, which still holds the original refresh token, run the same listing. (4) Check that the original's digest is unchanged throughout. A script reads the token fields and reports only credential-free outcomes: for each copy, whether the listing succeeded, whether a new access token with a future expiry was **written back** to the copy (the refresh happened and was persisted), and whether A's refresh token is *equal* or *different* from the original's. It prints no token. The owner runs it, or the author runs it after its error handling, output and cleanup are reviewed. The result names the rclone version, the remote, the date and the time | **Pass:** both listings succeed, both copies show a refresh written back, A's refresh token equals the original's, and the original's digest is unchanged: the original refresh token stayed usable after a refresh, for this rclone build, provider account and date only. **Inconclusive:** a listing, refresh, write-back, parse or comparison fails, or the original changed; nothing is concluded, and the probe is run again. **Fail:** A's refresh token differs, or B's listing is refused after A's refresh; then A is kept private, unchanged, until the owner writes its token back to the configuration, and the refreshed token must be written back by UPMS (a D4 repair) before deployment relies on archives |
````

Now:

````text
| P-15 Refresh token under the per-run copy (archive mode) | Whether the bound provider, through the bound rclone build, replaced the refresh token in the exchanges this probe makes; reading I-38's per-run copy of the rclone configuration assumes the original's refresh token stays usable (D-172) | (1) Inside the script, record the original's digest and its refresh token's starting value R0. Make two private copies, **A** and **B**, as the archive writer does, and set the access-token expiry in both in the past. (2) List the bound remote with A, then with B, each with `--config` and the writer's environment (`PATH` only), so R0 is exchanged twice. (3) Reread both copies and the original. The script prints only credential-free outcomes: for each copy, whether its listing succeeded, whether a new access token with a future expiry was written back, and whether its refresh token still equals R0; and whether the original is unchanged. It prints no token and no subprocess output that could hold one. The owner runs it, or the author runs it after its error handling, output and cleanup are reviewed. The result names the rclone version, the remote, the date and the time | Exactly one outcome, in this order of precedence. **Fail:** either copy's refresh token differs from R0 (a replacement was observed). **Inconclusive:** otherwise, if any listing, write-back, parse or comparison failed, or the original changed. **Pass:** otherwise: both listings succeeded, both copies show a refresh written back with R0 unchanged, and the original is unchanged; no replacement was observed in the two exchanges and R0 was reused after a refresh, for this rclone build, provider account and date only. **Recovery:** after a Fail or Inconclusive outcome the original may no longer work, and a copy may not hold a usable replacement (a failed write-back is only logged by rclone). Both copies are kept private and unchanged until the owner restores access, by checking which configuration still lists or by signing in again with `rclone config reconnect`; they are then deleted, as they are after a Pass. No rerun before that. A Fail also requires UPMS to write a refreshed token back (a D4 repair) before deployment relies on archives |
````

### 0.58.5 coverage

Was:

````text
- **Read directly for revision 0.57:** Astra's review of 0.56; the ratification records of core 6.29, D2 1.11 and D1 1.22. Rclone's token handling is taken from that review (rclone v1.76.0 `lib/oauthutil` and `fs/config`), not read by the author.
````

Now:

````text
- **Read directly for revision 0.57:** Astra's review of 0.56; the ratification records of core 6.29, D2 1.11 and D1 1.22. Rclone's token handling is taken from that review (rclone v1.76.0 `lib/oauthutil` and `fs/config`), not read by the author.
- **Read directly for revision 0.58:** Astra's review of 0.57, whose account of rclone's token handling is again taken, not read.
````
