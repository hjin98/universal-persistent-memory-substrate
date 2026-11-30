# UPMS Owner Ratification of D4 0.68 and Evidence 1.70, Acceptance of Increment 11c, and the R-41 Direction (D-200, D-201, D-202), 30 November 2026

30 November 2026 · ratified, accepted and decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification and decision record

**This is the product owner's ratification, acceptance and decision.** The author put three questions and one notice in Owner Questions 23 (`UPMS_Owner_Questions_23_2026-11-29.md`, `81e3e6714748c6cb007075d1b256646f5f4351341b3147fa45a516261e64914e`):
- §1: ratify D4 0.68 and evidence 1.70;
- §2: accept increment 11c at `3d58c86`, under those texts as ratified in §1;
- §3: choose how R-41 is to treat a later row over its class limit under a short allowance, for the next D4 revision;
- §4: a notice that the 10b, 11a and 11b embedding test classes hold the e5 model, which Claude will fix in the next hygiene change unless the owner objects.

Claude asked in the Code tab: "How do you rule on Owner Questions 23 §1–§3?" The owner answered **"Ratify, accept, 3(a)"** (30 November 2026). That answers §1, §2 and §3. The owner raised no objection to §4. Set 23 §5, the questions still open from earlier sets, was not asked and is not decided.

## 1. D-200: the ratified texts

Each text is ratified at exactly this hash. Any other revision needs its own review and ratification.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_68.md` | `e448aef878211790cf590b697f4cba8e8cb12f48c44fe4c6de64dcfd5eb186b1` | Accepted bounded D4 specification for Slice 1a-core, replacing D4 0.61 (`c7afbd6682f045daf81ee84d2b475ae0d6a65243efd853635b700c31f37eab8c`) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_70.md` | `8dbfe48077d907d21d7cba41d22d69438e0f8501b03427e3b4857ecb40deeb90` | Accepted executable evidence specification, replacing evidence 1.63 (`f6b62ce218975a5adf9c6b19e9c161b73ab77e82ed75cb88e8c2ad93192c603e`). Its retrieval bench plan is still 1.2 (`UPMS_Retrieval_Bench_Plan_Candidate_1_2.md`, `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0`). |

Unchanged and still accepted-current under D-191, D-197 and the earlier records:
- D1 1.22 and D2 1.14;
- core 6.30 with annexes 6.28 and 6.7;
- profile 0.60;
- the host-check files.

**Changes.** The intermediate drafts D4 0.62 to 0.67 and evidence 1.64 to 1.69 are not ratified. They are the chain each change map quotes, and Astra replayed the maps round by round.

| Change map | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_62_Change_History.md` (0.61 → 0.62, 10 edits) | `5f70578a5dec999bae9045a22a0e14fd3f03e67788b76ba71a0317dc6672cc1c` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_63_Change_History.md` (0.62 → 0.63, 9 edits) | `955cfd731a5aab9292d943842cf36e882d5badf668cab89d2932e645fb1e2820` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_64_Change_History.md` (0.63 → 0.64, 10 edits) | `591bdbf2ffa1111ffa7f9c09a7eb663da6d0d327235c234a7e1fb547509057be` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_65_Change_History.md` (0.64 → 0.65, 7 edits) | `56eedc69fc687420da49586c9e48c7da7c5897fb17b24ffcac1d54499907796e` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_66_Change_History.md` (0.65 → 0.66, 8 edits) | `0b2a32d28500f632d4674eeed4d96fd6aeca4453a1630018387e5c1cb31f0535` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_67_Change_History.md` (0.66 → 0.67, 7 edits) | `290875db9ef13295ab4d911daaa2de5254b2303e75cbe6d9340f0c26fab67c08` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_68_Change_History.md` (0.67 → 0.68, 6 edits) | `2ae24b3009af330fc04358514beee18538de35903473f6f8d2202ab61d88e49f` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_64_Change_History.md` (1.63 → 1.64, 11 edits) | `a1b094b69538a4b0f5973962b57096e74035e6a16cd2fbe2236c788db19ed34e` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_65_Change_History.md` (1.64 → 1.65, 8 edits) | `6d456b6c5497be7537d880803f173c960a4a9600738148b5fd8e979092a9249d` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_66_Change_History.md` (1.65 → 1.66, 9 edits) | `67063c148fa1842a8876f93ec8fd36a6de74c327d26862c38a2b1f4330828cc9` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_67_Change_History.md` (1.66 → 1.67, 9 edits) | `dd1b1a13b4b329dc7faae8dfb50546cd1a2dd6d5108c622ff0eb7f4c8c0014bd` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_68_Change_History.md` (1.67 → 1.68, 7 edits) | `c7beaf3eb45c7179001f908a9ef8a6ca2c9c12a3855681b9e307bfa7bb9856d2` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_69_Change_History.md` (1.68 → 1.69, 6 edits) | `84ac2ffde71870c9852babd74f6783d2ad2386aa4d6cfb246b94613f0f57de89` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_70_Change_History.md` (1.69 → 1.70, 6 edits) | `ae49547ee5f42a027eb143fcbd82f57ee1c26cfe4ea3ff645b7ba18fc43d81ed` |

