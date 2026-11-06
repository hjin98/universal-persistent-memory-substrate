# UPMS Evidence Specification, Slice 1a-core, Change History (Candidate 1.1 → 1.2)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.2 repairs the Codex review of 1.1 (`UPMS_Gate0_Specification_1_1_Independent_Review.md`, NO-PASS) and binds the D4 specification 0.9. Each replaced passage is quoted verbatim; applied in order to 1.1, the edits give 1.2 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_1.md` | `3a3217fae2649b6a781502bee82c05e97870587b49b4267d02139942a96f3849` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_2.md` | `28c7975e3a368b38b427a5157ea859a83b5ef65045270325fe9d07f07a03674d` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-45 | X31(q) asserts no coordination mutation and requires the offer's release record | X31, C-12.1-1 |
| F-G0-46 | X31(a) states each epoch's expected transition per operation, adds deletion, redaction and suppression and a real failed commit | X31, C-5.2-23 |
| F-G0-47 | X31(d) reaches the UPMS UID check with a valid credential in a traversable test directory, with a trace point and the removal mutant | X31, C-3.2-2 |
| F-G0-48 | X23 traces the worker submission path; X26 adds the later-release subcase; stale notes on C-10.9-7 and C-11.2-4 corrected; §7 adds the clause mutation run that verifies Appendix B, whose claim is restated | X23, X26, §7, Appendix B |
| D4 0.9 Q16 | X31(k) and C-10.5-7 follow the new total-status rule | X31, C-10.5-7 |

## Edits

### E.12.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.1
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.2
````

### E.12.2 Kind

Was:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revisions 0.2 to 1.0 repaired the Codex reviews of 0.1 to 0.9; revision 1.1 repairs the Codex review of 1.0 (`UPMS_Gate0_Specification_1_0_Independent_Review.md`, NO-PASS): it removes conflicting oracles, adds the decision-label cases, closes every partially covered clause of Appendix B with case X31, and rewrites Appendix B against the D4 specification 0.8 clause by clause. Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_1_Change_History.md`.
````

Now:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revisions 0.2 to 1.1 repaired the Codex reviews of 0.1 to 1.0; revision 1.2 repairs the Codex review of 1.1 (`UPMS_Gate0_Specification_1_1_Independent_Review.md`, NO-PASS), binds the D4 specification 0.9, and makes Appendix B's completeness checkable by execution (§7). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_2_Change_History.md`.
````

### E.12.3 Bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_8.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` ("D4 §n")
````

### E.12.4 X31 (a), (d), (k), (q) (F-G0-45, F-G0-46, F-G0-47)

Was:

````text
| X31 RESIDUAL-1 | Appendix B rows whose earlier notes recorded a missing stimulus or assertion | (a) Read `evidence_epoch` and `barrier_epoch` before and after a source addition, a revision, a correction, a failed commit and an unrelated read; (b) bind a test internal-token limit that a long query's embedding reaches before the engine cap; (c) record a known capture gap for one session (an adapter outage window) and run a complete plan; (d) connect from a second operating-system user provisioned by the harness (required, not optional); (e) run `upms explain-access` with the default grant; (f) present an unknown schema version; (g) make the directory report unknown membership; (h) capture a token of each configured credential format; (i) inspect a plan for `compiler_version` and give a request naming a coordination key, a path and an issue; (j) read an event's `modality` and `act_state`; (k) produce a total from statistics alone (a budget-limited plan) and one over a segment with no statistics; (l) read the text rendering's per-item source class and attribution; (m) exhaust the task budget's 50,000-token component before its time component; (n) `discover` over a population with many similar spans; (o) `get_history` on a deleted record; (p) slow catch-up so that 200 ms passes before 1,000 commits; (q) call `record_coordination` without `key_offer_ref` and read the commit position; (r) search for either of two same-key conflicting records; (s) read the history text of a corrected record; (t) delete with a staged copy present and inspect deletion surfaces; (u) hold back mirror deletion and read `upms status`; (v) restore with the A tier not yet rebuilt; (w) at the disk reserve, commit a log-writing narrowing and a tag addition; (x) retry `suppress` and `lift_suppression` with the same `request_id` | (a) Both epochs advance in the committing transaction for the additions, the revision and the correction, neither for the failed commit or the read; (b) the plan stops at the token cap, keeps what it checked and reports the unevaluated part; (c) `capture.known_gaps` and the text rendering name that session's gap after complete execution; (d) refused before any read; (e) the default grant shown; (f) `schema_unsupported`; (g) denied; (h) `never_store_match{category}` for each; (i) `compiler_version` recorded; the key, path and issue resolved as exact identifiers; (j) both `null`; (k) `estimate` and `unknown` respectively; (l) both present for every item; (m) `escalation_required`; (n) at most 5 proposals, labeled; (o) the deletion states listed; (p) stale and partial at 200 ms; (q) no commit position consumed; (r) the conflict shown with the search result; (s) no claim of erasure; (t) the staging copy listed and purged; (u) mirror objects counted in purge debt; (v) the similarity route reported unavailable and no absence stated through it; (w) both commit; (x) one effect each, the retry returning the first result | The omission of each asserted behavior, one at a time |
````

