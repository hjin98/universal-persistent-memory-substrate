# Independent review of UPMS D4 0.80 and evidence 1.82

| Subject | Verdict |
|---|---|
| D4 candidate 0.80 | **NO-PASS** |
| Evidence candidate 1.82 | **NO-PASS** |

The owner’s direction to give a short list plus totals stands. The cap removes growth in the number of names as the backlog grows. Ratification still requires a D1 disposition on what must be listed, a complete counting and rendering contract, and a test that demonstrates page fit under stated conditions. Both change maps replay byte for byte.

## Findings

### F-080-01 — SERIOUS CHALLENGE, high — R-46 settles a question owned by D1

**Place:** D4 §24 R-46, D1 1.22 Definition 16.5 and F-46.3, D-205 A6, and the 22 December owner direction. **Blocks ratification of both texts.**

With eleven readable unembedded spans, the new answer names ten and gives the exact total. Under the natural item-by-item reading of F-46.3, the eleventh known unprocessed span is missing from the required list. The same clause expressly distinguishes known unprocessed spans from semantic losses whose identities cannot be established. Listing the loss by category and size is also a plausible reading of “listed,” especially in light of F-49’s proportionality rule. That leaves two materially different contracts. R-46 selects one without a D1 disposition.

The December decision narrows A6 and expressly leaves the wording for review and ratification. Record the interpretation at D1 before ratifying D4. If D1 requires enumeration, revise that clause first. D2 1.18 and D3 annex R4 do not independently require every identity. The existing R6 rule to scan the exact delta or report it unevaluated can stand under either interpretation.

### F-080-02 — High — The reasons are underdefined at the span boundary

**Place:** D4 §§9.2–9.4, 9.7, 10.5 and R-46. **Blocks D4 ratification.**

An E1-covered span can still be missing from E2. Section 10.5 says “in the delta” without identifying the tier or defining a union. D-205 B1 and R6 define a delta relative to the used segments and version. For embedding, one span can cover several chunks, and a version-2 chunk can cover several spans. If one chunk has a published vector and another is deferred, the text does not say when the span counts, or how a rendering-only gap affects it. “An embedding job waits for it” also leaves an eligible span between attempts or in retry backoff without a clear classification.

Specify the tier and version, how chunk and rendering outcomes map to a span, and how deferred work and terminal exclusions are distinguished. A span can be both unindexed and excluded from embedding. In that case it can set the **indexing** backlog’s age and appear in its list. R-46’s unqualified statement that an exclusion neither ages the backlog nor fills the list needs to refer specifically to the embedding backlog. The definition of the delta and its 10,000-span or 60-second target are in §9.3.

### F-080-03 — High — Filtered, incomplete and continued answers have no single oracle

**Place:** D4 §§10.1–10.3, 10.5 and 10.9, and evidence C-10.5-1 and C-10.5-10. **Blocks both texts.**

Suppose a time-filtered plan covers scopes A and B. A has 12 established waiting spans inside the filter and one older readable span outside it. B’s waiting coverage was never established. Filtering all three reasons by the plan population follows D1 Definition 16.1 and R6, but §10.5 says only “eligible spans.” Even with the right population, the answer cannot truthfully label the combined list “10 of 12” as an exact global total or call its entries the globally newest ten. The missing scope could contain newer spans. Conversely, an exact-route cap need not invalidate a backlog count already established independently.

Define the population, the status of a partial global list and its denominator, and the representation of zero, unknown, and age when no oldest span exists. State that the oldest is taken over the full established set and make the evaluation clock and timestamp tie-break explicit. Define whether a publication between page 1 and page 2 changes the coverage, and what a later candidate window does when it searches a suffix of the same plan. The present window-reproduction rule does not settle those cases. Make C-10.5-10’s unconditional exact-total claim agree with the unknown case, and say which reason rows may be omitted under the all-fields-present JSON rule.

### F-080-04 — High — Material processing gaps can disappear from the agent’s text

**Place:** D4 §§10.4–10.5 and 13.1, D1 F-46.1 and F-49, and annex R4. **Blocks D4 ratification.**

A decision-basis search can find one exact match while hundreds of eligible spans lack embeddings, or while an incomplete scope’s processing count is unknown. With no absence sentence, the new rendering rule does not expressly show that gap. The generic class rule mentions execution status, skipped parts, capture gaps and the scope note. It leaves an implementer without a clear rule for material processing gaps on a result with matches. That matters when the agent uses the visible candidates to judge whether it has seen the relevant prior discussion.

Define what the text carries at each applicable class, including material unknowns and the cut statement. Replace “named under both reasons” with an explicit instruction to render each applicable embedding list. Bind identities actually disclosed in either output, including coverage-only answers, to the release record and current read check. A span independently cited by an item still belongs in the record even if the waiting list omits it.

### F-080-05 — High — The name estimate is sound, but page fit is unproved

**Place:** D4 §§10.10, 22 and 24 R-46, and evidence Q4-7. **Blocks the claimed availability result and the current evidence oracle.**

R-46’s arithmetic is approximately right for the names alone. Three full JSON lists give 30 names. Rendering both embedding lists beside an absence adds 20. At about 20 tokens apiece, that is **1,000 reference tokens**, or about **600** without the absence rendering. At 10,000 waiting spans the number of names stays fixed. Per-scope totals, ages, statuses, labels, watermarks, skipped parts, continuations and other required structure still count.

Recall and decision basis allow 6,000 and 12,000 structure tokens for one scope, or 6,600 and 12,600 for two. After the estimated 1,000-token name cost, a two-scope answer has about 5,600 or 11,600 tokens left for everything else. Section 10.10 supplies no corresponding bound on that remainder. For example, two scopes with many unevaluated segment entries can retain that coverage after the last item is removed. If the smallest permissible response is still above 12,600, the existing rule permits `page_over_limits`. The 600-token increase per scope is an allowance, with no demonstrated bound on each scope’s contribution. The R15 target concerns the indexing delta under its workload, age and KMS conditions. It supplies neither an embedding backlog bound nor a page-fit guarantee.

