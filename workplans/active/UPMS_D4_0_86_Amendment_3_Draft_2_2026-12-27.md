# D4 0.86 and evidence 1.90 · Amendment 3, draft 2: what stands in a text is found across the borders of its spans

27 December 2026 · SSDP 7.2.1 · D4 and evidence, with short edits of D2 and D3 (annex) · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified.** Draft 1 had an independent review by Codex (Sol): points 1 to 3 NO-PASS, point 4 PASS with named words. This draft answers it (`answers-to-review-1.md`) and has not been reviewed itself. An author cannot accept its own text.

**What is wrong.** At capture a text is cut into spans at every change of script or language and at some full stops inside words (§8.3). References and phrases are then looked for in one span at a time. A note says "Dockerコンテナの移行", and a search for "コンテナの移行" answers "exact, 0". `NOT "コンテナの移行"` returns the note. The same happens to `docs/v1.2/notes.txt` and to `ABC-123` before a Chinese character (F-CH-01, F-RP85-05, F-LEAD-E2-01).

**The rule.** *A question is asked of the text. The spans carry tags, index entries and citations.*

**How to vote.** Each row is one text with its own vote. A yes adopts words. It accepts no program and closes no evidence row.

| Vote | What it says | Text | Needs | If it waits |
| --- | --- | --- | --- | --- |
| 1a | a match can reach into the next span | D2 §§3.1, 3.3, 4 | | 1b cannot be adopted |
| 1b | phrases across borders | D4 §§9.1, 9.2, 9.5; T | 1a | **harm:** what is there is reported absent |
| 2a | an old extraction that can mislead stops answering | annex R7.5 | | 2b cannot be adopted |
| 2b | references in the whole text, beside any script | D4 §§9.1, 9.5; T | 2a | **harm:** the same for paths, links and tickets |
| 3a | a formula may be asked of a text | D2 §§3.1, 3.3 | | 3b cannot be adopted |
| 3b | `AND` and `NOT` ask the whole text (changes D-205 B20) | D4 §§10.3, 24; T | 3a | **harm:** `NOT x` returns notes that have `x` |
| 4a | the language filter | D4 §10.1 | | `zh` leaves out `zh-Hans`; use no filter until then |
| 4b | full-width signs in a formula | D4 §10.2 | | a formula with them can report an untrue absence |
| 4c | one hint beside an absence | D4 §§9.1, 10.4 | | the limit is not said |
| 4d | a test for a repair that is made | evidence W-56 | | none |

T is the paragraph "A text" below. It is adopted with the first of 1b, 2b and 3b and has no vote of its own. 1b and 2b can stand without 3b. With both of them, one rebuild serves for both.

