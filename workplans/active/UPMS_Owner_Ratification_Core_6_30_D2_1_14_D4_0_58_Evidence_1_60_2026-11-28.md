# UPMS Owner Ratification of Core 6.30, D2 1.14, D4 0.58 and Evidence 1.60, and Acceptance of Increment 11a (D-191, D-192), 28 November 2026

28 November 2026 · ratified and accepted by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification and decision record

**This is the product owner's ratification and acceptance.** Astra's round nine recommended PASS for both questions. The author then put two questions in Owner Questions 19 (`UPMS_Owner_Questions_19_2026-11-28.md`, `bec18839173783dafe91741de1a1d71a44abac5e652ae44d171bae8de7b73c4b`):
- §1: ratify the D-186 package as listed, or name changes;
- §2: accept increment 11a at `fdf9689`, or not yet.

The author had stated that ratifying the package would not accept 11a. The owner answered **"Ratify and accept"** (28 November 2026). That answers §1 and §2. Questions 19 §3 (where to repair the routed recovery defects) is still open.

## 1. D-191: the ratified texts

Each text is ratified at exactly this hash. Any other revision needs its own review and ratification.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_30.md` | `2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7` | Accepted-current D3 core, replacing core 6.29 (`d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b`). The annexes are unchanged: retrieval-and-scale annex 6.28 (`be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda`) and anonymous-review annex 6.7 (`ae4485e45a0e9d495c58a6b135729e966e9ac866ae03df2936bb13425aac5d9e`). |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_14.md` | `77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a` | Accepted-current D2, for retrieval only (D1 1.20 §9), replacing D2 1.11 (`3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f`) |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_58.md` | `e431d4759c71f2a5ad0173a97c78ef51392880375db0d55d6411df643a9f56a7` | Accepted bounded D4 specification for Slice 1a-core, replacing D4 0.51 (`f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8`) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_60.md` | `53ba601e5c8a1d73da1053a39e7bc4e6bda79a108ad19e7227b419d35b84bdd2` | Accepted executable evidence specification, replacing evidence 1.53 (`6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3`). Its retrieval bench plan is still 1.2 (`UPMS_Retrieval_Bench_Plan_Candidate_1_2.md`, `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0`). |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Unchanged. It stays accepted-current under the 20 November ratification and is bound with the texts above. |

**Changes.** The change maps quote every edit. Astra replayed each transition it reviewed byte for byte; the author's replay is `.dev/wip/d452/replay.py`. The original maps for D4 0.53 and evidence 1.55 do not replay, because newlines were stripped. Their corrected successors do replay; the originals are kept unchanged as frozen records.

