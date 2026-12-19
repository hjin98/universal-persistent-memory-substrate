# UPMS Gate B: owner ratification of the B-0d amendment r2 and successor workplan candidate 2

**Date** 19 December 2026 · **Protocol** SSDP 7.2.1 · **Decision by** the product owner (human) · **Recorded by** Claude (Anthropic, Opus 5.5, the integrating session)

## Decision

The owner's words, in reply to the question "Ratify the B-0d amendment r2 and successor workplan candidate 2?": **"Ratify both"**.

The question stated what ratifying covers:
- the B-0d D4 amendment r2;
- the next workplan, candidate 2;
- the 10-second close cutoff;
- carrying the delta check's four Low notes into the next glue amendments.

## What is ratified

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r2_2026-12-19.md` | `ab734c5d047e078bb34acaec31db5ed356e271e752a8c5f5aaa163fc05d842a7` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md` | `4f7b7507583b70eb3586ddbeb0bf1f0294f7611749a12aea065f905181248e9c` |

The D4 amendment r2 binds the mechanism-bearing files by hash. Those bindings are ratified with it:

| File | SHA-256 |
|---|---|
| `src/upms/gateb_b0d_birth.c` | `190c7257ce64f5cfd916f6097a9c00faaaeda6b9c2d64519731dba05125de9eb` |
| `src/upms/gateb_b0d_close.py` | `47bdb47760af8a33f316d0c26e87ded67e4dd0c5650880fc7ddc25dac9e095e9` |
| `src/upms/gateb_b0d_cutover.py` | `d2ffe5bb7bff78bada94da550348704d51ffe96d3818b075a5409151579ad183` |
| `src/upms/gateb_b0d_launch.py` | `3dbe6a64825da2ad8c1a40e291d233bd55e9e12ef32a8dda0981f83c4b6d66b6` |
| `src/upms/gateb_b0d_lock.py` | `fada932d51293a038302290863a977421a2321945bc9c2849e554d4de07ad99f` |
| `tests/test_gateb_b0d.py` | `75e5ae0fb570ef2f6db67e1454179c36e9af5f2e8b6641cc3659a38d3d70e9dc` |

## Evidence considered

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r2_2026-12-19.md` | `e495ce3ccf5535c3530b538aa1d051147701838f59d643e17f1197b8479aea44` |
| `workplans/active/UPMS_Gate_B_B0d_Implementation_Report_r2_2026-12-19.md` | `2ec0cb5298047c87d38a28612a8f45a53f2b3002531a58ef2dc91dddd9881800` |
| `workplans/active/UPMS_Gate_B_B0d_and_Successor_C1_Claude_Review_2026-12-19.md` | `3b2d1aaf77311cda1ba708352bca78ba779d47c9829bd8f0e65929e0515c25ed` |
| `workplans/active/UPMS_Gate_B_B0d_R2_and_Successor_C2_Claude_Delta_Check_2026-12-19.md` | `d627781b7ef1ca09fc89c74e1e84805ad3cfd63c1c88e429c7d9a88829120de9` |

The author was GPT-6.2 Sol (Codex). The reviews were Claude (Anthropic), which is cross-family. Both parts passed the delta check, and no serious challenge was raised.

## Conditions carried forward

- **The 10-second close cutoff** in D4 rule 5 is accepted as the ratified default.
- **N-1** (a start routine that fails after creating its child does not set the launch hold) and **N-4** (bind the executable by descriptor or a write-protected path, not only by an absolute path) go into the **B-3 glue amendment**.
- **N-2** (a distinct reason for a lock clash during fence retirement after a durable completion, and recovery by retirement rather than a new close) and **N-3** (whether a close fence survives reboot, its retirement rule after reboot, and tests for the boot check and the inode recheck) go into the **B-4 close glue amendment**. The owner ratifies each amendment separately.
- **Unchanged and still owner-held:**
  - OD-2 before L0;
  - OD-5;
  - SC-5's OD-7 scope question before L6b;
  - the 0.42 §B3.5 reason-label erratum;
  - SC-8's W28 stage-build scope at Gate C;
  - each live fault and reboot authorization.

## Effect

- **B-0d is ratified within this scope.** Its code still runs only in isolated fixtures. It reaches enrolled paths only through the successor's staging, fixture enablement and glue amendments, each with its own review and ratification.
- **Candidate 2 binds as the successor workplan.**
- No implementation is accepted for live use by this record.
