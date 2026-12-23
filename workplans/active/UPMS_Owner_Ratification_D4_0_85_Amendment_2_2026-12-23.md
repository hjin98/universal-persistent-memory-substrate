# UPMS owner ratification · Amendment 2 of D4 0.85 and evidence 1.89 (D-211)

23 December 2026 · SSDP 7.2.1 · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you ratify draft 4 of Amendment 2 to the D4 specification 0.85 and the evidence specification 1.89: yes, or not yet?" The owner answered **"Yes, ratify"** on 23 December 2026.

## 1. D-211: what is ratified

The text is ratified at exactly this hash. The file is in `workplans/active/`.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `UPMS_D4_0_85_Amendment_2_Draft_4_2026-12-23.md` | `2ab45d85ae7f554bb49e78e1e6ce75930690cef3c8b631f47a1cee99764e7c9c` | Accepted amendment. It is read together with the texts below |

It changes these texts, which stay accepted at their hashes (D-209) with Amendment 1 (D-210) and this amendment applied:

| File | SHA-256 | Changed places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §10.8 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | X21, CM-6, summary of row C-10.8-1 |

The amendment's status line still reads "PROPOSED, not ratified"; this record governs. Drafts 1 to 3 are not ratified. The next revision of either text should take both amendments in. All other accepted texts are unchanged.

## 2. What it settles

- **F-CTF-03 (SERIOUS CHALLENGE).** D4 §10.8 did not say what `get_context` does when the task's latest checkpoint alone is larger than 25% of the page's room and there are enough hits to fill the rest.
- **The rule.** The checkpoint comes first on page one and is served whole in its projected form. Search hits get the rest of that page. Other hub lines wait while a hit in the current retrieval window waits. A hit may be shortened, down to its complete `index` item.

## 3. What it does not do

- It accepts no code. The amendment intends no change of the product; the tests for it are candidates.
- It does not change core 6.34, the limits or the schema.
- It leaves F-A2-12 open (§4).
- It merges, pushes and tags nothing.

## 4. Reviews

GPT-6.2 Sol (cross-family) reviewed the four drafts. **The amendment has no PASS.** The last review, of draft 4, closed the findings on the amendment's own clauses and found no conflict brought in by them. It was a NO-PASS on F-A2-12, an inherited point of §10.10: after a restart, the pages sent again can use up a nearly spent task allowance. The author judges that this point lies outside the amendment and keeps it for the next revision of D4. **Codex has not confirmed that judgment.** The owner was told this before deciding.

| Record | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_2_Sol_Review_2026-12-23.md` | `19d3befca13e16599feb3b8e978f6e0e041f6669ab4bb930f6876f3a7da43843` |
| `UPMS_D4_0_85_Amendment_2_Sol_Review_2_2026-12-23.md` | `720d078eb75636ec5ddca87f4619e43f3d35468120fa6bb7206106e3b5791f7a` |
| `UPMS_D4_0_85_Amendment_2_Sol_Review_3_2026-12-23.md` | `c3ea8c225cf9a3c429c87dedcbbc0256c01a393b027ad82e13c1cc96529dfbfe` |
| `UPMS_D4_0_85_Amendment_2_Sol_Review_4_2026-12-23.md` | `ebd54c234ff01e61f03ae9b915b9a4f1b0d5f9f57a312806e9078b9c68a3fa70` |
| `UPMS_D4_0_85_Amendment_2_Reviews_Disposition_2026-12-23.md` | `75342397064c2f5b83e625f06c6bd25b1553af6621790226e6be54521df42cde` |

## 5. Independence

Claude wrote the amendment, with much of the wording taken from the reviewer, and this record. Sol reviewed the drafts. This record states the owner's decision and accepts nothing on Claude's own authority.
