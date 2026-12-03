# UPMS Owner Ratification of D4 0.69 and Evidence 1.71, and Acceptance of Increment 11d (D-203, D-204), 3 December 2026

3 December 2026 · ratified and accepted by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification and decision record

**This is the product owner's ratification and acceptance.** The author put two questions in Owner Questions 24 (`UPMS_Owner_Questions_24_2026-12-03.md`, `a1645a6ab6e28beda2a797ffa9c911eff9c7765651c3cb54f6c73c37760eddae`):
- §1: ratify D4 0.69 and evidence 1.71;
- §2: accept increment 11d at `6a333a8`, under those texts as ratified in §1.

Claude asked in the Code tab: "How do you rule on Owner Questions 24?" The owner answered **"Ratify and accept"** (3 December 2026). That answers §1 and §2. Set 24 §3 lists the questions still open from earlier sets. It was not asked and is not decided.

## 1. D-203: the ratified texts

Each text is ratified at exactly this hash. Any other revision needs its own review and ratification.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_69.md` | `0b4aa1f07119425b1ea6e6722d93df41a084844bdae70f9252a164ac4b1e06c5` | Accepted bounded D4 specification for Slice 1a-core, replacing D4 0.68 (`e448aef878211790cf590b697f4cba8e8cb12f48c44fe4c6de64dcfd5eb186b1`) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_71.md` | `b18c1cdfc581bcf6e0239c93c3f32930c9df25fbccc9ac3297da0795b31c8f77` | Accepted executable evidence specification, replacing evidence 1.70 (`8dbfe48077d907d21d7cba41d22d69438e0f8501b03427e3b4857ecb40deeb90`). Its retrieval bench plan is still 1.2 (`UPMS_Retrieval_Bench_Plan_Candidate_1_2.md`, `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0`). |

Unchanged and still accepted-current under the earlier records:
- D1 1.22 and D2 1.14;
- core 6.30 with annexes 6.28 and 6.7;
- profile 0.60;
- the host-check files.

| Change map | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_69_Change_History.md` (0.68 → 0.69, 8 edits) | `f171285c9cca801779a4a42875a72f5b1d0dcb3c1c69ec39cf3fe717a01138be` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_71_Change_History.md` (1.70 → 1.71, 8 edits) | `c6eadf01a0aef8490a0d5adccb1524c0ee4aecede6dcc287df22434b2081b78e` |

**What the texts realize.** Owner decision D-202 (`UPMS_Owner_Ratification_D4_0_68_Evidence_1_70_Increment_11c_2026-11-30.md`, `1331466860d58ac3ed9ca990984574872314f467ed6c4839c0e4cb77dfb81fc7`) and nothing else. They apply to later pages of every operation except `search` and `discover` (§10.10, R-41):
- **A later row no permitted page or layer can hold within the class's limits** answers `recovery_unavailable{reason: page_over_limits}` before the task allowance is judged.
- **A later row the class can hold** is covered by the allowance judgment. The escalation estimates that row's page when the allowance cannot hold it, and the first page otherwise.
- **In the evidence:** Q3-9 (p1) to (p3), and C-10.10-21 restated.

**What ratification covers.**
- **The texts as written, with their own qualifiers.**
- **The Status lines still read "PROPOSED".** This record governs instead; frozen text is not edited in place.
- **Implementation** of Slice 1a-core follows D4 0.69, and evidence for it is judged under evidence 1.71.
- **D-202 is now realized** in accepted text and, by D-204 below, in accepted code.

## 2. D-204: increment 11d accepted

**Increment 11d is accepted at commit `6a333a81d12151cd33f3d14ee8ba44b6d416eac5`** (branch `upms-increment-11d`), within its stated scope, under D4 0.69 and evidence 1.71 as ratified above.

**Its history and authorship:** two commits on 11c at `3d58c86` (D-201), `b75ce99` and `6a333a8`, written and committed by Claude.

