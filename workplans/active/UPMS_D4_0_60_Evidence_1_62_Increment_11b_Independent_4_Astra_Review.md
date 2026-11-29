# UPMS D4 0.60, Evidence 1.62 and Increment 11b Review, Independent Round Four (Astra)

28 November 2026 · independent delta review · read-only  
Evidence last inspected: 29 November 2026, 05:23:17 UTC.

**Recommendations: (a) PASS for D4 0.60 and evidence 1.62 as the bounded successor package for owner ratification; (b) NO-PASS for increment 11b at `20ec19f` at this review boundary.** The round-three repairs are substantively resolved. SC-11B-01 remains open, and the whole-suite run has no completed result. One new, nonblocking test-oracle weakness is reported below.

**Reviewer and harness:** GPT-6-based Codex, OpenAI family; “Astra” is the requested review label. A more specific backend identifier is not exposed to this session. Review used local shell inspection and Python probes with the pinned `o200k_base` tokenizer through `tiktoken 0.14.0`. No subagents were used. This review is outside Claude’s author family; shared specifications, implementation dependencies and author fixtures remain common-mode limitations.

**Governing method:** no task-specific `protocol_version`; SSDP 7.2.1 applies. The software-design and software-implementation skills were consulted.

**Bound subject:** `304c527..20ec19ffd73ad40e3c38109a0a49903076a6d2f9`. The worktree remained clean. Inspected changed source and test bytes matched that commit. Both `304c527` and accepted increment 11a’s `fdf9689` are ancestors. Both candidate hashes and the round-three review hash match the request.

## SERIOUS CHALLENGES and authority boundaries

**No new SERIOUS CHALLENGE is raised.**

**SC-11B-01 remains open**, against D4 §10.7 and retrieval annex R14 item 1. The implementation supplies neither query-less similarity proposals nor the annex’s hub orientation. Owner Questions 20 §3 expressly records X31(n) and C-10.7-3 as unevidenced pending the owner’s ruling. D-193/D-194 do not dispose of this challenge, and neither candidate does so.

**Owner Questions 19 §3 remains open.** Other operations’ recovery defects remain routed outside this repair; C-10.3-22 remains `partial`.

D4 0.58/evidence 1.60 remain accepted-current under D-191. Recommendation (b) assumes the requested hypothetical ratification of D4 0.60/evidence 1.62; this review itself ratifies nothing.

## Round-three dispositions

| Finding | Disposition | Evidence and limits |
|---|---|---|
| **F-I11BR3-01** | **Resolved** | `_recovery` compares the allowance with the unclipped page-plus-margin requirement before clipping the requested `max_content`. Both original counterexamples now escalate. |
| **F-I11BR3-02** | **Resolved** | Stored filters are checked after plan ownership on continuation and re-issue. Each generated root/merged-filter call is checked independently. Controlled probes exercised both refusal paths and the generated calls. |
| **F-I11BR3-03** | **Resolved as an evidence-design gap** | Q3-8 now specifies intervening insertion, eligibility change, another task, class/allowance interaction and oversized stored plans. Corresponding tests exist. Realized evidence has the qualifications below, including F-I11BR4-01. |
| **F-I11BR3-04** | **Resolved** | The boundary fixture fixes 256 independently, constructs and measures normalized JSON itself, and includes duplicates and escaped characters. The new mutant removes the check at its request consumer. |

### Recovery counterexamples

Executed through the candidate’s actual `_recovery` function:

| Page | Margin | Class limit | Remaining allowance | Observed |
|---:|---:|---:|---:|---|
| 1,490 | 106 | 1,500 | 1,500 | Owner escalation |
| 1,600 | 112 | 1,500 | 1,550 | Owner escalation |
| 1,600 | 112 | 1,500 | 1,000,000 | No call |
| 1,490 | 106 | 1,500 | 1,000,000 | Re-issue requesting 1,500 |
| 100 | 37 | 1,500 | 1,000,000 | Re-issue requesting 137 |
| 1,490 | 106 | 1,500 | 1,595 | Owner escalation |
| 1,490 | 106 | 1,500 | 1,596 | Re-issue requesting 1,500 |

These are controlled recovery inputs, not measured production pages.

