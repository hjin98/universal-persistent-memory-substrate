# UPMS Gate 1a-core Implementation Workplan Review (Astra)

**Reviewer:** Codex, OpenAI family. Requested model identity: GPT-6 Astra (`gpt-6-astra`), as stated in the supplied invocation; backend identity was not independently attested.  
**Harness:** Codex CLI, read-only review.  
**Date:** 22 November 2026.  
**Governing method:** SSDP **7.2.1**, explicitly assigned by the workplan’s `protocol_version`. Software-design review skill applied.

The reviewer is outside the Anthropic author family. Earlier Astra reviews were consulted; this is not a blind review or an independent model-family replication of those reviews.

**Decision: NO-PASS** for Candidate 1 as a plan fit for owner approval and commencement of increment 8. The walking-skeleton strategy is reasonable, but its stated completion condition requires functionality scheduled later. Other concrete defects concern mandatory case coverage, qualification sequencing and evidence applicability.

## 1. Input identities

All twelve supplied SHA-256 hashes matched on initial inspection and again at completion. No file was created, changed, renamed or deleted. No tests, probes, benchmarks or product processes were run.

Except where another directory is shown, filenames below are relative to `workplans/active/`.

### Supplied package

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` — repository root | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_1.md` | `3caa918f5ba6c020b52e0760960858807a02c592b7f3fc38f3cf2659ccf4abd7` |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `UPMS_Owner_Decisions_Gate0_Readiness_2026-11-22.md` | `9cd78ed53c32b82f44a819a1e4f3bddf38f368b0b7db42a5bbe0aa678cd8288c` |
| `UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md` | `af573ac150fd476d893c9833f7b80dffc89218af7bee3827a804a333b6b2a1cf` |
| `UPMS_Gate0_Readiness_Assessment_2026-11-22_Revision_2.md` | `4ad546a7111fc3482b85787f633169b944722a71ac130ce52585d71bb5c2567c` |
| `src/upms/README.md` — repository root | `41b886570fe7cca7c72f99c3d1e7d13f910c0cbe231e6e2c9665a510f9bd839a` |
| `tests/README.md` — repository root | `3374da86274bb6beb4308a63bd41e906d979b92717b799ef03206e43d699e866` |

### Additional authority and evidence inspected

| File | SHA-256 |
| --- | --- |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `UPMS_Owner_Ratification_D4_0_41_Evidence_1_43_2026-11-09.md` | `a0ff572a229ddc791dfd0d0677124aa1af5cd6eaee12c6235a93858c1bac9bef` |
| `UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `UPMS_Gate0_Readiness_And_P1_Migration_Probe_Repairs_Astra_Review.md` | `6d7f92a27168caa6cebeae425186c7cf48a94c08921e84dc5f12ccebfdb1ab98` |
| `UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `UPMS_Candidate_6_25_Independent_Review.md` | `9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f` |
| `src/upms/capture.py` — repository root | `9cce27790bc0fae4bef5832bfec3ce19ff8f50206055de052c34054dbd2c3a98` |
| `src/upms/release.py` — repository root | `79c34a1fd136522b3caf0843ada23b9b3c43453f4083696203d14cb7bc8ef15b` |
| `src/upms/credentials.py` — repository root | `7bf84194898b7985fc62c33d687c7f72a234187c779e561e9862c8417731c1a7` |
| `history/SEMANTIC_EVOLUTION.md` — repository root | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |
| `workplans/README.md` — repository root | `494bf95df83603dae9535531696267ea1f12ebcbac6ad97cb73553519b06bfd6` |
| `README.md` — repository root | `8feaa0852580eab0ff8729c65052b107314daa84b5edb78a8e90096c7c3df46b` |

## 2. SERIOUS CHALLENGE

### SC-G1P-01 — High, blocking: the plan excludes functionality its mandatory acceptance floor requires

**Owner:** the proposed workplan’s D4 scope and evidence allocation. This challenges the candidate’s acceptance boundary, not the accepted D1/D2 meanings or Gate 0 passage.

**Exact locations:** workplan §1, line 31; §2 “DEFER,” lines 75–78; §4 increments 14–15, lines 128–129; §6, line 163. These conflict with its mandatory floor at line 54.

**Counterexample.** Follow the plan literally: build archive mode, omit the online replica and secondary-dependent restore branches, then attempt increment 15’s requirement that every evidence §4 case pass.