**Its scope:**
- `NothingFits.recovery` answers in D4 0.69's order;
- event and checkpoint expansion pass their later page to that recovery (F-11D-01);
- tests and mutants for Q3-9 (p1) to (p3), direct index history included (F-11D-02);
- F-11C-R4-02's mutant, owed since D-201;
- the test-only release of the e5 model (Owner Questions 23 §4).

**The owner relied on these runs**, all by Claude on source digest `f7b3e4d353562d69909463f1a9905a3c9b4880d12fe507eb4e7c651aede1a938`:

| Run | Result | Log |
| --- | --- | --- |
| All `c11c_` and `c11d_` mutants | 79 of 79 killed by their intended tests | `.dev/logs/wt11d_r2_mutants.md`, `28a73950430d7218bd058731aca336a98cb3629c62a3e33bbc89923c9e11742f` |
| The whole suite, before the last test repair | 1,089 tests, **one failure:** the new F-11D-01 test | `.dev/logs/wt11d_r2_split.log`, `f12bc2e14a0cb7184fb3e7868b7e935ff29bac4a88676df82b0bf9c4f9a66446` |
| The 11c module three times, after that repair | 40 tests OK each time | `.dev/logs/wt11d_r3_11c_1.log`, `82185497ac3da9e95f48d290673aced93fcd4c22d1e09359fdc8345d8154ea55`; `_2.log`, `d438e4dc6d058306ca8b23aab96fe414dfceb41830cbc236bb0d5162041cae20`; `_3.log`, `ffc32cf2d435db37d68c74e2d4358bca30cc1dceee574159e7dffa6045f79a7a` |
| The F-11D-01 mutant, after that repair | killed | `.dev/logs/wt11d_r3_mutant.md`, `9532cdf96643f153e647fe5db910088398b6a9b8d56bd2a5765960cebf6469c1` |

The failure was a fixture defect, and only the test changed. The whole suite was not rerun after the repair, so no all-green run of the whole suite exists at `6a333a8`.

**Stated limits accepted with it:**
- **The F-11D-01 test** uses a test-only weighted sizer and serves the continuation at the measured size plus a 40-token margin, not at the exact boundary.
- **The runs are the author's.** Astra accepted them as bounded evidence and did not rerun the database suite.
- **Those accepted with 11c (D-201) are unchanged:**
  - F-11C-R3-03's bounded restart;
  - owner escalation entries as notices (I-212);
  - the other I-214 Open items.

## 3. Evidence the owner relied on

**Independent reviews.** These are by Astra (GPT-6-based Codex, OpenAI family), outside the Claude author family. Claude wrote the texts and the code.

| File | SHA-256 | Result |
| --- | --- | --- |
| `UPMS_D4_0_69_Evidence_1_71_Increment_11d_Independent_Astra_Review.md` | `037c40ecc2f33e2308e61faa5753589cc0d6cc3382aa8a6b70271156d330e5be` | **PASS** for D4 0.69 and evidence 1.71; NO-PASS for 11d at `b75ce99` (F-11D-01, F-11D-02) |
| `UPMS_Increment_11d_Independent_2_Astra_Review.md` | `79827515956c1477a533f75d4aa9d4f5db0458f62af2bf371ccf03df9d9247ba` | **PASS** for 11d at `6a333a8`, conditional on D-203; both findings closed, no new finding, no SERIOUS CHALLENGE |

**The round-two review's own limits.** It did not cover:
- database and daemon reruns, and production token-boundary trials;
- comprehensive security and concurrency tests;
- retrieval quality and performance;
- the assembled gate.

## 4. What this does not decide

- **Owner Questions 16 §8 and §11 stay open:**
  - SC-I11A-01 to -03;
  - the reading of core §7.4 for tagged records in the E2 index.
- **Not accepted:**
  - any later increment;
  - the assembled contract cases;
  - Gate 1a-core;
  - deployment.
- **No push, merge to `main` or tag** is authorized by this record.
- **Carried forward:**
  - the documentary debts F-D122-01, F625-01, F629-01 and F-D451-01;
  - the annex statement of the R14 item 1 and T159 reading.
- **Unchanged:** owner decisions D-1 to D-202.
