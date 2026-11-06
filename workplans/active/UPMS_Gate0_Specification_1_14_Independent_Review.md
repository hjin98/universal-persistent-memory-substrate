# UPMS Gate 0 Specification Package 1.14 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this reviewing context.

**Date:** 6 November 2026, America/Chicago.

**Reviewer relationship:** I am the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.13, of core 6.22 to 6.25 with D2 1.8 to 1.11, and the earlier reviews. This review is **not blind**. It is outside the author’s Claude family, but repeated review retains common-mode and anchoring risks.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`; HEAD `49ea36c80f36fc9f1bf7f3ea2d7f4106d2cf405b`.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. Software-design and software-implementation review guidance was applied.

## File identities and reading limits

The request was read first. Its supplied SHA-256 and every SHA-256 in its §1 table were checked with `sha256sum` before substantive review. All **14 checks passed**. A final `sha256sum --check` verification also passed.

Except where otherwise stated, filenames below are relative to `workplans/active/`.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_1_14.md` | `871a2ee349849cab2a6ada2ea893f1502af937c978e810bc4e71f95305b38b73` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_15.md` | `b2c4d4c8a9e5386a67ff7e392a65e4b64681c04425ae131c7147084148572327` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_15_Change_History.md` | `cbd09121361dae95389952bbd41ccbf6cb0d210e609ba39626a234f24c4db330` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_12.md` | `ef282f5733566331a9b9cbb6f2d6fed5e06ecd4fe86191ee667eeeb24f60bb90` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_12_Change_History.md` | `3d2eb5ebcaae5f4812641daf9e92a0a07241122f416c7225e83beac55b611d12` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_17.md` | `e3468b1fdc160cb5bdb8021657c3696ea2a244450fd2432a8e72cb8f79dd9808` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_17_Change_History.md` | `7c803bd9155c176b2f57c1e4c688b992ee8839f63f80732d263e94ab77462f9c` |
| `UPMS_Gate0_Specification_1_13_Independent_Review.md` | `ffc9156c81c239b7b17cfed87cc57c1da21a43b73bbaf93ea4c3944db1092187` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_14.md` | `7ac66fb82f7ab08542ec20ba6d1086a6d51b4a9d0b1ef6738ec17da619e83483` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_11.md` | `fa898f0acbe7fd50b90368410a4554c7b799a8f6e382decd560a0212ef319383` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_16.md` | `9d5667bb4cf14f022e0ab657af841446192863ffbed98e8d83147ae52359938a` |
| `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md` | `b329b9949a02132220cf81e8bec82bfd49e50b8f14968684ec2b2c2484527e14` |
| `UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |

Additional repository sources inspected:

| Repository-relative file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `ee71f4f4c4d4a18438d15f0631ec60fc39c0c5e7ff1aa4115c22c2d7e76f8723` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `workplans/active/UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md` | `e6e792208ed0172e746f8980e58864549239e3e7d0c5426028c42b5d3ac82c61` |

Procedural and historical guidance consulted selectively, relative to `/home/samjin/.codex/`:

| File | SHA-256 |
| --- | --- |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `skills/software-design/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-design/references/security-and-trust-boundaries.md` | `ffc0093283ef93451eef87a628514089af872cd6656481ccbdffe6647880be54` |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Reading scope:** The request, `AGENTS.md`, package 1.13 review, D-143, relevant ratification records and profile 0.17 were read. All successor edits were examined and mechanically reconstructed from their change maps. Substantive review concentrated on D4 §§5.2, 9.6, 15, 16 and 24, with consequential passages in §§2–3, 8.2, 9.2–9.5, 10.3, 10.9, 12.3–12.7, 13 and 14.3–14.4; evidence S-7, S-9, ENC-1, V-9, W-18, X18, supporting release cases and affected inventory rows; core §§14.2–14.3 and Gate 0 in §16; annex R10–R12; and D2 §§3–4, 11–12 and selected context-cost passages.

**Parts not read:** Unchanged D4 and evidence sections were not comprehensively rereviewed. The predecessors were consumed for exact reconstruction and relevant comparisons, not independently reread in full. The D1 formulation, anonymous-review annex, other annex sections, product implementation, probe scripts and outputs, original owner conversations and native issues were not independently inspected. Earlier reviews beyond package 1.13 were not reread. The Appendix B recount does not constitute a fresh semantic review of all 629 rows. Historical memory supplied procedural orientation, not current semantic authority.

