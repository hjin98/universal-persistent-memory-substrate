# UPMS owner ratification · Amendment 12 of D4 0.85 and evidence 1.89, with one line of the core (D-224)

25 December 2026 · SSDP 7.2.1 · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Two texts are waiting for you: the five architecture changes (core 6.34, draft 6) and the ten points (Amendment 12, draft 8). Do you want to ratify both as recommended, only one of them, or only some points (which ones)?" The owner answered **"Ratify as recommended by the way."** on 25 December 2026. Claude reads this as yes to both texts, with every recommended choice. The first text has its own record (`UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md`, D-223).

## 1. D-224: what is ratified

The text is ratified at exactly this hash, with all ten votes as recommended: 1, 2, 3, 5, 7, 8a, 8b, 8c, 8d and 8e. The file is in `workplans/active/`.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md` | `82179327971d44b3d6b8f72eaa1f12280dbd46efaa188415380be343ca82a4e6` | Accepted amendment: its Texts 1, 2, 3, 5, 7 and 8a to 8e with their evidence rows. It is read together with the texts below |

| File | SHA-256 | Changed places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§9.1, 9.2, 10.4, 10.8, 11.1, 11.3, 12.2, 14.6 and R-24 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | new rows of §4.10: W-56, W-57, W-59 and W-62 to W-65 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | its TE-02 |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` | its §9.1, default g, §11.1 and W-47 |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | one line of §10.5.1, by vote 8d |

These texts stay accepted at their hashes with their earlier amendments. The amendment's status line still reads "PROPOSED: not ratified"; this record governs. Drafts 1 to 7 are not ratified. There is no ratified Amendment 11: it is parked.

## 2. What it settles

| Vote | Rule |
| --- | --- |
| 1 | A part of a Chinese word that the index cannot match is reported as "not evaluated", with the reason and a better way to ask |
| 2 | A search tries the English, the Chinese and the general rule |
| 3 | The extraction carries the number 2 |
| 5 | The shortest view of a checkpoint names its author |
| 7 | Captures, checkpoints, obligations and decisions are saves that give way to removals |
| 8a | The overview of one area starts at the reader's last checkpoint there |
| 8b | How a task page begins if no task is named |
| 8c | The warning of unreadable checkpoints stands once on each agent overview or task page with content |
| 8d | A current page carries its read time; a stale or cut page carries none. Core §10.5.1 says so too |
| 8e | A task page names its starting checkpoint in its content |

Vote 8c holds until core question 5 (D-223) takes effect with its texts; then that longer notice replaces it.

## 3. What it does not do

- It accepts no code and no test, also where the text says "built", and closes no evidence row. New code is needed for 1 and 5 and for parts of 8b, 8c and 8d.
- Votes 4, 6, 9 A and 9 B are not part of it; they belong to Amendment 13, which is not ratified. SC-P36R-01 and F-B29-01 stay open.
- It merges, pushes and tags nothing.

## 4. What the owner was told before deciding

The two pages "For you" with the price of each vote. Among them: a search in Chinese sometimes gives no clear no, and how often is not measured; the word and extraction indexes of an older store are built anew once, and a real upgrade was not tested; a save can wait without end while removals keep coming; the warning takes about 23 tokens on a page. Claude recommended all ten and said that a yes accepts the text, not the code. The measurements come from one report on small, partly artificial data.

## 5. Reviews

GPT-6.2 Sol (cross-family) made six reviews. The rules and evidence rows of the ten votes **passed in review 5** (draft 6). Review 6 found them unchanged in draft 7 and gave NO-PASS to the owner's pages, with corrections to four rows (F-A12F-01 to -06). Draft 8 takes these in word for word; the reviewer has not seen draft 8 itself. The owner had draft 8, whose status line says this.

| Record | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_1_2026-12-25.md` | `92469895af78b1673d380d919fe3378ea40496dc27cb0b413a3d58da633f1785` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_2_2026-12-25.md` | `253a74d397b982a382b337fe19c47ea19e3b003777aed45dded04e0b8e47cbf8` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_3_2026-12-25.md` | `4bf14f6fd21f1f4496d716ddf9ccd9c22e17183f7b037a916591d71c061ac135` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_4_2026-12-25.md` | `3156bce9e48325c1172633dbc9af0a7d69d0c10fd6e6ca2986c57bfa7ed38431` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_5_2026-12-25.md` | `e8d2b33bbaeabfb7d76b84a69534abd3256c53910343331a85e3be663a1fab66` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_6_2026-12-25.md` | `6fb433d0f37435d35e0f719b8a0a51db53464e0092a9141cb736518639d2404f` |

## 6. Independence

Claude wrote the amendment, mostly in the reviewer's words, and this record. This record states the owner's decision and accepts nothing on Claude's own authority.