| File changed by reading, not edited | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |
| `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |

Each old text stands exactly once in its file, that of the annex once in 6.32 and once in 6.33 (checked by script). New W rows go below the last W row, new rows of Appendix B after the last row of their section.

**Overlaps.** With Amendment 1 (draft 6), Amendment 2 (drafts 3 and 4), core 6.35 and annex 6.33 there is no old text in common, and every order gives the same result. Amendment 1 changes another sentence of W-56. Amendment 2, vote 9, says that parts of another version make no gap where the plan's version is complete; that fits the rebuild here. This amendment keeps the numbers W-94, W-95 and W-107 to W-110.

## T. A text, and who may see it (with 1b, 2b or 3b)

**Place.** D4 §10.3, item 1, end.

Old:
> The discarded private act in core §9.4 supplies nothing to retrieval or its coverage.

New:
> The discarded private act in core §9.4 supplies nothing to retrieval or its coverage.
>
>    **A text** is the original text of one event revision, or the text of one rendering. What is asked of a text is asked of those of its spans that are eligible and that the filters admit. A match can cross a border only between two such spans that touch each other in the stored text. Every span that a match touches is checked as if it alone were shown: rights, filter, analysis generation, barriers and release (§13). A span that the caller may not see changes nothing in the answer, neither its counts nor its coverage or reasons. An eligible span that cannot be read leaves its text not evaluated for every atom that is not found in the rest. Of a redacted note the text is the opened replacement (§12.5).

**Why.** Codex asked for one rule on rights, filters and hidden neighbours (F-A3d-04). Draft 1 counted a match when it touched one admitted span. That would show a span which the filter had left out. The price: with the filter `zh`, "部署Docker" is not found where "Docker" is a span tagged `en`.

## 1a. A match can reach into the next span (D2)

**Place.** D2 1.18 §3.1, end.

Old:
> Formulas are put in negation normal form, so negation applies to atoms only.

New:
> Formulas are put in negation normal form, so negation applies to atoms only. An occurrence of an atom can reach from one span into the next of the same text. It belongs to the span where it begins, and an atom **matches** a span when an occurrence belongs to it.

**Place.** D2 §3.3, last sentence.

Old:
> A phrase atom is treated as the `AND` of its terms for pruning (sound, since a phrase match needs every term), and matched exactly afterwards (§4).

New:
> For pruning, a phrase atom is the `OR` of the ways in which it can stand: the `AND` of its terms, for an occurrence inside one span, and, for each place where a border can cut it, the border entry that such an occurrence needs in the span where it begins. This is sound, since every occurrence is of one of these kinds and needs what is named for it. The atom is matched exactly afterwards (§4).

**Place.** D2 §4, item 2.

Old:
> so a phrase is never lost at a chunk boundary.

New:
> so a phrase is never lost at a chunk boundary. An occurrence that crosses a border between spans is found through an entry kept for that border, and confirmed on the canonical text of the spans that it touches.

**The proposition.** 3.1 stands word for word, and so does its proof. Its one premise is that the summary is covering: `α` matches some span of `C_s` ⇒ `S_s(α) = maybe`. *Inside one span* nothing changes. *Across a border:* let the occurrence begin in span `i` of `C_s` and first cross the border after `i`. That border cuts the atom at some place `k`. The entries of this border are kept with span `i`, so in `S_s`, and hold the characters beside the border. The entry asked for `k` is made of the same characters. So it is there and `S_s(α) = maybe`, whatever segment holds span `i+1`. A collision of keyed terms can only add a "maybe". Deletion, merge and versions (§3.4) treat the border entries as entries of span `i`. §9.4 already asks the reference for "phrases across span boundaries".

**Least change.** Three sentences. Without the first, a match would also belong to the second span, whose segment has no entry for it, and the premise would be false.

## 1b. Phrases across borders (D4; F-CH-01)

**Place.** D4 §9.1, heading.

Old:
> ### 9.1 Analyzer, version 2 (Contract:

New:
> ### 9.1 Analyzer, version 3 (Contract:

**Place.** The heading, end.

Old:
> Version 2 is version 1 with the rule of D-221 for `zh` with script `Hani`)

New:
> Version 2 is version 1 with the rule of D-221 for `zh` with script `Hani`. Version 3 is version 2 with the rule on borders below)

**Place.** D4 §9.1, before "Coverage reports".

Old:
> Coverage reports a span whose language has no analyzer of its own as `degraded: n-gram only`, never as not found (core §5.9, T60).

New:
> **Across borders.** An atom is also found where its characters stand in a text (§10.3 item 1) across the border between neighbouring spans.
> - **Comparison.** Text and atom are taken after item 1, with each run of white space as one space, and the atom without the punctuation and spaces at its ends. The characters are compared as they follow each other, with no words and no stems. So `am猫` is found in `spam猫`, and `container контейнер` is not found in `containers контейнер`.
> - **Clusters.** A character cluster (Unicode UAX #29) that a border cuts belongs to the span where it begins, here and in items 1 to 3.
> - **Entries.** For each border E1 holds two entries of a kind of their own, made after item 1: the character before it with the one after it, and the two before it with the one after it. They belong to the span before the border and count for no length or rank. For the place after its first character an atom asks for the first entry, for every later place for the second (D2 §3.3).
> - **Confirmation.** A hit is confirmed on the original text, as far as the match reaches, within the work budget (§16). It gives the original byte range and cites every span that it touches. The release record holds them all.
>
> Coverage reports a span whose language has no analyzer of its own as `degraded: n-gram only`, never as not found (core §5.9, T60).

**Place.** D4 §9.2, row E1.

Old:
> A phrase is matched positionally within one span; phrases never cross span boundaries

New:
> A phrase is matched positionally within one span, and across the borders of a text as §9.1 states

**Place.** Evidence, reference matcher.

Old:
> including offsets back to the original and phrases near span boundaries.

New:
> including offsets back to the original and phrases near and across span boundaries.

**Place.** Evidence, Appendix B, C-9.2-2.

Old:
> | C-9.2-2 | Phrases matched positionally within one span, never across span boundaries | T147 | covered |

New:
> | C-9.2-2 | Phrases matched positionally within one span, and across borders by their characters | T147, W-107 | open |

**Witness.** New row:
> | W-107 | §§9.1, 9.2, 9.3, 10.3, 10.4; D1 F-45, F-46; D2 §§3.1, 3.3 | Phrases across borders | **Fixed texts with byte ranges written by hand:** "Dockerコンテナの移行", "データベースの移行を行く", "Обновили контейнер Docker вчера", "컨테이너API를 배포", "ย้ายฐานข้อมูลPostgreSQLแล้ว", "نقلنا قاعدة PostgreSQL أمس"; one in full-width letters, one in NFD, one with 5,000 spaces at a border; spans cut between "e" and U+0301, inside "👩‍💻猫", between CR and LF, and at every second character; a border between two parts of a long text. **Ask,** in the delta and from built tiers, for phrases of two, three and more characters over one and over several borders, their `NOT`, and separately the same words as plain text. Change one character so that it still differs after item 1. Ask `am猫` in "spam猫", `container контейнер` in "containers контейнер" and `cafe` in the cut "café". **Rights.** A neighbour outside the filter; a hidden one beside an absent one; a corrected tag; a redaction beside a border; a barrier between confirmation and release. → Each phrase that stands there is found with the fixed bytes and every touched span; the changed ones are absent. `am猫` is found, the other two are not. No match crosses to a span that is not admitted, and hidden and absent neighbours give equal answers. The barrier fences the answer. The redacted word is nowhere. The number of texts opened for a set of phrases is that of the reference's own entries. Rank and length statistics are as without border entries. Mutants: The entry on the span after the border; no entry at the end of a part; only the pair kept (seen in the number of opened texts); the place after the first character forgotten; a cut cluster split; only the first span cited; a match into a span that is not admitted; border entries counted in lengths |

Appendix B, §9.1: `| C-9.1-16 | An atom matches across borders by its characters, with whole clusters, and cites every span touched | W-107 | open | |`

**Cost.** One rebuild of E1 in every scope. On manual pages its bytes grew by 1 to 13%, for Japanese to 2.2 times. Japanese had the smallest index for its text and then has about the same as the others. **Recommendation: yes.**

## 2a. An old extraction that can mislead stops answering (D3)

**Place.** Annex 6.32 R7.5 (the same words in 6.33).

Old:
> both versions serve until the new one covers the population it claims, and processing coverage names the version of every structural match.

New:
> both versions serve until the new one covers the population it claims, and processing coverage names the version of every structural match. **Exception:** where the owner adopts a new version of a deterministic extractor because entries of the old one can make an answer untrue, new plans use the new version alone from the start. What it does not cover yet is reported as not evaluated, and no entry of the old one answers.

**Why.** Codex is right that R7.5 asks for service by both (F-A3d-02). For a new extractor that finds more, that is good. Here the old entries are the fault: they hold `https://wiki` for `https://wiki.example.org/a.html`, and an absence from them is untrue. Annex R6 item 4 and T146 already say the same for the analyzer, so E1 needs no exception. "Retained outputs of earlier versions stay canonical records" is not touched.

