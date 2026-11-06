# UPMS Core 6.23 and D2 1.9 Independent Review

**Model family:** OpenAI GPT  
**Model name:** Codex, based on GPT-6; the exact deployed model identifier is not exposed in this session  
**Date:** 6 November 2026  
**Repository baseline:** branch `upms-candidate-6-d1-formulation`, HEAD `f45358698faa2256bde90cbc31014cec49a1c241`

I am the **same reviewer and family** as the review of **core 6.22 and D2 1.8**, the reviews of **Gate 0 packages 0.1 to 1.8**, the **D2 1.4 to 1.7** reviews, the **6.18 to 6.21** reviews, the **6.4 to 6.8 and 6.12 to 6.17** reviews, the **6.11 cross-check** and the **three design-note critiques**. **This review is not blind.** I am outside the author’s Claude family. Repeated exposure creates anchoring and common-mode limits. No subagents were used.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. Software-design and numerical-algorithm-design guidance was applied.

## Input identities and coverage

I read the request first, together with `AGENTS.md`. Before substantive review, I checked the request’s supplied hash and every file in its package table using `sha256sum`: **16 matches, no failures**. I also verified all 23 bindings in the predecessor request, including the unchanged P-11 script and outputs. Completion checks again matched both requests and all their bindings: **32 unique request/package files**, with HEAD unchanged.

Filenames below are relative to `workplans/active/` unless another prefix is shown. Inclusion establishes identity, not exhaustive reading.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Candidate_6_23.md` | `fa75dd72912bb7e9a5a91b85e1b4b1b54935611e4cdb2243096be41080539670` |
| `UPMS_Architecture_Manual_Review_Candidate_6_23.md` | `0da6e3647cd58e30c3ba955c47c38eb87297ef153168f94e5ed71b3e574a6467` |
| `UPMS_Architecture_Manual_Candidate_6_23_Change_History.md` | `6498279f648a894ff8c700c64e040eb53bddb0ce25e47dedcdc09cec801fdc38` |
| `UPMS_Retrieval_Method_D2_Candidate_1_9.md` | `9f993ee4b327899b696a27536c44af14ebed0ce0c3c0be3f9a814b7594f5de12` |
| `UPMS_Retrieval_Method_D2_Candidate_1_9_Change_History.md` | `47f8b1b2557332566071f16a237b82443c955e35fd03217305ff1191bf5ae42d` |
| `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_2.md` | `5fe9461b197063516800841f068ee0185bf13553a3d3357233ae9059c5d11779` |
| `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_2_Change_History.md` | `169e796b71b51bf70e4133cc993025a66bedc08f1f4fb6b1e9d201a90e853e39` |
| `UPMS_Candidate_6_22_Independent_Review.md` | `08748521f703917776b297d3592f26f8e9d872519151a36f0c1a44b2c9f607b0` |
| `UPMS_Architecture_Manual_Review_Candidate_6_22.md` | `d769abf6ee45f8928d1d187894ef49011d30a633a62c904073302187541878d8` |
| `UPMS_Retrieval_Method_D2_Candidate_1_8.md` | `9649f0f5f01608d8b672b9d611d3bb7a3cbe3b2f03d8f6e8da13c3a7a754c7c1` |
| `UPMS_Gate0_Probe_P11_OMP_2026-11-06.md` | `132591bb63ac2650085a0670d28a0313a6717e3aca5d9d82bdfb48b7d482059b` |
| `UPMS_Owner_Decisions_Context_Modes_2026-11-06.md` | `0ecd3ec50c9c72e930a788c3215b95580916661ece5bab15a002805787fc84a8` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_Review_Request_Candidate_6_22.md` | `9f26857683b71c5b82d94a9d6229a6e9955213bc98a27d5eb95363616d432547` |
| `UPMS_Architecture_Manual_Candidate_6_22_Change_History.md` — hash verification only | `db1cba8515abaa4bf6e33703de8c0682ee296c9afe27c6b99adecca7f5085b73` |
| `UPMS_Retrieval_Method_D2_Candidate_1_8_Change_History.md` — hash verification only | `741dc0d3ccc351c103b9918d1941aa1c368ec016bd0bc655962daaa374a5d7bd` |
| `probes/gate0/p11_omp_assembled.ts` | `e1275a62336bad43a460441ce05a168ba9615c329b599e83e099f306462e73f0` |
| `probes/gate0/results/p11_omp/log_b_inj1.jsonl` | `3681a0b649ae182b8b7595e5b69948543a11f5c493f537a551ce1635d74dcb9e` |
| `probes/gate0/results/p11_omp/log_inj0.jsonl` | `208453e25f2d61deee42b4ac10cb78bfe3e96ea30a59c498c6fd7c672cd51798` |
| `probes/gate0/results/p11_omp/log_inj1.jsonl` | `60acd50b44f5084b04daae740f2751f28602a54e68b386819f488d8578e48387` |
| `probes/gate0/results/p11_omp/omp_version.txt` | `725b18ebc2af2d5890786d3322c05a13c670630d1b8206076a51718dd4dffb22` |
| `probes/gate0/results/p11_omp/out_b_inj1.txt` | `2c3fb94b26d903dc14b8e665ff36ac8e88b85ab3131e4d12f9f7f72f23887bac` |
| `probes/gate0/results/p11_omp/out_inj0.txt` | `fcf33dfbe13c2354bf0e1b063f9fb422747a46cee00b7420bceff2b81457b345` |
| `probes/gate0/results/p11_omp/out_inj1.txt` | `270dac7c54a6d8a8419eae9cf0a7636e5742509b8ae7e66effca305adb524b3e` |
| `probes/gate0/results/p11_omp/run.sh.txt` | `4461c1d5c5d3eec18c666b087224702d97e2cf1a2cd3ca95ba204de1d08cb750` |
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

