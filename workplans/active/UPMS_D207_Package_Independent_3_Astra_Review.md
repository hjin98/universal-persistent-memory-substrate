3 December 2026 · **UPMS D-207 package, round-three independent review**  
**Reviewer/asserter:** Astra, OpenAI GPT-6-family Codex, AI.  
**Governing method:** SSDP 7.2.1.  
**Record:** `workplans/active/UPMS_D207_Package_Independent_3_Astra_Review.md`

**No new Serious Challenge or blocking finding was established. SC-D207-01 and F-D207-R2-01 are repaired at the specification level.**

| Subject | Decision |
|---|---|
| **(a) D2 1.18** | **PASS** for the reviewed D-207 method and reporting revision. |
| **(b) Evidence 1.79 with D4 0.77 and bench plan 1.10** | **PASS** for the coordinated specification and evidence-design package. |
| **(c) Core 6.34** | **PASS** for the bounded D-207 revision, including replacement of the interval criterion by the paired-test criterion. |

These judgments recommend the pinned texts for owner ratification. They do not ratify them, accept an implementation, qualify a study, or authorize suspended activity. **D-206’s suspension remains governing until the required owner action.** The old interval method has not been vindicated; this package replaces it.

This review is outside the Claude/Opus 5.5 author family. It is not independent-family corroboration of earlier OpenAI reviews. Common-mode limits include shared specifications, historical counterexamples and inherited assumptions. No subagents were used.

**SC-D207-01 — repaired in the proposed package**

D2 1.18 §10.8 now reports the observed mean difference, the condition’s directional outcome, and both tests’ maximum log capital against their threshold. It requires neither a confidence set nor an interval.

This removes the defective grid inversion rather than attempting to assign it unsupported coverage. The round-two off-grid population and empty-grid examples therefore no longer break an operative reporting requirement. No grid endpoints, interval shape or empty-set rendering are needed by the replacement.

The dependent gate criteria are reconciled:

| Owner | Operative criterion |
|---|---|
| D2 1.18 §10.8 | Fixed-margin tests; shown, refuted or inconclusive according to the two directional rejections. |
| Evidence 1.79 §6.1 | Improvement established by D2 §10.8’s paired test. |
| Evidence 1.79 §6.6 | One preregistered primary improvement comparison, plus every applicable overall and category regression condition. |
| Core 6.34 §15.2 | Improvement established by the paired test instead of an interval excluding zero. |

The revised contract retains the important round-two repairs: reflection uses both `−D` and `−m`; conflicting rejections are inconclusive; margins are interior to `(−1,1)`; and the numerical guard is specified in log-capital units.

