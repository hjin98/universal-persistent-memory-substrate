# UPMS Gate B B-0d mechanism design r4

19 December 2026 · SSDP 7.2.1 · Codex · Draft delta

Use the allocation map, mount checks, lock ownership and close rules in B-0d r3.
The fixture still provisions its own tree. In the proposed installed design, the
enrolled entries and the owner tool can import the B-0d helper. They select its
namespace only after the exact legacy inode has been sealed. The seal identifies
the lock protocol. The switch, selector and inner action gate still control
every protected path. After the seal, the owner tool holds every action other
than `status`, `authorize` and `activate`. Those three still require their own
checks. [Design r3](UPMS_Gate_B_B0d_Mechanism_Design_r3_2026-12-19.md)

## Change map from r3

| Review | Design binding |
|---|---|
| F-R-05 | Amend ratified r2 rule 1 explicitly. Keep the same layout and the installed action gates. |
| F-R-06 | `endpoint_key` serves daemon endpoint acquisition and the ledger writer. `endpoint_matches` compares recovery and ledger tokens. `observe_readiness` and its private `_ReadinessScope` adapt the held token for host, adapter, entry and upgrade reconciliation reads. `acquire(verifier=…)` carries the readiness verifier supplied by entry and host callers. These additions serve B-3. |
| F-R-07 | Check the seal during each acquisition check. Take the separate-UID actor witness at B-3. |
| F-R-10 | At L-act, compare the directory owner, group and account primary group with the configured service account before provisioning. Route any group inheritance change to the L-act owner. |

## Exact bindings

W is the candidate worktree at `R/.dev/wt16m`.

| File relative to W | SHA-256 |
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
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r2_2026-12-19.md` | `ab734c5d047e078bb34acaec31db5ed356e271e752a8c5f5aaa163fc05d842a7` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r3_2026-12-19.md` | `f093195651e521d03864d5523c2064d4ec83726aa6015899409d1eac60b9314c` |
| `workplans/active/UPMS_Gate_B_B0d_Implementation_Report_r2_2026-12-19.md` | `2ec0cb5298047c87d38a28612a8f45a53f2b3002531a58ef2dc91dddd9881800` |
| `workplans/active/UPMS_Gate_B_B0d_Implementation_Report_r3_2026-12-19.md` | `ba57ec4dbfc01b6d4401639fa28adb6855e85f8e4c5535d63daa58b59cfc8215` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r2_2026-12-19.md` | `e495ce3ccf5535c3530b538aa1d051147701838f59d643e17f1197b8479aea44` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r3_2026-12-19.md` | `e18bade9c676d412b8ca2a0ff1ba13d9e548a2ed88fccb9d1df8995aabcd82ef` |
| `workplans/active/UPMS_Gate_B_B0d_R3_and_B3_Glue_R2_Claude_Review_2026-12-19.md` | `f96ede015eeba606055d43dd0996f5ef8a37f659b846502b28488366123b4b2d` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
