# UPMS Core 6.22 and D2 1.8 Independent Review

**Model family:** OpenAI GPT  
**Model name:** Codex, based on GPT-6; the exact deployed model identifier is not exposed in this session  
**Date:** 6 November 2026  
**Repository baseline:** branch `upms-candidate-6-d1-formulation`, HEAD `228850aaeb66e8fca657cc40baff3204c8bcc5fb`

I am the **same reviewer and family** as the reviews of Gate 0 packages **0.1 to 1.8**, the **D2 1.4 to 1.7** reviews, the **6.18 to 6.21** reviews, the **6.4 to 6.8 and 6.12 to 6.17** reviews, the **6.11 cross-check** and the **three design-note critiques**. **This review is not blind.** I am outside the author’s Claude family. Repeated exposure creates anchoring and common-mode limits. No subagents were used.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. Software-design and numerical-algorithm-design guidance was applied.

## Input identities and coverage

I read the request first. Before substantive review, I checked its supplied hash and all 23 directly bound files using `sha256sum`: **24 matches, no failures**. I repeated those checks at completion. HEAD remained unchanged.

The following filenames are relative to `workplans/active/`, except paths beginning with `probes/`.

| Reviewed input | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Candidate_6_22.md` | `9f26857683b71c5b82d94a9d6229a6e9955213bc98a27d5eb95363616d432547` |
| `UPMS_Architecture_Manual_Review_Candidate_6_22.md` | `d769abf6ee45f8928d1d187894ef49011d30a633a62c904073302187541878d8` |
| `UPMS_Architecture_Manual_Candidate_6_22_Change_History.md` | `db1cba8515abaa4bf6e33703de8c0682ee296c9afe27c6b99adecca7f5085b73` |
| `UPMS_Retrieval_Method_D2_Candidate_1_8.md` | `9649f0f5f01608d8b672b9d611d3bb7a3cbe3b2f03d8f6e8da13c3a7a754c7c1` |
| `UPMS_Retrieval_Method_D2_Candidate_1_8_Change_History.md` | `741dc0d3ccc351c103b9918d1941aa1c368ec016bd0bc655962daaa374a5d7bd` |
| `UPMS_Gate0_Probe_P11_OMP_2026-11-06.md` | `132591bb63ac2650085a0670d28a0313a6717e3aca5d9d82bdfb48b7d482059b` |
| `probes/gate0/p11_omp_assembled.ts` | `e1275a62336bad43a460441ce05a168ba9615c329b599e83e099f306462e73f0` |
| `probes/gate0/results/p11_omp/log_b_inj1.jsonl` | `3681a0b649ae182b8b7595e5b69948543a11f5c493f537a551ce1635d74dcb9e` |
| `probes/gate0/results/p11_omp/log_inj0.jsonl` | `208453e25f2d61deee42b4ac10cb78bfe3e96ea30a59c498c6fd7c672cd51798` |
| `probes/gate0/results/p11_omp/log_inj1.jsonl` | `60acd50b44f5084b04daae740f2751f28602a54e68b386819f488d8578e48387` |
| `probes/gate0/results/p11_omp/omp_version.txt` | `725b18ebc2af2d5890786d3322c05a13c670630d1b8206076a51718dd4dffb22` |
| `probes/gate0/results/p11_omp/out_b_inj1.txt` | `2c3fb94b26d903dc14b8e665ff36ac8e88b85ab3131e4d12f9f7f72f23887bac` |
| `probes/gate0/results/p11_omp/out_inj0.txt` | `fcf33dfbe13c2354bf0e1b063f9fb422747a46cee00b7420bceff2b81457b345` |
| `probes/gate0/results/p11_omp/out_inj1.txt` | `270dac7c54a6d8a8419eae9cf0a7636e5742509b8ae7e66effca305adb524b3e` |
| `probes/gate0/results/p11_omp/run.sh.txt` | `4461c1d5c5d3eec18c666b087224702d97e2cf1a2cd3ca95ba204de1d08cb750` |
| `UPMS_Owner_Decisions_Context_Modes_2026-11-06.md` | `0ecd3ec50c9c72e930a788c3215b95580916661ece5bab15a002805787fc84a8` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06_Revision_2.md` | `395857a7f56e068f03400e8997c529044feabaf2f74e74a9770c8e65f88588a8` |
| `UPMS_Gate0_Specification_1_8_Independent_Review.md` | `264a47d52e7a5548cb793098c32e2fcc8ef9d403534951a3076414ece76d4d58` |
| `UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md` | `594c0631bf32a5ab06ebce8882c34743d01f8fc0a8732e887a25810e1a112805` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` | `790ffd765376dacb0b90b0c658d4b8fa180963220b0fc7611fc4cd1bd72aaf21` |

Additional repository inputs:

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `9aa6e0b0d9b0fb92cfc629ed05da6b222d0150830f13e749d2799b4190e0e1e4` |
| `workplans/README.md` | `10f633f2f92a57a8877ccff7fe858b4d1466720c3d269ade88de5ce989b547c3` |
| `history/SEMANTIC_EVOLUTION.md` | `c1037eac41a2e8f113364273493e5837049083f35434a428a5002f45973e1692` |
| `workplans/active/UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| `workplans/active/UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |

Procedural sources, relative to `/home/samjin/.codex/`:

| File | SHA-256 |
| --- | --- |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `skills/software-design/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `skills/software-design/references/evidence-evolution-and-dependencies.md` | `8fe20778d49d0546a3a9523aaab3ea287dbd50f48ea43af779f30e1b7fc8001d` |
| `skills/software-design/references/semantic-definition-and-traceability.md` | `584af70c51e2e0a58a2ed432be0c71546c84824e635c47492cdf1ee67d30de3c` |
| `skills/numerical-algorithm-design/SKILL.md` | `4de404bb9c1e24e82e0d26806b35a01b43b933e63294a54492769d6b6ec2826d` |
| `skills/numerical-algorithm-design/references/numerical-algorithm-design.md` | `f41f73eb5d3acb09ce7138e3f18ca5cb9c26e90a651f13548b8eee3fa7ecf267` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Parts read and not read.** I reviewed D2 1.8, the retrieval-and-scale annex, D-133, the challenge, P-11’s report, script and all supplied outputs, and both complete revision comparisons and change maps. Core scrutiny concentrated on context/exposure, release provenance, response contracts, overview budgets, runtime/profile rules, the added tests, delivery gates and readiness. D1 received targeted reading of §§9, 11 and 13–16; other D1 material received search-based inspection. D4 received targeted reading of idempotency, task budgets, reads, continuations, previews and allocation.

