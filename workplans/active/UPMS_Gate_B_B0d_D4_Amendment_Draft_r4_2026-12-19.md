# UPMS Gate B B-0d D4 amendment draft r4

19 December 2026 · SSDP 7.2.1 · Codex · Unratified

Replace rule 1 of ratified B-0d r2 with this text.

> In the isolated implementation, allocate a fresh tree below the committed
> fixture-host binding. Keep the R14 distinction between a real operation
> and a classifier with supplied input. Enrolled entries and the owner
> tool import the B-0d helper. They select that protocol only after the
> exact legacy lifecycle inode is sealed. Keep every protected path closed
> under the switch, selector and independent inner action gate. After the
> seal, hold owner actions other than `status`, `authorize` and `activate`.
> Each of the three actions remains subject to its existing admission
> checks. Preserve the owner tool's allocation layout.

Carry the r3 changes to r2 rules 2, 3 and 4 and its treatment of rules 5
through 8. The proposed caller binding grants no installed permit. Rules
and code need cross-family review and owner ratification under C2.
[Amendment r3](UPMS_Gate_B_B0d_D4_Amendment_Draft_r3_2026-12-19.md)

## Change map from r3

| Review | Delta |
|---|---|
| F-R-05 | Rule 1 explicitly permits the reviewed imports and binds selection and holds to the seal and gates. |
| F-R-06 | Record B-3 additions in the B-0d helper. `endpoint_key` serves daemon and ledger. `endpoint_matches` serves recovery and ledger. `observe_readiness` and `_ReadinessScope` serve host, adapter, entry and upgrade reconciliation. `acquire(verifier=…)` carries the host and entry verifier. |
| F-R-07 | Bind the held-acquisition seal recheck test. The B-3 owner owes the cross-UID MX4 witness. |
| F-R-10 | The L-act owner binds the service UID and group against the configured account and resolves primary group or setgid provisioning. |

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
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md` | `f525ff2c8a2a1cac4641d010c6523c9239e4a7f8858f17c99e14926959a6b5ae` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md` | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r2_2026-12-19.md` | `ab734c5d047e078bb34acaec31db5ed356e271e752a8c5f5aaa163fc05d842a7` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r3_2026-12-19.md` | `f093195651e521d03864d5523c2064d4ec83726aa6015899409d1eac60b9314c` |
| `workplans/active/UPMS_Gate_B_B0d_Implementation_Report_r2_2026-12-19.md` | `2ec0cb5298047c87d38a28612a8f45a53f2b3002531a58ef2dc91dddd9881800` |
| `workplans/active/UPMS_Gate_B_B0d_Implementation_Report_r3_2026-12-19.md` | `ba57ec4dbfc01b6d4401639fa28adb6855e85f8e4c5535d63daa58b59cfc8215` |
| `workplans/active/UPMS_Gate_B_B0d_Implementation_Report_r4_2026-12-19.md` | `ea92887d16fe529bba2bb3408f66b124334daca152c8a24aed3a8363e99a3b4b` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r2_2026-12-19.md` | `e495ce3ccf5535c3530b538aa1d051147701838f59d643e17f1197b8479aea44` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r3_2026-12-19.md` | `e18bade9c676d412b8ca2a0ff1ba13d9e548a2ed88fccb9d1df8995aabcd82ef` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r4_2026-12-19.md` | `f017324436f486ed45e9eb9082e8412eff811bc98c6641f354f20596fe6384bc` |
| `workplans/active/UPMS_Gate_B_B0d_R3_and_B3_Glue_R2_Claude_Review_2026-12-19.md` | `f96ede015eeba606055d43dd0996f5ef8a37f659b846502b28488366123b4b2d` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md` | `4f7b7507583b70eb3586ddbeb0bf1f0294f7611749a12aea065f905181248e9c` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md` | `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md` | `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_Clarifications_2026-12-19.md` | `e799c9964fcc3e658cacbc503557f3c40f61996230a1035d06ad6fdacfea81f0` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md` | `c95aec3a870207fd03d93241c1b7e3d2316c8cc91c703ae52726c94b0e302e8b` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_4.md` | `2bd7b1ef57612312f5cd24dc8e953d19450e8b99661335fcc3ae9b775da36793` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
