# D4 0.86 and evidence 1.90 · Amendment 3, draft 3: what stands in a text is not called absent

27 December 2026 · SSDP 7.2.1 · D4 and evidence; short edits of D2 only from stage (ii) on · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified.** Codex (Sol) reviewed draft 2: 1a, 1b, 2b and 3b NO-PASS; 2a, 3a and 4a to 4d PASS with named words. This draft answers it (`answers-to-review-2.md`) and has not been reviewed itself. An author cannot accept its own text.

**What is wrong.** At capture a text is cut into spans at every change of script or language, and at full stops inside words (§8.3). Phrases and references are then looked for in one span at a time. A note says "Dockerコンテナの移行", and a search for "コンテナの移行" answers "exact, 0". `NOT "コンテナの移行"` returns the note. The same happens to `docs/v1.2/notes.txt` (F-CH-01, F-RP85-05, F-LEAD-E2-01).

## The cut into stages

| Stage | What the owner gets | Votes | Changes | Rebuild |
| --- | --- | --- | --- | --- |
| **(i) honest** | nothing is called absent because a border hides it; paths and links in new notes stay whole; four small rules | 1, 2, 3, 4a to 4d | D4, evidence | none |
| **(ii) found** | the phrases that (i) leaves open are read and decided | 5 | also D2 | none |
| **(iii) whole text** | `AND` and `NOT` ask the whole note (6); the references that (i) leaves open are read and decided (7) | 6, 7 | also D2 | none |

**No stage needs a new index.** Draft 2 wanted new index entries, a second extraction, a rebuild of both and an exception in the annex. All four are gone. The rule that says honestly "this text may hold it" is also a sound list of the texts to open. So stage (ii) opens what stage (i) leaves open.

**One order is recommended for the reviews and the building: (i), (ii), 6, 7.** Stage (i) stands alone. Stage (ii) needs vote 2. Vote 6 needs none of the others. Vote 7 needs vote 2. Each vote of stage (i) can be taken by itself.

### What each stage gives

Measured with the program's own splitter, analyzer and matcher, outside the service. "Fresh": 400 paragraphs of manual pages in 9 languages, 2,400 phrases that stand there. "Manual": 540 other paragraphs, 3,240 phrases, used since draft 1.

| | today | (i), notes stored before | (i), new notes | (ii) |
| --- | --- | --- | --- | --- |
| Fresh: called absent, though there | 543 | 10 | 10 | 10 |
| Fresh: not evaluated | 93 | 626 | 621 | 17 |
| Manual: called absent, though there | 701 | 16 | 23 | 17 to 24 |
| Manual: not evaluated | 172 | 857 | 848 | 26 |
| Fresh: `NOT` returns a span that holds a part of the phrase | 612 | 0 | 0 | 0 |
| 35 references of fresh notes: found / not evaluated / called absent | 17 / 0 / 18 | 17 / 18 / 0 | 27 / 8 / 0 | as (i) |
| 61 references of the notes of draft 1 | 30 / 0 / 31 | 30 / 31 / 0 | 51 / 10 / 0 | as (i) |

- **What is still called absent** stands inside one span, as a part of a word or name (`MAPPER` in `MODULE_MAPPER`). Vote 4c names that limit.
- **The texts of the review of piece P85** (seen before): 900 English references, found 667 today and 900 in new notes. 870 Chinese ones: 157 today, 397 in new notes; the other 473 are not evaluated.
- **The full stop alone repairs references and hardly any phrase:** 543 becomes 538. Draft 1 gave a larger gain for a form that also joined Japanese pieces. That form is not proposed.
- **Stage (iii), vote 6.** Fresh, two words of one note (1,574 questions): found 875 today and 1,395 with votes 5 and 6; called absent 554 and 28. `NOT` of a word returns a note that has it in 1,120 of the 1,574 questions today and in 15 afterwards. These are questions, not notes.
- **Stage (iii), vote 7,** new notes: of the 8 and 10 open references 5 and 4 are found and 3 and 6 are shown as possible. Of the 473 Chinese ones 383 are found and 90 possible.

### What each stage costs