I did **not** freshly audit the entire core, the complete D1 formulation, the anonymous-review annex, the complete D4 specification, all historical finding dispositions, or the complete evidence specification. Predecessors were used for complete revision comparison, not independently re-reviewed throughout. Index and history inspection was targeted. Installed OMP/Codex code, binaries, tokenizer artifacts, raw provider payloads, original owner conversations and native issues were not inspected. Other probes’ raw outputs were not independently audited.

Memory supplied historical review guidance only. Findings below rest on currently inspected repository evidence.

## 1. Serious Challenges first

### SC-D218-01 — D2: the new context-cost acceptance requirement has no closed qualification rule

**Earliest owner:** D2 1.8 §§10.3, 10.6 and 10.7.  
**Status:** Blocking for promotion of the exact D2 candidate.

Section 10.3 adds:

> its context cost (§10.7) is reported for every evaluated task, and is within `x_max` where the owner has set one.

Section 10.7 defines `x_max` as:

> the 95th-percentile ceiling a variant must meet (§10.3).

But §10.6’s qualification populations and bound rules cover the listed request-level proportions. They introduce neither a counted task population for `X` nor a test deciding whether its population 95th percentile meets `x_max`. The new wording also leaves unclear whether §10.3 requires every task’s cost to be within the ceiling or requires only its 95th percentile to be within it.

This matters because §10.6 retains:

> So the 95% assurance covers the variant finally selected, for every requirement it is accepted under.

**Counterexample trajectory.** After calibration, the owner sets `x_max`. One implementation accepts on the observed task-cost 95th percentile; another rejects whenever any task exceeds the ceiling. Both have plausible readings of the new text, and neither reading is connected explicitly to §10.6’s qualification method.

For the first reading, consider independent tasks whose costs are below the ceiling with probability 94% and above it with probability 6%. The population 95th percentile fails the ceiling. With 555 tasks and a nearest-rank sample percentile, the empirical check nevertheless passes whenever at most 27 tasks exceed it. That probability is approximately **14.92%**, exceeding both the proposed first-attempt 2.5% level and 5%. This is a constructed mathematical diagnostic, not a UPMS measurement.

**Consequence.** A newly introduced acceptance requirement can be decided differently by conforming-looking evaluators, or be included in a stronger assurance statement than its test supports. Keeping `X` out of `U` correctly prevents score compensation; it does not close this separate acceptance rule.

