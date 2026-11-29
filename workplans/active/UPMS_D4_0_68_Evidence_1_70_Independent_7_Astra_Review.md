# UPMS D4 0.68 and Evidence 1.70 Review, Independent Round Seven (Astra)

29 November 2026 · Read-only · Governing protocol: SSDP 7.2.1; no task-specific `protocol_version`.

**Reviewer:** OpenAI GPT-6-based Codex, designated “Astra”; the precise serving-model suffix is not independently exposed by this harness.  
**Harness:** Codex shell tools, Python 3, SHA-256, in-memory change-map replay and textual falsification. No subagents.

This review is outside Claude’s author family. It is not blind: round six and the repair rationale were available. Earlier Astra reviews share this reviewer’s model family and provide no additional cross-family independence. No repository files were changed.

## 1. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE.** SC-D467-01 is repaired in the reviewed delta. The inherited open questions identified in §6 remain undispositioned by this review.

## 2. Disposition of round-six findings

| Finding | Disposition |
| --- | --- |
| **SC-D467-01 — unreadable coverage** | **Repaired.** D4 §10.10, line 526, selects `recovery_unavailable{reason: coverage_unavailable}` before comparing the task allowance, including when insufficiency is independently provable without the missing coverage. Q3-9(n), evidence line 432, now fails the coverage read before its size is known and exercises both ample and insufficient allowances. |
| **F-D467-01 — allowances and margins** | **Repaired.** Q3-9(m) requires the smallest complete first page plus every applicable recovery margin, within class limits. The other terminal fixtures in (n) have ample allowance. Trajectory (o) adds the `discover` margin boundary. Trajectory (f) now means zero `max_content` with ample task allowance. |
| **F-D467-02 — R-41 restatement** | **Repaired.** R-41, D4 line 1080, directly names the operation’s recovery and the structure-only `search` re-issue. It no longer depends on a nonexistent too-small positive content bound for empty search. |

**New findings:** None. No material defect was established in the reviewed delta.

## 3. Replay, scope and recovery precedence

All four supplied delta hashes, the round-six review hash and the round-one request hash matched.

| Check | Result |
| --- | --- |
| D4 change map | Six replacements, each matching exactly once; reconstructed 0.68 byte for byte. |
| Evidence change map | Six replacements, each matching exactly once; reconstructed 1.70 byte for byte. |
| Unlisted changes | None. |
| Appendix B inventory | 719 covered, 3 later-slice, 22 not-testable, 3 owner-blocked, 3 partial, 31 structural: **781 total**, with unique identifiers. |

The substantive changes repair the three findings **and add the separately disclosed §5.2 release-field declaration**. Thus the delta is not literally confined to the three findings, but contains no undisclosed change.

For recovery selection, §10.10 now supplies a determinate order:

1. **Required restore coverage unreadable:** no recovery call; `coverage_unavailable`, regardless of allowance.
2. **Coverage readable, task allowance insufficient:** owner escalation, including positive insufficient balances and applicable R-36 margins.
3. **Allowance sufficient:** evaluate permitted classes and smaller layers. Search retains its class-selection rule; other operations do not acquire it.
4. **A permitted page fits, but `max_content` is zero:** offer the specified recovery with the requested bound removed or raised as stated.
5. **No permitted page or smaller layer fits:** no call; `page_over_limits`, with readable coverage included in page size.

This order covers the recovery paths of search, discovery, the other reads, key offers, previews, fresh previews, returned result records and deletion status. A content-free write acknowledgement retains its explicit no-recovery exception (§10.10, lines 523 and 531).

This is recovery precedence, not a replacement for authentication, argument validation, reference refusal, containment or release-commit failure rules. In particular, the new coverage clause does not authorize resolving an otherwise forbidden reference.

The repaired counterexample is now decisive: a page without coverage needs 400 tokens, the task has only 100, and the coverage read fails before sizing. The answer is nevertheless `coverage_unavailable`; escalation cannot preempt it. With 1,000 tokens remaining and the same failure, the answer is identical. Neither branch assumes missing coverage is empty.

No accounting exemption was introduced. Search structure remains charged through `G_ref`; restarted pages are sent and charged again. These rules remain consistent with the inspected D1 coverage requirements, D2 task accounting and core §10.4.2.

## 4. Q3-9 derivability and mutant discrimination

