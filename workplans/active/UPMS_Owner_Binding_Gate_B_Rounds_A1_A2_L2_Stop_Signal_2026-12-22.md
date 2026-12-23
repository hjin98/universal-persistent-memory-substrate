# UPMS owner binding · Gate B rounds A1 and A2, layout round L2 and the stop-signal repair

22 December 2026 · SSDP 7.2.1 · Product owner decision, recorded by Claude (Opus 5.6)

## Decision

The product owner answered **"Yes, bind all four"** on 22 December 2026. The question put to them was: bind rounds A1 and A2, layout round L2 and the stop-signal repair at `28c078c`, for test fixtures only.

This record binds the code at commit `28c078c4c131a3f95023d07faadee80ea33a0539`. It is **fixture-only**. It grants no installed permit and lifts no hold. It follows the binding of round A0, layout round L1 and the sparse-file rule at `5e0ee46`.

## What it implements

| Part | Content | Authority |
|---|---|---|
| Round A1 (`0e33692`, `3f91e35`, repairs in `a8d00bd`) | Nothing else may use scratch storage, and its last use is proved at every enrollment and teardown entry. | R13 r12; disposition r7 with Erratum 1 |
| Round A2 (`4b9ca08`, `7a60231`, `a3c482f`) | The table of scratch scopes, their fresh generation and replay, storage record version 2, the setup checker and the adoption walk. | R13 r12 |
| Layout round L2 (`a8d00bd`, `28c078c`) | The socket's parent folder may not lie in a protected allocation. The checks that L1 held for L2. | Layout r5 |
| Stop signal and tracer (`cbf744a`, `50a5cfa`, `d8a8b10`) | A stop signal given to any thread stops `upmsd`. The start-up tracer survives a killed task. | Defect repair of F-FS-01 and F-FS-02 |

This completes part A of R13. Part B is not started.

## Evidence

| Item | Result |
|---|---|
| Round A1 | Claude review, recheck and review of R2: the last one PASS, all findings repaired |
| Round A2 | Claude review and review of R1: PASS with repairs. Check of R2: PASS, no findings |
| Layout round L2 | Claude review: PASS. Check of R1: PASS, no findings |
| Stop signal and tracer | Gemini review of `50a5cfa`: PASS with repairs. The repairs in `d8a8b10` have no review from another model family (below). |
| Full suite at `28c078c` | All 229 parts passed, with 1 skipped test and 4 expected failures. 127 parts failed in the first run because the disk was nearly full, and passed in both reruns. |

**The gap in review.** `d8a8b10` changes a few lines of `daemon.py`, so that `shutdown` also runs when serving fails, and two places in the tracer. These are the repairs Gemini asked for. Claude wrote them, and no other model family has read the result. The owner was told this before the decision.

**Erratum 1.** Claude drafted it under delegated authority (D-147), after a serious challenge by GPT-6.2 Sol. It allows fewer hosts than disposition r7 did, never more. Codex implemented it, and Claude reviewed that code. It has no separate outside review.