- **(i) Fewer plain "nothing found".** Of 391 phrases that stand nowhere in the 400 paragraphs, 288 get the absence statement today. With vote 2 it is 128 on notes stored before and 224 on new ones. Of 385 on the manual pages: 278, then 137 and 137. The statement speaks of all notes at once, so one doubtful note withholds it. **The more mixed notes a store has, the rarer it gets for phrases of several words.** Words without an inner border keep it.
- **(ii) gives the statement back** where the doubtful texts are read within the budget: 288 of 391 and 278 of 385 again. It opened 10.3 of 420 texts for a phrase on old spans and 7.8 on new ones, at worst 154. Of 540 manual paragraphs: 9.0, at worst 232.
- **(iii)** changes totals and first pages. That is not measured on the bench.

## Files

| File changed by reading, not edited | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |
| `UPMS_Retrieval_Method_D2_Candidate_1_18.md` (votes 5, 6, 7) | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |

D4 and evidence are read with Amendment 1, draft 6 (`6b249535a89b910668ba69b3b406c09cdbdb9000dc795fdc816b872f77e222b6`; D-244). Core 6.35 and annex 6.33 (D-243) are not touched. Each old text stands exactly once in its file. Amendment 2 (draft 5) and Amendment 4 (draft 1) are proposals; there is no old text in common, and every order gives the same result (checked by script). New W rows go below the last W row, new rows of Appendix B after the last row of their section. Numbers used: W-94, W-95, W-107 to W-110; C-8.3-8, C-9.1-14 to -16, C-10.1-15, C-10.2-8, C-10.3-26, C-10.4-5.

---

# Stage (i): honest, without a change of D2 or D3

## 1. A full stop inside a word ends no sentence (D4 §8.3)

**Place.** D4 §8.3.

Old:
> Mixed-language text is split into spans at script and language-run boundaries before tagging.

New:
> Mixed-language text is split into spans at script and language-run boundaries before tagging. The language runs of an alphabetic script are looked for sentence by sentence. There `.`, `!` and `?` end a sentence only before white space or at the end of the text, so that a path, an address or a number stays whole. A change of these rules gives the identifier a new version. Stored spans and tags stay as they are.

**Witness.** Evidence, V-10.

Old:
> A third case has two languages in one script.

New:
> A third case has two languages in one script. **Full stops:** "Moved docs/v1.2/notes.txt to https://wiki.example.org/a.html. Restart is not needed." is one span, or is cut only after "html. ", and `path:docs/v1.2/notes.txt` and `url:https://wiki.example.org/a.html` are recorded from it. A note stored under the version before keeps its spans, tags and generations. Mutant: a cut at every full stop.

Appendix B, §8.3: `| C-8.3-8 | A stop ends a sentence only before white space or the text's end; stored spans stay | V-10 | open | |`

**Cost.** The version of the identifier changes, and with it what restore binds. A scope whose review approved the old binding and has not run it yet needs a new review (§14.6). Nothing stored is analyzed again.

## 2. A phrase or reference that a border can cut is "not evaluated" (D4 §9.1)

**Place.** D4 §9.1, before "A query is analyzed by the same version".

Old:
> A query is analyzed by the same version. Lexical query terms in served reads

New:
> **Atoms that a border can cut.** Atoms are looked for in one span at a time, so text that stands across the border of two spans gives no match. A border can cut a lexical atom at two kinds of place inside it:
> - **before a character of another script** than the text before it: at a border between a span of the one script and a span of the other;
> - **at white space, and after `.`, `!`, `?`, `。`, `！` or `？`:** at a border between two spans of one script.
>
> `Hani`, `Hans` and `Hant` are one script here. Where the atom does not tell a script, because only common characters stand there or because a character changes its script under item 1, every script fits. A span with a corrected tag fits every script too. If such a border stands between two neighbouring spans that are both eligible and admitted by the filters, and the atom has no confirmed match in one of the two, treat the atom as unknown for that span, exactly as a part of a Chinese word is treated above. Leave out a border where a term that the atom must have on one side, whatever stands around the atom, is missing from the span on that side: a character group without white space, or a word that white space parts from the atom's outer end, but no word of the Chinese dictionary. A border with a span whose entries cannot be read is not left out. **References.** Where no value is recorded, a `path:`, `url:` or `issue:` atom is unknown for a span in which its value, taken as a phrase, is found or unknown. The answer adds: "Some phrases or references can be missed where the language or script changes or a sentence ends. Try the parts separately."
>
> A query is analyzed by the same version. Lexical query terms in served reads

