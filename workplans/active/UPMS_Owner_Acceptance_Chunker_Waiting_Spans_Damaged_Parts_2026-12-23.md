# UPMS owner acceptance · Chunker, waiting spans and damaged index parts (D-213)

2026-12-23 · SSDP 7.2.1 · Product owner decision, recorded by Claude (AI, Opus 5.6)

## Decision

The product owner answered **"Yes, both"** on 2026-12-23. The question put to them was: "Do you accept both at commit 5bcadc6, Gate B part B for test setups only and the search and chunker code: yes to both, only one of them (which?), or not yet?"

The message said that this covers the chunker, the waiting notes in search and the damaged index parts. It named the main limits and linked the draft of this record, which held the others.

This record accepts the code listed under "Accepted code" as it is at commit `5bcadc6`, within the scope below. The other changes since `28c078c` are Gate B part B and have their own record.

## What is accepted

| Part | Content | Authority |
|---|---|---|
| Chunker, version 2 | How a note is cut into passages, counted and embedded | D4 0.85 §9.7 with Amendment 1 (D-210) |
| Waiting spans | Search says which notes are not indexed or embedded yet, and an exact search reads them | D4 0.85 (D-209) |
| Damaged index parts | A deletion or a correction discards them and offers the other notes again | Amendment 3 (D-212) |

**Scope.** The product code and its tests, in local fixtures with synthetic notes. The acceptance says nothing about retrieval quality, speed on real data, or an installed instance. It does not accept other parts of increment 16c.

## Evidence

| Item | Result |
|---|---|
| Chunker | Claude's reviews of Codex's code: PASS for `6e48d69` and for the follow-up `d52ce22` |
| Waiting spans | Claude's rechecks: PASS for rounds 5 and 6 (`eec2e18`, `599c4a3`). The small repairs in `e6ea961` were checked by the integrator only |
| Damaged parts | Claude's recheck: PASS for `072fe0e`. The small repairs in `f4f4870` were checked by the integrator only |
| Full suite | All 244 parts, 3,114 tests, at `f4f4870`: one failure, in a context test's own size limit, and one skip. The test was repaired at `5bcadc6`; Codex has not seen the last step of that repair. The product code is the same at both commits. |

## Limits the owner accepts with this

**Search**
- After damage, a healthy neighbour of a lost part can wait for indexing too. Exact search still finds it, and adding one note puts it right (F-SWSR3-03).
- A large rewind takes time: 0.5 s at 60,000 passages, and an estimated 1 to 3 s at 120,000. A search over many scopes with many unreadable notes can end without a page (F-SWSR4-05).
- On a later page the number of notes looked at can be unknown (F-SWSR5-03). A reason for an unreadable note can stay hidden; the count then says "at least" (F-SWSR6-02).

**Chunker**
- Status can count too many waiting passages for a note with one skipped passage. This cannot occur at the limits in force (F-CHF1-01).
- Index parts made by earlier code stay stored until a rebuild. An instance that holds similarity parts of earlier code needs `upms rebuild --tier A` for each version. None is deployed.

**Damaged parts**
- The limits of D-212 apply.
- If the reply to a committed step is lost, the discard of a part may not be logged. The catalog still shows it.

