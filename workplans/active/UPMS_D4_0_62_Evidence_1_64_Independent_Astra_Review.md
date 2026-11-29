# UPMS D4 0.62 and Evidence 1.64 Review, Independent (Astra)

29 November 2026 · Read-only · SSDP 7.2.1

**Reviewer:** OpenAI GPT-6-based Codex, designated “Astra” for this review. The precise serving-model suffix is not independently exposed by the harness.  
**Harness:** Codex shell tools, Python 3, SHA-256, textual comparison and in-memory change-map replay. No subagents.

This review is outside Claude’s author family, but is not blind: the request, change maps and earlier reviews were available. Earlier Astra reviews introduce shared-family anchoring. Increment 11c implementation was neither inspected nor executed; the reviewer’s family relationship to its implementer therefore supplies no implementation-review independence.

## 1. SERIOUS CHALLENGE

### SC-D462-01 — High — The universal recovery claim omits key offers

**Earliest owner:** D4 specification.

**Exact locations:** D4 0.62 §10.3, line 429; §10.10, especially “Recovery of the other operations,” lines 516–522; §12.1, lines 554–555; §19; reading R-37, line 1075.

The specification includes **key offers** among agent-facing, content-bearing results governed by §10.10. Section 12.1 requires pagination and prohibits accepting the second coordination call until every offer page was released. However, the new recovery enumeration omits key offers, and no corresponding compact, read-only offer-retrieval contract is specified.

**Concrete counterexample:**

1. A session calls `record_coordination` without `key_offer_ref`, with a named task and a substantial `value` and declaration list.
2. Similar open records exist, but `max_content` is below the first offer page’s size.
3. The response must contain only its envelope and an actionable recovery.
4. Repeating the full coordination request puts variable content and arguments into that envelope. A continuation token is expressly excluded from recovery.
5. Passing `key_offer_ref` is the second, potentially committing coordination operation; the contract does not define it as a read-only offer re-delivery operation. Nor does §6.2 define a compact retry that omits the original logical arguments while preserving their digest.

Consequently, either the universal recovery rule includes key offers but lacks a sufficient interface contract, or its enumeration excludes them despite the surrounding all-result language. This is a material D4 completeness and scope ambiguity. It is not evidence that the accepted parent is unrealizable.

**Bounded repair:** Explicitly account for key offers and content-bearing mutation retries. Either specify a bounded, principal/session-bound re-delivery operation preserving offer identity, current eligibility, task charging and all-pages-before-acceptance; or narrow the recovery claim and retain this omission as a named, routed obligation. Do not silently promote `key_offer_ref` or an internal result identifier into a new public read operation. Add discriminating evidence before claiming universal closure.

## 2. Findings

### F-D462-01 — Medium, blocking — C-10.3-22 overstates Q3-9’s next-call coverage

**Owner:** D4 evidence specification.

**Exact locations:** Evidence 1.64 Q3-9, line 420; C-10.3-22, line 934; Appendix B’s definition of `covered`, line 651. D4 0.62 §10.10, lines 517–522.

Q3-9 exercises several recovery calls, but the obligation is broader: **every offered next call**, including ordinary continuations, must preserve the task reference.

**Concrete surviving mutant:** Remove `task_ref` only from ordinary `get_history` continuation calls. Preserve it on `get_history` recovery calls.

Q3-9(g) reaches a continuation page and checks the resulting **recovery**. It does not require reaching that page by following the offered continuation verbatim, asserting that continuation’s task reference, or checking its debit against the named and default tasks. The described case can therefore pass this mutant. The same gap exists for `get_evidence` continuations. Q3-9 also contains no `get_context` trajectory despite the new rule expressly including it.

CM-1’s generic budget checks do not explicitly close this distinction: calls supplied with the correct task by the test can pass while generated next calls omit it.

**Bounded repair:** Add an operation/next-call-kind matrix. Follow offered calls without repairing their arguments; assert task identity and accounting on continuation, recovery, smaller-layer fallback and fresh-preview retrieval paths. Include `get_context` and the resolution of SC-D462-01. Retain `partial` for any untested obligation rather than treating recovery coverage as coverage of all next calls.

