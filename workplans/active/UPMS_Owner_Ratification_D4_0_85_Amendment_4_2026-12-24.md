# UPMS owner ratification · Amendment 4 of D4 0.85 and evidence 1.89 (D-214)

24 December 2026 · SSDP 7.2.1 · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you ratify draft 6 of Amendment 4 to the D4 and evidence specifications: yes, or not yet?" The owner answered **"Yes, ratify"** on 24 December 2026.

## 1. D-214: what is ratified

The text is ratified at exactly this hash. The file is in `workplans/active/`.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | Accepted amendment. It is read together with the texts below |

It changes these texts, which stay accepted at their hashes (D-209) with Amendments 1 (D-210), 2 (D-211) and 3 (D-212) and this amendment applied:

| File | SHA-256 | Changed places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§3.2, 6.2, 9.2, 11.2, 13.2, 14.4, 15 and 19 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | the rows named under each point of the amendment |

The amendment's status line still reads "PROPOSED, not ratified"; this record governs. Drafts 1 to 5 are not ratified. The next revision of either text should take the four amendments in. All other accepted texts are unchanged.

## 2. What it settles

- **Keys that a worker holds when a deletion or correction commits.** Affected new releases stay blocked until every worker has dropped the affected keys, with a confirmation bound to that worker and that barrier, or has exited. One deadline of 2 s covers workers and senders; after it the request stays pending.
- **The surviving log at a restore over an existing instance.** Only a clear statement that the log was never put back from a copy lets it count as proof that nothing later is missing.
- **Seven repairs of wording or test cases:** hub lines per reader, acknowledgements in JSON only, the retry of a coordination write after a restore, the volume of T97, X27, V-10 with TE-02, and the lookup of a coordination key as an exact identifier.

## 3. What it does not do

- It accepts no code. The first two points need new product code, which does not exist yet.
- It does not change core 6.34, annex 6.32, D2 1.18 or D1 1.22.
- It merges, pushes and tags nothing.

## 4. Limits the owner was told before deciding

- A worker that hangs can make a deletion or a correction answer "pending" after 2 s. The restriction already applies by then.
- T97's 100,000 notes are a proposal of the author; no accepted text gives the number.
- The reviewer's last verdict, on draft 5, was NO-PASS for two test instructions. Draft 6 takes the reviewer's own sentences for them and quotes one table row in full. The reviewer has not read draft 6.

## 5. Reviews

GPT-6.2 Sol (cross-family) reviewed drafts 1 to 5. Each verdict was NO-PASS (F-A4-01 to -27); all findings were taken. The fifth review passed the contract text of point 1 and found the repair of point 9 closed. Draft 6 has no review of its own.

| Record | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_4_Sol_Review_2026-12-24.md` | `32b1b20afeb1c5afd0920fe9c51a08507c6dff2fba0dd3990d8aa3ed1dac0016` |
| `UPMS_D4_0_85_Amendment_4_Sol_Review_2_2026-12-24.md` | `f63e8defa2d6b9887a2cd26093ac92fe39b09b215083edd0103aa1bf1bfaf728` |
| `UPMS_D4_0_85_Amendment_4_Sol_Review_3_2026-12-24.md` | `7998f668ca7f0ab918a60d17917a50e46354bd9c3fef8d1bc88b4e0434a6acc9` |
| `UPMS_D4_0_85_Amendment_4_Sol_Review_4_2026-12-24.md` | `03bf321fc4345b747b36f7495d5e8de673b1d02dd82493259679b0601b5db760` |
| `UPMS_D4_0_85_Amendment_4_Sol_Review_5_2026-12-24.md` | `162af16e26d2f74a51edb8f841e5292554f75d1eba47ff450a5e5c5018c6b32e` |

## 6. Independence

Claude wrote the amendment, with most of the wording taken from the reviewer, and this record. Sol reviewed drafts 1 to 5. This record states the owner's decision and accepts nothing on Claude's own authority.
