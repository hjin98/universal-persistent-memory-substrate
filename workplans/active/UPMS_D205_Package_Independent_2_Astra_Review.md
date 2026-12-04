3 December 2026 · **D-205 package, independent review, round two**  
**Reviewer/asserter:** Astra, OpenAI GPT-6-family Codex, AI.  
**Governing method:** SSDP 7.2.1.

This review challenges Claude/Opus 5.5’s repairs from outside the author’s model family. It is not independent corroboration of the earlier OpenAI review. Common-mode limits include shared specifications, historical reviews and author-selected fixtures. No subagents were used.

| Subject | Decision |
|---|---|
| **(a) D4 0.71, evidence 1.73 and bench plan 1.4** | **NO-PASS** |
| **(b) Core and retrieval annex 6.32** | **PASS for the bounded revision reviewed** |

The statistical challenge below blocks (a). The window-definition and evidence gaps also require repair. Core §5.4 now bounds the confidentiality exception appropriately; no separate blocking defect was established in the core/annex changes.

These are technical review decisions, not owner ratification, implementation acceptance or gate qualification. D2 1.15 is unchanged; this review supplies no reason to reverse its previous, bounded PASS.

**SERIOUS CHALLENGE SC-D205-R2-01 — High — A constant empirical sample is not a zero-uncertainty population result.**

**Location:** evidence 1.73 §6.6, new constant-sample rule; core §15.2’s regression and uncertainty condition.  
**Route:** the evaluation’s statistical-method owner, D2, followed by the evidence-specification owner. This challenges the proposed estimator rule, not D2 1.15’s delta repair.

The new sentence assigns a constant sample the interval `[constant, constant]`. That describes the empirical bootstrap distribution, but does not establish a 95% confidence interval for the population mean. Labeling it “degenerate” does not make it safe to use as a passing gate bound.

**Concrete counterexample:**

- Consider an allowed category with ten independent episodes.
- Let paired completion difference `D = baseline − UPMS` equal 1 with probability 0.06 and 0 otherwise. Repeated runs within each episode can have identical outcomes; the three-run averaging does not exclude this population.
- The true regression is **six percentage points**, exceeding the five-point margin.
- All ten observed differences are zero with probability  
  `0.94^10 = 0.5386151141`.
- On that sample, the proposed interval is `[0, 0]`, so the category passes the regression condition.

Thus this rule certifies the regression bound on over half the samples from this failing population. Strong UPMS improvements in other categories can satisfy the primary improvement condition; this is not merely an irrelevant interval-reporting defect.

For perspective, in this Bernoulli subcase, the one-sided exact 95% upper bound after zero events in ten trials is approximately **25.89%**, not zero. This calculation illustrates the missing uncertainty; it is not a proposal to apply a binomial interval indiscriminately to every completion-score distribution.

BCa’s acceleration is undefined for this degenerate case. SciPy’s documentation likewise warns that degenerate bootstrap distributions can produce undefined BCa endpoints and require another method or further examination. [SciPy bootstrap documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html)

**Bounded repair:** retain the constant empirical value as descriptive output, but do not automatically qualify the gate from its point interval. Preregister either:

1. an applicable, justified uncertainty bound for the bounded paired scores, including degenerate samples; or
2. an inconclusive outcome when the required uncertainty bound cannot be established.

Validate the decision with rare-regression populations, including the counterexample above, as well as constant positive, negative and zero samples. A sample-size minimum alone is not a justification for zero uncertainty.

**The other statistical changes:** requiring every fully applicable baseline to satisfy the regression bound prevents the particular baseline-selection masking described in F-16C1-02. Half-weighting ties and exact rational comparison of score means address the reported directional tie and floating-point problems. Frozen-roster checking is also appropriate. These improvements do not repair the constant-sample inference.

Baseline applicability must be frozen independently of observed success: an unexpectedly missing B0/B1 result is incomplete evidence, not permission to turn that baseline into a nongating partial comparison. B2’s predefined “history does not fit” cases are a different condition.

