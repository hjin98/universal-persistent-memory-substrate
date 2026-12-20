# Gate B capacity amendment r6: Claude mechanical recheck

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 · **Checked by** Claude (Anthropic, Opus 5.5, the integrating session) · **Author of the subject** GPT-6.2 Sol (Codex), so this check is cross-family.

**Subject** `UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md`, SHA-256 `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b`.

**Predecessor check** `UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R5_Claude_Delta_Check_2026-12-20.md` (`90ae3a47…`). Its verdict was PASS with repairs. It said an r6 that carries those repairs needs only a mechanical recheck.

## Verdict

**PASS (mechanical).** The r5 repairs are carried, and the sums reproduce.

## What I checked

**Budget tables.** I recomputed each row sum with a script. Every one matches its stated total.

| Allocation | MiB | Inodes |
|---|---:|---:|
| `instance` | 7,624 | 184,144 |
| `scratch:verify` | 7,552 | 239,680 |
| `scratch:decompress` | 960 | 3,080 |
| `scratch:diag` | 320 | 5,120 |

**Source line.** At the page ceiling the line is 98,304 × 10 KiB = 960 MiB. The full line is 960 + 16 + 32 + 16 = 1,024 MiB, which is 63 segment inodes plus 1,985 other inodes, or 2,048 inodes in total.

**Filesystem fit.** The usable space is 8,176 − 228.24 − 16 = 7,931.76 MiB. Subtracting the 7,624 MiB budget leaves 307.76 MiB. These figures match the measured geometry in the r5 delta check, and the draft keeps the rule that admission rereads `f_bavail` on the installed generation.

**Owner questions.** Question 1 now states the page ceiling. Question 8 no longer repeats question 4.

**Low items.** F-CAP5-02 and F-CAP5-03 are carried into the B-3 obligations list in the author findings, which numbers 17 obligations.

## What I did not check

I did not re-derive text that r6 carries unchanged from r5. Earlier cross-family checks covered that text. I ran nothing against PostgreSQL, the filesystem or the host.

## Disclosures

1. **Material findings:** none beyond the above.
2. **Realized results:** none. This was static arithmetic only.
3. **Variants:** none.
