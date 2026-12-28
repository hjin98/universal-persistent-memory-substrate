# UPMS P41 implementation report

25 December 2026 · SSDP 7.2.1 · Codex implementation for Claude review

Authority is the hash-checked D4 0.85 and evidence 1.89 with Amendments 1–10. The controlling cases are D4 §§14.1–14.2, 14.4–14.5 and 15, and BK-1, BK-2, BK-6, BK-8 and BK-10, under D3 6.34 §12.7 (D-208). Source review SHA-256 is `3bc802624d6acb9ee6709fa0ab270ed175a7634c1af20bb6acc17ccdad420610`. P41 covers F-B33-02 to -04 and the backup portion of F-B33-09.

- **F-B33-02.** Sampling three wraps could bless a cut with a damaged wrap, payload or sealed result. Build and test restore share the cut checks. They check the size and presence of exported scope keys, open present wraps with their format and row binding, authenticate each required payload and sealed result, and check the packaged log's authenticated prefix and advertised closure. The check permits purge states with absent wraps and retired derived wraps with a recorded removal. Tar input is checked against the manifest as it is packed, and the signing and whole-file digests use the ciphertext emitted into the outer archive. Attempt-failure receipts use the existing content-free result storage even when the rejected scope key has a usable format. A successful publication retains its protected receipts, as Gate B requires. A legacy receipt sealed under the wrong key remains as stored and blocks a replacement that would include it. Rewriting it would need an owner sentence authorizing reconstruction and disposition of the old sealed result and key while preserving the result identity and log binding.
- **F-B33-03.** The writer had combined configuration reads across revisions and trusted move success as proof that the final name held the right bytes. It now binds the cut to the selected target, recipient and signer revision and rechecks that revision inside the live promotion transaction. The writer durably stores the final digest, size and revision in an authenticated private witness before promotion. Recovery and return scans require this witness, a matching committed publication and matching target bytes before a copy can support retention. This preserves Gate B's qualified log fields. A copy without a witness may still be selected by kit-based discovery. It cannot justify pruning through its inventory state alone.
- **F-B33-04.** Listing, transfer setup and staging failures could leave an attempt missing or unfinished. Disk admission precedes a durable private attempt receipt beside staging. It preserves the archive identity and target set through interruption. Recovery settles pending log writes before closing inventory rows with their original identities. It can close attempts without a successful new build. An inventory I/O error goes through reconciliation before file cleanup because the canonical write may have committed. An initial or mid-build reserve refusal leaves publication inventory untouched. The staging receipt and existing staging row leave when the attempt ends and staging is confirmed gone. The durable attempt boundary begins before transfer setup. A crash before that boundary, and a loss of both staging and the recovery log, remain outside restart evidence.
- **F-B33-09.** Local fault tests preserve the prior copy across bad wraps, ciphertext, log, configuration and final-name checks. A surviving-log test restores the earlier copy after final-name loss, then restores the retry with `proof=proven` and verifies the failed, replaced and successful inventory outcomes.

## Cost and remaining proof limits

The writer uses only the recovery public key. It checks the exact exported snapshot, packed parts and emitted signature, and binds those checks to the target bytes by digest. Unattended publication still relies on the snapshot dump and encryption implementations. A scope with no surviving wrap has no ciphertext to test. Owner-key decryption, an independent database load, and freshness proof require the restore path. The fixture deliberately ran those paths.

For a moving remote without comparable final SHA-256 and without a readable local backing directory, the writer retains the earlier copy and refuses promotion. The partial is still checked by the provider or the existing hash stream. D4 §14.5 specifies partial verification followed by a server-side move. Independent final-byte verification without a second stream exceeds what a hashless provider can prove under that sentence. Direct uploads can check the final name with one stream. Recovery and returning-copy scans require a comparable digest or readable local backing too. A hashless remote can hold a copy that discovery can restore but that the writer cannot count in retention. Production provider behavior remains unqualified.

