# UPMS D4 0.47 Backup Repairs Review (Astra)

**Reviewer / asserter:** Codex, OpenAI family; requested model GPT-6 Astra (`gpt-6-astra`). The serving backend was not independently attested.  
**Harness:** Codex, read-only shell inspection and Python checks performed in memory; no subagents.  
**Date:** 15 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific override. Software-design and software-implementation skills applied.

This review is outside the Claude author family. It consulted earlier OpenAI-family reviews and is not blind corroboration. No files were written, created, renamed or deleted. This response is the review record for terminal capture.

## 1. Files, hashes and scope

Paths below are relative to `workplans/active/`. All seven supplied hashes matched initially and at final verification.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_0_46_Backup_Repairs_Astra_Review.md` | `dbcbaa147b105480010720caaab740a9bdf1dd5b56da0e7a3fe50d19d72b5a3f` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_47.md` | `d4968b1d5d6369f19884159c3100bf595420614396499361044399c32f21e36c` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_47_Change_History.md` | `387e7a894dd32908d91bbe3bdf1494e8724124e5dc2a40f54533b5a59d99c0e3` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_49.md` | `35986be1532b0f0d934ad8cea7aed1f233a6407dfe01c0b9bf1966042b87f0d9` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_49_Change_History.md` | `7ed240fd651fe92ed3877ba59e8f260e460f1be2d707e5cb710f70ee99f3816c` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_53.md` | `f3e6eadda6535ea07dc787f6ca955f4609a4ab26833fd3e2d4ec199b4ceba786` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_53_Change_History.md` | `707c640f263f4355258ec97f34a8cdc900d09bd09b0db0ee19e1bd339c0e4b1a` |

The five backup-review inventories, from 0.42 through 0.46, and the core 6.29 review inventory supplied **63 distinct existing-file bindings**. All matched. Together with this package, final verification checked **70 files with no mismatch**. Those inventories are incorporated for unchanged supporting records; this does not imply complete substantive rereading.

Principal semantic inputs:

| File | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Owner_Decisions_Implementation_Startup_2026-11-08.md` | `d0712bbcffe62a13c783d9f278e11b731a1980914683235ab499b6b39287b0f0` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |

Scope: the two requested repairs; recovered-outcome evidence; restart, nested resolution and repeated restore; inherited findings; and exact replay and scope of all three change maps. Unchanged material was inspected selectively. Core 6.29 and annex 6.28 remain conditional parents.

## 2. SERIOUS CHALLENGE

**None newly established.**

The operative D4 repair removes SC-D446-01’s counterexample. The remaining blocker identified below belongs to the evidence specification: it retains an obsolete acceptance obligation contrary to the repaired D4 contract. It does not require changing D1, D2 or D3.

## 3. Finding

### F-D447-01 — Medium, blocking for the combined package: the evidence still requires committing an undecided entry without outcome evidence

**Owner:** Evidence specification, restore oracle and clause inventory.

**Exact locations:**

- Evidence Appendix B, **C-14.4-8**, line 1121.
- Evidence **T13(g)**, within the oracle at line 146.
- Evidence §1 principle 4, line 18, and Appendix B’s coverage/mutation definition, line 606.
- Conflicting current obligations: D4 §14.4 step 3, line 673; evidence **BK-10(c), (h)**, line 376.

C-14.4-8 still states:

> Undecided, no row, preconditions hold: commit applied and decision appended

It marks that obligation `covered` by T13(g). D4 §14.4 now expressly prohibits that inference **whether or not the preconditions hold**. BK-10(c) and the new BK-10(h) require the entry to remain unresolved.

**Concrete counterexample:**

