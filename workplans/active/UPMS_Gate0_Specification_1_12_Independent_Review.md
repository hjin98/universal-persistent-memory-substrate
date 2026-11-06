# UPMS Gate 0 Specification Package 1.12 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this reviewing context.

**Date:** 6 November 2026, America/Chicago.

**Reviewer relationship:** I am the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.11, core 6.22 to 6.25 with D2 1.8 to 1.11, and the earlier reviews. This review is **not blind**. It is outside the author’s Claude family, but repeated review by the same reviewer retains common-mode and anchoring risks.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`; HEAD `37c6164c22c2a8ae52071c47af02717f8d03f7be`.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. Software-implementation and software-design review guidance was applied.

## File identities and reading limits

The request was read first. Its supplied hash and all 17 hashes in its §1 table were checked using `sha256sum --check` **before substantive review**. Every check passed. A final recheck of those 18 files also passed.

Paths in the following table are relative to `workplans/active/`, except the two explicit `probes/` paths.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_1_12.md` | `c0ab576a4d60245ba6390760a8dab937e24a6a7de97cf74b89b3597592085944` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_13.md` | `95c13bdc6ab59a66e5130f60089a8a446e68e8f127f6525d515893fbdce59f3c` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_13_Change_History.md` | `e399e050aab30d760199a9a765d7abd18d70717e5e3d579857f645695fe76ef5` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_10.md` | `0b2bcaaf7d800b36ecf9f55985e402436855ab6eb363da611fa977fdae281194` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_10_Change_History.md` | `9109ed5a3fdb50a2421f642b8814b7c8727eb0437cc1ef1a5865f992ad187ee8` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_15.md` | `1f12671a1031af3bc289a387c13be6fc3905e2541dbc881ff366d1eae05cc444` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_15_Change_History.md` | `aaf9aa7149f7c92f7fe54249d4bd773a24859c36a259f2505f8e4b1ceb7eb6e7` |
| `UPMS_Gate0_Probe_P12_App_Encryption_2026-11-06.md` | `4eda2e0670819dd96ff8aa2815d75af135efe0b92d8a202aec521d87a40f9a6c` |
| `probes/gate0/p12_app_encryption.py` | `dc3c3e7b1ee7f760f9e41ec59fb667185b12f00f13dcf0766aab455bf1c15f64` |
| `probes/gate0/results/p12.json` | `0d78b37a80f5b5294ebf5c3fbc305400dc83a1a551c7341fc0d116d4dfd42514` |
| `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md` | `b329b9949a02132220cf81e8bec82bfd49e50b8f14968684ec2b2c2484527e14` |
| `UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md` | `e6e792208ed0172e746f8980e58864549239e3e7d0c5426028c42b5d3ac82c61` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_12.md` | `65f480342b1ea0291b39c5766265e629827445b1b592b3dd3d353e082bb42076` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_9.md` | `5375384215d4372768463cc8620fa368805648723945df92e264243f2d1b1d72` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_14.md` | `8588af1099967035bc39528b89623b6459b530f6cd0112927911ee5fde998b86` |
| `UPMS_Gate0_Specification_1_11_Independent_Review.md` | `4119e54bcdc88f18fb252d0700dc8b5a3d094795cbdfb1ddcfe9e6dca11bb5a4` |
| `UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |

Additional repository sources read or searched:

