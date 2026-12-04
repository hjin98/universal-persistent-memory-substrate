# UPMS Evidence Specification, Change Map (Candidate 1.77 → 1.78)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.78 is bound with D4 0.76 and repairs Astra's review (`UPMS_D207_Package_Independent_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_77.md` | `9854349536eed8212c1c8b7db0903584b2e707fd0fe2ee4f73f36b2193d18f49` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_78.md` | `5ff81fca8cce4b08e54e35c4dd87be6557e67871bdee8a6ef03e9731c71ef637` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D207-01, F-D207-01 to -05 | As the edits' names state |

## Edits

### 1.78.1 title

Was:

````text
Slice 1a-core, Candidate 1.77

````

Now:

````text
Slice 1a-core, Candidate 1.78

````

### 1.78.2 revision 1.78 note

Was:

````text
V-1, V-56, C-7.1-1 and X31(c) are corrected (increment 11e). Appendix B's counts are recomputed.

Change maps:
````

Now:

````text
V-1, V-56, C-7.1-1 and X31(c) are corrected (increment 11e). Appendix B's counts are recomputed.

**Revision 1.78** is bound with D4 0.76 and repairs Astra's review of 1.77 (`UPMS_D207_Package_Independent_Astra_Review.md`): F-D207-01 to -05 and §6.6's outcomes (SC-D207-01). Appendix B's counts are unchanged.

Change maps:
````

### 1.78.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_77_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_78_Change_History.md`; for 1.55
````

### 1.78.4 bound with

Was:

````text
Candidate_0_75.md` ("D4 §n")
````

Now:

````text
Candidate_0_76.md` ("D4 §n")
````

### 1.78.5 bench plan, opening

Was:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_8.md` is part
````

Now:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_9.md` is part
````

### 1.78.6 bench plan, §6.10 (F-D207-03)

Was:

````text
by the procedure of `UPMS_Retrieval_Bench_Plan_Candidate_1_7.md`,
````

Now:

````text
by the procedure of `UPMS_Retrieval_Bench_Plan_Candidate_1_9.md`,
````

### 1.78.7 §6.6 order

Was:

````text
over episodes in their frozen order:
````

Now:

````text
over episodes in the order they were drawn:
````

### 1.78.8 §6.6 gating baselines per category (F-D207-02)

Was:

````text
- **Regression, overall:** for each gating baseline, baseline minus UPMS is below 5 percentage points.
- **Regression, per category:** for each gating baseline and each category, baseline minus UPMS on that category's questions, over the episodes that cover it, is below 20 percentage points.
````

Now:

````text
- **Regression, overall:** for each baseline that runs on every episode of the study, baseline minus UPMS is below 5 percentage points.
- **Regression, per category:** for each category and each baseline that runs on every episode covering it, baseline minus UPMS on that category's questions, over those episodes, is below 20 percentage points. B2 therefore gates a category whose episodes it all fits.
````

### 1.78.9 §6.6 outcomes (SC-D207-01)

Was:

````text
A condition that is not shown makes the result inconclusive; it fails if the mirror test shows the opposite (UPMS below B1, or a regression above a margin). **Gating baselines** are those that run on every episode of the study. Which ones do is frozen
````

Now:

````text
It **fails** if any condition is refuted, and is **inconclusive** otherwise (D2 §10.8's outcomes; a condition on which both tests reject is inconclusive). Passing states what was shown: a true loss of up to 20 points in a category is within the owner's limit, and is reported with its set. Which baselines run on which episodes is frozen
````

### 1.78.10 §6.6 partial baselines

Was:

````text
A baseline that by design covers part of the episodes (B2) is reported on the common episodes and does not gate.
````

Now:

````text
Where a baseline by design covers only part of a category, it is reported on the common episodes and does not gate that category.
````

### 1.78.11 §6.6 validation (F-D207-01)

Was:

````text
**Validation of the analysis,** before the freeze. (a) On fixed synthetic results with a known improvement, a known decrease and no effect, it returns pass, fail and inconclusive. (b) **Each condition alone:** for each condition that can fail while the others hold, populations exactly at its limit while every other condition holds by a wide margin (the overall limit against B1 cannot fail alone, since improvement implies it, so its own test is checked instead): spread-out differences, rare full losses, and small gains mixed with rare full losses (at least 20,000 samples each, at the planned numbers). Whenever the upper 99% bound of the observed pass share is above 2.5%, the method goes back to D2. (c) **Planning:** the chance that the frozen rule passes, from development data, for true advantages of 5, 10 and 15 points. The owner sees it before the freeze.

````

Now:

````text
**Validation of the analysis,** before the freeze. (a) On fixed synthetic results with a known improvement, a known decrease and no effect, it returns pass, fail and inconclusive. (b) **Each condition's own test:** on populations exactly at that condition's limit (spread-out differences, rare full losses, and small gains mixed with rare full losses), at the planned numbers and the attempt's level, the share of samples in which **that test rejects** is counted over every sample, whatever the other conditions do: at least 20,000 samples each. Whenever its upper 99% bound is above the level, the method goes back to D2. A version whose test always rejects must fail this check. The whole gate's pass share is reported beside it and validates nothing by itself. (c) **Planning:** the chance that the frozen rule passes, with every gating baseline, category minimum and scoring rule, from development data, for true advantages of 5, 10 and 15 points. The owner sees it before the freeze.

````

### 1.78.12 §6.6 shortcut programs (F-D207-05)

Was:

````text
The name-lookup, latest-mention, longest-passage, nearest-value, fixed-guess and always-absent programs, given the same context budget, are scored on development episodes and reported per category and language. A program above 75% in any category other than its own trivial case sends the generator back before the freeze.

````

Now:

````text
**Shortcut check.** Versioned programs (name lookup, latest mention, longest passage, nearest value, fixed guess, always absent), given the same context budget, are scored on development episodes by whole questions, as the study scores. Each is reported per category and language, with its count; a cell with fewer than 20 questions is reported and does not decide. One exemption exists: always-absent in the absence category. A program above 75% in any other cell sends the generator back before the freeze. Every generator revision and its scores are kept. The check finds known shortcuts; it does not show that none is left.

````

### 1.78.13 V-56 (F-D207-04)

Was:

````text
| V-56 | C-7.1-1 | Union was held unobservable, as if one entry only could match a principal. Both `owner` and `other` match the owner | AC7: set `owner` to `-wcm` and `other` to `r---` → the owner reads; set `other` to `----` → only own records are readable. Mutant: only the first matching entry applied |

````

Now:

````text
| V-56 | C-7.1-1 | Union was held unobservable, as if one entry only could match a principal. Both `owner` and `other` match the owner | AC7: set `owner` to `r--m` and `other` to `-wc-`, with `manage` kept by the owner; the owner's direct entry adds a note and corrects it → both accepted; then set `other` to `----` → both refused, and reading own records still works. Mutants: only the first matching entry applied; only the last |

````

### 1.78.14 C-7.1-2 note

Was:

````text
| C-7.1-2 | Owner of a target holds `read` on it regardless of entries | AC7, V-1 | covered | V-1 (1.3) exercises: AC7 narrows the `other` entry, which never applies to the owner. The owner's own-record entitlement is never needed, so the named mutant "own-record entitlement omitted" survives; earlier note:  |

````

Now:

````text
| C-7.1-2 | Owner of a target holds `read` on it regardless of entries | AC7, V-1 | covered | V-1 exercises the entitlement with both entries denying `read` (corrected in 1.77) |

````

### 1.78.15 X31(c) (F-D207-04)

Was:

````text
| X31 RESIDUAL-1 | Appendix B rows whose earlier notes recorded a missing stimulus or assertion | (a) Read `evidence_epoch` and `barrier_epoch` of the scope before and after: a source addition, a revision, a correction, a deletion's barrier commit, a redaction, a suppression, a failed commit (killed at `commit.mid_canonical_transaction`) and an unrelated read; (b) bind a test internal-token limit that a long query's embedding reaches before the engine cap; (c) capture one session with a turn that carries no declarations and a turn that names a preceding turn UPMS does not hold, and run a complete plan; (d) in a test configuration whose socket directory a second operating-system user may traverse (production modes are inspected separately by S-7), connect as that user presenting the **valid** owner credential, with the UID check's trace point enabled; (e) run `upms explain-access` with the default grant; (f) present an unknown schema version; (g) make the directory report unknown membership; (h) capture a token of each configured credential format; (i) inspect a plan for `compiler_version` and give a request naming a coordination key, a path and an issue; (j) read an event's `modality` and `act_state`; (k) run a plan that leaves one segment unevaluated whose statistics are unavailable, and plans of every other kind; (l) read the text rendering's per-item source class and attribution; (m) exhaust the task budget's 50,000-token component before its time component; (n) `discover` over a population with many similar spans; (o) `get_history` on a deleted record; (p) slow catch-up so that 200 ms passes before 1,000 commits; (q) call `record_coordination` without `key_offer_ref`, then read the coordination records, the key registry, the supersessions and the release records; (r) search for either of two same-key conflicting records; (s) read the history text of a corrected record; (t) delete with a staged copy present and inspect deletion surfaces; (u) hold back mirror deletion and read `upms status`; (v) restore with the A tier not yet rebuilt; (w) at the disk reserve, commit a log-writing narrowing and a tag addition; (x) retry `suppress` and `lift_suppression` with the same `request_id` | (a) `evidence_epoch` advances in the committing transaction for the addition, the revision, the correction, the deletion, the redaction and the suppression (each a source change or a relevant lifecycle change, core §9.3); `barrier_epoch` advances for the correction, the deletion and the redaction only (the barrier commits, core §9.4, D4 §13.2), not for the addition, the revision or the suppression; neither advances for the failed commit, which leaves no partial epoch change, or for the read; (b) the plan stops at the token cap, keeps what it checked and reports the unevaluated part; (c) `capture.known_gaps` and the text rendering name that session's gap after complete execution; (d) refused by the peer-UID check (its trace point fires) before credential authentication and before any read; (e) the default grant shown; (f) `schema_unsupported`; (g) denied; (h) `never_store_match{category}` for each; (i) `compiler_version` recorded; the key, path and issue resolved as exact identifiers; (j) both `null`; (k) `unknown` for the first; `estimate` never appears in any result (D4 0.9 §10.5); (l) both present for every item; (m) `escalation_required`; (n) no proposal, though many spans are similar; `similarity` is `not_evaluated` with reason `no_query_text`; `upms_get_overview` is named, labeled as hub orientation, in the result and the rendering, and is not among the next calls (D4 §10.7, R-39); (o) the deletion states listed; (p) stale and partial at 200 ms; (q) no coordination record, supersession or key-registry entry is created; the release record for the offer, which D4 §13.1 requires, is committed; (r) the conflict shown with the search result; (s) no claim of erasure; (t) the staging copy listed and purged; (u) mirror objects counted in purge debt; (v) the similarity route reported unavailable and no absence stated through it; (w) both commit; (x) one effect each, the retry returning the first result | The omission of each asserted behavior, one at a time; for (a), an evidence-epoch advance omitted on deletion; for (d), the peer-UID check removed; for (q), the release record skipped; for (n), a proposal served from the population and the hub label dropped |

````

Now:

````text
| X31 RESIDUAL-1 | Appendix B rows whose earlier notes recorded a missing stimulus or assertion | (a) Read `evidence_epoch` and `barrier_epoch` of the scope before and after: a source addition, a revision, a correction, a deletion's barrier commit, a redaction, a suppression, a failed commit (killed at `commit.mid_canonical_transaction`) and an unrelated read; (b) bind a test internal-token limit that a long query's embedding reaches before the engine cap; (c) capture three sessions, one with a turn that carries no declarations, one with a turn that names a preceding turn UPMS does not hold, and one complete, and run a complete plan over each; (d) in a test configuration whose socket directory a second operating-system user may traverse (production modes are inspected separately by S-7), connect as that user presenting the **valid** owner credential, with the UID check's trace point enabled; (e) run `upms explain-access` with the default grant; (f) present an unknown schema version; (g) make the directory report unknown membership; (h) capture a token of each configured credential format; (i) inspect a plan for `compiler_version` and give a request naming a coordination key, a path and an issue; (j) read an event's `modality` and `act_state`; (k) run a plan that leaves one segment unevaluated whose statistics are unavailable, and plans of every other kind; (l) read the text rendering's per-item source class and attribution; (m) exhaust the task budget's 50,000-token component before its time component; (n) `discover` over a population with many similar spans; (o) `get_history` on a deleted record; (p) slow catch-up so that 200 ms passes before 1,000 commits; (q) call `record_coordination` without `key_offer_ref`, then read the coordination records, the key registry, the supersessions and the release records; (r) search for either of two same-key conflicting records; (s) read the history text of a corrected record; (t) delete with a staged copy present and inspect deletion surfaces; (u) hold back mirror deletion and read `upms status`; (v) restore with the A tier not yet rebuilt; (w) at the disk reserve, commit a log-writing narrowing and a tag addition; (x) retry `suppress` and `lift_suppression` with the same `request_id` | (a) `evidence_epoch` advances in the committing transaction for the addition, the revision, the correction, the deletion, the redaction and the suppression (each a source change or a relevant lifecycle change, core §9.3); `barrier_epoch` advances for the correction, the deletion and the redaction only (the barrier commits, core §9.4, D4 §13.2), not for the addition, the revision or the suppression; neither advances for the failed commit, which leaves no partial epoch change, or for the read; (b) the plan stops at the token cap, keeps what it checked and reports the unevaluated part; (c) `capture.known_gaps` and the text rendering state the first session's missing declarations, the second's unknown preceding turn, and neither for the third; no text says that a captured turn is missing; (d) refused by the peer-UID check (its trace point fires) before credential authentication and before any read; (e) the default grant shown; (f) `schema_unsupported`; (g) denied; (h) `never_store_match{category}` for each; (i) `compiler_version` recorded; the key, path and issue resolved as exact identifiers; (j) both `null`; (k) `unknown` for the first; `estimate` never appears in any result (D4 0.9 §10.5); (l) both present for every item; (m) `escalation_required`; (n) no proposal, though many spans are similar; `similarity` is `not_evaluated` with reason `no_query_text`; `upms_get_overview` is named, labeled as hub orientation, in the result and the rendering, and is not among the next calls (D4 §10.7, R-39); (o) the deletion states listed; (p) stale and partial at 200 ms; (q) no coordination record, supersession or key-registry entry is created; the release record for the offer, which D4 §13.1 requires, is committed; (r) the conflict shown with the search result; (s) no claim of erasure; (t) the staging copy listed and purged; (u) mirror objects counted in purge debt; (v) the similarity route reported unavailable and no absence stated through it; (w) both commit; (x) one effect each, the retry returning the first result | The omission of each asserted behavior, one at a time; for (a), an evidence-epoch advance omitted on deletion; for (d), the peer-UID check removed; for (q), the release record skipped; for (n), a proposal served from the population and the hub label dropped |

````
