3 December 2026 · **D-207 package, independent review**  
**Reviewer/asserter:** Astra, OpenAI GPT-6-family Codex, AI.  
**Governing method:** SSDP 7.2.1.

**SC-D205-R3-01 is not ready for closure.** The replacement’s fixed-margin betting argument is sound under its stated conditional-mean assumption. The complete interval/decision contract and its downstream validation still have material gaps.

| Subject | Decision |
|---|---|
| **(a) D2 1.16** | **NO-PASS as written.** The one-sided test is supportable; the interval and directional-decision contract needs repair. |
| **(b) Evidence 1.77 with D4 0.75 and bench plan 1.8** | **NO-PASS.** Validation can remain masked, baseline eligibility is weakened, the bench binding conflicts, and two evidence cases are insufficiently discriminating. |
| **(c) Core 6.33** | **PASS for the bounded D-207 revision.** Its size and margins implement the owner’s decision. This does not validate the lower-level procedure or authorize the proposed exclusion of a baseline. |

This review is outside Claude/Opus 5.5’s family. It is **not independent corroboration of earlier OpenAI reviews**. Common-mode limits include shared specifications, historical reviews and the supplied development-population choices. No subagents were used.

These are technical review decisions, not owner ratification, implementation acceptance, study qualification or permission to resume suspended uses.

**SERIOUS CHALLENGE SC-D207-01 — D2: inversion and directional conclusions are not a complete decision contract**

**Binding:** D2 1.16 §10.8, especially “Interval”; evidence 1.77 §6.6, “Analysis.”  
**Earliest owner:** D2; downstream outcome handling belongs in the evidence specification.

The assertion that “the interval excludes zero” and “the test at `m = 0` rejects” are equivalent is false for the defined **one-sided** test.

For example, take 200 observations with `D = +1`. The test of `E[D] ≥ 0` never rejects: its maximum log capital is zero. The mirror rejects strongly. A correctly reflected two-sided confidence set excludes zero in the opposite direction. Direction cannot be omitted from the equivalence.

There is also a reachable conflict between the two directional tests. Using the specified recurrence, exact rational stake arithmetic and logarithmic accumulation:

| Frozen sequence | Maximum log capital, original test at zero | Maximum log capital, mirror at zero |
|---|---:|---:|
| Eight `−1`, followed by 192 `+1` | 3.805251799840 | 96.457688599817 |

The rejection threshold is `log(40) = 3.688879454114`. The original test first crosses at observation **8**; the mirror first crosses at **31**. Both rejections persist because the procedure uses running maxima.

This does **not** refute either test’s error bound. Such a trajectory has positive probability under an admissible IID population, and confidence procedures may fail on their error events. It does refute any assumption that the two directional decisions are mutually exclusive. The evidence text should explicitly prescribe the resulting status rather than leave precedence to the implementer.

