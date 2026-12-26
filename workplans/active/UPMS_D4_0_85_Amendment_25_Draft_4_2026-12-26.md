# D4 0.85 · Amendment 25, draft 4

Codex · SSDP 7.2.1 · Candidate, not in force. Base: D4 0.85 and evidence 1.89 with Amendments 1–10, 12–17, 19 and 20.

**Since draft 3.** Bind approval to the pending page.  
Specify repeat in Q3-9(k) and I-214. Clarify the cost of declining.

## A. Recovery on a later page

**D4 §10.10.** Append to the allowance bullet:

> For a later `get_overview` or `get_context` page, after coverage and class checks and any notice charge, apply this rule instead. If only `max_content` prevents the smallest page in the call's layer, offer `call: repeat_without_max_content` with its `estimated_content_ref` and the request's `task_ref`. The caller omits `max_content` and keeps its token and other arguments.
>
> For an `excerpt` call, if only `index` fits the class and remaining allowance at the pending row, restart at `index` without `max_content`. Estimate its first page, or use `null` when hits or coverage are unavailable without another search. A known first page must fit too. If the allowance is short, offer §10.6 escalation for the pending page, also if only a known first page is short. Keep `page_over_limits` for a page no permitted layer holds. Carry relaxed bounds through continuations. Retry under current rights, allowance and ordinary charges.

In the zero-`max_content` bullet and R-41 add “For a later overview or context page apply the repeat rule of §10.10.” Replace §10.10's “a recovery offered on a later page starts at the operation's first page, and the pages before are sent again (reading R-40).” with “a repeat uses the caller's token. Other recoveries start at the first page and send earlier pages again (R-40).”

**R-40.** Replace “A recovery call never carries a continuation token, so a recovery offered on a later page starts at the operation's first page: the earlier pages are sent and charged again.” with “A recovery call carries no continuation token. The §10.10 repeat uses the caller's token. Other recoveries start at the first page and charge earlier pages again.”

**C-10.3-22.** Replace “and starts at the first page:” with “and starts at the first page except for the §10.10 repeat:”.

**Q3-9(g).** Add to setup “Also test later overview and context pages whose only obstacle is `max_content`.” Replace “A recovery with no continuation token, carrying `task_ref`, within the envelope, starting at the first page.” with “The recovery fits the envelope and carries `task_ref` without a continuation token. History and evidence restart. Overview and context repeat with the caller's token and deliver the pending page.”

**Q3-9(k).** Add to its setup: “A repeat is followed by sending the same request without `max_content`.”

**Q3-9(q), new.** Excerpt too costly → `index` restart, null price for an unknown first window, measured price without a query. Follow offers to the blocked page: serve or escalate after at most one unknown offer. Notice leaves neither layer affordable → escalate. Known first page too costly → escalate for the pending page. Follow approval there. Check first-page recovery, `coverage_unavailable`, `page_over_limits` and charges. Add (q) and §10.10's exception to C-10.10-21. Both changed claims are partial.

**F118.** `overview.py:621–636,781–798,1072–1115,1353–1380`: measure the pending layers and restart separately. `delivery.py:139–165,382–417`: choose after the notice and bind approval and its estimate to the pending page.

In I-118 (`src/upms/README.md`), replace the following with “If no source fits, use §10.10.”

> Where not even one source fits, the recovery starts at the first page again, so it is offered only if the task allowance holds that page; for a context, whose hits a walk does not know, only if it holds the part of that page that needs no search.

In I-214 (`src/upms/README.md`), replace “A recovery starts at the first page. Earlier pages may be sent and charged again.” with “A repeat uses the caller’s token. Other recoveries restart and may charge earlier pages again. For later overview and context pages, follow §10.10.”

## B. What a cutoff shows

**Amendment 16 draft 11 Text A (§11.3).** Replace “Use the same public outcome for all caps.” with:

> Use the same stale and partial marks and, when a cap prevents delivery of a pending page, the same generic incomplete refusal, without naming the cap; the last complete readable projection may keep its pages, and a compact reply from unfinished work carries no continuation.

Keep T56's restriction and deletion checks. Add to W-75 “Compare marks and refusals across caps, including release. Fail a dropped row that qualifies and fits.” T144 stays. Idleness alone cannot establish private work. Core Amendment 1 §5 permits inference through incomplete results from checks or time.

**Release.** Commit-cut pages still recheck and can rebuild. Compact replies run safety checks. Reject late projection results (`overview.py:709–734,847–865`) and preserve cap refusals at the last attempt (`delivery.py:475–488`). Keep fence refusals.

## Inputs · SHA-256

- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`
- `UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md` `ab2f902843644ebd627a31bc55b72738cc498e0ad5f944d283ae445e40cef2dc`
- `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4`
- `UPMS_D4_0_85_Amendment_25_Draft_3_2026-12-26.md` `0597e15d3531c162c86b2d59280925d1b737f607b256ddc8f5b9667e7b53ae5d`
- `UPMS_D4_0_85_Amendment_25_Claude_Review_3_2026-12-26.md` `9f656679253ee7c939bb3437997cbc25f55e0b7d7c16fa2d107efb107af61065`
- `src/upms/README.md` `648b0a71562c82045c4f863c03e30af0cbd8d64f53ba90b4ab67c4667e94bd45`
- `src/upms/overview.py` `ebf9d053a2dfb3c1c5d1bd9579e7ddc7be883d2652659b5389c3e3ca7d5cb0a9`
- `src/upms/delivery.py` `e79163469f867b633a1ac6549cc05f7a4b0f2a47f5391edb5180b7b7614a75c5`

## For the owner

Take both after review. **A.** The agent can repeat without its size limit and pay for that page. Sometimes it must start over with shorter entries and pay for earlier pages and the warnings again. You are asked if the allowance falls short. With a no, agents are still sent back to the start, prices can be too low, and you are asked where a repeat would do.

**B.** An unfinished overview keeps safe entries marked out of date and incomplete. An agent without a saved checkpoint may get only a few entries on every try once the memory is large, as in a test with 4,000 old changes. That is so today. An agent may guess private work or a busy computer took part. A no leaves the rules at odds.