The author’s zero-backlog orientation result is 60–100 tokens over 2,500. A re-issue at recall is consistent with §10.10. The measurement is a counterexample to §22’s general inference that orientation holds one item, even if its older 1,950-token observation and Q3-1’s particular F-MIX fixture remain valid. Qualify the §22 claim and preserve the observed failure as a separate orientation case. Q4-7 should require measured delivery at the requested class for defined fixtures. A broader availability promise needs a bound on the whole smallest response.

### F-080-06 — High — Q4-7 leaves listed mutants alive and relies on an unestablished fixture

**Place:** Evidence §4.15 Q4-7 and C-10.5-10, with D4 §§9.4, 9.7 and 10.4. **Blocks evidence ratification.**

| Q4-7 check | Falsification result |
|---|---|
| List every name, drop the total, count only named spans, or sort oldest first | The 11- and 300-span rows can catch these with distinct commits and explicit assertions on the ordered identities and exact denominator. |
| Fold exclusions into the embedding backlog | One older genuine exclusion can catch this. Merely making the source text long does not establish that fixture. The incumbent windows original text, and D-205 B15 and §9.4 require windowing long renderings too. Pin a reachable exclusion and its scope state. An unbound scope processor can exercise exclusion, but that scope cannot also supply the ready similarity tier required for the absence case. |
| Report unknown as zero or include unreadable spans | The checks can catch these if the harness actually prevents the count from being established, and hidden spans would change the age or top ten if admitted. A failed query embedding alone does not prove the waiting count was unknown. Assert explicit unknown, omission of a known zero where allowed, and identical visible coverage with and without the hidden data. |
| Shorten the list to fit | A mutant that shortens only under real structure pressure can pass every stated row. Page size and backlog size do not force that branch once names are capped. Pin a measured response-size boundary and assert the required recovery there. |

With one exclusion Q4-7 reaches about **640** estimated name tokens beside absence, even at 10,000 waiting spans. It never reaches the 1,000-token shape R-46 invokes. It also lets a mutant use the same list for indexing and embedding, because those fixture populations coincide. Add indexed-only and embedding-only gaps, enough exclusions to fill their list, two scopes each with more than ten candidates, and tied commits. Follow a continuation within a window and into a later window, with publication between calls. Include a filtered-out readable span and a known-plus-unknown scope case. For the absence run, establish a ready A tier and a complete exact execution. For the 10,000-span run, record delta age and worker progress if claiming normal-load coverage.

## Replay, prior authority and review limits

I verified the accepted upstream hashes against the D1 ratification, D-206 and D-208. I found no remaining blanket requirement in the changed `search` passages to enumerate every waiting identity, apart from the unresolved D1 reading above. The inherited `expand` coverage serves a different operation. R-46 and C-10.5-10 still overstate when exact counts are available. Ratifying these successors would also adopt the outstanding revisions in owner question set 29, covering the chunker, restore retry and study safeguards. I checked that boundary and the prior review disposition without reopening those three subjects.

I searched `workplans/README.md`, the active review, decision, ratification and change-map records in both checkouts, and `history/SEMANTIC_EVOLUTION.md` for the tensions bearing on the D1 and D2 clauses used here. For D1, the R2/R3 critiques record **SC-R2-01** on hidden counts as closed. That exclusion still applies to totals, ages, names and cut indicators. D-110 and the earlier coverage design distinguish known processing loss from unknowable semantic loss. I found no recorded disposition there authorizing a ten-name substitute for F-46.3. For D2, **SC-D219-01** and **SC-D2110-01** concern the separation and units of content and envelope costs. **SC-R10-A**, disposed by D-186, places coverage in bounded structure. **SC-R10-B**, disposed by D-188, applies the engine cap per build. Those dispositions support the accounting and incomplete-execution checks above. **SC-D205-R3-01** was answered by D-208 and concerns study inference. The recorded F-D207-R3-01 wording residue is outside this change.

The material findings are F-080-01 through F-080-06. I ran read-only Git comparisons, `rg` searches, `sha256sum`, and two in-memory Python checks. The replay script verified both endpoint hashes, required exactly one match for each quoted replacement, and reproduced both successors with **12 D4 edits and 10 evidence edits**, with no extra byte changes. The arithmetic check used six name-count scenarios selected for zero, the first cut, hundreds, 10,000, and full lists with and without absence. It also checked the one-, two- and four-scope allowances and both endpoints of the author’s orientation range. These were arithmetic scenarios. I ran no product variants or mutants.

I examined the named code paths, the related worker path for exclusion reachability, and the retained T159 expected-failure case and review record. I assessed the author’s orientation measurement as reported. I did not reproduce it, run Q4-7, run the application or tokenizer, inspect a live database or host, or examine native issues, private discussions, restricted paths, or unrelated specification areas. No files changed and no work was delegated.

## SHA-256

| File | SHA-256 |
|---|---|
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_80.md` | `ef77af8e0870eb82099bcd229f86905303a524d6ffb1c8647946bc72430aa676` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_80_Change_History.md` | `7bd4fe3f4dbfb91be395fa8cc43e5915425dce394fd9cce10bcdf98c7574406b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_82.md` | `fd79c38eac688e9c7f1964e808ff29b496a6a7fc51aab44ac41adce48766d165` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_82_Change_History.md` | `57d05ecfb019534ce29dd837307705db05587a1cb1c5c0d9082ec64f48908771` |