1. A recovery cut contains configuration revision 0.
2. The retained log contains O1, a narrowing to revision 1, with its `commit` decision.
3. It also contains O2, a further narrowing prepared against revision 1, without a decision. The restored cut contains no outcome row for O2.
4. Replay applies O1. O2’s preconditions now hold.
5. A conforming D4 0.47 restore contains O2’s scope and records O2 in `unresolved_entries`; it appends neither `commit(O2)` nor `void(O2)`.
6. That conforming result fails C-14.4-8’s requirement to apply the commit and append its decision. Conversely, satisfying that row violates D4 §14.4 and BK-10.

T13(g) retains the associated old wording: after losing the second narrowing’s decision and restoring a cut preceding both operations, it says **both narrowings are in force in both restores**. It must distinguish the earlier-cut branch lacking the second outcome from promotion of a replica that actually retains its outcome row. Containment cannot be reported as recovery of that missing historical commit.

**Why this blocks evidence acceptance:** Appendix B is used to drive required clause-deletion mutations, not merely explanatory prose. Leaving an automatic-commit obligation marked `covered` can cause the evidence harness to demand precisely the behavior the repair forbids. The new BK-10 case does not reconcile that contradictory obligation.

**Bounded repair:**

- Replace C-14.4-8 with the current rule: without a decision or outcome row, contain the scope regardless of whether preconditions hold; record the unresolved entry and preserve it across restart. Map it to BK-10(c)/(h).
- Split T13(g)’s oracle:
  - earlier cut, no surviving outcome evidence for O2: retain uncertainty and containment;
  - promoted replica retaining O2’s committed outcome row: recover its commit and apply/reassert the narrowing.
- Preserve C-14.4-6’s genuine recorded-outcome branch and RL-1(n)’s intact-store control.
- Reconcile the corresponding mutation expectations.

This is an inherited evidence inconsistency newly identified here, not a claim that revision 1.49 introduced it.

## 4. Repair checks

### SC-D446-01: repaired at the documentary contract level

The classification now has durable representations in both `restore_record.unresolved_entries` and the `restore` operation’s replayable state. Section 14.2(d) excludes listed entries before its ordinary startup fallback and explicitly includes `restore_resolution`.

| Trajectory | Result required by D4 0.47 |
| --- | --- |
| Restore leaves O unresolved; restart while its preconditions hold | No execution, commit or void; containment persists. |
| Same, with failed preconditions | Same result; failure against the restored state supplies no historical outcome. |
| Later restore leaves resolution request R unresolved; restart before resolving R | R is excluded too; startup does not complete R or disposition its old target through R. |
| Intact latest store, ordinary pending operation, no restore classification | D-150’s ordinary startup rule remains applicable. |
| Owner resolution has committed, but its log decisions need completion | The recorded resolution supplies the owner disposition; the existing completion and acknowledgement rules remain applicable. |

BK-10(h) now stimulates the first three distinctions and retains RL-1(n) as the intact-store control. The prior restart counterexample no longer follows from the operative contract.

### Recovered outcome evidence: no circular success inference established

The phrase is sufficiently bounded **when read with the existing typed outcomes and replay rules**, rather than as an independent permission to trust any newly encountered row.

Sections 14.1–14.4 distinguish:

- an authenticated `commit` or `void` decision for the operation;
- its recorded canonical outcome row;
- a `disposition` decision or `dispositioned` row, which states no historical outcome;
- an unresolved entry, for which replay creates neither historical success nor historical failure.

The proposed circular trajectory fails under these rules:

1. Archive A supplies O without a decision or outcome row.
2. Restoring A leaves O unresolved.
3. That replay cannot manufacture O’s committed or void outcome row: §14.4’s row reconstruction applies to **decided** entries.
4. Archiving the resulting state therefore cannot turn the uncertainty into recovered historical evidence.
5. If the owner dispositions O meanwhile, a later archive carries a `dispositioned` outcome. Recovering it preserves `unresolved_historical`; it does not establish O’s success.
6. If a row was reconstructed from a genuine retained decision, its warrant is that decision. Being reconstructed does not itself invalidate it.