**F-D205-R2-01 — Medium — The window rule leaves a consequential token-to-source-coordinate reconciliation implicit.**

**Location:** D4 §9.7 item 3; CH-1; bench factor C0.  
**Route:** D4 specification and evidence.

Token ordinal and source-character position are not interchangeable for the named tokenizer. Several tokens can map to the same original character.

I checked the locally available `multilingual-e5-small` tokenizer asset, without loading model weights or product code:

- Asset: `.dev/downloads/multilingual-e5-small-614241f/onnx/tokenizer.json`
- SHA-256: `0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39`
- Tokenizer library: `tokenizers` 0.23.3
- Special tokens, padding and truncation disabled for the window-text calculation.

For `"㌕" * 300`, the whole text produces 901 tokens. Multiple tokens share each character’s source range. Two scratch readings of the new prose give:

| Reading | First three half-open source-character ranges |
|---|---|
| Carry the selected token ordinal forward after mapping its boundary to a character | `[0,85)`, `[74,159)`, `[149,234)` |
| Reconcile the token position with the moved source-character boundary before counting again | `[0,85)`, `[74,159)`, `[148,233)` |

In the first reading, windows two and three overlap by ten characters. That overlap tokenizes alone to **31 tokens**. Each full window still tokenizes to 256; none required the standalone-count shortening loop.

The explicit “at least 32” postcondition rejects the first output. I am **not** claiming both outputs satisfy the complete contract. The remaining defect is that the executable prose does not explicitly reconcile the token cursor after a character-boundary adjustment, although that reconciliation changes subsequent byte ranges. A reference implementation can silently supply this missing choice.

**Bounded repair:** define the token/source-boundary relationship after every adjustment, including duplicate or overlapping source offsets. Specify which reconciled position determines the next window and the subsequent 256-token count. Pin the expected ranges and overlap counts for this fixture, and test progress and complete terminal coverage.

I observed no nonprogress in the four strings run through the two scratch readings. That is limited diagnostic evidence, not a termination proof. Nor does it establish the claim that incumbent windows remain unchanged outside the named exception: no production/reference-chunker equivalence run was performed. The candidate’s assertion that no deployed index holds affected windows remains author-reported.

**F-D205-R2-02 — High — The generation repair lacks discriminating coverage for stale producers and deferred detection.**

**Location:** D4 §§8.3, 9.3, 9.5, 12.3 and 14.6; evidence Q4-5.  
**Route:** D4 and its evidence specification; preserve D2 §§3.4 and 4 and annex R6.

The added log fields repair the original replay-data omission. Sequential corrections now have a recoverable span, tag and generation.

Q4-5 nevertheless exercises corrections sequentially, followed by detection, restart and restore. It does not exercise the generation boundary against a pending producer, merge or rebuild. Its detection call is over an already corrected span, where the rule simply prohibits overwriting the correction.

**Discriminating trajectories still missing:**

1. Start analysis or a rebuild under generation 0; pause before publication.
2. Commit and acknowledge a language correction to generation 1.
3. Resume the old producer or a merge containing its output.
4. Query before and after current-generation reanalysis.

A mutant that stamps stale output with the current generation at publication, or loses the original generation during a merge, can pass the sequential Q4-5 while admitting stale derived state.

There is a separate affected path:

1. Capture a span during containment: `und`, deferred detection, generation 0.
2. Build its permitted fallback E1 representation.
3. Complete restore review; detection changes its tag and reanalyzes it.
4. Interleave the old fallback producer with the detected-language producer.

Section 12.3 expressly advances generations for **corrections**. Section 8.3’s deferred detection is not expressly governed by that transition. A generation-0 fallback and a generation-0 detected-language output must not become indistinguishable current representations.

