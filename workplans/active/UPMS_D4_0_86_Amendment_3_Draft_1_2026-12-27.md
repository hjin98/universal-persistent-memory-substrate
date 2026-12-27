# D4 0.86 and evidence 1.90 · Amendment 3, draft 1: what stands in a text is found across the borders of its spans

27 December 2026 · SSDP 7.2.1 · D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified, not reviewed.** An author cannot accept its own text.

**What is wrong.** At capture a text is cut into spans at every change of script or language and at some full stops inside words (§8.3). References and phrases are then looked for in one span at a time. A note says "Dockerコンテナの移行", and a search for "コンテナの移行" answers "exact, 0" and states absence. `NOT "コンテナの移行"` returns the note. The same happens to `docs/v1.2/notes.txt` and to `ABC-123` before a Chinese character (F-CH-01, F-RP85-05, F-LEAD-E2-01).

**The rule.** *A question is asked of the text. The spans carry tags, index entries and citations, and hide nothing.* Points 1 to 3 apply it to phrases, references, and `AND`/`NOT`. Point 4 holds four small rules. Each point can be decided alone. Points 1 and 2 share one rebuild.

| File changed by reading, not edited | SHA-256 | Places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` | §9.1 heading, first line, items 1, 3 and 4; §9.2 row E1; §9.5; §10.1; §10.2 item 4; §10.3 step 10; §10.4; §24 R-44 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` | reference matcher; W-23; W-56; Q4-4; C-9.2-2; C-10.3-24; new rows W-94, W-95 and W-107 to W-110; new rows of Appendix B |

Each old text stands exactly once in its file (checked by script). New W rows go below the last W row. New rows of Appendix B go after the last row of their section.

**Overlaps.** *Amendment 1*: one row, W-56, with other words. *Amendment 2, draft 2*: no old text in common. The script applied both in both orders, with the same result. This amendment takes over points 1 to 3 of its draft 1 and the numbers W-94, W-95, C-9.1-14, C-9.1-15 and C-10.4-5.

## 1. A phrase is found across the borders of spans (F-CH-01)

**Place.** D4 §9.1, heading.

Old:
> Version 2 is version 1 with the rule of D-221 for `zh` with script `Hani`)

New:
> Version 2 is version 1 with the rule of D-221 for `zh` with script `Hani`. Version 3 is version 2 with item 5)

**Place.** D4 §9.1, first line.

Old:
> Applied to original text, per span, never to stored bytes (core §5.9):

New:
> Applied to original text, never to stored bytes (core §5.9): items 1 to 3 per span, items 4 and 5 to the whole text. A **text** is the whole original text of one revision, or the text of one rendering.

**Place.** D4 §9.1, item 3, end.

Old:
> the offset map is stored with the postings, so a match cites exact original bytes.

New:
> the offset map is stored with the postings, so a match cites exact original bytes. Item 5 below adds the matches across borders.

**Place.** D4 §9.1, before "Coverage reports".

Old:
> Coverage reports a span whose language has no analyzer of its own as `degraded: n-gram only`, never as not found (core §5.9, T60).

New:
> 5. **Across borders.** An atom also matches where its characters stand in the text across a border between neighbouring spans.
>    - **Comparison.** Both sides are taken after item 1, with each run of white space as one space, and the atom without the punctuation and spaces at its ends. Punctuation inside counts. There are no words, stems or dictionary here, and a part of a word counts.
>    - **Citation.** The hit cites every span that it touches, and the release record holds them all. Inside one span items 2 and 3 hold as before.
>    - **Index.** For each border E1 holds up to three tokens of an own kind: the two characters beside the border, and these two with one more character on the left or on the right. They belong to the span before the border and count for no length or rank. An atom of two characters looks for the pair. A longer one looks, for each place where a border can cut it, for the tokens of three characters that it has there. A segment lacks an atom only if it lacks a term of it and, for every such place, one of that place's tokens (D2 §3.3).
>    - **Confirmation.** Every hit is confirmed on the original text around the border. Where a run of white space or combining marks of more than 4,096 bytes (**initial default**) keeps a place from being decided, the atom counts there as not evaluated, with `atom_not_representable`.
>
> Coverage reports a span whose language has no analyzer of its own as `degraded: n-gram only`, never as not found (core §5.9, T60).

