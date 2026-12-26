# D4 0.85 · Amendment 12, draft 6: nine questions and one line in the core

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

Tick a recommendation to adopt its text. Leave a tick blank to defer it. An alternative that changes the current rules needs its own draft before adoption. Leaving 6 blank leaves U4 and the start rule in conflict.

Any combination is possible; the prices stand below. "Built" means that code exists; this text accepts none. Votes 6 and 9 B address a SERIOUS CHALLENGE.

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
| 8b | What does a task page begin with if no task is named? | Use your overview start to choose the task. For that task use the newest checkpoint you may read and that is not suppressed, whoever wrote it. Lead with it and search its objective only when it is known to be open. A newer close or unreadable state can leave no lead or objective search. An allowed locator can still appear. With no starting checkpoint, show the overview’s seven-day changes without a task lead. Explicit continuation still shows the selected checkpoint, including a readable close. | In part |
| 8c | How often is an agent warned of checkpoints that it cannot read? | On each page with content | In part |
| 8d | What time does a page carry? **Also changes one line of the core** | The time of reading, or none | In part, not reviewed |
| 8e | How does a task page name its starting checkpoint? | In the content of the page | Yes |
| 9 A | The key store or the second machine does not answer. What are you told about a change? | How far it came, as far as that is certain | In part, with open findings |
| 9 B | The key store does not answer during a restore. Does the restore wait? | Yes | Being built |

**Words used.** "Han" characters are Chinese characters; a "span" is one passage of a note. An "analyzer" takes text apart for the word index, "E1"; a "route" is a way to a hit; "trigrams" are groups of three characters. A "checkpoint" is the saved state of a task. The "log" lists removals, corrections and restrictions. The "key store" holds the keys to the sealed texts. A "release fence" checks that nothing affected is still being sent. A "reissue" does an old open request anew. The "core" is the architecture text; its draft 6, with "core questions", is before you now.

**With the core's questions.** Use current rules until a core choice and its required follow-through take effect. Then use its rules for waiting replacements, surviving copies, restore waits, custody and hidden work. Required proof and archives still gate service and count against the time target.

### 1. Parts of Chinese words that are not found

**Today.** The Chinese analyzer indexes adjacent Han pairs within a span. With that route available and evaluated, a normalized run of two or more consecutive Han characters within one such span can be matched. A span boundary, another analyzer or an unchecked span can still limit the answer.

Some text is missed although it stands in the note: characters mixed with a digit, a letter or a mark that begin or end inside a word ("成，然后" in "完成，然后部署"), and a single character ("部" in "部署"). The answer can then say that nothing was found.

**1. Store no more, and say it (recommended).** The answer becomes true, the index stays. It says "not evaluated", why, and how to ask better. **The price:** no clear no when a Chinese note that you may read leaves open a part of your search that matters; how often is not measured. Missed pieces of 3 to 6 characters in the trial: 4 of 60 in shared notes, 124 of 812 in other Chinese notes, 131 of 2,844 in generated notes.

**2. Also store trigrams, for notes in shared characters only.** Misses 0, 124 and 131 of these. None of the 41 generated notes was tagged "shared characters". The index of the test notes grows by 6 %.

**3. Also store trigrams for every span using the Chinese analyzer, including simplified and shared-script spans.** Misses none of these pieces of 3 to 6 characters. Adding trigrams to every Chinese-analyzer span increased E1 size by 44% on the 45 fixed notes and 90% on the 41 generated phrase-bank notes. CPU for the 28 lookups rose 15% and 23% respectively. The tested benefit was for mixed fragments, including mixtures with letters, digits or marks. Single characters remain outside that fix.

Adding trigrams can give two byte ranges for one occurrence. In the trial, one ranged over “接口” and the other included the full stop. Either trigram choice needs a rule for how to show those ranges. The fragment counts are for distinct strings within each tested span. The trial excluded long spans that needed multiple parts.

Both trigram choices still missed 4 of 6 two-character strings that were not both Han in the fixed shared-script spans and 44 of 60 in the fixed simplified spans. Both still miss single characters. These are fixture counts. Both require rebuilding the affected index. On the padded fixture, median build CPU was 0.693 s with the current rules, 0.865 s with shared-script trigrams and 1.091 s with both. The displayed gains need the query to use the trigram route. A known hit can stand alongside an incomplete total. A narrower query rule can leave some of the measured gains unavailable.

Choices 2 and 3 need the sentence of choice 1 too. On the padded fixture the index became about 2.5 and 4.7 times as large and searches about 32 % and 67 % dearer. (Report P34R; small, partly artificial data.)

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

**Today.** A note saved before its language was known has the script "unknown". It keeps that if you correct its language to Chinese and its characters are the shared kind: "部署" is not found, and the answer says "not evaluated". If the key store is away at that moment, this can happen to any Chinese note. Nothing repairs it by itself.

**1. Find out the script when you correct (recommended).** "部署" is found, as in other notes in shared or simplified characters. Clearly traditional notes still need three characters. A recorded simplified or traditional script stays; so does any script if the text is lost. **The price:** If a temporary read fault stops the script check before a new correction is logged, that attempt changes nothing. Retry with the same request ID after repair. A successful correction updates the search rules for that span. A scope closed to ordinary changes still refuses the correction.

**2. As now.** You have to know that you must correct to `zh-Hans` instead.

It works for notes and messages, not for additions to a note.

### 5. The author in the shortest view of a checkpoint

**Today.** If a page has little room, a checkpoint is shown in its shortest form, without its author. By Amendment 10, continuing a task can start from a colleague's checkpoint. The overview also names a checkpoint as its start, in a line of its own. D4 §10.8 asks for the author in neither place.

| Choice | What it means for your data |
| --- | --- |
| **1. Name the author of a checkpoint in both places (recommended)** | An agent sees at once whose state it goes on from. **The price:** The author takes room on each line that needs it, including both lines when the starting and leading checkpoints are shown together. |
| 2. Name the author on every line of the shortest view | Room on every line, so fewer lines fit a page. Some lines name the author already (D4 §11.1), and that stays in every case |
| 3. Leave the author out and say so in TE-02 | Nothing changes. The author is seen one step further, in the longer view |

*Reason:* only at a checkpoint does the missing name mislead the work that follows.

### 6. The safety copy before a restore

**Today.** Before `upms restore` replaces your present memory by an older archive, it starts that memory for a short time to write a safety archive of it. The log can hold an open change: asked for, but without a recorded result when the service ended. A normal start carries it out if still allowed, or voids it. The short start does the same, but a ratified test (U4) expects that it decides nothing. Both cannot hold.

