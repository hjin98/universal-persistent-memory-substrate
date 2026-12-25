# D4 0.85 · Amendment 7, draft 6: a size for T145 that can be run

25 December 2026 · SSDP 7.2.1 · D4, evidence only · Written by Claude (AI, Opus 5.6), with much of the note in the reviewer's wording · **PROPOSED, not ratified.** It needs the owner's ratification. It replaces draft 5 (SHA-256 `5002569f251159881717e384a2058d4eac3960adf501a1f90d14c4f6c4c3fec9`). GPT-6.2 Sol did not pass draft 5, and stated that it would pass the same text with exactly the four replacements that this draft makes.

**Changes:** `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`): the row T145 of §4.3 and one note below that table. The text is in force by D-209 with the amendments listed at the end. No file is edited. "Old" is the exact text, found once in the named file.

## Why

T145 asks for 1,000 plans per sequence over F-ENV (100,000 records, 10 GiB), each compared with the reference matcher. The scaling study extrapolates about a year for the old procedure, including repeated analysis on both sides (F-FS7-04). The accepted parents ask for sampled plans over the same population and fix neither the store nor the number of plans (annex 6.32, T145; D2 1.18 §9.4). By D-217 a small version closes at increment 16 and the full size at increment 20.

## Text

**1. The row T145.** Old:

> | T145 | RT3 | Run sequences of deletions, merges and summary rebuilds over F-ENV; sample 1,000 plans per sequence | Production and the reference matcher return identical exact groups over the same population | Merged summary built from one input segment |

New:

> | T145 | RT3 | Run the sequence of note T145 in three parts: **(a) mixed sizes**, **(b) the full F-ENV**, **(c) the product's own language tags** | At both comparisons, production and the reference agree on every plan, for each route and in the exact groups. The checks of note T145 on prunes, reads and publications hold | Merged summary built from one input segment; a summary that omits one record's terms; a deleted record left in a merged segment; a merge that drops a record, or moves it into another segment; a purge that edits a summary in place; a rebuild that copies the old index; postings that omit one record; one segment wrongly ruled out; an index that is never used; a product that judges every record by its text; a product that judges other spans of a record that it may read; a rendering's hit lost when its original also matches; a correct route hit that the exact groups lose |

**2. Note T145** is added after the last row of that table, before the heading "### 4.4 Overview and coordination":

