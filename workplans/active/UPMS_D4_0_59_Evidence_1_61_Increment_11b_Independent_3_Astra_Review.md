# UPMS D4 0.59, Evidence 1.61 and Increment 11b Review, Independent Round Three (Astra)

28 November 2026 · independent review · read-only

**Recommendations: (a) NO-PASS for the candidate package; (b) NO-PASS for increment 11b at `304c527`, even assuming the candidates are ratified.** The new request-filter validation is correct in the probes performed. Remaining defects concern recovery precedence, stored-plan paths, and evidence discrimination.

**Reviewer and harness:** GPT-6-based Codex, OpenAI family; “Astra” is the requested review label. A more specific backend identifier is not exposed to this session. Local shell inspection and Python probes were used, with the pinned `o200k_base` tokenizer through `tiktoken 0.14.0`. No subagents, database, daemon or integration suite were started. No repository files were changed. This review is outside Claude’s author family; shared specifications, dependencies and author fixtures remain common-mode limitations.

**Governing method:** no task-specific `protocol_version`; SSDP 7.2.1 applies. The software-design review workflow and D4 software-implementation guidance were consulted.

**Subject:** `423fc9f..304c52715d7f4168d276444e8ba322742e392d4d`, including the intervening repairs since round two. The worktree was clean. Inspected changed source and test files matched the committed bytes. Both `423fc9f` and accepted increment 11a’s `fdf9689` are ancestors.

## SERIOUS CHALLENGES and authority dependencies

**No new SERIOUS CHALLENGE is raised.**

**SC-11B-01 remains open.** D4 §10.7 and retrieval annex R14 item 1 retain similarity proposals and hub-orientation obligations that the implementation does not realize. D-193 and D-194 do not dispose of that challenge. X31(n)/C-10.7-3 remain unevidenced. This review neither chooses a query-less similarity method nor accepts omission of those obligations.

**Owner Questions 19 §3 remains open.** Other operations’ recovery defects remain routed to their owners; C-10.3-22 remains `partial`. This review does not authorize their repair or change their acceptance boundary.

D4 0.58/evidence 1.60 remain accepted-current. The requested hypothetical ratification is used only for recommendation (b).

## Findings

### F-I11BR3-01 — Medium: recovery clips the allowance requirement before judging it

**Location:** `C/src/upms/discover.py:317–320`; D4 0.59 §10.7, line 460; evidence C-10.7-7.

Candidate §10.7 requires escalation when the remaining task allowance cannot hold the one-cell page **plus the R-36 margin**, before considering the class limit. The implementation first clips that sum to the class limit:

```python
ask = min(need + search.reissue_margin(need), class_limit)
if remaining is not None and ask > remaining:
```

**Executed counterexamples through the actual recovery function:**

| Page size | Margin | Class limit | Remaining allowance | Actual result | Required by §10.7 |
|---:|---:|---:|---:|---|---|
| 1,490 | 106 | 1,500 | 1,500 | Re-issue with `max_content: 1500` | Owner escalation |
| 1,600 | 112 | 1,500 | 1,550 | No call | Owner escalation |

In the second case, the allowance cannot even hold the measured page, but class clipping suppresses escalation.

These are controlled function-level counterexamples, not measured production pages. The specification expressly includes the over-class branch, and the implementation’s tests exercise it by lowering the class limit.

**Bounded repair:** compare the remaining allowance against the unmodified `need + margin` first. Apply class-limit clipping only when constructing a permitted re-issue. Add tests combining insufficient allowance with a near-class page and an over-class page.

### F-I11BR3-02 — Medium, conditional on retained predecessor plans: stored filters bypass D-194

**Location:** `C/src/upms/discover.py:354`, `372`, `381`, and `293`; I-211’s assertion that the root’s filters “always are” bounded.

`check` validates caller-supplied filters before plan lookup. Continuation and re-issue then replace those filters with stored filters without checking their size. `unexplored` always offers the root-filter call; only the merged-filter call is checked.

**Concrete counterexample:** retain an own-session `discover` plan recorded before D-194 with normalized filters measuring 257 tokens:

```python
{"channels": [" x" * 252]}
```

With controlled persistence/count inputs and the actual candidate dispatch/page construction:

