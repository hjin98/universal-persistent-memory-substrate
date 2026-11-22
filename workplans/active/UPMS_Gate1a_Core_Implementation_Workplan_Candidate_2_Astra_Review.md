# UPMS Gate 1a-core Implementation Workplan Candidate 2 Review (Astra, Second Round)

**Reviewer and asserter:** GPT-6 Astra (`gpt-6-astra`), OpenAI family, through the Codex CLI, read-only.  
**Date:** 22 November 2026.  
**Governing protocol:** SSDP 7.2.1, explicitly bound by candidate 2’s `protocol_version`.

This review is outside the Claude author family. It is not blind and provides no independent-family corroboration of the earlier Astra review. Shared OpenAI-family blind spots and anchoring on previous findings remain possible.

No tests were run. No files were created, changed, renamed or deleted. This response is the review record for the caller to save.

## 1. Input identities

All sixteen supplied hashes match the files read.

In the tables below, filenames without another directory prefix are under `workplans/active/`.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_2.md` | `c8c5dc9376f4859e985ae87e12875b9bd61f13ba17b0ddc77cb735ba29c6dc01` |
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

Supplementary authority and tension-search records inspected:

| File | SHA-256 |
| --- | --- |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `UPMS_Owner_Ratification_D4_0_41_Evidence_1_43_2026-11-09.md` | `a0ff572a229ddc791dfd0d0677124aa1af5cd6eaee12c6235a93858c1bac9bef` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `workplans/README.md` | `494bf95df83603dae9535531696267ea1f12ebcbac6ad97cb73553519b06bfd6` |
| `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |

The ratification records support the accepted-current bindings stated in the request. Frozen documents’ older “proposed” status lines do not override those records.

## 2. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE to accepted D1, D2 or D3 authority.**

SC-G1P-01’s unauthorized scope exclusion is repaired: candidate 2 includes fixture-supported replica behavior and both `provider_held` exits. The remaining replica defect is executable sequencing, identified below. It does not require reopening accepted authority.

The blockers concern the proposed workplan’s allocation and closure claims. They can be repaired by narrowing early-stage claims and assigning later closure, without changing product contracts.

## 3. Disposition of the first-round findings

| Finding | Disposition | Basis |
| --- | --- | --- |
| **SC-G1P-01** | **Repaired at the scope boundary; replica sequencing remains defective.** | §§1 and 4 include the F-MODE replica contract while retaining archive-only deployment and the physical-secondary qualification limit. Increment 14 builds both provider-retention exits. F-G1P2-02 below addresses dependencies, not renewed exclusion. |
| **F-G1P-01** | **Repaired.** | Increment 8 explicitly includes `save_note`’s exposure-derived classes, authenticated frame, declarations and referent authorization; names `expand` and its layers; and limits early integration to I-1 and I-2(a). I-2(b) moves to increment 13’s correction barrier. These are coherent development-stage claims. |
| **F-G1P-02** | **Not repaired as a general sequencing finding.** | T141, CH-3, HIST-1 and GRANT-1 receive useful later closure assignments. But many other “Closes” entries still require later operations. The new definition of “closed” makes these contradictions explicit. See F-G1P2-01 and F-G1P2-02. |
| **F-G1P-03** | **Repaired in the governing sequence.** | Machinery precedes calibration; adoption and affected conformance precede the freeze; qualification follows it. I-3 is no longer a prerequisite to the freeze. Changed plans retain D2 §10.6’s lineage. The omitted explicit allocation of §6.2 qualification is recorded separately as F-G1P2-04. |
| **F-G1P-04** | **Repaired.** | §5 now assesses applicability by claim, enforcing path, schema, configuration, transformation and environment. It explicitly rejects transferring P-7’s digest to embedding version 2 and preserves the library evidence’s limits. W-2/W-3 checks occur at increment 18 and packaging. |
| **F-G1P-05** | **Repaired.** | D-128, D-160 and D-161 are settled bindings; genuinely unset values and conditional changes are separated. The retrieval list matches R17’s Slice 1a-core set, excluding T161/T162 and other later-slice cases. Larger-profile qualification remains outside scope. |

## 4. New findings

### F-G1P2-01 — High, blocking: “Closes” still precedes required operations

**Owner:** cycle-scoped workplan, preserving accepted D4/evidence semantics.

**Exact locations:** candidate 2, §4, lines 124–134, especially increments 8–14; §4.1, lines 144–157; the blanket repair claim at line 236.

**Concrete counterexample.** Complete increment 9 exactly as scoped: analyzer, E0/E1, segment publication, summaries, encryption and the worker. Then run T60 on an English query whose relevant Chinese span shares no Latin term. T60 expressly requires the cross-language similarity route. Tier A arrives in increment 10 and retrieval in increment 11. Increment 9 cannot close T60 through the real enforcing owners.

