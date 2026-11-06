# UPMS Gate 0 Specification Package 1.5 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed in this session.

**Date:** 6 November 2026, America/Chicago.

**Reviewed file identities:** Paths below are relative to `workplans/active/`, except those explicitly marked repository-root. Hashes identify inspected bytes, not acceptance.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_1_5.md` | `f78633152ccb3b0077ba8f76ba90464fda3b4cacc9cf902d5cbb2af52fde0b8a` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_5.md` | `371d0b1cc0f939f0b9bc94a9c05fdbdbdc6fce438ccdc23b1ae6ce0c76aa4abc` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` | `790ffd765376dacb0b90b0c658d4b8fa180963220b0fc7611fc4cd1bd72aaf21` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` | `465acb17e6c3f80637ec4a40470f9585ae134975cde545c6d1bcaa6df45041bf` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |
| `UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md` | `2f7d25814aaa045e95902a13d6e5feaaf8be418ac27b293e4627e90f43d77e58` |
| `UPMS_Gate0_Specification_1_4_Independent_Review.md` | `d46b57786f09319cf997365a97736ceccacdce9d4c3ecdcdf2ca89a3ca8939be` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_5_Change_History.md` | `e568b02abe34d2c4f9ad922b305be1feed0da888be2b7d35c53e7fe56b7b9efa` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_4.md` | `16d1b827ce899a1238da749dad3a7b92e0f3edc148f43a914f76698cc9722665` |
| `UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md` | `99c54e534a2e610360eacc2ce70ca6b1892d610191c6c2ee1923958611b34b03` |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| Repository-root `AGENTS.md` | `9aa6e0b0d9b0fb92cfc629ed05da6b222d0150830f13e749d2799b4190e0e1e4` |
| Repository-root `workplans/README.md` | `ec86d84c55a5e43983eee0d32e8722164e9c15e2c2c1380b1bdfc1162208cbfe` |
| Repository-root `history/SEMANTIC_EVOLUTION.md` | `2d8f998f080102e59a79bc1d2256d05fed6f960811b794f963b48a40ca0cfdae` |

**Procedural and historical sources:** Paths below are relative to `/home/samjin/.codex/`. Memory supplied review-process guidance; material conclusions were checked against the current repository texts.

| File | SHA-256 |
| --- | --- |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Parts read and not read:** I read the request first and `AGENTS.md` before substantive review. I inspected evidence 1.5’s main text, including every V- and W-extension, D4 0.9 throughout, profile 0.7, the predecessor review, the complete 1.5 change history, both ratifications, D-121/D-122 and proposed D-123.

Appendix B received targeted semantic inspection and a complete mechanical ID/status recount. I did not independently re-derive all 608 mappings. Complete predecessor bytes were used for reconstruction; evidence 1.4 was not independently re-reviewed throughout. Evidence 1.5’s Appendix A was not freshly inspected.

The retrieval-and-scale annex was read throughout. Core inspection was targeted, particularly §§6.3, 6.6, 7.3.4, 8–9.4 and 15.2–18.1. D1 inspection concentrated on §11’s product-scope marking and §§13–16; D2 inspection concentrated on §§9, 10 and 14. Other parent sections were not freshly audited in full. Numerical proofs, sample-size calculations and statistical procedures were not independently reproduced.

