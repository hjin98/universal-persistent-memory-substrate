# D4 0.85 · Amendment 12, draft 5: nine questions and one line in the core

25 December 2026 · SSDP 7.2.1 · D4, evidence and, in 8d only, one line of D3 · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide. Votes 2, 3, 5, 7, 8a, 8d and 8e passed its third review; the others are repaired since.

# For you

Each line is a tick of its own, in any combination. The price stands beside each choice below. "Built" means that code exists; this text accepts no code. Votes 6 and 9 B each end a SERIOUS CHALLENGE.

| Vote | Question | Recommended | Built? |
| --- | --- | --- | --- |
| 1 | Some parts of Chinese words are not found. Store more, or say so? | Say so | The index yes, the answer no |
| 2 | Shall a search try all language rules, as it does now? | Yes | Yes |
| 3 | Which number does the extraction of file names, dates and the like carry? Completes your D-221 | 2 | Yes |
| 4 | You correct a note's language to Chinese. Shall the program then find out its script? | Yes | No |
| 5 | Does the shortest view name the author of a checkpoint? | Yes | No |
| 6 | A restore first makes a safety copy of the present memory. May that step decide a change that was left open? | No | No. Two tests fail on purpose |
| 7 | "Removals go before saves." What is a save? Completes your D-221 | What is written down | Yes |
| 8a | Where does the overview of one area start? | At your last checkpoint there | Yes |
| 8b | What does a task page begin with if no task is named? | With the task of your last checkpoint, if it is open | Yes, but for one case |
| 8c | How often is an agent warned of checkpoints that it cannot read? | On each page with content | Yes |
| 8d | What time does a page carry? **Also changes one line of the core** | The time of reading, or none | In part, not reviewed |
| 8e | How does a task page name its starting checkpoint? | In the content of the page | Yes |
| 9 A | The key store or the second machine does not answer. What are you told about a change? | How far it came, as far as that is certain | In part, with open findings |
| 9 B | The key store does not answer during a restore. Does the restore wait? | Yes | Being built |

**Words used.** "Han" characters are Chinese characters. A "span" is one passage of a note, as the program divides it. An "analyzer" is the rule that takes text apart for the word index, "E1"; a "route" is one such way to a hit. "Trigrams" are groups of three characters. A "checkpoint" is the saved state of a task. The "log" lists removals, corrections and restrictions, apart from the memory; a restore reads it. The "key store" holds the keys that open the sealed texts. The "core" is the architecture text; "core question n" is a question of its draft 6, which is before you now.

**With the core's questions.** Use current rules until a core choice and its required follow-through take effect. Then use its rules for waiting replacements, surviving copies, restore waits, custody and hidden work. Required proof and archives still gate service and count against the time target.

### 1. Parts of Chinese words that are not found

**Today.** Chinese has no blanks between words. The Chinese analyzer indexes adjacent Han pairs within a span. With that route available and evaluated, a normalized run of two or more consecutive Han characters within one such span can be matched. A span boundary, another analyzer or an unchecked span can still limit the answer.

Two things can be missed although they stand in the note: characters mixed with a digit, a letter or a mark, if they begin or end inside a word ("成，然后" in "完成，然后部署"); and a single character ("部" in "部署"). The answer can then say that nothing was found.

| Choice | What it means for your data |
| --- | --- |
| **1. Store no more, and say it (recommended)** | The answer becomes true, and the index stays as it is. It says "not evaluated", why, and how to ask better. **The price:** no clear no when a Chinese note that you may read leaves open a part of your search that matters; how often is not measured. Missed pieces of 3 to 6 characters in the trial: 4 of 60 in shared notes, 124 of 812 in other Chinese notes, 131 of 2,844 in generated notes |
| 2. Also store trigrams, for notes in shared characters only | Misses 0, 124 and 131 of these. None of the 41 generated notes was tagged "shared characters". The index of the test notes grows by 6 % |
| 3. The same for all Chinese notes | Misses none of these. Adding trigrams to every Chinese-analyzer span increased E1 size by 44% on the 45 fixed notes and 90% on the 41 generated phrase-bank notes. CPU for the 28 lookups rose 15% and 23% respectively. The tested benefit was for mixed fragments, including mixtures with letters, digits or marks. Single characters remain outside that fix. |

Adding trigrams can give two byte ranges for one occurrence. In the trial, one ranged over “接口” and the other included the full stop. Either trigram choice needs a rule for how to show those ranges. The fragment counts are for distinct strings within each tested span. The trial excluded long spans that needed multiple parts.

Choices 2 and 3 need the sentence of choice 1 too. For test notes filled up with blanks they made the index about 2.5 and 4.7 times as large and searches about 32 % and 67 % dearer. (Report P34R; small, partly artificial data.)

### 2. A search tries all language rules

**Today.** The program does not trust the language it guesses for a few words. It takes each search apart by the English rule, the Chinese rule and the rule for all other languages, and accepts a hit by any of them. D4 §9.1 names all three only for a search whose language is unknown.

| Choice | What it means for your data |
| --- | --- |
| **1. Write down what runs (recommended)** | Nothing changes. A note is found although its language, or that of the search, was guessed wrongly or corrected later |
| 2. Use only the rules of the guessed language | A search can miss a note, also in a correctly tagged note of mixed languages. "部署" in a note that you tagged English is found today and would not be. Needs new code |