### Stored filters and generated calls

With a controlled stored plan containing **308 normalized reference tokens**, actual candidate dispatch returned:

- own-session re-issue: `plan_invalid{reason: filters}`;
- authenticated continuation: `plan_invalid{reason: filters}`;
- foreign-principal re-issue: `plan_invalid{reason: plan_ref}`.

The first two stopped before counting or recording a replacement plan.

With six unexplored cells, the actual `unexplored` function suppressed both calls when both filter objects exceeded the bound. When a channel intersection reduced the merged filters below the bound, it suppressed the oversized root call and retained the bounded merged call with its task reference. Thus the repair checks each call independently rather than disabling all recovery from an oversized predecessor plan.

These probes controlled persistence and count inputs; they were not database integration runs.

### Boundary fixture and mutation

The candidate fixture produced these independently measured values:

| Normalized tokens | Raw tokens | Candidate request check |
|---:|---:|---|
| 255 | 506 | Accepted |
| 256 | 508 | Accepted |
| 257 | 510 | Refused |

Changing the production bound in memory to **128, 255, 256, 257 and 512** did not change the fixture’s requested 256-token construction. Removing the request check in memory admitted the same 257-token fixture. Fixture construction therefore no longer supplies the mutant’s failure.

## New finding

### F-I11BR4-01 — Low, nonblocking: the cross-task oracle does not establish the requested destination

**Location:** `C/tests/test_increment11b_db.py:1105–1115`, especially line 1112; claim at `C/tests/README.md:879`.

The new test asserts that the re-issue’s recorded task key is neither the first task’s key nor `"default"`, and that its release records positive `c_ref`. It does not assert equality with the requested second task’s key or observe that task’s allowance decrease.

**Concrete counterexample:** execute the actual test method’s assertions with a re-issue response whose release belongs to an unrelated third task, with positive `c_ref`. All assertions pass. I executed that oracle-only counterexample using controlled responses; it is not evidence that the product misattributes tasks or that the entire suite would accept such a product mutation.

**Bounded repair:** establish the second task’s key through the ordinary task-allowance path or a baseline release, assert exact equality, and compare its remaining allowance before and after the re-issue. Retain the checks excluding the first/default tasks.

**Why nonblocking:** inspected production dispatch passes the request’s `task_ref` directly to the ordinary delivery path. The new mutant discriminates dropping that reference. Q3-8(g)’s specified oracle is already correct. This finding narrows the strength of the new test’s claim; it establishes no product defect.

## Candidate delta and change maps

**Both change maps replay byte for byte:**

- D4 0.59 → 0.60: **4 edits**;
- evidence 1.61 → 1.62: **9 edits**.

The D4 semantic change is confined to rechecking stored filters and bounding each offered filter call. The other edits update revision metadata and bindings.

The evidence changes add the missing stimuli and oracles, independently fixed boundary fixtures, and corresponding clause descriptions. I found no unrelated change to retrieval ordering, eligibility meaning, accounting quantities or upstream authority.

Q3-8(h)’s “offers no call” outcome applies to its realized fixture, where both root and merged filters exceed the bound. It must not be interpreted as a general prohibition on a bounded merged call; D4’s per-call rule and the implementation correctly permit that case.

Appendix B’s arithmetic is correct: **715 covered, 31 structural, 22 not-testable, 4 partial, 3 later-slice, 3 owner-blocked; total 778**. As Appendix B explicitly states, these statuses describe designed evidence, not execution.

The eligibility trajectory now distinguishes counts **1 → 2 → 1** after insertion and embargo. Its lack of a dedicated new mutant is disclosed. The clause-deletion route remains applicable under the evidence specification; this review does not count an unrun eligibility mutant as killed.

The broader invariant check found no additional surviving delta counterexample: ownership precedes stored-filter disclosure, fresh requests retain normalization and refusal precedence, generated calls remain independently bounded, and re-issues retain the ordinary current-eligibility and task-accounting paths.

## Execution evidence and applicability

