# UPMS owner ratification · Amendments 14, 15, 16, 17, 19 and 20 of D4 0.85 and evidence 1.89 (D-226 to D-231)

26 December 2026 · SSDP 7.2.1 · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you ratify Amendments 14, 15, 16, 17, 19 and 20 (both parts)?" The owner answered **"Yes, ratify all"** on 26 December 2026. The question did not name Amendment 11. Its choice (1, 2 or 3) was asked separately and is **not decided**; until it is, today's rules stay there.

## 1. What is ratified

Each text is ratified at exactly this hash. The files are in `workplans/active/`.

| Decision | File | SHA-256 | Subject |
| --- | --- | --- | --- |
| D-226 | `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` | `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410` | an outage during a change |
| D-227 | `UPMS_D4_0_85_Amendment_15_Draft_11_2026-12-25.md` | `044e9d82ac010bfc9e6be0b7f01a0d2bdba1950b1d45ff81d7dfc229121dc382` | the clock, checked before each use |
| D-228 | `UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md` | `ab2f902843644ebd627a31bc55b72738cc498e0ad5f944d283ae445e40cef2dc` | what a hidden record may change in the overview |
| D-229 | `UPMS_D4_0_85_Amendment_17_Draft_9_2026-12-26.md` | `17f8472a305f338c87581ad11d854a18ad0697aaaeb3d949309a5e06495d6d71` | a restore that meets unfinished work |
| D-230 | `UPMS_D4_0_85_Amendment_19_Draft_8_2026-12-25.md` | `b546ebc33dce34c1922243204e1e8757cc515c7fe0e92efa0906a47a2f738f6e` | which backup counts, and when an older one may go |
| D-231 | `UPMS_D4_0_85_Amendment_20_Draft_5_2026-12-25.md` | `0d460470827c7811c0cd9139deeee676985032ac8c8737f6da01a0f039832344` | small corrections, votes 1 and 2 |

Each amendment names in its own tables the accepted files and places that it changes; its file tables are part of what is ratified. The files they change are not edited: D4 0.85 (`6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`), evidence 1.89 (`deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`) and the earlier Amendments 4, 6, 8, 9, 10, 12 and 13 stay accepted at their hashes. Status lines that read "PROPOSED: not ratified" are governed by this record. Earlier drafts are not ratified.

**D3 is touched by three of them.** Amendment 15 changes places of the core's Amendment 1 (question 4 and its places §14.2 and T180) and one place of the retrieval-and-scale annex 6.32, R11 item 1 (its Text 1). Amendment 16 changes the summary of §1, §10.4.2 item 2 and T169 of the core and one paragraph of the core's Amendment 1 (its Text D). Amendment 19 changes places of §§12.7 and 13, T175 and T177 of the core. The core stays accepted at `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6`, read with these places.

## 2. How the texts are read together

- **14 with 15.** Both are now ratified. The joint cells in Amendment 15, "With other proposals" (KMS-1 setup, result and mutants; C-15-10 claim, tests and status), stand in place of either reading.
- **17 with 11.** If the owner later chooses 1 for Amendment 11, its paragraph "The gate of U4" takes effect only with the replacement in Amendment 17, "Beside the open proposals". Until then that row has no effect.
- **16 and the core's Amendment 1 (D-223).** Amendment 16 supplies the D4 and evidence texts for question 5 of D-223. Amendment 15 rewords question 4, which comes into use only after its annex, worker-end, D4 and evidence companions are ratified and its checks pass. The other three stay out of use too.
- **20.** Vote 1 ratifies its Texts 1, 3 and 4; vote 2 ratifies its Text 2. Both were answered yes.
- **21.** Amendment 21, draft 5, is not ratified. It is the next vote.

## 3. What it does not do

- It accepts no code and no test, and closes no evidence row. The rules bind now as text; the service may claim them only after its code and evidence are accepted.
- The text answers to the serious challenges F-B28-01 and F-B28-02 (16), SC-P36R-01 and F-B29-01 (17) and SC-A20-01 (20) are in force. F-B33-01 stays open until the code no longer keeps results in the clear. F-B11-05 stays open. How copies count for a deletion is left to a later text.
- It merges, pushes and tags nothing.