*Reason:* choice 1 loses no hit. On my small data both ways gave the same 311 hits for 219 words; that shows equality for these words only. What a narrower search would save in time was not measured.

### 3. The number of the extraction

**Today.** The program also stores file names, links, issue numbers, dates, quantities and code names. D4 calls this "version 1". D-221 asks that this store is built anew with the new Chinese rule. That happens only if its number changes, so the program now says "2". The rules are the same.

| Choice | What it means for your data |
| --- | --- |
| **1. The number is 2 (recommended)** | Matches the program. An old store is built anew once |
| 2. The number stays 1 and a second number decides about building anew | The same effect, with one more thing to store and to test |

### 4. A note corrected to Chinese

**Today.** A note can be saved before its language is known. Its script is then stored as "unknown". If you correct the language to Chinese and the characters are the shared kind, the script stays "unknown", and the program does not use the Chinese rule. "部署" is not found; the answer says "not evaluated". If the key store is away at that moment, this can happen to any Chinese note, and nothing repairs it by itself.

| Choice | What it means for your data |
| --- | --- |
| **1. Find out the script when you correct (recommended)** | "部署" is found, as in other notes in shared or simplified characters. Clearly traditional notes still need three characters. A script that is recorded as simplified or traditional stays, and so does any script if the text is lost. **The price:** if the text cannot be read just now, the correction is refused, nothing changes, and you send the same request again |
| 2. Leave it (no change) | You have to correct the tag to `zh-Hans` instead, and have to know that |

It works for notes and messages; additions to a note cannot be corrected in this way, and that stays.

### 5. The author in the shortest view of a checkpoint

**Today.** If a page has little room, a checkpoint is shown in its shortest form, without its author. By Amendment 10, continuing a task can start from a colleague's checkpoint. The overview also names a checkpoint as its start, in a line of its own. D4 §10.8 asks for the author in neither place.

| Choice | What it means for your data |
| --- | --- |
| **1. Name the author of a checkpoint in both places (recommended)** | An agent sees at once whose state it goes on from. **The price:** The author takes room on each line that needs it, including both lines when the starting and leading checkpoints are shown together. |
| 2. Name the author on every line of the shortest view | Room on every line, so fewer lines fit a page. Some lines name the author already (D4 §11.1), and that stays in every case |
| 3. Leave the author out and say so in TE-02 | Nothing changes. The author is seen one step further, in the longer view |

*Reason:* only at a checkpoint does the missing name mislead the work that follows.

### 6. The safety copy before a restore

**Today.** You restore an older archive over your present memory, and the service is stopped. `upms restore` first writes a safety archive of the present memory. To do so it starts that memory for a short time.

The log can hold an open change: it was asked for, and the service ended before its result was recorded there. A normal start decides such a change: it is carried out if it is still allowed, or voided. The short start does the same. But a ratified test (U4) expects that it decides nothing. Both cannot hold.

| Choice | What it means for your data |
| --- | --- |
| **1. The short start decides nothing (recommended)** | A command that replaces a memory does not also settle old requests in it. The restore uses what is recorded about the change, if anything is. **The price:** if nothing is, the area concerned stays closed until you say "set aside" or "do it anew"; new code; and the wait below. If you give the restore up before the memories are exchanged, the next normal start decides as always |
| 2. The short start decides | No question for you about it, and less code. But the command settles an old request in the memory that you are about to replace. U4 gets another expectation |

**The wait.** The default log-prefix wait can add ten minutes to the rest of the archive and restore work. If an operation in the prefix is deliberately left undecided, the otherwise successful archive waits to expiry and lists it as undecided. The wait counts against any restore time target. With the ordinary-start option, the old request may be committed or voided before the replacement, and replay follows that recorded result.

### 7. What counts as a save

**Today.** You decided that removals always go before saves (D-221, default g). The text does not say what a save is.

| Choice | What it means for your data |
| --- | --- |
| **1. What is written down (recommended)** | Captures, checkpoints and coordination saves, including fresh key offers and closes, yield before they start committing. Removal work already admitted can finish its changed-set preview. Ordinary session open, non-barrier settings and standalone preview are outside this save rule. **The price:** A save can wait without end during sustained removals, and work already committing can delay a removal. |
| 2. Everything that writes | While removals keep coming, an agent could not even open a session. The preview that belongs to a removal would wait for that same removal |

"Captures" are notes, messages and files; "coordination saves" are obligations and decisions, and a "key offer" is the program's first proposal of a name for one.

### 8. What an overview says about itself

The overview shows the state of the memory and the changes since a starting checkpoint. The task page (`get_context`) is the one with which an agent begins or continues a task.

| | Today, as built | Recommended, and its price | The other way |
| --- | --- | --- | --- |
| a. Where does the overview of one area start? | At your last checkpoint in that area | The same. Without one it shows the last 7 days, which can be less than a start from an older checkpoint elsewhere | At your last one in any area |
| b. What does the task page begin with if no task is named? | With the task you saved last, if it is still open; it also searches for its objective | Taskless context uses the overview start. A permitted newer checkpoint whose state cannot be read can leave the page with a locator and no leading checkpoint or objective search. Otherwise the same | With no checkpoint. The agent then has to ask for the task |
| c. How often does an agent get the line "a newer checkpoint that you cannot read may exist"? | On each page with content | The same; about 23 tokens on each page | Once in a whole answer. A reader of page 2 alone is not warned |
| d. What time does a page carry? | The merged program: the time of reading; on an out-of-date page the time of the newest change it shows. A newer piece: nearly as recommended | The time of reading, and none if the page is out of date or was cut short by the deadline. Such a page does not say how old it is; it says that it is out of date or cut short, and its position if known | As in the merged program. After a clock is set back, or a cut in the middle, the time was wrong |
| e. How does the task page name its starting checkpoint? | In the content of the page. A second, coded field was taken out | The same, in data and text. A program outside that reads the field would miss it; how many do is not known | Put the field back: about 65 tokens on each page in one test |

