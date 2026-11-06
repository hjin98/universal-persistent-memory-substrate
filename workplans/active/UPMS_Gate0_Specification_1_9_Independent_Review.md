# UPMS Gate 0 Specification Package 1.9 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this reviewing context.

**Date:** 6 November 2026, America/Chicago.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`; HEAD `47dff5a29a003b5d98fafb765bdf957cd01f41d9`. Both match the requested binding.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. Software-design and software-implementation review guidance was applied.

**File identities:** Paths in the following table are relative to `workplans/active/`.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_1_9.md` | `c167236d1a9c761915b446df859a11bc7ce244f7747cabd6bdf0e845a7ade984` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_10.md` | `480a238e2e6ad50a1f6c0771b6e3752acae0f6f2dddf9f738daa3df46145fd7d` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_10_Change_History.md` | `8e234879684c6727f0658903d9b2517eb4b773d73ee87dbff299df75b2d6e856` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_7.md` | `bb608558fbef45a9747b4a40c8da3a486f40a4439ed459edeac0a4f49e046389` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_7_Change_History.md` | `c8b625bf1a2350e02c2d1c641e3b6ee724dbc08ed4264c0f6ee0a4f98ae073f5` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_11.md` | `a1767ec5217e6844a0bab3c6830d565ad1d436fe19952320613eead201595f05` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_11_Change_History.md` | `e931917c7b306b345096c5e7492013a6c58e4b6b2342ddddc560709b51b997ea` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` | `790ffd765376dacb0b90b0c658d4b8fa180963220b0fc7611fc4cd1bd72aaf21` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_6.md` | `827271d79b9c637fb41e89756a2f446a2862bec10871a934c7fb01cf1023e0a5` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_10.md` | `7c5bb780015f04f091fba95f2c82ef7c6f18d080b1f0268fd19066c901c54976` |
| `UPMS_Gate0_Specification_1_8_Independent_Review.md` | `264a47d52e7a5548cb793098c32e2fcc8ef9d403534951a3076414ece76d4d58` |
| `UPMS_Candidate_6_25_Independent_Review.md` | `9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f` |
| `UPMS_Owner_Decisions_Gate0_2026-11-06.md` | `47b107fa8ed7f70b6310a504dde4081aaae26e52367188175dff4c72a95efac4` |

Additional repository sources received direct reading or targeted searches:

| Repository-relative file | SHA-256 |
| --- | --- |
| `AGENTS.md` | `5f6d9cac0fc192e525b83a76153b59b5ffecdddf5edaf03640bb2633aec1ed22` |
| `workplans/README.md` | `b198199430c1a29f1eecb21bc31a65779aafe8c569038302084e84b0c12025e4` |
| `history/SEMANTIC_EVOLUTION.md` | `967e9186f65e2eba417822a2f020a346742cfac5796beac6e0bbdb30cbd7fa27` |

Procedural and historical-guidance sources, relative to `/home/samjin/.codex/`:

| File | SHA-256 |
| --- | --- |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `skills/software-design/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-design/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Integrity:** I read the request first and `AGENTS.md`, then checked the request and all 17 directly bound files with `sha256sum` before substantive review. All matched. Completion verification repeated those checks; all still matched, and HEAD remained unchanged.

**Parts read and not read:** I read D4 0.10 and profile 0.11 throughout. Evidence inspection concentrated on the context-related cases, their retained extensions, integration and study requirements, coverage maps and affected Appendix B rows. All three change maps were processed completely for exact reconstruction; this is not a fresh semantic audit of every repeated inventory passage.

Parent inspection covered core §§8.2, 10.3–10.4, 14, T169–T173, §16 and remaining-closure provisions; D2 §2, §7, §10.7 and the D3 handoff/open questions; retrieval-annex R9, R17 and R18; and relevant D1 scope, operational-estimate, coverage and open-challenge provisions. Predecessor candidates were used for complete mechanical reconstruction and targeted comparison. Earlier reviews received targeted reading.