The anonymous-review, checking, mathematics and Slice 4 annexes, original owner conversations and complete historical review chains were not substantively re-reviewed. Native issues were not inspected; no native issue-search connector was available. Embedded references were not recursively hash-verified. No implementation, running integration, generator, dataset, KMS deployment, storage installation or backup service was examined.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`; actual HEAD was `18dc3450ffd7b0c83d0069a1f9c7efbcf083a3df`, rather than the stated `b136960`. The intervening commit changes only `workplans/README.md` and `history/SEMANTIC_EVOLUTION.md`. The review-package files match their requested hashes. HEAD remained unchanged.

**Integrity:** Before substantive review, `sha256sum` verified the request and all 13 files it directly binds: **all 14 checks matched**. Completion verification repeated all 14 successfully.

**Reviewer continuity:** I am the same reviewer and family as the reviews of packages 0.1 to 1.4, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques. **This review is not blind.** I am outside the author’s Claude family. Repeated exposure creates anchoring and common-mode limits. No subagents were used.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. The software-implementation skill was applied for D4 evidence review.

**Evidence status:** Documentary falsification by Codex as an AI reviewer. Counterexample trajectories below are constructed cases, not observed UPMS failures.

## 1. Serious Challenge

### SC-G0-01 — Product-scope acceptance remains owner-open

**Earliest owner:** D3/product-scope binding, constrained by D1 §11 and the owner’s ratification boundary.

D1 1.20 §11 marks the relevant product surfaces:

> beyond the requested deliverable

Core 6.21 §17.2 states:

> Technical review cannot accept any of these on the owner's behalf.

The D1/core ratification, §3, states that these marked surfaces:

> are not accepted by this record.

Proposed D-123 remains explicitly **“not decided”**.

**Counterexample trajectory:** The owner accepts neither D-123 nor a compatible alternative. Implementing its three surfaces exceeds accepted product scope; omitting them fails corresponding required Slice 1a-core behavior.

**Consequence:** Technical review cannot close this authority boundary.

**Bounded repair:** The owner accepts the exact three-surface proposal, accepts a compatible revision, or routes an alternative through D3 in a bound decision record.

**Status:** Retained, open and accurately disclosed by the package. No new Serious Challenge to accepted D1, D2 or D3 was established within this review’s coverage.

## 2. Findings by earliest owning domain

### F-G0-55 — W-8 asserts a retraction-terminal refusal that its cited contract does not specify

**Earliest owner:** D4 evidence specification.

**Affected:** Evidence §4.10 W-8; Appendix B N-8.

W-8 requires:

> Lift a non-suppressed item; cancel a completed or cancelled deletion; correct a retracted revision → typed refusal, nothing committed.

Its cited D4 §5.2 `control` constraint is:

> Transitions validated by the core (§12)

That requires validation against the operation’s contract; it does not define additional forbidden transitions.

D4 0.9 §12.3 specifies:

> On an event: a replacement creates a new event revision with `prior_revision`; a retraction creates a retraction control.

Operative core 6.21 §6.3 states:

> A principal can retract or correct their own attributed statement (`write`).

Neither section declares an event revision terminal for later correction merely because it has been retracted. Retraction is not deletion, and the retained event and its history remain distinct from any later replacement.

**Counterexample trajectory:**

1. The owner records an event revision R.
2. By direct entry, the owner retracts R. The retraction control and history are retained; R is not deleted.
3. With a fresh request identity, matching revision preconditions and unchanged authorization, the owner submits a replacement correction targeting R.
4. An implementation follows §12.3 by appending a replacement revision with `prior_revision = R`, retaining the retraction/history and applying the correction barrier. W-8 rejects this behavior solely because R was retracted.

The supplied texts do not establish W-8’s mandatory refusal for that trajectory. This does not justify substituting an unconditional acceptance oracle for every possible post-retraction request; it establishes that the negative oracle needs an operation-specific contractual basis.

There is also a retry boundary in the cancellation branch: after a successful cancellation, the deletion is `cancelled`. An exact retry of that successful request must preserve D4 §6.2:

> Same `request_id` and same argument digest returns the first result

W-8’s cancellation negatives should explicitly use fresh request identities and distinguish them from such retries.

**Consequence:** A conforming correction implementation can fail the specified negative case, while an implementation adding an unsupported terminal-state restriction can satisfy it. Appendix B N-8’s `covered` status therefore rests on an unjustified oracle.

**Bounded repair:**

- Replace the retracted-revision negative with a transition whose refusal the operative contract actually defines.
- For example, use a fresh `cancel_deletion` request at or after the scheduled deletion’s `execute_at`, with the specified `deletion_too_late` result under D4 §§12.6 and 18.
- Separate fresh transition attempts from exact-request retries.
- If terminality after retraction is intended, propose that rule separately in D4 and review its compatibility with core §6.3 before testing it as governed behavior.

**Status:** Blocking evidence-specification defect. This is author-repairable; it cannot be waived by making the evidence decision conditional only on D-123.

## 3. Closure of F-G0-54 and retained findings

### 3.1 F-G0-54 — Closed at specification level

Revised W-7 explicitly separates four trajectories: a foreign reference whose pages were not released to the presenting session; a forged or tampered reference; an incompletely released offer; and an exact retry of a successful second call.

Its retry oracle is:

> the first result, with no duplicate record

It also states:

> D4 defines no single-use rule for offers, so reuse under a different request is not asserted either way.

This repairs the identified conflation. D4 §12.1 step 1 requires acceptance only after:

> every page of the offer was released to the caller

D4 §6.2 separately preserves the first result for identical request identities and logical arguments. W-7 now preserves both duties and agrees with X28’s committed `record_coordination` retry.

The added incomplete-pagination negative tests a stated precondition. The revision introduces no single-use offer contract. **Execution remains outstanding.**

### 3.2 F-G0-51 to F-G0-53 — Closure retained

The relevant passages are unchanged from 1.4 and remain consistent with their operation-specific parents:

| Finding | Present assessment |
| --- | --- |
| F-G0-51 | V-18 uses a readable direct-entry target that the default-grant session cannot correct, with a stale revision and fresh request identity. Its `forbidden` result preserves authorization-before-revision checking. |
| F-G0-52 | W-10 separates the barred supersession target’s `not_found_or_unauthorized` from a barred decision basis’s `basis_invalid{absent_or_unreadable}`. |
| F-G0-53 | V-15 separately disables the language identifier, embedder and rule extractor and observes each processor’s input boundary. The identified processor-branch residual under F-G0-49 remains repaired at specification level. |

These are documentary closure decisions, not executed acceptance results.

## 4. Change fidelity, inventory and further sampling

### 4.1 Exactly the declared replacements reconstruct 1.5

I applied E.15.1 through E.15.3 sequentially to the complete bound predecessor **in memory**. Every old passage occurred exactly once. The reconstructed bytes matched evidence 1.5 exactly, with SHA-256:

`371d0b1cc0f939f0b9bc94a9c05fdbdbdc6fce438ccdc23b1ae6ce0c76aa4abc`

The evidence-specification changes are exactly:

1. Title.
2. Revision summary in **Kind**.
3. W-7.

No undeclared evidence-specification edit was found. W-8 is an unchanged residual, not a regression introduced by 1.5.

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

F-G0-50 remains closed. These counts establish inventory consistency, not semantic completeness or oracle correctness.

### 4.3 Operation-specific sampling

Parent checks included V-5, V-18–V-22, V-45, V-48 and W-5–W-8, W-10, W-15, W-16 and W-25.

Material observations:

- **V-5:** Current eligibility and allocation-sensitive delivery on retry agree with D4 §6.2.
- **V-19/V-20:** Logical-argument digest changes and retention of an initial error result agree with §6.2.
- **V-21/V-22:** Unauthorized supersession remains a recorded conflict; direct-entry curation exercises the separate authorized branch of §12.1.
- **V-45:** Missing insertion links or bases are checked against §§5.2 and 9.4.
- **V-48:** Release-record failures for the added read operations agree with §§10.8 and 13.1.
- **W-5/W-6:** The no-session-`manage` restriction and the three key-choice branches agree with §§7.3 and 12.1.
- **W-15:** Accepting a reported decision citing a retracted basis agrees with §12.1 check 1. Its projection label remains subject to D-123.
- **W-16/W-25:** The search consequence-class restriction and versioned query-analysis cache agree with §§10.1 and 10.9.
- **W-8:** Its retracted-revision refusal lacks the required operation-specific basis, as F-G0-55 explains.

This sample does not establish that every remaining extension has a correct oracle. Section 7 appropriately retains:

> **What it does not check:** whether the inventory is complete; an obligation with no row is never mutated.

A future mutation run cannot supply the missing contractual justification for an already identifiable oracle defect.

## 5. Recorded tensions and evidence limits

The tension search covered the bound package, predecessor review, revision dispositions, ratifications, D1’s dependency/open-challenge provisions, D2’s qualification/reopening provisions, and targeted searches of the workplan index and semantic history.

| Subject and recorded asserter | Recorded status and present assessment |
| --- | --- |
| **SC-G0-01**, Codex AI reviewer | Owner-open in the predecessor review and proposed D-123. Remains open. |
| **F-G0-54**, Codex AI reviewer | Blocking in the 1.4 review; Claude’s 1.5 disposition claims repair. The revised operative W-7 closes the identified defect at specification level. |
| **F-G0-49, F-G0-51–53**, Codex AI reviewer | Identified residuals/defects assessed as repaired in the predecessor review; relevant passages are unchanged and closure is retained within that scope. |
| **F-G0-50**, Codex AI reviewer | Previously closed; independently recounted here and still closed. |
| **F621-01**, Codex AI reviewer | Both ratifications retain it open. T148/T167 still separates equal-resource outcomes from the resource-outcome boundary; no executed qualification establishes closure. |
| **D-101 adequacy challenge**, recorded as asserted by Claude on the owner’s expanded requirement | D1 §13 records applicability to the larger requirement and binds it to core 6.17’s adequacy beyond its pilot envelope. This review establishes no larger-profile qualification. |
| **Declaration reliability, carried limitations and qualification affordability**, D1 §15 and D2 §14 | Remain empirical or owner-resource obligations. Planned procedures establish neither feasibility nor results. |

Native issues, original owner conversations and complete historical chains were outside the search’s coverage. The inspected records establish recorded assertions and dispositions, not an omission-free tension history.

Executed checks were read-only hash checks, textual inspection/search, inventory analysis and in-memory reconstruction. **No UPMS contract test, mutation run, feasibility probe, benchmark, generator audit or user study ran.**

The examined envelope was documentary conformance, oracle discrimination and change fidelity. Materiality was judged against authorization, lifecycle correctness, retry correctness, permitted processing, provenance and valid gate decisions. Runtime feasibility, empirical reliability, actual mutant detection and comparative benefit remain unexamined.

One successor evidence package was assessed against its predecessor and parents. No executable product variant was selected. Earlier author/subagent search and selection history remains unverified beyond the inspected disclosures.

No retention policy or product inspection surface changed. No file was edited, created, renamed or deleted, and no writing Git command ran. The invoking process is responsible for saving this record verbatim.

## 6. Gate 0 decisions

| Deliverable | Decision | Basis |
| --- | --- | --- |
| **Evidence specification 1.5** | **NO-PASS** | F-G0-54 is repaired, but F-G0-55 leaves an unsupported operation-specific refusal in W-8. |
| **D4 specification 0.9** | **PASS retained, conditional only on the owner accepting the exact three-surface scope proposed in D-123** | W-8 does not justify adding a terminal-retraction restriction to the governing correction contract. This retains the preceding bounded specification decision. |
| **Pilot profile 0.7** | **NO-PASS retained** | Concrete owner bindings and mandatory Gate 0 feasibility evidence remain absent. |

**Gate 0 remains unpassed.**

Core §16 requires a bound profile and profile-bound storage, KMS, backup/restore, recovery-log/off-site-copy and MCP principal/session/capture-path feasibility evidence. Core §18.1 places KMS, backup and restore feasibility before specification freeze. Profile §6 states:

> **None has been run.**

Owner-dependent closure remains:

1. A bound disposition of D-123’s three surfaces.
2. Host encryption state, capacity allocation, pilot lifecycle workload and maintenance concurrency.
3. Secondary services, endpoints, locations and shared failure domains; KMS recovery state, key versions and recovery credentials.
4. Capture-path and session-grant choices informed by feasibility probes.
5. Authorization and resources for installation, downloads and secondary/KMS probe work, followed by actual feasibility results.
6. A compatibility disposition if P-6 cannot establish remaining-input reporting and one allocation per model input.

Owner choices enable feasibility work; they do not demonstrate its success. Future Gate 1 acceptance tests also do not replace feasibility evidence required at Gate 0.

D-121 already names English and Chinese. D-122 freezes the procedure at Gate 0 and leaves owner-set evaluation values until after development calibration and before qualification. Those later values are not prematurely required here.

These technical decisions do not ratify candidates, accept the profile, authorize implementation or qualify a running system. A different owner disposition of D-123 requires affected review.

## 7. Questions for the owner

1. Do you accept the exact three-surface scope proposed in D-123? If not, which compatible alternative should D3 adopt?
2. Which secondary services, endpoints, locations and shared failure domains should be bound, including KMS recovery state and credentials?
3. Which host encryption state, capacity allocation, lifecycle workload and maintenance concurrency are accepted?
4. After feasibility probes, which capture path, session interpretation and default session grant should govern the pilot?
5. Once the instance is concrete, is the installation/download and secondary/KMS probe work authorized?
6. If P-6 cannot support the required context accounting, which D2/D3 compatibility decision should follow?
7. After calibration, which class, language and workload-family claims must qualify, at which limits and attempt schedule, with which generation and human-adjudication resources?

F-G0-55 requires an author-side evidence repair. It should not be deferred to the owner as permission to impose an unstated terminal-state rule.

