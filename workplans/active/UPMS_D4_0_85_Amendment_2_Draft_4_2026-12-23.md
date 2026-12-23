# D4 0.85 · Amendment 2, draft 4: a checkpoint that is larger than its share of the page

23 December 2026 · SSDP 7.2.1 · D4 · Written by Claude (AI, Opus 5.6), with most of the wording of points 1 to 4 taken from Codex's second and third reviews · **PROPOSED, not ratified.** It needs the owner's ratification. It replaces drafts 1 to 3 (`UPMS_D4_0_85_Amendment_2_2026-12-23.md` and the files `…_Draft_2_…` and `…_Draft_3_…`). Their reviews are `UPMS_D4_0_85_Amendment_2_Sol_Review_2026-12-23.md` and the files `…_Sol_Review_2_…` and `…_Sol_Review_3_…`.

**Changes:**
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (SHA-256 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`), §10.8;
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), rows X21, CM-6 and C-10.8-1.

Both are in force by D-209, with Amendment 1 (D-210), which does not touch these rows.

## Why

F-CTF-03, a SERIOUS CHALLENGE raised by Codex. In `get_context` the hub and the task's latest checkpoint fill 25% of the page and the search hits 75%, and each side may use what the other leaves. The text does not say what happens when the checkpoint alone is larger than 25% and there are enough hits for the other 75%. Under a strict reading a large checkpoint would never be shown while there are many hits. The checkpoint is what a session needs first when it continues a task.

## Text

**1. §10.8, the operation row `get_context`.** Replace its first sentence ("The L0 hub and the task's latest checkpoint fill 25% … (Layers, below).") by:

> After allowing for the page's fixed content within the §10.10 bound, the L0 hub and checkpoint have 25% of the room for rows and retrieval has 75%, at either layer. Either part may use room the other leaves, subject to the checkpoint rule below.

**2. §10.8, after the paragraph that begins "Layers are ordered".** Insert:

> **The checkpoint rule of `get_context`.** On page one of a task continuation, the latest eligible checkpoint selected under §12.2 comes before other rows. Keep a leading checkpoint whole in its projected form when it fits by itself. An unavailable checkpoint payload is shown as a marked locator. An `excerpt` projection beyond its own limits keeps the headings and marks the text omitted. If the checkpoint takes more than the 25%, retrieval has the rest of that page, and other hub lines are added there only when no hit in the current retrieval window is waiting. At `excerpt`, a hit may use a shorter exact excerpt to fit. The smallest form at either layer is the complete `get_context` `index` item for that hit, including its citations and qualifications. An `excerpt` page may carry that item and still serves `excerpt`. If the checkpoint and the first hit in its smallest form do not fit together, serve the whole projected checkpoint by itself if it fits within the current bound. If the leading checkpoint does not fit by itself, use §10.10 recovery without serving a hit ahead of it. When there is no leading checkpoint, and on later pages, the ordinary split applies. A line or hit that fits no page, and rows that changed between pages, follow §§10.9 and 10.10.

**3. §10.8, the layer table, row `get_context`, column `excerpt`.** Replace "retrieval hits as excerpts, each span with its surrounding text" by:

> retrieval hits as excerpts with surrounding text where available, subject to the per-hit fit rule below

**4. Evidence 1.89.**
- **X21,** expected result: replace "The 25%/75% split with unused share reused" and, in the same cell, "the split applies to the response's content bound (D4 §10.10) at either layer, and the retrieval-only hits appear in the retrieval share at both layers, as `index` items and as excerpts" by "The hub and checkpoint have 25% of the room for rows and retrieval has 75%, with reuse and checkpoint priority as specified in §10.8; the retrieval-only hits appear in both layers in the forms allowed by §10.8". The summary of row C-10.8-1 becomes the first half of that sentence.
- **X21,** added setup: "At each layer, use a checkpoint over its quarter, one other hub line and two retrieval-only hits. At a fixed bound the first page has room for the checkpoint and one hit. The other hub line and second hit fit together on page two." Added result: "Page one returns the whole projected checkpoint before the first hit and leaves the other hub line pending. In one successful walk at that bound over an unchanged projection, page two returns the other hub line and second hit, and no row repeats." Added mutants: "the checkpoint left out, cut or placed after a hit; the other hub line served while a hit waits".
- **CM-6,** expected result: replace "`get_context`'s result at each layer contains its hub, checkpoint and retrieval components (with a fixture whose retrieval hits occur in neither of the others)" by "At each layer, a fixture whose hub, eligible checkpoint and retrieval-only hits fit on one page returns all three. Under a tighter bound, components may be deferred as specified in §§10.8–10.10." Added setup: "Request `excerpt` with a bound that holds the whole projected checkpoint and one complete `index` hit, but is too small for any longer exact excerpt of that hit." Added result: "When only the complete `index` item for a hit fits on an `excerpt` page, the item is served in that form and the envelope reports `excerpt`."

## Changes from draft 3

| Finding | Answer |
| --- | --- |
| F-A2-10, CM-6 asks for all three components on every page | Taken, in the reviewer's words (CM-6 in point 4). |
| F-A2-11, a `max_content` smaller than the checkpoint alone | Taken, in the reviewer's words (point 2). |

The third review found that F-A2-06 to -09 were carried over rightly from the second.

## Effect

- **Product:** none intended.
- **Tests:** the fixed case `test_X21_oversized_checkpoint_first_and_whole`, written by Codex, with four mutants, and the CM-6 case `test_CM6_context_serves_whole_index_hit_at_excerpt`, also by Codex, with two.
- **Upstream:** core 6.34 states the 25%/75% split for assembled mode, which this slice does not serve; its text is not changed.
- **Schema, limits:** unchanged. Material realized record: no field is added or removed. Inspectability surfaces: none.

## What would reopen it

Evidence that large checkpoints push out hits that a session needed.
