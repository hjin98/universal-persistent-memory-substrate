# D4 0.86 and evidence 1.90 · Amendment 6, draft 2: phrases that stand across a border

27 December 2026 · SSDP 7.2.1 · D2, D3 (annex), D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified.** Codex (Sol) reviewed draft 1: NO-PASS (`UPMS_D4_0_86_Amendment_6_Sol_Review_1_2026-12-27.md`, F-A6d-01 to -06). This draft answers it (`answers-to-review-1.md`) and has not been reviewed itself. An author cannot accept its own text.

**What is wrong.** At capture a text is cut into spans at each change of script or language and at sentence ends (§8.3), and a phrase is looked for in one span at a time. A note says "Dockerコンテナの移行". A search for "コンテナの移行" answers "exact, 0", and `NOT "コンテナの移行"` returns the note (F-CH-01, F-LEAD-E2-01).

**One vote, two dates of use.** A yes adopts all edits. It accepts no program and closes no evidence row. First the possible borders are **marked**: the phrase is "not evaluated" there. Later they are **read** and decided. One text serves both, because what is not read stays marked. **If it waits: harm.** The owner is told that something is not there when it is.

## The rule

Each border has a **sign**: up to four characters on each side, from the nearest that is no white space outwards, and whether white space stands between. For "Docker" and "コンテナ" it is `cker`, no space, `コンテナ`.

**It counts only while every span of the stored run is admitted.** A stored run is what stands together in one original or rendering, up to a redaction gap.

**Proof.** If every span of the stored run is admitted, the admitted run is the stored run: the same text, so the same normalized characters with the same bytes under them. A phrase begins and ends with a character that is no white space. If it has bytes on both sides of a border that divides no cluster, it holds the nearest such character on each side, the white space between them, and the next characters as far as it reaches. So it fits the sign. A border inside a cluster fits every phrase. In every other case the border is possible. ∎

Draft 1 trusted a sign beside a left-out span. Codex showed the error: without `🇦`, the flags of `🇦|🇧🇨🇩|🇪🇫` pair up anew. To ask only for the stored neighbours is not enough either (mutant below).

| Exact search over the admitted runs; seeds named before | Crossed borders | Missed |
| --- | --- | --- |
| Codex's fixed cases | all 20 questions | **0** |
| Codex's random run and oracle, seed 861627 (draft 1 missed 1,660) | 31,533 | **0** |
| New texts with Codex's oracle, seed 860605: flags, joiners, marks, Hangul parts, white space with U+001C, kana; 40% with left-out spans | 65,833 | **0** |

Six wrong rules missed 16 (only the neighbours admitted), 81 (draft 1) and up to 5,328 of 22,359.

**Price,** on texts seen before, outside the service. Old spans; 1,663 phrases over 420 texts; 391 phrases that stand nowhere.

| Sign | Texts opened for a phrase | Worst | Absence still stated (today 288) | Of 69 absent references settled, new / old spans |
| --- | --- | --- | --- | --- |
| draft 3 of Amendment 3 (misses some) | 10.3 | 154 | 128 | 62 / 25 |
| one character on each side | 0.9 | 16 | 230 | 41 / 34 |
| two | 0.4 | 8 | 280 | 69 / 56 |
| **four** | **0.3** | **8** | **288** | **69 / 64** |

- 540 manual paragraphs, four characters: 0.3 opened, at worst 9; the statement 274 of 278.
- **Phrases that stand there,** called absent / not evaluated: today 543 / 93 of 2,400, marked 10 / 626, read 10 / 17. Manual, of 3,240: 701 / 172, 17 / 856, 17 / 26.
- **A filter that leaves out part of a text costs more.** Then each border left in that text is possible. With the filter `ja` 51 of 58 texts are opened, and absence is rare until reading.
- **Size,** computed and not measured in a database: under 2% of E1, for Japanese 13 to 17%. E1 is built once more (§9.5). Service capacity is unknown.

## Files

