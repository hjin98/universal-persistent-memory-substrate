# UPMS owner binding · Gate B fingerprints of the system loader and C library

24 December 2026 · SSDP 7.2.1 · Product owner decision, recorded by Claude (AI, Opus 5.6)

## Decision

The product owner answered **"Yes, replace them"** on 24 December 2026. The question was: "May I replace the two approved C library fingerprints for Gate B with those of today's Ubuntu update: yes, or not yet?"

## What changes

`tests/gateb_b3_initializer_fingerprints.json` is the only file that changes. No code and no test changes.

| Entry | Before (libc6 2.35-0ubuntu3.19) | Bound now (libc6 2.35-0ubuntu3.20) |
| --- | --- | --- |
| `shell` | `4f291296e89b784cd35479fca606f228126e3641f5bcaee68dee36583d7c9483` | unchanged |
| `loader` | `f2e3050a5df4f9888b4140f6031712250b4d5650a3374fa31029a3150cff50a7` | `51ef4809d4bef7f5f3a521c2c5af682cd777554a52c3ddd7b1be3f492eca0ad1` |
| `libc` | `fd9f181227edf8dbfa188b23bb67266f54af7682955073d019144609f41a6536` | `c7d1c3f3650a75cfca10e5dc4878552620ee1d7599b6d6b3746845a655769ac5` |

| File | Before | Bound now |
| --- | --- | --- |
| `tests/gateb_b3_initializer_fingerprints.json` | `2817864474f68bb082d540aea38c974d4d8a68c65f0da2b4394648d9024d01fc` | `7e413bc4075bc6f729703530c56d8dfd002efed8a453430fa112564b3f2fe53f` |

This row replaces the row for the same file in the staging manifest r8. The manifest itself is not edited.

## Why

Ubuntu's automatic update of 24 December, 06:17, replaced the system's loader and C library. Gate B pins both under decision D2, route (i), and refused with `b3_initializer_loader_unproved` (F-CT3-03). The guard worked as intended.

## Evidence

- Both installed files match the MD5 checksums that the installed Ubuntu package lists. This was checked again right before the change. It shows that the files are the ones the package installed; it is no independent proof of the package's origin.
- `tests.test_gateb_b3_glue` on `0721a6c` with the new file and real sockets: all 145 tests pass. They ran in two parts. The first run passed 138 and skipped 7, because the paths of the prepared PostgreSQL package were not set. These 7 then ran with the paths set, each in its own process, and passed. Among them are the two that had refused: `test_T14_anchor_restore_records_after_real_stop_and_post_stop_sample` and `test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt`. No other Gate B test reads this file.

## Limits

- **Fixture only.** The binding grants no installed permit and lifts no hold. Installed initialization stays held until its own qualification.
- It covers exactly these two files. The next update of the C library makes Gate B refuse again, and the owner decides again. Route (i′), where the package brings its own loader and C library, would avoid that for these two files.
- The same update installed kernel 6.8.0-163. The Gate B host records name 6.8.0-149, which runs until the next reboot. This record does not cover the kernel.

## Authority

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md` (D2) | `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r8_2026-12-20.md` | `79b83798b6e0a05f6167587d546f788de6097986026c5129b43d87776b99cbb0` |
| `workplans/active/UPMS_Increment_16c_Closure_Tests_3_and_4_Integration_Check_2026-12-24.md` (F-CT3-03) | `36393f194a1e44e1902cc7a27f2c2bbaed38beb4586c6535428bf8c110d48849` |

Claude proposed the values and wrote this record. It states the owner's decision and accepts nothing on Claude's own authority.
