# UPMS owner ratification · Amendment 9 of D4 0.85 and evidence 1.89 (D-220)

25 December 2026 · SSDP 7.2.1 · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you want to ratify Amendment 9 and accept all the recommendations in Amendment 10, or ratify only Amendment 9 for now?", with the answers "Yes, all as recommended" and "Only Amendment 9". The owner answered **"Yes, all as recommended"** on 25 December 2026. This record covers Amendment 9; D-221 covers Amendment 10 (`UPMS_Owner_Ratification_D4_0_85_Amendment_10_2026-12-25.md`).

## 1. D-220: what is ratified

The text is ratified at exactly this hash. The file is in `workplans/active/`.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | Accepted amendment. It is read together with the texts below |

It changes these texts, which stay accepted at their hashes with the amendments in force:

| File | SHA-256 | Changed places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§3.1, 9.6, 10.3, 10.5, 10.7, 11.1, 14.6, 18 and 24 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T60, T155, T159, T168, BK-11, ENC-1, S-8, C-9.6-9, §§8 and 8.1; new rows W-37, W-38, W-39, W-41, W-43 and W-44 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` (D-214) | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | Its text of T97 |
| `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` (D-216) | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` | Its text of §10.8 and of CM-6 |

The amendment's status line still reads "PROPOSED, not ratified"; this record governs. Drafts 1 to 4 are not ratified. Amendment 7 and the working notes for an Amendment 11 bind nothing. All other accepted texts are unchanged.

## 2. What it settles

Sixteen corrections. The main ones:

- Every child process that gets a key or readable content is protected against memory dumps, not only the four main ones.
- A save that the language identifier could not serve is refused with a reason and may be sent again.
- A count that was stopped gives exact sizes where it finished, a lower bound where it stopped, and "unknown" where it never came.
- After a restore, an area with an undecided operation is closed to everybody, the owner included, until every such operation is settled.
- After a restore with the online replica on, nothing is read or saved until the new secondary is ready. The reason is named and nothing is left pending.
- A worker process that ends itself over a key is replaced, with growing pauses, and the work goes on.

## 3. What it does not do

- It accepts no code and no test. A17, the sizes of finished scopes (A4), the status beside the numbers (A5) and the reason `log_copy_unavailable` (A9) are not built.
- U4 of Amendment 8 stays unmet: a cleaned text that only a later backup holds is not recovered yet.
- It sends the reading F-W26-01 (is the status `deleted` a deletion marker?) to the owner of D1's text and does not answer it.
- It merges, pushes and tags nothing.

## 4. What the owner was told before deciding

That the amendment has only corrections and takes nothing away; that part of the code for both amendments still has to be written and reviewed. The owner received the full text. Claude recommended the ratification.

## 5. Reviews

GPT-6.2 Sol (cross-family) reviewed drafts 2 to 5. Drafts 2 and 3 were NO-PASS; draft 4 passed with limits; draft 5, which changed only the row W-39, passed. Several rows are in the reviewer's own wording, so its last checks are less independent than usual. Its limits on the building and use of the new tests carry forward. Not checked: whether a `--reissue` passes in an area that has another open entry (A8).

| Record | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_9_Sol_Review_2026-12-25.md` | `0ab2f5c7293f08aa63cdeee87d6d8607b6400e746c0e47c692988ea0ef3387e9` |
| `UPMS_D4_0_85_Amendment_9_10_Sol_Review_2_2026-12-25.md` | `aeaf28629dfdaada98fcffbe95bfac309a9a2cd8cfb78b898f6a3e96222a3946` |
| `UPMS_D4_0_85_Amendment_9_10_Sol_Review_3_2026-12-25.md` | `e584bbd784e81cab265ad90a3ebcd0495a2a8c6980bf48d7d50d44649d9a76c7` |
| `UPMS_D4_0_85_Amendment_9_10_Sol_Review_4_2026-12-25.md` | `ba1f0488ab9117994dba6e24aad384d46075b78ff79161fb4a9a53ec75fa0790` |

## 6. Independence

Claude wrote the amendment, partly in the reviewer's wording, and this record. This record states the owner's decision and accepts nothing on Claude's own authority.
