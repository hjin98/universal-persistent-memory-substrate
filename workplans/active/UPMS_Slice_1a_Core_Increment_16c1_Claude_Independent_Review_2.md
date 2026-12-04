# UPMS Slice 1a-core, increment 16c-1 (study machinery): independent review, round two

**Reviewer:** Claude Opus 5.5 (Anthropic), 3 December 2026. **Author of the code:** GPT-6.2 Sol (OpenAI). **Governing protocol:** SSDP 7.2.1. This is a review record; it accepts nothing.

**Subject:** commit `e77019a` on `upms-increment-16c-study`, repairs to `eee9807`. **Authority:** as in round one (evidence 1.71, D2 1.14, bench plan 1.2). Evidence 1.74 §6.6 is a proposal and is read only where the brief names it. Round one: `UPMS_Slice_1a_Core_Increment_16c1_Claude_Independent_Review.md`.

## Verdict: NO-PASS

The statistics, `k*`, freeze, retention, isolation and leak repairs hold under my own scenarios. The rewritten corpus does not: **it now handicaps UPMS.** About half of the question parts describe their subject in words that appear only in dialogue UPMS never captures. One High, four Medium and two Low findings are new. Of the 18 earlier findings, 14 are closed, three are partly closed, and F-08 is out of scope this round.

**SERIOUS CHALLENGE to authority:** none to accepted text. One warning for proposed evidence 1.74: F-16C1-R2-03.

## New findings

### High

#### F-16C1-R2-01. Questions describe their subject in words UPMS never receives
`tools/study/plant.py:153-175` (cues and descriptions), `192-213`, `217-232`

A captured statement says "Orchard sync". The question may instead say "the fruit rows team's replication". That description occurs only in the neighbouring dialogue turn, which has `capture_event: null`.

- **Measured:** **49%** of parts (2,930 of 5,984) describe the subject. Of 9,604 subject descriptions, **none** occurs in captured text. B1 and B2 read the dialogue, so they get the link between description and name. UPMS and B0 must guess it. The profile binds MCP-only capture (D-141), so UPMS does not see those turns.
- **Guessing is sometimes ambiguous:** for 9.6% of described parts, the episode also holds the same workstream at a near-synonym site ("waterside", "quayside", "brookside"; "conifer", "evergreen lot").
- **Effect:** one keyword rule (below) scores 98 to 100% in seven of eight categories with the dialogue. With captures only it scores 36 to 58% in seven (100% in the absence category). In simulation, UPMS and B1 have the same ability (0.90), but UPMS gets 0.70 on described subjects: the gate returns **`fail` in 39 of 40** studies (27 of 40 at 0.80).
- **Breaks:** §6.6, "over the same corpus"; the round's rule, "no systematic advantage for any system".
- **Repair:** state each description used in a question in a *captured* statement about that subject, on another day. Test that every phrase a question relies on occurs both in the captures and in the transcript.

### Medium

#### F-16C1-R2-02. The stated ceilings do not detect the shortcuts that remain
`tools/study/diagnostics.py:18, 43-65`

1. **Five of eight categories cannot fail them.** One passage must hold every value, but four categories ask two-part questions whose values lie in different passages. The absence category has a 100% ceiling. In the other three, describing half the subjects dilutes every score.
2. **A planted leak is barely seen.** I made the approved value always the latest statement. At 2,000 episodes, 3 of 128 cells exceed a ceiling (highest 78.8%), and Sol's test suite still passes.
3. **Two heuristics Sol did not measure** (2,000 fresh episodes, written before scoring, each part answered separately):

