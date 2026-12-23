# UPMS D1 1.22 · proposed reading of F-46.3 for spans that wait to be processed

22 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6). Proposed. It binds only if the product owner accepts it.

## The clause

D1 1.22 F-46 item 3: "Known losses (truncation, skipped parts, **unprocessed spans**, quantization on a similarity route, summarization in a hub, an exhausted budget) are listed."

## The question

F-080-01 of `UPMS_D4_0_80_Evidence_1_82_Independent_Sol_Review.md`: does "listed" ask for every unprocessed span by its identity, or for the loss by its kind and size? The two make different contracts, and only D1's owner can choose.

## Proposed reading

For unprocessed spans, F-46.3 is met when the answer states, for each scope and each kind of missing processing, the exact number of spans the reader may know to exist, or that the number is unknown. Naming each span is not required. An answer that names only some of them says how many it names and of how many.

## Why

- The clause lists kinds of loss. For its other members, such as truncation, skipped parts, quantization or an exhausted budget, a list of single losses makes no sense, and the answer states the kind and its extent.
- Definition 16.5 asks coverage to state "what is unprocessed", "with its counting unit (spans, records, payloads or sources) and reasons". That is a count with a unit and a reason.
- F-46.1 stays in force: the limitation is stated, and is never turned into "none found".
- The other reading makes `search` stop answering when a few hundred spans wait (SC-16C8C-01), so the reader learns less.

## What speaks against it

- The clause's second sentence sets known losses apart from losses that "cannot be listed without an independent oracle". That can suggest that known losses are listed one by one.
- D-205 A6 said of newly saved text that "the answer names it". The owner has since narrowed this ("Short list plus totals", 22 December 2026), without being asked about D1.

## Effect

No word of D1 1.22 changes. If the owner refuses the reading, D4 0.81 cannot be ratified as it stands: either every span is named again, or F-46.3 is revised first. The next revision of D1 should state the accepted reading in the clause.