**The other answer.** Keep R7.5 as it is: searches for references go on with the old errors until the rebuild is done, and then switch. Then 2b needs other words in §9.5 than those below.

## 2b. References in the whole text, beside any script (D4; F-RP85-05, F-LEAD-E2-01)

**Place.** D4 §9.1, item 4, beginning.

Old:
> 4. **Rule-based E2 extraction, version 2** (the rules of version 1; the number changed once, so that E2 is rebuilt with analyzer version 2, D-221; from now on it changes only with the extraction's own rules):

New:
> 4. **Rule-based E2 extraction, version 3** (version 2 had the rules of version 1 under a new number, D-221; version 3 adds the rules below; the number changes only with the extraction's own rules):

**Place.** The same item, end.

Old:
> each with its span and extractor version.

New:
> each with its span and extractor version.
>    - **The whole text** is read as one (§10.3 item 1). A value belongs to the span where it begins, can reach into the next ones, and cites every span that it touches.
>    - **Two readings.** A **foreign sign** is a character outside ASCII whose Unicode script is not Latin, Greek, Cyrillic or Inherited; the Unicode version belongs to the extraction's identity. The text is read as written, and once more with each foreign sign as a line break. In both, a URL can begin directly after a foreign sign. What either reading finds is recorded once, with its original bytes. A request's text is read the same way (§10.2 item 3).
>    - **Names whose ends the text does not tell.** Letters and foreign signs can belong to a path or URL, so "请看docs/说明.md的内容" does not say where the name begins. With such a name the extraction also records that it can begin or end at each foreign sign. A `path:` or `url:` atom that stands there, or that only the second reading gives, is found and its route match says `ends: uncertain`. Under `NOT` it leaves the text not evaluated.
>    - **Very long names.** A candidate over 4,096 bytes is not recorded, but it is noted. A `path:` or `url:` atom that stands inside one and is found nowhere else in the text counts there as not evaluated.

**Place.** D4 §9.5, end.

Old:
> In a contained scope (§14.6), A is not rebuilt until the scope's restore review.

New:
> In a contained scope (§14.6), A is not rebuilt until the scope's restore review. A new version of the analyzer or of the extraction is no such rebuild: for spans that it does not cover yet, §9.3 holds, and the older entries answer no new plan (annex R6 item 4, R7.5). Both changes together take one rebuild and are published together. A plan recorded before is compiled anew when it is re-issued; its continuations are refused as §10.3 step 7 states.

This sentence of §9.5 goes with the first of 1b and 2b.

**Why.** *What may stand beside a reference:* one rule in place of a list of scripts. It covers Han, kana, Hangul, Thai, Lao, Khmer, Burmese, Arabic, Hebrew and Indic letters, so also particles (`ABC-123을`, `וABC-123`), full-width signs, curly quotes and dashes. Latin, Greek and Cyrillic letters hide a reference as before: `sha-256abc`, `x_ABC-123` and `5 mΩx` give none. A line break and not a space, because "5请ms" would become "5 ms". A ticket number, a date, a quantity and a name in backticks have their own ends, so they are certain in either reading.

*Uncertain ends:* `https://a.b/what’s-new` is found as a whole, and certain. `https://a.b/what` is found in it as uncertain, and its `NOT` says "not evaluated" and not "no". The same holds for `用户/a.py` in `旧用户/a.py`. Codex wanted every uncertain name not evaluated, also when asked for. Then 10 of 35 references in the fresh notes and 22 of 61 in the made ones, which are all there, would not be shown. Here they are shown with the mark, the reader sees the text, and nothing is left out in silence.

**Witness.** New row:
> | W-94 | §§9.1, 9.3, 9.5, 10.2, 10.4; annex R7.5; D1 F-46 | References across borders and beside other scripts | With hand-written bytes, in the delta after extraction and from built tiers, each reference by its atom, by `NOT` and in plain text. **Certain.** "请看ABC-123的说明", "ABC-123を", "ABC-123을", "וABC-123", "修复#42已完成", "See docs/v1.2/notes.txt. Then go.", "“src/a.py”", "旧用户/a.py" and "https://a.b/what’s-new" asked whole; the extraction of "截止2026-12-27前" and "共5 ms". **Uncertain.** `https://a.b/c` in "见https://a.b/c。", `src/a.py` in "在src/a.py中", `docs/说明.md` in "请看docs/说明.md的内容" and behind a URL that runs on, `https://a.b/what` in "https://a.b/what’s-new", `用户/a.py` in "旧用户/a.py". **None.** `sha-256abc`, `x_ABC-123`, `5 mΩx`, `5请ms`; `说明.md` in "docs/说明.md". **Long.** A URL and an unspaced Chinese run over 4,096 bytes, with a path inside, and asked for a path that is not inside. **Pending.** Spans whose extraction waits. **Rights** as in W-107. → Certain ones hit and their `NOT` does not. Uncertain ones hit with `ends: uncertain`; their `NOT` neither returns the text nor states an absence, and the text is counted as not evaluated. The inside path is open in both polarities, the other one is absent. Pending spans leave every structural answer open. Offsets and cited spans are exact. Mutants: A reading dropped, for each kind; a space for the line break; a script left out; extraction span by span; an uncertain name taken as certain under `NOT`; an uncertain one not shown; the long candidate dropped without a note |

Appendix B, §9.1: `| C-9.1-14 | References are read in the whole text and beside every script; uncertain ends are marked and leave NOT open | W-94 | open | |`

**Witness of the rebuild** (with 1b or 2b). New row:
> | W-110 | §§9.3, 9.5, 10.1, 10.3; annex R6 item 4, R7.5; T146 | From the old entries to the new | A store with entries of the old versions. Go over to the new analyzer alone, the new extraction alone, and both. Stop and restart after each part, lose one payload, save notes meanwhile. At each stop search phrases, references and `NOT`, re-issue an old plan and continue one. → Every answer is true or names what was not evaluated. No new plan uses an old entry. E1 is read from the text or reported, E2 is reported. With both, the two tiers are published together. The lost text stays reported and does not hold back the switch. The old plan is compiled anew; its continuation is refused with `search_projection_changed`. Texts, spans, tags and A keep their identities. Mutants: An old entry used; one of two tiers published alone; an absence over a waiting span; an old plan run by its old compiler |

Appendix B, §9.1: `| C-9.1-15 | A new analysis or extraction version answers from its own entries only | W-110 | open | |`

**Cost.** One rebuild of E2, together with that of 1b. Extraction took about three times the processor time on several texts of 1 MiB. `date:`, `quantity:` and `code:` of piece P85 are not in D4 §10.1 and stay out. **Recommendation: yes.**

## 3a. A formula may be asked of a text (D2)

**Place.** D2 §3.1, first sentence.

Old:
> or a structural atom `field = value` over recorded interpretations or references.

New:
> or a structural atom `field = value` over recorded interpretations or references. D4 states the **unit** that a formula is asked of: a span, or a text, which is all admitted spans of one representation of one revision. An atom is true for a text when it matches some admitted span of it.

**Place.** D2 §3.3, after the rule.

Old:
> **Prune segment `s` for `φ` only if the result is false.**

New:
> **Prune segment `s` for `φ` only if the result is false.** Where the unit is a text and `s` may hold only a part of one, apply the rule to each atom of `φ` by itself. A segment pruned for `α` then says only that `α` matches no span of its content. `φ` is decided for each text once the atom's state is known in every segment and in the delta that hold spans of it: true if it matches in one of them, unknown if it matches in none and one was not evaluated, false otherwise. `φ` is then evaluated in the same three-valued logic.

**Check of Proposition 3.1.** *For one atom* it is the proposition with `φ = α`, a positive atom, and its proof is unchanged. *For a formula over texts:* a positive atom's state is the `OR` over the parts. A pruned part adds "false", and by the proposition no occurrence belongs to it, so the `OR` is right. An unevaluated part adds "unknown" unless another part has a match. So a known state is always the true one. A negated atom is the reverse of that state and is known only when every part is, or one part matches. Kleene evaluation of known and unknown states is right wherever it gives true or false, by induction over `AND` and `OR`. So no text is wrongly decided. *For a segment that holds whole texts only,* the induction of the proof runs over its texts in place of its spans and the rule may prune for the whole formula. The counterexample of the review: parts with only `a` and only `b`. Each is pruned for one atom, neither for the formula, and `a AND b` is true for the text.

**Least change.** Two edits. The words of the proposition stay, since they speak of a span and a segment. They are used for one atom at a time.

## 3b. `AND` and `NOT` ask the whole text (D4; changes D-205 B20)

**What is wrong.** On 3 December the owner decided that matching is per span "as built" (D-205 B20, R-44). In a text of one language there is one span, so words are combined over the whole note already. In a mixed text a span is often one word. So the same question has two meanings, and a tag decides which. In the fresh texts `NOT x` returned a note that has `x` in 1,818 of 2,400 questions.

**Place.** D4 §10.3, step 10.

Old:
> - The words of `query_text`, and of each alternative, must all occur in one span. Words spread over several spans of a record do not match it.

New:
> - A formula is asked of one text (item 1), an original and each rendering by itself. The words of `query_text`, and of each alternative, must all occur in one text. `NOT x` holds for a text in which `x` stands nowhere.
>    - Atoms are combined in strong three-valued logic (D2 §3.3): a false operand decides `AND` and a true one decides `OR`, whatever is unknown beside it.
>    - A text is one exact item and is counted once. It is decided before it is shown and before a window ends after it. At a cap, an undecided text is reported as not evaluated.
>    - The item cites the spans that its atoms' matches touch. One that rests on `NOT` alone cites the first admitted span. Its lexical rank is the best BM25 of a cited span, with the other keys of step 6 as they are. Processing coverage still counts spans.

**Place.** D4 §10.3, step 5.

Old:
> A chunk hit that overlaps a span of an exact item adds a similarity route match to that item and makes no proposal;

New:
> A chunk hit that overlaps a span which an exact item of the same representation cites adds a similarity route match to that item and makes no proposal;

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
> | W-108 | §§10.3, 10.4, 9.4, 16; D1 Def. 16.2; D2 §§3.1, 3.3 | One text as the unit | Mixed notes of 2, 20 and 4,001 spans, the last in several parts, with `a` in the first span, `b` in the last and `c` nowhere; `a` again in a third span; a rendering of the span of `a` that inserts `c`; a fragment that §9.1 leaves unknown in one span. Run every formula of up to three atoms with `AND`, `OR`, `NOT` in the delta and in built tiers, over all windows; with one part unavailable; with one span outside the filter; and with a cap that falls inside the long note. → Truth is that of the reference matcher over the whole text. Each text counts once over all windows, also with repeated matches. `NOT c` returns the original and not the rendering. False `AND` unknown is false, true `OR` unknown is true, the other mixtures are open. An unavailable part leaves `NOT c` and `a AND b` open, but not `a OR c` where `a` is found. The excluded span counts for nothing. At the cap the long note is reported, not half decided. Skipped segments agree with D2 §3.3 for each atom. Mutants: Each span alone; original and rendering joined; a part pruned by the whole formula; false `AND` unknown left open; a text counted twice; a text decided before its last part |

Appendix B, §10.3: `| C-10.3-26 | Truth, count, citation and rank of a text, and pruning of a text in parts | W-108 | open | |`

**Cost.** No rebuild. First pages and totals change: a query of several words gets more hits in long notes, also where the words stand far apart. In the fresh texts two words of one note were found together in 1,395 of 1,574 questions, before in 875. **Before the program is accepted,** compare with B20 on fresh episodes of the retrieval bench: recall on the first page, long tails, totals and time. That has not been done. **Recommendation: yes.** Without it 1 and 2 are true for a single phrase and `NOT` stays wrong.

## 4a. The language filter (F-CH-05)

**Place.** D4 §10.1.

Old:
> record kinds, channels, source classes, languages; `archive_included`

New:
> record kinds, channels, source classes, languages (a tag admits itself and every longer tag that continues it after a hyphen, case ignored: `zh` admits `zh-Hans`, and `zh-Hans` does not admit `zh`); every span that a match touches must pass the filters; `archive_included`

**Recommendation: yes.**

## 4b. Full-width signs in a formula (F-CH-06)

**Place.** D4 §10.2, item 4.

Old:
> an invalid explicit formula returns `plan_invalid{position, reason}` and no repair is guessed.

New:
> an invalid explicit formula returns `plan_invalid{position, reason}` and no repair is guessed. Wherever a formula is recognized and read, `（` and `）` (U+FF08, U+FF09) outside quotation marks and `：` (U+FF1A) after the name of a structural atom are the signs of the formula. A pair of `＂` (U+FF02) encloses a phrase as a pair of `"` does. Any other double quotation mark or corner bracket (`“ ” „ « » 「 」 『 』`) outside a phrase is refused at its original position with `reason: quotation_mark`. Inside a phrase all of these are text.

**Why.** Today they become part of a word and the answer is an absence. A width variant is the same sign. A curly quote can be text, so the asker is told. **Recommendation: yes.**

## 4c. One hint beside an absence (Q-CH-1, F-CE-04)

**Place.** D4 §9.1, item 1.

Old:
> half-width to full-width for katakana).

New:
> half-width to full-width for katakana). Only these transformations apply. An invisible character inside a word, or a radical or a letter of another script in place of the usual one, makes a different text that looks the same.

