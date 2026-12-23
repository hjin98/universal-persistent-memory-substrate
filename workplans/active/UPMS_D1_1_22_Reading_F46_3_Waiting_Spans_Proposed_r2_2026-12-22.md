# UPMS D1 1.22 · proposed reading of F-46.3 for spans that wait to be processed, r2

22 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6). Proposed. It binds only if the product owner accepts it. Revision r2 answers F-081-01 of `UPMS_D4_0_81_Evidence_1_83_Independent_2_Sol_Review.md`: two arguments are corrected and the scope is stated.

It reads `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md`, SHA-256 `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26`.

## The clause

D1 1.22 F-46 item 3: "Known losses (truncation, skipped parts, **unprocessed spans**, quantization on a similarity route, summarization in a hub, an exhausted budget) are listed."

## The question

F-080-01 of `UPMS_D4_0_80_Evidence_1_82_Independent_Sol_Review.md`: does "listed" ask for every unprocessed span by its identity, or for the loss by its kind and size? The two make different contracts, and only D1's owner can choose.

## Proposed reading

For unprocessed spans, F-46.3 is met when the answer states, for each scope and each kind of missing processing, the exact number of spans the reader may know to exist, or that the number is unknown. Naming each span is not required. An answer that names only some of them says how many it names and of how many.

## Why

- The clause lists kinds of loss. For several of them, such as truncation, quantization or an exhausted budget, there are no single items to list: the answer states the kind and its extent.
- Definition 16.5 asks coverage to state "what is unprocessed", "with its counting unit (spans, records, payloads or sources) and reasons". That is a count with a unit and a reason.
- F-46.1 stays in force: the limitation is stated, and is never turned into "none found".
- Naming every span inside one bounded page made `search` stop answering when a few hundred spans waited (SC-16C8C-01).
- F-49 asks that the reader is told what matters for the use at hand, in proportion.

## What speaks against it

- Skipped parts, in the same clause, are single items, and Definition 16.5 asks the answer to state what was skipped.
- Every span could be named without breaking `search`, for example in a separate read with pages of its own. Nobody has designed that.
- The clause's second sentence sets known losses apart from losses that "cannot be listed without an independent oracle". That can suggest that known losses are listed one by one.
- D-205 A6 said of newly saved text that "the answer names it". The owner has since narrowed this ("Short list plus totals", 22 December 2026), without being asked about D1.

## Scope

The reading covers only unprocessed spans. It does not touch the other losses in the clause, the duty to state every material limitation (F-46.1), or the rule that hidden records are never counted (F-46.2).

## Effect

No word of D1 1.22 changes. If the owner refuses the reading, D4 0.82 cannot be ratified as it stands: either every span is named again, or F-46.3 is revised first. The next revision of D1 should state the accepted reading in the clause.