Stale dictionaries also matter: merely rejecting old postings does not establish that a segment still covers the current analysis for delta and pruning purposes. D2’s stale-summary rule already forbids a false-negative prune; this finding does not propose weakening that parent contract.

**Bounded repair:** state how all analysis-changing tag transitions preserve freshness—through the same generation mechanism or an equally explicit atomic replacement/publication rule. Extend Q4-5 with paused producers, merge and rebuild publication, deferred detection after containment, and queries during the reanalysis gap. Check both rejection of obsolete output and honest delta/unevaluated coverage.

Also scope §12.3’s following generic “old revision/replacement” barrier paragraph explicitly to its applicable correction variants. The language-specific paragraph preserves vectors and other spans; the generic paragraph should not appear to withdraw those same representations.

This is a specification/evidence closure finding, not an observation that any excluded implementation has this defect.

**F-D205-R2-03 — Medium — Q4-1 still omits the surviving-void-row startup branch.**

**Location:** evidence Q4-1(c)–(e); D4 §14.2 steps 3–4 and startup resolution.  
**Route:** evidence specification.

Q4-1 now correctly distinguishes an undecided restored operation from an ordinary-startup operation. Branch (h)’s `restore_unresolved` containment repairs the principal first-round oracle error.

However, branch (c) exercises failed revalidation **without an existing outcome row**. Branch (d) exercises a surviving committed row. Neither exercises a surviving **void** row whose decision entry was not yet durable.

**Failing trajectory:**

1. Append the operation.
2. Fail a rechecked precondition.
3. Commit the separate canonical transaction containing the void outcome and terminal result.
4. Crash before appending its `void` decision.
5. Restart and retry.

A mutant that handles committed rows correctly but ignores or recomputes a surviving void outcome can pass the listed branches. It can return a different receipt or reconsider an operation already terminally refused.

The cancellation fixture in (c) needs qualification too. Its deletion has already reached `execute_at`; ordinary `cancel_deletion` then returns `deletion_too_late`. Artificially setting a cancellation state can be useful fault injection, but is not evidence of a reachable late-cancellation operation.

**Bounded repair:** add the surviving-void-row crash cut and assert the original terminal receipt, no original operation effect and exactly the required decision. Exercise revalidation failure through a permitted state change, such as authorization or target-set change, or label the synthetic state injection and separately test refusal of late cancellation.

**F-D205-R2-04 — Low — The inventory and mutant labels retain superseded retention/quota claims.**

**Location:** evidence C-9.2-13, C-16-23 and Q4-6’s mutant column.

- C-9.2-13 still says request text and offered labels are “not retained,” although canonical plans and recorded offers are now permitted.
- Q4-6 still names “The label retained” as a mutant, although its oracle permits retention in the encrypted offer record.
- C-16-23 still describes barriers proceeding while replacement text is refused, without the new whole-operation refusal distinction.

**Trajectory:** a conforming retained offer is classified as a mutant; an implementer following the inventory can preserve the superseded partial-correction behavior.

**Bounded repair:** align these summaries with the repaired operative clauses. This is not a new objection to the chosen retention or quota policy.

**Disposition of the first-round findings**

| First-round finding | Round-two assessment |
|---|---|
| **SC-D205-01** | **Repaired for this revision.** Core §5.4 confines the exception to the single-human-user slice, names AC1/F3 and withholds authorization for shared-principal scopes. D4 §12.1 agrees. |
| **SC-D205-02** | **Technical contradiction repaired.** Transient vectors/inference copies are distinguished from retained plans, offers and committed labels. The narrower interpretation of B16 still needs explicit owner consideration at ratification; D-205 did not already decide that departure. |
| **F-D205-01** | **Replay fields repaired; lifecycle/evidence closure incomplete**, as F-D205-R2-02 explains. |
| **F-D205-02** | **Restore-containment oracle repaired; startup coverage incomplete**, as F-D205-R2-03 explains. |
| **F-D205-03** | **Named evidence-design gaps substantially repaired.** Q4-2 now observes unfinished/failed purge, archive pins and physical-copy boundaries; Q4-3 uses fresh states and verification refusals. This is not executed physical-erasure or recovery evidence. |
| **F-D205-04** | **Repaired in the intended cases.** Long renderings, later-window retrieval and concrete Markdown fixtures are now required. Window-rule closure remains separately open. |
| **F-D205-05** | **Repaired in D4 and Q4-6.** Replacement correction is refused whole before logging or withholding. Inventory wording remains F-D205-R2-04. |
| **F-D205-06** | **Repaired.** Occurrence time is explicitly null for this slice; token scope set is contextual metadata; the abbreviated delta definition now includes used segments. |
| **F-D205-07** | **Partially repaired.** Complete heading source lines and bench bindings are reconciled; the remaining window-coordinate issue is F-D205-R2-01. |

