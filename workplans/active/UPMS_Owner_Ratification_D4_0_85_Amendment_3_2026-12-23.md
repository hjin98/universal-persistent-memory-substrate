# UPMS owner ratification · Amendment 3 of D4 0.85 and evidence 1.89 (D-212)

23 December 2026 · SSDP 7.2.1 · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you ratify draft 4 of Amendment 3 to the D4 specification 0.85 and the evidence specification 1.89: yes, or not yet?" The owner answered **"Yes, ratify"** on 23 December 2026.

## 1. D-212: what is ratified

The text is ratified at exactly this hash. The file is in `workplans/active/`.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `UPMS_D4_0_85_Amendment_3_Draft_4_2026-12-23.md` | `62ecb59b56471b890db9d2a37e4b0814bf34c61eb8ef6fbb3849514dc76af826` | Accepted amendment. It is read together with the texts below |

It changes these texts, which stay accepted at their hashes (D-209) with Amendments 1 (D-210) and 2 (D-211) and this amendment applied:

| File | SHA-256 | Changed places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §9.3, §12.7 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | rows C-9.3-7 and C-12.7-1; new rows X32 and C-12.7-11 |

The amendment's status line still reads "PROPOSED, not ratified"; this record governs. Drafts 1 to 3 are not ratified. The next revision of either text should take the three amendments in. All other accepted texts are unchanged.

## 2. What it settles

- **The SERIOUS CHALLENGE raised by Codex.** A deletion that met a damaged index part tried again without end and never finished. A correction that met a damaged part of tier A held up later work of the whole tenant.
- **The rule.** A deletion, or a rewrite of A after a correction, discards a published part whose body is absent or whose stored bytes fail their checks under the obtained key. Parts of A that depend on it go too. The notes left uncovered are offered to later indexing. If a key cannot be obtained, or a deadline, database or write error interrupts the step, the part and the work stay and are tried again.
- **Order.** Fresh deletions go first. Failed deletions and corrections get turns, and a failed item does not hold later ones.

## 3. What it does not do

- It accepts no code. The code and tests for it are candidates.
- It does not change core 6.34, the limits or the schema.
- It merges, pushes and tags nothing.

## 4. Limits the owner was told before deciding

- Sound parts that depend on a damaged one can be discarded with it; they are then indexed again.
- A damaged stored key of a part cannot be told from a key service that refuses. It needs a requested rebuild, and in some cases an authorized repair.
- Search and merge that meet damage do not start a rebuild.
- A long requested rebuild can delay the cleanup after a correction.
- Damaged hub lines or registry entries during a key rotation are not covered. This stays open for the next revision of D4.

## 5. Reviews

GPT-6.2 Sol (cross-family) reviewed the four drafts. The last review, of draft 4, is a **PASS** with no new finding. Claude reviewed the code, which Sol wrote; the recheck is a PASS for the code at `072fe0e`. The later small repairs at `f4f4870` were checked by the integrator only. The full test suite on `f4f4870` had not finished when the owner decided, and the owner was told so.

| Record | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_3_Sol_Review_2026-12-23.md` | `dad35fbfb107010c665cfe12fee51879f2c1fb652d715cfa77c8b7bff103f1f7` |
| `UPMS_D4_0_85_Amendment_3_Sol_Review_2_2026-12-23.md` | `d0f8aa27b0683e07bea1df4caa63cfe918cd6a68939220e0dd048d9e493b40e8` |
| `UPMS_D4_0_85_Amendment_3_Sol_Review_3_2026-12-23.md` | `282a5f0b6d5e30b10b4ccff130389f23c0f0a1300798a1c54445caad669353d0` |
| `UPMS_D4_0_85_Amendment_3_Sol_Review_4_2026-12-23.md` | `8096078842e4a5d4495b7e4d11a04a7c9f6f4a4987cab0c8ee6343eca075718c` |
| `UPMS_D4_0_85_Amendment_3_Code_Claude_Review_2026-12-23.md` | `ffaa90e0e0404e11e4fbfb2520ae85fa8830ad9520f92a87b0c15706e9d574b6` |
| `UPMS_D4_0_85_Amendment_3_Code_Claude_Recheck_2026-12-23.md` | `1a54f5d80404800e7c26ffdf832357dd72aef24a2bea5b20780902bd74e7d871` |

## 6. Independence

Claude wrote the amendment, with much of the wording taken from the reviewer, and this record. Sol reviewed the drafts. This record states the owner's decision and accepts nothing on Claude's own authority.