Evidence 1.53 §2.1 explicitly supplies **F-MODE `replica` on the test host**, including a second PostgreSQL cluster, payload mirror and log-copy service. Its designated cases include PURGE-M, T13 branches, RL-1, X18, V-4, V-16 and replica branches of BK-3, BK-5 and BK-6. For example:

- PURGE-M must hold back mirror deletion and standby replay and demonstrate that neither permits premature `purged_live`.
- BK-6 must interrupt replica disable/resynchronization and check recovery and protection reporting.

Neither trajectory can run against an implementation that omits those mechanisms. Optional deployment and the optional physical-secondary probes P-2/P-3/P-10 do not themselves waive these expressly specified contract fixtures.

The same scope error appears in the proposed choice of **one** `provider_held` exit. BK-5 requires both a provider-stated retention-expiry branch and an unknown-retention branch requiring attestation. Choosing only one implementation leaves the other case unfulfilled. Establishing a real Google Drive retention bound remains a separate, optional profile decision.

**Bounded repair.** Separate three things explicitly:

1. archive-only pilot deployment;
2. mandatory contract behavior tested with F-MODE/F-REMOTE;
3. physical-secondary qualification and the expressly retained partial obligation C-15-16.

Allocate the required fixture-supported implementation and cases. If the intended product really excludes those contract branches, obtain a reviewed revision of the owning specification/evidence boundary before relying on that exclusion. A sequencing workplan cannot make that revision implicitly.

## 3. Findings

### F-G1P-01 — High, blocking: increment 8 cannot finish I-2 with its stated scope

**Exact locations:** workplan §3 item 1 and §4 increment 8, especially line 122; deferred dependencies in increments 12–14, lines 126–128.

**Counterexample.** Save a note, start its read through Codex, and stall at `release.after_commit_before_send`. Evidence I-2(b) then requires a **barrier on the item to commit** before the send resumes.

Increment 8 schedules the send owner and release-right machinery, but no correction, redaction or deletion operation. D4 §13.2 identifies those operations as barrier commits; correction state/barriers are scheduled in increment 13 and deletion in 14. The existing `release.fence` library primitive does not supply the missing production lifecycle operation. A harness transaction that manufactures the restriction and calls the primitive would establish only the bounded mechanism it exercised.

There is a second boundary problem: `save_note` is scheduled in increment 8, while agent-write declarations/context frames are assigned to increment 12. D4 §§8.1, 8.4 and 19 already require the session write to preserve exposure-derived classes, an authenticated frame, required declarations and referent authorization. They cannot become optional during the first four increments.

**Bounded repair.** Keep the walking skeleton, but choose one explicit boundary:

- add a minimal conforming lifecycle barrier operation and the mandatory `save_note` semantics to increment 8; or
- make increment 8’s evidence explicitly partial: I-1 under the conservative grouping and I-2(a), with I-2(b) assigned to the first increment containing a real barrier operation.

Name the accepted identifier-read operation and supported layer, rather than leaving an unspecified temporary read API.

**Answer to the specific question:** I-1 is feasible under the conservative binding; I-2(a) is feasible with the planned release path; **full I-2 is not supported by increment 8’s stated scope**. No change to the accepted contracts is needed to repair the sequence.

### F-G1P-02 — Medium, blocking sequencing ambiguity: several early case assignments require later increments

**Exact locations:** workplan §3 item 2, lines 97–101; §4 increments 9–12, lines 123–126; §5 execution dependencies, lines 141–145.

**Counterexamples.**

| Assigned stage | Named case | Missing prerequisite |
| --- | --- | --- |
| 9: lexical tiers | T141 | Its positive result is a labeled similarity-only proposal; tier A is in 10 and retrieval in 11. |
| 10: embeddings/renderings | CH-3 | It performs similarity retrieval, correction, redaction, deletion and physical purge; these arrive in 11, 13 and 14. |
| 11: retrieval | HIST-1 | It corrects twice and redacts once; lifecycle operations arrive in 13. |
| 12: capture/declarations | T55, T150, GRANT-1 | These exercise coordination and lifecycle operations assigned to 13–14. |

For CH-3 specifically, a valid vector and rendering implementation can reach increment 10’s stated done condition while its required post-deletion purge trajectory remains impossible. The plan does not consistently distinguish an early partial realization from full case closure. Its explicit partial labels for CM cases and T156 show that this distinction can be made economically.