| Trajectory | Assessment and discriminator |
| --- | --- |
| **(f)** | The clarified zero is a delivery bound, with ample task allowance. Recovery/fallback calls retain `task_ref`; following them charges that task. Dropping the reference or charging the default task violates the oracle. |
| **(m)** | The revised prerequisites isolate zero-`max_content` recovery from insufficient-allowance escalation and class-limit failure. Suppressing recovery fails the oracle. For empty search, the re-issue delivers structure and charges `G_ref`; offering no call or omitting that charge fails it. |
| **(n)** | Ample allowance isolates the readable oversized-page cases. The unreadable-coverage fixtures now exercise the unavailable-size state explicitly. Allowance-first handling fails the short-allowance fixture; treating coverage as empty yields the wrong reason, recovery or release. Dropping coverage to fit, omitting the terminal reason or repeating the unchanged request also fails the stated oracle. |
| **(o)** | Positive allowance below the smallest page requires escalation. For discovery, `page_size ≤ allowance < page_size + margin` also requires escalation. Comparing against the page alone selects the wrong recovery and is discriminated. |

These are **derivable test designs and killable semantic mutants**, not observed mutant kills. Actual envelope-token fit and execution of these trajectories were not measured in this review. Appendix B’s `covered` remains a statement about designed evidence, as its introduction explicitly requires.

## 5. The §5.2 release fields

**Listing `key_offer_ref?` and `deletion_preview_ref?` in the `release` row is appropriate.**

The row describes the durable release record. Associating a release with the particular recorded offer or preview directly supports obligations already stated in:

- §12.1: counting released offer pages before accepting the second call;
- §12.6: identifying a preview answered to the caller’s principal and session, including re-delivery.

The references remain subordinate to those rules. Their presence alone does not establish that every page was released, that a confirmation token may be issued, or that current authorization and restore checks passed. The addition supplies neither a new permission nor a new committing operation, and it does not enlarge the recovery envelope.

It **does make the durable schema declaration more explicit**. Its justification is the existing counting and binding contract, not migration 24’s existence. Migration correctness, treatment of older records and actual population of these fields remain matters for the separate 11c implementation review; they were not verified here.

## 6. Recorded tensions against relied-on D1 and D2 authority

I searched active workplans, the archive directory and semantic history using current and predecessor identities—D1 1.22/1.21/1.20 and D2 1.14/1.13/1.12/1.11—formulation and method filenames, F-46, F-49, SC-I11A-01 to -03, SC-R10-A/B, F-D122-01 and F625-01, together with tension, challenge and unresolved-status terms. Selected owner-question, ratification and history passages were inspected; search matches were not treated as complete document reviews.

| Binding | Recorded entries | Recorded asserter |
| --- | --- | --- |
| D2 §6; core §10.2; D4 §10.3 | OQ16 §8 records SC-I11A-01 on ordering dimensions and task association. OQ22 §3 and D-199 retain the question as open. | Claude’s record attributes the challenge to Astra. |
| D1 absence/coverage semantics; D4 §10.4 | OQ16 §8 records SC-I11A-02, the stronger implementation reading and the unembedded-A-delta question. Later records retain the question as open. | Claude’s account of Astra’s challenge and the implementation response. |
| Temporal semantics; D4 §§5.2, 10.1 | OQ16 §8 records SC-I11A-03, refusal of valid-time filters and a proposed removal. The question remains open in the inspected later records. | Claude’s account of Astra’s challenge. |
| D1 F-46.2; core §7.4; annex T148 | OQ16 §11 records per-entry/per-segment readings, disclosure effects, implementation exclusions and rebuild limitations. OQ22 and D-199 retain the requested ruling as open. | Claude’s investigation and account of preceding reviews. |
| D1/D2 documentary and accounting history | D1 ratification carries F-D122-01; D-191/D-197 carry documentary debts including F625-01. Semantic history records SC-R10-A/B and the ratified successor package. | Claude-authored records of reviews and owner decisions. |

These entries are not closed or reclassified by this review. The delta judgment does not require choosing among their disputed ordering, indexing or absence interpretations. No additional previously unraised D1/D2 tension was established by the inspected material.

**Coverage limits:** The live GitHub issue query failed to connect to `api.github.com`. Private correspondence and the complete original evidence underlying historical tensions were not examined. The archive directory contained no Markdown records.

## 7. Files read and SHA-256 bindings

