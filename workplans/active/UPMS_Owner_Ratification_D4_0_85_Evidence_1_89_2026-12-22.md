# UPMS owner ratification · D4 0.85, evidence 1.89 and the reading of D1 F-46.3 (D-209)

22 December 2026 · SSDP 7.2.1 · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you ratify D4 0.85 with evidence 1.89, including the theory reading they rest on: 'Yes, ratify' or 'Name every piece'?" The owner answered **"Yes, ratify"** on 22 December 2026.

## 1. D-209: what is ratified

Each text is ratified at exactly this hash. Files are in `workplans/active/`.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | Accepted bounded D4 specification for Slice 1a-core, replacing D4 0.77 (`508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7`) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | Accepted executable evidence specification, replacing evidence 1.79 (`d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809`) |
| `UPMS_D1_1_22_Reading_F46_3_Waiting_Spans_Proposed_r2_2026-12-22.md` | `56efa65fb2540eb7ca55ff15643b6c3660770bbcd6da80246745eccfb0a9c14b` | Accepted reading of D1 1.22 F-46 item 3, for unprocessed spans only. No word of D1 changes |

**How the names are read.** D4 0.85 names evidence 1.87 as the text it is bound with: evidence 1.89 takes that place. The D1 reading names D4 0.82: D4 0.85 takes that place. The Status lines still read "PROPOSED"; this record governs.

**Unchanged and still accepted-current:** D1 1.22, D2 1.18, core 6.34, the retrieval-and-scale annex 6.32, the retrieval bench plan 1.10, the anonymous-review annex 6.7, the pilot profile 0.60 and the host-check files.

## 2. What it settles

- **SC-16C8C-01, in the text.** A `search` answer states, per scope, the exact number of spans waiting for indexing and for embedding, or that the number is unknown, and the age of the oldest. It names at most 10 of each kind, newest first, and says of how many. This carries out the direction "Short list plus totals" (`UPMS_Owner_Direction_SC_16C8C_01_Waiting_Spans_2026-12-22.md`).
- **The reading of F-46.3.** Exact numbers per scope and kind meet "listed" for unprocessed spans. The next revision of D1 should state it in the clause.
- **Release of `search` answers.** Every `search` answer that rests on the eligible population commits a release record and is checked against every effective scope until it is sent.
- **Owner questions 29** (`UPMS_Owner_Questions_29_2026-12-04.md`, `3652fc698f04d436b484194059a3b2bd3a733c6f932febffaa143a7418a28f8a`). D4 0.85 and evidence 1.89 contain what D4 0.79 and evidence 1.81 changed: how text is cut for similarity search, the retry of an interrupted correction or redaction whose text is lost, and the study's safeguard with its shares of questions that have no answer. The owner was told that this ratification includes them.

## 3. What it does not do

- It accepts no implementation. The code still names every waiting span. Its test stays an expected failure until the code follows this text and has been reviewed and accepted.
- It does not raise the structure limit of the orientation class. In one small fixture a one-item page needed 2,560 to 2,694 structure tokens against a limit of 2,500. Changing the limit is a separate D3 question.
- It changes no margin and no study size, and merges, pushes and tags nothing.

## 4. Reviews

GPT-6.2 Sol (cross-family) passed the D1 reading r2 in its third review, D4 0.85 in its sixth and seventh, and evidence 1.88 with one repair in its seventh. Evidence 1.89 makes that repair, one row of Appendix B. **No reviewer has seen 1.89 itself.** Astra passed D4 0.79 and evidence 1.81.

| Review | SHA-256 |
| --- | --- |
| `UPMS_D4_0_79_Evidence_1_81_Reference_Chunker_Independent_2_Astra_Review.md` | `6b07db9938249c6edb3a232896d5dc71bf62061ce8843c0224f4ad92903fef04` |
| `UPMS_D4_0_82_Evidence_1_84_Independent_3_Sol_Review.md` | `d77e32ec67f2b210b5913a6f58b3ae46828369b121c768a1cd8cb76a04e77023` |
| `UPMS_D4_0_85_Evidence_1_87_Independent_6_Sol_Review.md` | `a19308292ffe6560fc6d10306e4b6da10d1ab99df10c2428a0b6aa4928b85c7e` |
| `UPMS_D4_0_85_Evidence_1_88_Independent_7_Sol_Review.md` | `31bbef0c68e1d655549bbd3345521953192fad4b5e0b1cf9d75555e33fcf22d3` |

F-085-05 (the audit of an answer that was partly sent and whose record holds no span) is left to the implementation of the evidence cases and its review.

## 5. Change maps

| Change map | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_78_Change_History.md` | `86bfe5089e81a2d33788c2cc6b2626b832e614e237ab1a1e011a5d5408f773aa` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_79_Change_History.md` | `1d63f87fcd08a118f9f378da971424c567d54884497373569be94021d7023789` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_80_Change_History.md` | `7bd4fe3f4dbfb91be395fa8cc43e5915425dce394fd9cce10bcdf98c7574406b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_81_Change_History.md` | `ae1d8bdc1e6aeb0d47aa804379745ad4701680996a7f033a911be5431d4d3d04` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_82_Change_History.md` | `c56977e97e65118f8511efc338a2fa34213410367969aa66050c8a5155628ffa` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_83_Change_History.md` | `d235a10e73b034eb5b5a815ffcfcf90e3efdad0587bb0ca4d4f88935ad76ffca` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_84_Change_History.md` | `c051011aff6a12feac3d4807f1778ed71ed09913779ae1fffa5111844c17bbba` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85_Change_History.md` | `ce33660ccbabffcb9613a29b66837048f323da45c886d17e07c0727d0bc23742` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_80_Change_History.md` | `8302b18725195b698c5981132d0bdb59c6b857c0a55ce230f058a885d1f27c5b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_81_Change_History.md` | `1fdd7ecaadd56445733d06f7f0c038f713498326d3d9a4b27efa1c59cb98e8ac` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_82_Change_History.md` | `57d05ecfb019534ce29dd837307705db05587a1cb1c5c0d9082ec64f48908771` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_83_Change_History.md` | `7e778675b52e25386e36d685baecf3cc5f48c977fdf68d103b2f6415c16301bf` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_84_Change_History.md` | `5a187c121b4a16c0cb9aa1fde122fc98c882cc799f3122ff143741faf355a462` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_85_Change_History.md` | `b4ab212bfccd926bc6c1f716b4b82297848949831b325bf17c28c71e275bd201` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_86_Change_History.md` | `8eb494e5cf69636adfd0b982774c57f9463fd1778dfafa5838e12d766148ba8f` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_87_Change_History.md` | `dbea70af37c59a79fc23c23ed81c56bcda69be7963520b4688c70573abad07b1` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_88_Change_History.md` | `f318ecf61d651bf9df68b67ed9f7aa89247a39eb696778c6462407b31ecf4d69` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89_Change_History.md` | `2ac653c19ee0fa9b267562f3715a11efc718cc1d8ef9b4438341f46717a0c6e8` |

## 6. Independence

Claude wrote the texts and this record. Sol and Astra reviewed the texts. This record states the owner's decision and accepts nothing on Claude's own authority.
