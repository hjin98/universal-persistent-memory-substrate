# D4 0.85 · Amendment 12, draft 4: nine questions and one line in the core

25 December 2026 · SSDP 7.2.1 · D4, evidence and, in question 8d only, one line of D3 · Written by Claude (AI, Opus 5.6), the new rules in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

Questions 2, 3 and 7 passed the review of draft 3. The others are repaired and need Codex's check.

**What you decide.** Each line is a vote of its own, in any order.

| No. | Question | Recommended | The price | Built? |
| --- | --- | --- | --- | --- |
| 1 | Some parts of Chinese words are not found. Store more, or say so? | Say so, and never answer "nothing found" in such a case | Less often a clear no; how often is not measured | The index yes, the answer no |
| 2 | Shall a search try all language rules, as it does now? | Yes | The time that a narrower search might save; not measured | Yes |
| 4 | You correct a note's language to Chinese. Shall short words in it be found? | Yes; clearly traditional notes still need three characters | If the key store is away, the correction can be refused; you send it again | No |
| 5 | Does the shortest view name the author of a checkpoint? | Yes, also where a checkpoint is only named as the start | Room on each such line | No |
| 6 | A restore first makes a safety copy of the present memory. May that step decide a change that was left open? | No | It can add ten minutes, and you may have to decide the change | No. Two tests fail on purpose |
| 8 a, b, e | Where do an overview and a task page start, and how is the start named? (You can leave out single points) | As it runs now, with one repair in b | An area without a checkpoint shows 7 days only. A checkpoint whose state cannot be read is only named | Yes, but for the repair |
| 8 c | How often is an agent warned of checkpoints that it cannot read? | On each page with content | About 23 tokens on each page | Yes |
| 8 d | What time does a page carry? **This also changes one line of the core** | The time of reading; none on a page that is out of date or was cut short | Such a page does not say how old it is | In part, not reviewed |
| 9 A | The key store or the second machine does not answer. What are you told about a change? | How far it came, as far as that is certain | New code; your data stay as they are | In part, with open findings |
| 9 B | The key store does not answer during a restore. Does the restore wait? | Yes, and it calls nothing lost for that cause | The service can stay closed without a promised end, and the wait counts toward the time target | Being built |

**Two texts that only complete your D-221.** They bind only with your yes, and you can refuse each alone:

| No. | What it says | The price | Built? |
| --- | --- | --- | --- |
| 3 | The extraction of file names, dates and the like carries number 2, with the rules of 1 | An old store is built anew once | Yes |
| 7 | "Removals go before saves": a save is what is written down | A save can wait without end while removals keep coming; work that has begun can still delay a removal | Yes |

"Built" means that code exists. This text accepts no code.

**Words used.** "Han" characters are Chinese characters. A "span" is one passage of a note, as the program divides it. An "analyzer" is the rule that takes text apart for the word index, "E1"; a "route" is one such way to a hit. "Trigrams" are groups of three characters. A "record" is one saved version of a note. A "checkpoint" is the saved state of a task. The "log" is the list of removals, corrections and restrictions, kept apart from the memory; a restore reads it. The "key store" holds the keys that open the sealed texts. The "core" is the architecture text, and "core question n" is a question of its draft 6, which is before you now.

**With the core's questions.** Each change here applies with the core rules in force. Core question 1 governs a cleaned text that still waits, 2 which surviving copies count, 3 waiting for optional copies, 4 the checks on keys during archive, pause and retry, 5 hidden records and the full warnings, even if you refuse 8c. Waiting for a required archive or service still counts toward any time target.

**Changed files:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§9.1, 9.2, 10.8, 11.1, 11.3, 12.2, 12.3, 14.2, 14.3, 14.4, 14.6 and reading R-24 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | new rows W-56 to W-59 and W-61 to W-68 in §4.10 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | its TE-02 (5) |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its §14.2 (6) |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | two rows of its §18 (9 A) |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` | its §§9.1 and 11.1, default g and W-47 (2, 7, 8) |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` (the core) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | **one line in §10.5.1, only with 8d** |

D4 and evidence are in force by D-209 with Amendments 1 to 10, the core by D-208. No file is edited. "Old" is the exact text, found once in the named file. Another choice than the recommended one needs a new draft, except "no change". W-60 stays unused: older texts give that number to another case.

**SERIOUS CHALLENGES, open until you decide:**
- **SC-P36R-01 (6):** D4 §14.2, as Amendment 8 words it, against the test U4 of the same amendment.
- **F-B29-01 (9 B):** D4 §14.4 step 3 treats an outage that passes like a row that can never be read.
- **Core §10.5.1 (8d):** it asks for an "as-of" on the root overview. A page without a time needs a word of the core.

## 1. Parts of Chinese words that are not found (F-B21-02)

**Today.** Chinese has no blanks between words. The Chinese analyzer indexes adjacent Han pairs within a span. With that route available and evaluated, a normalized run of two or more consecutive Han characters within one such span can be matched. A span boundary, another analyzer or an unchecked span can still limit the answer.