**Place.** D4 §9.2, row E1.

Old:
> A phrase is matched positionally within one span; phrases never cross span boundaries

New:
> A phrase is matched positionally within one span, and across the borders of neighbouring spans by §9.1 item 5

**Place.** D4 §9.5, end.

Old:
> In a contained scope (§14.6), A is not rebuilt until the scope's restore review.

New:
> In a contained scope (§14.6), A is not rebuilt until the scope's restore review. After a new version of the analyzer or of the extraction, entries of the version before answer nothing: until the rebuild covers a span, §9.3 holds for it. Both changes that come together take one rebuild.

**Why this form.** Section 5 compares six. Better cuts would repair new Japanese and dotted Latin text only, and would leave stored notes and all mixed notes untrue. "Not evaluated" at borders would be true and nearly useless: in the own texts it leaves 54% of the phrases that are there open, and 66% of those that are not. The border tokens do not depend on a language tag, so a corrected tag changes nothing here.

**Place.** Evidence, reference matcher.

Old:
> including offsets back to the original and phrases near span boundaries.

New:
> including offsets back to the original and phrases near and across span boundaries, and it reads references over the whole text.

**Place.** Evidence, Appendix B, C-9.2-2.

Old:
> Phrases matched positionally within one span, never across span boundaries | T147 |

New:
> Phrases matched positionally within one span, and across borders by the characters as they stand | T147, W-107 |

**Witness.** New row:
> | W-107 | §§9.1, 9.2, 9.3, 10.4; D1 F-45, F-46; D2 §3.3 | Phrases across borders | **Texts.** One note each: "Dockerコンテナの移行", "データベースの移行を行く", "Обновили контейнер Docker вчера", "컨테이너API를 배포", "ย้ายฐานข้อมูลPostgreSQLแล้ว", "نقلنا قاعدة PostgreSQL أمس", a text of two source classes, one with two spaces and one with a line break at a border, one in NFD and one in full-width letters. **Run.** For every pair of characters in each text ask for the phrase between them, its `NOT`, and it as plain text; in the delta, in built tiers, and with the border between two parts of one long text. Ask also for each phrase with one character changed. Correct one tag and repeat. Put 5,000 spaces on one side of a border. Redact a word beside a border. → Each phrase that stands across a border hits at its original bytes and cites every span it touches; its negation does not return a text of these spans; each changed phrase gives no hit and, where nothing else is open, absence. The 5,000 spaces give "not evaluated". The joined text after the redaction is found and the removed word is not. The release record names every cited span. The rank of the other hits is as without border tokens. Skipped segments agree with D2 §3.3, checked by the reference matcher. Mutants: No border token at a part's end; the token on the span after the border; only one side's token asked; a border passed over in pruning; only the first span cited; white space compared as written; border tokens counted in lengths |

Appendix B, §9.1: `| C-9.1-16 | An atom matches across borders by its characters, cites every span touched, and is open where a border cannot be decided | W-107 | open | |`

**Cost.** One rebuild of E1 in every scope. The index grows by 1 to 20% for most languages and to 2.9 times for Japanese, which today has the smallest index because most of its spans are too short for a trigram. Afterwards Japanese needs about as much per byte of text as the others. **Recommendation: yes.**

## 2. A reference is read in the whole text, beside any script (F-RP85-05, F-LEAD-E2-01)

**Place.** D4 §9.1, item 4, beginning.

