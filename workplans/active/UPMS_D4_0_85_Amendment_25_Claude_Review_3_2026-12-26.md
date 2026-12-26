# Amendment 25, draft 3 · Claude review 3

26 December 2026 · Claude (AI, Opus 5.6) · SSDP 7.2.1 · Subject `0597e15d3531c162c86b2d59280925d1b737f607b256ddc8f5b9667e7b53ae5d`. Accepts nothing.

**Text A: PASS with limits. Text B: PASS. Owner part: PASS with a limit. Whole: PASS for the owner's decision.** F-A25-01 and -08 to -10 are answered.

## Text A

I modeled the rule (`scratch/a25-review/model_a25_draft3.py`): both layers, sizes 1 to 6, known and unknown first page, zero limits, notice charges.

- Every page not served got exactly one outcome: repeat, restart, escalation for the pending or first page, or `page_over_limits`.
- No repeat was refused for a size known when offered. It is judged after the notice, which alone can turn a repeat into an approval.
- An unknown price is offered at most once.

Each replaced sentence stands once. R-40, R-41, C-10.3-22, Q3-9(g) and the zero-`max_content` bullet then agree.

**F-A25-11 · limit · approval for a page already sent.** If the blocked page fits at `index` but a known first page does not, the owner pays for the first page again. The approval could buy the blocked page. Replace “for the measured pending page if short there, or the measured first page otherwise” with:

> for the pending page, also if only a known first page is short

In Q3-9(q), “escalate for it” becomes “escalate for the pending page”.

**F-A25-12 · limit · following the repeat.** Q3-9(k) follows offers “verbatim, its arguments not repaired by the case”; a repeat has no arguments. Add: “A repeat is followed by sending the same request without `max_content`.” I-214 in `src/upms/README.md` still says a recovery starts at the first page; correct it too.

## Text B

Unchanged in meaning. The release sentence is true; preserving cap refusals at the last attempt is still work for the code.

## For the owner

True and fair. **F-A25-13 · limit · wording.** The main cost of a no is missing. Replace the last three sentences of A with:

> Sometimes it must start over with shorter entries and pay for earlier pages and the warnings again. You are asked if the allowance falls short. With a no, agents are still sent back to the start, prices can be too low, and you are asked where a repeat would do.

## Limits

No database test this time; the new rule is not built.
