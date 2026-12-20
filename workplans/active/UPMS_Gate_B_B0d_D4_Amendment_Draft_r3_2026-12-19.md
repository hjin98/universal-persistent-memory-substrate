
# UPMS Gate B B-0d D4 amendment draft r3

19 December 2026 · SSDP 7.2.1 · Codex · Unratified

This is a delta to [B-0d r2](UPMS_Gate_B_B0d_D4_Amendment_Draft_r2_2026-12-19.md).
The [owner ratification](UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md) identifies the previous accepted
bytes. D-147 reopens the two defects named in the task. The owner reserved
ratification after one joint cross-family review. The remaining B-3 launch and READER gates keep the joint package closed.

1. Amend r2 rule 2 with the fixed role map in the [r3 design](UPMS_Gate_B_B0d_Mechanism_Design_r3_2026-12-19.md).
   Recheck device, inode and mount ID of the held and visible directory.
   Keep one verified mount per allocation under §B2.2. Derive relative
   operands from those verified pins. The native call still requires an
   absolute executable. A separate producer binds executable bytes and
   runtime files.
2. Amend r2 rule 3 with the namespace and actor access table in the r3
   design. The mode-000 legacy seal is root:root. O provisions the shared
   inodes beforehand. The exclusive lifecycle and use paths use the same
   inodes their shared peers open. Preserve the one-attempt record lock
   and borrow rules. Keep stable instance and host-wide use identity.
3. Apply the same role map to r2 rule 4's exact close pin. Keep last-use
   sampling, pin release, sync, attribution and completion order.
4. Carry r2 rules 5 through 8. Keep the fence and fresh-O retirement,
   no mixed protocols, the verified closed and open configuration checks,
   and the deferred installed permit. A fixture-only namespace provision
   does not publish a permit.

## Change map from r2

Rules 2 and 4 bind the installed layout and mount checks. Rules 3 and 8
bind separate seal and lock ownership and when O and S create each inode.
B-3 binds the scoped lock callers; the E24 launch, sinks and READER
handoff stay held at the issue recorded in the [B-3 draft](UPMS_Gate_B_B3_Glue_Amendment_Draft_r2_2026-12-19.md).

## Exact bindings

| File | SHA-256 |
|---|---|
| `src/upms/gateb_b0d_lock.py` | `5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51` |
| `src/upms/gateb_b0d_launch.py` | `c9da1463aafa4b11df02fe4c841627ed73285d651f23bea518c7580f3729401d` |
| `src/upms/gateb_b0d_cutover.py` | `bc74c222c2bd6b98f324d614621a1c011b0194e16b54ba92a39e97f8f1ef2373` |
| `src/upms/gateb_b0d_close.py` | `06863390d33659383c74b1e4eed152a95420836b955c0e522c8a129286e32983` |
| `src/upms/gateb_b0d_birth.c` | `190c7257ce64f5cfd916f6097a9c00faaaeda6b9c2d64519731dba05125de9eb` |
| `tests/test_gateb_b0d.py` | `c5d4a49eb2b0d272fcbd614405ab241426a322851d390903d575169bf749d450` |
| `ops-draft/upms-luks.sh` | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r2_2026-12-19.md` | `ab734c5d047e078bb34acaec31db5ed356e271e752a8c5f5aaa163fc05d842a7` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r2_2026-12-19.md` | `e495ce3ccf5535c3530b538aa1d051147701838f59d643e17f1197b8479aea44` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md` | `c95aec3a870207fd03d93241c1b7e3d2316c8cc91c703ae52726c94b0e302e8b` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `workplans/active/UPMS_Owner_Decisions_Gate_B_OD6_OD7_2026-12-17.md` | `67046a7d193387b5719934b9e91a64ab1cd9f231ac6aa83ec943cfd371fbf19d` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md` | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r3_2026-12-19.md` | `e18bade9c676d412b8ca2a0ff1ba13d9e548a2ed88fccb9d1df8995aabcd82ef` |
| `workplans/active/UPMS_Gate_B_B0d_Implementation_Report_r3_2026-12-19.md` | `ba57ec4dbfc01b6d4401639fa28adb6855e85f8e4c5535d63daa58b59cfc8215` |