## 4. What the owner was told before deciding

Each amendment's page "For you", and one table with the gain and the cost of each:

| Text | Cost named |
| --- | --- |
| 14 | A deletion can take effect before its answer is saved |
| 15 | Slow work may be refused; a restore or an upgrade can stay unfinished |
| 16 | An agent may repeat work or miss a private update |
| 17 | The memory stays closed while a restore waits; there is still no way past a lasting block |
| 19 | Extra reading and downloading; older backups stay longer, use space and can delay a deletion; perhaps a fresh backup before an update |
| 20, part 1 | Some times read "at least" or "unknown" |
| 20, part 2 | The list can be out of date if a check hangs |

Claude recommended yes to each and said that a yes accepts the texts, not the code.

## 5. Reviews

GPT-6.2 Sol (cross-family) made all reviews. The last one of each amendment is **PASS for owner ratification** of the ratified draft. Draft 6 of Amendment 19 was replaced before a review, so its reviews 6 and 7 cover drafts 7 and 8.

| Record | SHA-256 | Verdict |
| --- | --- | --- |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_1_2026-12-25.md` | `ac60792eabcca234b32a6b4e4645dfada36594b2c387f21ee6db5e03c268a465` | NO-PASS |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_2_2026-12-25.md` | `f6eae5db0908e11dd35e3121a509111fb74c51058a92c2a4a0badae97596aa37` | NO-PASS |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_3_2026-12-25.md` | `b027c939eefe76b939bd9dddd5548cbc5de28b774e5649f88af10667e10dcae1` | NO-PASS |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_4_2026-12-25.md` | `b74f49027b6e041a058abb43e8567d63b5ac7c73bc487886cceac8e0038f7e8e` | NO-PASS |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_5_2026-12-25.md` | `c99396fcd7cb182a07a40a8d078e27d6d68183500d8dfbda77d399d7c4b58017` | NO-PASS |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_6_2026-12-25.md` | `788ba91190195dc4855e4519b5e9395b02198343c6282811d7621c1b310c67aa` | NO-PASS |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_7_2026-12-25.md` | `ef33dfd8b830ffabd547d26f88a00d41dbc0ca62b610b8aff002487312cfaa7f` | NO-PASS |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_8_2026-12-25.md` | `d7b94f8ea1402c5589be652a09997eb4e0a57b51770efbf697d266ebb3d2d531` | NO-PASS |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_9_2026-12-25.md` | `b7b16a7afbffa43b1a1a6226cdc3e7b2be1f3eedbc0a5d4a2541f209e9e1ef5c` | NO-PASS |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_10_2026-12-25.md` | `61c9cbfd00e90ba2314fc8e1c1191a40a6280c4630f31ebe4cfa2abfd89eb8e6` | NO-PASS |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_11_2026-12-25.md` | `5ea3706cb45fe6b9d182b8ff7d9ca92d7d4c2a00f263115f08945090d2012364` | PASS |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_1_2026-12-25.md` | `f0b6be0eff1299a3a9f043d583e56982505295d56c9fde910737bb469731cb06` | NO-PASS |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_2_2026-12-25.md` | `62a7bdcd69dee11a28a92f4878ff13ac8fe9a92b7ea199c32302a13a0f324e26` | NO-PASS |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_3_2026-12-25.md` | `cf3a28060941c51fc0fe41311260cdaa58fda37986d20da95c7f968b16784cff` | NO-PASS |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_4_2026-12-25.md` | `dd3d6604dd39df489733704db28af2cf48e159620393eb0b96be11575c726d04` | NO-PASS |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_5_2026-12-25.md` | `f1fd124570bd2a86ce36af367299022313c6096d99af16424ab69cab4c0d390c` | NO-PASS |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_6_2026-12-25.md` | `ab486195279f7efeb3b66786c244e84a0bbcf07b6c64cc84c0a12b305b2f4dd0` | NO-PASS |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_7_2026-12-25.md` | `61f5a52961b7d76d356ed6a37458ad4a0dd635daa528b77b10e4b86808d93a4f` | NO-PASS |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_8_2026-12-25.md` | `23ce08c807dd2f8383f1f5887e6f6de312878db57f1b3e9a99943a98de35f911` | NO-PASS |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_9_2026-12-25.md` | `773ff2c21d3862027e8962543d334fc7a641959fc6f5ddb4a47bdeaf32a73b0a` | NO-PASS |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_10_2026-12-25.md` | `6e6b077878dffd677f6103a1e66661f64d7dc1c911d226cd5ce5f320f7f60276` | NO-PASS |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_11_2026-12-25.md` | `61ef8c9bebea5daea8410ff1f9a94ee599cdb818af1c5ae8fb8439cdad33e5c8` | PASS |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_1_2026-12-25.md` | `dc85b826e16149b6459ddadc95eaadd6cbe1c30c38b69bf7da2b8b4033d05baa` | NO-PASS |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_2_2026-12-25.md` | `077698ee107132572a1c30907b2d9c52faadc88a5e3df210a24182c02d05118c` | NO-PASS |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_3_2026-12-25.md` | `041fbf3a211d306aa176a7c3c0a69e741ae1a2ff768416dc8e8a64e246ec8c3b` | NO-PASS |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_4_2026-12-25.md` | `cde98e958b5fb1944ff9e023c2fc44ff532825cb3aa448901ceb66ccbef84aee` | NO-PASS |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_5_2026-12-25.md` | `93194f653dc953dc759742e6a3de2b37e3b439bb829a4a5553eef26b0891a0ad` | NO-PASS |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_6_2026-12-25.md` | `95166f177b9b9fd82c8f5e1d538a7a680794a948429709d0bb253ad86c857f86` | NO-PASS |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_7_2026-12-25.md` | `435356198e62a488608257ec5e29e19d39d85e69f9d0333d1b7f64fa8b71a498` | NO-PASS |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_8_2026-12-25.md` | `dccc4ec976f4c50337c4ced77a8e7471c0eb35fd189defcfd0fa0cbad842035c` | NO-PASS |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_9_2026-12-25.md` | `98e6725f930a9dc789dc67468228aaed46aa295354aaf854849dcdd9a247b588` | NO-PASS |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_10_2026-12-25.md` | `bd031453c29216774891edbf6b4d5906948a92dd7d174ea9b65d9614f2d6233c` | NO-PASS |
| `UPMS_D4_0_85_Amendment_16_Sol_Review_11_2026-12-25.md` | `25cf53692cff9656ddc52ff50df2164b38fcee5c5235eb0d9ec7541372b842a7` | PASS |
| `UPMS_D4_0_85_Amendment_17_Sol_Review_1_2026-12-25.md` | `6ec73e5dbf258ca603e1ddf3ccf861ce89ac448fee7ce381439120be7b067fdc` | NO-PASS |
| `UPMS_D4_0_85_Amendment_17_Sol_Review_2_2026-12-25.md` | `af37b3b11a4f34c26aa11d4c86d444e0a77b73589659f7758d8bab21d9cccd85` | NO-PASS |
| `UPMS_D4_0_85_Amendment_17_Sol_Review_3_2026-12-25.md` | `ee380cf8649e7559732fcc759fa28aa0ad34f9e63b781b2f5b9fd9f8c612ecfa` | NO-PASS |
| `UPMS_D4_0_85_Amendment_17_Sol_Review_4_2026-12-25.md` | `576036ff47821173aa64aeb8d16fa4721215c721b4fb7b6dcb87385abc915258` | NO-PASS |
| `UPMS_D4_0_85_Amendment_17_Sol_Review_5_2026-12-26.md` | `b87bb4a314a8f9e0c34d26db72ce0bdd054fc245f293093898f803eb3d566a11` | NO-PASS |
| `UPMS_D4_0_85_Amendment_17_Sol_Review_6_2026-12-26.md` | `4463d41bc5553866d160d83d401fb2e56a8d43a45cf4ce4ed8909918866f0f15` | NO-PASS |
| `UPMS_D4_0_85_Amendment_17_Sol_Review_7_2026-12-26.md` | `a41045c9877610f25b6bb18a90a5ab0818d63219b28690e5b1d681fb10650582` | NO-PASS |
| `UPMS_D4_0_85_Amendment_17_Sol_Review_8_2026-12-26.md` | `2bc8c373c90c63dda58a8e6ae52a59d375362208b2ae884d204a6c22485e59e2` | NO-PASS |
| `UPMS_D4_0_85_Amendment_17_Sol_Review_9_2026-12-26.md` | `a161242852065e1e659112c79acfbe16950a199a9752429cb382f9f739a05e73` | PASS |
| `UPMS_D4_0_85_Amendment_19_Sol_Review_1_2026-12-25.md` | `673b11f4c6834abfd18865c7e75c11e1d70693cd636811df0465610a689f40c9` | NO-PASS |
| `UPMS_D4_0_85_Amendment_19_Sol_Review_2_2026-12-25.md` | `cddba12ee79b1d5751e69482b387eafa19e2ba7d3d722b3cfa7f4feea686edfa` | NO-PASS |
| `UPMS_D4_0_85_Amendment_19_Sol_Review_3_2026-12-25.md` | `bd719eb0f709b7de9e183139483a0d7902fa99c27f707dcbe7f0e9b32509c9e5` | NO-PASS |
| `UPMS_D4_0_85_Amendment_19_Sol_Review_4_2026-12-25.md` | `fb2e8f25f8c371cbd18acff48e6a2356d74a1e61eaed33bd161271b62cd593d2` | NO-PASS |
| `UPMS_D4_0_85_Amendment_19_Sol_Review_5_2026-12-25.md` | `7a400f7b6546c12b048ec3efe12e02b395b3b5affdbf0730359517ede4b4654a` | NO-PASS |
| `UPMS_D4_0_85_Amendment_19_Sol_Review_6_2026-12-25.md` | `3701fc490ceb326b8f7e1d5a9d648f051810759493c33036d664997c333dbe65` | NO-PASS |
| `UPMS_D4_0_85_Amendment_19_Sol_Review_7_2026-12-25.md` | `18364b0d813ec2806863947c42d0c7f14dc7ca537f8e124f4a27a24c8ac6b3ae` | PASS |
| `UPMS_D4_0_85_Amendment_20_Sol_Review_1_2026-12-25.md` | `1be1e2752b6c7ee30073a8eb0ed3f93c94b2cef90d95b281d15cd3f5ca60c516` | NO-PASS |
| `UPMS_D4_0_85_Amendment_20_Sol_Review_2_2026-12-25.md` | `26cbd7814c2027b8fa41b0cbf0c39c1cdbca5a119ce3bfcf276f843052cecc3c` | NO-PASS |
| `UPMS_D4_0_85_Amendment_20_Sol_Review_3_2026-12-25.md` | `91b4d3e310edcad25c7b928a46c651c72e5689c587903d14bf0737ec2534c182` | NO-PASS |
| `UPMS_D4_0_85_Amendment_20_Sol_Review_4_2026-12-25.md` | `c609964ab7790617ed17a4f8219d4b97184214dcbd94c625980a4adf5a213b20` | NO-PASS |
| `UPMS_D4_0_85_Amendment_20_Sol_Review_5_2026-12-25.md` | `4d4a09ab5712bc0c6eae23354146d02b63003a17e2b21cb93359f33ac9a84db7` | PASS |

Limits that the last reviews leave open are named in them (among them F-A17-77 to -80, F-A19-66 and -67).

## 6. Independence

Claude wrote the amendments, much of them in the reviewer's words, and this record. The reviewer says that this limits its independence on those passages. This record states the owner's decision and accepts nothing on Claude's own authority.