**What the texts realize.** Owner decision D-199 (`UPMS_Owner_Decision_Recovery_Fit_Increment_2026-11-29.md`, `ace3c099816ed1ad3957bd892c70bda1d619fbf3044ef6203d2a090e3f5dcf5e`), the recovery fit of the other operations, and nothing else:
- **Every recovery, fallback and continuation call:**
  - keeps `task_ref`;
  - fits the 256-token control envelope (§10.10);
  - carries no continuation token, so a restart begins at the first page (R-40).
- **R-41's order for a read that cannot be served:**
  1. unreadable restore coverage answers `recovery_unavailable{reason: coverage_unavailable}`;
  2. a task allowance below the smallest page gets the owner's escalation, with its estimate;
  3. a page no class limit can hold answers `recovery_unavailable{reason: page_over_limits}`;
  4. a zero `max_content` gets the compact recovery directly;
  5. no offered call is one that cannot progress.
- **Two re-deliveries that commit nothing:**
  - `upms_record_coordination{offer_ref}` for a key offer (§12.1);
  - `upms_delete_preview{preview_ref}` for a recorded deletion preview, including after a restore (§12.6).
- **`release`** names `key_offer_ref?` and `deletion_preview_ref?` (§5.2).
- **In the evidence:**
  - case Q3-9 (RF-1), parts (a) to (o), and its mutants;
  - C-10.3-22 now covered;
  - new rows C-10.10-21, C-12.1-25 and C-12.6-31.

**What ratification covers.**
- **The texts as written, with their own qualifiers.**
- **The Status lines still read "PROPOSED".** This record governs instead; frozen text is not edited in place.
- **Implementation** of Slice 1a-core follows D4 0.68, and evidence for it is judged under evidence 1.70.
- **D-202 below** directs a change to R-41 at the next D4 revision. Until that revision is ratified, D4 0.68's R-41 governs as written.

## 2. D-201: increment 11c accepted

**Increment 11c "recovery fit" is accepted at commit `3d58c86deefe8566395115c1eb3d5f234866a5d2`** (branch `upms-increment-11c-r4`; the same commit is the tip of `upms-increment-11c`), within its stated scope, under D4 0.68 and evidence 1.70 as ratified above.

**Its history and authorship:**
- six rounds on 11b at `dce85c8` (D-198): `8e463ea`, `2373bb4`, `15872cb`, `3c09d87`, `e3c6b06` and `3d58c86`;
- written by GPT-6.2 Sol (Codex) and committed by Claude.

**Its scope:** D4 0.68's recovery fit for:
- history, evidence and event expansion;
- overview and context;
- search and discover;
- preview re-delivery, deletion status and key offers.

**The owner relied on these runs:**
- **The whole suite at `3d58c86`**, run by Claude:
  - all 37 test modules in 70 memory-capped processes;
  - 1,087 tests OK, none skipped;
  - no leaked directories or test clusters.
  - Log: `.dev/logs/wt11c_split_3d58c86.log`, `d2300a8fa7c9331b85b01478a051398971de16073f9f3713f516451a1992e34a`.
- **Sol's round-six module runs,** each module in its own memory-capped process:

  | Module | Tests |
  | --- | --- |
  | 11c | 38 |
  | Overview | 48 |
  | Coordination | 20 |
  | Lifecycle | 24 |
  | Deletion | 38 |
  | Owner history | 24 |
  | Restore assembly | 38 |

- **Sol's mutants:** all 74 `c11c_` mutants caught by their intended assertions (`tests/review_mutants_result_increment_11c.md`).

**Stated limits accepted with it**, as recorded in `src/upms/README.md` (I-214) and the reviews:
- **F-11C-R3-03.** A later-page restart is judged against the current row alone. One restart can therefore spend allowance re-sending earlier rows before the next continuation escalates. It is bounded to one wasted restart and covered by R-40's reopen trigger. Claude chose disclosure over a code change (D-147), and the owner accepts it with 11c.
- **Owner escalation entries are notices** until the executable approval path exists (I-212).
- **The other I-214 Open items:**
  - the pre-11c overview and context continuation;
  - the search continuation's one-item estimate;
  - the snapshot a plan re-issue can observe.
- **F-11C-R4-01** is the behavior D-202 directs to change at the next D4 revision.
- **F-11C-R4-02 (Low, evidence):** a mutant for the overview's index re-pack from the current row is still to be added.

## 3. D-202: R-41 at the next D4 revision

The owner chose **option (a)** of Owner Questions 23 §3:
- **The rule.** At a later page, when no permitted page or layer within the class's limits can hold the row the page stopped at, the read answers `recovery_unavailable{reason: page_over_limits}`. This comes before the allowance judgment, so no approval is asked that would deliver nothing new (F-11C-R4-01).
- **The companion note.** The allowance judgment at a later page also covers the row the page stopped at, when the class limit can hold that row (Claude round-three review). This is what the code already does.
- **The code change to follow.** A small change in `NothingFits.recovery` follows that revision, with its evidence. Both are owed in the next increment.
- **What binds until then.** This is a direction for the next D4 revision. That revision needs its own independent review and ratification. Until then, D4 0.68 and 11c's behavior govern as accepted.