Old:
> 4. **Rule-based E2 extraction, version 2** (the rules of version 1; the number changed once, so that E2 is rebuilt with analyzer version 2, D-221; from now on it changes only with the extraction's own rules):

New:
> 4. **Rule-based E2 extraction, version 3** (version 2 had the rules of version 1 under a new number, D-221; version 3 adds the three rules below; the number changes only with the extraction's own rules):

**Place.** The same item, end.

Old:
> each with its span and extractor version.

New:
> each with its span and extractor version.
>    - **The whole text.** The text is read as one and not span by span. A value belongs to the span where it begins, can reach into the next ones, and cites every span that it touches.
>    - **Two readings.** A **foreign sign** is every character outside ASCII whose Unicode script is not Latin, Greek, Cyrillic or Inherited; the Unicode version belongs to the extraction's identity. The text is read as written, and once more with each foreign sign as a line break. What either reading finds is recorded once, with its original bytes. In both, a URL can begin directly after a foreign sign. A request's text is read the same way (§10.2 item 3).
>    - **Paths and URLs that hold a foreign sign.** Nothing tells where such a name begins or ends in "请看docs/说明.md的内容". So a `path:` or `url:` atom whose value holds a foreign sign also matches inside a recorded value of its kind, where it stands there as written and each of its ends is an end of that value or stands beside a foreign sign.

**Why.** *Which characters may stand beside a reference:* one rule in place of a list. It covers Han, kana, Hangul, Thai, Lao, Khmer, Burmese, Arabic, Hebrew and Indic letters, so also particles written onto the reference (`ABC-123을`, `וABC-123`), and full-width signs, curly quotes, dashes and circled numbers. Latin, Greek and Cyrillic letters hide a reference as before, so `sha-256abc`, `x_ABC-123` and `5 mΩx` give none. A line break and not a space, because "5请ms" would become "5 ms". In 60,000 random texts without foreign signs the result was that of version 2.

*Ambiguous paths:* drafts before this one made them "not evaluated". With the literal match every reference of the test texts is found and nothing stays open. The price: `path:用户/a.py` also hits `旧用户/a.py`, and its `NOT` leaves that note out. For such a hit the text is in front of the reader; the left-out note is an untrue negative that remains.

**What is no longer recorded:** pieces that borders had cut, such as `https://wiki` out of `https://wiki.example.org/a.html`, and `をhttps`.

**Witness.** New row:
> | W-94 | §§9.1, 9.3, 9.5, 10.2, 10.4; D1 F-46 | References across borders and beside other scripts | **Hits.** One note each, in the delta after extraction and from built tiers: "请看ABC-123的说明", "ABC-123を", "ABC-123을", "וABC-123", "修复#42已完成", "见https://a.b/c。", "在src/a.py中", "把src/a.py改成src/b.py" (both), "See docs/v1.2/notes.txt. Then go.", "https://wiki.example.org/setup/ar.html،", "“src/a.py”", "请看docs/说明.md的内容" with `path:docs/说明.md`. Ask for each by its atom, by `NOT` of it, and in plain text between Chinese characters. **Record.** Read the extraction of "截止2026-12-27前" and "共5 ms", which no atom can ask for. **None.** `sha-256abc`, `x_ABC-123`, `5 mΩx`, `5请ms`; `path:说明.md` on the note with `docs/说明.md`. **Stated limit.** `path:用户/a.py` on "旧用户/a.py", and `path:明.md` on the note with `docs/说明.md`. **Parts.** A path over the border of two parts of a long text. **Version.** Search before, during and after the rebuild from version 2. The reference matcher is written from §9.1. → Each reference hits at its original bytes and cites every span touched; its negation does not return the note once point 3 of Amendment 3 is in force, and before that not for a note of one span. The date and the quantity are recorded; the texts under "None" give no hit. The two stated limits hit. During the rebuild no structural absence is stated over spans not yet covered and no value of version 2 is used. Mutants: The second reading dropped, for each kind; a space for the line break; one script missing; extraction span by span; the locator cut at the border; the match inside a value without the condition on its ends; the version left at 2 |

In the row above, `path:说明.md` gives no hit because the sign before it is `/`. As before, a path is asked by its whole recorded form.

Appendix B, §9.1: `| C-9.1-14 | References are read in the whole text, beside every script; paths and URLs that hold a foreign sign match where they stand | W-94 | open | |` and `| C-9.1-15 | A new analysis or extraction version is served only from its own entries; meanwhile answers stay true | W-94, W-110 | open | |`

**Cost.** One rebuild of E2, together with that of point 1. A text is read twice: 0.5 to 2.1 s of processor time for a MiB of hostile text, against 0.1 to 0.9 s. The atoms `date:`, `quantity:` and `code:` of piece P85 are not in D4 §10.1 and nothing here needs them, so they stay out. **Recommendation: yes.**

## 3. `AND` and `NOT` are asked of the whole text (changes D-205 B20)

**What is wrong.** The owner decided on 3 December that matching is per span "as built" (D-205 B20, R-44). In a text of one language there is one span, so words are already combined over the whole note there. In a mixed text a span is often one word. So the same question has two meanings, and a tag decides which. `NOT x` returns nearly every note of several spans, also one that has `x`: 516 of 528 times in the made texts and 5,143 of 6,464 times in real manual pages. With points 1 and 2 alone it is still 499 and 4,836.

**Place.** D4 §10.3, step 10.

Old:
> - The words of `query_text`, and of each alternative, must all occur in one span. Words spread over several spans of a record do not match it.

New:
> - A formula is asked of one text (§9.1), not of one span. The words of `query_text`, and of each alternative, must all occur in one text; `NOT x` holds for a text in which `x` stands nowhere. A record's original and each rendering are texts of their own.
>    - An atom is true for a text where it has a hit, unknown where it has none and §9.1 or §10.4 leaves it open for a span or border of the text, and false otherwise.
>    - A hit cites the spans that its atoms' matches touch; one that rests on `NOT` alone cites the first span that the filters admit.
>    - A segment that may hold only a part of a text is pruned for each atom by itself, with the atom as the formula of D2 §3.3, and the formula is decided when all parts are.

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
> A query's words, and each alternative's, match only within one span | Q4-4 |

New:
> A formula, a query's words and each alternative's are asked of one text | Q4-4, W-108 |

**Witness.** New row:
> | W-108 | §§10.3, 10.4, 9.4; D1 Def. 16.2; D2 §3.3 | One text as the unit | Mixed notes of 2, 20 and 4,001 spans, the last in several parts, with `a` in the first span, `b` in the last and `c` nowhere; a rendering that inserts `c`; a fragment that §9.1 leaves open in one span. Run every formula of up to three atoms with `AND`, `OR`, `NOT` in the delta, in built tiers, and with one part unavailable. → Truth is that of the reference matcher over the whole text. `a AND b` hits and cites the two spans. `NOT c` returns the original and not the rendering; `NOT a` returns neither. The open fragment leaves its text open under `NOT` and `AND` and is settled by a hit elsewhere in the text. With one part unavailable, `a AND b` and `NOT c` are not evaluated for that text. No record is counted twice. Mutants: Each span alone; original and rendering joined; a part pruned by the whole formula; an open span taken as false; a text decided before its last part |

Appendix B, §10.3: `| C-10.3-26 | Truth of an atom and a formula for a text, its citations, and pruning of a text in parts | W-108 | open | |`

**Cost.** No rebuild. A query of several words gets more hits in long notes, also where the words stand far apart; the rank decides what comes first. No measurement of the retrieval bench was made. **Recommendation: yes.** Without it points 1 and 2 are true for a single phrase or reference and `NOT` stays wrong.

## 4. Four small rules

### 4a. The language filter (F-CH-05)

**Place.** D4 §10.1.

Old:
> record kinds, channels, source classes, languages; `archive_included`

New:
> record kinds, channels, source classes, languages (a tag admits itself and every longer tag that begins with it and a hyphen, case ignored, as the basic filtering of RFC 4647: `zh` admits `zh-Hans`, and `zh-Hans` does not admit `zh`); under a filter on languages or source classes an atom counts where its match touches an admitted span; `archive_included`

**Why.** Today `zh` leaves out every note tagged `zh-Hans`. **Recommendation: yes.**

### 4b. Full-width signs in a formula (F-CH-06)

**Place.** D4 §10.2, item 4.

Old:
> an invalid explicit formula returns `plan_invalid{position, reason}` and no repair is guessed.

New:
> an invalid explicit formula returns `plan_invalid{position, reason}` and no repair is guessed. Outside quotation marks the full-width `（`, `）` and `＂`, and `：` after the name of a structural atom, are the signs of the formula, as §9.1 item 1 folds width. Any other double quotation mark or corner bracket there (`“ ” „ « » 「 」 『 』`) is refused with its position and `reason: quotation_mark`; inside `"` it is text.

**Why.** Today they become part of a word, and the answer is an absence. A width variant is the same sign. A curly quote is not, and it can be text, so the asker is told. **Recommendation: yes.**

### 4c. Two sentences beside an absence (Q-CH-1, and point 3 of Amendment 2, draft 1)

**Place.** D4 §9.1, item 1.

Old:
> half-width to full-width for katakana).

New:
> half-width to full-width for katakana). Nothing else is folded: an invisible character inside a word, or a radical or letter of another script in place of the usual one, makes a different text that looks the same.