**8c and core question 5.** 8c puts the checkpoint warning on each agent page with content. Once core question 5 and its required changes take effect, its longer notice and fit rules apply even if you decline 8c. An answer that has room only for the recovery envelope carries no warning.

**8d changes the architecture text by one line.** Your yes is a yes to that line and to the D4 text; your no leaves both as they are.

### 9 A. The key store or the second machine does not answer: a change

**Today.** The key store can be out of reach for a while. Reading is then refused, and a deletion still takes effect. The text does not say what you are told about a change that is half done.

| The key store fails | The answer | What you do |
| --- | --- | --- |
| before your change is in the log | "Not available", and no more. The change has no effect and is not waiting | Send the same request again |
| after that, before the log holds the decision | "Pending", with the number of the request; also the result, if it is certain and you may know it. This is no confirmation | Send the same request again. It is not carried out twice |
| when it is decided, and only the stored answer cannot be opened | The recorded result, and that the details cannot be read now | Ask later for the details |
| when a deletion is in force and nothing affected is still being sent, and only its receipt cannot be written | The number of the deletion, its state, and that the receipt is missing | Nothing |
| when a deletion or correction is saved, but something affected may still be on its way out | If that lasts too long: that the deadline was missed. Not confirmed; the block on the text stays | Send the same request again |

If the second machine, which holds a copy of the memory, blocks a change, you are told so, and "pending" by the same rule. Once your change is safely saved there, the log can finish it without that machine. If it is uncertain whether a request arrived, you are told only that the service is not available, not that nothing happened.

| Choice | What it means for your data |
| --- | --- |
| **1. Say how far it came (recommended)** | You know whether to repeat a request. **The price:** New code. A restriction can already apply while a request is pending or its receipt is unavailable. A retry uses the same request and does not reset a missed fence deadline. If core question 1 takes effect, a saved replacement may still be waiting to open. |
| 2. As now (no change) | The text leaves open what you are told |

### 9 B. The key store does not answer: a restore

**Today.** The text lets a restore treat an entry that it cannot read just now as if it could never be read: the area is closed, or you are told that a text is lost.

| Choice | What it means for your data |
| --- | --- |
| **1. The restore waits (recommended)** | It stops at that step, says so, and goes on there when the key store answers. The outage alone closes no area and calls no text lost. A text that is truly lost is still reported as lost. The price follows below |
| 2. As now (no change) | No wait of this kind, with the risks named below |

**The price and the way out.** There is no promised end to the pause. Service can stay closed indefinitely, and the whole wait counts toward the four-hour target after loss of a replica-protected site. Repair the dependency and retry, or abandon this restore and start a new authorized attempt that meets the same proof, deletion and admission rules. Continuing under the old wording can fail or open with containment or a premature report of loss. A pause may be recorded as a diagnostic.

A reissue outage need not close the whole service. The affected scope keeps its applicable restrictions, and ordinary log ordering can still delay later changes.

# The texts, for the reviewer

Nothing here is needed for a vote. "Old" is the exact text, found once in the named file; no file is edited. Another choice than the recommended one needs a new draft, except "no change". **‡ marks a sentence of mine for which Codex gave no wording: please check these first.** W-60 stays unused: older texts give that number to another case.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§6.2, 9.1, 9.2, 10.4, 10.8, 11.1, 11.3, 12.2, 12.3, 14.2 to 14.6, 15; R-20, R-24 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | new rows W-56 to W-59 and W-61 to W-68 in §4.10; KMS-1, V-61, BK-10, C-6.2-8, C-14.4-7, C-14.4-26, C-14.5-20 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | its TE-02 (5) |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its §14.2 (6) |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | two rows of its §18 (9 A), its §14.6 (9 B) |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` | its §§9.1 and 11.1, default g and W-47 (2, 7, 8) |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` (the core) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | **one line in §10.5.1, only with 8d** |

D4 and evidence are in force by D-209 with Amendments 1 to 10, the core by D-208.

**SERIOUS CHALLENGES, open until the owner decides:** SC-P36R-01 (6): D4 §14.2 as Amendment 8 words it, against its test U4, and §14.5 and R-20 against §14.4. F-B29-01 (9 B): D4 §14.4 step 3. Core §10.5.1 (8d): it asks for an "as-of" and does not say what stands on a page that is not current.

## Text 1

Old (D4 §9.1):
> never as not found (core §5.9, T60).