**Bounded repair.** Choose and state the requirement:

- If it is a population percentile requirement, define its task population, independent counting unit and quantile convention, and bind a valid test into the existing qualification lineage. An exceedance-rate formulation is one possible economical route.
- If it is an empirical study constraint, say so explicitly and exclude it from the population assurance claim.
- If it is a per-task hard ceiling, use that meaning consistently and distinguish it from a percentile.

No numerical ceiling needs to be selected now. The **optional acceptance branch** needs a defined meaning before this method is promoted.

### SC622-01 — D3: the universal response bound conflicts with mandatory exhaustion reporting

**Earliest owner:** D3 core 6.22 §10.4.2, with D2 §7.3 as a dependent budget contract.  
**Status:** Blocking for promotion of the exact core candidate.

Section 10.4.2 item 2 says:

> A response is at most the smallest of its consequence class's returned-context limit (D2 §7.3), the limit the agent asks for in the call, and what remains of the task budget's returned-context component (annex R9).

It also requires:

> A response cut to its bound says so (§10.3), with exact or lower-bound counts, a continuation and the cheapest call that would obtain the rest.

D1 §16.2 F-46 requires:

> Every material limitation along any dimension is stated

**Counterexample trajectory.**

1. A task consumes its returned-context budget.
2. A continuation, explicit refetch or retry arrives with zero remaining budget.
3. The smallest bound is zero.
4. Any nonempty explanation, count or continuation exceeds that bound. An empty result cannot provide the promised explanation.

The same conflict occurs before exhaustion when an agent requests a positive limit smaller than the minimum faithful result envelope. It also affects the promise that write acknowledgements carry identities, status and counts.

**Consequence.** The universal rule has no defined conforming response at an ordinary budget boundary. Silently excluding errors or mandatory metadata from “response” would change the advertised guarantee. Sending them uncharged would leave the release accounting incomplete.

Core §8.6’s fail-closed rule supports refusal, but it does not define how that refusal fits this new universal size bound.

**Bounded repair.** Define the admissible response domain and exhaustion behavior explicitly. Specify the minimum envelope, whether mandatory metadata is included, and how a bounded refusal is treated when no content allowance remains. Preserve D1’s honest limitation reporting. Extend T169 beyond “near the end” to zero balance and insufficient-envelope cases, including continuations, retries and write results.

This needs a small contract correction, not a new context-management subsystem.

## 2. Additional findings by earliest owning domain

### F-D218-01 — D2: `X` excludes a permitted source of UPMS context, so savings claims need a narrower envelope

**Owner:** D2 §10.7, dependent on core §10.4.2 item 6.  
**Status:** Blocking for an unqualified claim of task-level UPMS context savings; repair before promotion.

Section 10.7 measures results:

> from the task's first call to its end

Core §10.4.2 permits:

> At most the L0 hub is pushed at session start

**Counterexample trajectory.** A variant pushes 1,500 reference tokens of orientation before the first task call and then releases a 500-token result. Its comparator pushes nothing and releases a 1,000-token result. The stated `X` can report 500 versus 1,000, although total UPMS text released across the orientation and task is 2,000 versus 1,000.

Tool definitions and the usage procedure are also material context inputs whose costs are bounded separately but absent from `X`. They need not be charged identically to dynamic results, but they cannot disappear from a broader savings interpretation.

**Consequence.** The dynamic-result metric is useful and honestly distinguished from consumption. Its current claim wording can nevertheless support an inverted comparison when initialization differs.

**Bounded repair.** State how startup orientation is attributed or amortized, and report material setup differences. Either include attributable pushed memory in the release-cost envelope or call the metric **post-first-call result release**, limiting savings claims to that quantity. Keep actual model-input consumption outside the guarantee unless separately measured.

Also distinguish a runtime reporting **zero** compactions from an unavailable observation channel. Unknown compactions must not become zero in aggregation or comparative claims.

### F622-01 — D3: unchanged window identity is insufficient evidence of source availability

**Owner:** Core §10.4.2 item 3, T170 and annex R9 item 4.  
**Status:** Nonblocking clarification if R9’s stronger availability requirement remains controlling; qualification obligation.

The new rule names an unchanged window and rendering. T170’s positive case says:

> a span released in one window is replaced by a reference in the same window

Annex R9 item 4 correctly requires:

> the exact revision and rendering are shown to be available to the current consumer

It also states:

> a release record proves exposure, not availability after compaction or resume (§8.2).