## 1. Serious Challenges first

**No new SERIOUS CHALLENGE to accepted D1, D2 or D3 authority is established within this scope.**

The operative cache requirement admits a coherent implementation. The new derived-key exception contradicts that requirement in D4; it does not demonstrate that the parent is unrealizable. The stronger KMS result-serving guarantee is also a D4 claim whose implementation contract remains incomplete.

**D4 specification 0.15, evidence specification 1.12 and profile 0.17 are all NO-PASS as Gate 0 deliverables.**

## 2. Findings by earliest owning domain

### Retained D3 deployment-instance blocker — Profile 0.17 remains incomplete

**Owners:** Profile §§3.5–3.6 and §6; core §16, Gate 0.  
**Status:** Blocking; retained from package 1.13.

Profile §3.5 still states:

> **OWNER** names the machine, its site, endpoints and failure domains; blocks Gate 0 and P-2, P-3, P-8, P-10

Profile §3.6 still states:

> the OpenBao deployment itself is still to be set up; blocks Gate 0 and P-8

The profile revisions change companion references and revision history, not these bindings.

**Counterexample trajectory:** Attempt the required node-loss restore and KMS-recovery feasibility checks. The profile supplies no concrete secondary machine, service endpoints or deployed OpenBao arrangement against which to perform them.

**Consequence:** The required bound recovery instance and its storage, KMS, backup and restore feasibility remain absent.

**Bounded repair:** Supply those instance bindings, establish the chosen OpenBao arrangement and complete the required feasibility evidence. D-139 already decides recovery-material custody. D-143 does not require host disk encryption.

### F-G0-87 — D4: Derived-key exemption contradicts the operative barrier-invalidation requirement

**Owners:** Core §14.2; profile §3.6; D4 §15; evidence §4.11 ENC-1(i) and Appendix B C-15-11.  
**Status:** Blocking D4 conformance defect introduced by the lifecycle repair.

The operative core §14.2 row is:

| Parameter | Rule |
| --- | --- |
| Plaintext and key caches | ≤ 60 s TTL plus barrier invalidation before any new release |

Profile §3.6 likewise requires:

> At most 60 s, with barrier invalidation before any new release (core §14.2)

D4 §15 instead says of index, segment and hub keys:

> They protect derived representations, which barriers handle by ancestry and regeneration (§13.2), so a barrier on a unit does not drop them, and per-unit erasure is unaffected by them.

ENC-1(i) explicitly requires that each derived key:

> is not dropped by the unit's barrier

**Counterexample trajectory:**

1. Cache an index key, hub key and segment key for representations involving unit U.
2. Correct or delete U and complete its barrier.
3. Invalidate the affected plaintext segment copy, eligibility and projections correctly.
4. Retain the unwrapped derived keys, as §15 and ENC-1(i) prescribe.
5. Release a subsequent response without invalidating those affected key-cache entries.

An implementation can satisfy the new D4 text and its oracle while violating the inherited key-cache requirement.

**Consequence:** Ancestry enforcement does not establish key-cache invalidation. The evidence currently rewards an exception that the operative parent and the profile do not grant.

**Bounded repair:** Invalidate affected unwrapped derived-key cache entries before any new release, alongside the other barrier actions. Retain the durable wrapped keys while surviving content needs them; cache eviction and key destruction are distinct operations. Revise ENC-1(i) and C-15-11 accordingly. If the intended product policy exempts these caches, obtain a D3 decision rather than installing that exemption in D4.

This repair does not require destroying a shared key or making surviving content unrecoverable. Annex R11 item 1’s rule remains:

> No key is destroyed while it protects surviving content; survivors are rewritten first (D-119).

### F-G0-88 — D4: Expiry from unwrap bounds cache use, but does not establish the stated result-serving deadline

**Owners:** D4 §9.6 A, §§13.1–13.2 and §24 R-14; evidence §4.11 ENC-1(e).  
**Status:** Blocking residual overclaim in the revocation contract.

The new cache rule materially repairs the original decryption-delay problem:

> **Every decrypted copy expires at most 60 s after the KMS unwrap of the key that decrypted it**

It also requires:

> a decryption that completes after its unwrap's deadline is discarded unused

However, §9.6 concludes:

> no segment result is served more than 60 s after the KMS revokes the key

