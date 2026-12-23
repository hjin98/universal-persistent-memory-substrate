# D4 0.85 · Amendment 2: a checkpoint that is larger than its share of the page

23 December 2026 · SSDP 7.2.1 · D4 · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified.** It needs an outside review and the owner's ratification.

**Changes:**
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (SHA-256 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`), §10.8, row `get_context`;
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), row X21.

Both are in force by D-209, with Amendment 1 (D-210). Amendment 1 does not touch these rows. Everything else stays.

## Why

F-CTF-03, a SERIOUS CHALLENGE raised by Codex. In `get_context` the hub and the task's latest checkpoint fill 25% of the page and the search hits 75%, and each side may use what the other leaves. The text does not say what happens when the checkpoint alone is larger than 25% and there are enough hits for the other 75%. Under a strict reading the checkpoint would then have to give way, and a large checkpoint would never be shown while there are many hits. The checkpoint is what a session needs first when it continues a task.

## Text

**1. §10.8, row `get_context`.** After "at whichever layer is served (Layers, below)." insert:

> The task's latest checkpoint is served whole, in the form of the layer served, as the first line of the first page. If it alone takes more than the 25%, it takes the rest from retrieval's share: retrieval then has what remains of that page, and no other hub line is served on it unless retrieval has no hit left to place there. If the checkpoint and the smallest form of the first hit do not fit on one page together, the checkpoint has the page alone and the hits follow on the next.

**2. Evidence 1.89, row X21.** Add to the setup: "a checkpoint that alone takes more than 25% of the bound, with more hits than the rest of the page holds". Add to the expected result: "that checkpoint whole and first, no other hub line on its page, hits in the rest of the page, and the remaining hub lines and hits on later pages, each once". Add to the mutants: "the checkpoint left out, cut or placed after a hit; other hub lines served beyond the 25% while hits wait".

## Effect

- **Product:** none intended. This writes down what `overview.py` has done since increment 11e.
- **Tests:** one fixed case for the checkpoint that is larger than its share. Until now X21 met this case only by chance.
- **Upstream:** core 6.34 states the 25%/75% split for assembled mode, which this slice does not serve; its text is not changed.
- **Schema, limits:** unchanged. Material realized record: no field is added or removed. Inspectability surfaces: none.

## What would reopen it

Evidence that large checkpoints push out hits that a session needed.
