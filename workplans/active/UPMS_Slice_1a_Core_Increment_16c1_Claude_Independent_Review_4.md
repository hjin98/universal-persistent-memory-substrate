# UPMS Slice 1a-core, increment 16c-1 (study machinery): independent review, round four

**Reviewer:** Claude Opus 5.5 (Anthropic). **Author of the code:** GPT-6.2 Sol (OpenAI). **Governing protocol:** SSDP 7.2.1. This is a review record; it accepts nothing.

**Subject:** commit `de1700c` on `upms-increment-16c-study`, changes to `7a5b024`. **Authority (D-208):** D2 1.18 §10.8, evidence 1.79 §§6.1, 6.5, 6.6, 6.10, bench plan 1.10 §§3 to 5.

## Verdict: NO-PASS

**The paired test and the gate logic are right.** My own implementation of §10.8 agrees with the code in every case. Two things block: a qualifying `pass` can be obtained without real prerequisites or a real draw, and the corpus meets two text rules of §6.6 in letter only while the README says they are met. The second can be closed without rewriting the corpus now (see R4-02).

## Blocking findings

### F-16C1-R4-01 (High). A qualifying `pass` needs neither real prerequisites nor a generated roster
`tools/study/qualification.py:272` (`_freeze_prerequisites`), `register_comparison`; `analysis.py:141`

**Reproduction (`forge.py`):**
1. Six prerequisite digests of `000…0` are accepted. The records they name are never opened, so a failed validation or shortcut check is accepted too.
2. A hand-written `oracle.json` with 200 invented episodes registers. `compare` then returns `pass`, `qualification_allowed: true`. The repository's own test passes this way ("fixture tokenizer").
3. An `assessment.json` placed beforehand turns null results into `pass`. Computed, the same results are `inconclusive`.

The README leaves custody to a trusted operator. That covers forgery, but not an honest mistake, such as naming the record of a failed check.
**Breaks:** evidence §6.5, "After §6.6's validation"; §6.6, results "read against the frozen episode and question roster".
**Smallest repair:** take the prerequisite records as files; check each digest, and that the validation and shortcut records say `passes` for this method, generator and level. Regenerate the 200 episodes from the bound seed (about a second) and compare digests. Recompute an existing assessment and refuse any difference.

### F-16C1-R4-02 (Medium). Two corpus rules are met in letter only
`phrasebank.py:9` (`RECORDS`), `23` (`DETAILS`); `plant.py:251` (`_long_context`)

1. **Phrasings.** §6.6 asks for "at least 30 phrasings per language" for each kind of statement, with "no sentence … reserved for one kind". The 30 sentences are neutral covers shared by all kinds. The kind is told only by two or three reserved labels: "the handoff we approved", "the current release ledger", "the accepted update" ("通过的交接单", "现行发布簿", "采纳的更新"). A word-count classifier finds the approved statement in **2,535 of 2,554** cases. A keyword rule using these labels and the bracketed field tag scores **1.00 in all eight categories**.
2. **Exposure.** Captured text naming the subject must be "at least twice the declared context budget, so a system cannot answer by returning all of it". The generator appends filler: 12 distinct sentences, 3,984 times in 200 episodes, none of which names the subject. Counting whole records, 67% of questions qualify (budget 300). Counting only the paragraphs that name the subject, **0%** do (median 313 tokens; at budget 4,000, 324 tokens). A system that returns passages still returns all of it.

**Consequence:** every system can reach the ceiling, so a study would be inconclusive or decided by noise.
**Smallest repair now:** state both as unmet in the README, and have `prepare_comparison` refuse `f-plant/4`. The corpus work then belongs to the next generator version, before any freeze.

## Proposed challenge to evidence 1.79 §6.6 (for its owner)

**SC-I16C1-R4 (proposed): the shortcut check cannot fail for answering programs.** Fields must be asked as often when the answer is absent as when it is present, so about half of all questions are absent. A program that always answers therefore cannot exceed about 50%, and the ceiling is 75%.

