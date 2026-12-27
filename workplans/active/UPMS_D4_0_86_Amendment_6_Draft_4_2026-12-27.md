# D4 0.86 and evidence 1.90 · Amendment 6, draft 4: phrases that stand across a border

27 December 2026 · SSDP 7.2.1 · D2, D3 (annex), D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified.** Codex (Sol) reviewed draft 2: no crossing missed, NO-PASS on wording (`UPMS_D4_0_86_Amendment_6_Sol_Review_2_2026-12-27.md`, F-A6d-07 to -12). Draft 3 took its words. Codex then confirmed draft 3: **PASS with named words** (`UPMS_D4_0_86_Amendment_6_Sol_Confirmation_2026-12-27.md`). Draft 4 puts these words in, verbatim, and changes nothing else in the text to be ratified. An author cannot accept its own text.

**What is wrong.** At capture a text is cut into spans at each change of script or language and at sentence ends (§8.3), and a phrase is looked for in one span at a time. In a note "Dockerコンテナの移行", a search for "コンテナの移行" says "exact, 0", and `NOT "コンテナの移行"` returns it (F-CH-01, F-LEAD-E2-01).

**One vote, two dates of use.** A yes adopts all edits, accepts no program and closes no evidence row. First the possible borders are **marked**: "not evaluated". Later they are **read** and decided. What is not read stays marked. **If it waits: harm.** The owner is told that something is not there when it is.

## The rule

Each border has a **sign**: up to four characters on each side, from the nearest that is no white space outwards, and whether white space stands between. For "Docker" and "コンテナ" it is `cker`, no space, `コンテナ`. **It counts only while the snapshot holds the same complete run:** what stands together in one original or rendering, up to a redaction gap.

**Proof.** Then the admitted run and the stored run are the same text: the same normalized characters with the same bytes under them. A spelling begins and ends with a nonspace. If it has bytes on both sides of a border that divides no cluster, it holds the nearest nonspace on each side, the white space between them, and the next characters as far as it reaches. So one split of it fits the sign. In every other case the border is possible. ∎

| Exact search over the admitted runs | Crossed borders | Missed |
| --- | --- | --- |
| Codex's 22 cases of round 2 | all | **0** |
| Codex's seed 861628, as phrases | 19,503 | **0** |
| the same, as references with their outer punctuation | 20,350 | **0** (817 if it is trimmed) |
| Draft 2: seeds 861627 and 860605 | 97,366 | **0** |

**Price,** trial code on texts seen before, outside the service; 1,663 phrases over 420 texts, 391 of them stand nowhere. With four characters 0.28 texts are opened for a phrase (at worst 8), absence is stated for 288 as today, and 69 of 69 absent references are settled with new spans, 64 with old ones. Two: 0.36, 280, 69, 56. One: 0.91, 230, 41, 34.

- **Phrases that stand there,** called absent / not evaluated: today 543 / 93 of 2,400, marked 10 / 626, read 10 / 17.
- **A filter that leaves out part of a text** makes each border left there possible: with `ja` 51 of 58 texts were opened (one-character test).
- **Size,** computed: 1.8 to 1.9% of E1, for Japanese 13 to 17%, before database overhead. E1 is built again (§9.5).
- **Work,** estimated by reading the program, in lines of program / tests, give or take half: border entry 200 / 250, marking 180 / 350, reading 150 / 300. Marking needs the entry: without it every text of several spans is doubtful.

## Files

