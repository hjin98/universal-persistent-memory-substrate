# UPMS Gate 0 Specification Package 1.16 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is unavailable in this reviewing context.

**Date:** 6 November 2026, America/Chicago.

**Reviewer relationship:** I am the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.15 and the earlier reviews. This review is **not blind**. It is outside the author’s Claude family, but repeated review retains anchoring and common-mode risks.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`; HEAD `926d9833fb009e7e47cec869064d1434b2978503`.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. Software-implementation and software-design review guidance was applied.

## File identities and reading limits

The request was read first. Its supplied hash and every hash in its §1 table were checked with `sha256sum` before substantive review. **All seven matched.** The final recheck also matched.

Package filenames below are relative to `workplans/active/`.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_1_16.md` | `4c61f89a73eabc79f99eb03d11fae40e1afcf797de59464dd38525463b0cf9ca` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_14.md` | `39286bae2d6258ce589f24a48a86164c45823d075a5aafdac909dd12a4459974` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_14_Change_History.md` | `9889dd0cf68046ecf08002965da671525ecacf6d1b416371b509485764a94538` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_13.md` | `381056909ae01266d91aba42bf633e1f55a228aee8b475e4fe722189b102827c` |
| `UPMS_Gate0_Specification_1_15_Independent_Review.md` | `d28d19934bf42ba3bd218e0fdb04ae76a95ce17e6aedcea7d29e17f7bcd42604` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_16.md` | `6ebdd77da40fe86798b102114fa9b7851bc762c46cc5becffb329d75a02fb9f1` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_18.md` | `1f550d61d059a4c73f1c080abdd11f7765f5ddace9f1481b7a135cf82081e1e3` |

Additional repository sources inspected:

| Repository-relative file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `ee71f4f4c4d4a18438d15f0631ec60fc39c0c5e7ff1aa4115c22c2d7e76f8723` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` |
| `workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `workplans/active/UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md` | `e6e792208ed0172e746f8980e58864549239e3e7d0c5426028c42b5d3ac82c61` |

Procedural and historical sources consulted selectively, relative to `/home/samjin/.codex/`:

| File | SHA-256 |
| --- | --- |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `skills/software-implementation/references/evidence-evolution-and-dependencies.md` | `8fe20778d49d0546a3a9523aaab3ea287dbd50f48ea43af779f30e1b7fc8001d` |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Reading scope:** The request and `AGENTS.md`; package 1.15’s findings, reasoning and decisions; every changed evidence passage; D4 §§5.2 and 15, with related inspection of §§3.1, 9.6 and the companion references; evidence §§1–3, ENC-1, X18, V-9, §7 and affected Appendix B rows; profile companion references, §§3.5–3.6 and §§6–7; core §16’s Gate 0 requirement; and the two ratification records. The four change-map replacements and both complete inventories were processed mechanically in memory.

**Parts not read:** Unchanged D4 and evidence sections were not comprehensively rereviewed. The predecessor and the change map’s repeated Appendix B text were used for exact reconstruction and comparison, not a fresh semantic review of every row. Most of the core, the annexes, D1 and D2 formulations, reviews before package 1.15, product implementation, probe scripts and raw outputs, original owner conversations and native issues were not inspected. Historical memory supplied procedural orientation only; substantive conclusions below use current repository text.

## 1. Serious Challenges first

**No new SERIOUS CHALLENGE to accepted D1, D2 or D3 authority is established within this scope.**

The two evidence defects identified in package 1.15 are repaired at the specification level. No additional blocking defect in evidence 1.14 was established by this bounded review.

**Decisions:** Evidence specification 1.14 **PASS** as a Gate 0 executable evidence specification within the requested scope; D4 0.16 retains its bounded **PASS**; profile 0.18 retains **NO-PASS**. **Gate 0 remains unpassed.**

## 2. Retained finding — Deployment profile remains incomplete

**Owner:** D3 deployment instance, profile §§3.5–3.6 and §6; core §16, Gate 0.  
**Status:** Blocking for the profile and overall Gate 0; unchanged by evidence 1.14.

Profile §3.5 still states:

> **OWNER** names the machine, its site, endpoints and failure domains; blocks Gate 0 and P-2, P-3, P-8, P-10

Profile §3.6 still states:

> the OpenBao deployment itself is still to be set up; blocks Gate 0 and P-8

Core §16 requires:

> evidence bound to the accepted slice and profile

The same Gate 0 row explicitly includes storage, KMS, backup and restore with the recovery log and its off-site copy.

**Counterexample trajectory:** Attempt P-2, P-3, P-8 and P-10 using the submitted profile. The secondary machine, service endpoints and failure domains remain unspecified, and the selected OpenBao arrangement remains undeployed. Evidence 1.14’s additional test definitions provide none of those instance bindings or feasibility observations.

**Consequence:** The profile still cannot establish the required recovery deployment and feasibility closure.

**Bounded repair:** Supply the concrete secondary services and failure-domain bindings, establish the selected KMS and recovery-material arrangements, and complete and review the required feasibility evidence. This remains separate from correcting or accepting the executable evidence specification.

## 3. F-G0-89B — Closed at the evidence-specification level

**Owners:** D4 §§5.2 and 15; evidence §4.11 ENC-1(k), Appendix B C-15-12.

D4 §5.2 explicitly includes `scope_hub` and requires:

> no key destroyed while it protects a surviving unit, segment or hub line, or while a backup holding what it protects survives (R11)

D4 §15 states:

> A superseded version is `retired` once nothing uses it and is destroyed when the last backup holding what it protected rotates

Evidence 1.14 now adds the missing hub-key stimulus:

> supersede the scope's hub key, with a hub line still under the old version until it is rewritten under the new one

Its oracle requires:

> the old hub-key version stays `live` while a hub line under it survives, becomes `retired` after its last line is rewritten, and `destroyed` only when the last backup holding lines under it rotates

It also requires:

> while the kept backup survives, none of these keys is destroyed

**Counterexample trajectories checked:**

1. Supersede H1 while a surviving hub line still requires it. A mutant retiring or destroying H1 immediately contradicts the explicit live-use oracle.
2. Rewrite the last live line under H2 while retaining a backup requiring H1. A mutant destroying H1 at that rewrite contradicts the retained-backup oracle.
3. Rotate the last such backup. A mutant leaving H1 permanently `live` contradicts the required retirement and destruction sequence.

The mutant column now explicitly includes superseded hub-key versions left `live` and derived keys destroyed while a backup needs them. C-15-12 names index, segment and hub keys rather than claiming general coverage from index and segment trajectories alone.

**Consequence:** The hub-key-specific escape identified in package 1.15 is now discriminated in the stated case.

**Bounded-repair assessment:** The requested repair is present through the existing key lifecycle and inventory owners. No further specification repair is required for F-G0-89B within this scope. Actual discrimination remains to be demonstrated by implementation and mutant execution.

## 4. F-G0-90 — Closed at the evidence-specification level

**Owners:** D4 §15; evidence §3 S-7, §4.11 ENC-1(l), Appendix B C-15-13 and C-15-13a.

D4 §15 specifies:

> kind, key identity, version, unwrap time; no key material

and separately requires:

> production builds do not include it

ENC-1(l) now reads:

> the complete output of the key-cache introspection of every process, in every encoding it supports, while keys of every kind are cached

Its assertion requires:

> the output has exactly the schema of D4 §15 (kind, key identity, version, unwrap time) and contains none of the fixture keys' bytes in raw, hexadecimal or base64 form

The new mutant is:

> an introspection field carrying an unwrapped key while every metadata field and the production exclusion stay correct

**Counterexample trajectories checked:**

1. Return correct metadata plus an extra key-bearing field. The exact-schema assertion rejects the extra field; the key-material check independently addresses its contents.
2. Return fixture key material in the inspected raw, hexadecimal or base64 representation. The explicit complete-output assertion rejects it.
3. Preserve safe test output but include the introspection in production. S-7 retains its independent inspection of production interfaces and symbols.

The Appendix B split correctly separates these duties:

| Row | Duty | Case | Status |
| --- | --- | --- | --- |
| C-15-13 | Test-only introspection exposes no key material | ENC-1(l) | covered |
| C-15-13a | Introspection absent from production builds | S-7 | structural |

**Consequence:** Correct cache observations and production exclusion can no longer satisfy the stated evidence while the specified test-output leak remains unchecked.

**Bounded-repair assessment:** The requested schema, complete-output, supported-encoding and key-leaking-mutant checks are present. S-7’s separate production-absence check is preserved. F-G0-90 is closed at the test-design level.

This conclusion does not establish arbitrary-channel noninterference. The eventual harness must inspect every supported output representation and exercise the real introspection owners.

## 5. Change fidelity, row split and recount

All reconstruction occurred in memory. Each of the four “Was” passages occurred exactly once at its application step. Applying the replacements in order produced evidence 1.14 **byte for byte**, with SHA-256:

`39286bae2d6258ce589f24a48a86164c45823d075a5aafdac909dd12a4459974`

**No undisclosed changes were found.** The edits are the title, revision description, ENC-1 additions and Appendix B update. Within Appendix B, only C-15-12, C-15-13 and the new C-15-13a differ, together with the declared recount.

An escaped-pipe-aware recount gives:

| Status | Evidence 1.13 | Evidence 1.14 |
| --- | ---: | ---: |
| Covered | 574 | 574 |
| Structural | 29 | 30 |
| Owner-blocked | 3 | 3 |
| Later-slice | 2 | 2 |
| Not-testable | 22 | 22 |
| **Total** | **630** | **631** |

All 631 successor identifiers are unique. The covered count remains unchanged because C-15-13 remains covered; its production-absence duty becomes the additional structural row C-15-13a.

**Change-map fidelity, identifier uniqueness and declared arithmetic: PASS.** These mechanical results do not establish semantic completeness of all inventory rows.

## 6. Binding and evidence applicability

The request’s scope explicitly identifies D4 0.16 and profile 0.18 as unchanged, acknowledges their evidence-1.13 companion references, and specifies explicit binding to evidence 1.14 at ratification. Their verified hashes match those in package 1.15. I therefore do not raise the frozen companion references as a new defect.

That prospective binding is not yet ratification. The inspected ratification records establish core 6.25 with D2 1.11, and D4 0.12 with evidence 1.9. This review does not promote the submitted successors or accept the profile.

Evidence §7 retains the requirement that a surviving mutant, an unfired failpoint or an unexecuted case is a gap. Its clause-mutation run separately mutates each inventoried duty, including structural duties. Those requirements remain applicable to the revised rows.

The current review assesses whether the two repaired cases specify suitable discrimination. It supplies no execution result. The retained profile gaps therefore block overall Gate 0 without invalidating this bounded documentary PASS for the evidence specification.

## 7. Deliverable decisions

| Deliverable | Decision |
| --- | --- |
| **Evidence specification 1.14** | **PASS as a Gate 0 executable evidence specification within the requested scope.** F-G0-89B and F-G0-90 are closed at the specification level. |
| **D4 specification 0.16** | **PASS retained** as a bounded Gate 0 specification deliverable within the scope of package 1.15 and this review. |
| **Profile 0.18** | **NO-PASS retained.** Concrete secondary services, deployed KMS arrangements and required feasibility evidence remain incomplete. |
| **Gate 0 overall** | **Not passed.** |

No additional blocking evidence-specification finding was established. These decisions establish neither implementation correctness nor runtime security, durability, performance, qualification or product-owner acceptance.

## 8. Questions for the owner

1. At ratification, will the record explicitly bind the reviewed D4 0.16 hash to evidence 1.14’s hash, as the request specifies, including the previously disclosed narrower KMS cached-copy guarantee?
2. Which concrete secondary machine, site, service endpoints and failure domains will the profile bind, and when will the selected OpenBao arrangement and remaining feasibility evidence be available?

Neither closed evidence finding requires a new policy decision.

## 9. Execution, claim limits and persistence

**Executed:** Read-only document inspection and searches; `sha256sum` verification and final recheck; read-only branch, HEAD and status inspection; in-memory change-map reconstruction and byte comparison; inventory comparison, recount and identifier checks.

**Not executed:** The probe, product code, tests, mutants, integration cases or performance workloads. No file was edited, created, renamed or deleted. No writing Git command was run. No subagents were used.

**Materiality basis:** Conformance to the operative key-lifecycle and confidentiality contracts, protection of surviving content and backups, discriminating acceptance cases, and concrete recovery-instance feasibility.

The trajectories above are documentary counterexamples and oracle assessments, not observed UPMS failures or measured security results. Probe summaries in the profile were not independently validated against raw outputs. No fresh D1/D2 adequacy judgment or repository-wide absence-of-tensions claim is made; native issues and the full historical finding ledger were not searched.

One submitted successor was assessed against its bound predecessor. No executable variant was selected, and earlier author experimentation was not reconstructed.

The caller persists this record as `workplans/active/UPMS_Gate0_Specification_1_16_Independent_Review.md`. Revisit the decisions if the bound bytes or operative parents change, or implementation evidence reveals a surviving counterexample.

