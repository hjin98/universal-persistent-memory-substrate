# Independent review of UPMS D4 0.81 and evidence 1.83

SSDP 7.2.1 · Independent Sol review of Claude-authored texts · Read-only checkout `9bcb69cc5466277f098f7795817e5dd1bae8620a`

| Subject | Verdict |
|---|---|
| D4 candidate 0.81 | **NO-PASS.** The D1 decision is still open. The text can overstate the oldest waiting span and leaves count-only contributions outside the explicit release check. |
| Evidence candidate 1.83 | **NO-PASS.** Several Q4-7 cases can pass without exercising the behavior they claim to check, and the continuation oracle can reject correct behavior. |
| Proposed D1 1.22 reading of F-46.3 | **PASS with repairs.** The owner has a genuine interpretation to decide. Qualify the case for it before asking for acceptance. |
| D4 and evidence change maps | **PASS.** All 10 D4 edits and all 7 evidence edits replay byte for byte. Both maps account for every changed byte. |

## Material findings

### F-081-01 — SERIOUS CHALLENGE, high — D1 still owns the meaning of “listed”

**Place:** Accepted D1 1.22 Definition 16.5 and F-46.3, proposed reading §§Why and Effect, D4 R-46. **Blocks D4 and evidence ratification pending the D1 decision. The proposed reading needs a bounded repair before acceptance.**

With eleven readable unembedded spans, the proposed answer can name ten and give the exact total. If F-46.3 requires an identity for each known unprocessed span, the answer omits one. If the clause calls for each kind of known loss to be stated with its extent, the answer satisfies it. Definition 16.5’s counting units, F-49’s proportionality rule and D-110 support the second reading. F-46.3’s distinction between known losses and omissions that require an independent oracle supports the first. The December owner direction settles the desired D4 behavior and leaves this D1 question open.

The proposed reading identifies both sides and correctly states the consequence of refusal. Two parts of its argument need repair. Its claim that listing individual skipped parts makes no sense overlooks Definition 16.5’s requirement to state what was evaluated or skipped. Its claim that enumeration makes `search` stop answering needs the condition that those identities are repeated in the current bounded page format. The observed refusal establishes that failure mode for that format. It leaves open whether an enumerating design could deliver coverage differently.

An owner-accepted reading is the right route because the accepted clause supports both readings. Bind the disposition to the exact D1 and reading hashes, limit it to unprocessed-span coverage, and retain the obligations to state material limits and exclude hidden records. If the owner decides F-46.3 requires every identity and still wants short lists plus totals, revise D1 first.

### F-081-02 — High — The text implies a global oldest age when coverage is partial

**Place:** D4 §10.5, “Numbers,” “Names” and “Text,” and evidence Q4-7(d). **Blocks ratification of both texts.**

Scope A has twelve known embedding gaps, the oldest 60 seconds old. Scope B’s count is unknown and its oldest gap could be a day old. The text qualifies the total with “at least,” but calls for the age of the oldest waiting span without qualifying the age. If all scopes are unknown, there is no established oldest age at all. An absence rendering also has no explicit instruction to tell the text reader that its displayed names were cut or drawn only from evaluated scopes.

State the age as the oldest **among counted spans**, with no age value when no such span was established. Distinguish an unknown total from a known zero and label a partial or cut displayed list in the text. Test both mixed and all-unknown scopes, including an unknown scope that could change the age and the newest ten.

### F-081-03 — High — Count-only contributions can outlive the reader’s authorization

**Place:** D4 §§10.5 and 13.1, core 6.34 §§8.2 and 10.1, and D1 F-46.2. **Blocks D4 ratification and requires an evidence case.**

A result is assembled with ten newer waiting spans from scope B and one older waiting span from scope A. The A span contributes to a count and the oldest age, and only B spans are named. The requester loses read access to A before release commits. Every named identity still passes §13.1’s check, so that check can leave the now-ineligible A contribution in the response. Q4-7(c) tests a record already hidden when evaluation begins. It cannot catch this transition.

Require the release to validate the authorization basis of the aggregate and rebuild or withhold it if that basis changed. Count-only spans can stay out of the exposure record. Also make explicit that an answer carrying waiting-span identities takes the regular release path even when it has zero excerpt tokens.