| Evidence | Assessment |
|---|---|
| Affected modules | Log records **478 tests, OK, exit 0**. Header: `6475c9d+wt`. |
| Subsequent 11b module run | Log records **56 tests, OK, exit 0**. Header also remains `6475c9d+wt`. |
| First mutation record | **13 of 14 killed** by intended tests; allowance-without-margin mutant survived. |
| Subsequent mutation record | That survivor is recorded **killed** after changing the test allowance to the middle of the margin. |
| Whole suite at `20ec19f` | **Incomplete at 05:23:17 UTC**: no final test summary or exit marker. |
| Whole suite at `304c527` | The request records it stopped unfinished; it supplies no completed pass. |

The allowance-fixture adjustment preserves the required inequality while reducing sensitivity to regenerated identifier sizes. It is a legitimate strengthening after a surviving mutant, not a changed product threshold.

I independently verified all **14 selected mutant anchors and edit digests** against the current source. Both mutation records’ source digest matches:

```text
f9786ce615b0731f5f881394866ff6c58a66a095286417a3a174033987a0f1bc
```

Product Python/SQL is unchanged from `6475c9d` to `20ec19f`. Nevertheless, the final module log’s working-tree header and the rerun record’s older commit title do not independently bind the final test-tree bytes. Their attribution to the final fixture relies partly on the request. The source digest alone does not bind tests or environment inputs.

I did not rerun the database suite or mutation campaign. An attempted test-module import stopped at its temporary-directory initialization under the read-only environment. Subsequent fixture and oracle probes extracted the relevant method bodies without starting that harness. No repository files were changed.

## Recommendations

**(a) PASS — D4 0.60 and evidence 1.62 are fit for owner ratification as the bounded successor package.**

The round-three specification/evidence-design objection is repaired, the changes remain within the findings, and both maps replay exactly. This recommendation preserves SC-11B-01 and the other recorded open obligations. Ratification would not establish execution of the designed evidence or acceptance of 11b.

**(b) NO-PASS — increment 11b at `20ec19ffd73ad40e3c38109a0a49903076a6d2f9` at this review boundary, even assuming those candidates are ratified.**

The repaired delta has no newly established material product defect. Acceptance still depends on:

1. a completed, applicable regression result—the current whole-suite log is unfinished;
2. owner disposition of **SC-11B-01**, or an explicit owner-defined acceptance scope preserving its unresolved similarity/hub obligations;
3. hash-bound ratification of the candidate package.

F-I11BR4-01 is nonblocking test strengthening. C-10.3-22 remains routed and open. This recommendation does not expand the increment into deferred budget/approval machinery, assembled Gate 1a-core qualification or deployment.

## Recorded-tension search

I searched active/archived workplans and semantic history using D1 1.22/1.20, D2 1.14/1.11/1.7, F-46/F-54, SC-I11A-01–03, SC-R10-A/B, SC-11B-01, F-D122-01 and F625-01. Targeted readings included Owner Questions 16, 17, 19 and 20, the ratification records, D-193/D-194 and the round-three review. This was a locator search followed by targeted reading, not a complete historical rereview.

| Record | Binding and recorded status/applicability | Recorded asserter |
|---|---|---|
| SC-I11A-01–03 | Ordering under D2 §6/core §10.2; D4 absence and valid-time contracts. Questions 16 §8 and 17 §8 retain the questions; D-191 leaves them open. | Astra findings, recorded and discussed by Claude |
| Tagged E2/shared-index interpretation | Core §7.4, D1 F-46.2, annex R5/T148. Questions 16 §11 records competing interpretations and a conditional conflict; Questions 17 §8 records Astra’s preference. D-191 leaves it open. | Claude’s record, including an attributed Astra preference |
| SC-R10-A/B | D2 §2/§7.3 accounting and engine-cap scope. Questions 17 records the challenges; D-191 and semantic history record the subsequent ratified realization and limits. | Claude’s records, attributing observations and owner rulings |
| F-D122-01/F625-01 | Documentary debts associated with predecessor labels/quantity units; retained by D-191. | Earlier Astra findings and recorded owner dispositions |
| SC-11B-01 | D4 §10.7/annex R14. Questions 17 §1 and 20 §3 retain it; D-193/D-194 expressly leave it undecided. | Claude, same-family review |

These are the records’ entries, not new dispositions by this reviewer. No additional previously unraised material D1/D2 tension was established.