**Why this is enough.** The splitter cuts only at these places, so the places can be read from the question. D-221 did the same for parts of Chinese words, with no change of D2. A pruned segment is still pruned rightly: no single span of it matches. The rule only forbids to conclude more from that. §§10.4 and 10.5 then withhold absence and an exact total with the words that they have.

**Why the words of the two sides matter.** The rule without that sentence would leave the statement in 69 of 391 cases instead of 128 or 224. In 31,480 questions on random mixed texts, cut by the program's own splitter, 12,293 occurrences crossed a border and none was left out. Earlier runs had shown mistakes in my trial (white space inside a group, digits before a word, µ). They are repaired, and the sentence above has the repaired form (`probes/sound.py`).

**Hidden neighbours.** Rights and restriction tags belong to a record and not to a span (§§5.2, 7.1). A reader can read all of a text or nothing of it. Only the asker's own filters can leave out a neighbour, and then the border is not looked at and not mentioned.

**Witness.** New row:
> | W-107 | §§8.3, 9.1, 10.3, 10.4, 10.5; D1 F-45, F-46; D2 §3.3 | A border that can hide a phrase | **Fixed texts, borders written by hand:** "Dockerコンテナの移行", "データベースの移行を行く", "Обновили контейнер Docker вчера", "컨테이너API를 배포", "ย้ายฐานข้อมูลPostgreSQLแล้ว"; an English sentence followed by a German one; "See docs/v1.2/notes.txt. Then go." and "修复#42已完成" with the spans of the old and of the new splitter; one text with µ beside Cyrillic, one with 5,000 spaces at the border. **Ask,** in the delta and from built tiers, also with the two spans in different parts, for phrases over one and over several borders, for the reference, and for the `NOT` of each by itself. **Controls:** a word of one script that stands nowhere; a phrase whose words stand in no text; the same phrase inside one span; a filter that leaves out one of the two spans; a text of one span. → Each phrase that stands across a border, `path:docs/v1.2/notes.txt` on the old spans and `issue:#42` are not evaluated in both polarities, the spans are counted, no absence is stated and the hint stands in data and text. The controls are decided: absence, absence, a hit, absence without a sign of the span left out, absence. **Passages (vote 3):** `NOT` and two words over a mixed text give the sentence of §10.3 step 10, over texts of one span they do not. The reference decides what stands in a text from the whole text, never from the spans. Mutants: one kind of place dropped, for each kind; only the span before the border left open; a border left out for a word at the outer end of the atom; the rule skipped in a pruned segment, and under `NOT`; a reference decided by its records alone; a corrected tag trusted for the script; the span left out by a filter counted; the hint missing in data or in text |

W-107 is adopted with the first of votes 2 and 3, and its part on passages only with vote 3.

Appendix B, §9.1: `| C-9.1-14 | An atom that a border can cut is unknown there; so is an unrecorded reference whose value may stand there | W-107 | open | |`

## 3. The answer says that `AND` and `NOT` look at one passage (D4 §10.3)

**Place.** D4 §10.3, step 10.

Old:
> - Coordination records are matched on their text in the canonical tables, without BM25 or similarity.

New:
> - As long as a formula is asked of each span by itself, the answer to a plan with `NOT`, or with words that must occur together, adds in data and text, if the population has a text of several spans: "Words that must occur together, and NOT, are checked in one passage at a time. A new language or script starts a new passage. So a note can hold all the words and be missed, or hold x and be returned for NOT x."
>    - Coordination records are matched on their text in the canonical tables, without BM25 or similarity.

**Why.** D-205 B20 stays as decided. But `NOT x` returns notes that have `x`, and nobody is told. The sentence ends by itself when vote 6 is adopted and built.

## 4a. The language filter (F-CH-05)

**Place.** D4 §10.1.

Old:
> record kinds, channels, source classes, languages; `archive_included`

New:
> record kinds, channels, source classes, languages (a tag admits itself and every longer tag that continues it after a hyphen, case ignored: `zh` admits `zh-Hans`, and `zh-Hans` does not admit `zh`; apply these ranges throughout §§10.7 and 10.8, and intersect compatible ranges by retaining the more specific tag); `archive_included`

## 4b. Full-width signs in a formula (F-CH-06)

**Place.** D4 §10.2, item 4.

Old:
> an invalid explicit formula returns `plan_invalid{position, reason}` and no repair is guessed.