| File changed by reading, not edited | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |
| `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| `UPMS_Architecture_Manual_Review_Candidate_6_33_Annex_Retrieval_Scale.md` | `b2d40123696acefe87d9ca63a73a0eb3fbc5f3df9b0fbe7b75668dc9c1a5eb35` |

D4 and evidence are read with Amendment 1, draft 6 (`6b249535a89b910668ba69b3b406c09cdbdb9000dc795fdc816b872f77e222b6`; D-244). Each old text stands once in its file. Every order with Amendments 2 (draft 5), 3 (draft 5) and 4 (draft 3) gives the same result. Free numbers used: W-110, C-9.1-14, C-9.1-15.

## 1. D4

**Place.** §9.1, before its last paragraph.

Old:
> A query is analyzed by the same version.

New:
> **Terms and phrases across a border.** At borders, test each lexical term or phrase atom's pre-tokenization spelling. Evaluate the formula per span. A substring can match across a border, including part of a longer word.
> - **Comparison.** Join contiguous admitted spans of the plan's named representation; break runs at exclusions and redaction-map gaps. Use versioned item 1 normalization on the joined run and the spelling. Pin the grapheme and Unicode property tables. Map normalized code points to their source cluster's byte interval, and collapsed spaces to the union of their source intervals. Collapse Unicode White_Space and trim outer punctuation and space from the spelling. An empty spelling has no crossing. A spelling crosses a border if some of the bytes under it lie on each side.
> - **Sign.** The sign of a border is made by the same normalization from the stored run: the contiguous spans of one original or rendering up to a redaction-map gap. It holds two flanks of up to four characters (**initial default**) and a whitespace bit: whether white space stands between the flanks. Use consecutive code points outward from the nearest nonspace on each side. At each border, fit any split of the spelling that agrees with both flanks for their shared extent and with the whitespace bit. A split leaves a nonspace on each side. The sign excludes a spelling that has no such split, and every spelling if a flank is empty. A cut inside a grapheme containing a nonspace leaves every nonempty spelling possible, even with an empty flank.
> - **When it counts.** Require the same complete ordered run in the eligible snapshot, including revision, representation, generations, byte ranges, redaction gaps and comparison identity. Otherwise its eligible borders are possible. Recheck under §§7.1, 12.3 and 13 before use and release. The entry stores only the revision (a rendering has its own), its first and last span and the signs in order. The `span` rows give the byte ranges and the offset map the gaps; a revision keeps both (§§12.3, 12.5). The segment gives generations and key version, and names the comparison identity once: normalizer, tables, sign length. Bind the entry to its published segment. Reconstruct the maximal run in span-number order from the revision and redaction map. Check both endpoints, one sign per cut, each member’s indexed generation and the segment’s key version. After a tag correction, affected borders remain possible until a current segment covers the whole run or text is checked.
> - **Border entry.** One entry per multi-span run. It stands in E1, in the segment that holds all spans of the run. It excludes only while it is there and opens unchanged. Remove it with the sources. Missing, damaged or incompatible coverage leaves affected borders possible. So does a run with a span in the delta or in another segment, unless UPMS compares its text. While an eligible multi-span run has unresolved legacy borders, withhold absence. Keep signs out of BM25 frequencies and lengths.
> - **Marked.** An unresolved border leaves the affected atom unknown on incident spans without a confirmed hit, under either polarity and also where postings are pruned. While this leaves an atom open that can still affect the answer, the answer adds: "Some phrases or references can be missed where the language or script changes or a sentence ends. Try the parts separately."
> - **Read.** UPMS compares the plan's named representation, with source attribution and the same comparison, at the possible borders, and checks crossings even where another rule already left the atom unknown. A completed negative border check clears only its own uncertainty. A crossing atom is a hit for every stored span in which it has bytes, and rejects its negation there. Cite each contributor in the served representation's coordinates. The record stays one item.
> - **Bounds.** §§10.3 (steps 1 and 7), 10.5, 10.10, 13, 15 and 16 apply to entries, signs and all text compared here, negative checks included. Charge enumeration, bytes and verification of all tested atoms, bare terms included, to D2 §7 and the effective class cap. Apply T167 to border work and keep entry metadata out of reader responses. At purge verify removal of affected entries and temporary copies from the live surface. Report unavailable bytes separately. Expiry before assembly requires authorized reopening, rebuild or refusal.
> - **References.** For the border check of an unrecorded reference, retain its outer punctuation. Where E2 has no recorded value, a possible or verified crossing of its value leaves the reference unknown. A lexical occurrence never confirms an E2 value.
> - **Versions.** Marking and reading each start with a compiler version of their own. Continuations of an older one are refused.
>
> A query is analyzed by the same version.

**Place.** §9.2, row E1, Contents.

Old:
> term dictionary, per-term document frequencies

New:
> term dictionary, per-term document frequencies, one border entry per stored multi-span run (§9.1)

**Place.** §9.2, row E1, last column.

Old:
> phrases never cross span boundaries

New:
> across a border it is read in the plan's named representation or stays unknown (§9.1)

**Place.** §9.3, Summaries.

Old:
> are the segment's exact term dictionaries.

New:
> are the segment's exact term dictionaries. A term dictionary alone covers only within-span phrase candidates. With the test of all borders of the plan's snapshot, in every segment and the delta (the **snapshot border test**, §9.1), it is the **combined covering test**. Use the combined covering test before pruning. Match within-span phrases positionally and apply §9.1 at borders.

**Place.** §9.6, before E2.

Old:
> - **E2.** Identifier values

New:
> - **Border entries** (§9.1) are encrypted with AES-256-GCM under a key derived from the scope's index key, and no keyed term of them is stored. Every decrypted copy is used under §15.
> - **E2.** Identifier values

**Place.** §10.3, step 3.

Old:
> match phrases positionally.

New:
> use the combined covering test before pruning. Match within-span phrases positionally and apply §9.1 at borders.

**Place.** §10.3, step 10.

Old:
> spread over several spans of a record do not match it.

New:
> spread over several spans of a record do not match it. Evaluate the formula per span after assigning a verified crossing phrase to every span it touches. From then on an answer that says that one passage is checked at a time adds: "A phrase can match across passages."

**Place.** §24, R-44.

Old:
> | R-44 | Matching is per span;

New:
> | R-44 | Matching is per span, and a verified crossing phrase counts for every span it touches (§9.1);

## 2. D2 1.18

**Place.** §3.1, end.

Old:
> so negation applies to atoms only.

New:
> so negation applies to atoms only. An occurrence of a phrase can reach from one span into the next ones of the same text and then **matches** every span in which it has bytes. At borders, test each lexical term or phrase atom's pre-tokenization spelling. Evaluate the formula per span.

**Place.** §3.2, end.

Old:
> a Bloom filter is covering with `p_fp > 0`.

New:
> a Bloom filter is covering with `p_fp > 0`. For a term or phrase, the covering answer combines the within-span test with the snapshot border test. An unresolved border makes each incident span maybe, even across segments or delta. A term dictionary alone covers only within-span phrase candidates.

**Place.** §3.3, last sentence.

Old:
> for pruning (sound, since a phrase match needs every term), and matched exactly afterwards (§4).

New:
> for the within-span test (sound, since such a match needs every term), and matched exactly afterwards (§4). Prune a term or phrase only when the border test excludes it too.

**Place.** §3.4, item 2.

Old:
> Deleted spans leave a summary covering

New:
> Deleted spans leave a within-span term summary covering

**Place.** §3.4, item 3.

Old:
> covering for the union of contents.

New:
> covering for the union of contents. The deletion and merge rules for term summaries do not prove border coverage. Rebuild border entries from complete surviving runs. Otherwise keep the affected eligible borders possible.

**Place.** §3.4, item 5.

Old:
> 5. **Failure.** A missing, corrupt, incompatible or insufficiently

New:
> 5. **Failure.** Missing, damaged or incompatible coverage leaves affected borders possible. A missing, corrupt, incompatible or insufficiently

**Place.** §4, item 2.

Old:
> never lost at a chunk boundary.

New:
> never lost at a chunk boundary. A phrase across a border of spans is confirmed on the plan's named representation, with source attribution and the same comparison, or the border is reported as not evaluated.

**Proposition 3.1** stays word for word: §3.2 now says what a covering answer is at a border.

## 3. Annex 6.33

**Place.** R2, first product.

Old:
> term dictionaries are the pruning summaries;

New:
> term dictionaries are the pruning summaries (for a term or phrase with the snapshot border test, D2 §3.2);

**Place.** R6, item 6.

Old:
> is built from the complete merged input.

New:
> is built from the complete merged input. The deletion and merge rules for term summaries do not prove border coverage. Rebuild border entries from complete surviving runs. Otherwise keep the affected eligible borders possible.

**Place.** T147.

Old:
> after a term-level prune, including phrases near span boundaries |

New:
> after a term-level prune, including phrases near span boundaries. Even when positional postings are pruned, mark unresolved crossings and verify them when reading is active |

## 4. Evidence

**Place.** Reference matcher.

Old:
> to the original and phrases near span boundaries.

New:
> to the original and phrases near and across span boundaries.

**Place.** T147, oracle.

Old:
> are checked positionally after term pruning |

New:
> are checked positionally after term pruning. Even when positional postings are pruned, mark unresolved crossings and verify them when reading is active |

**Place.** Appendix B, C-9.2-2.

Old:
> Phrases matched positionally within one span, never across span boundaries | T147 | covered |

New:
> Phrases matched positionally within one span, and across borders in the named representation or left unknown | T147, W-110 | open |

**Place.** Appendix B, C-9.3-6.

Old:
> Prune only where D2 §3.3 allows over exact dictionaries; never on a negated atom alone | T147 | covered |

New:
> Prune only where D2 §3.3 allows over exact dictionaries, for a term or phrase with the snapshot border test; never on a negated atom alone | T147, W-110 | open |

**Place.** Appendix B, C-10.1-5.

Old:
> AND/OR/NOT/phrase honored | T147 | covered |

New:
> AND/OR/NOT/phrase honored | T147, W-110 | open |

**Place.** Appendix B, C-10.3-5.

Old:
> scan every unpruned segment and the delta | T144, T147 | covered |

New:
> scan every unpruned segment and the delta | T144, T147, W-110 | open |

**Witness.** New row:
> | W-110 | §§9.1–9.3, 9.6, 10.1, 10.3–10.5, 13, 15, 16; D1 F-45, F-46; D2 §§3, 4; annex R2, R6, T167 | Terms and phrases across a border | **Fixed, with cuts and bytes by hand:** "Dockerコンテナの移行"; two sentences in two languages; `🇦\|🇧🇨🇩\|🇪🇫` with and without the first span, asked for `🇧🇨🇩`; a new revision that puts `🇦` before `🇧🇨\|🇩🇪`; "kilo", U+0308, "羊"; an emoji cut at its joiner; a letter and its mark with the mark left out. Test `a\|U+0301` for `á`. Also "cedar" and "猫" with every Unicode White_Space between, cut inside, and "a", U+001C, "猫" asked with a space and with U+001C; one phrase over three spans; an empty span between two; `cat猫` over `bobcat\|猫`. Spans in one segment, in two, and in a segment and the delta; originals, and one-span renderings by themselves. **Random:** at least 10,000 texts of flags, joiners, marks, Hangul parts and white space, cut anywhere, some spans left out, the seed named before. **Queries:** quoted, bare, in `AND` and in `NOT`, alone and beside a known word; with full-width signs and a language range where Amendment 3 is active. **Entries:** missing, damaged, legacy, mixed, foreign-key, corrected, split, delta, each beside a completed negative check; a merge; the switch of Amendment 2 that loses an eligible neighbour. **Controls:** one character changed; `container контейнер` over "containers контейнер"; a confirmed hit beside a possible border; a redaction between two spans, with retained bytes on both sides; `#42` and its `NOT` over `#\|42`, with and without a record, and unrecorded inside one span, which stays as before. **Changes** after a check, before `begin_send`: a tag correction, a purge, a tagged source deleted, a barrier; an expired key before assembly. Apart from these, the physical purge. **Ends:** engine stop, unreadable bytes, a cut under R-35. **Hidden:** worlds that differ by a hidden note, at equal outcome and at T167's boundary: scope note, totals, reasons and next calls. → The reference joins the runs itself, from the original bytes, without signs and without the program's normalizer. **Marked:** every crossed border is possible, touched spans without a hit are unknown in both polarities, no absence is stated, the hint stands in data and text. **Read:** every crossing atom hits with its bytes, all touched spans are cited, none is returned for `NOT`; the changed ones are absent. None of the eight entry states excludes anything or passes for a completed check. A stale check is fenced; the purge leaves neither entry nor temporary copy on the live surface. No match goes through a span left out or over a redacted place. Absence is stated only after complete eligible evaluation. Each end has its own reason. Hidden worlds do not differ at equal outcome, and no response shows entry metadata. An empty span contributes no hit bytes. An unrecorded crossing reference stays unknown under both polarities. A recorded reference follows E2. Require the marking hint when unresolved truth can change the answer. Apply both T167 outcomes. Mutants: A sign that counts beside a left-out span, or needs only the neighbours; an entry accepted by its old spans alone, or for a newer generation; a missing entry read as "excluded"; `#` trimmed; bare terms not tested; a cluster judged by its halves; White_Space replaced by the language's own test, or forgotten in the sign; the test run on one segment; the rule skipped in a pruned segment, or under `NOT`; a check that clears another rule's uncertainty; only the first span cited; an unread text taken as absent; a lexical occurrence counted as a recorded reference |

