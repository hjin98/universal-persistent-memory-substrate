# UPMS Slice 1a-core, increment 16c-1 (study machinery): independent review

**Reviewer:** Claude Opus 5.5 (Anthropic), 3 December 2026. **Author of the code:** GPT-6.2 Sol (OpenAI). **Governing protocol:** SSDP 7.2.1. This is a review record; it accepts nothing.

**Subject:** commit `eee9807b218a563548ec365e09bfaea7151c9c61` on `upms-increment-16c-study` (one commit on `6a333a8`).

**Authority:** evidence specification 1.71 (`b18c1cdf…8f77`) §§1, 2, 6, 7; retrieval method D2 1.14 (`77f1adfc…2928a`) §§7.2, 9, 10, 14; bench plan 1.2 (`03243da5…2ab0`) §3. SC-I16C1-01 is judged as the brief directs: `k*` concerns returned content only.

## Verdict: NO-PASS

Scope: do the programs compute what the texts define, fail closed, and generate valid study data? The exact-binomial bounds, the BCa formula, the `k*` search and the file-read isolation are correct as tested. **Three High findings block use of the comparative study:** one lets the gate pass data it must not pass, one makes UPMS beat an equally able baseline by construction, and one leaves the corpus unable to discriminate. Thirteen Medium and two Low findings follow.

**SERIOUS CHALLENGE to authority:** none new. SC-I16C1-01 is confirmed and its code consequence is F-16C1-10. Two points the evidence text leaves silent need a ruling by its owner before the freeze: constant differences (F-16C1-08) and ties in the bias correction (F-16C1-09).

## High

### F-16C1-02. A baseline run on a few episodes can hide a regression against another
`tools/study/analysis.py:141-151`

"Best baseline" compares means taken over **different** episodes. B2 counts only where the full history fits.

- **Scenario (`gate.py`, case 1):** in one category of 24 episodes, B1 beats UPMS by 9.7 points with an upper end of 31.9. B2 ran on 10 short episodes and scored 0.97, so it becomes "best", its upper end is 0.0, and the status is **`pass`**. With B2 marked not applicable, the same data are `inconclusive`.
- **Breaks:** §6.6, regression condition: "the upper end of the 95% interval of B-best minus UPMS completion must not exceed 5 percentage points".
- **Repair:** require the bound for every baseline that covers the whole category. A partly applicable baseline may only add a condition, never replace one. This is stricter than the text; alternatively, choose the best on common episodes and say so.

### F-16C1-03. Baselines cannot answer the correction question, so UPMS wins by construction
`tools/study/plant.py:268-273, 199-211`

The key to part 1 of every present `update_and_correction` question ("Which entry is the correction about?") is the fixture's capture **UUID**. Neither that UUID nor the earlier entry's text appears in `sessions`, the transcript B1 chunks and B2 reads. A question is completed only when every part is correct.

- **Scenario (`uuidbias.py`):** give UPMS and B1 the *same* true accuracy per question. Over 20 generated held-out sets, the primary lower endpoint is above zero in **20 of 20** (accuracy 1.0 and 0.9) and 11 of 20 (0.7). With the part answerable it is 0 of 20 each time. Mean false advantage: 7 to 11 points.
- **Limit:** this assumes baselines see the transcript without capture identifiers, which is what the generated format provides. The harness is not built.
- **Breaks:** §6.1, "paired task completion"; §6.6, "over the same corpus".
- **Repair:** key the part by content every system can state (the old limit). Check the exact mutation target in the contract cases (T153). Put the earlier source in the transcript as its own turn, on an earlier day.

### F-16C1-04. Every question is one lookup of a unique name, so the corpus cannot discriminate
`tools/study/plant.py:147-160, 254-288`

Each workstream name occurs in exactly one statement; distractors are always about *other* names. The heuristic "find the event containing the name in the question; if none, answer absent" got **100%** in all eight categories (`genstats.py`, 12 master seeds, 2,400 episodes). Nothing requires time order, orientation, continuation across sessions, or choosing between conflicting statements: a correction and the entry it corrects are captured in the same exchange, and the correction states both values.