For Q4-2’s physical-copy realization, inspections must operate on the recoverable representation, accounting for backup encryption and storage encoding, with a known-positive retained-copy control. Failure to find a byte string in encrypted files cannot establish absence of a recoverable wrapped key.

A2’s key-removal design remains the explicitly proposed alternative to the separate-store recommendation the owner adopted. The stronger Q4-2 makes that alternative more reviewable; it does not convert it into an already ratified mechanism.

**Input binding and integrity**

All paths in the following tables are relative to `workplans/active/`. Every supplied hash matched on entry and again at closeout.

| File | Verified SHA-256 |
|---|---|
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_71.md` | `b97ff525aef699d0a947de2197989f41a2f30ffe729b9c190df1eb8b6936d798` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_71_Change_History.md` | `5953a410184a0d76e29d88b45f6aef439c765c27d8d0467f4d3e8bf73a05a7f9` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_73.md` | `451af779bedb7b35c6153ab85e3076de06fdf3b3ce725cb5531360df7f87094f` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_73_Change_History.md` | `426f1cdc47dbf2a39f268cfba200cd03a6de12e477cb76ca5e80dd343ab97a37` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_4.md` | `09c3305d18c85d29cf22619dc4bfb11c1c2bddaec64fc5cbf04c129742b753b5` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_4_Change_History.md` | `aa369f8a1d646424d0d1f72a940cbae81476fca7f3e6ab8ea385bd18aa4523a9` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32.md` | `85729d1af6f070818da1cd30c2b1948849b94bbe4bd41448867de65a8551b7bb` |
| `UPMS_Architecture_Manual_Candidate_6_32_Change_History.md` | `b362cb4b6ec7b1a0f8c332fddf9e2abbb7bc148bb9a478a16c29233456ba95ff` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| `UPMS_Architecture_Manual_Candidate_6_32_Annex_Retrieval_Scale_Change_History.md` | `002944833fce20b8cc5bba9902a02d5d7cf491985680e7330ba6e9de0bfee8f4` |
| `UPMS_D205_Package_Independent_Astra_Review.md` | `6fa01a2c8542b1da97066f2ae96f072422fbb2e82d29e9659990306db0f03a68` |
| `UPMS_Retrieval_Method_D2_Candidate_1_15.md` | `03e51b808eda3693cb7884dc93ae96c2798d3d1e9a57719cbbcf05bce871599a` |

All five change maps replayed **byte for byte**, with each replacement matching exactly once:

| Transition | Edits | Verified predecessor SHA-256 |
|---|---:|---|
| D4 0.70 → 0.71 | 21 | `afdc8708e41370e589e904dde298bd64267a7bf354125bcb79fac2e404db058a` |
| Evidence 1.72 → 1.73 | 16 | `b29fce26fe159bd2b08a03667581a6740da4466daf37627e383b16afa6844702` |
| Core 6.31 → 6.32 | 6 | `7b963209f14a223ef2dddeca8927bcd38b7c025eb09a4baf7832640e96635709` |
| Retrieval annex 6.31 → 6.32 | 4 | `479f2fdd1a9fa4a88c0aec70c9b71dec6993060b2c2550ecdf499b2485675aee` |
| Bench 1.3 → 1.4 | 7 | `6295d75a0c346a7653c38c88983702a38ddc108875ef59ad90087c43075e372b` |

The predecessor filenames are those identified in the respective bound change maps. Core §7.4 is byte-identical between 6.31 and 6.32. The retrieval annex’s rules from R1 onward are also byte-identical. D2’s retained 6.31 front-matter reference therefore does not conceal a change to those inspected contracts.

The accepted baselines were checked against the ratification records, not inferred from candidate titles or frozen status lines:

| File | Verified SHA-256 |
|---|---|
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_14.md` | `77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a` |
| `UPMS_Architecture_Manual_Review_Candidate_6_30.md` | `2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_69.md` | `0b4aa1f07119425b1ea6e6722d93df41a084844bdae70f9252a164ac4b1e06c5` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_71.md` | `b18c1cdfc581bcf6e0239c93c3f32930c9df25fbccc9ac3297da0795b31c8f77` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md` | `dea6863cde420e9c1726eeba9fc3d71d8e48e30e2c40f307661efd65b216cf61` |
| `UPMS_Owner_Ratification_D4_0_69_Evidence_1_71_Increment_11d_2026-12-03.md` | `35336f6a949906bd21d1fe83e7726223d7127f5e60d6915b579ce4a2a0b83625` |

