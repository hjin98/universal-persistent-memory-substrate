# UPMS owner binding · Gate B R13, part B

2026-12-23 · SSDP 7.2.1 · Product owner decision, recorded by Claude (AI, Opus 5.6)

## Decision

The product owner answered **"Yes, both"** on 2026-12-23. The question put to them was: "Do you accept both at commit 5bcadc6, Gate B part B for test setups only and the search and chunker code: yes to both, only one of them (which?), or not yet?"

The message with the question named the main limits and linked the draft of this record, which held the others.

This record binds the files listed under "Code bindings" as they are at commit `5bcadc6`. It is **fixture-only**. It grants no installed permit and lifts no hold. It follows the binding of part A at `28c078c`. The same branch holds search, chunker and index code; this record does not cover it.

## What it implements

| Round | Content |
|---|---|
| 1 (`a7e889b`, `f276f34`) | Scope pins, launch placement, connections, archive selection |
| 2 (`df227a7`) | Exit race, admission, observers, recovery inventory |
| 3 (`1379dd8`) | Fit per scope at each birth, one stop for the anchor restore, fault records, inventory of a running database |
| 4 to 7 (`c127f89`, `2d14881`, `106c766`, `51a7684`) | Row T14: which fault is recorded, on which line, and in which order |

Authority: R13 r12, disposition r7 with Erratum 1, capacity r6, and the 19 December decision that the source cluster may not spill to disk.

## Evidence

| Item | Result |
|---|---|
| Reviews | Claude reviewed Codex's code after rounds 1 to 6. The last review: **PASS**, and **PASS** for T14 in the fixture. |
| Round 7 | One product word and tests. The integrator (Claude) checked it; it had no separate review round. |
| Acceptance rows of r12 | All met in the fixture, except T15, which was not run. Parts that need installed storage stay held. |
| Full suite | All 244 parts, 3,114 tests, at `f4f4870`: one failure, in a context test's own size limit, and one skip. The test was repaired at `5bcadc6`; Codex has not seen the last step of that repair. The product code is the same at both commits. |

## Limits the owner accepts with this

- **T15 is not run.** Real quota, durability after a crash and a busy disk are not tested. Until then quota hits are only imitated. T15 needs a separate permission.
- **Time to stop.** A stop can take up to 7 minutes. The bound assumes 8 MiB/s for the disk, which is not measured. An owner command is refused as busy during that time.
- **An interrupt** (Ctrl-C) in the middle of a message to the helper may leave the fault record unconfirmed. The tool says so and refuses later steps. This is by reading, not tested.
- **Decrypted archive data** stays on the scratch storage after a held attempt, until the scratch is cleared.
- **What a record says.** There is one row for each attempt; later faults are only notes. A crash on a full WAL is recorded on lines 106 to 108 together. A full disk reported by PostgreSQL is always a qualification failure. PostgreSQL gives no cause when writing its relation cache file fails, so a real quota hit there can be missed.
- **No product caller** yet handles a fault at the start of a database. F-PB2-08, F-PB3-06, the open points of F-PB5-08 and the notes of F-PB6-04 stay named limits.

## One reading the owner confirms

When the anchor or the verifier hits its limit for temporary files, this counts as reaching a hard limit. It gets a qualification-failure row, on line 108 or 111. The source cluster is left out, because it may not spill at all.

