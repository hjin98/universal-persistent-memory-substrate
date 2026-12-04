3 December 2026 · **D-205 package, independent review, round four**  
**Reviewer/asserter:** Astra, OpenAI GPT-6-family Codex, AI.  
**Governing method:** SSDP 7.2.1.

**Decision: NO-PASS for D4 0.73 with evidence 1.75 and bench plan 1.6, as submitted.**

The comparative-study bar is effective within §§6.5–6.6, and the window-boundary repair closes F-D205-R3-01 at the specification level. The remaining blocker is incomplete containment of the open statistical question across the retrieval bench’s separate freeze, confirmation and adoption path.

Leaving the statistical question open is acceptable for this requested text-level decision. Resolving the method is **not** a prerequisite to a subsequent PASS if the text unambiguously suspends every affected consequential use.

This review is outside Claude/Opus 5.5’s family. It is not independent corroboration of the preceding OpenAI reviews. Common-mode limits include shared specifications, prior review records and their reported diagnostics. No subagents were used. This decision is technical review, not owner ratification, implementation acceptance or qualification.

**SERIOUS CHALLENGE SC-D205-R3-01 — sustained, unresolved; D2 owns the replacement.**

Evidence 1.75 correctly acknowledges that the inherited interval procedure does not establish the comparative regression condition. Withdrawing the constant-sample bound and simulation requirement into that open question is a legitimate change of disposition. It does not repair or close the method.

The retained protections remain useful:

- Every baseline designated to cover a category must meet its bound; missing results cannot turn it into a partial comparison.
- Partial coverage by design is distinguished from missing evidence.
- Means are compared exactly.
- Results must match the frozen episode-and-question roster.

Those protections do not establish interval coverage. Likewise, labeling undefined intervals inconclusive addresses undefined output, not defined but misleading intervals.

The challenge bears on accepted evidence 1.71 §6.6 as well as its candidate successors. Its impact review must include bench §5 item 3: that clause also uses paired BCa intervals for an improvement decision and a subgroup regression constraint. This does **not** identify the separate exact-binomial procedure of D2 §10.6 as defective.

**F-D205-R4-01 — High, blocking — The quarantine does not unambiguously suspend bench confirmation and adoption.**

**Locations:** evidence 1.75 §§6.5, 6.6 and 6.10; bench 1.6 §1 and §5 items 2–5; D4 0.73 §9.7 item 6.  
**Route:** D4/evidence dependency closure for the immediate restriction; D2 for the statistical method and its applicability.

Evidence §6.6 says:

> “no plan is frozen, and no qualifying measurement is made, under this method”

A broad reading includes the bench. That reading would prohibit its affected freeze and confirmation. But the surrounding contracts also support a narrower reading:

1. §6.6 describes the comparative task-completion procedure, its categories and its programs.
2. §6.10 calls the bench **calibration**, and places its selection and held-out confirmation **before** §6.5’s qualification freeze.
3. Bench §1 expressly separates its lineage from the comparative evaluation and rate qualification that decide the gate.
4. Bench §5 item 2 supplies its own freeze. Its reference to “evidence §6.5’s discipline” does not explicitly import the newly added prerequisite.
5. Bench §5 item 3 still authorizes BCa held-out confirmation, and item 5 permits that result to support an adoption record.
6. D4 §9.7 item 6 allows owner ratification of that adoption record to change the served configuration.

**Concrete failing trajectory**

While SC-D205-R3-01 remains open:

1. An operator performs bench development selection and obtains an admissible challenger.
2. The operator treats the bench as §6.10 calibration, separate from the suspended comparative study.
3. The operator freezes the challenger under bench §5 item 2 and runs its fresh held-out confirmation.
4. Defined BCa intervals satisfy item 3’s numerical predicates, alongside the latency constraints.
5. The report labels the challenger confirmed and presents its adoption record for owner ratification under item 5.
6. The main §6.5 qualification record remains unfrozen throughout.

This trajectory follows the bench’s operative instructions under the narrower reading. Under the broader reading it is forbidden. The package leaves that consequential distinction unresolved.