| Category | Keyword rule, transcript | Keyword rule, captures only | Nearest value (en / zh / mixed) |
| --- | --- | --- | --- |
| update and correction | 1.00 | 0.57 | 0.63 / 0.33 / 0.04 |
| temporal reasoning | 0.99 | 0.53 | 0.62 / **0.84** / 0.26 |
| scope isolation | 0.99 | 0.58 | **0.87** / **0.90** / 0.38 |
| continuation | 0.99 | 0.36 | 0.22 / 0.00 / 0.01 |
| absence and abstention | 1.00 | 1.00 | 0.00 / 0.00 / 0.00 |
| team coordination | 0.99 | 0.58 | **0.88** / 0.70 / 0.35 |
| cold-start orientation | 0.98 | 0.36 | **0.87** / 0.00 / 0.04 |
| multilingual | 0.70 | 0.40 | **0.87** / **0.88** / 0.51 |

The keyword rule takes the latest statement naming the subject that has a word such as "signed", "confirmed" or "正式" and no hedge, or the first statement when the question says "first sheet". The second takes the value nearest to the question's words. Bold cells exceed Sol's 0.75 ceiling. I wrote both after reading the templates, so they are strong attacks, not naive ones.

The cause is that each kind of approved statement has **one** fixed sentence per language. A word-count classifier trained on development episodes picked the planted fact out of its four statements in **2,292 of 2,292** held-out cases. All statements naming the asked subject come to 109 to 503 tokens (median 212), and a whole transcript to 2,500 to 11,600 (median 6,400). A baseline that returns everything naming the subject therefore has the answer.

- **Were the ceilings fixed before the final measurement?** Yes, on the retained evidence: the 17:55 record of the first variant already carries them, and the final batch used fresh seeds. The scorer was changed later, but the counts above ceiling did not move. They were fixed for heuristics chosen by the author, however, so they bound little.
- **Breaks:** the round-one brief, "must not give the answer away by form"; §6.6's distractors as competitors.
- **Repair:** give approved statements many phrasings that share their words with proposals and trials (negation, reported speech, "we nearly signed"). Score parts separately, report named and described questions apart, and add these two heuristics.

#### F-16C1-R2-03. The absence category is one fixed question, and blocks the gate under evidence 1.74
`plant.py:244`

Every absence question asks for a "weekend backup owner" ("周末备份负责人"), which no episode ever mentions. "Always answer *not recorded*" scores 100% there, so able systems tie on every episode.
**What depends on F-08:** today's code gives that tie the interval [0, 0], which meets the margin. Under 1.74's rule, the upper end for `n` equal episodes is 19.5% at 17, 13.7% at 25 and 10.9% at 32, so the category can never be shown (it needs `n ≥ 72`) and **every study is inconclusive**. The proposed rule also jumps: 17 zeros give 19.5%, but 16 zeros and one win of a third, which keeps the ordinary interval, give an upper end of 0.0.
**Related, for 1.74's false-pass simulation:** a category with a true 6-point regression concentrated in rare full losses was shown in 25%, 14% and 8% of samples at `n` = 17, 25 and 32.
**Repair:** ask varied absent questions, each with a near-miss in memory (proposed but never decided; recorded for another subject). Apply the worst-case bound to nearly constant samples as well, or combine it with the interval.

#### F-16C1-R2-04. A roster written after the results is accepted
`analysis.py:119-160`; `qualification.py:175`

`compare` checks the results against a freeze record supplied in the same packet, with a digest supplied in the same packet.
**Scenario (`old_cli.py`):** 100 episodes as run are `inconclusive`. A different 100, chosen from 130 after seeing results, with a roster and digest written to match, **pass** from the command line. Dropping UPMS's all-wrong questions and rewriting the roster also gives `pass`.
**Refused correctly:** a dropped question or changed seed against the original freeze, and a 60-episode roster (command line only; the function accepts 30).
**Breaks:** §6.5, "Before the first qualification attempt, one record names…"; §6.6, "preregistered".
**Repair:** as `Lineage` does, write the freeze and roster once into an exclusive directory before any result exists. Build the roster there from the generator's output, bind its digest, and let `compare` read it from there.

#### F-16C1-R2-05. Correction questions are labelled as commands but ask for recall
`plant.py:35, 217-240`

