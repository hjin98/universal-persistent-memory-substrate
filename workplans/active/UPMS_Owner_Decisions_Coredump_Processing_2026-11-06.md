# UPMS Owner Decision D-146: systemd-coredump Must Neither Keep Nor Process Dumps, 6 November 2026

6 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · owner decision record

**This is the product owner's decision.** Codex's review of package 1.27 (`UPMS_Gate0_Specification_1_27_Independent_Review.md`, `a7a435c4f917f0b32e2f7deab2109aaad30c9c2bbd1ef37f32965c41761bf1d8`) raised SC27-D4-01: with `Storage=none`, systemd-coredump still writes each core to disk temporarily while processing it, unless `ProcessSizeMax=0`. The author asked "Treat systemd-coredump as not keeping dumps only with Storage=none and ProcessSizeMax=0?" and recommended it. The owner answered **"Yes, require both"** (6 November 2026).

| ID | Decision |
| --- | --- |
| **D-146** | **A temporary plaintext core counts as kept.** Under D-145, systemd-coredump is reported as configured not to keep dumps (information) only when its effective configuration sets both `Storage=none` and `ProcessSizeMax=0`; otherwise, including `Storage=none` alone, its user crash dumps are a warning. The action names both settings. |

D-145 stands; D-146 refines its "configured not to keep dumps" for systemd-coredump. Owner decisions D-1 to D-145 stand.
