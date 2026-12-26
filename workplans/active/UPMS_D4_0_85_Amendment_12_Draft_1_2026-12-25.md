# D4 0.85 · Amendment 12, draft 1: six questions

25 December 2026 · SSDP 7.2.1 · D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified, not reviewed, not built.** It needs an outside review and the owner's answers. An author cannot accept its own text.

**Changes, if the recommendations are taken:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§3.1, 9.1, 9.6, 10.8, 12.3 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | new rows W-56 to W-60 in §4.10 |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` | its text of §9.1 on queries (question 2) |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | its text of TE-02 (question 5) |

The specifications are in force by D-209, with Amendments 1 to 6 and 8 to 10. No file is edited. "Old" is the exact text, found once in the named file; in question 2 the first half stands in D4 and the second in Amendment 10. Each question can be answered alone. The wording is that of the recommendation; another choice needs a new draft, except where "no change" is said.

| No. | Question | Recommended |
| --- | --- | --- |
| 1 | Some parts of Chinese words are not found. Store more, or say so? | Say so, and never answer "nothing found" in such a case |
| 2 | Shall a search try all language rules, as it does now? | Yes |
| 3 | Which number does the extraction of file names, dates and the like carry? | 2, with the rules of 1 |
| 4 | You correct a note's language to Chinese. Shall short words in it be found? | Yes |
| 5 | Does the shortest view of a checkpoint name its author? | Yes |
| 6 | What if the memory service holds a key or an opened text for more than a minute? | It is ended and started again |

A "mark" is a comma, a full stop and the like. A "record" is one saved version of a note.

## 1. Parts of Chinese words that are not found (F-B21-02)

**Today.** Chinese has no blanks between words. The program stores the words that its dictionary knows, and every pair of neighbouring characters. So two or more Chinese characters in a row are always found. Two things can be missed although they stand in the note:

- characters mixed with a digit, a letter or a mark, if they begin or end inside a word: "成，然后" in "完成，然后部署";
- a single character: "部" in "部署".

The answer can then say that nothing was found. For notes tagged simplified Chinese this was always so. For short notes in shared characters it is new with the rule of D-221: before, the first search found the note, and the second said "not evaluated".

| Choice | What it means for your data |
| --- | --- |
| **1. Store no more, and say it (recommended)** | The index stays as it is. If such a search does not find the text in a Chinese note, the answer says "not evaluated", why, and how to ask better. It never says "nothing found". The price: for such a search you never get a clear no while there are Chinese notes |
| 2. Also store every group of three characters, for notes in shared characters only | Finds the first kind from three characters on, in these notes only. Little is gained: the splitter put none of 42 ordinary Chinese texts under "shared characters", so nothing changes for them. The index of the test notes grows by 6 % |
| 3. The same for all Chinese notes | Finds the first kind from three characters on, everywhere. The index grows by 44 % for the test notes and by 90 % for the ordinary sentences, and a search needs 15 to 23 % more computing time |

**Choices 2 and 3 need the sentence of choice 1 too.** A single character, and one character with a mark, would still be missed.

**Measured** (a trial in a throwaway copy, small and partly artificial data; report P34R, section 3):

| | Before D-221 | Choice 1 (as built) | Choice 2 | Choice 3 |
| --- | --- | --- | --- | --- |
| Index size, 45 test notes | 162 KB | 167 KB | 178 KB | 241 KB |
| Index size, 41 notes of ordinary Chinese sentences | 139 KB | 139 KB | 139 KB | 264 KB |
| Building the index, computing time, 45 notes | 0.17 s | 0.17 s | 0.17 s | 0.18 s |
| 28 searches one after another, computing time, 45 notes | 0.19 s | 0.21 s | 0.21 s | 0.24 s |
| Missed pieces of 3 to 6 characters, shared notes among the 45 | 0 of 60 | 4 of 60 | 0 of 60 | 0 of 60 |
| The same, other Chinese notes among the 45 | 124 of 812 | 124 of 812 | 124 of 812 | 0 of 812 |
| The same, ordinary sentences | 131 of 2,844 | 131 of 2,844 | 131 of 2,844 | 0 of 2,844 |

A "piece" is every run of characters that can be cut out of a note, not a likely search. All missed pieces hold a mark, a digit, a blank or a letter; no piece of plain Chinese characters was missed. The order of the results is the same under choices 1 to 3 in all 28 searches. The "ordinary sentences" are the phrases of the study generator in this repository, written for tests. The repository holds no real Chinese notes. For notes filled up with blanks (a test file) choice 2 more than doubles the index and choice 3 makes it almost five times as large.

*Reason:* pairs already find every search for plain Chinese words. The extra groups help only with fragments across a mark or a digit, and cost much for all notes. With choices 2 and 3 one place can also be reported twice, once by each rule, which has to be merged. No measurement here shows how often a person searches for such a fragment.

Old (D4):
> Coverage reports a span whose language has no analyzer of its own as `degraded: n-gram only`, never as not found (core §5.9, T60).

New:
> Coverage reports a span whose language has no analyzer of its own as `degraded: n-gram only`, never as not found (core §5.9, T60). **Parts of Chinese words.** In a span under the Chinese rule, a term or phrase with a Han character is decided in full only if it is, apart from marks and blanks at its two ends, one unbroken run of two or more Han characters. Any other one can stand in the text and not be found. Where it is not found, the span is reported as not evaluated for it (`atom_not_representable`), under a negation and in a pruned segment too, so the answer states no absence (§10.4). Its text then says: "A single Chinese character, or Chinese characters next to a digit, a letter or a mark, can be missed. Search for two or more Chinese characters in a row." A term without a Han character is compared by whole words, as in English.

The stored units stay the same, so the analyzer keeps its number and nothing is built anew. Evidence §4.10 adds:

> | W-56 | §§9.1, 10.4; D1 F-46 | Parts of Chinese words | On copies, one note "完成，然后部署", tagged by the real splitter and corrected to `zh-Hans`, all tiers built. "然后部署" and "部署。" → found. "成，然后", "成，" and "部" → no hit, the span not evaluated, no absence, the sentence in the text of the answer. "回滚" → absence is stated. The negation of "成，然后" does not serve the note as a match. The same with the note in a segment that the dictionary rules out. Mutants: such a span counted as evaluated; the rule for `zh-Hans` only; for shared characters only; a pure run of two characters reported as not evaluated |

## 2. A search tries all language rules (F-B21-01)

**Today.** The program does not trust the language it guesses for a few words. It takes each search apart by the English rule, the Chinese rule and the rule for all other languages, and accepts a hit by any of them (I-203). D4 §9.1 names all three only for a search whose language is unknown.

| Choice | What it means for your data |
| --- | --- |
| **1. Write down what runs (recommended)** | Nothing changes. A note is found although its language, or that of the search, was guessed wrongly or corrected later. Every hit is a real place in the note |
| 2. Use only the rules of the guessed language | A search can miss a note whose tag differs. Example: "部署" in a note that you tagged English is found today and would not be. Needs new code |

**Measured:** on my small data both ways gave the same hits, 311 of 311 for 219 single words. There the tags of searches and notes agreed. The difference shows only where a tag is wrong or corrected; how often that is, I do not know.

Old (D4 §9.1, with Amendment 10):
> A query is analyzed by the same version, in each language its text is tagged with; a query whose language is `und` is analyzed under every pilot language's rule and the fallback, one that is `zh` with script `Hani` under the Chinese rule and the fallback, and the routes are unioned.

New:
> A query is analyzed by the same version. `search` and every other served read analyze each term under every pilot language's rule and the fallback, whatever language it is tagged with, and union the routes. A check inside the program may name a language instead; then a term is analyzed under that language's rule, under all rules for `und`, and under the Chinese rule and the fallback for `zh` with script `Hani`. How a stored span is taken apart depends on the span's own tag alone.

Evidence §4.10 adds:

> | W-57 | §9.1 | The rules of a search | A note "部署" whose tag the owner corrected to `en`, one tagged `zh-Hans`, and one tagged `ko` that holds "部署完成"; a search whose words the real splitter tags `zh`/`Hani` → "部署" gives the first two at their exact bytes, "部署完成" gives the third. Mutant: the search uses only the rules of its own tag |

## 3. The number of the extraction (F-B21-03)

**Today.** The program also stores file names, links, issue numbers, dates, quantities and code names. D4 calls this "version 1". D-221 asks that this store is built anew with the new Chinese rule. A store is built anew only if its number changes, so the program now says "2". The rules are the same.

| Choice | What it means for your data |
| --- | --- |
| **1. The number is 2 (recommended)** | Matches the program. An old store is replaced once |
| 2. The number stays 1 and a second number decides about building anew | The same effect, with one more thing to store and to test |

Old (D4):
> ### 9.1 Analyzer, version 1 (Contract: the specification is versioned and stable; changing it creates analyzer version 2)

New:
> ### 9.1 Analyzer, version 2 (Contract: the specification is versioned and stable; changing what it stores creates the next version. Version 2 is version 1 with the rule of D-221 for `zh` with script `Hani`)

Old (D4):
> 4. **Rule-based E2 extraction, version 1**:

New:
> 4. **Rule-based E2 extraction, version 2** (the rules of version 1; the number changed once, so that E2 is rebuilt with analyzer version 2, D-221; from now on it changes only with the extraction's own rules):

W-46 tests it already.

## 4. A note corrected to Chinese (F-B21-04)

**Today.** A note can be saved before its language is known. Its script is then stored as "unknown". If you correct the language to Chinese and the characters are the shared kind, the script stays "unknown", and the program does not use the Chinese rule. "部署" is not found; the answer says "not evaluated".

| Choice | What it means for your data |
| --- | --- |
| **1. Store "Chinese, kind unknown" (recommended)** | The note is treated like every other short Chinese note. "部署" is found. One small change in the program |
| 2. Leave it | You have to correct the tag to `zh-Hans` instead, and have to know that |

The correction works for notes and messages. The additions to a note (renderings) cannot be corrected in this way, and that stays.

Old (D4):
> The correction is a control that replaces the span's detected tag, with the corrector as its source in place of a detection confidence, and history shows both.

New:
> The correction is a control that replaces the span's detected tag, with the corrector as its source in place of a detection confidence, and history shows both. The tag `zh` names no script. The script is then `Hans` or `Hant` if it is recorded so or the span's Han characters tell it; else it is `Hani` if the span has a Han character. If the text cannot be opened, or has no Han character, the recorded script stays.

Evidence §4.10 adds:

> | W-58 | §§9.1, 12.3 | A correction to `zh` | Spans stored as `und`/`Zyyy`: "部署", "网络部署", "後續部署", "2026"; and "部署" stored with script `Hant`. Correct each to `zh` → `Hani`, `Hans`, `Hant`, `Zyyy`, `Hant`. After the rebuild "部署" finds the first two, and coverage names the third and the fifth as not evaluated. On a copy whose payload is unavailable the script stays. Mutants: `Zyyy` kept for the first; `Hant` replaced by `Hani` |

## 5. The author in the shortest view of a checkpoint (F-P36-04)

**Today.** If a page has little room, `get_context` shows a checkpoint in its shortest form: kind, status and headings. It does not say who wrote it. By Amendment 10, continuing a task can start from a colleague's checkpoint. The test TE-02 asks that a shorter form keeps the marks "where they apply"; D4 §10.8 does not name the author.

| Choice | What it means for your data |
| --- | --- |
| **1. Name the author of a checkpoint there (recommended)** | An agent sees at once that it goes on from another's state. It costs one short field on one line |
| 2. Name the author on every line of the shortest view | The same field on each line of the overview, so fewer lines fit a page |
| 3. Leave the author out and say so in TE-02 | Nothing changes. The author is seen one step further, in the longer view |

Old (D4):
> Hub line titles with handles; the checkpoint's section headings; retrieval hits as

New:
> Hub line titles with handles; the checkpoint's author and section headings; retrieval hits as

Old (D4):
> Line titles with handles, status and counts | The projected lines

New:
> Line titles with handles, status and counts, and for a checkpoint its author; the other lines name their author from `excerpt` on | The projected lines

Old (Amendment 4, TE-02):
> A shorter form keeps the same marks.

New:
> A shorter form keeps the same marks, the author as far as D4 §10.8 names one for that form.

Evidence §4.10 adds:

> | W-59 | §10.8, TE-02 | The author at `index` | Two checkpoints of one task by two authors; `get_context` with the task and `get_overview`, at `index` and with a bound that only `index` fits → the author of the one shown, in the data and in the text, also when its payload is unavailable. Mutant: the author only at `excerpt` |

## 6. A key or an opened text held for more than a minute (F-B23-01, F-B23-05)

**Today.** Your notes are stored encrypted. To read one, `upmsd`, the memory service, fetches a key and opens the text in its own memory. D4 §9.6 allows 60 s for both. If the database, the disk or the key store does not answer in between, the service waits with the text in hand, possibly longer. **Four reviews in a row each found further places where this can happen.** The helper programs that build the index have a watch: a helper that holds a key too long is ended. The service itself has none.

Also, as I read the code, its minute does not count the time in which the computer sleeps.

| Choice | What you get | What it costs you |
| --- | --- | --- |
| (a) Repair place by place | No interruptions | Nobody can say that the last place is found. Each round costs a review, and new code can add a place |
| **(b) One watch over the whole service (recommended)** | The minute holds for everything that is registered, whatever hangs | If something hangs for a minute, the service is ended and started again. **Everything that runs at that moment is cut off, also for other agents.** Each must ask again; a save can be repeated with its ID and is not saved twice. What was confirmed stays. How long the new start takes is not measured. A fault that always hangs would end the service again and again, with a pause of up to 30 s between the starts |
| (c) State the limit | Costs nothing | Words of a note, or a key, can stay in memory for as long as something hangs, also after you withdrew the key. The core (§14.2) promises 60 s without exception, so this needs a change of the core (D3), not only of D4 |

*Reason:* when the database or disk has not answered for a minute, little work is lost by a new start. And (b) replaces a search without an end by one rule that a test can check. The repairs already made stay; they keep the watch from acting often.

**If the service is stopped or the computer sleeps.** The minute goes on. Nothing can be ended while nothing runs, so in that time a text can stay in the sleeping memory; no program can prevent that. When it runs again, **the first use of any key or opened text checks the time and refuses**, and the watch ends the service at once. Nothing old is used or handed on.

**Does this change the core?** I find no change: the 60 s of core §14.2 stay, the four areas of responsibility in core §4 stay, and a crash of the service is a case that the core already covers. The new parent process belongs to the list of D4 §3.1. **One point is for D3 to confirm, not for this text to decide:** core §14.2 says "≤ 60 s" and does not mention a sleeping computer. I read it as D4 reading R-14 does, as a limit on *use*. If D3 reads it as a limit on *presence*, the core needs a sentence, since no program could meet it.

Old (D4 §9.6):
> Unwrapped keys and decrypted copies live at most 60 s (§15; the cache above).

New:
> Unwrapped keys and decrypted copies live at most 60 s (§15; the cache above).
>
>   **The watch over `upmsd`.** `upmsd` unwraps keys and opens stored content in one part of the program only. That part registers each copy to which the 60 s apply before it hands it out, with the time of the unwrap that it rests on. A clear text made from the copy, a copy in a child process included, counts with it. The entry goes when the last of them is let go or sealed again. A response that is complete no longer counts (§24 reading R-14). Caches let their copies go earlier (**initial default** 5 s earlier). An entry that is 60 s old ends the process: a parent process, which gets numbers and times only, kills `upmsd` and its children, and does so too when `upmsd` no longer reports to it. After the confirmed exit it starts `upmsd` again. Repeated ends lengthen the pause before the next start, up to 30 s (**initial default**), and never stop the starts. If the parent ends, `upmsd` ends.
>
>   Every request then running is cut without an answer. A caller may repeat it; a mutating one with the same `request_id`, for which §§6.2 and 14.2 decide. UPMS repeats none by itself. `upms status` shows how often the watch acted in the last 24 h and the kind of operation, without content.
>
>   **The clock** goes on while the process is stopped and while the computer sleeps. Every use of a key or an opened text, and every step that hands one on or adds it to a response, first compares this clock with the entry and refuses from 60 s on. So after a stop or a sleep the first use is refused, whether or not the watch has acted yet. The watch acts within 1 s of running again. While nothing runs, nothing can be ended: a copy may then stay in memory for longer, unused, and UPMS states this limit.

Old (D4 §3.1):
> the recovery-log writer; the KMS client |

New:
> the recovery-log writer; the KMS client. A small parent process of its own starts it, watches its 60 s and starts it again (§9.6); it holds no key, no content and no database session |

Evidence §4.10 adds:

> | W-60 | §§3.1, 9.6, 6.2, 14.2 | The watch over `upmsd` | With a controlled clock. Hold in turn the database, the payload store and the KMS while a read, a save, a correction, a redaction, a rendering and a deferred language step each have a key or a text open → the process ends at 60 s and not before, its children with it, and a new one serves; other requests running are cut; each mutating one, repeated with its ID, has exactly one effect. A redaction cut before and after its commit → no release of the old words after its acknowledgement. Stop the process for 70 s, and separately let the clock jump as after a sleep → on running again no key or text is used, nothing is sent from one, the process ends within 1 s. Block the interpreter so that no thread of `upmsd` runs → it ends all the same. A complete response waiting to be sent does not end it. Kill the parent → `upmsd` ends. Repeated ends → the pause grows to 30 s. A structural check finds no unwrap and no opening outside the one part. Mutants: an opened text not registered; the clock that stops in sleep; the watch as a thread of `upmsd` only; no check at the use; a request repeated by UPMS |

**Before it is built:** a barrier that a restart interrupts must clear reliably. F-B23-10 records that this test still fails now and then. A watch that restarts the service on purpose makes that case more frequent, so it is repaired first.

## Limits

- The numbers of questions 1 and 2 are from small, partly artificial data, with no real collection of notes. They show no search quality and no size at 100,000 records.
- Question 6 is written from the text, two reviews and a reading of the code. Nothing of the watch is built or tried. The time of a restart is not measured.
- Every question but 2 and 3 needs new code. Until then W-56 and W-58 to W-60 are not met.

## What would reopen it

A real collection of Chinese notes in which searches across marks matter (1); a wrong hit that comes only from a rule of another language (2); a watch that ends the service in ordinary use, or a D3 reading of core §14.2 as a limit on presence (6).
