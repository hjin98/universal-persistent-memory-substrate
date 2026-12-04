3 December 2026 · **D-205 package, independent review, round three**  
**Reviewer/asserter:** Astra, OpenAI GPT-6-family Codex, AI.  
**Governing method:** SSDP 7.2.1.

**Decision: NO-PASS for D4 0.72 with evidence 1.74 and bench plan 1.5.**

The constant-sample repair is substantively sound, but the unchanged nonconstant-sample branch still permits false statistical qualification. The new simulation requirement does not reliably discriminate that failure. A smaller window-boundary inconsistency also remains.

This review is outside Claude/Opus 5.5’s family. It is not independent corroboration of the previous OpenAI reviews. Common-mode limits include shared specifications, historical reviews and tokenizer assets. No subagents were used.

No new defect was established in the unchanged D2 1.15 delta revision or the reviewed core/annex 6.32 changes. Their previous bounded PASS assessments are not reversed. This decision is technical review, not owner ratification, implementation acceptance or gate qualification.

**SERIOUS CHALLENGE SC-D205-R3-01 — High — The nonconstant BCa branch still permits false qualification, and the simulation check can pass vacuously.**

**Location:** evidence 1.74 §6.6, Analysis and False-pass rate; core §15.2.  
**Earliest owner:** D2 statistical-method semantics, followed by the evidence-specification owner. The affected subject is comparative task-completion qualification. This also bears on the inherited nonconstant BCa procedure in accepted evidence 1.71 §6.6; it does not challenge D2 1.15’s delta definition or substitute a finding against D2 §10.6’s separate binomial rate procedure.

Let a category have ten independently sampled episodes. Define its paired completion difference as

`D = baseline − UPMS`.

Use this population:

| Difference | Probability | Permitted three-run outcome example |
|---|---:|---|
| `+1` | 0.07 | Baseline completes all three; UPMS completes none |
| `−1/3` | 0.03 | Baseline completes none; UPMS completes one |
| `0` | 0.90 | Both complete none |

Its true mean regression is

`E[D] = 0.07 − 0.03/3 = 0.06`,

which exceeds the five-point margin.

Consider samples containing **no `+1`, at least one `−1/3`, and at least one zero**. Their probability is

`0.93^10 − 0.90^10 − 0.03^10 = 0.1353038671`.

These samples are nonconstant, so the repaired constant-sample bound does not apply. Every empirical bootstrap mean lies at or below zero. A defined BCa upper endpoint therefore also lies at or below zero, and the category passes the regression condition.

This is not an isolated regression comparison that the primary improvement condition necessarily prevents. Construct a 100-episode roster with these ten episodes in the affected category and strong UPMS improvements in the other ninety. Allocate the other categories among those improved episodes, meeting their minimum counts. Let every applicable baseline have the same scores, so baseline selection cannot explain the failure.

A standalone diagnostic realization used 10,000 resamples, fixed seed 205, half-weighted ties, integer-total comparisons and linear empirical quantiles. For the sample containing one `−1/3` and nine zeros:

| Quantity | Diagnostic interval |
|---|---|
| Affected category, baseline minus UPMS | `[-0.1333333, 0]` |
| Primary outcome, UPMS minus B1, with ninety full improvements | `[0.8333333, 0.95]` |
| Another ten-episode category with full improvements | `[-1, -0.3830058]`, using the repaired constant rule |

All three conditions pass. I also evaluated each of the nine nonconstant sample compositions with one through nine small improvements; every corresponding regression upper bound passed and every primary lower bound remained positive.

**Interpretation:** 13.53% is an analytically calculated sufficient-event probability for erroneous regression certification in the exact bootstrap analysis, not a measured production false-pass rate. The finite-resampling diagnostics reproduce the failure for all nine compositions. No product analysis code was inspected or run.

**Why the mandated simulation need not catch it**

The requirement names a six-point regression, rare large losses, strong improvement elsewhere and no improvement. It does not fix sufficiently discriminating joint population laws.

For example, a simulation may include:

- the required regression category;
- a strong improvement elsewhere;
- one additional neutral category with ten episodes.

That neutral category produces ten zero differences. Its repaired upper endpoint is approximately **0.3085**, so it blocks every whole-gate pass. The reported false-pass rate is zero regardless of whether the regression-category interval is defective.