### F-D462-02 — Medium, blocking — Q3-9 specifies an error discriminator absent from D4

**Owner:** D4 specification/evidence interface.

**Exact locations:** Evidence 1.64 Q3-9(e), line 420; D4 0.62 §12.6, line 591; §18.

Q3-9 requires both forbidden argument pairings to return:

```text
plan_invalid{reason: argument}
```

D4 says that `preview_ref` takes no `request_id`, and that `targets` beside it is `plan_invalid`. It does not specify the `argument` reason value, or an exact typed refusal for the `request_id` pairing.

**Concrete counterexample:** A realization rejects `preview_ref` plus `targets` with `plan_invalid{reason: targets}`. That satisfies the stated D4 requirement but fails Q3-9’s exact oracle. The evidence would reject conforming behavior based on a contract it supplies itself.

**Bounded repair:** Either specify the exact refusal code and reason for both pairings in D4, or weaken the evidence to the discriminator D4 actually governs. State validation precedence if a foreign reference combined with forbidden arguments must have a particular result.

### F-D462-03 — Medium, blocking — C-12.6-31 lacks a discriminating assertion for “commits nothing”

**Owner:** D4 evidence specification.

**Exact locations:** Evidence 1.64 Q3-9(a), (b), (e), line 420; C-12.6-31, line 1110. D4 0.62 §12.6, line 591.

Q3-9 asserts that re-delivery creates no new **result record**. That does not establish that it commits no deletion operation.

**Concrete surviving mutant:** During successful re-delivery of the 120-target preview in (a), create an extra scheduled deletion control, without creating another result record. Continue returning the expected pages and withhold the confirmation token until the completing page. The later explicit confirmation also succeeds.

The listed Q3-9 observations can all hold: recovery fits, pages and tokens are correct, no new result record appears, and confirmation commits. Nevertheless, re-delivery has scheduled a destructive operation before confirmation.

**Bounded repair:** On successful ordinary and fresh-preview re-delivery, assert unchanged deletion controls, schedules, barriers and relevant idempotency outcomes until explicit confirmation. Permit the release and accounting records required by §13.1. Add a mutant that creates a deletion schedule during re-delivery.

Also add explicit `preview_ref` trajectories after a visibility change and across the relevant restore paths. Existing retry/restore cases do not, merely by covering retries, demonstrate the new reference entry point’s behavior.

## 3. Results of the requested checks

| Question | Result |
| --- | --- |
| Change-map replay | **Exact.** All 10 D4 replacements and all 11 evidence replacements matched once, in order, and reconstructed their successors byte for byte. |
| Supplied identities | All supplied candidate, map, predecessor, D-197 and D-199 hashes matched. The four candidate/map hashes were unchanged at completion. |
| Delta scope | The changed passages concern recovery fit, task propagation, preview re-delivery and their evidence. The `get_history`/`get_evidence` continuation repair addresses the same mechanism. The universal wording exceeds the completeness established by the specified interfaces and evidence. |
| Parent accounting | Restarting and re-sending earlier pages is consistent with D2 1.14 §§2, 7.3 and 10.7: each release counts again. Envelopes remain measured separately and do not consume the content allowance. |
| Preview binding | Principal/session binding and indistinguishable refusal are explicitly required. Possession of a `preview_ref` alone does not authorize cross-session access. |
| Confirmation | The completing-page requirement remains explicit. Confirmation still re-evaluates targets, effects and authorization; reference re-delivery does not authorize bypassing that check. |
| Bulk behavior | The 120-target case is bulk. Its confirmation commits a **schedule**; it must not immediately establish the deletion barrier. Q3-9’s word “commits” should be read under §12.6’s existing bulk rule. |
| Historical previews | Current eligibility and result-record deletion rules remain applicable through §§6.2, 7 and 13. No textual permission to resurrect deleted preview content was found. |
| Restored previews | Restore containment, credential replacement and rejection of old opaque tokens remain applicable. Q3-9 does not discriminate the new reference path under these conditions. |
| Cancelled scheduled deletions | The new text expressly includes their fresh previews. Q3-9(d) checks status recovery and a task-bearing retrieval call, but does not explicitly complete that fresh preview’s reference re-delivery and confirmation sequence. |
| Mutants | Several are discriminating on paper: copying targets, retaining recovery continuation tokens, accepting another session’s reference and issuing an early confirmation token. No mutant campaign was executed. Findings above identify remaining discrimination gaps. |
| Appendix B arithmetic | **Correct:** covered 717; later-slice 3; not-testable 22; owner-blocked 3; partial 3; structural 31; **total 779**. Correct arithmetic does not validate the `covered` classifications. |