Appendix B, §9.1: `| C-9.1-14 | An unresolved border leaves the affected atom unknown on incident spans without a confirmed hit. | W-110 | open | |` and `| C-9.1-15 | A crossing atom read in the named representation hits every span in which it has bytes | W-110 | open | |`

A program that only marks can meet C-9.1-14 and the part "Marked"; C-9.1-15 waits for the reading.

## 5. Limits and record

- **Part of a longer word.** `cat猫` hits `bobcat|猫`, and `NOT` then leaves that note out. The rule stays. Some within-span routes already match word parts or stems. Word edges would lose ‘移行 plan’ across ‘移行 |plans’. A wrong hit is shown with its place.
- **Stays absent though there:** a phrase that differs by a stem before its end, and a reference that stands unrecorded inside one span (as today). The last needs its own vote.
- **What the store shows.** Entry presence and size can reveal to who sees the storage that a note has several spans, and about how many. Who may open an entry gets up to eight characters for each border. The work can change a reader's waiting time.
- **D1** needs no change (Definition 16.2, F-45, F-46). **D2** gets a wider match.
- **Not tried:** the service, a database, a real entry, a large store.
- **Variants.** Three conditions for the sign, chosen by proof and no miss; three lengths, by price on the old corpora; two rules for references, by Codex's case; two for word edges, by reasons and nine own examples. Draft 1: six more. Codex's cases and seed were known.
- **Lineage.** Comparator, exception and most duties are in Codex's words; both oracles are Codex's and share Unicode libraries with the trial code. The whole-run condition, the length and the entry for each run are mine.

| Source of draft 4 | SHA-256 |
| --- | --- |
| `UPMS_D4_0_86_Amendment_6_Draft_3_2026-12-27.md` | `59b417e703b1c55d1e39341eade98fcb540937743a75286044fa332e52431dfd` |
| `UPMS_D4_0_86_Amendment_6_Sol_Confirmation_2026-12-27.md` | `76e402a5b975dcf94fe2a2646d42eed9a12b35e9f15f6c38e59299eb98fcffea` |
