# D4 0.86 and evidence 1.90 · Amendment 3, draft 5: six small rules for search

27 December 2026 · SSDP 7.2.1 · D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified.** Codex (Sol) reviewed draft 3 (`UPMS_D4_0_86_Amendment_3_Sol_Review_3_2026-12-27.md`): votes 1, 3 and 4a to 4d PASS with named words. Drafts 4 and 5 have only these six, with the named words word for word (table at the end). Codex confirmed draft 4 (`UPMS_D4_0_86_Amendment_3_Sol_Confirmation_2026-12-27.md`): votes 1, 3, 4a and 4d PASS; 4c PASS with named words for W-95; 4b PASS with named words for the owner page only. Draft 5 puts the words into W-95 and changes nothing else in the text to be ratified. An author cannot accept its own text.

**How to vote.** Each row is one vote. A yes adopts words. It accepts no program and closes no evidence row.

| Vote | What it says | Text | If it waits |
| --- | --- | --- | --- |
| 1 | stops inside a path, address or number end no sentence | D4 §8.3; V-10 | links in new notes go on being cut and not found |
| 3 | the answer says that `AND` and `NOT` look at one passage | D4 §10.3; W-107 | `NOT x` returns notes with `x`, and nobody is told |
| 4a | the filter `zh` admits `zh-Hans` and `zh-Hant` | D4 §10.1; W-109 | such notes stay outside the filter |
| 4b | full-width signs in a formula | D4 §10.2; W-109 | such a formula is read as words |
| 4c | a hint beside an absence statement | D4 §§9.1, 10.4; W-95 | a known limit stays unsaid |
| 4d | tests for an underscore beside Chinese | W-56 | a repair that exists stays untested by the row |

The old votes 2 and 5 (phrases across a border) are now Amendment 6. The old votes 6 and 7 are later work (`build-order-4.md`). No sentence here needs one of them. Each of the six stands alone.

| File changed by reading, not edited | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |

Both are read with Amendment 1, draft 6 (`6b249535a89b910668ba69b3b406c09cdbdb9000dc795fdc816b872f77e222b6`; D-244). D2 1.18, core 6.35 and annex 6.33 are not touched. Each old text stands exactly once in its file. Amendments 2, 4, 5 and 6 are proposals without an old text in common with this one; every order gives the same result (checked by script). New W rows go below the last W row, new rows of Appendix B after the last row of their section. Numbers used: W-95, W-107, W-109; C-8.3-8, C-10.1-15, C-10.2-8, C-10.3-26, C-10.4-5.

**What vote 1 gives,** in trials outside the service, for new notes: of 35 fresh references 27 are found and not 17; of 61 others 51 and not 30; of 900 English ones of piece P85 all and not 667; of 870 Chinese ones 397 and not 157. It repairs hardly any phrase.

## 1. A full stop inside a word ends no sentence (D4 §8.3)

**Place.** D4 §8.3.

Old:
> Mixed-language text is split into spans at script and language-run boundaries before tagging.

New:
> Mixed-language text is split into spans at script and language-run boundaries before tagging. The language runs of an alphabetic script are looked for sentence by sentence. There `.`, `!` and `?` end a sentence only before white space or at the end of the text. This removes these sentence cuts inside paths, addresses and numbers. A change of these rules gives the identifier a new version. Stored spans and tags stay as they are.

**Witness.** Evidence, V-10.

Old:
> A third case has two languages in one script.

New:
> A third case has two languages in one script. **Full stops:** "Moved docs/v1.2/notes.txt to https://wiki.example.org/a.html?lang=en!draft. Restart is not needed." is one span, or is cut only after "draft. ", and `path:docs/v1.2/notes.txt` and `url:https://wiki.example.org/a.html?lang=en!draft` are recorded from it. A note stored under the version before keeps its spans, tags and generations. Mutants: a cut inside a word at `.`, at `?` and at `!`, one by one.

Appendix B, §8.3: `| C-8.3-8 | A stop ends a sentence only before white space or the text's end; stored spans stay | V-10 | open | |`

**Cost.** The version of the identifier changes, and with it what restore binds. A scope whose review approved the old binding and has not run it yet needs a new review (§14.6). Nothing stored is analyzed again.

## 3. The answer says that `AND` and `NOT` look at one passage (D4 §10.3)

**Place.** D4 §10.3, step 10.

