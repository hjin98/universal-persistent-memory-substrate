# P42R2 file durability and recovery

SSDP 7.2.1 · D4 implementation · Codex. The starting tree contains merged P42R. The P42R Sol NO-PASS review has SHA-256 `a4837269e275b2fd5063ab54a84c46257423e6d32168cc46048d3531faa632ab`. The implementation follows the hash-bound D4 0.85 and evidence 1.89 with Amendments 1–10, 12 and 13. Product Python grew by 213 lines net (402 added, 189 removed). Ready for independent review.

## Findings and repairs

| Finding | Judgment and change |
| --- | --- |
| F-B39-01 | Valid under D4 §§8.2 and 14.3. Detached staging, objects and shard directories could pass publication. The common object-store path checks the reachable binding at naming and after synchronization. The stage is consumed only after a durable name on that binding. The check also covers an existing object and a consumed-stage retry. |
| F-B39-02 | Valid under §§8.2, 12.6 and 14.5. A disable, including a disable followed by re-enable on the same store, retires the older generation. Recovery carries that generation through both copy directions. Resync checks it before deleting names. A preflight error for a retired mirror cannot refuse a capture. |
| F-B39-03 | Valid under §§12.6, 14.3 and 14.5. A prior healthy scan could claim that no acknowledged work would be lost. Status, backup status and L0 show a historical observation and report current replica protection as unknown. The manifest includes an observation only if its time and covered position fit the cut. Custody records require the same generation, canonical head and log frontier. The custody preflight checks remote log, standby and KMS outside the commit lock. Recording uses the regular synchronous replica commit. An absent name after a failed purge also needs durable absence. The per-deletion check withholds global verification if a copy still remains. |
| F-B39-04 | Valid under §8.2 step 7. Startup and replica refresh apply scans through one repair-list owner. The owner repair and recheck resolve references through that same owner. A successful resolution during a scan takes precedence over the scan's older missing result. |
| F-B39-05 | Valid under §§6.2, 13.2 and 14.2. A later request could wait for older payload publication, or get the publisher's error. Settlement and resolution retain their order. Durable earlier work wakes the publication worker, which retries. The request finishes its own publication and fence. Startup can drain before serving. |
| F-B39-10 | Valid under §§8.2 and 18 and the retry rules. Initial and fallback reads, initial/checkpoint/replacement staging and live kit repair translate I/O into the applicable typed refusal. A failed read of a selected archive part keeps its archive diagnostic. Credential diagnostic and public refusal controls pass. |

F-B39-09 removes the redundant post-publish durability pass and the second mirror publication after successful mirror-to-primary recovery. F-B39-07 narrows the README claim. Physical backup, staging, expiry and purge lock costs remain. F-B39-06 and the carried F-B33-01 receipt-path challenge remain with the owner. F-B39-08 and offer-side deduplication remain outside this piece. Amendments 11 and 14–21 are outside the implementation. Recovery can sweep reachable residue. An orphan in a tree detached by an administrator before a process crash is outside that sweep.

## Evidence

- The six representative regression tests all reproduced their finding on P42R. The nine assertion failures and three expected exceptions include subtests (`baseline.log`).
- 64 final controls passed with Unix sockets for PostgreSQL and the replica log copy. They exercised capture, the publication/purge cuts, queue retries, verified custody and the archive manifest (`final-control.log`).
- 33 replica, restore and credential controls passed with PostgreSQL over TCP and Unix log sockets (`replica-restore-final.log`). Initial fixture runs needed path normalization for the short socket alias and a single-tenant database for the archive round trip.
- All 11 new mutants and seven selected re-anchored mutants failed their intended tests (`mutants-final-a.log`, `mutants-final-b.log`, `legacy-mutants.log`). The full catalogue has 3,195 definitions and zero invalid anchors (`anchors.log`).

Material findings came from code inspection and fixture runs. Per-deletion residue can invalidate a whole-mirror custody conclusion, and a filesystem absence check alone cannot settle a prior uncertain removal. No agents ran. I produced, ran and reviewed realized synthetic filesystem, PostgreSQL, replica, archive and fault-injection results. The null envelope excludes owner data, production KMS or storage faults, power-loss persistence, full-suite or full-catalogue execution, capacity, deployment and gate qualification. I evaluated 20 code variants by lineage. These were the starting P42R tree, its P42R2 successor and 18 single-fault descendants of the repair. Eleven descendants use new fault edits, and seven exercise older catalogue entries at their re-anchored sites.