That conclusion also needs a rule for results already computed from the segment.

D4 §13.2 identifies the actual release boundary:

> A release crosses the controlled boundary only when its **send owner** writes it (§2).

Its `committed → sending` transition checks whether the release right is fenced. The stated release checks concern current read eligibility and barrier epochs; no rule binds a result’s release deadline to the segment key’s unwrap deadline. The `release_right.deadline` field in §5.2 does not supply that missing relationship.

**Counterexample trajectory:**

1. At time 0, unwrap the segment key; its decrypted copy expires at time 60.
2. At time 1, the KMS revokes the key. No UPMS barrier is specified as a consequence.
3. At time 59.8, compute a similarity result from the still-valid cached segment.
4. Assemble and commit its response before time 60, then pause at `release.after_commit_before_send`.
5. At time 60, discard the key and vector copy correctly.
6. At time 61.2, resume and write the already assembled response. No barrier fenced its right, and the write itself completes within its one-second timeout.

No segment cache survives its deadline. Nevertheless, a result from it crosses the controlled boundary more than 60 seconds after revocation. The response need not retain the vector copy to exhibit this failure.

**Consequence:** The revised rule establishes a deadline for the decrypted cache copy, assuming the unwrap denotes the authorization event. It does not establish the stronger end-to-end result-serving guarantee. ENC-1(e)’s stalled-decryption trajectory does not exercise this later release interval.

**Bounded repair:** Either:

- Carry the relevant authorization deadline through result assembly and the existing release-right/send path, preventing writes after that deadline, including a send that would cross it; or
- Narrow the D4 claim and oracle explicitly to cache lifetime and subsequent segment use, without claiming a result-serving deadline.

If the stronger guarantee is retained, extend ENC-1(e) using the existing assembly and pre-send failpoints. Also distinguish decryption completing before the unwrap deadline from decryption completing after it: a completion at time 50 may be used until time 60; a completion after time 60 must be discarded.

Neither repair changes the parent’s independent barrier obligation.

### F-G0-89 — D4 evidence: Periodic unwrap logs and inventory equality still leave lifecycle duties undiscriminated

**Owners:** Evidence §4.11 ENC-1(g), (i), (j); §4.8 X18; Appendix B C-9.6-1a, C-15-11 and C-15-12; D4 §§5.2 and 15.  
**Status:** Blocking evidence-design gap; residual of F-G0-86 and incomplete coverage of the new lifecycle contract.

#### A. Periodic unwrap does not prove expiration of every cached key copy

ENC-1(i)’s lifetime oracle is:

> each derived key is unwrapped anew at least every 60 s (KMS log)

D4 §15 requires the keys to be:

> cached unwrapped for at most 60 s from their unwrap like data keys

**Counterexample trajectory:** Retain an index or hub key indefinitely while issuing a fresh unwrap every 30 seconds. Record every retained copy accurately in the inventory. The periodic KMS log, wrapping checks and inventory reconciliation all pass. S-7’s concrete key stimulus remains a worker job involving one unit; it does not explicitly observe expiration of the derived-key copies.

**Consequence:** The test demonstrates renewed authorization activity, not retirement of the earlier cached copies. C-9.6-1a and C-15-11 overstate their discrimination.

**Bounded repair:** Observe the actual derived-key cache owners and expiration of their copies for each key kind. Include repeated use, denied or disabled refresh, expiry, shutdown and the corrected barrier behavior. A mutant that performs periodic unwraps while retaining an old copy must fail.

#### B. C-15-12 names derived-key retirement without a corresponding state-transition oracle

D4 §15 newly specifies:

> A superseded version is `retired` once nothing uses it and is destroyed when the last backup holding what it protected rotates; a segment's key is destroyed likewise after its segment is retired.

C-15-12 claims coverage of:

> derived-key retirement and destruction after backup rotation

Its cases are ENC-1(g) and X18. ENC-1(g) reconciles membership. X18’s relevant trajectory is:

> delete, then rotate the last backup holding the unit; read the key inventory

Its state oracle is the unit-key transition `destroy_pending → destroyed`. It does not assert the new derived-key retirement sequence.

**Counterexample trajectory:** Implement unit-key destruction correctly, but leave every superseded index, hub and retired segment key permanently `live`. Keep their wrappers and copies accurately inventoried. Wrapping, searches, inventory equality and X18’s unit-key destruction can all pass.

