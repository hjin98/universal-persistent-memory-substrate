# UPMS owner ratification · Amendment 13 of D4 0.85 and evidence 1.89 (D-225)

25 December 2026 · SSDP 7.2.1 · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you ratify Amendment 13, draft 7, as recommended: yes, or no and keep the current rules?" The owner answered **"Yes, ratify"** on 25 December 2026.

## 1. D-225: what is ratified

The text is ratified at exactly this hash, as one vote on its two subjects. The file is in `workplans/active/`.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` | Accepted amendment: its Texts S and 4 with their evidence rows. It is read together with the texts below |

| File | SHA-256 | Changed places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.2, 6.2, 9.1, 10.4, 12.3, 13.1, 14.1, 14.2 and 18 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | C-6.2-1, -6, -7 and -8, C-14.2-12, V-20, RETRY-1, RL-1, T02, T10 and X22; the new row W-58 of §4.10 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | part V4 of its X10 |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | its A2, the row `payload_unavailable` of §18 |

These texts stay accepted at their hashes with their earlier amendments. RETRY-1 (e) is read with point 5 of Amendment 4 (D-214), which is unchanged. The amendment's status line still reads "PROPOSED: not ratified"; this record governs. Drafts 1 to 6 are not ratified. There is no ratified Amendment 11: it is parked.

## 2. What it settles

| Subject | Rule |
| --- | --- |
| Correction of a span to bare `zh` | A saved simplified or traditional script stays. Otherwise the characters of the text choose the script, `Hani` when they do not tell. The log keeps the chosen script. A temporary read fault refuses the correction before it is logged, and the same request may be sent again |
| Search in a corrected span | A Chinese fragment that the index cannot match is reported as not evaluated, also under a negation and beside hits |
| The answer to any change | The first final result is stored, a final error too. A refused attempt, an uncertain admission, a pending decision, an open fence or a failed delivery is never stored as that result |
| The same request again | It keeps its binding and gets the recorded result under today's rights and limits. While it is uncertain whether the change was admitted, nothing new starts |

## 3. What it does not do

- It accepts no code and no test, and closes no evidence row. New code is needed for the shared script and for the refusal on a failed read; the rest is still to be checked against the text.
- Votes 9 A and 6 with 9 B are not part of it; they go to Amendment 14, which is not ratified. F-B11-05, SC-P36R-01 and F-B29-01 stay open.
- It merges, pushes and tags nothing.

## 4. What the owner was told before deciding

The page "For you" with the price of both subjects, and a summary of it with the question. Among them: mixed and short Chinese fragments can lose exact hits, and how often is not measured; a total can be incomplete; a retry can stay blocked until it is settled whether the change started; getting an old answer again follows today's permissions and page limits and may use the allowance again; after a restore only a receipt may be left, and a change lost with its record can run anew. Claude recommended yes and said that a yes accepts the text, not the code.

## 5. Reviews

GPT-6.2 Sol (cross-family) made seven reviews. Review 5 found no price missing on the owner's page, which has not changed since. Reviews 5 and 6 asked for corrections in the texts, which are in word for word. **Review 7: PASS for owner ratification** of draft 7, as a confirmation of the last correction.

| Record | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_1_2026-12-25.md` | `1fc9f07baa3e26bdab3ae3a53ed405a1bd35f73a8636127976ec05d5c1eeb214` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_2_2026-12-25.md` | `439e208030e60a53d6b08550ee475194df3aa525e1d24fc74980633193f53e18` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_3_2026-12-25.md` | `1bba406a6b8cad98a5314e9e3bbb879856037608cd2afb6f30691925a95d9a0a` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_4_2026-12-25.md` | `cac6f3278ff362e34749679cd1678c359ef458121cde5854a58b13bf36732394` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_5_2026-12-25.md` | `9bd556b0e57099cbaa09af4f085faf5e0abaa80e6b65ec329b3b3bb5a55e07c9` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_6_2026-12-25.md` | `da504e56a604433651784d3ed70625234f28a1148db4f53118e50c50d95916c6` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_7_2026-12-25.md` | `33357d203aa4aa42d7ecbe2091ac317ea25c955c229b77fdd843b4678d6d4114` |

The lineage of the amendment also names Codex's review of piece P37R3, which is committed later with its code.

## 6. Independence

Claude wrote the amendment, mostly in the reviewer's words, and this record. The reviewer says that this limits its independence on those passages. This record states the owner's decision and accepts nothing on Claude's own authority.
