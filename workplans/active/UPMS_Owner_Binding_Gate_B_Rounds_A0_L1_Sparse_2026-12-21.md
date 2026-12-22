# UPMS owner binding · Gate B round A0, layout round L1 and the sparse-file rule

21 December 2026 · SSDP 7.2.1 · Product owner decision, recorded by Claude (Opus 5.6)

## Decision

The product owner answered **"Yes, bind all three"** on 21 December 2026. The question put to them was: bind round A0, layout round L1 and the sparse-file rule at `5e0ee46`, for test fixtures only.

This record binds the code at commit `5e0ee464eeec0402f55bfba0d09a7b0ab58bcd66`. It is **fixture-only**. It grants no installed permit and lifts no hold. It follows the binding of round B1-E at `a25a228`.

The binding is of the bytes at `5e0ee46`. Round A1 of R13 part A (`0e33692`) later changed four of these files (`upms-luks.sh`, `gateb_b3_glue.py`, `test_gateb_owner.py` and `test_gateb_integration.py`) and is **not** bound here. Its repairs are in progress.

## What it implements

| Part | Content | Authority |
|---|---|---|
| Round A0 (`cc6ec3f`, `072bd36`, `1c382bd`; repairs B-2 and B-5 in `aef1190`) | On a host that is not enrolled, the service refuses every operand on scratch storage before its first effect. | R13 r12; disposition r7 §8 for the repairs |
| Layout round L1 (`ccbd00e`, `d221d0a`, `f60dc11`) | The first part of the installed data directory layout. What its report holds for L2 stays open. | Layout r5 |
| Sparse-file rule (`aef1190`, `55163ba`, `916b458`, `5e0ee46`) | A `pg_subtrans` segment may be sparse only after a proven clean stop, with no prepared transaction, and in the stated shape. All conditions are held between two equal readings. | Sparse amendment r5 |

## Evidence

| Item | Result |
|---|---|
| Round A0, Gemini review of `1c382bd` | PASS with repairs. B-2 and B-5 are repaired and passed by Codex. B-1 (Medium, "before binding") is declined; see below. |
| Layout L1 R2, Claude recheck of `f60dc11` | PASS for fixtures. Three Low findings and a note. |
| Sparse rule, Gemini recheck of `5e0ee46` | PASS. Four Low notes. The Codex review and the first Gemini review were NO-PASS, the second Gemini review PASS with repairs. All points they asked for before binding are repaired, except witness 4, carried below. |
| Mutants | A0: 93 of 93 caught, at `1c382bd`. Sparse rule: 33 of 33 caught, at `5e0ee46`. Tables and limits are in the annex. |
| Full suite at `5e0ee46` | 224 of 228 parts passed. Three of the other four passed on rerun. The fourth fails now and then, also on the code before L1. |

**B-1, declined.** Gemini assumed that the object store can lie outside the data directory. It is not a setting: `config.py` 129–131 always derives it as `data_dir/objects`, and the scan covers the data directory. This was confirmed again in the code at `5e0ee46`. The question put to the owner did not mention B-1. The owner had endorsed four points of disposition r7, and this answer is in its §8, which those points do not name.

