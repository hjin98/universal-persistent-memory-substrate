# UPMS Core 6.29 Review (Astra)

**Reviewer / asserter:** Codex, OpenAI model family; requested execution identity GPT-6 Astra (`gpt-6-astra`). The serving backend was not independently attested.  
**Harness:** Codex, read-only shell and filesystem inspection; no subagents.  
**Date:** 15 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific override. Software-design skill applied.

This review is outside the Claude author family. It shares a family with earlier Codex reviews and consulted them; it is not blind corroboration. I wrote no files.

## 1. Files, hashes and authority

Paths below are relative to `workplans/active/` unless otherwise stated.

All six supplied hashes matched. The inherited input inventories in the 6.27 and 6.28 reviews also matched: **34 distinct files**, rechecked at completion. Those inventories are incorporated for unchanged supporting records. Hash verification does not imply complete substantive rereading.

| File | Verified SHA-256 |
| --- | --- |
| `UPMS_Core_6_28_Astra_Review.md` | `e0f5abf0b4104c8fb12c4de4d5a1fcd3bcbdda97502a7fb9f31f157fc04f3026` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28.md` | `1f193ff5ae8cb3caf8ff0d118057b668dd638b362c52de8795b62d8440f6bbc0` |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_Architecture_Manual_Candidate_6_29_Change_History.md` | `204d6bd50eb035099a7ca3adc397cffb6701be8e4b138d8776309b9fbfb75b68` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` |

The materially relied-on parent and baseline bindings include:

| File | Verified SHA-256 |
| --- | --- |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Architecture_Manual_Review_Candidate_6_26_Annex_Retrieval_Scale.md` | `8659f2ce308921939c83c051793f7125894bf7a070d4d5f735de56caea39a7ab` |

Additional tension-search records inspected:

| File | SHA-256 |
| --- | --- |
| `UPMS_Gate0_Specification_0_8_Independent_Review.md` | `ddc860429814e68ecf3139ad2a01ace6dd8ae9a9ee7986e5e946c06c8e74ff9f` |
| `UPMS_Gate0_Specification_0_9_Independent_Review.md` | `bc5cd53b267c94a1111b6989785d23110257731085faf709b91e38fe6f5e6824` |
| `UPMS_Gate0_Specification_1_0_Independent_Review.md` | `40db182ec3e9f2102068be5f4fc4eee579b407c93e456826e305f1d074bc8737` |
| `history/SEMANTIC_EVOLUTION.md` — repository-relative | `a4f6ad4ab41f50f7bb54a5b1b7ff82d4d32a6fb929d9e508968a54d9fa574b17` |

I checked the ratification records establishing D1 1.22, D2 1.11, core/annex 6.26 and D4 0.41/evidence 1.43. Their hash bindings govern over stale status or parent references inside frozen texts. D-163/D-164 authorize the optional-backup direction; they do not ratify 6.29.

## 2. SERIOUS CHALLENGE

**None established in this review.**

SC628-01’s local-processor counterexample is removed by the explicit prohibition on processor invocation before the scope’s restore review. I found no unavoidable processor dependency preventing the specified minimum service.

## 3. Findings

### F629-01 — Low, nonblocking: T177’s attestation is weaker than the operative reconciliation rule

**Location:** core §15.1, T177, line 1627; reproduced in A.39.9. Compare §12.7, line 1311.

The operative rule requires the owner to name **every target used since the archive**, or attest that there were none. T177 instead permits an attestation that **“no target was added.”**

**Concrete counterexample to the test’s sufficiency:**

1. Archive A contains X and an existing target T’s inventory.
2. After A, UPMS writes additional dated archives containing X to T. No target is added. A later copy-policy change or provider-held versions leave copies absent from A’s inventory.
3. The machine and newer inventory are lost.
4. A is restored, X is deleted, and cleanup removes every copy listed in A.
5. The owner truthfully attests that no target was added.

That statement does not reconcile the later copies on T. An implementation using T177’s weaker attestation as its clearance condition could incorrectly clear the unresolved-copy entry.

**Bounded repair:** Make T177 use §12.7’s exact proposition. Exercise separate branches:

- targets were used after the archive, including an already configured target: reconcile their copies;
- no target was used after the archive: record that attestation.

Retain target B as the positive lost-inventory case. Its known-added-target fixture cannot also represent a truthful “none added” control.

**Why nonblocking for this D3 decision:** §12.7 expressly requires the stronger reconciliation, and §12.4/B1 independently require accounting for every managed copy. The counterexample violates those operative contracts; it does not demonstrate that the architecture permits false completion. This is a test-wording defect to carry into the next revision and D4 evidence.

## 4. Disposition of the previous findings