**Place.** D4 §10.4.

Old:
> Similarity and hub routes never support absence (RT2).

New:
> Similarity and hub routes never support absence (RT2). Beside the statement, in data and text, the answer adds: "Characters that only look alike count as different, and part of a longer name (HOME in JAVA_HOME) may not be found. Words written together are looked for together; try them with spaces too."

**Why.** `部署回滚计划` as one run is one phrase. The absence is true for that plan, but the asker may have meant three words. To cut the run by guess would change the question. A part of a longer name is not looked for under the word rule of §9.1 item 2; section 6 shows how often. D1 F-46.1 asks that material limits are stated, and this fixed text does. **Recommendation: yes.**

### 4d. An underscore at the end of a Chinese fragment (F-CE-04)

The program is repaired and D4 stays. The test belongs into W-56, as Amendment 2, draft 1, point 2 had it.

**Place.** Evidence §4.10, W-56, trajectory.

Old:
> Check the original byte ranges of both positive hits, excluding the trailing full stop from the Han range.

New:
> Check the original byte ranges of both positive hits, excluding the trailing full stop from the Han range. **Underscore.** On notes corrected to `zh-Hans`, and on copies tagged `zh`/`Hani`, first in the delta and then from the built tiers, require a hit for `_用户` in "请检查 id_用户 的值", for `变量_` in "请检查 变量__名 的值" and for `_数据` in "变量_数据库 已改名". Repeat the first with a full-width underscore in the note and, separately, in the query. Require an exact total, and in a note of one span that the negated fragment does not return it. In "用户名称 2026 已经改名" require `_用户` to hit and `_回滚` and `2026_` to be absent. Take the reference's rule from §9.1, not from the program.

