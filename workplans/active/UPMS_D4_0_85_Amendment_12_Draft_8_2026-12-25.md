# D4 0.85 · Amendment 12, draft 8: ten votes and one line in the core

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text. Codex passed the rules of these ten votes in its fifth review and corrected these two pages in its sixth; the corrections are in, word for word. Now you decide.

# For you

Tick a recommendation to adopt its text. Leave a tick blank to defer it. An alternative that changes the current rules needs its own draft before adoption.

The ten votes do not depend on each other. "Built" means that code exists; your yes accepts the text, not the code. Votes 4, 6, 9 A and 9 B are deferred to Amendment 13. The safety-start conflict remains open. A temporary key-store outage can still leave an area closed or make surviving content appear lost.

| Vote | Recommended | The price | If you leave it blank |
| --- | --- | --- | --- |
| **1. Some parts of Chinese words are not found,** such as "成，然后" in "完成，然后部署", or a single character. Store more, or say so? | Say so: "not evaluated", why, and how to ask better | Sometimes no clear no, when a Chinese note that you may read leaves open a part of your search that matters; how often is not measured. New code | The answer can say that nothing was found although it stands in the note |
| **2. Shall a search try all language rules,** as it does now? | Yes. A note is found although a language was guessed wrongly | None today. What a narrower search would save in time was not measured | The program goes on so, but the text asks for it only if the language of the search is unknown |
| **3. Which number does the extraction carry?** It stores file names, links, dates and the like | 2, so that it is built anew with the new Chinese rule, as you decided on 25 December. Built | The word and extraction indexes of an older store rebuild once. A real upgrade was not tested. | The text says 1 and the program 2 |
| **5. Does the shortest view name the author of a checkpoint?** | Yes, also where the overview names its start | Room on each such line. New code | An agent can go on from a colleague's state and not see whose it is |
| **7. "Removals go before saves." What is a save?** | Captures, checkpoints, obligations and decisions give way before committing, including fresh key offers and closes. An admitted removal may finish its changed-set preview. Ordinary session open, settings without a barrier, and standalone previews are outside this rule. Built. | A save can wait without end while removals keep coming; work already being written can delay a removal | Your rule stands, but the text does not say what it covers |
| **8a. Where does the overview of one area start?** | At your last checkpoint there. Built | Without one it shows the last 7 days, which can be less than a start from an older checkpoint elsewhere | The text says "your last one in any area", and the program does otherwise |
| **8b. What does a task page begin with if no task is named?** | Use your all-area overview start to choose the task. For that task use the newest checkpoint you may read and that is not suppressed, whoever wrote it. Lead with it and search its objective only when it is known to be open. A newer close or unreadable state can leave no lead or objective search. An allowed locator can still appear. With no starting checkpoint, show the overview’s seven-day changes without a task lead. Explicit continuation still shows the selected checkpoint, including a readable close. | As said: sometimes no lead. Built in part | The program uses your own start and then the task’s latest eligible checkpoint. It can lead with a locator when the checkpoint payload is unavailable. The text leaves taskless selection unsettled. |
| **8c. How often is an agent warned** of checkpoints that it cannot read? | Once per agent overview or task page with content, in data and text. Use recovery if a lawful page cannot fit. Built in part. | About 23 tokens on each page in the observed case, so fewer items can fit. If the recommendation of core question 5 and its changes take effect, its longer notice replaces this one, however you vote. Under that core rule, empty pages also warn, and direct answers with readable coordination content carry only the status warning. The notice can displace all content. A bare recovery reply carries no warning. | Until core Q5 and its required changes take effect, the accepted rule is once per agent session. The program does otherwise |
| **8d. What time does a page carry?** **Also changes one line of the core** | Read time on a current page, even when more rows follow. No time on a stale or deadline-cut page. Built in part, not reviewed. | Such a page does not say how old it is, only that it is out of date or cut short. It still gives the position if known. | The core and the text stay as they are. Neither says what stands on such a page; the time there was wrong after a clock was set back |
| **8e. How does a task page name its starting checkpoint?** | In the content of the page. Built | A program outside that reads the removed coded field would miss it; how many do is not known | The program stays so, but the text does not say it |

