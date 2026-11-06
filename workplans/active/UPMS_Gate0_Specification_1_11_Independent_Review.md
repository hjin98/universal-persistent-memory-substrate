# UPMS Gate 0 Specification Package 1.11 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this reviewing context.

**Date:** 6 November 2026, America/Chicago.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`; HEAD `878430c4e107f03b6fe8df082ec84667f5cce7a1`.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. Software-implementation review guidance, including specification and evidence methodology, was applied.

**File identities:** The following paths are relative to `workplans/active/`.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_1_11.md` | `43ab4c8de4ddd4d7e6b303416a9f25c8ecdd246b7db2ba1d9e5d35469fdf839d` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_12.md` | `65f480342b1ea0291b39c5766265e629827445b1b592b3dd3d353e082bb42076` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_12_Change_History.md` | `f19745324cd688f206ffe37fe6f214f2062d14e074d084b5ce702b830431a94c` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_9.md` | `5375384215d4372768463cc8620fa368805648723945df92e264243f2d1b1d72` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_9_Change_History.md` | `01020db9e475b679a82c8993655dc65b49c73dc010b13043d2f99f842275b498` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_13.md` | `76905a496aea5fa19d18f30a51618f1348e0429158f8978e7f3d3fc5eba9328a` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_13_Change_History.md` | `210edb20fe0df1380a5f4ffd3217220975477d0c9f3b9fdb7eaff460c7ffe53b` |
| `UPMS_Gate0_Specification_1_10_Independent_Review.md` | `f4d4808dd319f91ae7b382a3959b1597bd0144307a86b74dbd5e69480557cb27` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_11.md` | `a81a7fe8d853778c5e415edd18325a7bd3d7b2cc9c2bcbc084322501f50bd6b2` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_8.md` | `a58ca4ead774a64cab65341e6dff0b56200cbe9b1651ad04a76fbeff632a9671` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_12.md` | `c9039d782ce2dd5e7bacff879725ab1702c244b347f8b9058d608ec2f03e30f4` |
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
| `workplans/README.md` | `13f3a9574085eed911ed500a57aaa7108d67a499eb290f28fb7d2f2f4162ba60` |
| `history/SEMANTIC_EVOLUTION.md` | `967e9186f65e2eba417822a2f020a346742cfac5796beac6e0bbdb30cbd7fa27` |
| `workplans/active/UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| `workplans/active/UPMS_Candidate_6_25_Independent_Review.md` | `9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f` |
| `workplans/active/UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06_Revision_2.md` | `395857a7f56e068f03400e8997c529044feabaf2f74e74a9770c8e65f88588a8` |

Procedural and historical-guidance sources, relative to `/home/samjin/.codex/`:

| File | SHA-256 |
| --- | --- |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Parts not read or independently re-established:** This was an affected-contract review, not a complete re-review of all parent semantics or historical findings. Parent reading concentrated on core §10.4, §13, §14, T169–T173 and §§16–18; D2 §§2, 7.3–7.4, 10.7 and 14; D1 §§11, 13, 15 and 16; and annex R9 and R17–R18. Evidence review concentrated on the changed cases and their surrounding contracts, with sampling of retained cases and extensions. All Appendix B rows were mechanically parsed, but the unchanged inventory did not receive a fresh clause-by-clause semantic audit. Predecessors were used for complete mechanical reconstruction and targeted comparison, not complete independent semantic re-review. Anonymous-review annex 6.7, later-slice annexes, the full earlier review chain, original owner conversations, native issues, raw probe records, implementation code and runtime evidence were not inspected.

**Integrity and mutation boundary:** I read the request first and `AGENTS.md`, then checked the request and all 16 directly bound files with `sha256sum` before substantive review. All matched. Completion verification repeated all 17 checks; all still matched. HEAD and the reported worktree status remained unchanged. No file was created, edited, renamed or deleted; no Git command that writes was run.

**Reviewer continuity and independence:** I am the same reviewer and family as the reviews of Gate 0 packages 0.1 to 1.10; core 6.22 to 6.25 with D2 1.8 to 1.11; D2 1.4 to 1.7; core 6.18 to 6.21; core 6.4 to 6.8 and 6.12 to 6.17; the 6.11 cross-check; and the three design-note critiques. This review is **not blind**. It is outside the Claude author’s family, but repeated use of this reviewer carries correlated blind spots and supplies no additional independent reviewer.

## 1. Serious Challenges first

**No new Serious Challenge to accepted D1, D2 or D3 is established within this review’s coverage.**

The operative parents are D1 1.20 and the ratified core 6.25 with D2 1.11 and the retained annexes. Their frozen status lines do not override the hash-bound owner ratifications.

