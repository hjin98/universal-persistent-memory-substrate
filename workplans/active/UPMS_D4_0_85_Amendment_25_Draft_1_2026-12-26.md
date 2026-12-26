# D4 0.85 · Amendment 25, draft 1

26 December 2026 · Codex (GPT-6.2 Sol), author · SSDP 7.2.1 · Candidate, not in force. For Claude's review and the owner's decision. Base: D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 to 17, 19 and 20.

Both D4 Serious Challenges remain open pending the owner's decision.

## A. The price of a restart (F-B58-08)

**Old, D4 §10.10, “The task allowance is judged next”**

> Where the remaining task allowance, positive or not, cannot hold the operation's smallest first page (with the margin of reading R-36 where the operation's recovery uses one), or, on a later page, the smallest page that starts at the row the page stopped at, the one call is the owner's escalation of §10.6, `escalate` by `owner_direct_entry`, for every operation as for `search`. Its estimated content size is that later page's where the allowance cannot hold it, and the first page's otherwise.

**New**

> After the checks above and any notice charge, judge the smallest first page of the recovery and, on a later page, the smallest permitted page at the pending row separately, with R-36's margin where applicable. If the allowance cannot hold the pending page, offer `escalate` by `owner_direct_entry` for it (§10.6). Otherwise, if it cannot hold the known first page, offer escalation for that page. Estimate the page the approval will serve.
>
> A `get_context` source walk with a task query or a later hit window may lack the first-window hits or coverage needed to price the restart. Use the ordinary rule when the price is known. Otherwise, if class and task bounds hold the pending page, offer the R-40 restart with the same `task_ref` and `estimated_content_ref: null`, including at zero `max_content`. Do no extra search to price it. Offer it only if it lowers the detail to `index` or raises `max_content` to the class limit, without tightening either bound. Carry the change in all ensuing continuations, source walks included. The restart itself judges its first page under current rights and allowance. If neither bound can be relaxed, judge the pending page for escalation or `page_over_limits`. Keep committed charges and ordinary release and engine accounting on retry.

**Old, D4 §24 R-41**

> A task allowance that cannot hold the smallest first page, positive or not, gets the owner's escalation.

**New**

> Apply §10.10's allowance and restart rules, including its exception for an unknown first-page size.

**I-118, `src/upms/README.md`.** Replace “Where not even one source fits, the recovery starts at the first page again, so it is offered only if the task allowance holds that page; for a context, whose hits a walk does not know, only if it holds the part of that page that needs no search.” with “If no source fits, apply §10.10's restart and allowance rules.”

**Evidence 1.89.** Add Q3-9(q) and cite it in C-10.10-21, with that row partial. Add to its claim: “For unknown restart size apply §10.10 and Q3-9(q).” Q3-9(q): “Use queried source walks and later hit windows with the same pending size and different first-page minima. Check the unknown estimate, the fitting restart and the retry's measured escalation. Follow continuations back to the obstruction without a second unknown restart. Check a known no-query price, allowance short only after the notice, unreadable coverage and an oversized pending row. Reconcile notice, retry and repeated-page charges.”

**Code.** `overview.py:621–636,781–798,1072–1115,1353–1380`: distinguish absent first-window inputs from no query, and carry the relaxed bounds. `delivery.py:139–165,382–417`: judge the pending page even when the first minimum is unknown. Use the post-notice balance and bind approval to the measured page.

## B. The form of a cut page (F-GP49-02)

**Old, Amendment 16 draft 11 Text A, D4 §11.3**

> If a later page cannot safely serve rows before the cutoff, return a bounded incomplete refusal. For the same pending page, use one generic incomplete refusal for any projection cap that prevents safe delivery.

> Use the same public outcome for all caps.

**New, respectively**

> At a cutoff on a continuation, even one whose projection still matches, return `position_unsatisfied{reason: incomplete}`.