## Bound records

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_A0_r3_2026-12-21.md` | `ce8bb6413afc0b5ebc8ead41a5a798fe19417cd2e00d87dec3fb8e631bb1bc75` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_A0_R1_2026-12-21.md` | `5073cf22c327807ac23bba006bcbd55c56c1eecb1f1a0639f0d5930fe39993e1` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_A0_R2_2026-12-21.md` | `dbff402c563c4d3129bb567207ae927c30ef374a09628b8be2234569c80b48f8` |
| `workplans/active/UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r6_and_Round_A0_Gemini_Review_2026-12-21.md` | `b3b44c05a3514613e71ecd6cae7a0b02723673fcd0b32a680b1da6c1da767e52` |
| `workplans/active/UPMS_Gate_B_Sparse_Status_and_A0_Repairs_Implementation_Report_2026-12-21.md` | `1e4c7326d7b6e1f5448d8434e349f246041ea4d921fc8053a0694e2a8d728f8e` |
| `workplans/active/UPMS_Gate_B_Sparse_Status_and_A0_Repairs_Codex_Review_2026-12-21.md` | `11fcf02deadd4fff976120a19a2c0e3d5246599a9fb1150976ce1ee8e3dcdc9a` |
| `workplans/active/UPMS_Gate_B_Installed_Data_Dir_Layout_Implementation_Report_L1_2026-12-21.md` | `348815a7eb344117e5422094ba4b4f3a700cdf422f3908b5791f6ad4c773e68b` |
| `workplans/active/UPMS_Gate_B_Installed_Data_Dir_Layout_Implementation_Report_L1_R1_2026-12-21.md` | `4efef3e1e787b3b0bfe6e619476b5cb0b359005b936df540dd01ebc976d5fdb0` |
| `workplans/active/UPMS_Gate_B_Installed_Data_Dir_Layout_Implementation_Report_L1_R2_2026-12-21.md` | `6b653242bfc7d03da1422882392b33316198de81be76622d7723f125909512f2` |
| `workplans/active/UPMS_Gate_B_Installed_Data_Dir_Layout_L1_Claude_Review_2026-12-21.md` | `e00f2c00f2fb7b34a154a78b42419c8fb8773b820fe1d5bb538bad558e9109c2` |
| `workplans/active/UPMS_Gate_B_Installed_Data_Dir_Layout_L1_R1_Claude_Recheck_2026-12-21.md` | `72bfc08ceb5f8152da8016275e71f51d846c7e0be840ffd7fd15b1a957d64f63` |
| `workplans/active/UPMS_Gate_B_Installed_Data_Dir_Layout_L1_R2_Claude_Recheck_2026-12-21.md` | `0756bccb2d24607311afb35b8229ecfec3f2611fbe511221db41cfa6189c4e52` |
| `workplans/active/UPMS_Gate_B_Sparse_Status_Implementation_Report_R1_2026-12-21.md` | `d0d54db1896359ca4e9633fa6bd0c37eed06e31757a7ff25c7c9f02c86123f83` |
| `workplans/active/UPMS_Gate_B_Sparse_Status_Implementation_Report_R2_2026-12-21.md` | `d529dd35823b417128aa787a2e893bb1ec81f206ae0c185d811402091f564b03` |
| `workplans/active/UPMS_Gate_B_Sparse_Status_Implementation_Report_R3_2026-12-21.md` | `9f209fd979d514fc3fcbceab9c63a5196996951078593ee5c96721709c95e179` |
| `workplans/active/UPMS_Gate_B_Sparse_Status_R1_Gemini_Review_2026-12-21.md` | `9af4559e96b0a111283b4284d9bf35c78777c8d8ebcf8ad4fdd350087d7e2566` |
| `workplans/active/UPMS_Gate_B_Sparse_Status_R2_Gemini_Review_2026-12-21.md` | `837dfccda2314164b56fbbd096209726fb327c024779a3373bb40cc14249b354` |
| `workplans/active/UPMS_Gate_B_Sparse_Status_R3_Gemini_Review_2026-12-21.md` | `f0a2ddba3e1d1460083457cd4590b97eccdd6d86c66e9d6ea0bfdbd74a4c084c` |
| `workplans/active/UPMS_Gate_B_Full_Suite_Record_5e0ee46_2026-12-21.md` | `6aacce34767922ebffbaab52e409bf174adc3f0fb92487c66b041d26619facdf` |
| `workplans/active/UPMS_Gate_B_Binding_A0_L1_Sparse_Mutant_Annex_2026-12-21.md` | `f9c4cae1ad131c080aeafeeb4d4f43f4b23528349413771a0396328af1e10946` |

**Hash difference (F-L1c-04).** The L1 R2 report cites the earlier Claude recheck as `f2f8176a2c9aba63ba1c7b5eb75c7cce9debe074425679c8808e03f602c3fa9d`. The committed recheck is `72bfc08ceb5f8152da8016275e71f51d846c7e0be840ffd7fd15b1a957d64f63`. Codex worked from an earlier copy in which the integration result was a placeholder. This record binds the committed file.

## Authority

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Owner_Binding_Gate_B_Round_B1E_2026-12-21.md` | `0d9ed17e19d11a5edd222fad701ff3e394f941ff23bf7c22ef02a635fab9dd85` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md` | `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Installed_Data_Dir_Layout_r5_2026-12-21.md` | `11fc739dc2974a02b7052a15d49dfca408561e725594902d009fc02cd82105c8` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Sparse_Transaction_Status_r5_2026-12-21.md` | `d35149332c33818f90267cd73d2b62646a3df35f7d2f41d34247645a27260171` |
| `workplans/active/UPMS_Owner_Endorsement_Gate_B_R13_Scratch_Use_Exclusion_r7_2026-12-21.md` | `26413861626614ff0a04a42ba117593e7a257b9835e6176a3cf0338c3c038915` |
| `workplans/active/UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r7_2026-12-21.md` | `376ee7c5d33f5437bfc58070e6e7154351c25f6c74335ec19157c46b4cadcbc3` |