| Change map | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Candidate_6_30_Change_History.md` (A.40, 6.29 → 6.30) | `541ed5477aa641af302b09b3919b7e57a7b5bbeadf8c9e39105bc136b7926848` |
| `UPMS_Retrieval_Method_D2_Candidate_1_12_Change_History.md` | `13b202a60b9f26b0aa4175f8d632b81a6177c7a65e55839622308b67ce073f57` |
| `UPMS_Retrieval_Method_D2_Candidate_1_13_Change_History.md` | `9276b53727d57d7e1fab46b7b4fac3c3508987b24a68aebdd3c12807738c8ecd` |
| `UPMS_Retrieval_Method_D2_Candidate_1_14_Change_History.md` | `9a3fad28a4c3008977d028d26e1184899b513d7e95c7eaed2fdbb20c69726741` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_52_Change_History.md` | `4c0da1fa3c0d436b83b3684147aa73776145fb6d5114ffb56642eefad0b846d6` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53_Change_History.md` (does not replay) | `34dfd57bfd499a58d6d79c208e4ebcbbe6376475deb462358da7ac9b0ba5dd61` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53_Change_History_Corrected.md` | `b417cb4c0ec628110374d03b1c8e6ee23f30d7ba6fcd2e358039a17858aa3079` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_54_Change_History.md` | `d330c87a7be98af14cce25ae75c81155917ed4ada7132b75d70db8db247f5b6d` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_55_Change_History.md` | `31ec6b3b479a01f051ccf38c3962bbd6df4649ef6ac6db0ceeb40d4f74afb8a3` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_56_Change_History.md` | `1ccc0cb86357aa0d787a9a0441e778a6c95fa2b3d1354f3db3b03d9ae5048f17` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_57_Change_History.md` | `6984f737e624f6134514aeb92e58b77e9a7e323d03984006c58af3a7f0244d2b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_58_Change_History.md` | `14d8efb7ff51a2cc19bf3c2bafa41dd0915d9b60dea13b21b567dc5874f41534` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_54_Change_History.md` | `502ed5e883c06a8c630ce2849a098369cdffcca82cd032244da969939c2cc780` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55_Change_History.md` (does not replay) | `534944b0e1419032e470b7d5cfe9c35788cff089b9183d1e9a444f777d6c00d4` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55_Change_History_Corrected.md` | `4399c8b334a69d27544dd3ef027d65c4b573621ee0dbb8f7b59582fde84caa96` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_56_Change_History.md` | `5a7e40a7f7275301f572c8ff97a1fade9cce61cee90cadd016f340cde07a9613` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_57_Change_History.md` | `ef42dff11e8dab47b619aa80ffa90a178e030fc402601a17e2f3f1db22c6965d` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_58_Change_History.md` | `b45a12342c333222383c50704c91ea4b443b66341d885aed6580e3d8e180f159` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_59_Change_History.md` | `4245bc237be0015ed9b277848aec54c13df748744b6e96460bcc7c02b252fcb4` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_60_Change_History.md` | `b82cb41e524e4319d7ce9ddcb845fddf7453cb5e412ee38bccbe6af9af1bc7f2` |

**What the texts realize.** They realize owner decisions D-186 to D-190 (`UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md`, `a1487fd28cb56dece75e4874a76613f46264adb91aa6bb430de59f22d5a83e7c`):
- **Core 6.30** gives a response a bounded **structure part** beside its content (D-186 at D3). It puts the scope statement in the envelope of every read of records (D1 F-46.2), and has the work budget bound each build (D-188).
- **D2 1.14** adds `G`, the structure part, to `X` and to the returned-context component of the task budget.
- **D4 0.58** realizes:
  - D-186: content is memory text only, and structure is bounded per class and per scope;
  - D-187: `plan_ref` re-issue, and an escalating re-issue as the terminal path's stated limit;
  - D-188: the engine cap per build, with R13-1 accepted;
  - D-189 and D-190;
  - the readings R-27 to R-37.

**What ratification covers.**
- **The texts as written, with their own qualifiers.** Initial defaults stay initial defaults, and values left unset stay unset.
- **The author's proposed defaults, which are in the texts:**
  - the task allowance is charged with memory text and structure, `C + G`;
  - the structure limits: 2,500 for orientation, 6,000 for recall, 12,000 for explanation and decision basis, plus 600 per further scope;
  - a task reference of at most 32 reference tokens as its JSON string, and 128 characters;
  - the re-issue margin of 5% plus 32 tokens.

  They are bound now as the texts' initial defaults. Changing one needs a revision.
- **The Status lines still read "PROPOSED".** This record governs instead; frozen text is not edited in place.
- **Implementation** of Slice 1a-core follows D4 0.58, and evidence for it is judged under evidence 1.60.

## 2. D-192: increment 11a accepted

**Increment 11a is accepted at commit `fdf968970fc62a2557695479ad1f94f20c154533`** (branch `upms-increment-11a`), within its stated scope under the package ratified above.

The owner relied on:
- **The runs:**
  - the whole suite at `b59509f`, the last product-code change: 987 tests OK;
  - the affected modules: 312 tests OK;
  - 25 of 25 targeted mutants killed;
  - the D-186 and D-187 classes at `fdf9689`: 19 tests OK.
- **Unchanged product code.** Astra confirmed by Git that product Python and SQL are unchanged from `b59509f` to `fdf9689`.

**Stated limits accepted with it:**
- the escalation notice carries no `approval_ref` until increment 16 builds `upms approve`;
- R13-1;
- the terminal window;
- other operations over-count their memory text;
- the per-scope structure term is unit-tested only;
- the route of several items in one key group is untested.