| Finding | Disposition |
| --- | --- |
| **SC628-01** | **Repaired at the documentary contract level.** Both local and nonlocal processors are prohibited before review; deterministic core rebuilding is distinguished from processor-dependent rebuilding. T176 exercises both revoked processors with indexes absent. |
| **F628-02** | **Operative repair accepted.** The unresolved-copy entry blocks both completion states in the target-B trajectory. T177 now includes that trajectory; its alternative attestation retains F629-01’s wording defect. |
| **F628-03** | **Repaired.** T178 matches §12.7’s first condition and includes the healthy online-only negative control. |
| **F628-04** | **Repaired.** §1 correctly distinguishes T04/T13’s preservation guarantees from R12/T156’s admitted contained recovery. |

### Containment and useful service

**Local and nonlocal processors.** Core lines 1297–1300 prohibit invocation on the scope’s content until review approves exact bindings. Determinism alone is insufficient: a deterministic local model remains a processor. The permitted rebuild must also occur inside the core without such invocation.

**Language detection.** Section 5.9 treats detection as a recorded processing output and permits `und`. Canonical replay uses retained outputs and invokes no models (§9.6); capture likewise runs no model synchronously (§9.2). Restoring retained tags does not require rerunning detection. A detector that requires a processor must wait; unknown or unavailable language processing must remain visible.

**E1 tokenization.** E1 can rebuild before review only when its analyzer requires no processor. Otherwise E1 remains unavailable. Any available lexical route must retain D2 §4’s analyzer identity, canonical confirmation and original-text offsets. Containment does not authorize changing analyzers silently.

**Summaries.** R6’s summaries are covering index summaries under D2 §3, not mandatory language-model summaries. Deterministic dictionaries can be rebuilt from surviving content. Missing or incompatible summaries require searching or reporting the segment unevaluated. R12 does not require invoking a prohibited processor to make every tier available before minimum service.

**Purge.** E0 owns deletion propagation; §12.4 expressly distinguishes purge access from model processing. Affected derived representations can be removed or withheld while regeneration waits. An implementation must not retain deleted payload merely because rebuilding a serving tier is suspended. R6 publication and version conditions still apply when a replacement is eventually published.

**Useful service.** The fidelity plane and E0 provide direct record reads, exact identity/reference lookup, history and dependency traversal, subject to the owner’s ordinary access restrictions. That is useful minimum service. It does not promise semantic search, extraction or complete lexical service. Unavailable tiers cannot support absence claims.

**Review approval.** The review is an owner-only, recorded scope-configuration revision citing the restore. “Exact processor bindings” inherits §7.4’s material account, endpoint/region, retention and downstream-handling identity, together with processing/version records. It is not approval of an informal model nickname or of “local processing” generally. Unreviewed scopes remain contained; an approved scope does not confer eligibility for another scope’s content.

Acknowledgment, scope review and processor approval do not resolve D-150’s `restore_unresolved` operations or establish that lost restrictions never existed.

### Unresolved-copy entry

The entry is a conservative statement of uncertainty, not a claim that an additional copy definitely exists.

- **Payload-free:** §12.4’s rule for every record surviving deletion applies. The entry can retain restore identity, interval and opaque references; it cannot retain deleted text, content names or sensitive free-form reasons.
- **Reconciliation exit:** naming targets replaces uncertainty with the copies that must be listed. Naming B alone does not establish deletion of B’s copies.
- **Attestation exit:** the owner can attest that no targets were used since the archive. This is an attested basis, not observed physical erasure. F629-01 concerns the weaker test wording.
- **Dated copies:** each remains until its specified verified removal. Replacing the current archive does not remove all dated copies.
- **Provider-held copies:** the existing distinct treatment remains: policy expiry is explicitly unverified; unknown retention does not silently expire.
- **Outside copies:** clearing the unresolved managed-copy entry does not clear the separate assurance required for `complete`. The standing warning about copies outside UPMS’s targets remains.

Adding the entry even after a proven-log restore is conservative and coherent: proof of restrictive-control recovery does not by itself establish complete archive-copy inventory.

## 5. Scope and exact replay

I applied every change-map replacement sequentially in memory, without writing temporary files.

| Replay | Replacements | Result |
| --- | ---: | --- |
| A.37: core 6.26 → 6.27 | 22 | Byte-identical |
| A.38: core 6.27 → 6.28 | 26 | Byte-identical |
| A.39: core 6.28 → 6.29 | 11 | Byte-identical |
| A.38R: retrieval annex 6.26 → 6.28 | 5 | Byte-identical |

Every `Was` passage occurred exactly once at its application point. Thus A.37–A.39 reproduce core 6.29 exactly; the annex requires the separately recorded A.38R.

I inspected the aggregate changed passages. They concern optional backup, recovery, deletion accounting, their authority/status surfaces, tests and revision metadata. No unrelated semantic change was found. Exact replay establishes provenance, not correctness.

