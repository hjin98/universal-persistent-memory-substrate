# UPMS increment 16c · P94 implementation report

27 December 2026 · SSDP 7.2.1 · Candidate for Claude review. Verified the six text hashes in D-242, D-243 and D-244, including Amendment 1 draft 6 with all eight points and choice 6(a).

- **F-CK-01 · Same secondary.** The baseline reported retained mirror ciphertext as removed. Disabling preserves existing surface evidence. Re-enabling revisits potentially unmirrored batches. Verified mirror purge and standby replay establish their respective exits.
- **F-CK-02.** Drop opened bytes and end custody before sealed staging. Commit rechecks source rights, tags and state. Both barrier wait paths were traced. Capture unwinds its turn and disk reservation on yield. Coordination exits its reader and yields before reserving disk.
- **F-CK-03.** Use the five core §12.7 rows with saved time, cut and dated looks. Status, backup status, CLI settings and live and stopped restore previews share the statement. Manifests validate row identity.
- **F-CK-04 · Must by test.** Baseline status reported a destroyed key despite recorded unknown backup-work custody. Status checks that surface first. Live purge clears its old failure reason. The custody sweep records its current reason.

**Open · F-CK-01 · SERIOUS CHALLENGE for D3/D4.** In a fixture-only substitution, the second mirror's proof was credited to the first, which still held ciphertext. The settings carry no durable identity for the previous target. Proposed D4 §§12.6 and 14.5 wording follows. “Bind each listed secondary copy and its exit evidence to its secondary identity. Rebinding leaves the former secondary's copies listed until purge is verified there or the owner attests to their destruction. Proof for the replacement establishes only its own surfaces.” Any exits mislabeled by the old build need separate reconciliation.

**Source diff.** `purge.py` +27/−9, `capture.py` +15/−4, `deletion.py` +2/−2, `backup.py` +10/−8. Total +54/−23. No schema step or contract edit.

**Evidence and variants.** CK baselines used two mirror cases, twelve rendering races (three removal kinds × source or other note × reader or no reader), two protection rows and one added recorded-custody witness. All six reader-held removals missed the deadline. Their repaired reruns acknowledged in 0.13–0.33 s and refused every rendering of a removed source. New coverage adds four same-secondary transitions, one replacement probe, tag and grant revocation, and all five protection rows.

**Runs.** Whole modules passed for backup (148), archive operations (43), lifecycle (36), backup policy/work (89) and capture/deletion (128). All six path-blocked methods from the 100-test replica run passed on retry with physical work directories and short socket addresses.

`test_increment16c6c_db` passed 84/85. Its precommit RETRY-1 coordination identity assertion also failed on the original source. P90's 16 cases passed. Its W-4 wrapper exited nonzero on both builds for the synthetic kit display on stderr.

**Faults.** All 11 `p94_` faults failed at their intended assertions. The registry check found zero invalid anchors across 4,733 definitions. Final test and fault logs are in `scratch/logs/`.

**Null envelope and tensions.** Disposable fixtures and recorded-state witnesses. Production, capacity, full-window V-16, actual target replacement and historical exit repair were outside the run. Searched D1 1.22, D2 1.18 and semantic history by keyword and checked completion and protection tensions against D-244 point 7. Found no open D1/D2 tension bearing on P94. Full D1/D2 reading and independent review were outside this pass. No agents were started.