Now:

````text
| X31 RESIDUAL-1 | Appendix B rows whose earlier notes recorded a missing stimulus or assertion | (a) Read `evidence_epoch` and `barrier_epoch` of the scope before and after: a source addition, a revision, a correction, a deletion's barrier commit, a redaction, a suppression, a failed commit (killed at `commit.mid_canonical_transaction`) and an unrelated read; (b) bind a test internal-token limit that a long query's embedding reaches before the engine cap; (c) record a known capture gap for one session (an adapter outage window) and run a complete plan; (d) in a test configuration whose socket directory a second operating-system user may traverse (production modes are inspected separately by S-7), connect as that user presenting the **valid** owner credential, with the UID check's trace point enabled; (e) run `upms explain-access` with the default grant; (f) present an unknown schema version; (g) make the directory report unknown membership; (h) capture a token of each configured credential format; (i) inspect a plan for `compiler_version` and give a request naming a coordination key, a path and an issue; (j) read an event's `modality` and `act_state`; (k) run a plan that leaves one segment unevaluated whose statistics are unavailable, and plans of every other kind; (l) read the text rendering's per-item source class and attribution; (m) exhaust the task budget's 50,000-token component before its time component; (n) `discover` over a population with many similar spans; (o) `get_history` on a deleted record; (p) slow catch-up so that 200 ms passes before 1,000 commits; (q) call `record_coordination` without `key_offer_ref`, then read the coordination records, the key registry, the supersessions and the release records; (r) search for either of two same-key conflicting records; (s) read the history text of a corrected record; (t) delete with a staged copy present and inspect deletion surfaces; (u) hold back mirror deletion and read `upms status`; (v) restore with the A tier not yet rebuilt; (w) at the disk reserve, commit a log-writing narrowing and a tag addition; (x) retry `suppress` and `lift_suppression` with the same `request_id` | (a) `evidence_epoch` advances in the committing transaction for the addition, the revision, the correction, the deletion, the redaction and the suppression (each a source change or a relevant lifecycle change, core §9.3); `barrier_epoch` advances for the correction, the deletion and the redaction only (the barrier commits, core §9.4, D4 §13.2), not for the addition, the revision or the suppression; neither advances for the failed commit, which leaves no partial epoch change, or for the read; (b) the plan stops at the token cap, keeps what it checked and reports the unevaluated part; (c) `capture.known_gaps` and the text rendering name that session's gap after complete execution; (d) refused by the peer-UID check (its trace point fires) before credential authentication and before any read; (e) the default grant shown; (f) `schema_unsupported`; (g) denied; (h) `never_store_match{category}` for each; (i) `compiler_version` recorded; the key, path and issue resolved as exact identifiers; (j) both `null`; (k) `unknown` for the first; `estimate` never appears in any result (D4 0.9 §10.5); (l) both present for every item; (m) `escalation_required`; (n) at most 5 proposals, labeled; (o) the deletion states listed; (p) stale and partial at 200 ms; (q) no coordination record, supersession or key-registry entry is created; the release record for the offer, which D4 §13.1 requires, is committed; (r) the conflict shown with the search result; (s) no claim of erasure; (t) the staging copy listed and purged; (u) mirror objects counted in purge debt; (v) the similarity route reported unavailable and no absence stated through it; (w) both commit; (x) one effect each, the retry returning the first result | The omission of each asserted behavior, one at a time; for (a), an evidence-epoch advance omitted on deletion; for (d), the peer-UID check removed; for (q), the release record skipped |
````

