# Amendment 25, draft 2 · Claude review 2

26 December 2026 · Claude (AI, Opus 5.6) · SSDP 7.2.1 · Subject `affe68ac553f37814c874fda7be092577e6e073e80a93ab0648c89cf67beb7ed`. Accepts nothing.

**Text A: PASS with limits. Text B: PASS. Owner part: NO-PASS, one sentence. Whole: NO-PASS.**

## Review 1

F-A25-02 to -06 are answered. -07 is not fully: see -09. -01 is answered, not taken:

**F-A25-01 · limit.** Codex is right: an `excerpt` token was refused at `index`, but served with another `max_content`. My rule asks approval where only `index` fits. Shorter, covering both, for `get_overview` and `get_context`:

> On a later page that fits the class: if the allowance holds it in the call's layer, offer `{call: repeat_without_max_content, estimated_content_ref: ⟨this page⟩}`; the caller repeats its call with its own token. If the allowance holds it only at `index`, offer the R-40 restart at `index` without `max_content`, its estimate null if unknown. Otherwise offer escalation for this page.

It cannot cycle: `index` has no lower layer. It changes R-40, C-10.3-22 and Q3-9(g).

## Can the restart repeat without end?

Not by the text: each offer relaxes one of two bounds and keeps it, so at most two offers have an unknown price.

**F-A25-08 · limit · test dropped.** Draft 1 followed the continuations back; without that, a program that forgets the relaxed bound passes. Add to Q3-9(q): “Follow the offered continuations to the blocked page: served or escalated, after at most two unknown offers.”

## Text B against today's code

Probed on L0, L1 and context, with small limits and injected cutoffs:

- **Commit limit:** last complete projection with pages. A matching later page was served; a changed one got `incomplete`.
- **Checks, time:** compact rows, no continuation; later pages got `incomplete`.
- **All:** page and lines stale and partial, no read time or current token, the start named on the first page.
- **Release:** after one new commit the commit-limit page was rebuilt and served.

This agrees with core §10.5.3, T56, Amendment 12 §12.2 and W-63(e). The explanation errs once: commit-limit views do not “skip further projection” at release. With a new commit before every release, the first page ended as `release_unavailable`; no cap did that.

## For the owner

**F-A25-09 · must · untrue.** “A no keeps guessed prices and avoidable approvals” implies that a yes ends such approvals. Draft 2 still asks for 1,563 where a 782 repeat needs nobody. Replace with:

> You may still be asked where repeating the request without its size limit would do. A no keeps guessed prices.

**F-A25-10 · limit · who is affected.** Replace “It may stay short on every retry.” with:

> An agent without a saved checkpoint may get only a few entries on every try once the memory is large, as in a test with 4,000 old changes. That is so today.

The rest is fair.

## Limits

Quoted old texts match. Text A: reasoning only. Not run: contexts with hits, hidden work at real size, a cutoff during the release check.