Old:
> - Coordination records are matched on their text in the canonical tables, without BM25 or similarity.

New:
> - The answer to a plan with `NOT`, or with words that must occur together, adds in data and text: "Words that must occur together, and NOT, are checked in one passage at a time. A new language or script starts a new passage. So a note can hold all the words and be missed, or hold x and be returned for NOT x." Show this notice for per-span evaluation when an eligible text has several admitted spans.
>    - Coordination records are matched on their text in the canonical tables, without BM25 or similarity.

**Why.** D-205 B20 stays as decided. But `NOT x` returns notes that have `x`, and nobody is told.

**Witness.** New row:
> | W-107 | §10.3; D1 F-46 | `AND` and `NOT` look at one passage | "Dockerコンテナの移行", an English sentence followed by a German one, and a note of one span, with the spans written by hand. Ask for two words of different spans, for `NOT` of a word of the first span, and for one word alone. Again with a filter that admits one span of each note; and with a mixed note that the reader may not read beside notes of one span. → The first two answers have the exact sentence of §10.3 step 10 in data and text; the mixed note is missed by the one and returned by the other. No other answer has the sentence. The mixed note that may not be read changes nothing. Mutants: The sentence missing in data or in text; shown for one word alone, for texts of one span, or because of a hidden text or a span outside the filter |

Appendix B, §10.3: `| C-10.3-26 | An answer to AND or NOT says that one passage is checked at a time | W-107 | open | |`

## 4a. The language filter (F-CH-05)

**Place.** D4 §10.1.

Old:
> record kinds, channels, source classes, languages; `archive_included`

New:
> record kinds, channels, source classes, languages (a tag admits itself and every longer tag that continues it after a hyphen, case ignored: `zh` admits `zh-Hans`, and `zh-Hans` does not admit `zh`; apply these ranges throughout §§10.7 and 10.8, and intersect compatible ranges by retaining the more specific tag. Apply where those reads use language filters.); `archive_included`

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
> Check the original byte ranges of both positive hits, excluding the trailing full stop from the Han range. **Underscore.** Put W-56's underscore controls in one span. On notes corrected to `zh-Hans`, and on copies tagged `zh`/`Hani`, first in the delta and then from the built tiers, require a hit for `_用户` in "请检查 id_用户 的值", for `变量_` in "请检查 变量__名 的值" and for `_数据` in "变量_数据库 已改名". Repeat the first with a full-width underscore in the note and, separately, in the query. Require an exact total, and in a controlled note of one span that the negated fragment does not return it. In "用户名称 2026 已经改名" require `_用户` to hit and `_回滚` and `2026_` to be absent. Take the reference's rule from §9.1, not from the program.

**Place.** W-56, last mutant.

Old:
> the rule for one of the two tags only |

New:
> the rule for one of the two tags only; the outer underscore looked up as written; the outer underscore dropped from an atom without Han |

## Witnesses of 4a to 4c

New rows:
> | W-95 | §§9.1, 10.4; D1 F-46 | The hint beside an absence | Three notes in separate scopes, tagged `zh`: "数据库" with U+FE00 after the first character, "数据库" with U+200B there, and "⽤户" with U+2F64. Ask for "数据", "数据" and "用户" in the delta and from the built tiers. In a note "部署 与 回滚 的 计划" ask for `部署回滚计划`, and for the three words; in an English note with `JAVA_HOME` only, for `HOME`. Tag the plan note `zh` with script `Hani` and store it as one span. Ask also for `部`, which stays open under §9.1. Controls: the same notes in ordinary characters, and that single character. → The first three answers, that for the single run and that for `HOME` state absence, with the exact hint of §10.4 in data and text. The controls and the three words hit or stay open. No answer without an absence statement has the hint. Mutants: The hint missing in data or in text; on an answer without absence |
> | W-109 | §§10.1, 10.2, 10.7, 10.8 | Language filter and signs of a formula | Run only adopted clauses. **Filter.** Notes tagged `zh`, `zh-Hans`, `zh-Hant`, `en`, `und` and one mixed; filter each tag, `ZH` and `z`, with a word inside an admitted and inside an excluded span. Narrow a search under `zh` by `ZH-HANS`, and the reverse, and check the counts of `discover` and of the unexplored parts. **Signs.** `（部署 OR 回滚） AND 数据库`, `path：src/a.py` in each of the two route fields, `＂a b＂`, and the same in ASCII; `“a b”` and `「a」` outside and inside a phrase; `"a＂b"`; `＂a"b＂`; `函数：x`; a refused mark after an emoji and after a decomposed letter. → `zh` admits the first three tags, a longer tag itself only, `z` nothing. Both narrowings give `zh-hans`, and their unexplored counts are those of a hand count. The full-width formulas give the plan of the ASCII ones. The other marks are refused outside a phrase, with their position in original code points, and are text inside. `函数：x` is a word. Mutants: Whole tags compared; a prefix without the hyphen; the intersection of `zh` and `zh-Hans` empty, or the wider tag kept; a width variant taken as text; curly quotes read as `"`; a phrase closed by the other delimiter; the position counted in the folded text or in bytes |

