# UPMS Slice 1a-core, increment 16c-1 (study machinery): independent review, round three

**Reviewer:** Claude Opus 5.5 (Anthropic), 3 December 2026. **Author of the code:** GPT-6.2 Sol (OpenAI). **Governing protocol:** SSDP 7.2.1. This is a review record; it accepts nothing.

**Subject:** commit `ef8cf15` on `upms-increment-16c-study`, repairs to `e77019a`. **Bar, from the brief:** is the code sound as *development* machinery? Proposed evidence 1.76 §6.6 leaves the interval method open and bars any freeze. A corpus weakness that the redesign will own, and that the README states truthfully, is a recorded limit, not a blocker.

## Verdict: NO-PASS, on three small repairs

`compare` could not be made to report a qualifying result, and the corpus no longer favors UPMS or a baseline. Three Medium findings remain: one documented command always fails, the README omits measured corpus limits, and one bench rule has regressed. Each repair is a few lines, and the coordinator can check it with the test named below; no further review round is needed for them. No SERIOUS CHALLENGE beyond the recorded SC-D205-R3-01.

## Findings

### F-16C1-R3-01 (Medium). The comparative corpus cannot be generated from the command line
`tools/study/__main__.py:62`; `plant.py:491`

`generate` with `purpose: "comparative"` asks for 0 held-out episodes and at least 10 per category. The generator refuses that as "held-out category minimum infeasible", every time. `register-comparison` accepts only such a corpus, so the documented path to `compare` is closed. The tests build it through the library with a minimum of 0.
**Breaks:** README, "A comparative packet uses `purpose: "comparative"` for the fixed 100-development-episode cohort".
**Repair:** pass a minimum of 0. **Check:** run `generate`, `register-comparison`, `submit-comparison` and `compare` from the command line in one test.

### F-16C1-R3-02 (Medium). The README does not state what still gives the answer away
`tools/study/plant.py:161-187`; `README.md`; `generator_diagnostics_r2.md`

Sol's report says the diagnostics do not test an always-abstain answer or the reviewer's classifier. The README does not, and the diagnostics report no cell above a ceiling. Measured now:

1. Every approved statement ends with one fixed sentence ("That's the entry we agreed to use." / "后续以这条为准。"), and no other statement does. The word-count classifier picks the planted fact in **2,486 of 2,486** cases.
2. The six fields used for absent questions are asked **only** when the answer is absent (566 of 566 absent parts, 0 of 2,405 present ones).
3. A keyword rule using those two facts scores **1.00 in all eight categories**, on captures and on the transcript alike.
4. "Always answer *not recorded*" scores 1.00 in the absence category.

**Repair:** state these four results in the README as limits owed to the redesign. No corpus change is asked for in this round. **Check:** the four statements are there.

### F-16C1-R3-03 (Medium). Bench paraphrase queries now share words with their target record
`plant.py:209-225, 329`

The new locator sentence puts each subject's description into its captured records, and paraphrase queries use that description. **3,551 of 5,057** paraphrases share a content word with the target record (0 of 4,943 in round two). The README says the locator is "outside the planted answer span", which is true, but the lexical route searches the whole record.
**Why now:** evidence 1.76 still lets the bench's development selection run, and this would flatter lexical configurations.
**Breaks:** bench plan §3, queries "that share no content word with their answer (to exercise the similarity route)".
**Repair:** in bench mode, leave the locator out of the target record. **Check:** count shared words against the whole record.

## Round-two findings

| Finding | Disposition | Evidence |
| --- | --- | --- |
| R2-01 uncaptured words | **Closed** | 3,682 parts: every subject and field phrase occurs in the captures and the transcript. Plain lexical retrieval finds the evidence in its top four equally often in both (1.00 described, 0.945 named), so neither side gains |
| R2-02 ceilings | Closed for detection; limits are R3-02 | With the approved value always last, 114 cells now exceed a ceiling (3 before) |
| R2-03 absence | Closed, with a limit (R3-02, items 2 and 4) | Varied fields with captured near misses; constant differences are `inconclusive` |
| R2-04 late roster | Closed for development use | Registration precedes results. A generator record written afterwards to match chosen episodes is still accepted, and labelled development; the README states this custody limit |
| R2-05 command label | Closed | Corrections are recall; the sampled correction and deletion commands have the right exact targets |
| R2-06 seed | Closed | Short seeds are refused; actual entropy is the producer's duty, as stated |
| R2-07 nonsense statements | Closed | Competing statements are written per kind and read sensibly in all three languages |

## My earlier heuristics, unchanged, beside Sol's

| Category | Keyword, transcript (mine) | Keyword, captures (mine) | Keyword (Sol) | Nearest value (mine / Sol) | Adapted keyword rule (mine) |
| --- | ---: | ---: | ---: | ---: | ---: |
| update and correction | 0.00 | 0.04 | 0.65 | 0.00 / 0.18 | 1.00 |
| temporal reasoning | 0.00 | 0.03 | 0.66 | 0.00 / 0.18 | 1.00 |
| scope isolation | 0.44 | 0.27 | 0.38 | 0.12 / 0.11 | 1.00 |
| continuation | 0.18 | 0.08 | 0.40 | 0.03 / 0.11 | 1.00 |
| absence and abstention | 0.15 | 0.60 | 0.00 | 0.00 / 0.00 | 1.00 |
| team coordination | 0.41 | 0.25 | 0.44 | 0.11 / 0.11 | 1.00 |
| cold-start orientation | 0.18 | 0.09 | 0.41 | 0.01 / 0.13 | 1.00 |
| multilingual | 0.38 | 0.25 | 0.38 | 0.14 / 0.12 | 1.00 |