**1. The short start decides nothing (recommended).** The safety copy preserves the old request without settling it. The restore can use a decision in its chosen log or a recorded outcome allowed for that replay. An outcome present only in the safety copy need not settle a restore from an older archive. Without usable evidence the affected area can stay closed. Later recovered evidence or your resolution can clear that hold. Other restrictions still apply. **The price:** that possible hold, new code and the wait below. If you give up earlier, the next normal start decides.

**2. The short start decides.** The start may carry out or void an old request before replacing the memory. Replay follows a recorded result that it is allowed to use. Other unresolved work can still need your decision. This option needs its own U4 text. Less code.

**The wait.** The default log-prefix wait can add ten minutes to the rest of the archive and restore work. If an operation in the prefix is deliberately left undecided, the otherwise successful archive waits to expiry and lists it as undecided. The wait counts against any restore time target.

### 7. What counts as a save

**Today.** You decided that removals always go before saves (D-221, default g). The text does not say what a save is.

| Choice | What it means for your data |
| --- | --- |
| **1. What is written down (recommended)** | Captures, checkpoints and coordination saves, including fresh key offers and closes, yield before they start committing. Removal work already admitted can finish its changed-set preview. Ordinary session open, non-barrier settings and standalone preview are outside this save rule. **The price:** A save can wait without end during sustained removals, and work already committing can delay a removal. |
| 2. Everything that writes | While removals keep coming, an agent could not even open a session. The preview that belongs to a removal would wait for that same removal |

"Captures" are notes, messages and files; "coordination saves" are obligations and decisions, and a "key offer" is the program's first proposal of a name for one.

### 8. What an overview says about itself

The overview shows the state of the memory and the changes since a starting checkpoint. The task page (`get_context`) is where an agent begins or continues a task.

| | Today, as built | Recommended, and its price | The other way |
| --- | --- | --- | --- |
| **8a** | At your last checkpoint in that area | The same. Without one it shows the last 7 days, which can be less than a start from an older checkpoint elsewhere | At your last one in any area |
| **8b** | With the task you saved last, if it is still open; it also searches for its objective | As in the first table | With no checkpoint. The agent then has to ask for the task |
| **8c** | On each page with content: "a newer checkpoint that you cannot read may exist" | The accepted rule gives the checkpoint warning once to the session. With 8c it uses room on each content page, about 23 tokens in the observed case, so fewer items can fit. If core Q5’s recommendation and its required changes take effect, either vote here gives way to its longer notice and fit rule. That rule covers empty pages and gives a status warning on direct answers with readable coordination content. The notice can take all the room for content. A bare recovery reply carries no warning. | Once to the session |
| **8d** | The merged program: the time of reading; on an out-of-date page the time of the newest change it shows. A newer piece: nearly as recommended | The time of reading, and none if the page is out of date or was cut short by the deadline. Such a page does not say how old it is; it says that it is out of date or cut short, and its position if known | As in the merged program. After a clock is set back, or a cut in the middle, the time was wrong |
| **8e** | In the content of the page. A second, coded field was taken out | The same, in data and text. A program outside that reads the field would miss it; how many do is not known | Put the field back: about 65 tokens on each page in one test |

**8d changes the architecture text by one line.** Your yes is a yes to that line and to the D4 text; your no leaves both as they are.

### 9 A. The key store or the second machine does not answer: a change

**Today.** While the key store is out of reach, reading is refused. The text does not say what you are told about a half-done change.

| The key store fails | The answer, and what you do |
| --- | --- |
| before your change is in the log | "Not available." If we can prove the request never entered the log and had no effect, retry the same request after repair. If we cannot yet tell, the reply says unavailable without saying what happened. |
| after that, before the log holds the decision | "Pending", the number of the request, and the result if it is certain and you may know it. No confirmation. Send the same request again; it is not carried out twice |
| when only the stored answer to a decided change cannot be opened | The recorded result, and that the details cannot be read now. Ask later |
| when a deletion is in force and out of every answer, and only the receipt cannot be written | Its number and state, and that the receipt is missing |
| when only the release fence is unfinished | If that lasts too long: that the deadline was missed. A decision in the log does not confirm a deletion, correction or redaction while its release fence is unfinished. Retry the same request. Any restriction already in force stays. |

If the second machine, with its copy of the memory, blocks a change, you are told so, and "pending" by the same rule. Once your change is saved there, the log can finish it alone.

**1. Say how far it came (recommended).** You know whether to repeat a request. **The price:** New code. A restriction can already apply while a request is pending or its receipt is unavailable. A retry uses the same request and does not reset a missed fence deadline. If core question 1 takes effect, a saved replacement may still be waiting to open.

**2. As now.** The text leaves open what you are told.

### 9 B. The key store does not answer: a restore

**Today.** A restore may treat an entry that it cannot read just now as if it could never be read: the area is closed, or a text is called lost.

**1. The restore waits (recommended).** It stops at that step, says so, and goes on there later. The outage alone closes no area and calls no text lost. A truly lost text is still reported.

**2. As now.** No such wait, with the risks named below.

**The price and the way out.** There is no promised end to the pause. Service can stay closed indefinitely, and the whole wait counts toward the four-hour target after loss of a replica-protected site. Repair the dependency and retry, or abandon this restore and start a new authorized attempt that meets the same proof, deletion and admission rules. Continuing under the old wording can fail or open with containment or a premature report of loss. A pause may be recorded as a diagnostic.

The pause applies to blocked replay and to a blocked reissue step. In a reissue, an old request already set aside stays set aside if the replacement cannot be used. A replacement with a recorded outcome keeps that outcome. Unrelated lawful service can continue during reissue. Earlier restrictions and ordinary log ordering still apply.

# The texts, for the reviewer

SSDP 7.2.1 · D4, evidence and, in 8d only, one line of D3. Votes 2, 3, 5, 7, 8a, 8d and 8e passed Codex's fourth review; the others are repaired since. Nothing here is needed for a vote. "Old" is the exact text, found once in the named file; no file is edited. **‡ marks a sentence of mine for which Codex gave no wording.** W-60 stays unused: older texts give that number to another case.

**To split a vote off,** take out its row in the first table, its block "###" above (for 8a to 8e its row, for 8d also the line under the table) and its block "## Text" below. No other block changes, but for these shared sentences:

| Shared text | Needs |
| --- | --- |
| "Text S", the first result (§6.2, C-6.2-8, V-20) | 4 or 9 A. Its sentences that begin "With question 4" or "With 4" need 4, those that begin "With question 9 A" or "With 9 A" need 9 A |
| The core's line in §10.5.1 | 8d, and 8d needs it |
| What the overview is (first sentence of 8) | Any vote from 8a to 8e |
| What the task page is (second sentence of 8) | 8b or 8e |

