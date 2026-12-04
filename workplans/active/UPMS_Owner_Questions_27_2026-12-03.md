# UPMS owner questions, set 27: how the study decides pass or fail

**3 December 2026.** Written by Claude (Opus 5.5), under D-147. Nothing here is decided.

**When it matters.** The retrieval benchmark's confirmation (increment 17), and adoption and the study after it (18 to 20), are suspended until this is settled (SC-D205-R3-01). Building the product does not wait for it.

## The problem

The study must show two things about UPMS against the other memory systems:
1. **It helps:** it completes more tasks than the main alternative (transcript search).
2. **It does not hurt:** it is at most 5 points worse where it is worse.

The accepted rule checks the second one in each of eight categories. With about 10 to 25 conversations per category that cannot be shown: a rare, large loss may not appear in the sample. The statistics used could then pass a real loss.

**A statistically valid test exists.** It is correct at any sample size and for any pattern of wins and losses (a betting test for bounded averages). On the examples that broke the old method, it wrongly passed at most 0.5% of the time. But it needs more conversations.

## The question: which rule, and how many conversations?

Chance that the study passes, if UPMS really is better by the amount shown:

| Rule | Held-out conversations | UPMS 5 points better | 10 better | 15 better |
| --- | --- | --- | --- | --- |
| **A. Today's:** at most 5 points worse in every category | 100 (planned) | 0% | 0% | 0% |
| | 300 | 1% | 10% | 79% |
| | 600 | 6% | 76% | 100% |
| **B. Recommended:** at most 5 points worse **overall**, and at most 20 in any category | 100 (planned) | 1% | 12% | 36% |
| | **200** | 14% | **79%** | **99%** |
| | 300 | 29% | 97% | 100% |
| **C.** At most 5 points worse overall; categories only reported | 100 (planned) | 7% | 43% | 86% |
| | 200 | 15% | 81% | 100% |

**Recommendation: B with 200 held-out conversations.** The architecture asks for the 5-point limit; checking it in every category was added in the evidence text. B keeps the strict limit overall, and still catches a serious loss in any one category.

**What 200 costs:** about 2,400 answers to produce and judge (200 conversations, four systems, three runs each), twice the planned study. 300 would make a 10-point advantage almost certain to show.

**What no size here can do:** show an advantage of only 5 points. That needs about 900 conversations.

## If you choose

I write the method into D2 and the evidence specification, Astra reviews it, and you ratify it. The study's conversations are redesigned at the same time, since the reviews found that a fixed closing sentence gives the answers away. The benchmark gets the same test, with your margins for it.

## What the numbers assume

They are a planning calculation, not results:
- the alternative completes 70% of tasks;
- each conversation covers one to three categories;
- one alternative is compared, and every further one lowers the chances a little;
- the difficulty of a conversation affects both systems.

Real values come from the development runs, and the size is checked again before the freeze.

**Record.** Scripts `.dev/wip/stats/power.py` (`3f507e0d0ac51b23…`) and `joint.py` (`f21a7d935995bdbd…`), untracked, run once each on 3 December 2026 with fixed seeds. I compared three rules and five sizes, and one test method; I tried no others. The test is the betting method of Waudby-Smith and Ramdas for means of bounded observations, named from memory and not checked against the paper. Claude (AI) wrote and ran all of it, and nobody has reviewed it.
