# P42R4 protection during checks

SSDP 7.2.1 · D4 implementation · 26 December 2026. The starting tree contains merged P44, P42R3 and P46. The Claude NO-PASS review has SHA-256 `6bcd434fd9224e00c713098074a9d3182daf9c4f384fc50d09d4f9d06c246031` and the supplied probe has SHA-256 `837b48ba3ca2681b6137c853846281a86516a9434d0f3a05d2462564b422d11c`. Authority is core 6.34 §12.7, D4 0.85 and evidence 1.89 with Amendments 1–10, 12 and 13. Product Python grew by 27 lines net (61 added, 34 removed).

## Judgments and repairs

- **F-RP42R3-01 is valid.** Core §12.7 and BK-6 support the last verified success. Moving the manifest lookup next to the cut still leaves a gap after its clock sample, and it cannot recover evidence for an L0 reader with an earlier request time or a snapshot at an earlier position. Both surfaces now select from one timeline. It keeps changes for the normal archive-pin lifetime and retains the preceding observation. The choice honors the reader's time and canonical position and the existing generation and readiness gates. The archive test completes new checks at `archive.after_snapshot` and checks the earlier observation in the validated manifest.
- **F-RP42R3-02 is valid.** The failure path now uses the same small lock as the evidence timeline. It performs no database, replica or file I/O while holding that lock. A live status still consults its normal core dependencies.
- **F-RP42R3-03 is valid.** D4 §14.2 withholds acknowledgement until durability. An in-flight entry can lag the copy without weakening the claim. The core checks the authenticated acknowledged prefix, allows compatible advances and retains the unsettled-local-log gate. Failed sends, missing acknowledgements and failed checks record an end to the evidence. A check already running when that failure was recorded cannot restore the claim, including the first check of the generation.
- **F-RP42R3-04 is a limit under the last-success rule.** A hanging check can leave the earlier claim in effect. README I-162 names the limit.
- **F-RP42R3-05 is valid as a scheduling limit.** Retry deadlines belong to individual payloads. Workers process fresh queued work on wake-up and retry a failed payload after its 30-second pause. The waiting-round filter is the only interface change in the publication handoff. The separate F-RP42R2-03 queueing repair remains outside this piece.

F-B39-06 remains outside this piece. The merged P46 candidate addresses F-B39-08 separately. Amendments 11 and 14–21 remain outside implementation. The remote archive rotation case requires rclone configuration and remains unrun. The local archive round trip exercised the cut race. Earlier backoff assertions and anchors now exercise per-payload deadlines. Legacy failure and lock mutants follow the relocated checks.

## Evidence

- Five regression selections reproduced their findings on the merged starting tree (`baseline.log`, `baseline-first.log`).
- On the final tree, 65 focused controls and 8 adjacent controls passed with Unix sockets. They covered the archive cut, live replica status, log durability, purge, recovery, resynchronization and publication scheduling (`final-control.log`, `adjacent.log`).
- Seven new mutants and six selected re-anchored mutants failed their intended tests. Two scheduling mutants were repeated after preserving the existing traversal order (`mutants-a.log`, `mutants-b.log`, `mutants-followup.log`). The full catalogue has 3,255 entries and zero invalid anchors (`anchors.log`).

Material findings came from inspection and fixture runs. A future check can exclude the only cached sample at an earlier time or position. Checking only the acknowledged prefix is needed in both the live and worker paths. I considered the earlier-lookup design from the review against those cut boundaries. No agents ran. I produced, ran and reviewed realized synthetic PostgreSQL, archive, replica-log, filesystem and scheduling results. The null envelope excludes owner data, actual remote or KMS outages, power loss, long-term or scale qualification, the full test and mutant suites, and gate evidence. I evaluated 15 executable variants by lineage. These were the merged starting tree, P42R4 and thirteen single-fault descendants of P42R4. I did not build a separate early-lookup variant.

I searched the bound D1 1.22 F-43–F-46 and F-49/F-50, D2 1.18 §§3–4, 9.4 and 10.8, W22 r2, W26, semantic history, D-208 and the P34R, P37R3 and P42R3 records. I found F-B33-07 on offer coverage, F-W26-01 on deletion markers, F-B21-02/F-P34R-1 on analyzer omissions, and the recorded dispositions SC-16C8C-01/F-080-01, F-A4-14 and SC-D205-R3-01. F-D207-R3-01 remains wording debt. No new D1 or D2 tension governs this piece. External issues, private decisions and exhaustive predecessor-branch records could not be reached.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `c16e704f9a3278bf62f453ca16dabedb3b8ae65f562a4f44538ea06c84bf0365` |
| `src/upms/daemon.py` | `421fe0948b5356cd326926b74962717837b9035f96831cde683f3d46aed70830` |
| `src/upms/lifecycle.py` | `f8a67fbb59a8a94f27dfa8eb3c94889e59bca5d7e12da35b5bb62add74d6317c` |
| `src/upms/logged.py` | `5adafecfe2fb9fb44925629484ef02b55b6a63e8e311b6097bb3630dee0a243c` |
| `src/upms/recovery_log.py` | `f370ade6cfaad060391d69191f0d841097352d4ac79a81bf913913407b937b19` |
| `src/upms/replica.py` | `edb00f2d5bbd15235c6789c426ee65b0baf6a664e93d5b348f4b470cf5635e2f` |
| `tests/review_mutants.py` | `e3fa2e0309a5598004db38ecc21ddc43a5e3fc389243f1b50ea5182887cd42f1` |
| `tests/test_deletion.py` | `c8b8068bdc5d39a5c42516a9199f6917dd90bc2e88190676aee4338583d576ce` |
| `tests/test_replica.py` | `ad55522db3027cffe00a92df9830ad2e8f8815aa7413b79ee1e6284988ca4eca` |
| `tests/test_session_capture.py` | `17c462ac29ee8d457947bac5d1303d8e165f98d9319ee71dcca0a2b8e7149f2d` |