| File | SHA-256 | Where, and for which vote |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §6.2 (4, 9 A); §§9.1, 10.4 (1); §9.1 (2); §§9.1, 9.2, 14.6, R-24 (3); §12.3 (4); §10.8 (5, 8b); §14.5, R-20 (6); §11.1 (8c); §11.3 (8d); §12.2 (8e); §§14.2, 14.3, 15 (9 A); §§14.2 (d), 14.4 (9 B) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | new rows W-56 to W-59 and W-61 to W-68 in §4.10; C-6.2-8, V-20 (4, 9 A); BK-10 (b), C-14.5-20 (6); KMS-1, RL-1, C-14.3-9 (9 A); BK-10 (c), (h), V-61, C-14.4-7, -11, -13, -26 (9 B) |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | its TE-02 (5) |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its §14.2 (6) |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | two rows of its §18 (9 A); its §14.6 (9 B) |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` | its §9.1 (2), default g (7), §11.1 (8a, 8c), W-47 (8c) |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` (the core) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | **one line in §10.5.1, only with 8d** |

D4 and evidence are in force by D-209 with Amendments 1 to 10, the core by D-208.

**Scientific record: none material,** because these are rules for search, display, recovery and access; no meaning of D1 or method of D2 changes. Each block says what is kept and shown, for whom, and whether the owner ordered it. "Goes with the vote" means: it binds only with a yes; a review cannot accept it.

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

> | W-56 | §§9.1, 10.4; D1 F-46 | Parts of Chinese words | One note "完成，然后部署", all tiers built, tagged by the real splitter and, on a copy, corrected to `zh-Hans`. Positive hits: "然后部署" and "部署。". Mixed or one-Han fragments: "成，然后", "成，" and "部" → not evaluated, with the added sentence, in data and text. Assert the two real span tags on separate copies. On the served path, test each mixed or one-Han fragment as one lexical atom and negate only those three unknown atoms for the negative refusal checks. With `回滚`, the positive plan states absence and `NOT 回滚` matches the note. Check the original byte ranges of both positive hits, excluding the trailing full stop from the Han range. Use `OR` for the known-hit and undecided-atom case, with a separate eligible possible match to show why the total is incomplete. Verify the actual postings skip and the delta separately. Compare the hidden-only fixture with absence at equal work, in both forms, and fail any hidden count or hint. A mutant that treats all negations as undecided must fail. Run with 2 declined and with it adopted. Verify each legal prune independently under D2 §3.3 and check coverage separately. The reference must distinguish a known nonmatch from an atom left unknown. Further mutants: a skipped span counted as evaluated; the rule for one of the two tags only |

Repairs a breach of D1 F-46 in the program (F-B21-02). *Kept and shown:* "not evaluated", its reason and the hint. *For* the owner or an agent: "Is it really not there?" *Ordered:* yes (core §17.2).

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

*Kept and shown:* nothing new.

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

*Kept:* the number of the rules. *For* the program: "Must this be built anew?" *Ordered:* yes (D-221).

## Text 4

It needs "Text S".

Old (D4 §12.3):
> in place of a detection confidence, and history shows both.

New:
> in place of a detection confidence, and history shows both. On correction to bare `zh`, retain a recorded `Hans` or `Hant`. Otherwise, for available text with Han, use `Hans` or `Hant` when the versioned classifier distinguishes the form, and `Hani` when it does not. For text with no Han, or a payload established to be unavailable, retain the recorded script and report any applicable coverage limit. If a retryable read failure prevents classification, refuse before logging the correction and allow the same request to be retried. A later successful retry starts one generation. The classifier uses fixed character tables. It is not a processor. It may run for an otherwise admitted owner correction in §14.6 containment. An ordinary correction to a scope closed as `restore_unresolved` is refused under §14.4 and Amendment 9 A8.

Evidence §4.10 adds:

> | W-58 | §§9.1, 12.3 | A correction to `zh` | Spans stored as `und`/`Zyyy`: "部署", "网络部署", "後續部署", "2026"; and "部署" stored with script `Hant`; the last three each in a scope of its own. Correct each to `zh` → `Hani`, `Hans`, `Hant`, `Zyyy`, `Hant`. After the rebuild "部署" finds the first two, and coverage names, scope by scope, the third and the fifth as not evaluated. A repeated request and a late result of the earlier generation (Q4-5) leave the corrected script. In addition to the stated copies, keep a recorded `Hant` when the available bytes would otherwise classify as `Hans`. On another copy fail only the key-store read of a `Zyyy` Han span. Assert unchanged tag, generation and log. Restore access and retry the same request. Assert `Hani`, one new generation, and the exact hit after rebuild. A permanent missing-payload control keeps its recorded script and its unavailable coverage. Run the outage and same-ID retry with 9 A declined. Take a scope in §14.6 containment and one closed as `restore_unresolved`. Exercise those two scopes separately. In the former require the same tags and no identifier run. In the latter require `restore_unresolved` and no read for classification, tag change, generation or log entry for the request. Also block classification with retryable non-key-store I/O and require the same unchanged state and one generation on same-ID retry. Mutants: `Zyyy` kept for the first; `Hant` replaced by `Hani`; the outage stored as a final `Zyyy` |

*Kept and shown:* the script, old and new. *For* the owner: "Did my correction take effect?" *Ordered:* yes (core §17.2).

## Text S (4 or 9 A): the first result

It settles D4 §6.2, which stores the first result of a change, an error too, against "send the same request again".

Old (D4 §6.2):
> Same `request_id` and same argument digest returns the first result; same `request_id` with a different digest returns

New:
> A same-ID, same-argument retry follows the existing binding and returns the first recorded result when established and authorized, under the current delivery bounds and release checks. Where an applicable rule makes an earlier reply provisional or attempt-only, that reply does not become the first result. The same `request_id` with a different digest returns

Old (D4 §6.2):
> is the same request: it returns the first result, delivered under the current bounds of §10.10

New:
> is the same request. A same-ID, same-argument retry follows the existing binding and returns the first recorded result when established and authorized, under the current delivery bounds and release checks. Where an applicable rule makes an earlier reply provisional or attempt-only, that reply does not become the first result. It is delivered under the current bounds of §10.10

Old (D4 §6.2):
> The first result of every mutating call, success or error, is stored as

New:
> The first result of every mutating call, success or error, except for the provisional and attempt-only replies expressly named in this section or §18, is stored as

Old (D4 §6.2):
> (core §12.4: what outlives deletion carries no payload).

New:
> (core §12.4: what outlives deletion carries no payload).
>
> A retryable refusal expressly exempted below is a reply for this attempt. It does not become the request’s first result. With question 4, this applies to a new bare-zh correction refused before logging because a retryable read blocked classification under §12.3. With question 9 A, it applies to a key-store or data-replica refusal under §14.2 or §14.3 before any authenticated operation entry exists in either enabled log copy and before any canonical outcome or effect for that request.
>
> Before offering a fresh attempt, establish those conditions under normal admission serialization. Honor any existing request binding, including in-flight work. If absence or rollback is uncertain, reconcile first. Until then, use the applicable dependency refusal, without claiming that the request had no effect or acknowledging success. A retry uses the same tenant, authorized principal, request ID and logical arguments. A bound ID with different arguments conflicts. An existing entry or canonical outcome follows the existing-request path without another effect. Recheck authority before any new effect or disclosure. Staging and content-free attempt accounting may remain under their own rules.