The restart rule is a bounded representation choice, not a progress guarantee. Repeated first-page delivery can consume the remaining allowance without reaching the formerly blocked page. R-40 acknowledges that reopening condition. This review establishes no empirical frequency or cost for that behavior.

No additional confidentiality or replay violation was established from the delta’s text. That is a bounded textual conclusion, not runtime security qualification.

## 4. Recorded tensions against D1 and D2

I searched active and archived workplans and semantic history using current authority identities and predecessors—D1 1.20/1.22 and D2 1.7/1.11/1.12/1.13/1.14—and locators including F-46, F-49, F-53, SC-I11A-01 through -03, SC-R10-A/B, F-D122-01 and F625-01, together with tension, ambiguity, contradiction, unrealizability and finding terminology. This was a locator search followed by targeted reading, not a complete semantic review of every hit.

| Binding and recorded tension | Recorded status examined | Recorded asserter |
| --- | --- | --- |
| D2 §6; core §10.2; D4 §10.3 — SC-I11A-01, baseline ordering | Questions 16 §8 proposes a reconciliation. Questions 22 and D-197/D-199 retain the question as open. | Original Astra finding; Claude records proposals/status. |
| D1 exact-route semantics; D4 §10.4 — SC-I11A-02, absence precondition | Stronger implementation reading reported; tier quantification remains open in the same records. | Astra finding; Claude’s status records. |
| Temporal semantics; D4 §§5.2, 10.1 — SC-I11A-03, valid-time filtering | Refusal reported as the implementation limit; interface question remains open. | Astra finding; Claude’s status records. |
| D1 F-46.2; core §7.4; annex T148 — tagged E2 records | Questions 16 §11 records per-entry and per-segment readings, recommends per-entry, and retains the safe exclusion pending a ruling. D-199 leaves the question open. | Claude’s record, attributing findings to earlier reviews. |
| D2 accounting and engine-cap scope — SC-R10-A/B | Historical direction followed by hash-bound ratification in D-191. This is the recorded disposition, not a fresh empirical validation. | Claude records the owner’s decisions. |
| D1 predecessor labeling / D2 quantity-unit wording — F-D122-01 and F625-01 | Earlier review and ratification records retain documentary debt; D-191 carries it forward. | Earlier reviewer findings, subsequent Claude records. |

No additional previously unraised D1/D2 tension was established by the targeted inspection. This delta supplies no closure evidence for the open ordering, absence, temporal-filter or tag-interpretation questions.

**Unreachable scope:** The live GitHub issue query failed to connect to `api.github.com`. Native issue status was not refreshed; private correspondence was not searched. The recommendation below does not depend on treating those sources as empty.

## 5. Files and SHA-256 bindings