**Bounded repair.** Label the exact branches exercised at each early stage and assign every remaining branch to its first feasible later stage. Give each stage a reviewable completion condition that does not require later functionality. Preserve independent library development, but do not call its results completed contract cases: evidence §1 requires real enforcing owners and processes for acceptance.

### F-G1P-03 — High, blocking: qualification precedes its freeze, and calibration follows the evidence it can invalidate

**Exact locations:** workplan §3 item 4, line 105; §4 increments 15–17, lines 129–131; §5, line 145; §6, line 165.

**Counterexample 1: qualification before freeze.** Increment 16 must pass I-1 through I-6 “in full.” I-3 explicitly measures missing declarations **over qualification sessions**, against an owner-set bound. The workplan places the freeze record and owner-set qualification values in or immediately before increment 17. Thus increment 16 either conducts qualifying measurement without its frozen plan/limit, or cannot finish before increment 17 begins.

**Counterexample 2: changed configuration after conformance.** Increments 15–16 pass using configuration 1. Increment 17’s bench selects configuration 2 or a different permitted ordering. The plan then freezes and begins studies, without an explicit intervening adoption decision and rerun of affected contract/integration evidence. Earlier successful results do not qualify the changed serving configuration. Evidence W-2/W-3 expressly require dependency/configuration-sensitive evidence validity.

**Counterexample 3: calibration inputs scheduled after their consumer.** Increment 17 orders the retrieval bench, then freeze, then §6.3 planted facts, §6.4 adjudication and the studies. But bench §3 already needs the planted-fact generator, queries and relevance references. Evidence §6.2’s development calibration, including cost-model fitting and class-rate measurement, must precede the owner’s setting of qualification values; the workplan schedules only the bench explicitly before those values.

**Bounded repair.** State this sequence:

1. Build and validate the generator, oracle isolation, adjudication and analysis machinery.
2. Run development calibration, including the retrieval bench and §6.2 calibration.
3. Obtain any required configuration-adoption ratification and set the remaining owner values from calibration.
4. Complete affected conformance and integration checks on the adopted candidate.
5. Freeze qualification identities, values, populations and attempt schedule.
6. Run qualification sessions and their dependent measurements, including I-3.

Development integration checks may occur earlier, clearly labeled. Subsequent changed qualification plans continue D2 §10.6’s single lineage; “frozen once” must not erase that rule.

### F-G1P-04 — Medium: prior-evidence applicability is too coarse

**Exact locations:** workplan §4 increment 10, line 124; §5 “Prior evidence,” lines 147–154; §8, line 178.

**Counterexample.** Keep the embedding model and runtime unchanged, but use D4 §9.7 version 2: change stored-text prefixes from `query:` to `passage:`, add the header, change chunking and include rendering vectors. Workplan §5’s model/runtime condition still holds, but P-7’s old processor digest cannot establish the new production embedding transformation. CH-2 requires the version-specific inputs and independent vector recomputation.

Likewise, replacing trusted-caller seams, changing configuration ownership or adding migrations can change the interpretation of old tests even when an individual test or library file is unchanged. `tests/README.md` expressly says its listed realizations are **not full qualification of their cases**.

**Bounded repair.** Preserve historical evidence under its original claim and limits. Mark materially affected results review-required by claim, enforcing path, schema, configuration, input transformation and environment—not merely file identity. Assign affected reruns to the relevant stages and require final evidence applicability checks under W-2/W-3.

D-180’s historical P-13 feasibility treatment is correctly retained in principle; this finding does not require an indiscriminate envelope rerun or rejection of unaffected component evidence.

### F-G1P-05 — Medium: the owner-decision table reopens settled values and imports deferred scope

**Exact locations:** workplan §6, line 165; §4 increment 11, line 125; §2 retrieval range, line 49.

**Counterexample.** An implementer reaches increment 14’s T168 workload and treats the pilot workload as still awaiting a decision before increment 17. Profile 0.60 §3.7 already binds it under **D-128**, including the deletion burst and maintenance concurrency. Substituting D2 §13’s larger-profile defaults changes the workload and therefore the meaning of the result.

The bench margins are also already set by **D-160**: two percentage points, a three-point per-language loss limit and at least sixty independent held-out units. D-161 already decides the real-session permission and the Chinese-data limitation. These are not unanswered D-122 questions.