## Bound records

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_A1_R2_and_Layout_L2_Claude_Review_2026-12-22.md` | `6863e7c480144ca8e5b15c3a0d08f9e15e6e070461feb7961464a157a97c533c` |
| `workplans/active/UPMS_Gate_B_A1_R2_and_Layout_L2_Implementation_Report_2026-12-22.md` | `69a8cc3e8b5b6f5caac97862b5dcd344041940d560c36333d8db2473b0a61a05` |
| `workplans/active/UPMS_Gate_B_A2_R2_and_Layout_L2_R1_Claude_Check_2026-12-22.md` | `9dc1d5dac460d49030a3a3628c5b5fa95a74fb178b0d425ecc1d43ca7f5d3b8b` |
| `workplans/active/UPMS_Gate_B_Full_Suite_Record_28c078c_2026-12-22.md` | `9676092c92431bb19411b521831171fca34b4a464ba949ecf586f73262da844b` |
| `workplans/active/UPMS_Gate_B_Installed_Data_Dir_Layout_L2_R1_Implementation_Report_2026-12-22.md` | `3c156640973300555c8ad51e73e02ceebc6672da2a7ad8d148ca75d1cc564b19` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_A1_2026-12-21.md` | `4a5a07f66d80a1121172d3cd3d2b5ea1a2593ba4d30e08fc5a1ea7ecb05001bf` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_A1_R1_2026-12-21.md` | `c23d4fc3cc72fe5dbf8ea556a900654f997f1e71c2870697a4b46a9bf94be46f` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_A1_r2_2026-12-21.md` | `0f4799fd7eb0099bcd961b7fef32c3342680139e72fec73d50c6d7bee9a9f373` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_A2_2026-12-21.md` | `f050d6e03fc8dbd8d23b042907b2df24f06c8145ea88df8959a5b26709f366c7` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_A2_R1_2026-12-22.md` | `b92345c0cc085a1986d1a0af93adeefd4ae33dc787b9a588c7c9120470d93013` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_A2_R2_2026-12-22.md` | `d7e2dce0fb1e57d722b0cf8d2719961c0fe3e5562e9148a55bd75c433c69baca` |
| `workplans/active/UPMS_Gate_B_R13_r12_Round_A1_Claude_Review_2026-12-21.md` | `5b6053c1e1c77d63bd56f0a0244605a85e9c9da714236f352b8d29bca03114af` |
| `workplans/active/UPMS_Gate_B_R13_r12_Round_A1_R1_Claude_Recheck_2026-12-21.md` | `45036eda3a087773668a67299113a2db341b4661a7c4e7a78a85fc1fc3d8cc7e` |
| `workplans/active/UPMS_Gate_B_R13_r12_Round_A2_Claude_Review_2026-12-22.md` | `990b739c334c524860494b6c4e41ca41a98e88ad3f02dddbf70f244af37e5a52` |
| `workplans/active/UPMS_Gate_B_R13_r12_Round_A2_R1_Claude_Review_2026-12-22.md` | `5654efb2a0ef15112c4ae0e49754025dee783185718ee9a8fe1ebb86d67610c6` |
| `workplans/active/UPMS_Stop_Signal_and_Tracer_Repair_R1_Gemini_Review_2026-12-21.md` | `4d66428832a7cd7ca3477a408af30e9c04b6398a9d58c56782effb88371a0378` |
| `workplans/active/UPMS_Stop_Signal_and_Tracer_Repair_Report_2026-12-21.md` | `cc1f3277353ce4896ccc707b07e3e088cb6a47ae39be1aa15de385d8711dc98e` |
| `workplans/active/UPMS_Stop_Signal_and_Tracer_Repair_Report_R1_2026-12-21.md` | `7808f1dfbfd0f4cb60e1c2f367f372a1b8e1d97d2cb1929910e747669e7859be` |
| `workplans/active/UPMS_Stop_Signal_and_Tracer_Repair_Report_R2_2026-12-21.md` | `7ede3d41f0ba0f0ddcb1e9a2495ae87874eb5ab33c93d31567353ead889d7f28` |

## Authority

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Owner_Binding_Gate_B_Rounds_A0_L1_Sparse_2026-12-21.md` | `85574eb240d95a428d8d6674a1c8c364623c8d4d0b1ee715b30838da5af57c77` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md` | `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6` |
| `workplans/active/UPMS_Owner_Endorsement_Gate_B_R13_Scratch_Use_Exclusion_r7_2026-12-21.md` | `26413861626614ff0a04a42ba117593e7a257b9835e6176a3cf0338c3c038915` |
| `workplans/active/UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r7_2026-12-21.md` | `376ee7c5d33f5437bfc58070e6e7154351c25f6c74335ec19157c46b4cadcbc3` |
| `workplans/active/UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r7_Erratum_1_2026-12-21.md` | `93f5373d3534d2354dc310c44a96d40190389d6bc153d8fb17e72ab9510bf294` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Installed_Data_Dir_Layout_r5_2026-12-21.md` | `11fc739dc2974a02b7052a15d49dfca408561e725594902d009fc02cd82105c8` |