Paths below are relative to `workplans/active/` unless stated otherwise. Candidate and parent texts were inspected selectively; predecessor bytes were also consumed by replay. Broad search-only matches are excluded.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_68.md` | `e448aef878211790cf590b697f4cba8e8cb12f48c44fe4c6de64dcfd5eb186b1` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_68_Change_History.md` | `2ae24b3009af330fc04358514beee18538de35903473f6f8d2202ab61d88e49f` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_70.md` | `8dbfe48077d907d21d7cba41d22d69438e0f8501b03427e3b4857ecb40deeb90` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_70_Change_History.md` | `ae49547ee5f42a027eb143fcbd82f57ee1c26cfe4ea3ff645b7ba18fc43d81ed` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_67.md` | `1b0589a215962364df193fc04610dcf37095a675b617b4574ffbb6c3e82fabea` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_69.md` | `b687d046c92d0e6514bceffbb7c98d0537252b85cc0e60b47a03a8d7fd4118be` |
| `UPMS_D4_0_67_Evidence_1_69_Independent_6_Astra_Review.md` | `3958bb36246f653b3ceaa18ce646e908fe327ba52cf3bea479856366831073f8` |
| `UPMS_Review_Request_D4_0_62_Evidence_1_64_Independent.md` | `83a991e090bc0b3300645b8a5af3b2c3625ea99fcdc3008a129e72c3d07a9b8f` |
| `UPMS_Architecture_Manual_Review_Candidate_6_30.md` | `2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7` |
| `UPMS_Retrieval_Method_D2_Candidate_1_14.md` | `77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Owner_Decision_Recovery_Fit_Increment_2026-11-29.md` | `ace3c099816ed1ad3957bd892c70bda1d619fbf3044ef6203d2a090e3f5dcf5e` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md` | `dea6863cde420e9c1726eeba9fc3d71d8e48e30e2c40f307661efd65b216cf61` |
| `UPMS_Owner_Ratification_D4_0_61_Evidence_1_63_Increment_11b_2026-11-29.md` | `3bada12f785e20ea4466930d735581037382da2214f793ecb00af225d338e37d` |
| `UPMS_Owner_Questions_16_2026-11-27.md` | `33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160` |
| `UPMS_Owner_Questions_22_2026-11-29.md` | `72a8ea9256fa4c5d17a6216f7782f4e2c2bdc8f1d24eb9bd7ed474b8d08ef4ed` |
| Repository `AGENTS.md` | `008ce5195a4a03c0dc99c7e5c6e217263ddea2b4e3abd1124528cdc5f8e0047b` |
| Repository `history/SEMANTIC_EVOLUTION.md` | `65b480d87525d1389b9007067a6962af905346d4559293e5032fd328e444ac43` |

The round-seven request was read in the conversation.

Procedural sources under `/home/samjin/.codex/skills/`:

| File | SHA-256 |
| --- | --- |
| `software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `software-design/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `software-design/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |

Historical review-format guidance was consulted in `/home/samjin/.codex/memories/MEMORY.md`, SHA-256 `6ddf537b932e274db0a15c8f720d81ed1f3c7d6644c1ec617bca8f391a443ffe`. Current authority and findings were checked against repository texts.

## 8. Material findings, realized results and variants

**Material findings:** None new in the reviewed delta. All three round-six findings are repaired. No empirical scientific or retrieval-quality finding is claimed.

**Realized results and null envelope:** I produced structural verification results: hashes, exact change-map replay and inventory counts. This review prepares evidence for an owner decision. I examined recovery precedence, coverage-read failure, allowance/margin boundaries, proposed mutant discrimination and the release-field declaration. Historical implementation outcomes were encountered as summaries in owner records; their underlying runs were not independently reviewed.

I did not run or review realized 11c recovery results, migration 24, database/daemon integration, restore experiments, mutation campaigns, actual envelope-token measurements, performance or retrieval-quality evaluations. Comprehensive confidentiality and runtime qualification remain unexamined. Materiality here means a defect capable of changing recovery selection, contract conformance, an evidence oracle or the ratification decision.

**Variants:** Two textual packages were compared: 0.67/1.69 and 0.68/1.70. No implementation or scientific-analysis variant was produced or selected; no held-out data were used. The inventory probe was corrected to restrict counting to Appendix B and include its `N-*` rows; these were verification-script corrections. Earlier author/reviewer search history was not reconstructed.

**Persistence:** This response is the review record. The requested read-only scope was preserved; no repository copy was created.

## 9. Recommendation

**PASS — D4 0.68 and evidence 1.70 are fit for the owner to ratify within the requested delta-review scope.**

The three round-six findings are repaired, both maps replay exactly, and the disclosed §5.2 addition appropriately records existing release-binding obligations. This recommendation does not accept increment 11c, qualify its migration or runtime behavior, or decide the inherited open owner questions.

