# UPMS D4 0.46 Backup Repairs Review (Astra)

**Reviewer / asserter:** Codex, OpenAI family; requested model GPT-6 Astra (`gpt-6-astra`). The serving backend was not independently attested.  
**Harness:** Codex, read-only shell inspection and Python checks performed in memory. No subagents.  
**Date:** 15 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific override. Software-design and software-implementation skills applied.

This review is outside the Claude author family. Earlier OpenAI-family reviews were consulted; this is not blind corroboration. No files were written, created, renamed or deleted. This response is the review record for terminal capture.

## 1. Files, hashes and scope

Paths below are relative to `workplans/active/`. All seven supplied hashes matched initially and at final verification.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_0_45_Backup_Repairs_Astra_Review.md` | `709d5011f70bb6d457a9bfd00744ca921f763e5b8724b27c8d3731ff1b16a052` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_46.md` | `154529a726316fadb1e3e2258d0cf5f244701f2d2e2c58e57bb121a87d51785c` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_46_Change_History.md` | `ca7d4e213b2e8c20174adeb2d920a887037868372e478c33f48c63ebe9edf0da` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_48.md` | `0da94ea9083e3940afcc6c1cad800a88fc57b116bf9f4268cd182f69e70dabb6` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_48_Change_History.md` | `2fa24784a96a3d953f83d02497eb0c3a009aeb0f92836b40c7436faf2e595de6` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_52.md` | `1170fe32b04d0fc4b7767e3ab91da89e3203cdcf038b1a04d97287d10d52315f` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_52_Change_History.md` | `f8c03766299d173a799d181b69d2871578a0a010a18a5a2e7e7aedc089a72d21` |

The four preceding backup reviews supplied **51 distinct existing-file hash bindings**. All matched, including at final verification. Their inventories are incorporated for unchanged supporting records; this does not imply that every supporting passage was reread.

Principal semantic inputs were also verified:

| File | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Owner_Decisions_Implementation_Startup_2026-11-08.md` | `d0712bbcffe62a13c783d9f278e11b731a1980914683235ab499b6b39287b0f0` |

Scope: the two repairs, their persistence and replay consequences, startup versus restore, outage acknowledgement, reissue, archive closure and deletion accounting, the three change maps, and the earlier findings carried by the 0.45 review. Core 6.29 and annex 6.28 remain conditional parents.

## 2. SERIOUS CHALLENGE

### SC-D446-01 — High, blocking: restore uncertainty has no explicit exclusion from the next ordinary startup’s automatic resolution

**Owner:** D4 startup/restore dispatch and persistence of unresolved historical outcomes.

**Exact locations:** D4 §14.2(d), line 628; §14.4 step 3, lines 672–679; §14.4 steps 4–5, lines 683–684. Evidence RL-1(n), line 149; X17, line 204; BK-10(c), (e), (g), line 376.

The startup rule says that **each unresolved operation entry** without a canonical outcome runs steps 3 and 4 against the current canonical state. The restore rule instead leaves an entry without a recoverable outcome `restore_unresolved`, prohibits deciding it `commit` or `void` against the earlier state, and requires an owner disposition.

These rules lack the material connecting case: **ordinary process restart after a restore has completed while some entries remain historically unresolved**.

**Concrete counterexample:**

1. Restore an earlier cut with an authenticated operation O whose decision and canonical idempotency row are unavailable. Its preconditions fail in the replay state—the existing X17 case.
2. Section 14.4 correctly contains O’s scope, appends no historical decision, and completes the restore with that scope still closed.
3. Restart the process before the owner dispositions O. No new evidence of O’s historical outcome has appeared.
4. Section 14.2(d) encounters O without a decision or row. Its fallback runs steps 3 and 4 against the restored canonical state.
5. The failed precondition now produces a canonical `void` result and a logged `void` decision.

A process restart has converted exactly the same historical uncertainty into a terminal historical outcome. The fact that the restored database is now the current database does not establish that O never applied before the loss.