New:
> never as not found (core §5.9, T60). **Parts of Chinese words.** For an eligible span using the Chinese analyzer, a lexical atom containing Han that is anything other than one normalized run of at least two Han characters, ignoring punctuation and spaces at its ends, can miss text that is present. If the atom has no confirmed match and can still affect the answer, treat it as unknown for that span, including under negation and when postings are pruned. Report the affected part as not evaluated for that atom. Keep confirmed hits and state absence only for a fully evaluated plan under §10.4. Use the existing analyzer for an atom without Han. Use `atom_not_representable` only for reader-eligible spans. Retain other coverage limits and disclose incomplete totals even when some hits survive. The answer adds: "Some Chinese fragments can be missed. Try two or more consecutive Chinese characters within one passage."

‡ Old (D4 §10.4):
> Otherwise it states no absence and reports what was not evaluated.

New:
> Otherwise it states no absence and reports what was not evaluated. A span for which §9.1 leaves an atom unknown counts as not evaluated here while the atom can still affect the answer, in a pruned segment too.

Evidence §4.10 adds:

> | W-56 | §§9.1, 10.4; D1 F-46 | Parts of Chinese words | One note "完成，然后部署", all tiers built, tagged by the real splitter and, on a copy, corrected to `zh-Hans`. Positive hits: "然后部署" and "部署。". Mixed or one-Han fragments: "成，然后", "成，" and "部" → not evaluated, with the added sentence, in data and text. Assert the two real span tags on separate copies. On the served path, test each mixed or one-Han fragment as one lexical atom and negate only those three unknown atoms for the negative refusal checks. With `回滚`, the positive plan states absence and `NOT 回滚` matches the note. Check the original byte ranges of both positive hits, excluding the trailing full stop from the Han range. Use `OR` for the known-hit and undecided-atom case, with a separate eligible possible match to show why the total is incomplete. Verify the actual postings skip and the delta separately. Compare the hidden-only fixture with absence at equal work, in both forms, and fail any hidden count or hint. A mutant that treats all negations as undecided must fail. Further mutants: a skipped span counted as evaluated; the rule for one of the two tags only |

## Text 2

Old (D4 §9.1):
> A query is analyzed by the same version, in each language its text is tagged with;

New:
> A query is analyzed by the same version. Lexical query terms in served reads are analyzed under every pilot language's rule and the fallback, whatever language they are tagged with, and the routes are unioned. A check inside the program may name a language instead;

Old (Amendment 10, its new text of §9.1, which follows directly):
> a query whose language is `und` is analyzed under every pilot language's rule and the fallback, one that is `zh` with script `Hani` under the Chinese rule and the fallback, and the routes are unioned.

New:
> then a term is analyzed under that language's rule, under all rules for `und`, and under the Chinese rule and the fallback for `zh` with script `Hani`. How a stored span is taken apart depends on the span's own tag alone. Each exact hit cites a place verified under the versioned analyzer, which can fold or stem words.

Evidence §4.10 adds:

> | W-57 | §9.1 | The rules of a search | A note "部署" whose tag the owner corrected to `en`, one tagged `zh-Hans`, and one tagged `ko` that holds "部署完成"; a search whose words the real splitter tags `zh`/`Hani` → "部署" gives the first two at their exact bytes, "部署完成" gives the third. Assert the real query tag, all three byte ranges and the any-rule-only hits. Mutant: the search uses only the rules of its own tag |

## Text 3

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

W-46 tests the number and the planned rebuild already. It is no trial of a real upgrade. It exercises both rebuilds through dispatch, and T142 asserts the literal `2`.

## Text 4

Old (D4 §12.3):
> in place of a detection confidence, and history shows both.

New:
> in place of a detection confidence, and history shows both. On correction to bare `zh`, retain a recorded `Hans` or `Hant`. Otherwise, for available text with Han, use `Hans` or `Hant` when the versioned classifier distinguishes the form, and `Hani` when it does not. For text with no Han, or a payload established to be unavailable, retain the recorded script and report any applicable coverage limit. If a retryable read failure prevents classification, refuse before logging the correction and allow the same request to be retried. A later successful retry starts one generation. ‡This classifier compares characters with fixed tables; it is no processor and also runs in a contained scope (§§8.3, 14.6).

Evidence §4.10 adds:

> | W-58 | §§9.1, 12.3 | A correction to `zh` | Spans stored as `und`/`Zyyy`: "部署", "网络部署", "後續部署", "2026"; and "部署" stored with script `Hant`; the last three each in a scope of its own. Correct each to `zh` → `Hani`, `Hans`, `Hant`, `Zyyy`, `Hant`. After the rebuild "部署" finds the first two, and coverage names, scope by scope, the third and the fifth as not evaluated. A repeated request and a late result of the earlier generation (Q4-5) leave the corrected script. In addition to the stated copies, keep a recorded `Hant` when the available bytes would otherwise classify as `Hans`. On another copy fail only the key-store read of a `Zyyy` Han span. Assert unchanged tag, generation and log. Restore access and retry the same request. Assert `Hani`, one new generation, and the exact hit after rebuild. A permanent missing-payload control keeps its recorded script and its unavailable coverage. Run the outage and same-ID retry with 9 A declined. In a contained scope the owner's correction gives the same tags, and no identifier runs. Mutants: `Zyyy` kept for the first; `Hant` replaced by `Hani`; the outage stored as a final `Zyyy` |

## Text 4 or 9 A: the first result

With a yes to 4, to 9 A or to both. The sentence "With question 4 …" goes in only with 4, the sentence "With question 9 A …" only with 9 A.

s. Old (D4 §6.2):
> (core §12.4: what outlives deletion carries no payload).