This is not an isolated unanticipated branch. Other named closures have the same problem:

| Claimed closure | Required trajectory | Dependency scheduled later |
| --- | --- | --- |
| **8: CONF-1** | Its V-15 extension removes each of the language identifier, embedder and rule extractor in turn; traces their input boundaries through real capture/indexing; and checks that the other bound processors receive content. | Embedding and rule-based E2 arrive in **10**. The basic configuration checks can run at 8; the extended case cannot close there. |
| **9: ML-1** | Search each language, correct a span’s language tag, and observe re-analysis and the corrected-language match. D4 §8.3 explicitly makes tag correction a §12.3 correction. | Retrieval in **11**, correction in **13**. |
| **9: T144 and T145** | T144 adds a rendering and queries visibility; T145 runs deletion, merge and rebuild sequences over F-ENV. | Renderings in **10**, retrieval in **11**, deletion in **14**. |
| **10: X27** | Among its required branches: query during tier rebuild and clean up temporaries left by a purge crash. | Retrieval in **11**, purge in **14**. |
| **10: T163** | Query an inserted rendering term and assert its returned route and original-span citation. | The returned retrieval contract is built in **11**. |
| **11: T14 and T160** | Both explicitly exercise overview responses; T14 also covers their authorization behavior. | Overview and hubs in **13**. |
| **11: X6** | Under competing work, demonstrate the age sweep’s reserved share while barriers and purge retain priority. | Lifecycle barriers in **13**, purge in **14**. |
| **12: T64-sum** | After R- and X-class releases, write a note, checkpoint, **coordination value**, and rendering; check inherited classes on each. | Coordination writes in **13**. The conditional adapter branch does not remove this requirement. |
| **13: T02, T63 and OV2** | T02 separately exercises deletion and correction barriers; T63 deletes a released record; OV2 deletes hub-line sources. | Deletion in **14**. |
| **13: T04** | Redact, purge the original, and restore an old backup without reviving removed content. | Purge in **14**, remaining assembled restore work in **16**. |

These are case trajectories in evidence §§4.1–4.9 and 4.12, not additional requirements invented by this review.

**Bounded repair.** Keep the implementation sequence if useful. Change these early assignments to named realizations and assign full closure after their last prerequisite. A simpler repair is to reserve full assembled case closure for increment 16, retaining only demonstrably complete earlier cases as exceptions.

Each early review can still pass its bounded implementation and exercised branches. It must not claim that an entire contract case has closed. Extending §4.1 in future review requests does not repair contradictory closure claims in the plan being approved now.

### F-G1P2-02 — High, blocking: replica and archive closures depend on increment 16

**Owner:** cycle-scoped workplan.

**Exact locations:** candidate 2, §4 increment 14, line 134; increment 15, line 135; increment 16, line 136; §4.1 line 154; §5 lines 165–166.

**Concrete counterexample.** At increment 15, attempt T13(f):

1. Append a deletion to the off-site log.
2. Take the corruption backup before its canonical commit.
3. Let the deletion commit and be acknowledged.
4. Corrupt the primary.
5. Restore the cut and apply the acknowledged deletion despite the deliberately different canonical and log positions.

Increment 15 says T13(f) closes. Increment 16 explicitly owns **“the corruption branch.”** Thus increment 15’s completion condition—every F-MODE replica branch passes—requires functionality placed in the stage that depends on increment 15.

T13(d) and the earlier-cut branch of T13(g) expose the same dependency. T13 also requires restore coverage/history reporting, while increment 16 explicitly retains §14.4 step 4’s coverage lines. Merely implementing synchronous standby, payload mirroring and the log-copy service does not implement these recovery trajectories.

The archive side has an equally direct example: **BK-1 is listed as closed at increment 14**, but its trajectory restores over a live instance, showing the archive cut and writing a local archive first. Candidate 2 explicitly assigns that operation to increment 16. The built-base READMEs confirm that this is owed work.

**Bounded repair.** Either:

- bring the necessary restore paths forward before their claimed closures; or
- make increments 14 and 15 realize the archive/replica mechanisms and available branches, then close the affected BK-1, T13, RL-1, X18 and BK-3 trajectories at increment 16.

The latter is the smaller repair. Update increment 15’s “Done when” and §4.1 accordingly; do not retain an all-branches pass condition before the recovery implementation exists.

**Replica scope assessment.** The explicit case list reproduces F-MODE’s replica allocation. Its cited §14.3 must be implemented in full, including KMS-state durability, matching backup snapshots and rotation—not merely the three services named in the row’s summary. Read with those governing clauses, the declared scope is adequate; its placement and closure condition are not.

**Owner choice assessment.** §6 states the essential A/B distinction fairly:

- A preserves the accepted contract and tests it without deploying a physical secondary.
- B requires reviewed and ratified specification/evidence changes and leaves no tested replica path.

