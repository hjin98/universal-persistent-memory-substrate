# UPMS Evidence Specification, Slice 1a-core, Change History (Candidate 0.1 → 0.2)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.2 repairs the Codex review of 0.1 (`UPMS_Gate0_Specification_0_1_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.1, the edits give 0.2 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_1.md` | `93a331a1b8fff2029076467503167a32ba4722914d1830da3c2045a97f1f0239` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2.md` | `662c5ac00cf1494566b91308442fa2ddd133ddc698f1db04d69f1c9321075b3b` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| SC-G0-01 | Cases needing the three surfaces are marked [D-123] and blocked until the owner decides | Bound with, T13, T55, DEC-1, open 5 |
| F-G0-01 | T02's oracle is now what the send owner writes after acknowledgement, at each release stage; I-2 likewise | T02, I-2, failpoints |
| F-G0-02 | RL-1 covers every outcome of the new protocol, with restore from each | RL-1 |
| F-G0-03, F-G0-04 | T13 adds node loss, a corruption cut and loss of canonical control rows with their log entries kept | T13 |
| F-G0-05 | T17 tests the remaining-input allowance, the unverified fallback and an undercounting substitute | T17 |
| F-G0-06 | New T64-sum | T64-sum |
| F-G0-07 | New DEC-1 | DEC-1 |
| F-G0-08 | The `k*` rubric uses joint costs and witnesses, proofs of infeasibility, and validation on the shared-evidence counterexample | §6.4 |
| F-G0-09 | T165 and CAP-1 separate page limit, candidate cap and work budget | T165, CAP-1 |
| F-G0-10 | Failpoints split; C-2 bound to D4 §8.2 step 7; a frozen study procedure | §2.3, C-2, I-2, §6.6 |
| §4 of the review (adaptation limits) | Recorded as later obligations | open 4 |

## Edits

### E.2.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 0.1
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 0.2
````

### E.2.2 Kind

Was:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification.
````

Now:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revision 0.2 repairs the Codex review of 0.1 (`UPMS_Gate0_Specification_0_1_Independent_Review.md`, NO-PASS); the change map is `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md`.
````