**Place.** D4 §10.4.

Old:
> Similarity and hub routes never support absence (RT2).

New:
> Similarity and hub routes never support absence (RT2). Beside the statement, in data and text, the answer adds: "The plan may miss lookalikes, parts of names or intended words written together. Try the intended words separately."

**Why.** `部署回滚计划` as one run is one phrase, and `HOME` is not looked for inside `JAVA_HOME` (the word rule of §9.1 item 2). The absence is true for the plan, but not always for what was meant. D1 F-46.1 asks that such limits are stated. **Recommendation: yes.**

## 4d. An underscore at the end of a Chinese fragment (F-CE-04)

The program is repaired and D4 stays. The test belongs into W-56.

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

**Recommendation: yes.**

### Witnesses of 4a to 4c

New rows:
> | W-95 | §§9.1, 10.4; D1 F-46 | The hint beside an absence | Three notes in separate scopes, tagged `zh`: "数据库" with U+FE00 after the first character, "数据库" with U+200B there, and "⽤户" with U+2F64. Ask for "数据", "数据" and "用户" in the delta and from the built tiers. In a note "部署 与 回滚 的 计划" ask for `部署回滚计划`, and for the three words; in an English note with `JAVA_HOME` only, for `HOME`. Controls: the same notes in ordinary characters, and a mixed fragment that §9.1 leaves open. → The first three answers, that for the single run and that for `HOME` state absence, with the exact hint of §10.4 in data and text. The controls and the three words hit or stay open. No answer without an absence statement has the hint. Mutants: The hint missing in data or in text; on an answer without absence |
> | W-109 | §§10.1, 10.2 | Language filter and signs of a formula | **Filter.** Notes tagged `zh`, `zh-Hans`, `zh-Hant`, `en`, `und` and one mixed; filter each tag, `ZH` and `z`, with a word inside an admitted and inside an excluded span; the same with source classes; with 1b also a phrase over the border of an admitted and an excluded span. **Signs.** `（部署 OR 回滚） AND 数据库`, `path：src/a.py`, `＂a b＂`, and the same in ASCII; `“a b”` and `「a」` outside and inside a phrase; `"a＂b"`; `函数：x`. → `zh` admits the first three tags, a longer tag itself only, `z` nothing. Nothing counts that touches an excluded span. The full-width formulas give the plan of the ASCII ones. The other marks are refused with their original position outside a phrase and are text inside. `函数：x` is a word. Mutants: Whole tags compared; a prefix without the hyphen; a width variant taken as text; curly quotes read as `"`; the position counted in the folded text |