The new `restore_resolution` kind inherits this problem. Let R’s operation entry survive a later restore, but neither R’s decision nor its canonical row survive. Section 14.4 correctly contains R as well. On a subsequent ordinary restart, §14.2(d) has no exception for that inherited uncertainty and attempts R through the ordinary commit/void path. Depending on processing order and the old target’s state, this can complete the old resolution or terminally reject it without the fresh owner disposition required by the restore rule.

This is a **contract conflict**, not a claim that every implementation must choose the unsafe branch. An implementation could preserve containment, but it must then supply the missing qualification to the startup instruction.

**D-150 does not establish the unsafe inference.** Its rationale depends on an intact latest canonical state: a committed operation necessarily left its row there. That premise does not hold for an operation already classified as historically unresolved by a restore. D-150’s original ordinary-startup case should remain unchanged.

**Bounded repair:**

- Make the existing restore-unresolved classification survive process restarts and dispatch those entries to the restore rule before the ordinary-startup fallback.
- Explicitly prohibit automatic commit, void or execution of those entries until sufficient recorded outcome evidence is recovered or the owner dispositions them.
- Apply this distinction to every operation kind, including `restore_resolution`.
- Use the existing restore record/containment ownership; no independent registry is required.

Extend X17 or BK-10 with **restore → restart before owner resolution**, covering both satisfied and failed preconditions. Add a nested case where R itself is unresolved at a later restore, then restart before resolving R. Retain the intact-store RL-1(n) control: it must still commit/void normally.

This is a newly identified integration defect, not a claim that revision 0.46 introduced the entire problem. It challenges D4’s concretization of the conditional core’s unresolved-operation rule; it does not establish a defect in D1, D2 or D-150’s stated intact-store premise.

## 3. Other finding

### F-D446-01 — Low, nonblocking: an evidence-inventory clause still assigns dispositions to `attestation`

**Owner:** Evidence specification.

**Exact location:** Evidence Appendix B, C-14.1-15, line 1087; compare D4 §14.1, lines 595–610.

C-14.1-15 still says that `attestation` entries carry replayable state for “reconciliation, residuals, attestations, continuity **and dispositions**.” Dispositions ceased being an attestation subject in 0.45; 0.46 represents the owner’s request as `restore_resolution` and the old entry’s outcome as a `disposition` decision.

**Concrete counterexample:** A conforming writer emits `restore_resolution(R)`, `commit(R)` and `disposition(O)`, with no disposition-bearing `attestation`. It satisfies the operative D4 schema but cannot satisfy C-14.1-15’s literal enumeration.

**Bounded repair:** Remove dispositions from that attestation clause and retain their coverage under C-14.2-15, C-14.4-31 and C-14.4-32. Preserve the existing reconciliation and residual assertions.

This does not invalidate the operative repair or require another representation.

## 4. Repair and interaction checks

### SC-D445-01: original request-binding counterexample repaired

R now has its own operation entry, request binding, allocated identities, result record and commit decision. Its canonical transaction separately writes O1’s dispositioned row.

For the original trajectory:

| Case | Documentary result |
| --- | --- |
| Crash after R’s canonical commit, before `commit(R)` | The intact canonical R row supports completion of R’s commit; the old row and R’s replayable state support completion of O1’s disposition. |
| Crash after `commit(R)`, before `disposition(O1)` | The new startup clause explicitly appends the missing disposition. |
| Restore a snapshot preceding R with the completed log | R’s binding/result and O1’s dispositioned row are recreated separately. |
| Retry R with identical logical arguments | Returns R’s original result, subject to the existing missing-result receipt rule. |
| Retry R targeting O2 | `idempotency_conflict`; O2 remains unresolved. |
| Retry R changing the choice to `reissue` | `idempotency_conflict`; no successor is authorized by that retry. |

BK-10(g) now stimulates these distinctions. Its startup-before-restore sequence must not be read as permission to reconstruct a historical commit when a later restore lacks both the row and decision.

### Log-first protocol and outage

R is subject to validation, identity allocation, local/off-site append, fenced canonical recheck and terminal decision. Its specific acknowledgement rule additionally requires the old entry’s disposition to be durable.