> **Note T145.**
>
> **Parts.**
>
> | Part | Records | Deletions, at least | Plans | Closes at |
> | --- | --- | --- | --- | --- |
> | (a) | F-ENV ordinals 0 to 1,023 and 10,000 to 10,127, one English original span per record | 12 | 1,000 | increment 16 |
> | (b) | all of F-ENV, one English original span per record | 100 | 1,000, each matching at most 100 records at both comparisons | increment 20 |
> | (c) | F-ENV ordinals 100 to 187, with the product's language tags and an indexing batch of 16 spans | 6 | 400 | increment 16 |
>
> In (a), at least one plan matches more than 100 distinct live records at both comparisons. Part (c) exercises all three analyzer rules at small scale. At increment 20, (b) runs on the frozen candidate over all 100,000 F-ENV revisions and 10 GiB of fixture payloads. Full-size broad queries and full-size product language tags remain outside T145.
>
> **Sequence.** Capture the records in an order that puts neighbouring ordinals into different segments, and index them in E1 and E2. Append and index two batches that one merge can join, one of them with a rendering. Append further small records and a second rendering; they wait for E1, and E2 covers them. Each rendering inserts a word that occurs nowhere else. Delete records from at least three segments. Select two inputs per tier for one merge, and a deletion in each input. Hold the selected deletions after the barrier and before live purge starts. In each tier, the selected inputs must contain all indexed spans and representations of the held deletions. Purge the other deletions. Publish the merge. Compare. Publish a complete rebuild of both tiers, and compare again.
>
> **Plans.** Fix the fixture seed, capture and batch schedule, plan generator and seed before product comparison. Fix the analysis and extractor versions required by the accepted specification, including Amendment 10. The plans are distinct and of undetermined language: a quarter each of single words, phrases, combinations with an exclusion, and issue numbers. Precheck each plan's representability on the applicable analyzer rules and all of these quotas independently at both comparison states:
>
> - In each group at least a fifth match nothing, and some of these name a deleted record. The plans ask for a deletion-only lexical term and issue identifier of each held deletion, and for the inserted word of each rendering.
> - For each rendering, include a plan that must return both an original-text hit and an insertion-backed hit citing that same original span at each comparison.
> - In every published E1 segment at least one plan matches only through a term that a single record of the segment holds; in (a) and (b) at least ten do.
> - In every published E2 segment that holds an identifier, at least one issue plan matches. In (b) an issue plan may join up to twelve issue numbers as alternatives.
> - In (b) at least 130 of the combinations with an exclusion hold alternatives, match 50 to 100 records, and keep a positive restriction on every alternative.
> - In (b), at each comparison and for each plan, cap at 100 the distinct records across all published E1 routes that the conservative predicates permit for confirmation or that a permitted exact segment scan would visit. Record the planned E1 delta size separately.
> - In (c) at least five plans match a span of each analyzer rule (English, Chinese, fallback) through a word that they contain, not only through an exclusion. If a rule is missing from (c), fix an additional product-tagged span in the fixture before capture, and keep the 400 plans.
>
> **Reference.** At each comparison pin the same snapshot, plan, reader and analysis versions. Use §2.2 to derive eligible spans from canonical state and reconstruct renderings from canonical edits. Match E2 over canonical recorded fields, and over the identifiers that the matcher itself extracts from canonical text by the written rules. The independent matcher scans all eligible inputs. It may analyse an input once and judge all plans on that analysis. It uses no index, summary, posting, token or extraction of the product.
>
> **Agreement.** Exercise the production exact-route evaluator and production exact-group assembly on the pinned population. In the harness give both stages enough work and candidate allowance to complete. Compare their complete per-route hits, representations, provenance, cited byte ranges and exact groups before pagination. Any skipped exact-route input, cut to exact execution or group assembly, or incomplete exact result fails.
>
> **Prunes and reads.** Exercise one or more lawful E1 summary prunes at each comparison and check every actual prune under D2 §3.3. For each eligible span and route, observe a sound prune, use of that segment's postings to select spans for confirmation, or an exact delta scan; a route without a positive restriction may also scan the segment exactly. For positive-restricted routes, each logical span and representation read or judged for confirmation must be permitted by a conservative positive predicate over the independently checked, version-correct postings for that route. The predicate may reduce phrases to their constituent terms and negated atoms to true. Rendering confirmation may also examine its cited source span.
>
> **Publications.** Record segment identities and span and representation membership before deletion, before merge and after merge. Observe each committed ordinary purge and merge publication. Each input is retired without an in-place summary edit. Its fresh replacement contains exactly the surviving membership, the surviving union for a merge. A replacement may be omitted only when no member survives. Unaffected segments keep their identities, membership and summaries. Observe a fresh, complete rebuild from fidelity inputs at the required versions. Check published membership and delta against the canonical fixture ledger, which the harness keeps from its own captures, renderings and deletions. Only the last appended eligible E1 spans and second rendering wait after merge. All eligible inputs are covered after rebuild. At both comparisons no published segment contains a deleted input. Compare exact dictionaries and postings per span and representation, including E1 positions and byte offsets and E2 identifier type and extractor version. To name a term this check may use the product's key and key function.
>
> **Record and shares.** Record the entire plan manifest, the seeds and versions, the deletions, and the content of every segment before and after the merge and the rebuild. The comparisons may be divided into shares, each with its own store. Each share uses the same product, test, settings and canonical fixture and yields the same logical layouts, deletions and reference expectations. Shares partition the manifest exactly once at each comparison, and each passes. Apply the minima for matches in segments per share in (a) and (c), and to the union in (b).

A run with fewer records or plans is a regression test and closes no part.

