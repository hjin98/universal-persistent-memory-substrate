# UPMS Owner Ratification of the D-205 Package: D4 0.74, Evidence 1.76, Bench Plan 1.7, Core and Annex 6.32, D2 1.15 (D-206), 3 December 2026

3 December 2026 · ratified by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification record

**This is the product owner's ratification.** Astra recommended PASS for each text. The author then asked "Ratify the six texts in Owner Questions 26?" (`UPMS_Owner_Questions_26_2026-12-03.md`, `5ea5770f0e1c8e0d64632dbe430b148b51fd63dc169d7b5cf5e4bf02d2d1a3e7`). The owner answered **"Ratify"** (3 December 2026).

## 1. D-206: the ratified texts

Each text is ratified at exactly this hash. Any other revision needs its own review and ratification.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_74.md` | `0035a9d605f3f48a3c7476403012b7dea4a0ef3eb9b0c9af8e1d86fc55dca8bd` | Accepted bounded D4 specification for Slice 1a-core, replacing D4 0.69 (`0b4aa1f07119425b1ea6e6722d93df41a084844bdae70f9252a164ac4b1e06c5`) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_76.md` | `113e83fd1e31259236171c15553bb638018ddb48f68fad028bbab6bebe574e2f` | Accepted executable evidence specification, replacing evidence 1.71 (`b18c1cdfc581bcf6e0239c93c3f32930c9df25fbccc9ac3297da0795b31c8f77`) |
| `workplans/active/UPMS_Retrieval_Bench_Plan_Candidate_1_7.md` | `d70976ea2ac14cb24513ed1eae7e66658770d1f5b6a05086d2e04b3cf6a7bc60` | The retrieval bench plan bound with evidence 1.76 as its §6.10, replacing bench plan 1.2 (`03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0`) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_32.md` | `85729d1af6f070818da1cd30c2b1948849b94bbe4bd41448867de65a8551b7bb` | Accepted-current D3 core, replacing core 6.30 (`2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7`) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` | Accepted-current retrieval-and-scale annex, replacing annex 6.28 (`be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda`) |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_15.md` | `03e51b808eda3693cb7884dc93ae96c2798d3d1e9a57719cbbcf05bce871599a` | Accepted-current D2, for retrieval only, replacing D2 1.14 (`77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a`) |

**Unchanged and still accepted-current:** D1 1.22, the anonymous-review annex 6.7, the pilot profile 0.60 and the host-check files.

**What they realize.** The rulings of D-205 (`UPMS_Owner_Decision_Open_Rulings_2026-12-03.md`), by the register in `UPMS_Owner_Questions_25_2026-12-03.md`. The change map of D4 0.70 places each register row.

## 2. Considered by the owner

Questions 26 told the owner of two differences from what D-205 adopted, and the owner ratified the texts with them:
- **A2:** a purged unit's wrapped key is removed from the live store, instead of being kept in a separate store outside the backups.
- **B16:** vectors and inference copies of request text are never retained; the query text stays, encrypted, in the recorded plan.

## 3. What stays open

**SC-D205-R3-01:** the interval method of the comparative study. The ratified texts state it as open and suspend every use that depends on it: freezing a study, the bench's held-out confirmation and adoption, and any qualifying result. Ratification keeps that suspension and does not accept the method. Owner Questions 27 asks for the replacement's rule and size.

## 4. What this does not do

- It accepts no implementation. Increments 11a to 11d stay accepted within their scopes and under the texts they were judged by. Code that does not yet realize D4 0.74 is owed to increment 16c.
- It merges, pushes and tags nothing.
- The Status lines of the texts still read "PROPOSED". This record governs instead; frozen text is not edited in place.

## 5. Records

| Review | SHA-256 | Result |
| --- | --- | --- |
| `UPMS_D205_Package_Independent_Astra_Review.md` | `6fa01a2c8542b1da97066f2ae96f072422fbb2e82d29e9659990306db0f03a68` | Round one: D2 1.15 PASS |
| `UPMS_D205_Package_Independent_2_Astra_Review.md` | `ee177b7773ab0c984d3174046f5d0a5b5cda3bb951b4c727d09030a993be4beb` | Round two: core and annex 6.32 PASS |
| `UPMS_D205_Package_Independent_3_Astra_Review.md` | `3f1b9011d0f3bbec0201bd6440675322592f62c98efcf6ed3ac85db93b1130d8` | Round three |
| `UPMS_D205_Package_Independent_4_Astra_Review.md` | `3ff58c1dd5216a7bf157477d0f7ec54a8c219f4ed1988b7b85daedbd7f4d19fb` | Round four |
| `UPMS_D205_Package_Independent_5_Astra_Review.md` | `0ac06a542c9ad33fb078fc8d4ecd9f6a45f513cdb4ea2a08bef801627e3470f3` | Round five: D4 0.74, evidence 1.76 and bench plan 1.7 PASS |

| Change map | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_70_Change_History.md` | `c5ec3083d2bf36a3028bcf83293862fcac1da16ee8b5a9069f8211aeb0564851` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_71_Change_History.md` | `5953a410184a0d76e29d88b45f6aef439c765c27d8d0467f4d3e8bf73a05a7f9` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_72_Change_History.md` | `5426003b252a526a95f0bba771cfbe7801aca06d11736702e23461e215a395aa` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_73_Change_History.md` | `585dce1fb5d16ad111fce64bc356f44e4f23b28c60aafd2ae8208e82e82a823d` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_74_Change_History.md` | `1a317207060442d96b12175a6b679eb5fd691cccf299e3cd587b730a044b9e44` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_72_Change_History.md` | `66ac8b81566bf4e4dcf6ffd5038f21bca0318f3c39f5ca7a4b377f870b9e950a` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_73_Change_History.md` | `426f1cdc47dbf2a39f268cfba200cd03a6de12e477cb76ca5e80dd343ab97a37` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_74_Change_History.md` | `d2bd0a2c3499366e1998f571d52a5a0de2bbc793bff55ead7f7f0493d1c8044e` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_75_Change_History.md` | `7e2f5fbbfd6bc632143e3f316e2f06b7670e4a6285aac41812c8965e888a770f` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_76_Change_History.md` | `e145789cc260e7472725045b7ba838a010905eb7872fc7291754fbe66cf6c8d5` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_3_Change_History.md` | `01e94ff87bba9dc729445e8a9092cd4e390348ea8bc930a02ddc697d45d43070` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_4_Change_History.md` | `aa369f8a1d646424d0d1f72a940cbae81476fca7f3e6ab8ea385bd18aa4523a9` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_5_Change_History.md` | `de55de3f66bf5f1128af850f8740afd1ca6e877e52260571bad4605b6d64ed48` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_6_Change_History.md` | `564da95834cda38fa0fa0f52ee850be8f80143bc76f4e3ce5800c5282e2746b6` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_7_Change_History.md` | `1188fed2e0063621ac26fb650c78af191a40648f7c0d7d48255c891537423840` |
| `UPMS_Architecture_Manual_Candidate_6_31_Change_History.md` | `36e8259932029a59510ad7123621de6149a16b4172a711bed769b5909cc8ddcb` |
| `UPMS_Architecture_Manual_Candidate_6_32_Change_History.md` | `b362cb4b6ec7b1a0f8c332fddf9e2abbb7bc148bb9a478a16c29233456ba95ff` |
| `UPMS_Architecture_Manual_Candidate_6_31_Annex_Retrieval_Scale_Change_History.md` | `d7bd01ef622b66a87dfba12408c5154f5f17d8aab2b56a3f071701dfa29d96e9` |
| `UPMS_Architecture_Manual_Candidate_6_32_Annex_Retrieval_Scale_Change_History.md` | `002944833fce20b8cc5bba9902a02d5d7cf491985680e7330ba6e9de0bfee8f4` |
| `UPMS_Retrieval_Method_D2_Candidate_1_15_Change_History.md` | `5189073cc8138da091c823480f3a34cafac00790ba8f18ea39343be5b85ef70f` |