**Place.** W-56, last mutant.

Old:
> the rule for one of the two tags only |

New:
> the rule for one of the two tags only; the outer underscore looked up as written; the outer underscore dropped from an atom without Han |

### Witnesses of point 4

New rows:
> | W-95 | §§9.1, 10.4; D1 F-46 | The sentences beside an absence | Three notes in separate scopes, tagged `zh`: "数据库" with U+FE00 after the first character, "数据库" with U+200B there, and "⽤户" with U+2F64. Ask for "数据", "数据" and "用户" in the delta and from the built tiers. In a note "部署 与 回滚 的 计划" ask for `部署回滚计划`, and for the three words; in an English note with `JAVA_HOME` only, for `HOME`. Controls: the same notes in ordinary characters, and a mixed fragment that §9.1 leaves open. → The first three answers, that for the single run and that for `HOME` state absence with the exact two sentences of §10.4, in data and text. The three words hit. No answer without an absence statement has the sentences. Mutants: The sentences missing in data or in text; on an answer without absence; the run cut into words without a statement |
> | W-109 | §§10.1, 10.2, 5.1; RFC 4647 §3.3.1 | Language filter and signs of a formula | **Filter.** Notes tagged `zh`, `zh-Hans`, `zh-Hant`, `en`, `und` and one mixed; filter each tag, `ZH` and `z`; a phrase across the border of an admitted and another span; the same with source classes. **Signs.** `（部署 OR 回滚） AND 数据库`, `path：src/a.py`, `＂a b＂`, and the same in ASCII; `“a b”` and `「a」` outside and inside `"`; `函数：x`. → `zh` admits the first three tags, a longer tag itself only, `z` nothing. The phrase counts if one touched span is admitted. The full-width formulas give the plan of the ASCII ones. The other marks are refused with position and reason outside `"` and are text inside. `函数：x` is a word. Mutants: Whole tags compared; any prefix without the hyphen; a width variant taken as text; curly quotes read as `"`; the position counted in the folded text |
> | W-110 | §§9.3, 9.5; annex R6 item 4 | The one rebuild | A store with entries of analyzer 2 and extraction 2, some spans saved during the rebuild, stopped after each part and started again; search phrases, references and their `NOT` at each stop. → Every answer is true or names what was not evaluated; no absence rests on an entry of version 2; both tiers are built once; afterwards every stored note answers as a new one; texts, spans, tags and A keep their identities. Mutants: An entry of version 2 used for a phrase or a value; the rebuild run twice; an absence stated during it |