New:
> an invalid explicit formula returns `plan_invalid{position, reason}` and no repair is guessed. Wherever a formula is recognized and read, `（` and `）` (U+FF08, U+FF09) outside quotation marks and `：` (U+FF1A) after the name of a structural atom are the signs of the formula. A pair of `＂` (U+FF02) encloses a phrase as a pair of `"` does. A phrase closes with its opening delimiter. Any other double quotation mark or corner bracket (`“ ” „ « » 「 」 『 』`) outside a phrase is refused at its original position with `reason: quotation_mark`. Inside a phrase all of these are text. Positions count original code points. Apply the structural colon rule in both explicit route fields.

## 4c. One hint beside an absence (Q-CH-1, F-CE-04)

**Place.** D4 §9.1, item 1.

Old:
> half-width to full-width for katakana).

New:
> half-width to full-width for katakana). Only these transformations apply. Lookalikes may remain distinct after these transformations.

**Place.** D4 §10.4.

Old:
> Similarity and hub routes never support absence (RT2).

New:
> Similarity and hub routes never support absence (RT2). Beside the statement, in data and text, the answer adds: "The plan may miss lookalikes, parts of names or intended words written together. Try the intended words separately."

## 4d. An underscore at the end of a Chinese fragment (F-CE-04)

The words that Codex named for W-56 are in force since D-244 (Amendment 1, point 5). They speak of the analyses and not of the underscore. The program has the repair and its own test. The row does not ask for it yet, so this vote stays, in other sentences of the row.

**Place.** Evidence §4.10, W-56, trajectory.

Old:
> Check the original byte ranges of both positive hits, excluding the trailing full stop from the Han range.

New:
> Check the original byte ranges of both positive hits, excluding the trailing full stop from the Han range. **Underscore.** On notes corrected to `zh-Hans`, and on copies tagged `zh`/`Hani`, first in the delta and then from the built tiers, require a hit for `_用户` in "请检查 id_用户 的值", for `变量_` in "请检查 变量__名 的值" and for `_数据` in "变量_数据库 已改名". Repeat the first with a full-width underscore in the note and, separately, in the query. Require an exact total, and in a controlled note of one span that the negated fragment does not return it. In "用户名称 2026 已经改名" require `_用户` to hit and `_回滚` and `2026_` to be absent. Take the reference's rule from §9.1, not from the program.

**Place.** W-56, last mutant.

Old:
> the rule for one of the two tags only |

New:
> the rule for one of the two tags only; the outer underscore looked up as written; the outer underscore dropped from an atom without Han |

### Witnesses of 4a to 4c

New rows:
> | W-95 | §§9.1, 10.4; D1 F-46 | The hint beside an absence | Three notes in separate scopes, tagged `zh`: "数据库" with U+FE00 after the first character, "数据库" with U+200B there, and "⽤户" with U+2F64. Ask for "数据", "数据" and "用户" in the delta and from the built tiers. In a note "部署 与 回滚 的 计划" ask for `部署回滚计划`, and for the three words; in an English note with `JAVA_HOME` only, for `HOME`. Controls: the same notes in ordinary characters, and a mixed fragment that §9.1 leaves open. → The first three answers, that for the single run and that for `HOME` state absence, with the exact hint of §10.4 in data and text. The controls and the three words hit or stay open. No answer without an absence statement has the hint. Mutants: The hint missing in data or in text; on an answer without absence |
> | W-109 | §§10.1, 10.2, 10.7, 10.8 | Language filter and signs of a formula | **Filter.** Notes tagged `zh`, `zh-Hans`, `zh-Hant`, `en`, `und` and one mixed; filter each tag, `ZH` and `z`, with a word inside an admitted and inside an excluded span. Narrow a search under `zh` by `ZH-HANS`, and the reverse, and check the counts of `discover` and of the unexplored parts. **Signs.** `（部署 OR 回滚） AND 数据库`, `path：src/a.py` in each of the two route fields, `＂a b＂`, and the same in ASCII; `“a b”` and `「a」` outside and inside a phrase; `"a＂b"`; `＂a"b＂`; `函数：x`; a refused mark after an emoji and after a decomposed letter. → `zh` admits the first three tags, a longer tag itself only, `z` nothing. Both narrowings give `zh-hans`, and their unexplored counts are those of a hand count. The full-width formulas give the plan of the ASCII ones. The other marks are refused outside a phrase, with their position in original code points, and are text inside. `函数：x` is a word. Mutants: Whole tags compared; a prefix without the hyphen; the intersection of `zh` and `zh-Hans` empty, or the wider tag kept; a width variant taken as text; curly quotes read as `"`; a phrase closed by the other delimiter; the position counted in the folded text or in bytes |

