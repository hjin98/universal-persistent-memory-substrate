# UPMS Gate 0 Specification Package 1.4 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this session.

**Date:** 6 November 2026, America/Chicago.

**Reviewed file identities:** Paths below are relative to `workplans/active/`, except those explicitly marked repository-root. Hashes identify inspected bytes; they do not establish acceptance.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_1_4.md` | `7ff92422ba1b8b33210fb9edb247610ceec390ebaee9e29f3b27ce9ed5c4fc7e` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_4.md` | `16d1b827ce899a1238da749dad3a7b92e0f3edc148f43a914f76698cc9722665` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` | `790ffd765376dacb0b90b0c658d4b8fa180963220b0fc7611fc4cd1bd72aaf21` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` | `465acb17e6c3f80637ec4a40470f9585ae134975cde545c6d1bcaa6df45041bf` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |
| `UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md` | `2f7d25814aaa045e95902a13d6e5feaaf8be418ac27b293e4627e90f43d77e58` |
| `UPMS_Gate0_Specification_1_3_Independent_Review.md` | `14a164d4f11936bc4a0b6577e2c065c38f2bff1614c8a23ba21e7a71d45beaa6` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_4_Change_History.md` | `222875516100063e8507ec629e825ea8262d8c939dc024033c348e5c3d0cb195` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_3.md` | `a8ad700ee8152e840e7b54087c0a0fb007d3bbadb1c44f921ed2d6907d408a78` |
| `UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md` | `99c54e534a2e610360eacc2ce70ca6b1892d610191c6c2ee1923958611b34b03` |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| Repository-root `AGENTS.md` | `9aa6e0b0d9b0fb92cfc629ed05da6b222d0150830f13e749d2799b4190e0e1e4` |
| Repository-root `workplans/README.md` | `cdc27b6789bef4ffe695da5991835d391d7a551b3047a19b9c904f3314f2c8cc` |
| Repository-root `history/SEMANTIC_EVOLUTION.md` | `fbcf0bc63d83e963e499ef86eebdaf572e6c267441e43c6986f8766bcc8e40e3` |

**Procedural and historical sources:** Paths below are relative to `/home/samjin/.codex/`. Memory supplied historical review guidance; the UPMS conclusions below were checked against current repository texts.

| File | SHA-256 |
| --- | --- |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Parts read and not read:** I read the request first and `AGENTS.md` before substantive review. I inspected evidence 1.4’s main text, including every V- and W-extension, D4 0.9 throughout, profile 0.7, the predecessor review, the complete 1.4 change history, both ratifications, D-121/D-122 and proposed D-123.

Appendix B received targeted semantic inspection of affected mappings and a complete mechanical identity and status recount. I did not independently re-derive all 608 mappings. Complete predecessor bytes were used for reconstruction; evidence 1.3 was not independently re-reviewed throughout.

The retrieval-and-scale annex was read throughout. Core inspection was targeted, especially §§4.3, 5.4, 6.3, 7.3–7.4 and 16–18. D1 inspection concentrated on §§8–11, 13–16. D2 inspection concentrated on §§3–6, 10.3–10.6 and 14. Other parent sections were not freshly audited in full; numerical calculations and statistical arguments were not independently reproduced.

The anonymous-review, checking, mathematics and Slice 4 annexes, original owner conversations and complete historical review chains were not substantively re-reviewed. Native issues were not inspected; no native issue-search tool was available. Embedded references were not recursively hash-verified.

