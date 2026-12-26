# UPMS owner ratification · Amendments 21, 22, 23 and 25 of D4 0.85 and evidence 1.89 (D-232 to D-235)

26 December 2026 · SSDP 7.2.1 · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you ratify Amendments 21, 22, 23 and 25 as recommended?" The owner answered **"Yes, all four"** on 26 December 2026. Amendment 11 was listed beside them, to be answered separately by number (1, 2 or 3). It is **not decided**; until it is, today's rules stay there.

## 1. What is ratified

Each text is ratified at exactly this hash. The files are in `workplans/active/`.

| Decision | File | SHA-256 | Subject |
| --- | --- | --- | --- |
| D-232 | `UPMS_D4_0_85_Amendment_21_Draft_5_2026-12-25.md` | `a2c67ba4259676636227a7d0b05f7dfe46bf001ba32b401932365c5b30a0fd12` | what a deletion stops at once, and the one private act |
| D-233 | `UPMS_D4_0_85_Amendment_22_Draft_14_2026-12-26.md` | `37307b642dba00f51cf9335d111834d7627a2c3b5f8767fb46f5f35e2019456c` | when a deletion counts as finished |
| D-234 | `UPMS_D4_0_85_Amendment_23_Draft_13_2026-12-26.md` | `bb83a73d7756469e95fc93143a33586b63cf51f052798f596920acad67b5b763` | what the backup status rests on |
| D-235 | `UPMS_D4_0_85_Amendment_25_Draft_4_2026-12-26.md` | `8d11e529b7944ab7793083c206ce1d019172bbe2c379ffb2be060c07f85dcef6` | pages that do not fit or are cut off, both parts |

Each amendment names the accepted files and places that it changes. The files they change are not edited: D4 0.85 (`6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`), evidence 1.89 (`deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`) and the earlier amendments stay accepted at their hashes. Status lines that read "PROPOSED: not ratified" or "Candidate, not in force" are governed by this record. Earlier drafts are not ratified.

**D3 is touched by three of them.** The core stays accepted at `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6`, read with these places:

- **21:** §9.4, §12.4 (`serving_blocked`), §15 (D1) and the new row T02 R of §15.1; places of the core's Amendment 1 (questions 1 and 4, "Controlled boundary, fences", §14.2); R5 of the retrieval-and-scale annex 6.32.
- **22:** §12.4 (`purged_live`, `managed_complete`, `complete`, "Backups"), §12.7 "Archives and deletion", §15 (B1) and T177.
- **23:** §12.7 (triggers, protection statement, its table and warnings), §14.2 and T178; also §2 of the pilot profile 0.60 (`5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc`).

These lists are a guide. The tables in the amendments decide.

## 2. How the texts are read together

- **21 after 14 and 15.** Both are in force (D-226, D-227). Amendment 15's joint cells come first, then Text 4 of Amendment 21, in the order that its page for the reviewer gives.
- **21 and D-223.** Amendment 21 rewords places of the core's Amendment 1. It does not by itself bring a question of D-223 into use.
- **22 and 23.** Both change core §12.7, at different sentences. "Which archives" in 23 serves the protection statement alone; it changes no listed copy, exit or answer for a deletion.
- **23 and 19.** Amendment 23 changes places of Amendment 19 (D-230).
- **25 and 16.** Amendment 25 changes places of Amendment 16 (D-228) and two readings in `src/upms/README.md` (I-214 among them). The README changes with the code that follows it.
- **The four with each other.** A search for shared evidence rows and requirement numbers found none.
- **24** was withdrawn before a vote.

## 3. What it does not do

- It accepts no code and no test, and closes no evidence row. The rules bind now as text; the service may claim them only after its code and evidence are accepted.
- The owner's vote settles the choice in two serious challenges: the one private act (Amendment 21, review 5) and dated checks in place of a fresh proof for each protection statement (F-RP51-01). For the second, the time of the status page still has to be measured on the finished code.
- A deletion already recorded as `complete` stays so; no answer is asked for it again.
- It merges, pushes and tags nothing.

## 4. What the owner was told before deciding

Each amendment's page for the owner was written for this vote. Claude's messages named each subject and recommended yes. They also said:

| Text | Cost named |
| --- | --- |
| 21 | On the amendment's page: a paused part may finish one private step whose result is thrown away; a part that hangs can delay the confirmation |
| 22 | On the amendment's page: a deletion is finished only when the owner says so, also without any backup |
| 23 | In a message: after the upgrade a warning stays until one full download of a backup for each remote target; on the page: the dates do not promise that a restore works today |
| 25 | In a message: sometimes an agent starts over and pays again for earlier pages; an agent may guess that private work or a busy computer took part |