Repository paths below are relative to `workplans/active/` unless otherwise stated. Parent and historical files were read selectively at the relevant clauses; hashing a file does not imply a complete rereview.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_62.md` | `873b2785c53d9a9e64deebf80cc76270ff703093373d9602deda1514d1be9738` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_62_Change_History.md` | `5f70578a5dec999bae9045a22a0e14fd3f03e67788b76ba71a0317dc6672cc1c` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_64.md` | `9583b14a41f5dca16d5c72803aafd15fb4916d191d2b9e4519269e66ab83ea79` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_64_Change_History.md` | `a1b094b69538a4b0f5973962b57096e74035e6a16cd2fbe2236c788db19ed34e` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_61.md` | `c7afbd6682f045daf81ee84d2b475ae0d6a65243efd853635b700c31f37eab8c` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_63.md` | `f6b62ce218975a5adf9c6b19e9c161b73ab77e82ed75cb88e8c2ad93192c603e` |
| `UPMS_Owner_Decision_Recovery_Fit_Increment_2026-11-29.md` | `ace3c099816ed1ad3957bd892c70bda1d619fbf3044ef6203d2a090e3f5dcf5e` |
| `UPMS_Owner_Ratification_D4_0_61_Evidence_1_63_Increment_11b_2026-11-29.md` | `3bada12f785e20ea4466930d735581037382da2214f793ecb00af225d338e37d` |
| `UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md` | `dea6863cde420e9c1726eeba9fc3d71d8e48e30e2c40f307661efd65b216cf61` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Architecture_Manual_Review_Candidate_6_30.md` | `2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `UPMS_Retrieval_Method_D2_Candidate_1_14.md` | `77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_7_Astra_Review.md` | `80d7e9fafda219e7a8d2933528d7a5786d7b87d120a049a357a9594253b0285d` |
| `UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_9_Astra_Review.md` | `ea4774d7e5200540d203f7ef3155ac94a4738d9e1e6932db597bdc3bd4c131eb` |
| `UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `UPMS_Owner_Questions_16_2026-11-27.md` | `33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160` |
| `UPMS_Owner_Questions_22_2026-11-29.md` | `72a8ea9256fa4c5d17a6216f7782f4e2c2bdc8f1d24eb9bd7ed474b8d08ef4ed` |
| Repository `AGENTS.md` | `008ce5195a4a03c0dc99c7e5c6e217263ddea2b4e3abd1124528cdc5f8e0047b` |
| Repository `history/SEMANTIC_EVOLUTION.md` | `65b480d87525d1389b9007067a6962af905346d4559293e5032fd328e444ac43` |

Local review guidance read, relative to `/home/samjin/.codex/skills/`:

| File | SHA-256 |
| --- | --- |
| `software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `software-design/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `software-design/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `software-design/references/semantic-definition-and-traceability.md` | `584af70c51e2e0a58a2ed432be0c71546c84824e635c47492cdf1ee67d30de3c` |

The local memory registry `/home/samjin/.codex/memories/MEMORY.md` was consulted for review conventions only, hash `6ddf537b932e274db0a15c8f720d81ed1f3c7d6644c1ec617bca8f391a443ffe`. Current authority was rebound from repository records.

## 6. Required disclosures and recommendation

**Material findings:** SC-D462-01 and F-D462-01 through F-D462-03 above. No new empirical scientific or retrieval-quality finding is claimed.

**Realized results and null envelope:** I produced document-validation results: hash checks, two exact change-map replays and an Appendix B recount. I read historical reports of realized recovery failures and test results as provenance, without rerunning or qualifying them. This record prepares a textual ratification recommendation.

Examined: the delta, affected interfaces, parent accounting and deletion contracts, evidence discrimination and selected tension records. Materially unexamined: increment 11c code, daemon/database behavior, actual envelope token measurements, mutation execution, restored-instance behavior, comprehensive confidentiality, performance, retrieval quality and assembled gate qualification. Materiality was judged by contract realizability, authorization, destructive effects, task accounting and whether the evidence can distinguish violations.

**Variants:** One proposed successor pair was evaluated against one accepted predecessor pair. No implementation or empirical analysis variants were run or selected. The counterexamples above are logical constructions, not executed product variants. Historical implementation and qualification search histories were not reconstructed; no whole-lineage performance claim is made.

**Persistence:** No repository files were created or changed. This response is the review record. Filing it as a new immutable review under `workplans/active/` remains with the caller; frozen candidates and earlier records must remain unchanged.

**Recommendation: NO-PASS.** D4 0.62 and evidence 1.64 are not yet fit for the owner to ratify together. Resolve the recovery-scope ambiguity, align the error oracle with D4, and close or accurately retain the identified evidence gaps. This recommendation makes no acceptance decision about increment 11c.