Old (Evidence, C-6.2-8):
> First result (success or error) of every mutating call stored as a result record

New:
> Store the first terminal success or error, subject to the explicit exceptions in §6.2 and §18

Old (Evidence, C-6.2-8, note):
> V-20 (1.3) exercises: Error results of non-logged mutating calls are never retried;

New:
> V-20 exercises the stored quota refusal. W-37 exercises the unstored capture identifier refusals. With 4, W-58 checks its classification refusal. With 9 A, W-66 and W-67 check their dependency refusals and provisional phases;

Old (Evidence, V-20):
> | Error results of non-logged mutating calls are never retried |

New:
> | Store the first terminal success or error, subject to the explicit exceptions in §6.2 and §18. |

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

*Kept and shown:* the author, already stored. *For* an agent: "Whose state do I continue?" *Ordered:* goes with the vote.

## Text 6

SERIOUS CHALLENGE SC-P36R-01, open until the owner decides: D4 §14.2 as Amendment 8 words it, against its test U4; §14.5 and R-20 against §14.4.

Old (Amendment 8, its new text of D4 §14.2):
> and the rules above, against the state at that start.

New:
> and the rules above, against the state at that start. A start solely to take the required pre-restore safety archive is non-serving. It may verify and copy existing log evidence and record the archive under §§14.1–14.5. It does not execute, void, disposition or newly decide any pre-existing operation that lacks a decision, directly, in the background or while configuring or recording the archive. Preserve any recorded outcome and decision. The manifest records which decisions the copied prefix lacks. Resolve each entry by §14.4 step 3 from usable outcome and decision evidence allowed for the selected replay. A manifest entry alone does not establish containment. Preserve conflict and unreadability handling. Absent conflict or unreadability, leave the entry unresolved only when the selected replay lacks both usable outcome and decision evidence. If restore is abandoned before cutover, the next ordinary admitted start follows §14.2.

Old (D4 §14.5 step 4):
> It copies a **decision-closed prefix**: a log position `P` such that every operation entry at or before `P` has its decision at or before `P` (SC-D443-01).

New:
> The writer seeks a decision-closed prefix. At expiry it copies the frozen prefix and lists every operation position for which that prefix contains no decision. A prefix is decision-closed at a log position `P` when every operation entry at or before `P` has its decision at or before `P` (SC-D443-01).

‡ Old (D4 §14.5 step 4):
> Restore contains those entries' scopes (§14.4 step 3), and

New:
> Restore decides those entries under §14.4 step 3 from the evidence allowed for the selected replay, and

Old (D4 §24, R-20):
> The log is copied through a decision-closed prefix, so entries after the cut are applied or skipped by their own decisions. An archive whose prefix did not close within the bound lists its undecided entries, and restore contains their scopes (§14.4 step 3)

New:
> The writer seeks a decision-closed prefix. At expiry it copies the frozen prefix and lists every operation position for which that prefix contains no decision. Entries after the cut are applied or skipped by their own decisions. The manifest records which decisions the copied prefix lacks. Resolve each entry by §14.4 step 3 from usable outcome and decision evidence allowed for the selected replay. A manifest entry alone does not establish containment. Preserve conflict and unreadability handling. Absent conflict or unreadability, leave the entry unresolved only when the selected replay lacks both usable outcome and decision evidence.

Old (Evidence, BK-10 (b)):
> restoring it contains those entries' scopes.

New:
> for restoring it: The manifest records which decisions the copied prefix lacks. Resolve each entry by §14.4 step 3 from usable outcome and decision evidence allowed for the selected replay. A manifest entry alone does not establish containment. Preserve conflict and unreadability handling. Absent conflict or unreadability, leave the entry unresolved only when the selected replay lacks both usable outcome and decision evidence.

Old (Evidence, C-14.5-20):
> restore contains their scopes

New:
> The manifest records which decisions the copied prefix lacks. Resolve each entry by §14.4 step 3 from usable outcome and decision evidence allowed for the selected replay. A manifest entry alone does not establish containment. Preserve conflict and unreadability handling. Absent conflict or unreadability, leave the entry unresolved only when the selected replay lacks both usable outcome and decision evidence

U4 keeps its words. Evidence §4.10 adds:

> | W-61 | §§14.2, 14.4, 14.5; U4 | The start that only archives | `upms restore` over a stopped instance with one entry that has no decision. Force the temporary-target and archive-recording paths. Inspect canonical effects and both log and verified manifest by identity before replay. With no outcome or decision, require `undecided` and the exact position, then `restore_unresolved` and refusal in that scope after replay. Recorded-outcome copy: Verify that the safety snapshot holds the outcome and its manifest lists the undecided position. In a separately authorized replay with that archive selected as the source, require the recorded outcome once and no unresolved entry at that position. With an older source selected, put the outcome only in the safety snapshot and withhold the decision from the selected log. Require the older source to remain selected and the entry to stay unresolved unless another outcome source is authorized by the governing restore rules. Keep U4’s independent donor, purge and admission checks. On a fresh copy abandon before cutover and require one ordinary resolution. Use a controlled clock for a frozen-prefix check at expiry. Mutants: the start decides the entry; a later logged write of that start decides it |

*Kept and shown:* the open change, in the archive's list and, if still open, the restore's. *For* the owner: "What must I decide?" *Ordered:* yes (D4 §14.4).

## Text 7

Old (Amendment 10, default g):
> Today the program lets a save go first after 60 s; that exception goes |

New:
> Today the program lets a save go first after 60 s; that exception goes. In default g, saves are capture and coordination writes, including new coordination key offers. |

Evidence §4.10 adds:

> | W-62 | §16; W-55 | What gives way | The trajectory of W-55 with a note, a coordination record, a close and a fresh key offer waiting beside two removals → both removals commit before all four, by commit position. A removal whose confirmation has to make a changed preview, with a second removal waiting → it makes the preview and ends. Confirm the fresh preview on a separate copy, and that each save later commits once. Mutants: a fresh key offer goes first; the preview inside a confirmation waits for a removal |

*Kept and shown:* nothing new.

## Text 8a

Old (Amendment 10, §11.1):
> since the watermark of that task's checkpoint by §12.2 instead),

New:
> since the watermark of that task's checkpoint by §12.2 instead) (L1 selects the reader’s latest eligible own checkpoint in the shown scope. If there is none, apply the seven-day fallback in that scope.),

Evidence §4.10 adds:

> | W-63 (a) | §§11.1, 12.2 | The start of one area | The reader has checkpoints in two scopes, the later one in the second → L1 of the first starts at the one there, L0 at the later one, L1 of a third scope at 7 days. Test 8a and 8e separately. Mutant: L1 starts at the later one |

It narrows Amendment 10's start "for any task and in any session" for the overview of one area. *Kept and shown:* the start. *For* an agent: "Since when?" *Ordered:* yes (core §17.2).

## Text 8b

Old (D4 §10.8):
> nothing is silently dropped (O3; §24 reading R-9) |

New:
> nothing is silently dropped (O3; §24 reading R-9). Without `task_ref`, use the L0 overview start. For its task, select the latest checkpoint by any author that the reader has read rights to and that is not suppressed, under §12.2. Lead with it and search its objective only when its state is established open. A payload-unavailable checkpoint can keep its authorized locator. Explicit continuation still starts from the checkpoint selected under §12.2, including a readable close. At the seven-day fallback there is no checkpoint-selected task, no promoted checkpoint and no task-objective search. |

Evidence §4.10 adds:

> | W-63 (b) | §§10.8, 12.2 | The task page without a task | `get_context` without a task → the start of L0, and first the latest checkpoint of that task that the reader may read and that is not suppressed, also by another author, with hits for its objective if it is open. Add a latest readable close over an older open checkpoint. Require neither a promoted checkpoint nor a search of the older objective in taskless context. Require the close in explicit continuation. On separate copies make the latest checkpoint hidden, suppressed, and payload-unavailable. Compare checkpoint selection for hidden and suppressed copies with absence at equal work. Require no open lead or objective when the selected checkpoint’s status cannot be read. On the unavailable copy, make the newest permitted checkpoint’s payload unreadable over an older open checkpoint. Assert no lead and no search for the older objective. Keep the authorized locator where it would otherwise be shown. Keep the hidden and suppressed comparisons and the explicit continuation control. At the seven-day fallback there is no checkpoint-selected task, no promoted checkpoint and no task-objective search. Exercise this with 8b alone, with an eligible checkpoint by another author but none of the caller’s own. Keep the distinct named-task control. Mutant: a closed one leads |

*Kept and shown:* the leading checkpoint, already stored. *For* an agent: "What was I doing?" *Ordered:* yes (core §17.2).

## Text 8c

Old (D4 §11.1):
> The L0 coverage line always includes:

New:
> Each agent overview or context page carrying content includes the fixed checkpoint warning once in data and once in text. Reserve its room before packing. If no lawful content page fits, use bounded recovery. Once core question 5 and its required follow-through take effect, its full placement and fit rule governs even if 8c was declined. It covers empty pages, requires only the status sentence on a direct answer carrying readable coordination content, and leaves a bare recovery envelope without a notice. The L0 coverage line always includes:

Old (Amendment 10, §11.1):
> an agent session gets once, with or without an open task, the line "a newer checkpoint that you cannot read may exist";

New:
> the agent warning "a newer checkpoint that you cannot read may exist" follows §11.1’s placement and fit rule;

Old (Amendment 10, W-47):
> In each case, and with no open task, the agent session gets the warning exactly once.

New:
> Assert the warning where §11.1 places it, including with no open task. Keep the visibility comparison.

Evidence §4.10 adds:

> | W-64 | §11.1; W-47 | The warning | W-64 checks initial, continuation, source, deadline-cut and no-open-task pages, the owner control, and the recovery-only result when no lawful page fits. It retains W-47’s separate hidden-checkpoint checks. With 8c alone require one checkpoint sentence in each form on each content page and no warning in a bare recovery reply. With core Q5’s recommended rule in force, alone and with 8c, require the two sentences once per form on overview and context pages, including empty pages, only the status sentence in a direct answer with readable coordination content, the notice with recovery when it fits but a permitted item does not, and no notice when only the envelope fits. Keep the owner and equal-work hidden controls. Fail a checkpoint-only notice under effective Q5. Mutants: first page only; data only |

It changes Amendment 10's "once". F-B28-01 and -02 (D1 F-46.2, core §10.5.3) stay open: core question 5. *Kept and shown:* the warning. *For* an agent: "Can I take this for the last state?" *Ordered:* yes (D-221).

## Text 8d

SERIOUS CHALLENGE, open until the owner decides: core §10.5.1 asks for an "as-of" and does not say what stands on a page that is not current.

Old (D4 §11.3):
> and no current consistency token (core §10.5.3, T46, T56).

New:
> and no current consistency token (core §10.5.3, T46, T56). `as_of` is the observed UTC read time of a current view. It asserts neither commit order nor historical completeness. It is null for a stale or deadline-cut view. Report the opaque position if established, and retain coverage and restore-gap notices. A completed page with more rows to follow may still be current.

**One line in the core (D3), only with 8d.**

**8d changes the architecture text by this one line.** The core asks for an "as-of" on the root overview and does not say what stands there if the view is not current. Your yes to 8d is a yes to this line and to the D4 text above; your no leaves both as they are. Neither can be taken alone. No question of the core's draft 6 touches the line.

Old (Core §10.5.1, row "L0 root hub"):
> glossary pointer (§5.8); coverage and as-of |

New:
> glossary pointer (§5.8); coverage and as-of position when established, with read time for a current view |

Evidence §4.10 adds:

> | W-65 | §11.3; core §10.5.1 | The time of a page | At the outgoing L0, L1 and context data and text, test current, stale, pre-snapshot, post-snapshot and final-packing expiry separately. Check the UTC observation on a current page across a backward clock step and an in-flight commit. Assert null and no current consistency token on stale or deadline-cut pages, position unavailable before a cut is established, and the actual opaque position after it. Add a current paged result with continuation and a current restored snapshot whose historical gap is still disclosed. A mutant that uses a commit timestamp or keeps the time at final-packing expiry fails. |

*Kept and shown:* the time. *For* an agent: "How current is this?" *Ordered:* yes (core §17.2).

## Text 8e

Old (D4 §12.2):
> the checkpoint plus changes since it (core §10.2).

New:
> the checkpoint plus changes since it (core §10.2). `get_context` names the actual starting checkpoint in the projected content, in data and text. If its payload is unavailable, use an authorized locator. The operation may omit `checkpoint_watermark`.

Evidence §4.10 adds:

> | W-63 (e) | §§10.8, 12.2 | The name of the start | Each `get_context` with a start names it in data and text, by a locator if its payload is unavailable. Mutant: the name left out |

*Kept and shown:* the name of the start. *For* an agent: "Since when?" *Ordered:* yes (core §17.2).

## Text 9 A

It needs "Text S".

i. Old (D4 §14.2 step 4):
> append; **then** acknowledge the caller.