Appendix B: §10.1 `| C-10.1-15 | Language filters admit longer tags, and a narrowing keeps the more specific one | W-109 | open | |`; §10.2 `| C-10.2-8 | Full-width signs are signs; other quotation marks are refused at their position | W-109 | open | |`; §10.4 `| C-10.4-5 | The absence statement comes with the hint | W-95 | open | |`

## Compiler identity (with the first of votes 4a and 4b)

**Place.** D4 §10.2, last paragraph.

Old:
> The plan is recorded (§5.2 `plan`), with

New:
> Give each distinct activated plan semantics its own compiler identity. Refuse incompatible continuations and recompile authorized reissues. The plan is recorded (§5.2 `plan`), with

Compiler 4 is taken, so the next one is 5. Analyzer and extraction keep their versions.

## Where the named words stand

| Words of the review | Place |
| --- | --- |
| F-A3d-19: "This removes these sentence cuts inside paths, addresses and numbers." | 1, §8.3 |
| F-A3d-19: V-10 exercises all three stops | 1, V-10: the address has `.`, `?` and `!` inside |
| F-A3d-19: "Show this notice for per-span evaluation when an eligible text has several admitted spans." | 3, §10.3 |
| F-A3d-19: "Apply where those reads use language filters." | 4a, §10.1 |
| F-A3d-19: "Run only adopted clauses in W-107 and W-109" | W-109. W-107 has only one clause left |
| F-A3d-19: "condition W-95's border control on vote 2" | not needed: the control now is `部` inside one span, which §9.1 leaves open since D-221 |
| F-A3d-19: "With 5 expect verified crossings in W-107 …" | Amendment 6, W-110; W-107 has no crossing any more |
| F-A3d-19: "Put W-56's underscore controls in one span." | 4d, W-56 |
| F-A3d-19: "Give each distinct activated plan semantics … authorized reissues." (two sentences) | D4 §10.2, "Compiler identity", adopted with 4a or 4b. Vote 3 changes an answer's text and no plan |
| F-A3d-21 on vote 1: the narrower promise; "Pending restore reviews may need renewal." | the owner page and "Cost" of vote 1 |

**What I changed beside them, and why.**
- §10.3, vote 3: "As long as a formula is asked of each span by itself" and "if the population has a text of several spans" went out, because Codex's sentence says both.
- V-10: the address got `?lang=en!draft`, and the mutant names the three stops.
- W-107 is now the witness of vote 3 alone. It is the old part on passages, written out. **Its fixtures, controls and mutants are my words, and so is row C-10.3-26. Codex has not seen them.** They ask nothing that §10.3 does not say.

## Limits and record

- What old spans recorded wrongly stays recorded, and what they cut stays cut: only new notes gain from vote 1.
- Parts of a longer name stay unfound (`HOME` in `JAVA_HOME`); 4c says so.
- D-205 B20 stays as decided: one span at a time.
- **Checks.** `probes/check_texts_4.py`. No witness has run, and the service was not tried.
- **Lineage.** The words of 4a to 4c and the named words are from Codex or close to its words, so a later look by Codex at them is not independent.
- **Scientific record:** none material. No meaning of D1 or D2 changes.

| Source of draft 5 | SHA-256 |
| --- | --- |
| `UPMS_D4_0_86_Amendment_3_Draft_4_2026-12-27.md` | `a5193cbc2e99d610464ed8d8847ec8ed39bc501de9a9113d1cc830271af2e696` |
| `UPMS_D4_0_86_Amendment_3_Sol_Confirmation_2026-12-27.md` | `90bc66a8b3ffc306ded1da650fae0cdf30e07fc1f36a6e404d46b30ad491735a` |