No implementation, running integration, generator, dataset, KMS deployment, storage installation or backup service was examined.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`, HEAD `b3dd3c0754f504ed3dcee04eb15e49f42aa5c40c`.

**Integrity:** Before substantive review, `sha256sum` verified the request and all 13 files it binds: **all 14 checks matched**. Completion verification repeated all 14 successfully. HEAD remained unchanged.

**Reviewer continuity:** I am the same reviewer and family as the reviews of packages 0.1 to 1.3, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques. **This review is not blind.** I am outside the author’s Claude family. Repeated exposure creates anchoring and common-mode limits. No subagents were used.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. The software-implementation and software-design skills were applied.

**Evidence status:** Documentary falsification by Codex as an AI reviewer. Counterexample trajectories below are constructed cases, not observed UPMS failures.

## 1. Serious Challenge

### SC-G0-01 — Product-scope acceptance remains owner-open

**Earliest owner:** D3/product-scope binding, constrained by D1 §11 and the owner’s ratification boundary.

D1 1.20 §11 marks the relevant surfaces:

> beyond the requested deliverable

Core 6.21 §17.2 states:

> Technical review cannot accept any of these on the owner's behalf.

The D1/core ratification, §3, states that the marked surfaces:

> are not accepted by this record.

Proposed D-123 remains explicitly **“not decided”**.

**Counterexample trajectory:** The owner neither accepts D-123 nor accepts a compatible alternative. Building its three surfaces exceeds accepted product scope; omitting them fails the corresponding required slice behavior.

**Consequence:** A technical review cannot close this authority boundary.

**Bounded repair:** The owner accepts the exact proposed three-surface scope, accepts a compatible revision, or routes an alternative through D3 in a bound decision record.

**Status:** Open, accurately preserved by this package. No new Serious Challenge to accepted D1, D2 or D3 was established within this review’s coverage.

## 2. Findings by earliest owning domain

### F-G0-54 — W-7 does not distinguish invalid offer replay from a required idempotent retry

**Earliest owner:** D4 evidence specification.

**Affected:** Evidence §4.10 W-7; Appendix B N-7; interaction with §4.8 X28 and the retained retry cases.

W-7 requires:

> X7-style: foreign, forged and reused offer refs → refused, nothing committed.

D4 0.9 §6.2 requires:

> Same `request_id` and same argument digest returns the first result

It also states:

> A retry with the same `request_id` and logical arguments but a new allocation or page is the same request: it returns the first result, delivered under the current allocation, with current eligibility checked at release (§13.1), paginated if the balance does not hold it.

D4 §12.1 step 1 requires that the second call carry the offer reference and key choice, and be:

> accepted only after every page of the offer was released to the caller

It does not make an otherwise valid idempotent retry a forbidden use of that reference. Evidence §4.8 X28 already specifies a committed `record_coordination` retry whose oracle is:

> The retry returns the first result

**Counterexample trajectory:**

1. A session receives every page of its key offer.
2. It submits a valid second `record_coordination` call with that `key_offer_ref`, its key choice, declarations and request identity Q. The call commits successfully.
3. With authorization and eligibility unchanged, it retries Q with identical logical arguments and a valid allocation. This necessarily presents the previously used offer reference again.
4. D4 §6.2 and X28 require the original successful result, with no duplicate operation. W-7’s unqualified reused-reference refusal instead requires refusal.

A negative case intended to exercise reuse under a *different* request must say so and identify the offer binding that makes that use invalid. The current row states neither distinction. A single-use offer policy cannot be inferred merely from the word “valid”; D4 does not specify its consumption or replay rules.

**Consequence:** The oracle conflates a required retry with an invalid replay. A conforming implementation can fail W-7, while moving offer-consumption validation ahead of idempotency could satisfy its refusal and break the retained retry contract.

**Bounded repair:** Separate the trajectories:

- Foreign and forged references remain negative cases.
- An exact retry of the successful second call must return its stored result under §6.2.
- Any negative reuse case must name a distinct request and an explicitly governed invalid binding or precondition. If the intended refusal requires a new single-use offer contract, propose that separately in D4 rather than introducing it through an evidence oracle.

**Status:** Blocking evidence-specification defect. The retry contract itself needs no change.

## 3. Closure of F-G0-51 to F-G0-53

### 3.1 F-G0-51 — Closed at specification level

Revised V-18 uses:

> a default-grant session sends `correct` on a readable direct-entry record, with a stale `expected_revision`, otherwise valid arguments and a fresh `request_id` → `forbidden`, with no current revision disclosed, not `revision_conflict`.

This now exercises an operation the session cannot perform on that readable record. D4 §4.4 excludes default-grant correction of direct-entry records, and §18 defines `forbidden` as:

> The caller can read the target but lacks the right for this operation

The stale revision gives a distinguishable later-check outcome; valid remaining arguments and a fresh request identity avoid confounding the authorization-order check with idempotency or other validation.

V-18 separately preserves `close_coordination`’s conflict behavior. That agrees with D4 §12.1:

> any other attempt is **recorded as a conflict**, not refused

The original incorrect forbidden-operation oracle is repaired. Execution remains outstanding.

### 3.2 F-G0-52 — Closed at specification level

Revised W-10 separates the barred supersession target from the barred decision basis.

For the latter it requires:

> refused `basis_invalid{absent_or_unreadable}`, identical to the refusal for an absent basis

D4 §12.1 check 1 requires:

> every basis record exists, is readable by the decider and is cited by exact revision; otherwise the commit is refused with `basis_invalid{reason}`

Its specified combined reason is `absent_or_unreadable`. W-10 now preserves that operation-specific result instead of substituting the generic target refusal. Its supersession trajectory separately uses D4 §7.2’s `not_found_or_unauthorized`.

The added prerequisites—completed key offer, declarations and resolvable exposure—make the intended barrier checks reachable. Execution remains outstanding.

### 3.3 F-G0-53 — Closed for the identified processor branches at specification level

Revised V-15 specifies:

> three runs, one per processor: remove that processor alone from `eligible_processors`

The processors are the language identifier, embedder and rule extractor. The harness traces each processor’s:

> **input boundary** (the call that would hand it content)

The oracle requires that the disabled processor’s input trace be empty while the still-bound processors receive content. It also names separate mutants:

> one per processor: its dispatch path ignores the scope configuration

This addresses both defects identified in 1.3: leaving the language-identifier and extractor branches unstimulated, and inferring nondelivery solely from absent outputs. It agrees with D4 §3.2:

> Only processors bound in the scope's configuration receive content

The previously identified residual under F-G0-49 is therefore repaired at the specified capture/indexing boundaries. This is not proof of complete processor-path coverage throughout a future implementation.

## 4. Change fidelity and further sampling

### 4.1 Exactly the declared replacements reconstruct 1.4

I applied E.14.1 through E.14.5 sequentially to the complete bound predecessor **in memory**. Every old passage occurred exactly once at its application point. The reconstructed result was byte-identical to evidence specification 1.4.

Thus the evidence-specification changes are exactly:

1. Title.
2. Revision summary in **Kind**.
3. V-15.
4. V-18.
5. W-10.

No undeclared evidence-specification edit was found. The change history’s dispositions accurately describe the three repairs, but do not resolve the unchanged W-7 finding.

### 4.2 Inventory recount

Appendix B still contains **608 unique clause IDs**.

| Status | Stated | Recounted |
| --- | ---: | ---: |
| `covered` | 550 | 550 |
| `structural` | 26 | 26 |
| `not-testable` | 20 | 20 |
| `owner-blocked` | 10 | 10 |
| `later-slice` | 2 | 2 |
| **Total** | **608** | **608** |

F-G0-50 remains closed. These counts establish inventory consistency, not semantic completeness.

### 4.3 Operation-specific sampling

Further sampling included V-14, V-19, V-21/V-22, V-45, V-48, V-65 and W-5/W-6/W-7/W-10/W-15/W-16/W-25.

Material observations:

- **V-21/V-22:** The unauthorized supersession remains a recorded conflict, while direct-entry supersession exercises the curator branch. These preserve D4 §12.1’s operation-specific distinction.
- **V-45:** The insertion-without-link-or-basis refusal agrees with D4 §5.2’s rendering fields and §9.4’s insertion contract.
- **V-48:** Release-record failures for `expand`, `get_context` and `get_overview` agree with D4 §§10.8 and 13.1.
- **V-65:** I did not infer that deletion status needs only ordinary read permission. Operative core §4.3 expressly includes `deletion_status` in the operation family requiring **“Own items: `write`; others' items: `curate`”**. The other-session refusal must be assessed under that parent guard.
- **W-15:** Acceptance of a reported decision citing a retracted basis agrees with D4 §12.1 check 1. The later label remains subject to D-123.
- **W-16:** Refusing `search{consequence_class: mutating_command}` agrees with D4 §10.1.
- **W-7:** The reused-reference refusal fails to preserve the required retry distinction, as F-G0-54 describes.

This sample does not establish that every remaining extension has a correct oracle. The author’s same-family verification remains author-side evidence.

Section 7’s limitation should remain:

> **What it does not check:** whether the inventory is complete; an obligation with no row is never mutated.

Its future mutation run is valuable, but cannot turn an already identifiable oracle conflict into a Gate 0 pass.

## 5. Recorded tensions and evidence limits

The tension search covered the bound package, predecessor review, revision dispositions, ratifications, D1’s dependency and open-challenge provisions, D2’s qualification and reopening provisions, and targeted searches of the workplan index and semantic history.

| Subject and recorded asserter | Recorded status and present assessment |
| --- | --- |
| **SC-G0-01**, Codex AI reviewer | Owner-open in the predecessor review; retained by proposed D-123 and the candidates. Remains open. |
| **F-G0-51 to F-G0-53**, Codex AI reviewer | Blocking in 1.3; Claude’s 1.4 change history claims repair. The identified defects are repaired at specification level, as §3 above explains. |
| **F-G0-49**, Codex AI reviewer | The predecessor retained its processor-branch residual. V-15 now repairs that identified residual; neither the inventory nor this sampled review proves omission-free coverage. |
| **F-G0-50**, Codex AI reviewer | Closed in 1.3; independently recounted here and still closed. |
| **F621-01**, Codex AI reviewer | Retained open by both ratifications. Evidence T148/T167 still distinguishes equal resource outcomes from a resource-outcome boundary. No executed qualification establishes closure. |
| **D-101 adequacy challenge**, recorded as asserted by Claude on the owner’s expanded requirement | D1 §13 records applicability to the larger requirement and binds the challenge to core 6.17’s adequacy beyond its pilot envelope. This review supplies no larger-profile qualification. |
| **Declaration reliability, carried limitations and qualification affordability**, D1 §15 and D2 §14 | Remain empirical or owner-resource obligations. Planned procedures do not establish their feasibility or results. |

Native issues, original owner conversations and complete historical chains were outside the search’s coverage. The inspected records establish their recorded assertions and dispositions, not an omission-free tension history.

Executed checks were read-only hash checks, textual inspection/search, inventory analysis and in-memory reconstruction. **No UPMS contract test, mutation run, feasibility probe, benchmark, generator audit or user study ran.**

The examined envelope was documentary conformance, oracle discrimination and change fidelity. Materiality was judged against authorization, permitted processing, provenance, lifecycle correctness, retry correctness and valid gate decisions. Runtime feasibility, actual mutation detection, empirical reliability and comparative benefit remain unexamined.

One successor evidence package was assessed against its predecessor and parents. No executable product variant was selected. Earlier author/subagent search and selection history remains unverified beyond the inspected disclosures.

No retention policy or product inspection surface was changed. No file was edited, created, renamed or deleted, and no writing Git command was run. The invoking process is responsible for saving this record verbatim.

## 6. Gate 0 decisions

| Deliverable | Decision | Basis |
| --- | --- | --- |
| **Evidence specification 1.4** | **NO-PASS** | F-G0-51–53 are repaired, but F-G0-54 leaves an operation-specific retry/refusal conflict in W-7. This is author-repairable and cannot be made conditional solely on an owner decision. |
| **D4 specification 0.9** | **PASS retained, conditional only on the owner accepting the exact three-surface scope proposed in D-123** | The evidence defect does not justify changing its coherent retry contract. This retains the preceding bounded specification decision, not a fresh exhaustive parent audit. |
| **Pilot profile 0.7** | **NO-PASS retained** | Concrete owner bindings and mandatory Gate 0 feasibility evidence remain absent. |

**Gate 0 remains unpassed.**

Core §16 requires a bound profile and evidence for storage, KMS, backup and restore with the recovery log and its off-site copy, and principal/session/capture-path feasibility for the bound Codex build. Core §18.1 places KMS, backup and restore feasibility before specification freeze. Profile §6 states:

> **None has been run.**

Owner-dependent closure remains:

1. A bound disposition of D-123’s three surfaces.
2. Host encryption and capacity allocation; pilot lifecycle workload and maintenance concurrency.
3. Secondary services, endpoints, locations and shared failure domains; recoverable KMS state, versions and credentials sufficient to recover the log key.
4. Capture-path and session-grant choices informed by feasibility probes.
5. Authorization and resources for installation, downloads and secondary/KMS probe work, followed by actual feasibility results.
6. A compatibility disposition if P-6 cannot establish remaining-input reporting and one allocation per model input.

Choosing services does not demonstrate feasibility. Conversely, unexecuted Gate 1 acceptance cases are expected in a Gate 0 test specification; their future execution does not replace feasibility evidence already required at Gate 0.

D-121 names English and Chinese. D-122 freezes the procedure at Gate 0 and leaves owner-set values until after development calibration and before qualification. Those later values are not prematurely required here.

These technical decisions do not ratify a candidate, accept the profile, authorize implementation or qualify a running system. A different owner disposition of D-123 requires affected review.

## 7. Questions for the owner

1. Do you accept the exact three-surface scope proposed in D-123? If not, which compatible alternative should D3 adopt?
2. Which secondary services, endpoints, locations and shared failure domains should be bound, including KMS recovery state and credentials?
3. Which host encryption state, capacity allocation, lifecycle workload and maintenance concurrency are accepted?
4. After feasibility probes, which capture path, session interpretation and default session grant should govern the pilot?
5. Once the instance is concrete, is the installation/download and secondary/KMS probe work authorized?
6. If P-6 cannot support the required context accounting, which D2/D3 compatibility decision should follow?
7. After calibration, which class, language and workload-family claims must qualify, at which limits and attempt schedule, with which generation and human-adjudication resources?

F-G0-54 requires no owner decision to preserve exact-request retries. Its bounded repair belongs in a new evidence-specification revision.

