# UPMS owner ratification · Amendment 8 of D4 0.85 and evidence 1.89 (D-219)

25 December 2026 · SSDP 7.2.1 · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you ratify Amendment 8, draft 9, the upgrade text: 'Yes, ratify' or 'Not yet'?" The owner answered **"Yes, ratify"** on 25 December 2026.

## 1. D-219: what is ratified

The text is ratified at exactly this hash. The file is in `workplans/active/`.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | Accepted amendment. It is read together with the texts below |

It changes these texts. The first two stay accepted at their hashes (D-209) with Amendments 1 to 6 (D-210, D-211, D-212, D-214, D-215 and D-216) and this amendment applied:

| File | SHA-256 | Changed places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.4, 14.2, 18 and 20 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | Rows T16(a), V-54 and X10; one note on X23 |
| `UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md` | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` | Its scope only: an upgrade that this amendment admits needs no recovery image. The file is not edited and gets no new standing by this record |

The amendment's status line still reads "PROPOSED, not ratified"; this record governs. Drafts 1 to 8 are not ratified. Amendment 7 is still a proposal and binds nothing. The next revision of the two texts should take the ratified amendments in. All other accepted texts are unchanged.

## 2. What it settles

- `upms upgrade` applies all pending steps in one PostgreSQL transaction, in place and offline. Before the commit a failure or an interruption leaves the old state; after it the new one is complete.
- An admitted step changes no existing row outside `serving`. The command compares the whole store before and after, and ends the transaction on any difference.
- Before every upgrade the owner gives the recovery key. The command opens the newest verified archive with it, checks its parts and its schema, and shows its time, its cut and the number of later positions. The owner confirms.
- A mark on disk decides after an interruption which side holds. While it stands, nothing serves.
- `upmsd` and every worker check the schema registry before any work, and stop when they lose the session that guards it.
- One table says for each recorded set of steps whether a start, an upgrade or a restore is admitted. A restore makes the row changes of the steps that its archive lacks.
- A committed upgrade is never undone. Direction D-218 is hereby carried out for the text; Gate B stays paused.

## 3. What it does not do

- It accepts no code and no test. The command is not built and keeps refusing until its code is built, tested and reviewed. No case counts as passed by this record.
- It shows nothing about a full disk, a power loss, or the time and space on a large store. Nobody has measured these.
- It gives no upgrade to an instance with an online replica that is enabled or with any state of Gate B, and none for a step that changes existing rows.
- It merges, pushes and tags nothing.

## 4. What the owner was told before deciding

- What the text settles, as in section 2, and that a completed upgrade cannot be undone.
- The recovery key is needed at every upgrade, is on the machine for a moment and is not stored.
- There is no full test restore beforehand. The check shows that the archive opens and is whole, not that a restore would succeed.
- An upgrade is refused while the online replica is on, or if enrolment data of the paused Gate B exists. A future upgrade that changes existing records needs its own rules.
- Speed and disk use on a large store are not measured. Claude recommended the ratification, and advised to rehearse the first real upgrade on a restored copy.

## 5. Reviews

GPT-6.2 Sol (cross-family) reviewed drafts 2 to 9. Drafts 2 to 8 were NO-PASS, with findings F-A8-01 to F-A8-37; drafts 7 and 8 passed in their rules. Draft 9 passed in every part. Parts of the evidence rows are in the reviewer's own wording, so its last checks are less independent than usual. One suggestion is left for the tests: two archives with the same cut.

| Record | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_8_Sol_Review_2026-12-25.md` | `3c4a0e1fec614f25490fd327c48b0aeb89934c0e32ef5932183669a0a0788e57` |
| `UPMS_D4_0_85_Amendment_8_Sol_Review_2_2026-12-25.md` | `1744f2c95d0484d9f569279fb6b2f1470313fdf1df19057175bdf091793c76f5` |
| `UPMS_D4_0_85_Amendment_8_Sol_Review_3_2026-12-25.md` | `1126f01c60de358f3c609b495988d64ad8ecafc5c7cd09d9bcf440e6dc83e097` |
| `UPMS_D4_0_85_Amendment_8_Sol_Review_4_2026-12-25.md` | `a2d4c8e8c32a1855bd2dad9eecf2605f9fc87ef8c7e06f24b39af599f879a78a` |
| `UPMS_D4_0_85_Amendment_8_Sol_Review_5_2026-12-25.md` | `73024a2c73712d32731b24e3347007d244d3758f899c0ac642ae2f6a8b348324` |
| `UPMS_D4_0_85_Amendment_8_Sol_Review_6_2026-12-25.md` | `1a3fe6061f6710309800cdcc36f613fb68d7dcf0d4510fdf4642677adf5099e9` |
| `UPMS_D4_0_85_Amendment_8_Sol_Review_7_2026-12-25.md` | `1e8f2bc8503a3d80d46d192635f43e4fc1ed274eee2b81abbf7f776004b9e774` |
| `UPMS_D4_0_85_Amendment_8_Sol_Review_8_2026-12-25.md` | `0081590305f2052c170b386516cb22c0403de9a63eca8bfdced6889e1e9f9afa` |

## 6. Independence

Claude wrote the amendment, partly in the reviewer's wording, and this record. This record states the owner's decision and accepts nothing on Claude's own authority.
