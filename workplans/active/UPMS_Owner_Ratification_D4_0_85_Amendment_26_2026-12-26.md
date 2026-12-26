# UPMS owner ratification · Amendment 26 of D4 0.85 and evidence 1.89 (D-237)

26 December 2026 · SSDP 7.2.1 · D3, D4 and evidence · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Ratify Amendment 26, draft 6, as recommended (A to D, and choice 2 in E)?" The owner answered **"Yes, ratify all"** on 26 December 2026.

## 1. What is ratified

All five parts of this text, at exactly this hash. The file is in `workplans/active/`.

| Decision | File | SHA-256 |
| --- | --- | --- |
| D-237 | `UPMS_D4_0_85_Amendment_26_Draft_6_2026-12-26.md` | `c980bdf23a1077a27dfc90231ce047e908e38892a79dad858e3db3d1b7287311` |

The parts are in force as text. They change places in these accepted files, which are not edited and stay accepted at their hashes:

| File | SHA-256 | Places |
| --- | --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §12.7 as Amendment 23 leaves it; T178 and T180 |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §14.5 as Amendment 23 leaves it |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | §4.5 T180 (new part U11), BK-6, X17, RETRY-1(e), C-14.4-16, C-14.5-17; new row C-18-37 |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` (D-225) | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` | its text of D4 §6.2 |
| `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` (D-226) | `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410` | its text of D4 §14.2; W-66 |
| `UPMS_D4_0_85_Amendment_15_Draft_11_2026-12-25.md` (D-227) | `044e9d82ac010bfc9e6be0b7f01a0d2bdba1950b1d45ff81d7dfc229121dc382` | its texts of core §14.2 and D4 §§15 and 18 |
| `UPMS_D4_0_85_Amendment_17_Draft_9_2026-12-26.md` (D-229) | `17f8472a305f338c87581ad11d854a18ad0697aaaeb3d949309a5e06495d6d71` | its text of D4 §14.4 step 3; C-14.4-14 |
| `UPMS_D4_0_85_Amendment_23_Draft_13_2026-12-26.md` (D-234) | `bb83a73d7756469e95fc93143a33586b63cf51f052798f596920acad67b5b763` | its texts of core §12.7 and D4 §14.5; BK-6 |

Drafts 1 to 5 are not ratified. In part E, choices 1, 3 and 4 are not chosen. The "Exits today" and "Code" lines and the sentences to the owner describe the program of that day and bind nothing.

## 2. What it settles

- **A.** An archive, restore or upgrade check may keep past the deadline whether an item opened or was equal, bound to its sealed bytes. It keeps no text and no key. This answers SC-P55-01.
- **B.** A log entry that is proved unable to be applied keeps the whole restore closed, not only its scope. This answers F-B61-09.
- **C.** An outage of the primary database has a reason of its own: `payload_unavailable{reason: database}`. The answers of §5.4, M5 and `restore_incomplete` stay. This answers F-B59-08.
- **D.** An enabled replica that does not count no longer silences the warning on a missing archive. Status warns at once, the first page after five minutes, or at once if the replica never counted in this run. This answers F-A23-20.
- **E.** An owner whose own request took away their right to manage permissions is told "committed", also on an identical retry while that change is current. Nobody else learns anything, and a separate withdrawal still discloses nothing. This answers F-B61-11.

## 3. How it reads with the other amendments

Claude compared every sentence that the text replaces with the texts in force after D-236: each stands once at the place named. In D4 §14.5 the last sentence of Amendment 23, on the time of a look, stays behind the new sentence. In C-14.4-14 its pointer to C-18-27a stays.

## 4. What it does not do

- It accepts no code and no test, and closes no evidence row. The service may claim the rules only after its code and evidence are accepted.
- Today's program does not yet follow parts C, D and E, and does not time single items as part A allows. In part E it says more than the text permits: ownership alone still discloses `pending` after a separate withdrawal.
- It merges, pushes and tags nothing.

## 5. What the owner was told before deciding

A short form of each part with its price, the page "For the owner", and the file itself. Named prices: bare results outlast the minute (A); one failed change keeps everything closed, and setting the closed copy aside can lose recent changes and bring back deleted notes (B); the name `payload_unavailable` is not quite accurate for a database (C); a replica that fails again and again for less than five minutes shows only in the status (D); no ordinary command gives the surrendered right back, and the command does not yet show the request's ID (E). Claude recommended yes to all five, with choice 2 in E.

## 6. Reviews

Claude (cross-family to the author of drafts 2 to 6) reviewed drafts 2 to 5.

| Record | SHA-256 | Subject | Verdict |
| --- | --- | --- | --- |
| `UPMS_D4_0_85_Amendment_26_Claude_Review_2_2026-12-26.md` | `e58fb31b371313c4f4e0ce8f51241ef56746f498929ec3b47957e47b85798486` | draft 2 | A PASS; B, C, D NO-PASS |
| `UPMS_D4_0_85_Amendment_26_Claude_Review_3_2026-12-26.md` | `f07803e8b4d602a51a3a5d178ad592e445f8a69da5d238901184f9e9e08e3508` | draft 3 | A PASS; B, C, D NO-PASS |
| `UPMS_D4_0_85_Amendment_26_Claude_Review_4_2026-12-26.md` | `3216159c1cf1da0bdc4767a4f5b0231ecd9572e49aefd9e7bae1918449503850` | draft 4 | A, B, C, D PASS; E NO-PASS |
| `UPMS_D4_0_85_Amendment_26_Claude_Review_5_2026-12-26.md` | `6ededa50e38b996df7233d52f2b13713a152c2a0e07aea055a0ac1b6e4b09fc9` | draft 5 | all five parts PASS |

Draft 6 changes three wordings of part E that review 5 asked for as limits (F-A26-23 to -25), the table of findings and the title. No reviewer read draft 6 again; Claude compared it with draft 5 line by line and told the owner so.

## 7. Independence

Codex (GPT-6.2 Sol) wrote drafts 2 to 6. Claude wrote draft 1 of part A, and another Claude agent proposed the first sentence of part E, so Claude's PASS on A and E is weaker evidence. Much of the final wording comes from the reviews. This record states the owner's decision and accepts nothing on Claude's own authority.