Appendix B: §10.1 `| C-10.1-15 | Language filters admit longer tags, and a narrowing keeps the more specific one | W-109 | open | |`; §10.2 `| C-10.2-8 | Full-width signs are signs; other quotation marks are refused at their position | W-109 | open | |`; §10.4 `| C-10.4-5 | The absence statement comes with the hint | W-95 | open | |`

**Versions.** The compiler gets the next free number with any of 2, 4a and 4b. Compiler 4 is taken, so it is 5. Analyzer and extraction keep theirs in all stages.

---

# Stage (ii): the open phrases are read

## 5. Reading at a border (D2 §§3, 4; D4 §§9.1, 9.2). Needs vote 2

**Place.** D2 1.18 §3.1, end.

Old:
> Formulas are put in negation normal form, so negation applies to atoms only.

New:
> Formulas are put in negation normal form, so negation applies to atoms only. An occurrence of a phrase can reach from one span into the next ones of the same text. The phrase then **matches** every span that the occurrence touches. No other kind of atom reaches across.

**Place.** D2 §3.3, last sentence.

Old:
> A phrase atom is treated as the `AND` of its terms for pruning (sound, since a phrase match needs every term), and matched exactly afterwards (§4).

New:
> A phrase atom is absent from a segment, for pruning, only if both ways to stand there are excluded: inside one span, for which it is treated as the `AND` of its terms (sound, since such a match needs every term); and across a border, for which D4 states a test of the two spans. That test may err only towards "maybe", and a border that it cannot judge is "maybe". The phrase is matched exactly afterwards (§4).

**Place.** D2 §4, item 2.

Old:
> so a phrase is never lost at a chunk boundary.

New:
> so a phrase is never lost at a chunk boundary. An occurrence across the border of spans is confirmed on the canonical text of all spans that it touches, or that border is reported as not evaluated.

**Proposition 3.1** stays word for word. Its premise is that a summary covers: where the phrase matches a span of the segment, the answer is "maybe". An occurrence inside a span has all its terms there. One that touches a span of the segment and goes on into a neighbour crosses the border between them, and the test says "maybe" for that border. If the neighbour lies in another segment, the border can remain unjudged, and that is "maybe" too.

**Place.** D4 §9.1, end of the paragraph after vote 2's.

Old:
> Each exact hit cites a place verified under the versioned analyzer, which can fold or stem words.

New:
> Each exact hit cites a place verified under the versioned analyzer, which can fold or stem words.
>
> **Reading at a border.** Where only a border leaves a phrase unknown, UPMS reads the original text of the spans beside it, within the work budget (§16), and decides.
> - **Comparison.** Text and phrase are taken after item 1, each run of white space as one space however long it is, and the phrase without the punctuation and spaces at its ends. The characters are compared as they follow each other, with no words and no stems: `am猫` is found in `spam猫`, and `container контейнер` is not found in `containers контейнер`. Characters that a border separates are joined again before item 1 is applied, so an accent stays with its letter.
> - **Neighbours.** A match goes only through spans that are eligible and that the filters admit, each of which begins where the one before it ends. It never goes across a place where a redaction removed text (§12.5).
> - **Hit.** It counts for every stored span that it touches, so that none of them is returned for its `NOT`. It gives its original byte range and cites them all. It adds nothing to BM25, and the record stays one item. §§13, 15 and 16 apply to all that is read, and §10.5's rule on release covers spans that were read and gave nothing.
> - **Not read** within the budget, or not readable: the phrase stays unknown there.

**Place.** D4 §9.2, row E1.

Old:
> A phrase is matched positionally within one span; phrases never cross span boundaries

New:
> A phrase is matched positionally within one span; across a border it is read from the original text (§9.1)

**Place.** Evidence, reference matcher.

Old:
> including offsets back to the original and phrases near span boundaries.

New:
> including offsets back to the original and phrases near and across span boundaries.

**Place.** Evidence, Appendix B, C-9.2-2.

Old:
> | C-9.2-2 | Phrases matched positionally within one span, never across span boundaries | T147 | covered |

New:
> | C-9.2-2 | Phrases matched positionally within one span, and read from the original text across borders | T147, W-110 | open |