Additionally, increment 11’s range **T158–T166 includes T161 and T162**, which annex R17 assigns to Slice 2. The slice’s mandatory age-sweep case X6 remains required; that does not pull in all later-slice processing/resolution scenarios.

**Bounded repair.** Split §6 into settled bindings, genuinely unset values and decisions conditional on a proposed change. Bind D-128 before lifecycle measurement and D-160/D-161 before bench execution. Keep larger-profile qualification outside this slice. Enumerate the required T-cases rather than using ranges that cross slice boundaries. Add the configuration-adoption decision identified in F-G1P-03 at its actual dependency boundary.

## 4. Coverage and built-base assessment

The plan names the major product areas and carries I-1, I-4, real-segment P-9/T168 and I-6/CM obligations from D-177–D-182. The defect is not wholesale absence of a product area; it is that its exclusions and stage assignments do not consistently implement its own mandatory floor.

| Authority area | Planned allocation | Assessment |
| --- | --- | --- |
| D4 §§1–2: scope and terminology | §1 and non-goals | Replica exclusion needs SC-G1P-01’s reconciliation. |
| §§3–4: processes, authentication, sessions, grants | Base; 8, 9, 12, 14 | Broadly aligned; full grant-case closure needs lifecycle operations. |
| §§5–7: durable state, commit/read consistency, authorization | Base; 8, 11–14 | Base is partial evidence; migrations and real-process behavior require affected verification. |
| §8: capture, recovery, language, declarations | Base; 8 and 12 | Mandatory `save_note` semantics must accompany increment 8. |
| §§9–10: indexing and retrieval | 9–11 | Main scope covered; several named cases require later lifecycle stages. |
| §§11–13: overview, lifecycle, release | 8, 13–14 | Main scope covered; early I-2 and later full-context cases need explicit allocation. |
| §§14–15: recovery, archives, credentials, keys | Base; 14–15 | Archive work and remaining credential branches are recognized; replica-fixture obligations are excluded improperly. |
| §§16–21: resources, configuration, errors, interfaces, inspection | 8, 11, 13–15 | Broad allocation exists. Structural checks and interface-wide extensions need assembled coverage. |
| §§22–25: dependencies, delegated choices, readings, reopen rules | §§3, 5, 7–9 | Evidence invalidation and change-dependent return paths need repair. |
| Evidence §§5–6 and D2 §§9–10 | 16–17 | Freeze/calibration/qualification order is not executable as written. |

I inspected the section map and clause-inventory status structure and traced the counterexamples above through the operative cases. The inventory contains **747 rows: 688 covered, 30 structural, 22 not-testable, three later-slice, three owner-blocked and one partial**. These are documentary classifications, not executed coverage.

“Appendix B mechanically complete” must preserve those distinctions. In particular, C-15-16’s acknowledged partial coverage is not a completed case, and the profile-dependent C-14.3-10 is not an unconditional requirement to deploy a physical secondary. Conversely, those narrow qualifications do not waive the expressly specified F-MODE cases.

The final reconciliation must include evidence §3’s structural checks, §4’s X/V/W extensions, ENC/HC obligations and §7’s duty-specific clause mutants. Matching case names alone cannot establish this. The plan’s broad mandatory-floor statement incorporates these obligations, but its abbreviated increment lists do not establish their completed allocation.

The built-base descriptions support reusing the committer, capture parts, release primitives, credential gate, archive/restore library and scope-key operations. They also explicitly leave the daemon/front ends, session writes, serving plane, lifecycle operations, send owner and several restore paths unbuilt. No observed source inspection overturned those limits. I did not independently re-review the complete implementation.

## 5. Decision and repair boundary

**NO-PASS for Candidate 1 as written.**

A concrete sufficient reason is the increment-8 trajectory: I-2(b) requires an item barrier to commit, while the plan postpones the operations that commit such a barrier until increments 13–14. The qualification-before-freeze trajectory independently supports NO-PASS.

A successor can retain the walking-skeleton choice. It needs:

- explicit partial versus complete stage evidence;
- the required semantics accompanying the first session write;
- reconciliation of replica-fixture and provider-retention contract coverage;
- calibration, adoption, conformance and qualification sequencing;
- claim-specific prior-evidence applicability;
- corrected owner-decision and slice boundaries.

