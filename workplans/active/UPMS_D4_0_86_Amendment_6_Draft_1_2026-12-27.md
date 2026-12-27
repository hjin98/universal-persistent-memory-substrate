# D4 0.86 and evidence 1.90 · Amendment 6, draft 1: phrases that stand across a border

27 December 2026 · SSDP 7.2.1 · D2, D3 (annex), D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified, not reviewed.** It replaces votes 2 and 5 of Amendment 3, draft 3, which Codex (Sol) did not pass (`UPMS_D4_0_86_Amendment_3_Sol_Review_3_2026-12-27.md`, F-A3d-16 to -18, -20, -21). An author cannot accept its own text.

**What is wrong.** At capture a text is cut into spans at each change of script or language and at sentence ends (§8.3). A phrase is looked for in one span at a time. A note says "Dockerコンテナの移行", and a search for "コンテナの移行" answers "exact, 0"; `NOT "コンテナの移行"` returns the note (F-CH-01, F-LEAD-E2-01).

**One vote.** A yes adopts all edits below. It accepts no program and closes no evidence row. The rule is used from two dates:
1. **Marked.** A phrase that can stand across a border is "not evaluated" there, and is no longer called absent.
2. **Read.** UPMS reads those texts and decides.

One text serves both: what has not been read stays unknown. **If it waits: harm.** The owner is told that something is not there when it is.

## The rule, and why it is another one

Draft 3 inferred from the words of both sides which borders to leave out. For "kilo", U+0308 and "羊" as three spans, asked for `kilö羊`, that was wrong. For each border the index keeps its **sign**: the last character before the border and the first one after it that are no white space, and whether white space stands between them. For "Docker" and "コンテナ" it is `rコ`; for "Moved. " and "Der" it is `. d`.

**Proof.** A phrase neither begins nor ends with white space. So an occurrence that has text on both sides of a border holds the nearest character on each side that is no white space, and between the two only the white space that stands there. That is the sign. A phrase without the sign cannot cross. It does not matter who made the cut. The proof fails only where the characters change when the text is joined or parted, inside a grapheme cluster. There the sign fits every phrase.

**Tested against an exact search over the joined text,** written anew without the program's analyzer (`probes/exact.py`, `probes/left_out.py`). The seeds were named before the runs.

| Random texts | Borders that a phrase crosses | Missed |
| --- | --- | --- |
| cut at any place, also inside clusters, between a letter and its mark, inside white space (seed 860604) | 65,372 | **0** |
| cut by the program's splitter, today's and the new one (seed 860604) | 44,195 | **0** |
| cut at any place, with spans that a filter leaves out (seed 860603) | 23,040 | **0** |

Fifteen fixed layouts, among them Codex's forced cuts, asked for every phrase in them: 171 borders, 0 missed. Four rules made wrong on purpose missed 298 to 1,645 of 4,987, so the search can find a mistake. My first version of the sign missed 126 of the 23,040, where a filter had left out the span with the mark of a letter; the rule below has the repair.

**The price,** on the texts of Amendment 3, seen before and used only for this. Old spans; 1,663 phrases over 420 texts; 391 phrases that stand nowhere in 400 texts.

| Rule | Kept in the index | Texts opened for a phrase | Worst | Absence still stated (today 288) |
| --- | --- | --- | --- | --- |
| every border possible | nothing | 323 | 323 | 0 |
| only where the splitter can cut | nothing; trusts the cut | 32 | 256 | 69 |
| draft 3 (wrong) | nothing | 10.3 | 154 | 128 |
| the two characters at the border | one entry | 6.2 | 60 | 83 |
| **the sign** | one entry | **0.9** | **16** | **230** |

On 540 manual paragraphs the sign opens 1.0 texts, at worst 28, and the statement stays for 214 of 385 (today 278). New spans give nearly the same.

- **Phrases that stand there,** called absent / not evaluated. 2,400 fresh ones: today 543 / 93, marked 10 / 626, read 10 / 17. 3,240 manual ones: 701 / 172, 17 / 856, 17 / 26. `NOT` returned a span with a part of the phrase 612 and 833 times, and does so no more.
- **Reading** brings the statement back to 288 and 278 if the budget reaches all possible borders.
- **E1 is built once more** (§9.5). Until then every border of a segment without signs is possible, and no absence is stated where one such text is in the population. The signs are about 5% more entries; an earlier measure of one entry for each border gave at most 6% more bytes, but 57% for Japanese.
- **References,** new splitter: 8 of 35 and 10 of 61 stay open, as with draft 3. Of 69 that stand nowhere 36 are decided and not 62: short values often contain a sign.
- Opening one short text took 0.3 ms. **Service capacity is unknown.**