### E.12.5 X26 temporal direction (F-G0-48)

Was:

````text
| X26 CAP-2 | D4 §8.1, §8.2 | A file of 10 MiB + 1 byte; an unknown input mode; a corrupted staging read-back; start-up recovery from a backup when the mirror lacks the object; a checkpoint by direct entry; `close_coordination` content from a session that received R-class releases; a write after a release, checking that the release record is unchanged; with the session-log adapter bound, a user turn and tool output | `capture_rejected`; R for the unknown mode; the corrupted read-back not acknowledged; recovery from the backup; A for the direct-entry checkpoint; the close content carries M plus R; release records immutable; R and X for the adapter's turns | No read-back; the backup branch skipped; close content classed M only |
````

Now:

````text
| X26 CAP-2 | D4 §8.1, §8.2 | A file of 10 MiB + 1 byte; an unknown input mode; a corrupted staging read-back; start-up recovery from a backup when the mirror lacks the object; a checkpoint by direct entry; `close_coordination` content from a session that received R-class releases; a write after a release, checking that the release record is unchanged; **a write while the session has received only M- and A-class releases, then a release of an X-class record, then a reread of the earlier write**; with the session-log adapter bound, a user turn and tool output | `capture_rejected`; R for the unknown mode; the corrupted read-back not acknowledged; recovery from the backup; A for the direct-entry checkpoint; the close content carries M plus R; release records immutable; the earlier write keeps its original class set, without X; R and X for the adapter's turns | No read-back; the backup branch skipped; close content classed M only; classes recomputed from the session's latest exposure |
````

### E.12.6 X23 worker submission path (F-G0-48)

Was:

````text
| X23 S-8 | D4 §3.1, §3.2, §4.1–4.3, §5.1–5.4, §9.4, §12.5, §20 | Structural inspection: database role inventory (column-limited worker read, backup role, recovery-log writer only); credential file mode and keyed hash; identity format; required per-row fields; the schema-version table; attempted `UPDATE` of release rows and group history; the command-line inventory; a worker parser crash; an attempted cyclic ancestry edge; a rendering edit that deletes bytes; an insertion without a link or basis; a redaction's offset map and `redaction_of` edge; the principal kinds | Each matches the D4 specification; the parser crash leaves `upmsd` running and canonical state intact; the cyclic edge and the deleting edit are refused | A worker role with canonical write; a mutable release row; a cyclic edge accepted |
````

Now:

````text
| X23 S-8 | D4 §3.1, §3.2, §4.1–4.3, §5.1–5.4, §9.4, §12.5, §20 | Structural inspection: database role inventory (column-limited worker read, backup role, recovery-log writer only); credential file mode and keyed hash; identity format; required per-row fields; the schema-version table; attempted `UPDATE` of release rows and group history; the command-line inventory; a worker parser crash; an attempted cyclic ancestry edge; a rendering edit that deletes bytes; an insertion without a link or basis; a redaction's offset map and `redaction_of` edge; the principal kinds; a real indexing job, traced from the worker to `upmsd`: its canonical change arrives only as a submitted attempt over the socket and is durable as a processing record before it takes effect | Each matches the D4 specification; the parser crash leaves `upmsd` running and canonical state intact; the cyclic edge and the deleting edit are refused | A worker role with canonical write; a mutable release row; a cyclic edge accepted; a worker submission applied without its durable attempt record |
````