New:
> (core §12.4: what outlives deletion carries no payload).
>
> A retryable refusal expressly exempted below is a reply for this attempt. It does not become the request’s first result. With question 4, this applies to a new bare-zh correction refused before logging because a retryable read blocked classification under §12.3. With question 9 A, it applies to a key-store or data-replica refusal under §14.2 or §14.3 before any authenticated operation entry exists in either enabled log copy and before any canonical outcome or effect for that request.
>
> Before offering a fresh attempt, establish those conditions under normal admission serialization. Honor any existing request binding, including in-flight work. If absence or rollback is uncertain, reconcile first. Until then, use the applicable dependency refusal, without claiming that the request had no effect or acknowledging success. A retry uses the same tenant, authorized principal, request ID and logical arguments. A bound ID with different arguments conflicts. An existing entry or canonical outcome follows the existing-request path without another effect. Recheck authority before any new effect or disclosure. Staging and content-free attempt accounting may remain under their own rules.

‡ Old (Evidence, C-6.2-8):
> First result (success or error) of every mutating call stored as a result record

New:
> First result (success or error) of every mutating call stored as a result record, except the refusals that §6.2 exempts

## Text 5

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

## Text 6

Old (Amendment 8, its new text of D4 §14.2):
> and the rules above, against the state at that start.

New:
> and the rules above, against the state at that start. A start solely to take the required pre-restore safety archive is non-serving. It may verify and copy existing log evidence and record the archive under §§14.1–14.5. It does not execute, void, disposition or newly decide any pre-existing operation that lacks a decision, directly, in the background or while configuring or recording the archive. Preserve any recorded outcome and decision. Replay decides from the evidence under §14.4. Only an entry with neither usable outcome nor decision is left for the owner under that rule. If restore is abandoned before cutover, the next ordinary admitted start follows §14.2.

Old (D4 §14.5 step 4):
> Restore contains those entries' scopes (§14.4 step 3), and

New:
> Restore decides from the available outcome and decision evidence under §14.4 step 3, and

Old (D4 §24, R-20):
> An archive whose prefix did not close within the bound lists its undecided entries, and restore contains their scopes (§14.4 step 3)

New:
> At the wait limit, the manifest lists the positions without decisions in the copied prefix. Replay uses §14.4 step 3. Contain the scope as unresolved only if usable outcome and decision evidence are both absent, with the separate conflict and unreadability rules in force.

‡ Old (Evidence, BK-10 (b)):
> restoring it contains those entries' scopes.

New:
> restoring it contains the scopes of those entries for which it holds no usable outcome.

‡ Old (Evidence, C-14.5-20):
> restore contains their scopes

New:
> restore decides them by §14.4 step 3

U4 keeps its words. Evidence §4.10 adds:

> | W-61 | §§14.2, 14.4, 14.5; U4 | The start that only archives | `upms restore` over a stopped instance with one entry that has no decision. Force the temporary-target and archive-recording paths. Inspect canonical effects and both log and verified manifest by identity before replay. With no outcome or decision, require `undecided` and the exact position, then `restore_unresolved` and refusal in that scope after replay. Recorded-outcome copy: Require the outcome in the verified safety archive’s snapshot and the position in its undecided list. Give replay that verified outcome as input and require the recorded outcome once, with no unresolved entry at that position. Keep the chosen-source and donor checks of U4 separate. On a fresh copy abandon before cutover and require one ordinary resolution. Use a controlled clock for a frozen-prefix check at expiry. Keep U4’s independent donor, purge and admission checks. Mutants: the start decides the entry; a later logged write of that start decides it |

## Text 7

Old (Amendment 10, default g):
> Today the program lets a save go first after 60 s; that exception goes |

New:
> Today the program lets a save go first after 60 s; that exception goes. In default g, saves are capture and coordination writes, including new coordination key offers. |

Evidence §4.10 adds:

> | W-62 | §16; W-55 | What gives way | The trajectory of W-55 with a note, a coordination record, a close and a fresh key offer waiting beside two removals → both removals commit before all four, by commit position. A removal whose confirmation has to make a changed preview, with a second removal waiting → it makes the preview and ends. Confirm the fresh preview on a separate copy, and that each save later commits once. Mutants: a fresh key offer goes first; the preview inside a confirmation waits for a removal |

## Text 8

a. Old (Amendment 10, §11.1):
> since the watermark of that task's checkpoint by §12.2 instead),

New:
> since the watermark of that task's checkpoint by §12.2 instead) (L1 selects the reader’s latest eligible own checkpoint in the shown scope. If there is none, apply the seven-day fallback in that scope.),

b. Old (D4 §10.8):
> nothing is silently dropped (O3; §24 reading R-9) |

New:
> nothing is silently dropped (O3; §24 reading R-9). Without `task_ref`, use the L0 overview start. For its task, select the latest checkpoint by any author that the reader has read rights to and that is not suppressed, under §12.2. Lead with it and search its objective only when its state is established open. A payload-unavailable checkpoint can keep its authorized locator. Explicit continuation still starts from the checkpoint selected under §12.2, including a readable close. |

e. Old (D4 §12.2):
> the checkpoint plus changes since it (core §10.2).

New:
> the checkpoint plus changes since it (core §10.2). `get_context` names the actual starting checkpoint in the projected content, in data and text. If its payload is unavailable, use an authorized locator. The operation may omit `checkpoint_watermark`.