The native GitHub issue query failed to connect to `api.github.com`; live issues were not refreshed. Private correspondence was not searched. Conclusions are limited to the accessible records.

## Findings, realized results, variants and persistence

**Material findings:** no new material product defect or empirical scientific/retrieval-quality finding. F-I11BR4-01 is a nonblocking evidence-strength finding. The inherited challenge and incomplete regression remain material to recommendation (b).

**Realized results and null envelope:** I produced deterministic local probe results and reviewed author test/mutation records as gate evidence. Examined: recovery precedence, stored-plan refusal, generated-call bounds, exact normalized token boundaries, fixture independence, the cross-task oracle, change-map replay, mutation applicability and inventory arithmetic. Materially unexamined: fresh database/daemon integration, actual task-balance changes, fresh revocation integration, full regression/mutation execution, production performance, retrieval quality, calibration, comprehensive confidentiality and assembled qualification. Materiality was judged against authority fidelity, eligibility, task accounting, recovery usability and evidence discrimination.

**Variants:** more than one diagnostic variant was evaluated. I executed one submitted product candidate and one in-memory request-check deletion mutant; inspected five production-bound settings for fixture independence; evaluated three filter sizes, seven recovery combinations, three stored-plan/ownership cases, two generated-call cases and one controlled wrong-task oracle case. These were diagnostic probes, with no selected product implementation or held-out dataset. I reviewed **14 distinct author mutants across 15 reported attempts**, including the survivor’s rerun after the fixture change. Earlier author search history was not reconstructed; these counts are not the project’s total search.

**Persistence:** this response is the requested review record. Repository persistence remains with the custodian under the read-only scope; the proposed home is a new round-four review file in `workplans/active/`. No retention or projection behavior changed. Memory supplied a review-workflow reminder only; current identities and authority were rebound from repository evidence.

## Files and SHA-256 bindings

Files were read selectively at relevant sections or through their deltas. Search-only historical hits are not represented as full document reviews.

`W/` = repository `workplans/active/`; `C/` = `.dev/wt11b/`; `S/` = `/home/samjin/.codex/skills/`; `M/` = `/home/samjin/.codex/memories/`. The whole-suite log hash identifies the inspected, incomplete snapshot; the live log may subsequently grow.