The fixed positive/negative/no-effect code checks do not prevent this: a separate positive fixture with improvements in every category can pass while the false-pass experiment remains masked by the neutral category.

Even without that masking, a rare-loss population containing only zeros and positive losses does not exercise the counterexample’s **small improvements plus unseen large losses**. The text also leaves the simulation replication count and uncertainty of its reported rate unspecified. A sample fraction below 5% alone does not establish that the underlying false-pass probability is below 5%.

**Required repair**

Retain the sound constant-sample repair, but resolve the nonconstant branch through the statistical-method owner. Either provide an applicable uncertainty procedure for the admitted population family, or explicitly constrain and justify the family and assurance being claimed.

Before relying on simulation as validation, bind:

- the population laws, including small improvements mixed with rare regressions and cases near the five-point boundary;
- experiments in which the other gate conditions can pass, so the condition being challenged is actually tested;
- replication counts, seeds, uncertainty and the acceptance criterion;
- the history of changes made after inspecting simulation results.

Report component decisions as well as the whole-gate decision. Do not close this challenge merely by obtaining zero passes from an experiment whose unrelated condition always blocks.

**Assessment of the constant-sample bound**

For independent observations of the same bounded population, the proposed endpoints are defensible **for the constant-sample branch**:

`p = 1 − 0.025^(1/n)`  
`L = c − p(1 + c)`  
`U = c + p(1 − c)`.

The `0.025` tail allocation is appropriate to the two-sided 95% construction. It is more conservative than using a one-sided 5% tail for the upper endpoint alone.

A directional derivation avoids treating the observed value `c` as a prespecified population atom. Write `q = 0.025^(1/n)`. For population mean `μ`, an upper-endpoint failure requires

`c < 1 − (1 − μ)/q`.

For a variable bounded above by 1, the probability of lying below that threshold is at most `q`; the probability that all `n` independent observations do so is at most `q^n = 0.025`. The lower endpoint follows symmetrically. The union bound gives at most 5% failure contributed by constant samples.

Thus the endpoints are supportable, although the prose about an unseen share should not be read as a posterior probability statement or as conditional coverage given that the sample happened to be constant. The fixed-event zero-count calculation is consistent with exact binomial-limit construction. [NIST exact binomial confidence limits](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm)

At `n = 10`, a constant zero sample now yields approximately `[-0.3084971, 0.3084971]`, correctly refusing the original round-two counterexample. It takes at least 72 constant-zero episodes for this upper bound to reach 0.05.

This does **not** establish 95% coverage of the combined procedure: nonconstant-sample errors remain. The original reason to special-case degenerate BCa output was valid; BCa endpoints can be undefined for degenerate bootstrap distributions. [SciPy bootstrap documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html)

**F-D205-R3-01 — Low — The declared window-boundary set can omit the required first boundary.**

**Location:** D4 §9.7 item 3, Windows; CH-1.  
**Route:** D4 specification and evidence.

The boundary set contains token-source starts and the text’s end. The first window must nevertheless begin at the text’s start, and every window boundary must belong to that set.

With the pinned tokenizer and the string

`"   " + "㌕" * 300`

the first token offsets are:

`(2,3), (3,4), (3,4), (3,4), (4,5), …`

The declared boundaries begin at character **2**, not 0. Therefore beginning at 0 obeys step 1 but violates the preceding boundary-set restriction; beginning at 2 loses source bytes and violates coverage.

A scratch reading that follows step 1 despite that restriction produces:

`[0,88), [77,162), [151,236), [225,303)`,

with token counts `256, 256, 256, 235`. Those outputs demonstrate the straightforward intended behavior, not a resolution supplied by the specification.

**Repair:** include the text’s start explicitly in the boundary set and pin leading-whitespace coverage in CH-1. State empty-input behavior alongside it. This is a localized definition inconsistency, not evidence of a runtime hang.

**Window progress and round-two coordinate repair**

The repaired rule reproduces the specified first three ranges for 300 `㌕`:

`[0,85), [74,159), [148,233)`.

Across 33 distinct diagnostic strings, I observed no stalled window or standalone window exceeding 256 tokens when following the stated first-start exception. The probes included empty and whitespace text, repeated compatibility characters, combining marks, Jamo, special-token text, NULs, zero-width characters and seeded mixed strings. Several exercised endpoint shortening.