**Counterexample trajectory.** A code cell receives a span and discards it. The runtime’s window identity does not change. A later call asks for that source. Replacing it with a reference solely because release and window identities match deprives the consumer of text it never received.

Probe-results revision 3 §3 explicitly records that a code cell may “filter, repeat or discard” a result. Its P-4 row also records that resume retained `windowId`, while compaction behavior and metadata protection remain unestablished.

**Consequence.** Stable window identity is a necessary condition for some reuse schemes, not an availability oracle. The annex prevents the unsafe interpretation if read conjunctively; T170 should not reward it.

**Bounded repair.** Make the positive case require demonstrated availability of the exact span to the current consumer. Add same-window discard and resume cases. On fork, compaction, restart or any unproved state, supply the span under current eligibility and budget, or report the budget limit. Do not enable reuse for the probed Codex interface merely from its reported `windowId`.

The conservative no-reuse behavior of D4 0.9 §10.9 remains sound.

### F622-02 — D3 evidence: P-11 identifies a candidate runtime, not a qualified assembly boundary

**Owner:** Core §§10.4.1, 14.1 and T172; P-11 §§2–3.  
**Status:** Evidence limitation and bounded wording/test repair. It does not disqualify OMP as a candidate.

Core §14.1 says:

> P-11 found a hook before every model call that can add to that call's input without persisting it, the input limit and current usage, and per-call token usage

The logs support a narrower statement: three `context` events and three `before_provider_request` events in each of three runs, configured model limits, usage estimates and completed-call usage.

At call 1:

| Run | Pre-call reported usage | Completed-call input plus cache read |
| --- | ---: | ---: |
| No injection | 2,805 | 3,366 |
| Ambiguous question with injection | 9,942 | 12,361 |
| Clear question with injection | 9,952 | 12,371 |

Repeatedly reading an underestimate does not establish a remaining-input bound. The probe report recognizes the undercount, but its conclusion that it establishes the “current usage” required by §10.4.1 is too strong without that qualification.

**Counterexample trajectory.** A profile uses the exposed estimate directly near capacity. It calculates the 20% allocation from overstated remaining room. Even though every hook fires, the resulting extras exceed the allocation calculated from the complete actual input.

This is a constructed boundary case, not an observed P-11 allocation failure: the probe did not implement or test the allocator.

There are two further limits:

- The script logs message counts and roles before subsequent calls, not their identities or content digests. Equal counts support non-persistence but do not uniquely establish it.
- T172 requires UPMS content to be “absent from the next call's input unless added again”. P-11 itself reports the marker in subsequent payloads after the model repeated it. The test must distinguish the directly injected UPMS message from model-authored echoes.

**Consequence.** P-11 supports investigating OMP’s assembly interface. It does not establish a build-qualified, accurate, once-per-call assembly mechanism.

**Bounded repair.** Qualify §14.1 with the observed three-call scope and accounting discrepancy. For eventual qualification, establish complete pre-send accounting or an applicable conservative bound, including runtime additions and output reservation; verify direct-message non-persistence; and cover retries, compaction and other claimed call paths. Clarify T172’s direct-injection boundary.

## 3. Parent conformance and design assessment

### Tool-mediated mode

The central change is sound in direction. Core §10.4 expressly states that evidence does not transfer between modes, and §10.4.2 makes no model-input-share claim. This answers the principal conceptual error in the earlier replacement options.

A service can enforce per-response and authorized task-release budgets without controlling model assembly. The future D4 specification must concretize that guarantee with:

- One authoritative remaining balance for the bound task budget, charged atomically with release.
- Every content-bearing path included: reads, previews, key offers, fresh conflict results, status results, continuations and repeated deliveries.
- Retry identity separated from delivery accounting: the operation remains idempotent, while each new release is charged and rechecks eligibility.
- Defined task-budget continuity across restart, resume and fork, without an unverified replenishment.
- Complete rendered-result accounting, including required attribution, qualifications and coverage.

These are conformance obligations implied by the proposed release guarantee. Their mechanisms remain D4 work. This review does not claim that the current unmodified D4 specification already implements them.

T169 and T171 provide useful coverage of content-bearing mutation results and retries. They need the exhaustion cases identified above.

### D1 and the retained annex

Within the inspected scope, I found **no D1 requirement for a per-model-input share**. D1 §16 requires honest coverage, grounding, consequence-sensitive limitations and exact command targets. Those requirements survive the mode split.