| File changed by reading, not edited | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |
| `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| `UPMS_Architecture_Manual_Review_Candidate_6_33_Annex_Retrieval_Scale.md` | `b2d40123696acefe87d9ca63a73a0eb3fbc5f3df9b0fbe7b75668dc9c1a5eb35` |

D4 and evidence are read with Amendment 1, draft 6 (`6b249535a89b910668ba69b3b406c09cdbdb9000dc795fdc816b872f77e222b6`; D-244). Each old text stands exactly once in its file. Amendments 2 (draft 5), 3 (draft 5) and 4 (draft 3) have no old text in common with this one, and every order gives the same result (checked by script). Numbers used: W-110, C-9.1-14, C-9.1-15.

## 1. D4

**Place.** §9.1, before "A query is analyzed by the same version".

Old:
> A query is analyzed by the same version. Lexical query terms in served reads

New:
> **Phrases across a border.** Only phrase atoms cross. Every lexical atom is a phrase here, one word too, since an analyzer can take it apart into several terms.
> - **Comparison.** Join contiguous admitted spans of the plan's named representation; break runs at exclusions and redaction-map gaps. Use versioned item 1 normalization on the joined run and phrase. Collapse Unicode White_Space and trim outer punctuation and space from the phrase. An empty phrase has no crossing. Use the original byte ranges of the normalized characters. A phrase crosses a border if some of the bytes under it lie on each side. Words and stems play no part.
> - **Sign.** The sign of a border is made by the same normalization from the stored run, the contiguous spans of one original or rendering up to a redaction-map gap. It holds up to four characters (**initial default**) on each side, from the nearest that is no white space outwards, and whether white space stands between the two nearest. A phrase fits it if it holds these two, with or without the space as the sign says, and agrees with the other characters as far as both reach. A sign excludes the phrases that do not fit. It excludes every phrase if one side has no such character. If the border divides a grapheme cluster that is not white space alone, every phrase fits.
> - **When it counts.** A sign can exclude only when admitted inputs prove the same sign and source intervals in the admitted run. Otherwise the border is possible. The proof is that every span of the stored run is admitted.
> - **Border entry.** E1 holds one entry for each stored run, with all its signs in order. The entry is bound to representation, comparison, source generations and index-key version, and names each span with its range. It is published in the segment that holds all these spans. Invalidate signs when either source or the comparison context changes. Remove them with the sources. An entry excludes only while it is there, opens unchanged and names exactly the run of the plan's snapshot. Missing, damaged or incompatible coverage leaves affected borders possible. So does a run with a span in the delta or in another segment, unless UPMS compares its text. While an eligible multi-span run has unresolved legacy borders, withhold absence. Keep signs out of BM25 frequencies and lengths.
> - **Marked.** At a possible border the phrase is unknown for the spans on both sides that have no confirmed match, under either polarity and also where postings are pruned. While this leaves an atom open that can still affect the answer, the answer adds: "Some phrases or references can be missed where the language or script changes or a sentence ends. Try the parts separately."
> - **Read.** UPMS compares the plan's named representation, with source attribution and the same comparison, at the possible borders. Check crossings even where another rule already left the atom unknown. A completed negative border check clears only its own uncertainty. A crossing phrase is a hit for every stored span that it touches and rejects its negation there. Cite each contributor in the served representation's coordinates. The record stays one item.
> - **Bounds.** §§10.3 (steps 1 and 7), 10.5, 10.10, 13, 15 and 16 apply to entries, signs and all text compared here, negative checks included. Charge enumeration, bytes and verification to D2 §7 and the effective class cap. Report unavailable bytes separately. Expiry before assembly requires authorized reopening, rebuild or refusal.
> - **References.** Where E2 has no recorded value, a possible or verified crossing of its value leaves the reference unknown. A lexical occurrence never confirms an E2 value.
> - **Versions.** Marking and reading each start with a compiler version of their own. Continuations of an older one are refused.
>
> A query is analyzed by the same version. Lexical query terms in served reads

**Place.** §9.2, row E1.

Old:
> term dictionary, per-term document frequencies | Exact for literal and phrase predicates under the analyzer version (R2). A phrase is matched positionally within one span; phrases never cross span boundaries

New:
> term dictionary, per-term document frequencies; one border entry for each stored run of several spans (§9.1) | Exact for literal and phrase predicates under the analyzer version (R2). A phrase is matched positionally within one span; across a border it is read in the plan's named representation or stays unknown (§9.1)

**Place.** §9.3, Summaries.

Old:
> - **Summaries** are the segment's exact term dictionaries.

New:
> - **Summaries** are the segment's exact term dictionaries. A term dictionary alone covers only within-span phrase candidates. For a phrase the plan adds the test of all borders of its snapshot, in every segment and the delta (the **snapshot border test**, §9.1).

**Place.** §9.6, before E2.

Old:
> - **E2.** Identifier values

New:
> - **Border entries** (§9.1) are encrypted with AES-256-GCM under a key derived from the scope's index key, and no keyed term of them is stored. Every decrypted copy is used under §15.
> - **E2.** Identifier values

**Place.** §10.3, step 10.

Old:
> Words spread over several spans of a record do not match it.

New:
> Words spread over several spans of a record do not match it. Evaluate the formula per span after assigning a verified crossing phrase to every span it touches. From then on an answer that says that one passage is checked at a time adds: "A phrase can match across passages."

**Place.** §24, R-44.

Old:
> | R-44 | Matching is per span;

New:
> | R-44 | Matching is per span, and a verified crossing phrase counts for every span it touches (§9.1);

## 2. D2 1.18

**Place.** §3.1, end.

Old:
> Formulas are put in negation normal form, so negation applies to atoms only.

New:
> Formulas are put in negation normal form, so negation applies to atoms only. An occurrence of a phrase can reach from one span into the next ones of the same text; the phrase then **matches** every span that the occurrence touches. Only phrase atoms cross.

**Place.** §3.2, end.

Old:
> a Bloom filter is covering with `p_fp > 0`.

New:
> a Bloom filter is covering with `p_fp > 0`. For a phrase, the covering answer combines the within-span test with the snapshot border test. An unresolved border makes each incident span maybe, even across segments or delta. A term dictionary alone covers only within-span phrase candidates.

**Place.** §3.3, last sentence.

Old:
> A phrase atom is treated as the `AND` of its terms for pruning (sound, since a phrase match needs every term), and matched exactly afterwards (§4).

New:
> A phrase atom is treated for the within-span test as the `AND` of its terms (sound, since such a match needs every term), and matched exactly afterwards (§4). Prune it only when the border test excludes it too.

**Place.** §3.4, item 5.

Old:
> 5. **Failure.** A missing, corrupt, incompatible or insufficiently current summary evaluates every atom **unknown**

New:
> 5. **Failure.** Missing, damaged or incompatible coverage leaves affected borders possible. A missing, corrupt, incompatible or insufficiently current summary evaluates every atom **unknown**

**Place.** §4, item 2.

Old:
> so a phrase is never lost at a chunk boundary.

New:
> so a phrase is never lost at a chunk boundary. A phrase across a border of spans is confirmed on the plan's named representation, with source attribution and the same comparison, or the border is reported as not evaluated.

**Proposition 3.1** stays word for word: its premise is a covering answer, and §3.2 now says what that is for a phrase.

## 3. Annex 6.33

**Place.** R2, first product.

Old:
> whose per-segment term dictionaries are the pruning summaries;

New:
> whose per-segment term dictionaries are the pruning summaries (for phrases with the snapshot border test, D2 §3.2);

**Place.** R6, item 5.

Old:
> 5. **Failure.** A missing, corrupt, incompatible or stale summary means the segment is searched or reported unevaluated, never skipped.

New:
> 5. **Failure.** A missing, corrupt, incompatible or stale summary means the segment is searched or reported unevaluated, never skipped. Missing, damaged or incompatible coverage leaves affected borders possible.

**Place.** T147.

Old:
> a phrase is checked positionally after a term-level prune, including phrases near span boundaries |

New:
> a phrase is checked positionally after a term-level prune, including phrases near span boundaries. Even when positional postings are pruned, mark unresolved crossings and verify them when reading is active |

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
> phrases are checked positionally after term pruning. Even when positional postings are pruned, mark unresolved crossings and verify them when reading is active |

**Place.** Appendix B, C-9.2-2.

Old:
> | C-9.2-2 | Phrases matched positionally within one span, never across span boundaries | T147 | covered |

New:
> | C-9.2-2 | Phrases matched positionally within one span, and across borders in the named representation or left unknown | T147, W-110 | open |

**Place.** Appendix B, C-9.3-6.

Old:
> | C-9.3-6 | Prune only where D2 §3.3 allows over exact dictionaries; never on a negated atom alone | T147 | covered |

New:
> | C-9.3-6 | Prune only where D2 §3.3 allows over exact dictionaries, for a phrase with the snapshot border test; never on a negated atom alone | T147, W-110 | open |

**Witness.** New row:
> | W-110 | §§9.1–9.3, 9.6, 10.3–10.5, 13, 15, 16; D1 F-45, F-46; D2 §§3, 4; annex R2, R6, T167 | Phrases across a border | **Fixed, with cuts and bytes by hand:** "Dockerコンテナの移行"; two sentences in two languages; `🇦\|🇧🇨🇩\|🇪🇫` with and without the first span, asked for `🇧🇨🇩`; "kilo", U+0308, "羊"; an emoji cut at its joiner; a letter and its mark with the mark left out; "cedar" and "猫" with every Unicode White_Space between, cut inside, and "a", U+001C, "猫" asked with a space and with U+001C; one phrase over three spans. Each with its spans in one segment, in two, and in a segment and the delta; originals, and one-span renderings by themselves. **Random:** at least 10,000 texts of flags, joiners, marks, Hangul parts and white space, cut anywhere, some spans left out, the seed named before. Each phrase and its `NOT`, alone and beside a known word. **Entries:** one lost, one damaged; one span of a newer generation; a merge; a new index key; a purge; a segment from before the rule; the switch of Amendment 2 that loses an eligible neighbour. **Controls:** one character changed; `container контейнер` over "containers контейнер"; a confirmed hit beside a possible border; a redaction between the two spans, with retained bytes on both sides; a reference with and without a record over a border, and `#42` unrecorded inside one span, which stays as before. **Changes** between check and sending: a tag correction, a purge, a tagged source deleted, a barrier; an expired key before assembly. **Ends:** engine stop, unreadable bytes, a cut under R-35. **Hidden:** worlds that differ by a hidden note and by a hidden neighbour note, at equal outcome and at T167's boundary: scope note, totals, reasons and next calls. → The reference joins the runs itself, from the original bytes, without signs and without the program's normalizer. **Marked:** every crossed border is possible, all touched spans without a hit are unknown in both polarities, no absence is stated, the hint stands in data and text. **Read:** every crossing phrase hits with its bytes, all touched spans are cited, none is returned for `NOT`; the changed ones are absent. A lost, damaged, older or foreign entry excludes nothing. No match goes through a span left out or over a redacted place. Absence is stated only after complete eligible evaluation. Each end has its own reason. Hidden worlds do not differ at equal outcome. Mutants: A sign that counts beside a left-out span; one that needs only the neighbours; a cluster judged by its halves; White_Space replaced by the language's own test; white space forgotten in the sign; a missing entry read as "excluded"; an entry used for a newer generation; the test run on one segment; the rule skipped in a pruned segment, or under `NOT`; a negative check that clears another rule's uncertainty; only the first span cited; an unread text taken as absent; a lexical occurrence counted as a recorded reference |

