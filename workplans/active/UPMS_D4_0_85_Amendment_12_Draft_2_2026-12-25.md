# D4 0.85 · Amendment 12, draft 2: five questions

25 December 2026 · SSDP 7.2.1 · D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified.** Draft 1 (`c244aba2…`) was reviewed by Codex (GPT-6.2 Sol, `UPMS_D4_0_85_Amendment_12_Sol_Review_1_2026-12-25.md`): its questions 2 and 4 passed, 1, 3 and 5 needed other words, and 6 needs a decision about the architecture first. This draft takes the findings in (last section). An author cannot accept its own text.

**Changes, if the recommendations are taken:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§9.1, 10.8, 12.3, 14.6 and reading R-24 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | new rows W-56 to W-59 in §4.10 |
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

A "mark" is a comma, a full stop and the like. A "record" is one saved version of a note.

## 1. Parts of Chinese words that are not found (F-B21-02)

**Today.** Chinese has no blanks between words. The program stores the words that its dictionary knows, and every pair of neighbouring characters. So two or more Chinese characters in a row are always found. Two things can be missed although they stand in the note:

- characters mixed with a digit, a letter or a mark, if they begin or end inside a word: "成，然后" in "完成，然后部署";
- a single character: "部" in "部署".

The answer can then say that nothing was found. For notes tagged simplified Chinese this was always so. For short notes in shared characters it is new with the rule of D-221: before, the first search found the note, and the second said "not evaluated".

| Choice | What it means for your data |
| --- | --- |
| **1. Store no more, and say it (recommended)** | The index stays as it is. If such a search does not find the text in a Chinese note, the answer says "not evaluated", why, and how to ask better. It never says "nothing found". The price: for such a search you never get a clear no while there are Chinese notes |
| 2. Also store every group of three characters, for notes in shared characters only | In the trial it found the tested pieces of three to six characters in these notes. Little is gained: the splitter put none of the 42 parts of 41 made-up Chinese notes under "shared characters", so nothing changes for them. The index of the test notes grows by 6 % |
| 3. The same for all Chinese notes | In the trial it found the tested pieces in all Chinese notes. The index grows by 44 % for the test notes and by 90 % for the ordinary sentences, and a search needs 15 to 23 % more computing time |

**Choices 2 and 3 need the sentence of choice 1 too.** A single character, and one character with a mark, would still be missed.

A fourth way is possible later and not proposed now: when the index cannot decide, open the notes concerned and look into the text itself, up to a time limit. It would give a clear answer more often, costs time for each such search, and can still end without an answer.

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

A "piece" is every different run of characters that can be cut out of one part of a note, not a likely search. Notes long enough to be stored in several parts were left out. All missed pieces hold a mark, a digit, a blank or a letter; no piece of plain Chinese characters was missed. The order of the results is the same under choices 1 to 3 in all 28 searches on the two sets for which it was recorded. The "ordinary sentences" are the phrases of the study generator in this repository, written for tests. The repository holds no real Chinese notes. For notes filled up with blanks (a test file) choice 2 more than doubles the index and choice 3 makes it almost five times as large; the searches need about 32 % and 67 % more computing time.

*Reason:* pairs already find every search for plain Chinese words. The extra groups help only with fragments across a mark or a digit, and cost much for all notes. With choices 2 and 3 one place can also be reported twice, once by each rule, which has to be merged. No measurement here shows how often a person searches for such a fragment, nor how often "not evaluated" will stand in an answer.

Old (D4):
> Coverage reports a span whose language has no analyzer of its own as `degraded: n-gram only`, never as not found (core §5.9, T60).

New:
> Coverage reports a span whose language has no analyzer of its own as `degraded: n-gram only`, never as not found (core §5.9, T60). **Parts of Chinese words.** For a span under the Chinese rule that the reader may see, a lexical atom that contains a Han character and is anything other than one normalized run of at least two Han characters, ignoring marks and blanks at its ends, can miss text that is present. If such an atom has no confirmed match in the span and can still affect the answer, it is unknown for that span, under negation and when postings are pruned too, and the span is reported as not evaluated for that atom (`atom_not_representable`). Confirmed hits stay, and the answer says that its totals are incomplete. Absence is stated only for a fully evaluated plan (§10.4). The answer adds: "Some Chinese fragments can be missed. Try two or more consecutive Chinese characters within one passage." An atom without a Han character uses the existing analyzer, with its folding, stems and word limits. Every other limit of coverage stays.

The stored units stay the same, so the analyzer keeps its number and nothing is built anew. Evidence §4.10 adds:

