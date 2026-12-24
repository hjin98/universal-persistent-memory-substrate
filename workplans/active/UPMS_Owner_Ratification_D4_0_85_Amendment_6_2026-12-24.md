# UPMS owner ratification · Amendment 6 of D4 0.85 and evidence 1.89 (D-216)

24 December 2026 · SSDP 7.2.1 · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you ratify draft 2 of Amendment 6 to the D4 and evidence specifications: yes, or not yet?" The owner answered **"Yes, ratify"** on 24 December 2026.

The same message asked a second question, whether two approved fingerprints of the C library for Gate B may be replaced. The answer does not name it, so it is **not** taken as answered. The fingerprints are unchanged.

## 1. D-216: what is ratified

The text is ratified at exactly this hash. The file is in `workplans/active/`.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` | Accepted amendment. It is read together with the texts below |

It changes these texts, which stay accepted at their hashes (D-209) with Amendments 1 (D-210), 2 (D-211), 3 (D-212), 4 (D-214) and 5 (D-215) and this amendment applied:

| File | SHA-256 | Changed places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.1, 5.2, 10.8, 10.10, 11.1 and 13.2 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T55, BK-2, W-23, V-3, V-60, CM-1, CM-6, Q4-1 and Q4-5, with the rows of Appendix B that name them (C-13.2-11 among them) |

The amendment's status line still reads "PROPOSED, not ratified"; this record governs. Draft 1 is not ratified. The next revision of the two texts should take the six amendments in. All other accepted texts are unchanged by it.

## 2. What it settles

- The largest answer that D4 §13.2 allows for a search now includes the structure part that §10.10 already allows. This settles a contradiction inside D4 and raises the limit of §13.2.
- `expand`, `get_evidence`, `get_history` and `deletion_status` count as recall for the content limit.
- An answer that is the envelope alone states no layer.
- An unknown event time stays null. An event is recent if it was committed within the last 168 hours.
- W-23 follows the rule that all words of a text occur in one span. BK-2 runs for ten real minutes, with each capture acknowledged within 2 s. Q4-1 and Q4-5 have trajectories that can be produced. T55 fails if its named pair is missed.
- For T36, T46, W-18, T143, CAP-1, F1-man and T04 it states what the existing text asks.

## 3. What it does not do

- It accepts no code and no test. The cases it changes or extends do not count as passed until their tests are changed, run and checked.
- It does not show that the 1 s write limit and the 2 s of the barrier hold with the larger answers. Nobody has measured this.
- It merges, pushes and tags nothing.

## 4. What the owner was told before deciding

- The limit on a search answer rises; in the reviewer's example from 257 to 757 tokens, and further for larger searches. The timing with larger answers is unmeasured.
- The 2 s of BK-2 are a new number, proposed by Claude.
- A note that reads exactly "部署 deployment" is no exact match for that same query. The retrieval bench should measure the cost.
- Much of the wording comes from the reviewer's first review, so its second check is less independent than usual.
- About a dozen cases need changed tests and new runs. The stricter tests could uncover a fault in the product.

## 5. Reviews

GPT-6.2 Sol (cross-family) reviewed both drafts: draft 1 NO-PASS (F-A6-01 to -06), draft 2 PASS on every point, with no new finding.

| Record | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_6_Sol_Review_2026-12-24.md` | `f90900113625c03485830e38796dca2c76dff79e509f720e864e1660d52f4c84` |
| `UPMS_D4_0_85_Amendment_6_Sol_Review_2_2026-12-24.md` | `88aaba3f25aae0fe89100b0cdb8f84e903ab780a8ba5697ca321acada62345f8` |

## 6. Independence

Claude wrote the amendment, with much of the wording taken from the reviewer, and this record. This record states the owner's decision and accepts nothing on Claude's own authority.
