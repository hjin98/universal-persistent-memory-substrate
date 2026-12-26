# D4 0.85 · Amendment 12, draft 3: nine questions

25 December 2026 · SSDP 7.2.1 · D4 and evidence · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex reviews it, then you decide.

**State of the reviews.** Codex reviewed draft 1. Its questions 2 and 4 passed; 1, 3 and 5 did not. Draft 2 answered in my own words, and **I found no review of draft 2**. Here Codex's words stand in their place. Questions 6 to 9 are new and not reviewed in this form.

**Changes, if the recommendations are taken:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§9.1, 10.8, 11.1, 11.3, 12.2, 12.3, 14.2, 14.4, 14.6 and reading R-24 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | new rows W-56 to W-59 and W-61 to W-68 in §4.10 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | its text of TE-02 (question 5) |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its text of §14.2 (question 6) |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | its text of two rows of §18 (question 9) |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` | its texts of §§9.1 and 11.1, its default g and W-47 (questions 2, 7, 8) |

The specifications are in force by D-209, with Amendments 1 to 10. No file is edited. "Old" is the exact text, found once in the named file. Each question can be answered alone, in any order. The wording is that of the recommendation; another choice needs a new draft, except where "no change" is said. W-60 stays unused, because older texts give that number to another case.

| No. | Question | Recommended | Built? |
| --- | --- | --- | --- |
| 1 | Some parts of Chinese words are not found. Store more, or say so? | Say so, and never answer "nothing found" in such a case | The index yes, the answer no |
| 2 | Shall a search try all language rules, as it does now? | Yes | Yes |
| 3 | Which number does the extraction of file names, dates and the like carry? | 2, with the rules of 1 | Yes |
| 4 | You correct a note's language to Chinese. Shall short words in it be found? | Yes | No |
| 5 | Does the shortest view of a checkpoint name its author? | Yes | No |
| 6 | A restore first makes a safety copy of the present memory. May that step carry out a change that was left open? | No, the change stays open and you decide | No. Two tests fail on purpose |
| 7 | "Removals go before saves." What is a save? | What is written down: notes, messages, checkpoints, obligations, decisions | Yes |
| 8 | What does an overview say about its start, its time and its limits? Five small points | As in the table there | Four yes; the time only in a piece not yet reviewed |
| 9 | The key store does not answer for a while. What are you told, and what does a restore do? | How far your change came; the restore waits and calls nothing lost | The answer for the key store yes, with open findings; the rest is being built |

"Built" means that code exists. None of it is accepted by this text.

**Words used.** A "mark" is a comma, a full stop and the like. A "record" is one saved version of a note. A "checkpoint" is the saved state of a task. The "log" is the list of removals, corrections and restrictions, kept apart from the memory; a restore reads it. The "key store" holds the keys that open the sealed texts. "Core question 5" is question 5 of the core draft that is before you now.

**SERIOUS CHALLENGES, open until you decide:**
- **SC-P36R-01 (question 6):** D4 §14.2, as Amendment 8 words it, against the test U4 of the same amendment.
- **F-B29-01 (question 9):** D4 §14.4 step 3. Its words for a row that "cannot be read" also cover an outage that passes.

## 1. Parts of Chinese words that are not found (F-B21-02)

**Today.** Chinese has no blanks between words. The program stores the words that its dictionary knows, and every pair of neighbouring characters. So two or more Chinese characters in a row, within one passage, are found. Two things can be missed although they stand in the note:

- characters mixed with a digit, a letter or a mark, if they begin or end inside a word: "成，然后" in "完成，然后部署";
- a single character: "部" in "部署".

The answer can then say that nothing was found. For notes tagged simplified Chinese this was always so. For short notes in shared characters it is new with the rule of D-221; before it, the answer to such a search was a hit or "not evaluated".

| Choice | What it means for your data |
| --- | --- |
| **1. Store no more, and say it (recommended)** | The index stays as it is. The answer says "not evaluated", why, and how to ask better. The price: you get no clear no when a Chinese note that you may read leaves a part of your search open and that part matters for the answer |
| 2. Also store every group of three characters, for notes in shared characters only | Helps little: none of the 42 parts of 41 made-up Chinese notes was tagged "shared characters". The index of the test notes grows by 6 % |
| 3. The same for all Chinese notes | The index grows by 44 % for the test notes and by 90 % for the ordinary sentences. A search needs 15 to 23 % more computing time |

Choices 2 and 3 need the sentence of choice 1 too: a single character, and one character with a mark, would still be missed. They can also report one place twice, and how to merge that would have to be decided. A fourth way is possible later: look into the text itself, up to a time limit. It costs time and can still end without an answer.

**Measured** (report P34R; small, partly artificial data):

| Missed pieces of 3 to 6 characters | Choice 1 | Choice 2 | Choice 3 |
| --- | --- | --- | --- |
| Shared notes among 45 test notes | 4 of 60 | 0 of 60 | 0 of 60 |
| Other Chinese notes among them | 124 of 812 | 124 of 812 | 0 of 812 |
| 41 notes of ordinary sentences | 131 of 2,844 | 131 of 2,844 | 0 of 2,844 |

In Codex's words: "In these fixtures extra trigrams recovered the tested 3–6-character mixed fragments under the rules to which we added them. The trial excluded long multi-part spans and counted distinct substrings within each eligible span." For test notes filled up with blanks, choice 2 makes the index about 2.5 times and choice 3 about 4.7 times as large, and searches need about 32 % and 67 % more computing time.

*Reason:* the pairs find plain Chinese words. The groups help only with fragments across a mark or a digit. How often a person searches for one, and how often "not evaluated" will appear, was not measured.

Old (D4 §9.1):
> Coverage reports a span whose language has no analyzer of its own as `degraded: n-gram only`, never as not found (core §5.9, T60).

New:
> Coverage reports a span whose language has no analyzer of its own as `degraded: n-gram only`, never as not found (core §5.9, T60). **Parts of Chinese words.** For an eligible span using the Chinese analyzer, a lexical atom containing Han that is anything other than one normalized run of at least two Han characters, ignoring punctuation and spaces at its ends, can miss text that is present. If the atom has no confirmed match and can still affect the answer, treat it as unknown for that span, including under negation and when postings are pruned. Report the affected part as not evaluated for that atom. Keep confirmed hits and state absence only for a fully evaluated plan under §10.4. Use the existing analyzer for an atom without Han. Use `atom_not_representable` only for reader-eligible spans. Retain other coverage limits and disclose incomplete totals even when some hits survive. The answer adds: "Some Chinese fragments can be missed. Try two or more consecutive Chinese characters within one passage."

Evidence §4.10 adds:

> | W-56 | §§9.1, 10.4; D1 F-46 | Parts of Chinese words | One note "完成，然后部署", in separate copies: tagged by the real splitter, and corrected to `zh-Hans`; all tiers built. In each: "然后部署" and "部署。" → found at the exact bytes. "成，然后", "成，" and "部" → no hit, the span not evaluated for the atom, no absence, the added sentence, in the data and in the text. "回滚" → absence is stated. Each negated → the note is not served as a match because of an undecided atom. A query of one undecided and one found atom keeps its hit and says that the totals are incomplete. The same in a segment that its dictionary rules out, for which a control shows that it was skipped, and for a note still in the delta. A twin store in which the only such note is hidden from the reader → the same answer as without the note. Mutants: such a span counted as evaluated; the rule for `zh-Hans` only; for shared characters only; a pure run of two characters reported as not evaluated; the hidden note reported |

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

## 3. The number of the extraction (F-B21-03)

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

## 4. A note corrected to Chinese (F-B21-04; passed)

**Today.** A note can be saved before its language is known. Its script is then stored as "unknown". If you correct the language to Chinese and the characters are the shared kind, the script stays "unknown", and the program does not use the Chinese rule. "部署" is not found; the answer says "not evaluated".

| Choice | What it means for your data |
| --- | --- |
| **1. Store "Chinese, kind unknown" (recommended)** | The note is treated like every other short Chinese note. "部署" is found. One small change in the program |
| 2. Leave it (no change) | You have to correct the tag to `zh-Hans` instead, and have to know that |

*Reason:* your correction then does what you expect. It works for notes and messages; additions to a note cannot be corrected in this way, and that stays.

Old (D4 §12.3):
> The correction is a control that replaces the span's detected tag, with the corrector as its source in place of a detection confidence, and history shows both.

New:
> The correction is a control that replaces the span's detected tag, with the corrector as its source in place of a detection confidence, and history shows both. The tag `zh` names no script. The script is then `Hans` or `Hant` if it is recorded so or the span's Han characters tell it; else it is `Hani` if the span has a Han character. Apply the Chinese rule when a note has Han characters and their form is unclear. If the text cannot be opened, or has no Han character, the recorded script stays.

Evidence §4.10 adds:

> | W-58 | §§9.1, 12.3 | A correction to `zh` | Spans stored as `und`/`Zyyy`: "部署", "网络部署", "後續部署", "2026"; and "部署" stored with script `Hant`; the last three each in a scope of its own. Correct each to `zh` → `Hani`, `Hans`, `Hant`, `Zyyy`, `Hant`. After the rebuild "部署" finds the first two, and coverage names, scope by scope, the third and the fifth as not evaluated. A repeated request and a late result of the earlier generation (Q4-5) leave the corrected script. On a copy whose payload is unavailable the script stays. Mutants: `Zyyy` kept for the first; `Hant` replaced by `Hani` |

## 5. The author in the shortest view of a checkpoint (F-P36-04)

**Today.** If a page has little room, `get_context` shows a checkpoint in its shortest form: kind, status and headings. It does not say who wrote it. By Amendment 10, continuing a task can start from a colleague's checkpoint. D4 §10.8 does not name the author for this form.

| Choice | What it means for your data |
| --- | --- |
| **1. Name the author of a checkpoint there (recommended)** | An agent sees at once that it goes on from another's state. It costs one short field on one line |
| 2. Name the author on every line of the shortest view | The same field on each line, so fewer lines fit a page. Some lines name the author already (D4 §11.1), and that stays in every case |
| 3. Leave the author out and say so in TE-02 | Nothing changes. The author is seen one step further, in the longer view |

*Reason:* only at a checkpoint does the missing name mislead the work that follows.

Old (D4 §10.8):
> Hub line titles with handles; the checkpoint's section headings; retrieval hits as

New:
> Hub line titles with handles; the checkpoint's author and section headings; retrieval hits as

Old (D4 §10.8):
> Line titles with handles, status and counts | The projected lines

New:
> Line titles with handles, status and counts. A checkpoint shown at this layer includes its recorded author, including on a payload-unavailable locator. The attribution rules for other lines still apply. | The projected lines

Old (Amendment 4, TE-02):
> A shorter form keeps the same marks.

New:
> A shorter form keeps all marks required for that form.

Evidence §4.10 adds:

> | W-59 | §§10.8, 11.1; TE-02 | The author at `index` | Two checkpoints A and B of one task by two authors, as in W-48. `get_context` with the task and `detail=index` → B with B's author; `get_overview` with `detail=index` → the reader's own A as the start with A's author, and the lines of the task as before. The same after the answer to a bound at which the leading `excerpt` does not fit has offered `index` and the caller follows it (Amendment 2). Each in the data and in the text, and with the payload of the checkpoint unavailable. Every line that §11.1 gives an author keeps it. A hidden checkpoint gives no author (W-47). Mutants: the author only at `excerpt`; A's author on B |

## 6. The safety copy before a restore (SC-P36R-01, F-B27-01)

**Today.** You restore an older archive over your present memory, and the service is stopped. `upms restore` first writes a safety archive of the present memory (D4 §14.4 step 1). To do so it starts that memory for a short time.

The log can hold an open change: it was asked for, and the service ended before anyone recorded whether it was carried out. A normal start decides such a change, and carries it out if it is still allowed. The short start does the same. But the ratified test U4 expects that the change is still open after the restore. Both cannot hold.

| Choice | What it means for your data |
| --- | --- |
| **1. The short start leaves it open (recommended)** | After the restore the area concerned is closed until you say "set aside" or "do it anew" for each open change. If you give the restore up, the next normal start decides as always. **The price:** a question for you, new code, and up to 10 minutes of waiting, because D4 §14.5 lets the archive wait that long for a decision that cannot come here |
| 2. The short start decides | No question, less code. But the command carries out a change that was never confirmed to you, in the memory that you are about to replace, and the restore then repeats it. U4 gets another expectation |

*Reason:* a command that replaces a memory should not also carry out old requests in it. D4 §14.2 already says: "Restore decides unresolved entries by §14.4's rule instead."

Old (Amendment 8, its new text of D4 §14.2):
> The next start whose schema check passes applies (a) to (d) and the rules above, against the state at that start.

New:
> The next start whose schema check passes applies (a) to (d) and the rules above, against the state at that start. The start used solely to take the safety archive under §14.4 shall leave every pre-existing undecided entry undecided until restore replay.

U4 keeps its words. Evidence §4.10 adds:

> | W-61 | §§14.2, 14.4, 14.5; U4 | The start that only archives | `upms restore` over a stopped instance with one undecided entry → that start gives the entry neither an effect, an outcome nor a decision: not by itself, not through the temporary backup configuration, not through the recording of the archive. The archive lists the entry in `undecided[]`, with the closure `undecided`. After the replay it is `restore_unresolved`, as U4 says. On a copy, end the restore after the archive and start normally → §14.2 (d) decides the entry once. Mutants: the start decides it; a later logged write of that start decides it; the closure `closed` |

## 7. What counts as a save

**Today.** You decided that removals always go before saves (D-221, default g). The text does not say what a save is.

| Choice | What it means for your data |
| --- | --- |
| **1. What is written down (recommended)** | Notes, messages, files, checkpoints, and records of obligations and decisions give way, also the program's first proposal of a name for such a record. Opening a session, a change of settings and the preview of a deletion do not. **The price:** one of these can go before a waiting removal. How much time that costs is not measured |
| 2. Everything that writes | While removals keep coming, an agent could not even open a session. The preview that belongs to a removal would wait for that same removal |

*Reason:* it protects removals from the long and frequent work and blocks nothing that a removal needs.

Old (Amendment 10, default g):
> Today the program lets a save go first after 60 s; that exception goes |

New:
> Today the program lets a save go first after 60 s; that exception goes. In default g, saves are capture and coordination writes, including new coordination key offers. |

Evidence §4.10 adds:

> | W-62 | §16; W-55 | What gives way | The trajectory of W-55 with a note, a coordination record, a close and a fresh key offer waiting beside two removals → both removals commit before all four, by commit position. A removal whose confirmation has to make a changed preview, with a second removal waiting → it makes the preview and ends. Mutants: a fresh key offer goes first; the preview inside a confirmation waits for a removal |

## 8. What an overview says about itself

The overview shows the state of the memory and the changes since a starting checkpoint. `get_context` is the page with which an agent begins or continues a task. Five points are not said, or not clearly. **One yes covers all five.** Each has a text of its own, so you can also leave single ones out.

| | Today, as built | Recommended | The other way, and the price |
| --- | --- | --- | --- |
| a. Where does the overview of one area start? | At your last checkpoint in that area | The same | At your last one in any area. **Price of the recommendation:** without a checkpoint in the area it shows 7 days, and that can be less than an older start from another area would show |
| b. What does `get_context` begin with if no task is named? | With the task you saved last, if it is still open; it also searches for its objective | The same | With no checkpoint, like the overview. The agent then has to ask for the task |
| c. How often does an agent get the line "a newer checkpoint that you cannot read may exist"? | On each page with content | The same | Once in a whole answer. A reader of page 2 alone is not warned. **Price of the recommendation:** about 23 tokens on each page |
| d. What time does a page carry? | The merged program: the time of reading; on an out-of-date page the time of the newest change it shows. A newer piece, not reviewed: as recommended | The time of reading, and none if the page is out of date or was cut short | As in the merged program. The time can then promise more than the page holds. **Price of the recommendation:** an out-of-date page does not say how old it is; it says that it is out of date |
| e. How does `get_context` name its starting checkpoint? | In the text that you read. A second, coded field was taken out | The same | Put the field back: about 65 tokens on each page, and nothing in this repository uses it. **Price of the recommendation:** a program outside that reads the field would miss it |

*Reason:* a to c and e write down what works. On d: a clock that is set back, or a cut in the middle, made the old time wrong (F-B28-03).

**If you say yes to core question 5,** the warning gets a second sentence and stands on empty pages too. Point c still holds: it asks for the warning on pages with content and forbids no other. The rest does not depend on that answer. What a hidden record may change is not settled here (F-B28-01, F-B28-02).

a. Old (D4 §11.1):
> Budgets: L0 ≤ 1,500 reference tokens, L1 ≤ 3,000 reference tokens (core §14.2)

New:
> An L1 overlay selects its starting checkpoint from the scope shown.
>
> Budgets: L0 ≤ 1,500 reference tokens, L1 ≤ 3,000 reference tokens (core §14.2)

b. Old (D4 §10.8):
> nothing is silently dropped (O3; §24 reading R-9) |

New:
> nothing is silently dropped (O3; §24 reading R-9). Without `task_ref`, `get_context` uses the overview’s start and may lead with its task’s latest readable open checkpoint and search its objective. |

c. Old (D4 §11.1):
> The L0 coverage line always includes:

New:
> Each content-bearing overview or context page carries the agent’s fixed checkpoint warning once in each form. The L0 coverage line always includes:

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
> and no current consistency token (core §10.5.3, T46, T56). `as_of` is the UTC read time of a current view and is null for stale or deadline-cut views.

e. Old (D4 §12.2):
> task continuation returns the checkpoint plus changes since it (core §10.2).

New:
> task continuation returns the checkpoint plus changes since it (core §10.2). `get_context` names its starting checkpoint in the projected content.

Evidence §4.10 adds (W-63 for a, b and e; W-64 for c; W-65 for d):

> | W-63 | §§10.8, 11.1, 12.2 | The start and its name | The reader has checkpoints in two scopes, the later one in the second. L1 of the first → starts at the one there and names it; L0 → at the later one; L1 of a third scope without one → 7 days. `get_context` without a task → the start of L0, and first the latest readable checkpoint of that task, also when another author wrote it, with hits for its objective; if that latest one closes the task → no leading checkpoint, also when an earlier one was open. In each `get_context` with a starting checkpoint its name stands in the data and in the text. Mutants: L1 starts at the later one; a closed one leads; the name left out |
> | W-64 | §11.1; W-47 | The warning | An overview and a `get_context` of at least three pages, a page of sources and a page cut by the deadline, each with content → an agent session gets the warning once in the data and once in the text of each; the owner does not. Mutants: first page only; data only |
> | W-65 | §11.3 | The time of a page | L0, L1 and `get_context`, on what is sent: a commit under way at the start; a clock set back between two commits; the deadline before the snapshot, after it and while the page is packed; more changes than the budget; a restore gap → a current view has the clock's reading of this read, in UTC; a stale or cut one has `null`, and still names its position and, at L0, its coverage. Mutants: the time of the last commit; the time kept when the deadline ends late |

## 9. The key store does not answer (F-B29-01, F-P37R2-02 and -04)

**Today.** The key store can be out of reach for a while. D4 §15 says that reading is then refused and that removals still take effect. It does not say what you are told about a change that is half done. And D4 §14.4 lets a restore treat an entry that it cannot read just now as if it could never be read: the area is closed, or you are told that a text is lost.

**What you are told, if you say yes:**

| The key store fails | The answer | What you do |
| --- | --- | --- |
| before your change is in the log | "Not available", and no more. Nothing has happened | Send it again |
| after that, before it is decided | "Pending", with the number of the request; if it is known, also the outcome | Send the same request again. It is not carried out twice |
| when it is decided, and only the stored answer cannot be opened | The outcome | Ask later for the details |
| when a deletion is in force, and only its receipt cannot be written | The number of the deletion and its state | Nothing |

If the second machine with the copy of the memory does not answer, you are told the same things, with that cause.

| Choice | What it means for your data |
| --- | --- |
| **1. Say how far it came; a restore waits (recommended)** | You know whether to repeat a request. A passing outage closes no area for good and calls no text lost. **The price:** the restore stays closed as long as the outage lasts, and the program cannot know whether an outage will pass. If the key store never comes back, you have to repair it or begin a new restore. The waiting counts toward any time target for a restore |
| 2. As now (no change) | A restore goes on and opens sooner. After a short outage it can say that a text is lost although it is there, and an area can stay closed until you decide each entry |

**One yes covers both parts,** the answers (i to iii) and the restore (iv). Each has a text of its own, so you can take one alone.

*Reason:* both parts replace a wrong statement by a true one.

i. Old (D4 §14.2):
> A retry with the same `request_id` returns `pending` until the operation is resolved, and the stored result after.

New:
> A retry with the same `request_id` returns `pending` until the operation is resolved, and the stored result after.
>
> **Outage of the key store.** When the key store prevents a durable decision on a logged request, return `payload_unavailable{reason:kms,pending:true,request_id}`; include the canonical `outcome` if known. A retry uses the same request ID. As with an outage of the log copy, this is not an acknowledgement.

ii. Old (Amendment 9, A2, §18):
> The refusal is not stored as the request's result (§6.2), so the same request may be sent again |

New:
> The refusal is not stored as the request's result (§6.2), so the same request may be sent again. For a logged request during an outage of the key store: §14.2. When only a decided result is unreadable, include its `outcome`; when a deletion’s fence is clear but its receipt cannot be sealed, include its `deletion_id` and `status`. |

iii. Old (Amendment 9, A9, §18):
> A capture whose payload mirror or synchronous standby cannot acknowledge (§8.2, §14.3). Also, after a restore

New:
> A capture whose payload mirror or synchronous standby cannot acknowledge (§8.2, §14.3). When this prevents a durable decision on a logged request, the answer carries `pending: true`, the `request_id` and, if known, the canonical `outcome`, as §14.2 states for the key store; a refusal before the entry is in the log carries none of them. Also, after a restore

iv. Old (D4 §14.4 step 3):
> An entry that authenticates but cannot be applied keeps its scope closed.

New:
> An entry that authenticates but cannot be applied keeps its scope closed. A temporary key-store failure pauses replay or reissue without classifying the entry or its replacement as lost. During replay, keep serving closed and retry the same restore step, without recording containment on that cause alone. Preserve containment for genuine missing or conflicting evidence.

Evidence §4.10 adds (W-66 for i and ii, W-67 for iii, W-68 for iv):

> | W-66 | §§14.2, 15, 18; KMS-1 | A change while the key store is out | `correct`, `redact`, `set_session_grant` and `delete_confirm`, with the key store out in turn before the entry, between entry and commit, between commit and decision, and after the decision → before the entry: `payload_unavailable{kms}` without `pending`, and the log unchanged; between entry and decision: `pending: true` with the `request_id`, and `outcome: committed` only once the commit is there; after the decision, with the result unreadable: the `outcome` without `pending`. A deletion whose fence is clear and whose receipt cannot be sealed → `deletion_id` and `status`; with the fence not clear → `barrier_deadline_failed`. The key store returns, the same request → its outcome, one entry, one effect. Mutants: `pending` left out; `pending` before the entry; an `outcome` before the commit; `recovery_log_unavailable` for this cause |
> | W-67 | §§14.2, 14.3, 18; W-39 | A change while the data replica is out | The cuts of W-66 up to the decision, with only the data replica out → `replica_unavailable` with the same fields at the same cuts. A capture → without `pending`. The refusals of W-39 after a restore → without `pending`, as before. Mutant: a pending change without its request |
> | W-68 | §14.4; W-38, U4 | A restore while the key store is out | Take the key store away at each read of a sealed row, at the application of an entry and at the text of a replacement → the restore is not open, and its record holds no unresolved entry, no missing reference and no containment for this cause. It returns → the same step goes on, and the end equals that of a restore without an outage. `--reissue`, with the outage before the old entry is resolved → the entry stays unresolved and its scope closed; after it → the resolution stands, and the new request keeps its identity. The same command later succeeds. Controls: a row that is damaged or contradicts the log still contains its scope; a text that no copy holds is still `reissue_replacement_lost`. Mutants: the outage recorded as containment; as a lost text; opened during the outage; a lost text reported as an outage |

## Contradictions, named

| Between | What | What this text does |
| --- | --- | --- |
| Amendment 8 (§14.2) and U4 | Question 6 | Makes one exception; U4 stays |
| D4 §14.4 step 3 and the truth after a passing outage | "a row whose outcome conflicts with a decision entry or cannot be read contains the scope" | Narrows it to lasting causes (question 9) |
| Amendment 10, §11.1: the start is your last checkpoint "for any task and in any session" | Point 8a takes only those of the area shown | Narrows it for the overview of one area |
| Amendment 10, §11.1 and W-47: the warning "once" | Point 8c: once on each page | Changes both |
| Core §10.5.1: the root overview has an "as-of" | Point 8d: none on an out-of-date or cut page | **Not resolved.** I read the core's "as-of" as met by position, coverage and the mark "out of date". Codex should say whether the core needs a word |
| Report P32R: a start from the area shown "can list more, never less" | Codex shows that it can also list less | The price stands in 8a |

I found no contradiction with D1 or D2. Question 1 repairs a breach of D1 F-46 in the program: a part that was not decided was reported as "nothing found".

## What is not here

- **A key or an opened text held for more than a minute** (question 6 of draft 1): core question 4. F-A12-01 to -04, F-B23-01 and -05 stay open.
- **What a hidden record may change, and what must follow a yes to one of the core questions.**
- **Whether a cleaned text comes back from the safety archive** (F-B11-05): the parked Amendment 11.
- **Questions of newer reports, not reviewed:** a receipt of a backup that cannot be sealed, and when a stopped backup is tried again (P37R3); what the overview says when the state of the second machine cannot be read (P32R2).

## What is kept, for whom

**Scientific record: none material,** because these are rules for search, display, recovery and access. No scientific result was made or chosen, and no meaning of D1 or method of D2 changes.

| No. | Kept and shown | Reader and routine question | Part of what you ordered? |
| --- | --- | --- | --- |
| 1 | "Not evaluated" with its reason and the hint; nothing new stored | You or an agent: "Is it really not there?" | Yes (core §17.2: what is unavailable) |
| 2, 7 | Nothing new | – | – |
| 3 | The number of the rules, stored with the index as before | The program: "Must this be built anew?" | Yes (D-221) |
| 4 | The script of a corrected note; the history shows old and new | You: "Did my correction take effect?" | Yes (core §17.2) |
| 5 | The author, already stored, now shown | An agent: "Whose state do I continue?" | Goes with the question |
| 6 | The open change, in the archive's list and in the restore's list, both as before | You: "What is still to be decided?" | Yes (D4 §14.4) |
| 8 | The start, the time, the warning | An agent: "How current and how complete is this picture?" | Yes (core §17.2: the big picture); the warning by D-221 |
| 9 | How far a change came. A pause of the restore is shown while it lasts and leaves no lasting mark | You or an agent: "Did it take effect? Must I send it again?" | Yes for corrections and deletions (core §17.2); else goes with the question |

"Goes with the question" means: it binds only if you say yes. A review cannot accept it for you.

## Limits

- Written from the texts, the reports, the reviews and a short look at the source. I ran no product test and measured nothing. The numbers are from small, partly artificial data and say nothing about 100,000 records.
- Questions 1, 4, 5 and 6 need new code, and so do parts of 8d and 9. Until then W-56, W-58, W-59, W-61, W-65, W-67 and W-68 are not met. The others are not run in this form.
- Codex found faults in the built part of question 9 (F-B29-01 to -06). A yes to the text accepts no code.
- **Not Codex's words,** so please look at them first: in question 9 the text iii, the last sentence of i, the reference to §14.2 in ii and the words "During replay" in iv; all evidence rows. W-63 also fixes a reading of 8b: the latest checkpoint of the task leads only if that one is open.

## What would reopen it

A real collection of Chinese notes in which searches across marks matter (1); a wrong hit that comes only from a rule of another language (2); an outage that keeps a restore closed although nothing is wrong with its texts (9).

## Change map: draft 2 to draft 3

| Finding or source | Where it went |
| --- | --- |
| F-A12-05 | 1: the new text of §9.1 is Codex's, word for word. Draft 2 had my own version |
| F-A12-06 | 1: Codex's two sentences on the trial; the price of choice 1; the table is shorter (sizes and times are in the text). W-56 as in draft 2 |
| F-A12-07, -09 (limits) | 2 and 4: Codex's sentences in place of mine; the choices are the same |
| F-A12-08 | 3: Codex's sentence in the heading. The two further places as in draft 2 |
| F-A12-10 | 5: Codex's two sentences for §10.8 and the one for TE-02. W-59 without "changes nothing", which core question 5 would touch |
| F-A12-01 to -04 | As in draft 2: with the core draft |
| F-B27-01, SC-P36R-01 | 6 and W-61 |
| P36R review, question 4; F-B27-06 | 7 and W-62 |
| P32R review, "Six text decisions", 1, 2, 4, 5 and 6; F-B28-03 | 8 and W-63 to W-65. Its decision 3 is core question 5 |
| P37R2 review, "D4 wording for owner review"; F-B29-01 | 9 and W-66 to W-68 |
| P37R2 report, questions 1 and 2, F-P37R2-02 and -04 | 9 |

New besides: the column "Built?", "Contradictions, named" and "What is kept, for whom".

## Sources

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_12_Draft_1_2026-12-25.md` | `c244aba2dba3d6ac42a745bec5ff0a81af1a8dac6efee21540f6a7fd47a180fd` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_1_2026-12-25.md` | `92469895af78b1673d380d919fe3378ea40496dc27cb0b413a3d58da633f1785` |
| `UPMS_D4_0_85_Amendment_12_Draft_2_2026-12-25.md` | `24c89e2954e969f70db5467ee2972791ec7c6507b04367b97b38649a01da296f` |
| `UPMS_Increment_16c_Boost_P34R_Report_2026-12-25.md` | `b226ad9b5fe1163015d6989ee958b8fa3632bb345018c10e09aad42362e80b9c` |
| `UPMS_Increment_16c_Boost_P36R_Report_2026-12-25.md` | `7d594ab8010d6b7f1941d5bdf11c24e3f58ed873d025d6e792989c32c5526a77` |
| `UPMS_Increment_16c_Boost_P36R_Sol_Review_2026-12-25.md` | `875cb07890047f57f6081ec353992aa855c383ee35a9a885be18f8a8e57d7c93` |
| `UPMS_Increment_16c_Boost_P32R_Report_2026-12-25.md` | `2368efd0ab6ef51f7bdd584fa91be2dd380d90b5410f9a3f1a983d2fb8ed6790` |
| `UPMS_Increment_16c_Boost_P32R_Sol_Review_2026-12-25.md` | `6783c8ae2250dfbd2bb4138954a67f9cf1c3ba9731cfe5c6691c97565bcfac76` |
| `UPMS_Increment_16c_Boost_P37R2_Report_2026-12-25.md` | `d6f517d36df71d84cb6286b3572a5b1df977c9a16c88d119f21fadaabd1dcaa4` |
| `UPMS_Increment_16c_Boost_P37R2_Sol_Review_2026-12-25.md` | `3a712c8a5d0f8c8a0a57bf04b3b2f8b3423190af1c141e39d7e8f064ac78a0fb` |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_10_2026-12-25.md` | `c599de283280650d6f3feeb46f03f23d74e4ffc14a256db1980e76bb5cf6d3b1` |