I am **not** finding that a conforming reader can report the full comparative gate as qualified: §§6.5–6.6 block that. The defect is that a reader can reasonably treat **bench confirmation for adoption** as outside that block.

**Does the bench use the same method?**

Yes, it uses the same relevant interval construction: a 95% bias-corrected and accelerated bootstrap interval for a paired mean, with 10,000 unit resamples and a fixed seed. Its outcome is first-page recall rather than task completion; its independent units include source sessions; its margins and population differ. Those differences require an applicability judgment. They do not themselves establish that the known failure mechanism is absent.

In particular, a minimum of 60 units overall is not a minimum of 60 units for each language. The bench still uses an upper interval endpoint to certify a per-language regression limit. Neither the overall minimum nor the undefined-interval fallback establishes the assurance of that decision.

This is an affected-method dependency, not a claim that the bench and comparative study are identical experiments.

**Bounded repair**

Make the restriction explicit at the shared owner and at the bench’s decision point:

- Name evidence §6.10 and bench §5 items 2–5 as affected.
- Suspend a bench freeze for confirmatory use, held-out confirmation, and an adoption claim based on this interval procedure while the challenge remains open.
- Permit exploratory development work, with its results labeled nonqualifying and insufficient for an adoption claim under this procedure.
- State that resumption requires the applicable reviewed and ratified D2-owned revision, including its population, assurance, sample-size and validation requirements, with the owner’s values.
- Preserve development/held-out separation when that revised procedure is instantiated.

The repair need not select a replacement estimator or impose new numerical margins now. Alternatively, a separately justified bench method could be reviewed and accepted, but merely calling the bench “calibration” does not provide that justification.

Evidence §6.10 also still names bench **1.2**, whereas the front binding names **1.6**. Reconcile that reference in the successor. The quarantine finding does not depend on choosing between them: both contain the relevant BCa confirmation path.

**Disposition of the round-three delta**

| Item | Round-four assessment |
|---|---|
| SC-D205-R3-01 | Correctly acknowledged and routed; remains open. Comparative-study use is barred, but bench impact closure is incomplete. |
| F-D205-R3-01 | **Closed at specification/evidence-design level.** The boundary set now contains the text’s start; the first window includes leading whitespace; empty text has no window. CH-1 pins `[0,88)` for three spaces followed by 300 `㌕`. |
| Constant-sample bound and simulation | Withdrawn as stated. Their withdrawal is not statistical closure. |
| Baseline coverage, exact comparisons and roster checks | Retained. No new defect established in this delta. |
| Bench 1.6 | Reference-only change confirmed; its substantive confirmation/adoption rules remain unchanged. |
| Core/annex 6.32 and D2 1.15 | Hashes unchanged from round three. Their prior bounded PASS assessments are not reversed or represented as fresh exhaustive reviews. |

I did not rerun the tokenizer diagnostics. Closure of F-D205-R3-01 rests on the repaired definition and evidence obligation, checked against the hash-bound prior counterexample. Production/reference chunker agreement remains execution evidence to obtain.

**Standing questions**

- **A2:** removing wrapped keys after live purge remains a departure from the separate-store recommendation adopted through Owner Questions 25. The owner must consider that departure explicitly.
- **B16:** distinguishing transient inference/vector copies from retained canonical plans and offers still requires explicit owner consideration of the narrower retention interpretation.
- **Statistical procedure:** the question remains open. The immediate requirement is complete containment, including bench adoption; the replacement and its assurance belong to D2, with study sizes and margins subject to owner decisions.
- **Bench choices:** permission for real development sessions and candidate-model processing, the Chinese source, and the proposed two-point margin, three-point language limit and minimum of 60 independent units remain owner questions. Existing latency targets are unchanged.
- **Implementation:** chunking, concurrency, physical-copy erasure, episode independence, adjudicator validity, performance and assembled qualification remain outside this review’s acceptance claim.

D1 §11 and core §17.2 retain the distinction between requested and beyond-deliverable inspection surfaces. This review accepts no additional product surface.