New:
> append. Deliver the result under §§6.2 and 13.2 and this section’s outage rules.

Old (D4 §14.2 step 4):
> is appended through step 2; and the caller gets that result.

New:
> is appended through step 2. Deliver the result under §§6.2 and 13.2 and this section’s outage rules.

Old (D4 §14.2):
> until the operation is resolved, and the stored result after.

New:
> until the operation is resolved, and the stored result after, under the rules that follow.
>
> **Outage of the key store.** If a key-store outage blocks a previously unlogged change before an authenticated operation entry exists in either log copy, return `payload_unavailable{reason:kms}`. There is no canonical effect or pending operation for that change. For an authenticated logged request whose durable decision the outage prevents, add `pending:true` and `request_id`. Include the canonical `outcome` only when independently established and authorized for this caller. As with an undecided request during a log-copy outage, this reply is not an acknowledgement. Retry with the same ID and logical arguments under §6.2.
>
> A log decision alone cannot acknowledge a barrier. Apply §13.2 before acknowledging or returning a completion receipt. If the fence missed its deadline, report `barrier_deadline_failed` under that section with its original deadline and restrictions. Where only a decided result is inaccessible during an outage, use `payload_unavailable{reason:kms}` with the authorized recorded outcome when independently established. Preserve the receipt identity and apply the ordinary release checks. For a deletion with a durable decision and clear fence, give its authorized ID and status if only receipt sealing fails. An absence of a logged entry may be asserted only after the §6.2 pre-entry checks.

‡ Old (D4 §15):
> barriers still apply;

New:
> barriers still apply, and a change is answered by §14.2;

Old (Evidence, KMS-1):
> | Stop the KMS; read payloads; commit a deletion barrier; restart the KMS |

New:
> | Stop new payload and receipt access while keeping the log path and required durability usable. Read payloads; commit a deletion barrier; restart the KMS. Require the deletion barrier and purge accounting to stand. On separate copies, block the initial log step and hold a release fence past its deadline after a durable decision. Require no acknowledgement at either cut, no added effect where admission is proved absent, and an unchanged restriction and deadline where the barrier committed. Retry the same binding after repair and check one effect. Test an unknown append and the authenticated one-copy control separately. |

‡ Old (Evidence, KMS-1):
> the barrier still commits and is enforced;

New:
> the barrier still commits and is enforced, with the reply of §14.2;

ii. Old (Amendment 9, A2, §18):
> so the same request may be sent again |

New:
> so the same request may be sent again. Also a change during a key-store outage, by the cases of §14.2; for its retry, §6.2 |

iii. Old (D4 §14.3):
> | Data replica only | Wait or fail: their canonical commit needs the replica | Not acknowledged: `replica_unavailable` (core §13, "Capture or payload cannot commit") | Not released: `release_unavailable` (core §13, "Release record cannot commit") |
> | Both (for example a shared transport) | As above | As above | As above |
>
> The profile binds the two services to separate endpoints

New:
> | Data replica only | If required data durability is unconfirmed, use the cases below. After durability is established, a healthy log can finish the decision even while the data replica is down. | Not acknowledged: `replica_unavailable` (core §13, "Capture or payload cannot commit") | Not released: `release_unavailable` (core §13, "Release record cannot commit") |
> | Both (for example a shared transport) | Keep the capture and release restrictions of the data-replica-only row. For a change, report the dependency that blocks its next required phase. At a required log step blocked by the log copy, use §14.2. At a canonical step blocked by the data replica, or while that replica prevents confirmation of required durability before the decision, use the data-replica rule. A change cannot be acknowledged without every required copy and a clear release fence. | As above | As above |
>
> If the data replica blocks a change, return `replica_unavailable`. Add `pending:true` and the request ID only for an authenticated operation entry still awaiting a durable decision because of this fault. Add the authorized canonical outcome only if established. Apply the existing capture, release, log-copy and post-restore admission rules to their own cases.
>
> The profile binds the two services to separate endpoints

Old (Amendment 9, A9, §18):
> (§8.2, §14.3). Also, after a restore

New:
> (§8.2, §14.3). Also a change that the data replica blocks, by the cases of §14.3; for its retry, §6.2. Also, after a restore

Old (Evidence, C-14.3-9):
> Both unreachable: as replica-only

New:
> Keep the capture and release restrictions of the data-replica-only row. For a change, report the dependency that blocks its next required phase. At a required log step blocked by the log copy, use §14.2. At a canonical step blocked by the data replica, or while that replica prevents confirmation of required durability before the decision, use the data-replica rule. A change cannot be acknowledged without every required copy and a clear release fence.

Old (Evidence, RL-1):
> (b) and (c) captures `replica_unavailable` and recall `release_unavailable`, nothing acknowledged or released without its copies;

New:
> (b) and (c) captures `replica_unavailable` and recall `release_unavailable`, nothing acknowledged or released without its copies. Split the post-commit cases. In one, confirm replica durability before taking replica service away and finish the decision on the healthy log. Then fault the log separately at that cut and require the logged refusal. In the other, withhold required replica confirmation and require the replica refusal. Inspect independently recorded durability, decision and wire fields. Preserve the capture, recall and W-39 controls;

Evidence §4.10 adds (W-66 for i and ii, W-67 for iii):

> | W-66 | §§6.2, 13.2, 14.2, 15, 18; KMS-1 | A change while the key store is out | `correct`, `redact`, `set_session_grant` and `delete_confirm`, with the outage at the initial log step, between entry and commit, between commit and decision, and after the decision. Cross the cuts on fresh copies with independently checked log copies, canonical rows and fence state. Include uncommitted, committed and void outcomes, a committed deletion with its fence held, and a clear fence with only receipt sealing failed. Retry under the same authorized binding, with wrong arguments and a caller no longer authorized as controls. Check one operation and one effect where committed and no effect for void. Attempt a new release after the restrictive commit and require refusal of the affected text. Hold a prior send right and require no acknowledgement while it blocks the fence under §13.2. Hold a prior send right for a correction or redaction as well as for deletion after a durable decision. Retry that same binding after release ends and require one effect. Stop new payload and receipt access while keeping the log path and required durability usable. Require the deletion barrier and purge accounting to stand. On separate copies, block the initial log step and hold a release fence past its deadline after a durable decision. Require no acknowledgement at either cut, no added effect where admission is proved absent, and an unchanged restriction and deadline where the barrier committed. Retry the same binding after repair and check one effect. Test an unknown append and the authenticated one-copy control separately. For W-66 and W-67: Retry the pre-entry refusal with the same ID after repair and assert one entry and one effect. Also overlap a same-ID retry with a delayed append. Require one entry and at most one effect, conflict for changed arguments of a bound request, and refusal without phase disclosure to a caller no longer authorized. An unconfirmed append with an authenticated entry in one copy follows the logged path. Mutants: `pending` left out; `pending` before the entry; an outcome before independent evidence of that outcome, including a valid void with no applied change; the refusal before the entry stored as the result |
> | W-67 | §§14.2, 14.3, 18; W-39 | A change while the data replica is out | With the log copy and key store healthy, take the data replica down before append and after append but before confirmed canonical durability. Derive the phase from authenticated entry, canonical outcome and durable decision separately. Split the post-commit cases. In one, confirm replica durability before taking replica service away and finish the decision on the healthy log. Then fault the log separately at that cut and require the logged refusal. In the other, withhold required replica confirmation and require the replica refusal. Inspect independently recorded durability, decision and wire fields. Preserve the capture, recall and W-39 controls. Keep capture and W-39 without pending and exercise the log-copy-only control with recall still served. Retry to one effect. The retry checks of W-66 apply. Mutants that always emit pending, omit the request ID, or wait for the data replica when only the independent log decision remains must fail. |