Appendix B, §9.1: `| C-9.1-14 | A phrase is unknown at every border that is not proved to be uncrossed; an entry that is lost, damaged or of another state proves nothing | W-110 | open | |` and `| C-9.1-15 | A crossing phrase read in the named representation hits every span that it touches | W-110 | open | |`

A program that only marks can meet C-9.1-14 and the part "Marked". C-9.1-15 waits for the reading.

## 5. Limits and record

- **Stays absent though there:** a part of a longer word, a phrase that differs by a stem across a border, and a reference that stands unrecorded inside one span (as today: 2 of 35, 6 of 61, and 383 of 870 Chinese ones). The last needs its own vote.
- **D1** needs no change: Definition 16.2 speaks of the route's stated representation, F-45 and F-46 ask that limits be stated. **D2** gets a wider match for phrases; this vote is that change.
- **Beside Amendment 4:** its warning that search words stay is not touched. Every released contributor counts as released.
- **Not tried:** the service, a database, a real entry, a store of real size, the times of §15, going through the entries of many texts.
- **Variants.** Three conditions for the sign, chosen by proof and no miss; three lengths, chosen by price on the old corpora; two rules for references. Draft 1 compared six. The texts of seed 860605 were new; Codex's cases and seed were known.
- **Lineage.** The demand for proof, the comparator, the exception and most duties are in Codex's words; the oracle of both random runs is Codex's. The whole-run condition, the length and the entry for each run are mine.