I searched the accepted, hash-verified D1 1.22 F-43–F-46 and F-49/F-50 and D2 1.18 §§3–4, 9.4 and 10.8, alongside W22 r2, W26, semantic history, owner records and the P34R, P37R3, P41R and P42R records. I found the recorded F-B33-07 coverage tension in offer reuse, F-W26-01 on deletion markers, the F-B21-02/F-P34R-1 analyzer losses, and the settled readings SC-16C8C-01/F-080-01 and F-A4-14. W22 r2 also records P14's hidden-preview challenge addressed by P24, the Amendment 6 single-span limit, and the F-FS7-04 scale question. D-208 settles SC-D205-R3-01. F-D122-01 and F-D207-R3-01 remain wording debts. No new D1 or D2 tension governs these file repairs. External issues, private decisions and exhaustive predecessor-branch history could not be reached.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `883ab653a1f00e5cf0e1ea7c65ec90d3646d3b196b7cac88109e9226f669517d` |
| `src/upms/archive.py` | `63eedcf0d0e7a6e87cff344f30f3d82d833a81c82b9afbb48028f7d75ef742dd` |
| `src/upms/backup.py` | `63592971ce73ef0a4764079ae64165f2e2fc175860b139fb1b2ebb9e797027ab` |
| `src/upms/capture.py` | `a58d3664cb28fbe8ad09becda518115b60e915a87eaf07a777b0d86108f67dab` |
| `src/upms/daemon.py` | `5bfacb0c0a5581d0f665244934f77a2f689cc8183d0540bf5db5308d06b0d6a8` |
| `src/upms/lifecycle.py` | `5114ac69b5924f1a4ab6594d0fb89491e6f4731a36cc8866378e987119465d8b` |
| `src/upms/logged.py` | `25f51f1725ae5031954cd958136b85798c07c1f95171ead0a9db737d2adf4e96` |
| `src/upms/mirror.py` | `81e8472260db71c47dcc40a2f392b84ae8b880ec53e362f01bc1f221d70c90b5` |
| `src/upms/objectstore.py` | `e0a2392467726c82a69c7e39a0ad63b0e7ac067649599eb1b2efd99c840150a8` |
| `src/upms/purge.py` | `72c9ef8ebcc7e083c8418384927f061c4428e51c07e3cd17685e99a1edf66fff` |
| `src/upms/reads.py` | `dd2bddcf35ed7bdd84e7d1372316d9e7f910afa5e823ecdd8cac54694b927a46` |
| `src/upms/recovery_log.py` | `0e7f55b28830ee12aa046a1d1b0775fb33e2cd7d7994604fdcfd06e1bd007bf9` |
| `src/upms/replica.py` | `ef3a765f4fda430335fd940da3694ca6957c5908a775f411454a8ba8efa47f33` |
| `src/upms/restore.py` | `7b919473327a32da60acb9757335217d2685c8a7474c32c1a45921cd9468be5a` |
| `src/upms/restore_command.py` | `efc2d7fd316f2892a0dd05459c0b11280b7daafc76a6bb3d09f705d7c04a3c41` |
| `tests/review_mutants.py` | `d4805a054b7301499d7aa875bf71ec22ba5235604f2a0cdf2f96cd59d40adef7` |
| `tests/test_capture.py` | `3e41695e7f00d2186273e61779cccdb109ecf0e05e36e8f3b62dd5b5a81bd275` |
| `tests/test_deletion.py` | `a945fadbbd1b969c84a67989567515275fabd0dfd41273400ddc163634d197d8` |
| `tests/test_increment16c5_db.py` | `640eac655981faeb724ed716d1ee580eecb5c4d6ed64cf46110755eecc302d38` |
| `tests/test_objectstore.py` | `e716e0807b60796aa1dbb066669d45dad851ffc47eb1d805014a95333da48e6e` |
| `tests/test_replica.py` | `65a346f92858eaa92935fc7061b67c39f0f7c0afddada958524956eb3e354274` |
| `tests/test_session_capture.py` | `e8b1799daed080d46ed10fe3bfcba5c9e3c196776041a98a97031c946a71b148` |
