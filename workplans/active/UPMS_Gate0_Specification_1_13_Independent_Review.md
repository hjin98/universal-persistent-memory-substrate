# UPMS Gate 0 Specification Package 1.13 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this reviewing context.

**Date:** 6 November 2026, America/Chicago.

**Reviewer relationship:** I am the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.12, of core 6.22 to 6.25 with D2 1.8 to 1.11, and the earlier reviews. This review is **not blind**. It is outside the author’s Claude family, but retains common-mode and anchoring risks from repeated review.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`; HEAD `a1e8d3c40f1adb3c8e84b20b18facfc58be11500`.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. Software-implementation and software-design review guidance was applied.

## File identities and reading limits

The request was read first. Its supplied hash and every hash in its §1 table were checked with `sha256sum` before substantive review. All **17 checks passed**. A final `sha256sum --check` verification also passed.

Except where another path is explicit, filenames below are relative to `workplans/active/`.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_1_13.md` | `6d8c12572b8e58f725a4cf68837c7abdd671b5acfba1fad7b544c95ef6bfffc8` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_14.md` | `7ac66fb82f7ab08542ec20ba6d1086a6d51b4a9d0b1ef6738ec17da619e83483` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_14_Change_History.md` | `ad00eb99630b09d59dd0d85129e05e6c9cdd3b98448cb0637fe07f4bf1bceedd` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_11.md` | `fa898f0acbe7fd50b90368410a4554c7b799a8f6e382decd560a0212ef319383` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_11_Change_History.md` | `ad4e2ebb70a59a02699528dd9e2d58afbc0fedf5231746ac8bddd445517bcaab` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_16.md` | `9d5667bb4cf14f022e0ab657af841446192863ffbed98e8d83147ae52359938a` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_16_Change_History.md` | `6dc529e24210c7e891f62017bb838864ac0c96fbf180e8ddbcae9640e339e524` |
| `UPMS_Gate0_Probe_P12_App_Encryption_2026-11-06_Revision_2.md` | `d31fa83fc9c8f5be45816b1a48c5b0e8550402ecc38491290de796f1bb020c81` |
| `UPMS_Gate0_Probe_P12_App_Encryption_2026-11-06_Revision_2_Change_History.md` | `fc4d0e1de17c0d14b34f271a16702fdab396d92586dfd8ab5971cddc93519a4e` |
| `UPMS_Gate0_Specification_1_12_Independent_Review.md` | `c616a62d8d387e4b51a6dbd0ee232ab79842959bc67bccaacfedd4689e30acd4` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_13.md` | `95c13bdc6ab59a66e5130f60089a8a446e68e8f127f6525d515893fbdce59f3c` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_10.md` | `0b2bcaaf7d800b36ecf9f55985e402436855ab6eb363da611fa977fdae281194` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_15.md` | `1f12671a1031af3bc289a387c13be6fc3905e2541dbc881ff366d1eae05cc444` |
| `UPMS_Gate0_Probe_P12_App_Encryption_2026-11-06.md` | `4eda2e0670819dd96ff8aa2815d75af135efe0b92d8a202aec521d87a40f9a6c` |
| `UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md` | `b329b9949a02132220cf81e8bec82bfd49e50b8f14968684ec2b2c2484527e14` |
| `UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |

Additional repository files read or searched:

| Repository-relative file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `ee71f4f4c4d4a18438d15f0631ec60fc39c0c5e7ff1aa4115c22c2d7e76f8723` |
| `probes/gate0/p12_app_encryption.py` | `dc3c3e7b1ee7f760f9e41ec59fb667185b12f00f13dcf0766aab455bf1c15f64` |
| `probes/gate0/results/p12.json` | `0d78b37a80f5b5294ebf5c3fbc305400dc83a1a551c7341fc0d116d4dfd42514` |
| `workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `workplans/active/UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md` | `e6e792208ed0172e746f8980e58864549239e3e7d0c5426028c42b5d3ac82c61` |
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

**Reading scope:** The four change maps and all successor edits were examined, with mechanical reconstruction against the predecessors. Substantive reading concentrated on the package 1.12 findings; D4 §§3.1, 9.6, 15, 16 and 24; consequential inventory, storage and cache passages; S-9, W-18, ENC-1 and their supporting cases and inventory rows; the profile’s retained blockers; core §§3, 14.2, 14.3 and Gate 0 in §16; and D2 §§3–4, 11–12. P-12’s script and supplied output were inspected without execution.

**Locator correction:** The brief names core “§3.1”. Core 6.25 has **§3, “Architecture at a Glance”**, without a §3.1 subsection. I read §3 and used D4 §3.1 for the four-process definition.

**Parts not read:** Unchanged candidate and parent sections were not reread comprehensively. The D1 formulation, retained annexes, product implementation, other probe scripts/results, original owner conversations and native issues were not independently inspected. Earlier reviews were limited to package 1.12 and targeted 6.25 passages. Procedural guidance was consulted selectively. Historical memory supplied review-method orientation, not current semantic authority.

## 1. Serious Challenges first

**No new SERIOUS CHALLENGE to accepted D1, D2 or D3 authority is established within this review’s scope.**

The parent’s cache row permits a coherent D4 realization. Application-level encryption and daemon-owned allocation remain compatible with the operative parent and D-143 direction. The remaining defects belong to the D4 specification and evidence, alongside the retained incomplete deployment instance.

**The submitted D4 specification, evidence specification and profile are all NO-PASS as Gate 0 deliverables.** The revisions make substantial repairs, but do not establish complete closure.

## 2. Findings by earliest owning domain

### Retained D3 deployment-instance blocker — Profile 0.16 remains incomplete

**Owners:** Profile §§3.5–3.6 and §6; core §16, Gate 0.  
**Status:** Blocking; retained from package 1.12.

Profile §3.5 still requires:

> **OWNER** names the machine, its site, endpoints and failure domains; blocks Gate 0 and P-2, P-3, P-8, P-10

Profile §3.6 says:

> the OpenBao deployment itself is still to be set up; blocks Gate 0 and P-8

The 0.15 → 0.16 edits change companion references, not these facts.

**Counterexample trajectory:** Attempt primary-node-loss recovery against this profile. No concrete secondary machine, service endpoints or deployed KMS recovery arrangement is bound from which to perform the promised recovery.

**Consequence:** The required instance-specific storage, KMS, backup, restore and off-site feasibility remains unestablished.

**Bounded repair:** Bind the missing machine, site, endpoints and failure domains; establish the chosen OpenBao arrangement; complete and review the remaining Gate 0 feasibility evidence. D-139 already decides recovery-material custody. D-143 removes mandatory host encryption; this repair does not reinstate it.

### F-G0-82 — D4: R-1 retains the mandatory host enforcement removed elsewhere

**Owners:** D4 §§16 and 24 R-1; profile §2.  
**Status:** Blocking internal contradiction.

D4 §16 permits:

> a host quota or dedicated volume may add enforcement where the host provides one

But §24 R-1 still describes allocated capacity as:

> enforced as a quota or dedicated volume

Profile §2 instead specifies enforcement by `upmsd` against its data directory’s measured size.

**Counterexample trajectory:** Deploy correct daemon-owned allocation enforcement on an ordinary directory without a host quota or dedicated volume. D4 §16 and the profile admit it; R-1 retains a conflicting enforcement condition.

**Consequence:** Removing the obsolete W-18/N-18 wording did not reconcile the complete affected specification. The package still supplies competing answers to the host-enforcement question.

**Bounded repair:** Revise R-1 to agree with §16, the profile and D-143. Keep the allocated-capacity interpretation and host-free-space monitoring, while making host quota or dedicated-volume enforcement optional. Reconcile references to this reading.

### F-G0-83 — D4: The key-inventory schema cannot express the newly required key population

**Owners:** D4 §§2, 5.2 and 15; evidence ENC-1(g), C-15-11.  
**Status:** Blocking specification gap exposed by the new inventory reconciliation.

D4 §15 requires:

> Index, segment and hub keys (§9.6) are per scope or per segment, are wrapped and cached like data keys, and are listed in the key inventory

Yet §5.2 defines `key_inventory` with primary key `unit_id`, fields `wrapped_dek`, `scope_key_ref`, `copies[]` and `state`. Section 2 defines a unit as an event revision or derived-content object revision.

No schema extension identifies a scope index key, scope hub key, segment key or their separate versions as inventory subjects.

**Counterexample trajectory:**

1. One scope has multiple units, two index-key versions during rotation, a hub key and several segment keys.
2. Populate the specified unit-key rows faithfully.
3. Attempt ENC-1(g)’s enumeration and reconciliation of every derived key version and copy.
4. Representing those additional subjects requires an unspecified identity extension, fabricated unit identities, or another inventory representation.

**Consequence:** The new test demands a population whose canonical representation remains undefined. Different implementations can invent incompatible identities and lifecycle associations, especially where scope- or segment-level keys coexist with unit deletion.

**Bounded repair:** Extend the existing authoritative inventory contract to identify each supported key kind and exact key/version independently, while preserving its association with units, scopes or segments and its recoverable copies. Define how derived-key lifecycle differs from unit-key destruction. Align ENC-1(g), V-9 and the inventory rows with that representation. An additional parallel registry is unnecessary.

### F-G0-84 — D4: Per-copy TTL does not establish the claimed 60-second KMS-revocation bound

**Owners:** D4 §9.6 A, §24 R-14; evidence ENC-1(e).  
**Status:** Blocking overclaim in the revised lifecycle contract.

The operative core §14.2 row is:

| Parameter | Rule |
| --- | --- |
| Plaintext and key caches | ≤ 60 s TTL plus barrier invalidation before any new release |

D4 now correctly states:

> **Every decrypted copy expires at most 60 s after it was decrypted**

It also requires fresh KMS unwrapping before renewed decryption, then concludes:

> so the cache never outlives the KMS's authorization by more than 60 s

That conclusion needs an additional timing relation. Separate 60-second key and plaintext lifetimes do not establish it.

**Counterexample trajectory:**

1. At time 0, a background refresh successfully unwraps a segment key.
2. At time 1, KMS authorization is revoked.
3. A stall delays decryption completion until time 50, while the unwrapped key is still within its own lifetime.
4. The key is discarded by time 60.
5. The new plaintext copy expires at time 110, within 60 seconds of decryption.
6. A query at time 70 uses that copy.

The fresh unwrap, key TTL and decrypted-copy TTL can all hold, but the stated revocation bound and ENC-1(e)’s “no result from that segment after 60 s” do not.

**Consequence:** The revision closes indefinite access-based retention, but overstates what the proposed timing rules imply about KMS revocation.

**Bounded repair:** Either constrain the plaintext deadline by the authorization event as well as the decryption event, or otherwise define and enforce a timing rule that actually establishes the claimed bound. Discard delayed refresh results whose authorization deadline has passed. Add a stalled unwrap/decryption/installation trajectory to ENC-1(e). Preserve barrier invalidation independently.

**R-14 assessment:** Genuine fresh unwrapping and fresh decryption can start a new copy lifetime without changing D3. The parent does not explicitly prohibit continuous availability through successive compliant copies. Resetting the age of an existing copy would fail the stated rule. R-14’s assertion about the row’s purpose is an interpretation, not operative parent text, and does not prove its stronger revocation claim.

### F-G0-85 — D4 evidence: W-18’s 2 GiB allocation leaves no ordinary ingestion headroom

**Owners:** Evidence §4.10 W-18 and Appendix B N-18; D4 §16.  
**Status:** Blocking evidence-design defect.

W-18 now uses:

> an allocation of 2 GiB

and requires concurrent captures, indexing, embedding and purge rewrites to grow the directory through the admission boundary.

D4 §16 requires:

> reserve max(2 GiB, 20% of allocated capacity)

For a 2 GiB allocation, the required reserve is the entire allocation. Once the directory contains data, free allocated space is already below the reserve.

**Counterexample trajectory:** Start a conforming implementation with a nonempty data directory and the prescribed 2 GiB allocation. It immediately refuses nonessential ingestion. The intended concurrent capture/index/embedding growth trajectory cannot occur. Treating immediate refusal as success would not establish enforcement under concurrent growth.

**Consequence:** The repaired case either rejects conforming behavior or becomes vacuous for the mechanism it claims to exercise. V-37’s useful static reserve checks do not provide the missing concurrent-growth trajectory.

**Bounded repair:** Use an allocation larger than its reserve, start below the admission boundary, and drive controlled concurrent growth toward it. Assert that nonessential work stops at the reserve boundary, admitted concurrent work is accounted for, and restrictive work continues. Retain separate V-37 cases for both branches of the reserve formula. A tiny allocation may remain as an immediate-refusal case.

### F-G0-86 — D4 evidence: The added cases still leave identifiable duty-specific gaps

**Owners:** Evidence §3 S-9, §4.11 ENC-1, S-7, V-9 and Appendix B.  
**Status:** Blocking residual of F-G0-80.

| Duty | Counterexample trajectory | Consequence and bounded repair |
| --- | --- | --- |
| Derived-key cache lifetime and invalidation | Keep unit-key TTL and barrier eviction correct; keep decrypted A-copy expiry correct; retain an index or hub key indefinitely. ENC-1(e) exercises embedding-cache behavior, ENC-1(g) checks inventory membership, and S-7 can exercise its unit-key trajectory successfully. | C-9.6-1a and C-15-11 still overstate discrimination. Explicitly exercise index, segment and hub key expiration and applicable barrier invalidation, including repeated use. Extend existing S-7/KMS cases to those actual owners. |
| Derived-key wrapping | Enumerate every derived key and copy correctly while using the wrong wrapping relation for one derived key class. Inventory equality alone still passes ENC-1(g). | C-15-11 cites ENC-1(g) for wrapping, caching and inventory, although its assertion checks membership. V-9’s wrapping oracle is useful, but must be bound to the generalized inventory and explicitly exercised for the derived classes. |
| Transient plaintext written by the database | A faulty indexing path causes PostgreSQL to write a plaintext temporary artifact and remove it before the named build/publication stall. Final and stalled scans find nothing; the write tap covers the four UPMS processes, while the actual writer is PostgreSQL. | S-9’s added observations improve coverage but do not yet discriminate every inventoried storage duty. Observe writes at the actual store boundary, including database writers, or provide a discriminating observation of those transient artifacts. Cover failure cleanup as well as successful completion. |

The relevant S-9 addition is:

> trace every file write of the UPMS processes during the workload with an independent file-write tap

D4 §3.1 defines the four UPMS processes; PostgreSQL is a service they talk to, rather than one of those four.

S-7’s existing stimulus is:

> give a worker job one unit and ask it for another; hold a key past 60 s and across a barrier

That is useful evidence for unit-key handling. It does not explicitly establish the new derived-key population’s complete lifecycle.

**Bounded repair:** Extend the existing cases and their concrete stimuli and observations, then reconcile each split row against those trajectories. Clause-deletion mutants remain useful checks, but cannot supply an omitted stimulus or observation.

## 3. Closure of F-G0-77 to F-G0-81

| Earlier finding | Assessment |
| --- | --- |
| **F-G0-77 — omitted plaintext-handling processes** | **Closed at the documentary level for the original finding.** D4 §9.6 covers all four named processes before keys or content arrive, requires non-dumpability and fail-closed startup, and ENC-1(f)/C-9.6-9 cover the full process set. No control was executed. |
| **F-G0-78 — incomplete plaintext-cache lifetime** | **The original missing-TTL defect is repaired.** Per-copy expiry, non-extension by access, capacity pressure, shutdown and refresh are now specified. Complete closure is withheld because the revised KMS-revocation guarantee has the timing gap in F-G0-84. |
| **F-G0-79 — obsolete mandatory host allocation mechanism** | **Partly closed.** W-18 and N-18 no longer reject an ordinary directory solely for lacking host enforcement. R-1 retains the conflicting requirement, and the new W-18 fixture is defective: F-G0-82 and F-G0-85. |
| **F-G0-80 — insufficient discrimination** | **Partly closed.** Added temporary-file observations, cache capacity/expiry/shutdown, derived-key enumeration and E2 witnesses address the named omissions. F-G0-83 and F-G0-86 prevent a complete coverage claim. |
| **F-G0-81 — variant and threshold reporting** | **Closed for the requested reporting corrections.** Revision 2 discloses configurations, repetitions, median reporting, post-result float32 selection and unverified thread count; the crossover is explicitly an estimate and no p95 is claimed measured. |

These are documentary dispositions, not executed conformance results.

## 4. Operative-parent assessment

**Cache refresh:** Core §14.2’s per-cache TTL and barrier obligations remain in force. Fresh-copy refresh is a viable D4 choice if every old copy actually expires, every replacement obeys the applicable authorization deadline, and refresh cannot defeat barriers. No D3 prohibition of continuous plaintext presence was found in the cited row.

**Retrieval exactness:** The repairs do not change D2’s pruning or canonical-confirmation requirements. D2 §3.3 still requires:

> a negated atom is **unknown**

D2 §4 item 3 still requires confirmation:

> by re-evaluating the atom on the canonical revision

Keyed terms and collision fixtures must preserve those requirements. Hash equality alone remains insufficient for a final exact match.

**Resources:** D4’s new peak-memory qualification wording appropriately includes decryption buffers, scan workspace and concurrent maintenance. D2 §11’s peak-footprint obligations and core §14.2’s warm/cold latency targets remain operative. This package supplies no new measured result establishing them under periodic expiry and refresh.

**At-rest scope:** Application-level protection remains consistent with core §14.3. D-143’s stated host-swap residual remains explicit. None of the findings requires encrypting unrelated host storage.

## 5. P-12 revision 2 assessment

**Decision: PARTIAL SUPPORT as a corrected development cost record; insufficient for security or end-to-end feasibility qualification.**

The supplied script and output support the corrected disclosure:

- Four scan configurations: two populations and two representations.
- Three repetitions for each scan and decrypt-and-scan timing.
- Three standalone decryption buffer sizes, each timed five times.
- Median reporting.
- Float32 selected after inspecting the results.
- Requested thread count without verification of the active numerical thread pool.

The measured one-million-vector float32 decrypt-and-scan median is **1,175.4 ms**. The approximately 400,000-vector crossover is now labeled an estimate; no p95 measurement is claimed.

Two qualifications remain necessary when citing this record:

1. Its unchanged statement that encrypted segments “must be” cached exceeds this microbenchmark’s evidence. The run motivates reuse for the tested warm-latency conditions; it does not establish a universal architectural necessity.
2. D4 §9.6 newly calls the refresh estimate “about 1.2 s of CPU”. The script measures elapsed time using `time.perf_counter()`, and the cited observation includes decryption **and scanning**. It does not measure CPU time or an actual background-refresh path. Use the measured quantity and preserve those limits.

Ciphertext is already resident in the script’s memory. The run does not exercise UPMS storage, KMS, authorization, release commit, cache replacement, concurrency, TTL refresh or peak-memory qualification. The record’s synthetic timing remains useful planning evidence within that envelope.

No probe was rerun. Earlier author experimentation beyond the supplied record was not reconstructed.

## 6. Change fidelity and inventory recount

All reconstruction occurred in memory. Each “Was” passage occurred exactly once at its application step.

| Change map | Replacement pairs | Result |
| --- | ---: | --- |
| D4 0.13 → 0.14 | 6 | Exact successor bytes and SHA-256 |
| Evidence 1.10 → 1.11 | 9 | Exact successor bytes and SHA-256 |
| Profile 0.15 → 0.16 | 3 | Exact successor bytes and SHA-256 |
| P-12 revision 1 → 2 | 5 | Exact successor bytes and SHA-256 |

**No undisclosed successor differences were found relative to those maps.** Omitted consequential repairs remain defects even when change-map fidelity passes.

The Appendix B recount matches the declared totals:

| Status | Rows |
| --- | ---: |
| Covered | 572 |
| Structural | 29 |
| Owner-blocked | 3 |
| Later-slice | 2 |
| Not-testable | 22 |
| **Total** | **628** |

No duplicate clause identifiers were found. The four added split rows explain the increase from 624 to 628. N-18’s move from structural to covered explains the additional status transfer.

**Arithmetic and identifier uniqueness pass. Semantic coverage does not:** the split inventory remains stronger than the concrete trajectories identified in F-G0-86.

## 7. Authority and recorded-tension limits

The local search covered the bound predecessor review, D-143, both relevant ratification records, targeted 6.25 review passages, and relevant index/history searches. Native issues and original conversations were not accessed. This is a bounded search, not an absence claim for the repository.

| Recorded matter | Treatment in this review |
| --- | --- |
| D4 0.12 and evidence 1.9 | Their owner ratification remains operative. D-143 explicitly changes no ratified text. This review does not revoke their acceptance or promote the submitted successors. |
| SC-P6-01, raised by Claude AI and sustained by Codex AI | The 6.25 review records a proposed design answer; the later owner ratification establishes accepted-current authority while retaining operational closure. No new disposition is assigned here. |
| F625-01, asserted by Codex AI | D-135 records nonblocking editorial debt. This package does not resolve it. |
| F621-01, asserted by Codex AI | Retained open and nonblocking in the reviewed records. No executable qualification or new closure is claimed. |
| F-G0-77 to F-G0-81, asserted by Codex AI | Reassessed against the present bound revisions in §3 above. |

The new findings concern D4 concretization and evidence adequacy. They do not establish a new scientific or numerical contradiction in D1/D2.

## 8. Deliverable decisions

| Deliverable | Decision |
| --- | --- |
| **D4 specification 0.14** | **NO-PASS as a Gate 0 bounded specification deliverable.** Reconcile R-1, specify derived-key inventory identities and lifecycle, and repair the asserted KMS-revocation bound. |
| **Evidence specification 1.11** | **NO-PASS as a Gate 0 executable evidence specification.** Repair W-18’s fixture and complete the derived-key and transient-storage discrimination. |
| **Profile 0.16** | **NO-PASS as a Gate 0 bound profile.** Concrete secondary services, deployed KMS arrangements and required feasibility evidence remain absent. |
| **P-12 revision 2** | **Reporting repair accepted within the stated limits; partial development evidence only.** |
| **R-14** | **Per-copy fresh-decryption reading is compatible with D3. Its stronger revocation inference is not established; F-G0-84 requires D4 repair.** |
| **Change-map fidelity** | **PASS.** |
| **Inventory recount and identifier uniqueness** | **PASS for those mechanical properties only.** |
| **Gate 0 overall** | **Not passed.** |

Technical review supplies neither owner ratification nor implementation, security or performance qualification.

## 9. Questions for the owner

1. Which secondary machine, site, service endpoints and failure domains should the profile bind, including whether the recovery-log copy can occupy a third location?
2. What concrete OpenBao deployment will realize the already selected replication and recovery arrangement?
3. Do you intend the additional guarantee of no segment result more than 60 seconds after KMS revocation? If retained, the revision must constrain delayed decryption and refresh as well as copy age.
4. When the deployment is bound, will its feasibility evidence include encrypted retrieval with expiry and refresh active, concurrent maintenance, and complete peak-memory accounting?

D-143 already decides application-level encryption as the default. D-139 already decides recovery-material custody, and D-141 already selects initial MCP-only capture. Those choices do not need repeating.

## 10. Execution, claim limits and persistence

**Executed:** Read-only document inspection and targeted searches; `sha256sum` verification; read-only branch/HEAD identification; in-memory reconstruction of all four change maps; inventory counting and identifier checks.

**Not executed:** The probe, product code, tests, mutants, integration cases or performance workloads. No file was edited, created, renamed or deleted. No writing Git command was run. No subagents were used.

**Materiality basis:** Confidentiality on UPMS-controlled surfaces, consistency of stable contracts, key identity and lifecycle, exact retrieval, resource admission, discriminating evidence and an identified recovery deployment.

The counterexamples are documentary trajectories through plausible concretizations, not observed product failures. This review prepares gate evidence but establishes no measured UPMS security, durability, retrieval-quality, latency or capacity result. One submitted successor package was assessed against its supplied predecessors; no executable variant was selected by this reviewer.

This message is the complete review record intended for `workplans/active/UPMS_Gate0_Specification_1_13_Independent_Review.md`. The caller performs persistence. Revisit these decisions when the reviewed bytes or operative parents change, or when implementation evidence resolves or exposes a counterexample.

