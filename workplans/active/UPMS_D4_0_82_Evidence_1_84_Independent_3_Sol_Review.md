# UPMS waiting-span rules · independent third review

SSDP 7.2.1 · Read-only review at `4a2f21f78e1938098dee55ee3c14ea8fb8f53737`

| Text | Verdict |
|---|---|
| D4 candidate 0.82 | **NO-PASS.** The release rule leaves aggregate-derived recovery outside its explicit check. R-46’s claim about permanent exclusions fails under a supported scope policy. |
| Evidence candidate 1.84 | **NO-PASS.** Q4-7 leaves fixtures underspecified, misses a release transition, and can demand a refusal for a page that fits. |
| Proposed D1 1.22 reading, r2 | **PASS.** The argument is bounded to unprocessed spans and fairly states the competing reading. The product owner can decide it alongside ratification. |
| D4 0.82 change map | **PASS.** All nine edits replay byte for byte and account for every changed byte. |
| Evidence 1.84 change map | **PASS.** All six edits replay byte for byte and account for every changed byte. |

## Material findings

### F-082-01 — SERIOUS CHALLENGE, high · The release check needs to cover what the whole response depends on

**Place** — D4 §§10.3 step 7, 10.5, 10.10, 13.1–13.2 and §22. Accepted core §§8.2, 9.4 and 10.1. Accepted D1 F-46.2 and D2 §7.2 item 3. **Blocks D4 and evidence ratification.**

Scope A contributes one old waiting span to the total and age. Ten newer spans and the only excerpt come from B. Withdrawing `read` on A changes the total from 11 to 10 and the oldest age, while every displayed identity still passes §13.1. The new §10.5 catches this **if the aggregate’s authorization and epoch are checked in the same transaction as the release commit**. An earlier check leaves the race open.

The rules agree if read together as follows. The held right covers every scope used to compute the response, including A. At commit, changed `read` or epochs invalidate the assembled aggregate. After commit, a barrier on A fences that same right before `begin_send`. The held-right row in §13.2 supports this reading, and the current search code already takes a right over the readable scopes. The check on released items in §§13.1–13.2 cannot substitute for it. A rebuild needs a fresh right after fencing, uses one of the four builds in §10.3 step 7, and can still return `search_projection_changed` on a continuation. Core §8.2 places the ordinary permission recheck at release-record commit. Core §9.4 governs the barrier through the send boundary.

The uncovered branch is an **envelope-only recovery**. If the one-item page exceeds its class limit, §10.10 can expose an `estimated_structure_ref` or choose a different recovery using the size of the discarded page, including its waiting coverage. If A loses `read` after evaluation, §10.5’s check on counts released *with the answer* and §13.1’s size-only entry do not say to revalidate that dependency. The recovery can therefore use data that no longer belongs in its estimate. D2 §7.2 expressly governs estimates and continuation offers. This reopens the hidden-count concern from SC-R2-01 at the release boundary.

Route the release dependency to D3 and make the commit, fence and recovery behavior explicit in D4. Keep count-only spans out of exposure ancestry. Evidence needs the ordinary precommit withdrawal, a **count-only barrier after commit and before `begin_send`**, and an envelope-only recovery whose estimate or choice depends on the affected coverage. The barrier case can run in one scope by deleting the eleventh, oldest span after commit.

### F-082-02 — High · Scope policy can permanently exclude readable text from embedding

**Place** — D4 R-46, §§5.2, 7.1, 7.3, 9.2 and 17, and accepted core §7.4. **Blocks ratification of R-46 as written.**

Keep the owner’s `read` and remove the local embedding processor from `eligible_processors`. Capture an ordinary untagged span. E1 can publish it and exact search can find it. Every A scheduling and rebuild attempt is barred for as long as that configuration stands, which can be the remaining lifetime of the span. Its age can dominate the embedding total indefinitely. The code confirms the distinction. `scope_controls.py` accepts an empty processor list, `embedding.policy` checks that list, `index_jobs.py` skips A scheduling and refuses rebuild, and `search.py` reports A as `processor_ineligible`. This is a policy exclusion with no scheduled completion. It need not create a per-record `a_unprocessed` row, and it cannot serve as the ready-A absence fixture.

The author’s two narrower observations hold. Unknown restriction tags deny the reader as well as the processor, and current code windows long rendering input before embedding. I also found a historical producer for the over-limit marker. The worker before `93f1aa8` explicitly skipped over-limit rendering passages and published the skip. The current migration and missing-work scan revisit predecessor renderings, so that history establishes a possible carried exclusion, with no evidence of an irreversible current length exclusion. The current worker reports ordinary passage errors through failure and retry. Version 1 does not owe a rendering vector.

Two totals can still report the full missing-processing extent. The owner needs an explicit choice about whether the embedding age measures all missing vectors or work that can make progress under current policy. If it measures all missing vectors, state the policy reason and test it separately from ready-A absence.

### F-082-03 — High · Q4-7(b)–(f) require a fixture the evidence does not bind