**Consequence:** The new derived-key transition is mandatory but its claimed coverage lacks a discriminating stimulus and assertion. Inventory completeness does not prove lifecycle correctness.

**Bounded repair:** Extend the existing key case to exercise superseded derived versions and retired segments, assert their states before and after their last use and backup rotation, and retain a survivor/backup case that forbids premature destruction. Reconcile C-15-12 with those concrete trajectories. Clause-deletion mutation cannot replace the missing lifecycle stimulus.

## 3. Closure of F-G0-82 to F-G0-86

| Finding | Assessment against the bounded repair |
| --- | --- |
| **F-G0-82 — obsolete mandatory host enforcement** | **Closed at the documentary level.** R-1 now agrees with §16, the profile and D-143: UPMS enforces the allocation; host quota or dedicated-volume enforcement is optional. |
| **F-G0-83 — inventory cannot represent derived keys** | **Representation repaired.** `(key_id, key_version)`, `key_kind`, `subject_ref` and `wrapped_key` identify the required population without fabricated units. The added lifecycle treatment is not fully acceptable: F-G0-87 contradicts the parent, and F-G0-89 identifies incomplete lifecycle evidence. |
| **F-G0-84 — independent TTLs fail the revocation inference** | **Original delayed-decryption/cache-lifetime trajectory repaired.** A copy completed at time 50 now expires by time 60, and a completion after its deadline is rejected. Full closure of the stronger result-serving claim is withheld under F-G0-88. |
| **F-G0-85 — W-18 has no ordinary ingestion headroom** | **Closed at the evidence-design level.** With 12 GiB allocated, reserve is 2.4 GiB and admission headroom from the prescribed 8 GiB starting size is 1.6 GiB. Concurrent growth can reach the reserve boundary. The separate 2 GiB run correctly tests immediate refusal. |
| **F-G0-86 — duty-specific discrimination gaps** | **Partly closed.** S-9 now captures write bytes from all PostgreSQL processes as well as the four UPMS processes, including failure paths. ENC-1(j)/V-9 now explicitly check wrapping for every key kind. Derived-key expiration remains insufficiently discriminated, and the barrier oracle is wrong: F-G0-87 and F-G0-89. |

These are documentary dispositions. No control or case was executed.

## 4. Inventory consistency and operative-parent assessment

**Identity and representation:** The extended inventory resolves the unit-only identity problem. Existing capture can create a `unit_data` entry associated with its unit. Derived entries can identify their scope or segment independently and retain distinct versions.

**Deletion and recovery:** D4 §12.6 continues to distinguish the unit data key, derived live surfaces and backups awaiting rotation. Sections 14.3–14.4 use complete inventory state at a recovery cut; their wording does not require the obsolete unit-only primary key. No additional contradiction with those passages was established in this bounded review.

**Survivor protection:** The §5.2 constraint now explicitly forbids destruction while protected surviving content or relevant backups remain. This is compatible with R11’s survivor rule. It does not justify retaining unwrapped cache entries through a barrier. F-G0-89 leaves the new retirement and destruction behavior inadequately tested.

**Retrieval semantics:** No change to D2’s pruning or exact-confirmation contract was found in these edits. D2 §3.3 still requires:

> a negated atom is **unknown**

D2 §4 item 3 still requires confirmation:

> by re-evaluating the atom on the canonical revision

Keyed-hash equality remains insufficient by itself to establish a final exact match.

**Resources and at-rest scope:** Core §14.3 permits product choices meeting its contracts, and D-143 makes application-level protection the default. The review does not reinstate mandatory disk encryption. D2 §§11–12 and core §14.2 still require complete peak-footprint accounting and warm/cold latency qualification; this package supplies no new measured evidence for them.

**Retained reporting qualification:** D4 §9.6 still describes the refresh estimate as “about 1.2 s of CPU”. Package 1.13 §5 records why the cited measurement supports elapsed decrypt-and-scan time rather than CPU time or an implemented refresh path. That qualification is unchanged. P-12 was not independently reinspected in this round.

## 5. Change fidelity and inventory recount

All reconstruction occurred in memory. Every “Was” passage occurred exactly once at its application step.

| Change map | Replacement pairs | Reconstruction |
| --- | ---: | --- |
| D4 0.14 → 0.15 | 8 | Exact successor bytes and SHA-256 |
| Evidence 1.11 → 1.12 | 9 | Exact successor bytes and SHA-256 |
| Profile 0.16 → 0.17 | 3 | Exact successor bytes and SHA-256 |