The largest exercised fixture had 128 synthetic, 8 MiB ciphertext payloads. The scaled run took 158.7 seconds including fixture creation and two independent scratch restores. Wall times are from one local run per size.

| Archive bytes | Backup | Cut, log and final-name checks within backup | Independent owner-key validation plus scratch restore |
| ---: | ---: | ---: | ---: |
| 537,191,543 | 11.96 s | 0.84 s | 9.96 s |
| 1,074,365,291 | 24.37 s | 1.75 s | 12.07 s |

Running the independent check at 1 GiB would add 50% to this measured backup. In the earlier 128 MiB run, scratch database overhead dominated. The staged cut check reuses the read that establishes payload digests. Tar and outer digests are accumulated while emitting bytes. Bulk work grows with archive bytes, wrapped rows, sealed results and log size. Scratch database setup has a fixed component. These local timings exclude network transfers. See `price-final.log` and `price-largest.log`.

## Scope and evidence

Material findings include the three failure classes above, the old test expectation that a damaged required wrap could be ignored, and regressions caught during implementation. Bookkeeping runs after the cut and closes an older interruption before recording the newer failure. Gate B requires protected success receipts and restricts the fields in qualified publication entries. The redaction fixture showed that a retired derived wrap can have a recorded removal while the old row survives. No agents ran. I produced, ran and reviewed synthetic PostgreSQL, filesystem, rclone-local, restore, timing and fault-injection results. The null envelope excludes owner data and keys, real providers, production recovery and capacity qualification, the 100,000-record BK-1 envelope, and destructive provider or whole-site outages.

D1 1.22 F-43 to F-46 and F-49/F-50 and D2 1.18 §§3–4, 7.4, 9.4 and 13 were checked against the 9 November formulation ratification and D-208's method binding. I searched the P37R3 review, W22 and its revision, W26, P34R, and semantic history by those anchors and by recovery, availability, pruning and waiting spans. The relevant neighboring records include the D1 F-46.3 SC-16C8C-01/F-080-01 disposition under D-209 (Claude and Sol), the F-46.2 F-A4-14 disposition under D-214 (Sol), and the D2 study disposition SC-D205-R3-01 under D-208 (Astra). The P37R3 review also records F-B33-07 against D1 F-46/F-49 (Sol) and the W22 register carries the open D2 §10.8 wording F-D207-R3-01 (Astra). The neighboring registers also list D1 F-39 wording F-D122-01 (Claude, repeated by Astra), the single-span limit ratified in D-216 (Claude), D2 §9.4 fixture-size F-FS7-04 (Claude), the W-23 disposition F-CT5A-02 under D-221 (Claude), the D1 F-46 analyzer findings F-B21-02/F-P34R-1 (Sol and Claude), and D1 marker finding F-W26-01 routed by D-220 (Claude). W22 also records the P14 hidden-preview challenge under D1 F-46.2 and P24's implemented answer to F-RP14-01. None supplies a different recovery rule. Private discussions, hosted issues and a complete predecessor search were outside this pass.

The implementation lineage comprises nine evaluated revisions through shared cut checks, post-cut bookkeeping, durable attempt receipts, streaming outer digests, attempt ordering and staging guards, preservation of Gate B success receipts, removal of remote re-streaming in recovery, reconciliation of uncertain publication writes, and the private witness with recorded derived-key removals. Two temporary redaction diagnostics used a copied source and then the existing source with a fixture trace. The timing and independent scratch restores used synthetic data. Implementation choices followed the accepted recovery cases and the stated I/O budget. Fixtures were reused during fixes and no held-out data were used. Earlier author experiments were outside the counted lineage.

The changes are confined to the listed files and this report. They use the existing schema.


## Verification