**Place** — Evidence §2.2 F-MULTI and Q4-7(b)–(f), D4 §§4.1, 5.2, 9.4 and 9.7. **Blocks evidence ratification.**

Production has one human and one personal scope. F-MULTI explicitly applies only to BK-4. Starting Q4-7 from the ordinary fixture gives no second readable scope to withdraw or leave unknown. Even with a second scope, serving the default embedding version 1 gives no missing rendering vector. The original-only mutant then agrees with correct behavior.

Both states are feasible in a test harness. Bind a fixture-only second scope with explicit grants, and bind configuration 2 for the mixed-vector case. Publish the original and leave a required rendering vector unpublished. Pin A readiness and query-vector success for absence. For the release-record assertion, include an absence answer with waiting names, **zero items and zero excerpt tokens**. An empty exact group can still have similarity proposals, so ordinary absence does not force this route. Direct-entry orientation can exercise the shared renderer, but an MCP-only omission at orientation can survive it. A small fitting MCP orientation case would close that distinction.

### F-082-04 — High · Q4-7(e) does not pin both continuation transitions

**Place** — Evidence Q4-7(e), D4 §10.3 steps 7 and 9, §§10.5, 16 and R-30. **Blocks evidence ratification.**

With `page_size: 1` and a cap of one candidate, the search can reach a second window without ever offering a second page of its first window. A publication before the second call then cannot test the stipulated first-window refusal. Conversely, if E1 publication changes the served projection or another cap is hit, that branch can lawfully refuse instead of delivering updated coverage.

Pin more matching key groups than the lowered cap, at least two pages in the first window, and a served query vector there. In the E1 replay, hold the ordered projection fixed and assert an actual change in the count, oldest age and displayed names over the whole plan, with a subsequent second-window cursor. In the A replay, publish a vector that changes a proposal in the original window and assert the refusal. Add a coverage-only A publication, for example between pages of a later window that serves no proposals. A mutant that carries forward only the embedding number can pass the current E1 assertion and the A refusal.

### F-082-05 — High · Q4-7(f) can require recovery for a page that fits

**Place** — Evidence Q4-7(f), D4 §10.10 and R-36. **Blocks evidence ratification.**

Take a rendered structure of 3,000 tokens, an effective limit of 3,100 in every class, and a list worth 200 tokens. The margin is 182. The page *with margin* is 82 tokens over each limit, exactly as the fixture asks. The actual page fits, so a correct implementation delivers it. At 4,000 tokens with a 200-token saving, the margin alone is 232. No limit below the actual page can satisfy the fixture’s inequality.

Pin the actual serialized candidate and retokenize the shortened one. Set the effective limits so the full page fails and the shortened page fits. Give the task enough allowance for content, structure and margin so escalation cannot win. Inspect both ten-name lists before the fit decision, and assert the envelope-only `page_over_limits` result separately. The margin belongs to recovery sizing.

### F-082-06 — Medium · The comparison cases still permit false passes and false failures

**Place** — Evidence Q4-7(a), (c), (d) and C-10.5-15. **Blocks evidence ratification.**

The evaluation clock repair removes the old one-second race. The 11- and 10,000-span fixtures can still have different newest identities, and their serialized waiting sections can differ in more than numeric fields. Use a nested population that preserves the compared names and extrema, and compare the waiting section independently of page delivery. For the hidden-record pair, pin the same resource outcome. D2 §7.2 and annex T167 allow hidden work to affect whether a cap is reached.

In (d), let the counted scope’s oldest span be 40 seconds old and the unknown scope’s oldest span be a day old. An implementation can label the line partial while printing the day-old age. The written oracle checks the label and the unknown scope’s null fields, but never compares the aggregate age or names with the known-only reference. Also restore the case that stops **after** establishing a count and requires that count to stay exact. Test known zero beside unknown, and verify `n of m` in the absence text itself.

## Disposition of F-081-01 through F-081-07

| Prior finding | Third-review disposition |
|---|---|
| F-081-01 | **Closed as a drafting finding.** r2 corrects both arguments, preserves F-46.1–2 and states the effect of refusal. The owner’s decision remains open and is not a reason for either NO-PASS. |
| F-081-02 | **Closed in D4, partly closed in evidence.** §10.5 states oldest **counted**, qualifies partial names and totals, and handles all unknown. The numeric oracle and cut-text assertion still need F-082-06. |
| F-081-03 | **Partly closed.** The new rule covers count-only contributions and explicitly records a release for names without items. The transaction, send and recovery evidence remains open under F-082-01 and F-082-03. |
| F-081-04 | **Partly closed.** Current windowing removes the former overlong-rendering producer. Scope policy provides another durable exclusion. The mixed-vector fixture needs version 2. |
| F-081-05 | **Partly closed.** The reduced cap and split publication cases are the right changes. F-082-04 identifies the remaining reachability and discrimination gaps. |
| F-081-06 | **Open.** The candidate and public response are now inspected separately. The margin inequality still selects the wrong boundary. |
| F-081-07 | **Partly closed.** Evaluation time is fixed, waiting-section growth is measured separately, and four classes are named. The matched resource outcome, stable comparison data and MCP orientation coverage remain open. |

