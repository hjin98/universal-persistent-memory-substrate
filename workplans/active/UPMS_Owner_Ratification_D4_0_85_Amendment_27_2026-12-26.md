# UPMS owner ratification · Amendment 27 of D4 0.85 and evidence 1.89, part A (D-239)

26 December 2026 · SSDP 7.2.1 · D3 (one sentence of the core), D4 and evidence · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you ratify Amendment 27, draft 3, with part A now and part B left for later?" The owner answered **"Yes, as recommended"** on 26 December 2026.

## 1. What is ratified

This text, at exactly this hash. The file is in `workplans/active/`.

| Decision | File | SHA-256 |
| --- | --- | --- |
| D-239 | `UPMS_D4_0_85_Amendment_27_Draft_3_2026-12-26.md` | `4d56d6c604060623c0eefdad0095c2a6925a570a8bf21d870a7ee25b037422f4` |

Its section "Text" is in force as written: that is part A. It changes places in these accepted files, which are not edited and stay accepted at their hashes:

| File | SHA-256 | Places |
| --- | --- | --- |
| `UPMS_D4_0_85_Amendment_15_Draft_11_2026-12-25.md` (D-227) | `044e9d82ac010bfc9e6be0b7f01a0d2bdba1950b1d45ff81d7dfc229121dc382` | its text of core §14.2 (Text 1); its T180 row U3 and the refusal in it (Text 4); its row of core T180 |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §15, the Effects that Amendment 15 wrote: an addition |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | §4.5, T180: new part U12 |
| `UPMS_D4_0_85_Amendment_26_Draft_6_2026-12-26.md` (D-237) | `c980bdf23a1077a27dfc90231ce047e908e38892a79dad858e3db3d1b7287311` | U12 stands after its part U11 |

Drafts 1 and 2 are not ratified. The code lines, the measured times, the alternatives and the page for the owner describe that day and bind nothing.

## 2. What it settles

- A rebuild of the index or a change of the index key may publish parts that were sealed and staged in time, without opening their inputs again. Opened text and the keys that open it keep their minute.
- The commit that publishes checks each part against every durable removal and restriction in all scopes it draws from. A part that fails is built again. An unrelated removal restarts nothing.
- Bodies that the switch retires may be removed in later commits. They serve no search, the pending removal survives a restart, and no deletion that concerns them is reported as finished before they are gone.

## 3. What stays open: part B

A long note in one language is indexed in one piece within its minute. Nothing changes there. The owner left a rule for it for later. It comes back if faster code does not close the gap.

## 4. What it does not do

- It accepts no code and no test, and closes no evidence row. None of it is built. Today's program publishes staged parts after a check that this text finds too weak, and its switch needed 3.3 and 5.4 s at 100,000 spans on a busy computer, against the 2 s of I-5.
- It does not allow an ordinary new index part, or a single note, to outlive the minute.
- It merges, pushes and tags nothing.

## 5. What the owner was told before deciding

The problem, the change, the safeguards and what a "no" means for part A; for part B what stays open, with the measured 25 s (10 MB of English) and 70 s (the same size without language detection), the estimate of about 6 MB for other languages, and that a word search which includes such a file cannot say "nothing found". Claude recommended part A now and part B later. In earlier messages of that day the owner was told that today's switch takes 3 to 5 s. The message did not say that the text also changes one sentence of the core's §14.2, nor that old parts may leave the disk after the switch.

One sentence of the page in draft 3 is incomplete (F-A27-11): the two 10 MiB files that failed every recorded retry were built with language detection off.

## 6. Reviews

A Claude agent reviewed the three drafts.

| Record | SHA-256 | Subject | Verdict |
| --- | --- | --- | --- |
| `UPMS_D4_0_85_Amendment_27_Claude_Review_1_2026-12-26.md` | `4333c50d00d7a465c71cdd286c86ae2aa33f8ee5dbf42276fd6c4b0edcb418d3` | draft 1 | part A NO-PASS; leaving out part B PASS |
| `UPMS_D4_0_85_Amendment_27_Claude_Review_2_2026-12-26.md` | `9e2e9e431422e81a81a501c4a9c09db4a00de22404b7278985b6c0f844084bcf` | draft 2 | part A PASS; leaving out part B NO-PASS, for the page only |
| `UPMS_D4_0_85_Amendment_27_Claude_Review_3_2026-12-26.md` | `086997907eecbf0d4db0f07f69143f3f543ac760ca237bafee0731005e875e17` | draft 3 | both PASS |

## 7. Independence

Codex (GPT-6.2 Sol) wrote the three drafts, and Claude is from another model family. Some wording comes from Claude's reviews, so its PASS on those sentences is weaker evidence. The Claude session that records this briefed both. This record states the owner's decision and accepts nothing on Claude's own authority.