I did **not** freshly audit the complete core, D1, D2, retrieval annex, unrelated evidence cases or every inventory row’s semantic coverage. I did not inspect the anonymous-review annex, original proposal, complete historical finding chains, native issues, original owner conversations, probe revision 3 or its raw artifacts, installed runtimes/tokenizer files, services, credentials or implementation. These sources were not recursively audited.

**Reviewer continuity:** I am the same reviewer and family as the reviews of Gate 0 packages **0.1 to 1.8**, core **6.22 to 6.25 with D2 1.8 to 1.11**, the **D2 1.4 to 1.7** reviews, the **6.18 to 6.21** reviews, the **6.4 to 6.8 and 6.12 to 6.17** reviews, the **6.11 cross-check** and the **three design-note critiques**. **This review is not blind.** I am outside the author’s Claude family. Repeated exposure creates anchoring and common-mode limits. No subagents were used.

**Evidence status:** Read-only documentary conformance review. Counterexamples and mutants below are constructed, not observed UPMS failures. No product test, probe, tokenizer operation or inference ran. Memory supplied historical review guidance only; current decisions rest on the inspected repository texts.

## 1. Serious Challenges first

**No new Serious Challenge to accepted D1, D2 or D3 is established within this coverage.**

The ratification’s §3 confirms the content-only choice through D-134 and orders descendant reconciliation through D-136. Its §4 states:

> SC-P6-01 is answered for accepted-current authority by core 6.25 with D2 1.11

That design-level disposition is operative. I do not sustain the superseded per-input allocation as a requirement for Codex.

The remaining defects below belong to the unaccepted D4 deliverables and their evidence. They do not require weakening or reopening the ratified context modes.

## 2. Findings by earliest owning domain

### F-G0-69 — D4 specification and evidence: the retained whole-send bound has not been reconciled with the separate envelope

**Owner:** D4 0.10 §13.2; evidence 1.7 §4.9 V-60 and Appendix B C-13.2-11.  
**Status:** Blocking specification/evidence ambiguity.

Core §10.4.2 item 2 says the envelope:

> is not charged to the task's content allowance, and is always sent

D2 §7.3 explicitly makes every returned-context limit concern:

> `C` in the mode's unit (§2)

D4 §10.10 adopts that split. But §13.2 retains:

> a tool result is at most the returned-context limit, written with a 1 s timeout, after which it exits

Evidence V-60 requires:

> each send-owner write ≤ limit

Appendix B C-13.2-11 still describes the send-owner write as:

> ≤ returned-context limit, 1 s timeout then exit

**Counterexample trajectory:** Exhaust the task’s content allowance, then request a continuation. The required result has zero content and a nonempty bounded envelope. Interpreting the retained send limit as the effective returned-content limit makes the permitted whole write zero, contradicting the mandatory envelope.

Alternatively, take a response whose content exactly fills its class limit and whose envelope is nonempty. It satisfies the new separate bounds but fails the retained whole-write oracle. Reading “limit” as some larger transport limit would avoid that outcome, but no such replacement quantity is specified here.

**Consequence:** The handoff and acceptance oracle still conflate content size with whole-result size. An implementer must choose an interpretation or reserve an unstated envelope margin. The zero-content boundary makes the ambiguity material.

**Bounded repair:** Reconcile §13.2, V-60 and C-13.2-11 with the separate content and envelope limits. Derive any whole-write bound from both parts; retain the timeout and barrier behavior. Add a case that sends a nonempty envelope at zero content allowance and a case that fills the content limit while also sending an envelope.

### F-G0-70 — D4 specification and evidence: the layer contract is incomplete for several content-returning reads

**Owner:** D4 §§10.8, 11 and 19; evidence T17 and CM-6.  
**Status:** Blocking completeness gap.

Core §10.4.2 item 1 begins:

> Every read that can return content takes `detail`

D4 §19 correspondingly says:

> reads take `detail?`