B is a proposed authority change, not a waiver already available under D-163. Its assertion that it “saves increment 15” is contingent on that revision’s actual dependency analysis. This review does not pre-approve B or treat fixture success as physical-secondary qualification.

### F-G1P2-03 — Medium: regression in allocation of the egress qualification case

**Owner:** workplan coverage of the accepted pilot profile.

**Exact locations:** candidate 1, §4 increment 16; candidate 2, §4 increments 16–20, lines 136–140, and §2’s mandatory floor, line 72. Governing obligation: profile 0.60 §3.1, “Network exposure,” line 43.

Candidate 1 explicitly scheduled **the egress-deny qualification case**. Candidate 2 drops it. Profile 0.60 still requires a qualification case that denies all other egress and fails on any attempt.

**Concrete counterexample.** A worker starts without `ORT_DISABLE_TELEMETRY=1` and attempts the telemetry connection identified by the profile. Retrieval results, release accounting and the enumerated I-cases can remain correct. Without the profile’s attempted-egress observation, completing the listed studies does not establish this obligation. Checking bound content processors or inbound listeners does not substitute for it.

The profile remains binding through §1; this finding is a lost execution allocation, not evidence that candidate 2 legally waives the requirement or that the current implementation actually makes such a connection.

**Bounded repair.** Restore the explicit profile §3.1 qualification case at increment 20, with its machinery prepared before the freeze. Include profile-specific qualification obligations in the package reconciliation alongside Appendix B and the I-cases. No new network policy or product requirement is needed.

### F-G1P2-04 — Low, nonblocking: rate qualification disappears from the explicit final-stage list

**Owner:** workplan clarity.

**Exact locations:** candidate 2, §4 increment 17, line 137; increment 20, line 140. Compare candidate 1’s increment 17 and evidence 1.53 §6.2.

Increment 17 explicitly allocates **development calibration** under §6.2. Increment 20 enumerates §§6.1, 6.3, 6.4, 6.7, 6.8 and 6.9, but omits **§6.2 rate qualification**.

**Concrete counterexample to the enumerated checklist.** An implementer produces comparative task-completion results, declarations, retrieval measurements and coordination-capture records for every listed study, but no joint class-rate qualification with D2 §10.6’s counted populations, exact bounds and attempt level. The enumerated list would be complete while rate qualification remained undone.

This cannot pass the plan read as a whole: §1 binds D2 §§9–10, and increment 20 requires every study’s record. Consequently, this is an allocation ambiguity, not an independent basis for NO-PASS.

**Bounded repair.** Add “§6.2 rate qualification under D2 §10.6” explicitly to increment 20.

## 5. Calibration, freeze, applicability and regression assessment

The earlier freeze-order counterexample is repaired.

Candidate 2’s operative order is:

1. build study machinery;
2. perform development calibration and the retrieval bench;
3. obtain adoption and owner values;
4. establish affected conformance on the adopted candidate;
5. freeze;
6. conduct qualification.

I found no reading consistent with the plan’s explicit rules that permits qualifying measurement before increment 19. The bench’s held-out confirmation is calibration under evidence §6.10 and has its own pre-confirmation freeze under bench plan §5; it is not Gate 1a-core qualification.

Likewise, a materially changed configuration cannot legitimately inherit the earlier pass under §5 and W-2/W-3. This applies to owner-set values as well as bench-selected defaults. Increment 18’s conformance must bind the actual configuration subsequently frozen. A later configuration change requires affected conformance again and a new qualification plan in the same D2 lineage.

This is a documentary assessment of those rules. It does not establish that the future gate tooling enforces them.

Candidate 2 preserves the useful parts of candidate 1: the walking skeleton, independent review per increment, immutable mutant records, real-process integration, real-segment purge evidence, conservative session grouping, narrow physical-secondary and KMS claims, and owner acceptance after assembled review. Its applicability policy is materially stronger.

The identified regressions are the lost explicit egress qualification allocation and the omitted explicit rate-qualification entry. The broader problem remains premature case closure, now expressed more strongly by the “Closes” column.

The inspectability boundary remains appropriately tied to accepted D4 §21 and the evidence records. This technical review accepts no additional product inspectability surface.

## 6. Decision

**NO-PASS for candidate 2 as a plan fit to put to the owner for approval and to begin increment 8 under.**

A sufficient concrete counterexample is increment 9’s claimed closure of T60 before similarity retrieval exists. Independently, increment 15 cannot close T13(f) while its corruption-restore implementation is assigned to increment 16, which depends on increment 15.

The walking-skeleton design itself is now coherent. The smallest repair is to retain the build sequence, narrow early evidence claims to the branches actually realizable, place assembled closure after the necessary restore and lifecycle operations, and restore the explicit qualification allocations.