**Words used.** A "checkpoint" is the saved state of a task. The "overview" shows the state of the memory and the changes since a starting checkpoint; the "task page" is where an agent begins or continues a task. The "core" is the architecture text; its draft 6, with "core questions", is before you now.

**Vote 1, the other way.** Storing more made the index of the test notes 6 % to 90 % larger, and up to 4.7 times as large in one artificial test. Single characters would still be missed.

You need no more than this to vote. Each choice with its alternatives and measurements follows, as Codex read it.

# The choices in detail

"Han" characters are Chinese characters; a "span" is one passage of a note. An "analyzer" takes text apart for the word index, "E1"; a "route" is a way to a hit; "trigrams" are groups of three characters.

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

### 5. The author in the shortest view of a checkpoint

**Today.** If a page has little room, a checkpoint is shown in its shortest form, without its author. By Amendment 10, continuing a task can start from a colleague's checkpoint. The overview also names a checkpoint as its start, in a line of its own. D4 §10.8 asks for the author in neither place.

| Choice | What it means for your data |
| --- | --- |
| **1. Name the author of a checkpoint in both places (recommended)** | An agent sees at once whose state it goes on from. **The price:** The author takes room on each line that needs it, including both lines when the starting and leading checkpoints are shown together. |
| 2. Name the author on every line of the shortest view | Room on every line, so fewer lines fit a page. Some lines name the author already (D4 §11.1), and that stays in every case |
| 3. Leave the author out and say so in TE-02 | Nothing changes. The author is seen one step further, in the longer view |

*Reason:* only at a checkpoint does the missing name mislead the work that follows.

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
| **8b** | The program uses your own start and then the task’s latest eligible checkpoint. It can lead with a locator when the checkpoint payload is unavailable. The text leaves taskless selection unsettled. | As in the first table | With no checkpoint. The agent then has to ask for the task |
| **8c** | On each page with content: "a newer checkpoint that you cannot read may exist" | The accepted rule gives the checkpoint warning once to the session. With 8c it uses room on each content page, about 23 tokens in the observed case, so fewer items can fit. If core Q5’s recommendation and its required changes take effect, either vote here gives way to its longer notice and fit rule. That rule covers empty pages and gives a status warning on direct answers with readable coordination content. The notice can take all the room for content. A bare recovery reply carries no warning. | Once to the session |
| **8d** | The merged program: the time of reading; on an out-of-date page the time of the newest change it shows. A newer piece: nearly as recommended | The time of reading, and none if the page is out of date or was cut short by the deadline. Such a page does not say how old it is; it says that it is out of date or cut short, and its position if known | As in the merged program. After a clock is set back, or a cut in the middle, the time was wrong |
| **8e** | In the content of the page. A second, coded field was taken out | The same, in data and text. A program outside that reads the field would miss it; how many do is not known | Put the field back: about 65 tokens on each page in one test |

**8d changes the architecture text by one line.** Your yes is a yes to that line and to the D4 text; your no leaves both as they are.

# The texts, for the reviewer

SSDP 7.2.1 · D4, evidence and, in 8d only, one line of D3. All ten votes passed Codex's fifth review, of draft 6. The texts and rows below are cut from it unchanged. Nothing here is needed for a vote. "Old" is the exact text, found once in the named file; no file is edited. **‡ marks a sentence of mine for which Codex gave no wording.** W-60 stays unused: older texts give that number to another case. W-58, W-61 and W-66 to W-68 are missing here because they belong to Amendment 13, with votes 4, 6, 9 A and 9 B. Pending ratification of a resolution, SC-P36R-01 (6) and F-B29-01 (9 B) stay open.

| Shared text | Needs |
| --- | --- |
| The core's line in §10.5.1 | 8d, and 8d needs it |
| "Test 8a and 8e separately." in W-63 (a) | 8a and 8e; it goes if 8e is declined |

| File | SHA-256 | Where, and for which vote |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§9.1, 10.4 (1); §9.1 (2); §§9.1, 9.2, 14.6, R-24 (3); §10.8 (5, 8b); §11.1 (8c); §11.3 (8d); §12.2 (8e) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | only new rows in §4.10: W-56, W-57, W-59, W-62 to W-65 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | its TE-02 (5) |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` | its §9.1 (2), default g (7), §11.1 (8a, 8c), W-47 (8c) |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` (the core) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | **one line in §10.5.1, only with 8d** |