Two things can be missed although they stand in the note: characters mixed with a digit, a letter or a mark, if they begin or end inside a word ("成，然后" in "完成，然后部署"); and a single character ("部" in "部署"). The answer can then say that nothing was found.

| Choice | What it means for your data |
| --- | --- |
| **1. Store no more, and say it (recommended)** | The index stays as it is. The answer says "not evaluated", why, and how to ask better. **The price:** you get no clear no when a Chinese note that you may read leaves open a part of your search that matters. Missed pieces of 3 to 6 characters in the trial: 4 of 60 in shared notes, 124 of 812 in other Chinese notes, 131 of 2,844 in generated notes |
| 2. Also store trigrams, for notes in shared characters only | Misses 0, 124 and 131 of these. Helps little: none of the 41 generated notes was tagged "shared characters". The index of the test notes grows by 6 % |
| 3. The same for all Chinese notes | Misses none of these. Adding trigrams to every Chinese-analyzer span increased E1 size by 44% on the 45 fixed notes and 90% on the 41 generated phrase-bank notes. CPU for the 28 lookups rose 15% and 23% respectively. The tested benefit was for mixed fragments, including mixtures with letters, digits or marks. Single characters remain outside that fix. |

Choices 2 and 3 need the sentence of choice 1 too. For test notes filled up with blanks they made the index about 2.5 and 4.7 times as large and searches about 32 % and 67 % dearer. (Report P34R; small, partly artificial data.)

*Reason:* choice 1 makes the answer true without a larger index. How often "not evaluated" will appear was not measured.

Old (D4 §9.1):
> never as not found (core §5.9, T60).

New:
> never as not found (core §5.9, T60). **Parts of Chinese words.** For an eligible span using the Chinese analyzer, a lexical atom containing Han that is anything other than one normalized run of at least two Han characters, ignoring punctuation and spaces at its ends, can miss text that is present. If the atom has no confirmed match and can still affect the answer, treat it as unknown for that span, including under negation and when postings are pruned. Report the affected part as not evaluated for that atom. Keep confirmed hits and state absence only for a fully evaluated plan under §10.4. Use the existing analyzer for an atom without Han. Use `atom_not_representable` only for reader-eligible spans. Retain other coverage limits and disclose incomplete totals even when some hits survive. The answer adds: "Some Chinese fragments can be missed. Try two or more consecutive Chinese characters within one passage."

Evidence §4.10 adds:

> | W-56 | §§9.1, 10.4; D1 F-46 | Parts of Chinese words | One note "完成，然后部署", all tiers built, tagged by the real splitter and, on a copy, corrected to `zh-Hans`. Positive hits: "然后部署" and "部署。". Mixed or one-Han fragments: "成，然后", "成，" and "部" → not evaluated, with the added sentence, in data and text. Assert the two real span tags on separate copies. On the served path, test each mixed or one-Han fragment as one lexical atom and negate only those three unknown atoms for the negative refusal checks. With `回滚`, the positive plan states absence and `NOT 回滚` matches the note. Check the original byte ranges of both positive hits, excluding the trailing full stop from the Han range. Use `OR` for the known-hit and undecided-atom case, with a separate eligible possible match to show why the total is incomplete. Verify the actual postings skip and the delta separately. Compare the hidden-only fixture with absence at equal work, in both forms, and fail any hidden count or hint. A mutant that treats all negations as undecided must fail. Further mutants: a skipped span counted as evaluated; the rule for one of the two tags only |

## 2. A search tries all language rules (F-B21-01; passed)

**Today.** The program does not trust the language it guesses for a few words. It takes each search apart by the English rule, the Chinese rule and the rule for all other languages, and accepts a hit by any of them. D4 §9.1 names all three only for a search whose language is unknown.

| Choice | What it means for your data |
| --- | --- |
| **1. Write down what runs (recommended)** | Nothing changes. A note is found although its language, or that of the search, was guessed wrongly or corrected later |
| 2. Use only the rules of the guessed language | A search can miss a note, also in a correctly tagged note of mixed languages. "部署" in a note that you tagged English is found today and would not be. Needs new code |

*Reason:* choice 1 loses no hit. On my small data both ways gave the same 311 hits for 219 words; that shows equality for these words only. What a narrower search would save in time was not measured.

Old (D4 §9.1):
> A query is analyzed by the same version, in each language its text is tagged with;

New:
> A query is analyzed by the same version. Lexical query terms in served reads are analyzed under every pilot language's rule and the fallback, whatever language they are tagged with, and the routes are unioned. A check inside the program may name a language instead;

Old (Amendment 10, its new text of §9.1, which follows directly):
> a query whose language is `und` is analyzed under every pilot language's rule and the fallback, one that is `zh` with script `Hani` under the Chinese rule and the fallback, and the routes are unioned.

New:
> then a term is analyzed under that language's rule, under all rules for `und`, and under the Chinese rule and the fallback for `zh` with script `Hani`. How a stored span is taken apart depends on the span's own tag alone. Each exact hit cites a place verified under the versioned analyzer, which can fold or stem words.

Evidence §4.10 adds:

> | W-57 | §9.1 | The rules of a search | A note "部署" whose tag the owner corrected to `en`, one tagged `zh-Hans`, and one tagged `ko` that holds "部署完成"; a search whose words the real splitter tags `zh`/`Hani` → "部署" gives the first two at their exact bytes, "部署完成" gives the third. Mutant: the search uses only the rules of its own tag |

## 3. The number of the extraction (F-B21-03; passed)

**Today.** The program also stores file names, links, issue numbers, dates, quantities and code names. D4 calls this "version 1". D-221 asks that this store is built anew with the new Chinese rule. That happens only if its number changes, so the program now says "2". The rules are the same.

| Choice | What it means for your data |
| --- | --- |
| **1. The number is 2 (recommended)** | Matches the program. An old store is built anew once |
| 2. The number stays 1 and a second number decides about building anew | The same effect, with one more thing to store and to test |

*Reason:* choice 1 is the simpler one.

Old (D4):
> ### 9.1 Analyzer, version 1 (Contract: the specification is versioned and stable; changing it creates analyzer version 2)

New:
> ### 9.1 Analyzer, version 2 (Contract: the specification is versioned and stable. Changes to the versioned analyzer rules create a new analyzer identity. Version 2 is version 1 with the rule of D-221 for `zh` with script `Hani`)

Old (D4 §9.2):
> 4. **Rule-based E2 extraction, version 1**:

New:
> 4. **Rule-based E2 extraction, version 2** (the rules of version 1; the number changed once, so that E2 is rebuilt with analyzer version 2, D-221; from now on it changes only with the extraction's own rules):

Old (D4 §14.6, processors):
> E0, E1 (analyzer version 1 runs no processor, §9.1)

New:
> E0, E1 (analyzer version 2 runs no processor, §9.1)

Old (D4 §24, R-24):
> E1 under analyzer version 1, rule-based E2

New:
> E1 under analyzer version 2, rule-based E2

W-46 tests the number and the planned rebuild already. It is no trial of a real upgrade.

## 4. A note corrected to Chinese (F-B21-04, F-B29-06)

**Today.** A note can be saved before its language is known. Its script is then stored as "unknown". If you correct the language to Chinese and the characters are the shared kind, the script stays "unknown", and the program does not use the Chinese rule. "部署" is not found; the answer says "not evaluated". If the key store is away at that moment, this can happen to any Chinese note, and nothing repairs it by itself.

| Choice | What it means for your data |
| --- | --- |
| **1. Find out the script when you correct (recommended)** | "部署" is found, as in other notes in shared or simplified characters. A script that is recorded as simplified or traditional stays, and so does any script if the text is lost. **The price:** if the text cannot be read just now, the correction is refused, nothing changes, and you send it again |
| 2. Leave it (no change) | You have to correct the tag to `zh-Hans` instead, and have to know that |

*Reason:* your correction then does what you expect, and a short outage leaves no wrong mark. It works for notes and messages; additions to a note cannot be corrected in this way, and that stays.

Old (D4 §12.3):
> in place of a detection confidence, and history shows both.

New:
> in place of a detection confidence, and history shows both. On correction to bare `zh`, retain a recorded `Hans` or `Hant`. Otherwise, for available text with Han, use `Hans` or `Hant` when the versioned classifier distinguishes the form, and `Hani` when it does not. For text with no Han, or a payload established to be unavailable, retain the recorded script and report any applicable coverage limit. If a retryable read failure prevents classification, refuse before logging the correction and allow the same request to be retried. A later successful retry starts one generation.

Evidence §4.10 adds:

> | W-58 | §§9.1, 12.3 | A correction to `zh` | Spans stored as `und`/`Zyyy`: "部署", "网络部署", "後續部署", "2026"; and "部署" stored with script `Hant`; the last three each in a scope of its own. Correct each to `zh` → `Hani`, `Hans`, `Hant`, `Zyyy`, `Hant`. After the rebuild "部署" finds the first two, and coverage names, scope by scope, the third and the fifth as not evaluated. A repeated request and a late result of the earlier generation (Q4-5) leave the corrected script. In addition to the stated copies, keep a recorded `Hant` when the available bytes would otherwise classify as `Hans`. On another copy fail only the key-store read of a `Zyyy` Han span. Assert unchanged tag, generation and log. Restore access and retry the same request. Assert `Hani`, one new generation, and the exact hit after rebuild. A permanent missing-payload control keeps its recorded script and its unavailable coverage. Mutants: `Zyyy` kept for the first; `Hant` replaced by `Hani`; the outage stored as a final `Zyyy` |

## 5. The author in the shortest view of a checkpoint (F-P36-04)

**Today.** If a page has little room, a checkpoint is shown in its shortest form, without its author. By Amendment 10, continuing a task can start from a colleague's checkpoint. The overview also names a checkpoint as its start, in a line of its own. D4 §10.8 asks for the author in neither place.

| Choice | What it means for your data |
| --- | --- |
| **1. Name the author of a checkpoint in both places (recommended)** | An agent sees at once whose state it goes on from. **The price:** The author takes room on each line that needs it, including both lines when the starting and leading checkpoints are shown together. |
| 2. Name the author on every line of the shortest view | Room on every line, so fewer lines fit a page. Some lines name the author already (D4 §11.1), and that stays in every case |
| 3. Leave the author out and say so in TE-02 | Nothing changes. The author is seen one step further, in the longer view |

*Reason:* only at a checkpoint does the missing name mislead the work that follows.

Old (D4 §10.8):
> and the 25%/75% split applies at either layer.

New:
> and the 25%/75% split applies at either layer. At `index`, a checkpoint row and any line naming a checkpoint as the start include that checkpoint’s recorded author, including on a payload-unavailable locator. The attribution rules for other lines still apply.

Old (Amendment 4, TE-02):
> A shorter form keeps the same marks.

New:
> A shorter form retains every applicable kind, status, interpretation and attribution mark required by the governing text. W-59 distinguishes A’s start marker from B’s checkpoint line and includes a copy where A appears only as the start. Assert the marks in both forms through recovery to `index`.

Evidence §4.10 adds:

> | W-59 | §§10.8, 11.1; TE-02 | The author at `index` | Two checkpoints A and B of one task by two authors, as in W-48. `get_context` with the task and `detail=index` → B's line with B's author; `get_overview` with `detail=index` → the start marker with A's author, apart from B's line with B's author; on a copy A appears only as the start. The same after the answer to a bound at which the leading `excerpt` does not fit has offered `index` and the caller follows it (Amendment 2). Each in the data and in the text, and with the payload of the checkpoint unavailable. Every line that §11.1 gives an author keeps it. A hidden checkpoint gives no author (W-47). Mutants: the author only at `excerpt`; A's author on B; the start marker without its author |

## 6. The safety copy before a restore (SC-P36R-01, F-B27-01)

**Today.** You restore an older archive over your present memory, and the service is stopped. `upms restore` first writes a safety archive of the present memory (D4 §14.4 step 1). To do so it starts that memory for a short time.

The log can hold an open change: it was asked for, and the service ended before its result was recorded there. A normal start decides such a change: it is carried out if it is still allowed, or voided. The short start does the same. But the ratified test U4 expects that it decides nothing. Both cannot hold.

| Choice | What it means for your data |
| --- | --- |
| **1. The short start decides nothing (recommended)** | The restore then uses what is recorded about the change, if anything is. Only if nothing is, the area concerned stays closed until you say "set aside" or "do it anew". If you give the restore up before the memories are exchanged, the next normal start decides as always. **The price** is that possible question, new code and the wait below |
| 2. The short start decides | No question for you about it, and less code. But the command settles an old request in the memory that you are about to replace. U4 gets another expectation |

**The wait.** The default log-prefix wait can add ten minutes to the rest of the archive and restore work. If an operation in the prefix is deliberately left undecided, the otherwise successful archive waits to expiry and lists it as undecided. The wait counts against any restore time target. With the ordinary-start option, the old request may be committed or voided before the replacement, and replay follows that recorded result.

*Reason:* a command that replaces a memory should not also settle old requests in it. D4 §14.2 already says: "Restore decides unresolved entries by §14.4's rule instead."

Old (Amendment 8, its new text of D4 §14.2):
> and the rules above, against the state at that start.

New:
> and the rules above, against the state at that start. A start solely to take the required pre-restore safety archive is non-serving. It may verify and copy existing log evidence and record the archive under §§14.1–14.5. It does not execute, void, disposition or newly decide any pre-existing operation that lacks a decision, directly, in the background or while configuring or recording the archive. Preserve any recorded outcome and decision. Replay decides from the evidence under §14.4. Only an entry with neither usable outcome nor decision is left for the owner under that rule. If restore is abandoned before cutover, the next ordinary admitted start follows §14.2.

U4 keeps its words. Evidence §4.10 adds:

> | W-61 | §§14.2, 14.4, 14.5; U4 | The start that only archives | `upms restore` over a stopped instance with one entry that has no decision. Force the temporary-target and archive-recording paths. Inspect canonical effects and both log and verified manifest by identity before replay. With no outcome or decision, require `undecided` and the exact position, then `restore_unresolved` and refusal in that scope after replay. With a pre-existing outcome and no decision, require it in the archive and require replay to use it once. On a fresh copy abandon before cutover and require one ordinary resolution. Use a controlled clock for a frozen-prefix check at expiry. Keep U4’s independent donor, purge and admission checks. Mutants: the start decides the entry; a later logged write of that start decides it |

## 7. What counts as a save (passed)

**Today.** You decided that removals always go before saves (D-221, default g). The text does not say what a save is.

| Choice | What it means for your data |
| --- | --- |
| **1. What is written down (recommended)** | Captures, checkpoints and coordination saves, including fresh key offers and closes, yield before they start committing. Removal work already admitted can finish its changed-set preview. Ordinary session open, non-barrier settings and standalone preview are outside this save rule. **The price:** A save can wait without end during sustained removals, and work already committing can delay a removal. |
| 2. Everything that writes | While removals keep coming, an agent could not even open a session. The preview that belongs to a removal would wait for that same removal |

"Captures" are notes, messages and files; "coordination saves" are obligations and decisions, and a "key offer" is the program's first proposal of a name for one.

*Reason:* it protects removals from the long and frequent work and blocks nothing that a removal needs.

Old (Amendment 10, default g):
> Today the program lets a save go first after 60 s; that exception goes |

New:
> Today the program lets a save go first after 60 s; that exception goes. In default g, saves are capture and coordination writes, including new coordination key offers. |

Evidence §4.10 adds:

> | W-62 | §16; W-55 | What gives way | The trajectory of W-55 with a note, a coordination record, a close and a fresh key offer waiting beside two removals → both removals commit before all four, by commit position. A removal whose confirmation has to make a changed preview, with a second removal waiting → it makes the preview and ends. Mutants: a fresh key offer goes first; the preview inside a confirmation waits for a removal |

## 8. What an overview says about itself

The overview shows the state of the memory and the changes since a starting checkpoint. `get_context` is the page with which an agent begins or continues a task. **Three votes:** a, b and e together, where you can leave out single points; c; d.

| | Today, as built | Recommended | The other way, and the price |
| --- | --- | --- | --- |
| a. Where does the overview of one area start? | At your last checkpoint in that area | The same; without one, the last 7 days | At your last one in any area. **Price of the recommendation:** the 7 days can show less than a start from an older checkpoint elsewhere |
| b. What does `get_context` begin with if no task is named? | With the task you saved last, if it is still open; it also searches for its objective | The same, whoever wrote the task's latest checkpoint. New: if its state cannot be read, the task does not count as open | With no checkpoint, like the overview. The agent then has to ask for the task. **Price of the recommendation:** in that case the page only names it |
| e. How does `get_context` name its starting checkpoint? | In the content of the page. A second, coded field was taken out | The same, in data and text | Put the field back: about 65 tokens on each page in one test. **Price of the recommendation:** a program outside that reads the field would miss it; how many do is not known |
| c. How often does an agent get the line "a newer checkpoint that you cannot read may exist"? | On each page with content | The same | Once in a whole answer. A reader of page 2 alone is not warned. **Price of the recommendation:** about 23 tokens on each page |
| d. What time does a page carry? | The merged program: the time of reading; on an out-of-date page the time of the newest change it shows. A newer piece, not reviewed: nearly as recommended | The time of reading, and none if the page is out of date or was cut short by the deadline | As in the merged program. The time can then promise more than the page holds. **Price of the recommendation:** such a page does not say how old it is; it says that it is out of date or cut short, and its position if known |

*Reason:* apart from the repair in b, a, b, c and e write down what works. On d: a clock that is set back, or a cut in the middle, made the old time wrong (F-B28-03).

**8c and core question 5.** The text of c holds both answers. *Core question 5 not adopted:* its first sentence. *Core question 5 adopted:* also its second; the warning then gets a second sentence and stands on empty pages. The core brings that itself, even if you refuse 8c.

a. Old (Amendment 10, §11.1):
> since the watermark of that task's checkpoint by §12.2 instead),

New:
> since the watermark of that task's checkpoint by §12.2 instead. L1 selects among such checkpoints in the shown scope. If there is none, the seven-day fallback applies in that scope.),

b. Old (D4 §10.8):
> nothing is silently dropped (O3; §24 reading R-9) |

New:
> nothing is silently dropped (O3; §24 reading R-9). Without `task_ref`, `get_context` uses the L0 overview start. For that start’s task, select its latest readable, unsuppressed checkpoint by any author under §12.2. Lead with it and search its objective only if that selected checkpoint is established open. An unavailable checkpoint may keep its permitted locator. Explicit task continuation follows §12.2, including a readable closing checkpoint. |

e. Old (D4 §12.2):
> the checkpoint plus changes since it (core §10.2).

New:
> the checkpoint plus changes since it (core §10.2). `get_context` names the actual starting checkpoint in the projected content, in data and text. If its payload is unavailable, use an authorized locator. The operation may omit `checkpoint_watermark`.

c. Old (D4 §11.1):
> The L0 coverage line always includes:

New:
> Each content-bearing overview or context page carries the fixed agent checkpoint warning once in data and once in text. If core question 5 is ratified, apply its full notice and placement rule, including empty pages, direct coordination answers and the bare recovery reply. The L0 coverage line always includes:

Old (Amendment 10, §11.1):
> an agent session gets once, with or without an open task, the line

New:
> an agent session gets, with or without an open task, the line

Old (Amendment 10, W-47):
> the agent session gets the warning exactly once.

New:
> the agent session gets the warning exactly once on each page with content, in the data and in the text.

d. Old (D4 §11.3):
> and no current consistency token (core §10.5.3, T46, T56).

New:
> and no current consistency token (core §10.5.3, T46, T56). `as_of` is the observed UTC read time of a current view. It asserts neither commit order nor historical completeness. It is null for a stale or deadline-cut view. Report the opaque position if established, and retain coverage and restore-gap notices. A completed page with more rows to follow may still be current.

### One line in the core (D3), only with 8d

**8d changes the architecture text by this one line.** The core asks for an "as-of" on the root overview and does not say what stands there if the view is not current. Your yes to 8d is a yes to this line and to the D4 text above; your no leaves both as they are. Neither can be taken alone. No question of the core's draft 6 touches the line.

d. Old (Core §10.5.1, row "L0 root hub"):
> glossary pointer (§5.8); coverage and as-of |

New:
> glossary pointer (§5.8); coverage and as-of position when established, with read time for a current view |

Evidence §4.10 adds (W-63 for a, b and e, only the points that you take; W-64 for c; W-65 for d and the core's line):

> | W-63 | §§10.8, 11.1, 12.2 | The start and its name | (a) The reader has checkpoints in two scopes, the later one in the second → L1 of the first starts at the one there, L0 at the later one, L1 of a third scope at 7 days. (b) `get_context` without a task → the start of L0, and first the latest readable checkpoint of that task, also by another author, with hits for its objective. Add a latest readable close over an older open checkpoint. Require neither a promoted checkpoint nor a search of the older objective in taskless context. Require the close in explicit continuation. On separate copies make the latest checkpoint hidden, suppressed, and payload-unavailable. Compare checkpoint selection for hidden and suppressed copies with absence at equal work. Require no open lead or objective when the selected checkpoint’s status cannot be read. (e) Each `get_context` with a start names it in data and text, by a locator if its payload is unavailable. Test 8a and 8e separately. Mutants: L1 starts at the later one; a closed one leads; the name left out |
> | W-64 | §11.1; W-47 | The warning | Keep the existing W-47 checks for an agent with no open task. W-64 checks initial, continuation, source, deadline-cut and no-open-task pages, the owner control, and the recovery-only result when no lawful page fits. It retains W-47’s separate hidden-checkpoint checks. With core question 5 adopted: its full notice at its places. Mutants: first page only; data only |
> | W-65 | §11.3; core §10.5.1 | The time of a page | At the outgoing L0, L1 and context data and text, test current, stale, pre-snapshot, post-snapshot and final-packing expiry separately. Check the UTC observation on a current page across a backward clock step and an in-flight commit. Assert null and no current consistency token on stale or deadline-cut pages, position unavailable before a cut is established, and the actual opaque position after it. Add a current paged result with continuation and a current restored snapshot whose historical gap is still disclosed. A mutant that uses a commit timestamp or keeps the time at final-packing expiry fails. |

## 9. The key store or the second machine does not answer (F-B29-01, F-P37R2-02 and -04)

**Today.** The key store can be out of reach for a while. Reading is then refused, and removals still take effect (D4 §15). The text does not say what you are told about a change that is half done. And it lets a restore treat an entry that it cannot read just now as if it could never be read: the area is closed, or you are told that a text is lost.

### 9 A. What you are told about a change

| The key store fails | The answer | What you do |
| --- | --- | --- |
| before your change is in the log | "Not available", and no more. The change has no effect and is not waiting | Send it again |
| after that, before the log holds the decision | "Pending", with the number of the request; also the result, if it is certain and you may know it. This is no confirmation | Send the same request again. It is not carried out twice |
| when it is decided, and only the stored answer cannot be opened | The recorded result, and that the details cannot be read now | Ask later for the details |
| when a deletion is in force and nothing affected is still being sent, and only its receipt cannot be written | The number of the deletion, its state, and that the receipt is missing | Nothing |
| when a deletion is saved, but something affected may still be on its way out | That the deadline was missed. Not confirmed; the block on the text stays | Send the same request again |

If the second machine, which holds a copy of the memory, blocks a change, you are told "second machine not available", and "pending" by the same rule. If it fails only after your change is safely saved there, the log can still finish the change.

| Choice | What it means for your data |
| --- | --- |
| **1. Say how far it came (recommended)** | You know whether to repeat a request. **The price:** new code |
| 2. As now (no change) | The text leaves open what you are told |

*Reason:* a refused change and a pending one need different steps from you.

i. Old (D4 §14.2):
> until the operation is resolved, and the stored result after.

New:
> until the operation is resolved, and the stored result after.
>
> **Outage of the key store.** If a key-store outage blocks a previously unlogged change before an authenticated operation entry exists in either log copy, return `payload_unavailable{reason:kms}`. There is no canonical effect or pending operation for that change. For an authenticated logged request whose durable decision the outage prevents, add `pending:true` and `request_id`. Include the canonical `outcome` only when independently established and authorized for this caller. As with an undecided request during a log-copy outage, this reply is not an acknowledgement. Retry with the same ID and logical arguments under §6.2.
>
> If the decision is already durable and only the result is unreadable, return the authorized recorded outcome with the unavailable-result reason and without log `pending`. Complete a decision from sufficient durable evidence even when a full result cannot be opened. If a deletion is in force, its required decision is durable and its fence is clear, failure to seal its receipt returns the authorized `deletion_id` and `status` and says the receipt is unavailable. If the fence misses its deadline, return `barrier_deadline_failed` under §13.2. Preserve the original deadline, restrictions and purge obligations.

ii. Old (Amendment 9, A2, §18):
> so the same request may be sent again |

New:
> so the same request may be sent again. This rule of the language identifier stands by itself. Also a change during a key-store outage, by the separate cases of §14.2; its refusal before the log entry is not stored as its result either |

iii. Old (D4 §14.3):
> The profile binds the two services to separate endpoints

New:
> If the data replica blocks a change, return `replica_unavailable`. Add `pending:true` and the request ID only for an authenticated operation entry still awaiting a durable decision because of this fault. Add the authorized canonical outcome only if established. Apply the existing capture, release, log-copy and post-restore admission rules to their own cases.
>
> The profile binds the two services to separate endpoints

Old (Amendment 9, A9, §18):
> (§8.2, §14.3). Also, after a restore

New:
> (§8.2, §14.3). Also a change that the data replica blocks, by the cases of §14.3; its refusal before the log entry is not stored as its result. Also, after a restore

Evidence §4.10 adds (W-66 for i and ii, W-67 for iii):

> | W-66 | §§6.2, 13.2, 14.2, 15, 18; KMS-1 | A change while the key store is out | `correct`, `redact`, `set_session_grant` and `delete_confirm`, with the outage before the entry, between entry and commit, between commit and decision, and after the decision. Cross the cuts on fresh copies with independently checked log copies, canonical rows and fence state. Include uncommitted, committed and void outcomes, a committed deletion with its fence held, and a clear fence with only receipt sealing failed. Retry under the same authorized binding, with wrong arguments and a caller no longer authorized as controls. Check one operation and one effect where committed and no effect for void. Attempt a new release after the restrictive commit and require refusal of the affected text. Hold a prior send right and require no acknowledgement while it blocks the fence under §13.2. Mutants: `pending` left out; `pending` before the entry; an `outcome` before the commit; the refusal before the entry stored as the result |
> | W-67 | §§14.2, 14.3, 18; W-39 | A change while the data replica is out | With the log copy and key store healthy, take the data replica down before append and after append but before confirmed canonical durability. Derive the phase from authenticated entry, canonical outcome and durable decision separately. At the post-commit cut, distinguish already proved replica durability, where the decision can finish on the healthy log, from a required replica confirmation that is still unavailable. Keep capture and W-39 without pending and exercise the log-copy-only control with recall still served. Retry to one effect. Mutants that always emit pending, omit the request ID, or wait for the data replica when only the independent log decision remains must fail. |

### 9 B. What a restore does

| Choice | What it means for your data |
| --- | --- |
| **1. The restore waits (recommended)** | It stops at that step, says so, and goes on there when the key store answers. The outage alone closes no area and calls no text lost. A text that is truly lost is still reported as lost |
| 2. As now (no change) | No wait of this kind, with the risks named below |

**The price and the way out.** There is no promised end to the pause. Service can stay closed indefinitely, and the whole wait counts toward the four-hour target after loss of a replica-protected site. Repair the dependency and retry, or abandon this restore and start a new authorized attempt that meets the same proof, deletion and admission rules. Continuing under the old wording can fail or open with containment or a premature report of loss. A pause may be recorded as a diagnostic.

If the key store fails while you order a change "anew" after opening, only the area concerned can be held up.

*Reason:* a passing fault should leave no lasting wrong statement.

iv. Old (D4 §14.4 step 3):
> or cannot be read contains the scope.

New:
> or cannot be read for another cause than a key-store outage contains the scope (outage rule below).

Old (D4 §14.4 step 3):
> If the replacement text of a correction or redaction can no longer be recovered, `--reissue` is refused with `payload_unavailable{reason: reissue_replacement_lost}` and changes nothing:

New:
> If key-store unavailability blocks `--reissue` before disposition, leave the original entry unresolved and its scope contained. After a durable disposition, keep it and resume the new request with its preallocated identity and ordinary validations and fences. Report both phases. Return `reissue_replacement_lost` only when no usable replacement survives and that loss is established under the copy and proof rules in force. `--reissue` is then refused with `payload_unavailable{reason: reissue_replacement_lost}` and changes nothing:

Old (D4 §14.4 step 3):
> An entry that authenticates but cannot be applied keeps its scope closed.

New:
> An entry that authenticates but cannot be applied for another cause than a key-store outage keeps its scope closed. **Outage rule.** At any replay step blocked by a typed key-store outage, keep the instance closed to serving and report the paused step and cause. Retry the same logical step after repair, preserving any durable effects and positions. The outage alone establishes neither containment nor missing or lost content. Preserve the existing containment, refusal and proved-loss rules for conflicting, damaged, unauthentic or genuinely missing evidence. Purge originals covered by the applied log and establish their barriers before serving.

Evidence §4.10 adds:

> | W-68 | §14.4; W-38, U4 | A restore while the key store is out | Use a surviving sole replacement and independently gate receipt read, apply, post-commit/pre-advance, and reissue before and after disposition. While the outage persists, no serving from the paused restore, and the failed step adds no containment, lost reference or terminal decision solely for that cause. Resume with the same restore or request identity and compare per-entry results, effective fences and bytes with a healthy control. Keep a genuine loss control with every eligible copy absent, a conflicting row and an unauthentic entry. A reissue outage in one scope leaves unrelated lawful service available. |

## Contradictions, named

| Between | What this text does |
| --- | --- |
| Amendment 8 §14.2 and its test U4 (6) | Makes one exception; U4 stays |
| D4 §14.4 step 3 and the truth after a passing outage (9 B) | Narrows three clauses to lasting causes |
| D4 §6.2 stores the first result of a change, an error too; "send it again" (9 A) | A refusal before the log entry is not stored. Codex's cases do not name this; the clauses in ii and iii are mine |
| Amendment 10 §11.1, the start "for any task and in any session" (8a) | Narrows it for the overview of one area |
| Amendment 10 §11.1 and W-47, the warning "once" (8c) | Once on each page; changes both |
| Core §10.5.1, "as-of" (8d) | **Changes the core by one line** |

I found no contradiction with D1 or D2. Question 1 repairs a breach of D1 F-46 in the program.

## What is not here

- Keys or opened texts held for more than a minute: core question 4. F-A12-01 to -04, F-B23-01 and -05 stay open.
- What must follow a yes to a core question. F-B28-01 and -02 need a decision of their own.
- Whether a cleaned text comes back from the safety archive (F-B11-05): the parked Amendment 11.
- Questions of newer reports, not reviewed (P37R3, P32R2).

## What is kept, for whom

**Scientific record: none material,** because these are rules for search, display, recovery and access; no meaning of D1 or method of D2 changes.

| No. | Kept and shown | Reader and routine question | Part of what you ordered? |
| --- | --- | --- | --- |
| 1 | "Not evaluated", its reason and the hint | You, an agent: "Is it really not there?" | Yes (core §17.2) |
| 3 | The number of the rules | The program: "Must this be built anew?" | Yes (D-221) |
| 4 | The script, old and new | You: "Did my correction take effect?" | Yes (core §17.2) |
| 5 | The author, already stored | An agent: "Whose state do I continue?" | Goes with the question |
| 6 | The open change, in the archive's list and, if still open, the restore's | You: "What must I decide?" | Yes (D4 §14.4) |
| 8 | The start, the time, the warning | An agent: "How current and complete is this?" | Yes (core §17.2, D-221) |
| 9 | How far a change came; the paused step and its cause, perhaps kept as a diagnostic | You, an agent: "Did it take effect? Send again?" | Corrections and deletions yes (core §17.2); else goes with the question |

2 and 7 keep nothing new. "Goes with the question" means: it binds only if you say yes. A review cannot accept it for you.

## Limits

- I ran no product test and measured nothing. The numbers say nothing about 100,000 records.
- New code is needed for 1, 4, 5, 6 and parts of 8b, 8d and 9; W-56, W-58, W-59, W-61, W-63 and W-65 to W-68 are not met until then. No row was run in this form. F-B29-01 to -06 stay open in the built part of 9.
- For the tests of the passed questions (F-A12B-13): W-57 also asserts the real query tag, all three byte ranges and the hits that only the "any rule" reading gives; W-46 exercises both rebuilds through dispatch; T142 asserts the literal `2`; W-62 confirms the fresh preview on a separate copy and that each save later commits once.
- **Not Codex's words:** in 9 A all of ii, the A9 row in iii; in 9 B "for another cause than a key-store outage" (twice) and "`--reissue` is then refused with"; in 8c the changes to Amendment 10; the fixtures and the mutants after Codex's sentences in the evidence rows.

## What would reopen it

A real collection of Chinese notes in which searches across marks matter (1); a wrong hit that comes only from a rule of another language (2); an outage that keeps a restore closed although nothing is wrong with its texts (9 B).

## Change map: draft 3 to draft 4

| Finding | Where it went |
| --- | --- |
| F-A12B-01, -02 | 1, W-56 |
| -03 | 4, W-58 |
| -04 | 5 (one rule for §10.8 in place of two table cells), TE-02, W-59 |
| -05, -06 | 6, W-61 |
| -07 | 8b, 8c, W-63, W-64 |
| -08 | 8d, W-65; the line in the core is new |
| -09, -10 | 9 A, W-66, W-67; §14.3 is new |
| -11, -12 | 9 B, W-68; two more clauses of §14.4 step 3 |
| -13 | 7, choice 1; Limits. D4 §9.2 is changed by question 3 |
| -14 | The votes; 8a (now in Amendment 10's text), 8e; "With the core's questions" |
| -15 (wish) | Not taken: one more choice. A shorter wait in §14.5 stays possible |

Rules and evidence rows of 2, 3 and 7: as in draft 3.

## Sources

Draft 3's list of sources stands; new are:

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_12_Draft_3_2026-12-25.md` | `f971f65c3ff36b5c018c0a392abda022878e1eb2e5e41e7ebc733fa728e1079d` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_2_2026-12-25.md` | `253a74d397b982a382b337fe19c47ea19e3b003777aed45dded04e0b8e47cbf8` |