Additional decision-bearing records checked:

| File | Verified SHA-256 |
|---|---|
| `UPMS_Owner_Decision_Open_Rulings_2026-12-03.md` | `4f2ac490079a77ff57b24aed112ad0194bb55f70e71813a8866a6e62fb92ffb6` |
| `UPMS_Owner_Questions_25_2026-12-03.md` | `497f3789860e098109c3c1c45c00022d936d132ca4cd83187c372aae446ed6c4` |
| `UPMS_Review_Request_D205_Package_Independent_2.md` | `e3b5b5db0bb9bb1bf1a70be43ef8a52770ade80f2e41eb7617d92b605d9460f8` |
| `UPMS_Slice_1a_Core_Increment_16c1_Claude_Independent_Review.md` | `057a6506183fb4d669b80572ac03d43e39c4839ec0370e6032c257de279b1193` |
| `UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_D2_1_7_Independent_Review.md` | `9c6e96ad98f0fe13376c7c64552785d8eb24cb9d86f79e3b139655e54395a7c8` |

Appendix B still contains **798 distinct identifiers**: 735 covered, 32 structural, 22 not-testable, three later-slice, three owner-blocked and three partial. Those are designed-evidence classifications, not executed passes.

The product-inspectability boundaries examined in D1 §11 and core §17.2 remain distinct. This review accepts no beyond-deliverable product surface.

**Material findings and realized-results envelope**

The material findings are **SC-D205-R2-01 and F-D205-R2-01–04**. Their materiality is respectively false statistical qualification, non-unique executable window interpretation, insufficient discrimination of stale analysis, omitted recovery outcome coverage and contradictory evidence summaries. No empirical retrieval-quality improvement or degradation was established.

This work **prepared ratification evidence** and produced realized diagnostic results: hashes, exact map replays, inventory counts, elementary statistical calculations, tokenizer outputs and comparisons of two scratch readings of the window prose.

It ran **no database suite, daemon, restore, purge experiment, embedding model, production chunker or comparative benchmark**. It reviewed no code in `.dev/wt*`. Historical execution claims in the first review, Claude’s 16c-1 review and the language-tagging record were considered as attributed reports, not independently reproduced results. A short author correction note under `.dev/wip/i16c/s16c3_chunker/` was inspected for context; it was not treated as compatibility proof.

Materially unexamined areas include actual generation/publication concurrency, physical backup recoverability, production window equivalence, empirical interval coverage for the eventual study design, generator validity, human adjudication, model-judge validity and assembled gate qualification.