- a direct request with those filters was refused as `plan_invalid/filters`;
- re-issuing the stored plan counted at the current snapshot and assembled a result echoing all 257 filter tokens;
- `unexplored`, with six remaining cells, offered the root-filter call containing those 257 tokens.

The continuation load has the same unchecked assignment; that branch was inspected, not independently executed.

**Applicability limit:** I found no route by which a fresh, normally validated plan created at `304c527` acquires oversized filters. This counterexample requires predecessor state, not corrupting a newly validated plan. The requested delta’s predecessor permitted such state; no exclusion or invalidation of it was established here.

**Bounded repair:** validate stored filters after plan identity/ownership is established and before counting or recording a replacement plan. Check root-filter offers too. Alternatively, explicitly establish and enforce a supported-state boundary excluding predecessor plans; merely assuming the root is bounded does not establish it. Add a retained-plan fixture.

### F-I11BR3-03 — Medium: Q3-8 does not discriminate all clauses marked covered

**Location:** `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_61.md:413`, Q3-8; lines 962–963, C-10.7-6 and C-10.7-7.

Q3-8 names fresh recounting, first-page restart and task charging, but its stimuli do not distinguish several required behaviors:

- **Current snapshot:** no record is committed between the original plan and re-issue.
- **Current eligibility:** no eligibility change occurs between them.
- **The re-issue’s own task:** the prescribed recovery uses the same task; no explicit re-issue changes task attribution.
- **Class-limit interaction:** Q3-8 has no over-class stimulus or combined allowance/class case, although C-10.7-7 marks that obligation covered.

**Concrete counterexample:** a re-issue implementation that restores the old plan’s `snapshot_position` can satisfy Q3-8’s prescribed unchanged-corpus trajectory while violating fresh recounting. Likewise, F-I11BR3-01 passes the ordinary within-margin case when the class limit does not clip the requirement.

A new plan identifier and `reissue_of` do not independently establish fresh eligibility or a fresh population.

**Bounded repair:** extend Q3-8 with an intervening eligible insertion, an intervening restriction/revocation, an explicit re-issue under a different task with release/debit assertions, and the combined class/allowance cases above. Give each a corresponding discriminating mutation. Retain qualified inventory status until the designed stimuli and oracles cover these duties.

### F-I11BR3-04 — Medium: the boundary fixture follows the implementation, and one mutant dies before the request

**Location:** `C/tests/test_increment11b_db.py:940–977`; `C/tests/review_mutants.py`, `c11b_d19_filters_unbounded`; `C/tests/README.md`, D-193/D-194 table.

`at_filter_bound` uses the production `filters_fit` helper to choose its fixture. Its boundary assertions compare against the production `FILTER_TOKENS` constant. It neither constructs exactly 256 tokens nor independently fixes the required threshold.

**Executed observations:**

- At the actual 256-token setting, one fixture invocation produced **237 tokens**.
- In-memory settings of 128, 255, 257 and 512 caused the fixture to adapt to those alternative limits.
- Replacing `filters_fit` with the submitted mutant’s `return True` caused the fixture to fail with `64 entries never reached the filter bound`, **before the test called `discover`**.

Thus the rerun’s failing intended test is real, but its failure does not demonstrate refusal at the operation boundary. The README’s exact-bound claim exceeds what this fixture establishes.

**Bounded repair:** construct deterministic normalized fixtures independently, asserting exactly 256 and 257 pinned reference tokens. Include duplicates, normalization and escaped text to distinguish the measured representation. Mutate the validation call at its consumer, and require failure in the request/refusal assertion rather than fixture construction. Correct the mutant record’s interpretation.

## Candidate and implementation assessment

The candidate texts substantially state D-193/D-194: exclusive `plan_ref`, uniform refusals, fresh execution, provenance, task attribution, compact recovery, normalized filter measurement and bounded generated calls. I found no unrelated change to retrieval ordering, eligibility meaning or D2 accounting.

Their relationships are coherent in the inspected scope:

- §10.1/R-32 continue to govern search re-issue; §10.7/R-38 govern discovery re-issue.
- §10.3 step 9’s task preservation is carried into discovery.
- §10.10 and D2 1.14 retain whole-content accounting for discovery, with `G_ref = 0`.
- R-33 preserves the remaining multi-scope structural limit.
- R-37 extends the compact-recovery claim without closing other operations’ defects.
- R-36 remains a sizing margin, not an exact prediction.

