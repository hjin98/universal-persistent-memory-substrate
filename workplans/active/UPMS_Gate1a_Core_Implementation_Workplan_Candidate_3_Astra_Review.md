# UPMS Gate 1a-core Implementation Workplan Candidate 3 Review (Astra, Third Round)

**Reviewer and asserter:** GPT-6 Astra (`gpt-6-astra`), OpenAI family, through the Codex CLI, read-only.  
**Date:** 22 November 2026.  
**Governing protocol:** SSDP 7.2.1, explicitly bound by candidate 3’s `protocol_version`.

This review is outside the Claude author family. It is not blind and is not independent-family corroboration of the previous Astra reviews. Common-mode errors and anchoring remain possible.

No tests were run. No files were created, modified, renamed or deleted. This response is the review record for the caller to save.

## 1. Input identities

All **19 supplied hashes match**. Final verification also found no mismatch among the 32 supplied and supplementary identities checked.

Filenames without another directory prefix below are under `workplans/active/`.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_3.md` | `a4e52a995b9227ee7a909515d028c9c038628e69159c50e891551a167a50c68c` |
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

Supplementary authority and historical records used:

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

The ratification records support the accepted-current bindings. Older “proposed” status lines in frozen documents do not override them.

## 2. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE to accepted D1, D2 or D3 authority.**

The remaining blocker is a contradiction in the proposed workplan’s completion conditions. It can be repaired by limiting the increment-16 closure claim and explicitly assigning the qualification-dependent obligation to increment 20. No upstream contract change is needed.

SC-G1P-01’s scope exclusion remains repaired: fixture-supported replica behavior and both `provider_held` exits remain mandatory.

## 3. Disposition of second-round findings

| Finding | Disposition | Basis |
| --- | --- | --- |
| **F-G1P2-01** | **Its concrete premature-closure examples are repaired; the general closure rule still needs one exception.** | Both case columns now describe realizations. §§4 and 4.1 prohibit whole contract-case closure at increments 8–15. T60, CONF-1, ML-1 and the other named trajectories no longer close before their machinery exists. However, W-27/N-27 cannot close at 16 or 18: it expressly requires qualification. See F-G1P3-01. |
| **F-G1P2-02** | **Repaired.** | Increment 15 excludes branches needing increment-16 restore paths from its completion condition, and assigns the affected T13, RL-1, X18 and BK-3 closure there. BK-1 also falls under assembled closure. The scope expressly includes §14.3 in full. |
| **F-G1P2-03** | **Repaired.** | Egress-deny machinery is assigned to 16, qualification to 20, and profile-specific obligations join the package reconciliation. |
| **F-G1P2-04** | **Repaired.** | Increment 20 explicitly includes evidence §6.2 rate qualification under D2 §10.6. |

These dispositions concern documentary repairs, not executed evidence.

## 4. New findings

### F-G1P3-01 — Medium, blocking: the blanket increment-16 closure includes an obligation requiring increment-20 qualification

**Owner:** cycle-scoped workplan.

**Exact locations:**

- Candidate 3, opening repair table, line 16.
- §4, increment 16, line 144: “Every §3 and §4 case is closed,” except branches needing adopted values.
- §4.1, line 154: §3/§4 contract cases close at 16, with the adopted-value exception at 18.
- §4.1 dependency table, lines 161–171: no qualification-dependent exception.
- Governing evidence 1.53 §4.10, **W-27**, line 327; Appendix B, **N-27**, line 1350.
- Governing D4 0.51 §23, line 971.

**Concrete counterexample.**

1. Complete increments 8–16, including the assembled deterministic checks and development I-5 measurements.
2. Reconcile Appendix B as increment 16 requires.
3. Reach N-27, a mandatory `covered` row: “Simplifications rechecked against §14.2 latency **in qualification**.”
4. Its case W-27 requires **I-5 plus F-ENV latency for the exact similarity index and single database**.
5. Qualification has not begun. The plan places the freeze at 19 and qualifying I-5 at 20.

There is no conforming way to mark N-27/W-27 closed at 16. Development measurements do not satisfy its qualification requirement. The exception for owner-adopted values at 18 does not help: increment 18 also precedes the freeze and qualification.

The resulting dependency is circular if the increment-16 done condition is enforced literally: increment 17 needs 16, but completion of 16 requires evidence available only at 20.

This is an accepted, inventoried obligation, not a speculative runtime edge case. The existing language-tagging cost finding also explicitly points to W-27 as the later qualification boundary; that finding does not itself establish a latency failure in the eventual build.

**Bounded repair.**

Preserve the implementation sequence and narrow the closure rule:

- At **16**, close assembled deterministic contract and structural checks whose prerequisites exist.
- At **18**, close adopted-value-dependent checks and rerun materially affected conformance.
- At **20**, close **W-27/N-27**, explicitly including both I-5 and the F-ENV latency measurements on the frozen candidate.

Add W-27/N-27 to §4.1’s dependency table and increment 20. Qualify the blanket statements in the opening table, terminology and increment-16 done condition consistently.

This is a claim-scoping repair. It requires no additional product mechanism and no relaxation of the latency obligation.

### F-G1P3-02 — Low, nonblocking: the late-dependency table understates T04’s restore dependency

**Owner:** workplan documentation.

**Exact location:** candidate 3 §4.1, line 166, which groups T04 under correction, redaction, deletion and purge built at 13–14. Compare evidence 1.53 §4.5 T04 and candidate 3’s increment 16.

**Concrete counterexample.** Redact a middle span and purge the original at increment 14, then perform T04’s final step: restore an old backup and check that removed spans and old derived forms never return. The dependency table lists only the lifecycle work at 13–14, although the plan reserves assembled restore-over-serving-plane work for 16.

The blanket prohibition on early case closure prevents this omission from authorizing a T04 pass at 14. It therefore does not independently block the plan.

**Bounded repair.** Add T04’s old-backup restore branch to the increment-16 dependency row, or give it a separate row. Keep the table explicitly non-exhaustive; each increment’s required branch inventory remains responsible for its complete affected case set.

## 5. Answers to the requested checks

### Closure rule

**Can a contract case close before increment 16?** Not under a reading consistent with the operative §§4 and 4.1. The old “Closes” column is gone, and early reviews expressly pass only the implementation and branches exercised.

There is a stale historical summary at line 25 saying I-2(b) “closes” at 13. I-2 is an integration case, and the actual increment-13 row labels it a development check; §4.1 reserves integration closure for 20. The summary should say “passes as a development check.” It does not revive early contract-case closure.

**Can increment 16 close every §3/§4 obligation?** No: W-27/N-27 is the concrete exception above. Some adopted-value-dependent branches already have an explicit exception at 18.

Apart from that qualification dependency, I found no additional missing implementation stage in the inspected deterministic case families. The plan allocates processes, capture, serving tiers, retrieval, coordination, lifecycle, keys, replica mechanisms, remaining restore paths, resource enforcement and host-check integration by 16. This is a sequencing assessment, not proof that those future implementations will pass.

**Missing late dependencies:** W-27/N-27’s qualification dependency is material; T04’s restore dependency is omitted from the summary table but protected by assembled closure.

### Increment 15

Its scope and revised done condition are now consistent with increment 16.

The scope includes synchronous standby, payload mirroring, the separate log-copy service and deadline, disable/resynchronization behavior, KMS-state durability before use, matching backup snapshots and rotation. Those match the relevant §14.3 obligations.

The former all-replica-branches completion requirement has been narrowed. T13(d), (f), (g), RL-1, X18 and BK-3 can await increment 16 without preventing increment 15 from completing its bounded mechanism work.

Fixture success still does not qualify a physical secondary. P-2, P-3 and P-10 remain unrun, archive-only deployment remains the bound profile, and C-15-16 remains expressly partial.

### Qualification and packaging

The previously missing allocations are restored:

| Obligation | Allocation |
| --- | --- |
| Evidence §5, I-1 through I-6 | Development checks before freeze; qualification at 20 |
| Evidence §6.1 comparative evaluation and §6.6 procedure | Study machinery at 16; frozen study at 20 |
| §6.2 calibration and rate qualification | Development calibration at 17; joint qualification at 20 |
| §§6.3–6.4 generator, oracle isolation and adjudication | Machinery before calibration; required study records at 20 |
| §6.5 identities, values, claims and populations | Freeze at 19 |
| §§6.7–6.9 declarations, retrieval and coordination capture | Explicitly assigned to 20 |
| §6.10 retrieval bench | Calibration at 17, adoption at 18; its own pre-confirmation freeze remains binding |
| Profile §3.1 egress-deny case | Machinery at 16; qualification at 20 |
| Profile-specific qualification obligations | Included in package reconciliation |

Profile §3.1’s host facts must also be re-recorded at qualification. The broader profile reconciliation includes that duty; the egress case alone does not discharge it.

The remaining correction is to carry **W-27’s complete qualification obligation**, including F-ENV latency, explicitly at 20 instead of also requiring it closed at 16.

The study procedure’s validation, human audits, baselines, population rules and uncertainty requirements remain binding through the accepted specification. Naming a study section does not permit its implementer to omit those requirements.

### Regression against candidate 2’s successful repairs

The successful repairs remain:

- Increment 8 retains full `save_note` semantics, named `expand` layers and bounded development I-1/I-2(a).
- Replica contract behavior and both provider-retention exits remain in scope.
- Calibration precedes adoption, affected conformance, freeze and qualification.
- Changed qualification plans continue D2 §10.6’s single lineage.
- Prior evidence is checked by claim, enforcing path, schema, configuration, transformation and environment.
- D-128, D-160 and D-161 remain settled bindings.
- Later-slice retrieval cases remain excluded.
- D-182’s carried operational obligations and historical-evidence limits remain attached.
- Product inspectability remains limited to accepted surfaces; this review accepts no additional surface.

## 6. Decision

**NO-PASS for candidate 3 as written, as a plan fit to put to the owner for approval and to begin increment 8 under.**

The sufficient counterexample is **W-27/N-27**: increment 16 requires its closure before calibration and freeze, while the accepted obligation requires qualification, scheduled at increment 20.

The walking skeleton, replica repair and restored qualification allocations survive this review. The required repair is narrow: explicitly reserve qualification-dependent obligations for 20 and reconcile the blanket closure statements. There is no demonstrated need to redesign increments 8–15.

This decision does not revoke D-182, accept implementation, authorize deployment, or close findings carried from Gate 0.

## 7. Reviewer’s findings, results, variants and tension search

**Material findings.** F-G1P3-01 is the material blocking finding. F-G1P3-02 is a nonblocking dependency-documentation finding. No new empirical scientific finding or defect in accepted D1/D2 was established.

**Realized results and null envelope.** I produced and ran no product results and executed no tests. I prepared documentary evidence for the workplan decision and reviewed summaries of historical observations in the readiness assessment, profile, implementation/test documentation and language-tagging finding. I did not reproduce those observations or inspect their complete raw outputs.

The examination covered input identity, accepted authority, repair deltas, case trajectories and extensions, Appendix B’s relevant classifications, stage dependencies, replica scope, qualification ordering and evidence applicability. It did not establish runtime correctness, exhaustive implementation conformance, retrieval quality, declaration/capture rates, latency, purge throughput, provider erasure, KMS qualification or physical-secondary recovery. Materiality was judged against whether the proposed sequence can satisfy its completion conditions while preserving the accepted Gate 1a-core obligations.

**Variants.** Three documentary workplan versions were examined: candidate 3 as the subject, candidate 2 as the immediate baseline, and candidate 1 for regression context. Their author’s recorded lineage is three candidates; this review did not search for unrecorded drafts. Multiple documentary counterexamples were considered. No model, pipeline, preprocessing, retrieval, parameter or runtime variant was executed or selected. No held-out data was used. No subagents were launched.

**Fresh tension search beyond the previous reviews.** I freshly searched local `workplans/`, `history/`, and implementation/test documentation using the D1/D2 owner stems `Theory_Evidence_Formulation` and `Retrieval_Method_D2`, which reach current and predecessor revisions, together with TE-R11, TE-R17, V4-12, V4-15, SC64-01–03, F621-01, SC-P6-01, F-D122-01 and F625-01. The search matched 516 files; I followed relevant records rather than claiming to adjudicate every match. I also inspected recent rename-following Git history for D1 1.22 and D2 1.11.

The retrieved records retain these distinct entries:

| Binding or subject | Recorded entries, asserters and reliance limit |
| --- | --- |
| D1 propagation and terminal warrants: TE-R11, TE-R17, V4-12 | Astra’s closure ledger records open obligations. Claude’s record of owner decision D-148 explicitly defers complete type-specific propagation and domain terminal-warrant rules. Current D1 §15 retains related questions. No whole-transfer closure is assumed. |
| SSDS exchange: V4-15 | Astra’s ledger records the missing mapping; Claude’s D-149 record defers it to the integrating slice. No SSDS exchange capability is relied on here. |
| SC64-01–03 | Astra’s ledger records 01 and 03 closed under subsequent rules, and 02 owner-decided with the appointment-inference residual. These are recorded dispositions, not fresh qualification by this review. |
| R-19/R-20 and F621-01 | The earlier Astra ledger records open entries; the item-level Astra record establishes R-19 closure and retains R-20 residuals. The Claude-recorded core-6.26 ratification records subsequent dispositions and the T148 qualification. Current evidence T148/T167 preserves the resource-outcome distinction. Earlier entries are not erased. |
| D2 context accounting: SC-P6-01 | The D2-1.11 ratification records the authority-level answer while retaining operational evidence. D-181 and D-182 schedule that evidence at Gate 1a-core. Planned I-6/CM cases do not discharge it. |
| D1/D2 editorial debts: F-D122-01, F625-01 | Ratification records retain them as editorial debts. No new semantic contradiction was established from them. |
| Capture/language-tagging cost | Claude’s 19 November finding remains open, bound to D4 0.48 §§8.2–8.3 and core 6.29 §14.2, with synthetic, single-host timing limits. D-182 carries it. Its explicit W-27 qualification boundary reinforces the need to preserve that later obligation. |
| Current D1 §15 and D2 §14 | Declaration reliability, preservation of limitations, qualification affordability and other adequacy questions remain open. The workplan schedules evidence; it supplies no answers yet. |

Asserter and owner attributions above are those stated in the records. Account attribution alone does not establish the human or agent responsible or their dispositioning authority.

A fresh native GitHub issue query failed with `error connecting to api.github.com`; no usable issue connector was available. Native issues, original owner conversations, the complete historical corpus and unavailable raw outputs remain coverage limits. No additional retrieved D1/D2 tension changed this bounded judgment. That is not a finding that no other tensions exist.

Memory was used only to orient historical lookup and review boundaries. The findings above rest on freshly inspected repository records.