## Bound records

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_PB1_2026-12-22.md` | `c6a02315ee5002d3282b610f41cca6e74315cbf73db9bde5917aff870bad57cb` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_PB1_R1_2026-12-22.md` | `e6f5bab915f45dedcf22b0ddbf92617c7f0247d4407415ed8db0cc4faee4e5d1` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_PB2_2026-12-23.md` | `1985d5f0795b37fc996c92072cd730aa85584372daab6e7324dd4491703c3461` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_PB3_2026-12-23.md` | `6856ecbf231bfdd9e3d2524837776041dd74b9e55910e892cada62b07760de55` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_PB4_2026-12-23.md` | `fec7bcc34581bc246a67ed599cf06b6211ac04f4315e88796350c4d4fa02cf20` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_PB5_2026-12-23.md` | `4fe7b34fb16d6cff3faca16822a617759fc4768f57d2f7a8b86b3913b4f51ac5` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_PB6_2026-12-23.md` | `29c694dec6a75523bc81453f1469cf0eec170b932232290ffb6196b075724816` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_PB7_2026-12-23.md` | `164e0ec0132d412c803fec95387d2832fdc791ea300cbc60a5387fbd5c4a7af6` |
| `workplans/active/UPMS_Gate_B_R13_r12_PB1_Claude_Review_2026-12-22.md` | `7fb1b20992d9933965629f85b880796f5134764f274268ccbda1d7aa75c277f2` |
| `workplans/active/UPMS_Gate_B_R13_r12_PB1_R1_Claude_Review_2026-12-23.md` | `6dcd7a0f977cf4ae1f6a0305a7c4319c3c90c56e60010e9e6ad0d82227cee395` |
| `workplans/active/UPMS_Gate_B_R13_r12_PB1_Review_Disposition_2026-12-22.md` | `414306ffc08a0d404a73333b7a1b1f97a98c5a567539705f17865dd0fcc300c1` |
| `workplans/active/UPMS_Gate_B_R13_r12_PB2_Claude_Review_2026-12-23.md` | `f31384c06942b89551703e4a1c15dab0af4c68ccc1f4ab5fd28a3998a977c00f` |
| `workplans/active/UPMS_Gate_B_R13_r12_PB2_Review_Disposition_2026-12-23.md` | `ef1c235f7559f3a23aea5c9e0af417ade9af6eb0af583ed5396e11a71dcacb16` |
| `workplans/active/UPMS_Gate_B_R13_r12_PB3_Claude_Review_2026-12-23.md` | `95ea3d9916d45979c2216e4010e0229ca41a35340820ecc97fef5cbee81eb303` |
| `workplans/active/UPMS_Gate_B_R13_r12_PB3_Review_Disposition_2026-12-23.md` | `510efab259c85aa06e50822791ef4eb940aed52feb79cf2a48dee90e077034f2` |
| `workplans/active/UPMS_Gate_B_R13_r12_PB4_Claude_Review_2026-12-23.md` | `eaad98ad28541941f060115d39a2e11fb2ebb109bb4870f9b67e2779f0c8913b` |
| `workplans/active/UPMS_Gate_B_R13_r12_PB4_Review_Disposition_2026-12-23.md` | `c56ac2d2e1ed83c268b1b2d37660dd5efe5730df1fbf878338aded3de924e2b3` |
| `workplans/active/UPMS_Gate_B_R13_r12_PB5_Claude_Review_2026-12-23.md` | `be028b75c4a4d4eb54cc6a94350e7de72c8eec3a9d90400d2b2bee17dd9ebc41` |
| `workplans/active/UPMS_Gate_B_R13_r12_PB5_Review_Disposition_2026-12-23.md` | `74f2cdc69c56d404d6c423132e48a6cbe381c20f9c7ddd6517c8f704bc8800e9` |
| `workplans/active/UPMS_Gate_B_R13_r12_PB6_Claude_Review_2026-12-23.md` | `6f77a94089de32a0ddd2b530b8cf4b7872325147e82db1128eb202b469c01fdb` |
| `workplans/active/UPMS_Gate_B_R13_r12_PB6_Review_Disposition_2026-12-23.md` | `0b86a3b8ac1ff56f023d2658e931112a96a7ed1e6dadf62d0442122e319dd608` |
| `workplans/active/UPMS_Full_Suite_Record_f4f4870_2026-12-23.md` | `3c7232965a63f2fedf7bb146111859e52ea60587219ca953023f9dd40f9069f8` |

## Authority

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Owner_Binding_Gate_B_Rounds_A1_A2_L2_Stop_Signal_2026-12-22.md` | `f98fa70d78b68f29e940a34f3530a7d8dd873387924a030c6c4143cc322648e7` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md` | `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md` | `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51` |
| `workplans/active/UPMS_Owner_Endorsement_Gate_B_R13_Scratch_Use_Exclusion_r7_2026-12-21.md` | `26413861626614ff0a04a42ba117593e7a257b9835e6176a3cf0338c3c038915` |

## Code bindings (`28c078c` to `5bcadc6`)

These rows replace the rows of the earlier Gate B bindings for the same files. `src/upms/archive.py` holds only Gate B changes since `28c078c`.