## Code bindings (`a25a228` → `5e0ee46`)

These rows replace the rows of the earlier Gate B bindings for the same files. "Before" is the file at `a25a228`, whether or not an earlier record bound it.

| Path | Before | Bound now |
|---|---|---|
| `ops-draft/upms-luks.sh` | `6a0fe10799b6c65922fb72685ff4f3705db7e407a6c6f717f3ffa2b8eec30c7e` | `199c65c9efb6742e015112e3c7bd676791673131d04a50efa723a3a77bc88166` |
| `src/upms/archive_ops.py` | `7c8e83676a2f9e33f9d4965ad486b1d7b2d2c70da3a730c613052e07f6e889c2` | `f4c721cde2e82345e280349601c4848eddaf64eedef8e18df7b7f64c71ab1bcf` |
| `src/upms/backup.py` | `006ac51a39e2df3feceb342070998c7ab5c80fcfc95862d34ac4a6aa4473b1a4` | `7d550b08f7dc8ffb49d551ebf81ac8b96766e1ff3705bc9acc547067cee4bdf1` |
| `src/upms/bootstrap.py` | `5be25b9c903e940180cd8df0b4408d8e136cb4faa4e04a13a3386aa8f07b724f` | `8d07ad41b81782c4290fda43c55fd904ff25eeced6db1146974bac78964f8ee3` |
| `src/upms/daemon.py` | `e02b60fca910e34520d06b67f18ea60d53d95cdd46706b43557021eb529c87f2` | `9279eda55735c47e92b89c30865d5b5e9bf392a8fb063f455054ba70d94b176e` |
| `src/upms/embedding.py` | `48bc8939c50fbb743ccc81a97ece6d67860430fc3a665908cb6d484182080ce2` | `d46437a0aa85a3a90521c1947036900f062c454374d61c144247b8cafd254d80` |
| `src/upms/gateb_b0d_launch.py` | `c9da1463aafa4b11df02fe4c841627ed73285d651f23bea518c7580f3729401d` | `c5d7ca3dbbd6d793c07a983707999c2a04cd73e430f92957b717d65af624dc1f` |
| `src/upms/gateb_b3_glue.py` | `dd3a417aa000cfb27f5bfa829954e550cbfcbc05d0d80f88ce71c9e59f29a705` | `7301c5ace35756d67c0a5548a0783f80c806747572ae17a0695c09a199de7cb4` |
| `src/upms/gateb_b3_helper.py` | `9134ecd8f1aa5534e1773085846c82c9097993198f3825a65fb54839fc8b09f6` | `8af0cfa5ffae01d78d5d2a6da1187dbad447a90b7e51b315305901ddbac67e53` |
| `src/upms/gateb_b3_workload.py` | `d4080d5d2310641191de732dbf91a9511179aa455bf6d0e7d4857ad1d31cf2a7` | `35309ef0b1e31f77ea1d7c91df75618df5f00fbfdfe5823eeb9c8511ef2d71ac` |
| `src/upms/gateb_entry.py` | `e5033e5c8c59571b4bf9c2c3275f7be6465a294b44df210afb24852d6800fe64` | `57d670b80698fb4477c9d8b58986aa9e30d47330bfda971f894061c582ddfabd` |
| `src/upms/gateb_first_write.py` | `9862f3d3b6470a14d588127f2eb1a0d4302bae921fbf60ceecf66901796d7cef` | `fd18ea647ed6c91557286cc31d898506c5bd859b98a816025194ab3a5caaf451` |
| `src/upms/gateb_ledger.py` | `bf30b3b4610860ac0f620cbad2a344847cc71cd6f60aae0ba9bfd4c2a0827792` | `dadb77de26c75387493eedba1c5b78b5834ca4630d4d7bd4dc2a3a715b75d62a` |
| `src/upms/gateb_nonce.py` | `ce92b7f879ba42af7d0a9cc65a18412aef8965c99d862a93c43704ac1cd473e8` | `d5dc0bca8dada980883168c75e76339c8b1092e7303f59c6c79123e61ab17b26` |
| `src/upms/gateb_recovery.py` | `42b42b43fcd39f3ae36991d5868c1dbe0c2ea86244fbd167f0142092a9a24e41` | `837f190215a24758fdd920a90cd780c9f3c803f957631aed88efcc9f90e9456b` |
| `src/upms/instance_layout.py` | absent | `b8e4026a78920f37b563ab29a1e2e3a939cd57c0315524d02828fbc9b12b7a8c` |
| `src/upms/objectstore.py` | `4fa6c69324907ea35ff8932081375d77e71caceee4bd1d3f6f2db55f4e6b9527` | `9f2acba99997d79a9271601867c3bacc58e4dde828a3f3c3b884afd879d8bcb3` |
| `src/upms/physical_restore.py` | `e75af92d8b5fe47478e2b8fcd539519c3a70b8e1977fae7ddc02d533270b102c` | `0fe5bc46d802a983ffa46916b1a47931f2b41990d6e29b58ccbfab452dc731fd` |
| `src/upms/replica_backup.py` | `d193443a807c6da61036a6dd7fc5274dcdac441cc3e096a0e85e48f3e665e2e9` | `edb827bbb03f2c8e4581012450e5110526c6bec3033da4b4a080e5bd1a713899` |
| `src/upms/replica_log.py` | `dd084f8a48907a6dbd7c743f8d1f4e31193ea16dbe4b032b57c11e5516b21c05` | `fad3df9af4af6886e97c85a9aaeaae694167a433949ba9351c671620fc5fe9fd` |
| `src/upms/restore_command.py` | `6bbbcd2a70aa1178b1a54600fcf558a3622e93b93fce40d9f32ab471b208a12f` | `768c3a04a2c0db22c1455bf7f34edbccb2181889d9893ba348a67a30678ac13e` |
| `src/upms/upgrade.py` | `1a9620a6dea4e97511e2b61162e3cc08dcd796861609f851ccdb8e0b2cba3d0a` | `7cc48208540b5b4b1dce7da1ba3a33c0eeb75fc811747babf7aa7f7848fe5d0a` |
| `src/upms/upgrade_capture.py` | `a0c11123dad85cb3483bd29c3a5d23c9a7bde2502288d5ea433227cd4fa10c81` | `bf94f7568a87cc8f2f5cef791a1ae0e66b18c1bfecf23345373b7464d9a6efda` |
| `tests/gateb_sparse.py` | absent | `d158a614c874a418310777b991921fdf18f8f38cee7a27586a87e5d74bafdb56` |
| `tests/review_mutants.py` | `7f98515413e30601124d3040c6516ea33e8441a1b0143666e9ab0ca5ae55e3ce` | `ac226920321c1b3e63387d824ac582682f89e228dcebc0ddd6cc82c4a59334f2` |
| `tests/test_archive_ops.py` | `e696be0ba5fc4fc0f74b81bb636fd672df28a2ad561057fbeff4e8847e298f16` | `d3cdcf8eca9f482af5682f8166a0ebaad21a8221fb169b925f84f6f810dd60d6` |
| `tests/test_backup.py` | `b2e6a4b54196e236774b892ecfe767c66ea9f424b25735fd2f10fac9dacdbd9d` | `20978de733e8a69854a4f0e0c1df9ef6a1609470e5543fda6fad1138cddcf662` |
| `tests/test_gateb_b3_glue.py` | `a02bdb9bf6915d284e2f8b91bf4edb4a6a2fbb16e585e7fc91e5f597a98f720e` | `8f000037b6498f27ab27b9004a6c1b89ed9f5155b832237366e41ceffeac75a6` |
| `tests/test_gateb_enablement.py` | `1986d504c1aa2dd9937527dc8d065d40ed70b6aba9da78fa073f2f7e318efa9d` | `14d76eda103f69e4b1dee8a044c3e60131ad0d676d663b76f5851b29524fd8af` |
| `tests/test_gateb_integration.py` | `e205808e5decf0387ed4122e99719dc4194546e2301d075d7afdb6de299efa23` | `ef16dedfabe4e1740bcced297c817a9d75ed911cdbd682184941184bde2015d7` |
| `tests/test_gateb_layout.py` | absent | `056e89aafc815528ed9394757b9733c318d17f4e1f0eac1db25db5d8667ce70a` |
| `tests/test_gateb_nonce.py` | `0ef2a7cc18456e6b9b5761a15c56afa1d69b025e6bb0911d2a616a76b64afc58` | `d2b21d64e663d8b0b47710bf844fdf6ffa237042ba379b460214c998c8eb768a` |
| `tests/test_gateb_owner.py` | `d4e40d8682d8c511ff95549705e8d12095ef5ef342d578f101a7a53423341266` | `265cfe06979134ca5375bc32a69149a51d7f02abcd313676831e42aeda70a001` |
| `tests/test_gateb_recovery.py` | `7176cf9a1267204e461861b93a4ccfe0ec98f57cb46b7c77a44f37d9cf94b4a9` | `ec28393a70642bd6045c0b21c2016e0f6b7a1a919814db662cc4437f166b9171` |
| `tests/test_gateb_routing.py` | `ccbf859246c629964a07c0cb0efdd68195326166b8e8fb2ef1cdc53a43015543` | `23b9c8215c4c73d5e4b9fb21f2112e419e45216aa01eddabbcf1670d95691704` |
| `tests/test_gateb_upgrade.py` | `773e7d5d9eb6acbe9837e054a0f42b9be74ea3f1db4c69c7f768c36a7c5413ac` | `ee8cc4573b895508c285ee61e8daae5290d63224b914ba4a6e1ca59d89f687e3` |
| `tests/test_increment16c8b_db.py` | `a0aef9ae3f25d51505fad9f2d5376080199262d14d70741eb3752e68eca929fc` | `56f30b0fb7599a71bd7ce592f5eca01e513dde0263c9ee37786823e1db0c477f` |
| `tests/test_replica.py` | `8af5e6582585e28cae49e983a5b435e386f44d2c5d0e40b8ef9b519e2e045b94` | `64c59d512b16de2bfa25188f860f0c38971c77b7bec4b361a9d732034f4855a0` |

