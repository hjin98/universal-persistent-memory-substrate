# UPMS Gate 0 Specification Package 1.10 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this reviewing context.

**Date:** 6 November 2026, America/Chicago.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`; HEAD `50a7b5fb2eeafb503797eb3f871396857e32ea9b`.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. Software-implementation and software-design review guidance was applied.

**File identities:** Paths below are relative to `workplans/active/`.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_1_10.md` | `4858f96bf9a9077c2382171da1261c2813b231e8c8c0862c19a8cfbe8887af56` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_11.md` | `a81a7fe8d853778c5e415edd18325a7bd3d7b2cc9c2bcbc084322501f50bd6b2` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_11_Change_History.md` | `11072a5d72e5c9ad74b126d1da5e7a28c3926467f17f474ab34711f0e1395a24` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_8.md` | `a58ca4ead774a64cab65341e6dff0b56200cbe9b1651ad04a76fbeff632a9671` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_8_Change_History.md` | `c1be9245ef99902e8d59f387c7e9f99d1d3d5d81b4dd21c9cf23bce5ba617808` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_12.md` | `c9039d782ce2dd5e7bacff879725ab1702c244b347f8b9058d608ec2f03e30f4` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_12_Change_History.md` | `1fe4ab76257dd8a9d577b0b4402a07b50f625a98f67b328f33e44c2352bb69fe` |
| `UPMS_Gate0_Specification_1_9_Independent_Review.md` | `a774641f8ea8e3dbd3ecaf06b5ef9d0cac3e68b2bb4f483686f038a12598f203` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_10.md` | `480a238e2e6ad50a1f6c0771b6e3752acae0f6f2dddf9f738daa3df46145fd7d` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_7.md` | `bb608558fbef45a9747b4a40c8da3a486f40a4439ed459edeac0a4f49e046389` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_11.md` | `a1767ec5217e6844a0bab3c6830d565ad1d436fe19952320613eead201595f05` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Owner_Decisions_Gate0_2026-11-06.md` | `47b107fa8ed7f70b6310a504dde4081aaae26e52367188175dff4c72a95efac4` |
| `UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |

Additional repository sources received direct reading or targeted searches:

| Repository-relative file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `5f6d9cac0fc192e525b83a76153b59b5ffecdddf5edaf03640bb2633aec1ed22` |
| `workplans/README.md` | `b198199430c1a29f1eecb21bc31a65779aafe8c569038302084e84b0c12025e4` |
| `history/SEMANTIC_EVOLUTION.md` | `967e9186f65e2eba417822a2f020a346742cfac5796beac6e0bbdb30cbd7fa27` |
| `workplans/active/UPMS_Candidate_6_25_Independent_Review.md` | `9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f` |
| `workplans/active/UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06_Revision_2.md` | `395857a7f56e068f03400e8997c529044feabaf2f74e74a9770c8e65f88588a8` |

Procedural and historical-guidance sources, relative to `/home/samjin/.codex/`:

| File | SHA-256 |
| --- | --- |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-design/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Parts not read or independently re-established:** This was an affected-contract review, not a complete re-review of every parent or historical finding. Core reading concentrated on §10.4, §10.5, T169–T173, §§16–18 and relevant locators. D2 reading concentrated on §§2, 7.2–7.4, 10.6–10.7 and 14; D1 reading concentrated on §§11 and 15. The retrieval annex received targeted inspection, including R9 and R17–R18. Anonymous-review annex 6.7, later-slice annexes, original owner conversations, raw probe records, implementation code and runtime evidence were not inspected. The unchanged Appendix B inventory was parsed completely but not subjected to a fresh semantic audit of all 610 rows. Predecessors and change histories were used for complete mechanical reconstruction and targeted comparison, not complete independent semantic re-review. The earlier review chain was not reread in full.

**Integrity and mutation boundary:** I read the request first and `AGENTS.md`, then verified the request and all 16 directly bound files using `sha256sum` before substantive review. All matched. Completion verification repeated those checks; all still matched, and HEAD remained the requested commit. No file was created, edited, renamed or deleted; no Git command that writes was run.

**Reviewer continuity and independence:** I am the same reviewer and family as the reviews of Gate 0 packages 0.1–1.9; core 6.22–6.25 with D2 1.8–1.11; D2 1.4–1.7; core 6.18–6.21; core 6.4–6.8 and 6.12–6.17; the 6.11 cross-check; and the three design-note critiques. This review is **not blind**. It is outside the Claude author’s family, but repeated use of this reviewer carries correlated blind spots and does not supply additional independent reviewers.

## 1. Serious Challenges first

**No new Serious Challenge to accepted D1, D2 or D3 is established within this coverage.**

Core 6.25 §10.4.2 and D2 1.11 §§2, 7.3 and 10.7 provide a coherent content/envelope split. D-134 confirms the content-only choice. The bound ratification answers SC-P6-01 for accepted-current authority while retaining descendant and operational closure.

The defects below belong to the proposed D4 specification and its evidence. None requires reinstating the superseded per-input allocation for Codex.

## 2. Findings by earliest owning domain

### F-G0-74 — D4 specification and evidence: `get_context` has conflicting component and layer contracts

**Owner:** D4 0.11 §10.8; evidence 1.8 §4.8 X21, §4.11 CM-6, Appendix B C-10.8-1 and C-10.8-9.  
**Status:** Blocking specification/evidence ambiguity; F-G0-70 is not fully closed.

The operation table in D4 §10.8 requires:

> The L0 hub and the task's latest checkpoint fill 25% of the response's content bound (§10.10), retrieval 75%, unused share reusable.

But the new layer table defines `get_context` as:

| Layer | Specified contents |
| --- | --- |
| `index` | “Hub line titles with handles; the checkpoint's section headings” |
| `excerpt` | “Hub lines and checkpoint text” |

Neither layer specifies the retrieval portion. Evidence CM-6 requires:

> each layer's result has exactly the table's contents

Meanwhile X21 still asserts:

> The 25%/75% split with unused share reused

Core §10.4.2 item 1 requires a layered read interface; it does not resolve these competing D4 descriptions.

**Counterexample trajectory:** Construct a task with a hub, a checkpoint and eligible retrieval hits that do not occur in either. Give the call enough allowance for all three components. Call `get_context` without `detail`, hence at its `excerpt` default.

Following the new layer table literally returns hub lines and checkpoint text, omitting the retrieval hits. Following the operation table returns those hits in the retrieval share, adding content outside CM-6’s “exactly” specified contents. Treating the layer table as describing only the hub/checkpoint component avoids that contradiction, but leaves the retrieval component’s layer behavior unspecified.

**Consequence:** The repair provides a row for every read but still does not fully specify `get_context` at each layer. An implementer or harness author must choose how the two tables compose.

**Bounded repair:** Define the retrieval projection at each supported `get_context` layer and state explicitly how it composes with the hub/checkpoint projection and the 25%/75% allocation. Reconcile CM-6 with X21. Use a fixture containing retrieval-only evidence so that dropping that component cannot pass.

### F-G0-75 — D4 evidence: the served-layer oracles do not implement the specified fallback

**Owner:** Evidence 1.8 §4.11 CM-1 and CM-6; Appendix B’s layer coverage.  
**Status:** Blocking oracle inconsistency.

D4 §10.8 specifies the complete fallback:

> A layer a read does not serve is answered with the nearest smaller layer it serves, or the smallest if none is smaller

CM-6 expressly calls every read with each of `index`, `excerpt` and `full`, but its assertion says only:

> otherwise the nearest smaller layer

It omits the smallest-supported-layer branch. CM-1 separately requires:

> its served `detail` equals the requested or default layer

That assertion does not allow a served layer to differ from an explicitly requested unsupported layer.

**Counterexample trajectory:** With adequate allowance, call `get_evidence(detail: index)`. D4 requires `full`, its only supported layer, because no smaller supported layer exists. CM-6 supplies no expected fallback for this mandated stimulus. For `search(detail: full)`, D4 requires `index`, whereas applying CM-1’s stated requested-layer equality expects `full`.

**Consequence:** A conforming implementation can fail the published served-layer assertion, and mandatory CM-6 stimuli lack a complete expected-value rule. This also limits the claimed repair of C-10.5-17.

**Bounded repair:** Derive the expected served layer from D4’s complete mapping: requested layer when supported, otherwise nearest smaller supported layer, otherwise the smallest supported layer. Apply that expected value consistently in CM-1 and CM-6. Explicitly include `get_evidence(index)`, `expand(index)` and `search(full)` as fallback witnesses.

### F-G0-76 — D4 evidence: final accounting equality does not discriminate accounting committed after send

**Owner:** Evidence 1.8 §4.11 CM-1 and CM-5; Appendix B C-13.1-7.  
**Status:** Blocking discrimination gap for the newly introduced persistence-order duty.

D4 §13.1 now requires a response without memory content to commit:

> a **size-only accounting entry** with its `E_ref`, carrying no content, before it is handed to the send owner

That is consistent with recording every result for D2 §10.7. The problem is the evidence for the **before-send** part.

CM-5 introduces a transport tap and requires:

> `X` per task computed from those records equals the oracle's sum over every captured result

CM-1 likewise checks aggregate equality. Neither specifies an observation of the accounting commit before handover, or a failure/interruption at that boundary. C-13.1-7 nevertheless marks the entire duty covered by those two cases.

**Counterexample trajectory:** Implement acknowledgement-only responses by writing the envelope first and immediately appending its correct size-only entry afterward. On the stated normal workload, the tap captures every envelope, all entries eventually exist, and both final accounting sums agree. The named acknowledgement-omission mutant is caught, but this ordering mutant survives those final-sum assertions.

Now crash between the write and the accounting commit. The envelope has crossed the boundary without its required durable entry.

**Consequence:** The new stimuli repair omission of acknowledgement envelopes from ordinary accounting, but do not discriminate a separately breakable part of the new contract. The generic clause-mutation requirement can expose this gap later; it does not supply the missing temporal oracle now.

**Bounded repair:** Add an explicit ordering observation at the real size-only accounting owner and send boundary. Hold or fail the accounting commit and verify that the ordinary acknowledgement is not handed over first. Include an after-send-accounting mutant. Preserve the already committed mutation’s outcome during delivery failure and retry.

## 3. Closure of F-G0-69 to F-G0-73

These are documentary dispositions, not executed product results.

| Earlier finding | Disposition |
| --- | --- |
| **F-G0-69** — whole-send bound | **Closed at specification-design level.** D4 §13.2 now bounds the result by content plus envelope. V-60 expressly covers a nonempty envelope at zero content allowance and an envelope accompanying content exactly at its bound. C-13.2-11 agrees. |
| **F-G0-70** — missing read layers | **Partially repaired; not closed.** Every read now has a table row and CM-6 enumerates every read/layer combination. F-G0-74 identifies the remaining `get_context` component gap; F-G0-75 identifies the fallback-oracle defect. |
| **F-G0-71** — accounting and discrimination | **Substantially repaired; not fully closed.** CM-1/CM-5 include acknowledgement-only writes and retries, independent tokenization, a transport tap and an acknowledgement-envelope omission mutant. V-5 forces overflow after filtering. CM-2 adds restart and unknown state. Bounds values are independently checked. Served-layer checking remains defective under F-G0-75; the new pre-send accounting duty has the separate gap F-G0-76. |
| **F-G0-72** — stale subject/profile binding and D-123 status | **Closed as the original blocking inconsistency.** The header consistently binds D4 0.11 and profile 0.12. D-123-dependent cases run normally and the operative three-surface boundary is preserved. Minor stale inventory wording remains, described below. |
| **F-G0-73** — superseded P-6 refusal | **Closed at specification-design level.** P-6 now makes assembled mode unavailable for the tested runtime and directs tool-mediated service, with I-6 and CM evidence. It no longer requires every Codex read to be unavailable. |

The acknowledgement accounting addition does not itself change D2’s quantity definitions: `C_ref = 0` for an acknowledgement, its envelope contributes `E_ref`, and that contribution enters task cost `X`. No model-token guarantee is introduced.

## 4. D-123 applicability, S-8 and inventory recount

The D-123 decision accepts exactly the restore coverage line, `reported`/`recorded` decision status with its labels, and the “cites a withdrawn record” label. It leaves the additional marked surfaces unaccepted.

The five transitions from `owner-blocked` to `covered` are appropriate as **evidence-design applicability changes**:

| Clause | Runnable evidence |
| --- | --- |
| C-11.1-5 | T55 and DEC-1: decision rendering |
| C-12.1-12 | DEC-1: interpretation-basis label for `reported` |
| C-12.1-13 | DEC-1: no-evidential-routes label |
| C-12.1-19 | DEC-1: decision status and qualified rendering |
| C-14.4-17 | T13: restore-gap coverage line |

C-21-8 appropriately becomes `structural` under S-8. S-8 checks the accepted-surface boundary against D1 §11 and includes an unauthorized-surface mutant. It does not treat D-123 as acceptance of `validated` decisions, signatures or the late-objection delta. Positive behavior remains the responsibility of the corresponding contract cases.

The recount is correct:

| Status | Rows |
| --- | ---: |
| Covered | 557 |
| Structural | 27 |
| Owner-blocked | 3 |
| Later-slice | 2 |
| Not-testable | 21 |
| **Total** | **610** |

No duplicate clause identifiers were found.

The two added identifiers are C-10.8-9 and C-13.1-7. Their presence and the correct recount do not establish their discrimination; the findings above concern that distinction.

The three remaining `owner-blocked` rows concern class values, segment sizing and secondary-service bindings. They are not waiting on D-123. Appendix B’s retained definition of `owner-blocked` as a case running once D-123 is decided should therefore be corrected. C-12.1-10’s note also retains “only its label waits on D-123” despite the operative decision. These are nonblocking editorial inconsistencies because the header, §9 and row dispositions establish current applicability.

## 5. Change fidelity

All reconstruction ran entirely in memory. Every “Was” passage occurred exactly once when applied.

| Change map | Replacement pairs | Result |
| --- | ---: | --- |
| D4 0.10 → 0.11 | 7 | Exact successor bytes and hash |
| Evidence 1.7 → 1.8 | 14 | Exact successor bytes and hash |
| Profile 0.11 → 0.12 | 4 | Exact successor bytes and hash |

**No undisclosed successor differences were found relative to the supplied maps.**

The semantic defects are in the disclosed changes and their interaction with retained contracts.

## 6. Parent coverage and retained obligations

| Parent requirement | Assessment of this package’s specified evidence |
| --- | --- |
| **T169:** layered bounds and complete accounting | Send-bound and acknowledgement-population repairs are appropriate. Layer composition, fallback expectations and size-only accounting order remain incomplete. |
| **T170:** reuse only with shown availability | Reuse remains off. CM-2 now adds restart and unknown-window state; T149 retains compaction. No fresh operational pass is established. |
| **T171:** writes echo nothing | CM-3 retains first-call/retry no-echo assertions; CM-1/CM-5 now include acknowledgement accounting. |
| **T172:** assembled-mode conformance | No runtime is qualified or bound in assembled mode. CM-4’s refusal of configuration-only enablement is appropriate. OMP remains an unqualified candidate under D-137. |
| **T173 / D2 §10.7:** measured context cost | The required quantities and comparison framework remain represented. The new accounting-order gap limits completeness evidence. |

V-5 now requires an offer that remains larger than 200 reference tokens after the unreadable record is removed. V-35 correctly preserves direct entry’s page and execution limits while excluding agent-only context bounds. RETRY-1 and V-49 retain the current-delivery and atomic-task-budget distinctions.

The profile still cannot pass Gate 0. Its expressly open requirements include the secondary machine/site/endpoints/failure domains, KMS recovery arrangements, encrypted allocation, capture-path choice and outstanding P-2, P-3, P-8 and P-10 evidence. Partial feasibility evidence also remains partial.

Two profile references should be refreshed without changing those obligations:

- Section 7 item 3 still names D4 0.10 and evidence 1.7 for operational closure, although the companions now name their successors.
- Section 6’s introductory P-6 “sustained” wording should distinguish the historical failure from the accepted-authority resolution already stated in §7.

Neither warrants reopening the ratified mode split.

## 7. Recorded tensions and coverage limits

The local search covered the bound owner records, package 1.9 review, relevant parent provisions and open questions, targeted entries in the 6.25 review and SC-P6-01 revision 2, and the workplan index and semantic history. Native issues, original conversations and raw probe evidence were not accessed. Claimed owner quotations and recorded roles were not independently authenticated.

| Recorded matter | Entries relevant to this review |
| --- | --- |
| **SC-P6-01**, raised by Claude AI and sustained by Codex AI | The historical challenge concerns the demonstrated Codex path under the old allocation. The 6.25 review records design-level repair with ratification then pending; the bound ratification subsequently makes that replacement operative and retains descendant/runtime closure. This review finds descendant specification defects, not a renewed upstream contradiction. |
| **F625-01**, asserted by Codex AI | D-135 records nonblocking D2 editorial debt. This package does not repair it or make it a different unit rule. |
| **F621-01**, asserted by Codex AI | Retained as an open, nonblocking resource/timing residual. The evidence specification distinguishes same-resource-outcome comparison from honest resource-status differences; no runtime qualification was performed here. |
| **SC-G0-01 / D-123** | The owner record supplies the exact three-surface acceptance. No additional D1 §11 surface is accepted by this review. |
| **F-G0-66 to F-G0-68 and broader historical reconciliation** | Relevant prior limitations remain recorded in the package 1.9 review. Raw-probe closure and full historical reconciliation were not reassessed here. |

The workplan index contains both stale predecessor summaries and current ratification entries. It is navigation evidence; the hash-bound ratification governs.

## 8. Deliverable decisions

| Deliverable | Decision |
| --- | --- |
| **D4 specification 0.11** | **NO-PASS as a Gate 0 specification deliverable.** Resolve the `get_context` component/layer contract in F-G0-74. |
| **Evidence specification 1.8** | **NO-PASS as a Gate 0 executable evidence specification.** Reconcile the layer oracles and discriminate pre-send size-only accounting: F-G0-74 to F-G0-76. |
| **Profile 0.12** | **NO-PASS as a Gate 0 bound profile.** F-G0-73 is repaired, but the expressly retained owner bindings and feasibility obligations remain open. |
| **Change-map fidelity** | **PASS.** All three maps reconstruct exactly. |
| **Appendix B recount** | **PASS for arithmetic and identifier uniqueness only.** |
| **Gate 0 overall** | **Not passed.** |

These decisions neither revoke the owner’s ratification of core 6.25 and D2 1.11 nor authorize implementation, deployment or qualification.

## 9. Questions for the owner

1. For `get_context`, should both supported layers retain the retrieval component under the existing allocation, with the layer controlling its projection? That is the bounded reconciliation proposed here; removing retrieval would change the existing operation contract.
2. What concrete secondary machine, site, service endpoints and shared failure domains should the profile bind?
3. Where will KMS recovery credentials and off-node unseal material be held, and what encrypted UPMS allocation will satisfy D-127?
4. Which capture option is selected, and does the owner confirm the author’s interpretation of D-130?
5. When will the consolidated proposal/D-1–D-100 confirmation and remaining Gate 0 acceptance record be supplied?

## 10. Execution, claim limits and persistence

**Executed:** Read-only hashing, file inspection, targeted searches, complete in-memory change-map reconstruction and clause-inventory counting. No product test, mutant, integration, probe or study was executed.

**Materiality basis:** Whether the package gives an unambiguous D4 contract and discriminating evidence for layered delivery, content/envelope bounds, complete accounting and accepted-surface applicability.

**Realized-result envelope:** This is documentary gate evidence. It establishes no measured UPMS correctness, retrieval quality, context economy, compaction behavior, durability, security, capacity or performance result. The counterexample trajectories describe plausible concretizations; they are not observed implementation defects.

**Variants:** One successor package was reviewed against its three supplied predecessors. No product or model variants were run or selected. Historical author trial counts and selection history were not reconstructed.

No product behavior, retention policy or accepted authority was changed. This final message is the complete review record for the user-designated destination `workplans/active/UPMS_Gate0_Specification_1_10_Independent_Review.md`; persistence is performed by the caller. Revisit F-G0-74 to F-G0-76 against separately frozen revisions with their own hashes and change maps.