### F-081-04 — High — The exclusion fixture seeds a state whose production path it does not establish

**Place:** Evidence Q4-7(b), D4 §§9.2, 9.4, 9.7 and 10.4. **Blocks evidence ratification.**

A long original or rendering can be split into valid model inputs. Such a record can complete embedding and never produce the exclusion that Q4-7(b) needs. The code has a place to store the exclusion, but the ordinary passage worker inspected here returns passage errors through its failure path. Seeding an exclusion row can test how `search` reports that row while A is ready. It cannot establish that the worker records a reachable terminal exclusion. Removing processor eligibility for an entire scope would also make the similarity tier unavailable there, defeating the same fixture’s absence assertion.

Name the seed as a reporting fixture and bind a separate producer test to a reproducible exclusion. Keep the ready-A absence case separate from a processor-unavailable case. Add a mixed-publication witness with a published original vector and an unpublished rendering vector, so an implementation that looks only at the original can fail.

### F-081-05 — High — The continuation fixture can miss a later window and forbid a valid refusal

**Place:** Evidence Q4-7(e), D4 §10.3 steps 7 and 9, §16, and D-188. **Blocks evidence ratification.**

Two scopes with exactly the stated short records and one candidate per span supply at most 72 candidates. With the default cap of 200 and no work stop, `page_size: 1` gives multiple pages inside one window and never reaches a later window. Conversely, publishing a missing A vector that changes the first window’s proposals can require `search_projection_changed`. The oracle says the publication refuses no page. It also fails to compare the actual post-publication counts and names, so a plausible stale-count implementation can pass.

Force and assert a window transition. Publish once where only waiting coverage changes and check the exact before-and-after values over the whole plan. Separately exercise publication that changes the served projection and check the specified refusal.

### F-081-06 — High — The tight-page oracle cannot see the list it claims to verify

**Place:** Evidence Q4-7(f), D4 §10.10 and R-36. **Blocks evidence ratification.**

When the fixed list pushes a one-item page over its limit, the public result is a recovery envelope with no waiting-span list. The test cannot assert ten names from that envelope. Also, a one-token cutoff based on an earlier rendering can miss the branch if opaque tokens change size on the next build. An unspecified larger-class limit and task balance leave several legitimate recovery outcomes.

Pin the rendered boundary, the relevant class limits and the task allowance including the margin. Assert the ten names in the assembled candidate and the exact public recovery. Show that shortening the list would make that same candidate fit, so the named mutant has an observable consequence.

### F-081-07 — Medium — The remaining Q4-7 comparisons can miss regressions or reject correct output

**Place:** Evidence Q4-7(a), (c) and C-10.5-15. **Blocks claiming the revised evidence covers these obligations.**

Two correct queries run a second apart can report different whole-second ages even if adding unreadable records changes no coverage. The harness fixes commit times but does not fix the evaluation start for that comparison. The 11-to-10,000 comparison can also change execution coverage and continuation structure for reasons other than the waiting lists. Finally, an implementation that drops the waiting line at `explanation` passes Q4-7’s recall and decision-basis runs despite the every-class obligation.

Control the evaluation clock for paired comparisons. Measure the waiting section’s growth separately from whole-page fit, and assert delivery or the stated recovery for the full three-list fixture at the requested class. Exercise the waiting line at all four search classes on a fixture that fits.

## Disposition of the first review

| Prior finding | Disposition |
|---|---|
| F-080-01 | **Open at D1.** D4 now makes the dependency explicit. The separate owner disposition is still required. See F-081-01. |
| F-080-02 | **Closed in D4.** The text distinguishes the E1 delta, missing vectors and recorded exclusions, handles multiple chunks and renderings, and lets an excluded span still wait for indexing. The production-side exclusion and mixed-publication evidence remains open under F-081-04. |
| F-080-03 | **Partly closed.** The plan population, per-scope zero and unknown states, ordering, evaluation clock, lower-bound denominator and per-page reevaluation are specified. The mixed-coverage age and continuation oracle remain open. See F-081-02 and F-081-05. |
| F-080-04 | **Partly closed.** The text line now applies even when there is a match, and the release record includes named and independently cited spans. The partial age, visible cut and count-only authorization check remain open. See F-081-02 and F-081-03. |
| F-080-05 | **Closed in D4’s stated availability claim.** §22 reports a fixture result, and R-46 retains `page_over_limits`. Whole-page delivery and boundary evidence remain open under F-081-06 and F-081-07. |
| F-080-06 | **Partly closed.** The revised cases distinguish the waiting sets and add filtering, unknowns and a full-list shape. The exclusion, continuation, tight-page and rendering evidence still needs the repairs above. |