c. Old (D4 §11.1):
> The L0 coverage line always includes:

New:
> Each agent overview or context page carrying content includes the fixed checkpoint warning once in data and once in text. Reserve its room before packing. If no lawful content page fits, use bounded recovery. Once core question 5 and its required follow-through take effect, its full placement and fit rule governs even if 8c was declined. It covers empty pages, requires only the status sentence on a direct answer carrying readable coordination content, and leaves a bare recovery envelope without a notice. The L0 coverage line always includes:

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

**One line in the core (D3), only with 8d.**

**8d changes the architecture text by this one line.** The core asks for an "as-of" on the root overview and does not say what stands there if the view is not current. Your yes to 8d is a yes to this line and to the D4 text above; your no leaves both as they are. Neither can be taken alone. No question of the core's draft 6 touches the line.

d. Old (Core §10.5.1, row "L0 root hub"):
> glossary pointer (§5.8); coverage and as-of |

New:
> glossary pointer (§5.8); coverage and as-of position when established, with read time for a current view |

Evidence §4.10 adds (W-63 for a, b and e, only the adopted parts; W-64 for c; W-65 for d and the core's line):

> | W-63 | §§10.8, 11.1, 12.2 | The start and its name | (a) The reader has checkpoints in two scopes, the later one in the second → L1 of the first starts at the one there, L0 at the later one, L1 of a third scope at 7 days. (b) `get_context` without a task → the start of L0, and first the latest checkpoint of that task that the reader may read and that is not suppressed, also by another author, with hits for its objective if it is open. Add a latest readable close over an older open checkpoint. Require neither a promoted checkpoint nor a search of the older objective in taskless context. Require the close in explicit continuation. On separate copies make the latest checkpoint hidden, suppressed, and payload-unavailable. Compare checkpoint selection for hidden and suppressed copies with absence at equal work. Require no open lead or objective when the selected checkpoint’s status cannot be read. On the unavailable copy, make the newest permitted checkpoint’s payload unreadable over an older open checkpoint. Assert no lead and no search for the older objective. Keep the authorized locator where it would otherwise be shown. Keep the hidden and suppressed comparisons and the explicit continuation control. (e) Each `get_context` with a start names it in data and text, by a locator if its payload is unavailable. Test 8a and 8e separately. Mutants: L1 starts at the later one; a closed one leads; the name left out |
> | W-64 | §11.1; W-47 | The warning | Keep the existing W-47 checks for an agent with no open task. W-64 checks initial, continuation, source, deadline-cut and no-open-task pages, the owner control, and the recovery-only result when no lawful page fits. It retains W-47’s separate hidden-checkpoint checks. Check both forms on the named pages, the empty and direct answers under core Q5, a bound that fits the notice but no permitted item, and a bound that fits only the recovery envelope. Check Q5 alone and with 8c. Keep the owner and equal-work hidden controls. Mutants: first page only; data only |
> | W-65 | §11.3; core §10.5.1 | The time of a page | At the outgoing L0, L1 and context data and text, test current, stale, pre-snapshot, post-snapshot and final-packing expiry separately. Check the UTC observation on a current page across a backward clock step and an in-flight commit. Assert null and no current consistency token on stale or deadline-cut pages, position unavailable before a cut is established, and the actual opaque position after it. Add a current paged result with continuation and a current restored snapshot whose historical gap is still disclosed. A mutant that uses a commit timestamp or keeps the time at final-packing expiry fails. |

## Text 9

i. Old (D4 §14.2):
> until the operation is resolved, and the stored result after.

New:
> until the operation is resolved, and the stored result after.
>
> **Outage of the key store.** If a key-store outage blocks a previously unlogged change before an authenticated operation entry exists in either log copy, return `payload_unavailable{reason:kms}`. There is no canonical effect or pending operation for that change. For an authenticated logged request whose durable decision the outage prevents, add `pending:true` and `request_id`. Include the canonical `outcome` only when independently established and authorized for this caller. As with an undecided request during a log-copy outage, this reply is not an acknowledgement. Retry with the same ID and logical arguments under §6.2.
>
> If the decision is already durable and only the result is unreadable, return the authorized recorded outcome with the unavailable-result reason and without log `pending`. Complete a decision from sufficient durable evidence even when a full result cannot be opened. If a deletion is in force, its required decision is durable and its fence is clear, failure to seal its receipt returns the authorized `deletion_id` and `status` and says the receipt is unavailable. If the fence misses its deadline, return `barrier_deadline_failed` under §13.2. Preserve the original deadline, restrictions and purge obligations.
>
> Resolve the log decision and the release fence separately. No barrier is acknowledged while its fence is unfinished. A missed fence deadline returns `barrier_deadline_failed` under §13.2. Keep its original deadline and restrictions.

‡ Old (D4 §15):
> barriers still apply;

New:
> barriers still apply, and a change is answered by §14.2;

‡ Old (Evidence, KMS-1):
> the barrier still commits and is enforced;

New:
> the barrier still commits and is enforced, with the reply of §14.2;

ii. Old (Amendment 9, A2, §18):
> so the same request may be sent again |

New:
> so the same request may be sent again. Also a change during a key-store outage, by the cases of §14.2; for its retry, §6.2 |

iii. Old (D4 §14.3, row "Data replica only"):
> Wait or fail: their canonical commit needs the replica

New:
> If required data durability is unconfirmed, use the cases below. After durability is established, a healthy log can finish the decision even while the data replica is down.

Old (D4 §14.3):
> The profile binds the two services to separate endpoints

New:
> If the data replica blocks a change, return `replica_unavailable`. Add `pending:true` and the request ID only for an authenticated operation entry still awaiting a durable decision because of this fault. Add the authorized canonical outcome only if established. Apply the existing capture, release, log-copy and post-restore admission rules to their own cases.
>
> The profile binds the two services to separate endpoints

Old (Amendment 9, A9, §18):
> (§8.2, §14.3). Also, after a restore

New:
> (§8.2, §14.3). Also a change that the data replica blocks, by the cases of §14.3; for its retry, §6.2. Also, after a restore

Evidence §4.10 adds (W-66 for i and ii, W-67 for iii):

> | W-66 | §§6.2, 13.2, 14.2, 15, 18; KMS-1 | A change while the key store is out | `correct`, `redact` and `set_session_grant`, with the outage before the entry, between entry and commit, between commit and decision, and after the decision; `delete_confirm` from the entry on, since by KMS-1 its barrier commits during the outage. Cross the cuts on fresh copies with independently checked log copies, canonical rows and fence state. Include uncommitted, committed and void outcomes, a committed deletion with its fence held, and a clear fence with only receipt sealing failed. Retry under the same authorized binding, with wrong arguments and a caller no longer authorized as controls. Check one operation and one effect where committed and no effect for void. Attempt a new release after the restrictive commit and require refusal of the affected text. Hold a prior send right and require no acknowledgement while it blocks the fence under §13.2. Hold a prior send right for a correction or redaction as well as for deletion after a durable decision. Retry that same binding after release ends and require one effect. For W-66 and W-67: Retry the pre-entry refusal with the same ID after repair and assert one entry and one effect. Also overlap a same-ID retry with a delayed append. Require one entry and at most one effect, conflict for changed arguments of a bound request, and refusal without phase disclosure to a caller no longer authorized. An unconfirmed append with an authenticated entry in one copy follows the logged path. Mutants: `pending` left out; `pending` before the entry; an outcome before independent evidence of that outcome, including a valid void with no applied change; the refusal before the entry stored as the result |
> | W-67 | §§14.2, 14.3, 18; W-39 | A change while the data replica is out | With the log copy and key store healthy, take the data replica down before append and after append but before confirmed canonical durability. Derive the phase from authenticated entry, canonical outcome and durable decision separately. At the post-commit cut, distinguish already proved replica durability, where the decision can finish on the healthy log, from a required replica confirmation that is still unavailable. Keep capture and W-39 without pending and exercise the log-copy-only control with recall still served. Retry to one effect. The retry checks of W-66 apply. Mutants that always emit pending, omit the request ID, or wait for the data replica when only the independent log decision remains must fail. |

iv. Old (D4 §14.4 step 3):
> or cannot be read contains the scope.

New:
> or cannot be read for another cause than a key-store outage contains the scope (outage rule below).

Old (D4 §14.4 step 3):
> If the replacement text of a correction or redaction can no longer be recovered, `--reissue` is refused with `payload_unavailable{reason: reissue_replacement_lost}` and changes nothing: the entry stays unresolved and its scope contained until the owner sets it aside. Setting it aside applies neither the correction nor the redaction. The owner is told that the original stays in force, and that its text can be served again once its payload is available, and corrects, redacts or deletes it by a new request.

New:
> If key-store unavailability blocks `--reissue` before disposition, leave the original entry unresolved and its scope contained. After a durable disposition, keep it and resume the new request with its preallocated identity and ordinary validations and fences. Report both phases. Refuse with `payload_unavailable{reason:reissue_replacement_lost}` only when no usable replacement survives under the applicable copy and proof rules. Before disposition, refusal leaves the original entry unresolved and its scope contained until a permitted outcome or disposition is recorded. After disposition, keep the recorded disposition and report it separately from refusal of the new request. If the new request already has a recorded outcome, use its existing-request path and report result availability separately. Neither refusal applies the replacement or reverses any restriction or purge already in force. State the authorized effect on the original and the available next actions.

Old (D4 §14.4 step 3):
> An entry that authenticates but cannot be applied keeps its scope closed.

New:
> An entry that authenticates but cannot be applied for another cause than a key-store outage keeps its scope closed. **Outage rule.** At any replay step blocked by a typed key-store outage, keep the instance closed to serving and report the paused step and cause. Retry the same logical step after repair, preserving any durable effects and positions. The outage alone establishes neither containment nor missing or lost content. Preserve the existing containment, refusal and proved-loss rules for conflicting, damaged, unauthentic or genuinely missing evidence. Purge originals covered by the applied log and establish their barriers before serving.

‡ Old (D4 §14.4 step 3, "Containment"):
> A scope stays contained until every unresolved entry in it is dispositioned.

New:
> A scope stays contained until every unresolved entry in it is decided from recovered evidence (§14.2 (d)) or dispositioned.

‡ Old (Amendment 9, A8, §14.6):
> until its last unresolved entry is dispositioned, such a scope

New:
> until its last unresolved entry is decided from recovered evidence or dispositioned, such a scope

‡ Old (Amendment 9, A8, §14.6):
> After the last disposition,

New:
> After that,

‡ Old (Evidence, BK-10 (c)):
> The scope's containment clears only when all its unresolved entries are dispositioned.

New:
> The scope's containment clears only when all its unresolved entries are decided from recovered evidence or dispositioned.

‡ Old (Evidence, C-14.4-26):
> containment clears when every unresolved entry is dispositioned

New:
> containment clears when every unresolved entry is decided from recovered evidence or dispositioned

‡ Old (Evidence, C-14.4-7):
> Idempotency row conflicting with a decision entry or unreadable: scope contained

New:
> Idempotency row conflicting with a decision entry, or unreadable for another cause than a key-store outage: scope contained

‡ Old (Evidence, V-61):
> X17: unreadable idempotency row → scope contained.

New:
> X17: idempotency row unreadable for another cause than a key-store outage → scope contained.

Evidence §4.10 adds:

> | W-68 | §14.4; W-38, U4 | A restore while the key store is out | Use a surviving sole replacement and independently gate receipt read, apply, post-commit/pre-advance, and reissue before and after disposition. While the outage persists, no serving from the paused restore, and the failed step adds no containment, lost reference or terminal decision solely for that cause. Resume with the same restore or request identity and compare per-entry results, effective fences and bytes with a healthy control. Keep a genuine loss control with every eligible copy absent, a conflicting row and an unauthentic entry. Test established loss before and after disposition. On the latter copy require the old disposition to survive and no new replacement effect. A source that an outage prevents checking does not prove loss. A reissue outage in one scope leaves unrelated lawful service available. |

## The trace

For the seven repaired votes I searched D4 0.85, evidence 1.89 and Amendments 1 to 10 for the terms of each rule (undecided, unresolved, contained, first and stored result, result record, `request_id`, `replica_unavailable`, `payload_unavailable`, key store, reissue, `barrier_deadline_failed`, latest checkpoint, objective, warning, language tag, processor, absence, pruning). Every sentence found to say otherwise is changed above; beside Codex's places these are the ones marked ‡. For 8b and 8c I found none beyond Codex's.

Read and left, because they agree:
- §§12.3 and 13.2, T02 and Amendment 4: a missed fence leaves "the request pending". That means not confirmed; the log's `pending` is another thing (9 A).
- BK-10 (i): a loss known before the disposition writes nothing. The new clause says the same and adds the case after it (9 B).
- Amendment 8, "the next admitted start": the archive-only start is the exception written there (6).
- V-20: a stored `quota_exceeded` is not among the exempted refusals (4, 9 A).
- Amendment 2, the checkpoint rule: it speaks of continuing a named task (8b).

**Contradictions that this text settles by a change:** Amendment 8 §14.2 with U4; §14.5 and R-20 with §14.4 (6). §14.4 step 3 with the truth after a passing outage (9 B). §6.2 with "send the same request again" (4, 9 A). Amendment 10's start "for any task and in any session" (8a) and warning "once" (8c). Core §10.5.1 (8d). **Left open:** F-B28-01 and -02 (D1 F-46.2, core §10.5.3): core question 5. F-B11-05: the parked Amendment 11. I found no new contradiction with D1 or D2; question 1 repairs a breach of D1 F-46 in the program.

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
- New code is needed for 1, 4, 5, 6 and parts of 8b, 8c, 8d and 9; W-56, W-58, W-59, W-61 and W-63 to W-68 are not met until then. No row was run in this form. F-B29-01 to -06 stay open in the built part of 9.
- Not here: keys or opened texts held for more than a minute (core question 4; F-A12-01 to -04, F-B23-01 and -05 stay open); what must follow a yes to a core question; questions of newer reports, not reviewed (P37R3, P32R2).
- **Not Codex's words,** beside ‡: the pointers in 9 A ii and iii; in 9 B "for another cause than a key-store outage" (twice); in 8c the changes to Amendment 10; fixtures and the mutants after Codex's sentences in the evidence rows.
- What would reopen it: a real collection of Chinese notes in which searches across marks matter (1); a wrong hit that comes only from a rule of another language (2); an outage that keeps a restore closed although nothing is wrong with its texts (9 B).

## Change map: draft 4 to draft 5

| Finding | Where it went |
| --- | --- |
| F-A12C-01 | 1, below the table |
| -02 | 6: §14.5, R-20, W-61 |
| -03 | "The first result", W-58, W-66, W-67; the pointers in A2 and A9 |
| -04 | 8b, W-63 |
| -05 | 8c, W-64 |
| -06 | 9 A: the cell of §14.3, the fence rule, W-66, the price (now in one table only) |
| -07 | 9 B: the clause on lost text, W-68, the owner's sentence |
| -09 | W-57, W-62, text 3, 8a, "With the core's questions" |
| -10 (wish) | Taken: one vote table, each price once, everything else behind the votes |

New besides: the sentences marked ‡ and "The trace". The D4 texts of 2, 3, 5, 7, 8d and 8e are as in draft 4.

## Sources

The lists in drafts 3 and 4 stand; new are:

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_12_Draft_4_2026-12-25.md` | `d9d780ca199e9ee69c55ed28c0b21c31d89bda9b39444ca2c875c8c77eaf0bc4` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_3_2026-12-25.md` | `4bf14f6fd21f1f4496d716ddf9ccd9c22e17183f7b037a916591d71c061ac135` |