The final backup and archive-operations run passed all 168 tests in `backup-private.log`. Tests used Python 3.12.16, PostgreSQL 16.15 and fixture Unix sockets. The installed environment was one level above the brief's relative path. The replica, capture and session-capture modules passed all 146 tests in `replica-capture.log`. The broad run in `restore-keys.log` exercised archive operations, restore, restore assembly, contained restore, keys, committer, deletion, credentials, Gate B and upgrade. Its Gate B and upgrade results included failures from the earlier receipt and log-field choices and from the short-path routing fixture. The private-witness rerun passed all of `test_upgrade_source`, the authenticated-log profile check, the redaction restore and the proven P41 replacement.

The six increment modules ran 268 tests. The redaction restore was the single failure and passed after the retired-wrap repair. The second-kernel-UID case skipped because the host namespace cannot supply the second UID. Gate B routing passed 68 of 69 on a canonical path. The startup-acquisitions case still produced an empty response for the fixture's denied hello when rerun. The real-time BK-2 stall fixture answered 600 of 600 captures over 600.4 seconds and failed its 2-second limit with a slowest response of 2.513 seconds. The 20-capture case passed. Logs are `increment-regressions.log`, `p41-private-witness.log`, `gateb-physical.log`, `gateb-serving-recheck.log` and `stalled-upload.log`.

The 92-test upgrade rerun passed all 45 image and all 33 one-transaction cases. Five serving cases stopped at daemon startup in eight test or subtest paths. Both `TheWayBack` cases and all three `U4OverTheInstance` cases hit the 64 GiB allocation plus reserve check with about 63 GiB free on the shared volume. The other nine serving cases passed. See `upgrade-private.log`.

The B3 fixture re-exec briefly exceeded the two-test-process limit in the mixed runs. I interrupted the second mixed run and ran the native B3 rerun alone. All eight cases passed, including the seven native cases skipped earlier and the WAL descriptor case that initially hit a proc permission error. See `gateb-native-final.log`.

All 17 `p41_` mutants failed their intended tests. The final private-witness rerun repeated the promotion, retention, remote-stream and uncertain-publication faults and added faults for an invalid witness MAC and a recorded wrap removal. The anchor check found 0 invalid anchors across 3,046 definitions. Inspected logs are `mutants-remote.log`, `mutants-remaining.log`, `mutants-compat.log`, `mutants-private.log` and `anchors.log`.

## Changed source and tests

| File | SHA-256 |
| --- | --- |
| `src/upms/archive.py` | `043cf3cd073fda3418fede7f3a863a8ae1183a8428f412729c838479656aba2c` |
| `src/upms/backup.py` | `2f92cd7815d525fc7f78b954a7effe04a48673f977543c3db5c9c538ae616631` |
| `src/upms/backup_worker.py` | `203b30b1b8bd0643d643a2c9e0735b8b303e16fc148c709c6c5a84b69f86d576` |
| `src/upms/committer.py` | `2598a854b94303eb59ef70f39145c25d3235b83b95dcb9be8a8d56a06f65ab8b` |
| `src/upms/crypto.py` | `4ada592db5555568be9f685207f0848fbca09b4ec2d2b847dbb8f3f8559c1fa8` |
| `tests/review_mutants.py` | `0c415c3dfeebfc741c75a29a235c769fe21b2520f1534f6fefdbb4b4e3c5c89e` |
| `tests/test_backup.py` | `f6f087e5e47ddd51d919ad93b731eabd93788a2ca6a9e5cfc19d66561adb0a7f` |
| `tests/test_gateb_routing.py` | `042b82cd992eaed31a60c0d97d2a56483b4b857b932b34f05ad25f7a670670e6` |
| `tests/test_restore.py` | `3d73b5dc8868bdf32ffb45bd036404dd8aa507ad70bd97ee6a9996f8c84ddf7d` |
| `tests/test_upgrade_source.py` | `129bf0afae901117e13cda034dfb705c6619938aa3421dfaf40e5825a7c0a15c` |