An archive signature authenticates the archived bytes and identity, not historical truth or freshness (§14.5). A restore record’s unresolved list and an archive’s closure metadata are not outcome evidence.

Conflicting or unreadable outcome evidence remains a containment case under §14.4. Recovery of R’s actual commit evidence is likewise distinct from inferring R’s success merely because it is a `restore_resolution`.

These are documentary deductions under the specified trusted-operator boundary. No runtime recovery experiment was performed. F-D447-01 identifies evidence text that still asks for the forbidden inference; it does not make that inference conforming D4 behavior.

### F-D446-01: repaired

C-14.1-15 now assigns reconciliation, residuals, copy attestations and continuity to `attestation`, while routing dispositions to `restore_resolution` operations and `disposition` decisions. It preserves the unrelated attestation coverage.

### Other interactions

The inspected repair does not change:

- R’s independent request binding and result, or conflict behavior when its target or choice changes;
- the requirement that R’s commit and the old entry’s disposition both be durable before acknowledgement;
- the separate identity, validation, confirmation and execution delay of a reissued request;
- archive decision-closure accounting, including dispositions;
- `unknown` archive closure and deletion-copy accounting;
- the distinction between unresolved-operation containment and the unproven-restore review.

No additional operative defect was established in those interactions.

## 5. Dispositions and remaining obligations

“Closed” below means the bounded documentary counterexample is removed; it does not mean implementation qualification.

| Finding | Disposition |
| --- | --- |
| **SC-D446-01** | **Closed for its original and nested restart counterexamples.** |
| **F-D446-01** | **Closed.** Attestation inventory corrected. |
| **F-D447-01** | **Open, blocking evidence acceptance.** Reconcile C-14.4-8 and T13(g). |
| **SC-D445-01** | Prior closure retained: R’s own request binding, result and replay are distinct from its target’s disposition. |
| **F-D445-01 / F-D444-02** | Prior closure retained: `unknown` closure can survive reconstruction, lifecycle transitions and later serialization. |
| **SC-D444-01** | Prior closure retained: disposed requests preserve their receipt across startup, replay and archive closure. |
| **SC-D443-01; F-D444-01, -03, -04** | Prior bounded closures retained: prefix acquisition, timeout boundary, provenance discriminator and publication wording. |
| **SC-D442-01 / F-D443-02** | Operative historical-inference and fresh-reissue repairs retained. F-D447-01 exposes an unreconciled evidence descendant. |
| **F-D443-04 / F-D442-08** | Previously repaired stimuli retained; BK-10(h) supplies the requested restart cases. |
| **F-D443-01, -03, -05; F-D442-01 through -07, -09 and -10** | Prior bounded closures retained; this was not a fresh exhaustive review of every original trajectory. |
| **F629-01** | External, low, nonblocking debt remains: core T177’s “no target was added” wording is weaker than its operative reconciliation rule. D4/BK-5 retain the stronger rule. |
| **F-D122-01 / F625-01** | External, nonblocking historical-label and unit-cell editorial debts remain with D1/D2. |

Gate 0, runtime conformance, provider qualification, calibration and the profile’s declared owner actions remain open. In particular, provider selection/sign-in, recovery-kit custody, outstanding probes and any optional replica provisioning are not completed by this review.

## 6. Change-map replay and scope

Every `Was` passage occurred exactly once at its replacement step. Sequential application in memory reproduced each successor byte for byte.

| Replay | Replacements | Result |
| --- | ---: | --- |
| D4 0.46 → 0.47 | 7 | Byte-identical |
| Evidence 1.48 → 1.49 | 10 | Byte-identical |
| Profile 0.52 → 0.53 | 3 | Byte-identical |

No unrecorded byte changes were found. The changes stay within the declared repairs, evidence additions and companion metadata. Profile 0.53 changes no operational binding.

