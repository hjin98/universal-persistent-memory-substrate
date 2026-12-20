# UPMS Gate B: owner ratification of the B-0d amendment r4

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 · **Decision by** the product owner (human) · **Recorded by** Claude (Anthropic, Opus 5.5, the integrating session)

## Decision

The owner was asked: "Ratify B-0d r4 now, with its two small gaps carried to the next revision?" The owner answered: **"Ratify B-0d r4"**.

The question said what ratifying now means. B-0d r4 is ratified on its own, without waiting for B-3. The two text gaps in review finding F-R4-05 are carried to the next revision rather than fixed first.

## What is ratified

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r4_2026-12-19.md` | `0fa52c46f464251e0fb14526b512566bc842236a87124e3531d53dab45beca27` |

Amendment r4 does three things:
- It replaces rule 1 of the ratified B-0d r2.
- It carries the r3 changes to r2 rules 2, 3 and 4, and r3's treatment of rules 5 to 8. Those r3 changes are ratified through r4.
- It binds 31 files by hash. I checked all 31 against the committed tree at `67341f3`, and they all match.

Those 31 bindings are ratified along with the amendment. The code and test files among them are:

| File | SHA-256 |
|---|---|
| `ops-draft/upms-luks.sh` | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |
| `src/upms/gateb_b0d_birth.c` | `190c7257ce64f5cfd916f6097a9c00faaaeda6b9c2d64519731dba05125de9eb` |
| `src/upms/gateb_b0d_close.py` | `06863390d33659383c74b1e4eed152a95420836b955c0e522c8a129286e32983` |
| `src/upms/gateb_b0d_cutover.py` | `bc74c222c2bd6b98f324d614621a1c011b0194e16b54ba92a39e97f8f1ef2373` |
| `src/upms/gateb_b0d_launch.py` | `c9da1463aafa4b11df02fe4c841627ed73285d651f23bea518c7580f3729401d` |
| `src/upms/gateb_b0d_lock.py` | `5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `tests/test_gateb_b0d.py` | `847eb749e6eacb8fa3186f134e94db130d790b97eeb9d5b2143b693fd7812648` |
| `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |

Ratifying the owner tool's bytes here covers only how the tool uses B-0d. It does not run the tool, and it does not change the tool's own pending amendment (write-before-check and parser alignment).

## Evidence considered

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r4_2026-12-19.md` | `f017324436f486ed45e9eb9082e8412eff811bc98c6641f354f20596fe6384bc` |
| `workplans/active/UPMS_Gate_B_B0d_Implementation_Report_r4_2026-12-19.md` | `ea92887d16fe529bba2bb3408f66b124334daca152c8a24aed3a8363e99a3b4b` |
| `workplans/active/UPMS_Gate_B_B0d_R3_and_B3_Glue_R2_Claude_Review_2026-12-19.md` | `f96ede015eeba606055d43dd0996f5ef8a37f659b846502b28488366123b4b2d` |
| `workplans/active/UPMS_Gate_B_B0d_R4_and_B3_Glue_R3_Claude_Review_2026-12-19.md` | `2ababaee1b214a105c976c30a1b7e81f642951f4de673ccb8caae4819d4eec43` |

**Authorship and review:**
- **Author:** GPT-6.2 Sol (Codex).
- **Reviews:** Claude (Anthropic), so the review was cross-family.
- **Verdict on B-0d r4:** PASS with repairs. It was found ready to ratify on its own.
- **Findings:** no serious challenge against B-0d. The only open finding is F-R4-05, which is Low.
- **Other launch-path work:** the B-3 r3 NO-PASS and its serious challenge SC-R4-1 (the anchor cluster) are B-3 matters. They do not change B-0d's bytes or rules.

## Conditions carried forward

**F-R4-05 (Low, two text gaps).** The next B-0d revision, or the next B-3 glue amendment that touches these rows, makes two text repairs:
1. It adds the owner tool to the caller lists for `acquire(verifier=…)` and `observe_readiness`.
2. It adds this sentence to rule 1: "`provision-b0d` exists only in the fixture build and refuses in the installed tool."

Until then, the code is the reference: `provision-b0d` requires the fixture `STUB` build.

**Carried as r4 states them:**
- **F-R-07:** the B-3 owner owes the cross-UID MX4 witness.
- **F-R-10:** the L-act owner binds the service UID and group against the configured account.

**Unchanged:**
- the conditions of the r2 ratification record (N-1 to N-4 routing and the 10-second close cutoff);
- OD-5;
- SC-5's OD-7 scope question before L6b;
- the 0.42 §B3.5 reason-label erratum;
- SC-8 at Gate C;
- each live fault and reboot authorization.

**OD-2:** the owner has made the host changes. The `nohibernate` reboot and its addendum record are still pending before L0.

## Effect

- **B-0d r4 is ratified within this scope.** It replaces r2 as the B-0d rule text, and its code bindings replace the r2 code bindings.
- **The code still runs only in isolated fixtures.** It reaches enrolled paths only through the successor workplan's staging, fixture enablement and glue amendments, and each of those has its own review and ratification.
- **No installed permit and no live use.** The caller binding grants no installed permit, and no implementation is accepted for live use by this record.