## History

**Draft 2 to 3:** the findings F-T145-09 to -19 of the second trial and the points 7-1 to 7-5 of a critical reading by the same model family. **Draft 3 to 4:** the first review by GPT-6.2 Sol, F-A7-01 to -08. **Draft 4 to 5:** its second review:

| Finding | Taken | Departure and reason |
| --- | --- | --- |
| F-A7-09 | Yes | Added: a route without a positive restriction may scan the segment. An index cannot help it, and D2 §3.3 only forbids to prune there. What the positive predicate may reduce is kept from the first review |
| F-A7-10, -11, -13, -16 | Yes | None |
| F-A7-12 | Yes | None. The merged code still has the old analyzer |
| F-A7-14 | Yes | None. The sentence that the product would change is withdrawn |
| F-A7-15 | Yes | "The draft-4 checks" became "the checks added since", because this draft adds more |

One repair of my own in draft 5: (a) and (b) have one English **original** span per record. The renderings get the product's tag.

**Draft 5 to 6:** the third review, F-A7-17 to -20, each replacement taken word for word: permitted segment scans count toward the cap in (b); every purge publication is observed; only an incomplete **exact** result fails; the count of candidates belongs to the earlier draw. One word follows from -19 in the section below: "incomplete **exact** comparison".

## Before T145 can close

- **E2 renewal and closure.** The merged code implements fresh authorized unwraps on expiry during reading, decoding and confirmation. Before T145 closure, verify renewal and honest unavailable coverage on the candidate, with the 60-second deadline and barrier invalidation preserved. Every incomplete exact comparison fails.
- **The analyzer of Amendment 10** must be built. The merged code still has version 1.

## What the owner should know: the trials

**These trials close no part of T145.**

- **Trial 1, draft 1:** (a) failed, with two plans incomplete at both comparisons.
- **Trial 2, adjusted draft 2, before Amendments 8 to 10:** (a) and (c) passed their then-current checks. (c)'s post-rebuild hit minima were counted but not yet asserted. Both runs came before the last changes to the test.
- **The one-tenth (b) took four starts:** a tuning stop, a matcher error in the test, a missed E2 segment, and the final failed run. In that run 999 complete answers agreed at each comparison, and a different plan was incomplete each time.
- **The cause was not logged.** A controlled-clock probe on that older code separately reproduced E2 expiry incompleteness. With real time and a key life of 0.02 s, 300 tries on a small store did not.
- **Trial 2 found that draft 2's required checks missed** absent E2 path postings and a merge that dropped a member.
- **Full (b) has never run.** The 26–40 hours extrapolate one unshared draft-2 run from one-tenth size. The checks added since, extra share stores and mutation runs were unmeasured. The group assembly may cost much: for each plan it fixes the population again, and for a lexical plan that matches it reads the postings of every segment for ranking.
- On the predecessor draw, a reference-only count over 100,000 records gave 95–97 permissible E1 candidates for the 130 broad plans and at most two for every other E1 plan. The final manifest, including the rendering and held-deletion plans, still needs both comparison-state prechecks.
- **The numbers were tuned on the same seeded corpus:** 130 alternatives, up to twelve issue numbers, and extra plans for the last segments. Nothing was held out. The criterion was that the plan rules hold, not that the product agrees.
- **Reference-only calculation over the modeled full layouts** gave minima of 12 E1 plans and two E2 plans. The model of the rebuilt layout leaves out the two renderings.
- **Not built or run:** the checks that this draft adds, and (c) with the analyzer of Amendment 10, which treats some of its Chinese text differently. No run used the merged code.

## Choices, proposed

| Choice | Value | Why |
| --- | --- | --- |
| Store of (a) | 1,024 small and 128 large records | At 256 spans per batch: three full segments, two appended batches that can merge, and spans that wait |
| Limit in (b) | 100 matches and 100 candidates | The product analyses each matching record again, about 0.11 s for a large one |
| English tags in (a) and (b) | yes | With the product's tags of the trial, the reference alone would need one to two weeks for (b). Not measured with Amendment 10 |