Appendix B: §10.1 `| C-10.1-15 | Language filters admit longer tags; every span touched must pass the filters | W-109 | open | |`; §10.2 `| C-10.2-8 | Full-width signs are signs; other quotation marks are refused at their position | W-109 | open | |`; §10.4 `| C-10.4-5 | The absence statement comes with the hint | W-95 | open | |`

**Numbers of versions.** Analyzer 3 (with 1b), extraction 3 (with 2b). The compiler gets the next free number with any of 1b to 4b. The program is at 3 and piece P86 takes 4, so it is 5 if P86 is merged first. The trial tree of piece P85 calls its own extraction 3; if that is ever merged first, this one takes 4.

## Is there a simpler rule?

Codex wrote: "Bounded canonical scans add recovery without seam postings." Four ways to know which texts to open at their borders were compared. Every opened text is decided truly in all four. They differ in how many must be opened.

| | texts opened for a phrase, of 420 fresh ones | bytes read, of 92,222 | growth of E1 |
| --- | --- | --- | --- |
| pair and two groups of three (draft 1) | 0.39 | 99 | 1 to 20%, Japanese 2.9 times |
| **pair and one group of three (this draft)** | 0.57 | 151 | 1 to 13%, Japanese 2.2 times |
| the pair alone | 6.15 | 1,967 | 0 to 6%, Japanese 1.6 times |
| **no new entries:** open every text of several spans | 323 | 73,713 | none |