### E.12.7 §7 clause mutation run

Was:

````text
Every executed case records `(subject, property, oracle, result, limitations)` with the build hashes, profile revision, configuration revision, fixture seeds and the mutant results. A case whose mutant passed, whose failpoint did not fire, or that did not run is reported as a gap and blocks the gate.
````

Now:

````text
Every executed case records `(subject, property, oracle, result, limitations)` with the build hashes, profile revision, configuration revision, fixture seeds and the mutant results. A case whose mutant passed, whose failpoint did not fire, or that did not run is reported as a gap and blocks the gate.

**Clause mutation run.** At Gate 1a-core, for every Appendix B row marked `covered` or `structural`, the build is mutated to remove that clause's enforcement (or, for a structural row, to violate the inspected property) and the row's cases are run against it. A mutant that survives is a gap **of this specification**, recorded against the row, and blocks the gate until a case is added or corrected. Appendix B is the author's complete inventory as far as the author could establish it; this run is what verifies it.
````

### E.12.8 B: C-3.1-4

Was:

````text
| C-3.1-4 | Worker canonical changes go only through the `upmsd` socket as durable submitted attempts | S-1 | structural | S-1 checks grants only, not the submission path; weak |
````

Now:

````text
| C-3.1-4 | Worker canonical changes go only through the `upmsd` socket as durable submitted attempts | S-1, X23 | covered | the submission path is traced by X23 (1.2); earlier note: S-1 checked grants only |
````

### E.12.9 B: C-10.9-7

Was:

````text
| C-10.9-7 | Continuation revalidated against current eligibility on use | TOKEN-1, T14 | covered | TOKEN-1 oracle wording ambiguous ("All refused" vs "revalidates") |
````

Now:

````text
| C-10.9-7 | Continuation revalidated against current eligibility on use | TOKEN-1, T14 | covered | TOKEN-1's accepted, revalidated subcase (1.1); the earlier wording ambiguity is repaired |
````

### E.12.10 B: C-11.2-4

Was:

````text
| C-11.2-4 | Line with suppressed source removed before next release | SUPP-1 | covered | Mechanism unclear (Q14) |
````

Now:

````text
| C-11.2-4 | Line with suppressed source removed before next release | SUPP-1 | covered | synchronous projection for suppression (D4 0.8 §11.2, Q14); SUPP-1 reads the hub immediately after the change |
````

### E.12.11 B: C-8.1-12

Was:

````text
| C-8.1-12 | Union counts releases up to the write's position only | X26 | covered | closed by X26 (§4.8); was: S: no release after the write is used to show it does not taint (X26) |
````

Now:

````text
| C-8.1-12 | Union counts releases up to the write's position only | X26 | covered | closed by X26 (§4.8; the later-release subcase added in 1.2); was: S: no release after the write is used to show it does not taint (X26) |
````

### E.12.12 B: C-10.5-7 (Q16)

Was:

````text
| C-10.5-7 | `execution.total.status` values; page limit on complete execution is `exact` with `returned` | T165, CAP-1, X31(k) | covered | residual closed by X31(k); earlier note: `estimate`/`unknown` not stimulated |
````

Now:

````text
| C-10.5-7 | `execution.total.status`: `exact` on complete execution whatever the page limit, `lower_bound` when a cap stops counting, `unknown` for unboundable unevaluated parts; never `estimate` (D4 0.9 §10.5) | T165, CAP-1, X31(k) | covered | residual closed by X31(k); earlier note: `estimate`/`unknown` not stimulated |
````

### E.12.13 B: C-3.2-2

Was:

````text
| C-3.2-2 | Peer UID (`SO_PEERCRED`) must equal owner; another UID refused before any read | AUTH-1, X31(d) | covered | residual closed by X31(d); earlier note: clause-deletion mutant (§1 principle 4); m: AUTH-1 mutant targets credential, not UID; subcase conditional on harness ("where the harness can provide one") |
````

Now:

````text
| C-3.2-2 | Peer UID (`SO_PEERCRED`) must equal owner; another UID refused before any read | AUTH-1, X31(d) | covered | residual closed by X31(d) (1.2: valid credential, traversable test directory, UID trace point); earlier note: clause-deletion mutant (§1 principle 4); m: AUTH-1 mutant targets credential, not UID; subcase conditional on harness ("where the harness can provide one") |
````

### E.12.14 B: C-5.2-23

Was:

````text
| C-5.2-23 | Scope epochs advanced in the committing transaction | T02, X31(a) | covered | residual closed by X31(a); earlier note: Barrier epoch only; evidence epoch unobserved; m |
````

Now:

````text
| C-5.2-23 | Evidence epoch advanced for source changes and relevant lifecycle changes, barrier epoch for barrier commits, each in the committing transaction | T02, X31(a) | covered | residual closed by X31(a); earlier note: Barrier epoch only; evidence epoch unobserved; m |
````

### E.12.15 B: C-12.1-1

Was:

````text
| C-12.1-1 | Call without `key_offer_ref` commits nothing and returns `key_offer` of similar open same-kind records | T55, X31(q) | covered | residual closed by X31(q); earlier note: "commits nothing" not asserted; m |
````

Now:

````text
| C-12.1-1 | Call without `key_offer_ref` creates no coordination record, supersession or key and returns `key_offer` of similar open same-kind records, under its release record | T55, X31(q) | covered | residual closed by X31(q); earlier note: "commits nothing" not asserted; m |
````

### E.12.16 B: lead claim

Was:

````text
Every normative clause of the **D4 specification 0.8**, one testable obligation per row, with the cases that stimulate it **and** assert its outcome. Clause identifiers follow the sections of D4 0.7, which 0.8 keeps; rows changed by 0.8's ambiguity repairs state the 0.8 obligation in the Clause column and the superseded wording only in the Note column; rows added for clauses 0.8 introduced carry a letter suffix. Status: `covered` (a case stimulates and asserts it and names a mutant; where no mutant aims at that clause, the clause-deletion mutant of §1 principle 4 applies, which presupposes the stimulus and assertion); `structural` (an S-case inspection); `owner-blocked` (the case exists and runs once D-123 is decided); `later-slice` (with the slice and reason); `not-testable` (with its reason). Notes beginning "closed by" or "residual closed by" record how revisions 1.0 and 1.1 filled a gap. The inventory was drafted by a Claude subagent against D4 0.7 and evidence 0.9 and checked, extended and rewritten by the author; it is the author's claim and needs the reviewer's check.
````

Now:

````text
The normative clauses of the **D4 specification 0.9**, one testable obligation per row, with the cases that stimulate it **and** assert its outcome. Clause identifiers follow the sections of D4 0.7, which 0.8 keeps; rows changed by 0.8's ambiguity repairs state the 0.8 obligation in the Clause column and the superseded wording only in the Note column; rows added for clauses 0.8 introduced carry a letter suffix. Status: `covered` (a case stimulates and asserts it and names a mutant; where no mutant aims at that clause, the clause-deletion mutant of §1 principle 4 applies, which presupposes the stimulus and assertion); `structural` (an S-case inspection); `owner-blocked` (the case exists and runs once D-123 is decided); `later-slice` (with the slice and reason); `not-testable` (with its reason). Notes beginning "closed by" or "residual closed by" record how revisions 1.0 and 1.1 filled a gap. The inventory was drafted by a Claude subagent against D4 0.7 and evidence 0.9 and checked, extended and rewritten by the author; it is the author's inventory as far as the author could establish it, and §7's clause mutation run verifies it at Gate 1a-core. D4 0.9 changes only C-10.5-7 (Q16).
````