The three blocking findings from package 1.10 are closed at the specification-design level. The profile remains incomplete as a Gate 0 deliverable.

## 2. Closure of F-G0-74 to F-G0-76

### F-G0-74 — `get_context` component and layer contracts

**Earliest owner:** D4 §10.8; evidence §4.8 X21 and §4.11 CM-6.  
**Disposition:** **Closed at specification-design level.**

D4 §10.8 now includes, at `index`:

> retrieval hits as `search` `index` items

At `excerpt`, it includes:

> retrieval hits as excerpts, each span with its surrounding text

The composition rule is explicit:

> In `get_context` the layer sets the projection of each component, and the 25%/75% split applies at either layer.

This resolves the competing descriptions identified in F-G0-74. The operation table supplies the allocation and omission behavior; the layer table supplies each component’s projection.

**Counterexample trajectory checked:** Give the task a hub, a checkpoint and eligible retrieval hits occurring in neither. Provide enough content allowance for all three components. Request `index`, `excerpt`, and `full`.

The revised contract requires retrieval at both supported layers; `full` falls back to `excerpt`. X21 expressly requires the retrieval-only hits at both layers, and CM-6 includes the same distinguishing fixture. An implementation that returns only hub/checkpoint material fails those assertions.

**Consequence:** Dropping retrieval is no longer a defensible reading of the layer table or an undetected implementation of the specified cases.

**Bounded repair assessment:** The requested repair is present. No further blocking repair is identified.

The retained 25%/75% split is a D4 `get_context` allocation over the response’s **content bound**. It does not claim a share of the model’s input. That distinction preserves core §10.4.2 and D2 §7.3.

### F-G0-75 — Served-layer fallback oracles

**Earliest owner:** D4 evidence §4.11 CM-1 and CM-6.  
**Disposition:** **Closed at specification-design level.**

D4 §10.8 now states:

> Layers are ordered `index` < `excerpt` < `full`.

It then specifies the largest supported smaller layer, or the smallest supported layer when none is smaller. CM-1 derives its expected layer from that mapping. CM-6 states all three branches and supplies explicit witnesses.

| Request | Required served layer |
| --- | --- |
| `get_evidence(index)` | `full` |
| `expand(index)` | `excerpt` |
| `search(full)` | `index` |
| `get_context(full)` | `excerpt` |
| `explain_access(excerpt)` | `index` |

**Counterexample trajectory checked:** Run the earlier `get_evidence(index)` and `search(full)` witnesses. The first now has the required smallest-supported-layer expectation; the second no longer encounters CM-1’s former requested-layer equality.

The additional `explain_access(excerpt)` witness distinguishes the specified fallback from choosing the next larger supported layer.

**Consequence:** A conforming fallback no longer conflicts with the published expected value, and the mandated read/layer combinations have defined expectations.

**Bounded repair assessment:** The requested repair is present in both affected oracles. No further blocking repair is identified.

### F-G0-76 — Accounting committed before send

**Earliest owner:** D4 evidence §2.3 and §4.11 CM-8; D4 §13.1 and §6.2.  
**Disposition:** **Closed at specification-design level.**

D4 §13.1 retains the size-only entry’s commitment before handover to the send owner and adds:

> If that entry cannot commit, the caller gets `release_unavailable` and nothing else, and the operation's recorded outcome and result record are unchanged, so a retry returns the result (§6.2).

Evidence §2.3 defines failpoints at the size-only accounting commit. CM-8 requires:

> the transport tap sees nothing for that call until the entry commits

It also checks accounting failure, preservation of the established write outcome and result record, and a retry whose accounting entry commits before send. Under evidence §1, these cases exercise the real owners; failpoints control faults without replacing the accounting owner.

**Counterexample trajectory checked:** Move the accounting append after the acknowledgement’s transport write. Stall that append with `account.hold_commit`.

The tap now observes the acknowledgement while the entry remains uncommitted, directly violating CM-8(a). Final accounting equality can no longer conceal this ordering mutant. Separately, fail the entry and mutate the write’s established result into a delivery failure; CM-8(b)’s unchanged-outcome assertion rejects that variant.

**Consequence:** The specification now discriminates the after-send-accounting defect identified in F-G0-76, independently of eventual aggregate equality.

**Bounded repair assessment:** The requested temporal observation, failure case and named ordering mutant are present. This is evidence-design closure; no failpoint or mutant was executed during this review.

## 3. Other findings by earliest owning domain

### Retained D3 deployment-instance blocker — Profile 0.13 remains unbound

**Owner:** Profile §§3.2, 3.4–3.6 and §6; core §16; owner decisions D-125 to D-129.  
**Status:** **Blocking for the profile as a Gate 0 deliverable; unchanged.**

