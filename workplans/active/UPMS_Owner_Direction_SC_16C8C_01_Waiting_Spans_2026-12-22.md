# UPMS owner direction · SC-16C8C-01, how search reports text that is not indexed yet

22 December 2026 · SSDP 7.2.1 · Product owner direction, recorded by Claude (AI, Opus 5.6)

## Direction

The question put to the product owner was: how should search report text that isn't indexed yet, "Short list plus totals" or "Totals only"? The owner answered **"Short list plus totals"** on 22 December 2026.

As it was put to them: each answer gives the exact number waiting and the age of the oldest. It names pieces only up to a fixed limit, and says when the list is cut. The owner was told that this needs a small specification revision, an outside review and their ratification before any code changes.

## What it settles, and what it does not

- It settles the direction of the open D4 question SC-16C8C-01. It narrows D-205 A6 ("the answer names it") where many spans wait.
- It does not ratify any text. The wording, the limit of 10 names, the newest-first order and the separate count for excluded spans are Claude's proposals in D4 candidate 0.80 and evidence candidate 1.82.
- It permits no code change yet. The test of SC-16C8C-01 stays an expected failure until the text is ratified and the code follows it.

## Known state

D4 0.79 and evidence 1.81 are not ratified. Owner question set 29 (4 December 2026) asked for it and has no recorded answer. Candidates 0.80 and 1.82 build on them, so ratifying 0.80 and 1.82 would also ratify what 0.78 to 0.79 and 1.80 to 1.81 changed. The accepted texts remain D4 0.77 and evidence 1.79 (D-208).