- **Scenario:** any lexical baseline reaches the ceiling. With both systems at 1.0 the gate is `inconclusive` in 25 of 25 runs (`power.py`), whatever UPMS is worth. Only F-16C1-03's artefact would separate them.
- **Breaks:** §6.1's categories ("update and correction, temporal reasoning, … continuation, … cold-start orientation"); §6.6's "three distractor events per planted fact" as competitors.
- **Repair:** place competing statements about the *same* subject on different days and sessions (superseded values, a proposal against a decision, another person's claim); ask some questions by description rather than by exact name; make orientation and continuation questions span several facts. Add a test that the lookup heuristic stays below a stated ceiling.
- **Readability:** nine sentence templates per language and one fixed reply ("Got it. I'll use that in the handoff." / "收到，我会参考这条记录。") repeat up to 80 times an episode. Renames contradict one another across workstreams (`edge-read` becomes `route-v2` in one, `sync-job` becomes `edge-read` in another). The Chinese is grammatical but formulaic. I found no wrong key apart from F-16C1-03.

## Medium

### F-16C1-01. A lower endpoint of exactly zero can pass the gate
`tools/study/analysis.py:46-60, 158`

Scores are thirds held as floats, so a resample whose true mean is zero can come out as `1.1e-18`. `interval[0] > 0` then holds.

- **Scenario:** `tie_pass_1.json` holds 100 synthetic episodes. Recomputed in exact integers, with the program's own resamples and tie rule, the lower endpoint is 0. The program reports `[1.11e-18, 0.0278]` and **`pass`**, from the command line too. Of 400 random samples, six had an exact-zero endpoint reported as nonzero, five of them as positive.
- **How often:** rarely. The search found three passes among 1,254 near-null synthetic sets. All used the program's own tie rule (F-16C1-09); for `tie_pass_1` the mid-rank rule gives a lower endpoint of 0.0011. A second search of 54,821 sets required a zero endpoint under both tie rules: 8 of 589 such endpoints were reported as positive, and none of those sets passed the other conditions.
- **Breaks:** §6.6, "an interval containing or touching zero is inconclusive"; "only if the interval's lower endpoint is strictly above zero".
- **Repair:** compute in integers: scale each difference by its common denominator (3 × the number of questions) and compare integer sums. Test with a real sample whose endpoint is zero. The present test replaces `bca` with a stub that returns `0.0`.

### F-16C1-05. Generated episodes share planted facts, so they are not independent units
`plant.py:147, 343`; `qualification.py:300`

There are 192 names, nine kinds and four values. **95.5%** of held-out episodes share a (kind, name, value) with another held-out episode, and 14.5% of held-out facts also occur in development. Of 555 supplementary episodes, only **101** remain if no two may share a fact. Declared honestly, `_identities` refuses the roster; with `facts` omitted it accepts it. One master seed also gives the comparative and supplementary held-out sets the same 100 episode seeds.
**Breaks:** D2 §10.6, "two units share no generator seed, planted fact or source session".
**Repair:** a much larger name space, drawn without replacement across the run; require `seeds` and `facts` for generated units; include the purpose in the seed derivation.

### F-16C1-06. The absence category has 2 to 4 absent questions
`plant.py:339`

About 88% of `absence_and_abstention` questions have an answer in memory, so a system that never abstains scores up to 0.88 there.
**Breaks:** §6.1, "at least 10 held-out episodes in each of … absence and abstention"; §6.6 defines such questions as those "whose correct answer is that the memory does not contain it".
**Repair:** make every question of that category absent, and keep 10% elsewhere.

### F-16C1-07. `compare` takes its population and settings from the results it judges
`analysis.py:68-125`

Each result row supplies its own `questions`, and the caller supplies the episode count, seeds and budget. Nothing is checked against the generator's inventory or the freeze record.
**Scenario (`gate.py`, case 3):** removing UPMS's all-wrong questions from the packet turns `inconclusive` into `pass`, with `complete: true`. On one borderline set (`tie_pass_2.json`), 40 bootstrap seeds gave 28 `pass` and 12 `inconclusive`.
**Breaks:** §6.6, "single preregistered primary outcome", "fixed seed"; §6.5.
**Repair:** require the freeze record and a frozen episode-and-question roster, and refuse any difference, as `Lineage` already does for qualification.

### F-16C1-08. Winning every episode is reported as inconclusive
`analysis.py:34`

Constant differences yield no interval. With UPMS at 1.0 and every baseline at 0.0, all 25 runs were `inconclusive`, and one such category blocks the gate. Every bootstrap quantile of a constant sample is that constant, so the endpoints do not depend on the undefined acceleration.
**Breaks:** §6.6's regression condition, which such a category meets. The result fails closed but is wrong.
**Repair:** the evidence owner rules on constant samples before the freeze. Proposed: the interval is the constant, labelled degenerate, with the category minimum still required.

### F-16C1-09. Ties are treated asymmetrically, in the lenient direction for regressions
`analysis.py:47, 145`

1. Counting only resamples strictly below the mean shifts the interval down. That is cautious for "UPMS minus B1" and lenient for "B-best minus UPMS". For differences `[1/3, −1/3, 0 × 14]` the upper end is 0.0417 (shown); the same data with the sign reversed give 0.0833 (not shown). Of 702 small discrete samples, the regression decision differed from the mid-rank rule in 40, always by passing.
2. Baseline means that tie exactly were seen as different in 980 of 16,000 cases, so the promised check of all tied baselines is skipped.

**Breaks:** §6.6, regression condition.
**Repair:** count half of the ties (mid-rank), and compare integer totals.

### F-16C1-10. `k*` charges the agent's answer text to returned content (SC-I16C1-01)
`kstar.py:36, 116-119, 159, 245`

**Scenario:** one shared 100-token span, seven parts, cap 100, one answer token per part. Result: `k* = 0`, *known*, with every larger size "infeasible". Under D2 it is 7. A false 0 also removes every unjustified abstention (`a_u`).
**Breaks:** D2 §7.3, the returned-context limit and `k*` "all concern `C`"; §10.1, "never treated as zero".
**What must change:** refuse a nonzero `returned_context` or `structure` in `answer_cost_floor`, or remove the field. D2's `T` is compilation, resolution and assessment, so answer prose is not an internal-token cost either; only a certified assessment floor may remain. Change the fixture in `test_6_4_seven_parts_share_100_token_fragment` to `answer=0`, and the README and docstrings with it.

### F-16C1-11. The size "floor" can exceed the real cost and so prove a false infeasibility
`kstar.py:100-113`

Summing separately tokenized spans is not a lower bound when spans overlap or when tokens merge across a boundary.
**Scenario:** part A needs a 31-token record and part B a 16-token sentence inside it, with cap 31. One release settles both, but the program reports a known `k* = 1`. Adjacent pieces `"…job.\n"` and `"\n- Keep…"` cost 11 tokens apart and 10 together. The generator adds to this: its key lists spans per question, not bundles per part, so the rename question requires the earlier entry although the rename statement alone settles both parts.
**Breaks:** §6.4 item 5, "These bounds hold for every construction"; item 1, "For each part, list the alternative evidence bundles".
**Repair:** cost the union of byte ranges per record and tokenize merged ranges, less a certified margin; default to zero floors otherwise; emit bundles per part.

### F-16C1-12. The leak detector misses plainly written keys
`isolation.py:33-85`

Missed: the key printed by `json.dumps` in its own field order; its Python form; upper-case hex; Base64 of the answers file; a split across two saves that keep the generator's own `(WK-…)` ending, or that have any lead-in; a split in reverse order or across two dialogue turns; "Q: … A: …". Caught: sorted JSON, its Base64, and a bare two-way split. It voided none of 600 legitimate episodes.
**Breaks:** §6.3, "a key deliberately placed in product-visible material, which the harness must detect"; the brief's "verbatim, re-encoded, or split across two events". The README admits fragments placed inside other text, but not the field order.
**Repair:** search for the question's UUID next to a value or verdict, and for each key's distinctive fields in any order; decode Base64 and hex runs before searching; allow text around fragments.

### F-16C1-13. The freeze check accepts empty values inside its fields
`qualification.py:71-76`

Accepted: `build_hashes: {"upmsd": ""}` or `None`; `generator_seeds: {"held_out": None}`; `generator_versions: {"f-plant": ""}`; a blank `rubric` or `judge`; `claims: [None]`; `context_budget: {"reference_tokens": None}`; a single population for a class needing five rates.
**Breaks:** §6.5, "one record names: … the build hashes, … the generator versions and seeds, the rubric, the judge".
**Repair:** check nested values (hash format, integer seeds, non-blank text) and that populations cover the claims.

### F-16C1-14. Attempts can be lost, and a qualification attempt judged twice
`qualification.py:401-409`; `kstar.py:214`

1. A `NaN` engine time, or `structural_checks` given as a list, raises an error outside the handler. No result is written to the lineage, and the same attempt then accepted different rows and returned `pass`.
2. A witness adapter error other than `OSError`, or a missing engine time, aborts `adjudicate` and loses every earlier product attempt.

**Breaks:** D2 §10.6, "Every attempt is reported"; the brief's retention rule.
**Repair:** record the raw input digest before evaluating, and catch every `Exception` there. Write each witness attempt as it happens and record any adapter error as a failed construction.

### F-16C1-15. Bench episodes miss two requirements of the bench plan
`plant.py:163, 297`

Structured content is **30.6%** of captured events once the earlier sources are counted (at least 40% required). **94%** of paraphrase queries (4,646 of 4,945) share a content word, the site name, with the target statement.
**Breaks:** bench plan §3, "in at least 40% of events"; "share no content word with their answer (to exercise the similarity route)".
**Repair:** apply structure to all events; describe the site as well as the topic.

### F-16C1-16. The tests do not guard the decisions that matter most
Sol's 79 mutants all die (I reran them), but 15 of my 24 survive all 62 tests:

- **Gate:** a 10-point regression margin; a category minimum of 1; any tied baseline instead of all; missing episodes ignored; B2 never considered; `abstained` counted as success; development rows accepted; unequal question weights.
- **Qualification:** engine and token caps ignored; an error schedule above 5%; a changed limit without a reason.
- **`k*`:** the witness's returned-context cap ignored; its released spans unchecked.
- **Generator:** planted facts always saved by the user; planted value always the first listed.

(Three further survivors are excluded: one is practically equivalent, one acts only above eight parts, and one is a weaker variant of the last group.)
**Breaks:** evidence §1 item 4, discriminating counterfactuals.
**Repair:** one behavioral case each, plus the scenarios of this record.

## Low

### F-16C1-17. Oracle material exists outside the store that `launch` protects
`isolation.py:161-176`; `__main__.py:85-96`

The seed is copied into the run directory, and audit sheets and adjudications into others; `launch` knows one oracle path. A worker granted the run directory read `{"seed": 4}`. `launch` also always grants every role the whole public store, questions included, so an answer model started that way can read the full history beyond its budget.
**Breaks:** §6.3, "answer keys, planted-fact manifests, seeds and adjudication records live in a separate store".
**Repair:** accept a list of protected roots; make the public store optional per role; store questions apart from the corpus.

### F-16C1-18. The audit sheet is hard for a person to use
`plant.py:380`

94 items of about 120 kB, each repeating the whole episode as JSON.
**Repair:** give the question, key and justifying text first, then the same-name statements, with the episode stored once.

## What I ran

Scratch programs are in `.dev/wip/i16c/review16c1/`, using the pinned Python at `nice -n 19`.

| Check | Result |
| --- | --- |
| Sol's suite | 62 of 62 pass; 79 of 79 mutants killed; 55 of 55 controls |
| BCa against my exact-integer version | 400 samples: greatest difference 3e-14, apart from the signs at zero (F-16C1-01) |
| Clopper–Pearson against 45-digit sums | 160 cases: greatest difference 6e-15; D2's 0.9998%, 1.30% and 0.66% reproduced |
| `k*` against my own union search | 700 adversarial instances, `n` 7 to 12 (shared, dominated, zero-cost): no mismatch; 212 engine-limited cases all `unknown`; slowest infeasibility proof at `n = 12`: 4.6 s |
| Generator, 12 master seeds | held-out category minimum 16; 39.8 / 30.1 / 30.1% languages; 14 to 56 days; 10 to 40 facts; identical under four hash seeds |
| Facts against distractors | position, role and value order show no giveaway; a fixed guess without memory scores about 20 to 24% |
| Isolation, three roles | direct read, symlink, hard link, rename, listing, `/proc` and truncation all denied. `stat` (size) and `chmod` on oracle files succeed |
| Command line | `compare`, `kstar`, `kstar-sample`, `plant-audit` and `check-freeze` run |

**Not covered:** Unix-socket and local-service routes out of the restricted process (my sandbox blocks sockets); PostgreSQL reading files on a worker's behalf; the code of §§6.7 to 6.9 and §10.7 beyond reading it and its tests; native-speaker judgment of the Chinese; any real product, model, judge or human review.

**Searched variants:** F-16C1-01's cases come from the two random searches over synthetic score sets that it describes. No study ran and no parameter was selected.

**Recorded tensions with D2 §10 and §9:** I searched `workplans/` and `history/` by text. The D2 1.7 independent review leaves "actual episode independence" and "the applicability of the binomial sampling model" unverified; F-16C1-05 bears on both. SC-I16C1-01 is dispositioned in the proposed evidence 1.72, which is not accepted. I did not reach GitHub issues or private discussions.

## Files reviewed (SHA-256)

| File | SHA-256 |
| --- | --- |
| `tools/study/analysis.py` | `680ec60a077447c13dad1be4a2bc40e8b3b03d3fd32a50c94bfc17be15a50255` |
| `tools/study/isolation.py` | `25a6a227fcbf779ea568fbf0ef5ee993f9e4973bda26a7b8520e4aea11d00cb5` |
| `tools/study/kstar.py` | `acf474237a0ad3f904af7a5c1eec90bfbe5844e622cc15fd6840ab7679bb29c2` |
| `tools/study/__main__.py` | `ffc074d892c07aa4c985e8f343e60f27a697af73c0ef11942150b0b029477ad2` |
| `tools/study/mutants.py` | `62434560cb6fda3de76cc050c5c34ac9b7e050f8e43ecf829c5f6611fa715b3d` |
| `tools/study/mutants_result.md` | `22730376a0fc97b1381ef0d4cb27ad1bae2dafd4691fbc780cffa81de329eeb7` |
| `tools/study/plant.py` | `e1db150ef26722d4c626f9b940681a552787162e5e175175a85d074b365bb759` |
| `tools/study/qualification.py` | `6f3295ac4259b16dc3da2898a0106daf108369d4d27f7cda8ba827bf7decdfed` |
| `tools/study/README.md` | `e21f2a99d15e0697872bc67f3a2e023ee23807157fa3d9b5740eaabafedddb72` |
| `tools/study/records.py` | `125637f5911ad31fb83a2700c31027f353e9aa8ea84cf165f933c073bbdb32f3` |
| `tools/study/reports.py` | `59d7fa864e6df46c7bbe2e09a36044efb8f873543ecece54ef59dff1c935917e` |
| `tests/test_study_analysis.py` | `3fe10cd5d9971dcde26907a728c919cbfcbedcd12653873d370a217beaaffefd` |
| `tests/test_study_kstar.py` | `7f7dc756693b051724d132a3eeeddff3ec9dabed45881a701f9d49a54e1c7c7d` |
| `tests/test_study_plant.py` | `8178a2c4b89647e4509a277c7dbc96372ebefe843755d2c4f613a75b7643ce12` |
| `tests/test_study_qualification.py` | `caf20e79d7810c3d6231d38f4cd752b6b9456310deed34f8c23f7c9a3f2dd009` |
| `tests/test_study_reports.py` | `7a5422d4fb78fcb06153e911b2c8fad8e0dff540dfe67d85d9db873f794b0574` |