`update_and_correction` carries the class `mutating_command`, yet asks "What limit did the first sheet list?". No command is issued, so the class has no reachable target and no refusal to count.
**Breaks:** §6.2, "`mutating_command` for deletions and corrections"; D2 §10.6, "counted mutating commands".
**Repair:** class these questions as recall, and generate commands (with their exact target in the private key) for qualification only.

### Low

#### F-16C1-R2-06. The public `project` field reveals a small generator seed
`plant.py:395, 416`

It is a digest of the master seed. I recovered seed 31337 from one public episode in 0.07 s, which regenerates every key.
**Breaks:** §6.3, seeds are "oracle-only material".
**Repair:** use random names for projects, and require a master seed of at least 128 random bits.

#### F-16C1-R2-07. Some statements make no sense for their kind
`plant.py:97-131`

The proposal and trial sentences are shared by all nine kinds: "The sandbox run for Cedar scheduler used Ravi"; "My vote for Cedar gateway is a restore drill" (a blocker); "Rail 报表 的小陈是测试组写的". Four stock handoff sentences per language repeat through each episode.
I read about a dozen episodes across the three languages and found no wrong key. A program check of 2,400 episodes found every present value in the transcript and in its own span.
**Repair:** write the competing statements per kind.

## Disposition of round one

| Finding | Disposition | Evidence |
| --- | --- | --- |
| 01 zero endpoint | Closed | 400 samples: no sign error; my three former passes are `inconclusive` |
| 02 partial baseline | Closed | Same data: B0 and B1 gate, upper end 0.33, `inconclusive` |
| 03 unanswerable key | Closed | 5,822 present parts: every value is in the transcript (but see R2-01) |
| 04 no discrimination | **Partly closed** | Real competitors now exist; R2-02 remains |
| 05 independence | Closed, with a condition | Seeds are separate and 555 units enrol. Facts differ only by a project label that is in no text: 98% of held-out episodes still share a visible (kind, subject, value). Each episode needs its own memory scope in the harness |
| 06 absence | **Partly closed** | All absent now, but see R2-03 |
| 07 unbound analysis | **Partly closed** | R2-04 |
| 08 constant samples | Out of scope | R2-03 depends on it |
| 09 ties | Closed | Symmetric: [−0.0625, 0.0625] both ways |
| 10 answer text in `k*` | Closed | Charge refused; seven parts give 7 |
| 11 size floor | Closed, with a limit | Overlap gives 2. Ranges cut inside a word can still exceed the whole record's cost (11 tokens against 6), so the certified margin must cover that |
| 12 leak detector | Closed | All 22 of my earlier forms found; 0 of 600 legitimate episodes voided. A three-piece split is missed, as documented |
| 13 freeze values | Closed | Every empty nested value is refused |
| 14 lost attempts | Closed | Malformed input consumes the attempt; adapter errors are kept |
| 15 bench rules | Closed | 40.4% structured; 0 of 4,943 paraphrases share a word of four or more Latin letters |
| 16 tests | Closed | All 15 survivors are now killed. New survivors: "approved value always last" (R2-02) and repeated question identifiers across roster episodes |
| 17 custody | Closed | Run directory and corpus refused. `public=None` still lets a caller grant an answer worker the corpus |
| 18 audit sheet | Closed | 102 items in one 119 kB reading sheet |

## Does the gate behave sensibly at the planned sizes?

Yes in direction; it has little power for moderate gains. 40 simulated studies per row use the generator's real held-out category mix: 100 episodes, three repetitions, and question difficulty shared across systems (logit spread 1.0, plus 0.5 per system). B2 does not apply.

| True completion (UPMS / B1 / B0) | Pass | Inconclusive | Fail |
| --- | ---: | ---: | ---: |
| .90 / .60 / .50 | 39 | 1 | 0 |
| .85 / .70 / .60 | 10 | 30 | 0 |
| .80 / .70 / .65 | 0 | 40 | 0 |
| .80 / .75 / .70 | 0 | 40 | 0 |
| .80 / .80 / .80 | 0 | 39 | 1 |
| .65 / .80 / .70 | 0 | 0 | 40 |
| .90 / .55 / .50, but 6 points worse than B1 in one category | 0 | 40 | 0 |