The retained annex likewise does not independently restore a universal 20% share. R9 governs class budgets, escalation and availability-sensitive reuse. Its conditions remain applicable in both modes.

The mandatory-list rule in core §10.5.1 already permits pagination:

> a view that cannot fit them shows the count and a continuation.

Therefore a large mandatory list is not itself a contradiction with bounded responses. The unresolved case is when even the required count-and-continuation envelope cannot fit.

### D2 reference tokens

A pinned reference tokenizer is a sound **defined size unit** for a guarantee that expressly disclaims equality with model tokens. Section 2 correctly says:

> no guarantee states model tokens from it.

The proposed tokenizer is not selected or qualified merely by appearing in the text. Its exact profile binding and multilingual usefulness remain calibration work. P-11 did not run either the model tokenizer or the proposed reference tokenizer, so it establishes no per-language ratio.

### Decision-basis cell and annex R9

D2 §7.3 changes the tool-mediated decision-basis returned-context allowance to:

> the task budget's returned-context component

That does **not** retain an independent 8,000-token response cap. Under the literal new cell, a normal decision-basis response may use the remaining task allowance, subject to an agent-requested smaller limit. R9’s reference to the class limit does not independently restore the former allocation.

This can be an intentional proposed design, but the consequence must be explicit: choosing the decision-basis class can permit a substantially larger single response than recall or explanation. R9 still requires a new plan and deep-retrieval capability when exceeding the applicable class budget.

I do not classify this alone as a proved contradiction. The owner should knowingly decide whether a task-sized ordinary response is desired, or whether decision basis should have a separate per-response cap.

### D2 acceptance objective

The change correctly keeps `X` out of `U` and refuses to trade context savings against confident error or unjustified abstention. Existing outcome requirements, held-out qualification, oracle isolation and the product-wide attempt lineage remain operative.

SC-D218-01 concerns the newly added acceptance requirement, not a rejection of that retained statistical design.

## 4. P-11 evidence decision

**Adequate for naming OMP 18.0.11 with the tested model as an assembled-mode candidate, provided “candidate” remains explicitly unqualified. Not adequate for assembled-mode qualification or an allocation-conformance claim.**

Supported observations:

- Nine logged context/provider-request event pairs across three three-call runs.
- Injection returned by the extension only on the first call.
- The marker present in that call’s provider payload.
- Completed-call usage records.
- Configured window and maximum-output values.
- Different final responses under the two reported prompt wordings.

Not established:

- Complete accurate pre-call token accounting.
- The actual model tokenizer’s operation or a documented applicable bound.
- Allocation enforcement near capacity or mandatory overflow.
- Hook completeness during retries, compaction, subagents or longer execution.
- Definitive message-identity-level non-persistence.
- Behavior across other models, configurations or harness builds.
- Retrieval quality, task success, reduced context use or reduced compaction.

The observation that the clear-question run used the marker does not establish the report’s general “unless” claim about how models treat labeled versus unlabeled memory. Both injection runs used a label; the question changed. The evidence establishes those two observed responses.

**Variant disclosure:** P-11 reports three runs. The ambiguous-question result preceded a revised question, and both results are retained. This is disclosed adaptation, not a preregistered demonstration of general model behavior. The retained runner does not itself record the complete effective third-run prompt override. Earlier undisclosed experimentation was not independently investigated.

## 5. D-133 fidelity and change-map exactness

**Direction fidelity:** Substantially faithful, subject to the findings above.

The candidates preserve Codex-first integration, introduce the two modes, abandon a model-input-share claim for tool-mediated operation, provide layered retrieval and content-free write acknowledgements, introduce a reference unit and task-cost measurement, and identify OMP as a test runtime.

D-133 authorized drafting and testing. It did not ratify the candidates or establish empirical savings.

**Core change map:** I applied A.32.1 through A.32.11 sequentially to core 6.21 in memory. Every old passage occurred exactly once. The reconstructed bytes matched core 6.22:

`d769abf6ee45f8928d1d187894ef49011d30a633a62c904073302187541878d8`

**D2 change map:** I applied D.18.1 through D.18.16 sequentially to D2 1.7 in memory. Every old passage occurred exactly once. The reconstructed bytes matched D2 1.8:

`9649f0f5f01608d8b672b9d611d3bb7a3cbe3b2f03d8f6e8da13c3a7a754c7c1`

**Both change maps pass exact reconstruction.** That establishes revision fidelity, not semantic adequacy.