**Witness.** New row:
> | W-110 | §§9.1, 9.2, 10.3, 10.4, 10.5, 13, 15, 16; D2 §§3.1, 3.3, 4 | Phrases read at a border | The texts of W-107 with byte ranges written by hand. Further: "cedar", 20,000 spaces and "猫", cut inside the spaces; "pi", U+0308 and "猫" as three spans, asked for `pï猫`; "👩‍💻猫" cut inside the emoji; one phrase over three spans; the two spans in two segments, and in a segment and the delta. The `NOT` of each phrase by itself. One character changed so that it still differs after item 1. `am猫` in "spam猫", `container контейнер` in "containers контейнер". A neighbour outside the filter; a redaction between two words; a correction of a tag, a purge and an expired key between the reading and the release; a barrier on a span that was read and gave nothing. The work budget ended before the last text. → Every phrase that stands there hits with the fixed bytes, and all touched spans are cited, three for `pï猫`. The changed ones are absent. No match goes through a span left out or over a redacted place, and nothing tells of it. After a change the answer is built again or refused. What was not read is not evaluated, and no absence is stated. Ranks of other items stay. Mutants: White space read only up to a bound and then taken as absent; an accent judged by itself; only the first span cited, or the second returned for `NOT`; the border between two segments judged from one side; an unread text taken as absent; a match over a redacted place |

Appendix B, §9.1: `| C-9.1-15 | A phrase left open by a border is read in the original text or stays not evaluated | W-110 | open | |`

**One entry, two or none?** Measured again, with the truth taken from all texts and not from the candidates (`probes/compare3.py`, 1,663 phrases, 420 texts of 92 KB, 442 true texts; old spans):

| | opened for a phrase | bytes read | worst | true texts missed |
| --- | --- | --- | --- | --- |
| two entries for each border (draft 2) | 0.57 | 151 | 10 | 0 |
| one entry | 6.2 | 1,967 | 60 | 0 |
| **no entry: the texts that vote 2 leaves open** | 10.3 | 2,725 | 154 | 0 |

On the 540 manual paragraphs: 0.66, 7.6 and 9.0. One entry is sound also for Codex's cases of 20,000 spaces, 4,200 accents and the cut accent, if an unclear border counts for every phrase. But it opens nearly as many texts as no entry, and needs a rebuild. **So: no entry.** Opening one short stored text took the program 0.3 ms (`logs/read-cost-3.log`, one run of 60 and 66 texts). **Served capacity is unknown.** By the shares above, a store of 100,000 such texts would have about 1,700 to 2,500 to open for an average phrase and tens of thousands for the worst. The second kind exceeds the budget of 2 s and stays "not evaluated". If that happens often in use, one entry or two can be added later, as speed and not as truth. Both would also run into the cap on repeated text.

---

# Stage (iii): the whole text

## 6. `AND` and `NOT` ask the whole text (D2 §3.3; D4 §§10.3, 24; changes D-205 B20)

**Place.** D2 §3.3, after the rule.

Old:
> **Prune segment `s` for `φ` only if the result is false.**

New:
> **Prune segment `s` for `φ` only if the result is false.** Where D4 asks a formula of a whole text, prune only positive atom occurrences: a segment pruned for `α` says that `α` matches no span of its content. `OR` each atom over all eligible parts of the text and the delta, with unresolved operands unknown, and then evaluate the formula.

**Check.** For one atom this is Proposition 3.1 with `φ = α`. A pruned part adds "false" to the `OR`, rightly; an unread part adds "unknown". So a known atom is known rightly, and three-valued evaluation of right values is right wherever it says true or false. Parts with only `a` and only `b` are each pruned for one atom, and `a AND b` is true for the text.

**Place.** D4 §10.3, step 10.

Old:
> - The words of `query_text`, and of each alternative, must all occur in one span. Words spread over several spans of a record do not match it.

New:
> - A formula is asked of one text: an original by itself, and each rendering by itself. An atom is true for a text when it matches one of its spans that are eligible and that the filters admit, unknown when it matches none and one of them was not evaluated, and false otherwise. Then the formula is evaluated in three-valued logic (D2 §3.3). So the words of `query_text`, and of each alternative, must all occur in one text, and `NOT x` holds for a text in which `x` stands in no admitted span.
>    - The exact item stays the record revision with its cited spans. It cites the spans in which its atoms match, or, where it rests on `NOT` alone, its first admitted span. It ranks by the best BM25 of a cited span; without a lexical match it has none.
>    - A text is decided before it is shown and before a window ends after it. If a cap ends the search inside a text, the answer names that text as not evaluated. A continuation is bound to the compiler of its plan.