> At a cutoff on a first page, send one incomplete form for every cap. Mark the whole view, with no rows, hits, projected counts or continuation. Keep required coverage and notices and the opaque snapshot position if established before projection. If the required page material cannot fit, use the same generic incomplete refusal. Keep the refusal for unreadable restore coverage. Apply this rule also when only the earlier count is cut or the cutoff is at release.

**I-118, `src/upms/README.md`.** Replace “Excess commit count serves the last catalog cut as stale and partial.” with “All overview and context projection cutoffs use §11.3's common incomplete form.” Replace the five sentences below with “Use §11.3's incomplete first page or refusal. Retry the original request.”

> Hub deadline exhaustion offers up to eight compact lines with all computed qualifications they can carry, including decision status and labels, attributed conflicts and claimed fulfillment. A line whose compact projection does not fit is omitted as a unit. Relationships are not recomputed. The fallback reports the count omitted from the enumerated lines and gives the exact total and remaining count when fully enumerated. A deadline fallback has no continuation: make the same call again, and use `expand` for one record when the hub is cut every time.

Delete “A later page of a view that is stale by then gets the same refusal if its lines differ.”

**Evidence.** In Amendment 16's T56 replace “Check the oldest restriction and deletion in both runs, on all pages and in both forms” with “At 1,000 check both controls on all pages in both forms. At 1,001 check the incomplete first page and refusal of a matching continuation, including a source walk, then check both controls after catch-up.” Add to W-75 and C-11.3-2: “Compare form, notices, marks and absence of continuation across all three caps, including release and tight bounds. Retry the original pending page after catch-up.” Add to W-50: “Require the common first-page form with a null count.” W-65 still checks the position and time. V-40 still checks whole-view marks and catch-up. T144 keeps its pinned-query delta test under both texts.

**Code.** `overview.py:386–398,700–734,771–846,945–961,1053–1060`: use one fallback for overview and context. Stop projection on the commit cut. Discard late fits. `delivery.py:475–488`: preserve the cap outcome on the final release attempt and keep fence refusals.

## Inputs, SHA-256

Paths without directories are in `workplans/active/`.

- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`
- `UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md` `82179327971d44b3d6b8f72eaa1f12280dbd46efaa188415380be343ca82a4e6`
- `UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md` `ab2f902843644ebd627a31bc55b72738cc498e0ad5f944d283ae445e40cef2dc`
- `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4`
- `UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md` `b871856c57c1bc8f7b985b2ebf64eafbc06b9fb53a8b339bc11df5363a62d8f4`
- `UPMS_Owner_Ratification_D4_0_85_Amendments_14_15_16_17_19_20_2026-12-26.md` `81770dcdfa97b73fa9cfe505098bcb9844b67736e2f8c1e207fa3e0e83e3190d`
- `UPMS_Increment_16c_Boost_T145V_P49T_Sol_Review_2026-12-26.md` `246176ab815d7189bc47fbcf807d9952a47ca4164c6382a2b0988e379cd9dde0`
- `UPMS_Increment_16c_Boost_P49_Gemini_Review_2026-12-26.md` `ca398b95788a165a20e14dc9bd2f05bd34a7ae4721b63cb0514c8ee946dbbb1d`
- `src/upms/README.md` `648b0a71562c82045c4f863c03e30af0cbd8d64f53ba90b4ab67c4667e94bd45`
- `src/upms/overview.py` `ebf9d053a2dfb3c1c5d1bd9579e7ddc7be883d2652659b5389c3e3ca7d5cb0a9`
- `src/upms/delivery.py` `e79163469f867b633a1ac6549cc05f7a4b0f2a47f5391edb5180b7b7614a75c5`

## For the owner

Take both after review. A restart may still ask for approval. Resent pages can spend the balance before reaching the pending page. A lower bound can underquote. An upper bound can prompt needless approval. Keeping a quote costs space and needs fresh rights and coverage checks. Widening the delivery bounds keeps the offered restart from cycling.

At a cap you give up the rows prepared so far. Equal marks alone leave the cap visible through the page and its continuation. A slow or incomplete reply remains possible.