**No differences outside the disclosed change maps were found.** This establishes change-map fidelity, not consequential closure.

The Appendix B recount matches its declaration:

| Status | Rows |
| --- | ---: |
| Covered | 573 |
| Structural | 29 |
| Owner-blocked | 3 |
| Later-slice | 2 |
| Not-testable | 22 |
| **Total** | **629** |

No duplicate clause identifiers were found. C-15-12 accounts for the additional row.

**Arithmetic and identifier uniqueness pass. Semantic coverage remains blocked by F-G0-87 to F-G0-89.**

## 6. Authority and recorded-tension limits

The ratification records confirm core 6.25 with D2 1.11 as accepted-current, and D4 0.12 with evidence 1.9 as accepted. D-143 expressly changes no ratified text. This review neither promotes the submitted successors nor revokes the accepted predecessors.

The bounded recorded-tension inspection covered package 1.13’s findings and qualifications, D-143, the two relevant ratification records and the operative parent passages. Their recorded treatment of SC-P6-01, F625-01 and F621-01 is not independently redispositioned here. Native issues, original conversations and the complete historical finding ledger were not searched. No repository-wide absence of additional tensions is claimed.

No new D1 or D2 contradiction was established. The findings concern D4 conformance, the scope of a D4 security guarantee and evidence discrimination.

## 7. Deliverable decisions

| Deliverable | Decision |
| --- | --- |
| **D4 specification 0.15** | **NO-PASS as a Gate 0 bounded specification deliverable.** Remove or obtain upstream authority for the derived-key barrier exception, and reconcile the claimed KMS result-serving bound with the release boundary. |
| **Evidence specification 1.12** | **NO-PASS as a Gate 0 executable evidence specification.** Correct the barrier oracle, discriminate actual derived-key expiry and retirement, and cover delayed release if the stronger revocation guarantee is retained. |
| **Profile 0.17** | **NO-PASS as a Gate 0 bound profile.** Concrete secondary services, deployed KMS arrangements and required feasibility evidence remain absent. |
| **Change-map fidelity** | **PASS.** |
| **Inventory recount and identifier uniqueness** | **PASS for those mechanical properties only.** |
| **Gate 0 overall** | **Not passed.** |

These decisions distinguish specification adequacy from execution. The absence of product-test execution is not presented as the sole reason to reject a documentary specification; the identified contract and test-design defects independently prevent these deliverables from passing. Technical review supplies neither owner ratification nor implementation, security or performance qualification.

## 8. Questions for the owner

1. Which secondary machine, site, service endpoints and failure domains should the profile bind, including whether the recovery-log copy can occupy a third location?
2. What concrete OpenBao deployment will realize the already selected replication and recovery arrangement?
3. Should KMS revocation prohibit **all subsequent result writes** after 60 seconds, including already assembled responses, or is the intended additional guarantee limited to expiration and further use of decrypted segment copies? The specification and evidence must state the chosen boundary consistently.

The operative parent already requires barrier invalidation. Cache eviction can preserve durable shared keys and surviving content, so implementing that requirement does not require a new owner choice.

## 9. Execution, claim limits and persistence

**Executed:** Read-only document inspection and searches; `sha256sum` verification; read-only branch/HEAD identification; in-memory reconstruction of all three change maps; successor comparison; inventory counting and identifier checks.

**Not executed:** The probe, product code, tests, mutants, integration cases or performance workloads. No file was edited, created, renamed or deleted. No writing Git command was run. No subagents were used.

**Materiality basis:** Conformance to operative security contracts, confidentiality at the controlled release boundary, key identity and lifecycle, survivor protection, discriminating evidence and an identified recovery deployment.

The counterexamples are documentary trajectories, not observed implementation failures. This review prepares gate evidence but establishes no measured UPMS security, durability, retrieval-quality, latency or capacity result. One submitted successor package was assessed against its supplied predecessors; no executable variant was selected by this reviewer. Earlier author experimentation was not reconstructed.

This is the complete review record intended for `workplans/active/UPMS_Gate0_Specification_1_14_Independent_Review.md`. Persistence is performed by the caller. Revisit the decisions when the reviewed bytes or operative parents change, or when applicable implementation evidence addresses the counterexamples.