This decision does not revoke D-182, accept any implementation, authorize deployment, or close the operational findings carried from Gate 0.

## 7. Reviewer’s findings, results, variants and tension search

**Material findings.** F-G1P2-01 through F-G1P2-04 are the findings of this review. The first two block the requested plan decision. No new empirical scientific finding or defect in accepted D1/D2 was established.

**Realized results and null envelope.** I produced and ran no product results and executed no tests. I prepared documentary evidence for the workplan decision and reviewed summaries of historical observations in the readiness assessment, profile, implementation/test READMEs and language-tagging finding. I did not reproduce those observations or inspect their complete raw outputs.

The examination covered pinned authority, repair dispositions, case trajectories and extensions, stage dependencies, replica scope, calibration/freeze ordering, evidence applicability and regression against candidate 1. It did not establish runtime correctness, exhaustive clause-level implementation conformance, retrieval quality, capture/declaration rates, latency, purge throughput, provider erasure, KMS qualification or physical-secondary recovery. Materiality was assessed against whether the proposed sequence can satisfy its own completion conditions and preserve Gate 1a-core’s accepted obligations.

**Variants.** Two documentary workplan versions were compared: candidate 2 as the subject and candidate 1 as the regression baseline. No model, retrieval, preprocessing, parameter or runtime variant was executed or selected. Proposed repairs are documentary alternatives, not evaluated product configurations. No held-out data was used and no subagents were launched.

**Fresh tension search beyond previous reviews.** I searched local `workplans/` and `history/`, plus implementation and test Markdown documentation, using current and predecessor identities and finding anchors. These included D1 1.22/1.21/1.20, D2 1.11/1.10/1.9/1.8/1.7/1.3, `Theory_Evidence_Formulation`, `Retrieval_Method_D2`, TE-R11, TE-R17, V4-12, V4-15, SC64-01–03, F621-01, SC-P6-01, F-D122-01 and F625-01. The identity/anchor search matched 675 workplan files and one history file; I followed relevant records rather than claiming to adjudicate every match. I also inspected rename-following Git history for the current D1 and D2 files.

The retrieved entries retain these distinctions:

| Authority binding or subject | Recorded entries, asserters and consequence for this review |
| --- | --- |
| **D1 propagation and terminal warrants: TE-R11, TE-R17, V4-12** | The Astra closure ledger records open obligations. The Claude-recorded owner decision D-148 explicitly defers complete type-specific propagation and domain terminal-warrant rules. D1 1.22 §15 retains open questions. No blanket transfer or propagation closure is assumed here. |
| **SSDS exchange: V4-15** | The Astra ledger records the missing mapping; Claude’s record of D-149 defers it to the integrating slice. This workplan does not establish an SSDS exchange contract. |
| **SC64-01–03** | The Astra ledger records 01 and 03 closed under later rules and 02 owner-decided with its appointment-inference residual. Those are recorded dispositions, not fresh empirical qualification by this review. |
| **R-19/R-20 and F621-01** | The earlier Astra ledger records open entries; its later item-level record records R-19 closure and R-20 residuals. The core-6.26 ratification records subsequent dispositions and T148’s qualification. Current evidence T148/T167 distinguishes equal-resource outcomes from the resource-outcome residual. The earlier records remain historical evidence. |
| **D2 context accounting: SC-P6-01** | The core-6.25/D2-1.11 ratification records an authority-level answer while retaining runtime evidence. D-181 and D-182 preserve operational closure at Gate 1a-core. Candidate 2’s I-6/CM allocation does not itself discharge it. |
| **D1/D2 editorial debts: F-D122-01, F625-01** | Owner ratification records carry the Astra findings as editorial debts. This review found no new semantic contradiction from them. |
| **Capture and language-tagging cost** | Claude’s 19 November finding remains **open**, bound to D4 0.48 §§8.2–8.3 and core 6.29 §14.2, with single-host synthetic timings and unmeasured real-prose/non-Latin behavior. D-182 carries it. It limits any inference from component feasibility to assembled capture performance; it does not by itself falsify D1 or D2. |
| **Current D1 §15 and D2 §14 questions** | The accepted texts retain unresolved declaration reliability, preservation of limitations in replies, qualification affordability and other adequacy questions. Planned studies are evidence obligations, not answers already obtained. |

Asserter and owner identities above are those stated in the records. Git account attribution alone does not establish who authored or authorized an entry.

A fresh native GitHub issue query failed with `error connecting to api.github.com`; no usable issue connector was available. Native issues, original owner conversations, the complete historical corpus and unavailable raw development outputs remain coverage limits. No additional retrieved tension required changing the bounded D1/D2 reliance used here. This is not an unqualified finding that no other tensions exist.

Memory was used only to orient review boundaries and historical lookup. The findings and dispositions above rest on freshly inspected repository files.

