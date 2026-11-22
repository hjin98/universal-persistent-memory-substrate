# UPMS Gate 1a-core Implementation Workplan Candidate 4 Review (Astra, Fourth Round)

**Reviewer and asserter:** GPT-6 Astra (`gpt-6-astra`), OpenAI family, through the Codex read-only harness specified in the request.  
**Date:** 22 November 2026.  
**Governing protocol:** SSDP 7.2.1, explicitly declared by candidate 4.

This review is outside the Claude author family. It is not blind and provides no independent-family corroboration of the earlier Astra reviews. Shared sources, model-family limitations and anchoring remain possible.

No tests were run. No files were created, modified, renamed or deleted. This response is the review record for the caller to save.

## 1. Files and hashes

**All 22 supplied hashes match.** A final verification of these and eleven supplementary project records found **33 matching identities and no mismatches**.

Filenames without another directory prefix are under `workplans/active/`.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_3.md` | `a4e52a995b9227ee7a909515d028c9c038628e69159c50e891551a167a50c68c` |
| `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_3_Astra_Review.md` | `63cdf06d4757a8aa06847f47452abe68073d07fea300887546e286ea72e36690` |
| `UPMS_Review_Request_Gate1a_Core_Implementation_Workplan_Candidate_3.md` | `8acb3ef61a0a9f97fe31026bd08ffe048133fcce4171e551f167126b0c229814` |
| `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_2.md` | `c8c5dc9376f4859e985ae87e12875b9bd61f13ba17b0ddc77cb735ba29c6dc01` |
| `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_2_Astra_Review.md` | `2290e586782e4d978a6432a258a739781fec7657b2c1607bbcfce3140f941739` |
| `UPMS_Review_Request_Gate1a_Core_Implementation_Workplan_Candidate_2.md` | `4e804f9e036ad3f540d76b69591f2bb07d74ad347feaca4a94912208f54e7d4d` |
| `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_1.md` | `3caa918f5ba6c020b52e0760960858807a02c592b7f3fc38f3cf2659ccf4abd7` |
| `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_1_Astra_Review.md` | `a7ce273dd3d8bb8a1dead6727f8cd28db3d29541d6596bb907431e332093462c` |
| `UPMS_Review_Request_Gate1a_Core_Implementation_Workplan_Candidate_1.md` | `870e3558260e0ae738f373f163d7bc8822291136a9ab38b4a25ac4d5c1a4c3d5` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `UPMS_Owner_Decisions_Gate0_Readiness_2026-11-22.md` | `9cd78ed53c32b82f44a819a1e4f3bddf38f368b0b7db42a5bbe0aa678cd8288c` |
| `UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md` | `af573ac150fd476d893c9833f7b80dffc89218af7bee3827a804a333b6b2a1cf` |
| `UPMS_Gate0_Readiness_Assessment_2026-11-22_Revision_2.md` | `4ad546a7111fc3482b85787f633169b944722a71ac130ce52585d71bb5c2567c` |
| `src/upms/README.md` | `41b886570fe7cca7c72f99c3d1e7d13f910c0cbe231e6e2c9665a510f9bd839a` |
| `tests/README.md` | `3374da86274bb6beb4308a63bd41e906d979b92717b799ef03206e43d699e866` |

Supplementary authority, evidence and historical records:

| File | SHA-256 |
| --- | --- |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |

The ratification records establish the accepted-current bindings. Older proposal labels inside frozen documents do not override them.

## 2. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE established.**

Candidate 4 repairs the workplan contradiction without changing accepted authority. SC-G1P-01’s earlier scope exclusion remains repaired: replica behavior under F-MODE and both `provider_held` exits remain required.

Existing challenges, findings and limitations carried by D-182 remain attached. This review does not close or risk-accept them.

## 3. Disposition of the third-round findings

| Finding | Disposition | Basis |
| --- | --- | --- |
| **F-G1P3-01** | **Repaired by an explicit, sufficient limitation of closure.** | The opening table, terminology, increment-16 completion condition and §4.1 reserve qualification-dependent W-27/N-27 for increment 20. Increment 20 expressly requires **I-5 plus F-ENV latency for both the exact similarity index and single database**, on the frozen candidate. |
| **F-G1P3-02** | **Repaired.** | §4.1, line 180, adds **T04’s old-backup restore** to the increment-16 dependency row. Line 169 makes the summary table non-exhaustive and retains each increment’s responsibility for its complete affected-branch inventory. |

The former blocking trajectory no longer survives: increment 16 can finish its assembled contract checks while W-27/N-27 remains explicitly pending; calibration, adoption and freeze can then precede its qualification at 20.

The incidental third-round notes are also addressed. I-2(b) now “passes as a development check” at 13, and increment 20 expressly re-records profile §3.1’s host facts.

These are documentary repair dispositions, not executed case results.

## 4. New findings and closure assessment

**No new blocking or material nonblocking finding established.**

### The three closure points

I checked the operative closure rule against evidence §3, the §4 case families and extensions, relevant Appendix B rows, the qualification sections and the adopted-value dependencies.

| Boundary | What it can establish | What remains later |
| --- | --- | --- |
| **16** | Assembled structural and contract checks under the configuration exercised, including the remaining restore paths | Adopted-value-dependent branches; qualification obligations; applicability after subsequent changes |
| **18** | Conformance under adopted configuration and owner values, with affected evidence rerun | Qualification under the ensuing freeze; final package applicability |
| **20** | W-27/N-27, integration qualification, profile qualification duties and study evidence under the frozen plan | Outside-family assembled review and owner acceptance of the Gate 1a-core package |

**I found no additional §3/§4 obligation that the plan improperly requires to close at 16 despite an unmet adoption or qualification prerequisite.** In particular:

- **W-2/W-3 and N-2/N-3:** testing rejection of stale dependency/configuration evidence is distinguishable from applying that mechanism to the final evidence package. W-3’s reference to the configuration revision in the freeze record does not require qualification results to exist before its rejection mechanism can be exercised. Candidate §5 explicitly repeats the actual applicability check at 18 and packaging. A changed configuration therefore cannot inherit an unconditional increment-16 pass.
- **Configuration-sensitive retrieval cases:** ORD-1 expressly exercises configurations as an adoption record *would* set them; CH-1/CH-2, SRCH-1 and related cases can exercise specified alternatives before adoption. Their results establish those tested configurations. If calibration changes the served configuration or parameters, §§4–5 require affected conformance at 18.
- **Budgets and estimation:** T17/CM cases, T158/T166 and X20/X31 can exercise the enforcement rules with defined test values. Their final applicability depends on the adopted values and configuration. D2 §7.2’s cost-model development and §10.3’s statistical requirements are allocated to calibration and qualification; a contract check does not establish those rates.
- **Latency and lifecycle timings:** fixed-trajectory measurements in T155/T168, X18 and the resource cases do not by themselves become frozen qualification. W-27 retains the explicit later qualification requirement. Real-segment P-9 and aggregate purge evidence remain owed under D-179.
- **Profile duties:** egress-deny machinery remains at 16; its qualifying run and refreshed host facts are expressly at 20.
- **Appendix B exceptions:** C-15-16 stays partial. C-14.3-10 remains conditional on enabling a deployed replica. Documentary and process-trigger rows do not become runtime passes merely through reconciliation.

The increment-16 “Main cases” cell still names every §3/§4 case as its assembled scope. Read with that row’s explicit completion condition and §4.1’s exceptions, it does not impose the old blanket closure requirement.

### Regression checks

The candidate 3-to-4 diff and the earlier finding trajectories preserve the successful repairs:

- Increment 8 retains conforming `save_note` semantics, named `expand` layers, conservative session grouping and only development I-1/I-2(a).
- Increments 8–15 pass exercised branches without closing whole cases.
- Increment 15 includes §14.3 in full and excludes increment-16 restore prerequisites from its completion condition.
- Replica fixture behavior remains mandatory without claiming physical-secondary qualification.
- Both provider-retention exits remain required.
- Calibration precedes adoption, affected conformance, freeze and qualification.
- Evidence §6.2 rate qualification remains explicit at 20.
- D2 §10.6’s qualification lineage survives changed plans.
- Evidence applicability remains sensitive to claims, enforcing paths, schema, configuration, transformations and environment.
- D-128, D-160 and D-161 remain settled bindings; later-slice retrieval cases remain excluded.
- D-182’s carried obligations and historical-evidence limits remain attached.
- Inspectability stays within the accepted D4 §21 boundary. This review accepts no additional product surface.

I also checked beyond the plan’s case lists for trajectories that would promote fixture behavior into deployment qualification, reuse materially stale evidence, silently narrow accepted scope or treat study completion as successful qualification. The governing clauses prevent those shortcuts. No additional counterexample survived that check.

## 5. Decision

**PASS for candidate 4 as a plan fit to put to the owner and to begin increment 8 under, following the owner decisions required by §6.**

The checked basis is:

1. the supplied identities and accepted-current ratification bindings;
2. both third-round repairs;
3. the 16/18/20 closure dependencies, including W-2/W-3, adopted configurations and W-27/N-27;
4. preservation of the earlier scope, sequencing, qualification and evidence-applicability repairs;
5. the Gate 1a-core obligations and limits carried from D-176 through D-182.

The PASS covers the plan under the **existing accepted contract**, including option A’s replica-fixture work. Option B remains a proposed specification/evidence revision requiring its own review and ratification; this PASS does not pre-approve that revision.

This is technical approval of the proposed workplan’s adequacy. It does not supply the owner’s approval, accept an implementation, pass Gate 1a-core, qualify the pilot or authorize deployment. The plan schedules the evidence needed to resolve the remaining uncertainties; it does not establish that the eventual build will meet the targets.

## 6. Reviewer’s findings, results, variants and tension search

**Material findings.** None new. F-G1P3-01 and F-G1P3-02 are repaired at the documentary level. No new empirical scientific finding or defect in accepted D1/D2 authority was established.

**Realized results and null envelope.** I produced and ran no product results and executed no tests. I prepared documentary evidence for the workplan decision. I reviewed summaries of historical observations in the readiness assessment, profile, implementation/test documentation and language-tagging finding; I did not reproduce those observations or inspect their complete raw outputs.

The examination covered identities, authority bindings, repair deltas, stage dependencies, contract/qualification distinctions, evidence applicability and the retained scope boundaries. It did not establish runtime correctness, exhaustive implementation conformance, retrieval quality, declaration/capture rates, latency, purge throughput, provider erasure, KMS qualification or physical-secondary recovery. Materiality was judged by whether the plan can meet its completion conditions while preserving accepted Gate 1a-core obligations.

**Variants.** Four documentary workplan versions were examined: candidate 4 as the subject, candidate 3 as the immediate comparison, and candidates 1–2 through their historical identities, repairs and review trajectories. The author records four candidates; unrecorded drafts were not searched for. Several documentary counterexamples were considered. No runtime, model, pipeline, preprocessing or parameter variant was executed or selected; no held-out data was used. No subagents were launched.

**Fresh tension search beyond the previous reviews.** I searched local `workplans/`, `history/`, and implementation/test documentation using the D1/D2 owner stems `Theory_Evidence_Formulation` and `Retrieval_Method_D2`, reaching current and predecessor revisions, and the identifiers TE-R11, TE-R17, V4-12, V4-15, SC64-01–03, F621-01, SC-P6-01, F-D122-01 and F625-01. The search matched 518 files; I followed relevant records rather than claiming to adjudicate every match. I inspected recent rename-following Git history for D1 1.22 and D2 1.11, their current open questions, the closure records, ratifications and D-182’s carried findings.

The retrieved entries retain these distinctions:

| Binding or subject | Recorded status, asserter and reliance limit |
| --- | --- |
| D1 propagation and terminal warrants: TE-R11, TE-R17, V4-12 | Astra’s closure ledger records open obligations. Claude’s record of owner decision D-148 explicitly defers complete type-specific propagation and domain terminal-warrant rules. Current D1 §15 retains related questions. This review assumes no complete transfer or terminal-warrant closure. |
| SSDS exchange: V4-15 | Astra’s ledger records the missing mapping; Claude’s D-149 record defers it to the integrating slice. No SSDS exchange capability is relied on here. |
| SC64-01–03 | Astra’s ledger records 01 and 03 closed under later rules, and 02 owner-decided with the appointment-inference residual. These are retrieved dispositions, not new qualification by this review. |
| R-19/R-20 and F621-01 | The earlier Astra ledger records open entries. Astra’s item-level record establishes R-19 closure while retaining R-20 residuals. The Claude-recorded core-6.26 ratification records subsequent dispositions and T148’s qualification. Current evidence T148/T167 preserves the resource-outcome distinction. Earlier entries remain historical evidence. |
| D2 context accounting: SC-P6-01 | The D2-1.11 ratification records the authority-level answer while retaining operational evidence. D-181/D-182 schedule I-6 and applicable CM cases at Gate 1a-core. Scheduling supplies no runtime result. |
| F-D122-01 and F625-01 | Ratification records retain these as editorial debts. No new semantic contradiction was established from them. |
| Capture/language-tagging cost | Claude’s 19 November record remains open, bound to D4 0.48 §§8.2–8.3 and core 6.29 §14.2. Its observations are synthetic, single-host timings; its extrapolation is labeled interpretation. D-182 carries it. Candidate 4 neither resolves it nor authorizes a silent semantic change to tagging. |
| Current D1 §15 and D2 §14 | Declaration reliability, preservation of limitations, qualification affordability and other adequacy questions remain open. The workplan supplies an evidence sequence, not answers. |

Asserter and owner attributions above are those stated in the records; repository account identity alone does not establish who made or could authorize a disposition.

A fresh native GitHub issue query failed with `error connecting to api.github.com`; no usable issue connector was available. Native issues, original owner conversations, the complete historical corpus and unavailable raw outputs remain coverage limits. No retrieved tension defeated this bounded plan judgment. That is not a finding that no other tensions exist.

Memory was used only to orient historical lookup and review boundaries. The decision rests on freshly inspected repository records.

