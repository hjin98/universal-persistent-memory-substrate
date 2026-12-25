# UPMS owner ratification · Amendment 7 of evidence 1.89 (D-222)

25 December 2026 · SSDP 7.2.1 · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you want to ratify Amendment 7 (draft 6), the text for the large search test: yes, or not yet?" The owner answered **"Yes, ratify"** on 25 December 2026.

## 1. D-222: what is ratified

The text is ratified at exactly this hash. The file is in `workplans/active/`.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `UPMS_D4_0_85_Amendment_7_Draft_6_2026-12-25.md` | `db5830d0c79c4c853756b2244c6e94853a9af94edb41273a42f0aa4de2eefecc` | Accepted amendment: its new row T145 and its note T145. It is read together with the text below |

It changes this text, which stays accepted at its hash (D-209) with Amendments 1 (D-210), 2 (D-211), 3 (D-212), 4 (D-214), 5 (D-215), 6 (D-216), 8 (D-219), 9 (D-220) and 10 (D-221) and this amendment applied:

| File | SHA-256 | Changed places |
| --- | --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | the row T145 of §4.3 and the note T145 below that table |

The amendment's status line still reads "PROPOSED, not ratified"; this record governs. Drafts 1 to 5 are not ratified. The name of the file says D4 0.85; the change is to the evidence only, and D4 0.85 is unchanged by it. The next revision of the text should take all amendments in.

## 2. What it settles

T145 runs in three parts: (a) 1,152 records of mixed sizes with 1,000 plans, and (c) 88 records with the product's own language tags with 400 plans, both closing at increment 16; (b) all 100,000 records with 1,000 plans that each match at most 100 records, closing at increment 20. This follows the owner's decision D-217. The note also asks for direct checks of prunes, reads and publications, and an incomplete exact comparison fails.

## 3. What it does not do

- It accepts no code, no test and no trial, and closes no part of T145. The test for the ratified text is still to be written and run.
- It gives no result for very broad searches or for the product's own language tags at full size, and none for the ranking.
- It merges, pushes and tags nothing.

## 4. What the owner was told before deciding

- The rule in force would take about a year of computing done the old way. Claude recommended the ratification.
- Nothing is proven yet. In the trials (a) failed once and later passed, and (c) passed, with an earlier and weaker test. Part (b) failed at a tenth of its size: two of 2,000 answers were incomplete, none was wrong.
- Part (b) has never run at full size. The estimate is 26 to 40 hours, and the checks added since make it longer.
- Very broad searches and texts in other languages than English stay untested at full size; the ranking is not part of the test.

The text itself also says that the numbers were tuned on the same seeded corpus and that nothing was held out.

## 5. Reviews

GPT-6.2 Sol (cross-family) reviewed drafts 3 to 6: NO-PASS three times (F-A7-01 to -20), then **PASS for owner ratification** of draft 6. Much of the note is in the reviewer's own wording, which limits its independence there, as it says itself.

| Record | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_7_Sol_Review_2026-12-25.md` | `aba503f174c4ecbd4ff96c92adc0f361f907d4a2a4eeae09d417fc1142317fee` |
| `UPMS_D4_0_85_Amendment_7_Sol_Review_2_2026-12-25.md` | `24228f8fc792c51b6e1652aaf9c5d3a6eb553502fbc3d3de1091d9d4be6388a8` |
| `UPMS_D4_0_85_Amendment_7_Sol_Review_3_2026-12-25.md` | `4db3b7a83b2f2916ea92be7a2121e05010babb708bfb1f7411ef199fa102e164` |
| `UPMS_D4_0_85_Amendment_7_Sol_Review_4_2026-12-25.md` | `0cbb8f4a9f88810a048b4aa2933ec0296eac8371e70b8675f8644f2a5edaedd3` |

## 6. Independence

Claude wrote the amendment, partly in the reviewer's wording, and this record. This record states the owner's decision and accepts nothing on Claude's own authority.
