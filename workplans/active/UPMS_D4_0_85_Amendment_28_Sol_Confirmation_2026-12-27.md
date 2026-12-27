# Amendment 28, draft 4 · Sol confirmation

**NO-PASS.** Draft 4 SHA-256 `25029c3dedfc1e5ceba502862d27c4dfdb3695ca220bb519aa289bd764ba3d34`.

**Serious challenge · point 3, Code.** The new §18 condition is necessary, and `daemon.py:1540–1553` checks it for gate refusals. Removing the corresponding Code direction leaves a gap for `backup_config_set`. With the supplied merged `_answer` change, a known configuration result reaches accounting while the gate remains closed. The transaction checks the standby and the cached `kms_ready` flag. A current observation can already show that the secondary keys are unavailable (`logged.py:818–853`, `replica.py:139–145, 196–199, 213–249`). Replay a known result with the standby ready and that observation in force to distinguish the paths.

Replace “Limit it to the two restore replies.” with the following.

> Keep the bypass limited to `restore_acknowledge` and `restore_attest_continuity`. While the gate stays closed, attempt a required reply entry, including for backup configuration, only if a current observation proves both the standby and the keys ready. If that proof is missing, send only `release_unavailable` and the protocol reply identifier.

The other edits pass. §13.1 preserves authorized fields and ties captured-turn accounting to the owner’s session. W-68 can distinguish an attributable turn from `session_open` during blocked step 3. The four missing-file checks and two refusal exemptions have distinct code paths. The separate yes changes core §4.3.

No tests ran. No realized results, variants or D1/D2 judgments were involved.
