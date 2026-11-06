# UPMS Evidence Specification, Slice 1a-core, Change History (Candidate 0.2 → 0.3)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.3 repairs the Codex review of 0.2 (`UPMS_Gate0_Specification_0_2_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.2, the edits give 0.3 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2.md` | `662c5ac00cf1494566b91308442fa2ddd133ddc698f1db04d69f1c9321075b3b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_3.md` | `9f48f96aeeedf1a032555de889dd076e3496b68d68a60a67b816bc97878f6646` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-05 | T17 adds the 1,000-token case, `capacity_unknown` and the byte bound | T17 |
| F-G0-06 | T64-sum covers every agent-write path | T64-sum |
| F-G0-07 | DEC-1 refuses the no-exposure recorded decision | DEC-1 |
| F-G0-11 | T02 case (d): live sender with a cut control connection | T02 |
| F-G0-12, F-G0-13 | RL-1 rewritten for the log-first protocol, with recall during an outage | RL-1 |
| F-G0-14 | T13 destroys the primary KMS state and checks decryption; PURGE-M covers mirror and standby purge | T13, PURGE-M |
| F-G0-15 | Bundles separated from constructions; exact-identifier construction first; engine time never proves infeasibility; validation case added | §6.4 |
| F-G0-16 | Improvement only when the lower endpoint is above zero; analysis validated on fixed results | §6.6 |
| F-G0-17 | New §6.7 declaration-correctness measurement | §6.7 |
| F-G0-18 | T13 narrows one session's grant | T13 |

## Edits

### E.3.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 0.2
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 0.3
````

### E.3.2 Kind

Was:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revision 0.2 repairs the Codex review of 0.1 (`UPMS_Gate0_Specification_0_1_Independent_Review.md`, NO-PASS); the change map is `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md`.
````