## 3. Evidence the owner relied on

**Independent reviews.** These are by Astra (GPT-6 Astra through Codex, OpenAI family), outside the Claude author family. Everything reviewed was written by Claude.

| File | SHA-256 | Result |
| --- | --- | --- |
| `UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_4_Astra_Review.md` | `d47a67834fb86ad1c16389bf3a14b2209a5ac9a55613814e8ee8190fd5c415ff` | NO-PASS, NO-PASS |
| `UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_5_Astra_Review.md` | `95ed6757160afbadbaf59b90fb9626eb8baed7506be58cf2e170ae9cf7e1f5b3` | NO-PASS, NO-PASS |
| `UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_6_Astra_Review.md` | `71748fefd53c90f5806201d19bf0fc7103b1e644da42bea19af593c53ec2ada4` | NO-PASS, NO-PASS |
| `UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_7_Astra_Review.md` | `80d7e9fafda219e7a8d2933528d7a5786d7b87d120a049a357a9594253b0285d` | NO-PASS, NO-PASS |
| `UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_8_Astra_Review.md` | `d28d9f6e04ef14415a74c96475e8e6b6cf91f2535d4c6b88aad9b10e83a9b446` | NO-PASS, NO-PASS as submitted |
| `UPMS_Review_Request_Slice_1a_Core_Increment_11a_Repairs_Independent_9.md` | `29b1bdac0b35d63291bf769b6931183edb1c4e656d5afc5131658cbdd9d27159` | Request for round nine |
| `UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_9_Astra_Review.md` | `ea4774d7e5200540d203f7ef3155ac94a4738d9e1e6932db597bdc3bd4c131eb` | **A: PASS** (the package is fit to put to the owner for ratification); **B: PASS** (11a at `fdf9689`, within its stated scope). No new SERIOUS CHALLENGE; SC-I11AR8-01 closed. |

**Same-family reviews, not independent.** Two Claude reviews preceded the Astra rounds. Both were NO-PASS, and their findings were repaired:
- `UPMS_Slice_1a_Core_Increment_11a_D186_D187_Claude_Review.md` (`e6770f68ca6af311f058ce0010f0ec6f6ee88cf5727cfa013e99b3ddb24f3cfe`);
- `UPMS_D4_0_52_D2_1_12_Evidence_1_54_Claude_Review.md` (`6b046310b1669d5bf1fe634b16b85f4f3575fecd809b9774e0e753a05ec8b9c0`).

**Round nine's own limits:**
- **Unexamined:** fresh database and daemon integration, full regression and mutation runs, production performance, multi-scope end-to-end behavior, retrieval quality, calibration, comprehensive confidentiality and assembled gate qualification.
- **Unreachable:** the live GitHub issue search failed, and private correspondence was not searched.
- **No empirical scientific or retrieval-quality finding is claimed.**

The whole-suite and mutant runs are the author's. Astra reviewed their records but did not rerun them.

## 4. What this does not decide

- **Owner Questions 19 §3 stays open.** These recovery defects in other operations predate 11a, and Astra judged routing them outside 11a acceptable. Evidence row C-10.3-22 stays `partial`.
  - `delete_preview`, `delete_confirm`'s fresh preview and `deletion_status` copy their whole arguments into the recovery call.
  - Event `expand`, the overview's fallback and `explain_access` offer calls without the task reference.
- **Owner Questions 16 §8 and §11 stay open:**
  - SC-I11A-01 to 03;
  - the reading of core §7.4 for tagged records in the E2 index.
- **Not accepted:**
  - increment 11b;
  - the merge of 11a into 11b (`5583336`, made under D-189);
  - any later increment;
  - the assembled contract cases;
  - Gate 1a-core;
  - deployment.
- **No push, merge to `main` or tag** is authorized by this record.
- **Carried to the next revisions:** the earlier documentary debts F-D122-01, F625-01, F629-01 and F-D451-01.
- **Unchanged:**
  - D1 1.22;
  - annexes 6.28 and 6.7;
  - bench plan 1.2;
  - profile 0.60;
  - the host-check files;
  - owner decisions D-1 to D-190.
