# Amendment 25, draft 1 · Claude review 1

26 December 2026 · Claude (AI, Opus 5.6) · SSDP 7.2.1 · Subject `c36aefcec2ad430ae18672b40ec3272c3962b30abcb32097181211f2fa7e356b`. Accepts nothing.

**Text A: PASS with limits. Text B: NO-PASS. Owner part: NO-PASS. Whole: NO-PASS.**

## Observed

Synthetic stores, today's code, real 0.2 s clock unless said, busy host. Probes: `scratch/a25-review/`.

- **No checkpoint, 4,000 old readable changes, none waiting:** L0, L1 and context cut on both tries; not at 2,000. With time held, 11,000 was cut by the check cap. Each cut page still showed the obligation.
- **1,001 readable commits waiting:** the last complete projection, 13 rows with pages. Catch-up took 10 s.
- **Source walk, `max_content` 60, allowance 900:** today asks the owner for 1,563. The same call and token without `max_content` was served for 782, without approval.

## Text A

By reasoning, the offer ends: after one restart only class or allowance can stop the pending page, each with its exit.

**F-A25-01 · limit · shorter rule.** The token does not bind `max_content`, so the caller can repeat its call. The draft keeps the needless approval above and meets R-40's reopening condition (restarts exhausting allowances) without naming it. Preferred for `get_overview` and `get_context`, replacing both paragraphs:

> On a later page, if the allowance cannot hold the pending page in the call's layer, offer escalation for that page. Otherwise offer `{call: repeat_without_max_content, estimated_content_ref: ⟨this page⟩}`. The caller repeats its call with its own token; the envelope carries none.

This changes R-40, C-10.3-22 and Q3-9(g), and asks approval where a smaller layer might do.

**F-A25-02 · limit · scope.** The new text drops “for every operation” and “positive or not”. Begin: “For every operation and any remaining allowance, positive or not, after the checks above …”. The bullet “A zero `max_content`” must name the exception.

**F-A25-03 · limit · Q3-9(q)** names cases without outcomes. Add: “Short allowance, also only after the notice → escalation for the measured page; unreadable coverage → `coverage_unavailable`; oversized row → `page_over_limits`; `index` at the class limit → no unknown offer. Fail a lower bound given as the price.”

## Text B

**Demanded.** Core Amendment 1 §5 lets hidden work change “the generic incomplete result only through the elapsed or internal work limit”. It wants equal views at the same readable stopping point, not limits that look alike. Annex T167 also accepts differing status. Only Amendment 16's “same public outcome” can be read so, and its own T56 wants all pages at 1,001.

Hidden work reaches the check and time caps, never the commit cap. A caller sees reply time and, after catch-up, the readable commits.

| Form | Leak left | Loss |
|---|---|---|
| (a) draft | After catch-up the agent counts under 1,001 new changes: checks or time ended it | All rows, hits and later pages; lastingly in the 4,000 case |
| (b) marks and refusal equal | The same, at once | None against today |
| (c) up to eight compact rows, null counts | A new record is missing at the commit cap, present at the others | After an import: other rows, pages, hits |

None separates hidden work from a busy host. (a) gains only when over 1,000 readable commits wait. **Recommended: (b).**

**F-A25-04 · must · no rows.** Retrying does not help the 4,000 case. Withdraw all of Text B's changes. Replace only “Use the same public outcome for all caps.” with:

> Every cap gives the same marks and the same refusal of a later page that it prevents, and none is named. Rows may differ: at the commit cap the last complete projection with its pages; at the others up to eight compact rows already projected, without continuation. A reader may learn that the commit count did not end the build, but no hidden act.

**F-A25-05 · must · unnamed contradictions.** Core §10.5.3 and T56 mark affected *lines*, and the whole hub only if these cannot be identified. Amendment 12 (§12.2, W-63(e)) has each context name its start; the empty form leaves it out. The wording above resolves both.

**F-A25-06 · limit · evidence.** The new T56 stops checking that a stale page withholds restricted and deleted records. Keep T56. Add to W-75: “Compare marks and refusal across the caps. Fail a dropped row that qualifies and fits.”

## For the owner

**F-A25-07 · must.** Missing: the second warning charge, shorter entries, the lasting empty overview, what “no” means. Replace with:

> **A.** If an agent's limit is too small for a later page, the service may not know what starting over costs, and says so. Starting over charges the warning and earlier pages again, may shorten entries, and can use up the allowance; then you are asked. *No:* the price named can be too low.
>
> **B.** An unfinished overview keeps the entries that are safe to show, marked out of date and incomplete. The agent may guess that private work or a busy computer took part. *No:* the rules keep contradicting each other.

With F-A25-01, A reads: “The agent repeats its request without the limit and pays for that page. Sometimes you are asked.”

## Limits

Quoted old texts stand once, word for word; input hashes match. The copy lacks Amendment 16 and the core amendment; I read hash-matched files elsewhere. Not run: contexts with hits, hidden work at real size, the proposed rules.
