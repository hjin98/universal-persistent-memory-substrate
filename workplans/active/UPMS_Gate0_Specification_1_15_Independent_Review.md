# UPMS Gate 0 Specification Package 1.15 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this reviewing context.

**Date:** 6 November 2026, America/Chicago.

**Reviewer relationship:** I am the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.14, of core 6.22 to 6.25 with D2 1.8 to 1.11, and the earlier reviews. This review is **not blind**. It is outside the author’s Claude family; repeated review retains anchoring and common-mode risks.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`; HEAD `a7de75f5b0de2850011b42bb7a181478a572e294`.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. Software-implementation and software-design review guidance was applied.

## File identities and reading limits

The request was read first. Its supplied hash and all thirteen hashes in its §1 table were checked using `sha256sum` before substantive review. **All fourteen matched.** A final recheck also matched.

Except where otherwise stated, filenames below are relative to `workplans/active/`.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_1_15.md` | `671ccaf795bad10e594fa117c92f6b722070d020b353af7c76039429a00a2da5` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_16.md` | `6ebdd77da40fe86798b102114fa9b7851bc762c46cc5becffb329d75a02fb9f1` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_16_Change_History.md` | `dd6ed8d3e3cc43da02d1bbf314f6d3f7821672740368cb176c64254ed98632f4` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_13.md` | `381056909ae01266d91aba42bf633e1f55a228aee8b475e4fe722189b102827c` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_13_Change_History.md` | `e789cc68c441f52c480f30acb00524624db79c304d9ec94b1a6cd3edcc26b570` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_18.md` | `1f550d61d059a4c73f1c080abdd11f7765f5ddace9f1481b7a135cf82081e1e3` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_18_Change_History.md` | `f4360200c46ea32e9046c704c9adf2b0d46c2e149235ed1ed30240b4f1ab5c8e` |
| `UPMS_Gate0_Specification_1_14_Independent_Review.md` | `dedebe2368d12e742680c90111598beec99f0b9729fddcb1eb75da52e2f324bd` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_15.md` | `b2c4d4c8a9e5386a67ff7e392a65e4b64681c04425ae131c7147084148572327` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_12.md` | `ef282f5733566331a9b9cbb6f2d6fed5e06ecd4fe86191ee667eeeb24f60bb90` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_17.md` | `e3468b1fdc160cb5bdb8021657c3696ea2a244450fd2432a8e72cb8f79dd9808` |
| `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md` | `b329b9949a02132220cf81e8bec82bfd49e50b8f14968684ec2b2c2484527e14` |
| `UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |

Additional repository sources inspected:

| Repository-relative file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `ee71f4f4c4d4a18438d15f0631ec60fc39c0c5e7ff1aa4115c22c2d7e76f8723` |
| `workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `workplans/active/UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md` | `e6e792208ed0172e746f8980e58864549239e3e7d0c5426028c42b5d3ac82c61` |

Procedural and historical guidance consulted selectively, relative to `/home/samjin/.codex/`:

| File | SHA-256 |
| --- | --- |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Reading scope:** The request, `AGENTS.md`, package 1.14 review, D-143, the two ratification records and profile 0.18 were read. All change-map replacements were examined and reconstructed in memory. Substantive review concentrated on D4 §§9.6, 13.2, 15 and 24, with consequential inspection of §5.2 and §§9.2–9.5; evidence S-7, ENC-1, X18, V-9, §§1 and 7, and affected Appendix B rows; core §§14.2–14.3 and the Gate 0 row of §16; and annex R11.

**Parts not read:** Unchanged D4 and evidence sections were not comprehensively rereviewed. Predecessors were consumed for reconstruction and relevant comparisons, not independently reread in full. The D1 and D2 formulations, anonymous-review annex, remaining core and annex sections, product implementation, probe scripts and outputs, original owner conversations and native issues were not independently inspected. Reviews earlier than package 1.14 were not reread. The Appendix B recount is not a fresh semantic review of all 630 rows. Historical memory supplied procedural orientation only; current conclusions rely on the inspected repository texts.

## 1. Serious Challenges first

**No new SERIOUS CHALLENGE to accepted D1, D2 or D3 authority is established within this scope.**

The parent’s cache-invalidation and survivor-protection requirements admit a coherent implementation. D4 0.16 now states that implementation boundary adequately. The remaining substantive defects concern evidence discrimination and the unchanged deployment-instance gaps.

**Decisions:** D4 specification 0.16 **PASS** within this bounded review; evidence specification 1.13 **NO-PASS**; profile 0.18 **NO-PASS** as Gate 0 deliverables. Gate 0 remains unpassed.

## 2. Findings by earliest owning domain

### Retained D3 deployment-instance blocker — Profile 0.18 remains incomplete

**Owners:** Profile §§3.5–3.6 and §6; core §16, Gate 0.  
**Status:** Blocking; unchanged from package 1.14.

Profile §3.5 still states:

> **OWNER** names the machine, its site, endpoints and failure domains; blocks Gate 0 and P-2, P-3, P-8, P-10

Profile §3.6 still states:

> the OpenBao deployment itself is still to be set up; blocks Gate 0 and P-8

Core §16’s Gate 0 closure requires:

> evidence bound to the accepted slice and profile

Its parenthetical explicitly includes storage, KMS, backup and restore with the recovery log and its off-site copy.

**Counterexample trajectory:** Attempt the required node-loss, KMS-recovery and off-site-log feasibility checks against this profile. No concrete secondary machine, service endpoints or deployed OpenBao arrangement is supplied. Renaming the companion specifications supplies none of those missing bindings.

**Consequence:** The recovery instance and its required feasibility evidence remain incomplete.

**Bounded repair:** Bind the secondary machine, site, endpoints and failure domains; establish the selected OpenBao arrangement and recovery-material custody; complete and review the required feasibility evidence. D-143 does not require host disk encryption.

### F-G0-89B retained — D4 evidence: ENC-1(k) omits hub-key retirement and destruction

**Owners:** D4 §§5.2 and 15; evidence §4.11 ENC-1(g), (k), §4.8 X18 and Appendix B C-15-12.  
**Status:** Blocking residual of F-G0-89.

D4 §15 governs index, segment **and hub** keys, then states:

> A superseded version is `retired` once nothing uses it and is destroyed when the last backup holding what it protected rotates

D4 §5.2’s inventory explicitly includes `scope_hub` and forbids destruction while a key protects a surviving hub line or relevant backup.

ENC-1(k)’s new trajectory instead begins:

> rotate a scope's index key

and separately requires:

> retire a segment and rotate the backups

Its state-transition oracle covers the old index-key version and the retired segment’s key. It contains no corresponding hub-key supersession, last-live-use, backup-retention or destruction trajectory.

**Counterexample trajectory:**

1. Create hub lines protected by hub-key version H1.
2. Supersede H1, rewrite the surviving lines under H2, and retain a backup requiring H1.
3. Later rotate that last backup.
4. A mutant leaves every superseded `scope_hub` version permanently `live`, accurately recording its wrappers and copies.
5. Implement index-key and segment-key lifecycle transitions correctly.

ENC-1(g)’s inventory comparison, ENC-1(i)’s cache checks, ENC-1(k)’s stated transitions and X18’s unit-key destruction can all pass. No stated lifecycle assertion distinguishes the hub-key mutant.

**Consequence:** F-G0-89B is only partly repaired. C-15-12’s general derived-key lifecycle coverage exceeds the concrete stimulus and assertions.

**Bounded repair:** Extend ENC-1(k) through the existing key-maintenance owner to cover a superseded hub-key version: preserve it while a live hub line needs it, retire it after its last live use, retain it while a backup needs it, and destroy it after the last such backup rotates. Include both premature-destruction and permanently-live mutants. Update C-15-12 accordingly; no new public operation or architectural mechanism is required.

### F-G0-90 — D4 evidence: The introspection’s no-key-material duty has no explicit discriminator

**Owners:** D4 §15; evidence §3 S-7, §4.11 ENC-1(i), Appendix B C-15-13.  
**Status:** Blocking evidence-design gap introduced with the new inspection surface.

D4 §15 specifies introspection of:

> kind, key identity, version, unwrap time; no key material

and says:

> production builds do not include it

C-15-13 combines these two independently breakable duties:

> Test-only key-cache introspection exposes no key material and is absent from production builds

S-7 now checks production absence by requiring inspection of:

> the production build's interfaces and symbols for the introspection

ENC-1(i) reads the test-only introspection to check cache ages, barrier removal and shutdown. Neither case explicitly checks the test-build output for key material.

**Counterexample trajectory:**

1. Implement cache expiry, barrier invalidation and shutdown correctly.
2. Return the required introspection metadata plus an additional field containing the unwrapped key.
3. Omit the entire introspection interface from production builds.
4. ENC-1(i) reads the expected metadata and obtains the correct ages and cache membership. S-7 finds no production introspection.

The stated assertions can pass despite violation of the test-build confidentiality duty.

**Consequence:** Production absence is discriminated; absence of key material from the test interface is not. The additional output can expose secrets to the test harness and its retained output. This is not a finding that production introspection exists.

**Bounded repair:** In the existing introspection case, assert its output schema and inspect the complete returned representation for known fixture key material, including its supported encodings. Add a mutant that emits an unwrapped key while preserving every metadata field and production exclusion. Keep S-7’s separate production-absence check.

Evidence §7’s future clause-mutation run does not supply this missing assertion. It expressly treats a surviving duty-specific mutant as a gap requiring a corrected case.

## 3. Closure of F-G0-87 to F-G0-89

| Finding | Assessment |
| --- | --- |
| **F-G0-87 — derived-key barrier exemption** | **Closed at the documentary level.** D4 §15 and ENC-1(i) now require affected derived-key cache entries to be removed before the next release, while wrapped forms survive. |
| **F-G0-88 — unsupported result-serving deadline** | **Closed by the permitted narrower claim.** D4 §9.6 and R-14 explicitly limit the deadline to decrypted-copy use; ENC-1(e) follows that boundary. |
| **F-G0-89A — periodic unwrap does not prove copy expiry** | **Closed at the evidence-design level.** ENC-1(i) observes actual cache state in `upmsd` and every worker throughout repeated use, allowed and denied refresh, barriers and shutdown. Its oracle rejects an old retained copy despite periodic fresh unwraps. This is not executed evidence. |
| **F-G0-89B — derived-key lifecycle transitions** | **Partly closed; remains blocking.** ENC-1(k) adds useful index-key and segment-key transitions and backup protection, but omits the corresponding hub-key lifecycle. |

The new introspection creates the additional evidence obligation recorded as F-G0-90.

## 4. Operative-parent and oracle assessment

### Barrier invalidation preserves survivors

Core §14.2’s operative row is:

| Parameter | Rule |
| --- | --- |
| Plaintext and key caches | ≤ 60 s TTL plus barrier invalidation before any new release |

D4 §15 now requires a barrier to drop:

> the unwrapped index and hub keys of its scope and the keys of every segment holding a representation of it

It separately states:

> Their wrapped forms survive and are unwrapped again on next use

This removes the former exemption without requiring destruction of shared keys. It is compatible with annex R11 item 1:

> No key is destroyed while it protects surviving content; survivors are rewritten first (D-119).

D4 §13.2’s release fencing remains operative, and §9.6 independently drops affected decrypted segment copies. Cache eviction, ancestry enforcement and durable-key destruction have distinct duties. The revised text no longer substitutes ancestry enforcement for key-cache invalidation.

ENC-1(i) now asserts removal from **every cache before the next release**, with wrapped forms remaining. That is the correct direction for the repaired barrier oracle.

### The narrowed KMS claim is honest and sufficient for the cited parent rule

D4 §9.6 now states:

> A response already assembled from a copy before its deadline is released under §13.2's ordinary rules

and:

> UPMS makes **no claim** that no such result is sent after a revocation

R-14 repeats that the bound concerns use of copies rather than release of already assembled responses.

This follows one of F-G0-88’s explicit bounded repairs. The cited core §14.2 row imposes cache TTL and independent barrier invalidation; it does not itself impose the withdrawn end-to-end KMS result-serving deadline.

The previous delayed-send trajectory is therefore an expressly disclosed limitation, not a counterexample to the revised claim. An actual UPMS barrier still invokes §13.2’s fencing rules.

ENC-1(e) also now distinguishes decryption completing before the unwrap deadline from decryption completing after it. Its two-sided oracle is appropriate. At implementation, the harness must actually exercise both completions; the stated 50-second stall alone cannot instantiate the after-deadline branch.

### What the new checks establish

- **ENC-1(i):** Appropriate documentary discrimination of derived-key cache lifetime, barrier eviction and shutdown, provided the introspection exposes the real cache owners and each copy’s actual unwrap time.
- **ENC-1(k):** Materially improves index-key and segment-key lifecycle coverage, including a retained backup that prevents destruction. Hub-key lifecycle remains uncovered.
- **S-7:** Adds an appropriate production-interface absence check. It does not establish that the test-only interface returns no key material.
- **Test-only introspection:** An adequate observation mechanism in principle. Its safety obligation needs the explicit assertion and mutant identified in F-G0-90.

## 5. Change fidelity and inventory recount

All reconstruction occurred in memory. Each “Was” passage occurred exactly once at its application step.

| Change map | Replacement pairs | Result |
| --- | ---: | --- |
| D4 0.15 → 0.16 | 6 | Exact successor bytes and SHA-256 |
| Evidence 1.12 → 1.13 | 7 | Exact successor bytes and SHA-256 |
| Profile 0.17 → 0.18 | 3 | Exact successor bytes and SHA-256 |

**No changes outside the disclosed maps were found.** Profile changes are confined to its title, revision history and companion references.

Appendix B’s declared counts match the rows:

| Status | Rows |
| --- | ---: |
| Covered | 574 |
| Structural | 29 |
| Owner-blocked | 3 |
| Later-slice | 2 |
| Not-testable | 22 |
| **Total** | **630** |

All 630 identifiers are unique. C-15-13 accounts for the added row. Arithmetic and identifier uniqueness pass; these checks do not establish semantic coverage.

The prior review’s qualification about §9.6’s “about 1.2 s of CPU” wording remains applicable as a reporting qualification carried from that review. P-12 and its output were not independently reinspected here.

## 6. Authority and coverage limits

The inspected ratification records establish core 6.25 with the retained annex and D2 1.11 as accepted-current, and D4 0.12 with evidence 1.9 as accepted. D-143 expressly changes no ratified text. This review does not promote the submitted successors or revoke the accepted predecessors.

The bounded historical inspection covered package 1.14’s findings, D-143, the two ratification records and the operative parent passages. Native issues, original conversations and the complete historical finding ledger were not searched. No repository-wide absence of additional tensions is claimed. No fresh consequential conclusion about D1 or D2 adequacy is made.

## 7. Deliverable decisions

| Deliverable | Decision |
| --- | --- |
| **D4 specification 0.16** | **PASS as a Gate 0 bounded specification deliverable within the requested scope.** F-G0-87 and F-G0-88 are repaired. No new D4 behavioral-contract blocker was established. |
| **Evidence specification 1.13** | **NO-PASS as a Gate 0 executable evidence specification.** Complete hub-key lifecycle discrimination and the introspection’s no-key-material check. |
| **Profile 0.18** | **NO-PASS as a Gate 0 bound profile.** Concrete secondary services, deployed KMS arrangements and required feasibility evidence remain absent. |
| **Change-map fidelity** | **PASS.** |
| **Inventory arithmetic and identifier uniqueness** | **PASS for those mechanical properties only.** |
| **Gate 0 overall** | **Not passed.** |

D4’s bounded documentary PASS does not establish implementation correctness, security qualification, runtime feasibility or owner acceptance. Evidence 1.13 is rejected for concrete test-design gaps, not merely because its planned cases have not run.

## 8. Questions for the owner

1. At ratification, do you accept the explicitly narrower KMS guarantee: cached-copy expiry and subsequent-use prevention, with no deadline for sending responses already assembled before expiry? A stronger result-serving guarantee would require additional D4 specification and evidence.
2. Which secondary machine, site, endpoints and failure domains should the profile bind, including the placement of the recovery-log copy?
3. What concrete OpenBao deployment will realize the selected replication and recovery arrangement?

Completing the existing hub-key and introspection evidence duties requires no new owner policy decision.

## 9. Execution, claim limits and persistence

**Executed:** Read-only document inspection and searches; `sha256sum` verification and final recheck; read-only branch/HEAD identification; in-memory change-map reconstruction and successor comparison; inventory counting and identifier checks.

**Not executed:** The probe, product code, tests, mutants, integration cases or performance workloads. No file was edited, created, renamed or deleted. No writing Git command was run. No subagents were used.

**Materiality basis:** Operative security-contract conformance, key lifecycle and survivor protection, confidentiality of inspection output, discriminating acceptance evidence and an identified recovery deployment.

The counterexamples are documentary trajectories, not observed implementation failures. This review prepares gate evidence but establishes no measured UPMS security, durability, retrieval-quality, latency or capacity result. One submitted successor package was assessed against its supplied predecessors; no executable variant was selected. Earlier author experimentation was not reconstructed.

This record is intended for `workplans/active/UPMS_Gate0_Specification_1_15_Independent_Review.md`; persistence is performed by the caller. Revisit these decisions when the reviewed bytes or operative parents change, or applicable implementation evidence addresses the identified trajectories.

