# UPMS owner ratification · Amendment 1 of D4 0.85 and evidence 1.89 (D-210)

23 December 2026 · SSDP 7.2.1 · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you ratify Amendment 1 to the D4 0.85 specification and its matching changes to the evidence specification 1.89: yes, or not yet?" The owner answered **"Yes, ratify"** on 23 December 2026.

## 1. D-210: what is ratified

The text is ratified at exactly this hash. The file is in `workplans/active/`.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `UPMS_D4_0_85_Amendment_1_2026-12-23.md` | `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820` | Accepted amendment. It is read together with the two texts below |

It changes these texts, which stay accepted at their hashes (D-209) with the amendment applied:

| File | SHA-256 | Changed places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §9.7 items 2, 3 and 4; §10.1 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | CH-1 to CH-3, Q2-1, row C-9.7-9 |

The amendment's Status line still reads "PROPOSED, not ratified"; this record governs. The next revision of either text should take the amendment in. All other accepted texts are unchanged.

## 2. What it settles

- **SC-CH-01.** D4 0.85 §9.7 gave white space to the chunk before it and also limited each chunk to 256 tokens; for some texts both could not hold. Version 2 now counts, cuts and embeds a text without the white space at its two ends. Positions and excerpts stay those of the text as written.
- **Cases that were open:** where paragraphs, list items and tables end, lines of white space, the Unicode version, the header's format, a passage of more than 512 positions, and a search text that is too long for the model.
- **Version 2 only.** Its identity changes. Version 1, the serving one, keeps its windows, vectors and identity.

## 3. What it does not do

- It accepts no code. The product's chunker does not follow the amendment yet, and the reference chunker is not part of this ratification.
- It does not change which version serves searches.
- It leaves open what happens when a key-offer label (§12.1) is too long for the model. This was so before the amendment.
- It merges, pushes and tags nothing.

## 4. Reviews

GPT-6.2 Sol (cross-family) reviewed the drafts twelve times. **The amendment has no PASS.** The last review, of draft 12, was a NO-PASS on one example that did not say which line end it meant; it found the chunking and search rules at the two places it checked in accord with the ratified text. The author then made the repair that the review names and brought the status lines up to date. **No reviewer has seen these last edits.** The owner was told this before deciding. The reference chunker passed in review 10, for the changes of that round; its code is unchanged since review 8.

| Record | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_1_and_Reference_Chunker_Sol_Review_2026-12-23.md` | `058651957e5ff8d337b8d0446b2179153914dcbf89ba92507ac6fee303eb1f9c` |
| `UPMS_D4_0_85_Amendment_1_and_Reference_Chunker_Sol_Review_2_2026-12-23.md` | `bba6f2b6e64268e83e579fdea786b462e9451e8d3cfeea4a5567abebe7974318` |
| `UPMS_D4_0_85_Amendment_1_and_Reference_Chunker_Sol_Review_3_2026-12-23.md` | `12e40fa303d56232859b3cb3a76879a1addc37d45f9a8a2bd5e3c743d02122a0` |
| `UPMS_D4_0_85_Amendment_1_and_Reference_Chunker_Sol_Review_4_2026-12-23.md` | `3c0b517c09155c05b63fbb2e7c9275e39597fae621791fe66a277ecd18c51d6a` |
| `UPMS_D4_0_85_Amendment_1_and_Reference_Chunker_Sol_Review_5_2026-12-23.md` | `cec3ee3c9902a7de205dfbc7a0620db5bd737b45a2e38a9b3929ceee0dd772ea` |
| `UPMS_D4_0_85_Amendment_1_and_Reference_Chunker_Sol_Review_6_2026-12-23.md` | `40a82f0a3167e87a85367a65fb9e3c69f75c6a64efed82c0ed21017ff83199b7` |
| `UPMS_D4_0_85_Amendment_1_and_Reference_Chunker_Sol_Review_7_2026-12-23.md` | `90b11469ff219e2dcadbd9d51224f4a6abc8c713c6d45a55eeb53d3750052220` |
| `UPMS_D4_0_85_Amendment_1_and_Reference_Chunker_Sol_Review_8_2026-12-23.md` | `88e1a4b697883f5e5ef3cdaff5d3c42d3ecbe6146bffa562711fc78c4ce6bad3` |
| `UPMS_D4_0_85_Amendment_1_and_Reference_Chunker_Sol_Review_9_2026-12-23.md` | `f45b8528db5763c64a0b4e09bbb2ecc8c10027b537841bbccb58ad7d9614c7e8` |
| `UPMS_D4_0_85_Amendment_1_and_Reference_Chunker_Sol_Review_10_2026-12-23.md` | `b6ab67df3dc70adb23c3cd55bdbd5db83fa7afe1cd0bd2d002d463349132ec52` |
| `UPMS_D4_0_85_Amendment_1_and_Reference_Chunker_Sol_Review_11_2026-12-23.md` | `7456cc96878a1e3c8626d961e26edfd8b8712b2a2b809b2d3bff2bb351b2586f` |
| `UPMS_D4_0_85_Amendment_1_and_Reference_Chunker_Sol_Review_12_2026-12-23.md` | `7f21eaad4c9840c7c840e756a6af6332429a18d7038686f9869c0d0b1d75fde4` |
| `UPMS_D4_0_85_Amendment_1_Reviews_Disposition_2026-12-23.md` | `b7aa903df8c324aad2aa752fb7b7b51d49434e6bb9565c858843fc76e86835c0` |

## 5. Independence

Claude wrote the amendment and this record. Sol reviewed the drafts. This record states the owner's decision and accepts nothing on Claude's own authority.