The “first boundary after `b`” clause prevents repeated starts when its prerequisites hold. These probes do not prove universal progress: the implementation still needs to establish that shortening always leaves a usable forward endpoint and that the next start does not skip uncovered text. CH-1’s production/reference execution remains future evidence. I found no additional concrete progress counterexample.

Tokenizer diagnostic binding:

- `.dev/downloads/multilingual-e5-small-614241f/onnx/tokenizer.json`
- SHA-256: `0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39`
- `tokenizers` 0.23.3; added sequence special tokens, padding and truncation disabled.
- No model weights or product chunker were loaded.

**Disposition of the round-two findings**

| Finding | Round-three assessment |
|---|---|
| **SC-D205-R2-01** | The zero-uncertainty constant-sample defect is repaired. Statistical closure is not achieved because of **SC-D205-R3-01**. |
| **F-D205-R2-01** | Token/source-coordinate reconciliation and the `㌕` ranges are repaired. The boundary-origin residual is **F-D205-R3-01**. |
| **F-D205-R2-02** | **Repaired at specification/evidence-design level.** All tag changes advance generations; generation identity is captured at read and preserved through publication, merge and rebuild; stale entries cannot establish coverage. Q4-5 now exercises the missing interleavings. |
| **F-D205-R2-03** | **Repaired.** Q4-1(m) exercises a surviving void row and its original receipt. Branch (c) uses withdrawal of authorization as a reachable failed precondition. |
| **F-D205-R2-04** | **Repaired.** C-9.2-13, C-16-23 and Q4-6’s mutant wording agree with the operative retention and whole-correction refusal rules. |

**Generations, pruning and containment**

The repaired generation contract now composes coherently with D2 §3 and annex R6:

1. A producer reads generation `g`.
2. A tag change establishes `g+1`.
3. Publishing or merging the old output preserves `g`; it cannot relabel that output as current.
4. The old representation cannot cover the current span. Until current analysis is published, the span remains in the delta and must be scanned exactly or reported unevaluated.
5. Pruning an old segment cannot discharge that delta obligation.

Retaining an old dictionary may cause extra work, but it cannot justify claiming that the current span was searched. D2 §3.4’s insufficiently-current-summary rule remains applicable.

Containment also has an explicit transition: deterministic fallback analysis can run while model-based processing remains blocked; deferred detection, after the appropriate review, starts the next generation. Q4-5 pauses the fallback producer across that transition. The correction barrier’s scope now distinguishes language changes from replacement/retraction, preserving unaffected spans and tag-independent vectors.

These are documentary closure judgments. I ran no publication, merge, rebuild, containment or recovery experiment.

Q4-2 also improves the physical-copy evidence by requiring decrypted recoverable representations and a known-positive pre-purge backup. That is a better test design, not executed erasure evidence.

**Standing questions and authority boundaries**

- **A2:** the proposed removal of wrapped keys after live purge remains an alternative to the separate store adopted in Owner Questions 25. The owner must explicitly consider that departure. Stronger Q4-2 coverage does not itself ratify it.
- **B16:** the distinction between transient vectors/inference copies and retained canonical plans/offers resolves the technical contradiction, but the narrower reading of “never retained” still needs explicit owner consideration.
- **Statistical procedure:** SC-D205-R3-01 must be resolved before the procedure is frozen or relied upon for comparative qualification.
- **Bench decisions:** permission for real development sessions and candidate-model processing, the Chinese source, and the proposed two-point margin, three-point language limit and minimum of 60 independent units remain owner questions in bench §9. Existing latency targets are unchanged.
- **Implementation and qualification:** no runtime acceptance follows from this review. Production chunking, generation concurrency, recoverable-key absence, episode independence, judge validity, performance and the assembled gate remain separately owed.

D1 §11 and core §17.2 retain their distinction between requested and beyond-deliverable inspectability surfaces. This review accepts no additional product surface.

**Input binding and integrity**

All filenames below are relative to `workplans/active/`. All six supplied hashes and the round-two review hash matched on entry and at closeout.