| Path | Before | Bound now |
|---|---|---|
| `ops-draft/upms-luks.sh` | `ab6a2255ae786b9dd0bbe4db4533733838b980479133096592a3273b655cd59b` | `ef27d0530f32de6c698a486e083c57fa5f379d6e768594e90904f5692973afe7` |
| `src/upms/archive.py` | `724f1349880c7692ff6214a82255f332e367f1ab422d5ec7e908abe39c61b3be` | `69669d73552a949c1b39dcbe89f1e9aadbef11100d055453355fe30515cdcb04` |
| `src/upms/gateb_adapter.py` | `836e3706a72e656974edc0727253d818e35524b09312c7aa058c581eb383a9b4` | `67d6d23fa034ab9ea72eafc88fdfdf6f744e39a4f6376ef31e2c23859d6b8b9b` |
| `src/upms/gateb_b0d_launch.py` | `c5d7ca3dbbd6d793c07a983707999c2a04cd73e430f92957b717d65af624dc1f` | `1fd48a1d35d573f2d419dbcceee5614263b7750b9d6a05bea6f98bda24349a84` |
| `src/upms/gateb_b3_capacity.py` | `b9c68ce5034252bc1d4434f94ebbc3aab76ad54d5fd46f14cc4b68ec74d6695f` | `8ff36d0f074e9e81cd124d22b6f4ad25ca82e59c311309e712752bdad30762c1` |
| `src/upms/gateb_b3_glue.py` | `388bfe8d97b7f1b849f0b9426ebf21b6afc6ffba57fe862a366658dc48b6301b` | `6af9218d745bf43613b9e8736dc41a7493251c5003b84a2ac372f3539c534932` |
| `src/upms/gateb_b3_helper.py` | `8af0cfa5ffae01d78d5d2a6da1187dbad447a90b7e51b315305901ddbac67e53` | `00a0d949ab7914b3678417e3e65a32a2afd09c5b82b1e0683a1253542578846b` |
| `src/upms/gateb_b3_workload.py` | `8e028ea74979f7d009d8406931bc5dd0852d5debb061f5eac04c70420c13b4d4` | `88eeeccc28a62c7d15862383855fe3fe6be2a69dd23dbc7344da8f89131b846d` |
| `src/upms/gateb_entry.py` | `9f094c3e409fc45f8016fbed267f84d2feb13617aaffbed0ade6ce2d676cae07` | `2fb3f97a6867d6cfc091e4a29c312e7e9ecad5eb2cdff95c60fd7ba7124201f3` |
| `src/upms/gateb_host.py` | `93509f94778c353b38fd6f602b9f707aa66324e9d0fd4cfb2cff026d18da5673` | `b64ddfdcbf3ccd6e8c4e035e462e2cfb0fa3ae33c4b4744d625660a9892d8d50` |
| `src/upms/gateb_nonce.py` | `d5dc0bca8dada980883168c75e76339c8b1092e7303f59c6c79123e61ab17b26` | `072537595f2df36dfbd834c20f78f1363e7e4699124ee03ea97d1aebb3422fb6` |
| `src/upms/gateb_recovery.py` | `af9a9538631d432f6470c6198f71cd1eaa4381f5a6b11528a3f45725b5abfb81` | `e90c750eb0111090a082820513d8fc3f7475e0aa5ecc1ea54e882872a7acd801` |
| `src/upms/gateb_scratch.py` | `5e61c1e5d202b27f3df7fb724a188fe49a12f1b62ebbb733721f2c758f9ae62f` | `6cec726a06d38b2d17e14e391b8aee0c68ab14b9e148f735995173442abc6877` |
| `tests/test_gateb_b3_capacity.py` | `6634f03557d9323a2da947980578d035e326e1751a8e77986cc4a8fe35c6982b` | `fe0e95615f8cec7a7476a290eb3405b72a2e38d761b042ad0eccbf94d8888c7a` |
| `tests/test_gateb_b3_glue.py` | `2c50ff51cfdfa95cc310ff3b3a190bd7fa956ec14e573aaab39d3a16ad892d51` | `989944a493a5cb3ae2dc08d0333dcafaa02cf61d616b87d9c9e9c374c417c222` |
| `tests/test_gateb_integration.py` | `67741eb2669e2ffdff124015530728c165281ec70d7d1a053036b67b62ceb87c` | `3007b64d5dbf14259aba7b91a7c0b93a4523625552eba6fd923dc79fef0c00a4` |
| `tests/test_gateb_nonce.py` | `d2b21d64e663d8b0b47710bf844fdf6ffa237042ba379b460214c998c8eb768a` | `ea7476bd208cdd01eb313b003fdc8896a2c76d95a959f0b8bb447f270972b232` |
| `tests/test_gateb_recovery.py` | `b0948f5f7508efb9d84451e8168546f057b5bc90132214fcc8f884129d37640c` | `bb3cb0fde71f71469be3191d5a10ef17a81b60ff0e2a1c359e82c4d497c4cfed` |
| `tests/test_gateb_routing.py` | `75bc53b667cb4b339ceed89e26be1c29e1efe0a99a8730e02970bcdb025561d6` | `d7d2d6789c01ec972ea8a41ed28a30d2140071c22071d6c4403f42270c89eab2` |
| `tests/test_gateb_scope_a2.py` | `0bba19f59e6aa0cf0cb0595a39bdaebf1b0756337e4690d1a8124039143dac66` | `c04d40e5f7335d356eda5ff622ece402960596c6b0da22d4806f3dd5a7d0da6a` |
| `tests/test_gateb_upgrade.py` | `ee8cc4573b895508c285ee61e8daae5290d63224b914ba4a6e1ca59d89f687e3` | `d35d7f0b385faef3b7b391975e3a6a032174ffc2fa44466f9c380ae599dd3cca` |

## Conditions carried

All conditions of the earlier Gate B bindings stay, except those that these rounds close: F-SR-04, F-A0-02, F-A0R1-02 and F-A0R2-02. All holds of the ratified package, R13 r12, layout r5 and the sparse amendment stay. The manual exit for a backing file without a recorded identity still needs the owner's confirmation before installed `setup`.

## Independence

Codex wrote part B. Claude agents reviewed it, and Claude wrote this record. The record states the owner's decision and accepts nothing on Claude's own authority.