- **1,663 phrases of 2 to 24 characters**, 442 of them truly across a border. The two entries miss none. In 83,879 random texts, cut at any code point and also inside clusters, their result equalled that of the undivided text.
- **Reading without entries** is as true and needs no rebuild, but it must open three quarters of all texts for each phrase, most of all for a phrase that is not there. The program took 0.3 ms to open a short stored text, so the budget of 2 s (§16) is used up after about 6,000 texts. The pilot is qualified for 100,000. Beyond that size no absence could be stated any more.
- **The terms that are there already** were tried as a filter: 180 texts for a phrase, since pieces of Japanese are too short to have terms. That trial also passed over a true text once in the earlier corpus, so it would need more rules, not fewer.
- **Decision:** two entries. They are one less than in draft 1 and one sentence to state. The pair alone opens ten times as many texts.
- In long mixed texts with thousands of borders the share of opened texts rises for every form. That was not measured.

## The numbers

"Fresh": 400 paragraphs of manual pages in 9 languages, drawn with another seed, and 20 new notes with 35 references. Both were fixed before anything of this draft ran.

| Reported absent though there | today | this draft |
| --- | --- | --- |
| Fresh paragraphs: 2,400 phrases | 543, and 93 open | 10, and 17 open |
| Fresh paragraphs: `NOT` of it returns the text | 1,818 | 10, and 17 open |
| Fresh paragraphs: two words of one text (1,574) | 554, and 145 open | 28, and 151 open |
| Fresh notes: 35 references | 18 | 0; 25 certain, 10 uncertain |
| Notes of draft 1: 61 references | 31 | 0; 39 certain, 22 uncertain |