| Repository-relative file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `ee71f4f4c4d4a18438d15f0631ec60fc39c0c5e7ff1aa4115c22c2d7e76f8723` |
| `workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `workplans/active/UPMS_Candidate_6_25_Independent_Review.md` | `9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f` |
| `workplans/README.md` | `62bb366559638bdd94e4565f771260ba9880c24cded91509b1f1699f8c091c4b` |
| `history/SEMANTIC_EVOLUTION.md` | `a6faeeddad09fe4fce6cab0bf8823897b0965ca9ae23ba0384a667ed47702f96` |

Procedural and historical guidance consulted, relative to `/home/samjin/.codex/`:

| File | SHA-256 |
| --- | --- |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `skills/software-design/references/security-and-trust-boundaries.md` | `ffc0093283ef93451eef87a628514089af872cd6656481ccbdffe6647880be54` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Reading scope:** All successor edits were examined against their predecessors and change maps. Parent reading concentrated on core §§14.2–14.3 and the affected durable-record protection text; D2 §§3–4, 11–12; D4 §§5.2, 9, 15–16 and consequential process, cache, release, purge and qualification passages. Evidence reading covered the changed cases and inventory rows, their referenced existing cases, and affected principles and integration checks. P-12’s script, output and record were read directly.

**Parts not read:** The unchanged documents were not reread cover to cover. The D1 formulation and retained annexes were not independently reopened. Earlier reviews other than package 1.11 and targeted passages of the 6.25 review were not reread. The original owner conversations, P-7 environment and raw measurements, other probe scripts/results, native issues and product implementation were not inspected. Procedural guidance was read selectively. No claim of exhaustive historical or implementation review follows.

## 1. Serious Challenges first

**No new Serious Challenge to accepted D1, D2 or D3 authority is established by this review.** The identified failures can be repaired in the D4 specification and evidence without weakening their parents.

D-143’s application-level default and optional disk encryption are compatible with core §14.3’s delegation. The swap residual is explicitly stated in the D-143 record and profile; this review does **not** reinstate mandatory host disk or swap encryption.

**The submitted package is nevertheless NO-PASS:** the crash-dump protection does not explicitly cover all UPMS processes handling plaintext, the new plaintext-cache lifecycle needs reconciliation with the operative 60-second limit, and the evidence still contains a mandatory host-storage requirement D-143 removed.

## 2. Findings by earliest owning domain

### Retained D3 deployment-instance blocker — Profile 0.15 is still not a bound Gate 0 instance

**Owner:** Profile §§3.5–3.6 and §6; core Gate 0 requirements.  
**Status:** Blocking; retained.

D-139 now specifies custody of recovery material, D-141 selects MCP-only capture, and D-143 removes the encrypted-volume prerequisite. Those decisions resolve their respective choices.

They do not identify the secondary machine, site, endpoints and failure domains. Profile §3.5 still marks those bindings **OWNER**, and §3.6 states that the OpenBao deployment remains to be set up. P-2, P-3, P-8 and P-10 remain unrun.

**Counterexample trajectory:** Attempt primary-node-loss recovery using the current profile. No concrete secondary endpoint is bound from which to promote the database and recover payloads and KMS state.

**Consequence:** The profile cannot establish the required durability, recovery and KMS feasibility for an identified instance. D-143 does not close this retained blocker.

**Bounded repair:** Supply the missing instance bindings, complete the remaining feasibility evidence, and submit the frozen resulting profile and evidence for review. An encrypted host volume is not part of this repair.

### F-G0-77 — D4: Crash-dump protection omits the plaintext-handling send owners

**Owner:** D4 §§3.1, 9.6 and 13.1; evidence §4.11 ENC-1(f) and Appendix B C-9.6-9.  
**Status:** Blocking.

D4 §9.6 states:

> `upmsd` and its workers run with crash dumps disabled (`RLIMIT_CORE` = 0).

But D4 §3.1 defines four UPMS processes and says:

> All four are one codebase and one trust boundary on the owner's host

Those four include `upms-mcp` and `upms`. Under §§2 and 13.1, they receive plaintext responses as send owners. The D-143 record §2 says:

> UPMS disables its own crash dumps

The new concrete rule names only the daemon and workers. Appendix B C-9.6-9 repeats that narrower process set.

**Counterexample trajectory:**

1. Start `upmsd` and its workers with dumps disabled.
2. Leave `upms-mcp` or `upms` dump-enabled.
3. Deliver a decrypted fixture excerpt to that process.
4. Crash it while the excerpt is resident.

On a dump-producing host configuration, a UPMS front end can leave readable memory content on unencrypted storage. No change to an external client is needed for this trajectory: the omitted process belongs to UPMS itself.

**Consequence:** The submitted protection does not close D-143’s application-owned crash-dump surface. General no-plaintext wording does not reconcile the narrower explicit process rule and inventory row.

**Bounded repair:** Apply the dump prohibition to every UPMS process that can hold protected plaintext or keys, including both send owners, before sensitive material reaches it. Align ENC-1(f) and C-9.6-9 with that complete process set and give each omitted-process mutant a discriminating check. Keep external client dumps and the accepted host swap residual separately identified.

### F-G0-78 — D4: The new decrypted-segment cache has an incomplete lifetime contract

**Owner:** D4 §9.6; profile resource binding; evidence ENC-1(e) and C-9.6-5.  
**Status:** Blocking specification ambiguity and evidence gap.

The operative core §14.2 row is:

| Parameter | Rule |
| --- | --- |
| Plaintext and key caches | ≤ 60 s TTL plus barrier invalidation before any new release |

D4 §9.6’s new A cache says:

> The cache is dropped at shutdown and, for a segment, at any barrier affecting it.

Its process-memory bullet separately says:

> Unwrapped keys live at most 60 s; decrypted segments live in the cache above.

Neither passage states the plaintext TTL. ENC-1(e) exercises cache states and a barrier, but not expiry; C-9.6-5 inventories shutdown and barrier eviction without the TTL.

The parent still governs, and profile §2 says its family constraints apply unchanged. Therefore indefinite segment retention is **not authorized**. The defect is an incomplete concretization of that inherited constraint, not proof that the parent has been relaxed.

**Counterexample trajectory:** Fill the decrypted cache, expire all unwrapped keys at 60 seconds, retain decrypted vectors beyond 60 seconds without a barrier, and later reuse them. That behavior follows the locally described shutdown/barrier lifecycle and passes ENC-1(e)’s stated observations, while violating the operative plaintext-cache row.

**Consequence:** The package leaves a material security lifecycle under-specified and does not discriminate the plausible wrong interpretation. It also leaves P-12’s cache rationale unreconciled with periodic plaintext expiry.

**Bounded repair:** Explicitly apply the parent’s maximum plaintext TTL to the new cache, defining expiry so repeated access cannot retain the same plaintext indefinitely. Test expiry independently of key expiry, barrier invalidation and shutdown. Reassess latency with that lifecycle in force. Any proposal to retain plaintext longer belongs to D3; D-143 did not authorize it.

### F-G0-79 — D4 evidence: W-18 and N-18 still require the host mechanism D-143 removed

**Owner:** Evidence §4.10 W-18 and Appendix B N-18.  
**Status:** Blocking contradiction.

D4 §16 now says:

> `upmsd` enforces the allocation itself against the measured size of its data directory

and makes a host quota or dedicated volume optional.

Evidence W-18 still specifies:

> Allocation enforced as a filesystem quota or dedicated volume

Its method is:

> Inspect mount or quota configuration of the data directory.

Its named mutant is:

> plain directory

Appendix B N-18 retains the same old obligation. These passages were not repaired by the changed V-37 or added C-16-3a.

**Counterexample trajectory:** Implement correct daemon enforcement on an ordinary directory with neither host quota nor dedicated volume. The deployment is allowed by D-143 and the new D4 §16, but W-18 classifies it as its known-broken mutant.

**Consequence:** The evidence specification rejects a conforming deployment and retains an obsolete mandatory host requirement. Because every contract case must pass, the new allocation case cannot compensate.

**Bounded repair:** Replace W-18 and N-18 with the daemon-owned allocation obligation, align their status and references, and test actual measured-directory enforcement without a host quota. Include concurrent capture and serving-plane growth so a static free-space threshold alone cannot substitute for enforcement.

### F-G0-80 — D4 evidence: S-9 and ENC-1 do not discriminate all newly inventoried duties

**Owner:** Evidence §3 S-9, §4.11 ENC-1 and Appendix B’s new encryption rows.  
**Status:** Blocking evidence-design gaps.

The additions are useful, but several claimed duties lack a corresponding observation.

| Duty | Counterexample that can escape the stated observations | Consequence and bounded repair |
| --- | --- | --- |
| No plaintext in temporary storage | An index build writes plaintext to a temporary file and removes it before S-9’s scan **after** the workload. | The final scan can pass despite a plaintext-at-rest interval. Observe writes or pause/crash the actual staging and merge paths while temporary artifacts exist. Cover error paths as well as successful completion. |
| Bounded decrypted cache and shutdown disposal | Use an unbounded cache; run the three prescribed cache states and barrier eviction correctly. Never exceed the intended capacity or exercise shutdown. | ENC-1(e) can pass without establishing either obligation bundled into C-9.6-5. Add capacity-pressure and shutdown observations, plus the TTL case in F-G0-78. |
| Inventory of index, segment and hub keys | Create and use those keys correctly but omit them from the inventory. Keep the existing per-unit data-key inventory correct. | ENC-1 does not inspect the new key inventory, while X18’s existing trajectory concerns unit keys. C-15-11’s reference does not establish the added key classes. Enumerate and reconcile actual derived-key copies, versions and recovery dependencies against the inventory. |
| E2 keyed lookup and protected display | Keep E1 correct; break E2 lookup or display reconstruction while storing only hashes/ciphertext. | ENC-1(a) explicitly stimulates keyed E1 searches; S-9 checks stored plaintext, not E2 lookup/display correctness. Add structural-route witnesses for the affected E2 value kinds and compare final results with the recorded canonical interpretations. |

For example, C-9.6-1 combines per-scope key identity, versioning, wrapping, TTL and unavailable-route behavior but cites only ENC-1(c)’s KMS outage. That trajectory does not by itself establish every bundled duty.

Existing generic cases remain relevant, including S-7, V-9, KMS-1 and the exact-route reference matcher. They should be explicitly extended to the new key and cache owners where applicable. Listing a case or requiring a clause-deletion mutant cannot supply a missing stimulus and observation.

**Bounded repair:** Extend the existing cases at the real storage, key, cache and query owners; separate materially distinct assertions in the inventory. Reconcile C-9.6-1 through C-9.6-9 and C-15-11 against those concrete trajectories before restoring the coverage claim.

### F-G0-81 — P-12 evidence reporting: “no variants” and the latency threshold exceed the recorded experiment

**Owner:** P-12 record, script and output; D4 §9.6’s use of P-12.  
**Status:** Reporting correction required; not independently a rejection of the encryption approach.

The record’s limits state:

> **Variants:** none; a single run.

The script evaluates four scan configurations: two population sizes multiplied by float32 and int8 representations. Each scan and decrypt-and-scan timing is repeated three times and reported as a median. The record then rejects int8 on observed scan performance.

That is one reported script invocation containing multiple configurations and repeated timings, including a representation choice informed by those results.

The record also says per-query decryption exceeds the warm target:

> above about 400,000 vectors

The supplied output measures 100,000 and 1,000,000 vectors. It contains no measurement at 400,000, no p95, and insufficient points to establish that crossover.

**Counterexample trajectory:** Treat the interpolated crossover as a measured boundary and the retained float32 configuration as the result of a no-variant experiment. An implementation or planning decision then relies on stronger provenance and latency evidence than the artifact contains.

**Consequence:** The qualitative development evidence is usable, but its selection disclosure and threshold claim are inaccurate.

**Bounded repair:** State the tested configurations, repetitions, median reporting and float32 selection. Label any crossover interpolation as an estimate, or remove it. Record that thread count was requested rather than verified: the script sets `OMP_NUM_THREADS` after importing NumPy and does not inspect the active numerical backend or thread pool.

## 3. Operative-parent assessment

### Keyed pruning and exactness

The keyed-term construction has a sound **conditional** pruning argument. If every indexed token and query atom use the same scope key version, analyzer version, representation and encoding, equality before hashing implies equality after hashing. Collisions introduce additional possible membership, not absent true membership.

D2 §3.3 also requires:

> a negated atom is **unknown**

and says a phrase is:

> matched exactly afterwards (§4)

D2 §4 item 3 requires confirmation:

> by re-evaluating the atom on the canonical revision

Those rules remain operative. Hash equality is not sufficient evidence for a final exact match, particularly under the deliberately shortened collision fixture. Canonical confirmation preserves literal, phrase and structural exactness.

I found no inherent incompatibility between keyed terms and these parent rules. Their realization still requires:

- per-scope keying for every searched scope;
- preservation of §9.1’s multilingual analyses and `und` union;
- preservation of original/rendering distinctions and positional phrase semantics;
- collision handling that loses no postings or true candidates;
- explicit association of segments and query probes with the applicable index-key version during rotation.

D4 §9.3’s analyzer-version and incompatible-summary rules remain applicable. Index-key version must not be confused with analyzer version. ENC-1(d)’s rotation case should exercise an overlapping rebuild, a newly compiled query, an older in-flight plan and an unavailable old key, rather than checking only a completed rebuild.

**Assessment:** The method is viable without a D2 change. This review does not establish an executed no-false-negative result.

### At-rest coverage and leakage

The changes correctly target the previously plaintext serving plane: E1 terms, E2 values, vectors, hubs, renderings and stored plans. Canonical protected fields retain their per-unit encryption. Backups retain the existing encryption obligation.

The global prohibition reaches WAL, staging, temporary files, caches and logs. Its complete realization is not established by a successful post-workload string scan; F-G0-77 and F-G0-80 identify surviving counterexamples.

The stated frequency, equality, position-related and timing leakage is material. The sentence:

> Per-scope keys prevent linking these across scopes.

should be narrowed to preventing **direct keyed-value equality comparisons** across scopes. The stated frequency leakage and auxiliary knowledge can still support inferred correlations. Likewise, “Plaintext is never revealed” should clearly describe the absence of readable stored content, not promise that leakage can never support a correct guess. These wording corrections do not require abandoning keyed indexing.

The unencrypted-swap residual is stated consistently with the D-143 record. No blocker here is based on requiring host-wide changes.

### Latency, memory and barriers

Core §14.2 retains:

> p95 ≤ 500 ms warm, ≤ 2 s cold, excluding remote inference and source fetch; both reported

D2 §12 retains those pilot targets. D2 §11 also requires peak footprint to include rebuild and concurrent maintenance outputs, not merely a steady-state vector array.

Four GiB holds approximately 2.8 million raw 384-dimensional float32 vectors; D4’s “about 2.7 million” is a reasonable planning approximation allowing some overhead. It is not a complete peak-memory allowance. Decryption buffers, scan workspace, query processing, concurrent operations and maintenance also matter.

Barrier-driven cache eviction is specified and tested in outline. The new segment-cache TTL, complete key handling and races with eviction require the repairs above.

**Assessment:** No impossibility of the parent targets is established. No full-envelope latency, peak-memory or barrier-feasibility result is established either. Merely reporting on-demand decryption time does not waive those targets.

## 4. P-12 assessment

**Decision: PARTIAL SUPPORT for a development cost probe; insufficient for security or end-to-end feasibility qualification.**

The supplied output records:

| Observation | Supported reading |
| --- | --- |
| HMAC throughput: 728,620 tokens/s | Synthetic token hashing has a measured cost on the reported run. |
| One million float32 vectors: 41.4 ms resident scan | A resident synthetic flat scan was fast in this microbenchmark. |
| One million float32 vectors: 1,175.4 ms decrypt-and-scan | Whole-buffer decryption materially increased that measured median. |
| Int8 scan slower in this implementation | Float32 was reasonably retained for this development experiment; this is not a general comparison of optimized representations. |

The script measures ciphertext already resident in memory. It does not exercise the UPMS segment store, KMS, authorization, canonical confirmation, release commit, concurrent requests or actual cache replacement. The output contains rounded medians rather than latency distributions or peak-memory observations.

The one-million-vector decrypt-and-scan median exceeds the **warm** 500 ms target, but is below the **cold** 2 s target before adding other components. Consequently, P-12 motivates cache reuse; it does not prove that every cache miss fails the parent contract or establish a universal cache requirement.

D4 may cite approximately 1.2 seconds per million vectors as a **synthetic measured planning observation**, with these limits. It cannot use that figure as a qualified scaling law. Feasibility must be assessed with the operative plaintext TTL and the bound workload.

The available record reports one invocation. Earlier author experiments and selection history were not reconstructed.

## 5. Change fidelity and inventory recount

All reconstruction occurred in memory. Every “Was” passage occurred exactly once at its application step.

| Change map | Replacement pairs | Result |
| --- | ---: | --- |
| D4 0.12 → 0.13 | 12 | Exact successor bytes and SHA-256 |
| Evidence 1.9 → 1.10 | 8 | Exact successor bytes and SHA-256 |
| Profile 0.14 → 0.15 | 7 | Exact successor bytes and SHA-256 |

**No undisclosed successor differences were found relative to those maps.** The obsolete W-18/N-18 text is an omitted consequential repair, not an undisclosed edit.

The Appendix B recount matches:

| Status | Rows |
| --- | ---: |
| Covered | 567 |
| Structural | 30 |
| Owner-blocked | 3 |
| Later-slice | 2 |
| Not-testable | 22 |
| **Total** | **624** |

No duplicate clause identifiers were found.

**Arithmetic and identifier consistency pass. Semantic coverage does not:** N-18 inventories an obsolete duty, while several added rows overstate what their referenced trajectories establish.

## 6. Recorded tensions and authority limits

The local tension search covered the bound decision and ratification records, package 1.11’s review, targeted 6.25 review passages, and relevant workplan-index and semantic-history entries, including predecessor authority references. Native issues and original conversations were not accessed. This is a bounded search, not a repository-wide absence claim.

| Recorded matter | Entries relevant to this review |
| --- | --- |
| D4 0.12 / evidence 1.9 acceptance | The owner ratification binds their exact hashes. They remain accepted until a successor is ratified; D-143 explicitly says it changes no ratified text. |
| F-G0-74 to F-G0-76, asserted by Codex AI | Package 1.11 records documentary closure. This package does not alter those repairs; they were not re-executed. |
| SC-P6-01, raised by Claude AI and sustained by Codex AI | The 6.25 review records a proposed design answer; the later owner ratification records the accepted-current answer while retaining operational closure. |
| F625-01, asserted by Codex AI | D-135 records nonblocking editorial debt. Encryption does not resolve or reopen that unit-cell issue. |
| F621-01 | The ratification and predecessor review retain it as open and nonblocking. No new disposition is assigned here. |
| D-143 | The owner-selected direction removes mandatory disk encryption. Its author-stated consequences require review and do not independently ratify the successor implementation contracts. |

Historical memory was used only for review-method orientation. Current authority and the findings above were checked against the repository sources.

## 7. Deliverable decisions

| Deliverable | Decision |
| --- | --- |
| **D4 specification 0.13** | **NO-PASS as a Gate 0 bounded specification deliverable.** Close the application-owned crash-dump surface and reconcile the new plaintext-cache lifecycle with core §14.2. |
| **Evidence specification 1.10** | **NO-PASS as a Gate 0 executable evidence specification.** Remove the W-18/N-18 contradiction and repair the identified process, cache, temporary-storage, key-inventory and E2 discrimination gaps. |
| **Profile 0.15** | **NO-PASS as a Gate 0 bound profile.** Its D-143 direction is faithful, including optional host encryption and the stated swap residual; required instance bindings and feasibility evidence remain absent. |
| **P-12** | **Partial development evidence only.** Correct selection disclosure and unsupported threshold wording; no qualification is established. |
| **Change-map fidelity** | **PASS.** |
| **Inventory arithmetic and identifier uniqueness** | **PASS for those mechanical properties only.** |
| **Gate 0 overall** | **Not passed.** |

These decisions do not reverse the owner’s ratification of D4 0.12 and evidence 1.9. They reject promotion of the submitted successors until the bounded repairs are reviewed.

## 8. Questions for the owner

1. Will the revision retain the operative 60-second plaintext-cache TTL explicitly? Any longer lifetime needs a separately reviewed D3 decision.
2. What secondary machine, site, service endpoints and shared failure domains should the profile bind?
3. What concrete OpenBao deployment and recovery arrangement will support the remaining KMS and recovery probes?
4. Will the corrected package include an encryption-aware feasibility check with cache expiry, on-demand decryption, concurrent maintenance and the actual pilot workload, before claiming those resource targets are achievable?

D-143 already answers the disk-encryption choice. D-139 and D-141 already answer recovery-material custody and initial capture mode; those choices need not be asked again.

## 9. Execution, claim limits and persistence

**Executed:** Read-only document inspection, `sha256sum` verification, read-only Git identity/status commands, targeted searches, complete in-memory change-map reconstruction and inventory counting.

**Not executed:** The probe, product code, tests, mutants, integration cases or performance workloads. No file was edited, created, renamed or deleted, and no writing Git command was run.

**Materiality basis:** Preservation of confidentiality on UPMS-owned surfaces, exact retrieval and pruning semantics, operative cache limits, discriminating evidence, and a concretely bound deployment.

The counterexamples are documentary trajectories through plausible concretizations, not observed product failures. This review prepares gate evidence but establishes no measured UPMS security, retrieval quality, durability, latency or capacity result. One successor package was reviewed against its supplied predecessors; no executable variant was selected by this reviewer.

This final message is the complete review record for `workplans/active/UPMS_Gate0_Specification_1_12_Independent_Review.md`. The caller performs persistence. Revisit the decisions when the reviewed bytes or operative parents change, or when implementation evidence resolves or exposes a counterexample.