Procedural and historical inputs, relative to `/home/samjin/.codex/`:

| File | SHA-256 |
| --- | --- |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `skills/software-design/references/semantic-definition-and-traceability.md` | `584af70c51e2e0a58a2ed432be0c71546c84824e635c47492cdf1ee67d30de3c` |
| `skills/software-design/references/evidence-evolution-and-dependencies.md` | `8fe20778d49d0546a3a9523aaab3ea287dbd50f48ea43af779f30e1b7fc8001d` |
| `skills/software-design/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `skills/numerical-algorithm-design/SKILL.md` | `4de404bb9c1e24e82e0d26806b35a01b43b933e63294a54492769d6b6ec2826d` |
| `skills/numerical-algorithm-design/references/numerical-algorithm-design.md` | `f41f73eb5d3acb09ce7138e3f18ca5cb9c26e90a651f13548b8eee3fa7ecf267` |
| `memories/MEMORY.md` — targeted historical lookup | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Parts read and not read.** I examined all three revision comparisons and reconstructed all three change maps. Substantive scrutiny covered D2’s quantities, budgets, answer evaluation, qualification lineage and context-cost rules; core §§1.4, 8, 10.3–10.5, 14.1–14.2, T169–T173 and relevant readiness/inspectability text; annex R3–R9; D1 §§9, 11 and 16; the prior review; D-133; the ratification records; and P-11’s report, script, runner, outputs and JSON event records.

I did **not** freshly audit the complete core, complete D1, complete retrieval annex, anonymous-review annex, complete D4 specification, complete Gate 0 review or all historical finding dispositions. Predecessors were inspected for affected contracts and comparisons, not independently re-reviewed throughout. Index/history inspection was targeted. Installed runtime code, binaries, tokenizers, raw provider payloads, original owner conversations, native issues and other probes’ raw outputs were not inspected. Memory supplied historical scope guidance only; current findings rest on repository text and retained evidence.

## 1. Serious Challenges first

### SC-D219-01 — D2: the content-only limit has not been reconciled with the definition and uses of `C`

**Earliest owner:** D2 1.9 §§2 and 7.3, affecting §§7.2, 7.4, 10.1 and 10.3.  
**Status:** Blocking for promotion of the exact D2 candidate.

Section 2 defines `C(π)` as:

> Returned context: the size of the rendered result handed to the consumer

Section 7.3 retains:

> a **returned-context limit** on `C`

But its new mode-specific rule says:

> a returned-context limit applies to each response's content, in reference tokens; the control envelope is bounded separately by the profile

Core 6.23 §10.4.2 item 2 expressly makes the response consist of content **and** a control envelope. Thus the complete rendered result and its content are different quantities. D2 has changed what the limit constrains without reconciling the quantity it names.

**Counterexample trajectory.**

1. Use the proposed recall content limit of 4,000 reference tokens, with adequate task balance.
2. Return content at that limit and a nonempty envelope within its separate profile limit.
3. The response satisfies the new content-only rule.
4. Under §2, `C` measures the rendered result handed to the consumer, including that envelope, so `C > 4,000`.

An evaluator following the new content-only sentence can pass this response. An evaluator applying §7.2’s admission condition, `C ≤` the returned-context limit, can reject it or require smaller content. Section 10.3’s requirement that “returned context is always within its limit” inherits the ambiguity.

This is a constructed contract counterexample, not a measured tokenizer result. It requires only a valid rendered response whose envelope increases its measured size.

**Consequence.** Admission, cutting, reference answerability and acceptance can disagree about the same result. The explicit tool-mode exception explains the intended direction but does not repair `C`’s definition and its dependent comparisons.

**Bounded repair.** Define content size and complete release size distinctly in the existing D2 quantity owner. State which size each class limit, agent limit, task limit, estimate, runtime cut and answerability witness constrains. Preserve complete release measurement in `X`. This needs a small quantity-and-use reconciliation, not another budget subsystem.

This is a new consequence of the envelope split. It does **not** reopen SC-D218-01’s statistical objection, which the exceedance-rate revision answers.

### SC623-01 — D3: always-sent envelopes contradict the retained hard task-total release guarantee

**Earliest owner:** Core 6.23 §10.4.2 items 2 and 7 and §14.2; mirrored in D2 1.9 §7.3.  
**Status:** SC622-01 is partially repaired but not closed; blocking for core promotion.

Item 2 says the envelope:

> is always sent

and:

> Both parts are recorded in the release accounting.

It explicitly requires a continuation, refetch or retry at zero balance to receive the envelope-only answer.

Item 7 nevertheless retains:

> the task budget bounds UPMS's total release per task

D2 §7.3 likewise says:

> the task budget's returned-context component bounds what UPMS releases over a task.

D2 §10.7 now correctly includes control envelopes in `X`.

**Counterexample trajectory.**

1. A task exhausts the budget claimed to bound its total release.
2. An authorized continuation or retry arrives.
3. Item 2 requires a nonempty `budget_limited` envelope.
4. Sending it increases total release beyond the exhausted budget.
5. Further retries require further envelopes. Each may respect the 256-unit profile default while their cumulative release continues growing.

The conflict already occurs with the first post-exhaustion envelope; it does not require an infinite retry loop.

There is also a positive-balance boundary: content may consume the remaining balance while the additional envelope still has to be sent. Recording that envelope is not the same as reserving or enforcing a remaining allowance for it.

**Consequence.** The revision provides an intelligible response at zero content allowance, but the advertised task-total guarantee is false under that response rule. Charging the envelope beyond the balance violates the cap; excluding it silently changes “total release”; withholding it violates “always sent”.

T169 now checks zero-content behavior, but it can pass every response individually while cumulative release exceeds the claimed task bound.

**Bounded repair.** Choose one coherent guarantee through the owning D2/D3 texts:

- If the task allowance bounds **content**, say so consistently. State that control traffic is additional, bounded per response, and included in measured total release. Without a separate bound on responses, do not claim a hard task-total release bound.
- If a hard **total** release bound is retained, define admission, control allowance and terminal behavior that preserve it, and revise the unconditional always-sent promise accordingly.

Reconcile startup pushes with the chosen accounting boundary too: recording and attributing them does not itself enforce a task allowance. Extend T169 to test the cumulative invariant, including envelopes, repeated deliveries and pushes.

D1 1.20 §16.2 F-46 requires:

> Every material limitation along any dimension is stated

That supports an honest exhaustion response. It does not require retaining an incompatible hard-total claim.

## 2. Additional finding by earliest owning domain

### F623-01 — D3 evidence: P-11’s observation still asserts the non-persistence that its revised verdict withholds

**Owner:** P-11 revision 2 §2, “Content added for one call only”.  
**Status:** Nonblocking reporting correction for the core’s candidate-runtime designation.

The observation still says:

> so OMP did not persist the note.

The revised verdict correctly says:

> **Supported, not established**

and explains that message counts and roles do not establish message identity.

**Counterexample trajectory.** A later message list has the same count and roles while retaining or replacing content differently. The retained measurements cannot distinguish that trajectory from direct-message non-persistence.

**Consequence.** The categorical observation exceeds its evidence even though the verdict and core §14.1 now state the limitation correctly.

**Bounded repair.** Replace the categorical inference with an observation that equal counts are consistent with non-persistence. Also reconcile the last result row’s advice to read usage at each call with the stronger requirement: complete pre-send accounting or an applicable conservative bound. Repeatedly reading the demonstrated underestimate is insufficient.

This does not disqualify OMP as a candidate or create a requirement to run another probe during this review.

## 3. Closure of the five predecessor findings

| Finding | Disposition against the operative revision |
| --- | --- |
| **SC-D218-01** | **Closed as a method-definition repair.** §§10.3 and 10.7 define an exceedance-rate requirement and connect it to the existing qualification lineage. No qualification result is established. |
| **F-D218-01** | **Closed within its accounting/claim scope.** `X` includes the attributed startup push and envelopes; setup `S` is reported separately; unknown compactions are not zero; comparative claims require measured conditions and stated setup differences. Enforcement of the claimed task-total cap remains SC623-01. |
| **SC622-01** | **Partially repaired, not closed.** An envelope-only response now exists at zero content allowance, but its unconditional release contradicts the retained task-total cap. The split also creates SC-D219-01. |
| **F622-01** | **Closed in the architecture text.** Item 3 requires demonstrated availability of the exact revision and rendering to the current consumer, explicitly rejects window identity alone, disables reuse for Codex through MCP, and strengthens T170. Runtime conformance remains untested. |
| **F622-02** | **Closed in core qualification and designation wording.** §§10.4.1 and 14.1 and T172 now require complete accounting, permitted call-path coverage and direct-message non-persistence. P-11 remains candidate evidence, with the reporting residue in F623-01. |

### Exceedance-rate membership in §10.6

The new rule is statistically coherent within the retained method.

Section 10.7 says it:

> counts one task per class per independent episode

and decides the requirement:

> by the one-sided upper bound at the attempt's level `α_s` in the single lineage of §10.6.

For a frozen ceiling, each counted task supplies a binary indicator of `X(τ) > x_max`. The requirement is `p_x ≤ q_x`. The qualification plan and inherited counting rules must fix the population, sampling and selection before responses are seen.

Section 10.6 is byte-for-byte unchanged from accepted-current D2 1.7. Its joint, all-or-nothing acceptance argument remains applicable: if a declared requirement is false, accepting the attempt requires that false requirement’s test to pass; that probability is bounded by `α_s`. Summing over the single attempt schedule gives the lineage bound. Dependence between different requirements within an episode does not itself invalidate that argument.

The new `p_x` row is supplied by §10.7 rather than inserted into §10.6’s population table. The explicit cross-reference is sufficient to reconstruct its meaning. It would improve discoverability to list it there, but that omission is not a new statistical blocker.

The proposed `q_x = 5%`, ceiling, populations and qualification claims remain owner settings. No observed percentile, calibration result or qualification pass is established here.

## 4. Control-envelope assessment and parent conformance

**Memory text:** Item 2 explicitly forbids it in the envelope. Excerpts, evidence, previews, key offers and result records are expressly content. Relabeling them as status or coverage would violate the proposed contract. Future D4 serialization must preserve this distinction, including errors and continuations.

**Per-response bound:** The universal wording covers every response, including retries and zero-balance results. The 256-reference-unit value is an initial default, not a qualified minimum or an owner-set value. D4 must provide a bounded representation of required control information.

**Accounting:** Both parts are recorded, and D2 includes them in `X`. That closes an omission in measurement. It does not establish enforceable task-total charging: SC623-01 remains.

**Operative parents:** Accepted-current core 6.21 §10.4 reserves mandatory content before allocating extras. D1 §16 requires honest coverage, grounded answers and consequence-sensitive limitations; it does not mandate a universal per-model-input share. Annex R9 item 4 requires demonstrated current-consumer availability, which the revised reuse rule now preserves. R9’s componentwise budgets and escalation rule remain applicable.

The tool-mediated direction remains sound: UPMS can bound its own releases without controlling model assembly. The defect is the exact envelope/budget contract, not the decision to abandon a model-input-share promise through Codex MCP.

## 5. P-11 revision 2 assessment

**Suitable as bounded evidence for naming OMP an unqualified assembled-mode candidate. Not suitable for assembled-mode qualification, allocation conformance, context savings or reduced compaction.**

The retained records support nine logged `context`/`before_provider_request` pairs across three three-call runs, first-call injection, marker presence in that payload, configured limits and completed-call usage. They also retain the accounting discrepancy:

| Run | First-call usage estimate | Reported measured input, including cache read |
| --- | ---: | ---: |
| No injection | 2,805 | 3,366 |
| Ambiguous question, injection | 9,942 | 12,361 |
| Clear question, injection | 9,952 | 12,371 |

These support core §14.1’s statement that the estimate was approximately 17%–20% below measured input. They do not establish a safe pre-send bound.

The revised report properly limits the labeling result to two observations. Both injection runs labeled the note; the question changed. They do not establish a general rule about labeled versus unlabeled memory.

Message identities/digests, complete payload contents, tokenizer operation, near-capacity allocation, retries, compaction, subagents and long turns remain unexamined or untested. No compaction event appears in these retained logs; that is not general compaction qualification.

**Variant disclosure:** Three runs are retained. The third uses revised wording after the second result. Revision 2 records both prompts and discloses that the third-run environment override is absent from the retained runner. The report asserts that no other run was made; I did not independently investigate execution history outside the retained package. No new run or model call was made here.

## 6. Change fidelity and owner authority

All three change maps passed sequential reconstruction entirely in memory. Every old passage occurred exactly once.

| Map | Edits | Reconstructed successor |
| --- | ---: | --- |
| Core A.33 | 18 | Exact core 6.23 bytes and bound hash |
| D2 D.19 | 12 | Exact D2 1.9 bytes and bound hash |
| P-11 revision 2 | 7 | Exact revision 2 bytes and bound hash |

There are no edits outside those maps relative to the named predecessors. This establishes revision fidelity, not adequacy.

The revisions also propose a separate 8,000-reference-token decision-basis response cap, repair core §1.4’s parent-status descriptions and bind proposed D2 1.9 as a co-dependency. These changes are disclosed.

D-133 authorized direction, drafting and the OMP test; it did not ratify these texts. The ratification records continue to bind D1 1.20, D2 1.7 and core 6.21 with its annexes. Every new numerical value remains proposed. The envelope exception must be knowingly accepted as part of a coherent revised guarantee.

## 7. Decisions and SC-P6-01

| Subject | Decision |
| --- | --- |
| **Core 6.23 for accepted-current promotion** | **NO-PASS** — SC623-01 leaves the task-total guarantee incompatible with mandatory envelopes; the D2 co-dependency also requires reconciliation. |
| **D2 1.9 for accepted-current promotion** | **NO-PASS** — SC-D219-01 leaves returned-context quantities and limits materially ambiguous. Its repeated task-total claim also depends on resolving SC623-01. |
| **P-11 revision 2** | **Supports the unqualified candidate designation, subject to F623-01’s reporting correction. Does not qualify assembled mode.** |
| **SC-P6-01** | **Not resolved by this exact package.** The mode split answers the central design mismatch, but the replacement contract is not yet fit for promotion. |

SC-P6-01 remains applicable to the demonstrated Codex integration under accepted-current core 6.21. Nothing here establishes that all supported integrations are impossible.

The route forward remains bounded: reconcile content and total-release quantities, choose an honest envelope/exhaustion guarantee, review and ratify the replacement, then reconcile D4, evidence and profile descendants. This review does not restore a per-input promise for Codex or require authoritative Codex hooks. D4 0.9 §10.10’s specified refusal remains unchanged pending replacement authority.

## 8. Evidence, tensions and impact limits

The local tension search covered the bound predecessor review, SC-P6-01 revision 2, relevant Gate 0 review findings, ratification records, affected parent contracts, D1’s dependency/open-challenge headings, D2’s open questions, and targeted workplan-index and semantic-history entries. Native issues and original conversations were not searched.

| Recorded tension | Treatment in this review |
| --- | --- |
| **SC-P6-01**, raised by Claude AI and sustained by Codex AI | Applicable to core 6.21’s demonstrated Codex integration; replacement closure withheld. |
| **SC-D218-01**, asserted by Codex AI | Its statistical-definition defect is repaired; no empirical qualification implied. |
| **SC622-01**, asserted by Codex AI | Partial repair; remaining contradiction recorded as SC623-01. |
| **F-G0-65**, asserted by Codex AI | Hook-based replacement remains unsupported; the present mode split does not adopt it. |
| **F621-01**, asserted by Codex AI | Retained open and nonblocking by the ratification records; not re-qualified here. |
| **D-101 larger-scale adequacy challenge**, attributed to Claude in project records | Historical route into the retained parents; no larger-scale qualification performed here. |

No new defect in accepted D1 is established. The new challenges concern proposed envelope semantics and their affected D2/D3 uses; they do not retrospectively invalidate D2 1.7’s qualification method.

**Executed:** read-only hashing, text comparisons, JSON inspection and in-memory reconstruction. No probe, product test, inference, database operation or writing Git command ran.

**Realized-result envelope:** P-11’s retained results were examined for interface feasibility and evidential claim strength. Materiality was whether a gap could change promotion, runtime designation or the advertised guarantee. Provider serialization, actual tokenizers, complete runtime behavior, retrieval quality and end-to-end outcomes remain unexamined. Counterexamples above are constructed contract trajectories, not observed UPMS failures.

**Inspectability:** D1 §11 and core §17.2 preserve the distinction between within-deliverable answer coverage and beyond-deliverable product inspection surfaces. Technical review does not accept the latter for the owner. No retention or product inspection surface was changed.

This final message is the authorized review artifact for the invoking process to save. I created, edited, renamed and deleted no file.

## 9. The six previous owner questions

| Previous question | What the revisions now propose | What remains the owner’s |
| --- | --- | --- |
| **1. Meaning and qualification of `x_max`** | A per-task threshold with bounded exceedance share, tested in the existing lineage | Whether to enable it; ceiling, exceedance limit and declared qualification populations |
| **2. Startup orientation accounting** | Attribute a session-start push to the first task; report setup separately | Acceptance of that attribution convention and calibrated limits; reconcile enforcement with the chosen budget meaning |
| **3. Decision-basis response size** | A separate 8,000-reference-token content cap, with further pages from the task allowance | Acceptance and effective calibrated value; deep-retrieval bindings |
| **4. Refusal when content cannot fit** | Always send a bounded envelope | Choose a coherent content-versus-total guarantee resolving SC623-01 |
| **5. OMP status** | Candidate only; tool-mediated operation until assembled qualification | Accept the designation and authorize any later qualification work |
| **6. Codex reference reuse** | Disabled because availability cannot be demonstrated | Ratify that conservative profile rule; future enabling requires availability evidence |

The immediate owner decision is the exhaustion guarantee: **does the task allowance bound content, with separately bounded control traffic, or must it bound total release under a revised terminal/admission rule?** The corresponding revision must also reconcile `C` and its dependent checks before either candidate is promoted.