The new core also retains obsolete parent-status wording in §1.4 concerning D1 1.20 and D2 1.3. The ratification records resolve accepted-current authority, so this does not make those parents unaccepted. A new revision should reconcile the status descriptions and explicitly bind its proposed D2 1.8 dependency.

## 6. Decisions and SC-P6-01 disposition

| Subject | Decision |
| --- | --- |
| **Core 6.22 for accepted-current promotion** | **NO-PASS** — SC622-01 requires a coherent exhaustion contract; the dependent D2 revision also remains NO-PASS. |
| **D2 1.8 for accepted-current promotion** | **NO-PASS** — SC-D218-01 leaves the new acceptance requirement undefined; F-D218-01 requires a closed accounting/claim envelope. |
| **P-11 as evidence for §14.1** | **Supports a candidate-runtime designation with explicit limits; does not establish qualification or accurate assembly accounting.** |
| **SC-P6-01** | **Not resolved by the exact revision package. The mode split addresses its central design mismatch, but the proposed replacement is not yet fit for promotion.** |

SC-P6-01 remains applicable to accepted-current core 6.21’s demonstrated Codex integration. The proposed tool-mediated route appropriately abandons both rejected replacement options and does not require authoritative Codex hooks.

This review does **not** require restoring the impossible per-input promise for Codex. The bounded route forward is to repair the weaker service-release contract and its measurement rules, review the revised texts, obtain owner ratification, and reconcile the D4/evidence/profile descendants.

D4 0.9’s existing refusal remains operative until that authority changes. Its earlier technical PASS does not qualify the proposed replacement.

## 7. Evidence, tensions and impact limits

The local tension search covered the bound challenge and preceding review, candidate and predecessor comparisons, ratification records, D1’s dependency/open-challenge sections, D2’s open questions, and targeted workplan-index and semantic-history entries. It was not exhaustive. Native issues and original conversations were not searched.

| Recorded subject | Current review treatment |
| --- | --- |
| **SC-P6-01**, raised by Claude AI and sustained by Codex AI | Applicable to core 6.21’s demonstrated integration. D-133 supplies a new direction; exact replacement closure is withheld here. |
| **F-G0-65**, asserted by Codex AI | Concerns the rejected hook-bounded option. Tool-mediated mode does not depend on that option; no claim is made that its hook findings were empirically resolved. |
| **F621-01**, asserted by Codex AI | Retained open by the ratification records; not closed or re-qualified here. |
| **D-101 larger-scale adequacy challenge**, attributed to Claude in project records | Retained parent history and scope limitation; no larger-profile qualification performed here. |
| **D1 §15 and D2 §14 open questions** | Remain open. The probes do not establish interpretation reliability, useful retrieval budgets or affordable qualification. |

No new defect in accepted D1 is established. The new D2 findings bind the proposed 1.8 additions; they do not retroactively invalidate 1.7’s reviewed qualification method.

**Executed here:** read-only hashing, source/text/JSON inspection, complete revision comparisons, in-memory change-map reconstruction and one mathematical counterexample calculation. No probe, inference, database operation or product test ran.

**Realized-result envelope:** P-11’s three retained runs were examined for their consequences to context-interface feasibility and claim strength. Other probe reports supplied bounded context. Complete runtime behavior, provider serialization, actual tokenizers, retrieval quality and end-to-end outcomes remain materially unexamined. Counterexample trajectories are constructed, not observed UPMS failures.

**Inspectability and retention:** No product retention policy or inspection surface was changed. D1 §11 and core §17.2 retain their distinction between within-deliverable and beyond-deliverable surfaces. Technical review does not accept the latter for the owner. The new context-cost record needs the accounting boundary and qualification meaning identified above.

This final message is the authorized review artifact. The invoking process is responsible for saving it. No file was edited, created, renamed or deleted, and no writing Git command ran.

## 8. Questions for the owner

1. Should `x_max` govern a population 95th percentile, an empirical study percentile, or every task? If it governs a population property, should it enter the existing qualification lineage?
2. Should task-cost accounting include startup orientation, or report it separately with an explicit attribution/amortization rule?
3. Should an ordinary decision-basis response be allowed to consume the remaining task budget, or have a separate per-response cap?
4. Which bounded refusal treatment should apply when the response envelope cannot fit? The resulting guarantee must state that treatment explicitly.
5. Does the owner accept OMP solely as a **candidate** pending complete accounting, non-persistence and lifecycle qualification?
6. After these repairs, should Codex remain conservatively configured with no reference reuse until exact current-consumer availability is demonstrated?