**Measured (`adapted4.py`):** I made the approved value always the latest statement, a total recency leak. The check still **passes**: `latest_mention` reaches 63% at most, and always-absent reaches 58%. `name_lookup` and `fixed_guess` score 0 by construction: both cite the first statement, which is almost never the keyed evidence.
**Proposed text:** apply the ceiling to questions whose answer is present, and report absent questions apart. Until then, a passing check shows little.

## Answers to the coordinator's priorities

**1. §10.8.** Implemented exactly. I wrote it from the text with separate stake code and 40-digit logarithms: 260 sequences, 0 differences in decisions or stakes, largest difference in `max log K` 1.3 × 10⁻¹³. The cases cover ties, margins 0, 5, 20 and −3 points, three attempt levels and nine sequences in which both tests reject. Stakes use earlier units only. Units follow the registered draw order. Attempt levels are checked exactly against the schedule.

**2. §6.6 gate.** Correct in every case I ran (`gate4.py`):

| Case (200 conversations) | Result |
| --- | --- |
| UPMS clearly better / clearly worse / equal | pass / fail / inconclusive |
| Clearly better, 60 points worse in one category | fail |
| Clearly better, 10 points worse in one category | inconclusive |
| B2 runs on every episode of one category | B2 gates that category |
| B2 runs on part of a category | reported, does not gate |
| One category with 24 conversations | inconclusive |

Validation (b) at 50 conversations and 20 points, 20,000 samples each: rejection bounds 0.99%, 1.47% and 1.52%, below 2.5%. A test that always rejects fails the validation, as required.

**3. Generator.** Draws are independent and do not depend on cohort size. Fields are asked both ways (47 to 55% absent per category). My earlier heuristics, unchanged, as whole questions:

| Category | Keyword, transcript | Keyword, captures | Nearest value | Sol's best answering shortcut |
| --- | ---: | ---: | ---: | ---: |
| update and correction | 0.00 | 0.09 | 0.00 | 0.00 |
| temporal reasoning | 0.00 | 0.12 | 0.00 | 0.00 |
| scope isolation | 0.18 | 0.32 | 0.13 | 0.19 |
| continuation | 0.05 | 0.13 | 0.03 | 0.01 |
| absence and abstention | 0.13 | 0.37 | 0.11 | 0.20 |
| team coordination | 0.13 | 0.34 | 0.10 | 0.23 |
| cold-start orientation | 0.05 | 0.12 | 0.06 | 0.03 |
| multilingual | 0.14 | 0.29 | 0.09 | 0.22 |

Sol's column is the highest language cell. These low figures reflect changed wording, not resistance (R4-02).
**Naturalness:** readable but formulaic, and it needs the human audit. English: "I had the options still on the table open while writing this". Chinese: "我拿手上的笔记和还待查证的同事说法里的这行对过了". Mixed sentences often join badly: "我从the accepted update里把 line 拉出来了".
**Disclosure:** one generator variant and earlier versions are disclosed; I found no undisclosed one.

**4. The 10% absence floor.** Sol's reading is truthful: nothing is redrawn, and a shortfall blocks a pass. A shortfall is practically impossible, about 10⁻⁸ per category at 200 conversations, since each question is absent with probability one half. **No text change is needed.** A category below 30 conversations has probability 0.02% (0.2% over eight), and the text already makes it inconclusive.

## Recorded limits (not blocking)

- **Absence category.** About half of its questions have an answer, so roughly 25 of its 50 test abstention. §6.1 names 30 for "absence and abstention", and §6.6 exempts always-absent there, as if all were absent. The equal-frequency rule pulls the other way. The owner of evidence should say which is meant.
- For corrections and renames, the trial and proposal statements carry the same field tag as the first sheet ("first-sheet limit"). Only the source label separates them; the human audit should look there.
- `planning` takes simulated cohorts from its caller; no simulator exists yet, as the README says.
- The bench (§6.10) was read against bench plan §5, not attacked.