This review neither accepts implementation nor authorizes deployment. It does not revoke D-182 or close any finding D-182 carries.

## 6. Reviewer’s findings, results, variants and tension search

**Material findings.** SC-G1P-01 and F-G1P-01 through F-G1P-05 are the material documentary findings. They concern the candidate workplan and its use of accepted D4/evidence obligations. No new empirical scientific finding or defect in the accepted D1/D2 method was established.

**Realized results and null envelope.** I produced and ran no product results. I reviewed documentary summaries of historical results in the readiness assessment, profile, implementation/test READMEs and language-tagging finding. These included the proxy-versus-real-segment limitation, archive timing/applicability limits, partial library evidence and reported language-tagging costs. I did not inspect all raw run outputs or reproduce those measurements.

The review examined authority identity, stage dependencies, evidence applicability, owner decisions and selected source boundaries. It did not establish runtime correctness, latency, purge throughput, capture/declaration rates, recall quality, KMS qualification, provider erasure or full clause-level implementation conformance. Materiality was assessed against the requested commencement decision and Gate 1a-core’s accepted closure obligations.

**Variants.** One workplan candidate was evaluated. Multiple documentary counterexample trajectories and bounded repairs were considered; no model, retrieval, parameter or runtime variant was executed. Two versions of a read-only inventory-counting script were used: the first incorrectly split escaped table pipes, and the corrected parser produced the reported counts. Selection was by table-syntax correctness, with no held-out data or product outcome involved. No subagents were used.

**Fresh tension search beyond previous reviews.** I freshly searched local `workplans/`, `history/`, implementation documentation and test documentation for current and predecessor identities: D1 1.22/1.20, D2 1.11/1.7/1.3, `Theory_Evidence_Formulation`, `Retrieval_Method_D2`, and the anchors TE-R11, TE-R17, V4-12, V4-15, F621-01, SC64-01–03, F-D122-01, F625-01 and SC-P6-01. The searches returned 640 identity-matching files and 393 finding-anchor matches; I followed relevant records, not every match. Rename-following Git history was inspected for the current D1 and D2 files.

The following entries remain distinguishable:

| Binding and subject | Recorded entries and asserters inspected |
| --- | --- |
| D1 propagation/terminal warrant: TE-R11, TE-R17, V4-12 | Astra’s core-6.25 ledger records open obligations. The Claude-recorded owner ratification of 7 November records D-148’s explicit deferral and limits. Current D1 §15 retains open questions. No whole-transfer closure is inferred. |
| SSDS exchange: V4-15 | Astra’s ledger records it open; the Claude-recorded D-149 defers it to the integrating slice. No accepted exchange mapping is assumed. |
| SC64-01–03 | Astra’s ledger records 01 and 03 closed through later rules and 02 owner-decided with the appointment-inference residual. Those recorded dispositions were not independently requalified here. |
| R-19/R-20 and F621-01 | The earlier Astra ledger retains open entries; the later item record records R-19 closure and R-20 residuals; the core-6.26 ratification records subsequent dispositions. Current annex T148 and evidence T148/T167 contain the resource-outcome distinction. Earlier entries remain historical evidence. |
| D2 context accounting: SC-P6-01 | The Claude-recorded core-6.25/D2-1.11 ratification answers the authority-level issue while retaining runtime evidence. D-181 schedules that evidence at Gate 1a-core; D-182 preserves it. This review does not close it. |
| D1/D2 editorial debts: F-D122-01, F625-01 | Astra reviews identify the debts; owner ratification records retain them as editorial. No new semantic contradiction was established from them. |
| D2 §§11–14 and capture cost | D2 retains unverified footprint assumptions and qualification questions. Claude’s 19 November language-tagging record remains open, with single-host synthetic timing limits and a revisit before capture-latency qualification. It prevents treating component feasibility as demonstrated assembled performance. |

Asserter and owner attributions above are those stated in the records. Git’s `hjin98` account attribution does not independently identify the human or AI responsible for an entry.

A fresh GitHub native-issue query failed with `error connecting to api.github.com`; no usable issue connector was available. Native issues, original owner conversations, the complete historical corpus and unavailable raw development outputs remain coverage limits. No additional retrieved D1/D2 tension changed this scoped NO-PASS; that is not a finding that no other tensions exist.

Memory was used only to orient the historical lookup and review boundaries. Current findings rest on the freshly inspected repository records.