## What T145 does not cover

- **No plan has a stated language.** A probe with 40 English plans over the English spans of (c) agreed; it is not part of the case.
- **No ranking, no concurrent writers, no crash**, and no response pages or work limits.
- One sequence per part. Only the English analyzer meets the full size.
- That the product reports a word as incomplete where a rule cannot represent it.
- Speed. Latency over F-ENV is W-27.

## What would reopen it

A disagreement in (b) that (a) could not show; a pruning rule whose errors depend on the number of matches; another indexing batch size that leaves (a) with fewer than three full segments; another text of F-ENV (F-FS7-03).

## Bound texts

| Text | File | SHA-256 |
| --- | --- | --- |
| Evidence 1.89 (D-209) | `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| D4 0.85 (D-209) | `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| Annex 6.32 (D-206) | `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| D2 1.18 (D-208) | `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| Amendment 1 (D-210) | `UPMS_D4_0_85_Amendment_1_2026-12-23.md` | `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820` |
| Amendment 2 (D-211) | `UPMS_D4_0_85_Amendment_2_Draft_4_2026-12-23.md` | `2ab45d85ae7f554bb49e78e1e6ce75930690cef3c8b631f47a1cee99764e7c9c` |
| Amendment 3 (D-212) | `UPMS_D4_0_85_Amendment_3_Draft_4_2026-12-23.md` | `62ecb59b56471b890db9d2a37e4b0814bf34c61eb8ef6fbb3849514dc76af826` |
| Amendment 4 (D-214) | `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` |
| Amendment 5 (D-215) | `UPMS_D4_0_85_Amendment_5_Draft_4_2026-12-24.md` | `89d6ffb651de1db49183c12db98289339b2d10816acf33188c0234de530a49af` |
| Amendment 6 (D-216) | `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` |
| Amendment 8 (D-219) | `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` |
| Amendment 9 (D-220) | `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` |
| Amendment 10 (D-221) | `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` |
| D-217, the owner's decision on full sizes | `UPMS_Owner_Decision_Full_Size_Runs_2026-12-24.md` | `23267587b6f904877eb7e0618f1cb4c9785f1c21d66662fda170985f214d5879` |
| Scaling study (F-FS7), no authority | `UPMS_Increment_16c_Full_Size_Scaling_2026-12-24.md` | `0f19045e4d9f461c57480e8a9c87c581b9adaef83d75b6d7f33d2edf589159e1` |
| First trial, no authority | `UPMS_Increment_16c_T145_Trial_2026-12-24.md` | `4810adf133330a61836aa11078944749f790c2c831f4891a6c0930054fba2fff` |
| Second trial, no authority | `UPMS_Increment_16c_T145_Trial_2_2026-12-24.md` | `48a422477985761fd5d3ceba44fcc09068a2453190df4788f92c5e7aff0ad592` |
| Critical reading (7-1 to 7-5), no authority | `UPMS_Amendments_7_8_Pre_Review_Same_Family_2026-12-24.md` | `7dafa6061e65c2a33dcc504f54df04cf1a79c72102b3f49a232ca79c7f0d98a6` |
| Review of draft 3 by GPT-6.2 Sol, no authority | `UPMS_D4_0_85_Amendment_7_Sol_Review_2026-12-25.md` | `aba503f174c4ecbd4ff96c92adc0f361f907d4a2a4eeae09d417fc1142317fee` |
| Review of draft 4 by GPT-6.2 Sol, no authority | `UPMS_D4_0_85_Amendment_7_Sol_Review_2_2026-12-25.md` | `24228f8fc792c51b6e1652aaf9c5d3a6eb553502fbc3d3de1091d9d4be6388a8` |
| Review of draft 5 by GPT-6.2 Sol, no authority | `UPMS_D4_0_85_Amendment_7_Sol_Review_3_2026-12-25.md` | `4db3b7a83b2f2916ea92be7a2121e05010babb708bfb1f7411ef199fa102e164` |