No new plan-reference expiry is introduced; continuation expiry remains governed by §10.9. This review does not establish an additional lifetime guarantee.

**Change maps:** all seven D4 edits and all ten evidence edits replay their predecessors to their successors byte for byte.

**Appendix B:** the stated counts are correct: **715 covered, 31 structural, 22 not-testable, 4 partial, 3 later-slice, 3 owner-blocked; total 778**. Arithmetic correctness does not resolve F-I11BR3-03.

**Independent positive probes:**

- Exactly **255 and 256** normalized reference tokens were accepted; **257** were refused.
- A raw filter object measuring **16,132 tokens**, containing repeated values, normalized to **256** and was accepted. This agrees with the echoed-normalized-JSON contract.
- Oversized filters were refused before the first discovery snapshot access.
- A reference beside oversized or malformed filters returned `plan_invalid/plan_ref`.
- Search supplies its delivery sizer to the sole production `unexplored` call; the merged-filter offer uses that sizer.
- CM-7 measurements using compact JSON were **1,847/1,873 tokens** for configurations 1/2, and **153** for the procedure, within 2,000/1,000.

The round-two refusal-order and `reissue_of` omissions are repaired in the inspected source. This round does not reopen the earlier count/deadline findings.

## Test and run evidence

| Evidence | Assessment |
|---|---|
| Whole suite at `423fc9f` | Log records **1,036 tests, OK, exit 0**. |
| Affected modules | Log records **474 tests, OK, exit 0**; header is `423fc9f+wt`, not an immutable candidate identity. |
| Post-fixture module run | Log records **52 tests, OK, exit 0**; same working-tree-header limitation. |
| Nine selected mutants | Records report eight initial kills, one timeout, then that mutant killed on rerun. F-I11BR3-04 limits the semantic interpretation of the rerun. |
| Whole suite at `304c527` | **Incomplete when last inspected.** At `2026-11-29 04:53:42 UTC`, there was no final test summary or exit marker. |

Both mutant records’ source-tree digest matches the candidate:

```text
4d6caad91c02cc1b380b923a8459b7ee01445fad019fca685b387df36f7054a5
```

This binds Python/SQL source under their recorded digest algorithm; it does not independently bind every test fixture and environment input. I did not rerun the integration suite or mutation campaign.

## Recommendations

**(a) NO-PASS — D4 0.59 and evidence 1.61 as a package for owner ratification.** The direction is substantially expressed correctly, but evidence 1.61 does not discriminate all newly claimed obligations. Repair F-I11BR3-03 in a new frozen revision and reconcile its recovery cases with the precise allowance rule.

**(b) NO-PASS — increment 11b at `304c527`, even with the submitted candidates hypothetically ratified.** F-I11BR3-01 and F-I11BR3-04 remain; F-I11BR3-02 additionally applies wherever predecessor plans remain usable. The current whole-suite run also supplies no completed pass yet.

A later PASS depends on bounded repairs and their discriminating evidence, completed applicable regression, hash-bound authority, and disposition of **SC-11B-01** or an explicit owner-defined acceptance scope that preserves its unresolved obligations. This review supplies neither that disposition nor implementation acceptance. C-10.3-22 remains routed and open.

## Recorded-tension search and disclosures

I searched active/archived workplans and semantic history by D1 1.22/1.20, D2 1.14/1.11/1.7, F-46/F-54, and the recorded finding families SC-I11A, SC-R10, SC-11B-01, F-D122-01 and F625-01. Targeted readings included Questions 16, 17, 19 and 20, D-191/D-192, D-193/D-194, and the prior independent review. This was a locator search with targeted reading, not a complete reread of all historical records.

