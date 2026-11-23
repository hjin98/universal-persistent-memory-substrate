# UPMS Slice 1a-core Increment 9 Second Repairs Review (Astra)

**Reviewer:** Astra review role; OpenAI GPT-6-family Codex, through the Codex harness.  
**Date:** 23 November 2026, America/Chicago.  
**Governing protocol:** SSDP 7.2.1, assigned by implementation workplan candidate 4.  
**Review status:** Additional, **same-family review** of Sol’s implementation; not the outside-author-family review.

This review was read-only. I created, edited, renamed and deleted no files. I ran no tests, mutants, application programs or database operations. Computation comprised file hashing, in-memory AST inspection and read-only Git inspection. I used no subagents.

## 1. Files and hashes checked

All **21 supplied hashes matched**, including a final repeat check. The independently recomputed source `tree_digest` also matched:

`26d3c5b1452f87c7d7623d90063ae0e222b0b33c078416e679e7c424e7319d25`

Inspected HEAD:

`48e0615f13f0d7177034bf0e074ac78365c1b00e`

The delta against second-round implementation commit `a8472e9` changes exactly the seven stated subject files. Unchanged context remains under the second review’s dispositions.

In the tables below, `W/` means `workplans/active/`.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `W/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_9_Repairs.md` | `3ad3577122e78da2227b73c83bf0f88fd8c41e1b879e8aabed4a4cff5b4953ac` |
| `W/UPMS_Slice_1a_Core_Increment_9_Repairs_Claude_Review.md` | `438110d7be7f7ec8808e2daad0671d832604c63de448c1da3a6ec04ccf94716c` |
| `W/UPMS_Slice_1a_Core_Increment_9_Repairs_Astra_Review.md` | `042d4a5ca73f7b1acec3749b0a9b2491ddf724a14f7851f924bd753d8a3b02f7` |
| `.dev/runs/s9r2/brief.md` | `febf09036e7e685b9966f17b98e878cf1ec7f944aa7cf62efdcfd460deeb2099` |
| `.dev/runs/s9r2/report.md` | `ca4021732fcdac5f721be8cd978190fb69055c485a239c41c4709f2735112b75` |
| `src/upms/README.md` | `746de3e886379aa0cd4a1777a42b9c1218e177865e29ea5aa1fd072e4db83b6a` |
| `src/upms/worker.py` | `a484df0ed52b492325723bd9665c70418ebeb3e648f93aa2e1719365cc60ac66` |
| `src/upms/lexical.py` | `4661bfda4b9dae5a99777861a90f700c24c408b6e3a8e49be39eefd8ebf1d900` |
| `src/upms/index.py` | `71bc094ffee4f49907f7a554ebd6700448b6cfbe612dfbb2930a0e24f99e1126` |
| `src/upms/index_reference.py` | `ff5ffd24964134e348dd2813bda79ab22f440b89273255e65544ed42fbb4f578` |
| `src/upms/analyzer.py` | `8138a6a7637500c636e26088fafbde7db0fc50a2409e3d35ebdf58255e5acdcd` |
| `src/upms/index_jobs.py` | `bcedcad3e8708a3e5f1ec467ec6514785447607d5b8867c061154f1b5c4fd1f5` |
| `src/upms/cli.py` | `e2cc5c0cfdb538b70cddb36e90f48809372aa7c0766d38448f48f3eefb814a89` |
| `src/upms/mcp.py` | `9bf1607c2bf8fd3ec70db4cde95e05919e31a387b7e579ae4c657e24ea982dcf` |
| `tests/test_index.py` | `d032e92f7a117de0230d8de91c0ef13391eabefeda06c58a62770473e0d1593d` |
| `tests/review_mutants.py` | `ceaad42846f56c25ff0a79382417cefc06436aef0768dc41a4578b260d230396` |
| `tests/README.md` | `8f6972db6b8f0e1721a9d98c078dce68ed76710073d79e9e8f84a5c3200b1ad9` |
| `tests/__main__.py` | `ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29` |

Additional checked identities:

| File | SHA-256 |
| --- | --- |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_9_Second_Repairs.md` | `0b898857bdff5e48a77ab6d7443bdb06473072190dd7bbe022d4ba16210be2f8` |
| `W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `W/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `W/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `W/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |

Hash agreement establishes package identity, not execution outcomes.

## 2. SERIOUS CHALLENGEs

**No new SERIOUS CHALLENGE.** Both existing challenges remain with the owner, with their second-review dispositions unchanged:

- **SC-I9-01 / SC-I9C-01 — Conflicting delta definitions.** Published watermarks 100 and 200 place position 150 inside the lowest-watermark delta but outside the newest-watermark delta. The conservative implementation does not reconcile D4 §9.3 with D4 §2, D2 §2 and annex R6.
- **SC-I9-02 / SC-I9C-02 — Unconditional publication cadence.** A commit introducing 10,001 spans, a KMS outage exceeding 60 seconds, or an unbounded rebuild duration still defeats an unconditional bound. Reporting the miss does not establish conformance.

Neither independently blocks this explicitly narrowed branch review. Neither is closed, ratified away, or usable as evidence of C-9.3-3/R15 conformance.

## 3. Disposition of previous findings

| Finding | Disposition |
| --- | --- |
| **F-I9R-01 — Watchdog disarmed while failure-held leases survive** | **Repaired in source; no longer blocking.** The original exceptional-cleanup trajectory is interrupted before watchdog shutdown. Intended-test mutant evidence remains pending. |
| **F-I9-02 — Key holding during a stall**, previously carried through F-I9R-01 | The remaining local control-flow defect identified in my second review is repaired. The scheduling, zeroization and liveness limits remain explicit. |
| **F-I9-01 — Reference-detected false prune not contained** | Second-review disposition retained. This delta does not change its incident owner or reference-verification routing. |
| **F-I9-03 — Mutant descriptions overstate discrimination** | Second-review disposition retained; required intended-test kills remain a condition. |
| **F-I9CR-02 — Unrepresentable disjunct hides a determinable match** | **Repaired in source.** Representable matching branches can establish the disjunction; incomplete nonmatches remain unevaluated. |
| **F-I9CR-01 — Cross-rule absence** | **Retained as a stated limit**, not repaired. The increment-11 obligation is now explicit in both I-95 and the outstanding-work list. |

Other first-round findings retain the dispositions recorded in the second reviews.

### F-I9R-01: exceptional exits and reporting

The relevant ownership boundary is now `worker.py:126–166`: `_seal` owns the key-bearing locals and unwinds before `_LeaseWatchdog.__exit__` runs.

At `worker.py:41–47` and `67–80`:

- Frame release precedes `_closed = True`.
- The release traverses `__cause__`, suppressed `__context__`, and exception-group members, with cycle detection.
- It applies to `BaseException`, not only `UpmsError`; ordinary exceptions, interrupts and grouped failures use the same release boundary.
- If frame release itself raises before completion, watchdog shutdown has not occurred. The armed deadline remains the fallback, subject to the already disclosed scheduling limitation.
- A failure during notification or joining occurs after successful frame release.

The original payload-refusal counterexample therefore no longer leaves `_seal` and payload-frame leases reachable during `build` cleanup. The cleanup `DELETE` receives a five-second server statement timeout at `worker.py:120–122`.

**`index_abort` can still wait without an application deadline.** That is a cleanup-liveness limit, not the previous key-retention counterexample: it is reached after key-bearing failure frames have been cleared. Likewise, the server statement timeout is not an end-to-end network deadline.

**Error preservation:** frame clearing removes stack provenance and locals, but retains exception type, arguments, UPMS code and fields. `__exit__` does not suppress the exception. The fixture explicitly checks the original typed refusal after successful cleanup. A cleanup failure can supersede that refusal as the reported error; this review does not establish guaranteed preservation of the original diagnostic through every cleanup failure. I found no path introduced by traceback clearing that converts the staging failure into success.

### F-I9CR-02: matching, absence and pruning

The changes at `lexical.py:95–104`, `index.py:214–230`, `295–298` and `321–348` distinguish:

1. rules on which **every** atom is representable;
2. rules on which an eligible disjunction has a representable branch;
3. a canonical match established by such a branch.

For `Or(Term("서울"), Term("만나요"))` against the Korean fixture, the representable branch supplies the citation. For the corresponding nonmatching branch, the initial `atom_not_representable` entry remains and prevents absence.

Conjunction and negation propagate the strict requirement through their descendants. Nested eligible disjunctions can combine representable matches. The oracle implements its own predicate evaluation at `index_reference.py:141–178`; shared interpretation and library dependencies remain common-mode limits.

Pruning remains within the inspected D2 §3.3 rule. `_possible` is unchanged: negated atoms remain possible, and an OR is impossible only when every branch is impossible. `_keyed` does not preserve the new partial-evaluation flag, but that keyed tree is used for conservative candidate selection, not canonical partial evaluation. Final matches use the original plan through `_span_exact`. Coverage still prevents a pruned, unrepresentable span from supporting absence.

## 4. New findings and evidence limits

**No new material finding or blocking counterexample in this delta.**

The following are coverage limits, not newly established defects:

- `test_S1_failed_worker_releases_leases_before_blocked_cleanup` exercises real `Worker.build`, lease construction, payload refusal and watchdog exit, but substitutes the database connection. It checks lease-object unreachability before a simulated wait and checks the timeout statement. It does **not** demonstrate PostgreSQL lock cancellation or physical key-byte erasure.
- That fixture directly covers a typed failure with a suppressed exception context. `BaseException`, grouped exceptions and failures inside watchdog exit received source inspection here, not executed fault injection.
- The new disjunction fixture exercises encrypted segment selection, canonical confirmation, coverage, absence and oracle matching on fixed cases. It is not exhaustive Boolean or multilingual qualification.

I statically checked all **54 `c9_`** definitions and all **34 `c8b_`** definitions: their mutation anchors occur exactly once, and mutated Python parses. Comparing against increment-8b PASS commit `2d185c6` confirms that **22 `c8b_` mutants** target changed files: `daemon.py`, `mcp.py` and `reads.py`. These checks establish neither mutant kills nor intended-test discrimination.

## 5. Revised readings

| Reading | Disposition |
| --- | --- |
| **I-95** | **Supported within the stated increment scope.** It describes the repaired disjunction behavior and explicitly carries cross-rule absence to increment 11. Query tagging must actually close that limit before agent-facing absence; documentation alone does not do so. |
| **I-97** | **Supported as a bounded implementation reading.** Exceptional key-bearing frames are released before watchdog shutdown, and the cleanup DELETE has a five-second statement timeout. Thread scheduling, Python zeroization and daemon preemption limits remain. The unrefreshed unit lease also imposes the stated staging-liveness limit. This is not a general cleanup-completion or strict physical-erasure guarantee. |

## 6. Decision

**PASS for increment 9 within its stated scope, conditional on every required mutant being killed by its intended test.**

This decision rests on the hash-bound delta inspection of exceptional key lifetime, error propagation, disjunction evaluation, conservative absence and pruning, the independent oracle path, both revised readings, the new fixtures and mutation definitions. The rest of the increment retains the second review’s findings and limits.

At inspection, neither result file existed:

- `tests/review_mutants_result_increment_9_repair2.md`
- `tests/review_mutants_result_increment_9_repair2_unix.md`

The condition therefore remains **unfulfilled in the evidence available to this review**. It requires the 54 `c9_` mutants and the 22 affected `c8b_` mutants, including `c9_worker_core_connection` under Unix-domain sockets, on this bound tree.

The reported 448-test suite, 112-test owner-terminal run and 200-trial concurrency run were not independently executed or verified from raw logs here. This PASS grants no implementation acceptance, deployment authority, assembled-case closure or closure of either Serious Challenge.

## 7. Findings, null envelope, variants and tension search

**Material findings.** I have no new material findings. F-I9R-01 is repaired at source-review level; F-I9CR-02 is likewise repaired. F-I9CR-01 remains a disclosed implementation limit, and both Serious Challenges remain open.

**Realized results and null envelope.** I reviewed reported development results and prepared review evidence. My own realized observations were hashes, source-tree identity, Git differences and AST/anchor checks; I produced no UPMS execution results.

The examined envelope covers the seven-file delta, relevant D1/D2/D4 contracts, exception ownership and cleanup, matching and coverage, and the test/mutant definitions. Materially unexamined areas include live SQL cancellation, socket execution, actual exceptional-path timing, pending mutant outcomes, physical memory persistence, deployment, performance qualification and later query integration. Materiality was assessed against key lifetime, exact matches, honest absence and the bounded increment’s publication behavior.

**Variants.** I compared one repaired candidate with the prior candidate and inspected 88 existing fault definitions statically: 54 `c9_` and 34 `c8b_`. I executed none and selected no implementation or parameter variant experimentally. Sol’s report describes the candidate plus three targeted fault variants and reuse of development seed `928719`; I did not reconstruct or deduplicate the complete earlier author/integrator search. No whole-project trial count or held-out qualification claim follows.

**Recorded-tension search.** I searched local review records, ratifications, D1/D2 change histories, the closure ledger, `history/SEMANTIC_EVOLUTION.md`, the repair report and README. Searches included current and predecessor D1/D2 identifiers, F-44/F-45, summary failure, pruning containment, watermarks, cadence and the increment-9 finding IDs. The workplan/history delta since `a8472e9` contains the second reviews and this request; history is unchanged.

Relevant recorded entries are:

| Record and native asserter | Binding and recorded status |
| --- | --- |
| Claude’s second review, F-I9CR-01; Claude Opus 5.5, AI | Local implementation tension with D2 1.11 §4.3/§4.5, bearing on D1 1.22 F-45/F-46. Recorded as nonblocking and carried to increment 11; this round documents it without closing it. |
| Astra and Claude increment-9 reviews | Delta-definition and cadence challenges remain open against their D2/D3/D4 bindings. The current repair report retains them. |
| Specification 0.8, 0.9 and 1.0 reviews; Codex | F-G0-33 records missing summary-failure stimuli, followed by specification repair through SUMM-1. F-G0-37 records missing post-detection containment evidence, followed by specification repair through X4. These entries do not themselves establish runtime closure. |
| Core-6.25 findings closure ledger; Astra | SC618-02 and SC619-01 are recorded closed through D2 cost/budget corrections; SC-D2110-01 through unit separation. F625-01 remains owner-decided editorial debt under D-135. None supplies a publication-cadence guarantee. |
| D1 1.22 ratification and change history; owner decision recorded by Claude | F-D122-01 remains editorial debt. The predecessor and identity-neutrality changes do not establish lexical execution or runtime qualification. |

I found no additional recorded tension requiring a new Serious Challenge in the searched delta. Remote issue trackers and private review channels were not accessed; historical records were searched selectively, not exhaustively re-reviewed. Recorded closure entries are reported as such, not independently promoted into current runtime closure.

Prior memory supplied review-boundary guidance only; current authority and candidate identities were checked directly. This message is the sole review artifact. Filing it remains with the authorized custodian.