## What I ran, and what I did not cover

Scratch programs are in `.dev/wip/i16c/review16c1r4/`, with the pinned Python at `nice -n 19`. Sol's suite: 103 of 103 pass. **I did not complete the mutation sweep** (two runs hit my time limit on the busy machine), so 141 of 141 remains Sol's claim. Not covered: `kstar.py`, `isolation.py` and `reports.py`, unchanged; the full 20,000-sample validation at 200 conversations; live replay, products, models and judges; native-speaker judgment.

**Variants:** my earlier heuristics and classifier unchanged, one adapted rule, one altered generator, one altered test (always rejects), eight gate cases. Nothing selected; synthetic data only.

**Recorded tensions with D1/D2:** I relied on round one's search of `workplans/` and `history/`, and read D2 1.18 §10.8 and evidence 1.79. Found: SC-D205-R3-01 (answered by D-208), and the D2 1.7 review's unverified episode independence and binomial applicability. Not reached: GitHub issues, private discussions, and reviews of the D-207 package.

## Changed files reviewed (SHA-256)

| File | SHA-256 |
| --- | --- |
| `tests/test_study_analysis.py` | `e62e110945940a421ede288bf8675eea958d38ed8a1b85a14d4c892eb01b464e` |
| `tests/test_study_plant.py` | `09d5bbcf280610913b1c16f86a3446e1fa21845582bd7eb981bf249eef41f945` |
| `tests/test_study_qualification.py` | `f7dd550d4bf436dd90fa777871bb6d933017063c5eed4426786b58f809187d5f` |
| `tools/study/README.md` | `c8e8900a6670809caa2475ca13cfaaa2ff375a86fe85c7e2f7a003150476bc5e` |
| `tools/study/__main__.py` | `d717ff994289f8477e7dc257a9b02e36ba1c2be3e5fd8b67b543975ac7ca56d3` |
| `tools/study/analysis.py` | `a33399cfea96161f4aac4fcd76c4cbaadeb215a449f5eb108ae44434fa67ca95` |
| `tools/study/diagnostics.py` | `71ef07fb54f6c8a88af50c39457706007ee0c204a441e2649f4d1e8de73f85f6` |
| `tools/study/generator_diagnostics_r4.md` | `79ce5b3dc43de9f62cf1def2e3aec461646b8f947d0579d2e1946b307085c0f8` |
| `tools/study/mutants.py` | `1156634a0448af971be752eb403de21c907812fb0bb3f76ea323450b3396f6ef` |
| `tools/study/mutants_result.md` | `443b26baab7aa9d2197b13a46bedb154f51c96b33e9893b8552c0378066c3436` |
| `tools/study/phrasebank.py` | `cd28263a61908e31bab136de4c51537f013c4e5fff1f980fedb687be38d65c4f` |
| `tools/study/phrases/en.txt` | `f614f11742795ea4b64bc4628a5686714385ef780a031a94e4f805a89dc96147` |
| `tools/study/phrases/mixed.txt` | `6a079a059bed80b928b9bf8a05cd7259b962781bed3f121d13919715c1faec17` |
| `tools/study/phrases/zh.txt` | `4b50eb1103da6840b6a2d00e591d208191b652ad5efb23c5356627a65423535f` |
| `tools/study/plant.py` | `8f0cdeb54bdad5abd5f640d4ea9d15bc1e09108e9f1fd91784b5d1812fc12d5a` |
| `tools/study/qualification.py` | `84198584cd0788d88781bf408ee10c12263d2706be00be0cc79ba771f6f460a4` |
| `tools/study/records.py` | `907543f91fb4964b3ea765cc8c63d566904fbb81b7db8ca571a3bcca8f316dfe` |