Appendix B contains **736 unique clause identifiers**: 678 covered, 30 structural, 22 not-testable, 3 later-slice and 3 owner-blocked. The stated counts match. Counts establish inventory consistency, not semantic correctness or executed coverage.

## 7. Fresh search for recorded tensions

Beyond consulting the previous backup reviews, I freshly searched local `workplans/active/`, `workplans/archive/` and `history/` for current and predecessor D1/D2 identities, F-31, historical reconstruction/outcomes, `restore_unresolved`, SC-I2-01 and related finding identifiers. I inspected rename-following Git history for D1 1.22 and D2 1.11, the D1/D2 ratification records, D-150, semantic history, the core 6.25 closure ledger and selected original evidence-review entries.

| Recorded tension and binding | Inspected status entries and asserters |
| --- | --- |
| **TE-R20 / R-03**, retained evidence and historical semantics, now D1 1.22 F-31 | Astra’s core 6.25 ledger records closure through retained-evidence limits and versioned historical interpretation. These entries do not authorize invented operation outcomes. |
| **R64-04 / F62-07**, recovery closure, erasure and synchronous acknowledgement | Astra’s ledger records closed; the conditional optional-backup architecture changes the applicable protection mode, while retaining truthful recovery and copy-accounting obligations. |
| **SC-I2-01**, startup versus restore | Astra’s original review records the conflict. Claude’s D-150 record attributes the intact-state distinction to the owner; semantic history records ratification of its concretization. SC-D446-01 addressed the subsequent restart boundary. |
| **F-G0-33 / F-G0-37**, D2 §3.4 summary failure and post-detection containment | Codex’s original reviews raise the omissions; subsequent reviews record specification repairs through SUMM-1 and X4. These are documentary closures, not runtime qualification. |
| **F-D122-01 / F625-01** | Ratification records retain the editorial-debt dispositions reported above. |

Asserter identities are document-attributed; writing accounts and original owner conversations were not independently authenticated.

No connected GitHub issue tool was available. A fresh native issue query failed with `error connecting to api.github.com`. Native issues, unmatched terminology and exhaustive historical disposition chains remain coverage limits. The project PEM discovery root is absent.

Within this bounded search, I found **no new unraised defect in accepted D1 1.22 or D2 1.11**. F-D447-01 concerns evidence conformance to the D4 rule preserving historical uncertainty; no numerical-method change is implicated.

## 8. Decision and disclosures

**NO-PASS for D4 0.47 with evidence 1.49 and profile 0.53, conditional on core 6.29 and annex 6.28.**

Both requested 0.46 repairs are sound at the documentary level. The combined package remains unready for ratification because its required evidence inventory still demands an automatic commit for the same no-outcome, satisfied-precondition state that D4 and BK-10 require to remain unresolved. F-D447-01 supplies the concrete counterexample and a repair confined to the evidence specification.

**Material findings:** F-D447-01 is the new material finding. No new upstream Serious Challenge was established. Materiality was assessed against truthful historical outcomes and the ability of the required acceptance evidence to discriminate conforming recovery behavior.

**Realized results:** I produced hash comparisons, exact textual-replay results and inventory counts. I reviewed documentary summaries of earlier reviews and probes, not their underlying runtime records. I ran no UPMS backup/restore, outage, provider-retention, purge, cryptographic or performance experiment. This record is documentary gate evidence; implementation behavior remains unexamined.

**Variants:** I compared three predecessor/successor pairs—six specification/profile texts—and examined multiple hypothetical startup, restore and resolution branches. An exploratory inventory-count query was corrected to restrict itself to Appendix B and handle escaped table separators. No executable product variant, model/parameter search or held-out evaluation was run. Earlier authors’ complete selection histories were not reconstructed.

**Authority and persistence:** This response is designated for capture as the review record. It neither ratifies candidates nor changes accepted authority, passes Gate 0 or qualifies deployment. No product retention or projection change was made. Memory supplied review-process guidance only; substantive conclusions use currently inspected repository records.