## 4. Evidence the owner relied on

**Independent reviews of the texts.** These are by Astra (GPT-6-based Codex, OpenAI family), outside the Claude author family. Everything reviewed was written by Claude.

| File | SHA-256 | Result |
| --- | --- | --- |
| `UPMS_D4_0_62_Evidence_1_64_Independent_Astra_Review.md` | `cd88bfe446ac2c78c95db17e30587cd54c7548ec4a47ac68446a61e78b6c713e` | NO-PASS (SC-D462-01; F-D462-01 to -03) |
| `UPMS_D4_0_63_Evidence_1_65_Independent_2_Astra_Review.md` | `0519be4d8d1be665b10b7b2c0c4a92e8cddcb50997b4a12467a4463d9a8e804b` | NO-PASS (SC-D462-01 open; F-D463-01, -02) |
| `UPMS_D4_0_64_Evidence_1_66_Independent_3_Astra_Review.md` | `0e53dda68617bd6d3b85e5ef4e998c6894961e58df28cd348751071fe625cb4b` | NO-PASS (SC-D462-01 partly repaired; F-D464-01, -02) |
| `UPMS_D4_0_65_Evidence_1_67_Independent_4_Astra_Review.md` | `ee9262e6604ba2c067632ba6092940b4dec9b3c56cc23f9a12a72985cd7e202a` | NO-PASS (F-D465-01) |
| `UPMS_D4_0_66_Evidence_1_68_Independent_5_Astra_Review.md` | `5bd7509e7c5103ee34981c533739b16390d87fbe8525629e0f53baec7834e151` | NO-PASS (SC-D466-01; F-D466-01, -02) |
| `UPMS_D4_0_67_Evidence_1_69_Independent_6_Astra_Review.md` | `3958bb36246f653b3ceaa18ce646e908fe327ba52cf3bea479856366831073f8` | NO-PASS (SC-D467-01; F-D467-01, -02) |
| `UPMS_D4_0_68_Evidence_1_70_Independent_7_Astra_Review.md` | `48760402b2ff7a31503f75041c9cd9e7e7a5c4f8fb65ae7fba59049a64d78fec` | **PASS:** fit for ratification within the delta scope; no new finding and no SERIOUS CHALLENGE |

**Independent reviews of the code.** These are by Claude subagents (Opus 5.5) reviewing Sol's code: cross-family, and so independent for the code.

| File | SHA-256 | Result |
| --- | --- | --- |
| `UPMS_Slice_1a_Core_Increment_11c_Claude_Independent_Review.md` | `eb305326ea5d91ca20070ebde920bf4ada9243c069c295248624671fe35425be` | NO-PASS at `15872cb` (F-11C-C01 to -C08) |
| `UPMS_Slice_1a_Core_Increment_11c_Claude_Independent_Review_2.md` | `aff6e36f6960c17ebc2d5d9b5c76155f8050930d476ee0bcb6f153a082960f32` | NO-PASS at `3c09d87` (F-11C-R2-01 to -04) |
| `UPMS_Slice_1a_Core_Increment_11c_Claude_Independent_Review_3.md` | `e760130c819d1411408d468e11faff70dcee6758c8ebb81bad2b7b979dae3e43` | NO-PASS at `e3c6b06` (F-11C-R3-01 to -05) |
| `UPMS_Slice_1a_Core_Increment_11c_Claude_Independent_Review_4.md` | `56ad7b645df482939308333fdee92f92cfe9d2ca6e2ff7085351eee689fb985c` | **PASS** at `3d58c86`, conditional on D-200; F-11C-R4-01 and -02 Low; no SERIOUS CHALLENGE |

**The reviews' own limits:**
- **Unexamined:**
  - production performance and timing side channels;
  - retrieval quality and calibration;
  - comprehensive confidentiality;
  - deployment and assembled gate qualification.
- **No empirical scientific or retrieval-quality finding is claimed.**

## 5. What this does not decide

- **Owner Questions 16 §8 and §11 stay open:**
  - SC-I11A-01 to 03;
  - the reading of core §7.4 for tagged records in the E2 index.
- **Not accepted:**
  - any later increment;
  - the assembled contract cases;
  - Gate 1a-core;
  - deployment.
- **No push, merge to `main` or tag** is authorized by this record.
- **Carried forward:**
  - D-202's R-41 revision and its code change;
  - F-11C-R4-02's mutant and the release of the test model in `tearDownClass` (hygiene, §4 of set 23);
  - the documentary debts F-D122-01, F625-01, F629-01 and F-D451-01;
  - the annex statement of the R14 item 1 and T159 reading.
- **Unchanged:**
  - D1 1.22, D2 1.14, core 6.30 and annexes 6.28 and 6.7;
  - bench plan 1.2, profile 0.60 and the host-check files;
  - owner decisions D-1 to D-199.
