# D4 0.85 · Amendment 25, draft 2

26 December 2026 · Codex (GPT-6.2 Sol) · SSDP 7.2.1 · Candidate, not in force. D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 to 17, 19 and 20 govern. For Claude and the owner.

**Since draft 1.** Kept the restart, restored its scope and added test outcomes. Withdrew the rowless page and restored T56. Rewrote the owner's choice.

## A. The price of a restart

**D4 §10.10, allowance. Old**

> Where the remaining task allowance, positive or not, cannot hold the operation's smallest first page (with the margin of reading R-36 where the operation's recovery uses one), or, on a later page, the smallest page that starts at the row the page stopped at, the one call is the owner's escalation of §10.6, `escalate` by `owner_direct_entry`, for every operation as for `search`. Its estimated content size is that later page's where the allowance cannot hold it, and the first page's otherwise.

**New**

> For every operation and any allowance, positive or not, apply the checks above and deduct any notice charge. Judge the smallest first page and, where the later-page rule applies, the smallest permitted pending page separately, with R-36's margin where applicable. If the allowance falls short, offer §10.6 escalation and estimate the page it will serve, using the pending page first if the allowance cannot hold it.
>
> If a queried context source walk or later hit window lacks the first-window inputs, offer the R-40 restart with `estimated_content_ref: null` when the pending page fits the class and remaining task bounds. Do no extra search for a price. Keep `task_ref`. Lower detail to `index` or raise `max_content` to the class limit without tightening either bound. Offer this only if one bound changes, and keep the change in ensuing continuations. The restart judges its first page under current rights and allowance. Keep ordinary charges.

In §10.10's zero-`max_content` bullet and §24 R-41, append “The unknown-price exception of §10.10 applies.” In I-118 (`src/upms/README.md`), replace the following sentence with “If no source fits, apply §10.10.”

> Where not even one source fits, the recovery starts at the first page again, so it is offered only if the task allowance holds that page; for a context, whose hits a walk does not know, only if it holds the part of that page that needs no search.

**F-A25-01.** Claude's 782-token repeat saved approval. Detail binds the token (`overview.py:659–683`). With room for an index restart and its later page but too little for that page at excerpt, the repeat asks for needless approval. Ratified §10.10 asks for “the cheapest recovery this section names whenever one is available.” Keep R-40, C-10.3-22 and Q3-9(g).

**Q3-9(q), new.** Queried source and later hit pages with different first-window minima → unknown estimate, fit or measured escalation on restart. Short balance after the notice → escalation for the measured page. Unreadable coverage → `coverage_unavailable`; oversized pending row → `page_over_limits`; `index` at the class limit → no unknown offer. Fail a bound sold as the price. Check the known no-query price and reconcile all charges. Cite (q) in C-10.10-21 and mark it partial.

**Code.** `overview.py:621–636,781–798,1072–1115,1353–1380`: distinguish unknown from known, carry relaxed bounds. `delivery.py:139–165,382–417`: judge the pending page after the notice and bind approval to the measured page.

## B. What a cutoff shows

**Amendment 16 draft 11 Text A (§11.3). Old**

> Use the same public outcome for all caps.

**New**

> Use the same stale and partial marks and, when a cap prevents delivery of a pending page, the same generic incomplete refusal, without naming the cap; the last complete readable projection may keep its pages, and a compact reply from unfinished work carries no continuation.

F118 serves the catalog cut at the commit limit, including matching continuations (`overview.py:386–398,1053–1060`). Checks and time use compact rows when they fit or refuse a pending page (825–846,945–961). Keep established context starts and mark identifiable unfinished coverage. At release (709–734,847–865), discard late results, use the existing cutoff paths and skip further projection for cut views. Preserve the incomplete refusal on the last attempt (`delivery.py:475–488`). Keep fence refusals.

Idleness alone proves little: readable work can hit either internal limit. A reader who rules out the readable work and other delay can infer private work. Core Amendment 1 §5 permits incompleteness through those limits and gives no count or detail about hidden work.

**Evidence.** Keep T56's restriction and deletion checks on every stale page in both forms. Add to W-75: “Compare marks and refusals across caps, including release. Fail a dropped row that qualifies and fits.” T144 stays.

## Inputs · SHA-256

- `UPMS_D4_0_85_Amendment_25_Draft_1_2026-12-26.md` `c36aefcec2ad430ae18672b40ec3272c3962b30abcb32097181211f2fa7e356b`
- `UPMS_D4_0_85_Amendment_25_Claude_Review_1_2026-12-26.md` `3f174071d8b1322c3d2399fd2262248e2ed71dac2ffabc720d0ac0d2f5b1fa63`
- D4, evidence, Amendments 12 and 16, core Amendment 1 and F118 source at the hashes in draft 1's input list.
- `scratch/a25-review/test_a25.py` `61f58ce7c038e1f10484a1cba3eda4beea2f93168d5af54594c073ee28f99b43`
- `scratch/a25-review/test_a25b.py` `c55de674248a61a2e48f4c57301219358eb738a06d1b3fdf092649efdd4b113b`

## For the owner

Take both after review. **A.** The service says when it cannot price starting over. A restart may shorten entries and charge the warnings and earlier pages again. It can use up the allowance and ask you to approve more. A no keeps guessed prices and avoidable approvals.

**B.** An unfinished overview shows safe entries marked out of date and incomplete. It may stay short on every retry. An agent may guess that private work or a busy computer took part. A no leaves the rules at odds.