The profile still leaves the secondary machine, site, service endpoints and failure domains unnamed. It also leaves KMS recovery arrangements, the encrypted allocation and capture-path selection incomplete. P-2, P-3, P-8 and P-10 remain unrun.

**Counterexample trajectory:** Attempt the prescribed primary-node-loss recovery using only the profile’s present bindings. There is no named secondary endpoint from which to promote the standby and recover payloads and KMS state. Consequently, the required recovery and durability claims cannot be exercised against a bound instance.

**Consequence:** The profile cannot establish core §16’s Gate 0 feasibility requirements. Passing the D4 and evidence documents does not fill these instance bindings.

**Bounded repair:** Supply the retained owner bindings, provision the accepted allocation, select the capture path, complete the outstanding feasibility evidence and submit the resulting frozen profile and evidence for review. This record authorizes none of those operational actions.

### Retained nonblocking profile editorial inconsistencies

Profile §7 item 3 still names D4 0.10 and evidence 1.7 for operational closure; §6’s introductory P-6 summary still says:

> Not met: P-6, sustained as SC-P6-01.

The header binds the current companions, and §7 correctly distinguishes the ratified authority answer from operational closure.

**Counterexample trajectory:** A reader follows §7’s obsolete companion versions or reads §6’s historical challenge status as the current authority status.

**Consequence:** Navigation and status interpretation can be misleading, although the explicit current bindings and ratification resolve the ambiguity. These are nonblocking editorial issues, already noted in the preceding review.

**Bounded repair:** In a separately frozen revision, refresh the companion references and distinguish historical P-6 failure from the accepted mode replacement and outstanding operational evidence.

## 4. Editorial closure and inventory recount

The two editorial notes from package 1.10 §4 are repaired:

| Earlier note | Current disposition |
| --- | --- |
| `owner-blocked` incorrectly defined by waiting for D-123 | **Closed.** Appendix B now says the case runs once the owner supplies the value or binding named in its note. |
| C-12.1-10 retained “only its label waits on D-123” | **Closed.** The note now identifies DEC-1’s label assertion and says D-123 is decided. |

The three remaining `owner-blocked` rows concern class values, segment sizing and secondary-service bindings. They do not reopen D-123.

The recount is correct:

| Status | Rows |
| --- | ---: |
| Covered | 558 |
| Structural | 27 |
| Owner-blocked | 3 |
| Later-slice | 2 |
| Not-testable | 21 |
| **Total** | **611** |

No duplicate clause identifiers were found. C-13.1-8 is the sole added identifier; none was removed. C-13.1-7 now includes CM-8, and C-10.8-9 includes the component/layer reconciliation.

These counts establish arithmetic and identifier consistency, not execution or complete semantic coverage.

## 5. Change fidelity

All reconstruction ran in memory. Every “Was” passage occurred exactly once at its application step.

| Change map | Replacement pairs | Result |
| --- | ---: | --- |
| D4 0.11 → 0.12 | 7 | Exact successor bytes and hash |
| Evidence 1.8 → 1.9 | 11 | Exact successor bytes and hash |
| Profile 0.12 → 0.13 | 3 | Exact successor bytes and hash |

**No undisclosed successor differences were found relative to the supplied change maps.**

The profile’s changes are confined to its title and header history/companion bindings. They do not claim completion of its remaining obligations.

## 6. Operative-parent and discrimination assessment

Core §10.4.2 item 2 says:

> Both parts are recorded in the release accounting

D2 §7.3 distinguishes content limits from envelope accounting:

> `E` is bounded per response by the profile

and:

> enters only the release accounting `X`

The revised documents retain that distinction. Acknowledgements have zero content; their envelopes remain measured release. CM-8 complements CM-1 and CM-5 by checking ordering rather than relying on their aggregate sums.

| Parent obligation | Assessment |
| --- | --- |
| Core §10.4.2 item 1: layered reads | D4 now defines `get_context`’s component projections and complete fallback. CM-6 supplies distinguishing inputs and expected layers. |
| T169: content/envelope bounds and accounting | Retained T17, CM-1 and CM-5 cover bounds and accounting; CM-8 closes the identified ordering gap. |
| T170: reference reuse requires shown availability | Reuse remains disabled. CM-2 and T149 retain restart, unknown-state and compaction coverage. |
| T171: writes echo nothing | CM-3 retains first-call and retry assertions; acknowledgement envelopes remain accounted. |
| T172: assembled-mode qualification | No runtime is qualified by this package. Configuration alone cannot enable assembled mode. |
| T173 / D2 §10.7: context-cost measurement | Reference-token release accounting, calls, setup cost and unknown compactions remain represented. No model-input guarantee is inferred. |