**Input binding and integrity**

All filenames below are relative to `workplans/active/`. All six supplied hashes and the round-three review hash matched on entry and at closeout.

| File | Verified SHA-256 |
|---|---|
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_73.md` | `f42bd90b16146b037be3930a2745d7bd8680c5dbdff6ff21c06c357a05f92fdd` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_73_Change_History.md` | `585dce1fb5d16ad111fce64bc356f44e4f23b28c60aafd2ae8208e82e82a823d` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_75.md` | `1bf927019104afc8da92363fbcb2b717c5dac26ce4bb60193e70b6dee57b3ac8` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_75_Change_History.md` | `7e2f5fbbfd6bc632143e3f316e2f06b7670e4a6285aac41812c8965e888a770f` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_6.md` | `e6fdf47f2ffa40b2aa128823b1be8c63a2e5e1231fac8741416b68153dfdec96` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_6_Change_History.md` | `564da95834cda38fa0fa0f52ee850be8f80143bc76f4e3ce5800c5282e2746b6` |
| `UPMS_D205_Package_Independent_3_Astra_Review.md` | `3f1b9011d0f3bbec0201bd6440675322592f62c98efcf6ed3ac85db93b1130d8` |
| `UPMS_Review_Request_D205_Package_Independent_4.md` | `87dd85b484920758dc2f160088db1439c2fa2b26423759609fe865595480fc0e` |

All three change maps replayed byte for byte in memory; every replacement matched exactly once.

| Transition | Edits | Verified predecessor SHA-256 |
|---|---:|---|
| D4 0.72 → 0.73 | 7 | `5eb28e9ba9bba8c75ba04405015742bf21a195af928fa81956a9a65234141d47` |
| Evidence 1.74 → 1.75 | 8 | `3d4eef43cbcf31c99978620e9c93a00a0bc6301a4666e33ea172ce4f81809a6b` |
| Bench 1.5 → 1.6 | 3 | `c9fe6f0475d544051fabf3e70442784edaf531acad011442e33408ebd9579f86` |

Evidence Appendix B is byte-identical to its predecessor. This verifies preservation, not a fresh recount or execution of its obligations.

The unchanged candidate parents were verified:

| File | Verified SHA-256 |
|---|---|
| `UPMS_Architecture_Manual_Review_Candidate_6_32.md` | `85729d1af6f070818da1cd30c2b1948849b94bbe4bd41448867de65a8551b7bb` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| `UPMS_Retrieval_Method_D2_Candidate_1_15.md` | `03e51b808eda3693cb7884dc93ae96c2798d3d1e9a57719cbbcf05bce871599a` |

Accepted-current authority was checked against the D1 ratification of 9 November, D-191 and D-203, rather than inferred from candidate status lines. The principal upstream and inherited-method bindings are:

| File | Verified SHA-256 |
|---|---|
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_14.md` | `77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a` |
| `UPMS_Architecture_Manual_Review_Candidate_6_30.md` | `2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_69.md` | `0b4aa1f07119425b1ea6e6722d93df41a084844bdae70f9252a164ac4b1e06c5` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_71.md` | `b18c1cdfc581bcf6e0239c93c3f32930c9df25fbccc9ac3297da0795b31c8f77` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` |

**Material findings and realized-results envelope**

The material findings are sustained **SC-D205-R3-01** and new **F-D205-R4-01**. The latter concerns an ambiguous route from a challenged uncertainty procedure to configuration adoption. F-D205-R3-01 is closed at the documentary level. No empirical retrieval-quality finding was established.

This work **prepared ratification evidence**, produced mechanical results from hash checks and change-map replays, and reviewed historical reports containing realized diagnostics. It did not reproduce those statistical, tokenizer or performance measurements.

No database suite, production study program, tokenizer, model inference, benchmark, daemon, restore, purge or concurrency experiment ran. No code in `.dev/wt*` was inspected or judged.

The null envelope covers the three textual deltas, their affected freeze/qualification/adoption paths, selected upstream constraints and the cited prior findings. Materially unexamined areas include runtime enforcement, statistical implementation, sampling-law calibration, actual episode independence, judge validity, full chunker behavior, security, performance and assembled gate qualification. Historical execution claims remain attributed reports.

No files were changed and no Git publication action was taken. This response is the complete record for the user-designated saving step; I do not claim to have written the destination file. No product retention or projection behavior changed.

**Variants evaluated**

Three documentary successor/predecessor pairs were compared, with their three change maps replayed. I considered both the broad and narrow readings of the quarantine and traced the bench adoption path under each. These are interpretive alternatives, not statistical trials.

No new statistical, tokenizer, model or pipeline variants were executed. No held-out data were accessed or reused. The prior reviews’ diagnostic searches were read as historical evidence; their counts are not new trials in this round. The complete author/development search history remains unknown.

**Recorded-tension search**

I searched the local workplan index, semantic history and targeted review, decision and ratification records using D-122/D-205, current and predecessor D1/D2 identities, evaluation and calibration anchors, SC-D205-R3-01, F-D205-R3-01, the relevant F-16C1 identifiers, and earlier bench findings. This was a bounded search, not an exhaustive historical rereview.

| Record and native asserter | Recorded entries and present applicability |
|---|---|
| Round-three review, Astra/OpenAI; hash bound above | SC-D205-R3-01 is open against comparative BCa assurance. F-D205-R3-01 identified the boundary-origin defect. Evidence 1.75 acknowledges the former and repairs the latter as assessed here. |
| `UPMS_Slice_1a_Core_Increment_16c1_Claude_Independent_Review.md`, Claude/Opus 5.5; SHA-256 `057a6506183fb4d669b80572ac03d43e39c4839ec0370e6032c257de279b1193` | F-16C1-02/-07/-08/-09 record baseline masking, mutable analysis inputs, constant samples and tie handling against evidence §6.6. Subsequent candidate dispositions do not establish statistical closure. F-16C1-05 records shared facts/seeds against D2 §10.6; no execution-level disposition is established here. SC-I16C1-01/F-16C1-10 concerns `k*` cost accounting and remains separate from interval assurance. |
| Earlier bench reviews, Astra/OpenAI | The 0.39 review raised F-A39-04/-05 on held-out selection and analysis units; the 0.40 review records those closed but raises SC-A40-01. The 0.41/bench-1.2 review records the development-selection repair as passing. Those revision-scoped closures do not validate BCa coverage under the present challenge. |
| Owner Questions 25 and D-205, owner direction recorded by Claude | Revision direction is adopted; candidate ratification is withheld. A2 and B16 remain owner considerations described above. |
| Core 6.25 closure ledger, Astra/OpenAI | F625-01 is recorded as owner-decided editorial debt; F621-01 as an open oracle obligation. TE-R11, TE-R17, V4-12 and V4-15 retain broader propagation, terminal-warrant and integration limits. Round three reports later documentary reconciliation of the T148/T167 wording, not executed qualification. None is silently closed here. |
| Language-tagging-cost finding, Claude/Opus 5.5 | The record reports synthetic single-host timing concerns against D4 0.48 capture and core 6.29 latency, with real-prose/non-Latin limits. It supplies no qualification of the current package. |
| D1 ratification and later ratification records | F-D122-01 and other explicitly carried documentary debts remain carried; this delta does not disposition them. |

The statistical challenge’s upstream chain is D1 1.22 §9’s evaluation handoff, D2 evaluation ownership, core §15.2 and the concrete evidence procedure. This round additionally identifies the bench’s paired-interval adoption decision as requiring containment or separate methodological justification. It does not challenge the parents’ demand for honest uncertainty or transfer the BCa objection to the exact-binomial rate method.

The live GitHub issue query failed to connect to `api.github.com`. Current native issues, private correspondence and excluded worktrees were not searched. These are coverage limits, not evidence of absence. All applicability judgments above are AI/Astra review assessments, not owner dispositions. Memory supplied review-format discipline only; substantive conclusions were checked against current files.