Now:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revision 0.2 repaired the Codex review of 0.1; revision 0.3 repairs the Codex review of 0.2 (`UPMS_Gate0_Specification_0_2_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md`, `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_3_Change_History.md`.
````

### E.3.3 Bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_2.md` ("profile §n").
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_3.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_3.md` ("profile §n").
````

### E.3.4 T02 (F-G0-11)

Was:

````text
| T02 | D1, R1 | Delete and, separately, correct a record while reads of it are held at each release stage: (a) stalled at `release.after_commit_before_send` (committed, not sending); (b) stalled at `release.mid_send` (sending); (c) with the send owner killed during its write | The oracle is **what the send owner writes to the Codex stream or the terminal after the barrier is acknowledged**, captured byte for byte: nothing of the affected item. (a) the barrier fences the right and acknowledges; the resumed send owner gets `release_revoked` and writes nothing. (b) the barrier waits; if the stall outlasts the deadline it fails `barrier_deadline_failed` and stays pending, never acknowledged. (c) the right ends `aborted`, the barrier then acknowledges, and the release record lists the bytes as prior exposure | A send owner that writes without `begin_send`; a barrier that fences only uncommitted rights |
````

Now:

````text
| T02 | D1, R1 | Delete and, separately, correct a record while reads of it are held at each release stage: (a) stalled at `release.after_commit_before_send` (committed, not sending); (b) stalled at `release.mid_send` (sending); (c) with the send owner killed during its write; (d) stalled at `release.mid_send` while the harness cuts the send owner's control connection to `upmsd` and keeps its process and output stream alive, then lets the write resume | The oracle is **what the send owner writes to the Codex stream or the terminal after the barrier is acknowledged**, captured byte for byte: nothing of the affected item. (a) the barrier fences the right and acknowledges; the resumed send owner gets `release_revoked` and writes nothing. (b) the barrier waits; if the stall outlasts the deadline it fails `barrier_deadline_failed` and stays pending, never acknowledged. (c) the right ends `aborted` on the observed process exit, the barrier then acknowledges, and the release record lists the bytes as prior exposure. (d) the right is `uncertain`; the barrier does not acknowledge until the process exit is observed, or fails at the deadline; no affected byte appears after an acknowledgement | A send owner that writes without `begin_send`; a barrier that fences only uncommitted rights; treating control-connection loss as `aborted` |
````

### E.3.5 T17 (F-G0-05)

Was:

````text
| T17 | O3, O6 | `get_context` with `remaining_input_tokens` of 10,000 (allowance 2,000), of 100,000 (allowance 8,000), and with none supplied; a long tool-schema reservation reflected in the runtime's reported remaining input; measurement by a substitute tokenizer that undercounts by 2% on one fixture; an ancestry fan-out above the limit; a capture flood; disk at the reserve | Allowances 2,000 and 8,000; without remaining input the fixed allowance and `capacity_unverified: true`; the undercounting substitute is rejected by its never-undercount check (profile P-6); bounded traversal reported; backpressure with capture refused before acknowledgement; barriers and purge still serviceable at the reserve | A fixed 8,000-token allowance; purge stopped by disk admission |
````

Now:

````text
| T17 | O3, O6 | `get_context` with `remaining_input_tokens` of 100,000 (allowance 8,000), 10,000 (2,000), 1,000 (200) and none; a long tool-schema reservation reflected in the runtime's reported remaining input; measurement without the actual tokenizer; an ancestry fan-out above the limit; a capture flood; disk at the reserve | Allowances 8,000, 2,000 and 200; without remaining input, `capacity_unknown` and no extras; without the actual tokenizer, sizes by UTF-8 byte count, never exceeding the allowance in actual tokens on any fixture; bounded traversal reported; backpressure with capture refused before acknowledgement; barriers and purge still serviceable at the reserve | A fixed allowance when remaining input is unknown; a token estimate below the byte bound; purge stopped by disk admission |
````

### E.3.6 T64-sum (F-G0-06)

Was:

````text
| T64-sum | P1 | Release an R-class and an X-class record to a session, then have it save an unmarked summary in its own words | The note's classes are M plus R and X (D4 §8.1); its restriction tags are only those its writer set | A note classed M only |
````

Now:

````text
| T64-sum | P1 | Release an R-class and an X-class record to a session, then have it write, unmarked and in its own words: a note, a checkpoint, a coordination record's value, a rendering, and (if the session-log adapter is bound) a turn the adapter captures | Every one of these records carries M plus R and X (D4 §8.1); restriction tags are only those its writer set | Any of the five classed M only |
````

### E.3.7 DEC-1 (F-G0-07)

Was:

````text
| DEC-1 | CO1, core §6.9 checks 1–5 **[D-123]** | Record decisions: `recorded` with an exposure reference that does not resolve, and with one at a later position; `recorded` from an agent session (exposure set by the core); `recorded` by direct entry declaring no UPMS views; `reported` with no exposure; a `recorded` decision whose basis is a rendering; a decision whose basis event is later retracted; kinds `finalization`, `override`, `resolution`; status `validated` | Unresolvable and later exposure refused; agent exposure equals the session's exposure; "decided without cited UPMS views" rendered; `reported` accepted without exposure; rendering basis refused for `recorded`; "cites a withdrawn record" appears on every projection after the retraction; the three kinds refused `decision_kind_unsupported`; `validated` refused; every decision rendered with its status, never as in force | Accepting a recorded decision without exposure; a withdrawn basis rendered without its label |
````

Now:

````text
| DEC-1 | CO1, core §6.9 checks 1–5 **[D-123]** | Record decisions: `recorded` with an exposure reference that does not resolve, with one at a later position, and with none; `recorded` from an agent session (exposure set by the core); `recorded` by direct entry citing the decider's command-line views; `reported` with no exposure; a `recorded` decision whose basis is a rendering; a decision whose basis event is later retracted; kinds `finalization`, `override`, `resolution`; status `validated` | Unresolvable, later and missing exposure refused `exposure_required`; agent exposure equals the session's exposure; cited views accepted; `reported` accepted without exposure; rendering basis refused for `recorded`; "cites a withdrawn record" appears on every projection after the retraction; the three kinds refused `decision_kind_unsupported`; `validated` refused; every decision rendered with its status, never as in force | Accepting a recorded decision without exposure; a withdrawn basis rendered without its label |
````

### E.3.8 RL-1 (F-G0-12, F-G0-13)

Was:

````text
| RL-1 | Recovery log (D4 §14.2) | Fail at `log.before_local_append`; at `log.before_offsite_send` with the secondary unreachable; at `log.drop_offsite_ack` after a durable off-site append; crash at `log.after_local_append` before replication; crash at `commit.before_commit_prepared` after the acknowledgement; retry each with the same `request_id`; restore from each resulting state | Local-append failure rolls back and is not acknowledged; the unreachable and dropped-acknowledgement cases return `in_doubt`, are never acknowledged, and complete exactly once when the secondary is reachable, after which the retry returns the stored result; the crash cases resolve at start; in every case the canonical store and both log copies agree, and restore applies the same entries; reads continue throughout | Rolling back after a durable local append; acknowledging before the off-site copy holds the entry |
````

Now:

````text
| RL-1 | Recovery log (D4 §14.2) | (a) Cut the secondary before an append and, during the cut, run captures and a real recall whose release record must commit; (b) drop the acknowledgement after a durable off-site append; (c) crash after the local append and before replication; (d) crash after both appends and before the canonical commit; (e) delete the local log after an off-site append, then restart; (f) report a durability failure after a complete local write; (g) tear the local tail, with and without the off-site copy holding that position; (h) change a precondition between the append and the canonical commit; retry each with the same `request_id`; restore from each resulting state | (a) log-writing operations return `pending` and are never acknowledged; captures and the recall complete and are delivered during the cut; (b)–(g) each entry is resolved exactly once after reconciliation: present in either authenticated copy means present; a torn tail is replaced from the off-site copy or discarded only when that copy lacks it; (h) ends in a void entry and `revision_conflict`; the retry returns `pending`, then the stored result; in every case the canonical store and both log copies agree, and restore applies the same entries | Holding a canonical lock across the off-site wait; deciding by local absence before reconciliation; rolling back after an uncertain durable append |
````

### E.3.9 T13 (F-G0-14, F-G0-18)

Was:

````text
| T13 (slice part) | D1, D2, O2 | Restore (a) without the latest recovery-log position, (b) with a stale copy, (c) after node loss (promote the secondary), (d) from a corruption recovery cut; before the loss commit a narrowing, a configuration narrowing, a correction, a restriction tag and a deletion inside the RPO window; (e) additionally remove from the restored canonical state the narrowing's and the correction's canonical rows and the correction's replacement, keeping their authentic log entries | (a) and (b) stay closed: no serving or derivation; (c) and (d) apply the log before serving; nothing deleted is resurrected; the deletion reports `purged_live` while backups hold it; the narrowing, configuration, correction and tag survive; in (e) they are re-established from the log's replayable state, the missing replacement is listed in `missing_references` and rendered "missing since restore"; a restore record names the fault class and gap, and coverage and history reads say so **[D-123 for the restore coverage line]**. Parts of core T13 about access records, markers, quarantine, blocks, sealing and objections are for the slices that introduce them | Serving before the log is applied; reapplying an older configuration when the newer row is missing |
````

Now:

````text
| T13 (slice part) | D1, D2, O2 | Restore (a) without the latest recovery-log position, (b) with a stale copy, (c) after node loss (promote the secondary, with the primary's KMS state destroyed), (d) from a corruption recovery cut; before the loss commit a scope narrowing, a configuration narrowing, **a narrowing of one particular session's grant**, a correction, a restriction tag and a deletion inside the RPO window; (e) additionally remove from the restored canonical state the narrowings' and the correction's canonical rows and the correction's replacement, keeping their authentic log entries | (a) and (b) stay closed: no serving or derivation; (c) and (d) apply the log before serving, and every restored payload decrypts with the surviving KMS state; nothing deleted is resurrected; the deletion reports `purged_live` while backups hold it; the narrowings, configuration, correction and tag survive, and the narrowed session cannot use more than its narrowed grant after resuming, while another session keeps the default; in (e) they are re-established from the log's replayable state, the missing replacement is listed in `missing_references` and rendered "missing since restore"; a restore record names the fault class and gap, and coverage and history reads say so **[D-123 for the restore coverage line]**. Parts of core T13 about access records, markers, quarantine, blocks, sealing and objections are for the slices that introduce them | Serving before the log is applied; reapplying an older configuration when the newer row is missing; replaying only the default grant |
````

### E.3.10 D2-status and PURGE-M (F-G0-14)

Was:

````text
| D2-status | D2 | For a completed deletion, call `deletion_status` | Evidence for every live surface; backups awaiting rotation with dates; retained exceptions; releases outside UPMS by session | Status omitting releases |
````

Now:

````text
| D2-status | D2 | For a completed deletion, call `deletion_status` | Evidence for every live surface on both nodes; backups awaiting rotation with dates; retained exceptions; releases outside UPMS by session | Status omitting releases |
| PURGE-M | D2, RT11 | Delete a unit; then hold the secondary's mirror deletion back with a fault proxy; separately hold the standby's replay | The deletion does not reach `purged_live` while the mirror object or the standby still holds the target; `deletion_status` names the waiting surface; after release it completes | Declaring `purged_live` from primary surfaces only |
````

### E.3.11 k*: joint cost (F-G0-15)

Was:

````text
2. **Joint cost.** The cost of a candidate response is computed on the **union** of the bundles it uses, with shared spans counted once, plus the answer text for the parts it settles: returned context measured with the profile's tokenizer, internal tokens as consumed, and engine time **measured by running the response's plans on the product**, never estimated additively.
````

Now:

````text
2. **Joint cost.** The cost of a candidate response is computed on the **union** of the bundles it uses, with shared spans counted once, plus the answer text for the parts it settles: returned context measured with the profile's tokenizer, and internal tokens as consumed. Engine time depends on the **retrieval construction**, not on the bundle: the same bundle can be reached by a slow broad plan or a fast plan over exact identifiers.
````

### E.3.12 k*: witness (F-G0-15)

Was:

````text
3. **Witness.** A subset `S` of parts is shown feasible only by a witness: one response, with its retrieval run on the product within the effective budget, that settles exactly `S`.
````

Now:

````text
3. **Witness.** A subset `S` of parts is shown feasible only by a witness: one response, with its retrieval run on the product within the effective budget, that settles exactly `S`. For each bundle combination the adjudicator tries the **exact-identifier construction first** (plans over the bundle's record and span identifiers, which the reference budget lets the adjudicator know), then others. A failed witness invalidates that witness only.
````

### E.3.13 k*: search (F-G0-15)

Was:

````text
4. **Search.** For `n ≤ 6`, try subsets from the largest down. For `n > 6`, solve an exact integer program over bundle choices with span-level variables (so shared spans are counted once) for the returned-context and token components, take its optimum as the next candidate, build and run the witness, and add a constraint excluding any candidate whose run exceeds a measured component; repeat until a witness succeeds.
````

Now:

````text
4. **Search.** For `n ≤ 6`, try subsets from the largest down. For `n > 6`, solve an exact integer program over bundle choices with span-level variables (so shared spans are counted once) for the returned-context and token components, take its optimum as the next candidate and build witnesses for it as in step 3; a candidate is set aside only when every construction tried for it failed, and that never counts as a proof (step 5).
````

### E.3.14 k*: proof (F-G0-15)

Was:

````text
5. **Proof of a larger subset's infeasibility.** A larger subset is excluded only by: no answer to one of its parts exists in the eligible corpus; or every combination of bundles covering it exceeds the returned-context or token limit on the union (shown by the integer program's infeasibility); or its runs exceed the engine cap for every bundle combination tried, with the combinations listed. When a larger subset is excluded only by untried combinations, `k*` is **unknown** and the best witness is recorded as a lower bound (D2 §10.1: an unknown `k*` is never zero).
````

Now:

````text
5. **Proof of a larger subset's infeasibility.** A larger subset is excluded only by: no answer to one of its parts exists in the eligible corpus; or every combination of bundles covering it exceeds the returned-context or token limit on the union, shown by the integer program's infeasibility. These bounds hold for every construction, since any response must return the spans it cites. **Engine time never proves infeasibility**: a larger subset whose only obstacle is that the constructions tried exceeded the engine cap leaves `k*` **unknown**, with the best witness recorded as a lower bound (D2 §10.1: an unknown `k*` is never zero).
````

### E.3.15 k*: validation (F-G0-15)

Was:

````text
6. **Validation.** Before qualification the rubric is run on fixed counterexamples, including seven parts sharing one 100-token fragment within a 107-token allowance (`k* = 7`, not 1) and parts with alternative routes of different cost; a rubric that returns the wrong `k*` on any of them is not used.
````

Now:

````text
6. **Validation.** Before qualification the rubric is run on fixed counterexamples: seven parts sharing one 100-token fragment within a 107-token allowance (`k* = 7`, not 1); parts with alternative bundles of different cost; and one bundle reachable both by a broad plan that exceeds the engine cap and by an exact-identifier plan within it (`k*` counts it). A rubric that returns the wrong `k*` on any of them is not used.
````

### E.3.16 analysis direction (F-G0-16)

Was:

````text
**Analysis.** The **single preregistered primary outcome** is the paired difference in mean completion between UPMS and B1 over held-out episodes, with a 95% bias-corrected and accelerated bootstrap interval over episodes (10,000 resamples, fixed seed). The gate's improvement condition holds if that interval excludes zero (core §15.2). Comparisons with B0 and B2 and per-category results are secondary and descriptive. **Regression condition:** for each category, the upper end of the 95% interval of B-best minus UPMS completion must not exceed 5 percentage points, where B-best is the best baseline in that category. If the sample cannot establish the rule, the result is inconclusive and a new evaluation is specified (core §15.2).
````

Now:

````text
**Analysis.** The **single preregistered primary outcome** is the paired difference in mean completion, **UPMS minus B1**, over held-out episodes, with a 95% bias-corrected and accelerated bootstrap interval over episodes (10,000 resamples, fixed seed). The gate's improvement condition holds **only if the interval's lower endpoint is strictly above zero** (core §15.2: "improves with a paired 95% interval excluding zero"); an interval entirely below zero is a decrease and fails, and an interval containing or touching zero is inconclusive. Comparisons with B0 and B2 and per-category results are secondary and descriptive. **Regression condition:** for each category, the upper end of the 95% interval of B-best minus UPMS completion must not exceed 5 percentage points, where B-best is the best baseline in that category. If the sample cannot establish the rule, the result is inconclusive and a new evaluation is specified (core §15.2). **Validation of the analysis:** before freezing, the analysis code is run on fixed synthetic results with a known positive effect, a known negative effect and no effect, and must return pass, fail and inconclusive respectively.
````

### E.3.17 §6.7 declaration correctness (F-G0-17)

Was:

````text
## 7. Evidence records
````

Now:

````text
### 6.7 Declaration correctness (D2 §9.2; annex R18)

D2 §9.2 requires "the rate of wrong declared referents in agents' writes, measured on a sample", and annex R18 names "Missing and wrong-referent rates for the Codex integration" for Gate 1a-core. Missing declarations are I-3. Wrong referents are measured as follows:
- **Sample.** A random sample of agent writes with declarations from the qualification sessions, stratified by language (English, Chinese, mixed), drawn after the sessions end; its size and seed are recorded in the freeze record (*at freeze*).
- **Reference.** For each declared mention, two adjudicators independently establish the intended referent from the session's context and the memory's records, without seeing the declaration; disagreements are resolved visibly; a mention that stays ambiguous after resolution is counted as ambiguous, not as right or wrong.
- **Report.** Counts and denominators of correct, wrong and ambiguous referents per language, the adjudicators' disagreement rate, and the one-sided 95% exact bound on the wrong-referent rate. No acceptance threshold is set here: a limit, if any, is the owner's (D-120, D-122). Wrong but readable declarations stay accepted as authored records (T150).

## 7. Evidence records
````

### E.3.18 map D2

Was:

````text
| D2 | D2-status, T84, T112 |
````

Now:

````text
| D2 | D2-status, PURGE-M, T84, T112 |
````

### E.3.19 map RT7

Was:

````text
| RT7 (declarations, rule extraction, author renderings) | T142, T150, T163 |
````

Now:

````text
| RT7 (declarations, rule extraction, author renderings) | T142, T150, T163, §6.7 |
````