## Q4-7 reachability and mutants

I reviewed all six cases and all 14 listed mutant entries. The table gives the discriminating assertions and their limits. No product mutant was executed.

| Case | Reachability and discrimination |
|---|---|
| **(a) Sizes** | Reachable in one scope with controlled publication and enough work budget to establish the counts. The 11-span boundary distinguishes naming every span, dropping the cut denominator, counting only named spans and sorting oldest first. |
| **(b) Different sets** | Reachable with the explicit second scope, version 2, ready A and fitting renders. The set and release comparisons distinguish merging both lists, ignoring renderings, omitting the line when there is a match or at an exercised class, and omitting named spans from the release record. The direct-entry run alone leaves the MCP orientation variant open. |
| **(c) Hidden, filtered, withdrawn** | Reachable with controlled resource outcomes and explicit grants. The paired views distinguish counting filtered or unreadable spans. The withdrawal distinguishes stale counts if all named and cited spans remain readable and the affected scope previously contributed. It does not exercise the postcommit barrier or recovery branch. |
| **(d) Unknown** | Reachable with failpoints before one or both counts. Null/status and text assertions distinguish unknown-as-zero and an explicitly unqualified partial total or age. A falsely computed numeric age with the correct label can survive. |
| **(e) Continuing** | Both publication outcomes are reachable. The case distinguishes reusing **all** first-page numbers once the E1 transition is forced. An embedding-only stale-number variant survives as written. |
| **(f) Tight page** | A discriminating boundary exists, but the specified inequality does not force it. Shortening the list is therefore not reliably distinguished. |

## Authority, tensions and realized results

I verified the hashes of accepted D1 1.22, D2 1.18, core 6.34 and retrieval annex 6.32 against the D1 ratification and D-206/D-208. D-208 also binds D4 0.77 and evidence 1.79. The candidates carry forward the chunker, restore-retry and study-safeguard changes in owner question set 29. I found no recorded ratification of that set in the records searched. Those three subjects were outside this review.

- **D1 1.22 Definitions 16.1 and 16.5 and F-45, F-46 and F-49.** I searched the workplan indexes, semantic history, retrieval critiques and owner decisions for SC-R2-01, D-110, D-205 A6/A8 and the December short-list direction. The R3 critique closed SC-R2-01 by removing hidden counts and making the scope note unconditional. F-082-01 shows where the new rule can reopen that concern. D-110 and F-49 support disclosure proportional to use, while F-46.3 still admits both readings explained in r2. Pending embeddings alone do not invalidate plan-scoped absence. An unavailable tier or incomplete execution still withholds it under D4 §10.4.
- **D2 1.18 §§2, 6 and 7.2–7.4.** I checked SC-D219-01 and SC-D2110-01 in the 6.23–6.25 reviews and closure ledger, SC-R10-A/B in D-186/D-188, and the shared delta in D-205 B1 and annex R6. Waiting identities and coverage are structure, the per-build cap includes inference, and a changed window can be refused. Those dispositions do not guarantee page fit. D2’s eligible-statistics rule also applies to recovery estimates. I checked the record for SC-D205-R3-01 and its disposition in D-208. The comparative-study repair and F-D207-R3-01 wording residue do not change these results.

I ran read-only Git status, history, comparisons and whitespace checks, `rg`, `sha256sum`, and in-memory Python. The replay verified both endpoints of each map, required one match for every old passage, and reproduced both complete successors. The disposition tables and edit blocks identify the actual changes. Appendix B has 763 `C-` rows in both evidence versions, and C-10.5-15 is unchanged.

I ran nine small in-memory scenarios selected to distinguish scope withdrawal and count-only deletion, stable versus changed projections, three fit boundaries, and mixed, all-unknown and known-zero coverage. These were arithmetic and contract checks. I reviewed the documented zero-waiting size measurements, the retained SC-16C8C-01 expected-failure test, and the recorded predecessor-rendering rebuild results. The size measurements establish no fit result for a full waiting-list page. I did not run the product, a database, a worker, a tokenizer, Q4-7 or its mutants. I did not examine the real host, restricted locations, unrelated specification areas or private discussions. The checkout was unchanged.

## SHA-256

| File | SHA-256 |
|---|---|
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_82.md` | `5e1a77c2049806f0e205f5001c1a605958f191e121d510344c3ba415004117a9` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_82_Change_History.md` | `c56977e97e65118f8511efc338a2fa34213410367969aa66050c8a5155628ffa` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_84.md` | `b7d058028c9466a467d1150f265d0c1131de301b2c88489d95b9e370d953b80d` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_84_Change_History.md` | `5a187c121b4a16c0cb9aa1fde122fc98c882cc799f3122ff143741faf355a462` |
| `UPMS_D1_1_22_Reading_F46_3_Waiting_Spans_Proposed_r2_2026-12-22.md` | `56efa65fb2540eb7ca55ff15643b6c3660770bbcd6da80246745eccfb0a9c14b` |