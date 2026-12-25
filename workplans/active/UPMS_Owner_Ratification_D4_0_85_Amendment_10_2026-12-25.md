# UPMS owner ratification · Amendment 10 of D4 0.85 and evidence 1.89 (D-221)

25 December 2026 · SSDP 7.2.1 · Decided and ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's decision.** The question was: "Do you want to ratify Amendment 9 and accept all the recommendations in Amendment 10, or ratify only Amendment 9 for now?", with the answers "Yes, all as recommended" and "Only Amendment 9". The owner answered **"Yes, all as recommended"** on 25 December 2026. This record covers Amendment 10; D-220 covers Amendment 9.

## 1. D-221: what is ratified

The text is ratified at exactly this hash, with the recommended choice in every question. The file is in `workplans/active/`.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` | Accepted amendment: its "Old"/"New" texts and new rows. The choices that were not taken bind nothing |

It changes these texts, which stay accepted at their hashes with the amendments in force:

| File | SHA-256 | Changed places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§9.1, 11.1, 12.2, 12.6, 13.2, 20 and 24 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | I-5; new rows W-40 and W-45 to W-55 |

The amendment's status line still reads as a proposal; this record governs. Drafts 1 and 2 are not ratified.

## 2. The decisions

| No. | Question | Choice 1, taken by the owner |
| --- | --- | --- |
| 1 | When does deleting a whole area wait an hour? | When it removes everything that the requester can read there |
| 2 | How long may saving a note take? | At most 2 s, up to 100,000 records, on a computer with nothing else to do |
| 3 | Shall short Chinese notes be found by an exact search? | Yes: notes in shared characters use the Chinese rules |
| 4 | What does an agent see of the last checkpoint? | The latest that it may read, always with the line that a newer hidden one may exist. Continuing a task starts from that task's latest readable checkpoint by any author; the overview starts from the reader's own latest |
| 5 | Removing words from a very long note: block the old text first? | Not decided. A draft for the core (D3) is to be written and comes to the owner; until then only the times are reported exactly |
| 6 | The package "Defaults", a to g | Yes, all seven |

By default g a removal always goes before a save; the exception after 60 s has no place in the program.

## 3. A correction to the description

The review's finding F-A9-36 (a limit) is right. In question 4 the last sentence of "Today" ("it starts from your own last one in both cases below") does not describe the program. It should read, in the reviewer's words: **"Today both views can lose your starting point when a colleague saves a newer checkpoint for the same task."** The owner was told this before deciding. The sentence describes the program only; no rule depends on it, and the bound file is not edited.

## 4. What it does not do

- It accepts no code and no test. Every question but 2 needs new code, and so does the package; parts of defaults e and f are built.
- It does not accept the new Chinese index: its size and its effect on the order of results are measured first (question 3).
- It changes no core rule. The core draft of question 5 is an order to write, not an acceptance.
- It gives no promise on saves under load or above 100,000 records (question 2), and none that a very long save ends while removals keep coming (default g).
- It merges, pushes and tags nothing.

## 5. What the owner was told before deciding

The table of section 2 with the reason for each recommendation; that the old words of a very long note can stay readable for some seconds, about 20 in the largest case measured; that a very long save has no promised end while deletions keep coming; that index size and result order for Chinese are not measured; the correction of section 3; and that part of the code still has to be written and reviewed. The owner received the full text. Claude recommended every choice taken.

Earlier the same day Claude had advised to delete a very long note and to save the cleaned text anew. That advice was unsafe and was withdrawn before this decision.

## 6. Reviews

GPT-6.2 Sol (cross-family) reviewed the questions as part of Amendment 9, draft 2, and then drafts 1 to 3 of this amendment. Draft 3 passed, with the limit of section 3. Several rows are in the reviewer's own wording, so its last checks are less independent than usual.

| Record | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_9_Sol_Review_2026-12-25.md` | `0ab2f5c7293f08aa63cdeee87d6d8607b6400e746c0e47c692988ea0ef3387e9` |
| `UPMS_D4_0_85_Amendment_9_10_Sol_Review_2_2026-12-25.md` | `aeaf28629dfdaada98fcffbe95bfac309a9a2cd8cfb78b898f6a3e96222a3946` |
| `UPMS_D4_0_85_Amendment_9_10_Sol_Review_3_2026-12-25.md` | `e584bbd784e81cab265ad90a3ebcd0495a2a8c6980bf48d7d50d44649d9a76c7` |
| `UPMS_D4_0_85_Amendment_9_10_Sol_Review_4_2026-12-25.md` | `ba1f0488ab9117994dba6e24aad384d46075b78ff79161fb4a9a53ec75fa0790` |

## 7. Independence

Claude wrote the amendment, partly in the reviewer's wording, and this record. This record states the owner's decision and accepts nothing on Claude's own authority.