| File | Verified SHA-256 |
|---|---|
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_72.md` | `5eb28e9ba9bba8c75ba04405015742bf21a195af928fa81956a9a65234141d47` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_72_Change_History.md` | `5426003b252a526a95f0bba771cfbe7801aca06d11736702e23461e215a395aa` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_74.md` | `3d4eef43cbcf31c99978620e9c93a00a0bc6301a4666e33ea172ce4f81809a6b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_74_Change_History.md` | `d2bd0a2c3499366e1998f571d52a5a0de2bbc793bff55ead7f7f0493d1c8044e` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_5.md` | `c9fe6f0475d544051fabf3e70442784edaf531acad011442e33408ebd9579f86` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_5_Change_History.md` | `de55de3f66bf5f1128af850f8740afd1ca6e877e52260571bad4605b6d64ed48` |
| `UPMS_D205_Package_Independent_2_Astra_Review.md` | `ee177b7773ab0c984d3174046f5d0a5b5cda3bb951b4c727d09030a993be4beb` |
| `UPMS_Review_Request_D205_Package_Independent_3.md` | `d90df4a6302e98234fa80da09c4e2873015f05cf666d41be3db3600bed7546c7` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32.md` | `85729d1af6f070818da1cd30c2b1948849b94bbe4bd41448867de65a8551b7bb` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| `UPMS_Retrieval_Method_D2_Candidate_1_15.md` | `03e51b808eda3693cb7884dc93ae96c2798d3d1e9a57719cbbcf05bce871599a` |

All three change maps replayed byte for byte, with every replacement matching exactly once:

| Transition | Edits | Verified predecessor SHA-256 |
|---|---:|---|
| D4 0.71 → 0.72 | 9 | `b97ff525aef699d0a947de2197989f41a2f30ffe729b9c190df1eb8b6936d798` |
| Evidence 1.73 → 1.74 | 13 | `451af779bedb7b35c6153ab85e3076de06fdf3b3ce725cb5531360df7f87094f` |
| Bench 1.4 → 1.5 | 4 | `09c3305d18c85d29cf22619dc4bfb11c1c2bddaec64fc5cbf04c129742b753b5` |

The predecessor filenames are those identified in the bound change maps. Bench 1.5’s changes are reference reconciliation; no independent bench-rule defect was established here.

Accepted-current identities were checked against the ratification records, not inferred from frozen status lines:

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

Additional decision and tension records checked:

| File | Verified SHA-256 |
|---|---|
| `UPMS_Owner_Decision_Open_Rulings_2026-12-03.md` | `4f2ac490079a77ff57b24aed112ad0194bb55f70e71813a8866a6e62fb92ffb6` |
| `UPMS_Owner_Questions_25_2026-12-03.md` | `497f3789860e098109c3c1c45c00022d936d132ca4cd83187c372aae446ed6c4` |
| `UPMS_Slice_1a_Core_Increment_16c1_Claude_Independent_Review.md` | `057a6506183fb4d669b80572ac03d43e39c4839ec0370e6032c257de279b1193` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_D2_1_7_Independent_Review.md` | `9c6e96ad98f0fe13376c7c64552785d8eb24cb9d86f79e3b139655e54395a7c8` |
| `UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |

**Material findings and realized-results envelope**

The material findings are **SC-D205-R3-01** and **F-D205-R3-01**. Their materiality is false comparative qualification and an inconsistent source-boundary definition, respectively. No empirical retrieval-quality improvement or degradation was established.

This work **prepared ratification evidence and produced realized diagnostic results**: hashes, exact change-map replays, statistical derivations and calculations, standalone bootstrap intervals and tokenizer/window outputs.

It ran **no database suite, daemon, production analysis program, production chunker, model inference, restore, purge, concurrency experiment or retrieval benchmark**. It reviewed no code in `.dev/wt*`. An attempted SciPy import failed because that environment lacked SciPy; the statistical diagnostics subsequently used the Python standard library.

The null envelope covers documentary conformance, the specified statistical counterexamples and the bounded tokenizer probes. Materially unexamined areas include actual study-generator independence, production statistical implementation, full sampling-law calibration, human/model-judge validity, runtime generation fencing, physical backup recoverability, performance and assembled gate qualification. Historical execution claims were read as attributed reports, not independently reproduced measurements.

No files were changed and no Git publication action was taken. This response is the complete record for the user-designated saving step; I do not claim to have written the destination file. No product retention or projection behavior was changed.

