# UPMS owner ratification · Amendment 3 of D4 0.86 and evidence 1.90 (D-246)

27 December 2026 · SSDP 7.2.1 · D4 and evidence · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you ratify Amendments 2, 3, 4 and 6, all 26 votes, as recommended?" The owner answered **"Ratify all."** on 27 December 2026. D-245 to D-248 record the four amendments, one record each.

## 1. What is ratified

`UPMS_D4_0_86_Amendment_3_Draft_5_2026-12-27.md`, SHA-256 `e0a4373589dc9a92fd990520bec27a97f25fbbf31a6d86e44a456ddbc595a742` (six small rules for search): the words marked "New" and the new rows, 6 votes: 1, 3, 4a, 4b, 4c and 4d, each as recommended. The page that was put to the owner has SHA-256 `3bcf5398d81d9d8113105d289ac34ce2c86e6aa1c6c06f6e45361989e95996ad`; its text stands in section 4.

| Vote | Effect | Text changed by reading |
| --- | --- | --- |
| 1 | Stops inside a path, address or number end no sentence, in new notes | D4 §8.3; V-10 |
| 3 | The answer says that `AND` and `NOT` look at one passage | D4 §10.3; W-107 |
| 4a | The filter `zh` admits `zh-Hans` and `zh-Hant` | D4 §10.1; W-109 |
| 4b | Full-width signs in a formula | D4 §10.2; W-109 |
| 4c | A hint beside an absence statement | D4 §§9.1, 10.4; W-95 |
| 4d | Tests for an underscore beside Chinese | W-56 |

The files themselves are not edited. The status line of the draft still says "PROPOSED", because a ratified file is not edited. This record decides.

## 2. What it does not do

- It accepts no code and no test, and closes no evidence row. Where the program does something else, it must be changed and tested first.
- The old votes 2 and 5 became Amendment 6 (D-248). The old votes 6 and 7, `AND` and `NOT` over a whole note, are later work.
- The new rules for cuts and queries need a new compiler version; pending restore reviews may need renewal.
- It merges, pushes and tags nothing.

## 3. Reviews

| Record | SHA-256 | Subject | Verdict |
| --- | --- | --- | --- |
| `UPMS_D4_0_86_Amendment_3_Sol_Review_1_2026-12-27.md` | `4bfa5172f0f909690bae9f3f5b788993088105fa7e0b819eec8f5cc6911f5a94` | draft 1 | NO-PASS |
| `UPMS_D4_0_86_Amendment_3_Sol_Review_2_2026-12-27.md` | `2b4bea8172c71c7dd02a1ac004a0448eff27e65145aaa63d44a61628449cccf3` | draft 2 | NO-PASS as a whole; some votes PASS with named words |
| `UPMS_D4_0_86_Amendment_3_Sol_Review_3_2026-12-27.md` | `13973d0fb0a48e5b85ba51d09c6da2df866e35ea8f763b665bbd112b454b661e` | draft 3 | votes 1, 3, 4a to 4d PASS with named words; 2 and 5 NO-PASS |
| `UPMS_D4_0_86_Amendment_3_Sol_Confirmation_2026-12-27.md` | `90bc66a8b3ffc306ded1da650fae0cdf30e07fc1f36a6e404d46b30ad491735a` | draft 4 | PASS; 4b and 4c with named words |

Draft 5 has the words that the confirmation named. Nobody outside read it again.

## 4. The owner's page

> **Decisions on Amendment 3 · six small rules for search**
>
> 27 December 2026 · Proposed. A yes adopts words and accepts no program. Codex passed all six with its own words, which are in. **I recommend yes to all six.**
>
> - **1. Links in new notes.** This removes the cuts at full stops, `?` and `!` inside paths, addresses and numbers. In a trial 27 of 35 references were found, before 17. Old notes stay as they are. Pending restore reviews may need renewal.
> - **3. A sentence beside "and" and "not".** The program checks one passage at a time, so "not X" can return a note with X. The answer now says so.
> - **4a. Language filter.** `zh` also takes notes marked `zh-Hans` or `zh-Hant`. *Other answer:* you name each mark.
> - **4b. Chinese signs in a formula.** Full-width brackets, colons and straight quotes work as formula signs. Curly quotes outside a phrase are refused. *Other answer:* all are text, as today.
> - **4c. A hint beside "nothing found":** lookalikes and parts of names can be missed.
> - **4d. One more test** for a repair already made.
>
> **If you wait:** holding any of them protects nothing, and the gaps stay.
>
> **Not here:** phrases that stand across two passages (Amendment 6, not yet reviewed), and "and" and "not" over a whole note (later).

## 5. Independence

Claude wrote the drafts. Many of the new words are Codex's (GPT-6.2 Sol, another model family), from its reviews, and Codex cannot review its own words independently. This record states the owner's decision and accepts nothing on Claude's own authority.