## 5. Reviews

GPT-6.2 Sol (cross-family) reviewed 21, 22 and 23, which Claude wrote. Claude reviewed 25, which GPT-6.2 Sol wrote. The last review of each amendment is **PASS** for the ratified draft.

| Record | SHA-256 | Subject | Verdict |
| --- | --- | --- | --- |
| `UPMS_D4_0_85_Amendment_21_Sol_Review_1_2026-12-25.md` | `70b1a5aa97e78fc33057ea69f0478de28ee4a71b187405b00cc88ccbe3462cdc` | draft 1 | NO-PASS |
| `UPMS_D4_0_85_Amendment_21_Sol_Review_2_2026-12-25.md` | `88041de8add2962585584b13e8bf5e1e305b24f16edc00b1f596afe50dd17b33` | draft 2 | NO-PASS |
| `UPMS_D4_0_85_Amendment_21_Sol_Review_3_2026-12-25.md` | `6223854e5fa5bece179d6a80f0c3e5fc11e2a22fc22ae5044573f3957aa1109b` | draft 3 | NO-PASS |
| `UPMS_D4_0_85_Amendment_21_Sol_Review_4_2026-12-25.md` | `cc20e5d37a74ba239dc0fce8eba421b8bb6357c9bd032362a334c6f5da1b1b09` | draft 4 | NO-PASS |
| `UPMS_D4_0_85_Amendment_21_Sol_Review_5_2026-12-25.md` | `e8c799337f4f2aa310c027ec795f64213e4a053bcd1d1fb96611498a1f0a3cc7` | draft 5 | PASS |
| `UPMS_D4_0_85_Amendment_22_Sol_Review_1_2026-12-26.md` | `46c1b5451b194d04fa2c95101b870b351af4b98e589607cc6f71285fd930c81d` | draft 1 | NO-PASS |
| `UPMS_D4_0_85_Amendment_22_Sol_Review_2_2026-12-26.md` | `316919c92b6489753fc7418954eceef279f91374fcb6586a39f68c75af1a7a8d` | draft 2 | NO-PASS |
| `UPMS_D4_0_85_Amendment_22_Sol_Review_3_2026-12-26.md` | `25c1c14e87bdc3c19dee8f7aa1271d411176a09e1e180ae8c82dae4b00a6b98e` | draft 3 | NO-PASS |
| `UPMS_D4_0_85_Amendment_22_Sol_Review_4_2026-12-26.md` | `c2ebb826a10ddec1b4bddcb9a69761048c98e9dacbca2ebf59b22665572c878c` | draft 4 | NO-PASS |
| `UPMS_D4_0_85_Amendment_22_Sol_Review_5_2026-12-26.md` | `d4905374b0a237834d2b28b99d6039d493bf5a84731dfd457d75ea915cc8f0b8` | draft 5 | NO-PASS |
| `UPMS_D4_0_85_Amendment_22_Sol_Review_6_2026-12-26.md` | `328d7850abec0879bc88a88a8e219c5dcd34d365d8f2e5a3049f40993cc11199` | draft 6 | NO-PASS |
| `UPMS_D4_0_85_Amendment_22_Sol_Review_7_2026-12-26.md` | `00921610776fdc33b99d1702125f113e5a7485f6beef7f8ea2a03771cb65ccb3` | draft 7 | NO-PASS |
| `UPMS_D4_0_85_Amendment_22_Sol_Review_8_2026-12-26.md` | `7328fefebd3d9e1a29130f451c3e5dd36596987d2dedcd76138921712072f387` | draft 8 | NO-PASS |
| `UPMS_D4_0_85_Amendment_22_Sol_Review_9_2026-12-26.md` | `7af5684d4ad6d7d71d98db1e8788f9e39a652bfcb4b07e2153adb0ffa036430c` | draft 9 | NO-PASS |
| `UPMS_D4_0_85_Amendment_22_Sol_Review_10_2026-12-26.md` | `7ec6c8dc13b843dbc828d7a259d7d4aee48106d10ccb4c0adf1aad212370da02` | draft 10 | NO-PASS |
| `UPMS_D4_0_85_Amendment_22_Sol_Review_11_2026-12-26.md` | `644b4ad286b500bfbb202a4137f9172685726b71affec46d59d17dbc022465d7` | draft 11 | NO-PASS |
| `UPMS_D4_0_85_Amendment_22_Sol_Review_12_2026-12-26.md` | `964c3f5ef0112f5bd4a6318b460f4c2124b0cdb459dcf4fc7f22403d94566f1d` | draft 13 | NO-PASS |
| `UPMS_D4_0_85_Amendment_22_Sol_Review_13_2026-12-26.md` | `15dab21ea0c2c86d402fee5c3de422a03155b2105f0ea47ad6990911c62676c7` | draft 14 | PASS |
| `UPMS_D4_0_85_Amendment_23_Sol_Review_1_2026-12-26.md` | `dfc37ea10c7933a621ec216b174ac045dbcaad41ace5824842439eb7cd718a16` | draft 1 | NO-PASS |
| `UPMS_D4_0_85_Amendment_23_Sol_Review_2_2026-12-26.md` | `d95005f3fcf87db0825454247ba854ae965d189efca9ce43a57ba868ba73e4df` | draft 2 | NO-PASS |
| `UPMS_D4_0_85_Amendment_23_Sol_Review_3_2026-12-26.md` | `fab7389a138ebfe2316bf6a7fa9480f220ff8af3efdaf26f1f57dca47c2a6263` | draft 3 | NO-PASS |
| `UPMS_D4_0_85_Amendment_23_Sol_Review_4_2026-12-26.md` | `3cb786a787371bce90c89ef38dc90e496e29ff8b9723c872af8f213703ea074d` | draft 4 | NO-PASS |
| `UPMS_D4_0_85_Amendment_23_Sol_Review_5_2026-12-26.md` | `01b23b0dabf215f564f824a4a8e9b20eccf7c5913294fee205e0df3e0aec9435` | draft 5 | NO-PASS |
| `UPMS_D4_0_85_Amendment_23_Sol_Review_6_2026-12-26.md` | `f2e87421509f49ebb6b577a9bb5a94c80389aa98086f0f309bac41a5f0dda0d8` | draft 6 | NO-PASS |
| `UPMS_D4_0_85_Amendment_23_Sol_Review_7_2026-12-26.md` | `d03ae8969710a7150be2316906b63aebc6cd42c8ec94b7f858ca992caa98eee4` | draft 7 | NO-PASS |
| `UPMS_D4_0_85_Amendment_23_Sol_Review_8_2026-12-26.md` | `1638442b40dc9497281f3849f198e9d18ae6956ef920cacbbfe231ba17947786` | draft 8 | NO-PASS |
| `UPMS_D4_0_85_Amendment_23_Sol_Review_9_2026-12-26.md` | `235bc5d5587e797ffb5419038420cca618bc51376b0282801d5217c196664074` | draft 9 | NO-PASS |
| `UPMS_D4_0_85_Amendment_23_Sol_Review_10_2026-12-26.md` | `4b4f5203b6db665893ea2b7899883ff5dc06ed95548924136c6f6e61e8cd430d` | draft 10 | PASS |
| `UPMS_D4_0_85_Amendment_23_Sol_Review_11_2026-12-26.md` | `14cc80e319d6281792da3418d0de82b53e13822fc2b279f2d32ca1e194f84d79` | draft 11 | NO-PASS |
| `UPMS_D4_0_85_Amendment_23_Sol_Review_12_2026-12-26.md` | `e6a9354f8d0cbf26e659800f2f318a3b4f0d04ff81058836c507494e5a3f919a` | draft 12 | NO-PASS |
| `UPMS_D4_0_85_Amendment_23_Sol_Review_13_2026-12-26.md` | `088fea9fdd6e09236134f54897f028741e299b28442ee573b6ddfd159e0a9ef0` | draft 13 | PASS |
| `UPMS_D4_0_85_Amendment_25_Claude_Review_1_2026-12-26.md` | `3f174071d8b1322c3d2399fd2262248e2ed71dac2ffabc720d0ac0d2f5b1fa63` | draft 1 | NO-PASS |
| `UPMS_D4_0_85_Amendment_25_Claude_Review_2_2026-12-26.md` | `74ee01ace7c3126124b8a71a4e41c7f4f276422d7408708116a4b155860dad19` | draft 2 | NO-PASS |
| `UPMS_D4_0_85_Amendment_25_Claude_Review_3_2026-12-26.md` | `9f656679253ee7c939bb3437997cbc25f55e0b7d7c16fa2d107efb107af61065` | draft 3 | PASS |
| `UPMS_D4_0_85_Amendment_25_Claude_Review_4_2026-12-26.md` | `016e25774d98ab3e2c65fee5f542d0eaedf046ca3a0c2c960748d96c69d0d868` | draft 4 | PASS |

Limits that the last reviews leave open are named in them.

## 6. Independence

Claude wrote 21, 22 and 23, much of them in the reviewer's words, and this record. Codex wrote 25, with places in its reviewer's words. The reviewers say that this limits their independence on those passages. This record states the owner's decision and accepts nothing on Claude's own authority.