No files were changed and no Git publication action was taken. This response is the complete record for the user-designated saving step; I do not claim to have written the destination file.

**Variants evaluated**

The documentary comparison covered five successor texts and their five immediate predecessors, with the unchanged D2 text and first review bound separately.

The diagnostic tokenizer work examined **ten distinct synthetic strings**. Four were evaluated under **two scratch interpretations** of the token/source-coordinate rule. These were falsification probes, not selected retrieval configurations. The statistical counterexample used one explicitly constructed rare-regression population plus its elementary probability and zero-event bound calculation. No study data, held-out episodes or model outputs were used for selection.

Earlier author/reference-chunker alternatives and the study-program review’s searches were not reconstructed completely. Their total search history remains unknown; the local counts above are not a whole-project variant count.

**Recorded-tension search**

I searched the local workplan index, active review/question/decision records and semantic history using the current and predecessor D1/D2 identities and relevant anchors: D1 F-39/F-43/F-44/F-46/F-49; D2 pruning, exactness and evaluation sections; SC-I11A-01–03; SC-I16C1-01; F-16C1-02 and -07–09; F621-01; F625-01; F-D122-01; and language-tagging, recovery, bootstrap and constant-sample terms. Targeted reading followed the searches. This was not an exhaustive rereview of every historical record.

| Record/binding and native asserter | Recorded entries and revision-scoped assessment |
|---|---|
| Claude’s 16c-1 review, F-16C1-02 and -07–09; evidence §6.6 | Records baseline masking, unbound analysis inputs and unresolved tie/constant-sample choices. Evidence 1.73 proposes their disposition under D-147. **Applicable:** several repairs are sound; the constant-sample choice is challenged here. The record is evidence, not a ruling that its proposed statistical remedy is valid. |
| Same review, F-16C1-05; D2 §10.6 | Records shared facts/seeds as an independence defect. The older D2 1.7 review explicitly left instantiated episode independence and binomial-model applicability unverified. **Applicable to later study qualification; not closed by this package.** |
| Same review, SC-I16C1-01/F-16C1-10; D2 context cost and `k*`, evidence §6.4 | The earlier package proposes the documentary cost repair. **Unchanged in round two.** No implementation or witness-search qualification inferred. |
| Original Astra retrieval findings, later recorded by Claude in Questions 16 and 25; D2 ordering and D1 coverage/absence descendants | Earlier records carry open ordering, absence and valid-time questions; D-205 adopts revision direction. **Applicable:** the present review retains that direction and the first review’s bounded assessments. Direction is not ratification or runtime closure. |
| Language-tagging-cost record, Claude/Opus 5.5; D4 0.48 §§8.2–8.3 and core 6.29 latency targets | Recorded **open**, based on single-host synthetic timings, with real prose and non-Latin behavior unmeasured. **Review-required for language-processing qualification.** No performance disposition supplied here. |
| Core 6.25 closure ledger, Astra; F621-01 and later annex T148/T167 | Older ledger records the oracle issue **open**; later annex text supplies the resource-outcome qualification. **Retain both entries:** documentary reconciliation is not an executed confidentiality pass. |
| Same ledger and ratification records; F625-01 and F-D122-01 | Owner-carried editorial debts remain recorded. They are not silently closed or promoted into new runtime blockers here. |
| Same ledger; TE-R11, TE-R17, V4-12 and V4-15 | Recorded **open** propagation, terminal-warrant and integration obligations. Outside this bounded revision; no global closure inferred. |

These applicability assessments are **AI/Astra’s proposed assessments** for this revision. They do not alter native finding statuses or exercise owner authority.

The live GitHub issue query failed to connect to `api.github.com`. Current native issues, private correspondence and the excluded worktrees were not searched. Those are coverage limits, not evidence that no further tension exists. Memory supplied review-format discipline only; current authority and substantive findings were checked from the present files.