**Variants evaluated**

The documentary comparison covered three successor texts and their immediate predecessors, with unchanged parents checked separately.

The statistical falsification examined one constructed three-point population, its nine nonconstant no-large-loss sample compositions, and nine corresponding primary-outcome samples. Three distinct constant diagnostic samples were also evaluated: full category improvement, neutral category and full primary improvement. Exact bootstrap-distribution calculations and finite-resampling checks are two analyses of overlapping samples, not independent trials. The neutral-category masking construction was a logical counterexample, not a completed population simulation campaign.

Tokenizer work examined **33 distinct synthetic strings**: twelve initial diagnostic strings, twenty seeded strings across five character families, and one additional leading-whitespace compatibility-character string selected after inspecting the earlier offsets. Repeated examinations of the same string are not counted again. Selection sought falsifying cases; no held-out study data or model outputs were used.

Earlier author searches, including the reported six-string program, were not reconstructed completely. Whole-project variant counts and prior selection history remain unknown. These local counts are not a claim about the complete development search.

**Recorded-tension search**

I searched the local workplan index, active review/decision/ratification records and semantic history using current and predecessor D1/D2 identities, D1 F-39/F-43/F-44/F-46/F-49, D2 pruning and evaluation anchors, D-205 findings, F-16C1-02/-05/-07–09, SC-I16C1-01, F621-01, F625-01 and F-D122-01. Targeted reading followed those searches. This was not an exhaustive historical rereview.

| Record, binding and native asserter | Recorded entries and applicability to this review |
|---|---|
| Claude/Opus 5.5’s 16c-1 review, F-16C1-02/-07–09; evidence §6.6 | Records baseline masking, unbound analysis inputs, constant-sample and tie choices. Round two challenged the proposed constant-point interval; evidence 1.74 replaces it. Baseline freezing and the constant bound are improved, but the inherited nonconstant method now bears **SC-D205-R3-01**. |
| Same review, F-16C1-05; D2 §10.6 | Records shared facts/seeds. Astra’s D2 1.7 review left instantiated independence and binomial-model applicability unverified. Both entries remain relevant to eventual study qualification; this package supplies no execution-level closure. |
| Same review, SC-I16C1-01/F-16C1-10; D2 context cost and `k*` | The proposed evidence text carries the documentary cost repair. No implementation or witness-search qualification was established here. |
| Round-two Astra review and evidence/D4 change maps | The prior NO-PASS findings and author-proposed repairs were checked as revision-scoped evidence. Their present dispositions are recorded above; native records were not edited. |
| Owner Questions 25 and D-205; owner direction recorded by Claude | D-205 adopts revision direction and expressly withholds ratification. A2’s alternative and B16’s narrower retention interpretation remain explicit owner matters. |
| Language-tagging-cost record, Claude/Opus 5.5; D4 0.48 §§8.2–8.3 and core 6.29 §14.2 | Recorded **open**, with synthetic single-host timings and real-prose/non-Latin limits. Relevant to language-processing qualification; no performance disposition is supplied here. |
| Core 6.25 closure ledger, Astra; F621-01 | The older ledger records the oracle issue **open**. Later annex T148 explicitly carries T167’s resource-outcome qualification. Both entries are retained: documentary reconciliation is not an executed confidentiality pass. |
| Closure ledger and ratification records; F625-01 and F-D122-01 | Recorded owner-carried documentary debts remain; this review neither silently closes them nor turns them into new runtime findings. |
| Closure ledger; TE-R11, TE-R17, V4-12 and V4-15 | Recorded **open** propagation, terminal-warrant and integration obligations remain outside this bounded revision. No global closure is inferred. |

SC-D205-R3-01 is bound to the comparative evaluation concretization of D1 1.22 §9’s evaluation handoff, D2’s evaluation ownership and core §15.2, specifically evidence 1.74 §6.6 and its inherited nonconstant procedure in accepted evidence 1.71. It challenges the statistical assurance, not those parents’ general demand for honest uncertainty.

These applicability judgments are AI/Astra’s review assessments, not owner dispositions. The live GitHub issue query failed to connect to `api.github.com`; current native issues, private correspondence and excluded worktrees were not searched. Those are coverage limits, not evidence of absence. Memory supplied review-format discipline only; current authority and substantive findings were checked from present files.