## Conditions carried

**From the full suite.** None comes from the bound rounds, as far as is known.
- **F-FS-01 (Medium).** A stop signal that reaches a thread other than the main one goes unnoticed until the next client connects. Older than these rounds. Repair planned with layout round L2.
- **F-FS-02 (Low).** The tracer of the start-up test can stop when a watched thread ends. Repair with F-FS-01.
- **F-FS-03 (open).** One leftover copy in the tokenizer memory check, seen once and not explained. A product residue is not excluded.
- **F-FS-04 (Low).** The memory scan refuses when a region is unmapped while it reads.

**Layout round L1.** F-L1c-01 to F-L1c-03 (Low) go to round L2, with everything the L1 report holds for it.

**Sparse rule.**
- R3-S1 to R3-S4 (Low). R3-S4 is an older weakness: for a cluster without sparse files, the quota walk is not tied to the held directory.
- Witness 4 compares growth with the whole 1,024 MiB line. It is not compared with the 16 MiB line for writes other than the log, and there is no real capture. Gemini placed both on the binding checklist. They stay owed, and the owner was told so before the decision.
- The source launch has no cases of its own for a PID file or a prepared transaction that appears during the check. Duplicate reads and the raw error name at PREPARE also remain.

**Round A0.**
- F-A0-02 (Medium), F-A0R1-02 and F-A0R2-02 (Low): the classifier for enrolled hosts tests only the listed targets. R13 part B.
- F-A0-06 (Low) accepted: a filesystem mounted exactly at a slot makes its whole device count as scratch. It refuses too much, never too little.
- F-A0-08 (Low): 36 stale anchors in `tests/review_mutants.py`. Separate maintenance.
- Gemini B-3, B-4 and B-6 are stated limits. B-7, B-8 and B-10 need no change.

**Earlier conditions.** Those carried by the round B1-E binding stay, except where these rounds close them. F-RB1E-02 is closed: the three anchors are repaired. All holds of the ratified package, R13 r12, layout r5 and the sparse amendment stay, including installed `setup` and `open`, and installed restore.

## Independence

Claude wrote round A0 and the sparse rule; Gemini reviewed both, and Codex reviewed B-2 and B-5. Codex wrote layout round L1; Claude agents reviewed it. This record and the suite record are written by Claude. This record states the owner's decision and accepts nothing on Claude's own authority.