D4 and evidence are in force by D-209 with Amendments 1 to 10, the core by D-208.

**Scientific record: none material,** because these are rules for search, display and access; no meaning of D1 or method of D2 changes. Each block says what is kept and shown, for whom, and whether the owner ordered it. "Goes with the vote" means: it binds only with a yes; a review cannot accept it.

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

## Limits: what is not proved

- I ran no product test and measured nothing. The numbers come from one report on small, partly artificial data (P34R) and say nothing about 100,000 records. No other sample confirms them.
- New code is needed for 1, 5 and parts of 8b, 8c and 8d; W-56, W-59, W-63 (b), W-64 and W-65 are not met until then. No row was run in this form.
- **New since review 5:** the two pages "For you", corrected after review 6. The blocks under "The choices in detail" and all texts and rows are cut from draft 6. The long text of 8b stands once, in the first table.
- F-B28-01 and -02 on hidden work stay open: core question 5. F-B21-02 stays open in the program until the code for 1 exists.
- Not here: what must follow a yes to a core question; questions of newer reports, not reviewed (P37R3, P32R2).
- What would reopen it: a real collection of Chinese notes in which searches across marks matter (1); a wrong hit that comes only from a rule of another language (2).

## Change map: draft 7 to draft 8

Only the two pages "For you", the "Today" cell of 8b, the lead for the reviewer, one limit, this map and the lineage: F-A12F-01 to -06, word for word. No rule and no evidence row changed.

## Change map: draft 6 to draft 7

| What | Why |
| --- | --- |
| Votes 4, 6, 9 A and 9 B, "Text S", their rows, the read-through and the sentences on them are out | They did not pass. Amendment 13 still needs to address F-A12E-01 to -08. |
| The voting sentence without the line on 6 | F-A12E-04 |
| "Test 8a and 8e separately." is named as shared | F-A12E-09 |
| The owner's part is two pages; draft 6's blocks follow it | So that it can be read alone |

## Lineage

The other sources are listed in drafts 3 to 6.

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_12_Draft_1_2026-12-25.md` | `c244aba2dba3d6ac42a745bec5ff0a81af1a8dac6efee21540f6a7fd47a180fd` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_1_2026-12-25.md` | `92469895af78b1673d380d919fe3378ea40496dc27cb0b413a3d58da633f1785` |
| `UPMS_D4_0_85_Amendment_12_Draft_2_2026-12-25.md` | `24c89e2954e969f70db5467ee2972791ec7c6507b04367b97b38649a01da296f` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_2_2026-12-25.md` | `253a74d397b982a382b337fe19c47ea19e3b003777aed45dded04e0b8e47cbf8` |
| `UPMS_D4_0_85_Amendment_12_Draft_3_2026-12-25.md` | `f971f65c3ff36b5c018c0a392abda022878e1eb2e5e41e7ebc733fa728e1079d` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_3_2026-12-25.md` | `4bf14f6fd21f1f4496d716ddf9ccd9c22e17183f7b037a916591d71c061ac135` |
| `UPMS_D4_0_85_Amendment_12_Draft_4_2026-12-25.md` | `d9d780ca199e9ee69c55ed28c0b21c31d89bda9b39444ca2c875c8c77eaf0bc4` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_4_2026-12-25.md` | `3156bce9e48325c1172633dbc9af0a7d69d0c10fd6e6ca2986c57bfa7ed38431` |
| `UPMS_D4_0_85_Amendment_12_Draft_5_2026-12-25.md` | `50ab51801b6a79fb45ae28a90af4368843a41c6eaf6f25fbf4a846c85d06ddba` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_5_2026-12-25.md` | `e8d2b33bbaeabfb7d76b84a69534abd3256c53910343331a85e3be663a1fab66` |
| `UPMS_D4_0_85_Amendment_12_Draft_6_2026-12-25.md` | `633c50057b564359d45abb2c6f3d47e6e0fe6ed71a1405e4b89a1bb1144d009c` |
| `UPMS_D4_0_85_Amendment_12_Draft_7_2026-12-25.md` | `05f3f342313d0da3c0c51b7dbdcc9ebbacb174e48766ea770596c6185f089291` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_6_2026-12-25.md` | `6fb433d0f37435d35e0f719b8a0a51db53464e0092a9141cb736518639d2404f` |