## Measurement, authority and review coverage

The author’s one-scope, 40-record, zero-waiting fixture put a one-item response **60–194 structure tokens above** orientation’s 2,500-token limit. Recall held **5 items at 5,372**, leaving **628** structure tokens. Decision basis held **15 at 11,812**, leaving **188**. The result supports the fixture-specific statement and the orientation reissue. A full waiting response beside absence has at most **50 name appearances** across JSON and text, roughly **1,000 tokens** at the author’s estimate. The measurement supplies no fit result for that shape. I reviewed the reported numbers and the retained expected-failure case as evidence and did not rerun either.

I verified the accepted D1 1.22, D2 1.18, D3 core 6.34 and annex 6.32 hashes against the D1 ratification, D-206 and D-208. D-208 also binds D4 0.77 and evidence 1.79. The successors under review include owner question set 29’s chunker, restore-retry and study-safeguard changes. I found no recorded ratification of set 29 in the reviewed records and did not reopen those three subjects.

I searched both workplan indexes, the semantic history, and active and archived review, decision, ratification and change records by current and predecessor revisions, clause anchors and finding IDs.

- **D1 1.22 Definitions 16.1 and 16.5, F-46 and F-49.** The Codex R2 critique raised **SC-R2-01** against hidden-source counts. The R3 critique recorded closure after hidden counts were removed and the generic scope note was made unconditional. D-110 records the owner’s proportional disclosure direction. D-205 A6 and the December direction trace the naming requirement and its narrowing. I found no prior owner disposition choosing the meaning of F-46.3 for capped waiting lists.
- **D2 1.18 §§2, 6 and 7.2–7.4.** Codex’s 6.23–6.25 reviews and the closure ledger record **SC-D219-01** on content versus envelope cost and **SC-D2110-01** on mixed measurement units, with their repairs through D2 1.11. D-186 disposes of **SC-R10-A** through bounded structure accounting. D-188 disposes of **SC-R10-B** through the per-build cap, including inference, and preserves the window-refusal limit. D-205 B1 supplies the shared delta definition. I found no D2 requirement to enumerate each waiting identity or guarantee page fit.
- **D2 evaluation boundary.** Astra’s **SC-D205-R3-01** concerned comparative interval assurance. D-208 records its disposition by the replacement paired test and carries **F-D207-R3-01** as wording residue. Neither changes this waiting-span review.

I ran read-only Git status, history, diffs and whitespace checks, `rg`, `sha256sum`, and in-memory Python for hash binding, replay and arithmetic. Each replay verified both endpoint hashes, required one match for each old passage, and reproduced the full successor. The arithmetic covered five list-size scenarios selected for zero, the first cut, full lists with and without absence, and 10,000 waiting spans. It also checked the reported headroom and the 72-versus-200 window boundary. These were arithmetic scenarios. I ran no product variants, application tests, mutants, database workloads or tokenizer runs. I inspected only the worker, publication, search and test paths relevant to fixture reachability. Native issues, private discussions, restricted paths, the real host and unrelated specification areas were outside the review. No work was delegated and no files changed.

## SHA-256

| File | SHA-256 |
|---|---|
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_81.md` | `11ed6a921f0565c0c149bd92725f8ac7447056b9aed4bcdbae69cc40291b346b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_81_Change_History.md` | `ae1d8bdc1e6aeb0d47aa804379745ad4701680996a7f033a911be5431d4d3d04` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_83.md` | `ca742e3224e40d38924a805c5ca52e823b42a533b5f5f4ba056a2a0c72c46894` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_83_Change_History.md` | `7e778675b52e25386e36d685baecf3cc5f48c977fdf68d103b2f6415c16301bf` |
| `UPMS_D1_1_22_Reading_F46_3_Waiting_Spans_Proposed_2026-12-22.md` | `f1630137eb52addf079de7431a40e95f9fc0430702513706c259656ad40a10eb` |