"The request stays pending" in §§12.3 and 13.2, T02 and Amendment 4 means not confirmed; the log's `pending` is another thing. *Kept and shown:* how far a change came. *For* the owner or an agent: "Did it take effect? Send again?" *Ordered:* for corrections and deletions yes (core §17.2); else goes with the vote.

## Text 9 B

SERIOUS CHALLENGE F-B29-01, open until the owner decides: D4 §14.4 step 3 treats an outage that passes like a row that can never be read. F-B11-05 stays open: the parked Amendment 11.

iv. Old (D4 §14.4 step 3):
> or cannot be read contains the scope.

New:
> or cannot be read for another cause than a key-store outage contains the scope (pause rule below).

Old (D4 §14.4 step 3):
> If the replacement text of a correction or redaction can no longer be recovered, `--reissue` is refused with `payload_unavailable{reason: reissue_replacement_lost}` and changes nothing: the entry stays unresolved and its scope contained until the owner sets it aside. Setting it aside applies neither the correction nor the redaction. The owner is told that the original stays in force, and that its text can be served again once its payload is available, and corrects, redacts or deletes it by a new request.

New:
> If key-store unavailability blocks `--reissue` before disposition, leave the original entry unresolved and its scope contained. After a durable disposition, keep it and resume the new request with its preallocated identity and ordinary validations and fences. Report both phases. Refuse with `payload_unavailable{reason:reissue_replacement_lost}` only when no usable replacement survives under the applicable copy and proof rules. Before disposition, refusal leaves the original entry unresolved and its scope contained until a permitted outcome or disposition is recorded. After disposition, keep the recorded disposition and report it separately from refusal of the new request. If the new request already has a recorded outcome, use its existing-request path and report result availability separately. Neither refusal applies the replacement or reverses any restriction or purge already in force. State the authorized effect on the original and the available next actions.

Old (D4 §14.4 step 3):
> so removed text never returns and the retained text is stated as lost (D-205 A3). An entry that authenticates but cannot be applied keeps its scope closed.

New:
> so removed text never returns and the retained text is stated as lost (D-205 A3). For this lost replacement, the missing reference and the missing result above: Use the missing case only after the applicable evidence shows absence. If a typed outage blocks a required check and no other eligible evidence settles it, use the pause rule. An entry that authenticates but cannot be applied for another cause than a key-store outage keeps its scope closed. **Pause rule.** At any replay step blocked by a typed key-store outage, keep the instance closed to serving and report the paused step and cause. Retry the same logical step after repair, preserving any durable effects and positions. The outage alone establishes neither containment nor missing or lost content. Preserve the existing containment, refusal and proved-loss rules for conflicting, damaged, unauthentic or genuinely missing evidence. Before serving, enforce the applied log’s barriers and complete the pre-serving purge required by §14.4 step 3 for tombstoned units, including originals of redactions that require purge. Preserve the ordinary history and eligibility rules for corrections.

Old (D4 §14.4 step 3, "Containment"):
> A scope stays contained until every unresolved entry in it is dispositioned. This containment is restore's rule only:

New:
> Keep `restore_unresolved` until every unresolved entry has a durable disposition or is resolved through authorized, verified outcome evidence under §14.4 step 3, with its required effects and fences established. A recovered copy alone does not open the scope. Preserve any separate §14.6 containment until review and subsequent grant requirements are met. The `restore_unresolved` containment is restore's rule only:

Old (Amendment 9, A8, §14.6):
> From the end of §14.4 step 3 until its last unresolved entry is dispositioned, such a scope is closed to every ordinary read, capture and change, the owner's direct entry included. The commands of the restore, the new request of a `--reissue`, and the barriers, purges and restrictions already committed go on there. After the last disposition, a containment of this section stays until the scope's review.

New:
> From the end of §14.4 step 3 such a scope is closed to every ordinary read, capture and change, the owner's direct entry included. The commands of the restore, the new request of a `--reissue`, and the barriers, purges and restrictions already committed go on there. Keep `restore_unresolved` until every unresolved entry has a durable disposition or is resolved through authorized, verified outcome evidence under §14.4 step 3, with its required effects and fences established. A recovered copy alone does not open the scope. Preserve any separate §14.6 containment until review and subsequent grant requirements are met.