- Phrases that are not there: 1 untrue hit in 2,394 questions, today and with this draft. References that are not there: none in 3,280.
- One fresh path was missed at first, because a URL before it ran on over it. The rule was then widened: a name can stand inside a path *or* a URL. The 35 are therefore no test of that rule.
- The numbers of draft 1 (528 and 6,464 phrases; the forms "better cuts", "cut at sentences" and "not evaluated") stand there. Codex ran them again with the same result and added one form, a paragraph as one span: 31 and 42 phrases missed, 24 and 95 open, but new spans, tags and chunks for every stored note.

## What stays untrue or open

- Parts of a longer name inside one span (`HOME` in `JAVA_HOME`). The hint of 4c says so.
- Across a border a plural is another word: `container контейнер` misses "containers контейнер". The hint does not name this.
- Two characters of Japanese or Korean inside one span, and mixed Chinese fragments, stay "not evaluated".
- A rendering holds the text of one span. If that ends inside a reference, a cut value is recorded for the rendering.
- During the rebuild, references are "not evaluated" and words are read from the text within the caps.

## Readings, limits and lineage

- **D1.** Definition 16.2 asks whether an item satisfies its predicate "over the route's stated representation". It permits a span and a text (F-A3d-01). No change.
- **Core §5.9 and annex R2** stay: the span is the unit of tag, index and citation.
- **Not tried:** the served search with the new rules, the database, the rebuild on a real store, texts of many thousand borders, the key time of D4 §15. The numbers are from prototypes with the program's own analyzer and splitter. The opening time is from the program itself, in one test run.
- The rows of evidence are proposals. None has run.
- **Lineage.** The two readings come from draft 1 of Amendment 2 and piece P85. "Certain, uncertain, not evaluated" answers F-A3d-05. T, the counting and the three-valued sentence follow F-A3d-04 and -06.
- **Scientific record:** none material. D2 gets the edits of 1a and 3a. No meaning of D1 changes.