## Review records

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_D4_0_85_Amendment_3_Code_Claude_Recheck_2026-12-23.md` | `1a54f5d80404800e7c26ffdf832357dd72aef24a2bea5b20780902bd74e7d871` |
| `workplans/active/UPMS_D4_0_85_Amendment_3_Code_Claude_Review_2026-12-23.md` | `ffaa90e0e0404e11e4fbfb2520ae85fa8830ad9520f92a87b0c15706e9d574b6` |
| `workplans/active/UPMS_D4_0_85_Amendment_3_Code_Recheck_Disposition_2026-12-23.md` | `1120793d94d0392882cab05b7a3c3df108ae08ecbbeb167b6825f5b5d3866237` |
| `workplans/active/UPMS_D4_0_85_Amendment_3_Code_Review_Disposition_2026-12-23.md` | `8116fefc0a31be1dfaa6eee1de0269acb705ef0b2415a14c5b6b02ca1ae07a10` |
| `workplans/active/UPMS_Slice_1a_Core_Chunker_Claude_Recheck_R1_2026-12-23.md` | `658b5b3cdd65931d50710e1a7e16f3bb9e527bb056709cf4946b6e899366d524` |
| `workplans/active/UPMS_Slice_1a_Core_Chunker_Claude_Recheck_R2_2026-12-23.md` | `3b50486acb0ccfc83697e3aa407bc19a6e6de89ee93ed7f26b480371377eca26` |
| `workplans/active/UPMS_Slice_1a_Core_Chunker_Claude_Review_2026-12-23.md` | `b0fbc3af26793572bda9a09cb1d0708a0607c5e461b1853db668197808f87a80` |
| `workplans/active/UPMS_Slice_1a_Core_Chunker_Follow_Up_Claude_Review_2026-12-23.md` | `aa6a5a9c12708461b97ab705a4d6797a3c6c5f9aae854d3e01f3326aa188333c` |
| `workplans/active/UPMS_Slice_1a_Core_Chunker_Follow_Up_Implementation_Report_2026-12-23.md` | `4cda2b218d5c0fe855cddf47c720e885d6fdfbb919c5228d5cfaf76dbbd98f06` |
| `workplans/active/UPMS_Slice_1a_Core_Chunker_Follow_Up_Review_Disposition_2026-12-23.md` | `fc9014a7e978db9d4e514c6a25b7b4986341a8c03ceb27efeb371ed2a1c38dbd` |
| `workplans/active/UPMS_Slice_1a_Core_Chunker_Implementation_Report_2026-12-23.md` | `01fdb301e0231e0d1cc0357bfc08563f00ec0e95b1f5c5e7d6d230ee5e882b81` |
| `workplans/active/UPMS_Slice_1a_Core_Chunker_Implementation_Report_R1_2026-12-23.md` | `5e8c9fff18045e8865ff8908b77392f7ea6d72d6f90659dff3bbf5203122b23c` |
| `workplans/active/UPMS_Slice_1a_Core_Chunker_Implementation_Report_R2_2026-12-23.md` | `69095240d5c2093b9ca3edc1446569912d35c07271ed95c2262ec4d3c802be92` |
| `workplans/active/UPMS_Slice_1a_Core_Chunker_Recheck_R1_Disposition_2026-12-23.md` | `91d4c69e5595fcab75d79af3ec007cc85c1e21761aea73d869d5a7aa4518e16b` |
| `workplans/active/UPMS_Slice_1a_Core_Chunker_Recheck_R2_Disposition_2026-12-23.md` | `2e85f7bce3c731cfef38fb2ebddb41e6ce6479fed7fbce29202302bc64d37466` |
| `workplans/active/UPMS_Slice_1a_Core_Chunker_Review_Disposition_2026-12-23.md` | `f61937e8c0701989c18d7eca39fd01f2d8c77f7f3ac4040bb24a68bf619fc380` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Claude_Recheck_R1_2026-12-23.md` | `62cf982975c15b1a6c4dba6424f790dc7a143b1b7e2cf77f51831b0320b9f9ef` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Claude_Recheck_R2_2026-12-23.md` | `ffbfc3b3405c259d8be8375020672dc4ad5e5f4c2afc07e5db4b02ce40355d16` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Claude_Recheck_R3_2026-12-23.md` | `01afdda8719921a51e82143f4fee2e1e8dee98d5b4146b8618f4c36c97107756` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Claude_Recheck_R4_2026-12-23.md` | `9c08460d6afb7394bd7b46f8f5f447866cb785f394306ea8a841ab5c3ce56c97` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Claude_Recheck_R5_2026-12-23.md` | `47bdfc7d7734470ee78261e50338d12c268d5cc1d371f86e70a4edc9987f67c8` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Claude_Recheck_R6_2026-12-23.md` | `416803814d56ae15b924a05880d8de55e8debe8bea77ce3d8ec1c2f249bdf901` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Claude_Review_2026-12-23.md` | `faa6194e4352a67613243a72be991a609f2c25d391d37323902ebc16f528ff93` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Implementation_Report_2026-12-22.md` | `1248b20dae2e4a6bd3f97bff1e63a10437408eb891963a9b3e04555b4274fa76` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Implementation_Report_R1_2026-12-23.md` | `712cd4c76d134cf518b05110b0e06789092905d0087bf5983aa366c1b431c1b6` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Implementation_Report_R2_2026-12-23.md` | `2eef14f1145143c91de40bc747d62fc8ea6457cecf5a6e4ffda8d9f5f324608e` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Implementation_Report_R3_2026-12-23.md` | `09de7618ab2f10e59ecb36b4ce89ffe2298d6c4ae6e0f5edd8ed2e7cf586434b` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Implementation_Report_R4_2026-12-23.md` | `49107d12f7e2d1973b4eb51a1f9528d95ff65d3c70d332517babd3ddfbe6c851` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Implementation_Report_R5_2026-12-23.md` | `cbe92a81cb249afb29b4fe36ed5f61c8dcc9774c358051d2fa029171a50bac6d` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Implementation_Report_R6_2026-12-23.md` | `0b993560485ef661ddb067763fb20b3a9fceb7b16edf45d0f52fb94b63226919` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Recheck_R1_Disposition_2026-12-23.md` | `2e6868b2a042d4ab2427b36fdfab5542dbd3bbd55eb6f10d9ecb360f2d92df40` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Recheck_R2_Disposition_2026-12-23.md` | `685e2f3bb76e8190976b5a6193f91cf63dc0c88f967a09b407cd449d055999c1` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Recheck_R3_Disposition_2026-12-23.md` | `59b9fcf32a970eea918bf94fca1e7180f813e926fd272e3704348426fbedf7ab` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Recheck_R4_Disposition_2026-12-23.md` | `8b78e6b535306d0806edaafdfb7eac87e5f5acf5e7df0da412e4710756c25ba9` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Recheck_R5_Disposition_2026-12-23.md` | `f1ce183b67c932787966b90f164c3ada1f3021beb45723c21646fc1b3c0375cb` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Recheck_R6_Disposition_2026-12-23.md` | `685ee43dec9aa211133333507faae830070451a53125acbaffee46eefadfe057` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Review_Disposition_2026-12-23.md` | `279f4cf6ea810f4a1d452fef049f6921b4c50dab6dc5694f1011450f53d31fd8` |
| `workplans/active/UPMS_Test_Fix_57f9b61_Sol_Review_2026-12-23.md` | `73a161f73e75da118a96daa24a8ef4d82aa81aa90281c98c1852592e9e92f0de` |
| `workplans/active/UPMS_Test_Fix_57f9b61_Sol_Review_2_2026-12-23.md` | `89e4b6e5c831aa5bc9014637c4a783c9bb14eb2e2a06d34d2cf89954d1c6757d` |
| `workplans/active/UPMS_Full_Suite_Record_f4f4870_2026-12-23.md` | `3c7232965a63f2fedf7bb146111859e52ea60587219ca953023f9dd40f9069f8` |

