# UPMS Owner Ratification of Core 6.25 and D2 1.11, with Decisions D-134 to D-137, 6 November 2026

6 November 2026 · ratified and decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification and decision record

**This is the product owner's ratification.** The author asked "Ratify core 6.25 and D2 1.11 together, with the content-only choice?" and listed the open questions in `UPMS_Gate0_Owner_Questions_3_2026-11-06.md` (SHA-256 `043974de8cb27e56ea72717956c17e984079b3116f7cfb186af49872622fc52a`), each with a recommendation. The owner answered **"Ratify both, and Accept the answers as recommended."** (6 November 2026). The author reads "the answers" as the five recommendations of that file; the second set's questions it leaves open (its §2, last paragraph) are not answered by this record. Before answering, the owner was told: that Codex reviewed the revision four times, the same reviewer each time, so no review was blind, and that the reviews are documentary; that the guarantee in tool-mediated mode bounds content, not total release, and makes no claim about the model's context; that the D4 specification 0.9 and evidence specification 1.6 were written for the old rule and must be revised; and that OMP is a candidate, not qualified.

## 1. Ratified texts

Ratified at exactly these hashes; any other revision needs its own review and ratification.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` | Accepted-current D3 core for UPMS, with the unchanged retrieval-and-scale annex (`UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md`, SHA-256 `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f`) and anonymous-review annex 6.7 (`UPMS_Architecture_Manual_Review_Candidate_6_7_Annex_Anonymous_Review.md`, SHA-256 `ae4485e45a0e9d495c58a6b135729e966e9ac866ae03df2936bb13425aac5d9e`) |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Accepted-current D2 for UPMS, for retrieval only (D1 1.20 §9) |

They replace core 6.21 (SHA-256 `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c`) and D2 1.7 (SHA-256 `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac`) as accepted-current. Their own status lines ("proposed … not accepted-current"; "PROPOSED revision … Not accepted, not ratified") predate this record; the texts are frozen and are not edited (`AGENTS.md`). This record is what changes their status.

**Compatibility with the retained parents.** D1 1.20 stays accepted-current under `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` and is not edited; where it, or either annex, cites core 6.21 or D2 1.3 or 1.7, it is read as citing core 6.25 or D2 1.11. Every section they cite keeps its number. The core changes only §§1, 10.4, 14.1, 14.2, 15.1 (T169 to T173), 16, 18 and Appendix B, and D2 only §§0, 2, 7.3, 10.3, 10.7 (new), 14 and Appendix A; the 6.25 review found no contradiction with D1 1.20 or the annexes (its §5).

## 2. Evidence the owner relied on

| File | SHA-256 | Result |
| --- | --- | --- |
| `workplans/active/UPMS_Candidate_6_25_Independent_Review.md` | `9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f` | Codex: PASS for core 6.25 with D2 1.11 within its coverage; F625-01 nonblocking |
| `workplans/active/UPMS_Candidate_6_22_Independent_Review.md`, `_6_23_`, `_6_24_` | `08748521…f607b0`, `49bb0f61…cbcaac`, `789aa7c4…cc108c9` | Codex: NO-PASS for 6.22 to 6.24 with D2 1.8 to 1.10, findings repaired in the successors |
| `workplans/active/UPMS_Architecture_Manual_Candidate_6_22_Change_History.md` to `_6_25_` | `db1cba85…85b73`, `6498279f…fdc38`, `cd7d0468…9b93`, `c9a7c0d4…a9ab` | Core edits 6.21 → 6.25, reconstructed byte for byte by Codex |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_8_Change_History.md` to `_1_11_` | `741dc0d3…d7bd`, `47f8b1b2…f42d`, `d41913f6…6ad3`, `9bd6a08d…6501` | D2 edits 1.7 → 1.11, likewise |
| `workplans/active/UPMS_Owner_Decisions_Context_Modes_2026-11-06.md` | `0ecd3ec50c9c72e930a788c3215b95580916661ece5bab15a002805787fc84a8` | D-133, which these texts realize |

## 3. Decisions taken with the ratification

| ID | Decision (the recommendation as shown) |
| --- | --- |
| **D-134** | **The content-only choice is confirmed:** in tool-mediated mode, task allowances bound content and exclude control envelopes; envelopes are additional and each bounded; the session-start push is bounded separately (core 6.25 §10.4.2 items 2, 6, 7). |
| **D-135** | **F625-01 is editorial debt**, fixed in the next D2 revision: one unit cell of D2 1.11 §2 omits model tokens for `X_mod`, whose definition is correct. |
| **D-136** | **The author revises the D4 specification to 0.10 and the evidence specification to 1.7** for the two modes, for Codex review, and the profile to bind tool-mediated mode for Codex with reuse off. |
| **D-137** | **OMP stays an unqualified assembled-mode candidate**; its qualification (complete pre-send accounting, message-level non-persistence, retries and compaction) follows once Slice 1a-core runs on Codex, which remains the first integration. The values of D2 1.11 and core 6.25 §14.2 (reference tokenizer, class and task allowances, envelope and setup limits, `x_max`, `q_x`) are set after calibration (D-122). |

## 4. What this does not decide

- **Gate 0 is not passed.** The profile, the revised D4 and evidence specifications, the remaining probes and the confirmation record are open. Nothing is implementation-qualified.
- **SC-P6-01** is answered for accepted-current authority by core 6.25 with D2 1.11; its operational closure needs the D4, evidence and profile revisions (D-136) and, eventually, runtime evidence.
- **Unchanged:** D1 1.20; owner decisions D-1 to D-133; the open items of D1 §15, D2 §14, core §18.1 and §18.2, annex R18, and F621-01.
- **The second set's open questions** (confirmation record, secondary machine, OpenBao recovery, encrypted volume, capture path, D-130's reading, qualification claims) are not answered by this record.