Consequently, if the enabled log copy becomes unavailable after `commit(R)` but before the disposition is durable there, **R must remain pending**, including on retry. Section 14.4’s explicit two-decision acknowledgement condition qualifies the generic §14.2 rule that normally returns the stored result once the operation’s own decision is durable.

Disabling the replica permits completion with local durability under the existing recorded-disable rule; it does not remove R’s requirement for both decisions.

I found no additional necessary contradiction in this interaction. The recovery implementation must preserve commit-before-disposition ordering when completing the two related entries.

### Later restore with R itself undecided

At the restore itself, the generic undecided rule applies correctly to R: no recovered row or decision means containment, not inferred execution.

A new owner resolution S setting R aside dispositions **R**; it does not establish R’s historical success or automatically disposition R’s old target. If S reissues R, the resulting resolution request is fresh and must validate the original target’s current state. Repeated resolution of an already dispositioned target returns its first disposition.

The unresolved integration issue is the subsequent process restart described in SC-D446-01.

### `--reissue`

The three identities remain distinct:

- the historical operation O;
- the owner’s resolution request R;
- the fresh successor request Q.

R durably binds the preallocated successor request identity. Q receives fresh allocated record identities and runs ordinary validation, preview/confirmation and, for bulk deletion, a new execution delay. Retrying R must not allocate another Q; retrying Q uses Q’s own identity.

No additional defect was established in these rules.

### F-D445-01: repaired

`archive_copy` now admits `unknown`, and lifecycle transitions preserve closure until evidence establishes a stronger value.

The legacy BK-5(f) branch can therefore reconstruct B as `unknown`, record the failed removal while its target is unreachable, and restore again without inventing `closed` or a known set of undecided positions. B remains listed in deletion accounting. The schema, inventory and projection rules now agree.

## 5. Dispositions and remaining obligations

“Closed” means the bounded documentary counterexample is removed, not runtime qualification.

| Finding | Disposition |
| --- | --- |
| **SC-D445-01** | **Closed for its original counterexample.** R’s independent binding, result, acknowledgement and replay are specified. Overall resolution acceptance remains blocked by SC-D446-01. |
| **F-D445-01** | **Closed.** Unknown closure survives the required failure transition and second restoration. |
| **SC-D444-01** | Original disposed-old-request startup/replay counterexample remains closed. SC-D446-01 concerns entries still unresolved after restore. |
| **F-D444-02** | The reconstruction and subsequent serialization defects are now closed at the specification level. |
| **F-D444-01, -03, -04; SC-D443-01** | Prior bounded closures retained: timeout boundary, provenance discrimination, publication wording and decision-closed prefix acquisition. |
| **F-D443-02 / SC-D442-01** | Original historical-inference and old-request receipt repairs retained. The restart-after-restore boundary remains open under SC-D446-01. |
| **F-D443-04 / F-D442-08** | Previously identified missing stimuli repaired; the new restart trajectory remains required. |
| **F-D443-01, -03, -05; F-D442-01 through -07, -09 and -10** | Prior bounded substantive closures retained. F-D446-01 identifies residual inventory wording associated with F-D443-03. |
| **F629-01** | External nonblocking debt remains: core T177’s “no target was added” wording is weaker than its operative reconciliation rule. D4/BK-5 retain the stronger rule. |
| **F-D122-01 / F625-01** | Nonblocking historical-label and unit-cell editorial debts remain with their owners. |

Runtime evidence, provider qualification, calibration and other declared gate obligations remain open. This documentary review does not close them.

## 6. Change-map replay and scope

Every `Was` passage occurred exactly once at its replacement step. Sequential application reproduced each successor byte for byte.

| Replay | Replacements | Result |
| --- | ---: | --- |
| D4 0.45 → 0.46 | 8 | Byte-identical |
| Evidence 1.47 → 1.48 | 11 | Byte-identical |
| Profile 0.51 → 0.52 | 3 | Byte-identical |