| Recorded tension | Binding and recorded entries | Recorded asserter |
|---|---|---|
| SC-I11A-01–03 | D2 §6/core §10.2 ordering; D4 absence and valid-time contracts. Questions 16 §8 and 17 §8 retain them; D-191 explicitly leaves them open. | Astra findings, status/proposals recorded by Claude |
| Tagged E2/shared-index interpretation | Core §7.4, D1 F-46.2, annex R5/T148. Questions 16 §11 records competing readings and the conditional conflict; Questions 17 §8 records Astra’s preference; D-191 leaves the question open. | Claude’s record, attributing a preference to Astra |
| SC-R10-A/B | D2 context quantities and engine-cap scope. Questions 17 records the challenges; D-191 records the subsequent ratified package and its stated limits. | Claude’s records, including attributed Astra observations and owner rulings |
| F-D122-01/F625-01 | Documentary debts concerning predecessor labels/quantity units; retained by D-191. | Prior Astra findings and recorded owner dispositions |
| SC-11B-01 | D4 §10.7/annex R14; Questions 17 §1 and 20 §3; expressly left open by D-193/D-194. | Claude, same-family review |

These are reported statuses, not new dispositions by this reviewer. No additional previously unraised material D1/D2 tension was established. The live GitHub issue query failed to connect to `api.github.com`; native issues were not refreshed. Private correspondence was not searched.

**Material findings:** F-I11BR3-01–04 above. No empirical scientific or retrieval-quality finding is claimed.

**Realized results and null envelope:** I produced deterministic local probe results and reviewed author test/mutant results as gate evidence. Examined: normalization and boundary measurement, refusal precedence, recovery selection, controlled stored-plan dispatch, generated calls, fixture behavior, change-map replay, inventory arithmetic and tool-definition sizes. Materially unexamined: fresh database/daemon integration, real task debiting and revocation trajectories, full regression/mutation execution, production performance, retrieval quality, calibration, comprehensive confidentiality and assembled gate qualification. Materiality was judged against authority fidelity, eligibility freshness, executable recovery and evidence discrimination.

**Variants:** one submitted product implementation was executed in local probes; predecessor deltas were inspected. Fixture-only probes evaluated five bound settings—128, 255, 256, 257 and 512—and the always-true helper mutation. Three recovery parameter combinations were evaluated. These were diagnostic variations, with no selected product implementation and no held-out dataset. Nine distinct author mutants were reviewed; one had two reported attempts. Earlier author search history is not reconstructed.

**Persistence:** this response is the requested review record. Repository persistence remains with its custodian under the read-only scope. No retention or projection behavior changed.

## Files and SHA-256 bindings

Files were read selectively at the relevant sections. `W/` means repository `workplans/active/`; `C/` means `.dev/wt11b/`; `S/` means `/home/samjin/.codex/skills/`; `M/` means `/home/samjin/.codex/memories/`. Search-only historical hits are not represented as full document reviews.