The existing D4 0.41 lifecycle and evidence package do not yet realize these additions. A successor must concretize containment, binding approval, unresolved-copy reconciliation, attestation and the new completion state before implementation can claim conformance.

## 6. Recorded-tension search beyond the previous reviews

I freshly searched local `workplans/active`, `workplans/archive` and `history` using current and predecessor D1/D2 filenames, F-31, F-43–F-46, summary-covering and failure clauses, language detection/tokenization, restore/deletion terms, R-14, F62-07, R64-04 and U1–U3. I inspected rename-following Git history for D1 1.22 and D2 1.11.

Beyond the previous review’s recovery-focused records, I traced the summary-failure findings **F-G0-33 and F-G0-37** into their subsequent dispositions and accepted evidence 1.43.

| Record and binding | Recorded entries / asserters | Consequence here |
| --- | --- | --- |
| R-14, F62-07, U1–U3; restrictive-control recovery and D1 F-31 | Earlier reviews record raised/partial findings; Astra’s 6.25 ledger records closure under synchronous recovery. Claude Opus 5.5’s A.38 makes that premise conditional; A.39 retains the assessment. | The revised contained branch addresses the lost-revocation trajectory. Sealed/canonical consistency and interval disclosure remain required. Historical entries are not rewritten here. |
| R64-04; recovery payload erasure and closure | Codex’s 6.4 review records a concretization/evidence finding; the 6.25 ledger records closed; Claude’s A.38 marks added archive surfaces applicable. | The copy obligations remain applicable. No new upstream contradiction was established. |
| F-G0-33; D2 §3.4 item 5 through annex R6 | Codex’s package 0.8 review raises missing summary-failure stimulus. Package 0.9 records repaired through SUMM-1. | Evidence 1.43 retains SUMM-1’s exhaustive-search-or-unevaluated oracle. Containment must preserve it. |
| F-G0-37; D2 §3.4 and annex R6 item 8 | Codex’s package 0.9 review raises missing post-detection containment evidence. Package 1.0 records repaired in specification. Claude-authored evidence 1.43 retains X4 and the recorded closure entries. | Stopping unsafe pruning remains necessary; no runtime qualification was inferred from those entries. |
| F625-01 / F-D122-01 | Ratification records carry the unit-cell and historical-label editorial debts. | Neither changes the reviewed restore/copy semantics; neither is closed here. |

These are document-attributed asserters, not identities authenticated from writing accounts.

The native GitHub issue query failed with `error connecting to api.github.com`; no suitable connected GitHub issue tool was available. Native issues, original owner conversations, unmatched terminology and exhaustive historical disposition chains remain coverage limits. The project PEM root is absent.

No additional material contradiction in accepted D1 1.22 or D2 1.11 was established within this search. The conclusion is bounded by that coverage.

## 7. Decision and disclosures

**PASS for core 6.29 with retrieval annex 6.28 as the successor of core 6.26 with annex 6.26, with nonblocking F629-01.**

I checked the four requested repairs; local and nonlocal revoked processors; language detection, E1 tokenization, purge and summary dependencies; fidelity/E0 minimum service; exact-binding approval; target-B inventory loss; reconciliation and attestation exits; dated and provider-held copies; the online-only warning control; and exact change-map replay.

The original blocking processor counterexample no longer follows from the candidate. F629-01 identifies a weaker test statement, while the operative copy-accounting rule rejects its unsafe outcome.

- **Material findings:** F629-01. No new Serious Challenge or numerical-method defect was established.
- **Realized results:** I produced hash-comparison and textual-replay results. I did not produce, run or review realized UPMS backup, restore, purge, provider-retention, cryptographic or performance results. This is documentary evidence for a possible authority decision. Materiality was assessed against unauthorized processing, truthful recovery/deletion claims and preservation of D1/D2 contracts.
- **Variants:** I compared four core texts—6.26 through 6.29—and two retrieval annex texts—6.26 and 6.28—and evaluated the hypothetical trajectories described above. No empirical model/configuration search or held-out data was used. Earlier authors’ complete selection histories were not reconstructed.
- **Inspectability:** A.37 identifies the material backup/restore/copy records, readers and routine questions; core §§12.7 and 17.2 mark the relevant product surfaces within scope. This review accepts no additional product surface.
- **Authority and limits:** This PASS is technical review, not owner ratification, Gate 0 passage or implementation qualification. Core/annex 6.26 remain accepted-current until ratified replacement. Unchanged architecture was inspected selectively, not freshly reviewed in full.
- **Persistence:** This response is the review record designated for terminal capture. I made no filesystem changes. Memory supplied review-process guidance only; substantive conclusions use the currently inspected repository records.