I found no additional blocking inconsistency in the examined D4/evidence surface. The class/calibration values and profile feasibility evidence remain outstanding under their existing owners; this review does not supply them.

## 7. Recorded tensions and coverage limits

The local tension search covered the bound owner records, the package 1.10 review, affected D1/D2/core sections, the 6.25 review, SC-P6-01 revision 2, and targeted workplan-index and semantic-history entries, including predecessor authority names. Native issues and original conversations were not accessed; no issue connector was available in the active tool inventory.

| Recorded matter and asserter | Relevant recorded entries and review limit |
| --- | --- |
| **SC-P6-01**, raised by Claude AI and sustained by Codex AI | The challenge record concerns the demonstrated Codex path under the old allocation. The 6.25 review records a design answer with ratification then pending. The subsequent owner ratification makes that replacement operative while retaining descendant and operational closure. This review closes the specified descendant defects, not runtime qualification. |
| **F625-01**, asserted by Codex AI | D-135 retains nonblocking editorial debt in D2’s grouped unit cell. No new unit interpretation is adopted here. |
| **F621-01**, asserted by Codex AI | Retained open and nonblocking in the ratification chain. The evidence distinguishes same-resource-outcome comparisons from honest resource-status differences; operational qualification remains unestablished. |
| **SC-G0-01 / D-123** | The owner accepted exactly the three named surfaces. The package does not obtain acceptance for additional D1 §11 surfaces. |
| **F-G0-74 to F-G0-76**, asserted by Codex AI | Their original blocking dispositions remain historical evidence. The successor-specific documentary dispositions are in §2 above. |
| Earlier probe and historical-reconciliation limitations | Carried by the predecessor review; raw-probe closure and the complete historical chain were not reassessed. |

The workplan index contains stale predecessor summaries alongside current ratification entries. It remains navigation evidence; the hash-bound ratifications govern.

## 8. Deliverable decisions

| Deliverable | Decision |
| --- | --- |
| **D4 specification 0.12** | **PASS as a Gate 0 bounded specification deliverable, within the stated documentary review coverage.** F-G0-74 is closed; the accounting-failure addition is coherent with the retained delivery/result distinction. |
| **Evidence specification 1.9** | **PASS as a Gate 0 executable evidence specification, within the stated documentary review coverage.** F-G0-74 to F-G0-76 are closed at evidence-design level. |
| **Profile 0.13** | **NO-PASS as a Gate 0 bound profile.** Required owner bindings and feasibility evidence remain open. |
| **Change-map fidelity** | **PASS.** |
| **Appendix B recount and identifier uniqueness** | **PASS for those mechanical properties only.** |
| **Gate 0 overall** | **Not passed.** |

These are technical review decisions. They do not ratify the candidates, authorize implementation or deployment, qualify any runtime, or turn specified but unexecuted cases into passes.

## 9. Questions for the owner

1. Do you accept and ratify D4 0.12 and evidence 1.9 at the reviewed hashes?
2. What secondary machine, site, service endpoints and shared failure domains should the profile bind?
3. Where will KMS recovery credentials and off-node unseal material be held, and what provisioned encrypted allocation will satisfy D-127?
4. Which capture option is selected, and does the owner confirm the author’s interpretation of D-130?
5. When will the consolidated proposal/D-1–D-100 confirmation and remaining Gate 0 acceptance record be supplied?

## 10. Execution, claim limits and persistence

**Executed:** Read-only hashing, document inspection, targeted searches, complete in-memory change-map reconstruction and inventory counting. No product test, mutant, integration, probe or comparative study was executed.

**Materiality basis:** Whether the revised package supplies an unambiguous layered-delivery contract and discriminating evidence for the accounting order, while preserving accepted content/envelope semantics and authority boundaries.

**Realized-result envelope:** This review prepares documentary gate evidence. It establishes no measured UPMS correctness, retrieval quality, context economy, compaction behavior, durability, security, capacity or performance result. Counterexample trajectories are analyses of plausible concretizations, not observed product defects.

**Variants:** One successor package was reviewed against its three supplied predecessors. No product or model variants were run or selected. Earlier author trial counts and selection history were not reconstructed.

No product behavior, retention policy or accepted authority was changed. Historical memory supplied review-method guidance only; current authority and findings were checked against the repository sources above.

This final message is the complete review record for `workplans/active/UPMS_Gate0_Specification_1_11_Independent_Review.md`. The caller performs persistence. Revisit these decisions if the reviewed bytes change, the operative parents change, or implementation evidence exposes a surviving counterexample.