‡ Old (D4 §14.2 (d)):
> until recorded outcome evidence for it is recovered (a decision entry or an outcome row from a copy found later) or the owner dispositions it (§14.4 step 3;

New:
> until the containment rule of §14.4 releases it, through recovered outcome evidence (a decision entry or an outcome row from a copy found later) or the owner's disposition (§14.4 step 3;

Old (Evidence, BK-10 (c)):
> The scope's containment clears only when all its unresolved entries are dispositioned.

New:
> Keep `restore_unresolved` until every unresolved entry has a durable disposition or is resolved through authorized, verified outcome evidence under §14.4 step 3, with its required effects and fences established. A recovered copy alone does not open the scope. Preserve any separate §14.6 containment until review and subsequent grant requirements are met.

Old (Evidence, BK-10 (h)):
> and their scopes stay `restore_unresolved` until dispositioned.

New:
> and their scopes stay `restore_unresolved`. Keep `restore_unresolved` until every unresolved entry has a durable disposition or is resolved through authorized, verified outcome evidence under §14.4 step 3, with its required effects and fences established. A recovered copy alone does not open the scope. Preserve any separate §14.6 containment until review and subsequent grant requirements are met.

Old (Evidence, C-14.4-26):
> containment clears when every unresolved entry is dispositioned

New:
> Keep `restore_unresolved` until every unresolved entry has a durable disposition or is resolved through authorized, verified outcome evidence under §14.4 step 3, with its required effects and fences established. A recovered copy alone does not open the scope. Preserve any separate §14.6 containment until review and subsequent grant requirements are met

Old (Evidence, C-14.4-11):
> Retry after restore: original result record, or receipt "missing since restore", never recomputed

New:
> Retry after restore: original result record, or receipt "missing since restore", never recomputed. Use the missing case only after the applicable evidence shows absence. If a typed outage blocks a required check and no other eligible evidence settles it, use the pause rule

Old (Evidence, C-14.4-13):
> Missing needed record: entry applied, listed in `missing_references`, rendered "missing since restore"

New:
> Missing needed record: entry applied, listed in `missing_references`, rendered "missing since restore". Use the missing case only after the applicable evidence shows absence. If a typed outage blocks a required check and no other eligible evidence settles it, use the pause rule

Old (Evidence, C-14.4-7):
> Idempotency row conflicting with a decision entry or unreadable: scope contained

New:
> Idempotency row conflicting with a decision entry, or unreadable for another cause than a key-store outage: scope contained

Old (Evidence, V-61):
> X17: unreadable idempotency row → scope contained.

New:
> X17: idempotency row unreadable for another cause than a key-store outage → scope contained.

Evidence §4.10 adds:

> | W-68 | §14.4; W-38, U4 | A restore while the key store is out | Use a surviving sole replacement and independently gate receipt read, apply, post-commit/pre-advance, and reissue before and after disposition. While the outage persists, no serving from the paused restore, and the failed step adds no containment, lost reference or terminal decision solely for that cause. Resume with the same restore or request identity and compare per-entry results, effective fences and bytes with a healthy control. Keep a genuine loss control with every eligible copy absent, a conflicting row and an unauthentic entry. After a pause, require the applied redaction’s original to remain withheld and purged before serving. On a separate ordinary-correction case require its authorized history to survive. Exercise the reissue outage separately on an admitted serving instance and require unrelated lawful service, including with 9 A declined. Test one of two entries resolved from recovered evidence and the other still unresolved. Keep the scope closed until the latter is resolved too. Repeat with §14.6 also in force. Test established loss before and after disposition. On the latter copy require the old disposition to survive and no new replacement effect. A source that an outage prevents checking does not prove loss. A reissue outage in one scope leaves unrelated lawful service available. |

BK-10 (i) agrees and stays: a loss known before the disposition writes nothing. *Kept and shown:* the paused step and its cause, perhaps as a diagnostic. *For* the owner: "Why is it still closed?" *Ordered:* goes with the vote.

## Limits

- I ran no product test and measured nothing. The numbers say nothing about 100,000 records.
- New code is needed for 1, 4, 5, 6 and parts of 8b, 8c, 8d and 9; W-56, W-58, W-59, W-61, W-63 (b) and W-64 to W-68 are not met until then. No row was run in this form. F-B29-01 to -06 stay open in the built part of 9.
- **Mine, beside ‡:** the shortened prose of the owner's part. Joining words: "It is delivered under" and "The same `request_id`" (§6.2); "A prefix is decision-closed … when", the old definition kept (§14.5); "Entries after the cut …", kept (R-20); "for restoring it:" (BK-10 (b)); "under the rules that follow" (§14.2); "For this lost replacement, the missing reference and the missing result above:", so that one sentence serves three places, and "The `restore_unresolved`" for "This" (§14.4); "Take a scope … and one closed …" (W-58); the old steps of KMS-1 inside Codex's. The long text of 8b stands once in the owner's part, in the first table; its row points there.
- Not here: keys or opened texts held for more than a minute (core question 4; F-A12-01 to -04, F-B23-01 and -05 stay open); what must follow a yes to a core question; questions of newer reports, not reviewed (P37R3, P32R2).
- Coming later, from report P39: the field `resolution` of a stopped reissue (§18); a reissued bulk deletion that cannot be cancelled while its scope is closed (§14.6); a reissue's new token that is unusable after `preview_changed` (§12.6).
- What would reopen it: a real collection of Chinese notes in which searches across marks matter (1); a wrong hit that comes only from a rule of another language (2); an outage that keeps a restore closed although nothing is wrong with its texts (9 B).

## The read-through

I read §§6.2, 14.2 to 14.6 and 18 with Amendments 4, 8 and 9 and with the new text in place, for four sets of votes.

| Set | What contradicted itself | What I did |
| --- | --- | --- |
| All votes | §14.5 step 4 let a restore decide from any "available" evidence, also from what only the safety copy holds | Repaired in 6, ‡ |
| All votes | §14.2 (d) ended the closure as soon as evidence is recovered; §14.4 now asks for its effects and fences too | Repaired in 9 B, ‡ |
| Only 9 A | §14.4 still treats an outage as a row that can never be read | Named: F-B29-01 stays open. 9 A does not lean on it |
| Only 9 B | §14.2 step 4 still acknowledges after the decision, though §13.2 also asks for a clear fence, and does not say what is told in an outage | Named: it is in the accepted text, and 9 A settles it. 9 B does not lean on it |
| Neither | Both of these | Named |
| 6 without 9 B | §14.4, §14.6 and BK-10 (c) end the closure only by a disposition; §14.2 (d) and the owner's text of 6 also by recovered evidence | Named: it is in the accepted text, and 9 B settles it |
| 9 B without 6 | §14.5 and R-20 still close the area of every listed entry | Named: SC-P36R-01 stays open |
| 4 | No text names the code of a refusal for a read fault other than the key store, which W-58 now tests | Named: open for the next text |

## Change map: draft 5 to draft 6

| Finding | Where it went |
| --- | --- |
| F-A12D-01, -12 | 1, W-56 |
| -02 | Text S |
| -03 | 4, W-58 |
| -04 | 6: Amendment 8, §14.5, R-20, BK-10 (b), C-14.5-20, W-61 |
| -05 | 8b, W-63 (b) |
| -06 | 8c, W-47, W-64 |
| -07, -08 | 9 A: §14.2 step 4 and the retry promise, §14.3, C-14.3-9, RL-1, KMS-1, W-66, W-67 |
| -09, -10 | 9 B: §§14.4, 14.6, C-14.4-11, -13, -26, BK-10 (c), (h), W-68; §14.2 (d) ‡ |
| -11 | The sentences above the first table |

2, 3, 5, 7, 8a, 8d and 8e: rules as in draft 5. New in order: one block for each vote; W-63 is divided into (a), (b) and (e).

## Sources

The lists in drafts 3 to 5 stand; new are:

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_12_Draft_5_2026-12-25.md` | `50ab51801b6a79fb45ae28a90af4368843a41c6eaf6f25fbf4a846c85d06ddba` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_4_2026-12-25.md` | `3156bce9e48325c1172633dbc9af0a7d69d0c10fd6e6ca2986c57bfa7ed38431` |
| `UPMS_Increment_16c_Boost_P39_Report_2026-12-25.md` | `c02b63964c4cc8152574e0ab71d1f3ee9b360a8849b9999ab4b61c936c27d826` |