```text
0ac5a72b191b17775b3823db9f1983582a292f7cb47ac3ed47146e7e68122a98  AGENTS.md
e5f5b3e6b6a14c01bf500f816b80b11ee12717e202d47e5b1cccdcb3e375ae60  history/SEMANTIC_EVOLUTION.md
4c70d42371258d2844fab0e31a278fd4cb52eadd59d8786a842910f0258e67ca  W/UPMS_Review_Request_D4_0_59_Evidence_1_61_Increment_11b_Independent_3.md
354117da5569587e22368d4fdf0d8c91d5dd9c2c768600ddeb6c4e64818697ac  W/UPMS_Slice_1a_Core_Increment_11b_Independent_2_Astra_Review.md
21594763d9b53333316278093a5fff9e2b5a7a8a21a3855fa6e9b3c0eacff8f5  W/UPMS_Owner_Decisions_Increment_11b_Discover_2026-11-28.md
133564647528ad17a243e430e0f74b03512980acd8b3f4682ca6c2d8889ccc0f  W/UPMS_Owner_Questions_20_2026-11-28.md
bec18839173783dafe91741de1a1d71a44abac5e652ae44d171bae8de7b73c4b  W/UPMS_Owner_Questions_19_2026-11-28.md
4c23be6cbbe9554a2f67f82f36d47c6d5dc75c7500fa7f60bad4bded90278809  W/UPMS_Owner_Questions_17_2026-11-28.md
33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160  W/UPMS_Owner_Questions_16_2026-11-27.md
4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5  W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md
dea6863cde420e9c1726eeba9fc3d71d8e48e30e2c40f307661efd65b216cf61  W/UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md
6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26  W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md
77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a  W/UPMS_Retrieval_Method_D2_Candidate_1_14.md
2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7  W/UPMS_Architecture_Manual_Review_Candidate_6_30.md
be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda  W/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md
e431d4759c71f2a5ad0173a97c78ef51392880375db0d55d6411df643a9f56a7  W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_58.md
47975c8489309a8920ea4eb76db60127e94686669285d5ee79c5f9e9d91d82e8  W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_59.md
a5450dcacdc09ff33a33c159b858d7d63435ac44350978bd6999358b46f44bad  W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_59_Change_History.md
53ba601e5c8a1d73da1053a39e7bc4e6bda79a108ad19e7227b419d35b84bdd2  W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_60.md
c46a9ef3940b85e39cc8c6009d5468a1cd564a40eba42ae670afcaa41d7d42a3  W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_61.md
fe0966e8093f59642db70f5166f39ec456632cc80b83458346ad4900c8216e96  W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_61_Change_History.md

1df005147aa51e843cb93b9085b32b867a5313df1ec48ff52fd6416afc5c96c7  C/src/upms/discover.py
6d9b765998faa8bebc7c943f82f3f3e1b4afdcd3587db64dea0a2750d5553987  C/src/upms/search.py
e202f9acf80a06a0655d943433a013c16221c9e6d84ee9ebfabe9cdaf5c76630  C/src/upms/delivery.py
6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05  C/src/upms/refsize.py
eaa04703ed6f6731c6561fcfd259fef09ebb704a6adc00674633dd5cc749780c  C/src/upms/daemon.py
32a89f3ce966b57ebefffb93ba2175a348dcb903e7c35607fd887b6afad520bf  C/src/upms/mcp.py
3e986dceadb64e116239b241e7cf0a9bcba87c5cf4dd7ab4a70c10d5230507bc  C/src/upms/authz.py
80bbb40a017bffcae647d6f6e4f8d3fff9914413b53b56e0351de7c5bed5d50d  C/src/upms/errors.py
917acb4e8a44f8b03473cf9647c9a77cf1076a1af2c82c3a9f2282fda8bb5de3  C/src/upms/README.md
334a3f9da79d87ed78f89d6b158a96433295afdc7471d0e4506ef2d3b7fc42e3  C/tests/README.md
e3f331baa5ac26a39148ffa086996dc62aa27395ee26077bd91f6e3ec66016e1  C/tests/test_increment11b_db.py
d6b119d683f2183189b6a542f60b1899c12dc5c22a888d400e0f8c85dd475863  C/tests/test_increment11a_db.py
82cd1f0a930ea71a4c6f43451f549f55a4f3c1682d3ccfa3dff6fcb33c645801  C/tests/review_mutants.py
f0b2d46307947de85153304943e118efe4b344b03242f54aa62eb66410741a79  C/tests/review_mutants_result_increment_11b_d194.md
743b14000ec9a6f35d55065aeea7745c1bb44c411a1c9070a031d7f5f9e012ed  C/tests/review_mutants_result_increment_11b_d194b.md

07d8bd486fa64901cf6a9bd2b4f7b93919961ef7ed02c3bbcc06e51a050c3f7a  .dev/logs/wt11b_a2_unix.log
4805ed3e7f0edf6abbb16b1b093c8c932447ece68509c381495fc150556ddb4d  .dev/logs/i11b_d194_mod.log
29fa17baa02642add5690659686b9c38f20272d3b1406190f473f35ffcc4079a  .dev/logs/i11b_d194b_mod.log
c24e439fb0082411a3c53db63f0aa056446bd10f120a63504d277dae48e64973  .dev/logs/wt11b_d194_unix.log
446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d  .dev/downloads/o200k_base/o200k_base.tiktoken

d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364  S/software-design/SKILL.md
06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6  S/software-design/references/architecture-and-design.md
7a6261b72934ec7226dd2bc7f22436b07666466e0955fdd6eda05e8c1cc399a1  S/software-design/references/workflow-and-workplans.md
ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0  S/software-design/references/testing-and-validation.md
37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba  S/software-design/references/specification-and-implementation.md
2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620  S/software-implementation/SKILL.md
5e1371be28dc8a07bde317300ab4778ac7f7146566d8ecb3407aff39a7eeb2cd  M/MEMORY.md
```

The running whole-suite log hash binds only the observation at `2026-11-29 04:53:42 UTC`. Memory supplied review conventions only; current authority was verified locally.

