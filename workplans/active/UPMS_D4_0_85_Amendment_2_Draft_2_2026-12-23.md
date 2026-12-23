# D4 0.85 · Amendment 2, draft 2: a checkpoint that is larger than its share of the page

23 December 2026 · SSDP 7.2.1 · D4 · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified.** It needs an outside review and the owner's ratification. It replaces `UPMS_D4_0_85_Amendment_2_2026-12-23.md` (draft 1), which got a NO-PASS in `UPMS_D4_0_85_Amendment_2_Sol_Review_2026-12-23.md`.

**Changes:**
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (SHA-256 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`), §10.8, row `get_context`;
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), row X21.

Both are in force by D-209, with Amendment 1 (D-210). Amendment 1 does not touch these rows. Everything else stays.

## Why

F-CTF-03, a SERIOUS CHALLENGE raised by Codex. In `get_context` the hub and the task's latest checkpoint fill 25% of the page and the search hits 75%, and each side may use what the other leaves. The text does not say what happens when the checkpoint alone is larger than 25% and there are enough hits for the other 75%. Under a strict reading a large checkpoint would never be shown while there are many hits. The checkpoint is what a session needs first when it continues a task.

## Text

**1. §10.8, row `get_context`.** After "at whichever layer is served (Layers, below)." insert:

> The shares are shares of the room for rows: the content bound less the page's fixed fields. The first page begins with the task's latest checkpoint as one line, in the form that the layer serves; a checkpoint whose text is unavailable or over the projection's own limits is a line that says so. No hit displaces, shortens or precedes this line. If it takes more than the 25%, retrieval has the rest of that page, and other hub lines are added there only when none of the hits found so far is waiting. A hit may be shortened, at either layer, down to the excerpt of its `index` item. If the checkpoint and the first hit so shortened do not fit together, the page carries the checkpoint without a hit. Later pages use the ordinary split. A line or hit that fits no page, and rows that changed between pages, follow §§10.9 and 10.10.

**2. Evidence 1.89, row X21.** Add to the setup: "a checkpoint that alone takes more than 25% of the room for rows, with more hits than the rest of the page holds". Add to the expected result: "that checkpoint first and whole in the form of its layer, no other hub line on its page while a hit waits, hits in the rest of the page; in one walk over unchanged records, the remaining hub lines and hits follow on later pages, each once". Add to the mutants: "the checkpoint left out, cut or placed after a hit; other hub lines served beyond the 25% while hits wait".

## Changes from draft 1

| Finding | Answer |
| --- | --- |
| F-A2-01, a promise that cannot hold when the checkpoint fits no page | Taken. The checkpoint has priority over hits, not over the bound. §10.10 owns the recovery, and the text now points to it. An unavailable or omitted text is named. |
| F-A2-02, later pages and changed rows | Taken. The rule is for the first page. Later pages use the ordinary split, and §10.9 owns changed rows. "Each once" is for one walk over unchanged records. |
| F-A2-03, share of what; "no hit left"; the smallest hit | Taken. The share is of the room for rows. "No hit left" is about the hits found so far. The smallest hit is the excerpt of its `index` item. |
| F-A2-04, the product against draft 1 | The product stays. Draft 2 states what it does. |
| F-A2-05, the bound of the older X21 test | It is right under this text. The case where hits wait is checked by the new fixed test. |

## Effect

- **Product:** none intended. This writes down what `overview.py` has done since increment 11e.
- **Tests:** the fixed case `test_X21_oversized_checkpoint_first_and_whole`, written by Codex, with four mutants.
- **Upstream:** core 6.34 states the 25%/75% split for assembled mode, which this slice does not serve; its text is not changed.
- **Schema, limits:** unchanged. Material realized record: no field is added or removed. Inspectability surfaces: none.

## What would reopen it

Evidence that large checkpoints push out hits that a session needed.
