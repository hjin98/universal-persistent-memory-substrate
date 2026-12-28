# Increment 16c, piece S90: the study tools follow evidence 1.90

27 December 2026 · SSDP 7.2.1 (no `protocol_version` in the task) · D4 · Written by Claude (AI, Opus 5.6)

**Status:** for outside review. The author cannot accept this work. No study was run or frozen.

## Result

`tools/study` now follows D4 0.86, evidence 1.90 and profile 0.60 (D-242). The generator is `f-plant/5`, the shortcut check `shortcuts/4`, the tools' own version `study/5`. **No generator can be used for a qualifying study yet:** one unchanged rule, on phrasings, is still unmet.

## Two points first

1. **The brief names the wrong source.** It credits the changes of §6.6 to Amendment 7 (D-222). That record changes only case T145. The §6.6 rules came with evidence 1.80 and 1.81 (SC-I16C1-R4, SC-078-01) and are in force through D-209 and now D-242. The rules are the same, so the work did not change.
2. **A limit of the shortcut check, for the owner of the evidence.** §6.6 says the programs "are scored by whole questions". Four of the seven deciding categories ask two-part questions. In two of them the parts are the first and the valid entry, and a program that picks one statement cannot get both right. In the other two it must be right on two subjects. So a shortcut that works on one part can stay far below 75%. In a draw of 100 episodes the five answering programs completed 1 of 365 attempts there (73 questions, 5 programs). I did not change the rule.

## The two editions, rule by rule

I compared all of §§6 and 7 of 1.79 and 1.90, and the places that they cite.

| Rule in 1.90 | Before | Now |
| --- | --- | --- |
| §6.6: "every category draws its fields from the same list, independently of whether the answer is present" | Each category had its own fields | Every question asks for a column, pilot or full rollout. All categories draw it from this one list |
| §6.6: in the absence category every question is absent; elsewhere 30%, independently | One half everywhere | As the text says |
| §6.6: "The shares that result are reported, and the draw stands" | Under 10% blocked a pass | `compare` gives the share per category. It decides nothing |
| §6.6: an answer counts "when its values are right, whatever it cites" | The citation had to match too | Values only |
| §6.6: always-absent on every question, the others on questions with an answer | All on every question | As the text says |
| §6.6: two exemptions, both in the absence category | One | Both |
| §6.6: the check draws its own episodes, in steps of 100, until each cell has 20; every draw is kept | The caller gave the episodes | The check draws, stops on the counts, and keeps each draw. The freeze refuses a check that used a study seed |
| §§6.1, 6.2: citations of D2 1.18 instead of 1.11 | The code already used 1.18 | No change |
| §7: how Amendment 6's cases count | Not a rule for these programs | No change |
| D4 R-10 (cited by W-28): "the applicable non-replica row" | A protection that could not be checked (`unknown`) was refused with an error | Recorded as `unclaimed` |

T145 and fixture F-MULTI also changed. These programs do not use them. §§6.3 to 6.5 and 6.7 to 6.10 are word for word the same.

**Unchanged rules that the README named as unmet**

- **Exposure: repaired, under a reading.** The added paragraphs did not name the subject. Each now does. I count only paragraphs that name it. In 100 episodes, 133 of 205 questions reached twice the budget, at 300 and at 4,000 tokens. The paragraphs still repeat 12 sentences (six per language).
- **Phrasing: not repaired.** The text wants "at least 30 phrasings per language" for each kind of statement, "checked by a person". That is a new bank of about 450 sentences and a person's check. The kind of a statement can still be read from two or three source labels.

## Other changes

- **Absence questions** use any kind of fact that another category asks about. Before, they always used blockers, so a blocker would now have pointed to "absent".
- **Supplementary episodes** (for the rate qualification) use the same generator now and need a context budget. Before, they used `f-plant/3`, which no check refused. Generating them as held-out data is refused, like the other purposes.
- **`f-plant/3`** stays as a test fixture. Its output is byte for byte the same. It could be deleted with its tests in a later step.
- **A rare crash.** Bench generation stopped when a target shared a word with every form of its query. This hit 7 targets in 500 episodes of `f-plant/4`, and 2 with the new texts. The cause was one mixed sentence ending in "the team". It now says "everyone". 1,500 episodes then ran without a case.
- Removed: the split scores by verdict and the 10% floor, which served only the old rules.

## Choices of mine, not ratified

- A "field" is the column that a question asks for. With only two columns the list is short, and **each category still keeps its own kind of fact**. A reviewer may want fields such as "handoff owner" shared by all categories. Then scope isolation, team coordination and multilingual questions would no longer differ from each other.
- The words "first entry" and "valid entry". I first used "current entry" and changed it, since one source label also says "current".
- The seeds of the check are its first seed plus 0, 1, 2 and so on.

## Checks

