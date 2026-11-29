# UPMS Owner Ratification of D4 0.61 and Evidence 1.63, and Acceptance of Increment 11b (D-197, D-198), 29 November 2026

29 November 2026 · ratified and accepted by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification and decision record

**This is the product owner's ratification and acceptance.** Astra's round five recommended PASS for both questions. The author then put two questions in Owner Questions 22 (`UPMS_Owner_Questions_22_2026-11-29.md`, `72a8ea9256fa4c5d17a6216f7782f4e2c2bdc8f1d24eb9bd7ed474b8d08ef4ed`):
- §1: ratify D4 0.61 and evidence 1.63;
- §2: accept increment 11b at `dce85c8`, under those texts as ratified in §1.

Claude asked in the Code tab: "How do you rule on OQ22 §1 (ratify D4 0.61, evidence 1.63) and §2 (accept 11b)?" The owner answered **"Ratify and accept"** (29 November 2026). That answers §1 and §2. Set 22 §3, the questions still open from earlier sets, was not asked and is not decided.

## 1. D-197: the ratified texts

Each text is ratified at exactly this hash. Any other revision needs its own review and ratification.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_61.md` | `c7afbd6682f045daf81ee84d2b475ae0d6a65243efd853635b700c31f37eab8c` | Accepted bounded D4 specification for Slice 1a-core, replacing D4 0.60 (`e87c56c02c6c3924f24b877a8f3166d68d776616a0aa705e38ab172542c3a1be`) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_63.md` | `f6b62ce218975a5adf9c6b19e9c161b73ab77e82ed75cb88e8c2ad93192c603e` | Accepted executable evidence specification, replacing evidence 1.62 (`f614735403548a28eefbeca99043bbb222f5abec72c481ff5807620bf76804d0`). Its retrieval bench plan is still 1.2 (`UPMS_Retrieval_Bench_Plan_Candidate_1_2.md`, `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0`). |

Unchanged and still accepted-current under D-191, D-195 and the earlier records: D1 1.22, D2 1.14, core 6.30 with annexes 6.28 and 6.7, profile 0.60 and the host-check files.

**Changes.** The change maps quote every edit. Astra replayed both byte for byte in her round five.

| Change map | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_61_Change_History.md` (8 edits from 0.60) | `fa622808611e38d8556bc164f9fafbea891a3c773a9064736b351ace5da9d639` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_63_Change_History.md` (11 edits from 1.62) | `8f8b65f2862e2e9b6ee7715bf23563f6f47095305a0bc9326518e69526642b86` |

**What the texts realize.** Owner decision D-196 (`UPMS_Owner_Ratification_D4_0_60_Evidence_1_62_2026-11-29.md`, `83ffad10f6aa6747986df60f130e1e6e8b2b741d48734729089b29aaffca6513`), and nothing else:
- **D4 §10.7:** `discover` serves no similarity proposal. Its answer states similarity as `not_evaluated` with reason `no_query_text`.
- **Hub orientation:** the `discover` answer names `upms_get_overview`, labeled as the hub orientation, in its result and its rendering. It is counted as content, as every result other than `search`'s is (§10.10), and it is not an offered next call.
- **Reading R-39** records the owner's reading of annex R14 item 1 and of annex test T159 for Slice 1a-core.
- **§12.4** no longer names `discover` samples, and **§25** adds a query-less sample as a reopen trigger.
- **In the evidence:** T159, X31(n) and C-10.7-3 restated, and SUPP-1 and C-12.4-1 no longer name `discover` samples.

**A wording correction.** D-196's record said Claude read the pointer as part of the answer's "structure part". That was Claude's wording, not the owner's, and §10.10 defines a structure part only for `search`. D4 0.61 says "counted as content" instead (Claude review F2). The frozen D-196 record is not edited; this record and D4 0.61 govern.

**What ratification covers.**
- **The texts as written, with their own qualifiers.**
- **The Status lines still read "PROPOSED".** This record governs instead; frozen text is not edited in place.
- **Implementation** of Slice 1a-core follows D4 0.61, and evidence for it is judged under evidence 1.63.
- **The annex reading is carried as documentary debt.** Annex 6.28's text stays as it is. Its next revision is to state the reading of R14 item 1 and T159, beside F-D122-01, F625-01, F629-01 and F-D451-01.

## 2. D-198: increment 11b accepted

**Increment 11b is accepted at commit `dce85c80ac45dc01be70f95671dcd15736091303`** (branch `upms-increment-11b`), within its stated scope, under D4 0.61 and evidence 1.63 as ratified above.

**Its scope:**
- `discover`: counts, unknown structure, pages, `plan_ref` re-issue, the filter bound, no proposals and the hub pointer;
- narrowing with unexplored parts;
- `expand` over chunks;
- the search-side items merged from 11a.

**The merge of 11a into 11b** (`5583336`, made under D-189) is part of the accepted commit's history. D-192 accepted 11a at `fdf9689` and did not accept that merge; this acceptance covers it as part of 11b at `dce85c8`.