```text
0ac5a72b191b17775b3823db9f1983582a292f7cb47ac3ed47146e7e68122a98  AGENTS.md
e5f5b3e6b6a14c01bf500f816b80b11ee12717e202d47e5b1cccdcb3e375ae60  history/SEMANTIC_EVOLUTION.md

e015e874102896246036db6c6e956aca1d5cc3902d1ed9a277adade793b8c8cf  W/UPMS_Review_Request_D4_0_60_Evidence_1_62_Increment_11b_Independent_4.md
4c70d42371258d2844fab0e31a278fd4cb52eadd59d8786a842910f0258e67ca  W/UPMS_Review_Request_D4_0_59_Evidence_1_61_Increment_11b_Independent_3.md
314c0e55777b500b2a3ea491593c90eb1daa59960c7849ee67763b878e60f7fb  W/UPMS_Review_Request_Slice_1a_Core_Increment_11b_Independent.md
cc7ca8295dc35aee966784590f96ff44698f8cc947a1c8e7384fd70655f752e0  W/UPMS_D4_0_59_Evidence_1_61_Increment_11b_Independent_3_Astra_Review.md
47975c8489309a8920ea4eb76db60127e94686669285d5ee79c5f9e9d91d82e8  W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_59.md
e87c56c02c6c3924f24b877a8f3166d68d776616a0aa705e38ab172542c3a1be  W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_60.md
33f6eef55577d35a1dcc535316a68f4c71e15467c9e974d1ecb7e8f476b56c28  W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_60_Change_History.md
c46a9ef3940b85e39cc8c6009d5468a1cd564a40eba42ae670afcaa41d7d42a3  W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_61.md
f614735403548a28eefbeca99043bbb222f5abec72c481ff5807620bf76804d0  W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_62.md
372eb5ceedf0033ac810f4033754d14ac33a8edcb5fc0d0ecfef57e09d3fef31  W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_62_Change_History.md

4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5  W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md
dea6863cde420e9c1726eeba9fc3d71d8e48e30e2c40f307661efd65b216cf61  W/UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md
21594763d9b53333316278093a5fff9e2b5a7a8a21a3855fa6e9b3c0eacff8f5  W/UPMS_Owner_Decisions_Increment_11b_Discover_2026-11-28.md
33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160  W/UPMS_Owner_Questions_16_2026-11-27.md
4c23be6cbbe9554a2f67f82f36d47c6d5dc75c7500fa7f60bad4bded90278809  W/UPMS_Owner_Questions_17_2026-11-28.md
bec18839173783dafe91741de1a1d71a44abac5e652ae44d171bae8de7b73c4b  W/UPMS_Owner_Questions_19_2026-11-28.md
133564647528ad17a243e430e0f74b03512980acd8b3f4682ca6c2d8889ccc0f  W/UPMS_Owner_Questions_20_2026-11-28.md
6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26  W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md
77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a  W/UPMS_Retrieval_Method_D2_Candidate_1_14.md
2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7  W/UPMS_Architecture_Manual_Review_Candidate_6_30.md
be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda  W/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md

4703ff5ef16755daa90bf53bc94f61ecdb2fb44fc85c7e3268632a736675645e  C/src/upms/discover.py
6d9b765998faa8bebc7c943f82f3f3e1b4afdcd3587db64dea0a2750d5553987  C/src/upms/search.py
e202f9acf80a06a0655d943433a013c16221c9e6d84ee9ebfabe9cdaf5c76630  C/src/upms/delivery.py
6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05  C/src/upms/refsize.py
c12f81f9f14597898310198614827f0bd8260f62d864f480eefaa0615430854d  C/src/upms/README.md
7148ec1b474ebd58a8a7903f15fb550065c6f815c50476e076c89595d00fa4a3  C/tests/README.md
0693f0bc9cce202fe7bfc91201b8dd741791a0763855ed92dcb1ce2d2ec4086a  C/tests/test_increment11b_db.py
d6b119d683f2183189b6a542f60b1899c12dc5c22a888d400e0f8c85dd475863  C/tests/test_increment11a_db.py
8887123240360b17821f11440705484bd0725227106e3229a35a95a8bd8a2400  C/tests/review_mutants.py
f0e0c9354db535f56b8037ded66d9cb18bc2795c59d7102e0c3ef280efadc98e  C/tests/review_mutants_result_increment_11b_a3.md
77a1ec71c896451cd0037c2eb13558461cb9cb9099a89d0f1269333fb84ae6a2  C/tests/review_mutants_result_increment_11b_a3b.md

3f583f739dffa0e0b09ec389175531d743d90a504f7e8bb18aaf2e23a15f518c  .dev/wip/c14s/mutdriver.py
2e44bb9554b4176a92e19a9754856de3a086bb2f1c8a55fbaebbcda03aa040cc  .dev/logs/i11b_a3_mod.log
87b6e7dee7860db72549e1de08e0d7f425e6ae455240e6242601b457bce1ac3e  .dev/logs/i11b_a3b_mod.log
5c5ced50b4adca66c98cef72944feaf88f51ca7eb97fff778502ef53dea8ca9d  .dev/logs/wt11b_a3_unix.log

d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364  S/software-design/SKILL.md
2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620  S/software-implementation/SKILL.md
06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6  S/software-design/references/architecture-and-design.md
37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba  S/software-implementation/references/specification-and-implementation.md
ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0  S/software-design/references/testing-and-validation.md
7a6261b72934ec7226dd2bc7f22436b07666466e0955fdd6eda05e8c1cc399a1  S/software-design/references/workflow-and-workplans.md
8fe20778d49d0546a3a9523aaab3ea287dbd50f48ea43af779f30e1b7fc8001d  S/software-design/references/evidence-evolution-and-dependencies.md
584af70c51e2e0a58a2ed432be0c71546c84824e635c47492cdf1ee67d30de3c  S/software-design/references/semantic-definition-and-traceability.md
5e1371be28dc8a07bde317300ab4778ac7f7146566d8ecb3407aff39a7eeb2cd  M/MEMORY.md

446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d  .dev/downloads/o200k_base/o200k_base.tiktoken
```