> | W-56 | §§9.1, 10.4; D1 F-46 | Parts of Chinese words | One note "完成，然后部署", in separate copies: tagged by the real splitter, and corrected to `zh-Hans`; all tiers built. In each: "然后部署" and "部署。" → found at the exact bytes. "成，然后", "成，" and "部" → no hit, the span not evaluated for the atom, no absence, the added sentence, in the data and in the text. "回滚" → absence is stated. Each negated → the note is not served as a match because of an undecided atom. A query of one undecided and one found atom keeps its hit and says that the totals are incomplete. The same in a segment that its dictionary rules out, for which a control shows that it was skipped, and for a note still in the delta. A twin store in which the only such note is hidden from the reader → the same answer as without the note. Mutants: such a span counted as evaluated; the rule for `zh-Hans` only; for shared characters only; a pure run of two characters reported as not evaluated; the hidden note reported |

## 2. A search tries all language rules (F-B21-01)

**Today.** The program does not trust the language it guesses for a few words. It takes each search apart by the English rule, the Chinese rule and the rule for all other languages, and accepts a hit by any of them (I-203). D4 §9.1 names all three only for a search whose language is unknown.

| Choice | What it means for your data |
| --- | --- |
| **1. Write down what runs (recommended)** | Nothing changes. A note is found although its language, or that of the search, was guessed wrongly or corrected later. Every hit is a real place in the note, verified under the rule that found it |
| 2. Use only the rules of the guessed language | A search can miss a note whose tag differs. Example: "部署" in a note that you tagged English is found today and would not be. Needs new code |

**Measured:** on my small data both ways gave the same hits, 311 of 311 for 219 single words. There the tags of searches and notes agreed. That shows equality for these words only. A difference shows where a tag is wrong or corrected, and can show in a note of mixed languages; how often that is, and what a narrower search would save in time, was not measured.

Old (D4 §9.1, with Amendment 10):
> A query is analyzed by the same version, in each language its text is tagged with; a query whose language is `und` is analyzed under every pilot language's rule and the fallback, one that is `zh` with script `Hani` under the Chinese rule and the fallback, and the routes are unioned.

New:
> A query is analyzed by the same version. `search` and every other served read analyze each lexical term under every pilot language's rule and the fallback, whatever language it is tagged with, and union the routes. A check inside the program may name a language instead; then a term is analyzed under that language's rule, under all rules for `und`, and under the Chinese rule and the fallback for `zh` with script `Hani`. How a stored span is taken apart depends on the span's own tag alone. Each exact hit cites a place that was verified under the versioned analyzer, which can fold or stem words.

Evidence §4.10 adds:

> | W-57 | §9.1 | The rules of a search | A note "部署" whose tag the owner corrected to `en`, one tagged `zh-Hans`, and one tagged `ko` that holds "部署完成"; a search whose words the real splitter tags `zh`/`Hani` → "部署" gives the first two at their exact bytes, "部署完成" gives the third. Mutant: the search uses only the rules of its own tag |

## 3. The number of the extraction (F-B21-03)

**Today.** The program also stores file names, links, issue numbers, dates, quantities and code names. D4 calls this "version 1". D-221 asks that this store is built anew with the new Chinese rule. A store is built anew only if its number changes, so the program now says "2". The rules are the same.

| Choice | What it means for your data |
| --- | --- |
| **1. The number is 2 (recommended)** | Matches the program. An old store is built anew once |
| 2. The number stays 1 and a second number decides about building anew | The same effect, with one more thing to store and to test |

Old (D4):
> ### 9.1 Analyzer, version 1 (Contract: the specification is versioned and stable; changing it creates analyzer version 2)

New:
> ### 9.1 Analyzer, version 2 (Contract: the specification is versioned and stable; a change of its versioned rules creates a new analyzer identity. Version 2 is version 1 with the rule of D-221 for `zh` with script `Hani`)

Old (D4):
> 4. **Rule-based E2 extraction, version 1**:

New:
> 4. **Rule-based E2 extraction, version 2** (the rules of version 1; the number changed once, so that E2 is rebuilt with analyzer version 2, D-221; from now on it changes only with the extraction's own rules):

Two more places in D4 name the number (§14.6, processors; reading R-24).

Old (D4):
> E0, E1 (analyzer version 1 runs no processor, §9.1)

New:
> E0, E1 (analyzer version 2 runs no processor, §9.1)

Old (D4):
> E1 under analyzer version 1, rule-based E2

New:
> E1 under analyzer version 2, rule-based E2

W-46 tests the number and the planned rebuild already. It is no trial of a real upgrade.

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
> The correction is a control that replaces the span's detected tag, with the corrector as its source in place of a detection confidence, and history shows both. The tag `zh` names no script. The Chinese rule applies when a span has Han characters and their form is unclear: the script is then `Hans` or `Hant` if it is recorded so or the span's Han characters tell it; else it is `Hani` if the span has a Han character. If the text cannot be opened, or has no Han character, the recorded script stays.

Evidence §4.10 adds:

> | W-58 | §§9.1, 12.3 | A correction to `zh` | Spans stored as `und`/`Zyyy`: "部署", "网络部署", "後續部署", "2026"; and "部署" stored with script `Hant`; the last three each in a scope of its own. Correct each to `zh` → `Hani`, `Hans`, `Hant`, `Zyyy`, `Hant`. After the rebuild "部署" finds the first two, and coverage names, scope by scope, the third and the fifth as not evaluated. A repeated request and a late result of the earlier generation (Q4-5) leave the corrected script. On a copy whose payload is unavailable the script stays. Mutants: `Zyyy` kept for the first; `Hant` replaced by `Hani` |

## 5. The author in the shortest view of a checkpoint (F-P36-04)

**Today.** If a page has little room, `get_context` shows a checkpoint in its shortest form: kind, status and headings. It does not say who wrote it. By Amendment 10, continuing a task can start from a colleague's checkpoint. The test TE-02 asks that a shorter form keeps the marks "where they apply"; D4 §10.8 does not name the author.

| Choice | What it means for your data |
| --- | --- |
| **1. Name the author of a checkpoint there (recommended)** | An agent sees at once that it goes on from another's state. It costs one short field on one line |
| 2. Name the author on every line of the shortest view | The same field on each line of the overview, so fewer lines fit a page. Some of these lines name the author already, because D4 §11.1 asks for it, and that stays in every case |
| 3. Leave the author out and say so in TE-02 | Nothing changes. The author is seen one step further, in the longer view |

Old (D4):
> Hub line titles with handles; the checkpoint's section headings; retrieval hits as

New:
> Hub line titles with handles; the checkpoint's author and section headings; retrieval hits as

Old (D4):
> Line titles with handles, status and counts | The projected lines

New:
> Line titles with handles, status and counts. A checkpoint shown at this layer includes its recorded author, also on a locator whose payload is unavailable; the attribution rules for other lines still apply | The projected lines

Old (Amendment 4, TE-02):
> A shorter form keeps the same marks.

New:
> A shorter form keeps all marks that D4 asks for in that form, for a checkpoint its author.

Evidence §4.10 adds:

> | W-59 | §§10.8, 11.1; TE-02 | The author at `index` | Two checkpoints A and B of one task by two authors, as in W-48. `get_context` with the task and `detail=index` → B with B's author; `get_overview` with `detail=index` → the reader's own A as the start with A's author, and the lines of the task as before. The same after the answer to a bound at which the leading `excerpt` does not fit has offered `index` and the caller follows it (Amendment 2). Each in the data and in the text, and with the payload of the checkpoint unavailable. Every line that §11.1 gives an author keeps it. A hidden checkpoint gives no author and changes nothing (W-47). Mutants: the author only at `excerpt`; A's author on B |

## The question left out: a key or an opened text held for more than a minute

Draft 1 proposed one watch that ends and restarts `upmsd`. Codex raised a **SERIOUS CHALLENGE to core 6.34 §14.2** (F-A12-01): the core promises 60 s without saying what holds while the computer cannot run, and no watch can make sure that it acts before a paused operation goes on. That is for the architecture (D3) and gets a text of its own, together with the other D3 questions. Until then nothing is claimed as met, and F-B23-01 and -05 stay open.

## Limits

- The numbers of questions 1 and 2 are from small, partly artificial data, with no real collection of notes. They show no search quality and no size at 100,000 records.
- Every question but 2 and 3 needs new code. Until then W-56, W-58 and W-59 are not met.

## What would reopen it

A real collection of Chinese notes in which searches across marks matter (1); a wrong hit that comes only from a rule of another language (2).

## Answers to the review of draft 1

| Finding | Answer |
| --- | --- |
| F-A12-01 to -04 | Question 6 is taken out and goes to D3; the findings go with it |
| F-A12-05 | Taken in: the replacement sentences stand in §9.1, limited to what the reader may see |
| F-A12-06 | Taken in: numbers and their limits corrected; W-56 with separate copies, a proven skip, negation, a hidden twin and the delta |
| F-A12-07, -09 | Taken in: words of §9.1 and §12.3; W-58 by scope and with Q4-5 |
| F-A12-08 | Taken in: §14.6 and R-24 name version 2 |
| F-A12-10 | Taken in: no weaker rule for other lines; W-59 by checkpoint, with the recovery to `index` |