The mathematical warrant remains sound under the stated sampling assumptions. The stake is predictable and nonnegative, and its cap keeps each capital multiplier at least `1/4`. Under the tested conditional-mean null, the expected multiplier is at most one. The resulting nonnegative supermartingale supports the running-maximum rejection bound. The primary source supports this betting/Ville argument; its separate treatment of confidence-set geometry is no longer needed for this package’s reporting contract. [Waudby-Smith and Ramdas, version 7, §§2 and 4](https://arxiv.org/html/2010.09686v7)

Requiring every condition to be shown preserves the false-pass bound without independence between conditions. The mirror nonrejection requirement can only reduce false passage. This does **not** establish simultaneous confidence coverage, a multiplicity-controlled guarantee for all “refuted” declarations, or a joint 5% guarantee across separately budgeted lineages.

**Owner ratification must explicitly recognize the change from interval-based acceptance to test-based acceptance.** D-207’s existing size-and-margin decision alone does not ratify that change. Core 6.34 now provides the appropriate D3 candidate for that decision.

**F-D207-R2-01 — repaired across the consumers**

Evidence 1.79 §6.6 now uses the attempt’s level `α_s`, including in analysis validation. Section 6.5 records the study lineage, attempt number, level and schedule.

Bench plan 1.10 §5 records the attempt number in the bench lineage and its level, and uses that level for each confirmation condition. Fresh held-out data remains required for subsequent confirmations. The bench does not restart its error budget merely because a configuration or freeze changes.

These clauses agree with D2 §10.8 and its default schedule of 2.5%, 1.25%, 0.625%, … . The comparative study and bench retain separate lineages. Renaming an attempt is not a reset.

**Independent diagnostic checks**

I reimplemented the stated recurrence independently in Python 3.10.12, using exact rational arithmetic for observations, running sums, variance terms and stakes, with double-precision logarithmic accumulation. No repository analysis implementation was imported.

At margin zero, the guarded thresholds are:

- First attempt: `log(40) + 10⁻⁹ = 3.688879455114`.
- Second attempt: `log(80) + 10⁻⁹ = 4.382026635674`.

| Ordered 200-unit trajectory | Maximum log capital, `R(D,0)` | Maximum log capital, `R(−D,0)` | Consequence |
|---|---:|---:|---|
| All zero | 0 | 0 | Inconclusive at both levels. |
| Constant `+0.027` | 0 | 3.718198714437 | Improvement shown on attempt 1; inconclusive on attempt 2. |
| Constant `−0.03` | 4.157656149044 | 0 | `E[D] < 0` shown on attempt 1; inconclusive on attempt 2. |
| Eight `−1`, then 192 `+1` | 3.805251799840 | 96.457688599817 | Both reject on attempt 1, hence inconclusive. On attempt 2 only the mirror rejects. |

The `+0.027` trajectory previously separated the test decision from the widened interval’s decision. There is now only the test criterion. The `−0.03` trajectory still discriminates the two attempt levels, but the consumers now prescribe the correct level. The final trajectory confirms that conflicting running-maximum rejections remain handled explicitly.

These are constructed bounded-score diagnostics, not realized comparative-generator episodes, error-rate estimates or production numerical qualification.

**F-D207-R3-01 — Low, nonblocking editorial residue**

**Binding:** D2 1.18 §10.8, “Several conditions.”

The paragraph still ends with “no joint coverage of the reported sets,” although the preceding reporting paragraph expressly removes those sets.

The prohibition on set reporting is unambiguous, so this does not restore the defective operation or change a decision. Remove the obsolete phrase in the next authorized revision. Do not edit the frozen candidate in place.

**Prior findings and impact closure**

The five first-round evidence findings retain their round-two documentary dispositions. Exact replay of the new change maps establishes that this round did not modify their repairs:

- F-D207-01: condition-specific validation remains unmasked by other conditions.
- F-D207-02: a baseline covering every episode of a category still gates that category.
- F-D207-03: dependency bindings are advanced to the coordinated successors.
- F-D207-04: the permission and capture-case repairs remain unchanged.
- F-D207-05: whole-question shortcut scoring, category/language cells, counts, the small-cell rule and retained generator revisions remain unchanged.

This is preservation of specification repairs, not confirmation of executable mutation discrimination.

The reviewed changes preserve D1’s separation of operational estimates from claims about truth, honest coverage, asymmetric treatment of confident error and abstention, and owner-set qualification requirements. No D1 contract change was needed.

D2 §10.8’s O1 statement identifies the material per-unit scores, differences, order, capital/stake trajectories, decisions and planning evidence, with the owner and reviewer as readers. Treating these as study records without adding a product inspection surface is appropriate. Technical review accepts no additional product surface beyond the authorized deliverable.

**Standing questions and resumption conditions**

1. **Ratification and suspension.** The owner must ratify the exact coordinated successors, acknowledge the test-based criterion, and explicitly disposition the replacement’s relationship to SC-D205-R3-01 and the existing suspension. This PASS is not that action.
2. **Comparative values.** D-207 sets 200 held-out conversations, five percentage points overall and twenty per category. Passage can coexist with a substantial category loss within that tolerance; it does not mean absence of harm.
3. **Bench values.** Bench margins and held-out unit numbers remain for the owner to set from development planning. D-207 sets none of them.
4. **Planning and validation.** Before freeze, the specified analysis validation and planning must run against the actual design, attempt level, gating baselines, category minima and scoring rules. Owner Questions 27’s planning table was read as an attributed exploratory result, not independently validated here.
5. **Population validity.** The frozen generator, execution isolation and scoring must realize the independence assumptions. Real sessions from one continuing project remain descriptive until an adequate independence account is reviewed.
6. **Permissions and data.** Permission to use real sessions, permission for candidate-model processing of them, and the Chinese real-data source remain outstanding.
7. **Qualification scope and resources.** Class sets, separate language claims, limits, sample sizes, judge-agreement limits and audit resources remain governed by their freeze and owner-setting requirements. This package’s PASS supplies none of those measurements.
8. **Unchanged owner decisions.** D-206’s A2 and B16 decisions are not reopened.

**Verified input identities**

All filenames below are under `workplans/active/`. All ten supplied package hashes matched on entry and at closeout. The supplied round-two review hash also matched.

| File | SHA-256 |
|---|---|
| `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| `UPMS_Retrieval_Method_D2_Candidate_1_18_Change_History.md` | `3ba643f7df2242d7e40da431eabe541d2e3be3deb1b56985eca3aaf5c390dbd6` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md` | `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79_Change_History.md` | `a1b09737d80f611006471afb99055b876ed4196b872d09d75f0207655b45164b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77_Change_History.md` | `81a1d2181321db2f4f9ffd422bb67d857c4436b7309decc24598e0a9e1ae6ae0` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_10.md` | `ce133b97d41969c5d74a8ed496d8f457ad1829174cfd250497d55bb8742956a4` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_10_Change_History.md` | `f4ddbbbef57406caacdec8e961ddb19f470755363be4b003dd63a1bb8fdd81b5` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Architecture_Manual_Candidate_6_34_Change_History.md` | `dcf67a54722d073328eff443dbd78835387487282ebb8e28dc609ae323abdae5` |
| `UPMS_D207_Package_Independent_2_Astra_Review.md` | `b14000e2d67e4272142714defe2d7be50f4d6ddb710bc25080e68667fb82cb0f` |

Every replacement matched exactly once, and all five maps reconstructed their successors byte for byte:

| Transition | Replacements |
|---|---:|
| D2 1.17 → 1.18 | 6 |
| Evidence 1.78 → 1.79 | 10 |
| D4 0.76 → 0.77 | 5 |
| Bench 1.9 → 1.10 | 4 |
| Core 6.33 → 6.34 | 4 |

Principal authority and planning bindings were independently checked:

| File | SHA-256 |
|---|---|
| `UPMS_Owner_Ratification_D205_Package_2026-12-03.md` | `4ce12e0315bc725c61b04622d5f1ad28af958b633479431665aee8953ba50c30` |
| `UPMS_Owner_Decision_Study_Rule_2026-12-03.md` | `4243e4b703319d379465dbc8f085eb7b135aa7ec70ef24d643790e2b3666d058` |
| `UPMS_Owner_Questions_27_2026-12-03.md` | `cdde930603c35ea5b445911d579744ab778e8841cc415011995851f7b631447e` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |

All six accepted-text hashes in D-206 also matched their ratification record.

**Material findings and realized-results/null envelope**

No new material defect was established within the reviewed repair scope. SC-D207-01 and F-D207-R2-01 are technically repaired in these candidates; F-D207-R3-01 is nonblocking editorial debt. The authoritative suspension and unexecuted study obligations remain.

This work **prepared gate-review evidence and produced realized diagnostic results**: identity checks, exact change-map replay and the four numerical trajectories reported above. It also examined historical diagnostic and planning reports as attributed evidence, without reproducing their empirical measurements.

The materiality criterion was whether a defect could change a governed decision, invalidate its statistical assurance, misrepresent uncertainty, or bypass an authority boundary.

The null envelope covers the round-two repairs, affected decision/reporting consumers, the fixed-margin warrant, attempt scheduling and the stated diagnostic trajectories. Materially unexamined areas include the actual generator, model and judge behavior, execution isolation, production numerical analysis, full power planning, permission enforcement, capture implementation, real-session dependence and assembled gate qualification. The floating-point checks are not an unrestricted numerical-error proof.

No product test suite, daemon, model inference or retrieval benchmark was run. No code in `.dev/wt*` was judged. No file was created, edited, renamed or deleted; no Git publication action occurred. This response is the complete record for the user-designated saving step; I claim no separate filesystem save. No product retention or projection behavior changed.

**Variants evaluated**

The documentary comparison covered five successors against their immediate predecessors.

Numerical work evaluated **four distinct ordered data trajectories**, each containing 200 observations, at margin zero in both directions and against the first two attempt levels. Mirroring and threshold comparisons are overlapping evaluations of those four trajectories, not additional independent populations.

The trajectories were deliberately selected from prior adversarial findings plus a zero-effect control. No UPMS configuration was selected, no Monte Carlo error-rate experiment was performed, and no held-out study data was used.

Historical author and reviewer searches were not reconstructed into a complete project-wide variant ledger. Their total count and selection history remain unknown beyond the inspected records; the local count above makes no claim about that history.

**Recorded-tension search**

The local search covered `workplans/README.md`, `history/SEMANTIC_EVOLUTION.md`, current and predecessor D-207 reviews and change maps, D-205 challenge/containment records, D-206/D-207 owner records, D1 1.22 and its handoff, the D2 1.7 review, increment 16c-1 review records, and the core 6.25 closure ledger with D-148/D-149. Search anchors included D1 F-39/F-43–F-49, D2 §§9/10.6/10.8, evidence §6.6, core §15.2 and the finding identifiers below.

| Record/home and recorded asserter | Recorded entries and consequence for this review |
|---|---|
| D-207 rounds one and two, Astra/OpenAI AI | Round one opens SC-D207-01 and F-D207-01–05. Round two records the five documentary repairs, sustains the reporting challenge and opens F-D207-R2-01. This review supplies the successor-specific repair assessments above; it does not rewrite those records. |
| D-205 rounds three and five, Astra/OpenAI AI; D-206 recorded by Claude as the owner’s ratification | SC-D205-R3-01 challenges comparative BCa qualification, including inherited evidence 1.71 §6.6. Round five closes containment while leaving the method unresolved. D-206 retains the challenge and suspension. The present replacement supports owner consideration of closure by supersession, not retrospective validation of BCa. |
| Increment 16c-1 reviews, Claude/Opus 5.5 AI, concerning `eee9807…`, `e77019a` and `ef8cf15` | F-16C1-05 records shared facts/seeds against D2 §10.6. Round two records “Closed, with a condition,” requiring separate episode memory scopes. Its tension note still carries independence/model applicability limits. Those conditions remain implementation evidence obligations here. |
| Same increment review homes, F-16C1-R2-01/02/03 and F-16C1-R3-02/03 | Records describe capture asymmetry, shortcut/scoring weaknesses, constant-absence behavior, omitted corpus limitations and paraphrase overlap. The new contracts address relevant design mechanisms; this review establishes no current code closure. Historical interval defects feed the already-raised SC-D205-R3-01. |
| `UPMS_D2_1_7_Independent_Review.md`, OpenAI AI reviewer | The lineage argument is accepted within that review’s scope, while instantiated episode independence, binomial applicability, oracle isolation and judging remain unverified. This round does not remove those empirical limits. |
| Core 6.25 closure ledger, Astra/OpenAI AI; D-148/D-149 recorded by Claude as owner decisions | TE-R11, TE-R17, V4-12 and V4-15 are recorded open; D-148 defers the first three’s remaining scope and D-149 defers the SSDS vocabulary. Deferral remains distinct from technical closure. No broader propagation, terminal-warrant or SSDS-transfer claim is made here. |

These are revision-scoped assessments by this AI reviewer, proposed for owner consideration where acceptance is involved. Recorded asserter identities come from the documents; account identity alone was not treated as evidence of authorship or disposition authority.

Native hosted issues, private discussions, original owner conversations and `.dev/wt*` implementation evidence were not reached. No GitHub issue connector was available in the discovered tools. The search is therefore bounded, not an omission-free historical audit. No additional unraised tension requiring a new Serious Challenge was established in the searched scope.