A true 15-point advantage passes one time in four, because all eight categories must each exclude a 5-point regression with 17 to 32 questions. The owner should know this before the freeze.

## What I ran, and what I did not cover

Scratch programs are in `.dev/wip/i16c/review16c1/r2/`, using the pinned Python at `nice -n 19`. Sol's suite: 88 of 88 pass; 108 of 108 mutants killed. `k*` against my own search: 700 instances, no mismatch. Generator: held-out category minimum 17; languages 40 / 29 / 31%; ranges 14 to 56 days and 10 to 40 facts.

**Not covered:** live IPC and PostgreSQL routes out of the restricted process; real products, models and judges; native-speaker judgment of the Chinese; `reports.py`, unchanged this round.

**Searched variants:** four heuristic scorers and ten simulation settings, each run once as reported; nothing was selected. All data are synthetic and for this review only.

**Recorded tensions:** round one's search stands (the D2 1.7 review leaves episode independence and the binomial model unverified; F-05 bears on it). This round I also read evidence 1.74 §6.6 and the profile's D-141. GitHub issues and private discussions were not reached.

## Files reviewed (SHA-256)

| File | SHA-256 |
| --- | --- |
| `tools/study/analysis.py` | `fbc8083927ccdd248625209a62a031815474691701372e1246421159a95e3e9e` |
| `tools/study/diagnostics.py` | `b48783bfa570f6e4d6797d095590943497d0e845cb87ad850cabc01e7dd46ef1` |
| `tools/study/generator_diagnostics.md` | `265daa60baf19ef91b18a2c109083b99a952766fa49739afebafef489e3b6c12` |
| `tools/study/isolation.py` | `dd323995b2b73a5b43d025985026ed50e41a9c48cb5f77f3681076590d7bb6a3` |
| `tools/study/kstar.py` | `498bcc025333f3cb7d9dcb37ac4a76a608981394682f56752946361572539a2b` |
| `tools/study/__main__.py` | `2395f00ec341daa42717123d52ba05715099acf061f4e828449a15e662a8af95` |
| `tools/study/mutants.py` | `84ab36414861bbe1abe12c9ffb786119ba23ae7b3159c6b98fb0888455828d2e` |
| `tools/study/mutants_result.md` | `3c09f23a2c0325ca9337bc51c046daa1b278e010cb03870a0cf326a4b333e30f` |
| `tools/study/plant.py` | `83d3393b55de94be8d8879180a51df649f181f4b2f23c87fa0166b98377a0690` |
| `tools/study/qualification.py` | `cf8cb677ac95a176bef95b4ca8e76a6d60ac127bcadd4efa76dce78893912eee` |
| `tools/study/README.md` | `c970f884b649ce8a6b9971098fc1fdff574a4c199ec82194a0db47731258b3f4` |
| `tools/study/records.py` | `0040db1491422cbca14f8dc59cf301efc066647d20d1576905d2b04f6b65b8e7` |
| `tools/study/reports.py` | `59d7fa864e6df46c7bbe2e09a36044efb8f873543ecece54ef59dff1c935917e` |
| `tests/test_study_analysis.py` | `9c3d4fa9b52ddbfa9525714cc056c22521927da8eb4a4702ef47b2dcbbaad772` |
| `tests/test_study_kstar.py` | `e395f89f1d26d55b2a6aeb092c468d4dcebd272958f04fb57190c01964d74034` |
| `tests/test_study_plant.py` | `da419ec332bf40ea6545ff997c159509ff7abfe38596da83f6899a1924a15314` |
| `tests/test_study_qualification.py` | `7b6ed81fef8a85807034211c5a81f4650d73d1e8cd39771d6e72c9c5ad6c68ba` |
| `tests/test_study_reports.py` | `7a5422d4fb78fcb06153e911b2c8fad8e0dff540dfe67d85d9db873f794b0574` |