## Files

| File changed by reading, not edited | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |
| `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| `UPMS_Architecture_Manual_Review_Candidate_6_33_Annex_Retrieval_Scale.md` | `b2d40123696acefe87d9ca63a73a0eb3fbc5f3df9b0fbe7b75668dc9c1a5eb35` |

D4 and evidence are read with Amendment 1, draft 6 (`6b249535a89b910668ba69b3b406c09cdbdb9000dc795fdc816b872f77e222b6`; D-244). Each old text stands exactly once in its file. Amendments 2 to 5 are proposals without an old text in common; every order gives the same result (checked by script). Numbers used: W-110, C-9.1-14, C-9.1-15.

## 1. D4

**Place.** §9.1, before "A query is analyzed by the same version".

Old:
> A query is analyzed by the same version. Lexical query terms in served reads

New:
> **Phrases across a border.** An occurrence of a lexical atom can reach from one span into the next.
> - **Comparison.** Join contiguous admitted spans of one canonical original or one rendering; break runs at exclusions and redaction-map gaps. Take the run and the atom after item 1, each run of white space as one space, and the atom without punctuation and white space at its ends. The atom stands where its characters follow each other in the run, with no words and no stems. It crosses a border if some of the original text under it lies on each side.
> - **Possible borders.** Treat every admitted, contiguous border as possible unless the plan proves that no occurrence can touch both sides under the comparison it guards. E1 gives the proof by the border's **sign**: the last character before the border and the first after it that are no white space, both after item 1 in the joined stored text, with one space between them where white space stands. The border is excluded for an atom that does not contain its sign, and for every atom if one side has no such character before the text or a redaction-map gap ends. If this border divides a grapheme cluster, or any border divides the cluster of one of the two characters, the sign fits every atom. Split clusters and unusable current entries are possible.
> - **Marked.** At a possible border the atom is unknown for the spans on both sides that have no confirmed match. Preserve intra-span hits. A span-local prune may skip postings only. Its border uncertainty still enters either polarity before formula evaluation. While this leaves an atom open, the answer adds: "Some phrases or references can be missed where the language or script changes or a sentence ends. Try the parts separately."
> - **Read.** UPMS compares the original text at the possible borders. Check crossings even where another rule already left the atom unknown. A completed negative border check clears only its own uncertainty. An occurrence is a hit for every stored span that it touches, and rejects its negation there. Cite each contributor in the served representation's coordinates and record every released citation. The record stays one item, and the hit adds nothing to BM25.
> - **Bounds.** Bind every truth, rank or coverage input to its snapshot, current generation and §§13/15. Check authorization and filters before use. Fence all contributing scopes, including negative checks. Charge enumeration, bytes and verification to D2 §7 and the effective class cap. Apply the existing candidate cap and §10.10 cuts to results. On timeout report the unevaluated eligible part and continuation or terminal reason. Report unavailable bytes separately. Keep either unresolved. What is not read, for whatever reason, stays marked.
> - **References.** Where no value is recorded, a `path:`, `url:` or `issue:` atom is unknown for a span in which its value, taken as a phrase, is found or unknown.
> - **Versions.** Marking and reading each start with a compiler version of their own. Continuations of an older one are refused.
>
> A query is analyzed by the same version. Lexical query terms in served reads

**Place.** §9.2, row E1.

Old:
> term dictionary, per-term document frequencies | Exact for literal and phrase predicates under the analyzer version (R2). A phrase is matched positionally within one span; phrases never cross span boundaries

New:
> the sign of each border (§9.1), with the span that begins there; term dictionary, per-term document frequencies | Exact for literal and phrase predicates under the analyzer version (R2). A phrase is matched positionally within one span; across a border it is read in the original text or stays unknown (§9.1)

**Place.** §9.3, Summaries.

Old:
> - **Summaries** are the segment's exact term dictionaries.

New:
> - **Summaries** are the segment's exact term dictionaries. For phrases across a border the plan also tests the signs of all borders of its snapshot, in every segment and the delta (the **snapshot border test**). Prune a phrase only when both positional and border tests exclude it.

**Place.** §9.6, E1.

Old:
> - **E1.** Every token the analyzer emits (§9.1: folded forms, stems, words, bigrams, trigrams, for each representation) is stored as

New:
> - **E1.** Every token the analyzer emits (§9.1: folded forms, stems, words, bigrams, trigrams, for each representation), and every sign of a border as a token of its own kind, is stored as

**Place.** §10.3, step 3.

Old:
> match phrases positionally.

New:
> match phrases positionally, and across borders under §9.1.

## 2. D2 1.18

**Place.** §3.1, end.

Old:
> Formulas are put in negation normal form, so negation applies to atoms only.

New:
> Formulas are put in negation normal form, so negation applies to atoms only. An occurrence of a phrase can reach from one span into the next ones of the same text; the phrase then **matches** every span that the occurrence touches. No other kind of atom reaches across.

**Place.** §3.3, last sentence.

Old:
> A phrase atom is treated as the `AND` of its terms for pruning (sound, since a phrase match needs every term), and matched exactly afterwards (§4).

New:
> Prune a phrase only when both positional and border tests exclude it. Inside one span it is treated as the `AND` of its terms (sound, since such a match needs every term). For occurrences across a border a test over all borders of the snapshot answers absent only where that is proved. The phrase is matched exactly afterwards (§4).

**Place.** §4, item 2.

Old:
> so a phrase is never lost at a chunk boundary.

New:
> so a phrase is never lost at a chunk boundary. An occurrence across a border of spans is confirmed on the joined canonical text, or the border is reported as not evaluated.

**Proposition 3.1** stays word for word. Its premise is a covering summary. Here the summary of a segment is its dictionary together with the snapshot border test. An occurrence inside a span has all its terms in the dictionary. One that touches a span and goes on into a neighbour crosses their border, and the test says "maybe" for it, wherever the neighbour or the sign is stored. So the combined test covers, and the induction holds.

## 3. Annex 6.33

**Place.** R2, first product.

Old:
> whose per-segment term dictionaries are the pruning summaries;

New:
> whose per-segment term dictionaries are the pruning summaries (term dictionaries cover within-span phrases; add the snapshot border test for crossing phrases, D4 §9.1);

**Place.** R6, item 5.

Old:
> 5. **Failure.** A missing, corrupt, incompatible or stale summary means the segment is searched or reported unevaluated, never skipped.

New:
> 5. **Failure.** A missing, corrupt, incompatible or stale summary means the segment is searched or reported unevaluated, never skipped. Term dictionaries cover within-span phrases. Add the snapshot border test for crossing phrases. A border whose entry is missing or unusable is possible.

**Place.** T147.

Old:
> a phrase is checked positionally after a term-level prune, including phrases near span boundaries |

New:
> a phrase is checked positionally after a term-level prune, including phrases near span boundaries; a phrase across a border is found by the snapshot border test, also where the segment of either span is pruned |

## 4. Evidence

**Place.** Reference matcher.

Old:
> including offsets back to the original and phrases near span boundaries.

New:
> including offsets back to the original and phrases near and across span boundaries.

**Place.** T147, oracle.

Old:
> phrases are checked positionally after term pruning |

New:
> phrases are checked positionally after term pruning; a crossing phrase is not lost where the segment of either span is pruned |

**Place.** Appendix B, C-9.2-2.

Old:
> | C-9.2-2 | Phrases matched positionally within one span, never across span boundaries | T147 | covered |

New:
> | C-9.2-2 | Phrases matched positionally within one span, and across borders in the original text or left unknown | T147, W-110 | open |

**Witness.** New row:
> | W-110 | §§9.1–9.3, 9.6, 10.3–10.5, 13, 15, 16; D1 F-45, F-46; D2 §§3, 4; annex R2, R6, T167 | Phrases across a border | **Fixed layouts, cuts and bytes written by hand:** "Dockerコンテナの移行"; an English sentence followed by a German one; "kilo", U+0308, "羊"; "cedar" and "猫" with 20,000 spaces cut in the middle; an emoji cut at its joiner; one phrase over three spans; the two spans in two segments, and in a segment and the delta; a rendering. **Random:** at least 10,000 texts cut at random code points, the seed named before the run. Each phrase and its `NOT`, alone and beside a known word. **Controls:** one character changed; `container контейнер` over "containers контейнер"; a word of one script that stands nowhere; a filter that leaves out one of the two spans, also the span with the mark of a letter; a segment without signs; a reference not recorded, over a border. **Changes** between the check and the sending: a tag correction, a purge, an expired key, a redaction between the two spans, a compiler change under a continuation. **Ends,** each by itself: engine stop, unreadable bytes, expiry before assembly, a barrier before sending; each with an equal-resource world that differs only by a hidden mixed note. → The reference joins the runs itself and never uses signs. **Marked:** every crossed border is possible, all touched spans are unknown in both polarities, no absence is stated and the hint stands in data and text. **Read:** every crossing phrase hits with its bytes, all touched spans are cited and none is returned for `NOT`; the changed ones are absent. No match goes through a span left out or over a redacted place. After a change the answer is built again or refused. Each end has its own reason and leaves the atom open; the hidden note changes nothing. A segment without signs excludes nothing. Mutants: A cluster judged by its two parts; white space forgotten in the sign; the sign taken as written, before item 1; the look ended at white space; the sign made from the span alone; only one side marked; the rule skipped in a pruned segment, or under `NOT`; the test run on one segment instead of the snapshot; a missing sign read as "excluded"; a negative check that clears another rule's uncertainty; only the first span cited; an unread text taken as absent |

Appendix B, §9.1: `| C-9.1-14 | A phrase is unknown at every border that is not proved to be uncrossed; so is an unrecorded reference whose value may stand there | W-110 | open | |` and `| C-9.1-15 | A crossing phrase read in the original text hits every span that it touches | W-110 | open | |`

A program that only marks can meet the part "Marked" of W-110 and C-9.1-14. C-9.1-15 waits for the reading.

## 5. Answers to the review

| Finding | Answer |
| --- | --- |
| F-A3d-16, the rule | Accepted. The exclusion rule is replaced. The comparison is defined once and used by both dates. "Unproved cut provenance" is left out of the quoted sentence: the sign is proved for any cut, so provenance no longer counts. W-110 has the stored cuts |
| F-A3d-17, covering | Accepted: D2 §§3.1, 3.3, 4; D4 §§9.2, 9.3, 10.3(3); annex R2, R6; both T147. Every touched span gets the hit |
| F-A3d-18, reading | Accepted, the words in "Comparison", "Read" and "Bounds"; the four ends and the hidden controls in W-110 |
| F-A3d-20, for these votes | "Vote 5 changes no extractor": so it is here. The rest is in `build-order-4.md` of Amendment 3 |
| F-A3d-21, owner page | The page has the words that still fit. "One decision after repair" is this vote; the two dates are the separate activation |
| Its closing notes, beside other proposals | With Amendment 2, test a lost eligible neighbour across a version switch and a redaction of retained bytes: no stale prune, no joined gap. With the rule on ended searches (now Amendment 5), every named contributor counts, and count-only dependencies still fence the release |

## 6. Limits and record

- **What stays absent though there:** parts of longer words inside one span, and a phrase that differs by a stem across a border. Inside a span the old word rules still apply.
- **What stays open after reading:** 17 of 2,400 and 26 of 3,240, by the rule for parts of Chinese words and for other reasons that no border causes.
- **D1** needs no change: Definition 16.2 speaks of the route's stated representation, and F-45 and F-46 ask that limits be stated. D-221 set the pattern: unknown where a rule can miss.
- **Not tried:** the service, a database, a real segment with signs, a store of real size, texts with thousands of borders, the times of §15, the search for a sign among many keyed terms.
- **Variants:** five rules in the table, plus my first version of the sign. Chosen by: no miss first, then texts opened. The old corpora were seen before; the random texts of the final seeds were not.
- **Lineage.** The demand for a proof and much of §9.1's wording are Codex's; the sign and its proof are mine.
- **Scientific record:** no meaning of D1 changes. D2's guarantee gets a wider definition of a match for phrases; that is a change of D2 and needs its owner's vote, which is this one.