| Run | Result |
| --- | --- |
| Study tests and `test_increment16c8c` | 122 pass |
| Planted faults of `tools/study/mutants.py` | 173 of 173 killed; 107 of 107 unchanged controls pass |
| `tests/review_mutants.py --check-anchors` | 4,460 definitions, 0 invalid |

25 planted faults are new (`s90_…`). They are in `tools/study/mutants.py`, not in `tests/review_mutants.py`, because the brief limits this piece to the study files. An earlier full run killed 169 of 173: three named a test that I had renamed, and one ended with an error in the busy run. All four were killed afterwards and in the final run. The planted sentence "the team" was checked by hand.

## Open

- A new phrase bank, then a person's audit of the generator.
- **The shortcut check has not been run on `f-plant/5`.** It needs about 500 to 700 episodes (60 simulated runs of the counts: 500 to 800). Every version's scores must be kept (§6.6), so this is due before a freeze.
- The simulator for the planning, the baselines and the replay harness, as before.

## Disclosures

**Material findings:** the wrong source in the brief; the limit of the whole-question scoring; the unmet phrasing rule; the refused `unknown` protection; the rare crash. No statistical rule was changed. Materiality: each can change whether a study is valid or can run.

**Realized results:** synthetic generator output only. I scored the six programs on 100 development episodes at a budget of 300. The best was "latest mention" with 30 of 59 in the three one-part categories that decide; by construction one third is expected, since the approved statement is equally often second, third or fourth. The cells are far below 20 questions, so this decides nothing. This draw was scored three times: before and after the last change named below, and once more to confirm. Not examined: the full check, larger budgets for the programs, how natural the texts read, any product, model, judge or person.

**Variants:** four forms of the `f-plant/5` texts, all by me: the first; "valid" for "current"; "everyone" for "the team"; and follow-up paragraphs that count the note, after I saw that the proposal was always the longest text. Reasons: a shared word, a crash, and a length cue. None was chosen for a higher or lower study result. All data was synthetic development data; nothing was held out. Earlier versions are in the older diagnostics.

**Tensions with accepted D1/D2 texts:** I searched the active workplans, archive and history of both trees for D2 1.18, §§9.1, 10.6 and 10.8, §6.6 and the finding numbers. Found: SC-D205-R3-01 (Astra, OpenAI AI, on the comparative method; recorded as answered by D-208); F-D207-R3-01 (Astra, editorial, open); the D2 1.7 review's limits on independence and the binomial model (Codex, OpenAI AI; recorded as unverified); SC-I16C1-R4 (Claude, Anthropic AI) and SC-078-01 (Astra), both on evidence §6.6 and answered by 1.80 and 1.81. The search was by words, and I did not read every hit. Not reached: GitHub issues and private discussions.

## Files

| File | SHA-256 |
| --- | --- |
| `tools/study/README.md` | `8d849487d91e34f500c6fa955b5af049c908ef11c45c994f9256334ee7563cab` |
| `tools/study/__main__.py` | `695b5d601237a6d26882537bded4189c806fe8bccf19278bc44e776b4b15f59a` |
| `tools/study/analysis.py` | `d618c9e6c2ffc4d0149e7fc3b0707438682c9823dcfa659575f005f379d8962a` |
| `tools/study/diagnostics.py` | `c524054da6a72bcd3ee0dc3217459cc1fc035a32eb62faef35ad5d5e4709f2a9` |
| `tools/study/mutants.py` | `93d9cafaf84c98314ac0a13d7c7db19bff1dea7dc0e3d38dac9bd82db41dffbb` |
| `tools/study/mutants_result.md` | `d79bd5f4677bbe5ad422f05e6878797a38efb4adf8fe6709b719e6fe315f6a82` |
| `tools/study/phrases/mixed.txt` | `fea46e8eca524288bed275843b7d8e1cb8e18892f1c043e2754fee6f5687f99f` |
| `tools/study/plant.py` | `be38cc6d0b3f9c175ff5f2a9d6c997c505108217920eadfb70e805428fb3eb8f` |
| `tools/study/qualification.py` | `89dca7e7581e458031ca1fecbe528560b197b948963f54b581f95ba63c524a9a` |
| `tools/study/records.py` | `da4eb2ee43e67ad5204d788ea6856f06570d543f05dbcbc99f5d5993df5f52cf` |
| `tests/test_study_analysis.py` | `493fdd4921bdbfc503a37a09af3bda936464823c2ea01b46282bf2242444d7c4` |
| `tests/test_study_plant.py` | `750eaf99b265aa5e449c774d0d7cec7f725f0bbe022692b57e5d091ef337d398` |
| `tests/test_study_qualification.py` | `224b3aa5aeaeb4c5856fd4cd78efe6ea6dfbd85d67cf3ef3bc81cbc315ebdf29` |