Appendix B: §10.1 `| C-10.1-15 | Language filters admit longer tags; a match counts where it touches an admitted span | W-109 | open | |`; §10.2 `| C-10.2-8 | Full-width signs are signs; other quotation marks are refused with their position | W-109 | open | |`; §10.4 `| C-10.4-5 | The absence statement comes with the two fixed sentences | W-95 | open | |`

**Cost of point 4.** No rebuild. Two sentences in each answer that states absence.

## 5. The forms compared

**Texts.** *Own*: 44 made notes in 19 languages and mixtures, with 528 phrases, 264 pairs of words and 61 references copied from them; written before any form was tried. *Manual pages*: 540 paragraphs from the pages installed on the computer, in 9 languages, 6,464 phrases and 3,168 pairs; chosen after the first run on the own texts had pointed to the form, and no rule was changed for them. *P85*: the texts of that review, seen before by its author and by this one. The numbers come from the program's own analyzer, splitter and matcher on one text at a time, **without the database and the served path**.

| | now | better cuts | cut at sentences only | borders (points 1, 2) | **borders and text (1, 2, 3)** | "not evaluated" |
| --- | --- | --- | --- | --- | --- | --- |
| Own: phrase there, reported absent (528) | 226 | 178 | 43 | 6 | **6** | 5, and 285 open |
| Manual pages: the same (6,464) | 1,380 | 930 | 91 | 27 | **27** | 18, and 1,708 open |
| Own: its `NOT` returns the note | 516 | 441 | 111 | 499 | **6** | 237, and 282 open |
| Manual pages: the same | 5,143 | 4,968 | 845 | 4,836 | **27** | 3,457, and 1,696 open |
| Own: two words of a note, reported absent (264) | 188 | 171 | 53 | 173 | **7** | 160 |
| Manual pages: the same (3,168) | 1,276 | 1,204 | 202 | 1,269 | **61** | 1,254 |
| Own: phrase not there: untrue hits / open (528) | 0 / 37 | 0 / 37 | 0 / 32 | 0 / 37 | **0 / 37** | 0 / 349 |
| Own: reference there, reported absent (61), old rules | 31 | 10 | 36 | 36 | 36 | 0, and 31 open |
| The same with the two readings and the literal match | 27 | 4 | 1 | 1 | **1, then 0** | 0, and 27 open |
| Stored notes | wrong | wrong until cut anew | wrong until cut anew | right after the rebuild | **right after the rebuild** | open |
| Spans, locators and evidence of stored notes | same | change | change | same | **same** | same |

- "1, then 0": one URL directly after a Chinese character was missed. The rule on the beginning of a URL was added after this result was seen.
- Manual pages: one untrue hit in 6,480 questions for phrases that are not there, the same in every form.
- P85's texts: now 131 of 300 English paths and 102 of 120 English URLs are reported absent, and of the Chinese ones 258 of 270 and 90 of 90. With points 1 and 2 all are found.

**Index tokens at a border.** All three tokens, or the pair alone:

| | all three | the pair alone |
| --- | --- | --- |
| E1, manual pages, Japanese | 2.88 times | 1.57 times |
| Chinese, simplified / traditional | 1.20 / 1.15 | 1.06 / 1.04 |
| Korean / Russian / Ukrainian / Arabic | 1.13 / 1.07 / 1.07 / 1.06 | 1.04 / 1.02 / 1.02 / 1.02 |
| English / German | 1.04 / 1.01 | 1.01 / 1.00 |
| Notes read to confirm, for 468 true ones (1,620 phrases over 540 notes) | 784 | 15,633 |

All three are proposed: the pair alone makes the program open 33 notes for each true one. In 60,000 random texts the tokens missed none of the 31,258 texts with a match across a border. Making them took 0.3 s for 6,879 borders, with a window that begins at 32 bytes and grows; a fixed window of 4,096 bytes took about 70 times as long and gave the same tokens.

**What else was looked at.**
- *Redaction.* A removed piece leaves two neighbouring spans. A phrase across the gap is found, as a reader of the replacement sees it. Removed bytes are nowhere in the index.
- *Deleted or tagged neighbour.* Tags, suppression and deletion act on whole records, so all spans of a text share them.
- *Correction of a language tag.* Border tokens and references do not depend on it. The span's own terms are made anew as today.
- *Long texts and key time.* A border needs only the bytes beside it. Extraction opens the text as the worker already does.
- *Better cuts* would still give fewer spans and better tags for new Japanese notes. They would change the identity of the language identifier, and nothing here needs them.
- *Versions.* Analyzer 3, extraction 3, a new compiler version, one rebuild of E1 and E2. A and the stored spans stay.

## 6. What stays untrue or open

- A part of a longer name inside one span, as `site` in `site.conf` or `HOME` in `JAVA_HOME`, is reported absent (the word rule of §9.1 item 2). All 6 and 27 phrases that are left are of this kind, and so are the words behind the 7 and 61 pairs. It has nothing to do with borders. Whether names should also be cut at `_`, `.` and digits is a separate question for §9.1; point 4c states the limit meanwhile.
- Two characters of Japanese or Korean inside one span, and mixed Chinese fragments, stay "not evaluated".
- Across a border there are no stems: "container контейнер" does not find "containers контейнер".
- `path:用户/a.py` also hits `旧用户/a.py` (point 2).
- A rendering holds the text of one span. If that span ends inside a reference, the rendering's text has the reference cut, and the cut value is recorded for it.
- Until the rebuild is done, structural searches say "not evaluated", and words are read from the text directly within the caps.

## 7. For the owners of other texts

- **D2, reading to confirm.** §3.2 and §3.3 say that an atom "matches some span of `C_s`" and that no "span of `C_s` satisfies" the formula, and treat a phrase as the `AND` of its terms. Here a match across a border belongs to the span before it, the phrase is that `AND` *or* one of its border places, and a formula over a text in parts is pruned per atom. Proposition 3.1 then holds as written for each atom. D2 §9.4 already asks for tests with "phrases across span" boundaries. A sentence in D2 would make it plain; no method changes.
- **D3, reading to confirm.** Annex 6.32 R7.5: "both versions serve until the new one covers the population it claims". For E1 and E2 this amendment serves only the new version and says what is not evaluated, as annex R6 item 4 and D4 §9.3 allow and as D-221 was done, because the entries of the old version are what is wrong. Annex R2 stays: the span is the unit of index and citation.
- **D1.** Definition 16.2 asks whether an item satisfies the predicate "over the route's stated representation". Point 3 follows it better than the text in force. No change.
- No SERIOUS CHALLENGE. Core §5.9 is not touched.

## Limits

- The numbers are from prototypes on small texts, one computer, one run each. No database, no delta, no answer of the served search was tried with the new rules. Rebuild time on a real store is not known.
- The rows of evidence are proposals. None has run. A yes accepts no code and closes no evidence row.
- **Lineage.** The two readings and their line break come from draft 1 of Amendment 2 and piece P85. The list of scripts became one rule here.
- **Scientific record:** none material. No meaning of D1 and no method of D2 changes.