No unrecorded byte changes were found. D4 and evidence changes stay within the declared repair subjects. Profile 0.52 changes revision metadata and companion references without changing an operational binding.

Appendix B contains **735 unique clause identifiers**: 677 covered, 30 structural, 22 not-testable, 3 later-slice and 3 owner-blocked. These counts match the document. They describe designed coverage, not executed passes.

## 7. Fresh search for recorded tensions

Beyond reading the previous reviews, I freshly searched local `workplans/active/`, `workplans/archive/` and `history/` for:

- D1 1.22 and predecessors 1.20, 1.15 and 1.4;
- D2 1.11 and predecessors 1.7 and 1.3;
- F-31, historical outcomes, `restore_unresolved`, SC-I2-01 and relevant earlier finding identifiers.

I inspected rename-following Git history, the D1/D2 ratifications, D-150, semantic history, the core 6.25 closure ledger and selected original review entries.

The inspected records report:

| Recorded tension | Recorded status and applicability |
| --- | --- |
| **TE-R20 / R-03** | Astra’s core 6.25 ledger records closure under retained-evidence limits and D1 F-31’s versioned historical semantics. These do not authorize reconstructing an unknown operation outcome. |
| **R64-04 / F62-07** | The same ledger records closure through log erasure, missing-dependency disclosure and synchronous acknowledgement. Their outage obligations remain applicable. |
| **SC-I2-01** | Astra records the original startup/restore contradiction. Claude’s D-150 record attributes the intact-state distinction to the owner; semantic history records the subsequent ratification. SC-D446-01 concerns an entry whose uncertainty survived a completed restore, outside that intact-state premise. |
| **F-G0-33 / F-G0-37** | Codex’s original evidence reviews record the missing summary-failure stimulus, its repair, the separate missing post-detection response and its specification repair. D2 1.11 §3.4 remains applicable to restored/rebuilt summaries. |
| **F-D122-01 / F625-01** | The reviews and ratifications retain the editorial-debt dispositions stated above. |

These are the records’ stated statuses, not new closure decisions. Asserter identities come from document contents; Claude’s recorded owner decisions are distinguished from the AI review assertions.

No connected GitHub issue tool was available. A fresh native `gh issue list` attempt failed with `error connecting to api.github.com`. Native issues, original owner conversations, unmatched terminology and exhaustive historical disposition chains remain coverage limits. The PEM discovery root is absent.

Within this bounded search, I found **no new unraised defect in accepted D1 1.22 or D2 1.11**. SC-D446-01 concerns D4’s preservation of historical uncertainty required by D1 F-31 and the conditional core’s restore rule; no numerical-method change is implicated.

## 8. Decision and disclosures

**NO-PASS for D4 0.46 with evidence 1.48 and profile 0.52, conditional on core 6.29 and annex 6.28.**

Both original 0.45 counterexamples are repaired. The remaining blocking counterexample is a completed restore followed by a process restart before owner disposition: the generic startup fallback can turn the still-unknown historical operation into `commit` or `void`. The specification must preserve the restore classification across that restart, including for an unresolved `restore_resolution`.

**Material findings:** SC-D446-01 is material; F-D446-01 is nonblocking evidence wording. Materiality was assessed against truthful historical outcomes, owner-controlled resolution, durable retry identity and deletion accounting.

**Realized results:** I produced hash comparisons, exact change-map replay results and inventory counts. I reviewed documentary reports of prior findings, not their underlying runtime experiments. I produced, ran or reviewed no realized UPMS backup/restore, outage, provider-retention, purge, cryptographic or performance experiment. This record is documentary gate evidence; implementation behavior remains unexamined.

**Variants:** I compared three predecessor/successor pairs—six specification/profile texts—and examined multiple documentary crash, retry and restore branches. No executable product variants, parameter search or held-out evaluation were run. Earlier authors’ complete selection histories were not reconstructed.

**Authority and persistence:** This response is designated for capture as the review record. It does not ratify candidates, pass Gate 0 or qualify deployment. Memory supplied review-format and authority-boundary guidance only; substantive findings use currently inspected repository records. No product retention or projection change was made.

