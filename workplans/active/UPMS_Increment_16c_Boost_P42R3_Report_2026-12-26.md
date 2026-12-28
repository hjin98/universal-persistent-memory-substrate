# P42R3 replica protection and checks under steady work

SSDP 7.2.1 · D4 implementation · 26 December 2026. The starting tree contains merged P42R2, P43R and P44. The Claude NO-PASS review has SHA-256 `b4091f57952cdb5cf5ee99c3ab7cb0f90d2b17d744b9169aed80d70e232d230d` and its probe has SHA-256 `968609ce066a82cd58b449f0a899727d76ea980e97b64c1dcbe3d09967517201`. Authority is core 6.34 §12.7, D4 0.85 and evidence 1.89 with Amendments 1–10, 12 and 13. Product Python grew by 44 lines net (128 added, 84 removed).

## Judgments and repairs

- **F-RP42R2-01 and -06.** Core §12.7, D4 §14.5 and R-10, and BK-6 require the replica row after a complete check and the applicable weaker row when that evidence ends. P42R2's permanent unknown row and healthy-case warning contradicted BK-6. The eligible check now supplies the replica row and completion time. Disable or rebinding, incomplete checks, and failed worker or live core checks end the claim. Startup, replay, configuration and KMS readiness, log conflict, and an unsent or unsettled log suppress it. The archive only uses observations within its cut. Readers still accept legacy P42R2 manifest fields.
- **F-RP42R2-02.** D4 §§8.2, 12.6, 14.2–14.5 and C-14.5-3 allow work during a check. A check that starts at canonical position H verifies surviving live references and completed purge residue through H, standby replay through H, a separately sampled authenticated log prefix, and secondary KMS state. Later acknowledgements carry their own durability and later unacknowledged changes are outside that proof. A reference that disappears during the walk is excused only if it has lost liveness. Tombstone fences keep it from being renamed. A purge completing after H still needs its own custody evidence. A disabled copy stays listed until its purge position is covered and its absence is verified, or the existing owner-attestation rule applies. The first verified marker for a disable records H + 1 as the first position beyond the checked cut. A generation change discards the old proof.
- **F-RP42R2-04.** Valid lock-cost finding. The resync path finds residue outside the commit lock, then rechecks the generation and removes only those units with a separate lock hold per batch of at most 32. Filesystem stalls can still lengthen one hold.
- **F-RP42R2-05.** Valid implementation finding. Each payload failure leaves that payload queued and gives the remaining texts their turn. A round with work still queued waits 30 seconds before retrying. The interval is a local implementation choice.

F-RP42R2-03 remains with the separate implementation piece. Amendments 11 and 14–21 remain outside this implementation. Earlier F-B39-06 and -08 remain open. The healthy BK-6, archive, and advancing-position assertions now follow the accepted contract. The former unknown-row and exact-head mutants were retired. Their replacements exercise failed-evidence invalidation, steady-work progress and the deletion custody bound. The remote archive rotation case has corrected expectations and remains unrun because it uses rclone configuration. The local archive round trip was exercised.

## Evidence

- Five regression selections failed on the starting tree. The supplied steady-work probe recorded zero observations and zero custody checks in six busy passes, then recorded both in two quiet passes (`baseline.log`, `baseline-core.log`, `reviewer-probe.log`).
- 39 final storage, purge, archive and publication controls passed. 30 replica controls and 50 adjacent capture, replay and log controls also passed. These counts include overlapping selections. PostgreSQL and the log-copy endpoint ran over Unix sockets (`final-control.log`, `replica.log`, `adjacent.log`).
- Ten new mutants and six re-anchored mutants failed their intended tests (`mutants-a.log`, `mutants-b.log`). The catalogue has 3,237 definitions and zero invalid anchors (`anchors.log`).

Material findings from inspection and tools include the P42R2/BK-6 conflict and the exact standby-head and whole-log comparisons inside the core check. Under concurrent work those comparisons could lose a valid lower-bound proof even after the daemon's outer equality was removed. A detected live failure also retires eligible evidence for L0 and archives. No agents ran. I produced, ran and reviewed realized synthetic PostgreSQL, filesystem, standby, log, archive and fault-injection results. The null envelope excludes owner data, real remote or KMS faults, power-loss persistence, scale or latency qualification, full-suite execution and gate evidence. I evaluated 18 code variants by lineage. These were the merged starting tree, P42R3 and 16 single-fault descendants of P42R3. Ten descendants used new edits and six exercised re-anchored catalogue entries.

I searched hash-bound D1 1.22 F-43–F-46 and F-49/F-50, D2 1.18 §§3–4, 9.4 and 10.8, W22 r2, W26, semantic history, the owner records and the P34R, P37R3 and P42R2 reports. I found the recorded F-B33-07 offer-coverage tension, F-W26-01 deletion markers, F-B21-02/F-P34R-1 analyzer omissions, and the recorded resolutions SC-16C8C-01/F-080-01, F-A4-14 and SC-D205-R3-01. F-D207-R3-01 is editorial residue. No new D1 or D2 tension governs this piece. External issues, private decisions and exhaustive predecessor-branch records could not be reached.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `d6c15208cbd9f6dded47cbe2aa6edb0fc0b58343369fda9a056004bf0e5a06a3` |
| `src/upms/archive.py` | `bb5060aa5c0fb21a50a3240bbeed4c9a0a55ff9900b76ead88e73f1e1ee706b9` |
| `src/upms/backup.py` | `940f5e95ba25767f161799719047bf69ac29a7a28ec9e7b4aa96015d03fab7ee` |
| `src/upms/daemon.py` | `e0c6199c4c8749d8c18c2eadd97fd68f8f1c7ba622665626a2bcee3a9b9a7a68` |
| `src/upms/lifecycle.py` | `035c527898d8ffe7b15e78eb961f7a0b26e5134578417ce4f8df6ac1151e2474` |
| `src/upms/mirror.py` | `3895313d1d5fb286511e2b2762da954b5ce2052efb9a5999552e02616d5cc90b` |
| `src/upms/purge.py` | `1530e1bb1c0c55f1167c4671a2f064b8a74b875fe964ab6bc2a5469150b9e255` |
| `src/upms/replica.py` | `5d5e56d7e1de07b19093b42d405953a0e764f54db98575acb900b56923a7e479` |
| `tests/review_mutants.py` | `663c8a21b5985b9bcfb694d18766fd05aa45a54b8edfcd2cfa317601650c50fa` |
| `tests/test_deletion.py` | `fdbb5dfb69b3a9feeade1938c8adf74ac76e811e625dcaf08945d35a08e830dc` |
| `tests/test_replica.py` | `bfa3a4979b25927d4e4970f056a235f418a6f05bd96cce670b9e88c849da80b6` |
| `tests/test_session_capture.py` | `724173df2f61cc4db14d8b89c9edc6ce1da29e72b129686da9aa2c66bcf0414d` |