## Accepted code (`28c078c` to `5bcadc6`)

Where an earlier Gate B binding holds a row for one of these files (`daemon.py`, `review_mutants.py` and `test_increment16c8a_db.py` among them), this row replaces it.

| Path | Before | Bound now |
|---|---|---|
| `src/upms/README.md` | `8e6777e983e3b21bd8bd5d8f148c86a7a82f241ee6d33bf2159af3364ac0cc6a` | `cc6f01c4875dea4a20d774a4af144611ff3eab9df9527df151c2433ae403f0f0` |
| `src/upms/chunk_markdown.py` | absent | `8905f7b84f99c89f9d14b09ecb0004d9cff2743e388ba05fb8969c341e197b9d` |
| `src/upms/chunks.py` | `8d598c84f408ca088f3ffce6d81e6c5b3481a5efa841b4efd41505d362f3e953` | `80395d9b41e1b17f58afb44294772bbd2bfe621b7372f677855001dfe53bfb04` |
| `src/upms/cli.py` | `45943d0e37dd3953c54c2d98339a873b8e1b3a0a31b20aa196ad1d3ae78c1d4e` | `4c5ef4d5355190886a82a4ff4888dc0414ec5856ae9fad854dd359385dc4b1bd` |
| `src/upms/daemon.py` | `ed5791ee26fc34f2d5335855868789d9acd5aecede3c29644649255264a47935` | `5065a640d422240fec1fc9fbde819fc3b08400047095d736078b9d241e437487` |
| `src/upms/delivery.py` | `b1c4a6e3bb26fca2b8bfb58fcd963a73ef3266ae7936ad421d490d46872af70b` | `80648e8942d97792ae1ba4c8c3f107babf732ad006216bdf6b3e8c2edeaf8975` |
| `src/upms/discover.py` | `63194f1bf4da385f13477c0e9e38a5d2955a7cd3d3789bb9e2122a8d6a90e92e` | `47087ff2b0950243245375eadbce8b818fc7ab033b9255dd0c216f48c2a44cd3` |
| `src/upms/e2.py` | `c5ed13f5cd40747714f758d6e9a8ebfa0f1c951febbc78cceec7ea067db7a781` | `6016bfd4c218a722bd8344b440d6ab9cc98b2f0db5d1eac310e3df3a3245d9b9` |
| `src/upms/embedding.py` | `d46437a0aa85a3a90521c1947036900f062c454374d61c144247b8cafd254d80` | `b929a8193887b49b1bbcef805d9cc156170afa360c1f43ee6cc694dc343a9605` |
| `src/upms/escalation.py` | `bda7369401cb205f8e0aa8b0fff920326ec8a247ab292f278159d68114d3d1af` | `1bd186f98746c138e37bb85c15b0af63ce5d3ea76f1a09270e1d3ecb8167d92f` |
| `src/upms/index.py` | `0f8fda99874041797b2072c1da7184973b0c8861e9a55fe68a583f2e9e263e9a` | `d5882bb009881adbee950dcec23ac78e29c38b8fab5e85002d8c44ad8e1aedab` |
| `src/upms/index_jobs.py` | `a176aae5e13da5c1abd4710900e4b8f356b505b6bff93130b41e236b3576f8e8` | `cd38bffa62be86f846174f4a3b8469011954fa9016a2eda9151d74e468661802` |
| `src/upms/purge.py` | `fcfa6d3003d1cc52c55b5642cf2558156ea89a9a089915a1c0503432c43a8ae7` | `51185bad7f3e98531a83070c9ced164c2cdcbad5890475408581910e5f920dd9` |
| `src/upms/release.py` | `78c963d7a30803ca2dd0a7b0f78d231ae68f46f4b0f93024dde237af74630503` | `51f677924db455f91b697f0d87553f212817da97c8376fc1b6471c830e53edfe` |
| `src/upms/search.py` | `1c3f3d3ea6db239bc56109c7758a56775f833b9cdae7506305a615f7591770d5` | `d2bb1c90fd28c00e701a43ec9bb12e12d81f07026bf6bb40932f5c843ac337ec` |
| `src/upms/similarity.py` | `07318590d750139560bcc9925e3fe7130843c7dbff01594674878965aff89feb` | `3b79f3b3b32fdc6189eb20bdb1f3f993ea060f7636e80cc03bb02ca191df088e` |
| `src/upms/worker.py` | `d37bf10d18ab8512c11c7caa4a8be8ae634be26d7a948cc880f18d75c3e756e6` | `5af5f7ddf406267f8268ceaea7a4ea41f4ddc193371e5160bb371b2e1116a2e6` |
| `tests/README.md` | `a5440ff336d778052fe5570d174866c8c9e3f1d05d1d45942806ea72106d48fc` | `b86d52e4bf27a68ad70819ed5999a33de826e865ec78037e7fd7d818fab0ffd1` |
| `tests/reference_chunker.py` | `4fa61b65a389c671c34c47a72731ce26f861992e366a1b94ac46c83b9ca86426` | `36e59e9fd493e141a9c94a0363558da7ff2ba5b5ae66e49aa16347fbb5d6282a` |
| `tests/reference_markdown.py` | `15a5abff1f1761b1f543f13c995a9a10f3bdbb5640a326d8a832d9d03a294e7a` | `61b7fc330a4640efe0415386f9255ccf7ec2a866907bb9d9c72b63cca4a90f5a` |
| `tests/review_mutants.py` | `3d3d5f16a6ff14573ce8b8788a0262eec9ce0f9898a3f27bd5132cdfdcc3f77b` | `fc1b5ea97769bfd142f0bf021ad83989c06d31d9fd3327fc5e1c72ac88fc545b` |
| `tests/test_chunk_structure.py` | absent | `add5c1afcbeffd7589f2233c8aafd2a91e867ab754a450a456f1036b519500f3` |
| `tests/test_increment10b.py` | `f5a04f870d336054ded89b413aeded34c6a09904f58a7c84586955b8defaa72c` | `ed77fdb85dd25c9ed4348684a06dcfda809e963d52640b2d8749b50582ec9b09` |
| `tests/test_increment10b_db.py` | `295b1518fc2c0cb8989a88ff9fc7c5fc12e1798cb46c76d5e8eda0021b784c51` | `39e52a1e5a77ab1e8bde2c3a7c3605818117ac3fb9af698a11cec0252cc1de9c` |
| `tests/test_increment11a_db.py` | `8bf65a24aba1064c163ea04cee7c2b9f2beeffbb9fd48b567798c61b6282e6c8` | `93c587021f1b73f7e665ab5408813fe23619665758f0b0accae2a85c90a21d63` |
| `tests/test_increment11b_db.py` | `d533258dc11e4e765da1962d71f4674d105a38958390e8c77a9bcf4b6a63e5d4` | `1d5ebf2b853484f1cc3219ea05a8884cfd6ef0f1709db64b994b512e1e829aae` |
| `tests/test_increment11c_db.py` | `8a52b37818dfd7ab9707a72ea2b72ace6609a51e34bf185d7aba24927af505ea` | `e72ea9b7f675a42f09b51d707cd60ca2a93041c3af6ea567fa6397d8572e7dc7` |
| `tests/test_increment11e_repair3_db.py` | `12136a24c037cde0e932f02b32a9c2eba5d68a39c407e953892cdce49e9f4919` | `a802220683d0b3760e3258094c954781898e30cbc50309daef8b06af3e0b49cc` |
| `tests/test_increment16c6a_db.py` | `a8f3955f2ae49536c6e607bace3007e2f4b7e677c3c29da88317ee3da58d484f` | `7b60ff0a3370af2b503e0f3f170214cb9ceb1d709ba81cbae93a93426b4197d8` |
| `tests/test_increment16c8a_db.py` | `4d3f282379f062cebaa21f5d115b3da1f65588dfa80ea81ebf14a54a5486b705` | `22680addb39ac7c2929c5b91e464ca1970ce1720d049b3f262fbdbfe307f12ea` |
| `tests/test_increment16c8b.py` | `6b71341bd7913a250cbcfe8c9cc566d1ed224a6ab67c1acb35814972b7124f65` | `826282a59e08dcc0799034e2cbd8126d28d98e5d97564a9625daa703c8640ab8` |
| `tests/test_increment16c8b_db.py` | `56f30b0fb7599a71bd7ce592f5eca01e513dde0263c9ee37786823e1db0c477f` | `b3e3a2239f5b1ad2fce9211c2cf6e5411bf684786ec4de1610f59f2e9b937bc1` |
| `tests/test_increment16c8c_db.py` | `e51f27ef5cd77c46c7cb27e3afc0ac5002968ace49d86a4dc7068cb094085829` | `24e07fc837d253354c944b8472f51858c2ffebce373637126f549e0c8831dcb6` |
| `tests/test_increment16c8d_db.py` | `38d07d00481773fe373b429e8a872ff45d6b8b80a1b3d178a236eb08b7d66bdc` | `ccce21facae3b7b11c771491dd06018f9430bba029381672a4570463d3e12208` |
| `tests/test_increment16c_db.py` | `10e8417d731b8f43730e0e24dc037cf9c3371ac8ec4d50a8ab0e3f5a6e1e0add` | `28877ffaab0092ddaa55ef8f16e63d9abf58807497932d229a738b3aa1142bec` |
| `tests/test_index_rebuild_db.py` | absent | `944d731a1df3c9ed0099d28f3b29808ee0ad76d94f66bcdf385c1f8fa5eedc46` |
| `tests/test_reference_chunker.py` | `f0684667c2a82fcb0d0dd9f3429da7b6223ddd214d8baf6484254fabab9ab32c` | `fb9342478d5784f3b76c6d48c1ef4e9a488c186cc1f0c8d813e13d98b461a706` |
| `tests/test_search_waiting_db.py` | absent | `8f75014c61dbf8ac6fdb0f40dd9646ef25d80737f3d798fee3491e17d15a7929` |
| `tests/test_skeleton.py` | `84b90e71348b49f1d65a87823887285b66225cf2fd9b09a135da2f3b8c871048` | `05872cdb2e72b186cd712ad8c744565399e5934c7dba9e057e5c2827456a2ad8` |

## Independence

Codex wrote this code, and Claude agents reviewed it. Claude wrote parts of the tests: the reference chunker, which Codex reviewed, and a few test repairs. Claude wrote this record. It states the owner's decision and accepts nothing on Claude's own authority.