**Place.** D4 §24, R-44, reading.

Old:
> Matching is per span; coordination records

New:
> Matching is per text (Amendment 3); coordination records

**Place.** R-44, reopened by.

Old:
> A bench result against per-span matching |

New:
> A bench result against matching per text |

**Place.** Evidence §4.15, Q4-4, trajectory.

Old:
> A two-word query whose words lie in one span, and in two spans of one record.

New:
> A two-word query whose words lie in one span, in two spans of one record, and of which a third record has only one; the `NOT` of each word.

**Place.** Q4-4, oracle.

Old:
> Only the one-span record matches.

New:
> The first two records match and the third does not. A record is returned for the `NOT` of a word only if the word stands in none of its spans.

**Place.** Evidence §4.10, W-23.

Old:
> with no exact hit on these records. The same in reverse order.

New:
> with an exact hit on the mixed record, which has both words, and on neither of the others. The same in reverse order.

**Place.** W-23, mutant.

Old:
> the words of one text are matched across spans. |

New:
> the words of a query are asked of each span alone. |

**Place.** Evidence, Appendix B, C-10.3-24.

Old:
> | C-10.3-24 | A query's words, and each alternative's, match only within one span | Q4-4 | covered |

New:
> | C-10.3-24 | A formula, a query's words and each alternative's are asked of one text | Q4-4, W-108 | open |

**Witness.** New row:
> | W-108 | §§10.3, 10.4, 9.4, 16; D1 Def. 16.2; D2 §§3.1, 3.3 | One text as the unit | Mixed notes of 2, 20 and 4,001 spans, the last in several parts, with `a` in the first span, `b` in the last and `c` nowhere; `a` again in a third span; a rendering that inserts `c`; a fragment that §9.1 leaves unknown in one span. Run every formula of up to three atoms with `AND`, `OR`, `NOT`, also `NOT` inside `NOT`, in the delta and in built tiers, over all windows; with one part unavailable; with one span outside the filter; with a cap inside the long note; with a continuation after a change of the compiler. → Truth is that of the reference matcher over the whole text. Each text counts once over all windows, also with repeated matches. `NOT c` returns the original and not the rendering. False `AND` unknown is false, true `OR` unknown is true, the other mixtures are open. An unavailable part leaves `NOT c` and `a AND b` open, but not `a OR c` where `a` is found. The span left out counts for nothing. At the cap the long note is named and not half decided. The order is that of the best cited span. The old continuation is refused. Mutants: Each span alone; original and rendering joined; a part pruned by the whole formula; false `AND` unknown left open; a text counted twice; a text decided before its last part; rank taken from an uncited span |

Appendix B, §10.3: `| C-10.3-26 | Truth, count, citation and rank of a text, and pruning of a text in parts | W-108 | open | |`

**Narrower than draft 2.** The item is a record revision with cited spans today, and stays one. So core §10.3 and annex R4 need no edit, and the rule on similarity overlap stays.

**Open before a vote:** the comparison with D-205 B20 on fresh episodes of the retrieval bench: first page, long notes, totals and time. It has not been made.

## 7. References read in the text (D2 §4; D4 §9.1). Needs vote 2

**Place.** D2 §4, item 4.

Old:
> and say nothing about what an extractor missed (D1 F-43).

New:
> and say nothing about what an extractor missed (D1 F-43). Where D4 says so, a path, an address or an issue reference that is not recorded is confirmed on the canonical text itself (item 3), if the text tells where it begins and ends. A possible spelling is no match and no absence.

**Place.** D4 §9.1, item 4, end.

Old:
> each with its span and extractor version.