**The owner relied on the author's runs**, which Astra checked for applicability but did not rerun:
- the whole suite at `ecbcf7d`: 1,044 tests OK, with no leaked directories (`.dev/logs/wt11b_d196_unix.log`). Only `tests/README.md` changes after it.
- `test_increment11b_db` and `test_overview` at `c6c4371`: 103 tests OK (`.dev/logs/i11b_d196_mod.log`);
- the targeted mutants of each round, all killed: 14 for round three's repairs, and 2 for D-196 (`tests/review_mutants_result_increment_11b_d196.md`);
- the 11b module at `90ad9e3`, F-I11BR4-01's repair: 56 tests OK.

**Stated limits accepted with it**, as recorded in `src/upms/README.md` (I-211) and the reviews:
- a later `discover` page can be refused by a budget-limited count that stops at another checkpoint (F-11B-R3-02);
- the summary by scope and kind can outgrow a page over many scopes (F-11B-R3-05);
- the routed recovery defects of other operations: C-10.3-22 stays `partial` (Owner Questions 19 §3).

## 3. Evidence the owner relied on

**Independent reviews.** These are by Astra (GPT-6-based Codex, OpenAI family), outside the Claude author family. Everything reviewed was written by Claude.

| File | SHA-256 | Result |
| --- | --- | --- |
| `UPMS_Slice_1a_Core_Increment_11b_Independent_Astra_Review.md` | `fe8f63ffccf4cd744f0e6c73e8b5701f174c4d417cfeae6aee3ef1794d82d15e` | NO-PASS for 11b at `a6662e7` (F-I11B-01 to -03) |
| `UPMS_Slice_1a_Core_Increment_11b_Independent_2_Astra_Review.md` | `354117da5569587e22368d4fdf0d8c91d5dd9c2c768600ddeb6c4e64818697ac` | NO-PASS for 11b at `f5386cb` |
| `UPMS_D4_0_59_Evidence_1_61_Increment_11b_Independent_3_Astra_Review.md` | `cc7ca8295dc35aee966784590f96ff44698f8cc947a1c8e7384fd70655f752e0` | NO-PASS, NO-PASS (F-I11BR3-01 to -04, repaired) |
| `UPMS_D4_0_60_Evidence_1_62_Increment_11b_Independent_4_Astra_Review.md` | `8784eeaa44a1188c40a2924cde34643428d32662065b2e6b6e2c0b8f5f76e933` | PASS for the texts (ratified as D-195); NO-PASS for 11b at `20ec19f`, pending the suite, SC-11B-01 and ratification |
| `UPMS_Review_Request_D4_0_61_Evidence_1_63_Increment_11b_Independent_5.md` | `dc19ceed9a4b6f1290ae50e5e80e921cfc833a96c562d0afcf297a0451ec8987` | Request for round five |
| `UPMS_D4_0_61_Evidence_1_63_Increment_11b_Independent_5_Astra_Review.md` | `8a31b421f62c9142776bdee4657ae586245ec3bcdf661523fe512affb593f4f7` | **(a) PASS** (D4 0.61 and evidence 1.63 fit for ratification); **(b) PASS** (11b at `dce85c8`, within its stated scope, conditional on that ratification). No new finding and no SERIOUS CHALLENGE. F-I11BR4-01 resolved; SC-11B-01 resolved in direction by D-196. |

**Same-family review, not independent.** A Claude review of the first drafts of D4 0.61 and evidence 1.63 found two Medium and three Low findings, all repaired before round five: `UPMS_D4_0_61_Evidence_1_63_Increment_11b_Claude_Review.md` (`50c81b74c1b5f8642b891ba42e0d763975d56fb4dad244d5d8c15fc12882d46e`). Earlier Claude reviews of 11b and its repairs are listed in `workplans/README.md`.

**Round five's own limits:**
- **Unexamined:** fresh database and daemon integration, a fresh whole-suite run, production performance, retrieval quality, calibration, comprehensive confidentiality and assembled gate qualification.
- **Not rerun:** the database suite and the mutation campaign. Their results are the author's.
- **No empirical scientific or retrieval-quality finding is claimed.**

## 4. What this does not decide

- **Owner Questions 19 §3 stays open:** whether Claude may repair the other operations' routed recovery defects in their own increment. C-10.3-22 stays `partial`.
- **Owner Questions 16 §8 and §11 stay open:**
  - SC-I11A-01 to 03;
  - the reading of core §7.4 for tagged records in the E2 index.
- **Not accepted:**
  - any later increment;
  - the assembled contract cases;
  - Gate 1a-core;
  - deployment.
- **No push, merge to `main` or tag** is authorized by this record.
- **Carried to the next revisions:** the documentary debts F-D122-01, F625-01, F629-01 and F-D451-01, and the annex statement of the R14 item 1 and T159 reading.
- **Unchanged:**
  - D1 1.22, D2 1.14, core 6.30 and annexes 6.28 and 6.7;
  - bench plan 1.2, profile 0.60 and the host-check files;
  - owner decisions D-1 to D-196.
