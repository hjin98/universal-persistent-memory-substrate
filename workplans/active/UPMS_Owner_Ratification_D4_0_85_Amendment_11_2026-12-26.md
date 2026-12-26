# UPMS owner ratification · Amendment 11 of D4 0.85 and evidence 1.89, choice 1 (D-236)

26 December 2026 · SSDP 7.2.1 · D3, D4 and evidence · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Which do you choose for Amendment 11: 1, 2 or 3?" The owner answered **"1: only warn me"** on 26 December 2026.

## 1. What is ratified

Choice 1 of this text, at exactly this hash. The file is in `workplans/active/`.

| Decision | File | SHA-256 |
| --- | --- | --- |
| D-236 | `UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md` | `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5` |

Its Texts 1 to 3 are in force as text. They change places in five accepted files, which are not edited and stay accepted at their hashes:

| File | SHA-256 | Places |
| --- | --- | --- |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` (D-223) | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` | questions 1 to 3 and its lists and limits |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.2, 14.1 and 14.4 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T04, X12, BK-1 and C-14.4-13; new rows C-14.4-35 and W-42 |
| `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` (D-216) | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` | its row T04 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` (D-219) | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its case U4 |

Choices 2 and 3 and drafts 1 to 7 are not ratified. The text's lines on what is "not ratified" are governed by this record and by D-226 to D-235.

## 2. What it settles

- Before a selected backup file is restored into service, the owner sees its verified identity, cut and creation time with one fixed warning: the backup may leave out cleaned notes, and no other backup was checked. The owner can stop there.
- A restore does not fetch a missing cleaned note from another backup and does not rebuild it from the old one. The old words stay blocked and are purged before service, if the applied log proves the removal.
- A cleaned note that is still needed and absent afterwards is recorded as not recovered, or as missing if its loss is proved. Only a reader who may know of it is told.

## 3. What it withdraws from D-223

In the words of the text: "Choice 1 supersedes D-223 Q2's cross-copy search, donor outcomes and donor cases, including the recommended choice's description, and updates its activation list as stated in Text 1. D-220's U4 finding records the former test. D-223 questions 1, 3, 4 and 5 keep their separate gates."

Question 2 of D-223, as changed here, now has the D4 and evidence texts that it waited for, and is in force with them. Questions 1, 3 and 4 still wait for their own texts. Question 5 has Amendment 16 (D-228).

## 4. How it reads with the later amendments

- **17 (D-229).** Amendment 17 asks this record to adopt the paragraph on the gate of U4 with its replacement already applied. It is adopted so. In place of the paragraph in Amendment 11 stands:

  > **The gate of U4.** With Amendment 11 choice 1 adopted, donor recovery ceases to be a condition of T04, X12 and U4. While Amendment 17 is unratified, SC-P36R-01 stays open and U4 cannot count as witnessed at the command. Once both are ratified, use Amendment 17’s stopped-instance start and separate store-loss control. The safety start decides the ordinary pending operation once and its safety archive contains the decision. The loss control publishes no safety archive. The two safety-copy branches retain Amendment 11’s exact protected replacement-gap and purge checks. The separate unknown-witness branch retains its acknowledgment check. Neither a serving-instance warning run nor the loss control substitutes for the stopped-instance witness.

- **14 (D-226) and 17.** Their notes on a cleaned note that survives only in another copy are replaced, as the Limits of Amendment 11 say, by: "Under ratified Amendment 11 choice 1, T04, X12 and U4 use the selected recovery state and applied log. U4 still requires the stopped-instance safety-start witness. The first archive confirmation comes before any later proof or replacement confirmation."
- **The others.** Amendment 11 was reviewed before Amendments 14 to 25 were ratified. For this record Claude compared each sentence that it replaces with those texts: each stands exactly once in its file, and none of the later texts changes it.

## 5. What it does not do

- It accepts no code and no test, and closes no evidence row. The rules bind now as text; the service may claim them only after its code and evidence are accepted.
- F-B11-05, SC-P36R-01 and the evidence for U4 stay open until the command itself is witnessed.
- It merges, pushes and tags nothing.

## 6. What the owner was told before deciding

The page "For you" of the text, and a short form of the three choices with the question. Named costs of choice 1: after going on, a cleaned note can stay out although another backup holds it; it withdraws part of the decision of 25 December; the warning cannot tell which notes are missing. Named for the others: choice 2 needs more design and testing; choice 3 gives no warning beforehand and leaves an accepted test unmet. Claude recommended choice 1.

## 7. Reviews

GPT-6.2 Sol (cross-family) reviewed all eight drafts. Review 8 is **PASS for owner ratification** of the ratified draft.

| Record | SHA-256 | Subject | Verdict |
| --- | --- | --- | --- |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_2026-12-25.md` | `e57b4f37182dbfe040189de3965318920ff8f4b89b34c914fcd06a2f9ec00c49` | draft 1 | NO-PASS |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_2_2026-12-25.md` | `96953b57be34c44297f39347782e48711f1dfa4d8570958ad9a6bef0c46d8c12` | draft 2 | NO-PASS |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_3_2026-12-25.md` | `89002f9f531db1bdf5e8b047fe6daf647caeab0038c39422b3296e7fc05025d0` | draft 3 | NO-PASS |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_4_2026-12-25.md` | `fd7cd5e67f20ee78b56bf7aa4774e9ac75ca5153a8e53bd2958568178a8149fb` | draft 4 | NO-PASS |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_5_2026-12-25.md` | `fe7d6671676f27c0bb85f5e273a67d59bbdf0115a2d6aa0fbadc7f7f114e8d8c` | draft 5 | NO-PASS |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_6_2026-12-25.md` | `7c490ba38e3c0632c340750b31731d45edd54bcec40fe1ef8f930b4cda5c6c47` | draft 6 | NO-PASS |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_7_2026-12-25.md` | `db1e605cb223184371193c08d8974cce30c840193639e505fecd5fc66e14bcba` | draft 7 | NO-PASS |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_8_2026-12-25.md` | `67f30490cc7dfbcbf95c3d2316b201e329e8be8fe973f46a18beafcecba19baa` | draft 8 | PASS |

## 8. Independence

Claude wrote the amendment, mostly in the reviewer's words, and this record. That limits the reviewer's independence on those passages. The comparison in section 4 is Claude's own and has no outside review. This record states the owner's decision and accepts nothing on Claude's own authority.