New:
> each with its span and extractor version.
>    - **Read in the text.** Where the rule on borders below leaves a `path:`, `url:` or `issue:` atom unknown, UPMS applies the rules of this item to the original text of the admitted neighbouring spans, within the work budget (§16). A **foreign sign** is a character outside ASCII whose Unicode script is not Latin, Greek, Cyrillic or Inherited. The text is read as written, and once more with each foreign sign as a line break.
>    - **Confirmed.** Only a complete value with confirmed ends counts as exact: an issue reference that either reading gives; a path or address that the text as written gives and that holds no foreign sign. It hits as an E2 match does, with its bytes and every span that it touches.
>    - **Possible spelling.** A path or address that holds a foreign sign or that only the second reading gives. Also one that stands inside a path or address of the text, begins at its start or after a foreign sign, ends at its end or before one, and has the form of the kind that was asked for. It is shown apart from the exact group, with its bytes, and is in no total. Without a confirmed occurrence the atom stays unknown, asked for or negated.
>    - **Too long.** Inside a path or address of more than 4,096 bytes every such atom that stands there stays unknown.

**Why.** Codex is right that a name cannot be exact and its negation unknown (F-A3d-10). `https://work.example/trace。次` and `https://work.example/trace` are now both possible, and neither is exact.

**One uneven place.** A path that a span border cut out, like `src/a.py` in "在src/a.py中", is recorded today and counts as exact "over what was recorded" (D2 §4 item 4). Read in the text it would only be possible. I keep the recorded value: to take it back would lose 8 of the 27 found references in the fresh notes and 16 of the 51 in the others. The reviewer should say whether that may stand.

**Witness.** New row:
> | W-94 | §§9.1, 10.2, 10.4; D1 Def. 16.2, F-43, F-46; D2 §4 | References read in the text | With hand-written bytes, spans of the old and of the new splitter, in the delta and from built tiers, each reference by its atom, its `NOT`, `NOT` of its `NOT`, and in `AND` and `OR` with a known word. **Confirmed.** "修复#42已完成", "וABC-123", "ABC-123을", "See docs/v1.2/notes.txt. Then go." on old spans. **Possible.** `https://work.example/trace` and `https://work.example/trace。次` in "報https://work.example/trace。次"; `docs/说明.md` in "请看docs/说明.md的内容"; `用户/a.py` and `旧用户/a.py` in "旧用户/a.py". **None.** `sha-256abc`, `x_ABC-123`; `文書.md` in "repo/文書.md". **Too long.** An address of more than 4,096 bytes with `/kit/a.yaml` in it, asked for that path, for its own beginning and for a path that is not inside. → Confirmed ones hit with their bytes and their `NOT` does not. Possible ones are shown apart with their bytes, are in no total, and leave both polarities open. The two inside the long address are open, the third is absent. A known word decides `AND` and `OR` where it can. Mutants: a possible spelling counted as exact; its `NOT` returned; a possible one hidden; a space in place of the line break; a start after `/`; the long candidate passed over in silence |

Appendix B, §9.1: `| C-9.1-16 | A reference is exact only with confirmed ends; possible spellings are shown apart and decide nothing | W-94 | open | |`

**Narrower than draft 2.** No second extraction, no new entries, no rebuild of E2. So the exception in annex R7.5 is not needed, and F-A3d-11 has no object any more.

---

# Limits, readings and record

- **After all stages** it stays true that parts of a longer name are not found (`HOME` in `JAVA_HOME`), that a singular does not find its plural over a border, and that two characters of Japanese or Korean and mixed Chinese fragments stay "not evaluated".
- **A tension that vote 2 keeps.** For D2 a phrase matches one span, so "absent" is right over spans. D4 says "not evaluated" although D2 has a value. D-221 did the same. Vote 5 removes the tension.
- **D1.** Definition 16.2 speaks of the route's stated representation, and permits a span and a text. F-46 asks to state limits. No change.
- **Core §5.9 and annex R2** stay: the span is the unit of tag, index and citation.
- **What old spans recorded wrongly stays recorded.** From "See https://wiki.example.org/a.html" an old note has `https://wiki`, and that address is still found there. Only new notes are free of it.
- **Not tried:** the service with any new rule, the database with vote 2 or 5, stores of real size, texts with thousands of borders, the key time of D4 §15, the retrieval bench. The rows of evidence are proposals. None has run.
- **The data.** The manual pages were seen since draft 1 and the fresh texts since draft 2, so nothing here is a held-out test. The random texts were made for this draft; the last of three seeds had not been seen when the rule was fixed.
- **Lineage.** The stages were asked for by the coordinator. The words of 4a to 4c, of vote 6's pruning and of "Only a complete value with confirmed ends counts as exact" are Codex's or close to his. Codex cannot review these independently.
- **Scientific record:** none material. D2 gets the edits of votes 5 to 7. No meaning of D1 changes.