The inversion also needs its own warrant. Predictable, bounded betting establishes coverage of an inverted **confidence set**; it does not automatically establish that the set is an interval for every margin-dependent stake. The cited paper distinguishes these claims and discusses nonconvex aGRAPA sublevel sets. That example uses different details and is **not** a counterexample to this exact stake. My searches likewise established no disconnected-set counterexample for this stake. Consequently, interval shape remains an unproved requirement, not a demonstrated failure of coverage. [Waudby-Smith and Ramdas, version 7, §§B.3 and E.4](https://arxiv.org/html/2010.09686v7#A5.SS3)

**Required repair:**

- Define the reflected inversion explicitly, including testing `−D` at **`−m`**:
  `C_n = {m ∈ [−1,1] : neither R(D,m) nor R(−D,−m) rejects}`.
- Distinguish exclusion above zero, exclusion below zero, and conflicting directional rejections.
- Establish interval shape for this precise construction, or specify confidence-set reporting or a conservative interval enclosure. An enclosure must not inherit an unproved test/endpoint equivalence.
- Define endpoint handling: at `m = 1`, the displayed cap divides by zero. An explicit extended-real convention or endpoint branch suffices.
- State whether the `1e−9` guard is measured in **log-capital units**, and define conservative handling of numerical uncertainty.

The fixed-margin test should be retained unless a separate defect is found. This challenge concerns its complete reporting and decision semantics, not a demonstrated inflation of its conditional Type-I error.

**F-D207-01 — High — §6.6(b) can still pass through unrelated conditions**

**Binding:** evidence 1.77 §6.6, “Validation of the analysis,” part (b).  
**Owner:** evidence specification, constrained by D2.

“Each condition alone” is the right intent. However, requiring other **population conditions** to hold by wide margins does not ensure their **sample tests** pass. The denominator and event meant by “observed pass share” must explicitly be the focal condition’s own decision.

I constructed an independent diagnostic with the proposed 200 episodes and uniform, independent selection of one to three of eight categories. For each covered category question, let its three repetitions have the same binary completion outcome:

- In category 0, `UPMS ~ Bernoulli(0.4)`.
- In every other category, `UPMS ~ Bernoulli(0.55)`.
- `B0 = 1 − UPMS`; `B1 = 0`.
- Question outcomes are independently generated.

The resulting population means are:

| Condition | True value |
|---|---:|
| Category 0, B0 minus UPMS | **+0.20**, exactly the challenged limit |
| Other categories, B0 minus UPMS | −0.10 |
| Overall, B0 minus UPMS | −0.0625 |
| Overall, UPMS minus B1 | +0.53125 |

Thus every other condition holds with substantial slack.

Across **20,000 studies**, seed `2070303`:

| Analysis | Count |
|---|---:|
| Correct focal test rejects at the boundary | 160 |
| Correct whole gate passes | 0 |
| Whole gate passes when the focal test is replaced by **always pass** | **0** |
| Studies with a category below 30 episodes | 33 |

For the broken focal test, the whole-gate pass fraction is zero; its one-sided exact 99% upper bound is **0.000230232**, or **0.0230%**. That comfortably satisfies a 2.5% ceiling while the focal test itself falsely approves **every** boundary sample.

This is a falsification of the **whole-gate interpretation** of part (b), not of the betting method. If “Each condition alone” is intended to require direct component measurement, make that operative and remove the ambiguity.

**Repair:** evaluate and report each focal rejection rate over every simulated sample, independently of other conditions’ outcomes. Report whole-gate rates separately. Include a focal always-pass mutant: it must fail this validation even when unrelated tests prevent every gate pass.

**F-D207-02 — High — Baselines that previously gated a category can now disappear**

**Binding:** evidence 1.76 versus 1.77 §6.6; core 6.33 §15.2; D-207.  
**Owner:** evidence specification. An intentional change in baseline obligations requires the owning decision.

The accepted predecessor gates each category against every baseline that covers **all episodes of that category**. Candidate 1.77 instead gates only baselines that cover **every episode of the entire study**.

Concrete trajectory:

1. B2 fits every episode in a short-context category.
2. B2 cannot fit some long episodes elsewhere.
3. In the short category, UPMS completes `2/3`, B2 completes `1`, and B0/B1 complete `0`.
4. UPMS strongly beats B0/B1, but loses **33⅓ percentage points** to B2 in that category.
5. Candidate 1.77 excludes B2 from every gating condition because it is incomplete elsewhere.

The accepted category-specific rule would retain B2 in that category. D-207 changes margins and sample size; it does not authorize this baseline exclusion.

**Repair:** preserve the category-specific baseline roster, or obtain an explicit decision changing it and reconcile the core’s baseline language. Missing results from a baseline expected to run remain incomplete evidence.

Core 6.33’s bounded PASS does **not** endorse this narrowing. The coherent parent requirement can be preserved by repairing its evidence concretization.

**F-D207-03 — Medium — Evidence §6.10 still binds the suspended bench plan**

**Binding:** evidence 1.77’s opening binding and §6.10; bench plans 1.7 and 1.8.

The opening binding names **bench 1.8**. The operative §6.10 still names:

`UPMS_Retrieval_Bench_Plan_Candidate_1_7.md`

Bench 1.7 §5 suspends freeze, held-out confirmation and adoption. Meanwhile, the new §6.10 sentence and D4 0.75’s adoption clause anticipate the replacement procedure.

This is a conflicting operative dependency, not permission to select whichever version is convenient. The change map replays correctly because its bench-name replacement changed the first occurrence only.

**Repair:** bind the intended bench consistently at every operative consumer and recheck the suspension/resumption chain.

A smaller reconciliation debt also remains: D2 1.16 §10.6 still describes core §15.2’s **100** held-out episodes. The specific new study clauses prescribe 200, but this inherited reference should be corrected.

**F-D207-04 — Medium — V-56 does not isolate union rights; X31(c) combines independent triggers**

**Bindings:** evidence 1.77 V-1, V-56, C-7.1-1, C-7.1-2 and X31(c); D4 0.75 §§7.1 and 10.5.

**V-1 is substantively repaired.** With `owner = -wcm` and `other = ----`, a successful read of an own record exercises own-record entitlement. Removing that entitlement should refuse the read.

**V-56 remains insufficient.** Its owner-read check can pass with the union implementation removed:

| Target | Correct union evaluation | First-matching-entry mutant |
|---|---|---|
| Own record, `other = r---` | Read allowed | Read allowed through own-record entitlement |
| Own record, `other = ----` | Read allowed | Read allowed through own-record entitlement |

The case does not explicitly supply a readable non-owned target, and Slice 1a-core has one human owner. Merely saying “the owner reads” does not isolate the union.

A simpler in-slice discriminator is to split a **non-read right** across entries—for example, `owner = r--m`, `other = -wc-`—and exercise an authorized write. Own-record read entitlement cannot mask a first-entry mutant denying that write.

Therefore C-7.1-1’s promotion to **covered** is not yet supported by the written trajectory. C-7.1-2 also retains the old, now-false explanatory note saying `other` never applies to the owner; that note needs reconciliation.

**X31(c)** creates both a no-declarations turn and a missing-predecessor reference in one session, then requires that session’s gap to appear. A mutant omitting either trigger can still report the other and satisfy that assertion.

**Repair:** exercise the triggers separately, assert the specific disclosed limitation in JSON and text, and include a complete-session control. A combined case may remain as an additional integration case.

D4 §10.5’s refusal to invent adapter-outage intervals or missing-turn counts is sound. A no-declarations limitation must be described as such: it is not evidence that a captured turn’s text is missing. These cases should preserve that distinction.

The Appendix B counts themselves are correct: **736 covered, 32 structural, 21 not-testable, 3 later-slice, 3 owner-blocked, 3 partial; total 798**. Correct arithmetic does not establish coverage.

**F-D207-05 — Medium — The heuristic exemption is not a reproducible acceptance rule**

**Binding:** evidence 1.77 §6.6, “Text.”

The new requirements address the recorded shortcuts: exclusive closing sentences, absent-only fields, trivially returnable context and question vocabulary absent from one system’s corpus. These are useful changes.

However, the exception for a program’s **“own trivial case”** is undefined. The text also leaves the threshold’s scoring unit and category/language application insufficiently explicit. This matters because the preceding Claude review records materially different scores when one diagnostic counts parts and another counts whole questions.

A developer can classify a high-scoring category as a heuristic’s trivial case and avoid the required generator revision. The frozen generator identity does not itself freeze that exemption.

**Repair before accepting the diagnostic rule:**

- Enumerate program/category exemptions before inspecting their scores.
- Define whether completion is counted by part or whole question.
- Specify whether the 75% ceiling applies separately to each category/language cell and how empty cells are handled.
- Bind the diagnostic program versions and retain all generator revisions and results.

Thirty phrasings and six weak heuristics do not prove the absence of other shortcuts. Human audit and bounded synthetic-workload claims remain necessary. I found no basis to claim that these textual requirements, once made testable, inherently favor UPMS; neither do they establish neutrality by themselves.

**What survived the statistical attack**

For a fixed margin with `0 < μ0 ≤ 1`, the recurrence is predictable:

- Every term in `a_i` and `b_i` is determined by observations before `i`.
- Although `a_{j+1}` includes observation `j`, the variance sum uses only `j < i`.
- `b_i > 0` because of the positive initialization.
- `0 ≤ λ_i ≤ 3/(4μ0)`, so every wealth factor is at least `1/4`.

Under the stated conditional null,

`E[X_i | history] ≤ μ0`,

the expected next factor is at most one. Thus the exact capital process is a nonnegative supermartingale starting at one. Ville’s inequality supports the running-maximum rejection rule. Optional crossing within a valid ordered sequence is not itself a defect.

Likewise, the **intersection rule** is sound for a fixed gate: if at least one required condition is false, gate passage implies rejection of that condition’s null, whose probability is at most `α`. Conditions need not be independent.

This establishes neither simultaneous coverage of every reported interval nor a 2.5% bound on falsely declaring **failure** through the union of many mirror tests.

I replaced the supplied level calculations with an independently written recurrence. All runs used seed `2070301`, 20,000 independent samples per population, and the conservative log-threshold guard.

| Population for `D = baseline − UPMS` | Margin | Units | Rejections | Share | One-sided 99% upper bound |
|---|---:|---:|---:|---:|---:|
| `{1,0}`, probabilities `{.05,.95}` | .05 | 200 | 257 | 1.285% | 1.483% |
| `{1,−1/3,1/3,0}`, `{.06,.12,.09,.73}` | .05 | 200 | 246 | 1.230% | 1.424% |
| `{1,0}`, `{.20,.80}` | .20 | 200 | 360 | 1.800% | 2.031% |
| `{1,1/3,−1/3,0}`, `{.15,.24,.09,.52}` | .20 | 200 | 267 | 1.335% | 1.536% |
| `{1,−1}`, `{.5,.5}` | 0 | 200 | 229 | 1.145% | 1.332% |
| `{1,−1,0}`, `{.05,.05,.90}` | 0 | 200 | 123 | 0.615% | 0.756% |
| Round-two population: `{1,0}`, `{.06,.94}` | .05 | 300 | 69 | 0.345% | 0.454% |
| Round-three population: `{1,−1/3,0}`, `{.07,.03,.90}` | .05 | 300 | 110 | 0.550% | 0.684% |

These results support the proposed fixed-margin method within these populations. They are not proof for all distributions; the supermartingale argument supplies the general warrant under its assumptions. The independently observed 0.55% for the old round-three population is compatible with the author’s separately seeded 0.53% report.

Exact-rational stake calculations compared with 80-decimal logarithms showed a maximum observed double-precision accumulation discrepancy of approximately **1.59×10⁻¹³** in the selected probes. A constructed near-threshold case was suppressed by a `1e−9` log-domain guard. This supports that guard for the probes, not an unrestricted all-size numerical guarantee.

**Population, independence and claim limits**

A frozen phrase bank or repeated fact name does **not**, by itself, make independently sampled episodes statistically dependent. Conditional on a fixed bank, independent episode draws can remain IID. That supports inference about that fixed generator, not generality across unseen phrase banks, human projects or real users.

The complete unit must include its system execution and scoring. Shared mutable memory, cross-episode adaptation, shared random latent effects or outcome-dependent ordering can invalidate the conditional-mean premise even when episode-generation seeds differ. These are future qualification obligations; I inspected no excluded implementation to decide them.

In particular, **“order frozen before systems run” is not sufficient evidence of valid ordering**. Suppose an IID generator produces two equally probable episode types whose predetermined scores yield `D = −1` and `D = +1`. Sorting the first type ahead of the second before execution gives the test eight initial `−1` values whenever at least eight such episodes were drawn. For 200 episodes that event has probability

`1 − 1.47417414×10⁻⁴⁸`.

The ordered sequence then violates the conditional-mean assumption. This is an applicability counterexample, **not** a counterexample inside the theorem’s assumptions. Preserve draw order, or justify an ordering independent of the episode information governing scores.

Uniform independent category selection supports per-category subsequences drawn from the conditional population “episode covers category c.” Overlap between categories does not require a multiplicity correction for the conjunction gate. For a fixed category, its count is `Binomial(200, 1/4)`:

- `P(count < 30) ≈ 0.000210338`;
- the union bound over eight categories is approximately `0.00168271`.

The specified inconclusive outcome and prohibition on redraw preserve the conservative interpretation. Category quotas must not be enforced by silently conditioning or regenerating held-out samples.

D2 §10.6’s separate rate-qualification contract still prohibits shared planted facts between its counted units. The mathematical observation about fixed banks does not waive that accepted contractual requirement.

The bench’s optional real-session population needs an additional applicability account. Naming a source session as the unit does not demonstrate independent sampling from the population required by §10.8; continuing sessions may share project history. Owner-selected margins and sample sizes cannot repair dependence. Until justified, those results cannot inherit the new test’s assurance.

Finally, the fixed-gate argument is not a bound over unlimited fresh comparative or adoption attempts. D2 §10.6 supplies a lineage budget for its rate requirements; §10.8’s fixed 0.025 must not silently be advertised as an equivalent selected-result guarantee across repeated studies. State the comparative/bench assurance boundary and any governing attempt budget before confirmation.

**The 20-point limit and core verdict**

A true **19-point category loss is inside the owner’s adopted tolerance**. Its eventual passage would not be a false pass against a 20-point limit. The package must not describe this as proving that UPMS has no meaningful category harm.

The strict tests `< .05` and `< .20` are conservative sufficient conditions for the owner’s “at most” limits. Equality need not be certified at a finite sample size.

Core 6.33 correctly changes the study to **100 development plus 200 held-out episodes**, with the five-point overall and twenty-point category limits. Requiring 30 episodes per category is compatible with an inconclusive outcome when the one-shot draw falls short. I found no new material defect in that bounded D3 revision requiring rejection of its size or margins.

The core’s PASS is limited to those changes against its accepted predecessor. It does not release the study while the D2/evidence package remains unaccepted, endorse the baseline narrowing, or constitute a fresh exhaustive review of unchanged architecture.

**Standing questions and resumption boundary**

- **D-207 settles the comparative study’s margins and size.** They should not be reopened merely to obtain a favorable diagnostic.
- **Bench margins and unit numbers remain unset.** D-207 explicitly supplies none.
- Permission for real-session data, candidate-model processing of those sessions and the Chinese real-data source remain bench owner questions.
- Development-based power planning must be rerun on the actual frozen design, including every gating baseline, category minimum and scoring rule. I did not validate the complete Questions 27 power table.
- **A2 and B16 are no longer outstanding owner-consideration questions:** D-206 records explicit consideration and ratification of those departures.
- D-206’s suspension remains governing. Neither this review nor the candidate headers close SC-D205-R3-01 or authorize a study freeze, held-out confirmation, adoption record or qualifying measurement.
- Production analysis, generator isolation, judge validity, actual mutation discrimination, performance and the assembled gate remain unqualified.

D2 §10.8 identifies its material per-unit scores, order, stakes, capital paths, decisions and planning results, and its owner/reviewer readership. Its designation of these as study records rather than new product surfaces is appropriate. D1 §11 and core §17.2 retain their within/beyond-deliverable distinctions; this review accepts no additional product surface.

**Verified input identities**

All filenames in this table are under `workplans/active/`. All ten supplied candidate/change-map hashes matched on entry and again at closeout. The two decision-record hashes and Questions 27’s hash also matched.

| File | SHA-256 |
|---|---|
| `UPMS_Retrieval_Method_D2_Candidate_1_16.md` | `963a4d8843caedd435b357f358e94dcb6a33081beae86661c100c349768ae9ae` |
| `UPMS_Retrieval_Method_D2_Candidate_1_16_Change_History.md` | `e79e44e6ac4216a69d458aa18168a712d55a846d458992aacae37dbf53d4f221` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_77.md` | `9854349536eed8212c1c8b7db0903584b2e707fd0fe2ee4f73f36b2193d18f49` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_77_Change_History.md` | `7772507f0f43186bb8a1c836a15099782376aa682b966fb5e207f5b71109dbd2` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_75.md` | `0e28561ee0d3e13d54262c54507d6cd9f79b375dd3811b3e36f6eccc110c36a4` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_75_Change_History.md` | `b32987c4babff2dd28925a0999bf8570f86c017aaa015f2a66e23f5193a13cb7` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_8.md` | `6f0911faf232f4078423b543e0154ee34775f685a16f2c0eaef9ffede4f09f3f` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_8_Change_History.md` | `4bcd3be1ef17297512ca68e7e78e0dc5eb7cbdd069a69e9c61a0e4f70387d40d` |
| `UPMS_Architecture_Manual_Review_Candidate_6_33.md` | `55ff830ad5f92037235b87314643da9407dc624df0265eff21c51f1b796ee589` |
| `UPMS_Architecture_Manual_Candidate_6_33_Change_History.md` | `53a8515e31728aa4ad9ebf048a8b30a61123b6b6d4fb58f158c396e247834ef9` |
| `UPMS_Owner_Ratification_D205_Package_2026-12-03.md` | `4ce12e0315bc725c61b04622d5f1ad28af958b633479431665aee8953ba50c30` |
| `UPMS_Owner_Decision_Study_Rule_2026-12-03.md` | `4243e4b703319d379465dbc8f085eb7b135aa7ec70ef24d643790e2b3666d058` |
| `UPMS_Owner_Questions_27_2026-12-03.md` | `cdde930603c35ea5b445911d579744ab778e8841cc415011995851f7b631447e` |

All six accepted-current text bindings in D-206 were independently verified, including the unchanged retrieval annex. Each change map matched its predecessor and replayed byte for byte:

| Transition | Exact replacements |
|---|---:|
| D2 1.15 → 1.16 | 6 |
| Evidence 1.76 → 1.77 | 17 |
| D4 0.74 → 0.75 | 7 |
| Bench 1.7 → 1.8 | 4 |
| Core 6.32 → 6.33 | 5 |

Additional principal evidence bindings:

| File | Verified SHA-256 |
|---|---|
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_D205_Package_Independent_3_Astra_Review.md` | `3f1b9011d0f3bbec0201bd6440675322592f62c98efcf6ed3ac85db93b1130d8` |
| `UPMS_D205_Package_Independent_5_Astra_Review.md` | `0ac06a542c9ad33fb078fc8d4ecd9f6a45f513cdb4ea2a08bef801627e3470f3` |
| `UPMS_Slice_1a_Core_Increment_16c1_Claude_Independent_Review.md` | `057a6506183fb4d669b80572ac03d43e39c4839ec0370e6032c257de279b1193` |
| `UPMS_Slice_1a_Core_Increment_16c1_Claude_Independent_Review_3.md` | `f2057e423bbd9218173fa6ff59a5640fdcfb93b9e8699c284387e10df8e1fc3a` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_D2_1_7_Independent_Review.md` | `9c6e96ad98f0fe13376c7c64552785d8eb24cb9d86f79e3b139655e54395a7c8` |
| `UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |

The author scripts were read, not executed wholesale:

| Path | SHA-256 |
|---|---|
| `.dev/wip/stats/power.py` | `3f507e0d0ac51b23fcc31b960cb268c8430f3e19b2a0294e2225999881adc11d` |
| `.dev/wip/stats/joint.py` | `f21a7d935995bdbd47c6ca8e57d381985567d84d3234532d177254000f8a1bca` |
| `.dev/wip/stats/check.py` | `bc1534b5e96948236ed0d57697fe04a5f176badc006f3e14a49bde95fcb25dbb` |

**Material findings and realized-results/null envelope**

Material findings are **SC-D207-01 and F-D207-01 through F-D207-05**. Their materiality is incorrect or incomplete statistical interpretation, masked validation, omitted regression protection, conflicting authority bindings and evidence that can pass a defective implementation. No empirical UPMS superiority, degradation or runtime defect was established.

This work **prepared review evidence and produced realized diagnostic results**: hash verification, change-map replay, inventory counting, exact and high-precision recurrence probes, numerical population experiments and logical permission/coverage counterexamples.

Environment: Python **3.10.12**, NumPy **2.2.6**, SciPy **1.15.3**, mpmath **1.3.0**. Simulation confidence bounds were one-sided 99% Clopper–Pearson upper bounds.

The null envelope covers the specified document changes, mathematical assumptions and reported diagnostic populations. Materially unexamined areas include actual generator behavior, model execution and isolation, production analysis code, human/model judging, real-session dependence, full power planning, runtime authorization, capture, database behavior and assembled gate qualification.

No database suite, daemon, model inference or retrieval benchmark was run. No code in `.dev/wt*` was judged. Historical realized results were read as attributed reports, not reproduced measurements. No repository files were changed and no Git publication action was taken. This response is the complete record for the designated saving step; no separate filesystem write is claimed. No product retention or projection behavior changed.

**Variants evaluated**

The documentary review covered five successors and their immediate predecessors, with accepted parents checked separately.

Numerical work comprised:

- **Eight population laws**, 20,000 samples each, using seed `2070301`.
- **One additional joint population**, 20,000 studies, using seed `2070303`, evaluated with the correct focal test and an always-pass focal mutant on the **same samples**.
- **Seventeen named scalar sequence/margin probes**, with overlapping high-precision re-evaluations, plus an adaptive near-threshold root calculation.
- **324 enumerated two-block paths** and **2,400 generated block-path probes**, seed `2070302`, searched over margin grids. These are probe counts, potentially containing duplicate paths, not independent study variants. No nonmonotone rejection boundary was found on those grids.
- A further **20,001-point inversion grid** for the eight-wins/192-losses sequence retained no grid points. This is a diagnostic observation, not proof that the exact continuous set is empty.

The threshold search’s internal parameter evaluations were not separately retained as a variant ledger. Selection was explicitly adversarial and adaptive; no diagnostic was selected as a performance winner. No held-out study data or model outputs were used.

The author’s broader development search and complete earlier selection history were not reconstructed. The local counts above are not whole-project counts.

**Recorded-tension search**

I searched the local workplan index, active decision/ratification/review records, change histories, the core closure ledger and semantic history by current and predecessor D1/D2 identities and relevant anchors: §10.6, §10.8, §6.6, §15.2, SC-D205-R3-01, F-16C1-05, F-16C1-R3-02, F625-01, F-D122-01, and the deferred theory/integration findings.

| Record and native asserter | Recorded entries and present applicability |
|---|---|
| D-205 rounds three through five, Astra/OpenAI; comparative interval and bench adoption | Round three records the statistical challenge and masking defect; rounds four/five establish containment. D-206 explicitly ratifies with that challenge **open**. The proposed replacement improves the method but does not yet close the complete obligation. |
| D-206 and D-207, owner decisions recorded by Claude/Opus 5.5 | D-206 accepts the predecessor package with suspension; D-207 chooses margins and size but expressly ratifies no replacement text and sets no bench margin. |
| Claude’s 16c-1 reviews, F-16C1-05 and F-16C1-R3-02 | Shared planted-fact identities were recorded against §10.6’s no-sharing contract. Later diagnostics record sentence/field shortcuts and differing scoring units. The new text addresses those mechanisms in design; implementation closure was not reviewed here. Repeated vocabulary alone is not a mathematical proof of dependence under §10.8. |
| D2 1.7 review, Astra/OpenAI | Records the joint qualification-lineage repair while leaving instantiated independence and binomial applicability unverified. The separate §10.6 guarantee is preserved; it is not automatically a guarantee for repeated §10.8 studies. |
| Core 6.25 closure ledger and later owner records | TE-R11, TE-R17 and V4-12 remain recorded open with explicit **D-148 deferral**; V4-15 has **D-149 deferral** to SSDS integration. Neither deferral is technical closure. These obligations are outside the present bounded study-method revision. |
| Ratification/ledger entries for F625-01 and F-D122-01 | Recorded editorial debts remain owner-carried; this review does not silently close them. |
| Language-tagging-cost finding, Claude/Opus 5.5 | Recorded **open**, bound to D4 0.48 capture/language processing and core 6.29 latency targets, with single-host synthetic evidence. No performance disposition is supplied here. |

SC-D207-01 and the validation findings concern the comparative-evaluation concretization of **D1 1.22 §9’s evaluation/uncertainty handoff**, **D2 1.16 §10.8**, and **core §15.2**. They do not challenge the parents’ demand for honest uncertainty or the unchanged retrieval delta method.

The native GitHub issue query failed to connect to `api.github.com`. Current native issues, private discussions and excluded worktrees were not searched; those are coverage limits, not evidence of absence. Memory supplied review-discipline guidance only; current authority and substantive findings were checked against present files. All applicability judgments above are this AI reviewer’s assessments, not owner dispositions.

