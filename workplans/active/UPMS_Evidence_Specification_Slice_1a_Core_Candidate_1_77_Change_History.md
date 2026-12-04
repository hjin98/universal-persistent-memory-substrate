# UPMS Evidence Specification, Change Map (Candidate 1.76 → 1.77)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.77 is bound with D4 0.75 and owner decision D-207 (`UPMS_Owner_Decision_Study_Rule_2026-12-03.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_76.md` | `113e83fd1e31259236171c15553bb638018ddb48f68fad028bbab6bebe574e2f` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_77.md` | `9854349536eed8212c1c8b7db0903584b2e707fd0fe2ee4f73f36b2193d18f49` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| D-207, SC-D205-R3-01 | §6.1, §6.5, §6.6, §6.10 |
| F-16C1-R3-02 (Claude's review of 16c-1) | §6.6, Text |
| Increment 11e | V-1, V-56, C-7.1-1, X31(c) |

## Edits

### 1.77.1 title

Was:

````text
Slice 1a-core, Candidate 1.76

````

Now:

````text
Slice 1a-core, Candidate 1.77

````

### 1.77.2 revision 1.77 note

Was:

````text
the bar on the open interval method names the retrieval bench's freeze, confirmation and adoption. Appendix B's counts are unchanged.

Change maps:
````

Now:

````text
the bar on the open interval method names the retrieval bench's freeze, confirmation and adoption. Appendix B's counts are unchanged.

Revision 1.76 was ratified with D4 0.74 (D-206, `UPMS_Owner_Ratification_D205_Package_2026-12-03.md`). **Revision 1.77** is bound with D4 0.75 and settles SC-D205-R3-01 by owner decision D-207: §6.6 decides by D2 candidate 1.16 §10.8's test, with 200 held-out episodes, a 5-point limit overall and a 20-point limit per category. The episodes' text requirements answer the Claude reviews of the study programs (F-16C1-R3-02). V-1, V-56, C-7.1-1 and X31(c) are corrected (increment 11e). Appendix B's counts are recomputed.

Change maps:
````

### 1.77.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_76_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_77_Change_History.md`; for 1.55
````

### 1.77.4 bound with

Was:

````text
Candidate_0_74.md` ("D4 §n")
````

Now:

````text
Candidate_0_75.md` ("D4 §n")
````

### 1.77.5 bench plan

Was:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_7.md` is part
````

Now:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_8.md` is part
````

### 1.77.6 §6.1 episodes

Was:

````text
200 synthetic continuing-project episodes, 100 for development and 100 held out, with at least 10 held-out episodes in each of
````

Now:

````text
300 synthetic continuing-project episodes, 100 for development and 200 held out, with at least 30 held-out episodes in each of
````

### 1.77.7 §6.1 gate rule

Was:

````text
and material task-success regressions exceed neither the preregistered 5-percentage-point margin nor its uncertainty bound;
````

Now:

````text
and task success is shown to be at most 5 percentage points worse than each gating baseline overall and at most 20 in any category (D-207);
````

### 1.77.8 §6.6 categories

Was:

````text
- each episode covers one to three of core §15.2's categories, drawn so that the held-out set meets the category minimums (at least 10 per category), with overlap recorded;

````

Now:

````text
- each episode draws its number of categories (one to three) and then the categories, uniformly and independently of every other episode, with overlap recorded. The held-out set is drawn once and never redrawn;

````

### 1.77.9 §6.6 text requirements

Was:

````text
**Questions.** One question per covered category,
````

Now:

````text
**Text.** What decides a question is meaning and time, not form:
- each kind of statement (approved, proposed, tried, reported, superseded) has at least 30 phrasings per language, written once into a fixed phrase bank, by a language model if that helps, and checked by a person; no sentence is reserved for one kind;
- fields asked when the answer is absent are asked as often when it is present;
- for at least half of the questions, the captured text that names the question's subject is at least twice the declared context budget, so a system cannot answer by returning all of it;
- every phrase a question relies on is in a captured statement and in the transcript.

The name-lookup, latest-mention, longest-passage, nearest-value, fixed-guess and always-absent programs, given the same context budget, are scored on development episodes and reported per category and language. A program above 75% in any category other than its own trivial case sends the generator back before the freeze.

**Questions.** One question per covered category,
````

### 1.77.10 §6.6 analysis (D-207)

Was:

````text
**Analysis.** The **single preregistered primary outcome** is the paired difference in mean completion, **UPMS minus B1**, over held-out episodes, with a 95% bias-corrected and accelerated bootstrap interval over episodes (10,000 resamples, fixed seed). The gate's improvement condition holds **only if the interval's lower endpoint is strictly above zero** (core §15.2: "improves with a paired 95% interval excluding zero"); an interval entirely below zero is a decrease and fails, and an interval containing or touching zero is inconclusive. Comparisons with B0 and B2 and per-category results are secondary and descriptive. **Regression condition:** for each category, the upper end of the 95% interval of B-best minus UPMS completion must not exceed 5 percentage points, where B-best is the best baseline among those that ran on every episode of that category; each of them must meet the bound, so the choice cannot hide a regression. Which baselines cover a category is frozen before any result exists: a missing result of such a baseline is incomplete evidence, never a partial comparison. A baseline that by design covers part of a category (B2) is reported on the common episodes and does not gate. Means are compared as exact fractions, and results are read against the frozen episode and question roster (§6.5); any difference refuses the analysis. **Open: the interval method (SC-D205-R3-01).** At this design's category sizes, the bias-corrected interval does not establish the regression condition: a sample without the rare large losses of a population that does regress can pass, whether its differences are constant or not. The retrieval bench (§6.10) decides by the same construction. So **no plan is frozen, no held-out confirmation is run, no adoption record is written, and no qualifying measurement is made, under this method**, here or in the bench, until a reviewed and ratified revision, with D2 as its owner, replaces it or justifies its use there, with the owner's values, and states the population family, the assurance, the episode numbers and a validation in which the challenged condition alone decides. Until then a sample whose interval is undefined is inconclusive, and every result of these programs and of the bench is a development result, which supports no claim and no adoption. Held-out data stays unused. If the sample cannot establish the rule, the result is inconclusive and a new evaluation is specified (core §15.2). **Validation of the analysis:** before freezing, the analysis code is run on fixed synthetic results with a known positive effect, a known negative effect and no effect, and must return pass, fail and inconclusive respectively.


````

Now:

````text
**Analysis.** The **single preregistered primary outcome** is the paired difference in mean completion, **UPMS minus B1**, over held-out episodes. Every condition is decided by D2 §10.8's test at `α = 0.025`, over episodes in their frozen order:
- **Improvement:** UPMS minus B1 is above 0.
- **Regression, overall:** for each gating baseline, baseline minus UPMS is below 5 percentage points.
- **Regression, per category:** for each gating baseline and each category, baseline minus UPMS on that category's questions, over the episodes that cover it, is below 20 percentage points. A category with fewer than 30 held-out episodes is inconclusive.

The gate passes only if every condition is shown (D-207). A condition that is not shown makes the result inconclusive; it fails if the mirror test shows the opposite (UPMS below B1, or a regression above a margin). **Gating baselines** are those that run on every episode of the study. Which ones do is frozen before any result exists: a missing result of such a baseline is incomplete evidence, never a partial comparison. A baseline that by design covers part of the episodes (B2) is reported on the common episodes and does not gate. Scores and differences are exact fractions, and results are read against the frozen episode and question roster (§6.5); any difference refuses the analysis. Comparisons beyond these conditions are secondary and descriptive. If the sample cannot establish the rule, the result is inconclusive and a new evaluation is specified (core §15.2).

**Validation of the analysis,** before the freeze. (a) On fixed synthetic results with a known improvement, a known decrease and no effect, it returns pass, fail and inconclusive. (b) **Each condition alone:** for each condition that can fail while the others hold, populations exactly at its limit while every other condition holds by a wide margin (the overall limit against B1 cannot fail alone, since improvement implies it, so its own test is checked instead): spread-out differences, rare full losses, and small gains mixed with rare full losses (at least 20,000 samples each, at the planned numbers). Whenever the upper 99% bound of the observed pass share is above 2.5%, the method goes back to D2. (c) **Planning:** the chance that the frozen rule passes, from development data, for true advantages of 5, 10 and 15 points. The owner sees it before the freeze.


````

### 1.77.11 §6.5 freeze

Was:

````text
Once §6.6's open question is settled, and before the first qualification attempt, one record names:
````

Now:

````text
After §6.6's validation, and before the first qualification attempt, one record names:
````

### 1.77.12 §6.10 the bench

Was:

````text
**While §6.6's question is open, only its development selection may run:** its freeze, held-out confirmation and adoption (its §5 items 2 to 5) are suspended.
````

Now:

````text
Its held-out confirmation uses D2 §10.8's test, after the owner has set its margins and unit numbers from development data.
````

### 1.77.13 V-1

Was:

````text
| V-1 | C-7.1-2 | AC7 narrows the `other` entry, which never applies to the owner. The owner's own-record entitlement is never needed, so the named mutant "own-record entitlement omitted" survives | AC7: by direct entry set the `owner` entry to `-wcm`; the owner runs `upms search` and `expand` on own records → served. Mutant: entitlement removed → `not_found_or_unauthorized` |

````

Now:

````text
| V-1 | C-7.1-2 | AC7 narrows the `other` entry only. Both entries apply to the owner (D4 §7.1), so the own-record entitlement is never needed, so the named mutant "own-record entitlement omitted" survives | AC7: by direct entry set the `owner` entry to `-wcm` and the `other` entry to `----`; the owner runs `upms search` and `expand` on own records → served. Mutant: entitlement removed → `not_found_or_unauthorized` |

````

### 1.77.14 V-56

Was:

````text
| V-56 | C-7.1-1 | Union is unobservable: only one entry can match any principal in this slice | Reclassify `not-testable` with that reason, or make a service principal match `other` |

````

Now:

````text
| V-56 | C-7.1-1 | Union was held unobservable, as if one entry only could match a principal. Both `owner` and `other` match the owner | AC7: set `owner` to `-wcm` and `other` to `r---` → the owner reads; set `other` to `----` → only own records are readable. Mutant: only the first matching entry applied |

````

### 1.77.15 C-7.1-1

Was:

````text
| C-7.1-1 | Rights on home scope are the union of matching entries | AC7, V-56 | not-testable | the union of matching entries is unobservable in this slice: only one entry (owner or other) can match any principal (V-56); V-56 (1.3) exercises: Union is unobservable: only one entry can match any principal in this slice; earlier note: clause-deletion mutant (§1 principle 4); m |

````

Now:

````text
| C-7.1-1 | Rights on home scope are the union of matching entries | AC7, V-56 | covered | both entries match the owner (increment 11e); was: not-testable |

````

### 1.77.16 X31(c)

Was:

````text
| X31 RESIDUAL-1 | Appendix B rows whose earlier notes recorded a missing stimulus or assertion | (a) Read `evidence_epoch` and `barrier_epoch` of the scope before and after: a source addition, a revision, a correction, a deletion's barrier commit, a redaction, a suppression, a failed commit (killed at `commit.mid_canonical_transaction`) and an unrelated read; (b) bind a test internal-token limit that a long query's embedding reaches before the engine cap; (c) record a known capture gap for one session (an adapter outage window) and run a complete plan; (d) in a test configuration whose socket directory a second operating-system user may traverse (production modes are inspected separately by S-7), connect as that user presenting the **valid** owner credential, with the UID check's trace point enabled; (e) run `upms explain-access` with the default grant; (f) present an unknown schema version; (g) make the directory report unknown membership; (h) capture a token of each configured credential format; (i) inspect a plan for `compiler_version` and give a request naming a coordination key, a path and an issue; (j) read an event's `modality` and `act_state`; (k) run a plan that leaves one segment unevaluated whose statistics are unavailable, and plans of every other kind; (l) read the text rendering's per-item source class and attribution; (m) exhaust the task budget's 50,000-token component before its time component; (n) `discover` over a population with many similar spans; (o) `get_history` on a deleted record; (p) slow catch-up so that 200 ms passes before 1,000 commits; (q) call `record_coordination` without `key_offer_ref`, then read the coordination records, the key registry, the supersessions and the release records; (r) search for either of two same-key conflicting records; (s) read the history text of a corrected record; (t) delete with a staged copy present and inspect deletion surfaces; (u) hold back mirror deletion and read `upms status`; (v) restore with the A tier not yet rebuilt; (w) at the disk reserve, commit a log-writing narrowing and a tag addition; (x) retry `suppress` and `lift_suppression` with the same `request_id` | (a) `evidence_epoch` advances in the committing transaction for the addition, the revision, the correction, the deletion, the redaction and the suppression (each a source change or a relevant lifecycle change, core §9.3); `barrier_epoch` advances for the correction, the deletion and the redaction only (the barrier commits, core §9.4, D4 §13.2), not for the addition, the revision or the suppression; neither advances for the failed commit, which leaves no partial epoch change, or for the read; (b) the plan stops at the token cap, keeps what it checked and reports the unevaluated part; (c) `capture.known_gaps` and the text rendering name that session's gap after complete execution; (d) refused by the peer-UID check (its trace point fires) before credential authentication and before any read; (e) the default grant shown; (f) `schema_unsupported`; (g) denied; (h) `never_store_match{category}` for each; (i) `compiler_version` recorded; the key, path and issue resolved as exact identifiers; (j) both `null`; (k) `unknown` for the first; `estimate` never appears in any result (D4 0.9 §10.5); (l) both present for every item; (m) `escalation_required`; (n) no proposal, though many spans are similar; `similarity` is `not_evaluated` with reason `no_query_text`; `upms_get_overview` is named, labeled as hub orientation, in the result and the rendering, and is not among the next calls (D4 §10.7, R-39); (o) the deletion states listed; (p) stale and partial at 200 ms; (q) no coordination record, supersession or key-registry entry is created; the release record for the offer, which D4 §13.1 requires, is committed; (r) the conflict shown with the search result; (s) no claim of erasure; (t) the staging copy listed and purged; (u) mirror objects counted in purge debt; (v) the similarity route reported unavailable and no absence stated through it; (w) both commit; (x) one effect each, the retry returning the first result | The omission of each asserted behavior, one at a time; for (a), an evidence-epoch advance omitted on deletion; for (d), the peer-UID check removed; for (q), the release record skipped; for (n), a proposal served from the population and the hub label dropped |

````

Now:

````text
| X31 RESIDUAL-1 | Appendix B rows whose earlier notes recorded a missing stimulus or assertion | (a) Read `evidence_epoch` and `barrier_epoch` of the scope before and after: a source addition, a revision, a correction, a deletion's barrier commit, a redaction, a suppression, a failed commit (killed at `commit.mid_canonical_transaction`) and an unrelated read; (b) bind a test internal-token limit that a long query's embedding reaches before the engine cap; (c) capture one session with a turn that carries no declarations and a turn that names a preceding turn UPMS does not hold, and run a complete plan; (d) in a test configuration whose socket directory a second operating-system user may traverse (production modes are inspected separately by S-7), connect as that user presenting the **valid** owner credential, with the UID check's trace point enabled; (e) run `upms explain-access` with the default grant; (f) present an unknown schema version; (g) make the directory report unknown membership; (h) capture a token of each configured credential format; (i) inspect a plan for `compiler_version` and give a request naming a coordination key, a path and an issue; (j) read an event's `modality` and `act_state`; (k) run a plan that leaves one segment unevaluated whose statistics are unavailable, and plans of every other kind; (l) read the text rendering's per-item source class and attribution; (m) exhaust the task budget's 50,000-token component before its time component; (n) `discover` over a population with many similar spans; (o) `get_history` on a deleted record; (p) slow catch-up so that 200 ms passes before 1,000 commits; (q) call `record_coordination` without `key_offer_ref`, then read the coordination records, the key registry, the supersessions and the release records; (r) search for either of two same-key conflicting records; (s) read the history text of a corrected record; (t) delete with a staged copy present and inspect deletion surfaces; (u) hold back mirror deletion and read `upms status`; (v) restore with the A tier not yet rebuilt; (w) at the disk reserve, commit a log-writing narrowing and a tag addition; (x) retry `suppress` and `lift_suppression` with the same `request_id` | (a) `evidence_epoch` advances in the committing transaction for the addition, the revision, the correction, the deletion, the redaction and the suppression (each a source change or a relevant lifecycle change, core §9.3); `barrier_epoch` advances for the correction, the deletion and the redaction only (the barrier commits, core §9.4, D4 §13.2), not for the addition, the revision or the suppression; neither advances for the failed commit, which leaves no partial epoch change, or for the read; (b) the plan stops at the token cap, keeps what it checked and reports the unevaluated part; (c) `capture.known_gaps` and the text rendering name that session's gap after complete execution; (d) refused by the peer-UID check (its trace point fires) before credential authentication and before any read; (e) the default grant shown; (f) `schema_unsupported`; (g) denied; (h) `never_store_match{category}` for each; (i) `compiler_version` recorded; the key, path and issue resolved as exact identifiers; (j) both `null`; (k) `unknown` for the first; `estimate` never appears in any result (D4 0.9 §10.5); (l) both present for every item; (m) `escalation_required`; (n) no proposal, though many spans are similar; `similarity` is `not_evaluated` with reason `no_query_text`; `upms_get_overview` is named, labeled as hub orientation, in the result and the rendering, and is not among the next calls (D4 §10.7, R-39); (o) the deletion states listed; (p) stale and partial at 200 ms; (q) no coordination record, supersession or key-registry entry is created; the release record for the offer, which D4 §13.1 requires, is committed; (r) the conflict shown with the search result; (s) no claim of erasure; (t) the staging copy listed and purged; (u) mirror objects counted in purge debt; (v) the similarity route reported unavailable and no absence stated through it; (w) both commit; (x) one effect each, the retry returning the first result | The omission of each asserted behavior, one at a time; for (a), an evidence-epoch advance omitted on deletion; for (d), the peer-UID check removed; for (q), the release record skipped; for (n), a proposal served from the population and the hub label dropped |

````

### 1.77.17 Appendix B counts

Was:

````text
Counts, computed from the rows below: covered 735, later-slice 3, not-testable 22, owner-blocked 3, partial 3, structural 32, total 798.

````

Now:

````text
Counts, computed from the rows below: covered 736, later-slice 3, not-testable 21, owner-blocked 3, partial 3, structural 32, total 798.

````