But D4 §10.8’s concrete layer rules cover only `search`, `discover`, `expand` and `get_evidence`. They do not define the supported layers, defaults or layer-specific projections for `get_context`, `get_overview`, `get_history` and `explain_access`.

Evidence CM-6 stimulates:

> `search` and `discover` without and with `detail`; `expand` default and `full`; `get_evidence`

T17 enumerates the other reads for bounding, but does not specify the required operation-by-layer matrix.

**Counterexample trajectory:** An implementation accepts `detail` on every read, then ignores it on `get_history` and always returns complete revision text within the content cap. CM-6 never exercises that path. T17 can pass because sizes, envelopes and task draw-down remain correct. The agent’s request for a smaller layer has no defined, discriminated effect.

**Consequence:** A small response is not sufficient evidence of the layered interface. The package does not completely concretize or test the parent’s every-read duty.

**Bounded repair:** Define the meaningful layers and default for each remaining content-returning read, including how a requested smaller layer changes its result. Extend the layer cases across those operations. Include a mutant that accepts `detail` but ignores it on one otherwise omitted read.

### F-G0-71 — D4 evidence: write-acknowledgement accounting and several coverage claims lack explicit discriminating stimuli

**Owner:** Evidence §§4.3, 4.9, 4.11 and 5; Appendix B.  
**Status:** Blocking evidence-design gap.

D2 §14 requires:

> `C_ref` and `E_ref` measured for every result

Core T169 requires accounting equal to:

> the sum of every content part, envelope and push

CM-1 cross-checks accounting for reads and content-bearing mutations. CM-3 checks write acknowledgements for identities, status, counts, no submitted text and `C_ref = 0`. It does not assert that each acknowledgement’s envelope enters the task’s accounting.

CM-5 checks release-record sizes and the task sum, but its stimulus does not expressly require acknowledgement-only writes. D4 §13.1’s concrete recording procedure begins:

> For every response that carries memory content

D4 §10.10 still requires the size accounting; the narrower §13.1 procedure is therefore an important path to discriminate, rather than permission to omit acknowledgement costs.

**Counterexample trajectory:** Implement correct content bounds and no-echo acknowledgements. Account for all read and preview envelopes, but omit ordinary write-acknowledgement envelopes from `X`. Run CM-1 on its stated read/content-bearing paths and CM-5 on a read-only measured task. CM-3 passes because the acknowledgements contain no submitted text. I-6 reports a context-cost value without an explicit independent accounting assertion for those omitted acknowledgements.

**Consequence:** The specified fixtures permit an undercount of precisely the additional envelope traffic that D-134 requires measured.

There are further bounded discrimination gaps:

- **V-5** changes eligibility and uses `max_content` 200, but does not establish that the remaining eligible offer necessarily exceeds 200. The eligibility assertion can discriminate verbatim replay while a pagination-disabled mutant survives a fixture whose remaining result fits.
- **C-10.5-17** claims coverage of `status`, `sizes`, `bounds`, `next_calls[]` and served `detail` through CM-1/CM-6. Those cases do not explicitly assert the correctness of the reported `bounds` values or the served-`detail` field.
- **CM-2/T149** explicitly cover same-window reuse, discard, resume, fork and compaction. A restart-specific reuse mutant has no explicit restart stimulus, although core T170 names restart and unknown state.

**Bounded repair:** Require a measured task containing acknowledgement-only writes and retries, with the oracle independently capturing every outbound envelope and reconciling the task sum. Name an acknowledgement-envelope omission mutant. Make V-5 force overflow after eligibility filtering; assert envelope fields against independently known bounds and requested/served layers; add restart and unknown-state refetches.

These are evidence-specification repairs. They do not establish that a running implementation currently has any of these defects.

### F-G0-72 — D4 evidence binding: the document still explicitly binds the predecessor specification and profile

**Owner:** Evidence 1.7 header and associated applicability metadata.  
**Status:** Blocking binding inconsistency.

The Kind line identifies D4 0.10, and Appendix B identifies its inventory as D4 0.10. However, the explicit binding remains:

> **Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` ("profile §n").

**Counterexample trajectory:** A harness or reviewer follows this explicit binding to resolve “D4 §10.10.” It loads the predecessor’s per-input allocation and `reserve_context` requirements while evidence T17 expects tool-mediated operation and `unsupported_in_slice`.

**Consequence:** This hash-bound deliverable supplies conflicting identities for its subject and instance. The correct Kind line and inventory do not remove the contradictory binding.

The retained statements that D-123 remains a proposed, undecided prerequisite are also stale. D-123 is decided in the bound owner-decision record. This does not invalidate genuinely deferred calibration or feasibility obligations.

**Bounded repair:** Bind D4 0.10 and profile 0.11 consistently. Reconcile D-123-dependent status text and inventory applicability with the recorded decision, preserving the exact three-surface acceptance boundary and all unrelated open obligations.

### F-G0-73 — D4 profile: P-6 still imposes the superseded refusal rule

**Owner:** Profile 0.11 §6, P-6 pass condition.  
**Status:** Blocking profile inconsistency.

Profile §3.2 correctly binds tool-mediated Codex operation with reuse off. Section 7 item 3 correctly distinguishes accepted-authority resolution from operational closure.

But P-6’s pass condition still says:

> If either is unavailable, **every agent-facing read** is recorded as unavailable with Codex (D4 §10.10, reading R-9)

Core §14.1 now states:

> Codex through MCP is **tool-mediated**

D4 §10.10 likewise specifies tool-mediated service rather than refusal for missing remaining-input information.

**Counterexample trajectory:** Apply the profile’s existing P-6 observation: remaining input and per-input reservation are unavailable. Following the retained pass condition makes every agent-facing read unavailable, while following §3.2 serves bounded tool-mediated results.

**Consequence:** The profile simultaneously enables the ratified replacement and directs its predecessor’s disabling outcome. D-136 reconciliation is incomplete.

**Bounded repair:** Preserve P-6 as historical evidence against assembled-mode feasibility for the tested Codex interface. Replace its prospective service consequence with the accepted tool-mediated path and applicable I-6/CM evidence. Retain operational closure as pending.

## 3. Requested case and parent-coverage assessment

The following assesses the **specified discrimination**, not executed results.

| Case | Assessment |
| --- | --- |
| **T17** | Substantially improved: real MCP paths, sequential/concurrent calls, minimum content bounds, near/zero allowance, independent tokenization and atomic-draw-down mutants. It does not supply the missing every-read layer matrix or explicitly include ordinary write acknowledgements in its enumeration. |
| **RETRY-1** | Correctly separates logical identity from current delivery context, preserves stored outcomes after delivery failure, and charges redelivery to the current task. Its digest-membership and outcome-corruption mutants are appropriate. Acknowledgement-only retries should also join the complete accounting case. |
| **V-5** | Eligibility replay is discriminated. Pagination needs a fixture that necessarily remains oversized after the eligibility change. |
| **V-35** | Targets the correct distinction: direct entry does not inherit agent-only §10.10 bounds. The fixture should make clear which independent class, page and execution limits still apply; exemption from §10.10 is not exemption from every retrieval limit. |
| **V-49** | Appropriate atomic-boundary stimulus: two indivisible eight-token content results competing for ten remaining tokens. The asserted single content-bearing winner discriminates the named non-atomic mutants. |
| **I-6** | Correctly replaces per-input qualification with real-Codex tool-mediated checks, procedure/setup measurement and unknown-compaction handling. It needs the explicit accounting oracle and omitted-path stimuli in F-G0-71. |
| **CM-1** | Strong content/envelope split and exhaustion assertions. Extend the accounting population to acknowledgement-only outcomes. |
| **CM-2** | Correct reuse-off behavior; complete restart/unknown-state coverage explicitly. |
| **CM-3** | Appropriate no-echo mutant and zero-content assertion. No-echo does not establish envelope accounting. |
| **CM-4** | Appropriate refusal of assembled-mode enablement by configuration alone. It does not qualify OMP. |
| **CM-5** | Appropriate independent reference-token measurement and tokenizer-substitution mutants. Require a result population that includes zero-content acknowledgements and reconcile every outbound result with accounting. |
| **CM-6** | Appropriate whole-span/gist mutants for index results, but incomplete operation coverage: F-G0-70. |
| **CM-7** | Appropriate tool-definition, prompt-size, procedure-step and no-push checks. The unchanged setup/push distinction is preserved. |

Core §16 requires T169–T171 and T173 for Slice 1a-core, with T172 required for a runtime bound in assembled mode.

| Parent scenario | Package realization | Decision |
| --- | --- | --- |
| **T169** | T17, CM-1, RETRY-1, V-49 | Substantial, but incomplete layer/accounting discrimination and stale send-size oracle remain. |
| **T170** | T149, CM-2 | Reuse-off is correct; restart/unknown-state stimulus remains unspecified. |
| **T171** | CM-3 | Principal no-echo duty represented. Its accounting must also enter T169/T173 coverage. |
| **T172** | CM-4 | No runtime is bound in assembled mode. Positive assembled qualification is therefore not owed by this slice; refusal of unqualified enablement is appropriate. |
| **T173** | CM-5, I-6, §6.1, retained D2 qualification procedure | Outcomes, comparison-condition costs, calls, setup and unknown compactions are represented. Complete result-population accounting still needs the repair above. |

D-137 is otherwise respected: OMP remains an unqualified test candidate, and Codex remains the first integration. This review supplies no OMP qualification.

## 4. Change fidelity and Appendix B recount

All reconstruction occurred entirely in memory. Every “Was” passage occurred exactly once at its application step.

| Change map | Replacement pairs | Reconstruction |
| --- | ---: | --- |
| D4 0.9 → 0.10 | 26 | Exact successor bytes and bound hash |
| Evidence 1.6 → 1.7 | 19 | Exact successor bytes and bound hash |
| Profile 0.10 → 0.11 | 8 | Exact successor bytes and bound hash |

**No undisclosed successor differences were found relative to the supplied maps.**

Appendix B’s recount is arithmetically correct:

| Status | Rows |
| --- | ---: |
| Covered | 550 |
| Structural | 26 |
| Owner-blocked | 9 |
| Later-slice | 2 |
| Not-testable | 21 |
| **Total** | **608** |

No duplicate clause identifiers were found.

The advertised context-row replacements and additions are present, including the twelve replacement C-10.10 rows, C-10.5-17 and C-10.8-8. Exact reconstruction and correct arithmetic do not establish semantic completeness. C-13.2-11 retains the stale size interpretation, and several “covered” claims need the discriminating stimuli identified above.

## 5. Prior findings, authority and remaining Gate 0 closure

| Recorded matter | Current treatment |
| --- | --- |
| **SC-P6-01**, raised by Claude AI and sustained in earlier Codex reviews | Answered for accepted authority by the bound ratification. Descendant and operational closure remain incomplete; F-G0-73 identifies a retained predecessor rule. |
| **F625-01**, asserted by Codex AI | D-135 explicitly retains it as nonblocking D2 editorial debt. This package neither repairs nor worsens its operative unit definition. |
| **SC-G0-01 / D-123**, asserted in earlier reviews and decided in the owner record | The exact three-surface acceptance remains operative. Stale “awaiting decision” wording does not reopen that decision or accept additional surfaces. |
| **F-G0-67**, asserted by Codex AI | The current profile’s capacity row now says the synthetic ratio includes the table’s primary-key index and excludes demonstration of the complete storage arrangement. The documentary projection defect is repaired; capacity adequacy remains unverified. |
| **F-G0-66**, asserted by Codex AI | Probe revision 3 and raw telemetry evidence were not inspected here. No fresh operational closure assessment is made. |
| **F-G0-68 and historical proposal findings**, asserted by Codex AI | The broader historical reconciliation remains outside this review and is not made optional by this record. |
| **F621-01 and retained D1/D2 open questions** | No new runtime closure or owner disposition is supplied here. |

The tension search covered the bound ratification and decision records, relevant prior-review sections, D1/D2 open-question provisions, annex R18, and targeted workplan-index and semantic-history entries. Native issues and original conversations were not searched. Recorded authorship and owner quotations remain documentary assertions; I did not independently authenticate the conversations.

Gate 0 additionally retains the following closure obligations:

- Concrete secondary machine, site, endpoints and failure domains.
- Concrete KMS recovery, credential and off-node unseal arrangements.
- Provisioned encrypted UPMS allocation and the remaining storage choices.
- Bound capture-path selection and its coverage statement.
- Outstanding P-2, P-3, P-8 and P-10 evidence, plus incomplete required feasibility evidence.
- Proposal/D-1–D-100 confirmation, applicable historical reconciliation, product acceptance and required evaluation-freeze closure.

The conservative session-sharing fallback remains available. Proving isolated sessions is not mandatory where that fallback governs.

D-137’s post-calibration values remain deferred. Their absence is not, by itself, a newly introduced immediate Gate 0 blocker. Tokenizer identity/hash, class/task allowances, envelope/setup limits, `x_max`, `q_x` and qualification claims must receive their required later bindings.

## 6. Deliverable decisions

| Deliverable | Decision |
| --- | --- |
| **D4 specification 0.10** | **NO-PASS as a Gate 0 specification deliverable.** Reconcile the send-size contract and complete the every-read layer concretization. |
| **Evidence specification 1.7** | **NO-PASS as a Gate 0 executable evidence specification.** Repair the stale send oracle, incomplete discrimination and conflicting subject/profile bindings. |
| **Profile 0.11** | **NO-PASS as a Gate 0 bound profile.** Remove the superseded P-6 service rule; the retained feasibility and owner-binding obligations also remain. |
| **Change-map fidelity** | **PASS.** All three maps reconstruct exactly. |
| **Appendix B recount** | **PASS for arithmetic and identifier uniqueness only.** |
| **Gate 0 overall** | **Not passed.** |

The predecessor specifications’ PASSes do not transfer automatically to changed context contracts. Conversely, these findings do not revoke the owner’s ratification of core 6.25 or D2 1.11.

## 7. Execution, claim limits and persistence

**Executed:** Read-only hashing, file inspection, targeted searches, predecessor comparison, complete in-memory change-map reconstruction and inventory counting.

**Materiality basis:** Whether the package specifies and discriminates the ratified content/envelope guarantee, requested layer behavior, complete release accounting and correct authority bindings.

**Realized-result envelope:** This review prepares documentary gate evidence. It produced no empirical UPMS finding. Runtime enforcement, actual tokenizer behavior, retrieval outcomes, compaction behavior, storage/recovery feasibility and performance remain materially unexamined.

**Variants:** One successor package was reviewed against its three supplied predecessors. Constructed counterexamples are reasoning fixtures, not executed product variants or model trials. Historical author trial/selection counts were not independently reconstructed.

No retention policy, product inspection surface or accepted authority changed. Technical review does not accept additional beyond-deliverable surfaces.

**Persistence:** This final message is the complete review record for the invoking process to save at the requested path. I created, edited, renamed and deleted no file, and ran no writing Git command.

## 8. Questions for the owner

1. Which concrete secondary-node, KMS recovery and encrypted-storage bindings will close D-125 to D-127, and which capture option under D-129 is selected?
2. Does the owner confirm the dependency-wise interpretation of D-130? The later context-mode ratification expressly leaves that question unanswered.
3. Who owns completion of the consolidated proposal/D-1–D-100 confirmation and applicable historical finding reconciliation?
4. After calibration, which exact tokenizer/hash, budgets, cost-exceedance values, qualification claims and resources should bind the pilot? These remain later decisions under D-137.