Mine score whole questions and Sol's score parts, so the figures differ most where questions have two parts. Sol's keyword figure is the same for captures and transcript. My unchanged rule scores low because the wording it looks for was replaced, not because the corpus resists such rules: the adapted rule (R3-02, item 3) was written after reading the new templates.

## Can `compare` report a qualifying result?

Not by any input I tried. The label `result_kind: development`, `qualification_allowed: false` and the open issue were always present.

- **Refused:** settings claiming qualification (four forms); a registration edited to clear the issue, change its use or mark the roster held-out; held-out result rows.
- **Ignored:** extra "qualifying" fields in settings, registration or rows. Text placed in a result row is echoed back inside `items`, but never at the top level.
- The top-level `status` can still be `pass`. A quotation that drops the neighbouring fields would mislead; a value such as `development_pass` would be safer (suggestion).
- The command line refuses held-out generation. The library can still generate it in memory, as documented. `check-freeze` returns `valid: true` for a record not marked as development; that is a field check, not an authorization.

## What I ran, and what I did not cover

Scratch programs are in `.dev/wip/i16c/review16c1/r3/`, using the pinned Python at `nice -n 19`. Sol's suite: 94 of 94 pass; 123 of 123 mutants killed. BCa against exact arithmetic: 400 samples, no difference above 3e-14. `k*`: 700 instances, no mismatch. A missing result for a full baseline is `inconclusive`. Legitimate episodes voided by the leak check: 0 of 400 comparative and 0 of 60 supplementary.

**Not covered:** live replay, scopes and IPC; real products, models and judges; native-speaker judgment of the Chinese; `reports.py`, unchanged.

**Searched variants:** three earlier heuristics and the classifier, unchanged, plus one adapted keyword rule and one retrieval check; nothing was selected. All data are synthetic development data.

**Recorded tensions:** SC-D205-R3-01 (open, the interval method), and the D2 1.7 review's unverified episode independence and binomial applicability. Sources: round one's search of `workplans/` and `history/`, and evidence 1.76 §§6.6 and 6.10. GitHub issues and private discussions were not reached.

## Files reviewed (SHA-256)

| File | SHA-256 |
| --- | --- |
| `tools/study/analysis.py` | `02e2c2a7e4f74fe943441e016e4dca07eca8641c16aafc23b88c2841a68672bb` |
| `tools/study/diagnostics.py` | `521c51ae73998e293ce2d5a51d1410e188a7a843e3d0879e07c84c27c6ebe565` |
| `tools/study/generator_diagnostics.md` | `265daa60baf19ef91b18a2c109083b99a952766fa49739afebafef489e3b6c12` |
| `tools/study/generator_diagnostics_r2.md` | `205fc1f2e566e3378443c68262d6a2306b0029e3963832b2e95eb0b24a0fe5c6` |
| `tools/study/isolation.py` | `69f029374a79e3cda815ae915e0323109f3499fd67adcab0ca690b799b2c3a73` |
| `tools/study/kstar.py` | `7cf328ef9e7e770b47fe6f545248960718abf97115c9fa02a596d4be0e2d649c` |
| `tools/study/__main__.py` | `1ab166aa829d3c8ef07a1f32e6bb440eda4e1bd7bd6c15b2b58b1805f0272215` |
| `tools/study/mutants.py` | `cb8056b467dc836959d1d41f0063dac844d4b668ccdd18d011dfd0cdae54ffa0` |
| `tools/study/mutants_result.md` | `9a607af3b4f656431b2a73f0c15c3c2078a4073a5c86cde11a1152dc5901a89e` |
| `tools/study/plant.py` | `6a525362e876f66e8f172f6edbef5f213e5e358cab8bb26386ae7a0fed00db2e` |
| `tools/study/qualification.py` | `5cda49af55711e48141e54e1865b48c6fed058200244b0515e9ca10b205e9849` |
| `tools/study/README.md` | `6156919403f9f48b7e7c936bed028003d090ad0e0f05305a0734641f50cdc5ff` |
| `tools/study/records.py` | `f65739613abb608ef694c7b6a521b40bc78dd64c9d6f86199be643c6b42526ca` |
| `tools/study/reports.py` | `59d7fa864e6df46c7bbe2e09a36044efb8f873543ecece54ef59dff1c935917e` |
| `tests/test_study_analysis.py` | `e1d15e303fa74c3227fa18f5fb43e74bc7d0d1027deaf5c856755c8ab83e527c` |
| `tests/test_study_kstar.py` | `0af671d07b70e1fee83146fd92cc8da08d1ebc684362089feb2ae2e7ac69b866` |
| `tests/test_study_plant.py` | `ea5d54cd263e2c7e894eef8829b4a2cb348ef94bee3e103c7690ac43242748f2` |
| `tests/test_study_qualification.py` | `7b6ed81fef8a85807034211c5a81f4650d73d1e8cd39771d6e72c9c5ad6c68ba` |
| `tests/test_study_reports.py` | `7a5422d4fb78fcb06153e911b2c8fad8e0dff540dfe67d85d9db873f794b0574` |