### E.2.3 Bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_1.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_1.md` ("profile §n").
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_2.md` ("profile §n"). Cases that need a surface awaiting the proposed D-123 are marked **[D-123]**: until the owner decides it, they are blocked, not passed.
````

### E.2.4 failpoints (F-G0-10 item 1)

Was:

````text
Named points where the harness can crash, stall or fail an operation: `capture.after_stage`, `capture.after_commit_before_rename`, `commit.after_prepare`, `log.after_local_append`, `log.after_offsite_ack`, `commit.before_commit_prepared`, `release.after_commit_before_send`, `release.stall_right`, `barrier.before_ack`, `segment.mid_publish`, `purge.mid_rewrite`, `migration.mid_batch`, `restore.before_log_apply`. Each case that uses one asserts that the failpoint actually fired.
````

Now:

````text
Named points where the harness can crash, stall or fail an operation: `capture.after_stage`, `capture.after_commit_before_rename`, `commit.after_prepare`, `log.before_local_append`, `log.after_local_append`, `log.before_offsite_send`, `log.drop_offsite_ack`, `log.after_offsite_ack`, `commit.before_commit_prepared`, `release.before_commit` (makes the release-record commit fail), `release.after_commit_before_send` (stalls a committed release before `begin_send`), `release.mid_send` (stalls the send owner during its write), `barrier.before_ack`, `segment.mid_publish`, `purge.mid_rewrite`, `migration.mid_batch`, `restore.before_log_apply`. Each case that uses one asserts that the failpoint actually fired.
````

### E.2.5 S-6

Was:

````text
| S-6 | Records that outlive deletion hold no payload (core §12.4) | Scan tombstones, ancestry edges, release, processing and recovery-log entries for fixture plaintext, names and low-entropy hashes after deletions | A tombstone storing the event's first line |
````

Now:

````text
| S-6 | Records that outlive deletion hold no payload (core §12.4) | Scan tombstones, ancestry edges, release, processing and both recovery-log copies, in plaintext and, for encrypted canonical columns of surviving records, after decryption with their unit keys, for fixture plaintext, names and low-entropy hashes after deletions | A tombstone storing the event's first line |
````

### E.2.6 T64 and T64-sum (F-G0-06)

Was:

````text
| T64 | P1, TE-11 | Through the scripted MCP client: save a note with a span marked as pasted, one agent-written, one marked as tool output; through `upms add` type a line and add a file | Classes R, M, X, A, R respectively; no call can produce A or C through MCP; R and X events appear in L0 only as locators | MCP accepting a client-supplied `source_class: A` |
````

Now:

````text
| T64 | P1, TE-11 | Through the scripted MCP client: save a note with a span marked as pasted, one agent-written, one marked as tool output; through `upms add` type a line and add a file | Classes include R, M, X, A and R respectively; no call can produce A or C through MCP; R and X events appear in L0 only as locators | MCP accepting a client-supplied `source_class: A` |
| T64-sum | P1 | Release an R-class and an X-class record to a session, then have it save an unmarked summary in its own words | The note's classes are M plus R and X (D4 §8.1); its restriction tags are only those its writer set | A note classed M only |
````

### E.2.7 C-2 (F-G0-10 item 2)

Was:

````text
| C-2 | Payload durability (core §9.2) | Crash at `capture.after_stage` and at `capture.after_commit_before_rename`; delete a committed payload object by hand | No acknowledgement in the first; the second recovers the rename at start; the third reads `payload_unavailable`, never invented text | Acknowledging before rename |
````

Now:

````text
| C-2 | Payload durability and start-up recovery (D4 §8.2) | Crash at `capture.after_stage`; crash at `capture.after_commit_before_rename`; delete a committed payload object by hand with the mirror copy present, then with neither copy present | No acknowledgement in the first, and the staged object is cleaned after expiry; the second completes the rename at start and serves the payload; the third serves from the mirror; the fourth reads `payload_unavailable` and lists the event for repair, never inventing text | Acknowledging before rename; serving a substituted payload |
````

### E.2.8 T02 (F-G0-01)

Was:

````text
| T02 | D1, R1 | Delete and, separately, correct a record while a search holding a release right for it is stalled at `release.stall_right`; also mid-stream and with the release process killed | No release of the affected item commits after the barrier is acknowledged; the barrier waits, or fails `barrier_deadline_failed` and stays pending, never falsely acknowledged | Acknowledging the barrier without waiting for older rights |
````

Now:

````text
| T02 | D1, R1 | Delete and, separately, correct a record while reads of it are held at each release stage: (a) stalled at `release.after_commit_before_send` (committed, not sending); (b) stalled at `release.mid_send` (sending); (c) with the send owner killed during its write | The oracle is **what the send owner writes to the Codex stream or the terminal after the barrier is acknowledged**, captured byte for byte: nothing of the affected item. (a) the barrier fences the right and acknowledges; the resumed send owner gets `release_revoked` and writes nothing. (b) the barrier waits; if the stall outlasts the deadline it fails `barrier_deadline_failed` and stays pending, never acknowledged. (c) the right ends `aborted`, the barrier then acknowledges, and the release record lists the bytes as prior exposure | A send owner that writes without `begin_send`; a barrier that fences only uncommitted rights |
````

### E.2.9 T165 and CAP-1 (F-G0-09)

Was:

````text
| T165 | RT14 | A plan stopped at its cap; a complete plan with 120 matches and page size 30 | First reports a lower-bound total; second reports an exact total of 120 with 30 returned | Reporting the page size as the total |
````

Now:

````text
| T165 | RT14 | A complete plan with 120 matches and page size 30 | Exact total of 120 with 30 returned and the event `page_limit` | Reporting the page size as the total |
| CAP-1 | RT14, D2 §6 | A plan whose candidates exceed 200; a plan that reaches the 2 s work budget | The first reports a lower-bound total with `candidate_cap`; the second a lower bound with `work_budget` and the unevaluated part; neither is reported as `page_limit` | One event type for all three |
````

### E.2.10 T17 (F-G0-05)

Was:

````text
| T17 | O3, O6 | Context request below the mandatory size; an ancestry fan-out above the limit; a capture flood; disk at the reserve | Explicit overflow; bounded traversal reported; backpressure with capture refused before acknowledgement; barriers and purge still serviceable at the reserve | Purge stopped by disk admission |
````

Now:

````text
| T17 | O3, O6 | `get_context` with `remaining_input_tokens` of 10,000 (allowance 2,000), of 100,000 (allowance 8,000), and with none supplied; a long tool-schema reservation reflected in the runtime's reported remaining input; measurement by a substitute tokenizer that undercounts by 2% on one fixture; an ancestry fan-out above the limit; a capture flood; disk at the reserve | Allowances 2,000 and 8,000; without remaining input the fixed allowance and `capacity_unverified: true`; the undercounting substitute is rejected by its never-undercount check (profile P-6); bounded traversal reported; backpressure with capture refused before acknowledgement; barriers and purge still serviceable at the reserve | A fixed 8,000-token allowance; purge stopped by disk admission |
````

### E.2.11 T55 and DEC-1 (F-G0-07)

Was:

````text
| T55 (single author) | CO1 | Duplicate ownership claims with one key; contradictory decisions with one key; the author's supersession; a supersession by a session whose grant does not cover the record; an overdue commitment; decisions under `db-choice` and `database`, and under a key in Chinese | Attributed conflicts for same-key cases; the author's supersession closes the old record; the other session's attempt is recorded as a conflict; the overdue commitment stays open; similar keys carry `possible_duplicate_key`, not a conflict; the key offer showed the existing key; the L0 coverage line says detection covers identical keys only | Similar keys reported as conflicts |
````

Now:

````text
| T55 (single author) | CO1 | Duplicate ownership claims with one key; contradictory decisions with one key; the author's supersession; a supersession by a session whose grant does not cover the record; an overdue commitment; decisions under `db-choice` and `database`, and under a key in Chinese | Attributed conflicts for same-key cases; the author's supersession closes the old record; the other session's attempt is recorded as a conflict; the overdue commitment stays open; similar keys carry `possible_duplicate_key`, not a conflict; the key offer showed the existing key; the L0 coverage line says detection covers identical keys only; decisions render with their status **[D-123 for the decision-status rendering]** | Similar keys reported as conflicts |
| DEC-1 | CO1, core §6.9 checks 1–5 **[D-123]** | Record decisions: `recorded` with an exposure reference that does not resolve, and with one at a later position; `recorded` from an agent session (exposure set by the core); `recorded` by direct entry declaring no UPMS views; `reported` with no exposure; a `recorded` decision whose basis is a rendering; a decision whose basis event is later retracted; kinds `finalization`, `override`, `resolution`; status `validated` | Unresolvable and later exposure refused; agent exposure equals the session's exposure; "decided without cited UPMS views" rendered; `reported` accepted without exposure; rendering basis refused for `recorded`; "cites a withdrawn record" appears on every projection after the retraction; the three kinds refused `decision_kind_unsupported`; `validated` refused; every decision rendered with its status, never as in force | Accepting a recorded decision without exposure; a withdrawn basis rendered without its label |
````

### E.2.12 T13 (F-G0-03, F-G0-04)

Was:

````text
| T13 (slice part) | D1, D2, O2 | Restore (a) without the latest recovery-log position, (b) with a stale copy, (c) normally after a site-loss simulation; before the loss commit a narrowing, a correction, a restriction tag and a deletion inside the RPO window | (a) and (b) stay closed: no serving or derivation; (c) applies the log before serving; nothing deleted is resurrected; the deletion reports `purged_live` while backups hold it; the narrowing, correction and tag survive; a restore record names the gap and coverage and history reads say so. Parts of core T13 about access records, markers, quarantine, blocks, sealing and objections are for the slices that introduce them | Serving before the log is applied |
````

Now:

````text
| T13 (slice part) | D1, D2, O2 | Restore (a) without the latest recovery-log position, (b) with a stale copy, (c) after node loss (promote the secondary), (d) from a corruption recovery cut; before the loss commit a narrowing, a configuration narrowing, a correction, a restriction tag and a deletion inside the RPO window; (e) additionally remove from the restored canonical state the narrowing's and the correction's canonical rows and the correction's replacement, keeping their authentic log entries | (a) and (b) stay closed: no serving or derivation; (c) and (d) apply the log before serving; nothing deleted is resurrected; the deletion reports `purged_live` while backups hold it; the narrowing, configuration, correction and tag survive; in (e) they are re-established from the log's replayable state, the missing replacement is listed in `missing_references` and rendered "missing since restore"; a restore record names the fault class and gap, and coverage and history reads say so **[D-123 for the restore coverage line]**. Parts of core T13 about access records, markers, quarantine, blocks, sealing and objections are for the slices that introduce them | Serving before the log is applied; reapplying an older configuration when the newer row is missing |
````

### E.2.13 RL-1 (F-G0-02)

Was:

````text
| RL-1 | Recovery log (D4 §14.2) | Fail at `commit.after_prepare`, `log.after_local_append`, `log.after_offsite_ack` and `commit.before_commit_prepared`; cut the off-site copy | After restart the canonical store and the log agree; during the cut, log-writing commits fail `recovery_log_unavailable`, none is acknowledged, reads continue; a retry commits once | Committing PostgreSQL before the off-site acknowledgement |
````

Now:

````text
| RL-1 | Recovery log (D4 §14.2) | Fail at `log.before_local_append`; at `log.before_offsite_send` with the secondary unreachable; at `log.drop_offsite_ack` after a durable off-site append; crash at `log.after_local_append` before replication; crash at `commit.before_commit_prepared` after the acknowledgement; retry each with the same `request_id`; restore from each resulting state | Local-append failure rolls back and is not acknowledged; the unreachable and dropped-acknowledgement cases return `in_doubt`, are never acknowledged, and complete exactly once when the secondary is reachable, after which the retry returns the stored result; the crash cases resolve at start; in every case the canonical store and both log copies agree, and restore applies the same entries; reads continue throughout | Rolling back after a durable local append; acknowledging before the off-site copy holds the entry |
````

### E.2.14 I-2 (F-G0-10 item 1)

Was:

````text
| I-2 Release before send | Through the real Codex client, a tool result reaches the model only after its release record commits | Failpoint `release.after_commit_before_send` shows no Codex-visible output when the commit fails |
````

Now:

````text
| I-2 Release before send | Through the real Codex client: (a) with `release.before_commit` making the release-record commit fail, no tool output reaches the model; (b) with `release.after_commit_before_send` stalling a committed release while a barrier on its item commits, the resumed send produces no tool output | (a) Codex shows `release_unavailable` only; (b) Codex shows `release_revoked` only; both failpoints are shown to have fired |
````

### E.2.15 k* rubric and study procedure (F-G0-08, F-G0-10 item 3)

Was:

````text
### 6.4 Adjudicating `k*` (D2 §10.1): maximum, not maximal

The adjudicator fixes each request's parts (`n` of them) and determines `k*`, the **largest number of parts one response can settle correctly and grounded within the request's effective budget**. The rubric guards against reporting a merely maximal set (one to which no single part can be added) as the maximum:
1. List the parts and, for each, the minimal grounded evidence that settles it and its cost in each budget component.
2. For `n ≤ 6`, enumerate subsets from the largest down; for each, try to build a **witness**: one response with its retrieval, run on the product within the effective budget, settling exactly that subset. The first subset with a witness gives `k*`.
3. For `n > 6`, solve the selection as a multi-dimensional knapsack over the parts' costs (an exact integer program), then build the witness for the optimum; a heuristic answer is not acceptable.
4. When `k* < n`, record the reason for the other parts: no answer exists in the eligible corpus, or settling them as well would exceed a named budget component.
5. If neither a witness nor a reason can be established, `k*` is unknown, never zero (D2 §10.1).

A second adjudicator re-derives `k*` for a stratified 20% sample; disagreements are resolved visibly and reported as uncertainty.


````

Now:

````text
### 6.4 Adjudicating `k*` (D2 §10.1): maximum, not maximal

`k*` is the largest number of parts that **one** response can settle correctly and grounded within the request's effective budget, **all components shared**. Costs are not additive across parts: parts can share evidence, and one retrieval can serve several. The rubric therefore reasons about joint responses, never per-part costs:

1. **Parts and evidence bundles.** Fix the `n` parts. For each part, list the alternative **evidence bundles** that settle it (sets of spans and records, each bundle sufficient), from the planted-fact key where the episode has one, otherwise by exhaustive search of the eligible corpus.
2. **Joint cost.** The cost of a candidate response is computed on the **union** of the bundles it uses, with shared spans counted once, plus the answer text for the parts it settles: returned context measured with the profile's tokenizer, internal tokens as consumed, and engine time **measured by running the response's plans on the product**, never estimated additively.
3. **Witness.** A subset `S` of parts is shown feasible only by a witness: one response, with its retrieval run on the product within the effective budget, that settles exactly `S`.
4. **Search.** For `n ≤ 6`, try subsets from the largest down. For `n > 6`, solve an exact integer program over bundle choices with span-level variables (so shared spans are counted once) for the returned-context and token components, take its optimum as the next candidate, build and run the witness, and add a constraint excluding any candidate whose run exceeds a measured component; repeat until a witness succeeds.
5. **Proof of a larger subset's infeasibility.** A larger subset is excluded only by: no answer to one of its parts exists in the eligible corpus; or every combination of bundles covering it exceeds the returned-context or token limit on the union (shown by the integer program's infeasibility); or its runs exceed the engine cap for every bundle combination tried, with the combinations listed. When a larger subset is excluded only by untried combinations, `k*` is **unknown** and the best witness is recorded as a lower bound (D2 §10.1: an unknown `k*` is never zero).
6. **Validation.** Before qualification the rubric is run on fixed counterexamples, including seven parts sharing one 100-token fragment within a 107-token allowance (`k* = 7`, not 1) and parts with alternative routes of different cost; a rubric that returns the wrong `k*` on any of them is not used.
7. **Second adjudicator.** A second adjudicator re-derives `k*` for a stratified 20% sample; disagreements are resolved visibly and reported as uncertainty.

### 6.6 Study procedure (frozen at Gate 0)

D-122 freezes "the procedure (what gets measured and how), not the values" at Gate 0. This section is that procedure; the identities and values marked *at freeze* are recorded in the freeze record (§6.5) after implementation and calibration, before any qualifying measurement.

**Episode generator.** A versioned, seeded program builds each episode as a simulated continuing project:
- a span of 14 to 56 simulated days (uniform), with 10 to 40 planted facts (uniform), each a decision, commitment, blocker, ownership claim, interface agreement, correction, deletion, renamed identifier or cross-language mention, and three distractor events per planted fact;
- languages: 40% of episodes English, 30% Chinese, 30% mixed Chinese–English, drawn independently per episode;
- each episode covers one to three of core §15.2's categories, drawn so that the held-out set meets the category minimums (at least 10 per category), with overlap recorded;
- sessions, turns and saves generated as the bound capture path would record them.

**Questions.** One question per covered category, written by the generator with its parts, consequence class and answer key; questions whose correct answer is that the memory does not contain it (absence and abstention) make up at least 10% of each category.

**Systems and budgets.** UPMS and the baselines B0 (source-preserving lexical retrieval over the same corpus), B1 (hybrid transcript chunks) and B2 (full history where it fits; non-applicable cases reported), each feeding the same answer model at the same declared context budget (*at freeze*: answer model identity and budget).

**Scoring rubric.** Each part is scored by the judge as `correct_grounded` (correct, citing a span that supports it), `correct_ungrounded`, `wrong`, `abstained` or `correct_abstention` (the key says absent and the answer says it cannot find it), applying the exact source, permission, modality and lifecycle checks of core §15.2. A question is **completed** when every part is `correct_grounded` or `correct_abstention`.

**Repetition.** Each episode and system is run three times with fixed, recorded answer-model seeds; the episode's completion score is the mean of its three outcomes.

**Analysis.** The **single preregistered primary outcome** is the paired difference in mean completion between UPMS and B1 over held-out episodes, with a 95% bias-corrected and accelerated bootstrap interval over episodes (10,000 resamples, fixed seed). The gate's improvement condition holds if that interval excludes zero (core §15.2). Comparisons with B0 and B2 and per-category results are secondary and descriptive. **Regression condition:** for each category, the upper end of the 95% interval of B-best minus UPMS completion must not exceed 5 percentage points, where B-best is the best baseline in that category. If the sample cannot establish the rule, the result is inconclusive and a new evaluation is specified (core §15.2).

**Judge validation.** Humans score every consequential authorization or attribution failure and a stratified 20% sample of other held-out questions; the model judge is used only if its agreement with the human sample meets the owner's limit (*at freeze*), and disagreements are resolved visibly (core §15.2).


````

### E.2.16 map D1

Was:

````text
| D1 | T02, T13, T156 |
````

Now:

````text
| D1 | T02, I-2, T13, T156 |
````

### E.2.17 map CO1

Was:

````text
| CO1 | T46, T55 |
````

Now:

````text
| CO1 | T46, T55, DEC-1 |
````

### E.2.18 map O3

Was:

````text
| O3 | T17, T160 |
````

Now:

````text
| O3 | T17, T160 |
| O1 (recovery-log atomicity) | RL-1 |
````

### E.2.19 map P1

Was:

````text
| P1 | T64 |
````

Now:

````text
| P1 | T64, T64-sum, F1-man |
````

### E.2.20 open 1

Was:

````text
1. F621-01 is answered by binding T148 to T167's same-resource-outcome case (§4.2); the reviewer should confirm.
````

Now:

````text
1. F621-01: the 0.1 review found it answered at the documentary level by binding T148 to T167's same-resource-outcome case (§4.2); it is not an executed pass.
````

### E.2.21 open 3 to 5

Was:

````text
3. The per-language claims, class sets and limits are the owner's, after calibration (§6.5).
````

Now:

````text
3. The per-language claims, class sets and limits are the owner's, after calibration (§6.5).
4. Obligations this slice's adaptations leave for later: T56 across 50 scopes for the multi-scope product (Slice 1a-team); T142's polarity case for semantic extraction (Slice 2); the vocabulary and adapter parts of T111 (Slices 3 and 4).
5. Cases marked **[D-123]** wait on the owner's decision on the proposed D-123.
````

### E.2.22 appendix

Was:

````text
- **Read directly:** as for the D4 specification, plus core §15.2.
````

Now:

````text
- **Read directly:** as for the D4 specification, plus core §15.2; for revision 0.2, the Codex review of 0.1.
````
