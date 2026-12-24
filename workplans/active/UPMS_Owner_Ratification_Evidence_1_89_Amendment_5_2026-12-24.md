# UPMS owner ratification · Amendment 5 of evidence 1.89 (D-215)

24 December 2026 · SSDP 7.2.1 · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you ratify draft 4 of Amendment 5 to the evidence specification: yes, or keep the strict 60 seconds?" The owner answered **"Yes, ratify"** on 24 December 2026.

## 1. D-215: what is ratified

The text is ratified at exactly this hash. The file is in `workplans/active/`.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `UPMS_D4_0_85_Amendment_5_Draft_4_2026-12-24.md` | `89d6ffb651de1db49183c12db98289339b2d10816acf33188c0234de530a49af` | Accepted amendment. It is read together with the text below |

It changes this text, which stays accepted at its hash (D-209) with Amendments 1 (D-210), 2 (D-211), 3 (D-212) and 4 (D-214) and this amendment applied:

| File | SHA-256 | Changed places |
| --- | --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | V-16 and row C-14.3-6 |

The amendment's status line still reads "PROPOSED, not ratified"; this record governs. Drafts 1 to 3 are not ratified. The next revision of the text should take the five amendments in. D4 0.85, the pilot profile and all other accepted texts are unchanged by it.

## 2. What it settles

With the online replica, V-16 no longer asks for write-ahead-log files at most 60 s apart. It asks that every commit reaches the secondary, in complete and encrypted segments with none missing, within 15 minutes (900 s): in normal running, after a restart and for the last commit. The timer stays at 60 s.

## 3. What it does not do

- It accepts no code and no test. The test for the new rule is still to be written and run.
- It does not show recovery after the loss of a site; X18 still has to.
- It merges, pushes and tags nothing.

## 4. What the owner was told before deciding

- The criterion is loosened after a failed test (F-S1-02, F-S1-03). The new number comes from the accepted limit for the loss of a site, not from the measurements. The old failures stay on record under the old rule.
- After a start of the database, commits can take about 5 minutes to reach the archive.
- The strict alternative (a target of 60 s, with a timer of 50 s and new code) was offered and not chosen.
- The reviewer's last verdict, on draft 3, was NO-PASS. It passed the way and the bound. Draft 4 takes its replacement wording, and the reviewer has not read draft 4.

## 5. Reviews

GPT-6.2 Sol (cross-family) reviewed drafts 1 to 3. Each verdict was NO-PASS (F-A5-01 to -12). Draft 4 has no review of its own.

| Record | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_5_Sol_Review_2026-12-24.md` | `748b4450bc66791c32babf2638879ff86497107b1d18ff907731ec71b90ed18c` |
| `UPMS_D4_0_85_Amendment_5_Sol_Review_2_2026-12-24.md` | `f83bc54d990db171b8984084a3b668512a53f18e065b828d1b0ca10b5ea8f9bd` |
| `UPMS_D4_0_85_Amendment_5_Sol_Review_3_2026-12-24.md` | `3fb68b523fa839f833ddd5743b9e79cbc8f0bb8a19ab699a7b25e5c38d06764b` |

## 6. Independence

Claude wrote the amendment, with most of the wording taken from the reviewer, and this record. Sol reviewed drafts 1 to 3. This record states the owner's decision and accepts nothing on Claude's own authority.