## Code bindings (`5e0ee46` → `28c078c`)

These rows replace the rows of the earlier Gate B bindings for the same files. "Before" is the file at `5e0ee46`, whether or not an earlier record bound it.

| Path | Before | Bound now |
|---|---|---|
| `ops-draft/upms-luks.sh` | `199c65c9efb6742e015112e3c7bd676791673131d04a50efa723a3a77bc88166` | `ab6a2255ae786b9dd0bbe4db4533733838b980479133096592a3273b655cd59b` |
| `src/upms/archive.py` | `4e9fc45b70dbb16c008d0b86a1575d344b4a1307880618428aa540eb1da98718` | `724f1349880c7692ff6214a82255f332e367f1ab422d5ec7e908abe39c61b3be` |
| `src/upms/daemon.py` | `9279eda55735c47e92b89c30865d5b5e9bf392a8fb063f455054ba70d94b176e` | `ed5791ee26fc34f2d5335855868789d9acd5aecede3c29644649255264a47935` |
| `src/upms/gateb_b0d_close.py` | `06863390d33659383c74b1e4eed152a95420836b955c0e522c8a129286e32983` | `c11aaecb43bb15363363f07104b306e441f350b990951728d2381c92a5da718d` |
| `src/upms/gateb_b3_capacity.py` | `71fa923c81be2438b1ab1085d9bc88efd9557201b2d34c05a39ba3e4b9127592` | `b9c68ce5034252bc1d4434f94ebbc3aab76ad54d5fd46f14cc4b68ec74d6695f` |
| `src/upms/gateb_b3_glue.py` | `7301c5ace35756d67c0a5548a0783f80c806747572ae17a0695c09a199de7cb4` | `388bfe8d97b7f1b849f0b9426ebf21b6afc6ffba57fe862a366658dc48b6301b` |
| `src/upms/gateb_b3_workload.py` | `35309ef0b1e31f77ea1d7c91df75618df5f00fbfdfe5823eeb9c8511ef2d71ac` | `8e028ea74979f7d009d8406931bc5dd0852d5debb061f5eac04c70420c13b4d4` |
| `src/upms/gateb_entry.py` | `57d670b80698fb4477c9d8b58986aa9e30d47330bfda971f894061c582ddfabd` | `9f094c3e409fc45f8016fbed267f84d2feb13617aaffbed0ade6ce2d676cae07` |
| `src/upms/gateb_host.py` | `607599a99a70c5f5ae898c7e90bbf491ae1237265abf0185d16de88a8190b542` | `93509f94778c353b38fd6f602b9f707aa66324e9d0fd4cfb2cff026d18da5673` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` | `f0a88fb437734c700c6b04c7489ea87f984a3ebf10f378499d5cb97d29eae13e` |
| `src/upms/gateb_proc.py` | absent | `d84cdf6cc4c3bfc6ad2ab84507510b3efbd4b0a8a736cafb9334c89d1271f046` |
| `src/upms/gateb_project_quota.py` | `2b0080ddf42f227b82582ef0bcfccbd2960d9829ceb55b2e644becbffbc7158f` | `b6571324f1cad8a4a9f4d5e0f3a01119eba6f89f92001960923f4b96706cbab4` |
| `src/upms/gateb_recovery.py` | `837f190215a24758fdd920a90cd780c9f3c803f957631aed88efcc9f90e9456b` | `af9a9538631d432f6470c6198f71cd1eaa4381f5a6b11528a3f45725b5abfb81` |
| `src/upms/gateb_scratch.py` | absent | `5e61c1e5d202b27f3df7fb724a188fe49a12f1b62ebbb733721f2c758f9ae62f` |
| `src/upms/gateb_storage.py` | `37a041c211b03afe8ba225532a2682f4a4f11a1bff53dcf459f7ac288ec1b24d` | `a79337229a726f569946e66498330e52dc847430605d89c39283f877e1537d36` |
| `src/upms/restore_command.py` | `768c3a04a2c0db22c1455bf7f34edbccb2181889d9893ba348a67a30678ac13e` | `d7bbe8e5f1e5125384634135a9a553014e12bcf74b391d7aa73c5a10d938db55` |
| `src/upms/upgrade.py` | `7cc48208540b5b4b1dce7da1ba3a33c0eeb75fc811747babf7aa7f7848fe5d0a` | `18d6b0ace5beb264f6f2a7321d82abc0506a7af886a51b4cf9ef324ea6292540` |
| `tests/gateb_owner_stub.py` | absent | `77a32c463c1da9f06de63d499ef62a1b09ac03a1cd3eb3d6e852cc1b4afc8c4b` |
| `tests/gateb_quota_stub.py` | `cdf4d7ecee452f35089ead5e7b1b3e9f1ded30cae7264838b836063b7b2db56c` | `ddbdef6d509bc30b205763d321935aee1cef1bd0dcf7a0d5c74aa8b989df9b1d` |
| `tests/review_mutants.py` | `ac226920321c1b3e63387d824ac582682f89e228dcebc0ddd6cc82c4a59334f2` | `3d3d5f16a6ff14573ce8b8788a0262eec9ce0f9898a3f27bd5132cdfdcc3f77b` |
| `tests/test_gateb_b3_glue.py` | `8f000037b6498f27ab27b9004a6c1b89ed9f5155b832237366e41ceffeac75a6` | `2c50ff51cfdfa95cc310ff3b3a190bd7fa956ec14e573aaab39d3a16ad892d51` |
| `tests/test_gateb_enablement.py` | `14d76eda103f69e4b1dee8a044c3e60131ad0d676d663b76f5851b29524fd8af` | `dc875cc4bf3114a377a75d8b44bf87800e19bd4d5acad4cfdff9b357febee256` |
| `tests/test_gateb_host.py` | `be69b129e9792bfcd9eee86bece791790f9000974c38ec08bed4841246d76733` | `21b890896f9b3152e729068ab2c8b72465079da3daaf541f5c9489d4fcddcfca` |
| `tests/test_gateb_integration.py` | `ef16dedfabe4e1740bcced297c817a9d75ed911cdbd682184941184bde2015d7` | `67741eb2669e2ffdff124015530728c165281ec70d7d1a053036b67b62ceb87c` |
| `tests/test_gateb_layout.py` | `056e89aafc815528ed9394757b9733c318d17f4e1f0eac1db25db5d8667ce70a` | `44329ea552a6a724197a77b7ce1e7db50a871fd093721818159f10ff758058d8` |
| `tests/test_gateb_owner.py` | `265cfe06979134ca5375bc32a69149a51d7f02abcd313676831e42aeda70a001` | `1db20fbe0a9331e914b1ef1ae4ff62d42f016573a46be2528eae9e3d8171d8ae` |
| `tests/test_gateb_recovery.py` | `ec28393a70642bd6045c0b21c2016e0f6b7a1a919814db662cc4437f166b9171` | `b0948f5f7508efb9d84451e8168546f057b5bc90132214fcc8f884129d37640c` |
| `tests/test_gateb_routing.py` | `23b9c8215c4c73d5e4b9fb21f2112e419e45216aa01eddabbcf1670d95691704` | `75bc53b667cb4b339ceed89e26be1c29e1efe0a99a8730e02970bcdb025561d6` |
| `tests/test_gateb_scope_a2.py` | absent | `0bba19f59e6aa0cf0cb0595a39bdaebf1b0756337e4690d1a8124039143dac66` |
| `tests/test_gateb_storage.py` | `945b785358eaddfe95a02800d285eb4799c14e237cfb9debb1897329dd741a7d` | `a55ce11dfa62ff0ce2f8752777cdc5ffd76ab845557c373a95170af3ddcc948f` |
| `tests/test_increment16b.py` | `f2ff673294523f8b4de19738d09091744a90bbc748f70bbae8df80b85dcd1480` | `261671ba52239d0799cc092f3eff718becea3931dda9923ec7ba42f9aa4b37b4` |
| `tests/test_increment16c8a_db.py` | `55e8182c08b67b9709d613f82336188f44207e317dc64075a14c0b940d8b9fd1` | `4d3f282379f062cebaa21f5d115b3da1f65588dfa80ea81ebf14a54a5486b705` |
| `tools/hostcheck/trace_upmsd.c` | `4dac8e8346be53888a7f6e0ed102c41bd2cb43b0db113b3596d5aad6fec3e196` | `91b103b21309c6c93238c993f182ccce285c35d4ab817d18efe927d514c6c1fe` |

## Changed refusal orders (F-R2L2-03)

- With a misplaced socket folder, `enroll` and `--reconcile-gate-b` for an unmanaged instance on an enrolled host now answer `target_allocation_unproved`. Before, they answered `no_owner_authorization`.
- In the owner tool, a bad scratch slot now wins over refusals about backing allocation, preallocation, the key and the instance slot.

## A backing file without a recorded identity (F-R2L2-01, F-A2R1-05)

If `setup` is killed right after it creates a backing file, the tool cannot prove that the file is its own. `setup` and `teardown` then refuse and change nothing. The way out is by hand. These steps are a proposal. The owner has not confirmed them, and must do so before installed `setup` is permitted.

1. Check that the file's name equals `allocating` in the owner state, that no identity is recorded for it, and that it is an empty file owned by root.
2. Remove that one file and nothing else.
3. In the same boot, run `teardown`, or `setup`. After a reboot run `setup` first: `teardown` alone refuses `held: teardown requires the setup boot`.

A teardown that was latched before a reboot stays held. The only way out is to remove the whole unfinished setup by hand. No enrolled data is involved in any of these cases. Installed `setup` still stops before it creates any file.

## Conditions carried

**Closed since the last binding.** F-FS-01, F-FS-02, F-L1c-01 to F-L1c-04, and all findings of the reviews above that asked for a repair before binding.

**New or still open.**
- F-R1-05 (Low): workers start although a stop came first. They end by themselves.
- F-R1-06 (Low, older): SIGINT after SIGTERM does not wait for the archive. This is a contract question for D4 0.77.
- F-R1-03 is declined on purpose: the signal handlers are not put back, so that a second signal cannot end the process while it closes its database.
- `status` and three readiness reads now show `scratch_scope_unproved` for a malformed mount reply, without the reader's own detail.
- `_check_postgres_scratch` compares the device twice. Remove one when the file is next opened.
- F-FS-03 (open) and F-FS-04 (Low), from the suite at `5e0ee46`.
- R3-S1 to R3-S4 and witness 4 of the sparse rule.
- F-SR-04, F-A0-02, F-A0R1-02 and F-A0R2-02: R13 part B.
- F-A0-08 (Low): stale anchors in `tests/review_mutants.py`.
- The suite at `28c078c` adds no finding.

**Earlier conditions.** Those carried by earlier Gate B bindings stay, except where these rounds close them. All holds of the ratified package, R13 r12, layout r5 and the sparse amendment stay, including installed `setup`, `open` and `teardown`, and installed restore.

## Independence

Codex wrote rounds A1 and A2 and layout round L2; Claude agents reviewed them. Claude wrote the stop-signal repair; Gemini reviewed it up to `50a5cfa`. Claude drafted Erratum 1, this record and the suite record. This record states the owner's decision and accepts nothing on Claude's own authority.
